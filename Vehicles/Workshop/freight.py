"""Three different prime movers and articulated trailers. All distances in metres."""
import common as C
from common import *
from wheels import pivots,king
from trim import word
def tractor(A):
    A.frame()
    cabover=J!=12
    high=J==13
    front=F-.087 if cabover else 1.312
    aft=front-(2.129 if high else 1.803)
    width=1.119 if cabover else 1.004
    mid=(aft+front)*.5
    h=car.roofZ
    belt=2.032 if high else (1.949 if cabover else 1.779)
    A.cabin(aft,front,width,belt,h-(.622 if high else .133),.238 if high else .171,.062,True)
    group('02 Tractor • coach')
    box('Fire wall',(mid,0,(belt+1.245)*.5),(front-aft,2*width,belt-1.197),'Paint',.09)
    box('Bulkhead',(aft+.014,0,belt-.239),(.118,width*1.97,.58),'Paint',.044)
    if high:
        def crown(t,v):
            return mix(aft+.015,front-.235,t),v*(width-.052-.04*t),h-.058*v*v-.476*t**3
        solid(grid('Aerocab',[[crown(t,v) for v in seq(-1,1,36)] for t in seq(0,1,32)],'Paint',(0,0,1)),.062)
        for s in (-1,1):
            grid('Cab fairings',[[(x,y,mix(h-.651,z,t)) for t in seq(0,1,6)] for u in seq(0,1,21) for x,y,z in [crown(u,s)]],'Paint',(0,s,0))
            for j in range(3):box('Vent',(aft+.372,s*(width-.045),h-.514+.054*j),(.425,.044,.019),'Gunmetal',.006)
        grid('Back cap',[[ (x,y,mix(belt,z,t)) for t in seq(0,1,5)] for v in seq(-1,1,21) for x,y,z in [crown(0,v)]],'Paint',(-1,0,0))
    if not cabover:
        box('Engine block',((F+front)/2,0,1.208),(F-front,1.24,.816),'Paint',.079)
        def bonnet(t,v):
            return mix(front-.053,F,t),v*(.702-.079*t),1.776-.141*t-.064*v*v+.021*g(abs(v),.699,.109)
        solid(grid('Bonnet',[ [bonnet(t,v) for v in seq(-1,1,34)] for t in seq(0,1,36)],'Paint',(0,0,1)),.049)
        for s in (-1,1):
            grid('Bonnet cheeks',[[(x,y,mix(1.16,z,u)) for u in seq(0,1,7)] for t in seq(0,1,24) for x,y,z in [bonnet(t,s)]],'Paint',(0,s,0))
            for j in range(6):
                t=.167+.091*j;x,y,z=bonnet(t,s)
                box('Louvre',(x,y,z-.149),(.092,.046,.184),'Satin',.019,(0,.246,0))
                tube('Cooling fin',[(x+.04,y+s*.025,z-.094),(x,y+s*.026,z-.211)],.007,'Alloy')
            box('Headlamp wing',(F-.447,s*.911,1.234),(.857,.603,.136),'Paint',.041)
            box('Engine side valance',(F-.094,s*.881,1.011),(.197,.514,.493),'Paint',.048)
    group('03 Chassis • tanks and air')
    for s in (-1,1):
        A.arch(H,s,1.217,.689,.509,1.197,.091)
        A.arch(-H,s,1.209,.627,.484,1.184,.046)
        box('Spray guard',(-H-.685,s*.955,.555),(.036,.528,.664),'Seal',.008)
        for x in [-H-.51,-H+.49]:box('Arch stay',(x,s*.712,.962),(.069,.649,.075),'Gunmetal',.016)
        box('Long range tank',(-.582,s*.786,.74),(.964,.619,.574),'Alloy' if J!=12 else 'Gunmetal',.105)
        for x in (-.913,-.291):box('Tank strap',(x,s*.79,.742),(.064,.642,.591),'Satin',.025)
        cylinder('Filler',(-.605,s*.912,1.00),(-.605,s*.912,1.058),.071,'Piano')
        for j in range(3):
            x=H-.972-.048*j if cabover else .486
            box('Stair',(x,s*(1.017-.038*j),.5+.26*j),(.551,.291,.079),'Gunmetal',.016)
            for k in range(9):box('Stair grip',(x-.227+k*.056,s*(1.018-.038*j),.539+.26*j),(.018,.226,.015),'Alloy')
        cylinder('Post',(x-.214,s*.933,.49),(x-.214,s*.933,1.31),.036,'Satin')
        box('Door pull',(aft+.312,s*(width+.011),belt-.17),(.231,.046,.073),'Satin',.016)
        for x in [aft+.161,front-.148]:tube('Door gap',[(x,s*(width+.002),z) for z in [1.335,belt-.05]],.006,'Seal')
        for j,m in enumerate(['Signal','Satin' if J!=11 else 'Glass']):
            if not high:box('Livery',(mid,s*(width+.006),belt-.412+j*.105),(front-aft-.106,.016,.083),'Signal' if not j else 'Gunmetal',.006)
        if J==12 or s==-1:
            x=aft-.155;y=.864*s
            cylinder('Stack',(x,y,.733),(x,y,h+.141),.081,'Gunmetal',28)
            cylinder('Heat shield',(x,y,1.172),(x,y,2.482),.131,'Bash',32)
            for z in seq(1.242,2.406,10):cylinder('Slit',(x,y,z),(x,y,z+.032),.134,'Satin',28)
            cylinder('Rim',(x,y,h+.09),(x,y,h+.151),.086,'Alloy')
            cylinder('Core',(x,y,h+.149),(x,y,h+.156),.071,'Shadow')
        for k in range(2):
            box('Rear light',(B,s*(.615+.167*k),.779),(.094,.141,.098),'Red' if not k else 'Signal',.013)
    cylinder('Fifth wheel',(king,0,.925),(king,0,1.126),.308,'Satin',34)
    cylinder('Saddle',(king,0,1.126),(king,0,1.231),.417,'Gunmetal',42)
    box('Rear member',(B+.072,0,.771),(.148,1.821,.157),'Gunmetal',.037)
    group('04 Lamps • radiator')
    box('Rad core',(F-.081,0,1.198),(.19,1.331,.924 if high else .806),'Piano',.041)
    top=1.648 if high else 1.571
    for i,z in enumerate(seq(.862,top,7)):
        box('Intake rib',(F+.028,0,z),(.061,1.293,.048 if high else .056),'Gunmetal' if high else 'Paint',.009)
        if i%2==0:box('Rib lip',(F+.059,0,z+.013),(.011,1.25,.009),'Alloy',.002)
    A.hatch('Cooling frame',(F+.049,0,(top+.864)/2),.656,(top-.762)/2,.239,'Alloy' if high else 'Satin',.024)
    box('Bumper',(F+.016,0,.641),(.226,2.364,.286),'Paint' if high else 'Gunmetal',.05)
    box('Lower valance',(F-.052,0,.467),(.239,1.72,.145),'Satin',.025)
    A.plate(1,F+.14,0,.642)
    word(car.model.split('_')[0].upper(),1,F+.071,1.314,.092,.122,.009,'Alloy')
    for s in (-1,1):
        box('Lamp pod',(F-.054,s*.913,.986),(.232,.51,.443),'Paint',.062)
        box('Lights',(F+.057,s*.902,1.01),(.036,.46,.213),'Piano',.028)
        for y in [.802,.988]:A.lamp(F+.074,y*s,1.012,.082)
        box('Indicator',(F+.079,s*.912,.871),(.024,.332,.037),'Signal',.009)
        box('Lower fog',(F+.131,s*.887,.624),(.017,.302,.073),'Optic',.006)
        if not high:
            tube('Crash hoop',[(F+.089,s*.951,.593),(F+.217,s*.797,.732),(F+.206,s*.684,1.187),(F+.187,s*.551,1.256),(F+.187,0,1.256)],.045,'Alloy' if J==12 else 'Gunmetal',12)
            tube('Stay',[(F+.113,s*.359,.71),(F+.192,s*.359,1.257)],.034,'Gunmetal')
    z=h-.56 if high else h-.094
    box('Visor',(front-.171,0,z),(.465,2.249,.086),'Satin',.039,(0,.131,0))
    for y in seq(-.977,.977,6):box('Marker',(front+.062,y,z-.021),(.067,.099,.059),'Signal',.015)
    if not high:
        for y in (-.732,.732):
            cylinder('Beacon',(mid,y,h-.11),(mid,y,h+.093),.095,'Signal')
            cylinder('Beacon collar',(mid,y,h-.116),(mid,y,h-.042),.112,'Satin')
        for i in range(4):A.lamp(front-.217,-.39+i*.26,h+.006,.091)
        box('Light bar',(front-.351,0,h+.002),(.15,1.206,.146),'Satin',.031)
    trailer(A)

