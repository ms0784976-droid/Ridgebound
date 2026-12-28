"""Bake the kit to a transparent orthographic atlas in Cycles."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).parent
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=6
s.cycles.max_bounces=2
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.resolution_x=4096
s.render.resolution_y=3072
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.world=bpy.data.worlds.new('Sky')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.62,.79,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=1.1
m=bpy.data.materials.new('Needle and bark')
m.use_nodes=True
n=m.node_tree.nodes.new('ShaderNodeVertexColor')
n.layer_name='Tint'
m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0])
bounds={}
for j,o in enumerate(sorted(list(s.objects),key=lambda o:o.name)):
    o.data.materials.append(m)
    if j>=48:
        o.hide_render=True
        continue
    b=[Vector(v) for v in o.bound_box]
    mid=(b[0]+b[6])*.5
    k=.93/max(o.dimensions.x,o.dimensions.z)
    o.scale=(k,k,k)
    o.location=Vector(((j%8)-3.5,0,2.5-j//8))-k*mid
    bounds[o.name]=dict(index=j,width=1/k,pivot=list(mid))
bpy.ops.object.light_add(type='SUN',location=(0,-5,4))
sun=bpy.context.object
sun.rotation_euler=(.74,-.42,.16)
sun.data.energy=3.2
sun.data.angle=.26
bpy.ops.object.camera_add(location=(0,-10,0),rotation=(math.pi/2,0,0))
s.camera=bpy.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=8
s.render.filepath=str(p/'Impostors.png')
bpy.ops.render.render(write_still=True)
(p/'Impostors.json').write_text(json.dumps(bounds,indent=2))
