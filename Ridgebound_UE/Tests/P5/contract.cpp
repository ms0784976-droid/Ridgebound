#include "Snapshot.h"
#include <cassert>
#include <cmath>
#include <vector>
#include <cstdio>
#define TCHAR char
#define TEXT(x) x
#include "Jobs.h"
using namespace rb;
template<class T>void read(const char* path,std::vector<T>& buf){
 FILE* f=nullptr;assert(!fopen_s(&f,path,"rb"));assert(fread(buf.data(),sizeof(T),buf.size(),f)==buf.size());fclose(f);
}
int main(){
 puts("id,vehicle,safe,seconds,metres,passed,credits,impacts,restored");
 for(auto job:jobs::Board){
  setRegion(job.Map);SlicePay=job.Pay;Survey=job.Pay==jobs::Board[2].Pay;
  pass::live=false;
  std::vector<unsigned short> h(pass::N);std::vector<unsigned char> m(pass::N);
  read(Region?"../../Evidence/P43/Inputs/Whitefall.r16":"../../Evidence/P42/Inputs/Blackpine.r16",h);
  read(Region?"../../Evidence/P43/Inputs/Mud.r8":"../../Evidence/P42/Inputs/Mud.r8",m);
  assert(mountPass(h.data(),m.data()));
  for(int car:{8,0,10})for(int safe:{0,1}){
   selectVehicle(car);Drive d;d.begin();d.act(Interact);auto& s=d.s;
   assert(d.mass()==S5Mass+(Survey?0:350));
   if(Survey){
    d.place(posts[0],1);s.speed=6;d.progress();assert(!s.passed);
    d.act(Recover);assert(s.elapsed>=15);d.begin();d.act(Interact);
   }
   float distance=0;bool restored=false;
   for(int i=0;i<120*600;i++){
    if(!restored && s.x>2600){
     Record r,b;r.capture(d,4);assert(b.decode((unsigned char*)&r,sizeof r));
     d.begin();assert(d.restore(b.data));assert(s.passed==3);restored=true;
    }
    if(s.x>3196 && s.speed==0){d.act(Interact);break;}
    float x=s.x,y=s.y,v=s.speed,look=clampr(v*.83f+3,6,14);
    float t=x>3197?0:minr((x>305&&x<680)||(x>1490&&x<2000)?9:13,sqrtr(maxr(0,5*(3200-x))));
    if(Survey && s.passed<3 && posts[s.passed]-x<72)t=minr(t,3.4f);
    if(s.soft>.75f&&v<1&&s.anchor<0)d.act(Hook);
    if(s.soft<.65f&&s.anchor>=0)d.act(Hook);
    d.step(clampr((t-v)*.55f,0,1),clampr(2.7f*(std::atan2((safe?bypass(x+look):road(x+look))-y,look)-s.yaw),-1,1),t==0||v>t+1?1:0,s.anchor>=0?1:0);
    float moved=hypot2(s.x-x,s.y-y);
    assert(moved<.3f && std::isfinite(moved));distance+=moved;
   }
   printf("%s,%d,%d,%.2f,%.2f,%d,%d,%d,%d\n",job.Id,car,safe,s.elapsed,distance,s.passed,s.credits,d.impactSerial,restored);fflush(stdout);
   assert(restored&&distance>3000&&s.stage==2&&s.passed==4&&s.credits==6000+job.Pay&&s.branch==1+safe&&!d.impactSerial);
   Record r,b;r.capture(d,5);assert(b.decode((unsigned char*)&r,sizeof r));
   d.begin();assert(d.restore(b.data));d.act(Interact);assert(s.credits==6000+job.Pay);
   r.data.credits++;assert(!b.decode((unsigned char*)&r,sizeof r));
  }
 }
}
