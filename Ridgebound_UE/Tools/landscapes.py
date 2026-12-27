"""Rebuild the shared relief table first (--header), compile.py, then run without flags."""
from pathlib import Path
import sys,json,subprocess,base64
U=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(U.parents[1]/'.toolkit/terrain'))
import numpy as np
from scipy.ndimage import map_coordinates, spline_filter, gaussian_filter, distance_transform_edt
from PIL import Image
W=U/'Worlds'
names=['Blackpine','Whitefall','RedMesa','Tidewater']
textures=['forest_ground_04','snow_02','red_sand','brown_mud_03']
def source(name):
    d=np.load(W/'Source'/(name+'.npz'))
    a=spline_filter(d['z'])
    def sample(x,y):
        x,y=np.broadcast_arrays(x,y)
        return map_coordinates(a,[d['y']+y/d['sy'],d['x']+(x-600)/d['sx']],prefilter=False,mode='nearest',output='f')
    return sample,d
def header():
    # 4 m geological residuals stored as decimetres, bilinear for both back ends.
    path=U/'Source/Ridgebound/Sim/Relief.h'
    with path.open('w') as f:
        print('#pragma once\nnamespace rb {\ninline constexpr short SurveyGrid[4][57][351]={',file=f)
        for name in names:
            sample,_=source(name)
            a=sample(np.arange(-100,1301,4)[None,:],np.arange(-112,113,4)[:,None])
            a=(a-gaussian_filter(a,10))*10
            print('{',file=f)
            for row in a: print('{'+','.join(map(str,row.round().astype(int)))+'},',file=f)
            print('},',file=f)
        print("""};
inline float surveyed(int m,float x,float y){
    float u=clampr((x+100)*.25f,0,349.999f),v=clampr((y+112)*.25f,0,55.999f);
    int i=int(u),j=int(v); u-=i; v-=j;
    const short* a=SurveyGrid[m][j]+i;
    const short* b=SurveyGrid[m][j+1]+i;
    return .1f*((1-v)*(a[0]*(1-u)+a[1]*u)+v*(b[0]*(1-u)+b[1]*u));
}
}""",file=f)
if '--header' in sys.argv:
    header()
    raise SystemExit

from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
N=4033
def smooth(a,b,v):
    u=np.clip((v-a)/(b-a),0,1)
    return u*u*(3-2*u)
def save(p,arr):
    Image.fromarray(arr).save(p,compress_level=2)
def tile(rng,res,x,y):
    n=N//res+6
    return map_coordinates(rng.standard_normal((n,n),dtype='f'),[y/res+2,x/res+2],order=3,mode='reflect')
def loop(i,h,folder):
    # A second cut, graded as a continuous survey ring with a bounded slope.
    rng=np.random.default_rng(850+i)
    a=np.arange(22)*np.pi/11
    r=rng.uniform(1160,1660,size=22)
    p=np.stack([2016+r*np.cos(a),2016+r*np.sin(a)*[.84,.92,.76,1][i]],axis=1)
    p=CubicSpline(np.arange(23),np.vstack([p,p[0]]),bc_type='periodic')(np.linspace(0,22,30000))
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    q=np.arange(0,d[-1],.75)
    xy=np.stack([np.interp(q,d,v) for v in p.T],axis=1)
    z=map_coordinates(h,xy.T[::-1],order=1)
    z=gaussian_filter1d(z,55,mode='wrap')
    # Upper and lower 13 percent grade envelopes, then vertical curves.
    lo=np.tile(z,3);hi=lo.copy()
    for s in (1,-1):
        for a,b in ((lo[::s],hi[::s]),):
            for j in range(1,len(a)):
                a[j]=min(a[j],a[j-1]+.097)
                b[j]=max(b[j],b[j-1]-.097)
    z=gaussian_filter1d(((lo+hi)/2)[len(z):2*len(z)],22,mode='wrap')
    if i==3:z=np.maximum(z,5.2)
    tree=cKDTree(xy)
    if i!=3:
        # Spread long vertical corrections across the surrounding landform.
        # A narrow cut across a 100 m height difference would leave a wall.
        grid=np.arange(0,N,8)
        yy,xx=np.meshgrid(grid,grid,indexing='ij')
        dist,k=tree.query(np.stack([xx,yy],axis=-1),workers=4)
        delta=z-map_coordinates(h,xy.T[::-1],order=1)
        correction=gaussian_filter1d(delta,58,mode='wrap')[k]
        correction=gaussian_filter(correction,3)
        correction*=1-smooth(38,475,dist)
        for b in range(0,N,192):
            yy,xx=np.mgrid[b:min(N,b+192),:N]
            offset=map_coordinates(correction,[yy/8,xx/8],order=1)
            radial=np.hypot(np.maximum(abs(xx-2016)-700,0),np.maximum(abs(yy-2016)-100,0))
            offset*=smooth(100,380,radial)
            old=h[b:b+len(xx)]
            old+=np.maximum(offset,np.minimum(0,6-old))
    mask=np.zeros_like(h,dtype='uint8')
    for v in range(0,N,128):
        yy,xx=np.mgrid[v:min(v+128,N),:N]
        dist,k=tree.query(np.stack([xx,yy],axis=-1),distance_upper_bound=75,k=1,workers=4)
        ok=dist<75
        y,x,r,t=yy[ok],xx[ok],dist[ok],k[ok]
        old=h[y,x];target=z[t]-.023*np.minimum(r,4)+.028*np.sin(t*.44)
        width=np.clip(13+2.25*np.abs(old-target),14,74)
        h[y,x]=old+(target-old)*(1-smooth(5.25,width,r))
        mask[y,x]=np.rint(255*(1-smooth(3.1,4.65,r)))
    pts=np.column_stack([xy[:,0]-1416,xy[:,1]-2016,map_coordinates(h,xy.T[::-1],order=1)])
    np.savetxt(folder/'Perimeter.csv',pts[::4]*100,fmt='%.2f',delimiter=',',header='forward_cm,right_cm,height_cm',comments='')
    return mask,round(d[-1]),float(np.max(abs(np.diff(np.r_[z,z[0]])))/.75)
