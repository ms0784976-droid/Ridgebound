from common import *
import common as C
# Driver-set routes share a compact stroke alphabet, converted to meshes for FBX.
strokes={'A':'09 50 99/26 76','S':'90 10 04 94 99 09','T':'00 90/50 59','E':'90 00 09 99/04 74','R':'09 00 80 94 04/44 99','I':'50 59','O':'20 70 92 97 79 29 07 02 20','N':'09 00 99 90','5':'90 00 04 84 96 89 09','B':'09 00 80 93 74 04/74 96 89 09','L':'00 09 99','K':'00 09/90 04 99','P':'09 00 80 94 04','1':'03 50 59','0':'20 70 92 97 79 29 07 02 20','4':'70 06 96/70 79',' ':'','D':'00 09 69 97 92 60 00','G':'91 70 20 02 07 29 79 97 95 55','U':'00 07 29 79 97 90'}
def word(text,e,x,z,h,spacing,r,m,wrap=0):
    for i,char in enumerate(text):
        y=(i-(len(text)-1)/2)*spacing*e
        for line in strokes[char].split('/'):
            if not line:continue
            pts=[]
            for p in line.split():
                Y=y+(int(p[0])-4.5)*h*.078*e
                pts.append((x-e*wrap*Y**4,Y,z+(.5-int(p[1])/9)*h))
            tube('Letter • '+char,pts,r,m,6)
def cabin(A):
    group('10 Cabin • seating')
    for s in (-1,1):
        for row in (0,1):
            x=-.17-row*.87;y=s*.416
            box('Seat cushion',(x+.19,y,.872),(.49,.483,.152),'Hide',.067)
            box('Seat shell',(x-.042,y,1.137),(.146,.501,.58),'Seal',.068,(0,-.18,0))
            box('Backrest',(x+.018,y,1.149),(.153,.459,.537),'Hide',.071,(0,-.18,0))
            for k in (-1,1):
                box('Bolster',(x+.08,y+k*.187,1.13),(.138,.084,.472),'Hide',.04,(0,-.21,0))
                cylinder('Post',(x-.077,y+k*.066,1.37),(x-.077,y+k*.066,1.50),.01,'Alloy')
            box('Head restraint',(x-.074,y,1.488),(.141,.272,.162),'Hide',.049,(0,-.12,0))
            for z in seq(1.06,1.28,6):
                tube('Rib',[(x+.095-(z-1.15)*.18,y+t,z) for t in [-.159,0,.159]],.003,'Satin',5)
        box('Inner belt',(-.53,s*.809,1.081),(2.82,.097,.191),'Satin',.04)
        tube('Belt webbing',[(-.18,s*.78,1.524),(-.135,s*.739,1.08),(-.063,s*.69,.93)],.021,'Seal')
    box('Dashboard',(.68,0,1.038),(.519,1.635,.215),'Satin',.076)
    box('Fascia veneer',(.412,0,1.063),(.055,1.528,.043),'Hide',.016)
    box('Cluster',(.457,.407,1.152),(.166,.475,.113),'Seal',.036)
    box('Navigation',(.37,0,1.134),(.046,.346,.203),'Piano',.018,(0,.18,0))
    box('Console',(.138,0,.913),(.7,.282,.161),'Gunmetal',.049)
    cylinder('Drive selector',(.19,0,.955),(.19,0,1.034),.045,'Alloy')
    c=Vector((.254,.414,1.142))
    def at(a):return c+Vector((.046*sin(a),.174*cos(a),.168*sin(a)))
    cylinder('Column',c,(.478,.414,1.02),.042,'Seal')
    tube('Steering wheel',[at(a) for a in seq(0,pi*2,48)[:-1]],.018,'Seal',10,True)
    box('Airbag',c,(.081,.14,.108),'Satin',.027)
    for a in [0,pi,1.5*pi]:tube('Spoke',[c,at(a)],.019,'Gunmetal')
    box('Rear view',(.533,0,1.574),(.048,.232,.078),'Seal',.019)
    cylinder('Stem',(.533,0,1.575),(.494,0,1.663),.012,'Satin')
    box('Parcel shelf',(-1.703,0,1.129),(.99,1.65,.14),'Seal',.047)
