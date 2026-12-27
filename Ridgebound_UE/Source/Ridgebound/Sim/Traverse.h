#pragma once
#include "MathRB.h"
// Optional 2 m streaming grid, X forward / Y right, centred at (600,0).
// Host supplies buffers only for free exploration. No change to delivery saves.
namespace rb { namespace tour {
constexpr int Dim=2017,Count=Dim*Dim,MaxPoints=4096;
struct Point {float x,y,yaw;};
inline const unsigned short* grid=nullptr;
inline const unsigned char* roadMask=nullptr;
inline const Point* route=nullptr;
inline int count=0;
inline float unit=1.f;
inline bool inside(float x,float y){return x>=-1405&&x<=2605&&absr(y)<=2005;}
inline float sample(float x,float y,bool track=false){
 float u=clampr((x+1416)*.5f,0,2015.999f),v=clampr((y+2016)*.5f,0,2015.999f);
 int k=int(u)+Dim*int(v);u-=int(u);v-=int(v);
 auto at=[track](int t){return track?roadMask[t]/255.f:(float(grid[t])-32768)*unit;};
 // Match the two mesh triangles, including the diagonal.
 return (u+v<=1.f)?(at(k)*(1-u-v)+at(k+1)*u+at(k+Dim)*v):
 (at(k+Dim+1)*(u+v-1)+at(k+1)*(1-v)+at(k+Dim)*(1-u));
}
inline int nearest(float x,float y){
 int best=0;float score=1.e10f;
 for(int j=0;j<count;++j){
  float dx=x-route[j].x,dy=y-route[j].y,d=dx*dx+dy*dy;
  if(d<score){best=j;score=d;}
 }
 return best;
}
inline unsigned hash(int x,int y){
 unsigned a=unsigned(x)*73856093u+unsigned(y)*19349663u;
 a^=a>>16;a*=0x7feb352du;return a^(a>>15);
}
inline bool stand(int x,int y,int region,float& a,float& b){
 unsigned n=hash(x,y);
 if(n%100u>(region==0?70u:region==1?39u:region==2?13u:9u))return false;
 a=x*8.f+1.f+float((n>>8)%601u)*.01f;
 b=y*8.f+1.f+float((n>>20)%601u)*.01f;
 if(sample(a,b)<4.1f)return false;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
  if(sample(a+4*i,b+4*j,true)>.02f)return false;
 return true;
}
inline bool blockedAt(float x,float y,int region){
 if(!inside(x,y))return true;
 int u=int((x+2048)/8)-256,v=int((y+2048)/8)-256;
 float a=0,b=0;
 for(int i=u-1;i<=u+1;++i)for(int j=v-1;j<=v+1;++j)
  if(stand(i,j,region,a,b)&&(x-a)*(x-a)+(y-b)*(y-b)<(region==2?6.f:2.6f))return true;
 return false;
}
}}
