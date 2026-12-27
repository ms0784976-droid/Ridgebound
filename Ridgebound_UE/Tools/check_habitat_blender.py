"""Inspect authoring libraries, report counts and keep the memory-light render defaults."""
import os,bpy,sys,json
from pathlib import Path
file=Path(bpy.data.filepath)
s=bpy.context.scene
refs=[bpy.path.abspath(i.filepath) for i in bpy.data.images if i.source=='FILE' and i.filepath]
models={ob.name:len(ob.data.polygons) for ob in s.objects if ob.type=='MESH'}
assert all(os.path.isfile(f) for f in refs),refs
assert len(models)==(16 if file.stem=='Habitat' else 9),models
assert min(models.values())>0
if '--update' in sys.argv:
 s.cycles.use_denoising=False
 s.cycles.samples=6 if file.stem=='Habitat' else 7
 s.render.filepath='//Botany.png' if file.stem=='Habitat' else '//Strata.png'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
else:
 assert not s.cycles.use_denoising
 report={'meshes':models,'images':[Path(f).name for f in refs],'samples':s.cycles.samples,'renderer':s.render.engine,'resolution':[s.render.resolution_x,s.render.resolution_y]}
 (file.parents[2]/'Evidence/Habitat'/(file.stem+'.json')).write_text(json.dumps(report,indent=2))
 print(report)
