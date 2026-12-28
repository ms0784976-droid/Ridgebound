#include "Snapshot.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace rb;
int main(){
 for(int id:{8,0,10})for(int map:{0,1}){
  selectVehicle(id);setRegion(map);
  Drive d;auto& s=d.s;
  d.begin();d.place(12.25f,0);s.y=4.4f;s.yaw=0;d.contacts(true);
  assert(d.query({},0).part<0);
  for(int tick=0;tick<600 && !d.impactSerial;tick++){
   d.step(1,0,0,0);assert(!d.recoveryWait);
  }
  assert(d.impactSerial && d.lastMaterial==impact::Steel && s.frameLoss>0);
  for(int i=0;i<4;i++){
   d.begin();auto target=d.yardProp(i);
   s.x=target.center.x-4.5f;s.y=target.center.y;
   s.hand=0;s.speed=8;d.contacts(true);
   for(int t=0;t<100 && !d.shock;t++)d.step(0,0,0,0);
   if(!d.shock || d.lastMaterial!=target.kind || !validState(s))fprintf(stderr,"id=%d map=%d i=%d hit=%d shock=%f x=%f broken=%d valid=%d\n",id,map,i,d.lastMaterial,d.shock,s.x,s.fenceDown,validState(s));
   assert(d.shock && d.lastMaterial==target.kind && validState(s));
   if(i==2)assert(s.fenceDown && s.speed>0);
   if(i==3){assert(s.boxVX>0);float x=s.boxX;d.step(0,0,1,0);assert(s.boxX>x);}
   else if(i<2){
    assert(s.frameLoss>0 && s.axleLoss>0 && s.engineLoss>0 && s.speed<0);
    Record record;record.capture(d,1);assert(record.ok());d.begin();
    assert(d.restore(record.data) && s.frameLoss==record.data.frameLoss);
    d.act(Repair);assert(!s.frameLoss && !s.axleLoss && !s.engineLoss);
   }
  }
  d.begin();s.x=21;s.y=4.4f;d.contacts(true);d.step(0,0,0,0);
  assert(d.recoveryWait>0 && d.query({},s.yaw).part<0 && validState(s));
  Record r;r.capture(d,2);assert(r.ok());
  d.begin();s.x=12;d.contacts(true);s.speed=10;s.hand=0;
  for(int i=0;i<150;i++)d.step(.6f,0,0,0);
  assert(s.x>18 && !d.shock);
  printf("id=%d map=%d steel concrete fence crate repair save overlap gate-clear PASS\n",id,map);
 }
}
