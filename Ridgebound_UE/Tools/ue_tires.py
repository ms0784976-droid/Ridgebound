"""Build isolated tire and sill materials after s5_materials.py."""
import unreal as ue

M=ue.MaterialEditingLibrary
P=ue.MaterialProperty
A=ue.get_editor_subsystem(ue.EditorAssetSubsystem)

def node(kind,x,y,**props):
    n=M.create_material_expression(mat,getattr(ue,'MaterialExpression'+kind),x,y)
    for key,value in props.items():
        n.set_editor_property(key,value)
    return n

def graph(code,inputs,prop):
    pins=[]
    for key in inputs:
        pin=ue.CustomInput()
        pin.set_editor_property('input_name',key)
        pins.append(pin)
    op=node('Custom',450,1730,code=code,inputs=pins,output_type=ue.CustomMaterialOutputType.CMOT_FLOAT3)
    for key,src in inputs.items():
        if not M.connect_material_expressions(src,'',op,key):
            raise RuntimeError(key)
    if not M.connect_material_property(op,'',prop):
        raise RuntimeError(path)

def vector(name,y):
    return node('VectorParameter',-400,y,parameter_name=name,default_value=ue.LinearColor(0,0,0,1))

for folder in ('S5_02','Fleet/Summit','Fleet/Larch'):
    base='/Game/Ridgebound/'+folder+'/M_S5_'
    for kind in ('Pneumatic','Sills'):
        path=base+kind
        if A.does_asset_exist(path):
            if A.get_metadata_tag(A.load_asset(path),'TireGraph')!='1':
                raise RuntimeError(path)
            continue
        mat=A.duplicate_asset(base+'Body',path)
        if not mat:
            raise RuntimeError(path)
        pos=node('WorldPosition',-400,1510)
        if kind=='Pneumatic':
            graph("""
float3 p=Pos.xyz-Hub.xyz;
float z=dot(p,Up.xyz);
float y=dot(p,Axle.xyz);
float lift=max(0,Compression-41.1-z);
float bulge=smoothstep(24,36,-z)*smoothstep(6,13,abs(y));
return Up.xyz*lift+Axle.xyz*(sign(y)*Compression*0.46*bulge);
""",dict(Pos=pos,Hub=vector('Hub',1700),Up=vector('WheelUp',1900),Axle=vector('Axle',2100),
         Compression=node('ScalarParameter',-400,2330,parameter_name='Compression')),P.MP_WORLD_POSITION_OFFSET)
        else:
            # Object space keeps the splatter attached through pitch, yaw and roll.
            graph("""
float3 p=Pos.xyz-Origin.xyz;
float3 local=float3(dot(p,ForwardDir.xyz),dot(p,RightDir.xyz),dot(p,cross(ForwardDir.xyz,RightDir.xyz)));
float arch=abs(abs(local.x)-BaseCm);
float reach=saturate((120-local.z-0.29*arch)*0.02)*smoothstep(60,88,abs(local.y));
float coverage=0;
[unroll] for(int i=0;i<2;i++){
 float2 uv=local.xz*(i==0?.16:.49);
 uv.x+=local.z*.024*sign(local.x);
 float2 cell=floor(uv);
 float3 h=frac(cell.xyx*float3(.1031,.1030,.0973));
 h+=dot(h,h.yzx+33.33);
 float3 r=frac((h.xxy+h.yzz)*h.zyx);
 float2 d=frac(uv)-(.28+.44*r.xy);
 float radius=.05+.21*r.y;
 float drop=1-smoothstep(radius*.65,radius,length(d));
 coverage=max(coverage,drop*saturate((Film*reach-r.z)*9));
}
return lerp(Original.rgb,float3(.118,.057,.024),coverage*.92);
""",dict(Pos=pos,Origin=vector('OriginCm',1700),ForwardDir=vector('ForwardDir',1900),
         RightDir=vector('RightDir',2110),BaseCm=node('ScalarParameter',-400,2300,parameter_name='BaseCm'),
         Film=node('ScalarParameter',-400,2500,parameter_name='Mud'),
         Original=M.get_material_property_input_node(mat,P.MP_BASE_COLOR)),P.MP_BASE_COLOR)
        M.recompile_material(mat)
        A.set_metadata_tag(mat,'TireGraph','1')
        if not A.save_loaded_asset(mat,False):
            raise RuntimeError(path)
        ue.log('TireGraph '+path)
