#include "Snapshot.h"
#include <cmath>
#include <cstdio>
#include <cassert>
#include <initializer_list>
using namespace rb;
static void step(Drive& d,int ticks,float gas=0,float brake=0){
 for(int k=0;k<ticks;k++){
  d.step(gas,0,brake,0);
  assert(validState(d.s) && std::isfinite(d.dash.rollRisk) && std::isfinite(d.s.z));
  for(auto& w:d.dash.tire)assert(w.normal>=0 && hypot2(w.longN,w.lateralN)<=w.limit+.02f);
 }
}
static void submerge(Drive& d){
 d.begin();
 for(int x=472;x<=482;x++)for(int y=15;y<=23;y++){
  d.place(float(x),1);d.s.y+=float(y);d.contacts(true);
  if(clearance(d.s.x,d.s.y,d.s.yaw)>1 && water(d.s.x,d.s.y)>.9f &&
     water(d.s.x+HalfBase*cosr(d.s.yaw),d.s.y+HalfBase*sinr(d.s.yaw))>.9f)return;
 }
 assert(false);

}
int main(){
 for(int id:{8,0,10}){
  setRegion(0);selectVehicle(id);Drive d;
  submerge(d);step(d,180);assert(!d.s.stalled && d.s.immersion==180);
  float depth=d.dash.bodyWater;step(d,120);assert(d.s.stalled && d.s.rpm==0);
  Record save;save.capture(d,99);assert(save.ok());d.begin();assert(d.restore(save.data));
  step(d,15,1);assert(d.s.stalled && d.dash.torque==0);
  d.act(Recover);assert(!d.s.stalled && d.s.x==0);step(d,120,1);assert(d.s.speed>0);
  assert(fluidDrag(6,.4f)==4*fluidDrag(3,.4f) && fluidDrag(6,0)==0);
  d.begin();d.act(Interact);d.place(495,1);
  step(d,90);float fresh=d.s.sink;
  for(int i=0;i<3 && d.s.driveMode!=2;i++)d.act(CycleDrive);
  step(d,720,1);
  assert(d.s.cut[2]>d.s.cut[0] && d.s.rutCount>0);
  save.capture(d,100);d.begin();assert(save.ok() && d.restore(save.data));
  d.place(495,1);step(d,90);const float again=d.s.sink;
  assert(again>fresh+.005f);
  d.begin();step(d,600);const float z=d.s.z;
  step(d,3600);assert(absr(z-d.s.z)<.0001f && d.s.speed==0);
  d.s.z+=.5f;d.contacts(false);assert(d.s.loads[0]==0);
  d.begin();d.act(Interact);assert(d.mass()==FleetSpecs[id].mass+350);
  d.s.roll=.4f;step(d,1);assert(d.dash.rollRisk>.3f);
  float downhill=0,coast=0;
  for(int i=0;i<2;i++){
   d.begin();
   for(int j=140;j<460;j++){
    d.place(float(j),1);
    if(d.s.pitch<-.08f)break;
   }
   assert(d.s.pitch<-.08f);d.s.hand=0;d.s.speed=6;
   if(i)d.act(Neutral);else d.act(LowGear);
   step(d,120);if(i)coast=d.s.speed;else downhill=d.s.speed;
  }
  assert(coast>downhill);
  d.begin();d.s.driveMode=1;step(d,10,.25f);
  assert(d.dash.tire[0].longN>0 && !d.dash.tire[2].longN);
  printf("id=%d depth=%.3f stalled180=0 stalled300=1 restart=1 first=%.5f second=%.5f descentLow=%.4f neutral=%.4f\n",id,depth,fresh,again,downhill,coast);
 }
}
