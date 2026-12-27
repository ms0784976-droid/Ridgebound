// Lightweight WebGL2 viewer for the same world, vehicle meshes and poses used
// by the game module. Coordinates are metres, X forward, Y right, Z up.
async function createView(canvas, e, images) {
  'use strict';
  const gl = canvas.getContext('webgl2', {alpha:false, antialias:!window.localSurface, powerPreference:'high-performance'});
  if (!gl) throw new Error('WebGL 2 is required to draw Blackpine.');

  // Decode after the shaders have linked. Only one decoded source texture
  // is alive at a time, even when a full 4K region is requested.
  async function bitmap(uri,flip=false){
    const at=uri.indexOf(','),format=uri.slice(5,uri.indexOf(';'));
    const str=uri.slice(at+1);
    let bytes;
    if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(str);
    else {
      const raw=atob(str);bytes=new Uint8Array(raw.length);
      for(let j=0;j<raw.length;j++)bytes[j]=raw.charCodeAt(j);
    }
    return createImageBitmap(new Blob([bytes],{type:format}),{
      imageOrientation:flip?'flipY':'from-image',premultiplyAlpha:'none'
    });
  }
  function program(vs, fs) {
    const p = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader, '#version 300 es\nprecision highp float;\n' + text);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      gl.attachShader(p,shader);
      gl.deleteShader(shader);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)||'Graphics resources unavailable during shader linking');
    const u = {program:p};
    for (let i=0; i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS); i++) {
      const key = gl.getActiveUniform(p,i).name;
      u[key] = gl.getUniformLocation(p,key);
    }
    return u;
  }
  const light = `
    const vec3 sun = normalize(${['vec3(.74,-.49,.57)','vec3(.55,-.71,.73)','vec3(.61,-.68,.46)','vec3(.72,-.58,.42)'][regionID]});
    const vec3 sunR = normalize(vec3(sun.y,-sun.x,0));
    const vec3 sunU = cross(sun,sunR);
    uniform vec3 center;
    vec3 wind(vec3 p,vec3 coord,float clock){
      if(abs(coord.z-8.)>.01)return p;
      float v=1.-fract(coord.y*4.);
      float strength=coord.y>.49?.073:.165;
      float gust=sin(p.x*.47+p.y*.36+clock*1.34)+.33*sin(p.y*1.1+clock*2.46);
      p.xy+=strength*vec2(gust,.34*gust)*v*v;
      return p;
    }
    vec3 lightPos(vec3 p) {
      vec3 d = p-center;
      return vec3(dot(d,sunR)/36., dot(d,sunU)/36., -dot(d,sun)/100.);
    }
  `;
  const camera = `
    uniform vec3 eye, forward, rightDir, up;
    uniform vec2 lens;
  `;
  const object = `
    layout(location=0) in vec3 pos;
    layout(location=3) in vec3 coordinates;
    uniform vec3 offset;
    uniform mat3 rotation;
  `;
  const grade = `
    uniform sampler2D grain;
    uniform float elapsed;
    float noise2(vec2 p) { return texture(grain,p/256.).r; }
    uniform sampler2D probe;
    uniform bool reflectPass;
    vec3 skydome(vec3 r){
      vec2 tc=vec2(.595+atan(r.y,r.x)*.159155+.101,
                    .5-asin(clamp(r.z,0.,1.))*.31831);
      vec3 hdr=texture(probe,tc).rgb;
      float grey=dot(hdr,vec3(.25,.65,.1));
      if(${regionID}==1||${regionID}==3)hdr=mix(hdr,vec3(.99,1.04,1.07)*grey,.54);
      return hdr;
    }
    vec3 haze(vec3 ray){
      float glow=pow(max(0.,dot(ray,sun)),4.);
      vec3 fog=${regionID}==2?vec3(.79,.689,.581):${regionID}==1?vec3(.675,.77,.847):${regionID}==3?vec3(.637,.694,.677):vec3(.592,.679,.706);
      return mix(fog,vec3(.975,.854,.687),glow*.64);
    }
    vec3 finish(vec3 color,vec2 xy) {
      vec3 c=max(vec3(0.),color);
      c=mix(c,1.-.25*exp(-4.*max(vec3(0.),c-.75)),step(.75,c));
      c=mix(vec3(dot(c,vec3(.27,.59,.14))),c,.93);
      c+=vec3(-.006,.005,.012)*(1.-smoothstep(.08,.57,c.g));
      return clamp((c-.37)*1.066+.375,.0,1.)*(1.-.067*dot(xy,xy));
    }
  `;
  const sky = program(`
    out vec2 uv;
    void main(){
      uv=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
      gl_Position=vec4(uv,1.,1.);
    }`,camera+light+grade+`
    in vec2 uv;
    out vec4 result;
    void main(){
      vec3 ray=normalize(forward + rightDir*uv.x*lens.x + up*uv.y*lens.y);
      if(reflectPass)ray.z=-ray.z;
      float facing=max(dot(ray,sun),0.);
      vec3 fog=haze(ray);
      vec3 c=skydome(ray);
      vec2 az=normalize(ray.xy+vec2(.0001))*9.;
      float h=.018+.16*noise2(az*.24)+.074*noise2(az)+.031*noise2(az*3.)+.009*noise2(az*9.);
      h*=${regionID}==3?.19:${regionID}==2?.73:${regionID}==1?1.68:1.;
      vec2 topo=vec2(atan(ray.y,ray.x)*40.74,ray.z*43.);
      float striae=.48*noise2(topo+noise2(topo*.5)*2.)+.31*noise2(topo*3.)+.21*noise2(topo*9.);
      float lower=smoothstep(h-.004,h+.003,ray.z);
      vec3 peak=mix(vec3(.328,.397,.46),fog,.48+striae*.17);
      float flank=smoothstep(-.015,.002,ray.z-h*.72+.03*noise2(az*1.75));
      peak=mix(mix(vec3(.234,.302,.351),fog,.58+.11*striae),peak,flank);
      if(${regionID}==1)peak=mix(peak,vec3(.92,.934,.941),smoothstep(.212,.267,ray.z+.11*striae));
      c=mix(peak,c,lower);
      c=mix(fog,c,smoothstep(-.006,.155,ray.z));
      c+=vec3(1.,.82,.555)*(.144*pow(facing,17.)+.55*pow(facing,293.));
      result=vec4(finish(c,uv),1.);
    }`);
  const shadow=program(object+light+`
    uniform float elapsed;
    out vec3 surface;
    void main(){surface=coordinates;gl_Position=vec4(lightPos(wind(rotation*pos+offset,coordinates,elapsed)),1.);}
  `,`
    in vec3 surface;
    uniform sampler2D flora;
    void main(){if(surface.z>7.5 && surface.z<8.5 && texture(flora,surface.xy).a<.26)discard;}
  `);
  const scene = program(object+camera+light+`
    uniform bool reflectPass;
    uniform float elapsed;
    layout(location=1) in vec3 normal;
    layout(location=2) in vec3 color;
    out vec3 p,n,albedo,localPos,surface;
    void main(){
      p=wind(rotation*pos+offset,coordinates,elapsed);
      n=rotation*normal;
      localPos=pos;surface=coordinates;
      albedo=color;
      vec3 d=p-eye;if(reflectPass)d.z=8.-p.z-eye.z;
      float z=dot(forward,d);
      gl_Position=vec4(vec2(dot(rightDir,d),dot(up,d))/lens,z*1.00069-.24008,z);
    }
  `,camera+light+grade+`
    precision highp sampler2DShadow;
    uniform sampler2DShadow shadowMap;
    uniform vec2 viewport;
    uniform vec3 truck;
    uniform vec2 heading;
    uniform float vehicle;
    in vec3 p,n,albedo,localPos,surface;
    uniform highp sampler2DArray tiles;
    uniform float mudCover, headlights,braking;
    uniform sampler2D finishPaint,finishORM,soil,geoAlbedo,geoNormal;
    uniform bool useGeo,fine;
    uniform sampler2D flora,laneField,poolMap;
    uniform highp sampler2DArray micro;
    uniform vec3 weather;
    out vec4 result;
    float shadows(vec3 N) {
      vec3 coord=lightPos(p+N*.027)*.5+.5;
      coord.z-=.00026;
      float edge=max(abs(coord.x-.5),abs(coord.y-.5));
      if(edge>=.5) return 1.;
      vec2 k=vec2(.00059,.00029);
      float lit=texture(shadowMap,coord+vec3(k,0.))+texture(shadowMap,coord-vec3(k,0.))+
                texture(shadowMap,coord+vec3(k.y,-k.x,0.))+texture(shadowMap,coord-vec3(k.y,-k.x,0.));
      return mix(.25*lit,1.,smoothstep(.41,.49,edge));
    }
    void main(){
      vec3 V=eye-p;if(reflectPass)V.z=8.-eye.z-p.z;
      float dist=length(V);
      V/=max(dist,.001);
      vec3 N=normalize(n);
      vec3 a=albedo;
      int kind=int(surface.z+.5);
      vec2 suv=surface.xy;
      if(reflectPass&&(p.z<4.01||kind==9))discard;
      bool fir=kind==8;
      if(fir){
        vec4 spruce=texture(flora,suv,-.39);
        if(spruce.a<.265)discard;
        a*=spruce.rgb*1.17/max(.77,spruce.a);
        N=normalize(vec3(.08,.09,.69)+abs(n)*.47);
      }
      float visibility=shadows(N);
      vec2 at=p.xy+vec2(.263,.747)*p.z;
      vec2 d=p.xy-truck.xy;
      vec2 local=vec2(dot(d,heading),dot(d,vec2(-heading.y,heading.x)));
      float ao=1.;
      float shoulderFade=0.;float gloss=0.;
      float shine=0.;
        // Stable, metre-scale mottling on the track, mica and gravel flecks.
        float large=noise2(at*1.86);
        float medium=noise2(at*15.11);
        float fleck=noise2(at*58.6);
      if(vehicle<.5){
        a*=.60+.24*large+.26*medium+.30*fleck;
        a+=.102*smoothstep(.83,.94,fleck)*medium;
        if(N.z>.65 && albedo.r>albedo.g && albedo.r<.68){
          float line=noise2(at*vec2(1.,8.)+vec2(medium*.33,large*.57));
          a*=.874+.252*line;
          gloss=smoothstep(.52,.83,large*.61+medium*.39)*.44;
          a*=1.-gloss*.43;
        }
        if((kind>=1&&kind<=7)||kind==16){
          vec3 basis=abs(N.z)>.57?vec3(1.,0.,0.):(abs(N.x)>abs(N.y)?vec3(0.,1.,0.):vec3(1.,0.,0.));
          vec3 tangent=normalize(basis-dot(basis,N)*N);
          float index=kind==16?12.:float(kind-1)*2.;
          vec2 st=suv+vec2(.016*noise2(at*.61),.013*noise2(at*.77));
          vec3 tex=texture(tiles,vec3(st,index),-.48).rgb;
          vec3 norm=texture(tiles,vec3(st,index+1.)).xyz*2.-1.;
          if(kind==3||kind==4||kind==5){
            if(fine&&kind!=5){
              float k=kind==3?2.:(abs(n.z)<.54?8.:0.);
              tex=texture(micro,vec3(st,k),-.4).rgb;
              norm=texture(micro,vec3(st,k+1.),-.34).rgb*2.-1.;
            }
            if(kind==4){
              vec3 weights=pow(abs(N),vec3(5.));
              weights/=max(.001,weights.x+weights.y+weights.z);
              vec3 q=p*.216;
              vec3 stone=fine?texture(micro,vec3(q.yz,8.)).rgb*weights.x+texture(micro,vec3(q.xz,8.)).rgb*weights.y+texture(micro,vec3(q.xy,0.)).rgb*weights.z:tex;
              tex=mix(tex,stone,.73);
              float stratum=sin(p.z*7.8+p.x*.55+large*4.+medium*.97);
              tex*=.83+.32*large+.056*stratum;
              if(${regionID}==2)tex*=vec3(1.22,.84,.67)*(.82+.21*smoothstep(.6,.95,stratum));
            }
            a=tex*(.53+.79*albedo)*(.78+.25*medium+.18*large);
            N=normalize(N+.89*(tangent*norm.x-cross(N,tangent)*norm.y));
            gloss=kind==4?.092:.035;
          }else{
            float edge=abs(texture(laneField,(p.xy+vec2(1416.5,2016.5))/4033.).r*255.-128.)/15.;
            float nearest=texelFetch(laneField,ivec2(clamp(floor(p.xy+vec2(1416.5,2016.5)),vec2(0.),vec2(4032.))),0).r;
            if(abs(nearest*255.-128.)>89.)edge=8.;
            float wiggle=(medium-.5)*.29+(large-.5)*.62+(fleck-.5)*.11;
            float shoulder=smoothstep(2.54,4.44,edge+wiggle*2.3);
            if(kind==6&&edge>5.8)shoulder=mix(shoulder,.42,smoothstep(5.8,7.8,edge));
            shoulderFade=shoulder;
            float track=1.-smoothstep(.132,.45,abs(edge-.91+wiggle*.32));
            float worn=1.-smoothstep(.8,2.78,edge+.6*wiggle);
            vec2 uv=p.xy*.23+vec2(.032*large,.024*medium);
            vec2 uv2=mat2(.71,.704,-.704,.71)*p.xy*.117+vec2(.27,.55);
            vec3 localGround=useGeo?texture(geoAlbedo,uv,-.36).rgb:texture(tiles,vec3(uv,${regionID}==2?10.:${regionID}==3?12.:2.)).rgb;
            vec3 localDetail=useGeo?texture(geoNormal,uv,-.32).rgb:texture(tiles,vec3(uv,3.)).rgb;
            if(useGeo)localGround=mix(localGround,texture(geoAlbedo,uv2).rgb,.4*smoothstep(.23,.71,large));
            float stone=smoothstep(.34,.79,medium*.48+large*.34+fleck*.18);
            vec3 gravel=fine?texture(micro,vec3(uv*1.14,6.)).rgb:texture(tiles,vec3(uv,10.)).rgb;
            vec3 soilA=fine?texture(micro,vec3(uv2*1.79,4.)).rgb:texture(tiles,vec3(uv2*1.79,0.)).rgb;
            vec3 soilN=fine?texture(micro,vec3(uv2*1.79,5.)).rgb:texture(tiles,vec3(uv2*1.79,1.)).rgb;
            vec3 road=mix(soilA,gravel,(.1+.53*stone)*(${regionID}==3?.4:1.));
            if(${regionID}==2)road=mix(road,localGround,.48);
            if(${regionID}==1)road=mix(road,localGround,.56);
            if(${regionID}==0)localGround*=mix(vec3(.66,.8,.48),vec3(.74,.86,.62),large);
            tex=mix(road,localGround,shoulder);
            norm=mix(soilN,localDetail,shoulder*.74+.18)*2.-1.;
            float saturation=${regionID}==3?.536:${regionID}==0?.37:${regionID}==1?.19:.05;
            float wet=clamp(saturation+(.53-large)*.46+(.56-noise2(at*.49))*.88+wiggle*.32+.22*track-.34*shoulder,0.,1.);
            float bog=kind==16?1.:smoothstep(.066,.335,surface.z-float(kind));
            if(${regionID}==3)bog=max(bog,.53*(1.-shoulder));
            wet=mix(wet,.743+.173*large,bog);
            tex=mix(tex,gravel,.18*(1.-shoulder)*(.52+fleck));
            if(${regionID}==3)tex=mix(tex,localGround,.56*(1.-shoulder));
            if(bog>.001)tex=mix(tex,texture(tiles,vec3(uv,12.)).rgb,.72*bog);
            if(kind==16)tex*=vec3(.84,.69,.58);
            if(kind!=16)tex*=mix(vec3(1.09,.954,.858),vec3(1.),shoulder);
            float pool=smoothstep(.716,.885,wet+.078*norm.y+.098*(fleck-.5))*worn;
            if(${regionID}==2)pool*=.07;
            if(${regionID}==1)pool*=.28;
            float rutShadow=1.-track*(.15+.136*wet+.075*medium);
            N=normalize(N+(tangent*norm.x-cross(N,tangent)*norm.y)*(.84+.29*medium));
            N=normalize(mix(N,vec3(.02*(medium-.5),.028*(fleck-.5),1.),pool*.983));
            a=tex*(.76+.21*large+.24*medium+.21*fleck)*rutShadow*(1.-.41*wet);
            if(${regionID}==2)a*=vec3(1.07,.94,.86);
            if(${regionID}==1)a*=1.-.26*track;
            if(${regionID}==0||${regionID}==3){
              float hp=1.-smoothstep(.022,.095,abs(edge-1.18+wiggle*.13));
              a*=1.+hp*.134-.081*track;
            }
            gloss=.047+.29*wet*wet+.53*pool;
            vec3 refl=reflect(-V,N);
            a+=mix(vec3(.065,.081,.073),skydome(refl),smoothstep(.01,.25,refl.z))*pool*(.10+.44*pow(1.-max(dot(N,V),0.),3.));
          }
        }
        if(fir){
          float distanceFromRoot=1.-fract(suv.y*4.);
          a*=.72+.44*distanceFromRoot;
          gloss=.024;
        }
        vec2 b=max(abs(local)-vec2(1.72,.73),vec2(0.));
        vec2 wheel=(abs(local)-vec2(${(currentCar.wb/2).toFixed(4)},${(currentCar.track/2).toFixed(4)}))*vec2(2.6,3.9);
        ao=1.-(.47*exp(-2.2*dot(b,b))+.44*exp(-dot(wheel,wheel)))*
           (1.-smoothstep(.19,.91,p.z-truck.z));
      } else if(kind>=20) {
        float id=float(kind-20);
        vec2 st=(vec2(mod(id,4.),floor(id*.25))+.5)*.25;
        vec3 base=texture(finishPaint,st).rgb;
        vec3 orm=texture(finishORM,st).rgb;
        vec3 w=texture(soil,suv).rgb*weather*vec3(.43,.83,.95);
        if(kind==23||kind==34)w*=.24;
        a=mix(base,vec3(.71,.60,.46),w.r);
        a=mix(a,vec3(.32,.212,.15),w.g);
        a*=1.-.38*w.b;
        gloss=1.-mix(mix(mix(orm.g,.79,w.r),.86,w.g),.155,w.b);
        if(dot(N,V)<0.)N=-N;
        vec3 refl=reflect(-V,N);
        float tree=texture(tiles,vec3(fract(refl.xy*2.),14.)).a;
        vec3 env=mix(vec3(.14,.143,.123),mix(skydome(refl),vec3(.12,.175,.159),tree*.57),smoothstep(-.11,.36,refl.z));
        a+=env*gloss*(.09+.26*orm.b+.43*pow(1.-abs(dot(N,V)),3.));
        if(kind==28)shine=headlights*.57+braking*2.53;
        if(kind==29)shine=headlights*1.18;
        ao=.63+.37*smoothstep(.08,.67,p.z-truck.z);
      } else {
        float high=clamp((p.z-truck.z)*.49,0.,1.);
        ao=.61+.39*smoothstep(.08,.59,high);
        gloss=.43;
        if(a.b>a.r+.067 && a.g>a.r+.04) {
          vec3 skyDir=reflect(-V,N);
          vec2 az=skyDir.xy*51.;
          float trees=.13*noise2(az)+.28*noise2(az*.35)+.048*noise2(az*5.);
          float reflection=smoothstep(-.03,.027,skyDir.z-trees);
          a+=vec3(.23,.308,.337)*(.28+.72*reflection)*smoothstep(-.17,.5,skyDir.z);
          gloss=.93;
        } else if(localPos.z<1.26 && localPos.z>.42){
          vec2 panels=(localPos.xy+vec2(.43,-.767)*localPos.z);
          float grime=noise2(panels*5.)*.35+noise2(panels*35.)*.65;
          float wear=smoothstep(.87,1.04,grime+.68*(1.11-localPos.z));
          a=mix(a,vec3(.30,.22,.143),.64*wear);
          gloss*=1.-wear;
        }
        if(kind==10||kind==12||kind==13){
          vec3 soil=texture(tiles,vec3(suv*1.75,12.)).rgb;
          float amount=clamp(mudCover*(1.1+noise2(suv*18.))*(kind==13?1.:clamp(1.5-localPos.z,0.,1.)),0.,1.);
          float splat=noise2(suv*59.)*.42+noise2(suv*11.)*.48+.16*noise2(suv*140.);
          amount=clamp(amount+smoothstep(.64,.9,splat)*clamp(1.53-localPos.z,0.,1.),0.,1.);
          a=mix(a,soil*.71,amount);
          gloss=kind==10?.43:kind==12?.56:.18;
          if(kind==10){
            vec3 ray=reflect(-V,N);
            float tree=texture(tiles,vec3(fract(ray.xy*2.),14.)).a;
            a+=mix(vec3(.10,.16,.15),haze(ray)*.35,1.-tree)*(.22+.52*pow(1.-abs(dot(V,N)),3.));
          }
        }
        if(kind==11){
          vec3 r=reflect(-V,N);
          float foliage=texture(tiles,vec3(fract(r.xy*1.8+vec2(.23,.53)),14.)).a;
          float line=.04+.23*noise2(r.xy*9.)+.05*noise2(r.xy*33.);
          a+=smoothstep(line-.015,line+.01,r.z)*vec3(.18,.207,.214);
          a=mix(a,mix(haze(r),vec3(.06,.12,.13),foliage),.14+.31*max(0.,r.z));
          gloss=.83;
        }
        if(a.r>.85 && a.g<.35) shine=.40;
        if(a.r>.97 && a.g>.71) shine=.32;
      }
      float lightFactor=max(dot(N,sun),0.)*visibility;
      vec3 env=vec3(.504,.602,.683)*(.795+.224*N.z);
      if(${regionID}==1){
        float snow=smoothstep(.28,.89,N.z);
        if(kind==2||kind==1||kind==6||kind==4||kind==7)
          a=mix(a,vec3(.74,.865,.98)*(.73+.18*large+.21*medium+.24*dot(a,vec3(.333))),snow*(kind==4?.64:mix(.36,.79,shoulderFade)));
        if(fir)a=mix(a,vec3(.74,.82,.92),.16*smoothstep(.4,.73,medium+.25*fleck));
      }
      if(${regionID}==2&&(kind==2||kind==1||kind==6||kind==4||kind==7))
        a=mix(a,vec3(.736,.394,.209)*(.38+.43*large+.5*dot(a,vec3(.333))),kind==4?.19:.28);
      vec3 color=a*(env+(${regionID}==3?vec3(.63,.596,.486):${regionID}==1?vec3(.86,.835,.765):vec3(.95,.771,.558))*lightFactor + shine)*ao;
      if(fir){
        color*=vec3(.948,1.,.941);
        color+=a*visibility*pow(max(dot(-V,sun),.0),3.)*vec3(.34,.304,.135);
      }
      float glint=max(dot(normalize(V+sun),N),0.);
      color+=gloss*visibility*vec3(1.,.843,.586)*pow(glint,43.)*.67;
      color+=gloss*pow(1.-max(dot(N,V),0.),4.)*vec3(.245,.326,.347)*ao;
      if(vehicle<.5 && local.x>2.16){
        float radial=length(vec2(max(abs(local.y)-.64,0.),p.z-truck.z-1.+local.x*.11));
        float beam=(1.-smoothstep(.2,.50,radial/local.x))*exp(-local.x*.069);
        color+=headlights*vec3(1.,.75,.42)*beam*(.06+.68*a);
      }
      if(kind==9 && abs(p.z-4.)<.036 && !reflectPass){
        vec2 rel=p.xy-truck.xy;
        float ring=length(rel);
        float wake=exp(-.29*ring)*smoothstep(.54,2.3,ring)*(1.-smoothstep(.36,1.5,abs(truck.z-4.)));
        vec2 drift=vec2(elapsed*.36,elapsed*.88);
        vec2 u=p.xy*vec2(2.6,5.3)+drift;
        vec2 rip=vec2(noise2(u),noise2(u.yx*1.45-drift))-.5;
        rip+=.29*(vec2(noise2(u*4.6+drift),noise2(u.yx*4.13))-.5);
        rip+=wake*normalize(rel+vec2(.001))*cos(ring*7.9-elapsed*5.)*1.34;
        vec3 normal=normalize(vec3(rip*(.12+.1*wake),1.));
        vec3 r=reflect(-V,normal);
        vec2 coord=gl_FragCoord.xy/viewport;
        vec3 reflection=texture(poolMap,clamp(coord+rip*vec2(.024,.044),.001,.999)).rgb;
        float fresnel=.11+.83*pow(1.-clamp(dot(V,normal),0.,1.),3.);
        vec3 depth=${regionID}==3?vec3(.163,.192,.132):vec3(.119,.224,.219);
        color=mix(depth*(.62+.34*visibility+.22*large),reflection,.31+fresnel*.64);
        color+=vec3(.99,.898,.672)*pow(max(dot(r,sun),0.),189.)*visibility;
        color+=wake*.146*smoothstep(.42,.58,medium)*smoothstep(.35,.78,fleck);
        color*=.82+.18*ao;
      }
      float fog=1.-exp(-.00149*dist-.000027*dist*dist);
      color+=vec3(1.,.687,.28)*pow(max(dot(-V,sun),0.),12.)*.12;
      fog=mix(fog,1.,smoothstep(135.,198.,dist));
      color=mix(color,haze(-V),fog);
      if(${regionID}==3)color=mix(color,vec3(.64,.703,.682),smoothstep(24.,150.,length(eye-p))*.74);
      if(${regionID}==1)color=mix(color,vec3(.67,.778,.886),smoothstep(17.,149.,length(eye-p))*.62);
      result=vec4(finish(color,gl_FragCoord.xy/viewport*2.-1.),kind==23?.62:kind==34?.18:1.);
    }`);

  // Deterministic tile with mipmaps. Minification keeps the track stable in motion.
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  const grain = new Uint8Array(256*256);
  let seed=2424;
  for (let i=0;i<grain.length;i++) {
    seed=(Math.imul(1664525,seed)+1013904223)>>>0;
    grain[i]=seed>>>24;
  }
  gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,256,256,0,gl.RED,gl.UNSIGNED_BYTE,grain);
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);

  const shadowSize=window.localSurface?2048:1280;
  const depth=gl.createTexture(), fbo=gl.createFramebuffer();
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D,depth);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,shadowSize,shadowSize,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
  for (const [param,value] of [
    [gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
    [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],
    [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL]
  ]) gl.texParameteri(gl.TEXTURE_2D,param,value);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
  gl.drawBuffers([gl.NONE]);
  gl.readBuffer(gl.NONE);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw new Error('Shadow depth buffer unavailable.');
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);

  gl.useProgram(scene.program);
  // All layer files are packaged locally. Full resolution is independent of display DPR.
  const atlas=images.shift(),daylight=images.shift(),extra=images.splice(0,(window.detailLayers||[]).length);
  async function sampler(unit,uri,programs,key) {
    const im=await bitmap(uri);
    gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
    gl.generateMipmap(gl.TEXTURE_2D);
    im.close();
    for(const u of programs){gl.useProgram(u.program);gl.uniform1i(u[key],unit)}
  }
  await sampler(8,atlas,[scene,shadow],'flora');
  await sampler(9,daylight,[scene,sky],'probe');
  gl.useProgram(scene.program);
  gl.uniform1i(scene.micro,extra.length?10:2);
  gl.uniform1i(scene.fine,extra.length?1:0);
  if(extra.length){
    gl.activeTexture(gl.TEXTURE10);gl.bindTexture(gl.TEXTURE_2D_ARRAY,gl.createTexture());
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY,12,gl.RGBA8,2048,2048,extra.length);
    for(let k=0;k<extra.length;k++){
      const tex=await bitmap(extra[k]);
      gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,k,2048,2048,1,gl.RGBA,gl.UNSIGNED_BYTE,tex);
      tex.close();extra[k]=null;
    }
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    const af=gl.getExtension('EXT_texture_filter_anisotropic');
    if(af)gl.texParameterf(gl.TEXTURE_2D_ARRAY,af.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(af.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  }
  // Continuous distance to the two alignments. The shader can soften the shoulder
  // and draw packed dirt in the rolling lanes even where triangles are 2 m wide.
  const sdf=new Uint8Array(4033*4033);sdf.fill(255);
  function segment(x,y,X,Y){
    x+=1416;X+=1416;y+=2016;Y+=2016;
    const a=X-x,b=Y-y,L=1/Math.max(.0001,a*a+b*b);
    for(let j=Math.floor(Math.min(y,Y))-7;j<=Math.max(y,Y)+7;j++)
      for(let i=Math.floor(Math.min(x,X))-7;i<=Math.max(x,X)+7;i++){
        const t=Math.max(0,Math.min(1,((i-x)*a+(j-y)*b)*L)),p=i-x-t*a,q=j-y-t*b;
        const value=15*Math.sqrt(p*p+q*q),k=i+j*4033;
        if(Math.abs(sdf[k]-128)>value)sdf[k]=Math.round(128+((a*q-b*p)<0?-value:value));
      }
  }
  if(freeRide){
    const raw=atob(window.traverse.route),path=new Float32Array(e.memory.buffer,e.field(2),raw.length/4);
    for(let i=0,j=path.length-3;i<path.length;j=i,i+=3)segment(path[j],path[j+1],path[i],path[i+1]);
  }else for(const side of [0,1])for(let x=-100;x<1300;x++)segment(x,e.road(x,side),x+1,e.road(x+1,side));
  gl.activeTexture(gl.TEXTURE12);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
  gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,4033,4033,0,gl.RED,gl.UNSIGNED_BYTE,sdf);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.uniform1i(scene.laneField,12);
  const waterTarget=gl.createFramebuffer(),waterTex=gl.createTexture(),waterZ=gl.createRenderbuffer();
  gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,waterTex);
  const mirrorW=768,mirrorH=432;
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,mirrorW,mirrorH,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  for(let param of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,param,gl.CLAMP_TO_EDGE);
  gl.bindRenderbuffer(gl.RENDERBUFFER,waterZ);
  gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,mirrorW,mirrorH);
  gl.bindFramebuffer(gl.FRAMEBUFFER,waterTarget);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,waterTex,0);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,waterZ);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Water target unavailable');
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.uniform1i(scene.poolMap,11);
  const high=window.localSurface?images.splice(0,2):[];
  const supported=high.length===2&&gl.getParameter(gl.MAX_TEXTURE_SIZE)>=4096;
  gl.uniform1i(scene.useGeo,supported?1:0);
  canvas.dataset.terrain=supported?'4096':'1024';
  if(supported)for(let i=0;i<2;i++){
    const im=await bitmap(high[i]);
    gl.activeTexture(gl.TEXTURE6+i);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
    gl.generateMipmap(gl.TEXTURE_2D);
    const af=gl.getExtension('EXT_texture_filter_anisotropic');
    if(af)gl.texParameterf(gl.TEXTURE_2D,af.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(af.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    gl.uniform1i([scene.geoAlbedo,scene.geoNormal][i],6+i);
    im.close();
  }
  const finishes=images.slice(-3);images=images.slice(0,-3);
  gl.useProgram(scene.program);
  for(let i=0;i<3;i++){
    const im=await bitmap(finishes[i],true);
    gl.activeTexture(gl.TEXTURE3+i);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.uniform1i([scene.finishPaint,scene.finishORM,scene.soil][i],3+i);
    im.close();
  }
  gl.activeTexture(gl.TEXTURE2);
  gl.bindTexture(gl.TEXTURE_2D_ARRAY,gl.createTexture());
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY,11,gl.RGBA8,1024,1024,images.length);
  for(let i=0;i<images.length;i++){
    const im=await bitmap(images[i]);
    if(im.width!==1024||im.height!==1024)throw Error('Unexpected texture size '+i);
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY,0,0,0,i,1024,1024,1,gl.RGBA,gl.UNSIGNED_BYTE,im);
    im.close();images[i]=null;
  }
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  const anisotropic=gl.getExtension('EXT_texture_filter_anisotropic');
  if(anisotropic)gl.texParameterf(gl.TEXTURE_2D_ARRAY,anisotropic.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(anisotropic.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.useProgram(scene.program);gl.uniform1i(scene.tiles,2);
    // Reconstruct linear camera depth to ground props with short contact shadows.
  // Pairs on opposite sides of a flat slope cancel one another.
  const composite=program(`
    out vec2 tc;
    void main(){
      tc=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
      gl_Position=vec4(tc*2.-1.,0.,1.);
    }`,`
    uniform highp sampler2D imageZ;
    uniform sampler2D screen;
    uniform vec2 px;
    in vec2 tc;out vec4 result;
    float heightAt(vec2 uv){return .12004/(1.000345-texture(imageZ,uv).r);}
    float luma(vec3 v){return dot(v,vec3(.299,.587,.114));}
    void main(){
      float d=heightAt(tc);
      vec3 src=texture(screen,tc).rgb;
      float shade=0.;
      float r=clamp(.175/(d*px.y),1.5,19.);
      if(d<76.){
        vec2 v=vec2(.92388,.38268);
        for(int i=0;i<6;i++){
          vec2 delta=v*px*r*(.26+.142*float(i));
          float a=d-heightAt(tc+delta),b=d-heightAt(tc-delta);
          float range=.07+length(delta/px)*d*px.y*2.4;
          float weight=smoothstep(.012,range,a+b);
          shade+=weight*(1.-smoothstep(range,range*2.8,max(abs(a),abs(b))));
          v=mat2(.5,.866025,-.866025,.5)*v;
        }
      }
      vec3 a=texture(screen,tc+vec2(px.x,0)).rgb,b=texture(screen,tc-vec2(px.x,0)).rgb;
      vec3 c=texture(screen,tc+vec2(0,px.y)).rgb,e=texture(screen,tc-vec2(0,px.y)).rgb;
      vec3 avg=(a+b+c+e)*.25;
      float contrast=max(abs(luma(a-b)),abs(luma(c-e)));
      vec3 col=mix(src+(src-avg)*.21,mix(src,avg,.36),smoothstep(.081,.31,contrast));
      col*=1.-shade*.063;
      col+=max(vec3(0.),avg-.82)*.079;
      result=vec4(col,1.);
    }`);
  const sceneTarget=gl.createFramebuffer(),rgb=gl.createTexture(),zBuffer=gl.createTexture();
  let oldW=-1,oldH=-1;
  function allocate(w,h){
    if(w===oldW&&h===oldH)return;
    oldW=w;oldH=h;
    gl.bindFramebuffer(gl.FRAMEBUFFER,sceneTarget);
    for(let i=0;i<2;i++){
      const t=i?zBuffer:rgb;
      gl.activeTexture(gl.TEXTURE13+i);gl.bindTexture(gl.TEXTURE_2D,t);
      gl.texImage2D(gl.TEXTURE_2D,0,i?gl.DEPTH_COMPONENT24:gl.RGBA8,w,h,0,i?gl.DEPTH_COMPONENT:gl.RGBA,i?gl.UNSIGNED_INT:gl.UNSIGNED_BYTE,null);
      for(let p of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,p,gl.CLAMP_TO_EDGE);
      for(let p of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,p,i?gl.NEAREST:gl.LINEAR);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,i?gl.DEPTH_ATTACHMENT:gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);
    }
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Contact target unavailable');
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  const meshes=new Map();
  function upload(id) {
    let mesh=meshes.get(id);
    if (!mesh) {
      mesh={vao:gl.createVertexArray(), buffer:gl.createBuffer()};
      meshes.set(id,mesh);
      gl.bindVertexArray(mesh.vao);
      gl.bindBuffer(gl.ARRAY_BUFFER,mesh.buffer);
      for(let i=0;i<4;i++) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i,3,gl.FLOAT,false,48,12*i);
      }
    } else gl.bindBuffer(gl.ARRAY_BUFFER,mesh.buffer);
    mesh.count=e.mesh(id);
    if (mesh.count>144000) throw new Error('Geometry budget exceeded for mesh '+id);
    if (mesh.count) gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(e.memory.buffer,e.verts(),mesh.count*12),
                                  id===103?gl.DYNAMIC_DRAW:gl.STATIC_DRAW);
  }
  if(!freeRide)for(let i=-1;i<=12;i++) upload(i);
  let sectors=[],prior=-1;
  function stream(x,y){
    const a=Math.floor((x+1536)/128),b=Math.floor((y+2048)/128);
    const key=a+b*40;
    if(prior===key)return;
    prior=key;
    const next=[];
    for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){
      if(Math.abs(i)+Math.abs(j)>3)continue;
      next.push(1000+key+i+40*j);
    }
    for(const id of sectors)if(!next.includes(id)){
      const m=meshes.get(id);
      gl.deleteVertexArray(m.vao);gl.deleteBuffer(m.buffer);meshes.delete(id);
    }
    for(const id of next)if(!meshes.has(id))upload(id);
    sectors=next;
  }
  upload(102);upload(103);
  // Use the inspected corner stream, not the legacy hull. Keep glass for the final pass.
  function unpackS5(){
    const raw=atob(S5.mesh),arr=new Uint8Array(raw.length);
    for(let i=0;i<raw.length;i++)arr[i]=raw.charCodeAt(i);
    const view=new DataView(arr.buffer),counts=new Int32Array(17);
    function key(i){return i>=S5.count*16?16:arr[i+10]}
    for(let i=0;i<arr.length;i+=16)counts[key(i)]++;
    const buffers=Array.from(counts,c=>new Float32Array(c*12));counts.fill(0);
    for(let i=0;i<arr.length;i+=16){
      const k=key(i),f=buffers[k],j=counts[k]*12,h=arr[i+10]*3;counts[k]++;
      for(let a=0;a<3;a++){
        const sign=a===1?-1:1;
        f[j+a]=sign*(view.getInt16(i+2*a,true)*(currentCar.heavy?.0005:.0001)-S5.hubs[h+a]);
        f[j+3+a]=sign*view.getInt8(i+6+a)/127;
      }
      f[j+9]=view.getUint16(i+12,true)/65535;f[j+10]=view.getUint16(i+14,true)/65535;
      f[j+11]=20+arr[i+9];
    }
    buffers.forEach((buf,i)=>{
      const vao=gl.createVertexArray(),buffer=gl.createBuffer();
      gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);gl.bufferData(gl.ARRAY_BUFFER,buf,gl.STATIC_DRAW);
      for(let j=0;j<4;j++){gl.enableVertexAttribArray(j);gl.vertexAttribPointer(j,3,gl.FLOAT,false,48,j*12)}
      meshes.set(200+i,{vao,buffer,count:counts[i]});
    });
  }
  unpackS5();
  if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw Error('Insufficient graphics resources for this quality mode');
  // Keep saves alive during normal navigation, but retire GPU storage on unload.
  addEventListener('pagehide',ev=>{
    if(!ev.persisted)gl.getExtension('WEBGL_lose_context')?.loseContext();
  });
  canvas.addEventListener('webglcontextlost',ev=>{
    ev.preventDefault();
    const notice=document.getElementById('loading');
    notice.hidden=false;notice.textContent='Graphics device disconnected. Reload to resume.';
  });
  const identity=new Float32Array([1,0,0,0,1,0,0,0,1]);
  const matrix=new Float32Array(9);
  const {cos,sin}=Math;
  function pose(v,start) {
    const h=v[start+3],p=v[start+4],r=v[start+5];
    const ch=cos(h),sh=sin(h),cp=cos(p),sp=sin(p),cr=cos(r),sr=sin(r);
    matrix[0]=ch*cp; matrix[1]=sh*cp; matrix[2]=sp;
    matrix[3]=-ch*sp*sr-sh*cr; matrix[4]=-sh*sp*sr+ch*cr; matrix[5]=cp*sr;
    matrix[6]=-ch*sp*cr+sh*sr; matrix[7]=-sh*sp*cr-ch*sr; matrix[8]=cp*cr;
    return matrix;
  }
  function paint(id) {
    const m=meshes.get(id);
    if(!m.count) return;
    gl.bindVertexArray(m.vao);
    gl.drawArrays(gl.TRIANGLES,0,m.count);
  }
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);
  let coverage=.1,previous=0;
  return function draw(v,orbit,distance,height,seconds,lights=true) {
    coverage=Math.max(.1,Math.min(1,coverage+Math.min(.2,seconds-previous)*(.05*v[9]*Math.abs(v[6])-.75*v[11])));
    previous=seconds;
    const width=canvas.clientWidth||window.innerWidth, h=canvas.clientHeight||window.innerHeight;
    const scale=Math.min(window.devicePixelRatio||1, Math.sqrt((supported?8294400:2100000)/(width*h)));
    const wpx=Math.max(1,Math.round(width*scale)),hpx=Math.max(1,Math.round(h*scale));
    if(canvas.width!==wpx||canvas.height!==hpx){canvas.width=wpx;canvas.height=hpx;}
    if(supported)allocate(wpx,hpx);
    const x=v[0],y=v[1],z=v[2], yaw=v[3]+orbit+(currentCar.heavy?.17:0), a=cos(yaw), b=sin(yaw);
    if(currentCar.heavy){distance+=11.1;height+=3.16}
    const ex=x-distance*a, ey=y-distance*b, ez=Math.max(z+height,e.ground(ex,ey)+1.1);
    const tilt=Math.atan2(z+(currentCar.heavy?1.78:1.17)-ez,distance+(currentCar.heavy?-3.95:.72)), ct=cos(tilt), st=sin(tilt);
    const nearX=x+10*cos(v[3]),nearY=y+10*sin(v[3]);
    const vertical=Math.max(.456,.57*hpx/wpx);
    function setView(u) {
      gl.useProgram(u.program);
      gl.uniform3f(u.forward,ct*a,ct*b,st);
      gl.uniform3f(u.rightDir,-b,a,0);
      gl.uniform3f(u.up,-st*a,-st*b,ct);
      gl.uniform2f(u.lens,vertical*wpx/hpx,vertical);
      gl.uniform1f(u.elapsed,seconds);
      gl.uniform1i(u.grain,0);
    }
    const active=v[9]>.12||v[11]>.02||v[18]>=0||v[25]>0||v[12]===2;
    if(freeRide)stream(x,y);
    if(active) upload(103);
    function pass(u) {
      gl.uniform3f(u.center,nearX,nearY,z);
      gl.uniformMatrix3fv(u.rotation,false,identity);
      gl.uniform3f(u.offset,0,0,0);
      if(u===scene) gl.uniform1f(u.vehicle,0);
      if(freeRide){
        for(const id of sectors){
          const k=id-1000;
          const dx=(k%40)*128-1472-x,dy=Math.floor(k/40)*128-1984-y;
          if(Math.hypot(dx,dy)<(u===scene?301:143))paint(id);
        }
      }else for(let i=-1;i<=12;i++) {
        if(Math.abs(i*100+50-(u===scene?ex:nearX))<(u===scene?251:135)) paint(i);
      }
      if(active) paint(103);
      if(u===scene) gl.uniform1f(u.vehicle,1);
      const body=pose(v,32).slice();
      gl.uniformMatrix3fv(u.rotation,false,body);gl.uniform3f(u.offset,x,y,z);
      paint(200);
      if(v[12]===1&&!currentCar.heavy){
        if(fleetID===10)gl.uniform3f(u.offset,x-.347*body[6],y-.347*body[7],z-.347*body[8]);
        paint(102)
      }
      const axle=new Float32Array(9),rim=new Float32Array(9);
      for(let wheel=0;wheel<4;wheel++){
        const i=38+6*wheel, c=cos(v[66+wheel]), s=sin(v[66+wheel]), cr=cos(v[70+wheel]),sr=sin(v[70+wheel]);
        for(let k=0;k<3;k++){
          axle[k]=body[k]*c+body[3+k]*s;axle[3+k]=-body[k]*s+body[3+k]*c;axle[6+k]=body[6+k];
          rim[k]=axle[k]*cr-axle[k+6]*sr;rim[k+3]=axle[k+3];rim[k+6]=axle[k]*sr+axle[k+6]*cr;
        }
        gl.uniform3f(u.offset,v[i],v[i+1],v[i+2]);
        gl.uniformMatrix3fv(u.rotation,false,axle);paint(205+wheel);
        gl.uniformMatrix3fv(u.rotation,false,rim);paint(201+wheel);
      }
      if(currentCar.heavy){
        const rig=pose(v,74);
        gl.uniformMatrix3fv(u.rotation,false,rig);gl.uniform3f(u.offset,v[74],v[75],v[76]);paint(209);
        for(let j=0;j<6;j++){
          const c=cos(v[72+j%2]),s=sin(v[72+j%2]);
          for(let k=0;k<3;k++){
            rim[k]=rig[k]*c-rig[k+6]*s;rim[3+k]=rig[3+k];rim[6+k]=rig[k]*s+rig[k+6]*c
          }
          const i=80+3*j;
          gl.uniform3f(u.offset,v[i],v[i+1],v[i+2]);
          gl.uniformMatrix3fv(u.rotation,false,rim);paint(210+j)
        }
      }
      if(u===scene){
        gl.uniformMatrix3fv(u.rotation,false,body);gl.uniform3f(u.offset,x,y,z);
        gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
        gl.depthMask(false);paint(216);gl.depthMask(true);gl.disable(gl.BLEND);
      }
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER,fbo);
    gl.viewport(0,0,shadowSize,shadowSize);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.useProgram(shadow.program);gl.uniform1f(shadow.elapsed,seconds);
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(1.3,1.5);
    pass(shadow);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    const mirror=(regionID===3 || Math.abs(x-477)<170 || (freeRide&&z<30));
    function world(reflection){
      const width=reflection?mirrorW:wpx,height=reflection?mirrorH:hpx;
      gl.bindFramebuffer(gl.FRAMEBUFFER,reflection?waterTarget:(supported?sceneTarget:null));
      gl.viewport(0,0,width,height);
      gl.clear(gl.DEPTH_BUFFER_BIT|gl.COLOR_BUFFER_BIT);
      setView(scene);
      gl.uniform1i(scene.reflectPass,reflection?1:0);
      gl.uniform3f(scene.weather,v[62],v[63],v[64]);gl.uniform1f(scene.braking,v[65]);
      gl.uniform1f(scene.mudCover,coverage);gl.uniform1f(scene.headlights,lights?1:0);
      gl.uniform3f(scene.eye,ex,ey,ez);
      gl.uniform2f(scene.viewport,width,height);
      gl.uniform3f(scene.truck,x,y,z);
      gl.uniform2f(scene.heading,cos(v[3]),sin(v[3]));
      gl.uniform1i(scene.shadowMap,1);
      pass(scene);
      setView(sky);
      gl.uniform1i(sky.reflectPass,reflection?1:0);
      gl.bindVertexArray(null);
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
    if(mirror){
      gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,null);
      world(true);
      gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,waterTex);
    }
    world(false);
    if(supported){
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.disable(gl.DEPTH_TEST);
      gl.useProgram(composite.program);
      gl.uniform1i(composite.screen,13);gl.uniform1i(composite.imageZ,14);
      gl.uniform2f(composite.px,1/wpx,1/hpx);
      gl.drawArrays(gl.TRIANGLES,0,3);
      gl.enable(gl.DEPTH_TEST);
    }
  };
}
