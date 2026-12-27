"""UE editor-only generation for the validated S5 rigid sections."""
from pathlib import Path
import unreal as ue
root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
source=root/'SurfaceSource'
lib=ue.MaterialEditingLibrary
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
tools=ue.AssetToolsHelpers.get_asset_tools()
prop=ue.MaterialProperty
def require(ok,what):
    if not ok:raise RuntimeError('S5 preparation: '+what)
def load_texture(name):
    label='T_S5_'+name
    path=folder+'/'+label
    if not assets.does_asset_exist(path):
        task=ue.AssetImportTask()
        for k,v in dict(filename=str(source/(label+'.png')),destination_path=folder,
                        automated=True,replace_existing=False,save=True).items():
            task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
    tex=assets.load_asset(path)
    require(isinstance(tex,ue.Texture2D),path)
    if name!='BaseColor':tex.set_editor_property('compression_settings',ue.TextureCompressionSettings.TC_MASKS)
    tex.set_editor_property('srgb',name=='BaseColor')
    require(assets.save_loaded_asset(tex,False),label)
    return tex

def build(label):
    name='M_S5_'+label
    package=folder+'/'+name
    if assets.does_asset_exist(package):
        old=assets.load_asset(package)
        require(isinstance(old,ue.Material) and str(assets.get_metadata_tag(old,'S5Revision'))=='02',package+' is occupied')
        return
    m=tools.create_asset(name,folder,ue.Material,ue.MaterialFactoryNew())
    require(m,package)
    m.set_editor_property('two_sided',True)
    translucent=label in ('Glass','Lens')
    if translucent:m.set_editor_property('blend_mode',ue.BlendMode.BLEND_TRANSLUCENT)
    def node(kind,x,y,**opts):
        n=lib.create_material_expression(m,getattr(ue,'MaterialExpression'+kind),x,y)
        require(n,kind)
        for k,v in opts.items():n.set_editor_property(k,v)
        return n
    def link(src,dst,pin):
        obj,out=src if isinstance(src,tuple) else (src,'')
        require(lib.connect_material_expressions(obj,out,dst,pin),name+' '+pin+' '+out)
    def output(src,target,out=''):
        require(lib.connect_material_property(src,out,target),name+' '+str(target))
    def mul(a,b,x,y):
        n=node('Multiply',x,y);link(a,n,'A');link(b,n,'B');return n
    def const(k,x,y):return node('Constant',x,y,r=k)
    def blend(a,b,weight,x,y):
        n=node('LinearInterpolate',x,y)
        link(a,n,'A');link(b,n,'B');link(weight,n,'Alpha');return n
    def scalar(key,x,y):
        return node('ScalarParameter',x,y,parameter_name=key,default_value=0.)
    def rgb(c,x,y):return node('Constant3Vector',x,y,constant=ue.LinearColor(*c,1.))
    def tex(key,i,y):
        st=ue.MaterialSamplerType
        kind=st.SAMPLERTYPE_COLOR if key=='BaseColor' else st.SAMPLERTYPE_MASKS
        a=node('TextureSample',-2120,y,texture=textures[key],sampler_type=kind)
        link(node('TextureCoordinate',-2400,y,coordinate_index=i),a,'UVs')
        return a
    c=tex('BaseColor',0,-710);orm=tex('ORM',0,710);mask=tex('DustMudWet',1,50)
    weights=[]
    for i,(k,v) in enumerate([('Dust',.43),('Mud',.83),('Wet',.95)]):
        y=i*274-165
        z=mul((mask,'RGB'[i]),scalar(k,-1850,y),-1560,y)
        weights.append(mul(z,const(v*(.24 if translucent else 1.),-1520,y+113),-1290,y))
    a,b,w=weights
    c=blend(c,rgb((.445,.32,.188),-1310,-451),a,-980,-573)
    c=blend(c,rgb((.080,.040,.022),-956,-331),b,-704,-573)
    c=blend(c,mul(c,rgb((.27,.23,.205),-706,-310),-463,-350),w,-246,-550)
    output(c,prop.MP_BASE_COLOR)
    if translucent:
        output(const(.54 if label=='Glass' else .18,-330,100),prop.MP_OPACITY)
    else:
        rough=blend((orm,'G'),const(.79,-1240,825),a,-972,756)
        rough=blend(rough,const(.86,-985,1030),b,-752,782)
        output(blend(rough,const(.135,-740,1040),w,-332,775),prop.MP_ROUGHNESS)
        output(blend((orm,'B'),const(0.,-622,1310),b,-333,1131),prop.MP_METALLIC)
    if label in ('Front','Rear'):
        output(mul(c,scalar('Power',-556,-900),-219,-873),prop.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    assets.set_metadata_tag(m,'S5Revision','02')
    require(assets.save_loaded_asset(m,False),name)
for model in ['','Vale','Roam','Brink','Drift','Cirque','Regent','Dune','Summit','Skarn','Larch','Timber','Cistern','Talus']:
    source=root/'SurfaceSource'/model
    folder='/Game/Ridgebound/'+('Fleet/'+model if model else 'S5_02')
    textures={k:load_texture(k) for k in ('BaseColor','ORM','DustMudWet')}
    for label in ['Body','Glass','Lens','Rear','Front']:build(label)
ue.log('S5 material generation complete')

