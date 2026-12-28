#include "Snapshot.h"
#include <cstdio>
#include <cassert>
#include <initializer_list>
using namespace rb;
int main(int argc,char**){
 puts("id,mode,startDepthM,endX,endDepthM,exitSeconds");
 int failures=0;
 for(int id:{8,0,10}) for(int mode=0;mode<6;mode++){
  selectVehicle(id); Drive d;d.begin();d.act(Interact);d.place(495,1);
  auto& s=d.s;
  s.driveMode=mode==0?0:2;
  if(mode>0){
   for(int i=0;i<720;i++)d.step(1,0,0,0);
   assert(s.speed==0 && s.sink>.15f);
   if(mode!=1)d.act(CycleDrive);
   if(mode>=3)d.act(LowGear);
   if(mode==5){for(auto& depth:s.cut)depth=.34f;s.sink=.34f;}
  }
  float start=s.sink,elapsed=-1;
  for(int i=0;i<120*60;i++){
   d.step(mode==4?-1:1,0,0,0);
   assert(validState(s) && s.anchor<0 && !s.tension);
   for(auto& w:d.dash.tire)assert(hypot2(w.longN,w.lateralN)<=w.limit+.01f);
   if((mode==4?s.x<488:s.x>502) && s.sink<.1f){elapsed=(i+1)*dt;break;}
  }
  printf("%d,%d,%.4f,%.3f,%.4f,%.3f\n",id,mode,start,s.x,s.sink,elapsed);
  if((elapsed<0)!=(mode==1))failures++;
 }
 return argc>1?0:failures;
}
