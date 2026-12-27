"""Independent, fresh Blender FBX round trip and hub sweep against rigid shell."""
from pathlib import Path
import sys,json,bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
from models import *
root=ROOT/'Game'
stat=json.loads((root/'Mesh.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/('SK_'+car.model+'.fbx')),ignore_leaf_bones=False,use_anim=False)
arm,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
obj,=[o for o in bpy.context.scene.objects if o.type=='MESH']
me=obj.data
points=[obj.matrix_world@v.co for v in me.vertices]
hubs={b.name:arm.matrix_world@b.head_local for b in arm.data.bones}
print('Centres (m)',hubs)
print('Dimensions',obj.dimensions[:],'Index count',len(me.polygons),'UV',me.uv_layers.keys())
print('Groups',obj.vertex_groups.keys())
names=[g.name for g in obj.vertex_groups]
def group(v):
    w=[k for k in v.groups if k.weight>.999]
    assert len(w)==1
    return names[w[0].group]
keys=[group(v) for v in me.vertices]
assert all((hubs[n]-Vector(c)).length<.0001 for n,c in stat['hubs_m'].items())
assert len(me.polygons)==stat['triangles'] and len(me.uv_layers)==2
assert sorted(m.name for m in me.materials)==sorted(stat['slots'])
if heavy:assert 11<obj.dimensions.x<15 and 2.34<obj.dimensions.y<3.4
elif J==9:assert .568<obj.dimensions.x-(F-B)<.582 and 1.8<obj.dimensions.y<2.62
else:assert F-B-.08<obj.dimensions.x<F-B+.55 and 1.8<obj.dimensions.y<2.62
faces={n:[] for n in names};mats=[]
for f in me.polygons:
    a,b,c=f.vertices
    assert keys[a]==keys[b]==keys[c]
    faces[keys[a]].append((a,b,c))
    if keys[a]=='root':mats.append(me.materials[f.material_index].name)
print('matrix',obj.matrix_world)
for n in names:
    vs=[p for p,k in zip(points,keys) if k==n]
    print(n, min(vs,key=lambda v:v.z),max(vs,key=lambda v:v.z),len(vs))
deps=bpy.context.evaluated_depsgraph_get()
live=obj.evaluated_get(deps)
delta=max((v-p).length for v,p in zip(points,[live.matrix_world@v.co for v in live.data.vertices]))
print('pose error',delta,[(b.name,b.location[:]) for b in arm.pose.bones])
assert delta<.0001,delta
assert car.roofZ<obj.dimensions.z<(4.39 if heavy else car.roofZ+.53)
colors=set()
for poly in me.polygons:
    uv=me.uv_layers[0].data[poly.loop_start].uv
    colors.add(int(uv.x*4)+4*int(uv.y*4))
print('Swatches',colors)
assert len(colors)==15
shell=BVHTree.FromPolygons(points,faces['root']+faces.get('Trailer',[]),all_triangles=True)
result={}
for n,center in hubs.items():
    if not n.startswith('Wheel'):continue
    ff=faces[n]+faces.get(n.replace('Wheel','Brake'),[]);used=list({idx for f in ff for idx in f})
    remap={idx:i for i,idx in enumerate(used)}
    ff=[tuple(remap[i] for i in f) for f in ff]
    for steer in ((0,14,-14,28,-28) if '_F' in n else (0,)):
        for height in (-.105,0,.08):
            rot=Matrix.Rotation(radians(steer),3,'Z')
            verts=[center+rot@(points[i]-center)+Vector((0,0,height)) for i in used]
            wheel=BVHTree.FromPolygons(verts,ff,all_triangles=True)
            overlaps=shell.overlap(wheel)
            k=f'{n} {steer}deg +{height}m'
            result[k]=len(overlaps)
            if overlaps:print(k,len(overlaps),set(mats[i] if i<len(mats) else 'Trailer' for i,j in overlaps),verts[ff[overlaps[0][1]][0]])
assert not any(result.values())
from mathutils import Quaternion
for n in names:
    if n.startswith('Wheel'):
        b=arm.pose.bones[n];b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion((0,1,0),radians(60))
bpy.context.view_layer.update()
obs=obj.evaluated_get(deps)
spin_delta={n:0 for n in names}
for i,v in enumerate(obs.data.vertices):
    d=(obs.matrix_world@v.co-points[i]).length
    spin_delta[keys[i]]=max(spin_delta[keys[i]],d)
for name,dist in spin_delta.items():
    if name.startswith('Wheel'):assert abs(dist-(.483 if name.startswith('Wheel_T') else tyre))<.003
    else:assert dist<.0001
report={'max_displacement_m_at_60deg':spin_delta,'Blender':bpy.app.version_string,'max_pose_error_m':delta,'dimensions_m':obj.dimensions[:],'bones_m':{k:v[:] for k,v in hubs.items()},'triangles':len(me.polygons),'UV':list(me.uv_layers.keys()),'overlapping_triangles_pairs':result}
(root/'Inspection.json').write_text(json.dumps(report,indent=2))
print('FBX read OK',result)

