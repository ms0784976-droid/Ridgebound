"""Editor-only import of the Blender kit, with measured LOD and instance metadata."""
import unreal as ue
import json
from pathlib import Path
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source=root/'Worlds/Blackpine/Kit'
folder='/Game/Ridgebound/Habitat2/Blackpine/Kit'
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
editor=ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
tools=ue.AssetToolsHelpers.get_asset_tools()
M=ue.MaterialEditingLibrary
def wire(a,b,pin):
    if not M.connect_material_expressions(a,'',b,pin):raise RuntimeError(pin)
def node(kind,x,y,**params):
    n=M.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
    for k,v in params.items():n.set_editor_property(k,v)
    return n
def custom(code,inputs,y,prop):
    pins=[]
    for key in inputs:
        p=ue.CustomInput()
        p.set_editor_property('input_name',key);pins.append(p)
    n=node('Custom',-340,y,code=code,inputs=pins,output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
    for key,v in inputs.items():wire(v,n,key)
    if not M.connect_material_property(n,'',prop):raise RuntimeError(str(prop))
for label in ['Foliage','Timber']:
    path=folder+'/M_'+label
    if assets.does_asset_exist(path):continue
    mat=tools.create_asset('M_'+label,folder,ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('used_with_instanced_static_meshes',True)
    pos=node('WorldPosition',-1250,200)
    rand=node('PerInstanceRandom',-1250,-60)
    custom('return Tint*lerp(float3(.67,.79,.72),float3(1.1,1.04,.8),Seed);',
           dict(Tint=node('VertexColor',-1250,-280),Seed=rand),-200,ue.MaterialProperty.MP_BASE_COLOR)
    args=dict(Pos=pos,Seed=rand,TimeS=node('Time',-1250,430))
    code="""float2 w=float2(1,.43)*sin(TimeS*1.56+Seed*6.28+Pos.x*.002+Pos.y*.003);
"""
    if label=='Foliage':
        args.update(Car=node('VectorParameter',-1210,650,parameter_name='Car'),
                    Heading=node('VectorParameter',-1210,890,parameter_name='Heading'),
                    Pivot=node('ObjectPositionWS',-1210,1090))
        code+="""
float2 d=Pos.xy*.01-Car.xy;
float2 dir=Heading.xy;
float2 side=float2(-dir.y,dir.x);
float across=dot(d,side);
float push=saturate((Car.z+.55-abs(dot(d,dir)))*1.8)*saturate((Heading.z+.55-abs(across))*2);
float tip=saturate(.53+(Pos.z-Pivot.z)*.013);
return float3(tip*(w*2.6+push*(dir*19+side*sign(across)*22)),-tip*32*push);
"""
    else:
        args.update(Pivot=node('ObjectPositionWS',-1210,690))
        code+='return float3(w*saturate((Pos.z-Pivot.z+200)*.001)*6,0);'
    custom(code,args,330,ue.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    M.connect_material_property(node('Constant',-300,100,r=.78),'',ue.MaterialProperty.MP_ROUGHNESS)
    M.recompile_material(mat)
    if not assets.save_loaded_asset(mat,False):raise RuntimeError(path)
stone=folder+'/M_Stone'
if not assets.does_asset_exist(stone):
    mat=assets.duplicate_asset('/Game/Ridgebound/Look06/M_RB_Granite',stone)
    mat.set_editor_property('used_with_instanced_static_meshes',True)
    M.recompile_material(mat)
    if not assets.save_loaded_asset(mat,False):raise RuntimeError(stone)
records={}
for path in sorted(source.glob('BP_*.fbx')):
    name=path.stem
    i=int(name.split('_')[1])
    dest=folder+'/'+name
    mesh=assets.load_asset(dest) if assets.does_asset_exist(dest) else None
    if not mesh:
        task=ue.AssetImportTask()
        opts=ue.FbxImportUI()
        opts.set_editor_property('import_materials',False)
        opts.set_editor_property('import_textures',False)
        opts.set_editor_property('import_as_skeletal',False)
        cfg=opts.get_editor_property('static_mesh_import_data')
        cfg.set_editor_property('auto_generate_collision',False)
        cfg.set_editor_property('generate_lightmap_u_vs',False)
        cfg.set_editor_property('vertex_color_import_option',ue.VertexColorImportOption.REPLACE)
        for k,v in dict(filename=str(path),automated=True,save=False,destination_path=folder,options=opts).items():
            task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
        mesh=next(o for o in task.get_objects() if isinstance(o,ue.StaticMesh))
    if editor.get_lod_count(mesh)<3:
        opts=ue.StaticMeshReductionOptions()
        opts.set_editor_property('auto_compute_lod_screen_size',False)
        settings=[]
        sizes=[1,.34,.13,.054] if i<5 else [1,.14,.055,.018] if i>=16 else [1,.044,.019,.009]
        for scale,size in zip([1.,.36,.115,.035],sizes):
            level=ue.StaticMeshReductionSettings()
            level.set_editor_property('percent_triangles',scale)
            level.set_editor_property('screen_size',size)
            settings.append(level)
        opts.set_editor_property('reduction_settings',settings)
        editor.set_lods(mesh,opts)
        editor.set_lod_screen_sizes(mesh,sizes)
    count=editor.get_lod_count(mesh)
    assert count>=3,(name,count)
    matPath=folder+('/M_Timber' if i<6 else '/M_Foliage') if i<16 else stone
    mesh.set_material(0,assets.load_asset(matPath))
    records[name]=dict(lodVertices=[editor.get_number_verts(mesh,k) for k in range(count)],
                       extentCm=list(mesh.get_bounds().box_extent.to_tuple()))
    if not assets.save_loaded_asset(mesh,False):raise RuntimeError(name)
assert len(records)==66
(root/'Saved/Kit.json').write_text(json.dumps(records,indent=2))
