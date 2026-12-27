// Measure the shipping WASM triangles, not merely their shared vertex heights.
const fs=require('node:fs'), assert=require('node:assert/strict');
process.chdir(__dirname+'/..');
const wasm=new WebAssembly.Module(Buffer.from(fs.readFileSync('Play/engine.js','ascii').match(/binary="([^"]+)"/)[1],'base64'));
const report=[];
for(const {id,name,scale} of require('../Evidence/Worlds/Assets.json')){
 const e=new WebAssembly.Instance(wasm).exports;
 e.region(id); e.start();
 const raw=fs.readFileSync('Worlds/'+name+'/'+name+'.r16');
 assert.equal(raw.length,4033*4033*2);
 let max=0;
 for(let y=-100;y<=100;y++)for(let x=-100;x<=1300;x++){
   const q=raw.readUInt16LE(2*((2016+y)*4033+1416+x));
   max=Math.max(max,Math.abs((q-32768)*scale[2]/12800-e.ground(x,y))*100);
 }
 let seed=5817;
 const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 const errors=[],cells={},layers={};
 let triangles=0;
 for(let chunk=-1;chunk<=12;chunk++){
   const n=e.mesh(chunk);
   assert(n<=144000);
   triangles+=n/3;
   const a=new Float32Array(e.memory.buffer,e.verts(),12*n);
   const land=[];
   let first=true;
   for(let k=0;k<a.length;k+=36){
     const layer=Math.floor(a[k+11]);
     layers[layer]=(layers[layer]||0)+1;
     if(layer===8){
       const cell=Math.floor(a[k+9]*4)+4*Math.floor(a[k+10]*4);
       cells[cell]=(cells[cell]||0)+1;
     }
     if(![1,2,4,6,7].includes(layer))first=false;
     if(first&&layer!==4)land.push(k);
   }
   if(chunk<0||chunk>11)continue;
   for(let i=0;i<(chunk<4?84:83);i++){
     const k=land[Math.floor(random()*land.length)];
     assert(Number.isInteger(k));
     let u=random(),v=random();
     if(u+v>1){u=1-u;v=1-v}
     const p=j=>a[k+j]*(1-u-v)+a[k+12+j]*u+a[k+24+j]*v;
     errors.push(Math.abs(p(2)-e.ground(p(0),p(1)))*100);
   }
 }
 errors.sort((a,b)=>a-b);
 assert.equal(errors.length,1000);
 report.push({name,stripMaxCm:max,triangles,layers,cells,samples:errors.length,p95Cm:errors[949],maxCm:errors.at(-1),over3cm:errors.filter(x=>x>3).length});
}
console.log(JSON.stringify(report,null,2));
assert(report.every(r=>r.stripMaxCm<=1.18),'R16 drift');
if(process.argv.includes('--strict'))assert(report.every(r=>!r.over3cm),'visual surface deviates');
