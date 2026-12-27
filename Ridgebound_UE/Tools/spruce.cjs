// Generate an original cutout for crossed spruce crowns, using seeded recursive branches.
// No external images or npm modules are required.
const fs=require("node:fs"),path=require("node:path"),z=require("node:zlib");
const W=1024, stride=4*W+1, rgba=Buffer.alloc(stride*W);
let seed=773341;
function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
function line(x,y,u,v,w,c){
 const d=Math.ceil(Math.hypot(u-x,v-y)*1.25)||1;
 for(let i=0;i<=d;i++){
  let a=x+(u-x)*i/d,b=y+(v-y)*i/d;
  const radius=Math.max(.64,w*(1-.53*i/d));
  for(let r=Math.floor(a-radius);r<=a+radius;r++)for(let s=Math.floor(b-radius);s<=b+radius;s++){
   if(r<1||r>=W-1||s<1||s>=W-1)continue;
   const dist=(r-a)**2+(s-b)**2;if(dist>radius*radius)continue;
   const n=s*stride+1+r*4;
   rgba[n]=c[0];rgba[n+1]=c[1];rgba[n+2]=c[2];rgba[n+3]=255;
  }
 }
}
function spray(x,y,angle,len,order,sun){
 const u=x+Math.cos(angle)*len,v=y+Math.sin(angle)*len;
 let green=22+sun*52+random()*34;
 line(x,y,u,v,order?1.2+order*.71:.77,order>=2?[64,48,34]:[green*.77,green,green*.64]);
 if(order<1)return;
 const parts=order===3?23:order===2?10:6;
 for(let i=0;i<parts;i++){
  const f=(i+random())/parts;
  let a=angle+(i%2?1:-1)*(.41+random()*.65);
  if(order===3)a+=Math.cos(angle)*.29;
  spray(x+(u-x)*f,y+(v-y)*f,a,Math.max(3,len*(.16+random()*.28)*(1-f*.55)),order-1,sun+(.43-random()*.51));
 }
}
line(512,1011,512,17,9,[65,53,39]);
for(let k=0;k<135;k++){
 const t=.035+.86*(1-k/135)+.025*random(),side=(k%2?-1:1);
 const breadth=(.34+random()*.64)*(35+340*t**.74);
 const angle=side===1?(-.49+.69*t+(random()-.5)*.51):Math.PI-(-.49+.69*t+(random()-.5)*.51);
 spray(512+side*4,t*1024,angle,breadth,3,.12+(1-t)*.43+random()*.47);
}
function chunk(type,data){
 const buf=Buffer.concat([Buffer.alloc(4),Buffer.from(type),data,Buffer.alloc(4)]);
 buf.writeUInt32BE(data.length);
 let crc=-1;
 for(const n of buf.subarray(4,-4)){crc^=n;for(let j=0;j<8;++j)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
 buf.writeUInt32BE((crc^-1)>>>0,buf.length-4);return buf
}
const head=Buffer.alloc(13);head.writeUInt32BE(W);head.writeUInt32BE(W,4);head[8]=8;head[9]=6;
fs.writeFileSync(path.join(__dirname,"../SurfaceSource/spruce.png"),Buffer.concat([Buffer.from("89504e470d0a1a0a","hex"),chunk("IHDR",head),chunk("IDAT",z.deflateSync(rgba)),chunk("IEND",Buffer.alloc(0))]));
