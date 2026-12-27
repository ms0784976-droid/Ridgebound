"""Run under UnrealEditor-Cmd. Import only local texture sources into a versioned asset folder."""
from pathlib import Path
import json
import unreal as ue

root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source=root/'SurfaceSource'
folder='/Game/Ridgebound/Look06'
spec=json.loads((source/'sets.json').read_text('utf8'))
library=ue.MaterialEditingLibrary
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
tools=ue.AssetToolsHelpers.get_asset_tools()
settings=ue.TextureCompressionSettings
sample_types=ue.MaterialSamplerType
prop=ue.MaterialProperty
textures={}

def acquire(index,role,filename):
    name='T_RB_%02d_%s'%(index,role)
    package=folder+'/'+name
    if not assets.does_asset_exist(package):
        task=ue.AssetImportTask()
        for key,value in dict(filename=str(source/filename),destination_path=folder,
                              destination_name=name,automated=True,save=False,replace_existing=False).items():
            task.set_editor_property(key,value)
        tools.import_asset_tasks([task])
        objects=task.get_objects()
        if not objects:
            raise RuntimeError('Import failed '+filename)
        tex=objects[0]
        if tex.get_name()!=name:
            if not assets.rename_loaded_asset(tex,package):
                raise RuntimeError('Unexpected texture name '+tex.get_name())
    else:
        tex=assets.load_asset(package)
    if not isinstance(tex,ue.Texture2D):
        raise RuntimeError('Missing Texture2D '+package)
    compression=dict(diff=settings.TC_DEFAULT,nor_dx=settings.TC_NORMALMAP,rough=settings.TC_MASKS)
    tex.set_editor_property('compression_settings',compression[role])
    tex.set_editor_property('srgb',role=='diff')
    if not assets.save_loaded_asset(tex,False):raise RuntimeError('Save failed '+package)
    textures[index,role]=tex

