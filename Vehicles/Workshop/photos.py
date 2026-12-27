"""Render the exported source in a fresh process. Matching lens and lights in each review pair."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common as C,studio,finish,delivery
from common import *
from studio import shot,point,light
bpy.ops.wm.open_mainfile(filepath=str(ROOT/(car.model+'.blend')))
S=C.S=studio.S=finish.S=delivery.S=bpy.context.scene
assert len(bpy.data.objects['Armature'].pose.bones)==(16 if heavy else 9)
S.frame_set(1)
if heavy:
    bpy.data.objects['Cove'].scale=(2.6,2.6,1)
    bpy.context.preferences.filepaths.save_version=0
    save(car.model+'.blend')
S.camera.data.clip_end=5000
bpy.data.objects['Cyclorama'].scale=(15,15,1)
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.158,.186,.225,1)
light('Warm roof',(-1,-3.2,3.83),465,4.5,1,(0,0,1),(1,.86,.69))
light('Door sweep',(3.6,3.9,1.84),182,.32,4,(0,0,1),(.78,.87,1))
scale=pick(.944,1.075,1.,1.07,1.095)
if J>=6:scale=[1.048,1.054,1.034,.957,1.086,1,1,1][J-6]
def frame(file,p,lens,w=1200,n=6):
    shot('Studio/'+file+'.png',tuple(x*scale for x in p),((F+B)/2,0,car.roofZ*.527),lens,0,w,int(w*.60),n)
if heavy:
    for x in (-6,-1):
        light('Rig strip',(x,4,5),990,7,.71,(x,0,1.7))
    light('Sky fill',(-5,-3,7),1230,10,4,(-5,0,1.2))
    def haul(n,p,l=49):shot('Studio/'+n+'.png',p,(-3.15,0,1.64),l,0,1200,720,5)
    haul('Front',(10.9,14.4,6.39))
    haul('Rear',(-17.29,14.91,7.11))
    finish.dirty(.61,.95,.56)
    haul('Mud',(-17.29,14.91,7.11))
    finish.dirty(0,0,0)
    shot('Studio/Cab.png',(8.81,5.79,2.92),(1.28,0,1.73),49,0,1200,720,7)
else:
    frame('Front',(6.58,5.26,2.47),52)
    frame('Rear',(-6.41,5.31,2.91),51)
    finish.dirty(.59,1,.68)
    frame('Mud',(-6.41,5.31,2.91),51)

