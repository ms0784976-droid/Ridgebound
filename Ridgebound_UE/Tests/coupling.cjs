// Observe actual C++ hitch motion rather than moving the trailer directly.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=fs.readFileSync(path.join(__dirname,'../Play/engine.js'),'ascii');
const bin=new WebAssembly.Module(Buffer.from(src.match(/binary="([^"]+)"/)[1],'base64'));
for(let id=11;id<14;id++)for(let map=0;map<4;map++){
 const e=new WebAssembly.Instance(bin).exports;e.selectCar(id);e.region(map);e.start();
 const v=new Float32Array(e.memory.buffer,e.status(),98);
 let bend=0;
 for(let step=0;step<100;step++){
  e.step(.57,step<48?.72:-.34,0,0,4);e.status();
  assert(v.every(Number.isFinite));const angle=Math.abs(v[77]-v[3]);assert(angle<=1.041);
  bend=Math.max(bend,angle);
  for(let axle=0;axle<3;axle++){
   const i=80+axle*6;
   const track=Math.hypot(v[i+3]-v[i],v[i+4]-v[i+1]);
   assert(track>1.80&&track<1.90);
   for(let n of [i,i+3])assert(Math.abs(v[n+2]-.483-e.ground(v[n],v[n+1]))<.225);
  }
 }
 assert(bend>.035);const angle=v[77]-v[3];e.capture(4);e.start();assert(e.restore());e.status();assert(Math.abs(v[77]-v[3]-angle)<.0001);
 console.log(id,map,'maximum articulation degrees',Math.round(bend*180/Math.PI))
}
