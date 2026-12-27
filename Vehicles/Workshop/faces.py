"""Functional pockets, stamped bumpers and optical modules for the five noses and tailgates."""
from common import *
from trim import word
def face(A,e,s):
    front=e==1
    def P(u,t,d=0):return A.wall(e,s*u,t,d)
    def fill(n,u,v,h,k,m,d=0,rows=6,cols=13):
        grid(n,[[P(a,b,d) for a in seq(u,v,cols)] for b in seq(h,k,rows)],m,(e,0,0))
    def line(n,uv,m,r=.008,d=.01):
        pts=[]
        for a,b in zip(uv,uv[1:]):
            for t in seq(0,1,9)[:-1]:pts.append(P(mix(a[0],b[0],t),mix(a[1],b[1],t),d))
        tube(n,pts+[P(*uv[-1],d)],r,m,7)
    def recess(u,v,h,k,depth,lens=False):
        fill('Inset',u,v,h,k,'Shadow',-depth)
        for t in (h,k):
            grid('Reveal',[[P(a,t,z) for z in (-depth,.001)] for a in seq(u,v,17)],'Gunmetal')
        for a in (u,v):
            grid('Reveal',[[P(a,t,z) for z in (-depth,.001)] for t in seq(h,k,7)],'Satin')
        if lens:fill('Optical cover',u,v,h,k,'Lens',.004)
    def projector(u,z,w,h,form=1):
        def Q(a,r,depth):
            def power(v):return math.copysign(abs(v)**form,v)
            return P(u+r*w*power(cos(a)),z+r*h*power(sin(a)),depth)
        for mat,pr in [('Gunmetal',[(1,-.081),(1,-.028),(.89,-.018)]),('Alloy',[(.91,-.019),(.865,-.013),(.797,-.017)]),('Piano',[(.8,-.031),(.77,-.02),(.565,-.025)]),('Glass',[(.64,-.028),(.53,-.014),(.31,-.009),(.003,-.008)])]:
            grid('Projector',[[Q(a,r,t) for r,t in pr] for a in seq(0,2*pi,30)[:-1]],mat,wrap=True,out=(e,0,0))
        tube('Iris',[Q(a,.47,-.006) for a in seq(.36,2.51,10)],.003,'Optic',6)
    # Analytic body openings. Centre grille and lamp apertures never have paint behind their lenses.
    edge=pick(.429,.508,.461,.464,.542)
    l=pick(.526,.582,.724,.53,.605) if front else pick(.382,.621,.693,.516,.552)
    top=pick(.944,.928,.932,.933,.906) if front else pick(.928,.86,.84,.934,.884)
    a=edge+.018 if front else pick(.746,.441,.001,.646,.547)
    b=.962;lower=pick(.257,.264,.242,.314,.366)
    bumper='Satin' if I!=5 else 'Gunmetal'
    fill('Bumper',0,1,0,lower,bumper)
    fill('Upper land',0,1,top,1,'Paint')
    fill('Corner',b,1,l,top,'Paint')
    recess(a,b,l,top,.089,True)
    line('Panel cut',[(0,.997),(.83,.997),(1,.996)],'Seal',.004,.002)
    line('Lower seam',[(0,lower),(1,lower)],'Seal',.005,.002)
    if front:
        gh=pick(.89,.93,.736,.916,.907)
        gh=min(gh,top)
        if gh<top:fill('Bonnet land',0,edge,gh,top,'Paint')
        fill('Bridge',edge,a,l,top,'Paint')
        recess(0,edge,lower,gh,.058)
        fill('Cheek',edge,1,lower,l,'Paint')
        if J>=6:
            from signature import head
            head(P,line,projector,edge,gh,lower)
        elif I==1:
            for h in seq(lower+.041,gh-.038,6):line('Blade',[(0,h),(.421,h)],'Gunmetal',.012,-.015)
            projector(.684,.742,.146,.179)
            tube('Halo',[P(.684+.131*cos(t),.742+.157*sin(t),-.006) for t in seq(-2.86,2.86,38)],.011,'Optic')
            line('Stack',[(.89,.574),(.89,.899)],'Optic',.014,-.013)
            line('Indicator',[(.493,.552),(.666,.552)],'Signal',.007,-.015)
            line('Bezel',[(0,gh),(.425,gh),(.43,lower),(0,lower)],'Satin',.018)
        if I==2 and J<6:
            for h in seq(.319,.886,6):
                line('Spar',[(0,h),(.499,h)],'Alloy',.011,-.009)
                line('Strake',[(0,h-.022),(.499,h-.022)],'Gunmetal',.009,-.012)
            for u in [.628,.807]:
                projector(u,.728,.084,.095,.48)
            for h in (.856,.893):line('Horizon',[(.536,h),(.922,h)],'Optic',.007,-.012)
            line('Lower hook',[(.551,.614),(.915,.614),(.94,.799)],'Optic',.007,-.012)
            line('Chrome frame',[(0,gh),(.504,gh),(.504,.303),(.455,lower),(0,lower)],'Alloy',.016)
        if I==3 and J<6:
            for i,u in enumerate(seq(.023,.439,10)):
                line('Slash',[(u-.021,lower+.027),(u,gh-.019)],'Gunmetal',.009,-.016)
            for z in seq(.302,.69,6):line('Web',[(0,z),(.45,z)],'Gunmetal',.004,-.032)
            line('Mouth',[(0,gh),(.454,gh),(.454,.279),(0,lower)],'Piano',.015)
            for j,u in enumerate((.563,.698,.832)):projector(u,.798+j*.013,.057,.059,.49)
            line('Spear',[(.482,.871),(.94,.914),(.877,.756),(.764,.752)],'Optic',.008,-.004)
            line('Turn',[(.52,.747),(.682,.747)],'Signal',.004,-.006)
        if I==4 and J<6:
            for u in seq(.038,.445,6):
                line('Raised fin',[(u,.344),(u,.897)],'Satin',.022,-.012)
                line('Lip',[(u,.344),(u,.897)],'Alloy',.005,.008)
            for i,u in enumerate((.603,.817)):
                projector(u,.727,.097,.118)
                tube('Snow ring',[P(u+.09*cos(t),.727+.11*sin(t),-.006) for t in seq(0,2*pi,31)],.007,'Optic')
            line('Amber blade',[(.516,.88),(.927,.88)],'Signal',.01,-.014)
            line('Perimeter',[(0,gh),(edge,gh),(edge,lower),(0,lower)],'Satin',.023)
        if I==5 and J<6:
            for h in seq(.417,.856,5):
                line('Ballistic louvre',[(0,h),(edge,h)],'Satin',.023,-.008)
                line('Leading edge',[(0,h+.014),(edge,h+.014)],'Gunmetal',.009,.008)
            for u in (.678,.838):
                for h in (.694,.827):projector(u,h,.068,.055,.36)
            line('Corner light',[(.572,.873),(.572,.643),(.945,.643)],'Optic',.009,-.005)
            line('Armour surround',[(0,gh),(edge,gh),(edge,lower),(0,lower)],'Gunmetal',.025)
        # Radiator exit with sloped outer blades
        lo=lower+.04;hi=l-.033
        r=pick(.64,.63,.563,.619,.696)
        grid('Intake',[[P(mix(r+.078*t,.92-.034*t,u),mix(lo,hi,t),.009) for u in seq(0,1,12)] for t in seq(0,1,8)],'Shadow',(1,0,0))
        for t in seq(.14,.86,3):
            line('Louvre',[(r+.078*t,mix(lo,hi,t)),(.913-.034*t,mix(lo,hi,t))],'Gunmetal',.008,.014)
        line('Accent',[(r,lo),(r+.078,hi),(.89,hi)],'Alloy' if I in (1,2) else 'Piano',.01,.017)
    else:
        fill('Liftgate',0,1,lower,l,'Paint',0,25,38)
        fill('Liftgate crest',0,a,l,top,'Paint',0,16,24)
        if J>=6:
            from signature import tail
            tail(P,line,a,l,top)
        elif I==1:
            line('Vertical loop',[(.789,.423),(.917,.423),(.917,.875),(.78,.875),(.78,.578)],'Red',.017,-.016)
            for h in seq(.49,.79,6):line('Flute',[(.821,h),(.882,h+.018)],'Red',.008,-.024)
            line('Reversing LED',[(.788,.459),(.88,.459)],'Optic',.007,-.009)
        if I==2 and J<6:
            for h in [.657,.809]:line('Split bar',[(.46,h),(.937,h)],'Red',.013,-.014)
            for u in seq(.565,.915,12):line('Smoked crystal',[(u,.695),(u,.772)],'Red',.007,-.019)
            line('Split gate',[(0,.388),(.689,.388),(.797,.422)],'Seal',.004,.003)
            line('Gate trim',[(0,.399),(.69,.399)],'Alloy',.006,.006)
        if I==3 and J<6:
            line('Continuous tail',[(0,.755),(.578,.755),(.928,.816),(.865,.713),(.687,.713)],'Red',.011,-.012)
            for u in seq(.587,.833,8):line('Hot fin',[(u,.721),(u+.035,.758)],'Red',.004,-.009)
        if I==4 and J<6:
            for h in (.552,.782):
                line('Ice cell',[(.7,h),(.918,h),(.918,h+.114),(.7,h+.114),(.7,h)],'Red',.013,-.011)
            line('Ice connector',[(.678,.542),(.678,.911)],'Red',.009,-.006)
            line('Reverse blade',[(.715,.713),(.896,.713)],'Optic',.009,-.012)
        if I==5 and J<6:
            for u in (.614,.747,.88):
                for h in (.626,.801):line('Protected marker',[(u-.04,h),(u+.04,h)],'Red',.022,-.023)
            for h in (.565,.715,.868):line('Lamp cage',[(.546,h),(.952,h)],'Gunmetal',.013,.012)
        cut=min(.744,a-.014) if I!=3 else .735
        line('Reveal',[(cut,lower),(cut,l)],'Shadow',.004,.003)
        if a>.7:line('Corner shut',[(cut,l),(a-.016,top),(.814,1)],'Shadow',.004,.003)
        line('Reflector',[(.705,.195),(.914,.195)],'Red',.011,.012)
        for u in [.579,.885]:
            x,y,z=P(u,.103,.004)
            cylinder('Sonar',(x,y,z),(x-.012,y,z),.013,'Piano')
    fill('Skid insert',0,.617,.03,.17,'Gunmetal' if I==3 else 'Bash',.007)
    for u in seq(.087,.555,4):line('Protective flute',[(u,.048),(u+.024,.152)],'Satin',.014,.017)
    if I!=3:
        tube('Forged eye',[P(.478,.13,.013),P(.478,.05,.084),P(.371,.05,.084),P(.371,.131,.013)],.016,'Signal' if I not in (2,5) else 'Gunmetal')
