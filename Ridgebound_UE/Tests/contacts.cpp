#include "TrialTests.h"
#include <cassert>
#include <cstdio>
int main(){
 using namespace rb;
 setRegion(0);selectVehicle(8);
 int trees=0,rocks=0,stops=0;
 for(int i=1;i<119;i++)for(int j=-8;j<8;j++){
  pine::Stand t{};
  if(!pine::stand(i,j,t))continue;
  assert(obstacleMargin(t.x-2.3f,t.y,0,t)<0);
  if(!t.rock && !pine::windthrow(t))assert(obstacleMargin(t.x-2.3f,t.y,pi*.5f,t)>0);
  (t.rock?rocks:trees)++;
  if(stops<40){
   Drive d;d.begin();auto& a=d.s;
   a.x=t.x-6;a.y=t.y;a.speed=8;a.yaw=0;a.hand=0;
   if(clearance(a.x,a.y,0)<0)continue;
   d.contacts(true);
   for(int k=0;k<120;k++){
    d.step(.6f,0,0,0);
    assert(clearance(a.x,a.y,a.yaw)>=0);
   }
   assert(a.x<t.x-2.f);stops++;
  }
 }
 assert(stops==40 && trees && rocks);
 Drive d;d.begin();d.place(495,1);
 for(int k=0;k<180;k++)d.step(0,0,0,0);
 float staticSink=d.s.sink;
 for(int k=0;k<140;k++)d.step(1,0,0,0);
 printf("trees=%d rocks=%d approaches=%d rest=%.4f spin=%.4f tracks=%d\n",trees,rocks,stops,staticSink,d.s.sink,d.s.rutCount);
 assert(staticSink>.04f && d.s.sink>staticSink && d.s.rutCount>0);
 assert(recoveryTest()==0);
 for(int i=0;i<FleetCount;i++){selectVehicle(i);int high=driveTest(true),low=driveTest(false);assert(!high && !low);}
}
