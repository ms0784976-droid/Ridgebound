#pragma once
#include "MathRB.h"
#include "Fleet.h"

namespace rb::impact {
enum Kind { Steel, Concrete, Rock, Tree, Gate, Fence, Crate, Count };
struct Spec {
 float kg,restitution,friction,breakJ,hz;
 unsigned tint;
 const char *sound,*effect;
};
// kg=0 means anchored. Energy thresholds are in joules along the contact normal.
inline constexpr Spec specs[]={
 {0,.065f,.52f,0,175,0xffbc62,"clang","sparks"},
 {0,.025f,.77f,0,82,0xbda98e,"thud","grit"},
 {0,.045f,.71f,0,101,0xc4ad97,"crack","dust"},
 {0,.035f,.62f,0,128,0x97734b,"trunk","bark"},
 {0,.055f,.57f,0,153,0xe6b47a,"post","chips"},
 {0,.018f,.50f,2200,220,0xdba866,"snap","splinters"},
 {115,.12f,.49f,0,95,0xbb8550,"box","chips"}
};
struct Box {
 Vec center,half,axis[3];
 Kind kind;
};
inline Box box(Kind kind,Vec p,Vec h,float yaw=0,float pitch=0,float roll=0){
 return {p,h,{rotate({1,0,0},yaw,pitch,roll),rotate({0,1,0},yaw,pitch,roll),rotate({0,0,1},yaw,pitch,roll)},kind};
}
inline float dot(Vec a,Vec b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float extent(const Box& b,Vec n){
 return absr(dot(b.axis[0],n))*b.half.x+absr(dot(b.axis[1],n))*b.half.y+absr(dot(b.axis[2],n))*b.half.z;
}
struct Hit {
 float fraction=2,overlap=0;
 Vec normal{};
 Kind kind=Steel;
 int part=-1;
};
// Intersect the time intervals of every separating axis, including edge pairs.
// Exact for fixed orientation over the translation. Rotation uses a padded midpoint.
inline void sweep(const Box& a,Vec delta,const Box& b,int part,Hit& best,float pad=0){
 float enter=-1e9f,leave=1,depth=1e9f;
 Vec normal{},escape{};
 const Vec offset=a.center-b.center;
 auto clip=[&](Vec n){
  float len=dot(n,n);
  if(len<1e-8f)return true;
  n=n*(1.f/sqrtr(len));
  const float span=extent(a,n)+extent(b,n)+pad;
  const float p=dot(offset,n),v=dot(delta,n);
  const float gap=span-absr(p);
  if(gap<depth){depth=gap;escape=p<0?n*(-1.f):n;}
  if(absr(v)<1e-8f)return gap>=0;
  float t=(-span-p)/v,u=(span-p)/v;
  if(t>u){float temp=t;t=u;u=temp;}
  if(t>enter){enter=t;normal=v>0?n*(-1.f):n;}
  leave=minr(leave,u);
  return enter<=leave && leave>=0 && enter<=best.fraction;
 };
 for(int i=0;i<3;i++)if(!clip(a.axis[i]) || !clip(b.axis[i]))return;
 for(auto x:a.axis)for(auto y:b.axis)if(!clip(x.cross(y)))return;
 if(enter<=0){
  if(dot(delta,escape)>0 && delta.length()>0)return;
  if(depth<=0 && dot(delta,escape)>=0)return;
  normal=escape;enter=0;
 }
 if(enter<best.fraction || (enter==0 && depth>best.overlap))
  best={enter,maxr(0,depth),normal,b.kind,part};
}
struct Hull {
 Box parts[7];
 float pad;
 template<class S> Hull(const S& s,float oldYaw){
  const float angle=wrap(s.yaw-oldYaw),yaw=oldYaw+.5f*angle;
  const float nose=FleetSpecs[Selected].nose;
  pad=absr(angle)*.5f*(nose+1.5f);
  auto piece=[&](int i,Vec offset,Vec size){
   parts[i]=box(Steel,Vec{s.x,s.y,s.z}+rotate(offset,yaw,s.pitch,s.roll),size,yaw,s.pitch,s.roll);
  };
  piece(0,{0,0,.73f},{nose+.035f,HalfTrack+.16f,.52f});
  // Maintain the legacy horizontal bumper envelope on a cross-slope.
  parts[6]=box(Steel,{s.x,s.y,s.z+.53f},{nose+.01f,HalfTrack+.16f,.23f},yaw);
  piece(1,{-.22f,0,1.52f},{nose*.62f,HalfTrack+.04f,.46f});
  for(int i=0;i<4;i++)piece(i+2,{i<2?HalfBase:-HalfBase,i%2?HalfTrack:-HalfTrack,s.wheelZ[i]},{Radius,.155f,Radius});
 }
 void cast(Vec delta,const Box& obstacle,Hit& hit)const{
  for(int i=0;i<7;i++)sweep(parts[i],delta,obstacle,i,hit,pad);
 }
};
struct Response {
 float speed,impulse,loss;
 Vec propVelocity;
 bool broken;
};
inline Response resolve(float mass,float speed,Vec forward,const Hit& h,Vec prop={}){
 const auto& m=specs[h.kind];
 const Vec velocity=forward*speed,rel=velocity-prop;
 const float approachSpeed=maxr(0,-dot(rel,h.normal));
 const float energy=.5f*mass*approachSpeed*approachSpeed;
 if(m.breakJ>0 && energy>=m.breakJ){
  const float dv=approachSpeed-sqrtr(maxr(0,approachSpeed*approachSpeed-2*m.breakJ/mass));
  return {speed+dot(forward,h.normal)*dv,mass*dv,m.breakJ,{},true};
 }
 const float inverse=1.f/mass+(m.kg>0?1.f/m.kg:0);
 const float j=(1+m.restitution)*approachSpeed/inverse;
 const Vec tangent=rel+h.normal*approachSpeed;
 const Vec impulse=h.normal*j-tangent.normal()*minr(m.friction*j,tangent.length()/inverse);
 const Vec out=velocity+impulse*(1.f/mass);
 const Vec next=m.kg>0?prop-impulse*(1.f/m.kg):Vec{};
 // The drive model has a single longitudinal velocity. Project away lateral work.
 float after=dot(out,forward);
 if(absr(after)<.08f)after=0;
 return {after,j,maxr(0,.5f*mass*(speed*speed-after*after)),next,false};
}
}
