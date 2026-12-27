from common import *
def point(obj,loc,target):
    obj.location=loc;obj.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def light(n,pos,power,w,h,target,col=(1,1,1)):
    lamp=bpy.data.lights.new(n,'AREA');lamp.energy=power;lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.color=col
    ob=bpy.data.objects.new(n,lamp);S.collection.objects.link(ob);point(ob,pos,target)
    return ob
def setup():
    S.render.engine='CYCLES';S.cycles.samples=4;S.cycles.use_denoising=True
    S.cycles.max_bounces=3;S.cycles.transparent_max_bounces=8
    S.cycles.sample_clamp_indirect=3
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.world=bpy.data.worlds.new('Soft horizon');S.world.use_nodes=True
    S.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.36,.42,1)
    c=bpy.data.cameras.new('Portrait gate');S.camera=bpy.data.objects.new('Studio camera',c);S.collection.objects.link(S.camera)
    floor=material('Cyclorama','686B6F',.68,0)
    group('90 Studio')
    box('Cyclorama',(0,0,-.036),(200,200,.07),floor)
    field=[(10+4*sin(a),3.998-4*cos(a)) for a in seq(0,pi/2,24)]+[(14,15)]
    grid('Cove',[[(r*cos(t),r*sin(t),z) for r,z in field] for t in seq(0,2*pi,128)[:-1]],floor,wrap=True)
    for i in (-1,1):
        light('Strip • shoulder',(0,i*3.5,3.1),280,7,.38,(0,0,1.15))
        light('End fill',(i*5,0,3),270,3,2,(0,0,1))
    light('Skylight',(-1,0,6.5),560,5,3,(0,0,0))
def shot(file,pos,target,lens,ortho=0,width=720,height=432,samples=4):
    c=S.camera;point(c,pos,target);c.data.lens=lens;c.data.type='ORTHO' if ortho else 'PERSP'
    if ortho:c.data.ortho_scale=ortho
    S.cycles.samples=samples;S.render.resolution_x=width;S.render.resolution_y=height;S.render.resolution_percentage=100
    S.render.filepath=str(ROOT/file);S.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
def review(folder):
    for n,p,t,l,o in [('Side',(0,9,1),(0,0,1),50,5.7),('Front',(9,0,1),(0,0,1),50,3.95),('Rear',(-9,0,1),(0,0,1),50,3.95),('Roof',(0,.0001,10),(0,0,0),50,5.7),('Front34',(6.5,5.4,2.65),(0,0,.92),52,0),('Rear34',(-6.2,5.65,3.15),(0,0,.89),52,0),('Haunch',(-2.72,3.34,1.9),(-1,.84,.96),43,0)]:
        shot('Review/'+folder+'/'+n+'.png',p,t,l,o)

