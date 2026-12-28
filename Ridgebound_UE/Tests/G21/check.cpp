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
 int start;
 std::vector<Tri> bins[126*126];
 std::map<std::pair<int,int>,int> edges;
 int tris=0;
 int key(Vec a){return int((a.x-start)*32)*8192+int((a.y+63)*32);}
 void face(Vec a,Vec b,Vec c,unsigned){
  assert((b-a).cross(c-a).z>0);
  Tri t{a,b,c};++tris;
  for(int k=0;k<3;k++){
   int u=key(t[k]),v=key(t[(k+1)%3]);
   ++edges[std::minmax(u,v)];
  }
  bins[int((a.x+b.x+c.x)/3-start)*126+int((a.y+b.y+c.y)/3+63)].push_back(t);
 }
 float error(float x,float y){
  for(auto& t:bins[int(x-start)*126+int(double(y)+63)]){
   Vec a=t[0],b=t[1]-a,c=t[2]-a,r={x-a.x,y-a.y,0};
   float u=r.cross(c).z/b.cross(c).z,v=b.cross(r).z/b.cross(c).z;
   if(u>=-1e-6 && v>=-1e-6 && u+v<=1.000001f)return 100*rb::absr(a.z+u*b.z+v*c.z-rb::ground(x,y));
  }
  fprintf(stderr,"missing %.9f %.9f\n",x,y);assert(false);return 999;
 }
};
int main(){
 puts("map,start,triangles,edges,badEdges,samples,maxCm,over3");
 int failed=0;
 for(int m=0;m<2;m++){
  rb::setRegion(m);std::vector<unsigned short> raw(4033*4033);
  FILE* f=nullptr;assert(!fopen_s(&f,m?"Worlds/Whitefall/Whitefall.r16":"Worlds/Blackpine/Blackpine.r16","rb"));
  assert(fread(raw.data(),2,raw.size(),f)==raw.size());fclose(f);
  for(int x0:{414,0,126,252,378,504,630,756,882,1008,1134}){
   Probe p;p.start=x0;
   stitch::build(p,raw.data()+1953*4033+1416+x0,4033,m?300.f:225.f,x0,-63,126,126);
   int bad=0;
   for(auto& e:p.edges){
    int a=e.first.first,b=e.first.second;
    bool border=(a/8192==b/8192 && (a/8192==0 || a/8192==4032))||
                (a%8192==b%8192 && (a%8192==0 || a%8192==4032));
    bad+=e.second!=(border?1:2);
    if(border && b-a!=2 && b-a!=2*8192)++bad;
   }
   float peak=0;int over=0,count=0;
   auto test=[&](float x,float y){float err=p.error(x,y);peak=std::max(peak,err);over+=err>3;count++;};
   std::mt19937 rng(5817+x0);
   for(int i=0;i<30000;i++){
    float x=x0+(rng()%125998+1)*.001f;
    float y=(rng()%125998+1)*.001f-63;
    test(x,y);
    y=(i%2?rb::road(x):rb::bypass(x))+(int(rng()%6801)-3400)*.001f;
    if(y>-63 && y<63)test(x,y);
   }
   if(x0==414)for(int i=0;i<512;i++)for(int j=0;j<512;j++)test(477+(255.5f-i)*120/512,(j-255.5f)*120/512);
   printf("%d,%d,%d,%zu,%d,%d,%.6f,%d\n",m,x0,p.tris,p.edges.size(),bad,count,peak,over);
   fflush(stdout);failed+=bad+over;
  }
 }
 return failed?1:0;
}
