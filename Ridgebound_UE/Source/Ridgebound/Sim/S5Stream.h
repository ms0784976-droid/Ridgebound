#pragma once
// Little-endian stream exported by link_s5.py. No engine types or file IO here.
#include "Drive.h"
namespace rb {
struct S5Vertex {Vec p,n;float u,v,maskU,maskV;};
struct S5Stream {
 const unsigned char* data;
 unsigned size;
 static unsigned u16(const unsigned char* p){return unsigned(p[0])+256u*p[1];}
 static unsigned u32(const unsigned char* p){return u16(p)+(u16(p+2)<<16);}
 static float coord(const unsigned char* p){return float(int(u16(p)^32768u)-32768)/(articulated()?2000.f:10000.f);}
 static float normal(unsigned char v){return float(int(v^128u)-128)/127.f;}
 static unsigned shade(unsigned id){return id==3?1:id==14?2:id==8?3:id==9?4:0;}
 template<class Sink> bool read(Sink& sink)const{
  const unsigned sections=articulated()?20u:13u;
  if(size<12||!data||u32(data)!=0x32534252u||u32(data+4)!=sections)return false;
  unsigned cursor=12,triangles=0;
  for(unsigned j=0;j<sections;j++){
   if(size-cursor<16)return false;
   const auto* entry=data+cursor;cursor+=16;
   unsigned part=u32(entry),layer=u32(entry+4),count=u32(entry+8),indices=u32(entry+12);
   if(part!=(j<=4?0:j-4)||layer!=(j<=4?j:0)||!count||count>500000||!indices||indices>1800000||indices%3||size-cursor<count*16+indices*4)return false;
   sink.start(part,layer,count,indices);
   for(unsigned i=0;i<count;++i,cursor+=16){
    const auto* bytes=data+cursor;unsigned swatch=bytes[9];
    if(bytes[10]!=part||swatch>14||(part<9&&shade(swatch)!=layer))return false;
    // Convert Blender port-positive to UE starboard-positive once.
    Vec p={coord(bytes),-coord(bytes+2),coord(bytes+4)};
    Vec n={normal(bytes[6]),-normal(bytes[7]),normal(bytes[8])};
    if(n.length()<.95f||n.length()>1.05f)return false;
    if(part>=9){
     const float pivot=-HalfBase+.105f;
     if(part==9)p=p-Vec{pivot,0,1.238f};
     else {
      p=p-Vec{pivot-4.34f-1.18f*float((part-10)/2),part%2?.939f:-.939f,.483f};
      if(p.length()>.53f)return false;
     }
    }else if(part){
     const int wheel=int((part-1)%4);
     p=p-Vec{axisX(wheel),axisY(wheel),Radius};
     if(p.length()>(articulated()?.61f:.49f))return false;
    }
    sink.push(S5Vertex{p,n.normal(),(float(swatch%4)+.5f)*.25f,1-(float(swatch/4)+.5f)*.25f,float(u16(bytes+12))/65535.f,1-float(u16(bytes+14))/65535.f});
   }
   // Reflection in Y already reverses Blender winding.
   for(unsigned i=0;i<indices;++i,cursor+=4){
    unsigned index=u32(data+cursor);if(index>=count)return false;sink.index(index);
   }
   sink.finish();triangles+=indices/3;
  }
  return size==cursor && triangles==u32(data+8);
 }
};
struct S5Verify{
 void start(unsigned,unsigned,unsigned,unsigned){}
 void push(const S5Vertex&){}
 void index(unsigned){}
 void finish(){}
};
}
