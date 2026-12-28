#include "Snapshot.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
#include <cmath>
using namespace rb;
using namespace rb::impact;
static unsigned run(int id,Kind k,int kmh,bool report){
 selectVehicle(id);Drive d;d.begin();
 auto& s=d.s;s.hand=0;s.speed=kmh/3.6f;
 const float v=s.speed;
 Hull hull(s,0);float front=0;
 for(auto& p:hull.parts)front=maxr(front,p.center.x+extent(p,{1,0,0}));
 const float half=k==Tree?.2f:k==Rock?1.4f:k==Gate?.38f:.05f;
 const float face=front+v*dt*.55f;
 const Box target=box(k,{face+half,0,s.z+1},{half,k==Steel?2.f:half,1.3f});
 d.solidMove(v*dt,0,0,&target);
 assert(d.contact.part>=0 && d.contact.kind==k && d.impactSerial==1);
 const float after=s.speed;
 float peak=absr(after-v)/dt,settle=0,halfSecond=0,minGap=10;
 assert(after*after<=v*v);
 unsigned hash=2166136261u;
 for(int tick=0;tick<=600;tick++){
  assert(validState(s) && std::isfinite(s.z));
  Hull current(s,s.yaw);
  for(const auto& p:current.parts)minGap=minr(minGap,face-p.center.x-extent(p,{1,0,0}));
  assert(d.query({},s.yaw,&target).part<0);
  if(absr(s.speed)>.01f)settle=(tick+1)*dt;
  if(tick==60)halfSecond=absr(s.speed);
  Record r;r.capture(d,tick+1);hash=(hash^r.guard)*16777619u;
  const float old=s.speed;
  d.step(0,0,0,0);
  peak=maxr(peak,absr(old-s.speed)/dt);
 }
 assert(settle<=5 && minGap>=0);
 if(k==Steel && kmh==20)assert(halfSecond<.1f*v && absr(after)<=.15f*v);
 if(report)printf("%d,%s,%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%u\n",
  id,k==Steel?"steel":k==Tree?"tree":k==Rock?"rock":"gate",specs[k].sound,kmh,v,after,peak,.5f*d.mass()*v*v,.5f*d.mass()*after*after,s.frameLoss,s.axleLoss,s.engineLoss,settle,halfSecond,minGap,hash);
 return hash;
}
int main(){
 puts("id,material,sound,inputKmh,beforeMps,afterMps,peakMps2,beforeJ,afterJ,frameLoss,axleLoss,engineLoss,settleSec,speedAtHalfMps,minGapM,digest");
 for(int id:{8,0,10})for(Kind k:{Steel,Rock,Tree,Gate})for(int v:{5,10,20,30,50}){
  unsigned a=run(id,k,v,true),b=run(id,k,v,false);assert(a==b);
 }
}
