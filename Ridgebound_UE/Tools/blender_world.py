"""Blender 4.5 --background --factory-startup --python Tools/blender_world.py -- Blackpine"""
import bpy,numpy as np,sys,json,csv,math,random
from pathlib import Path
from mathutils import Vector
W=Path(__file__).resolve().parents[1]/'Worlds'
name=sys.argv[sys.argv.index('--')+1]
folder=W/name
bpy.ops.wm.read_factory_settings(use_empty=True)
meta=json.loads((folder/'Terrain.json').read_text())
i=meta['id']
rng=random.Random(772+i)
s=bpy.context.scene
s.name=name+' | 4.032 km'
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=5
s.cycles.max_bounces=2
s.cycles.use_denoising=True
s.render.resolution_x=1920
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Overcast fill')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.52,.68,.88,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.69
def mesh(title,verts,faces):
    m=bpy.data.meshes.new(title);m.from_pydata(verts,[],faces);m.update()
    ob=bpy.data.objects.new(title,m);s.collection.objects.link(ob)
    return ob
def material(title,color):
    mat=bpy.data.materials.new(title)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs[0].default_value=mat.diffuse_color
    return mat
def terrain():
    scale=meta['scale'][2]
    z=(np.fromfile(folder/(name+'.r16'),'<u2').reshape(4033,4033).astype('f')-32768)*scale/12800
    # 8 m outer mesh and 2 m x 1 m playable corridor, with continuous edge quads.
    x=np.unique(np.r_[np.arange(-1416,2617,8),np.arange(-100,1301,2)])
    y=np.unique(np.r_[np.arange(-2016,2017,8),np.arange(-100,101)])
    grid=z[np.ix_(y+2016,x+1416)]
    X,Y=np.meshgrid(x,y)
    vertices=np.column_stack([X.ravel(),-Y.ravel(),grid.ravel()]).astype('f')
    a=np.arange(grid.size,dtype=np.int32).reshape(grid.shape)[:-1,:-1].ravel()
    faces=np.column_stack((a,a+len(x),a+len(x)+1,a+1))
    m=bpy.data.meshes.new(name+' | survey mesh')
    m.vertices.add(len(vertices));m.vertices.foreach_set('co',vertices.ravel())
    m.loops.add(faces.size);m.loops.foreach_set('vertex_index',faces.ravel())
    m.polygons.add(len(faces));m.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype=np.int32))
    m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    m.update()
    ob=bpy.data.objects.new('LAND | '+name,m);s.collection.objects.link(ob)
    uv=m.uv_layers.new(name='Survey')
    texcoords=(vertices[:,:2]+[1416,2016])/4032
    uv.data.foreach_set('uv',texcoords[faces.ravel()].astype('f').ravel())
    mat=material('M | '+name+' 8K',(.21,.19,.12));m.materials.append(mat)
    nt=mat.node_tree
    p=nt.nodes.get('Principled BSDF');p.location=(770,260)
    nt.nodes.get('Material Output').location=(1100,260)
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    def link(n,a,b,c):nt.links.new(n.outputs[a],b.inputs[c])
    uvn=node('TexCoord',-1460,0)
    mul=node('VectorMath',-1170,-300);mul.operation='SCALE';mul.inputs['Scale'].default_value=1008
    link(uvn,'UV',mul,0)
    def image(file,y,tiled=False,data=False):
        n=node('TexImage',-875,y);n.image=bpy.data.images.load(str(file))
        if data:n.image.colorspace_settings.name='Non-Color'
        n.label=file.stem;link(mul if tiled else uvn,0 if tiled else 'UV',n,0)
        if not tiled:n.extension='EXTEND'
        return n
    asset=meta['pbr']
    macro=image(folder/'Relief.png',900)
    road=image(folder/'Track.png',560,False,True)
    rock=image(folder/'Rock.png',220,False,True)
    water=image(folder/'Water.png',-120,False,True)
    diffuse,normal,rough=[image(W/'PBR'/asset/(asset+'_'+suffix+'.jpg'),-475-j*350,True,j>0) for j,suffix in enumerate(['diff_8k','nor_dx_4k','rough_4k'])]
    mix=node('MixRGB',-110,600);mix.blend_type='OVERLAY';mix.inputs[0].default_value=.47
    link(macro,0,mix,1);link(diffuse,0,mix,2)
    stone=node('MixRGB',95,600);link(mix,0,stone,1);link(rock,0,stone,0);link(macro,0,stone,2)
    lane=node('MixRGB',315,600);link(road,0,lane,0);link(stone,0,lane,1)
    lane.inputs[2].default_value=(.46,.32,.18,1)
    fluid=node('MixRGB',530,600);link(water,0,fluid,0);link(lane,0,fluid,1)
    fluid.inputs[2].default_value=(.042,.125,.145,1)
    link(fluid,0,p,'Base Color')
    gloss=node('MixRGB',515,-120);link(water,0,gloss,0);link(rough,0,gloss,1)
    gloss.inputs[2].default_value=(.18,.18,.18,1);link(gloss,0,p,'Roughness')
    muln=node('VectorMath',-435,-790);muln.operation='MULTIPLY_ADD'
    muln.inputs[1].default_value=(1,-1,1);muln.inputs[2].default_value=(0,1,0);link(normal,0,muln,0)
    normalmap=node('NormalMap',120,-590);normalmap.inputs['Strength'].default_value=.4
    link(muln,0,normalmap,'Color');link(normalmap,0,p,'Normal')
    ob['height_source']=name+'.r16'
    return ob