def exterior(A):
    group('06 Brightwork • seals')
    for s in (-1,1):
        for c in [-.988,.063]:
            def handle(t,d=.0):return A.side(c+t,A.belt(c+t)-.159,s,d)
            tube('Recess',[handle(t,.003) for t in seq(-.094,.094,8)],.019,'Piano')
            tube('Flush pull',[handle(t,.017) for t in seq(-.086,.086,8)],.012,'Alloy')
        if s<0:
            # The fuel flap sits on the right-hand quarter, flush with the stamp.
            path=[]
            for a in seq(0,2*pi,43)[:-1]:
                x=-1.682+.112*math.copysign(abs(cos(a))**.44,cos(a))
                z=1.093+.072*math.copysign(abs(sin(a))**.44,sin(a))
                path.append(A.side(x,z,s,.002))
            tube('Fuel door',path,.0031,'Shadow',6,True)
        for t in [0,.013]:
            tube('Rocker fin',[A.side(x,.467+t+.083*fade((-x-.22)/.79),s,.009) for x in seq(-.945,.955,46)],.0065,'Gunmetal' if t==0 else 'Alloy',6)
        for x in (-.954,.954):
            p=A.side(x,.397,s,.029)
            cylinder('Rubber plug',(x-.01,p[1],p[2]),(x+.01,p[1],p[2]),.023,'Seal')
        tube('Rock rail',[A.side(x,.397,s,.029) for x in seq(-.947,.947,32)],.022,'Bash')
        tube('Lower blade',[A.side(x,.444,s,.021) for x in seq(-.952,.952,32)],.008,'Gunmetal')
        tube('Mirror foot',[(.778,s*.84,1.195),(.657,s*.968,1.233),(.62,s*1.026,1.274)],.031,'Satin',12)
        box('Mirror cap',(.619,s*1.036,1.299),(.166,.236,.133),'Paint',.057,(0,.066,s*.16))
        box('Surround',(.554,s*1.025,1.292),(.071,.228,.132),'Piano',.034,(0,.066,s*.16))
        box('Mirror glass',(.519,s*1.021,1.295),(.008,.199,.095),'Alloy',.004,(0,.066,s*.16))
        tube('Repeater',[(.704,s*1.029,1.28),(.677,s*1.116,1.28),(.634,s*1.152,1.28)],.006,'Optic')
        for v,m,r in [(.816,'Satin',.027),(.833,'Alloy',.012)]:
            path=[]
            for t in seq(.04,.974,38):
                x,y,z=A.roof(t,s*v);path.append((x,y,z+.047*sin((t-.04)/.934*pi)**.45+(.014 if m=='Alloy' else 0)))
            tube('Roof runner',path,r,m,9)
        def blade(t,v):
            x,y,z=A.screen(1,t,v);return x+.008,y,z+.012
        tube('Wiper arm',[blade(.045,.435*s+.214),blade(.104,.389*s-.071),blade(.119,.416*s-.125)],.009,'Satin')
        tube('Blade',[blade(.115+.036*q,.416*s-.114+q*.391) for q in seq(-1,1,14)],.011,'Seal')
    grid('Panoramic panel',[[(x,y,z+.004) for x,y,z in [A.roof(u,v) for v in seq(-.745,.745,26)]] for u in seq(.201,.931,22)],'Piano',(0,0,1))
    for u in (.20,.59,.933):
        tube('Cross seam',[(x,y,z+.006) for x,y,z in [A.roof(u,v) for v in seq(-.751,.751,30)]],.006,'Satin')
    for m,d,r in [('Paint',.115,.033),('Piano',.133,.017)]:
        tube('Tail visor',[(x-d,y,z-.006) for x,y,z in [A.roof(.011,v) for v in seq(-.989,.989,30)]],r,m,10)
    grid('Spoiler',[[ (x-t*.139,y,z-.013*t) for t in (0,.95,1)] for x,y,z in [A.roof(.011,v) for v in seq(-.989,.989,30)]],'Paint',(0,0,1))
    tube('CHMSL',[(x-.153,y,z-.017) for x,y,z in [A.roof(.011,v) for v in seq(-.442,.442,20)]],.009,'Red')
    tube('Rear blade',[(x-.018,y,z) for x,y,z in [A.screen(-1,.143+.046*t,t) for t in seq(-.03,.7,18)]],.012,'Seal')
    for e in (-1,1):
        group('07 Nose and tail')
        for s in (-1,1):
            def pt(a,b,d):return A.wall(e,a*s,b,d)
            if e==1:
                grid('Intake',[[pt(mix(.571+.069*t,.916-.029*t,u),mix(.315,.626,t),.009) for u in seq(0,1,14)] for t in seq(0,1,10)],'Piano',(e,0,0))
                for b in (.39,.455,.52,.585):
                    tube('Inlet',[pt(u,b,.018) for u in seq(.661,.865,10)],.009,'Gunmetal')
                tube('Intake edge',[pt(.572+.069*t,mix(.316,.626,t),.019) for t in seq(0,1,12)],.013,'Alloy')
                tube('Driving lamp',[pt(a,.596,.02) for a in seq(.675,.844,12)],.012,'Optic')
            else:
                tube('Reflector',[pt(a,.21,.016) for a in seq(.727,.927,12)],.017,'Red')
                for a in (.68,.9):
                    x,y,z=pt(a,.304,.005)
                    cylinder('PDC',(x,y,z),(x-.012,y,z),.012,'Seal')
            for h in (.089,.139,.189):
                tube('Lower grille',[pt(u,h,.012) for u in seq(0,.579,26)],.009,'Gunmetal')
            tube('Recovery eye',[pt(.484,.103,.012),pt(.484,.047,.075),pt(.385,.047,.075),pt(.385,.103,.012)],.015,'Signal',10)
        x,y,z=A.wall(e,0,.502 if e<0 else .293,.023)
        box('Plate frame',(x,0,z),(.04,.481,.127),'Seal',.016)
        box('Expedition plate',(x+.021*e,0,z),(.007,.443,.104),'Bash',.003)
        word('BP 014',e,x+.026*e,z,.063,.061,.0044,'Shadow')
        if e<0:
            for i in range(-4,5):
                y=i*.114
                box('Diffuser strake',(-2.363,y,.463),(.22,.021,.049),'Gunmetal',.009,(0,.165,0))
            x,y,z=A.wall(-1,0,.922,.015);word('ASTERION',-1,x,z,.04,.073,.004,'Gunmetal',.31)
            x,y,z=A.wall(-1,.607,.425,.018)
            tube('Edition badge',[(x+.007,y-.06,z),(x-.01,y+.06,z)],.009,'Alloy')
            tube('Ochre inlay',[(x-.01,y+.06,z),(x-.015,y+.09,z)],.009,'Signal')
        else:
            x,y,z=A.wall(1,0,.665,.011)
            tube('Ridgeline',[(x,-.112,z-.031),(x,-.034,z+.051),(x,.053,z-.038),(x,.112,z-.038)],.012,'Alloy')
            tube('Saddle',[(x,-.014,z-.038),(x,.049,z+.025),(x,.091,z-.013)],.009,'Signal')
    group('08 Undercarriage')
    box('Belly armour',(-.096,0,.334),(3.63,.852,.053),'Gunmetal',.016)
    for e in (-1,1):
        box('Skid',(e*2.086,0,.379),(.491,1.243,.059),'Bash',.018,(0,-e*.32,0))
        box('Crossmember',(e*1.475,0,.401),(.239,1.048,.146),'Satin',.04)
        for s in (-1,1):
            cylinder('Control arm',(e*1.32,s*.316,.332),(e*1.475,s*.626,.379),.027,'Gunmetal')
            cylinder('CV inner',(e*1.475,s*.454,.411),(e*1.475,s*.631,.411),.046,'Seal')
            tube('Coil',[(e*1.475+.059*cos(t),s*.548+.059*sin(t),.443+t*.0086) for t in seq(0,14*pi,96)],.009,'Signal',6)
    for s in (-1,1):
        cylinder('Silencer',(-1.97,s*.521,.406),(-2.36,s*.521,.416),.061,'Bash')
        cylinder('Tailpipe',(-2.361,s*.521,.416),(-2.366,s*.521,.416),.051,'Shadow')
