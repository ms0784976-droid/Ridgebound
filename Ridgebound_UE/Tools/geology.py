"""Bake a daylight probe and author matched Blender / simulation outcrops."""
import bpy,random,math,numpy as np
from pathlib import Path
from mathutils import Vector
u=Path(__file__).resolve().parents[1]
p=u/'Worlds/Habitat'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
for hdr in p.glob('*.hdr'):
 sky=bpy.data.images.load(str(hdr))
 w,h=sky.size
 a=np.empty(w*h*4,np.float32)
 sky.pixels.foreach_get(a)
 a=a.reshape((h,w,4))[:,:,:3].mean(axis=2)
 y,x=np.unravel_index(a.argmax(),a.shape)
 print(hdr.stem, 'sun xy', x/w,1-y/h,'mid',np.median(a[h//2:]),flush=True)
 s.view_settings.exposure=math.log2(.46/max(.001,float(np.median(a[h//2:]))))
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
 sky.save_render(str(p/(hdr.stem+'.jpg')),scene=s)
 bpy.data.images.remove(sky)
s.view_settings.exposure=0
s.render.image_settings.file_format='PNG'
s.render.engine='CYCLES';s.cycles.samples=7;s.cycles.use_denoising=False
s.render.resolution_x=1500;s.render.resolution_y=850;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new('Skylight');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.52,.64,.8,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
def material():
 mat=bpy.data.materials.new('Basalt | 4K triplanar');mat.use_nodes=True
 tree=mat.node_tree;pr=tree.nodes.get('Principled BSDF')
 tc=tree.nodes.new('ShaderNodeTexCoord');tc.location=(-1130,0)
 for j,k in enumerate(['diff','nor_dx','rough']):
  n=tree.nodes.new('ShaderNodeTexImage');n.projection='BOX';n.projection_blend=.15;n.location=(-880,320-300*j)
  n.image=bpy.data.images.load(str(p/('rock_boulder_dry_'+k+'_4k.jpg')))
  n.image.filepath='//'+n.image.name
  if j:n.image.colorspace_settings.name='Non-Color'
  tree.links.new(tc.outputs['Generated'],n.inputs[0])
  if k=='nor_dx':
   flip=tree.nodes.new('ShaderNodeVectorMath');flip.location=(-550,0);flip.operation='MULTIPLY_ADD'
   flip.inputs[1].default_value=(1,-1,1);flip.inputs[2].default_value=(0,1,0)
   tree.links.new(n.outputs[0],flip.inputs[0])
   nm=tree.nodes.new('ShaderNodeNormalMap');nm.location=(-335,0)
   tree.links.new(flip.outputs[0],nm.inputs[1]);tree.links.new(nm.outputs[0],pr.inputs['Normal'])
  else:tree.links.new(n.outputs[0],pr.inputs[0 if not j else 'Roughness'])
 return mat
mat=material()
rng=random.Random(689)
R=rng.uniform
objects=[]
for j in range(8):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=((j%4-1.5)*3.15,(j//4-.5)*3.32,.49))
 ob=bpy.context.object;ob.name=['Flake','Moraine','Gneiss','Scree','Shelf','Mesa ledge','Buttress','Stratum'][j]
 ob.data.materials.append(mat);objects.append(ob)
 for v in ob.data.vertices:
  x,y,z=v.co
  e=2.7 if j<4 else 5.4
  f=R(.89,1.11)/((abs(x)**e+abs(y)**e+abs(z)**e)**(1/e))
  a,b,c=x*f,y*f,z*f
  if j>=4:c=max(-.84,min(c,.81+.13*b-.064*a))+R(-.045,.045)
  else:c=min(c,.62-.24*a+.12*b+.083*j)
  v.co=(a*(1.01+.14*b-.11*c)+.11*c,b*(.93-.13*a)+.13*c,c*.87)
 ob.data.update()
bpy.ops.object.light_add(type='SUN',location=(0,-5,4))
sun=bpy.context.object;sun.rotation_euler=(.93,-.8,.04);sun.data.energy=3.8;sun.data.angle=.12
bpy.ops.object.camera_add(location=(2,-15,9))
cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=13;cam.rotation_euler=(Vector((0,0,.4))-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
bpy.ops.mesh.primitive_plane_add(size=100)
bpy.context.object.data.materials.append(mat)
with (u/'Source/Ridgebound/Sim/Strata.h').open('w') as f:
 f.write('#pragma once\nnamespace rb {\ninline constexpr float StoneVerts[8][42][3]={\n')
 for o in objects:
  f.write('{'+','.join('{%.5ff,%.5ff,%.5ff}'%tuple(v.co) for v in o.data.vertices)+'},\n')
 f.write('};\ninline constexpr unsigned char StoneFaces[80][3]={\n')
 f.write(','.join('{%d,%d,%d}'%tuple(poly.vertices) for poly in objects[0].data.polygons))
 f.write('};\n}\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/'Strata.blend'),compress=True,relative_remap=False)
s.render.filepath=str(p/'Strata.png')
bpy.ops.render.render(write_still=True)
