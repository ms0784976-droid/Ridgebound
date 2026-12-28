"""Blender background authoring. Reuse Habitat species and their original colour palette."""
from pathlib import Path
import bpy,math,random,json
from mathutils import Vector as V, noise
from math import cos,sin,pi
from array import array
root=Path(__file__).resolve().parents[1]
out=root/'Worlds/Blackpine/Kit'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
source=root/'Worlds/Habitat/Habitat.blend'
with bpy.data.libraries.load(str(source)) as (lib,local):
    local.materials=list(lib.materials)
colors={m.name:tuple(m.diffuse_color[:3]) for m in local.materials if m}
Z=V((0,0,1))
def radial(t):return V((cos(t),sin(t),0))
species=['Ponderosa','Subalpine','Lodgepole','YoungFir','Snag','Windthrow','Bracken','LadyFern','Hazel','Sedge','Meadow','DryGrass','Moss','Chanterelle','Fireweed','Sorrel']
report={}
def add(ids,color):
    faces.append(ids)
    palette.append(colors[color] if isinstance(color,str) else color)
def stem(a,b,r,t,c='wet bark',n=5):
    d=(b-a).normalized()
    x=d.cross(Z if abs(d.z)<.95 else V((1,0,0))).normalized()
    y=d.cross(x)
    k=len(verts)
    for p,w in [(a,r),(b,t)]:
        for i in range(n):
            ang=2*pi*i/n
            verts.append(p+w*(x*cos(ang)+y*sin(ang)))
    for i in range(n):
        j=(i+1)%n
        add((k+i,k+j,k+n+j,k+n+i),c)
    add(tuple(range(k+n,k+2*n)),c)
def leaf(p,d,w,c,bend=.02):
    u=d.cross(Z).normalized()*w
    k=len(verts)
    verts.extend([p,p+d*.44-u+Z*bend,p+d,p+d*.51+u+Z*bend,p+d*.46+Z*bend*1.45])
    for i in range(4):add((k+i,k+(i+1)%4,k+4),c)
def tree(i):
    if i==5:
        stem(V((-.68,0,.09)),V((.68,.06,.12)),.15,.10,n=13)
        for j in range(7):
            p=V((R(-.6,.6),0,.13))
            stem(p,p+radial(j*2.4)*.24+Z*R(.06,.3),.035,.014)
        return
    h=10
    root=-Z*.51
    for j in range(10):
        tip=V((.006*j*j*lean,.07*sin(j*.35),j+1))
        stem(root,tip,.175*(1-j*.094),.175*(1-(j+1)*.094),n=11)
        root=tip
    for j in range(8):
        stem(Z*.38,radial(j*.785)*R(.33,.59)-Z*.21,.12,.045)
    for j in range(72 if i!=4 else 32):
        t=j/(72 if i!=4 else 32)
        base=[.22,.055,.37,.04,.18][i]
        z=(base+(1-base)*t)*h
        a=j*2.399+R(-.25,.25)
        f=radial(a);side=radial(a+pi/2)
        span=[1.88,1.86,1.46,2.2,1.32][i]*(1-t)**.58*R(.69,1.19)
        p=V((.006*z*z*lean,.07*sin(z*.35),z))
        q=p+span*(f+Z*R(-.26,.16))
        stem(p,q,.048,.009)
        for k in range(7):
            b=p.lerp(q,(k+1)/8)
            v=span*(side*((-1)**k)*(.46-.036*k)+f*.29+Z*R(-.12,.09))
            stem(b,b+v,.018,.003,n=3)
            if i==4:continue
            for l in range(7):
                u=b+v*(l/7)
                d=(v*.53+f*span*R(-.17,.22)+Z*span*R(-.08,.08))
                leaf(u,d,span*.081,rng.choice(['old needles','spruce','spruce','spring growth']),span*.028)
