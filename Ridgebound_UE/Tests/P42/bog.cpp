#include <cstdio>
#include <cmath>
#include <initializer_list>
#include <vector>
#include "Drive.h"
using namespace rb;
int main(){
 std::vector<unsigned short> z(pass::N);
 std::vector<unsigned char> mask(pass::N);
 FILE* f=nullptr;
 if(fopen_s(&f,"Blackpine.r16","rb")||fread(z.data(),2,z.size(),f)!=z.size())return 1;
 fclose(f);
 if(fopen_s(&f,"Mud.r8","rb")||fread(mask.data(),1,mask.size(),f)!=mask.size())return 2;
 fclose(f);
 if(!mountPass(z.data(),mask.data()))return 3;
 puts("id,mode,seconds,deltaX,maxSinkCm,peakSlip,cleared");
 for(int car:{8,0,10})for(int mode:{0,1,2,3}){
  selectVehicle(car);Drive d;d.begin();d.act(Interact);d.place(1746,1);
  auto& s=d.s;
  float deep=0,spin=0;
  if(mode==3){d.place(1714,1);}
  const float start=s.x;
  if(mode==1||mode==3)d.act(LowGear);
  int i=0;
  for(;i<7200 && s.x<1775;i++){
   float look=6,aim=2.7f*(std::atan2(road(s.x+look)+(mode==3?1.85f:0)-s.y,look)-s.yaw);
   if(mode==2&&i>=600){
    if(s.anchor>=0 && d.anchorRange(s.anchor)<3)d.act(Hook);
    if(s.anchor<0)d.act(Hook);
   }
   float x=s.x;
   d.step(mode==1||mode==3?.57f:1,clampr(aim,-1,1),0,s.anchor>=0?1:0);
   if(!std::isfinite(s.sink+s.x+s.speed)||absr(s.x-x)>.3f)return 4;
   deep=maxr(deep,s.sink);spin=maxr(spin,s.slip);
  }
  printf("%d,%d,%.3f,%.2f,%.2f,%.3f,%d\n",car,mode,i/120.f,s.x-start,100*deep,spin,s.x>=1775);
 }
}
