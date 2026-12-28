// Offline delivery check against the unmodified 120 Hz height function.
#include "LandDetail.h"
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <random>
#include <vector>
using rb::Vec;
struct Patch {
 int layer=-1;
 struct Tri{Vec a,b,c;};
 std::vector<Tri> faces;
 void face(Vec a,Vec b,Vec c,unsigned){faces.push_back({a,b,c});}
 void tri(float a,float b,float c,float d,float e,float f,float g,float h,float i,unsigned){
  face({a,b,c},{d,e,f},{g,h,i},0);
 }
 float at(float x,float y){
  for(auto& t:faces){
   auto u=t.b-t.a,v=t.c-t.a,w=Vec{x,y,0}-t.a;
   auto det=u.cross(v).z;if(det==0)continue;
   float a=w.cross(v).z/det,b=u.cross(w).z/det;
   if(a>=-.00001f && b>=-.00001f && a+b<=1.00001f)return t.a.z+u.z*a+v.z*b;
  }
  assert(false);return 0;
 }
};
template<class Get> float surface(float x,float y,int scale,Get height){
 int i=int(x*scale),j=int((y+100)*scale);
 float u=x*scale-i,v=(y+100)*scale-j;
 return (1-std::max(u,v))*height(i,j)+std::min(u,v)*height(i+1,j+1)+
   (u>v?(u-v)*height(i+1,j):(v-u)*height(i,j+1));
}
int main(){
 puts("map,strip,route,x,y,sim,currentCm,gridCm,adaptiveCm,quarterCm");
 for(int map=0;map<2;map++){
  rb::setRegion(map);
  // Orthographic view at (477,0,200), pitch -90, 120 m square.
  FILE* reference=nullptr;
  assert(!fopen_s(&reference,map?"Intermediate/ref1.bin":"Intermediate/ref0.bin","wb"));
  for(int row=0;row<512;row++)for(int col=0;col<512;col++){
   float x=477+(255.5f-row)*120/512,y=(col-255.5f)*120/512;
   float pixel[2]={20000-100*rb::ground(x,y),rb::absr(y-rb::road(x))};
   assert(fwrite(pixel,sizeof(float),2,reference)==2);
  }
  fclose(reference);
  std::mt19937 rng(5817);
  FILE* f=nullptr;
  assert(!fopen_s(&f,map?"Worlds/Whitefall/Whitefall.r16":"Worlds/Blackpine/Blackpine.r16","rb"));
  std::vector<unsigned short> data(4033*4033);
  assert(fread(data.data(),2,data.size(),f)==data.size());fclose(f);
  auto raw=[&](int x,int y){return (data[(1916+y)*4033+1416+x]-32768)*(map?300.f:225.f)/12800.f;};
  float maxCm=0;
  for(int x=-100;x<=1300;x++)for(int y=-100;y<=100;y++)
   maxCm=std::max(maxCm,100*rb::absr(raw(x,y+100)-rb::ground(x,y)));
  fprintf(stderr,"map=%d vertices=281601 maxCm=%.9f\n",map,maxCm);
  assert(maxCm<=1.176835f);
  for(int k=0;k<120;k++){
   Patch plain,adaptive;
   rb::detail::Surface<Patch> strip{adaptive,true,k};
   rb::pine::land(strip,k/10,(k%10)*10,10);
   rb::pine::land(plain,k/10,(k%10)*10,10);
   for(int i=0;i<100;i++){
    float x=10*k+float(rng()%10000)*.001f;
    float y=(i%2?rb::bypass(x):rb::road(x))+(int(rng()%6801)-3400)*.001f;
    float z=rb::ground(x,y);
    float grid=surface(x,y,1,raw);
    float quarter=surface(x,y,4,[](int a,int b){return rb::ground(a*.25f,b*.25f-100);});
    float fine=adaptive.at(x,y);
    printf("%d,%d,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f\n",map,k,i%2,x,y,z,
      100*((map?plain.at(x,y):fine)-z),100*(grid-z),100*(fine-z),100*(quarter-z));
   }
  }
 }
}
