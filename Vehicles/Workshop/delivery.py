"""Rigid weighting for five independently transformable bodies. Export copies only."""
from common import *
from wheels import hubs,pivots
import json
def rig(objects,scale=1):
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.armatures.new(car.model+' running gear')
    rig=bpy.data.objects.new('Armature',arm);S.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=False
    bpy.ops.object.mode_set(mode='EDIT')
    for name,point in {'root':(0,0,0),**pivots}.items():
        b=arm.edit_bones.new(name);b.head=Vector(point)*scale;b.tail=(Vector(point)+Vector((0,.18,0)))*scale
        if name!='root':b.parent=arm.edit_bones['Trailer' if name.startswith('Wheel_T') else 'root']
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        key=ob['drive'];v=ob.vertex_groups.new(name=key);v.add(range(len(ob.data.vertices)),1,'REPLACE')
        ob.parent=rig;ob.modifiers.new('Rigid hub','ARMATURE').object=rig
    return rig
def pose(steer=0,travel=0,spin=0):
    arm=bpy.data.objects['Armature']
    for n,pt in pivots.items():
        b=arm.pose.bones[n];b.rotation_mode='QUATERNION'
        if n=='Trailer':continue
        b.location.z=travel
        b.rotation_quaternion=(Matrix.Rotation(radians(steer if '_F' in n else 0),3,'Z')@Matrix.Rotation(radians(spin if n.startswith('Wheel') else 0),3,'Y')).to_quaternion()
    bpy.context.view_layer.update()
def export(objs,arm):
    # Bake modifiers, convert geometry to centimetres before exporting with unit scale 1
    bpy.ops.object.select_all(action='DESELECT')
    deps=bpy.context.evaluated_depsgraph_get()
    copies=[]
    for o in objs:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(deps),depsgraph=deps,preserve_all_data_layers=True)
        m.transform(Matrix.Scale(100,4)@o.matrix_world)
        obj=bpy.data.objects.new('Panel',m);S.collection.objects.link(obj)
        obj.vertex_groups.new(name=o['drive']).add(range(len(m.vertices)),1,'REPLACE')
        obj.select_set(True);copies.append(obj)
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join()
    body=bpy.context.object;body.name='SK_'+car.model
    mod=body.modifiers.new('Locked diagonals','TRIANGULATE');mod.keep_custom_normals=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    arm.name='Source rig'
    arm=rig([],100)
    arm.select_set(True);body.select_set(True)
    body.parent=arm;body.modifiers.new('Skin','ARMATURE').object=arm
    bpy.context.view_layer.update()
    S.frame_set(1)
    S.unit_settings.system='METRIC';S.unit_settings.scale_length=.01
    # All opaque trims share the same baked swatches and weather atlas
    slotnames=['Paint','Satin','Glass','Lens']
    prev=[m.name for m in body.data.materials]
    idx=[slotnames.index(k) if k in slotnames else 1 for k in prev]
    newface=[idx[f.material_index] for f in body.data.polygons]
    body.data.materials.clear()
    for n in slotnames:
        m=M[n];m.use_nodes=False;body.data.materials.append(m)
    body.data.polygons.foreach_set('material_index',newface)
    body.data.update();bpy.context.view_layer.update()
    path=ROOT/'Game'/('SK_'+car.model+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_triangles=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS')
    stat={'triangles':len(body.data.polygons),'vertices':len(body.data.vertices),'slots':[m.name for m in body.data.materials],'hubs_m':pivots,'UV0':'Finish','UV1':'Weathering','resolution':{i.name:list(i.size) for i in bpy.data.images if i.name.startswith('T_S5')}}
    (ROOT/'Game'/'Mesh.json').write_text(json.dumps(stat,indent=2))
    print(stat)

