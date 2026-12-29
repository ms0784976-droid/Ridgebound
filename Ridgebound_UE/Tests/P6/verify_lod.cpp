#include "S5Stream.h"
#include <cstdio>
#include <vector>
#include <cassert>
#include <cmath>
struct Inspect{
 unsigned count=0,idx[3]{},triangles=0,collapsed=0;
 std::vector<rb::Vec> points;
 void start(unsigned,unsigned,unsigned,unsigned){points.clear();count=0;}
 void push(const rb::S5Vertex& v){points.push_back(v.p);}
 void index(unsigned k){
  idx[count++]=k;
  if(count!=3)return;
  count=0;
  auto a=points[idx[0]],b=points[idx[1]],c=points[idx[2]];
  if((b-a).cross(c-a).length()==0)collapsed++;
  triangles++;
 }
 void finish(){assert(count==0);}
};
int main(int argc,char** argv){
 assert(argc==3);
 const char* names[]={"Asterion","Vale","Roam","Brink","Drift","Cirque","","","Summit","","Larch"};
 puts("vehicle,lod,triangles,degenerate");
 for(int i:{0,1,2,3,4,5,8,10}){
  rb::selectVehicle(i);
  for(int lod:{0,1}){
   char path[1024];
   sprintf_s(path,"%s/%s.rbm",argv[lod+1],names[i]);
   FILE* f=nullptr;assert(!fopen_s(&f,path,"rb"));fseek(f,0,SEEK_END);
   std::vector<unsigned char> bytes(ftell(f));rewind(f);
   assert(fread(bytes.data(),1,bytes.size(),f)==bytes.size());fclose(f);
   rb::S5Stream stream{bytes.data(),unsigned(bytes.size())};
   Inspect inspect;assert(stream.read(inspect));
   printf("%s,%d,%u,%u\n",names[i],lod,inspect.triangles,inspect.collapsed);
  }
 }
}
