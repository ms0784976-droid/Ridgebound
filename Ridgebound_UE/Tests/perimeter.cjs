// Exercise the whole marked route under engine power. No pose writes.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'), read=f=>fs.readFileSync(path.join(root,f),'ascii');
const code=new WebAssembly.Module(Buffer.from(read('Play/engine.js').match(/binary="([^"]+)"/)[1],'base64'));
const id=Number(process.argv[2]||8);
for(const map of ['Blackpine','Whitefall','RedMesa','Tidewater']){
 const t=JSON.parse(read('Worlds/'+map+'/Traverse.js').trim().slice('window.traverse='.length,-1));
 const e=new WebAssembly.Instance(code).exports;e.selectCar(id);e.region(t.id);
 for(const [i,k] of ['height','road','route'].entries()){
  let b=Buffer.from(t[k],'base64');new Uint8Array(e.memory.buffer,e.field(i),b.length).set(b)
 }
 const n=Buffer.from(t.route,'base64').length/12;
 assert(e.explore(n,t.scale));e.start();
 const v=new Float32Array(e.memory.buffer,e.status(),98),loop=new Float32Array(e.memory.buffer,e.field(2),n*3);
 let j=0,max=0,peak=0,save=false,seen=new Set(),sec=0;
 const index=k=>(k+n)%n*3;
 for(let f=0;f<52000;f++){
  const [x,y,z,yaw,,,speed]=v;
  const d2=k=>(loop[index(k)]-x)**2+(loop[index(k)+1]-y)**2;
  while(d2(j+1)<d2(j))j++;
  if(j>=n)break;
  const tile=1000+Math.floor((x+1536)/128)+40*Math.floor((y+2048)/128);
  if(!seen.has(tile)){
    let count=e.mesh(tile);seen.add(tile);peak=Math.max(peak,count);assert(count>0&&count<=144000)
  }
  let k=index(j+3),angle=Math.atan2(loop[k+1]-y,loop[k]-x)-yaw;
  let steering=Math.max(-1,Math.min(1,2.15*Math.atan2(Math.sin(angle),Math.cos(angle))));
  max=Math.max(max,Math.sqrt(d2(j)));
  assert(max<6,map+' missed '+j+' by '+max);
  if(j>=n/2&&!save){
   e.capture(12);assert.equal(e.check(),12);e.start();assert(e.restore());e.status();assert.equal(v[0],x);save=true
  }
  e.step(Math.max(0,Math.min(1,(9-speed)*.65)),steering,speed>10?1:0,0,8);
  e.status();sec+=8/120;
 }
 console.log(id,map,{j,n,seconds:Math.round(sec),peak,tiles:seen.size,max,save});
 assert(j>=n&&save,map+' stuck at station '+j+' speed '+v[6]);
 e.act(4);e.status();assert.equal(v[6],0);
}
