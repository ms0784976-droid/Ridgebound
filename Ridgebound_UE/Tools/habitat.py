"""Blender 4.5 | build editable botanical library and bake masked vegetation for both runtimes."""
import bpy, math, random, sys
from mathutils import Vector as V
from math import sin, cos, pi
from pathlib import Path
from array import array
U=Path(__file__).resolve().parents[1]
D=U/'Worlds/Habitat'
D.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Ridgebound | Botanical field plates'
s.render.engine='CYCLES'
s.cycles.samples=6;s.cycles.max_bounces=2;s.cycles.use_denoising=False
s.render.resolution_x=s.render.resolution_y=4096;s.render.resolution_percentage=100
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.filepath='//Botany.png'
s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.7,.84,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=1.35
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def material(n,c):
 m=bpy.data.materials.new(n);m.use_nodes=True
 m.diffuse_color=(*c,1)
 b=m.node_tree.nodes['Principled BSDF']
 b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.7
 return m
mats=[material(n,c) for n,c in [
 ('wet bark',(.096,.051,.026)),('sapwood',(.25,.154,.075)),('old needles',(.019,.066,.032)),
 ('spruce',(.036,.121,.049)),('spring growth',(.091,.215,.067)),('fern',(.18,.31,.051)),
 ('yellow leaf',(.38,.35,.08)),('snow',(.8,.885,1)),('lichen',(.185,.268,.132)),
 ('straw',(.37,.255,.106)),('seed',(.52,.39,.177)),('rush',(.17,.18,.05)),('dry bark',(.15,.128,.095)),('underside',(.056,.088,.029))]]
