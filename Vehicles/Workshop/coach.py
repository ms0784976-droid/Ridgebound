"""Vehicle-specific surfaces carried on the existing four-point running gear."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from wheels import wheels
from trim import word,equip
v2=True
stage='export'
D=H+.511; L=H-.511
def belt(x):
    if J==6:return 1.259-.032*x-.088*fade((x-1.67)/.841)
    if J==7:return 1.279-.014*x-.101*fade((x-1.751)/.76)+.043*fade((-x-1.08)/.26)
    if J==8:return 1.27-.014*x-.077*fade((x-1.64)/.72)+.101*fade((-x-1.024)/.309)
    return pick(1.166-.041*x-.109*fade((x-1.47)/.85)+.055*fade((-x-.96)/.58),
        1.246-.017*x-.056*fade((x-1.65)/.93),
        1.18-.058*x+.021*g(x,-1.45,.53)-.054*fade((x-1.6)/.85),
        1.257-.022*x-.068*fade((x-1.66)/.8),
        1.355-.014*x-.046*fade((x-1.75)/.82))
def width(x,z):
    h=belt(x)-z
    q=abs(x)-H
    end=fade((abs(x)-H-.29)/(.13+abs(F if x>0 else B)-H-.29))
    archrise=g(math.hypot(q/.511,(z-.346)/.602),1,.139)
    waist=fade((H+.06-abs(x))/.64)
    if I==1:
        shape=.086*g(q,0,.49)*g(h,.196,.265)-.037*g(h,.39,.148)+.023*g(z,.545+.128*fade(-x),.081)
    elif I==2:
        shape=.051*g(q,0,.67)*(.6+.42*g(h,.214,.19))+.013*g(h,.162,.039)-.013*g(h,.48,.22)+.014*g(z,.519,.047)
    elif I==3:
        shape=.119*g(x,-H,.67)*g(h,.155,.214)+.075*g(x,H,.47)*g(h,.164,.21)+waist*(.024*g(h,.151,.069)-.048*g(h,.38,.17)+.037*g(z,.53+.112*fade(.37-x),.074))
    elif I==4:
        shape=.065*g(q,0,.56)+.022*archrise-.021*g(h,.38,.19)+.015*g(h,.153,.044)+.019*g(z,.58,.097)
    else:
        shape=.035*g(q,0,.77)+.022*fade((.23-h)/.044)+.015*g(z,.587,.057)-.014*g(h,.36,.088)
    if J==6:shape=.048*g(q,0,.599)*g(h,.224,.29)+.019*g(h,.057,.032)-.019*g(h,.387,.177)+.018*g(z,.503,.055)
    if J==7:shape=.063*g(q,0,.528)+.023*g(h,.183,.068)-.021*g(h,.36,.134)+.018*g(z,.61,.059)
    if J==8:shape=.075*fade((.644-abs(q))/.21)*fade((h-.086)/.13)+.025*g(h,.113,.05)-.032*g(h,.417,.187)+.025*g(z,.584,.044)
    return car.sw+shape-pick(.065,.049,.085,.058,.041)*end-pick(.072,.055,.086,.048,.044)*exp(-max(0,h)/.062)-.032*fade((.55-z)/.22)+.022*archrise*fade(h/.16)
def sweep(x,v):
    t=sat((abs(x)-D)/(abs(F if x>0 else B)-D))
    return x+(-1 if x>0 else 1)*car.curve*abs(v)**pick(3.3,4.5,3.4,5,7)*t*t*(1.44-.44*t)
def side(x,z,s,d=0):return sweep(x,1),s*(width(x,z)+d),z
def low(x):
    q=abs(abs(x)-H)
    return .346+.135*fade((abs(x)-D)/.399)+(.602*sqrt(max(0,1-(q/.511)**2)) if q<.511 else 0)
def arch(c,a):
    x=c+.511*cos(a)
    return x,.346+.135*fade((abs(x)-D)/.399)+.602*sin(a)
def hood(x,v):
    t=(x-car.cowl)/(F-car.cowl)
    q=x-.132*v*v*(1-fade(1.47*t))
    a=abs(v)
    peak=pick(.033*g(a,.52,.108),.026*fade((.67-a)/.18),.032*g(a,.655-.21*t,.076)-.016*g(a,.29,.13),.038*fade((.69-a)/.09),.055*fade((.514-a)/.084))
    z=belt(q)+(.066*(1-v*v)+peak*(1-a**8)*sin(pi*t)**2)
    return sweep(q,v)-.031*fade((t-.83)/.17)*(1-a**5),v*width(q,belt(q)),z
def wall(e,v,h,d=0):
    x=F if e==1 else B
    z=mix(low(x),belt(x),h)
    a=abs(v)
    chin=(.032*g(h,.31,.144)-.041*exp(-h/.05)-.031*fade((h-.87)/.13))*(1-a**5)
    if e<0:chin-=.041*fade((.48-a)/.175)*fade((h-.32)/.065)*fade((.63-h)/.09)
    return sweep(x,v)+e*(d+chin),v*width(x,z),z+(.066 if e==1 else .059)*(1-v*v)*h
def screen(end,t,v):
    base=hood(car.cowl,v) if end==1 else wall(-1,v,1)
    front=end==1
    X=car.roofFront-.086*v*v if front else car.roofBack+.088*v*v
    top=(X,v*(car.roofY+(.018 if front else -.019)),car.roofZ-.064*v*v-(.014 if front else car.fall))
    bend=pick(.033,.026,.055,.032,.017)
    return mix(base[0],X,t)+end*bend*sin(pi*t),mix(base[1],top[1],t)+v*bend*sin(t*pi),mix(base[2],top[2],t)+bend*sin(t*pi)
def roof(u,v):
    a,b=screen(-1,1,v),screen(1,1,v)
    return mix(a[0],b[0],u),mix(a[1],b[1],u)+v*.026*sin(pi*u),mix(a[2],b[2],u)+pick(.069,.043,.08,.05,.028)*sin(pi*u)
def cab(u,t,s,d=0):
    a=screen(-1,t,s);b=screen(1,t,s)
    p=screen(-1,0,s);q=screen(1,0,s)
    k=mix(p[0],q[0],u)
    if k< -D:
        lo,hi=B,-D
        for _ in range(14):
            mid=(lo+hi)*.5
            if sweep(mid,1)<k:lo=mid
            else:hi=mid
        k=(lo+hi)/2
    w=(s*width(k,belt(k))-mix(p[1],q[1],u))*(1-t)+s*.026*t*sin(pi*u)
    h=(belt(k)-mix(p[2],q[2],u))*(1-t)+pick(.069,.043,.08,.05,.028)*t*sin(pi*u)
    return mix(a[0],b[0],u),mix(a[1],b[1],u)+w+s*d,mix(a[2],b[2],u)+h

def pane(n,p,lo,hi,mat='Glass'):
    # lofted flange and recessed glazing. p(horizontal 0..1, vertical 0..1, offset)
    rows=seq(0,1,12)
    def uv(u,t):return mix(lo(t),hi(t),u)
    def edge(u,t,d=0):return p(uv(u,t),t,d)
    grid(n,[[edge(u,t,-.009) for u in seq(0,1,18)] for t in rows],mat,out=lo.out)
    rim=[(u,0) for u in seq(0,1,24)[:-1]]+[(1,t) for t in rows[:-1]]+[(u,1) for u in seq(1,0,24)[:-1]]+[(0,t) for t in rows[:0:-1]]
    grid('Pinch weld',[[edge(u,t,d) for d in (-.023,.001)] for u,t in rim],'Seal',wrap=True)
    tube('Extruded gasket',[edge(u,t) for u,t in rim],.011,'Seal',8,True)
def coachwork():
    group('01 Quarter • door skins')
    xx=seq(B,-D,14)[:-1]+[arch(-H,a)[0] for a in seq(pi,0,48)]+seq(-L,L,67)[1:-1]+[arch(H,a)[0] for a in seq(pi,0,48)]+seq(D,F,14)[1:]
    for s in (-1,1):
        solid(grid('Quarter stamp',[[side(x,mix(low(x),belt(x),t),s) for t in seq(0,1,47)] for x in xx],'Paint',(0,s,0)),.006)
        for c in (-H,H):
            r=[arch(c,a) for a in seq(0,pi,48)]
            grid('Rolled arch',[[side(x,z,s,d) for d in (-.048,.004)] for x,z in r],'Seal')
            if v2:
                grid('Inner fender liner',[[ (sweep(x,1),s*mix(.471,width(x,z)-.018,t),z+.008+.021*(1-t)) for t in seq(0,1,4)] for x,z in r],'Tire',(0,0,-1))
                grid('Apron',[[ (sweep(x,1),s*.471,mix(.339,z+.029,t)) for t in (0,1)] for x,z in r],'Shadow',(0,s,0))
                grid('Flare edge',[[side(x+pick(.043,.024,.019,.067,.054)*cos(a)*t,z+pick(.043,.024,.019,.067,.054)*sin(a)*t,s,.014*(1-t)+.004) for t in (0,.7,1)] for (x,z),a in zip(r,seq(0,pi,48))],'Satin',(0,s,0))
            tube('Brow',[side(x,z,s,.002) for x,z in r],pick(.018,.012,.01,.027,.021),'Satin')
        for x0,x1 in [(B,-D),(-L,L),(D,F)]:
            grid('Sill',[[side(x,low(x)+h,s,d) for h,d in [(.112,.001),(.085,.013),(.023,.022),(-.019,.008),(-.027,-.1)]] for x in seq(x0,x1,30)],'Satin',(0,s,0))
        for x0,x1 in [(-H+.245,-H+.434),(-.19,-.176),(car.cowl-.14,L-.043)]:
            pts=[]
            for t in seq(0,1,36):
                x=mix(x0,x1,t)-.011*sin(t*pi)
                z=mix(belt(x),max(low(x1),.436),t)
                pts.append(side(x,z,s,.001))
            tube('Door shut',pts,.004,'Shadow')
    group('02 Bonnet')
    solid(grid('Power hood',[[hood(x,v) for v in seq(-1,1,70)] for x in seq(car.cowl,F,40)],'Paint',(0,0,1)),.009)
    for s in (-1,1):
        tube('Hood reveal',[hood(x,s*(.8+.064*(x-car.cowl))) for x in seq(car.cowl,F,40)],.004,'Shadow')
    group('03 Greenhouse')
    grid('Crown',[[roof(u,v) for v in seq(-1,1,36)] for u in seq(0,1,28)],('Piano' if I in (1,4) or J==6 else 'Paint'),(0,0,1))
    for s in (-1,1):
        for bottom,top in [(0,.092),(.91,1)]:
            grid('Cant rail',[[cab(u,t,s) for u in seq(0,1,72)] for t in seq(bottom,top,4)],'Paint',(0,s,0))
        # Uprights use offsets in physical metres to keep the B-post straight
        def U(i,t):
            a=screen(-1,t,1)[0];b=screen(1,t,1)[0]
            c=mix(-H+.225,pick(-1.018,-1.302,-.857,-1.232,-1.213),t)
            start=pick(.053+.16*t*t,.059+.011*t,.046+.031*t,.082+.036*t,.137+.021*t)
            return [0,min(start,(c-.153-a)/(b-a)),(c-.04-a)/(b-a),(c+.044-a)/(b-a),(-.261-a)/(b-a),(-.143-a)/(b-a),.976-.014*t,1][i]
        for i in (0,2,4,6):
            solid(grid(['D','C','B','A'][i//2]+' pillar',[[cab(mix(U(i,t),U(i+1,t),u),t,s) for u in seq(0,1,5)] for t in seq(.092,.91,14)],'Paint' if (i==6 and I in (2,3,4)) or (i==0 and I in (2,4,5)) else 'Piano',(0,s,0)),.038)
        for i in (1,3,5):
            T=lambda t:mix(.092,.91,t)
            left=lambda t:U(i,T(t));left.out=(0,s,0)
            pane('Side light',lambda u,t,d:cab(u,T(t),s,d),left,lambda t:U(i+1,T(t)))
        tube('Daylight blade',[cab(u,.076,s,.004) for u in seq(.08,.983,58)],.009,'Alloy')
        tube('Drip rail',[cab(u,.955,s,.001) for u in seq(0,1,44)],.007,'Seal')
    for end in (-1,1):
        for a,b in [(0,.066),(.925,1)]:
            grid('Roof header',[[screen(end,t,v) for v in seq(-1,1,40)] for t in seq(a,b,5)],'Paint',(end,0,1))
        for s in (-1,1):
            solid(grid('Screen frame',[[screen(end,t,v*s) for v in seq(.938,1,5)] for t in seq(.066,.925,20)],'Paint',(end,0,1)),.018)
        def P(v,t,d):
            x,y,z=screen(end,mix(.066,.925,t),v)
            return x+end*d,y,z
        left=lambda t:-.938;left.out=(end,0,1)
        pane('Sweep glass',P,left,lambda t:.938)

def pack():
    group('09 Equipment')
    # Adjust driver eye point, head restraints, mirrors and glazing for each cowl.
    for obj in list(next(c for c in bpy.data.collections if c.name.startswith('10 Cabin')).objects):
        off=pick(-.048,.049,-.096,.037,.075)
        if not obj.name.startswith(('Parcel','Inner')):obj.location.z+=off
        if obj.name.startswith('Rear view') or obj.name.startswith('Stem'):obj.location.x+=car.roofFront-.332
    for ob in list(next(c for c in bpy.data.collections if c.name.startswith('06 Brightwork')).objects):
        if ob.name.startswith(('Mirror','Repeater','Surround')):
            ob.location.x+=car.cowl-1.11;ob.location.z+=belt(.77)-1.183;ob.location.y+=(car.sw-.944)*(1 if (ob.location.y or ob.data.vertices[0].co.y)>0 else -1)
    if J>=6:
        from signature import tailoring
        tailoring(sys.modules[__name__])
        return
    for s in (-1,1):
        if I in (2,4,5):
            box('Running board',(0,s*(car.sw-.008),.363),((L-.043)*2,.161,.068),'Satin',.023)
            for j in range(3):
                tube('Grip rib',[(x,s*(car.sw+j*.024),.399) for x in (-L+.08,L-.08)],.006,'Bash',6)
        if I==1:
            tube('Kick-up bright blade',[cab(.067+.067*t,.093+.746*t,s,.014) for t in seq(0,1,17)],.014,'Alloy')
            for j in range(3):
                x=.644+j*.052
                tube('Fin',[side(x+.045*t,.855+.11*t,s,.009) for t in seq(0,1,7)],.012,'Piano')
        if I==2:
            for m,d in [('Gunmetal',.006),('Alloy',.015)]:
                tube('Sill spear',[side(x,belt(x)-.175,s,d) for x in seq(-H-.32,H+.342,97)],.006,m)
            for h in [.851,.932]:
                tube('Fender fin',[side(x,h,s,.014) for x in seq(.77,.997,11)],.013,'Gunmetal')
        if I==3:
            grid('Flank port',[[side(.666+.199*u+.048*t,.675+.234*t,s,.009) for u in seq(0,1,7)] for t in seq(0,1,12)],'Piano',(0,s,0))
            for z in seq(.707,.875,4):
                tube('Port vane',[side(x+.199*(z-.67),z,s,.018) for x in seq(.68,.845,5)],.008,'Gunmetal')
            solid(grid('Ducktail',[[ (x+.018-.152*t,y,z-.006+t*(.03+.054*v*v)) for t in seq(0,1,6)] for v in seq(0,1,24) for x,y,z in [wall(-1,s*v,.99)]],'Paint',(0,0,1)),.017)
            tube('Lip',[(x-.131,y,z+.024+.054*v*v) for v in seq(0,1,15) for x,y,z in [wall(-1,s*v,.99)]],.022,'Piano')
            for y in (.463,.605):
                cylinder('Outlet join',(B+.206,y*s,.477),(B+.006,y*s,.424),.048,'Gunmetal')
                cylinder('Outlet rim',(B-.055,y*s,.426),(B-.07,y*s,.426),.059,'Alloy',32)
                cylinder('Twin outlet',(B+.126,y*s,.413),(B-.066,y*s,.426),.055,'Alloy',26)
                cylinder('Outlet insert',(B-.065,y*s,.426),(B-.074,y*s,.426),.049,'Shadow',26)
        if I in (4,5):
            for c in (-H,H):
                for t in seq(.23,pi-.23,8):
                    x,z=arch(c,t);x+=.037*cos(t);z+=.037*sin(t)
                    a=side(x,z,s,.01);b=side(x,z,s,.021)
                    cylinder('Flare fastener',a,b,.011,'Gunmetal',6)
            tube('Brush bar',[(F+.073,s*.91,.592),(F+.074,s*.895,.773),(F+.06,s*.487,.836),(F+.086,s*.427,1.078),(F+.086,0,1.078)],.033,'Gunmetal',10)
            tube('Bar return',[(F+.073,s*.91,.592),(F+.053,s*.91,.551),(F-.18,s*.796,.531),(F-.287,s*.684,.529)],.031,'Gunmetal',12)
            box('Crash bracket',(F-.132,s*.789,.53),(.149,.121,.092),'Satin',.015)
            cylinder('Stay',(F-.041,s*.42,.58),(F+.079,s*.42,1.07),.026,'Satin')
            for a in range(4):
                x=F+.086
                y=s*(.054+a*.095)
                box('Aux LED',(x,y,1.063),(.057,.087,.055),'Piano',.009)
                box('Lens',(x+.03,y,1.065),(.007,.069,.031),'Optic',.003)
        if I==5:
            for k in range(2):
                tube('Belt armour',[side(x,belt(x)-.243-.022*k,s,.013) for x in seq(-H-.42,H+.42,83)],.012,'Gunmetal')
            for x in (-H+.373,-.07,.856):
                for z in (.658,1.099):
                    box('External hinge',side(x,z,s,.014),(.112,.044,.056),'Gunmetal',.01)
            for u in (.048,.097):
                tube('D pillar cage',[cab(u,t,s,.025) for t in seq(.11,.88,22)],.021,'Satin')
    if I in (2,4,5):
        for u in (.16,.779):
            x,_,z=roof(u,0)
            for s in (-1,1):
                xx,y,h=roof(u,.881*s)
                cylinder('Crossbar foot',(xx,y,h),(x,y,z+.083),.03,'Gunmetal')
            box('Crossbar',(x,0,z+.078),(.083,1.559,.043),'Satin',.016)
    if I==2:
        for s in (-1,1):
            box('Third row',(-1.827,.395*s,1.249),(.151,.536,.377),'Hide',.065,(0,-.145,0))
            box('Head pad',(-1.857,.395*s,1.48),(.119,.278,.147),'Hide',.043)
    if I==4:
        # Swing carrier, rotary bearings and two ski pairs, deliberately outboard of the number plate
        z=.739
        for x in (.395,.619):
            cylinder('Hinge boss',(B-.057,x,.596),(B-.057,x,.895),.047,'Gunmetal')
            cylinder('Hinge link',(B+.2,x,z),(B-.207,x,z),.031,'Satin')
        for x in (.227,.68):cylinder('Swing spine',(B-.17,x,.77),(B-.17,x,1.455),.022,'Satin')
        for h in (.79,1.427):box('Padded rack',(B-.164,.462,h),(.074,.632,.072),'Piano',.023)
        box('Carrier plate',(B-.295,.282,.619),(.026,.411,.114),'Piano',.008)
        box('Carrier insert',(B-.312,.282,.619),(.014,.381,.097),'Bash',.005)
        for y in (.113,.448):cylinder('Plate stud',(B-.326,y,.619),(B-.316,y,.619),.008,'Gunmetal',6)
        for i in range(4):
            y=.224+i*.155
            path=[(B-.223-.108*fade((t-.85)/.15),y,.401+1.61*t) for t in seq(0,1,24)]
            grid('Ski',[[ (x-d,yy+v,z) for d,v in [(0,-.054),(.014,-.054),(.014,.054),(0,.054)]] for x,yy,z in path],'Signal' if i%2==0 else 'Gunmetal',ring=True,sm=False)
            for h in (1.092,1.336):box('Lock',(B-.253,y,h),(.078,.101,.124),'Satin',.016)
            box('Binding strip',(B-.251,y,.795),(.042,.128,.042),'Bash',.009)
    if I==5:
        box('Roof basket',(-.817,0,2.026),(2.177,1.496,.082),'Gunmetal',.029)
        for y in [-.69,.69]:
            tube('Basket rails',[(-1.884,y,2.04),(-1.774,y,2.164),(.155,y,2.164),(.225,y,2.04)],.023,'Satin')
        for x in (-1.388,-.367):
            box('Transit case',(x,0,2.159),(.863,1.214,.214),'Satin',.036)
            for y in seq(-.484,.484,7):box('Ridge',(x,y,2.268),(.743,.05,.024),'Gunmetal',.01)
            for s in (-1,1):
                for i in (-.29,.29):box('Case latch',(x+i,s*.607,2.172),(.082,.023,.085),'Bash',.008)
def build():
    import faces
    coachwork();faces.fascia(sys.modules[__name__]);wheels()
    group('05 Platform')
    box('Tub',((F+B)/2,0,.61),(F-B-.46,.858,.54),'Shadow',.044)
    box('Sill structure',(0,0,.511),(2*L-.068,1.69,.301),'Seal',.033)
    box('Floorpan',((F+B)/2,0,.998),(F-B-.492,1.61,.044),'Seal',.018)
    for s in (-1,1):
        for e in (-1,1):
            end=F if e==1 else B
            grid('Bumper return',[[side(x,mix(low(x),belt(x),h),s,.006) for h in seq(0,pick(.257,.264,.242,.314,.366)*fade((abs(x)-D)/(abs(end)-D)),7)] for x in seq(e*D,end,18)],'Gunmetal' if I==5 else 'Satin',(0,s,0))
    equip(sys.modules[__name__])
if __name__=='__main__':build()
