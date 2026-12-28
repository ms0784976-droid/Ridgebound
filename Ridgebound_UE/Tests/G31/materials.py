"""UE editor only. Derive isolated graphs from already licensed local assets."""
import unreal as ue
A=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
M=ue.MaterialEditingLibrary
P=ue.MaterialProperty
T=ue.MaterialSamplerType
folder='/Game/Ridgebound/G31'
def node(kind,x,y,**props):
    n=M.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
    for key,value in props.items():
        n.set_editor_property(key,value)
    return n
def texture(path,sampler,x,y):
    tex=A.load_asset('/Game/Ridgebound/'+path)
    if not tex:
        raise RuntimeError(path)
    return node('TextureObject',x,y,texture=tex,sampler_type=sampler)
def wire(code,args,dest,y,scalar=False):
    pins=[]
    for key in args:
        p=ue.CustomInput()
        p.set_editor_property('input_name',key)
        pins.append(p)
    c=node('Custom',-300,y,inputs=pins,code=code,output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1 if scalar else ue.CustomMaterialOutputType.CMOT_FLOAT3)
    for key,n in args.items():
        if not M.connect_material_expressions(n,'',c,key):raise RuntimeError(key)
    if not M.connect_material_property(c,'',dest):raise RuntimeError(str(dest))
for alpine in (False,True):
    name='M_Alpine' if alpine else 'M_Pine'
    path=folder+'/'+name
    if A.does_asset_exist(path):
        if A.get_metadata_tag(A.load_asset(path),'Ridgebound')!='G31':raise RuntimeError(path)
        continue
    mat=ue.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,ue.Material,ue.MaterialFactoryNew())
    if not mat:raise RuntimeError(name)
    mat.set_editor_property('two_sided',False)
    bank='Habitat06_01/T_RB_02_' if alpine else 'Habitat06_00/T_RB_02_'
    road='Look06/T_RB_06_' if alpine else 'Look06/T_RB_01_'
    inputs=dict(U=node('TextureCoordinate',-1950,0),
        BlendData=node('VertexColor',-1950,240),
        Origin=node('VectorParameter',-1950,460,parameter_name='Center'),
        Trail=node('TextureObjectParameter',-1950,680,texture=A.load_asset('/Game/Ridgebound/Look06/T_RB_07_rough'),parameter_name='Tracks',sampler_type=T.SAMPLERTYPE_MASKS))
    base="""
float2 p=U.xy/.26;
float2 t=(p-Origin.xy)/float2(51.2,25.6)+.5;
float2 fade=saturate((.5-abs(t))*32);
float3 marks=Texture2DSampleLevel(Trail,TrailSampler,t,0).rgb*fade.x*fade.y;
"""
    wire(base+'return float3(0,0,-34*marks.r+4*marks.g);',{k:v for k,v in inputs.items() if k!='BlendData'},P.MP_WORLD_POSITION_OFFSET,1110)
    common=base+"""
float2 uv=U.xy;
float2 soilUV=uv*1.09;
float grain=Texture2DSample(NoiseTex,NoiseTexSampler,uv*1.6).r-.5;
float ripple=sin(p.x*2.2+p.y*.75)*.09+sin(p.y*3.7-p.x*1.3)*.064;
float edge=smoothstep(.26,.78,BlendData.r+ripple*.35+.32*grain);
float wet=saturate(BlendData.g+marks.b*.65);
float streak=1-smoothstep(.115,.38,abs(BlendData.b*2-.91)+grain*.09);
float shade=1-.26*streak-.4*marks.r-.28*wet;
"""
    inputs['NoiseTex']=texture('Look06/T_RB_06_rough',T.SAMPLERTYPE_MASKS,-1450,1300)
    colors=dict(inputs,Asoil=texture(road+'diff',T.SAMPLERTYPE_COLOR,-1440,-710),Abank=texture(bank+'diff',T.SAMPLERTYPE_COLOR,-1440,-470),Asilt=texture('Look06/T_RB_07_diff',T.SAMPLERTYPE_COLOR,-1440,-210))
    code=common+"""
float3 lane=Texture2DSample(Asoil,AsoilSampler,soilUV).rgb;
float3 bank=Texture2DSample(Abank,AbankSampler,uv).rgb;
float3 clay=Texture2DSample(Asilt,AsiltSampler,uv*1.31).rgb;
lane=lerp(lane*DRY,clay*float3(.73,.59,.51),smoothstep(.06,.87,wet));
bank*=TINT;
return lerp(lane*shade,bank*(.97+.06*sin(p.x*.47+p.y*.68)),edge);
"""
    wire(code.replace('DRY','float3(.67,.66,.63)' if alpine else 'float3(.66,.55,.43)').replace('TINT','float3(.95,.98,1.03)' if alpine else 'float3(.4,.51,.28)'),colors,P.MP_BASE_COLOR,-450)
    normals=dict(inputs,Nsoil=texture(road+'nor_dx',T.SAMPLERTYPE_NORMAL,-1440,800),Nbank=texture(bank+'nor_dx',T.SAMPLERTYPE_NORMAL,-1440,1040))
    wire(common+"""
float2 n=lerp(Texture2DSample(Nsoil,NsoilSampler,soilUV).rg,Texture2DSample(Nbank,NbankSampler,uv).rg,edge)*2-1;
float2 d=float2(Texture2DSampleLevel(Trail,TrailSampler,t+float2(1./1024,0),0).r,
                Texture2DSampleLevel(Trail,TrailSampler,t+float2(0,1./512),0).r)-marks.rr;
return normalize(float3(n*.86+d*3*fade.x*fade.y,1));
""",normals,P.MP_NORMAL,540)
    wire(common+'return saturate(lerp(.78-.53*wet,.89,edge)+.14*grain-.24*marks.r);',inputs,P.MP_ROUGHNESS,130,True)
    M.recompile_material(mat)
    A.set_metadata_tag(mat,'Ridgebound','G31')
    if not A.save_loaded_asset(mat,False):raise RuntimeError(path)
    ue.log('G31 generated '+path)
