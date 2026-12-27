#pragma once
#include "Snapshot.h"
#include "Geometry.h"

// Pure C++ checks run from either Unreal Automation or the native test executable.
// Return the first failed assertion line; this file does not belong to a shipping build.
namespace rb {
#define RB_TEST(expr) do { if(!(expr))return __LINE__; }while(0)
struct GeometryProbe {
 int total=0,failed=0;
 void emit(Vec a,Vec b,Vec c,Vec n,unsigned color,int surface,int corner){
  if((surface>=Dirt&&surface<=Moss&&n.z<=0)||surface<0||surface>=FinishCount||corner<0)++failed;
  if(surface==Needles){
   if(corner>93||corner%3)++failed;
   else for(int i=0;i<3;i++){
    Vec uv=coords(a,n,surface,corner+i);
    if(!(uv.x>=0 && uv.x<1 && uv.y>=0 && uv.y<1 &&
        int(uv.x*4)+4*int(uv.y*4)==corner/6))++failed;
   }
  }else if(corner!=0)++failed;
  ++total;
  const float area=(b-a).cross(c-a).length();
  if(!(area>0 && area<500000 && n.length()>.4f && n.length()<1.01f && color<=0xffffffu))++failed;
 }
};
inline int sceneTest(){
 GeometryProbe out;
 Builder<GeometryProbe> g{out};
 for(int i=-1;i<=12;i++){
  int previous=out.total;
  g.landscape(i);RB_TEST(out.total>previous && out.total-previous<48000);
 }
 for(int i=0;i<3;i++){int previous=out.total;MakeK4(g,i);RB_TEST(out.total>previous);}
 RB_TEST(out.failed==0);
 for(int i=0;i<=4800;i++){
  float x=float(i)*.25f;
  RB_TEST(!blocked(x,road(x)) && !blocked(x,bypass(x)));
  RB_TEST(water(x,bypass(x))==0);
 }
 RB_TEST(mud(495,road(495))>.99f && water(477,road(477))>.25f);
 return 0;
}
inline int recoveryTest(){
 Drive d;d.begin();d.act(Hook);RB_TEST(d.s.anchor<0);
 d.act(Drill);d.act(Hook);RB_TEST(d.s.anchor>=0);
 for(int i=0;i<120;i++)d.step(0,0,0,1);
 Record r;r.capture(d,1);RB_TEST(r.ok());
 d.begin();RB_TEST(d.restore(r.data) && d.s.anchor>=0);
 for(int i=0;i<650;++i)d.step(0,0,0,1);
 RB_TEST(d.s.x>502 && d.s.sink<.15f && d.s.tension>0);
 d.act(Hook);RB_TEST(d.s.anchor<0 && d.s.tension==0);
 r.data.stage=2;RB_TEST(!r.ok());
 d.act(Recover);RB_TEST(d.s.x==410);
 d.begin();d.act(Interact);d.place(1200,1);d.act(Interact);
 RB_TEST(d.s.stage==1 && d.s.credits==6000);
 return 0;
}
inline int driveTest(bool high){
 Drive d;d.begin();
 RB_TEST(d.mass()==S5Mass);
 d.act(Interact);RB_TEST(d.mass()==S5Mass+350.f && d.s.stage==1);
 float depth=0;
 bool resumed=false;
 for(int tick=0;tick<12000;tick++){
  const auto& q=d.s;
  float look=clampr(q.speed*.83f+3,6,14);
  const float offset=((high?bypass(q.x+look):road(q.x+look))-q.y)/look;
  const float error=offset/(1.f+.28f*offset*offset)-q.yaw;
  float target=minr((q.x>305 && q.x<680)?9.f:13.f,sqrtr(maxr(0.f,5.f*(1200-q.x))));
  if(q.x>1197)target=0;
  const float pedal=clampr((target-q.speed)*.55f,0,1);
  const float brake=target==0 || q.speed>target+1 ? 1.f:0.f;
  for(int k=0;k<4;++k)d.step(pedal,clampr(2.7f*error,-1,1),brake,0);
  depth=maxr(depth,q.ford);
  if(!resumed && q.x>750){
   Record saved;saved.capture(d,18);RB_TEST(saved.ok());
   d.begin();RB_TEST(d.restore(saved.data));
   RB_TEST(q.hand && q.rutCount>0 && q.x==saved.data.x && q.stage==1);
   resumed=true;
  }
  if(q.x>1196 && q.speed==0)break;
 }
 RB_TEST(resumed && d.s.passed==4 && d.s.branch==(high?2:1));
 RB_TEST(high?depth==0:depth>.25f);
 d.act(Interact);RB_TEST(d.s.stage==2 && d.s.credits==6000+SlicePay);
 Record paid;paid.capture(d,19);d.begin();
 RB_TEST(paid.ok() && d.restore(paid.data));
 d.act(Interact);RB_TEST(d.s.stage==2 && d.s.credits==6000+SlicePay);
 return 0;
}
#undef RB_TEST
}
