#include "LandDetail.h"
#include "Stitch.h"
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <map>
#include <random>
#include <array>
using rb::Vec;
using Tri=std::array<Vec,3>;
struct Probe {
 int start,baseY;
 std::vector<Tri> bins[50*40];
 std::map<std::pair<int,int>,int> edges;
 int tris=0; std::map<unsigned,Vec> unique;
 int key(Vec a){return int((a.x-start)*32)*8192+int((a.y-baseY)*32);}
 void face(Vec a,Vec b,Vec c,unsigned){
  assert((b-a).cross(c-a).z>0);
  Tri t{a,b,c};++tris;
  for(int k=0;k<3;k++){
   Vec pt=t[k];
   float x=(pt.x+100)*32, y=(pt.y+120)*32;
   assert(x==unsigned(x) && y==unsigned(y) && x<524288 && y<8192);
   auto row=unique.emplace((unsigned(x)<<13)|unsigned(y),pt);
   Vec v0=row.first->second;
   assert(v0.x==pt.x && v0.y==pt.y && v0.z==pt.z);
   int u=key(t[k]),v=key(t[(k+1)%3]);
   ++edges[std::minmax(u,v)];
  }
  bins[int((a.x+b.x+c.x)/3-start)*40+int((a.y+b.y+c.y)/3-baseY)].push_back(t);
 }
 float error(float x,float y){
  for(auto& t:bins[int(x-start)*40+int(double(y)-baseY)]){
   Vec a=t[0],b=t[1]-a,c=t[2]-a,r={x-a.x,y-a.y,0};
   float u=r.cross(c).z/b.cross(c).z,v=b.cross(r).z/b.cross(c).z;
   if(u>=-1e-6 && v>=-1e-6 && u+v<=1.000001f)return 100*rb::absr(a.z+u*b.z+v*c.z-rb::ground(x,y));
  }
  fprintf(stderr,"missing %.9f %.9f\n",x,y);assert(false);return 999;
 }
};

int main(){
 puts("map,x,y,triangles,badEdges,bandSamples,bandMaxCm,bandOver3,outerSamples,outerMaxCm,outerOver3,vertices,wetSamples,wetPeakCm,drySamples,dryPeakCm");
 int fail=0;
 for(int m=0;m<1;m++){
  rb::setRegion(m);std::vector<unsigned short> raw(rb::pass::N);
  FILE* f=nullptr;assert(!fopen_s(&f,"Intermediate/P42/Blackpine.r16","rb"));
  assert(fread(raw.data(),2,raw.size(),f)==raw.size());fclose(f);
  std::vector<unsigned char> soil(rb::pass::N);
  assert(!fopen_s(&f,"Intermediate/P42/Mud.r8","rb"));
  assert(fread(soil.data(),1,soil.size(),f)==soil.size());fclose(f);
  assert(rb::mountPass(raw.data(),soil.data()));
  std::map<unsigned,float> seams;
  for(int x=-100;x<3300;x+=50)for(int y=-120;y<120;y+=40){
   Probe p;p.start=x;p.baseY=y;
   stitch::build(p,raw.data()+(120+y)*3401+100+x,3401,m?300.f:225.f,x,y,50,40);
   int bad=0;
   for(auto& pair:p.unique){
    Vec v=pair.second;
    bool ix=(v.x==x || v.x==x+50) && v.x>-100 && v.x<3300;
    bool iy=v.y>-120 && v.y<120 && (v.y==y || v.y==y+40);
    if(ix || iy){
     auto row=seams.emplace(pair.first,v.z);
     if(!row.second && row.first->second!=v.z)++bad;
    }
   }
   for(auto& e:p.edges){
    int a=e.first.first,b=e.first.second;
    bool border=(a/8192==b/8192 && (a/8192==0 || a/8192==1600))||
                (a%8192==b%8192 && (a%8192==0 || a%8192==1280));
    bad+=e.second!=(border?1:2);
    if(border && b-a!=2 && b-a!=2*8192)++bad;
   }
   std::mt19937 rng(5817+x+y);
   int n[2]={},over[2]={};float peak[2]={};
   for(int k=0;k<20000;k++){
    float u=x+(rng()%49998+1)*.001f,v=y+(rng()%39998+1)*.001f;
    int i=rb::absr(v)>63;
    float error=p.error(u,v);if(error>3)fprintf(stderr,"x=%.4f y=%.4f error=%.4f\n",u,v,error);
    ++n[i];over[i]+=error>3;peak[i]=std::max(peak[i],error);
   }
   float roadPeak[2]={};int roadSamples[2]={};
   for(int k=0;k<5000;k++){
    float u=x+(rng()%49998+1)*.001f;
    for(int safe=0;safe<=1;safe++){
     float v=(safe?rb::bypass(u):rb::road(u))+(int(rng()%8000)-4000)*.001f;
     if(v<y || v>=y+40)continue;
     ++roadSamples[safe];float cm=p.error(u,v);
     if(cm>3)++fail;
     roadPeak[safe]=std::max(roadPeak[safe],cm);
    }
   }
   printf("%d,%d,%d,%d,%d,%d,%.5f,%d,%d,%.5f,%d,%d,%d,%.5f,%d,%.5f\n",m,x,y,p.tris,bad,n[0],peak[0],over[0],n[1],peak[1],over[1],int(p.unique.size()),roadSamples[0],roadPeak[0],roadSamples[1],roadPeak[1]);
   fail+=bad+over[0]+over[1];
  }
  assert(seams.size()==67*(240*16+1)+5*(3400*16+1)-67*5);
 }
 return fail?1:0;
}
