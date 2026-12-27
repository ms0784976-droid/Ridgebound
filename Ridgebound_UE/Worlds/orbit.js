'use strict';
const $=id=>document.getElementById(id), params=new URLSearchParams(location.search);
const car=Math.min(13,Math.max(0,Number(params.get('car'))|0)),base='Ridgebound_UE/Worlds/';
const sites=[
 ['Blackpine','BLACKPINE','غابات بلاكباين','ممر جبلي بين الصنوبريات. اعبر النهر ببطء أو اختر المسار المرتفع لتجنّب الوحل العميق بعد المعبر.',1213],
 ['Whitefall','WHITEFALL','مرتفعات وايتفول','منحدرات ثلجية وطريق صاعد قليل التماسك. خفّف السرعة قبل المنعطفات وراقب وزن الحمولة.',1221],
 ['RedMesa','RED MESA','هضاب ريد ميسا','هضاب من الحجر الرملي وممرات رملية ليّنة. حافظ على الزخم قبل البوابة الأولى.',1223],
 ['Tidewater','TIDEWATER','دلتا تايد ووتر','طريق ضيق بين المستنقعات. اتبع العلامات الحمراء واحذر الانزلاق عن حافة الساتر الترابي.',1220]
];
let area=0,yaw,pitch,zoom,model,draw,drag;
const canvas=$('gl'),g=canvas.getContext('webgl2',{antialias:true,alpha:true}),data=[];
function init(){
 const p=g.createProgram();
 for(const [type,code] of [[g.VERTEX_SHADER,`
 layout(location=0) in float h;
 uniform vec4 camera;
 uniform vec3 shape;
 out vec2 uv;
 out float level;
 void main(){
  uv=vec2(gl_VertexID%337,gl_VertexID/337)/336.;
  vec2 xy=(uv*2.-1.)*vec2(1.,-1.);
  float a=camera.x,b=camera.y;
  float x=xy.x*cos(a)-xy.y*sin(a),y=xy.x*sin(a)+xy.y*cos(a);
  float z=(h-shape.y)*shape.x;
  float d=y*cos(b)-z*sin(b);
  gl_Position=vec4(camera.z*x/camera.w,camera.z*(y*sin(b)+z*cos(b))+.066,d*.26,1.+d*.175);
  level=h;
 }`],[g.FRAGMENT_SHADER,`
 in vec2 uv;
 in float level;
 uniform sampler2D raster;
 out vec4 col;
 void main(){
  vec3 a=texture(raster,uv).rgb;
  float edge=1.-smoothstep(.0,.003,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
  a=mix(a,vec3(.87,.73,.51),edge*.55);
  col=vec4(a*1.09,1.);
 }`]]){
  const s=g.createShader(type);g.shaderSource(s,'#version 300 es\nprecision highp float;\n'+code);
  g.compileShader(s);if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));g.attachShader(p,s);
 }
 g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));g.useProgram(p);
 g.enable(g.DEPTH_TEST);g.enableVertexAttribArray(0);
 g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.vertexAttribPointer(0,1,g.FLOAT,false,4,0);
 const ix=new Uint32Array(336*336*6);
 for(let j=0,n=0;j<336;j++)for(let i=0;i<336;i++){let k=i+337*j;ix.set([k,k+337,k+1,k+1,k+337,k+338],n);n+=6}
 g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ELEMENT_ARRAY_BUFFER,ix,g.STATIC_DRAW);
 g.bindTexture(g.TEXTURE_2D,g.createTexture());
 for(let a of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,a,g.CLAMP_TO_EDGE);
 const cam=g.getUniformLocation(p,'camera'),shape=g.getUniformLocation(p,'shape');
 draw=()=>{
   if(!model)return;
   let ratio=Math.min(devicePixelRatio,1.7),w=Math.round(canvas.clientWidth*ratio),h=Math.round(canvas.clientHeight*ratio);
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   g.viewport(0,0,w,h);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
   g.uniform4f(cam,yaw,pitch,zoom*Math.min(1,w/h*.85),w/h);
   g.uniform3f(shape,[1.65,1.45,2.8,10][area]/2016,model.max_m*.35,0);
   g.drawElements(g.TRIANGLES,ix.length,g.UNSIGNED_INT,0)
 };
}
function reset(){yaw=-.29;pitch=.76;zoom=.8;draw?.()}
function zoomBy(k){zoom=Math.max(.32,Math.min(8,zoom*k));draw?.()}
function links(){
 const q='?car='+car+'&map='+area;
 $('review').href='Habitat.html'+q;
 $('back').href='index.html'+q;$('atlas').href='Atlas.html'+q;
 $('drive').href='Ridgebound_UE/Play/index.html'+q+($('hq').checked?'&quality=4k':'');
 $('explore').href=$('drive').href+'&explore=1';
 $('full').href=base+sites[area][0]+'/Relief.png';
}
async function register(d){
 data[d.id]=d;if(area!==d.id)return;
 $('range').textContent=Math.floor(d.min_m)+' … '+Math.ceil(d.max_m)+' m';
 $('km').textContent=(d.ring_m/1000).toFixed(2)+' km';
 $('height').textContent='ارتفاع العرض × '+[1.65,1.45,2.8,10][area];
 if(!g){
  canvas.style.background='url('+base+d.name+'/Survey.jpg) center / contain no-repeat';
  $('tip').textContent='عرض مسطح • يتطلب الدوران WebGL 2';return
 }
 const im=new Image();im.src=d.rgb;await im.decode();if(area!==d.id)return;
 const z=new Float32Array(Uint8Array.from(atob(d.heights),c=>c.charCodeAt(0)).buffer);
 g.bufferData(g.ARRAY_BUFFER,z,g.STATIC_DRAW);
 g.texImage2D(g.TEXTURE_2D,0,g.RGB,g.RGB,g.UNSIGNED_BYTE,im);g.generateMipmap(g.TEXTURE_2D);
 model=d;reset();canvas.dataset.map=d.id
}
function show(n){
 area=n;model=null;delete canvas.dataset.map;links();
 document.querySelectorAll('nav button').forEach((b,i)=>b.setAttribute('aria-pressed',i===n));
 $('seq').textContent='SECTOR   /   0'+(n+1);$('name').textContent=sites[n][1];$('title').textContent=sites[n][2];
 $('desc').textContent=sites[n][3];$('dist').textContent=(sites[n][4]/1000).toFixed(2)+' km';
 if(data[n])return register(data[n]);
 let s=document.createElement('script');s.src=base+sites[n][0]+'/Orbit.js';document.body.appendChild(s);
}
$('reset').onclick=reset;$('plus').onclick=()=>zoomBy(1.25);$('minus').onclick=()=>zoomBy(.8);$('hq').onchange=links;
canvas.onwheel=e=>{e.preventDefault();zoomBy(Math.exp(-e.deltaY*.001))};
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY]};
canvas.onlostpointercapture=()=>drag=null;
canvas.onpointermove=e=>{if(!drag)return;yaw+=(e.clientX-drag[0])*.007;pitch=Math.max(.18,Math.min(1.57,pitch+(e.clientY-drag[1])*.006));drag=[e.clientX,e.clientY];draw?.()};
document.querySelectorAll('nav button').forEach((b,i)=>b.onclick=()=>show(i));
window.onresize=()=>draw?.();window.onkeydown=e=>{if(e.key==='ArrowLeft')show((area+1)%4);if(e.key==='ArrowRight')show((area+3)%4);if(e.key==='Escape')$('back').click()};
if(g)init();show([0,1,2,3][+params.get('map')]||0);
