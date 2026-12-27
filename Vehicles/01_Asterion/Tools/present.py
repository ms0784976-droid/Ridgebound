"""Re-open the delivered source before rendering every finished look."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common as C, studio, delivery, finish
from common import *
from studio import shot,light,point
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Asterion_S5.blend'))
S=C.S=studio.S=delivery.S=finish.S=bpy.context.scene
M.clear();M.update({k:bpy.data.materials[k] for k in palette})
deps=bpy.context.evaluated_depsgraph_get()
for ob in S.objects:
    if ob.type!='MESH' or ob.name=='Cyclorama':continue
    obj=ob.evaluated_get(deps)
    pts=[obj.matrix_world@v.co for v in obj.data.vertices]
    lo=min(p.z for p in pts);hi=max(p.z for p in pts);x=max(abs(p.x) for p in pts)
    if lo<-.001 or hi>1.95 or x>2.55:print('Outlier',ob.name,lo,hi,x,flush=True)
mode=sys.argv[-1]
if mode=='detail':
    shot('Studio/05_Optics.png',(3.72,1.46,1.31),(2.33,.595,.898),54,0,1080,648,9)
    shot('Studio/06_Rim.png',(1.94,2.57,.712),(1.452,.89,.484),42,0,1080,744,9)
    finish.dirty()
    shot('Studio/07_Spray.png',(-2.64,3.45,1.51),(-1.151,.87,.903),49,0,1080,648,9)
if mode=='draft':
    shot('Review/FrontDraft.png',(6.42,5.4,2.22),(0,0,.95),53,0,900,540,4)
    finish.dirty()
    shot('Review/RearDraft.png',(-6.31,5.34,2.9),(0,0,.92),53,0,900,540,4)

if mode in ('beauty','motion','pair') or mode=='detail2':
    # keep one seamless ground behind the car for paint comparisons
    bpy.data.objects['Cyclorama'].scale.x=15;bpy.data.objects['Cyclorama'].scale.y=15
    S.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.221,1)
    for lamp in bpy.data.lights:
        if lamp.name.startswith('Strip'):lamp.size_y=.57;lamp.energy=360
    light('Tall strip',(4.1,4.1,1.88),218,.32,3.9,(0,0,.83),(.71,.83,1))
    light('Soft rim',(-1,-3,3.7),390,4,1,(0,0,1),(1,.84,.63))
    if mode=='beauty':
        shot('Studio/01_Clean.png',(6.29,5.49,2.63),(.045,0,.929),53,0,1440,864,12)
    if mode in ('pair','beauty'):
        for n in ('02_TailClean','03_TailMud'):
            if n=='03_TailMud':finish.dirty()
            shot('Studio/'+n+'.png',(-6.36,5.01,2.69),(-.073,0,.908),51,0,1280,768,10)
    if mode=='motion':
        finish.dirty(.27,.32,.5)
        S.frame_set(24)
        shot('Review/Steer.png',(3.83,3.5,1.426),(1.31,.613,.79),54,0,900,540,6)
        S.frame_set(48)
        shot('Review/Bump.png',(3.83,3.5,1.426),(1.31,.613,.79),54,0,900,540,6)
        shot('Review/ChaseBump.png',(-4.85,2.25,2.334),(-1.21,0,.906),48,0,960,576,6)

if mode in ('trail','survey'):
    random.seed(756)
    from random import uniform as U
    group('95 Blackpine • dirt stage')
    for ob in S.objects:
        if ob.type=='LIGHT' or ob.name=='Cyclorama':ob.hide_render=True
    finish.dirty(.74,1,.76)
    S.world.node_tree.nodes['Background'].inputs[0].default_value=(.345,.438,.59,1)
    sun=bpy.data.lights.new('Mountain pass','SUN');sun.energy=3.5;sun.angle=.17;sun.color=(1,.82,.648)
    ob=bpy.data.objects.new('Afternoon',sun);S.collection.objects.link(ob);point(ob,(3,4,6),(0,0,0))
    light('Break in canopy',(-3,-4,5),360,6,3,(0,0,1),(.76,.85,1))
    light('Cloud rim',(-4,3,5),680,4.6,3.4,(-1,0,.87),(.86,.94,1))
    S.view_settings.exposure=.42
    earth=material('Loam','615440',.74,0)
    nodes=earth.node_tree.nodes;link=earth.node_tree.links.new;p=shader(earth)
    tex=nodes.new('ShaderNodeTexCoord')
    sc=nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.328
    link(tex.outputs['Object'],sc.inputs[0])
    def texture(suffix):
        nd=nodes.new('ShaderNodeTexImage');nd.image=bpy.data.images.load(str(ROOT/'Tools'/'Ground'/('brown_mud_leaves_01_'+suffix+'.jpg')))
        if suffix!='diff':nd.image.colorspace_settings.name='Non-Color'
        link(sc.outputs[0],nd.inputs[0]);return nd.outputs[0]
    link(texture('diff'),p.inputs['Base Color'])
    r=nodes.new('ShaderNodeMath');r.operation='MULTIPLY';r.inputs[1].default_value=.68
    link(texture('rough'),r.inputs[0]);link(r.outputs[0],p.inputs['Roughness'])
    n=nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.88
    invert=nodes.new('ShaderNodeMixRGB');invert.blend_type='DIFFERENCE';invert.inputs[0].default_value=1;invert.inputs[2].default_value=(0,1,0,1)
    link(texture('nor_dx'),invert.inputs[1]);link(invert.outputs[0],n.inputs['Color']);link(n.outputs[0],p.inputs['Normal'])
    def offset(x):return -2.6*fade((x-1)/8)
    def Z(x,y):
        a=abs(y-offset(x))
        h=fade((a-1.45)/2)
        rut=g(a,.845,.18);ridge=g(a,1.1,.091)+g(a,.6,.08)
        return (.038+.013*sin(x*5+y*4)+.012*cos(y*12-x*.7))*(1-rut)+.048*ridge+(1.17+.35*sin(x+y))*h+.003*sin(x*78+abs(a-.845)*45)+.012*sin(28*y+x*3)*(1-rut)+max(0,x-2)*.045
    gridrows=[]
    for x in seq(-8,9,368)+seq(9.15,42,98):
        gridrows.append([(x,y,Z(x,y)+U(-.011,.011)) for y in seq(-18,-5.2,16)+seq(-5.1,5.1,218)+seq(5.2,17,18)])
    o=grid('Forest lane',gridrows,earth,(0,0,1))
    uv=o.data.uv_layers.new()
    for li,loop in enumerate(o.data.loops):
        v=o.data.vertices[loop.vertex_index].co;uv.data[li].uv=(v.x*.328,v.y*.328)
    gravel=[material('Slate '+str(i),h,.72,0) for i,h in enumerate(['635B50','3D392F','767368','5B5040','483A2D'])]
    grass=[material('Blade '+str(i),h,.73,0) for i,h in enumerate(['696835','A48A4C','444F28','645B31'])]
    bark=material('Old growth','352C22',.89,0)
    for mat in gravel:
        vs=[];fs=[]
        for j in range(308):
            x=U(-6,15);y=offset(x)+U(-5,5);z=Z(x,y)
            a=abs(y-offset(x));r=U(.022,.074) if a<1.56 else U(.043,.203)
            if a>2.42 and j%4==1:r*=3
            base=len(vs);angle=U(0,6)
            for k,sz in enumerate((1,.81,.42)):
                for i in range(7):
                    q=i*2*pi/7+angle+.31*k
                    vs.append((x+r*sz*cos(q)*U(.87,1.18),y+.77*r*sz*sin(q)*U(.83,1.13),z+r*(k*.31+U(-.22,.012))))
                    if k:
                        b=base+k*7;f=(i+1)%7;fs.append((b+i-7,b+f-7,b+f,b+i))
            fs.append(tuple(range(base+14,base+21)))
        mesh('Shale',vs,fs,mat,sm=True)
        nn=mat.node_tree.nodes;ln=mat.node_tree.links.new
        st=nn.new('ShaderNodeTexCoord');noise=nn.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=24;noise.inputs['Detail'].default_value=5
        ln(st.outputs['Object'],noise.inputs['Vector'])
        bp=nn.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.51;bp.inputs['Distance'].default_value=.033
        ln(noise.outputs['Fac'],bp.inputs['Height']);ln(bp.outputs[0],shader(mat).inputs['Normal'])
        hue=nn.new('ShaderNodeMixRGB');hue.blend_type='MULTIPLY';hue.inputs[1].default_value=mat.diffuse_color;hue.inputs[0].default_value=.85
        ln(noise.outputs['Fac'],hue.inputs[2]);ln(hue.outputs[0],shader(mat).inputs['Base Color'])
    for mat in grass:
        vs=[];fs=[]
        for j in range(470):
            x=U(-6,16);y=offset(x)+random.choice([-1,1])*U(1.62,4.15)
            for i in range(13):
                u=x+U(-.14,.14);v=y+U(-.14,.14);z=Z(u,v)-.021
                d=U(.04,.348);a=U(0,6.28);b=len(vs)
                dx=d*sin(a);dy=d*cos(a)
                vs.extend([(u-.012,v,z),(u+.012,v,z),(u+dx*.39+.011,v+dy*.39,z+d*.78),(u+dx*.39-.011,v+dy*.39,z+d*.78),(u+dx,v+dy,z+d)])
                fs.extend([(b,b+1,b+2,b+3),(b+3,b+2,b+4)])
        mesh('Grass',vs,fs,mat)
    for i in range(117):
        x=U(-7,30);y=offset(x)+random.choice([-1,1])*U(3.65,11)
        r=U(.09,.31)
        cylinder('Fir',(x,y,.03),(x+U(-.42,.42),y,11),r,bark,13)
        if i%2:
            for h in range(4):
                a=U(0,6.28);d=U(.7,2.3);z=U(5,8)
                box('Branches',(x+sin(a)*d,y+cos(a)*d,z),(U(1,2.2),U(.35,1.4),.31),grass[2],0,(.14,.17,a))
    S.cycles.max_bounces=2
    if mode=='survey':shot('Review/TrailDraft.png',(-7.1,3.81,3.65),(-.14,0,.74),43,0,768,460,3)
    else:shot('Studio/04_Blackpine.png',(-7.1,3.81,3.65),(-.14,0,.74),43,0,1440,864,11)
if mode=='spin':
    S.frame_set(72)
    assert len(bpy.data.objects['Armature'].pose.bones)==9
    shot('Review/Spin.png',(2.18,3.24,1.073),(1.49,.81,.563),53,0,800,480,5)
