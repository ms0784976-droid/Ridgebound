"""Bake the measured finish library and tire-plume fields to UV textures."""
from common import *
folder=ROOT/'Game'/'Textures'
def bake(name,data,space='Non-Color'):
    H,W,_=data.shape
    im=bpy.data.images.new('T_S5_'+name,W,H,alpha=False)
    im.colorspace_settings.name=space
    im.pixels.foreach_set(np.ascontiguousarray(np.dstack([data,np.ones((H,W))]),dtype='f').ravel())
    im.filepath_raw=str(folder/(im.name+'.png'));im.file_format='PNG';im.save()
    im.pack()
    return im
def maps():
    albedo=np.zeros((256,256,3));orm=np.zeros_like(albedo)
    for i,(key,(hex,r,m)) in enumerate(palette.items()):
        region=np.s_[64*(i//4):64*(i//4+1),64*(i%4):64*(i%4+1)]
        albedo[region]=[int(hex[j:j+2],16)/255 for j in (0,2,4)];orm[region]=[1,r,m]
    bake('BaseColor',albedo,'sRGB');bake('ORM',orm)
    rng=np.random.default_rng(69+I)
    HUB=car.wb/2
    H=1024;W=2048
    Y,X=np.mgrid[0:H,0:W].astype('f')
    def noise(freq):
        # bilinear octave, pixel coordinates
        v=rng.random((H//freq+2,W//freq+2),dtype='f')
        i=(X/freq).astype('i');j=(Y/freq).astype('i')
        a=X/freq-i;b=Y/freq-j
        return mix(mix(v[j,i],v[j,i+1],a),mix(v[j+1,i],v[j+1,i+1],a),b).astype('f')
    broad=noise(38)*.48+noise(14)*.27+noise(7)*.25
    grain=noise(3)*.48+noise(1)*.52
    V=Y/H;U=X/W
    # lateral projection lower 60%, front and rear ends and rotating wheel above
    side=V<.6;wheel=(V>=.6)&(U>.76)
    x=(U-.5)*5.89;z=np.where(side,(V-.025)*4.15,(V-.62)*5.89)
    plume=np.zeros_like(x);lip=np.zeros_like(x)
    for c in [-HUB,HUB]:
        plume+=np.exp(-((x-c+.48+.44*z)/(.24+.19*z))**2)*np.exp(-((z-.44)/.48)**2)
        lip+=np.exp(-((np.hypot(x-c,z-.41)-.527)/.116)**2)
    base=np.clip((.71-z)*1.4,0,1)
    coat=np.where(side,base+.77*plume+.58*lip,base+np.where(U<.38,.08,.19))
    radius=np.hypot((U-.88)*4,(V-.80)*2.45)
    coat=np.where(wheel,.24+.54*(radius>.27),coat)
    # trailing streaks and graded specks lofted off the shoulders
    flecks=noise(2)*.6+grain*.4
    veil=np.exp(-((z-.74)/.43)**2)
    tail=np.maximum(*[np.exp(-((x-c+.9+.64*(z-.65))/.52)**2) for c in (-HUB,HUB)])
    coat+=np.where(side,.31*tail*veil,.0)
    coat+=np.where(wheel,0,1.09*(flecks>.785)*veil+.71*(noise(5)>.766)*veil*(.42+tail))
    dust=np.clip(.26+.48*coat+.6*(broad-.4)+.17*(grain-.5),0,1)
    spray=coat+1.25*(broad-.5)+.89*(grain-.55)
    mud=np.clip((spray-.46)*5,0,1)*(.75+.25*grain)
    wet=np.clip(.11+.52*coat+.48*broad+.18*grain,0,1)
    # Mist fans from both axles, pulled back at the top. Pool fine beads around
    # broken-edged clots; use pixel-space patches so the bake remains CPU friendly.
    spray=np.zeros_like(mud)
    for axle in (HUB,-HUB):
        for i in range(1700):
            height=.34+1.01*rng.beta(1.2,2.27)
            length=rng.gamma(1.31,.29)
            cx=axle-.21-.46*height-length+.26*rng.normal()
            px=round((cx/5.89+.5)*W);py=round((height/4.15+.025)*H)
            if px<16 or px>W-16 or py<16 or py>.52*H:continue
            radius=.48+min(5.6,rng.pareto(1.64))*(1.15-height*.48)
            a=int(min(14,2+radius*2.7));box=np.s_[py-a:py+a+1,px-a:px+a+1]
            du=X[box]-px;dv=Y[box]-py
            rr=np.hypot((du+dv*.83)*1.04,dv*rng.uniform(.5,1.11))
            blob=np.clip((radius*(.7+.69*grain[box])-rr)*2+.45,0,1)
            spray[box]=np.maximum(spray[box],blob*rng.uniform(.64,1.))
    mud=np.maximum(mud*(.83+.2*grain),spray)
    mud=np.maximum(mud,np.where(side,np.clip((lip-.29)*1.28,0,1)*(.65+.35*grain),0))
    wet=np.clip(wet*.69+.27*spray+.21*mud+.08*grain,0,1)
    # Reserve clean space outside the exterior projection for cabin finishes.
    mud[:5,:10]=0;wet[:5,:10]=0;dust[:5,:10]=0
    bake('DustMudWet',np.stack([dust,mud,wet],axis=2))
def assign_uv(ob):
    me=ob.data;mat=me.materials[0].name
    index=list(palette).index(mat)
    uv=me.uv_layers.new(name='Finish')
    field=me.uv_layers.new(name='Weathering')
    from wheels import pivots as hubs
    hub=hubs.get(ob.get('drive').replace('Brake','Wheel'))
    points=[ob.matrix_world@v.co for v in me.vertices]
    cabin=any(c.name.startswith('10 Cabin') for c in ob.users_collection)
    for poly in me.polygons:
        p=ob.matrix_world@poly.center
        cap=(abs(p.x)>car.wb/2+.675 and abs(poly.normal.x)>.48)
        for li in poly.loop_indices:
            x,y,z=points[me.loops[li].vertex_index]
            if hub and ob.get('drive')!='Trailer':
                a=.88+(x-hub[0])/4;b=.80+(z-hub[2])/2.45
            elif cap:
                a=(.19 if x>0 else .57)+y/6.5;b=.62+z/5.89
            else:
                a=.5+x/5.89;b=.025+z/4.15
            if heavy and not ob.get('drive').startswith(('Wheel','Brake')):
                u=(x+H-.105)
                if ob['drive']=='Trailer':
                    a=.12+.76*sat((u+7.82)/8.72)
                    b=.025+min(z,2.26)/4.15
                elif cap:
                    a=(.19 if x>0 else .57)+y/8.1;b=.62+min(z,2.17)/5.89
                else:a=.50+x/7.05;b=.025+min(z,2.25)/4.15
            if cabin:a,b=.002,.002
            a=sat(a);b=sat(b)
            field.data[li].uv=(a,b)
            # Small, nonzero face islands inside a constant material swatch
            f=2*pi*(li-poly.loop_start)/poly.loop_total
            uv.data[li].uv=((index%4+.5+.23*cos(f))/4,(index//4+.5+.23*sin(f))/4)
    me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
def weather():
    control=bpy.data.objects.new('Surface controls',None);S.collection.objects.link(control)
    for k in ('Dust','Mud','Wet'):
        control[k]=0.0;control.id_properties_ui(k).update(min=0.0,max=1.0)
    for key,m in M.items():
        nt=m.node_tree;p=shader(m)
        def node(t,x,y):
            a=nt.nodes.new('ShaderNode'+t);a.location=(x,y);return a
        def wire(x,y):nt.links.new(x,y)
        uv=node('UVMap',-1580,500);uv.uv_map='Weathering'
        im=node('TexImage',-1370,500);im.image=bpy.data.images['T_S5_DustMudWet']
        wire(uv.outputs[0],im.inputs[0]);sep=node('SeparateColor',-1060,500);wire(im.outputs[0],sep.inputs[0])
        for i,name in enumerate(('Dust','Mud','Wet')):
            v=node('Math',-826,530-i*220);v.operation='MULTIPLY';wire(sep.outputs[i],v.inputs[0]);v.label=name
            driver=v.inputs[1].driver_add('default_value').driver;var=driver.variables.new();var.name='amount';var.type='SINGLE_PROP'
            var.targets[0].id=control;var.targets[0].data_path='["'+name+'"]'
            driver.expression='amount*'+str((.43,.83,.95)[i]*(.24 if key in ('Glass','Lens') else 1.0))
            color=node('MixRGB',-600+195*i,790);wire(v.outputs[0],color.inputs[0])
            rough=node('MixRGB',-600+195*i,511);wire(v.outputs[0],rough.inputs[0])
            if i==0:
                color.inputs[1].default_value=rgb(palette[key][0])
                rough.inputs[1].default_value=(palette[key][1],)*3+(1,)
            else:
                wire(last.outputs[0],color.inputs[1]);wire(lastr.outputs[0],rough.inputs[1])
            color.inputs[2].default_value=rgb(('B19978','503729','8E847D')[i])
            if i==2:color.blend_type='MULTIPLY'
            rough.inputs[2].default_value=( (.79,.88,.155)[i],)*3+(1,)
            last=color;lastr=rough
            if i==1:
                bump=node('Bump',-300,-260);wire(v.outputs[0],bump.inputs['Height'])
                bump.inputs['Strength'].default_value=.42;bump.inputs['Distance'].default_value=.006
                wire(bump.outputs[0],p.inputs['Normal'])
                metal=node('Math',-310,197);metal.operation='MULTIPLY_ADD'
                metal.inputs[1].default_value=-palette[key][2];metal.inputs[2].default_value=palette[key][2];wire(v.outputs[0],metal.inputs[0]);wire(metal.outputs[0],p.inputs['Metallic'])
        # Soil suppresses clearcoat; a wet film restores part of the gloss via roughness.
        if key=='Paint':
            coat=node('Math',-119,-501);coat.operation='MULTIPLY_ADD'
            coat.inputs[1].default_value=-.58;coat.inputs[2].default_value=.58
            wire(bump.inputs['Height'].links[0].from_socket,coat.inputs[0]);wire(coat.outputs[0],p.inputs['Coat Weight'])
        wire(last.outputs[0],p.inputs['Base Color']);wire(lastr.outputs[0],p.inputs['Roughness'])
    return control
def dirty(d=.63,m=1.,w=.8):
    o=bpy.data.objects['Surface controls']
    for k,v in zip(('Dust','Mud','Wet'),(d,m,w)):o[k]=float(v)
    o.update_tag();bpy.context.view_layer.update()