land=terrain()
def vegetation():
    verts=[];faces=[];inds=[]
    def crown(x,y,z,r,h,n,t):
        first=len(verts)
        for j in range(n):
            theta=j*2*math.pi/n
            u=r*rng.uniform(.57,1.08)
            verts.append((x+u*math.cos(theta),y+u*math.sin(theta),z+h*rng.uniform(-.13,.09)))
        verts.append((x+.07*r,y,z+h))
        for j in range(n):
            faces.append((first+j,first+(j+1)%n,first+n));inds.append(t)
    with (folder/'Scatter.csv').open() as f:
        for r in csv.DictReader(f):
            x,y,z=[float(r[k])/100 for k in ['Xcm','Ycm','Zcm']]
            y=-y;k=float(r['Scale'])
            if r['Type']=='Boulder':crown(x,y,z-1,k*3.5,k*3.7,7,2)
            elif i<2:
                if rng.random()<.27:continue
                for j in range(3):crown(x,y,z+(-1+3*j)*k,(3.55-.67*j)*k,(8.4-j)*k,7,j%2)
            else:crown(x,y,z-.35,k*1.7,k*1.78,6,0)
    ob=mesh('BIOME | aerial stand-ins',verts,faces)
    for n,c in enumerate([(.045,.115,.059) if i!=3 else (.20,.24,.066),(.07,.153,.078) if i==0 else (.45,.55,.63),(.18,.15,.12)]):
        ob.data.materials.append(material('Canopy '+str(n),c))
    ob.data.polygons.foreach_set('material_index',np.array(inds,dtype='i'))
vegetation()
bpy.ops.object.light_add(type='SUN',location=(0,0,1300))
sun=bpy.context.object;sun.rotation_euler=(.52,-.81,-.31);sun.data.energy=3.35;sun.data.angle=.084
bpy.ops.object.camera_add(location=(250,-3350,2700 if i!=3 else 3500))
cam=bpy.context.object
cam.rotation_euler=(Vector((600,0,100))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=40 if i!=3 else 47;cam.data.clip_end=16000
s.camera=cam
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        a.spaces.active.clip_end=22000;a.spaces.active.clip_start=.5
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.shading.color_type='MATERIAL'
s.render.filepath='//Overview.png'
bpy.context.preferences.filepaths.save_version=0
for img in bpy.data.images:
    if img.source=='FILE' and img.filepath:img.filepath=bpy.path.relpath(img.filepath,start=str(folder))
bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+'.blend')),compress=True,relative_remap=False)
print('WORLD SAVED',name,len(land.data.vertices),flush=True)

