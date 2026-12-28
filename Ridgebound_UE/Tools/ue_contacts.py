"""Generate isolated WPO graphs. Source materials remain unmodified."""
import unreal as ue
M=ue.MaterialEditingLibrary
P=ue.MaterialProperty
A=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
def node(kind,x,y,**props):
    n=M.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
    for key,value in props.items():n.set_editor_property(key,value)
    return n
def custom(code,args,y,scalar=False):
    inputs=[]
    for key in args:
        pin=ue.CustomInput()
        pin.set_editor_property('input_name',key)
        inputs.append(pin)
    c=node('Custom',410,y,code=code,inputs=inputs,output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else ue.CustomMaterialOutputType.CMOT_FLOAT3)
    for key,val in args.items():
        if not M.connect_material_expressions(val,'',c,key):raise RuntimeError(key)
    return c
def output(n,prop,channel=''):
    if not M.connect_material_property(n,channel,prop):raise RuntimeError(str(prop))
def vector(name,y):
    return node('VectorParameter',0,y,parameter_name=name,default_value=ue.LinearColor(0,0,0,1))
for label in ['Sludge','Dirt','Gravel','Moss','Needles']:
    src='/Game/Ridgebound/'+('Habitat06_00' if label in ('Dirt','Moss') else 'Look06')+'/M_RB_'+label
    path='/Game/Ridgebound/Habitat2/Blackpine/Contact/M_'+label
    if A.does_asset_exist(path):
        mat=A.load_asset(path)
        if A.get_metadata_tag(mat,'RBGenerated')!='Contact1':raise RuntimeError('Unknown graph '+path)
        continue
    mat=A.duplicate_asset(src,path)
    if not mat:raise RuntimeError(src)
    uv=node('TextureCoordinate',-200,1540)
    if label=='Needles':
        move=custom("""
float type=floor(UV.x*4)+4*floor(UV.y*4);
float tip=1-frac(UV.y*4);
float2 d=Pos.xy*.01-Car.xy;
float2 dir=Heading.xy;
float2 side=float2(-dir.y,dir.x);
float along=dot(d,dir);
float across=dot(d,side);
float push=saturate((Car.z+.8-abs(along))*1.5)*saturate((Heading.z+.8-abs(across))*1.8);
push*=step(5.5,type)*step(type,14.5);
float breeze=sin(TimeS*1.6+Pos.x*.009+Pos.y*.013)*2.1;
return float3(tip*(float2(breeze,breeze*.45)+push*(dir*29+side*sign(across)*20)),-38*tip*push);
""",dict(Pos=node('WorldPosition',-200,1800),Car=vector('Car',1940),Heading=vector('Heading',2140),UV=uv,TimeS=node('Time',-200,2400)),1760)
        output(move,P.MP_WORLD_POSITION_OFFSET)
    else:
        mask=A.load_asset('/Game/Ridgebound/Look06/T_RB_07_rough')
        texture=node('TextureObjectParameter',-290,2180,texture=mask,parameter_name='Tracks',
                     sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
        scale=.34 if label=='Sludge' else .26
        code="""
float2 coord=(UV/SCALE-Center.xy)/float2(51.2,25.6)+.5;
float2 fade=saturate((.5-abs(coord))*32);
float3 tex=Texture2DSampleLevel(Field,FieldSampler,coord,0).rgb*fade.x*fade.y;
""".replace('SCALE',str(scale))
        args=dict(Field=texture,UV=uv,Center=vector('Center',1900))
        output(custom(code+'return float3(0,0,-34*tex.r+4*tex.g);',args,1500),P.MP_WORLD_POSITION_OFFSET)
        for prop,expr,y in [
            (P.MP_BASE_COLOR,'return Base*(1-.51*tex.b-.19*tex.r+.12*tex.g);',1850),
            (P.MP_ROUGHNESS,'return lerp(Base,.086,saturate(tex.b*.48+tex.r*2));',2200),
            (P.MP_NORMAL,"""
float2 stepUV=float2(.0009765625,.001953125);
float2 slope=float2(Texture2DSampleLevel(Field,FieldSampler,coord+float2(stepUV.x,0),0).r,
                   Texture2DSampleLevel(Field,FieldSampler,coord+float2(0,stepUV.y),0).r)-tex.rr;
return normalize(Base+float3(slope*3.0*fade.x*fade.y,0));
""",2550)]:
            base=M.get_material_property_input_node(mat,prop)
            if not base:raise RuntimeError(str(prop))
            output(custom(code+expr,dict(args,Base=base),y,prop==P.MP_ROUGHNESS),prop)
    M.recompile_material(mat)
    A.set_metadata_tag(mat,'RBGenerated','Contact1')
    if not A.save_loaded_asset(mat,False):raise RuntimeError(path)