def trailer(A):
    C.bone='Trailer';group('30 Fifth wheel • semitrailer')
    f=king+.881;b=king-7.768;mid=(b+f)/2;length=f-b
    box('Bridge',(mid,0,1.361),(length,2.423,.179),'Satin',.031)
    cylinder('King pin',(king,0,1.096),(king,0,1.297),.117,'Gunmetal')
    for s in [-1,1]:
        box('Trailer rail',(king-4.254,s*.427,1.132),(6.911,.171,.306),'Gunmetal',.014)
        box('Reflective rail',(mid,s*1.213,1.412),(length,.031,.099),'Bash',.008)
        for x in seq(b+.164,f-.21,18):
            box('Reflex',(x,s*1.232,1.401),(.223,.012,.043),'Signal' if J!=13 else 'Red',.005)
        for j in range(3):
            x=king-4.34-j*1.18
            cylinder('Axle',(x,0,.483),(x,s*.756,.483),.082,'Gunmetal')
            cylinder('Air ride',(x,s*.474,.481),(x,s*.474,1.138),.127,'Satin')
            box('Mud flap',(x-.557,s*.926,.504),(.034,.526,.614),'Seal',.009)
        x=king-2.207
        box('Jack',(x,s*.936,1.008),(.131,.149,.633),'Gunmetal',.014)
        box('Landing gear',(x,s*.936,.671),(.102,.116,.363),'Alloy',.014)
        box('Foot',(x,s*.936,.496),(.255,.231,.051),'Satin',.015)
        for j in range(2):box('Side guard',(king-2.526,s*1.096,.723+j*.172),(2.214,.061,.098),'Bash',.011)
        tube('Side strut',[(king-3.41,s*1.07,.712),(king-3.41,s*.981,1.316)],.043,'Satin')
        for j in range(3):box('Tail light',(b-.029,s*(.591+.196*j),1.261),(.121,.154,.106),'Optic' if j==1 else 'Red',.019)
        box('Underrun strut',(b+.181,s*.656,.921),(.124,.108,.791),'Gunmetal',.014)
    box('Underrun device',(b+.051,0,.537),(.223,2.292,.166),'Bash',.023)
    A.plate(-1,b-.036,0,1.275)
    if J==11:
        for y in seq(-1.126,1.126,15):box('Deck plank',(mid,y,1.489),(length,.144,.099),'Hide',.008)
        for s in (-1,1):
            for j in range(11):
                x=b+.294+j*.789
                tube('D ring',[(x-.05,s*1.204,1.48),(x-.071,s*1.253,1.566),(x+.071,s*1.253,1.566),(x+.05,s*1.204,1.48)],.014,'Gunmetal')
            box('Bulkhead post',(f-.121,s*1.161,2.223),(.133,.108,1.53),'Satin',.023)
            for j in range(2):box('Tool case',(f-.62-j*.873,s*.767,1.739),(.801,.61,.399),'Gunmetal',.023)
        for z in seq(1.624,2.928,6):box('Headboard',(f-.096,0,z),(.083,2.384,.144),'Paint',.014)
        for y in (-.828,.828):
            box('Ramp',(b+.185,y,1.846),(.141,.568,.929),'Satin',.014,(0,.224,0))
            for z in seq(1.559,2.247,6):box('Traction bar',(b+.038+.225*(z-1.559),y,z),(.044,.541,.051),'Alloy',.005)
    if J==12:
        def drum(x,y,z):
            return x,1.134*y,2.426+.913*z
        profile=[(b+.106+.322*(1-cos(t)),sin(t)) for t in seq(.004,pi/2,13)]
        profile+= [(b+.429+i*(length-.859)/20,1) for i in range(1,20)]
        profile+= [(f-.106-.322*(1-cos(t)),sin(t)) for t in seq(pi/2,.004,13)]
        grid('Barrel',[[drum(x,r*cos(t),r*sin(t)) for t in seq(0,2*pi,64)[:-1]] for x,r in profile],'Bash',ring=True,out=(0,0,1))
        for x in seq(b+.664,f-.664,6):
            tube('Band',[drum(x,1.008*cos(a),1.008*sin(a)) for a in seq(0,2*pi,52)[:-1]],.033,'Gunmetal',9,True)
            box('Cradle',(x,0,1.556),(.155,1.714,.197),'Satin',.021)
        for s in [-1,1]:
            for z,m in [(2.43,'Paint'),(2.31,'Signal')]:box('Tank stripe',(mid,s*1.139,z),(length-.849,.02,.084),'Paint' if z>2.4 else m,.008)
            tube('Walkway rail',[(b+.539,s*.33,3.324),(b+.539,s*.33,3.71),(f-.476,s*.33,3.71),(f-.476,s*.33,3.34)],.019,'Alloy')
            tube('Ladder upright',[(b-.094,s*.283,1.274),(b-.094,s*.283,3.39),(b+.549,s*.283,3.493)],.026,'Gunmetal')
        for z in seq(1.401,3.286,8):cylinder('Ladder rung',(b-.101,-.281,z),(b-.101,.281,z),.023,'Alloy')
        for x in [mid-1.468,mid+1.468]:
            cylinder('Manifold',(x,0,3.218),(x,0,3.455),.249,'Gunmetal')
            cylinder('Hatch',(x,0,3.443),(x,0,3.491),.281,'Paint')
    if J==13:
        def bath(x,t,s):return x,s*(.869+.364*t),1.478+1.628*t
        box('Dump floor',(mid,0,1.531),(length,1.87,.147),'Gunmetal',.031)
        for s in [-1,1]:
            solid(grid('Dump side',[[bath(x,t,s) for x in seq(b,f,10)] for t in seq(0,1,8)],'Paint',(0,s,0)),.055)
            for x in seq(b+.062,f-.062,10):
                box('Stiffener',(x,s*1.074,2.273),(.107,.097,1.643),'Bash',.012,(-s*.226,0,0))
            box('Cap',(mid,s*1.219,3.091),(length,.138,.139),'Paint',.016)
            cylinder('Body pivot',(b+.36,s*.811,1.487),(b+.36,s*1.227,1.487),.097,'Gunmetal')
        for x in (b,f):
            solid(grid('Tip gate',[[(x,v*(.87+.364*t),1.478+1.628*t) for v in seq(-1,1,9)] for t in seq(0,1,7)],'Paint',(-1,0,0)),.066)
            for y in seq(-.847,.847,4):box('Gate channel',(x-.036,y,2.264),(.087,.106,1.442),'Gunmetal',.013)
        rng=random.Random(457)
        grid('Ballast',[[(x,y,2.764+.197*cos(y*1.81)+rng.uniform(-.069,.066)) for y in seq(-1.081,1.081,25)] for x in seq(b+.07,f-.084,88)],'Gunmetal',(0,0,1),sm=False)
        for mat in ['Bash','Gunmetal','Satin']:
            vv=[];ff=[]
            for j in range(370):
                x=rng.uniform(b+.17,f-.169);y=rng.uniform(-1.011,1.011);z=2.755+.197*cos(y*1.81)+rng.uniform(-.039,.07);size=rng.uniform(.049,.137);k=len(vv)
                for i in range(6):
                    t=i*pi/3+j
                    vv.append((x+size*cos(t),y+size*sin(t),z+rng.uniform(-.04,.04)))
                vv.extend([(x+.033,y,z+size),(x,y,z-size)])
                for i in range(6):ff.extend([(k+i,k+(i+1)%6,k+6),(k+(i+1)%6,k+i,k+7)])
            mesh('Broken stone',vv,ff,mat)
    for n,(x,y,z) in pivots.items():
        if not n.startswith('Wheel_T'):continue
        C.bone=n;group('32 '+n);s=1 if y>0 else -1
        ring('Transport tyre',(x,y,z),[(-.145,.276),(-.16,.367),(-.149,.429),(-.119,.477),(.119,.477),(.152,.431),(.166,.369),(.149,.277)],'Tire',56)
        for d in [-.098,-.044,.011,.072]:ring('Tread',(x,y,z),[(d-.019,.47),(d-.018,.483),(d+.018,.483),(d+.021,.47)],'Tire',52)
        ring('Rim',(x,y,z),[(d*s,r) for d,r in [(-.144,.284),(.164,.281),(.181,.261),(.129,.235),(.074,.193),(.051,.133),(.059,.012),(-.132,.012)]],'Alloy',42)
        def lug(a,b,r,m,rad=0,t=0):cylinder('Hub',(x+rad*cos(t),y+s*a,z+rad*sin(t)),(x+rad*cos(t),y+s*b,z+rad*sin(t)),r,m,10)
        lug(.024,.16,.091,'Gunmetal')
        for j in range(10):
            lug(.056,.091,.015,'Satin',.111,j*pi/5)
            lug(.073,.109,.03,'Shadow',.19,j*pi/5+.157)
    C.bone='root'
