#include "Snapshot.h"
#include <cstdio>
#include <cassert>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace rb;
template<class T> void storeFile(const char* name,std::vector<T>& data){
 FILE* f=nullptr; assert(!fopen_s(&f,name,"wb"));
 assert(fwrite(data.data(),sizeof(T),data.size(),f)==data.size());fclose(f);
}
int main(){
 using namespace rb::pass;
 std::vector<unsigned short> h(N);
 std::vector<unsigned char> soil(N);
 float peak=0;
 for(int k=0;k<N;k++){
  float x=float(k%W-100),y=float(k/W-120),z=surfaceZ(x,y);
  h[k]=static_cast<unsigned short>(std::lround(z*12800.f/225.f)+32768);
  soil[k]=static_cast<unsigned char>(std::lround(designMud(x,y)*255));
  peak=maxr(peak,absr((int(h[k])-32768)*225.f/12800-z)*100);
 }
 printf("samples=%d peakCm=%.7f\n",N,peak);assert(peak<=1.176835f);
 assert(mountPass(h.data(),soil.data()));
 storeFile("Blackpine.r16",h);storeFile("Mud.r8",soil);
 puts("id,safe,metres,seconds,ford,sink,winch,impacts,gates,stage,credits");
 for(float center:{1375.f,2525.f})for(int car:{8,0,10})for(int sign:{-1,1}){
  selectVehicle(car);Drive test;test.begin();test.place(center,1);
  assert(test.query({},0).part<0);
  assert(test.query({0,sign*3.f,0},0).part>=0);
 }
 for(int car:{8,0,10})for(int safe:{0,1}){
  selectVehicle(car);Drive d;d.begin();d.act(Interact);auto& s=d.s;
  float dist=0,waterMax=0,sink=0;int hooks=0;bool checked=false;
  for(int t=0;t<120*750;t++){
   float x=s.x,y=s.y,v=s.speed;
   if(!checked && x>2450){
    Record r,read;r.capture(d,2);
    assert(read.decode(reinterpret_cast<const unsigned char*>(&r),sizeof(r)));
    Drive copy;copy.begin();assert(copy.restore(read.data));
    assert(copy.s.x==s.x && copy.s.passed==3 && copy.s.route==s.route);
    r.data.x+=1;assert(!r.ok());checked=true;
   }
   float look=clampr(v*.83f+3,6,14);
   float steer=2.7f*(std::atan2((safe?bypass(x+look):road(x+look))-y,look)-s.yaw);
   float target=x>3197?0.f:minr((x>305&&x<680)||(x>1490&&x<2000)?9.f:13.f,sqrtr(maxr(0,5*(3200-x))));
   if(s.soft>.75f&&v<1&&s.anchor<0){d.act(Hook);if(s.anchor>=0)hooks++;}
   if(s.soft<.65f&&s.anchor>=0)d.act(Hook);
   d.step(clampr((target-v)*.55f,0,1),clampr(steer,-1,1),target==0||v>target+1?1.f:0.f,s.anchor>=0?1.f:0.f);
   float moved=hypot2(s.x-x,s.y-y);
   assert(std::isfinite(moved)&&moved<.3f);
   dist+=moved;waterMax=maxr(waterMax,s.ford);sink=maxr(sink,s.sink);
   if(t%600==0 && !validState(s)){printf("invalid %f\n",s.x);return 3;}
   if(s.x>3196 && s.speed==0){d.act(Interact);break;}
   if(t%2400==0)fprintf(stderr,"%.2f ",s.x);
  }
  printf("%d,%d,%.2f,%.2f,%.4f,%.4f,%d,%d,%d,%d,%d\n",car,safe,dist,s.elapsed,waterMax,sink,hooks,d.impactSerial,s.passed,s.stage,s.credits);
  if(!(checked && dist>3000 && s.stage==2 && s.passed==4 && s.credits==6180 && s.branch==safe+1 && (safe?waterMax==0:waterMax>.2f)))return 2;
 }
}
