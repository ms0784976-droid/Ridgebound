#include "Drive.h"
#include <vector>
#include <cstdio>
#include <cassert>
#include <cmath>
using namespace rb;
template<class T> void readInput(const char* name,std::vector<T>& v){
 FILE* f=nullptr;
 assert(!fopen_s(&f,name,"rb"));
 assert(fread(v.data(),sizeof(T),v.size(),f)==v.size());
 fclose(f);
}
int main(){
 setRegion(1);
 std::vector<unsigned short> z(pass::N);
 std::vector<unsigned char> snow(pass::N);
 readInput("Whitefall.r16",z);readInput("Mud.r8",snow);
 assert(mountPass(z.data(),snow.data()));
 selectVehicle(8);
 Drive d;d.begin();
 puts("route,x,y,z,grade20Pct,surface");
 for(int route=0;route<2;route++){
  auto lane=route?bypass:road;
  for(int x=0;x<=3200;x++){
   float y=lane(float(x)),height=ground(float(x),y),grade=0;
   if(x>=20){
    float length=0;
    for(int j=x-20;j<x;j++)length+=hypot2(1,lane(j+1)-lane(j));
    grade=100*(height-ground(x-20,lane(x-20)))/length;
   }
   assert(std::isfinite(height+grade) && absr(y)<120);
   printf("%d,%d,%.4f,%.4f,%.4f,%d\n",route,x,y,height,grade,int(d.surface(x,y,mud(x,y),water(x,y))));
  }
 }
}