def build(i,name):
    folder=W/name;folder.mkdir(exist_ok=True)
    rng=np.random.default_rng(5104+i)
    sample,d=source(name)
    xs=np.arange(N,dtype='f')-1416
    ys=np.arange(N,dtype='f')-2016
    h=np.empty((N,N),'f')
    strip=np.fromfile(U/'Intermediate/Terrain'/(name+'.bin'),'<f4').reshape(201,1401)
    road=np.zeros((N,N),'uint8')
    for lane in ['Ford','Ridge']:
        route=np.loadtxt(U/'Survey'/(name+'_'+lane+'.csv'),delimiter=',',skiprows=1)
        r=abs(ys[1916:2117,None]-route[:,2]/100)
        a=road[1916:2117,1416:2617]
        np.maximum(a,np.rint(255*(1-smooth(2.8,4,r))).astype('uint8'),out=a)
    # Grade the existing track into a valley, continuing original landforms at distance.
    # Diffuse high-frequency bank features without stretching the last row.
    smoothed=[gaussian_filter(strip,k) for k in (3,13,35)]
    for v in range(0,N,256):
        yy,xx=np.meshgrid(ys[v:v+256],xs,indexing='ij')
        dist=np.hypot(np.maximum(abs(xx-600)-700,0),np.maximum(abs(yy)-100,0))
        raw=sample(xx,yy)
        f=np.zeros_like(raw)
        for res,amp in zip((92,37,16,7,3),(4.7,2.1,.93,.37,.14)):
            # Same lattice across block boundaries
            g=np.random.default_rng(152+i*7+res)
            f+=amp*tile(g,res,xx+1416,yy+2016)
        u=raw-[468,2950,1245,0][i]
        if i==0:relief=u*.43+f*1.35
        if i==1:relief=u*.82+f*1.38-abs(f)*.42
        if i==2:relief=u*.9+f*.48+2*np.tanh(2*np.sin(u*.36))+.18*np.sin(xx*.53+yy*.19+f*.32)
        if i==3:
            delta=xx-410-156*np.sin(yy*.005)-105*np.sin(yy*.0083)
            branch=yy-730-124*np.sin(.006*xx)-56*np.sin(.016*xx)
            relief=2.88+raw*.84+.102*f-2.3*(1-smooth(29,61,abs(delta)))-1.65*(1-smooth(14,37,abs(branch)))
        else:
            relief=np.maximum(relief,6)
            # Gradually reveal the original ridgelines across a distorted valley.
            warp=24*np.sin(xx*.007+yy*.004)+16*np.sin(yy*.011-xx*.009)+f*1.35
            reach=np.hypot(np.maximum(abs(xx-600+warp*1.5)-510,0),yy+warp)
            t=smooth(65,1350,reach)
            bank=([26,53,18][i]+f*1.95+11*np.sin(xx*.013+yy*.008)+8*np.sin(yy*.026-xx*.011)+.12*(u-[745,350,75][i]))
            relief=bank*(1-t)+relief*t
            if i==2:relief+=2.4*np.tanh(np.sin(relief*.39))
            relief=np.maximum(5+.4*abs(f),relief)
        near=strip[np.clip(yy.astype(int)+100,0,200),np.clip(xx.astype(int)+100,0,1400)]
        for k,blur in zip((9,36,87),smoothed):
            diffused=blur[np.clip(yy.astype(int)+100,0,200),np.clip(xx.astype(int)+100,0,1400)]
            near=near+(diffused-near)*smooth(0,k,dist)
        if i!=3:
            river=477+42*np.sin((yy-100)*.018)+.19*(yy-100)
            cut=(1-smooth(6,84,abs(xx-river)))*smooth(80,175,yy)*(1-smooth(240,590,yy))
            relief+=cut*(3.9+.12*f-relief)
        h[v:v+len(yy)]=near+(relief-near)*smooth(0,96 if i!=3 else 36,dist)
    print(name,'sculpted',h.min(),h.max(),flush=True)
    ring,length,grade=loop(i,h,folder)
    road=np.maximum(road,ring)
    scale=[225,300,100,12][i]
    q=np.rint(h*(12800/scale)+32768)
    assert 0<=q.min() and q.max()<=65535,(q.min(),q.max())
    path=folder/(name+'.r16')
    q.astype('<u2').tofile(path)
    z=(np.fromfile(path,'<u2').reshape(N,N).astype('f')-32768)*(scale/12800)
    err=float(abs(z[1916:2117,1316:2717]-strip).max())
    assert err<=scale/25600+.0001,err
    del q,h
    save(folder/'Track.png',road)
    macro=np.empty((N,N,3),dtype='uint8')
    rock=np.empty_like(road);wet=np.empty_like(road);plants=np.empty_like(road)
    base,high,cliff=[
      ((61,83,52),(151,151,108),(121,113,98)),
      ((67,83,86),(221,233,237),(103,111,124)),
      ((183,116,72),(236,192,124),(139,70,46)),
      ((80,96,55),(171,153,86),(108,103,92))][i]
    for v in range(0,N,192):
        sl=slice(v,v+192)
        a=z[sl]
        dy,dx=np.gradient(z[max(v-1,0):v+193])
        dy,dx=[b[int(v>0):int(v>0)+len(a)] for b in (dy,dx)]
        grad=np.hypot(dx,dy)
        slope=smooth(.23 if i!=3 else .14,.79 if i!=3 else .46,grad)
        yy,xx=np.meshgrid(ys[sl],xs,indexing='ij')
        water=(a<4) & ((i==3)|((xx>449)&(xx<504)&(yy>=-28)&(yy<=100))|(yy>100))
        b=road[sl]/255.
        rock[sl]=np.rint(255*slope*(1-b))
        wet[sl]=water*255
        t=np.clip((a-[60,95,24,3.8][i])/[395,265,166,2.3][i]+rng.standard_normal(a.shape)*.06,0,1)
        density=np.clip((1-slope)*(1-b)*(1-water)*[1,.78,.22,.9][i],0,1)
        if i==1:density*=1-smooth(140,314,a)
        plants[sl]=np.rint(density*255)
        light=np.clip(.65+(.57*dx+.45*dy+.42)/np.sqrt(1+grad**2),.32,1.5)
        pattern=rng.uniform(.914,1.086,a.shape)
        for c in range(3):
            col=base[c]+(high[c]-base[c])*t
            col=(col*(1-slope)+slope*cliff[c])*(1-b)+b*[202,169,120][c]
            macro[sl,:,c]=np.clip(np.where(water,[44,89,98][c]+pattern*7,col*light*pattern),0,255)
    for label,b in [('Rock',rock),('Water',wet),('Cover',plants),('Relief',macro)]:
        save(folder/(label+'.png'),b)
    # Exclude the road margins and water from candidate spawning.
    ry,rx=rng.integers(8,N-8,size=(2,60000))
    from scipy.ndimage import maximum_filter
    sel=(maximum_filter(road,17)[ry,rx]==0)&(wet[ry,rx]==0)&(plants[ry,rx]>rng.integers(0,255,size=len(rx)))
    y,x=ry[sel],rx[sel]
    with (folder/'Scatter.csv').open('w') as f:
        print('Name,Type,Xcm,Ycm,Zcm,Yaw,Scale',file=f)
        for j,(r,c) in enumerate(zip(y,x)):
            typ=['Pine','Fir','Scrub','Reed'][i] if rng.random()>.18 else 'Boulder'
            print(f'P{j},{typ},{(c-1416)*100},{(r-2016)*100},{z[r,c]*100:.2f},{rng.uniform(0,360):.1f},{rng.uniform(.55,1.32):.3f}',file=f)
    item=dict(id=i,name=name,source=str(d['url']),pbr=textures[i],scale=[100,100,scale],first_vertex_cm=[-141600,-201600,0],size=N,
        min_m=round(float(z.min()),2),max_m=round(float(z.max()),2),strip_error_cm=round(err*100,4),ring_m=length,design_grade_pct=round(grade*100,2),candidates=len(x))
    print(item,flush=True)
    (folder/'Terrain.json').write_text(json.dumps(item,indent=2))
    # Offline orbit data at 12 m, with a separate shaded survey raster.
    im=Image.fromarray(macro)
    im.resize((2016,2016),Image.Resampling.LANCZOS).save(folder/'Survey.jpg',quality=94)
    item['heights']=base64.b64encode(np.ascontiguousarray(z[::12,::12],dtype='<f4')).decode()
    item['rgb']='data:image/jpeg;base64,'+base64.b64encode((folder/'Survey.jpg').read_bytes()).decode()
    (folder/'Orbit.js').write_text('register('+json.dumps(item)+');')
    return name
if __name__=='__main__':
    subprocess.run(['node',str(U/'Tools/atlas.cjs')],check=True,stdout=subprocess.DEVNULL)
    for i,name in enumerate(names):
        if len(sys.argv)==1 or name in sys.argv:build(i,name)