def material(index,name):
    label='M_RB_'+name
    package=folder+'/'+label
    if assets.does_asset_exist(package):
        mat=assets.load_asset(package)
        if not isinstance(mat,ue.Material):raise RuntimeError('Name in use '+package)
        # Only trust graphs with the completion tag. Recover a partially built graph
        # in memory by stopping with a diagnostic instead of overwriting artist edits.
        if str(assets.get_metadata_tag(mat,'RidgeboundBuild'))!='06':
            raise RuntimeError('Unrecognized material. Move it aside in Content Browser first: '+package)
        return
    mat=tools.create_asset(label,folder,ue.Material,ue.MaterialFactoryNew())
    if not mat:raise RuntimeError('Material creation failed '+package)
    mat.set_editor_property('two_sided',True)
    mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_DEFAULT_LIT)
    if index==8:
        mat.set_editor_property('blend_mode',ue.BlendMode.BLEND_MASKED)
        mat.set_editor_property('opacity_mask_clip_value',.27)
        mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    def node(kind,x,y,**params):
        expr=library.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
        if not expr:raise RuntimeError('Cannot create '+kind)
        for k,v in params.items():expr.set_editor_property(k,v)
        return expr
    def link(src,dst,pin,out=''):
        if not library.connect_material_expressions(src,out,dst,pin):
            raise RuntimeError(name+' connection '+pin)
    def plug(src,target,out=''):
        if not library.connect_material_property(src,out,target):
            raise RuntimeError(name+' output '+str(target))
    def tex(i,role,x,y):
        st=dict(diff=sample_types.SAMPLERTYPE_COLOR,nor_dx=sample_types.SAMPLERTYPE_NORMAL,rough=sample_types.SAMPLERTYPE_MASKS)
        return node('TextureSample',x,y,texture=textures[i,role],sampler_type=st[role])
    def times(src,amount,x,y,out=''):
        m=node('Multiply',x,y,const_b=float(amount))
        link(src,m,'A',out)
        return m
    vc=node('VertexColor',-1320,-420)
    albedo=vc
    rough=None
    if 1<=index<=7 or index==16:
        channel=7 if index==16 else index
        base=tex(channel,'diff',-1080,-190)
        normal=tex(channel,'nor_dx',-810,780)
        gloss=tex(channel,'rough',-1040,420)
        plug(normal,prop.MP_NORMAL)
        # Keep the material's measured albedo; the road mesh supplies local variation.
        color=node('Multiply',-700,-240)
        link(base,color,'A');link(vc,color,'B')
        albedo=times(color,(.61 if index==16 else 1.05),-370,-200)
        rough=times(gloss,.46 if channel==7 else .88 if index==1 else 1.0,-600,400,'R')
        if index in (1,2,6,7):
            # Vertex alpha comes from the same mud field used at the wheels.
            film=node('LinearInterpolate',-225,410)
            slick=node('Constant',-595,575,r=.096)
            link(rough,film,'A');link(slick,film,'B');link(vc,film,'Alpha','A')
            rough=film
            shade=node('LinearInterpolate',-175,-230)
            link(albedo,shade,'A');link(times(color,.51,-375,-385),shade,'B')
            link(vc,shade,'Alpha','A')
            albedo=shade
    elif index==8:
        cutout=tex(8,'diff',-940,-95)
        plug(cutout,prop.MP_OPACITY_MASK,'A')
        albedo=node('Multiply',-485,-210)
        link(cutout,albedo,'A');link(vc,albedo,'B')
        plug(times(albedo,.44,-280,690),prop.MP_SUBSURFACE_COLOR)
    elif index==9:
        # Independent wave bands. The moving normal drives SSR and sky reflection.
        normal=tex(9,'nor_dx',-975,630)
        small=tex(9,'nor_dx',-975,970)
        flow=node('Panner',-1330,680,speed_x=.017,speed_y=-.078)
        cross=node('Panner',-1330,1040,speed_x=-.036,speed_y=.048)
        link(flow,normal,'UVs');link(cross,small,'UVs')
        combined=node('LinearInterpolate',-605,850,const_alpha=.43)
        link(normal,combined,'A');link(small,combined,'B')
        flat=node('Constant3Vector',-630,510,constant=ue.LinearColor(0,0,1,1))
        ripple=node('LinearInterpolate',-283,660,const_alpha=.54)
        link(flat,ripple,'A');link(combined,ripple,'B');plug(ripple,prop.MP_NORMAL)
        fresnel=node('Fresnel',-960,-145,exponent=4.1,base_reflect_fraction=.13)
        albedo=node('LinearInterpolate',-316,-196)
        link(times(vc,.43,-670,-430),albedo,'A')
        link(times(vc,1.18,-650,-245),albedo,'B')
        link(fresnel,albedo,'Alpha')
        plug(node('Constant',-273,251,r=.56),prop.MP_SPECULAR)
    elif index in (10,12,13):
        # Mud coverage is updated on the vehicle only, without touching the terrain.
        adhesion=node('ScalarParameter',-1150,550,parameter_name='MudPickup',default_value=.08)
        dirt=tex(7,'diff',-1090,-130)
        mask=tex(7,'rough',-1400,100)
        factor=node('Multiply',-853,270)
        link(mask,factor,'A','R');link(adhesion,factor,'B')
        masked=node('Multiply',-570,285)
        link(factor,masked,'A');link(vc,masked,'B','A')
        albedo=node('LinearInterpolate',-330,-85)
        link(vc,albedo,'A');link(dirt,albedo,'B');link(masked,albedo,'Alpha')
    if index in (14,15):plug(times(vc,4 if index==14 else 2.3,-315,540),prop.MP_EMISSIVE_COLOR)
    plug(albedo,prop.MP_BASE_COLOR)
    if rough is None:
        rough=node('Constant',-260,145,r={8:.81,9:.095,10:.225,11:.085,12:.29,13:.77,14:.13,15:.16}.get(index,.64))
    plug(rough,prop.MP_ROUGHNESS)
    if index in (10,11,12):
        plug(node('Constant',-250,335,r={10:.38,11:.30,12:.83}[index]),prop.MP_METALLIC)
    library.recompile_material(mat)
    assets.set_metadata_tag(mat,'RidgeboundBuild','06')
    if not assets.save_loaded_asset(mat,False):raise RuntimeError('Failed to save '+package)

habitat=root/'Worlds'/'Habitat'
source=habitat
for index,name in [(1,'brown_mud_leaves_01'),(3,'bark_brown_02'),(4,'rock_boulder_dry'),(6,'gravelly_sand')]:
    for role in ('diff','nor_dx','rough'):acquire(index,role,name+'_'+role+'_4k.jpg')
acquire(8,'diff','Botany.png')
acquire(9,'nor_dx','Flow_N.png')
source=root/'SurfaceSource'
for index in [2,5,7]:
    for role in ('diff','nor_dx','rough'):acquire(index,role,spec['sets'][index-1]+'_'+role+'.jpg')
for i,name in enumerate(spec['materials']):material(i,name)
# Keep layer-specific texture choices separate from vehicle shaders.
for region,asset in enumerate(('forest_ground_04','snow_02','red_sand','brown_mud_03')):
    folder='/Game/Ridgebound/Habitat06_%02d'%region
    source=root/'Worlds'/'PBR'
    for role,size in [('diff','8k'),('nor_dx','4k'),('rough','4k')]:
        acquire(2,role,asset+'/'+asset+'_'+role+'_'+size+'.jpg')
        if region==0:
            source=habitat
            acquire(1,role,'brown_mud_leaves_01_'+role+'_4k.jpg')
            source=root/'Worlds'/'PBR'
        else:textures[1,role]=textures[2,role]
    material(1,'Dirt')
    material(2,'Moss')
ue.log('Ridgebound surface preparation complete')
