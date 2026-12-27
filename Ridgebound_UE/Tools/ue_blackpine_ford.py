"""Build the Blackpine ford material. Run after prepare_material.py."""
import unreal as ue
lib=ue.MaterialEditingLibrary
assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
folder='/Game/Ridgebound/Habitat2/Blackpine'
name='M_Ford'
path=folder+'/'+name
if assets.does_asset_exist(path):
    mat=assets.load_asset(path)
    if assets.get_metadata_tag(mat,'RBGenerated')!='Ford1':
        raise RuntimeError('Preserving unknown graph: '+path)
    lib.delete_all_material_expressions(mat)
else:
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,ue.Material,ue.MaterialFactoryNew())
mat.set_editor_property('shading_model',ue.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
def expr(kind,x,y,**values):
    obj=lib.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
    for k,v in values.items():obj.set_editor_property(k,v)
    return obj
def rgb(x,y,*color):
    return expr('Constant3Vector',x,y,constant=ue.LinearColor(*color,1))
def wire(src,dest,key,channel=""):
    if not lib.connect_material_expressions(src,channel,dest,key):
        raise RuntimeError('Input '+key)
def output(src,key):
    if not lib.connect_material_property(src,'',getattr(ue.MaterialProperty,'MP_'+key)):
        raise RuntimeError(key)
water=expr('SingleLayerWaterMaterialOutput',-110,1080)
pins=lib.get_material_expression_input_names(water)
ue.log(str(pins))
for pin,value in zip(pins,[rgb(-530,960,.0008,.0024,.002),rgb(-530,1150,.025,.012,.015),
                           expr('Constant',-530,1340,r=.15),rgb(-530,1500,.74,.87,.82)],strict=True):
    wire(value,water,str(pin))
flow=assets.load_asset('/Game/Ridgebound/Look06/T_RB_09_nor_dx')
def ripples(y,rate,scale):
    uv=expr('TextureCoordinate',-1540,y,u_tiling=scale,v_tiling=scale)
    pan=expr('Panner',-1300,y,speed_x=.007,speed_y=rate)
    wire(uv,pan,'Coordinate')
    sample=expr('TextureSample',-1040,y,texture=flow,sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    wire(pan,sample,'UVs')
    return sample
mix=expr('LinearInterpolate',-710,570,const_alpha=.31)
wire(ripples(410,-.125,.81),mix,'A')
wire(ripples(760,-.241,2.7),mix,'B')
flat=expr('LinearInterpolate',-325,610,const_alpha=.36)
wire(rgb(-690,235,0,0,1),flat,'A')
wire(mix,flat,'B')
# Geometry UVs are world metres multiplied by .43. Alpha is signed
# clearance below the fixed 4 m surface, biased by 0.5 m.
args={'Coord':expr('TextureCoordinate',-1900,-600),'Clock':expr('Time',-1900,-400),
      'DepthField':expr('VertexColor',-1900,-200),'FlowN':flat,
      'DrivePower':expr('ScalarParameter',-1900,-800,parameter_name='DrivePower',default_value=0.)}
for i in range(4):
    args['Hub'+str(i)]=expr('VectorParameter',-2150,-200-i*240,parameter_name='Hub'+str(i),
                           default_value=ue.LinearColor(0,0,0,0))
code="""
float2 p=Coord/.43;
float2 delta=0;
float foam=0;
float3 hubs[4]={Hub0,Hub1,Hub2,Hub3};
[unroll] for(int i=0;i<4;i++){
 float2 d=p-hubs[i].xy;
 float r=max(.02,length(d));
 float influence=saturate(1-r*.48)*hubs[i].z;
 float phase=19*r-Clock*8;
 delta+=d/r*sin(phase)*influence*(.024+.14*DrivePower);
 foam+=influence*smoothstep(.1,.28,r)*(1-smoothstep(.32,.92,r))*(.24+DrivePower);
}
float shore=1-smoothstep(.025,.17,abs(DepthField-.5));
float grain=saturate(.43+3.6*FlowN.x+2.3*FlowN.y);
return float3(delta,saturate(foam+.61*shore)*smoothstep(.24,.73,grain));
"""
pins=[]
for key in args:
    pin=ue.CustomInput()
    pin.set_editor_property('input_name',key)
    pins.append(pin)
wake=expr('Custom',-950,-420,inputs=pins,code=code,output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
for key,value in args.items():wire(value,wake,key,'A' if key=='DepthField' else '')
foam=expr('ComponentMask',-630,-340,b=True)
wire(wake,foam,'')
offset=expr('Multiply',-600,40)
wire(wake,offset,'A')
wire(rgb(-920,75,1,1,0),offset,'B')
normal=expr('Add',-210,145)
wire(flat,normal,'A')
wire(offset,normal,'B')
output(normal,'NORMAL')
for i,(key,a,b) in enumerate([('BASE_COLOR',(.009,.023,.018),(.49,.61,.54)),
                             ('OPACITY',.076,.96),('ROUGHNESS',.145,.54)]):
    y=-1140+i*240
    blend=expr('LinearInterpolate',-220,y)
    for j,(pin,v) in enumerate([('A',a),('B',b)]):
        value=rgb(-660,y+100*j,*v) if isinstance(v,tuple) else expr('Constant',-660,y+100*j,r=v)
        wire(value,blend,pin)
    wire(foam,blend,'Alpha')
    output(blend,key)
output(expr('Constant',-260,-360,r=.27),'SPECULAR')
output(expr('Constant',-260,-175,r=1.333),'REFRACTION')
lib.recompile_material(mat)
assets.set_metadata_tag(mat,'RBGenerated','Ford1')
if not assets.save_loaded_asset(mat,False):raise RuntimeError(path)
ue.log('Saved '+path)
