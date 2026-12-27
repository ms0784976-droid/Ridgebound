"""Run in UE after prepare_material.py. NullRHI cannot validate GPU compilation."""
from pathlib import Path
from collections import Counter
import json
import unreal as ue

assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
classes=Counter()
meshes=[]
materials=[]
textures=[]
for path in sorted(assets.list_assets('/Game/Ridgebound', recursive=True, include_folder=False)):
    obj=assets.load_asset(path)
    if not obj:
        raise RuntimeError(path)
    classes[obj.get_class().get_name()]+=1
    if isinstance(obj,ue.StaticMesh):
        meshes.append(dict(path=path,nanite=obj.get_editor_property('nanite_settings').get_editor_property('enabled')))
    if isinstance(obj,ue.Material):
        count=ue.MaterialEditingLibrary.get_num_material_expressions(obj)
        if count==0:
            raise RuntimeError('Empty graph '+path)
        materials.append(dict(path=path,expressions=count))
    if isinstance(obj,ue.Texture2D):
        textures.append(dict(path=path,width=obj.blueprint_get_size_x(),height=obj.blueprint_get_size_y()))
instances=sum(c.get_instance_count()
              for actor in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors()
              for c in actor.get_components_by_class(ue.InstancedStaticMeshComponent))
report=dict(scope='Editor level, /Game/Ridgebound',classes=classes,materials=materials,
            materialGpuCompile=None,meshes=meshes,naniteMeshes=sum(m['nanite'] for m in meshes),
            textures=textures,residentTextureBytes=None,editorInstances=instances)
out=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir()))/'Habitat2.json'
out.write_text(json.dumps(report,indent=2),encoding='utf8')
ue.log(json.dumps(report))
if len(materials)<25:
    raise RuntimeError('Missing Ridgebound surface graphs')