def equip(A):
    cabin(A);exterior(A)
    from finish import maps,assign_uv,weather,dirty
    from delivery import rig,export,pose
    bpy.context.view_layer.update()
    objects=[o for o in S.objects if o.type=='MESH']
    maps()
    for o in objects:assign_uv(o)
    weather();arm=rig(objects)
    from studio import setup,shot,point
    setup()
    point(S.camera,(-6.6,5,2.6),(0,0,.96));S.camera.data.lens=51
    S.render.resolution_x=1280;S.render.resolution_y=768;S.cycles.samples=16
    bpy.ops.object.select_all(action='DESELECT')
    control=bpy.data.objects['Surface controls'];control.select_set(True);bpy.context.view_layer.objects.active=control
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
                space.region_3d.view_distance=6.5;space.region_3d.view_location=(0,0,.9)
                space.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion()
    if A.stage in ('final','export'):
        # Scrub the travel study in Blender. No animation goes into the game FBX.
        S.frame_end=96
        for f,a,t in [(1,0,0),(24,28,0),(48,-28,.08),(72,0,.08),(96,0,0)]:
            pose(a,t,60 if f==72 else 0)
            for b in arm.pose.bones:
                if b.name!='root':
                    b.keyframe_insert(data_path='location',frame=f)
                    b.keyframe_insert(data_path='rotation_quaternion',frame=f)
        S.frame_set(1)
        save('Asterion_S5.blend')
        export(objects,arm)

