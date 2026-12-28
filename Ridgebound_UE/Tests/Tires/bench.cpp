#include "Snapshot.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace rb;
// Fixed road station, retaining the suspension, transmission, loads and input history.
int main(){
 puts("vehicle,region,station,drive,kmh1,kmh5,kmh15,time60,bed,peakSlip,sideDegrees,grime");
 for(int id:{8,0,10})for(int region:{0,1})for(int x:{125,495})for(int test:{1,-1,2}){
  setRegion(region);selectVehicle(id);
  Drive d;d.begin();d.place(float(x),1);
  auto& s=d.s;const State start=s;
  float t60=-1,peak=0,slipAngle=0;
  if(test==2){s.speed=8;s.hand=0;s.steer=1;}
  printf("%d,%d,%d,%d",id,region,x,test);
  for(int t=1;t<=1800;t++){
   s.x=start.x;s.y=start.y;s.yaw=start.yaw;
   d.step(test==2?.45f:float(test),test==2?1.f:0,0,0);
   assert(validState(s));
   for(auto& w:d.dash.tire)assert(hypot2(w.longN,w.lateralN)<=w.limit+.02f);
   float a=(s.x-start.x)*sinr(s.yaw)-(s.y-start.y)*cosr(s.yaw);
   if(test==2 && t<=30 && s.speed>2)slipAngle=maxr(slipAngle,absr(a)/(dt*s.speed*deg));
   peak=maxr(peak,s.slip);
   if(s.speed*3.6f>=60 && t60<0)t60=t*dt;
   if(t==120 || t==600 || t==1800)printf(",%.3f",3.6f*s.speed);
  }
  printf(",%.3f,%d,%.4f,%.3f,%.3f\n",t60,int(d.dash.tire[0].bed),peak,slipAngle,s.grime);
 }
}
