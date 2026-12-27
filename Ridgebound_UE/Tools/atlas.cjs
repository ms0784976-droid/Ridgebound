// Sample authoritative terrain in Unreal centimetres. One row per metre of longitudinal station.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),src=fs.readFileSync(path.join(root,'Play/engine.js'),'ascii');
const bin=new WebAssembly.Module(Buffer.from(src.match(/binary="([^"]+)"/)[1],'base64'));
const e=new WebAssembly.Instance(bin).exports;
const folder=path.join(root,'Survey');fs.mkdirSync(folder,{recursive:true});
for(let i=0;i<4;i++){
 e.region(i);
 let name=['Blackpine','Whitefall','RedMesa','Tidewater'][i],stats=[];
 const raw=new Float32Array(1401*201);
 for(let y=-100;y<=100;y++)for(let x=-100;x<=1300;x++)raw[(y+100)*1401+x+100]=e.ground(x,y);
 const temp=path.join(root,'Intermediate','Terrain');fs.mkdirSync(temp,{recursive:true});
 fs.writeFileSync(path.join(temp,name+'.bin'),Buffer.from(raw.buffer));
 for(let route=0;route<=1;route++){
  const row=['station,forward_cm,right_cm,height_cm,gate'],z=[];
  let length=0,climb=0,prev;
  for(let x=0;x<=1200;x++){
   let y=e.road(x,route),h=e.ground(x,y);
   assert(Number.isFinite(y+h));
   const m=[275,442,693,1030].indexOf(x)+1;
   if(prev){length+=Math.hypot(1,y-prev.y,h-prev.h);climb+=Math.max(0,h-prev.h)}
   prev={y,h};z.push(h);row.push([x,x*100,(y*100).toFixed(2),(h*100).toFixed(2),m].join(','));
  }
  const lane=route?'Ridge':'Ford';
  fs.writeFileSync(path.join(folder,name+'_'+lane+'.csv'),row.join('\n')+'\n');
  stats.push({lane,metres:+length.toFixed(1),ascent_m:+climb.toFixed(1),height_m:[Math.min(...z),Math.max(...z)].map(v=>+v.toFixed(2))})
 }
 console.log(name,stats);fs.writeFileSync(path.join(folder,name+'.json'),JSON.stringify(stats,null,2))
}