def understory(i):
    if i in (6,7):
        for k in range(9):
            f=radial(k*2.4);side=f.cross(Z);w=R(.35,.71)
            last=V()
            for j in range(12):
                t=(j+1)/12
                p=w*(f*t*t+Z*sin(t*(2.31 if i==6 else 1.94)))
                stem(last,p,.005,.003,'fern',3);last=p
                if j<2:continue
                for sign in (-1,1):
                    leaf(p,(side*sign*sin(pi*t)*.32+f*.14+Z*.04)*w,.021,'fern' if j%2 else 'spring growth',.012)
    elif i in (8,14,15):
        for j in range(13):
            p=radial(2.4*j)*R(.01,.18)
            q=p+Z*R(.28,1.25)+radial(j*2.4)*(.06 if i==14 else .37)
            stem(p,q,.012,.003,'wet bark' if i==8 else 'fern',4)
            for k in range(13):
                d=radial(k*2.4+j)*R(.05,.21)+Z*R(-.04,.08)
                c=(.58,.073,.31) if i==14 and k>8 else rng.choice(['spring growth','fern','lichen'])
                leaf(p.lerp(q,.15+.07*k),d,.032 if i==14 else .061,c)
    elif i in (9,10,11):
        for j in range(52):
            a=R(0,2*pi);p=radial(a)*R(0,.37);k=len(verts)
            h=R(.41,1.26);bend=R(.15,.52)
            for l in range(5):
                t=l*.25
                b=p+radial(a)*bend*t*t+Z*h*(t-.18*t**3)
                u=radial(a+pi*.5)*(.021-.020*t)
                verts.extend([b-u,b+u])
                n=k+2*l
                if l:add((n-2,n-1,n+1,n),rng.choice(['straw','seed'] if i==11 else ['rush','fern','spring growth']))
    else:
        for j in range(17 if i==12 else 6):
            p=radial(j*2.4)*R(.01,.31)
            h=R(.04,.12)
            if i==13:stem(p,p+Z*h,.016,.021,'sapwood',7)
            r=R(.06,.16) if i==12 else R(.035,.073)
            c=rng.choice(['lichen','spruce','fern']) if i==12 else (.63,.26,.043)
            if i==12:
                for t in range(12):
                    b=p+radial(t*2.4)*r*R(.04,1)
                    leaf(b,radial(t)*.06+Z*h*R(.4,1),.04,c,.024)
            else:
                stem(p+Z*h,p+Z*h*1.35,r,r*.63,c,10)
                stem(p+Z*h*1.35,p+Z*h*1.45,r*.63,r*.32,c,10)
def stone(i):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1)
    o=bpy.context.object
    offset=V((R(0,20),R(0,20),R(0,20)))
    planes=[(V((R(-1,1),R(-1,1),R(-1,1))).normalized(),R(.74,1.04)) for j in range(12)]
    for v in o.data.vertices:
        p=v.co.copy()
        e=3.25 if i<28 else 6.
        p/=sum(abs(t)**e for t in p)**(1/e)
        for n,d in planes:
            p-=n*max(0,p.dot(n)-d)*.92
        fracture=abs(noise.noise(p*4+offset))
        p*=1+.085*noise.fractal(p*2+offset,1,2,5)-.06*fracture
        p.z+=.093*p.x-.044*p.y
        verts.append(p)
    for f in o.data.polygons:
        k=R(.43,.53)
        add(tuple(f.vertices),(k,k*.97,k*.91))
    bpy.data.objects.remove(o,do_unlink=True)
for i in range(34):
    for variant in range(3 if i<16 else 1):
        rng=random.Random(521+i*53+variant)
        R=rng.uniform;lean=R(-.8,.8)
        verts=[];faces=[];palette=[]
        name=f'BP_{i:02d}_{variant}'
        if i<6:tree(i)
        elif i<16:understory(i)
        else:stone(i)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces);mesh.update()
        ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob)
        col=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for f in mesh.polygons:
            f.use_smooth=i>=16
            for k in f.loop_indices:
                x,y,z=verts[mesh.loops[k].vertex_index]
                uv.data[k].uv=(x+y*.41,y-z*.82)
                col.data[k].color=(*palette[f.index],1)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,add_leaf_bones=False,colors_type='SRGB')
        report[name]=dict(kind=species[i] if i<16 else 'Boulder' if i<28 else 'Cliff',triangles=len(mesh.loop_triangles),dimensions=list(ob.dimensions))
        ob.location=(i%6*5, (i//6)*8+variant*2,0)
(out/'Meshes.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Blackpine.blend'),compress=True)
