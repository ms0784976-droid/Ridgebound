from common import *
import common as C
WB=car.wb
TRACK=car.track
R=tyre
hubs={('Wheel_'+a+b):(x,sign*TRACK/2,R) for a,x in [('F',WB/2),('R',-WB/2)] for b,sign in [('L',1),('R',-1)]}
carriers={n.replace('Wheel','Brake'):pt for n,pt in hubs.items()}
pivots={**hubs,**carriers}
king=-H+.105
if heavy:
    pivots['Trailer']=(king,0,1.238)
    for i,d in enumerate([4.34,5.52,6.70]):
        for side,s in [('L',1),('R',-1)]:pivots['Wheel_T'+str(i)+side]=(king-d,.939*s,.483)
def wheels():
    for n,c in hubs.items():
        C.bone=n;group('20 '+n)
        x,y,z=c;s=1 if y>0 else -1
        def at(d,r=0,a=0):return (x+r*cos(a),y+s*d,z+r*sin(a))
        def lathe(n,pr,m,N=64):ring(n,c,[(d*s,r) for d,r in pr],m,N)
        def cyl(n,d1,d2,r,m,N=32,offset=0,a=0):return cylinder(n,at(d1,offset,a),at(d2,offset,a),r,m,N)
        half=[(.115,.245),(.123,.253),(.124,.266),(.129,.27),(.131,.285),(.141,.307),(.144,.335),(.141,.354),(.132,.374),(.119,.388),(.093,.397),(.041,.399)]
        lathe('AT casing • 285',half+[(-d,r) for d,r in reversed(half)],'Tire',88)
        for d,r in [(.137,.299),(.143,.328),(.141,.35),(.135,.368)]:
            lathe('Mould bead',[(d-.004,r-.002),(d+.002,r-.001),(d+.002,r+.001),(d-.004,r+.002)],'Tire')
        # Independent, alternating swept tread islands with stepped shoulders
        vv=[];ff=[]
        for i in range(58):
            a=i*2*pi/58
            for j in (-2,-1,0,1,2):
                d=j*.048;off=(.023 if i%2 else -.023)*(1 if j>=0 else -1)
                if abs(j)==2:profile=[(.076,.391),(.08,.407),(.117,.402),(.14,.38),(.148,.35 if i%2 else .365),(.127,.353),(.103,.38)]
                else:profile=[(d-.022,.394),(d-.019,.409),(d+.019,.411),(d+.022,.394)]
                base=len(vv);l=len(profile)
                for h in (-1,1):
                    for u,r in profile:
                        if j==-2:u=-u
                        vv.append(at(u,r,a+off+(u-d)*(.62 if j<0 else -.62)+h*(.036 if abs(j)==2 else .041)))
                ff.extend([tuple(base+q*l+k for k in range(l)) for q in (0,1)])
                for k in range(l):
                    p=(k+1)%l;ff.append((base+k,base+p,base+p+l,base+k+l))
        mesh('Stone ejectors',vv,ff,'Tire',closed=True)
        lathe('Deep barrel',[(-.118,.252),(.12,.252),(.129,.247),(.129,.232),(.121,.228),(.106,.237),(-.118,.232)],'Gunmetal')
        lathe('Cut rim',[(.126,.248),(.132,.247),(.133,.239),(.13,.236),(.126,.237)],'Alloy')
        cyl('Rotor',.008,.025,.185,'Bash',56);cyl('Axle',max(-.19,.673-TRACK/2),.103,.071,'Gunmetal')
        cyl('Centre boss',.098,.113,.069,'Gunmetal');cyl('Cap',.113,.119,.036,'Piano')
        C.bone=n.replace('Wheel','Brake')
        box('Caliper',at(.041,.16,pi),(.062,.064,.142),'Signal',.013)
        C.bone=n
        # Radial machining, bell, lug seats, cut faces and paired cast spokes.
        lathe('Hub ridge',[(.111,.069),(.116,.069),(.116,.064),(.111,.063)],'Alloy')
        lathe('Brake bell',[(.024,.113),(.038,.105),(.039,.07),(.022,.07)],'Gunmetal',48)
        for r in (.118,.181):
            lathe('Disc lip',[(.025,r),(.026,r+.0016),(.024,r+.003)],'Alloy',48)
        def stamps(label,locations,mat):
            verts=[];faces=[]
            for d,r,a,w in locations:
                c=len(verts)
                for t in seq(0,2*pi,7)[:-1]:verts.append(at(d,r+w*sin(t),a+w*cos(t)/r))
                faces.append(tuple(range(c,c+7)))
            mesh(label,verts,faces,mat,out=(0,s,0))
        stamps('Disc ports',[(.0256,.131+j*.019,i*pi/11+j*.052,.0046) for i in range(22) for j in range(3)],'Shadow')
        stamps('Rim bolts',[(.1336,.242,i*pi/18,.0037) for i in range(36)],'Piano')
        N={6:15,7:9,8:6,9:5,10:6,11:10,12:10,13:10}.get(J,pick(5,10,5,7,8))
        for j in range(N):
            a=j*2*pi/N
            cyl('Lug well',.112,.116,.012,'Piano',12,.051,a)
            cyl('Lug nut',.115,.125,.0086,'Alloy',6,.051,a)
            for k in ((-1,1) if I in (1,3) or J==8 else (1,)):
                def face(t,b,d):
                    r=.063+.18*t
                    axis=a+pi/N+pick(k*(.069+.26*t*t),.068*t,k*(.073+.16*t)+.317*t*t,.12*sin(t*pi),.015*t)
                    w=pick(.019-.006*sin(t*pi),.014+.008*t,.019-.008*sin(t*pi)+.012*t,.022+.029*t,.021+.041*t)
                    if J==6:w=.008+.012*t;axis=a+.071*t
                    if J==7:w=.011+.015*sin(t*pi);axis=a+.087*sin(t*pi)
                    if J==8:w=.016+.009*t;axis=a+k*(.075+.20*t)
                    return at(.108+.022*fade(t)-.005*sin(t*pi)+d,r,axis+b*w/r)
                ts=seq(0,1,7)
                grid('Forged Y',[[face(t,b,d) for b,d in [(-.86,.001),(.84,.001),(1,-.003),(.98,-.027),(-.98,-.027),(-1,-.003)]] for t in ts],'Gunmetal',ring=True,sm=False)
                grid('Milled Y',[[face(t,b*k,.0017) for b in (pick(-.67,-.84,.12,.53,.68),.80)] for t in ts],'Alloy',(0,s,0))
        for i in range(2):
            pts=[(x+u,y+s*.121,z+v) for u,v in ([(-.023,-.011),(-.007,.012),(.012,-.012),(.024,-.012)] if not i else [(-.001,-.012),(.012,.006),(.023,-.005)])]
            tube('Cap crest',pts,.0026,'Signal' if i else 'Alloy',6)
        # Alternating embossed sidewall ribs.
        grid('Mould marks',[[at(.143+t*.0035,.316+.033*h,a+.024*h) for h in (0,1)] for i in range(72) for a,t in [(i*pi/36,0),(i*pi/36+.009,1),(i*pi/36+.027,1),(i*pi/36+.033,0)]],'Tire',(0,s,0),sm=False)
        if I in (4,5):
            lathe('Retainer',[(.131,.241),(.135,.23),(.132,.212),(.122,.211),(.121,.234)],'Gunmetal')
            stamps('Clamp heads',[(.136,.223,i*pi/12,.0058) for i in range(24)],'Alloy')
        if I==5:
            lathe('Armoured hub',[(.128,.046),(.134,.056),(.134,.101),(.109,.121),(.108,.054)],'Satin',40)
    C.bone='root'
    if heavy:
        bpy.context.view_layer.update()
        for o in list(S.objects):
            pt=Vector(pivots[o['drive']])
            scale=Matrix.Diagonal((R/.411,1.212,R/.411,1))
            o.matrix_world=Matrix.Translation(pt)@scale@Matrix.Translation(-pt)@o.matrix_world
