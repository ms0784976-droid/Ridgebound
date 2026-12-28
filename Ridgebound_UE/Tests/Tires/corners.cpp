#include "Snapshot.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace rb;
static float drift(int id,int region,int station,float steer){
 selectVehicle(id);setRegion(region);
 Drive d;d.begin();d.place(float(station),1);
 auto& q=d.s;
 q.speed=6;q.steer=steer;q.hand=0;
 float maxAngle=0;
 for(int i=0;i<24;i++){
  float x=q.x,y=q.y;
  d.step(.25f,steer,0,0);
  assert(validState(q) && q.speed>0);
  float side=(q.x-x)*sinr(q.yaw)-(q.y-y)*cosr(q.yaw);
  if(steer)assert(side*steer>0);
  else assert(d.dash.drift==0);
  assert(hypot2(q.x-x,q.y-y)<=q.speed*dt+.0001f);
  maxAngle=maxr(maxAngle,absr(d.dash.drift));
 }
 return maxAngle/deg;
}
int main(){
 assert(tireFlex(0)==0 && tireFlex(3000)<tireFlex(6000) && tireFlex(20000)<=.032f);
 puts("vehicle,steer,dryDeg,snowDeg,clayDeg");
 for(int id:{8,0,10})for(int steer:{-1,0,1}){
  float dry=drift(id,0,125,float(steer));
  float snow=drift(id,1,125,float(steer));
  float clay=drift(id,0,495,float(steer));
  if(steer)assert(dry>0 && snow>dry && clay>dry);
  printf("%d,%d,%.4f,%.4f,%.4f\n",id,steer,dry,snow,clay);
 }
}
