#pragma once
#include <vector>
namespace stitch {
using rb::Vec;
// The two surfaces share a lattice. Integer samples are always the unmodified
// R16 vertices. Only sub-metre samples use the delivery contact function.
template<class Mesh>
void build(Mesh& mesh,const unsigned short* data,int stride,float scale,int x0,int y0,int width,int height){
 auto at=[&](float x,float y){
  int i=int(x),j=int(y);
  float z=(x==i && y==j)?(int(data[(j-y0)*stride+i-x0])-32768)*scale/12800.f:rb::ground(x,y);
  return Vec{x,y,z};
 };
 std::vector<int> cells(width*height,1);
 auto level=[&](int x,int y){
  return x<0 || y<0 || x>=width || y>=height?16:cells[y*width+x];
 };
 for(int y=0;y<height;++y)for(int x=0;x<width;++x){
  float u=float(x+x0),v=float(y+y0);
  float d=rb::minr(rb::absr(v+.5f-rb::road(u+.5f)),rb::absr(v+.5f-rb::bypass(u+.5f)));
  // Two independent edges can have a low midpoint error but a large
  // diagonal error. Sample all four sides, the diagonal and both interiors.
  int n=d<2?4:d<4?2:1;
  for(;n<16;n*=2){
   float h=1.f/n;
   bool split=false;
   for(int j=0;j<n && !split;j++)for(int i=0;i<n && !split;i++){
    float a=u+i*h,b=v+j*h;
    float A=at(a,b).z,B=at(a+h,b).z,C=at(a+h,b+h).z,D=at(a,b+h).z;
    auto bad=[&](float p,float q,float z){return rb::absr(rb::ground(a+h*p,b+h*q)-z)>.016f;};
    split=bad(.5f,0,(A+B)*.5f)||bad(1,.5f,(B+C)*.5f)||bad(.5f,1,(C+D)*.5f)||
          bad(0,.5f,(D+A)*.5f)||bad(.5f,.5f,(A+C)*.5f)||bad(.75f,.25f,(A+2*B+C)*.25f)||bad(.25f,.75f,(A+2*D+C)*.25f);
   }
   if(!split)break;
  }
  cells[y*width+x]=n;
 }
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  int n=level(x,y);
  float h=1.f/n;
  for(int j=0;j<n;j++)for(int i=0;i<n;i++){
   float a=x0+x+i*h,b=y0+y+j*h;
   Vec p[]={at(a,b),at(a+h,b),at(a+h,b+h),at(a,b+h)};
   int steps[]={j==0?level(x,y-1)/n:1,i==n-1?level(x+1,y)/n:1,
                j==n-1?level(x,y+1)/n:1,i==0?level(x-1,y)/n:1};
   if(steps[0]<=1 && steps[1]<=1 && steps[2]<=1 && steps[3]<=1){
    mesh.face(p[0],p[1],p[2],0);mesh.face(p[0],p[2],p[3],0);continue;
   }
   Vec center=at(a+.5f*h,b+.5f*h);
   for(int k=0;k<4;k++){
    Vec start=p[k],end=p[(k+1)%4],last=start;
    int segments=steps[k]>1?steps[k]:1;
    for(int r=1;r<=segments;r++){
     Vec q=start+(end-start)*(float(r)/segments);
     Vec next=at(q.x,q.y);
     mesh.face(center,last,next,0);
     last=next;
    }
   }
  }
 }
}
}
