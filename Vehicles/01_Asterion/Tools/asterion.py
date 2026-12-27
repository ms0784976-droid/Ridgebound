"""Asterion S5 fairing stations. X nose, Y port, Z up. See common.py for mesh helpers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from wheels import *
import common as C
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stage=args[0] if args else 'final'
if stage=='before':raise ValueError('Before is the archived revision 01. Use after to regenerate revision 02.')
v2=True
final=stage in ('final','export','beauty','trail','motion')
F=2.40;B=-2.46
def belt(x):
    return 1.218-.046*x-.095*fade((x-1.55)/.92)-.055*fade((-x-1.82)/.72)
def swell(x):
    if v2:return .107*g(x,-1.424,.64)+.068*g(x,1.46,.61)
    return .074*g(x,-1.49,.52)+.055*g(x,1.45,.52)
def width(x,z):
    dz=belt(x)-z
    if v2:
        end=fade((abs(x)-1.82)/.73)
        flare=g(math.hypot((abs(x)-1.475)/.511,(z-.346)/.602),1,.135)
        # Shoulder: a long highlight above a hollow, breaking into the rear haunch.
        waist=fade((1.69-abs(x))/.83)
        cut=.011*g(dz,.209+.024*sin(1.48*x),.046)-.019*g(dz,.365,.167)
        kick=.017*g(z,.503+.12*fade((-x-.12)/.87),.045)
        return (.944+waist*(cut+kick)+.022*g(x,-1.53,.51)*g(dz,.127,.092)-.068*end+swell(x)*(.43+.55*g(dz,.24,.26))
              -(.061-.023*end)*exp(-max(0,dz)/.059)-.024*g(dz,.405,.154)
              -.032*fade((.56-z)/.22)+.009*g(dz,.125,.044)+.014*g(z,.517,.052)
              +.031*flare*fade((dz-.07)/.145)+.006*g(dz,.315,.05))
    return (.948-.086*fade((abs(x)-1.94)/.58)+swell(x)*(.44+.62*g(dz,.208,.19))
        -.062*exp(-max(0,dz)/.05)-.019*g(dz,.38,.136)-.042*fade((.58-z)/.23)
        +.012*g(dz,.122,.038)+.017*g(z,.523,.064))
def sweep(x,v):
    if v2:
        limit=F if x>0 else -B
        q=sat((abs(x)-1.99)/(limit-1.99))
        return x-(.168 if x>0 else -.182)*abs(v)**4.5*q*q*(1.52-.52*q)
    return x-(.193 if x>0 else -.204)*abs(v)**4*fade((abs(x)-2.025)/(abs(F if x>0 else B)-2.025))
def side(x,z,s,d=0):return sweep(x,1),s*(width(x,z)+d),z
def low(x):
    q=abs(abs(x)-WB/2)
    return .346+.135*fade((abs(x)-1.93)/.5)+(.602*sqrt(max(0,1-(q/.511)**2)) if q<.511 else 0)
def arch(c,a):
    x=c+.511*cos(a)
    return x,.346+.135*fade((abs(x)-1.93)/.5)+.602*sin(a)
def hood(x,v):
    # windscreen base at X=1.11, taper toward front corners
    if v2:
        u=x-.171*v*v*(1-fade((x-1.11)/.88))
        crown=(.071+.018*g(x,1.76,.5))*(1-v*v)+.011*g(abs(v),.71,.075)*(1-v*v)*2
        power=(.022*(1-fade((abs(v)-.43)/.142))-.009*g(abs(v),.598,.053)+.014*g(abs(v),.8,.078))*sin(pi*(x-1.11)/(F-1.11))**2
        crown+=power
        return sweep(u,v)-.032*(1-abs(v)**5)*fade((x-2.23)/.17),v*width(u,belt(u)),belt(u)+crown
    z=belt(x)+(.069+.022*g(x,1.75,.55))*(1-v*v)+.016*g(abs(v),.72,.083)*(1-v*v)*2
    return (sweep(x,v)-.171*v*v*(1-fade((x-1.11)/.88)),v*width(x,belt(x)),z)
def wall(end,v,h,d=0):
    x=F if end==1 else B;z=mix(low(x),belt(x),h)
    lift=hood(x,v)[2]-belt(x) if end==1 else .058*(1-v*v)
    if v2:
        chin=(.037*g(h,.29,.17)-.042*exp(-h/.053)-.032*fade((h-.87)/.13))*(1-abs(v)**5)
        if end<0:
            # Pressed number plate cove and a highlight shelf under the full-width lenses.
            chin+=-.049*fade((.49-abs(v))/.16)*fade((h-.36)/.069)*fade((.662-h)/.08)+.018*g(h,.65,.024)*(1-v*v)
        else:
            chin+=.022*g(h,.372,.094)*(1-v*v)
        return sweep(x,v)+end*(d+chin),v*width(x,z),z+lift*h
    return sweep(x,v)+end*d,v*width(x,z),z+lift*h
def screen(end,t,v):
    a=abs(v);L=hood(1.11,v) if end==1 else wall(-1,v,1)
    X=.332-.108*v*v if end==1 else -1.877+.129*v*v
    top=(X,v*(.729+.028*end),1.806-.067*v*v-.018*end)
    return (mix(L[0],top[0],t)+end*.036*sin(t*pi),mix(L[1],top[1],t)+v*.028*sin(t*pi),mix(L[2],top[2],t)+.035*sin(t*pi))
def cab(u,t,s,d=0):
    a=screen(-1,t,s);b=screen(1,t,s)
    x=mix(a[0],b[0],u);z=mix(a[2],b[2],u)
    l=mix(a[1],b[1],u)
    k=mix(screen(-1,0,s)[0],screen(1,0,s)[0],u)
    w=mix(screen(-1,0,s)[1],screen(1,0,s)[1],u)
    if v2:
        # interpolate from actual swept station on the pillar line
        k0=k
        if k< -1.99:
            lo,hi=B,-1.99
            for _ in range(16):
                mid=(lo+hi)/2
                if sweep(mid,1)<k:lo=mid
                else:hi=mid
            k=(lo+hi)/2
        z+=((1-u)*(belt(B)-screen(-1,0,s)[2])+u*(belt(1.11)-screen(1,0,s)[2]))*(1-t)
    y=l+(s*width(k,belt(k))-w)*(1-t)+s*(.027*t*sin(u*pi)+d)
    return (x,y,z+(belt(k)-mix(belt(B),belt(1.11),u))*(1-t)+.053*t*sin(u*pi))
def roof(u,v):
    a=screen(-1,1,v);b=screen(1,1,v)
    return mix(a[0],b[0],u),mix(a[1],b[1],u)+v*.027*sin(u*pi),mix(a[2],b[2],u)+.053*sin(u*pi)
def pane(n,p,lo,hi,mat='Glass'):
    # lofted flange and recessed glazing. p(horizontal 0..1, vertical 0..1, offset)
    rows=seq(0,1,12)
    def uv(u,t):return mix(lo(t),hi(t),u)
    def edge(u,t,d=0):return p(uv(u,t),t,d)
    grid(n,[[edge(u,t,-.009) for u in seq(0,1,18)] for t in rows],mat,out=lo.out)
    rim=[(u,0) for u in seq(0,1,24)[:-1]]+[(1,t) for t in rows[:-1]]+[(u,1) for u in seq(1,0,24)[:-1]]+[(0,t) for t in rows[:0:-1]]
    grid('Pinch weld',[[edge(u,t,d) for d in (-.023,.001)] for u,t in rim],'Seal',wrap=True)
    tube('Extruded gasket',[edge(u,t) for u,t in rim],.012,'Seal',8,True)
def coachwork():
    group('01 Quarter • door skins')
    xx=seq(B,-1.986,14)[:-1]+[arch(-1.475,a)[0] for a in seq(pi,0,48)]+seq(-.964,.964,67)[1:-1]+[arch(1.475,a)[0] for a in seq(pi,0,48)]+seq(1.986,F,14)[1:]
    for s in (-1,1):
        solid(grid('Quarter stamp',[[side(x,mix(low(x),belt(x),t),s) for t in seq(0,1,47)] for x in xx],'Paint',(0,s,0)),.006)
        for c in (-1.475,1.475):
            r=[arch(c,a) for a in seq(0,pi,48)]
            grid('Rolled arch',[[side(x,z,s,d) for d in (-.048,.004)] for x,z in r],'Seal')
            if v2:
                grid('Inner fender liner',[[ (sweep(x,1),s*mix(.471,width(x,z)-.018,t),z+.008+.021*(1-t)) for t in seq(0,1,4)] for x,z in r],'Tire',(0,0,-1))
                grid('Apron',[[ (sweep(x,1),s*.471,mix(.339,z+.029,t)) for t in (0,1)] for x,z in r],'Shadow',(0,s,0))
                grid('Flare edge',[[side(x+.028*cos(a)*t,z+.028*sin(a)*t,s,.014*(1-t)+.004) for t in (0,.7,1)] for (x,z),a in zip(r,seq(0,pi,48))],'Satin',(0,s,0))
            tube('Brow',[side(x,z,s,.002) for x,z in r],.016,'Satin')
        for x0,x1 in [(B,-1.986),(-.964,.964),(1.986,F)]:
            grid('Sill',[[side(x,low(x)+h,s,d) for h,d in [(.112,.001),(.085,.013),(.023,.022),(-.019,.008),(-.027,-.1)]] for x in seq(x0,x1,30)],'Satin',(0,s,0))
        for x0,x1 in [(-1.249,-1.04),(-.19,-.176),(.918,.928)]:
            pts=[]
            for t in seq(0,1,36):
                x=mix(x0,x1,t)-.011*sin(t*pi)
                z=mix(belt(x),max(low(x1),.436),t)
                pts.append(side(x,z,s,.001))
            tube('Door shut',pts,.004,'Shadow')
    group('02 Bonnet')
    solid(grid('Power hood',[[hood(x,v) for v in seq(-1,1,70)] for x in seq(1.11,F,40)],'Paint',(0,0,1)),.009)
    for s in (-1,1):
        tube('Hood reveal',[hood(x,s*(.8+.064*(x-1.11))) for x in seq(1.11,F,40)],.004,'Shadow')
    group('03 Greenhouse')
    grid('Crown',[[roof(u,v) for v in seq(-1,1,36)] for u in seq(0,1,28)],'Paint',(0,0,1))
    for s in (-1,1):
        for bottom,top in [(0,.092),(.91,1)]:
            grid('Cant rail',[[cab(u,t,s) for u in seq(0,1,72)] for t in seq(bottom,top,4)],'Paint',(0,s,0))
        # Uprights use offsets in physical metres to keep the B-post straight
        def U(i,t):
            a=screen(-1,t,1)[0];b=screen(1,t,1)[0]
            return [0,.082+.024*t, (mix(-1.301,-1.216,t)-a)/(b-a),(mix(-1.234,-1.143,t)-a)/(b-a),(-.261-a)/(b-a),(-.143-a)/(b-a),.981-.01*t,1][i]
        for i in (0,2,4,6):
            solid(grid(['D','C','B','A'][i//2]+' pillar',[[cab(mix(U(i,t),U(i+1,t),u),t,s) for u in seq(0,1,5)] for t in seq(.092,.91,14)],'Paint' if i in (0,6) else 'Piano',(0,s,0)),.038)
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

def beams(W,s):
    # Local moulded bezels follow the wrap of the body, including the outer optic.
    def path(n,uv,r,m,depth):
        tube(n,[W(u,v,depth) for u,v in uv],r,m,7)
    for i,u in enumerate([.566,.699,.831]):
        def P(v,h,d):return W(u+.062*v,.785+.083*h,d)
        for k,(radius,deep,mat) in enumerate([(1.,-.033,'Gunmetal'),(.887,-.022,'Alloy'),(.77,-.018,'Piano'),(.57,-.016,'Gunmetal')]):
            # rounding from rectangular shroud to a round projector
            p=.49+k*.162
            def profile(a):return math.copysign(abs(a)**p,a)
            ringpts=[(radius*profile(cos(a)),radius*profile(sin(a))) for a in seq(0,2*pi,28)[:-1]]
            grid('Matrix shroud',[[P(x*f,y*f,deep+dz) for f,dz in [(1,-.017),(1,0),(.86,.002),(.83,-.011)]] for x,y in ringpts],mat,wrap=True)
        grid('Projector dome',[[P(r*cos(a),r*sin(a),-.018+.01*(1-r*r/.34)) for a in seq(0,2*pi,20)[:-1]] for r in (.001,.19,.39,.58)],'Glass',out=(1,0,0),ring=True)
        tube('Projector glint',[P(.39*cos(t),.39*sin(t),-.006) for t in seq(.45,2.18,10)],.0029,'Optic',6)
    for i in range(6):
        a=.49+i*.075
        path('Day blade',[(u,.902+.017*fade((u-.67)/.24)) for u in seq(a,a+.072,5)],.008,'Optic',-.009)
    path('Inner frame',[(u,.689) for u in seq(.48,.918,16)]+[(.955,.74),(.955,.906)],.005,'Alloy',-.002)
    path('Corner saber',[(.944,.905),(.946,.765),(.909,.712),(.821,.714)],.008,'Optic',-.006)
    for u in seq(.491,.758,12):
        path('Sequential insert',[(u,.719),(u+.015,.719)],.004,'Signal',-.006)
def tail(W,s):
    for j in range(2):
        tube('Light guide', [W(u,.786+.028*fade((u-.48)/.43)+.018*j,-.009) for u in seq(0,.954,42)],.0065,'Red',8)
    for i in range(16):
        u=.503+i*.0273
        tube('Ruby prism',[W(u,.722+.023*i/16,-.012),W(u+.024,.769+.019*i/16,-.014)],.007,'Red',6)
    tube('Light return',[W(.957,.83,-.01),W(.962,.753,-.01),W(.92,.709,-.01),W(.702,.711,-.01)],.008,'Red')
    for j in range(8):
        u=.454+.028*j
        tube('Reverse segment',[W(u,.72,-.015),W(u+.018,.72,-.015)],.005,'Optic',6)
    tube('Camera trim',[W(u,.677,.006) for u in seq(0,.382,18)],.011,'Piano')
def fascia():
    group('04 Lighting • valances')
    for e in (-1,1):
        # continuous face except for apertures. quad edges form actual recessed buckets
        for s in (-1,1):
            W=lambda u,h,d=0:wall(e,u*s,h,d)
            def patch(n,a,b,h,k,mat,d=0):
                grid(n,[[W(u,t,d) for u in seq(a,b,16)] for t in seq(h,k,6)],mat,(e,0,0))
            def hole(a,b,h,k,depth,mat):
                patch('Bucket',a,b,h,k,mat,-depth)
                for t in (h,k):
                    grid('Fold',[[W(u,t,d) for d in (-depth,.003)] for u in seq(a,b,16)],'Satin')
                for u in (a,b):
                    grid('Fold',[[W(u,t,d) for d in (-depth,.003)] for t in seq(h,k,6)],'Satin')
            def line(n,a,b,h,k,d,r,m):
                tube(n,[W(mix(a,b,t),mix(h,k,t),d) for t in seq(0,1,24)],r,m)
            h=.67 if e>0 else .691;k=.945 if e>0 else .847
            a=.462 if e>0 else .001;b=.984
            hole(a,b,h,k,.068,'Shadow')
            patch('Lens',a,b,h,k,'Lens',.004)
            patch('Brow',0,1,k,1,'Paint')
            patch('Corner',b,1,h,k,'Paint')
            if e>0:
                patch('Centre bar',.433,a,h,k,'Paint')
                patch('Nose',0,.433,k-.058,k,'Paint')
                hole(0,.433,.355,k-.058,.044,'Shadow')
                patch('Cheek',.433,1,.355,h,'Paint')
                for u in seq(.014,.416,9):
                    line('Vane',u,u*.98,.366,k-.07,-.016,.009,'Gunmetal')
                line('Bezel',0,.433,.355,.355,0,.012,'Alloy')
                line('Bezel',.433,.433,.355,k-.058,0,.012,'Alloy')
                beams(W,s)
                for t in seq(.387,.847,10):
                    line('Mesh',0,.433,t,t,-.032,.0032,'Gunmetal')
            else:
                grid('Stamped tailgate',[[W(u,t) for u in seq(0,1,38)] for t in seq(.355,h,20)],'Paint',(e,0,0))
                tail(W,s)
                line('Hatch seal',.819,.79,.355,h,0,.004,'Shadow')
                line('Hatch seal',.79,.826,k,1,0,.004,'Shadow')
                line('Gate bottom',0,.819,.355,.355,0,.004,'Shadow')
            patch('Bumper',0,1,0,.355,'Satin')
            patch('Insert',0,.6,.057,.235,'Shadow',.006)
            line('Skid edge',0,.623,.052,.052,.013,.022,'Bash')
            line('Bumper reveal',0,1,.35,.35,.003,.008,'Seal')
            line('Top reveal',0,1,.997,.997,0,.005,'Seal')
def build():
    coachwork();fascia();wheels()
    group('05 Platform')
    box('Tub',(-.03,0,.61),(4.42,.92 if v2 else 1.10,.54),'Shadow',.045)
    box('Sill structure',(0,0,.511),(1.88,1.744,.301),'Seal',.035)
    if v2:
        box('Floorpan',(0,0,.992),(4.34,1.68,.046),'Seal',.02)
        for s in (-1,1):
            for e in (-1,1):
                end=F if e==1 else B
                # carry the bumper back to the opening
                grid('End cap',[[side(x,mix(low(x),belt(x),h),s,.006) for h in seq(0,.355*fade((abs(x)-1.984)/.38),8)] for x in seq(e*1.99,end,24)],'Satin',(0,s,0))
    if final:
        from trim import equip
        equip(sys.modules[__name__])
    else:
        for k,m in M.items():
            p=shader(m);c=p.inputs['Base Color'].default_value
            y=.30 if k=='Paint' else (.082 if k=='Glass' else sum(c[:3])/3)
            p.inputs['Base Color'].default_value=(y,y,y,1)
        setup()
        folder=stage.title()
        save('Review/'+folder+'/Body.blend')
        review(folder)
if __name__=='__main__':build()
