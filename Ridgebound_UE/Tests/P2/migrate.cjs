const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const file=f=>path.join(__dirname,f);
const wasm=new WebAssembly.Module(Buffer.from(fs.readFileSync(file('../../Play/engine.js'),'ascii').match(/binary="([^"]+)"/)[1],'base64'));
for(const id of [0,8,10]){
 const e=new WebAssembly.Instance(wasm).exports;
 e.region(0);e.selectCar(id);e.start();
 const bytes=Buffer.from(e.memory.buffer,e.record(),e.bytes()),old=fs.readFileSync(file('v2-'+id+'.bin'));
 function decode(b){bytes.set(b);return e.decode(b.length)}
 assert.equal(old.readUInt32LE(4),2);
 assert.equal(decode(old),18);
 assert.equal(bytes.readUInt32LE(4),4);
 assert.deepEqual(bytes.subarray(16,old.length),old.subarray(16));
 assert(e.restore());e.step(0,0,0,1,650);
 const v=new Float32Array(e.memory.buffer,e.status(),98);
 assert(v[0]>502&&v[8]<.15&&v[19]>0);
 e.capture(19);const fresh=Buffer.from(bytes);e.start();assert.equal(decode(fresh),19);assert(e.restore());
 const v3=fs.readFileSync(file('../P3/v3-'+id+'.bin'));
 assert.equal(v3.readUInt32LE(4),3);assert.equal(decode(v3),19);
 assert.deepEqual(bytes.subarray(16,v3.length),v3.subarray(16));assert(e.restore());
 for(const b of [old,v3,fresh]){
  assert(!decode(b.subarray(0,b.length-1)));
  for(const i of [0,4,8,12,73,b.length-1]){const bad=Buffer.from(b);bad[i]^=1;assert(!decode(bad))}
 }
 console.log('PASS',id,old.length,'->',fresh.length,'winch and corrupt saves');
}
