#include "Drive.h"
#include "Impact.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
using namespace rb;
using namespace rb::impact;
int main(){
 for(int id:{8,0,10}){
  selectVehicle(id);State s{};
  for(float& z:s.wheelZ)z=Radius;
  Hull hull(s,0);
  for(int i=-80;i<=80;i++){
   const auto wall=box(Steel,{4,0,1},{.002f,8,1},i*deg);
   Hit hit;hull.cast({10,0,0},wall,hit);
   assert(hit.part>=0);
   auto r=resolve(S5Mass,22,{1,0,0},hit);
   assert(absr(r.speed)<=22.00001f);
  }
  Hit h;hull.cast({10,0,0},box(Gate,{5,0,4.8f},{.3f,6,.3f}),h);
  assert(h.part<0);
  hull.cast({10,0,0},box(Rock,{5,HalfTrack,.08f},{.2f,.15f,.08f}),h);
  assert(h.part==3);
  auto crate=box(Crate,{6,0,.5f},{.5f,.5f,.5f});
  Hit c;hull.cast({10,0,0},crate,c);assert(c.part==0);
  auto m=resolve(S5Mass,8,{1,0,0},c);
  assert(m.propVelocity.x>0 && m.speed*m.speed*S5Mass+dot(m.propVelocity,m.propVelocity)*specs[Crate].kg<=64*S5Mass);
  c.kind=Fence;
  assert(resolve(S5Mass,8,{1,0,0},c).broken && !resolve(S5Mass,.1f,{1,0,0},c).broken);
  printf("id=%d thinWallAngles=161 overhead=clear wheel=%d crate=pass fence=pass\n",id,h.part);
 }
}
