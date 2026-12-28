#pragma once
#include "MathRB.h"
#include "Fleet.h"
namespace rb {
// SI except bearing strength (kPa). Index matches the G1 surface map.
enum class Bed : int { Dry=1,Gravel,Clay,Ford,Snow };
struct Soil {
 float peak,slide,rolling,kPa,settle,wetLoss;
};
inline constexpr Soil Soils[]={
 {.86f,.70f,.021f,500,.01f,.18f},
 {.78f,.59f,.030f,380,.02f,.15f},
 {.57f,.22f,.074f,132,.08f,.32f},
 {.65f,.47f,.031f,350,.02f,.23f},
 {.51f,.32f,.046f,220,.03f,.16f}
};
struct Tire {
 Bed bed=Bed::Dry;
 float slip=0,normal=0,limit=0,longN=0,lateralN=0,depth=0,waterM=0,rollingN=0;
};
struct Instruments {
 Tire tire[4]={};
 float drift=0; // tyre slip angle in radians, relative to body heading
 float torque=0,drag=0,belly=0,rollRisk=0,waterDrag=0,bodyWater=0,braking=0,steering=1;
 bool limited=false;
};
inline bool calibrated(){return Selected==0 || Selected==8 || Selected==10;}
inline float underbody(){return Selected==8?.310f:Selected==10?.226f:.26f;}
inline float centerHeight(){return Selected==10?.81f:Selected==8?.78f:.76f;}
inline float patchArea(){return Selected==10?.051f:Selected==8?.054f:.049f;}
// Contact compliance at the nominal inflation pressure, limited before rim contact.
inline float tireFlex(float load){
 return clampr(load/310000.f,0,.032f);
}
inline float floodLimit(){return underbody()>=.28f?.8f:.4f;}
inline float fluidDrag(float v,float depth){return 115.f*depth*v*v;}
inline float axleLimit(float cap,float lateral){
 return sqrtr(maxr(0,cap*cap-lateral*lateral));
}
}