names=['Ponderosa','Subalpine fir','Lodgepole','Snow spruce','Marsh willow','Storm snag','Hazel','Sagebrush','Bracken','Meadow grass','Typha','Dry bunch','Yucca','Fireweed','Snow scrub','Fir bough']
def build(index):
 rng=random.Random(864+index)
 R=rng.uniform;pick=rng.choice
 vertices=[];faces=[];inds=[]
 Z=V((0,0,1));X=V((1,0,0))
 def vec(a):return V((cos(a),sin(a),0))
 def face(ids,m):
  faces.append(ids);inds.append(m)
 def stem(a,b,r,q,m=0,n=4):
  d=(b-a).normalized();right=d.cross(Z if abs(d.z)<.93 else X).normalized();up=d.cross(right)
  k=len(vertices)
  for p,w in [(a,r),(b,q)]:
   for j in range(n):vertices.append(p+w*(right*cos(j*2*pi/n)+up*sin(j*2*pi/n)))
  for j in range(n):face((k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j),m)
 def leaf(p,d,w,m,bend=.03,side=None):
  t=d.cross(V((R(-.7,.7),R(-.9,.9),1))).normalized() if side is None else side
  k=len(vertices)
  vertices.extend([p,p+d*.39-t*w+Z*bend,p+d,p+d*.48+t*w+Z*bend])
  face((k,k+1,k+2,k+3),m)
 def spray(p,d,r,color,snow=False):
  end=p+d;stem(p,end,r,r*.22,0,3)
  f=d.normalized();side=f.cross(Z).normalized();size=d.length
  for m in range(10):
   t=(m+R(.1,.8))*.091
   q=p+d*t
   for j in (-1,1):
    v=(d*.27+size*side*(j*(1-t)*R(.12,.34))+Z*size*R(-.18,.07))
    c=pick((color,color,2,3,4))
    leaf(q,v,size*.045,c,size*.033)
    for k in range(3):
     leaf(q+v*(k*.28),v*.55+Z*R(-.08,.04)*size,size*.024,c,.014*size)
    if snow and m%2==0:leaf(q+Z*.038,v+Z*.03,size*.103,7,.08*size)
 def fir(kind):
  snow=kind==3
  trunk=V((0,0,0));h=10
  stem(trunk-Z*.1,Z*h,.153,.014,0,10)
  for j in range(42):
   z=.6+j*.2
   d=vec(j*2.4)
   stem(Z*z,Z*z+d*R(.16,.52)-Z*.12,.035,.008,0,4)
  base=[.19,.045,.41,.04][kind]
  for j in range([21,26,17,21][kind]):
   ratio=j/[21,26,17,21][kind]
   z=10*(base+(1-base)*ratio)
   for k in range(6):
    a=2*pi*k/6+j*2.39+R(-.31,.31)
    f=vec(a);l=vec(a+pi*.5);root=Z*(z+R(-.12,.12))
    span=[2.05,1.96,1.54,2.15][kind]*(1-ratio)**[.64,.8,.48,.68][kind]*R(.62,1.2)
    if kind==2 and j<4:span*=.64
    end=f*span+Z*span*R(-.38,.07)
    prev=root
    for q in range(1,6):
     t=q*.2
     tip=root+end*t+Z*span*(.14*t*t-.13*sin(pi*t))
     stem(prev,tip,.043*(1-.13*q),.034*(1-.15*q))
     for side in (-1,1):
      v=f*span*R(.15,.38)+l*side*span*R(.10,.33)*(1.18-t*.67)+Z*span*R(-.19,.09)
      spray(tip,v,.012,3 if j>5 else 2,snow and rng.random()<.8)
     prev=tip
  for j in range(19):spray(Z*(9.2+.042*j),vec(2.4*j)*.21+Z*.25,.014,4,snow)
 def shrub(dead=False,tree=False):
  if tree:stem(Z*0,Z*6,.24,.06,12 if dead else 0,9)
  for j in range(30 if tree else 18):
   a=j*2.4;f=vec(a)
   origin=Z*(R(1.7,5.7) if tree else .02)
   length=R(1.4,3.2) if tree else R(.47,1)
   tip=origin+length*(f*R(.3,1)+Z*R(.34,1.28))
   stem(origin,tip,.105 if tree else .023,.035 if tree else .006,12 if dead else 0)
   for k in range(8):
    u=origin.lerp(tip,.18+k*.1)
    v=u+(vec(a+R(-1.3,1.3))*R(.18,.49)+Z*R(.03,.53))*length
    stem(u,v,.031 if tree else .011,.009 if tree else .003,12 if dead else 1,3)
    for b in range(5):
     t=u.lerp(v,.18+b*.19)
     az=vec(a+R(-2.4,2.4))
     p=t+(az*R(.08,.23)+Z*R(-.13,.27))*length
     stem(t,p,.013 if tree else .005,.002,12 if dead else 0,3)
     if dead:continue
     for l in range(10):
      q=t.lerp(p,R(.13,1.1));d=vec(l*2.4+a)
      m=pick([3,4,4,5,6,13] if index==6 else [4,8,8,11,9] if index==7 else [2,3,8,7,7,7] if index==14 else [3,4,5,8,11])
      v2=length*(d*R(.062,.13)+Z*R(-.16 if tree else -.05,.09))
      leaf(q,v2,length*R(.014,.052),m,.01*length)
 def grasses():
  for j in range([165,107,223,68][index-9]):
   a=R(0,2*pi);rad=R(0,.44)
   f=vec(a);p=f*rad
   h=R(.62,1.31)*(1-.92*rad)
   lean=R(.19,.71)
   if index==10:h*=2.1;lean*=.48
   if index==12:lean*=1.54
   w=R(.006,.018) if index!=12 else R(.023,.061)
   m=pick([[4,5,6,11,13],[4,11,11,9],[9,10,11],[8,8,4,11]][index-9])
   side=vec(a+1.57);start=len(vertices)
   for k in range(7):
    t=k/6;b=p+f*(lean*t*t)+X*.089*t+Z*h*(t-.34*lean*t*t*t)
    e=side*w*(1-.97*t*t)
    vertices.extend((b-e,b+e))
    if k:
     n=start+k*2
     face((n-2,n-1,n+1,n),m if k>1 else 13)
   if j%7==0 and index!=12:
    if index==10:stem(b,b+Z*.22,.022,.019,0,6)
    else:
     for k in range(10):leaf(b+Z*.011*k,vec(k*2.39)*.026+Z*.051,.008,10,.001)
 if index<4:fir(index)
 elif index in [4,5,6,7,14]:shrub(index==5,index<6)
 elif index in [9,10,11,12]:grasses()
 elif index==8:
  for j in range(22):
   a=2.4*j;f=vec(a);side=vec(a+pi/2);p=Z*0
   w=R(.4,1);lift=R(.5,1)
   for k in range(23):
    t=(k+1)/23;q=f*(t*t*w)+Z*(lift*sin(t*2.22))
    stem(p,q,.006,.004,4,3)
    if k>3:
     for u in (-1,1):
      b=side*u*w*.26*sin(pi*t)+f*.105+Z*.023
      leaf(q,b,.026,pick((4,5)),.03)
      for l in range(6):leaf(q+b*l*.15,b*.25+f*.054,.018,5,.006)
    p=q
 elif index==13:
  for j in range(25):
   f=vec(j*2.4);b=f*R(0,.31);end=b+f*.13+Z*R(.56,1.32)
   stem(b,end,.007,.003,4,3)
   for k in range(34):
    leaf(b.lerp(end,k*.03),vec(2.4*k)*R(.04,.16)+Z*.08,.032,pick((4,5,13)) if k<27 else pick((6,9,10)),.014)
 else:
  for j in range(41):spray(X*.03*j,(X*.27+vec(j*2.4)*.37+Z*R(-.26,.16)),.011,3)
 mesh=bpy.data.meshes.new(names[index]);mesh.from_pydata(vertices,[],faces);mesh.update()
 ob=bpy.data.objects.new(names[index],mesh);s.collection.objects.link(ob)
 for mat in mats:mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',array('i',inds))
 mn=[min(p[k] for p in vertices) for k in range(3)]
 mx=[max(p[k] for p in vertices) for k in range(3)]
 # Fit each silhouette tightly to its own cell while retaining the source mesh.
 ob.scale=(.91/(mx[0]-mn[0]),.87/(mx[0]-mn[0]),.94/(mx[2]-mn[2]))
 ob.location=(index%4-1.5-(mn[0]+mx[0])*.5*ob.scale.x,0,1.03-index//4-mn[2]*ob.scale.z)
 ob['natural_aspect']=(mx[0]-mn[0])/(mx[2]-mn[2])
 print(index,names[index],len(faces),round(ob['natural_aspect'],2),flush=True)
for index in range(16):build(index)
bpy.ops.object.light_add(type='SUN',location=(0,-4,5))
sun=bpy.context.object;sun.rotation_euler=(.6,-.48,.1);sun.data.energy=2.65;sun.data.angle=.27
bpy.ops.object.camera_add(location=(0,-8,0),rotation=(pi*.5,0,0))
cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=4;s.camera=cam
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Habitat.blend'),compress=True)
s.render.filepath=str(D/'Botany.png')
bpy.ops.render.render(write_still=True)
