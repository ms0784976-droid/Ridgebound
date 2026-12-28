// MSVC /std:c++17 /O2 /EHsc /ISource/Ridgebound/Sim, assertions enabled.
#include "Snapshot.h"
#include <cstdio>
#include <initializer_list>
#include <cassert>
#include <cmath>
using namespace rb;
static unsigned replay(int id,int tactic,FILE* series){
 selectVehicle(id);
 Drive d;d.begin();d.act(Interact);d.place(495,1);
 auto& s=d.s;
 for(int i=0;i<3 && s.driveMode!=2;i++)d.act(CycleDrive);
 assert(s.driveMode==2 && !s.sink && !s.rutCount);
 unsigned digest=2166136261u;
 float peak=0,slip=0,deep=0,belly=0;
 int t=0;
 for(;t<66*120;t++){
  const int after=t-720;
  if(after==0){
   assert(s.stuck>3 && s.sink>.15f && s.slip>.5f && s.speed==0 && d.dash.belly>0);
   deep=s.sink;belly=d.dash.belly;
   if(tactic==1){d.act(Hook);assert(s.anchor>=0);}
   if(tactic==2){d.act(CycleDrive);d.act(LowGear);assert(s.driveMode==0 && s.low);}
  }
  const float pedal=after<0 || !tactic?1.f:tactic==1?0.f:after<480?-.115f:.33f;
  const float reel=tactic==1 && after>=0?1.f:0.f;
  d.step(pedal,0,0,reel);
  assert(validState(s) && std::isfinite(s.z) && std::isfinite(d.dash.drag));
  Record snap;snap.capture(d,t+1);
  digest=(digest^snap.guard)*16777619u;
  for(int i=0;i<4;i++){
   auto& w=d.dash.tire[i];
   assert(w.normal>=0 && hypot2(w.longN,w.lateralN)<=w.limit+.01f);
   peak=maxr(peak,w.depth);slip=maxr(slip,absr(w.slip));
  }
  if(series && (t%12==0 || t==719))
   fprintf(series,"%d,%d,%d,%.4f,%.3f,%.3f,%.4f,%.4f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.3f,%d,%.2f\n",id,tactic,t+1,
    (t+1)*dt,pedal,reel,s.x,s.speed,s.cut[0],s.cut[1],s.cut[2],s.cut[3],s.slip,d.dash.belly,d.dash.drag,s.anchor,s.tension);
  if(tactic && after>0 && s.x>502 && s.sink<.1f)break;
 }
 if(!tactic)assert(s.speed==0 && s.stuck>60 && absr(s.x-495)<.1f);
 else assert(t<66*120 && s.x>502 && s.sink<.10f);
 if(series)printf("%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%u\n",id,tactic,deep,belly,peak,slip,tactic?(t+1-720)*dt:-1.f,s.x,digest);
 return digest;
}
int main(int argc,char** argv){
 assert(argc==2);FILE* f=nullptr;assert(!fopen_s(&f,argv[1],"wx"));
 fprintf(f,"id,strategy,tick,sec,pedal,reel,x,mps,FL,FR,RL,RR,slip,belly,dragN,anchor,tensionN\n");
 puts("id,strategy,stuckDepthM,belly,peakWheelM,peakSlipMps,releaseSec,x,digest");
 for(int id:{8,0,10}){
  for(int scenario:{0,1,2}){
   unsigned a=replay(id,scenario,f),b=replay(id,scenario,nullptr);assert(a==b);
  }
 }
 fclose(f);
}
