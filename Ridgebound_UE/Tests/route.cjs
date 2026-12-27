// End-to-end drive using steering, throttle, brakes and winch (no position writes).
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.resolve(__dirname,'../Play/engine.js'),'ascii');
const code=new WebAssembly.Module(Buffer.from(js.match(/binary="([^"]+)"/)[1],'base64'));
const create=()=>new WebAssembly.Instance(code).exports;
let e,v;
const id=Number(process.argv[2]||0),weight=require('../../Vehicles/profiles.json')[id].mass;
function start(){e=create();e.selectCar(id);e.region(Number(process.argv[3]||0));e.start();v=new Float32Array(e.memory.buffer,e.status(),98)}
function snap(serial){e.capture(serial);assert.equal(e.check(),serial);return new Uint8Array(e.memory.buffer,e.record(),e.bytes()).slice()}
function load(buf){new Uint8Array(e.memory.buffer,e.record(),e.bytes()).set(buf);const ok=e.restore();e.status();return ok}
function step(throttle,steer,brake,reel,count=4){e.step(throttle,steer,brake,reel,count);e.status();assert(v.every(Number.isFinite))}
function act(key){e.act(key);e.status()}
start();
let tri=0;
for(let k of [...Array.from({length:14},(_,i)=>i-1),100,101,102]){
 const n=e.mesh(k);assert(n>3&&n<=144000);tri+=n/3;
 const data=new Float32Array(e.memory.buffer,e.verts(),n*12);assert(data.every(Number.isFinite));
}
console.log('Geometry triangles (one wheel)',tri);
assert.equal(v[26],weight);
act(2);assert.equal(v[18],-1);
act(1);assert.equal(v[26],weight+350);act(1);assert.equal(v[13],6000);
act(8);step(1,0,0,0,120);assert.equal(v[0],0);act(8);
step(1,0,0,0,300);assert(v[6]>3);step(-1,0,0,0,15);assert(v[6]>0);step(0,0,1,0,600);assert.equal(v[6],0);
step(-1,0,0,0,160);assert(v[6]<0);
start();step(1,1,0,0,58);assert(v[70]!==v[71]);assert(v[67]>v[66]&&v[67]<=.489&&v[68]===0);
step(0,0,1,0,2);assert.equal(v[65],1);
act(5);step(1,0,0,0,72);assert(v[63]>0&&v[64]>0);const muddy=snap(2),film=v.slice(62,65);start();assert(load(muddy));assert.deepEqual(v.slice(62,65),film);
act(5);act(2);assert(v[18]>=0);step(0,0,0,1,120);
let rescue=snap(4);start();assert(load(rescue));assert(v[18]>=0);
step(0,0,0,1,650);assert(v[0]>502);assert(v[8]<.15);assert(v[19]>0);
console.log('Rescue after reload',v[0],v[8],v[19]);
act(2);assert.equal(v[18],-1);act(4);assert.equal(v[0],410);
let corrupt=rescue.slice();corrupt[72]^=16;assert.equal(load(corrupt),0);assert.equal(v[0],410);
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
for(let branch of [1,0]){
 start();act(1);
 let reloaded=false,depth=0,ruts=0,peak=0,winched=false;
 for(let tick=0;tick<12000;tick++){
  const [x,y,z,yaw,pitch,roll,speed]=v, look=clamp(speed*.83+3,6,14);
  let steering=clamp(2.7*(Math.atan2(e.road(x+look,branch)-y,look)-yaw),-1,1);
  let target=Math.min((x>305&&x<680)?9:13,Math.sqrt(Math.max(0,5*(1200-x))));
  if(x>1197)target=0;
  if(!branch&&v[9]>.75&&speed<1&&v[18]<0){act(2);winched=true}
  if(v[18]>=0 && v[9]<.65)act(2);
  step(clamp((target-speed)*.55,0,1),steering,target===0||speed>target+1?1:0,v[18]>=0?1:0);
  peak=Math.max(peak,v[6]);depth=Math.max(depth,v[11]);ruts=Math.max(ruts,v[25]);
  if(!reloaded&&v[0]>750){
   const data=snap(11),position=v[0],tracks=v[25];start();assert(load(data));
   assert.equal(v[0],position);assert.equal(v[25],tracks);assert.equal(v[12],1);assert.equal(v[15],1);reloaded=true;
  }
  if(v[0]>1196&&v[6]===0)break;
 }
 console.log({branch,x:v[0],y:v[1],gates:v[22],actual:v[23],depth,ruts,peak,seconds:v[24],winched});
 assert.equal(v[22],4);assert.equal(v[23],branch+1);assert(reloaded);assert(branch?depth===0:depth>.2);
 act(1);assert.equal(v[12],2);assert.equal(v[26],weight);assert.equal(v[13],6180);
 act(1);assert.equal(v[13],6180);let done=snap(12);start();assert(load(done));act(1);
 assert.equal(v[13],6180);assert.equal(v[12],2);
}
console.log('PASS: both routes, payload, controls, winch, restart, ruts, gates and one payout.');
