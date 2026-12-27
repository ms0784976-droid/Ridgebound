"""Steel ladder frames, lofted glasshouses, naturally lit instrumented cabs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from wheels import wheels,hubs
from trim import word,equip
stage='export'
def hatch(n,ctr,w,h,r,mat,d=.008):
    x,y,z=ctr
    pts=[]
    for a in seq(0,pi*2,48)[:-1]:
        p=lambda f:math.copysign(abs(f)**r,f)
        pts.append((x,y+w*p(cos(a)),z+h*p(sin(a))))
    tube(n,pts,d,mat,8,True)
def lamp(x,y,z,r):
    for depth,w,m in [(-.046,1.16,'Seal'),(-.026,1.05,'Alloy'),(-.014,.964,'Piano'),(.002,.706,'Gunmetal'),(.012,.618,'Piano')]:
        cylinder('Reflector bowl',(x-.073,y,z),(x+depth,y,z),r*w,m,44)
    for a,m,b in [(.873,'Optic',.008),(.715,'Alloy',.004),(.532,'Gunmetal',.006)]:
        hatch('Light guide',(x+.014,y,z),r*a,r*a,1,m,b)
    for j in range(8):
        a=j*pi/4
        box('Internal reflector',(x+.018,y+r*.354*cos(a),z+r*.354*sin(a)),(.01,.024,.009),'Alloy',.003,(a,0,0))
    grid('Domed lens',[[(x+.016+.027*(1-t*t),y+r*t*cos(a),z+r*t*sin(a)) for t in seq(.001,1,8)] for a in seq(0,2*pi,36)[:-1]],'Lens',(1,0,0),wrap=True)
def plate(e,x,y,z):
    box('License bracket',(x,y,z),(.036,.423,.127),'Seal',.012)
    box('Plate',(x+.021*e,y,z),(.01,.404,.112),'Bash',.005)
    word('RB '+str(J+1),e,x+.028*e,z,.061,.058,.004,'Shadow') if not y else None
def cabin(a,b,w,z,h,lean,back,truck=False):
    group('10 Cabin • trim')
    c=(a+b)/2;l=b-a
    roof=h-z
    def pt(t,u,v):
        return mix(a+back*t,b-lean*t,u)-.036*v*v*(2*u-1),v*(w-.058*t+.024*sin(pi*u)),z+roof*t+.044*(1-v*v)*t
    def glass(n,f,norm):
        grid(n,[[f(u,t) for u in seq(0,1,20)] for t in seq(0,1,10)],'Glass',norm)
        pts=[f(u,0) for u in seq(0,1,16)[:-1]]+[f(1,t) for t in seq(0,1,8)[:-1]]+[f(u,1) for u in seq(1,0,16)[:-1]]+[f(0,t) for t in seq(1,0,8)[:-1]]
        tube('Weather seal',pts,.021,'Seal',8,True)
    for e in (0,1):
        glass('Windscreen' if e else 'Backlight',lambda u,t:pt(t,e,2*u-1),(e*2-1,0,0))
        for s in [-1,1]:
            tube('Pillar',[pt(t,e,s) for t in seq(-.026,1.021,10)],.051,'Paint',14)
        tube('Header',[pt(.995,e,v) for v in seq(-1,1,26)],.048,'Satin' if J==9 else 'Paint',14)
        tube('Scuttle',[pt(.004,e,v) for v in seq(-1,1,26)],.042,'Paint')
    solid(grid('Crowned roof',[[ (x,y,t+.037+.043*sin(pi*u)*(1-v*v)) for v in seq(-1,1,24) for x,y,t in [pt(1,u,v)]] for u in seq(0,1,22)],'Satin' if J==9 else 'Paint',(0,0,1)),.039)
    for s in (-1,1):
        glass('Door glazing',lambda u,t:pt(t,u,s),(0,s,0))
        for u in ([.382,.42] if J==9 else [.13,.162] if not truck else [.23,.27]):
            tube('Divider',[pt(t,u,s) for t in seq(0,1,8)],.031,'Satin')
        for t in (0,1):tube('Drip channel',[pt(t,u,s) for u in seq(0,1,20)],.048 if t else .04,'Satin' if J==9 else 'Paint',12)
        for u in (.033,.067,.101):tube('Blind pillar',[pt(t,u,s) for t in seq(0,1,6)],.043,'Satin' if J==9 else 'Paint')
        def front(t,v):
            x,y,q=pt(t,1,v);return x+.028,y,q
        tube('Wiper linkage',[front(.004,s*.219),front(.162,s*.551),front(.149,s*.594)],.009,'Gunmetal')
        tube('Wiper rubber',[front(.154+.083*u,s*(.199+.654*u)) for u in seq(0,1,10)],.013,'Seal')
        x=b-.311; yy=w+.213
        tube('Mirror arm',[(x,s*(w-.007),z-.065),(x,s*yy,z+.015),(x,s*yy,z+.16)],.025,'Satin')
        box('Mirror shell',(x,s*yy,z+.183),(.128,.193,.372 if truck else .179),'Satin',.037)
        box('Mirror',(x-.065,s*yy,z+.189),(.01,.159,.321 if truck else .14),'Alloy',.0021)
        if truck:
            tube('Top stay',[(x,s*yy,z+.342),(x,s*yy,h-.134),(x,s*w,h-.098)],.024,'Satin')
            box('Spotter',(x-.075,s*yy,z+.08),(.022,.165,.096),'Gunmetal',.011)
        x=b-.95;y=s*w*.538
        box('Seat',(x+.127,y,z-.31),(.487,.52,.159),'Hide',.06)
        box('Bucket',(x-.04,y,z-.043),(.189,.521,.61),'Hide',.075,(0,-.163,0))
        box('Padded headrest',(x-.109,y,z+.298),(.155,.319,.188),'Hide',.053)
        for j in range(5):
            box('Stitch rail',(x+.051,y,z-.167+j*.079),(.028,.369,.012),'Satin',.005)
        if J==9:box('Rear bench',(a+.282,y,z-.07),(.173,.573,.521),'Hide',.055)
    box('Instrument panel',(b-.169,0,z-.144),(.43,1.95*w,.259),'Satin',.044)
    box('Media',(b-.416,0,z-.073),(.056,.319,.188),'Piano',.014)
    for i in [-1,1]:
        for y in (.119,.301,.69):
            cylinder('Gauge',(b-.405,i*y,z-.18),(b-.44,i*y,z-.18),.031,'Alloy')
    q=Vector((b-.607,.49*w,z-.068))
    cylinder('Boss',q,(b-.262,.49*w,z-.191),.057,'Seal')
    def steer(t):return q+Vector((.083*sin(t),.196*cos(t),.176*sin(t)))
    tube('Leather steering rim',[steer(t) for t in seq(0,2*pi,40)[:-1]],.019,'Seal',10,True)
    for t in [0,pi,pi*1.5]:tube('Spoke',[q,steer(t)],.021,'Gunmetal')
    box('Airbag',q,(.094,.163,.128),'Satin',.029)
def frame():
    group('07 Chassis')
    for s in [-1,1]:
        box('Box rail',((F+B)/2,s*.388,.531 if not heavy else .836),(F-B-.16,.126,.166 if not heavy else .263),'Satin',.019)
        for x in [-H,H]:
            z=tyre;inside=car.track*.5-(.265 if heavy else .217)
            cylinder('Differential tube',(x,0,z),(x,s*inside,z),.072,'Gunmetal')
            cylinder('Shock',(x+.161,s*.459,z-.031),(x+.097,s*.469,z+.298),.039,'Alloy')
            tube('Spring',[(x+.061*cos(t),s*.458+.061*sin(t),z+.002+t*.006) for t in seq(0,15*pi,80)],.008,'Signal')
            tube('Control rod',[(x,s*.532,z-.061),(x+.369,s*.341,z+.004)],.036,'Gunmetal')
            for j in range(3):
                box('Diff housing',(x,0,z),(.26-j*.032,.269+j*.02,.214+j*.024),'Satin',.079)
    cylinder('Propshaft',(-H,0,tyre),(H,0,tyre+.019),.047,'Gunmetal')
def arch(x,s,w,r,base,apex,thick):
    def at(t,d,y):
        u=cos(t);v=sin(t)
        return x+(r+d)*math.copysign(abs(u)**.78,u),s*y,base+(apex-base+d)*v**.791
    grid('Arch moulding',[[at(t,d,y) for d,y in [(0,w-.144),(0,w),(.018,w+.028),(thick*.812,w+.022),(thick,w-.018),(thick,w-.183)]] for t in seq(0,pi,40)],'Satin',(0,s,0))
    grid('Wheelhouse',[[at(t,.012,y) for y in [.534,w]] for t in seq(0,pi,40)],'Tire',(0,0,-1))
    for t in seq(.258,pi-.258,7):
        a,b,c=at(t,thick*.54,w+.024)
        cylinder('Torx',(a,b,c),(a,b+s*.009,c),.012,'Gunmetal',6)

def pack():
    if heavy:
        from freight import tractor
        tractor(sys.modules[__name__]);return
    frame()
    pickup=J==10
    a=car.roofBack-.04;b=car.cowl;w=car.sw;z=1.224 if pickup else 1.191
    cabin(a,b,w-.056,z,car.roofZ,b-car.roofFront,.04)
    group('01 Stampings')
    def top(x):return z-.057*fade((x-b)/(F-b))-.047*fade((a-x)/.044) if pickup else z-.069*fade((x-b)/(F-b))
    def sill(x):
        v=abs(abs(x)-H)/.549
        return .449+.543*(1-min(1,v)**(2/.78))**(.791/2)
    def P(x,t,s):
        h=mix(sill(x),top(x),t)
        return x,s*(w-.043*exp(-t*19)-.064*t**17+.009*g(h,1.071,.032)+.024*g(abs(x),H,.387)),h
    for s in [-1,1]:
        for x0,x1 in [(B,a-.044),(a,F-.073)] if pickup else [(B,F-.073)]:
            solid(grid('Door wall',[[P(x,t,s) for t in seq(0,1,22)] for x in seq(x0,x1,116)],'Paint',(0,s,0)),.014)
            tube('Shoulder line',[P(x,.922,s) for x in seq(x0,x1,76)],.008,'Paint')
        for c in (-H,H):arch(c,s,1.014,.531,.421,.965,.073)
        x0=a+.076 if pickup else -.54
        for x in [x0,b-.094]:
            tube('Jamb',[P(x,t,s) for t in seq(.05,.984,25)],.005,'Seal')
        box('Door handle',(x0+.156,s*(w+.015),1.111),(.196,.039,.041),'Gunmetal' if pickup else 'Satin',.018)
        if not pickup:
            for x in [b-.11,-.49]:
                for q in [.659,1.023]:
                    box('Hinge',(x,s*(w+.014),q),(.098,.049,.062),'Gunmetal',.01)
                    cylinder('Hinge pin',(x,s*(w+.031),q-.044),(x,s*(w+.031),q+.044),.015,'Satin')
            tube('Rock slider',[(x,s*y,.399) for x,y in [(-.687,.809),(-.519,.98),(.566,.98),(.671,.809)]],.038,'Gunmetal')
            box('Hood clasp',(1.811,.935*s,1.077),(.064,.064,.141),'Seal',.009)
        else:
            box('Step',(0,s*.898,.413),(1.80,.193,.067),'Gunmetal',.023)
            for i in range(4):box('Step grip',(0,s*(.851+i*.04),.451),(1.76,.014,.011),'Seal')
            for u,v in [(B,a-.067),(a,F-.22)]:
                for j,m in enumerate(['Gunmetal','Signal','Satin']):
                    grid('Contour stripe',[[(x,s*(w+.009+.024*g(abs(x),H,.387)),1.017+.021*j+.024*sin(5*x+j*.55)+d) for d in (-.006,.006)] for x in seq(u,v,67)],m,(0,s,0))
    box('Floor',(0,0,.666),(2*H-1.108,1.69,.441),'Satin',.029)
    box('Under hood',(H,0,.914),(1.197,1.043,.427),'Satin',.026)
    grid('Hood',[[(x,(w-.04)*v,top(x)+.063*(1-v*v)+.026*g(abs(v),.687,.074)) for v in seq(-1,1,48)] for x in seq(b,F-.071,36)],'Paint',(0,0,1))
    for x in (b,F-.071):
        grid('Hood return',[[ (x+.012*t,v*(w-.04),mix(top(x)+.063*(1-v*v)+.026*g(abs(v),.687,.074),top(x)-.046,t)) for v in seq(-1,1,48)] for t in (0,.16,.27,1)],'Paint',(1,0,0))
    for s in (-1,1):tube('Hood seam',[(x,s*(w-.022),top(x)+.004) for x in seq(b,F-.071,24)],.011,'Satin')
    box('Radiator core',(F-.087,0,.912),(.133,2*w-.054,.501),'Paint',.05)
    box('Grille well',(F-.019,0,.913),(.065,1.596,.357),'Shadow',.024)
    for i in range(12):
        q=.777+.024*i
        box('Heat exchanger',(F+.015,0,q),(.023,1.073,.007),'Gunmetal')
    if pickup:
        for s in (-1,1):
            for i in range(7):
                q=.069*i
                tube('Diamonds',[(F+.043,s*q,.767),(F+.043,s*(q+.126),.903),(F+.043,s*q,1.061)],.009,'Satin')
    else:
        for y in seq(-.452,.452,5):
            hatch('Slot',(F+.044,y,.917),.057,.144,.52,'Paint',.022)
    for s in (-1,1):
        lamp(F+.024,.665*s,.926,.13)
        box('Edge marker',(F-.009,.836*s,.938),(.063,.084,.13),'Signal',.017)
        box('Rear lamp back',(B-.029,.781*s,.843),(.084,.186,.241),'Seal',.022)
        for j,m in enumerate(['Red','Optic','Red']):
            box('Tail element',(B-.073,.781*s,.781+.067*j),(.028,.156,.046),m,.008)
        for e,x in [(1,F),(-1,B)]:
            box('Bumper end',(x,.735*s,.567),(.187,.492,.144),'Satin',.031)
            cylinder('Fog bezel',(x,s*.72,.567),(x+.104*e,s*.72,.567),.049,'Piano')
            cylinder('Fog lens',(x+.105*e,s*.72,.567),(x+.108*e,s*.72,.567),.037,'Optic' if e==1 else 'Red')
    for e,x in [(1,F),(-1,B)]:box('Bumper',(x,0,.544),(.234,1.263,.209),'Gunmetal',.034)
    box('Rear gate',(B,0,.862),(.091,w*2-.043,.604),'Paint',.038)
    box('Winch',(F+.103,0,.646),(.189,.584,.131),'Satin',.035)
    for k in range(19):cylinder('Winch winding',(F+.167,-.192+k*.02,.665),(F+.167,-.173+k*.02,.665),.055,'Gunmetal',12)
    plate(1,F+.131,0,.521);plate(-1,B-.122,0,.552)
    if pickup:
        box('Cab back',(a,0,.878),(.068,1.793,.722),'Paint',.024)
        box('Bulkhead',(a-.107,0,.918),(.062,1.74,.526),'Paint',.021)
        box('Bed liner',((a-.106+B)*.5,0,.774),(a-B-.126,1.116,.079),'Satin',.012)
        for y in seq(-.512,.512,14):box('Pressed rib',((a-.106+B)*.5,y,.816),(a-B-.169,.038,.026),'Gunmetal',.011)
        for s in [-1,1]:
            box('Wheel tub',(-H,s*.694,1.013),(1.184,.413,.124),'Satin',.113)
            box('Bed inside',((B+a)*.5,s*.858,1.071),(a-B-.081,.087,.207),'Paint',.034)
            for lo,hi in [(B+.047,-H-.562),(-H+.562,a-.121)]:
                box('Side shelf',((lo+hi)*.5,s*.699,.779),(hi-lo,.314,.083),'Satin',.009)
            box('Bed cap',((B+a)*.5,s*.904,1.184),(a-B-.029,.112,.055),'Paint',.012)
            for x in seq(B+.161,a-.261,6):tube('Lashing hook',[(x,s*.94,1.168),(x,s*.977,1.108),(x,s*.977,1.17)],.009,'Gunmetal')
        word('LARCH',-1,B-.053,.889,.119,.168,.009,'Gunmetal')
    else:
        box('Spare post',(B-.109,0,1.039),(.352,.26,.28),'Gunmetal',.041)
        bpy.context.view_layer.update()
        tr=Matrix.Translation((B-.207,0,1.067))@Matrix.Rotation(pi/2,4,'Z')@Matrix.Translation(-Vector(hubs['Wheel_FL']))
        for ob in list(S.objects):
            if ob.get('drive')=='Wheel_FL' and not ob.name.startswith(('Axle','Rotor','Brake','Disc')):
                obj=ob.copy();obj.data=ob.data.copy();obj['drive']='root';obj.name='Spare '+ob.name
                bpy.context.collection.objects.link(obj);obj.matrix_world=tr@ob.matrix_world
        for y in [-.735,.735]:tube('Corner stay',[(a,y,1.843),(-1.051,y,1.943),(.303,y,1.943),(.55,y,1.861)],.029,'Satin')
if __name__=='__main__':
    wheels();equip(sys.modules[__name__])

