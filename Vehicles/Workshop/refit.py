"""Re-export the authored meshes after correcting exact half-width bevels on optical trims."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common as C,delivery
from common import *
bpy.ops.wm.open_mainfile(filepath=str(ROOT/(car.model+'.blend')))
S=C.S=delivery.S=bpy.context.scene
S.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
delivery.M=C.M={k:bpy.data.materials[k] for k in C.palette}
objs=[o for o in S.objects if o.type=='MESH' and o.get('drive') is not None and o.parent==bpy.data.objects['Armature']]
for o in objs:
    if any(m.type=='BEVEL' for m in o.modifiers):
        for m in o.modifiers:
            if m.type=='BEVEL':
                span=min(max(v.co[i] for v in o.data.vertices)-min(v.co[i] for v in o.data.vertices) for i in range(3))
                if m.width>=span*.47:
                    print(o.name,m.width,span)
                    m.width=span*.32
a=bpy.data.objects['Armature']
bpy.context.view_layer.update()
save(car.model+'.blend')
delivery.export(objs,a)
