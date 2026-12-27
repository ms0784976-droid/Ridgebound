#pragma once
#if defined(_MSC_VER)
#include <cmath>
#endif
// Deterministic math shared by the game module and the standalone test harness.
namespace rb {
constexpr float pi=3.14159265359f;
constexpr float deg=pi/180.f;
inline float minr(float a,float b){return a<b?a:b;}
inline float maxr(float a,float b){return a>b?a:b;}
inline float clampr(float v,float low,float high){return minr(high,maxr(low,v));}
inline float absr(float a){return a<0?-a:a;}
inline float sqrtr(float a){
#if defined(_MSC_VER)
 return std::sqrt(a);
#elif defined(__clang__) || defined(__GNUC__)
 return __builtin_sqrtf(a);
#else
 if(a<=0.f)return 0.f;
 float v=a>1.f?a:1.f;
 for(int i=0;i<16;++i)v=.5f*(v+a/v);
 return v;
#endif
}
inline float wrap(float a){
 a-=float(int(a/(2.f*pi)))*(2.f*pi);
 return a>pi?a-2.f*pi:(a<-pi?a+2.f*pi:a);
}
inline float sinr(float a){
 a=wrap(a);
 if(a>pi*.5f)a=pi-a;
 if(a<-pi*.5f)a=-pi-a;
 const float q=a*a;
 return a*(1.f+q*(-.166666667f+q*(.0083333333f+q*(-.0001984127f+q*(.0000027557f-q*.00000002505f)))));
}
inline float cosr(float a){return sinr(a+pi*.5f);}
inline float hypot2(float a,float b){return sqrtr(a*a+b*b);}
inline float approach(float v,float t,float m){return v+clampr(t-v,-m,m);}
struct Vec {
 float x=0,y=0,z=0;
 Vec operator+(Vec b)const{return {x+b.x,y+b.y,z+b.z};}
 Vec operator-(Vec b)const{return {x-b.x,y-b.y,z-b.z};}
 Vec operator*(float v)const{return {x*v,y*v,z*v};}
 float length()const{return sqrtr(x*x+y*y+z*z);}
 Vec normal()const{return *this*(1.f/maxr(.00001f,length()));}
 Vec cross(Vec b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
inline Vec rotate(Vec v,float h,float p,float r){
 const float a=v.y*cosr(r)-v.z*sinr(r),b=v.y*sinr(r)+v.z*cosr(r);
 const float f=v.x*cosr(p)-b*sinr(p);
 return {f*cosr(h)-a*sinr(h),f*sinr(h)+a*cosr(h),b*cosr(p)+v.x*sinr(p)};
}
}
