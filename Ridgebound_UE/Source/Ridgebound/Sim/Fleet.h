#pragma once
namespace rb {
struct VehicleProfile {float mass,peak,base,track,nose,hp;};
inline constexpr VehicleProfile FleetSpecs[]={
 {2380.00000f, 630.00000f, 1.47500f, 0.84500f, 2.47500f, 282.00000f},
 {2090.00000f, 520.00000f, 1.39500f, 0.82500f, 2.26800f, 218.00000f},
 {2840.00000f, 650.00000f, 1.59000f, 0.86500f, 2.62600f, 261.00000f},
 {2370.00000f, 580.00000f, 1.43000f, 0.85900f, 2.52500f, 276.00000f},
 {2740.00000f, 640.00000f, 1.52000f, 0.87600f, 2.48200f, 252.00000f},
 {3260.00000f, 780.00000f, 1.54500f, 0.89500f, 2.63500f, 346.00000f},
 {2520.00000f, 750.00000f, 1.50600f, 0.85200f, 2.51700f, 530.00000f},
 {2680.00000f, 795.00000f, 1.47600f, 0.86500f, 2.52300f, 468.00000f},
 {2340.00000f, 705.00000f, 1.40500f, 0.88900f, 2.36800f, 395.00000f},
 {2125.00000f, 627.00000f, 1.26000f, 0.88700f, 2.09600f, 355.00000f},
 {2400.00000f, 730.00000f, 1.58750f, 0.84800f, 2.47100f, 344.00000f},
 {11300.00000f, 2630.00000f, 1.84000f, 1.01300f, 3.09100f, 548.00000f},
 {13200.00000f, 3090.00000f, 2.09500f, 1.03800f, 3.34800f, 655.00000f},
 {13560.00000f, 3410.00000f, 1.78550f, 1.02300f, 3.18500f, 735.00000f}
};
inline constexpr int FleetCount=sizeof(FleetSpecs)/sizeof(VehicleProfile);
inline int Selected=0;
inline float S5Mass=FleetSpecs[0].mass, HalfBase=FleetSpecs[0].base, HalfTrack=FleetSpecs[0].track;
inline float Radius=.411f;
inline bool articulated(){return Selected>=11;}
inline void selectVehicle(int i){
 Selected=i>=0&&i<FleetCount?i:0;
 Radius=articulated()?.529f:.411f;
 const auto& f=FleetSpecs[Selected]; S5Mass=f.mass; HalfBase=f.base; HalfTrack=f.track;
}
}