def fascia(A):
    group('04 Coach • lights')
    for e in (1,-1):
        for s in (-1,1):face(A,e,s)
        x,y,z=A.wall(e,0,.472 if e<0 else .242,.024)
        box('Plate plinth',(x,0,z),(.043,.461,.119),'Piano',.014)
        box('Enamel',(x+.022*e,0,z),(.007,.432,.105),'Bash',.003)
        word('BP '+str(J+1).zfill(2),e,x+.029*e,z,.062,.059,.0042,'Shadow')
        if e<0:
            x,y,z=A.wall(-1,0,pick(.735,.924,.916,.765,.767),.015)
            word(car.model.split('_')[0].upper(),-1,x,z,.047,.081,.0047,'Alloy' if I<4 else 'Piano',.25)
        else:
            x,y,z=A.wall(1,0,pick(.588,.607,.48,.65,.638),.033)
            box('Crest shield',(x-.009,0,z),(.037,.245,.116),'Piano',.017)
            tube('Summit',[(x+.012,-.096,z-.027),(x+.012,-.027,z+.038),(x+.012,.043,z-.029),(x+.012,.097,z-.029)],.011,'Alloy')
            tube('Notch',[(x+.015,-.014,z-.029),(x+.015,.042,z+.012),(x+.015,.08,z-.013)],.008,'Signal')

