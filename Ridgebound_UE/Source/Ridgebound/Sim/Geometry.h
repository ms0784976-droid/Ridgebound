#pragma once
#include "Drive.h"
#include "Surface.h"
#include "K4.h"
namespace rb {
// A small geometry interface. Colors are 8-bit sRGB. Both renderers consume
// the same triangles, transforms and world-space heights.
template<class Sink> struct Builder {
 Sink& dst;
 int layer=-1;
 // Optional native instance sink. Portable builds keep the original geometry.
 void* instanceContext=nullptr;
 bool (*place)(void*,int,Vec,Vec,float)=nullptr;
 void face(Vec a,Vec b,Vec c,unsigned col) {
  Vec n=(b-a).cross(c-a).normal();
  dst.emit(a,b,c,n,col,finish(col,layer),0);
 }
 void canopy(Vec a,Vec b,Vec c,Vec d,unsigned tint,int cell=0){
  dst.emit(a,b,c,(b-a).cross(c-a).normal(),tint,Needles,6*cell);
  dst.emit(a,c,d,(c-a).cross(d-a).normal(),tint,Needles,6*cell+3);
 }
 void tri(float x,float y,float z,float u,float v,float w,float f,float g,float h,unsigned col){
  face({x,y,z},{u,v,w},{f,g,h},col);
 }
 void quad(Vec a,Vec b,Vec c,Vec d,unsigned col){face(a,b,c,col);face(a,c,d,col);}
 void box(float x,float y,float z,float dx,float dy,float dz,unsigned col,float yaw=0,float pitch=0,float roll=0){
  const Vec p{x,y,z};
  const Vec a=rotate({dx*.5f,0,0},yaw*deg,pitch*deg,roll*deg);
  const Vec b=rotate({0,dy*.5f,0},yaw*deg,pitch*deg,roll*deg);
  const Vec c=rotate({0,0,dz*.5f},yaw*deg,pitch*deg,roll*deg);
  quad(p-a-b-c,p-a+b-c,p+a+b-c,p+a-b-c,col);
  quad(p-a-b+c,p+a-b+c,p+a+b+c,p-a+b+c,col);
  quad(p-a-b-c,p+a-b-c,p+a-b+c,p-a-b+c,col);
  quad(p+a+b-c,p-a+b-c,p-a+b+c,p+a+b+c,col);
  quad(p-a+b-c,p-a-b-c,p-a-b+c,p-a+b+c,col);
  quad(p+a-b-c,p+a+b-c,p+a+b+c,p+a-b+c,col);
 }
 // Clipped footprint and rolled upper/lower edges on formed body panels.
 void panel(float x,float y,float z,float dx,float dy,float dz,unsigned col,float radius=.046f){
  const float r=minr(radius,minr(dx,dy)*.19f);
  const float lip=minr(.48f*r,dz*.28f);
  const float u=dx*.5f,w=dy*.5f;
  Vec rings[4][8];
  for(int k=0;k<4;k++){
   const float inset=(k==0||k==3)?lip:0;
   const float h=z+(k>1?1.f:-1.f)*(dz*.5f-(inset>0?0:lip));
   const float a=u-inset,b=w-inset,d=r-inset*.55f;
   const Vec outline[]={{a-d,-b,h},{a,-b+d,h},{a,b-d,h},{a-d,b,h},{-a+d,b,h},{-a,b-d,h},{-a,-b+d,h},{-a+d,-b,h}};
   for(int i=0;i<8;i++)rings[k][i]=outline[i]+Vec{x,y,0};
  }
  for(int i=0;i<8;i++){
   int j=(i+1)%8;
   for(int k=0;k<3;k++)quad(rings[k][i],rings[k][j],rings[k+1][j],rings[k+1][i],col);
   face({x,y,z-dz*.5f},rings[0][j],rings[0][i],col);
   face({x,y,z+dz*.5f},rings[3][i],rings[3][j],col);
  }
 }
 void tube(Vec a,Vec b,float r,float end,unsigned c,int count){
  const Vec d=(b-a).normal(),u=d.cross(absr(d.z)>.8f?Vec{0,1,0}:Vec{0,0,1}).normal(),v=d.cross(u);
  Vec last=u;
  for(int i=1;i<=count;i++){
   const float t=2*pi*float(i)/float(count);
   Vec next=u*cosr(t)+v*sinr(t);
   face(a+last*r,a+next*r,b+next*end,c);
   if(end>0){
    face(a+last*r,b+next*end,b+last*end,c);
    face(b,b+last*end,b+next*end,c);
   }
   face(a,a+next*r,a+last*r,c);
   last=next;
  }
 }
 void rod(float x,float y,float z,float a,float b,float c,float r,unsigned col,int n=10){
  tube({x,y,z},{a,b,c},r,r,col,n);
 }
 void cone(float x,float y,float z,float r,float end,float height,unsigned col,int n=10){
  tube({x,y,z},{x,y,z+height},r,end,col,n);
 }
 // A 128 m streamed tile uses the same diagonal and 2 m vertices as wheel contacts.
 void sector(int code){
  int a=(code%40)*128-1536,b=(code/40)*128-2048;
  for(int j=b;j<b+128;j+=2)for(int i=a;i<a+128;i+=2){
   float x=float(i),y=float(j);
   float p=ground(x,y),q=ground(x+2,y),r=ground(x,y+2),s=ground(x+2,y+2);
   float grade=maxr(absr(q-r),absr(p-s));
   // Split crossing triangles along the track isocontour. Interpolate all
   // three axes to preserve the contact plane and avoid stair-step edges.
   auto face=[&](Vec A,Vec B,Vec C,bool lane){
    layer=lane?Dirt:(grade>1.7f?Granite:Region==3?Sludge:Moss);
    unsigned color=Region==0?(lane?0xae946b:0x566543):Region==1?(lane?0xafbcc6:0xdee5e9):
     Region==2?(lane?0xdeb578:0xb46c46):(lane?0xa88c61:0x6c713e);
    tri(A.x,A.y,A.z,B.x,B.y,B.z,C.x,C.y,C.z,color);
   };
   auto splitFace=[&](Vec A,Vec B,Vec C){
    Vec pts[3]={A,B,C};
    float amount[3];
    for(int t=0;t<3;t++)amount[t]=tour::sample(pts[t].x,pts[t].y,true)-.416f;
    for(int t=0;t<3;t++){
     int j1=(t+1)%3,j2=(t+2)%3;
     bool lane=amount[t]>0;
     if((amount[j1]>0)==lane||(amount[j2]>0)==lane)continue;
     Vec start=pts[t],end1=pts[j1],end2=pts[j2];
     Vec E=start+(end1-start)*(amount[t]/(amount[t]-amount[j1]));
     Vec F=start+(end2-start)*(amount[t]/(amount[t]-amount[j2]));
     face(start,E,F,lane);face(E,end1,end2,!lane);face(E,end2,F,!lane);
     return;
    }
    face(A,B,C,amount[0]>0);
   };
   splitFace({x,y,p},{x+2,y,q},{x,y+2,r});
   splitFace({x+2,y,q},{x+2,y+2,s},{x,y+2,r});
   if(minr(minr(p,q),minr(r,s))<4.f){
    layer=Stream;
    tri(x,y,4,x+2,y,4,x,y+2,4,0x456f72);
    tri(x+2,y,4,x+2,y+2,4,x,y+2,4,0x477475);
   }
  }
  layer=-1;
  for(int j=b/8;j<b/8+16;++j)for(int i=a/8;i<a/8+16;++i){
   float x=0,y=0;
   unsigned seed=tour::hash(i,j);
   if(tour::stand(i,j,Region,x,y)){
    pine::Stand item;item.x=x;item.y=y;item.seed=seed;
    item.h=.62f+.55f*pine::unit(seed);item.rock=Region==2 || seed%11==0;
    pine::timber(*this,item);
   }
   for(int q=0;q<8;q++){
    unsigned r=pine::hash(seed+615u*q);
    if(Region==1&&r%6u)continue;
    if(Region==2&&r%2u)continue;
    x=8*i+8*pine::unit(r);y=8*j+8*pine::unit(pine::hash(r+2));
    if(tour::sample(x,y,true)>.18f)continue;
    float z=ground(x,y);
    if(z<3.58f)continue;
    bool closeToLane=false;
    for(int t=-1;t<=1;t+=2)if(tour::sample(x+4*t,y,true)>.1f||tour::sample(x,y+4*t,true)>.1f)closeToLane=true;
    if(!closeToLane&&q>2)continue;
    if((closeToLane&&q%2==0)||(q==0&&r%3==0)){
        pine::community(*this,x,y,r,closeToLane);
    }
    if(r%27==1){
     float size=.13f+.43f*pine::unit(pine::hash(r+42u));
     pine::boulder(*this,{x,y,z},{size,size*.63f,size*.71f},r,r%4,0xb1a08b);
    }else pine::herb(*this,x,y,z,r,closeToLane);
   }
  }
 }
 void landscape(int chunk,bool includeLand=true){
  MakeForest(*this,chunk,includeLand);
  for(int i=0;i<AnchorCount;++i){
   const Vec p=hookPoint(i);
   if(int(p.x/100)!=chunk)continue;
   cone(p.x,p.y,p.z-1.2f,.23f,.19f,1.8f,0x37352e);
   cone(p.x,p.y,p.z-.2f,.245f,.245f,.33f,0xfaa93a);
   cone(p.x,p.y,p.z+.3f,.222f,.222f,.12f,0xeeeedb);
   rod(p.x,p.y-.32f,p.z+.51f,p.x,p.y+.32f,p.z+.51f,.09f,0x2b3331);
  }
 }
 void dynamic(const Drive& sim,bool fineSpray=false,bool fieldRuts=false,bool localMud=false){
  const auto& s=sim.s;
  if(sim.solids() && !tour::grid && s.x<100){
   for(int j=0;j<4;j++){
    const auto p=sim.yardProp(j);
    const float x=p.center.x,y=p.center.y,z=p.center.z;
    const Vec h=p.half;
    if(j==0){
     box(x,y,z,.30f,2*h.y,.48f,0x59656a);
     for(int t=-1;t<=1;t+=2){
      box(x,y+t*.93f,z-.12f,.26f,.25f,.86f,0x45494b);
      box(x,y+t*.78f,z+.03f,.33f,.36f,.35f,0xe19a31);
     }
    }else if(j==1){
     box(x,y,z,2*h.x,2*h.y,2*h.z,0x918e84);
     box(x,y,z+.18f,2*h.x+.02f,2*h.y,.14f,0xf3bb42);
    }else if(j==2){
     for(int t=-1;t<=1;t+=2){
      if(s.fenceDown)box(x+.48f*t,y,z-h.z+.06f,.14f,2*h.y,.1f,0x906134);
      else{
       box(x,y+t,z,.15f,.16f,1.1f,0x654327);
       box(x,y,z+t*.23f,.16f,2*h.y,.16f,0xa37445);
      }
     }
    }else{
     box(x,y,z,2*h.x,2*h.y,2*h.z,0x916643);
     for(int t=-1;t<=1;t+=2)box(x,y+.28f*t,z,.94f,.06f,.94f,0x413d35);
    }
   }
  }
  if(sim.shock>.01f){
   const auto& material=impact::specs[sim.lastMaterial];
   const float age=(1-sim.shock)*.24f;
   for(int i=0;i<14;i++){
    const unsigned h=pine::hash(i+311u);
    const float angle=6.28f*pine::unit(h);
    const Vec velocity{2*cosr(angle),2*sinr(angle),1+3*pine::unit(pine::hash(h))};
    Vec p=sim.strike+velocity*age;p.z-=4.905f*age*age;
    const float size=.009f+.02f*sim.shock;
    tube(p,p+velocity*(sim.lastMaterial==impact::Steel?.036f:.013f),size,0.002f,material.tint,4);
   }
  }
  // The saved delivery receipt is also the source of truth for camp stock.
  if(s.stage==2){
   for(int k=0;k<3;k++){
    float x=1202.f+.85f*k,y=-3.7f,z=ground(x,y);
    box(x,y,z+.35f,.78f,1.1f,.70f,0x665e3c);
    box(x,y,z+.72f,.81f,1.13f,.09f,0x9c895e);
    for(int j=-1;j<=1;j+=2)box(x+.23f*j,y,z+.39f,.064f,1.15f,.79f,0xbd661d);
   }
  }
  if(s.anchor>=0){
   const Vec p=sim.nose(),q=hookPoint(s.anchor),v=q-p;
   const float sag=minr(.85f,.04f+.65f*maxr(0,s.winchLength-v.length()));
   Vec last=p;
   for(int i=1;i<=12;i++){
    const float t=float(i)/12;
    Vec point=p+v*t;
    point.z-=4*t*(1-t)*sag;
    rod(last.x,last.y,last.z,point.x,point.y,point.z,.031f,s.tension>20000?0xff6828:0xffc44e,6);
    last=point;
   }
  }
  // Wheel spray. Ballistic trajectories in metres, phased by the simulation clock.
  if((!localMud && s.soft>.12f) || s.ford>.02f){
   float power=minr(1.f,absr(s.speed)*.10f+s.slip*.75f);
   bool river=s.ford>.02f;
   layer=river?Stream:Rut;
   for(int j=0;j<int(126.f*power);++j){
    unsigned seed=pine::hash(j*357u+44u);
    float period=.38f+.22f*pine::unit(seed);
    float age=s.elapsed+pine::unit(pine::hash(seed))*period;
    age-=period*int(age/period);
    float side=j%2?1.f:-1.f;
    float width=.007f+.026f*pine::unit(pine::hash(seed+2u));
    Vec p=Vec{s.x,s.y,s.z}+rotate({(axisX(j%4))-age*(s.speed+1.f),side*(1.f+age*2.f*pine::unit(seed)),.13f+age*(1.1f+power*2.4f*pine::unit(seed))-4.905f*age*age},s.yaw,0,0);
    if(fineSpray){
       const float intensity=river?minr(1.f,s.ford*4.f):minr(1.f,s.sink*6.f);
       const float radius=width*(.18f+.29f*intensity);
       if(river)p.z+=minr(.46f,s.ford)*.85f;
       if(p.z>(river?4.f:ground(p.x,p.y)) && (!river || water(p.x,p.y)>0.f)){
        const Vec streak=rotate({-s.speed*.07f,side*.32f,1.1f+power*1.6f-9.81f*age},s.yaw,0,0).normal()*radius;
        const unsigned shade=river?0x98b7af:(seed%2?0x4b3422:0x342516);
        tube(p-streak,p,radius*.17f,radius,shade,4);
        tube(p,p+streak,radius,radius*.12f,shade,4);
       }
      }else if(p.z>ground(p.x,p.y))cone(p.x,p.y,p.z,width,width*.25f,width*2.4f,river?0xbfcac9:0x4b3422,4);
   }
   layer=-1;
  }
  if(fieldRuts)return;
  for(int i=0;i<s.rutCount;i++){
   const auto& r=s.ruts[i];
   if(absr(r.x-s.x)>60)continue;
   const bool patches=sim.wheelModel();
   for(int tire=0;tire<(patches?4:2);tire++){
    const float cut=patches?sim.grooveDepth(i,tire):r.depth;
    if(patches && cut<=0)continue;
    const float alongAxle=patches?axisX(tire):0;
    const float x=r.x+alongAxle*cosr(r.yaw)-axisY(tire)*sinr(r.yaw);
    const float y=r.y+alongAxle*sinr(r.yaw)+axisY(tire)*cosr(r.yaw);
    auto spot=[&](float along,float across,float lift){
     float xx=x+along*cosr(r.yaw)-across*sinr(r.yaw);
     float yy=y+across*cosr(r.yaw)+along*sinr(r.yaw);
     return Vec{xx,yy,ground(xx,yy)+lift};
    };
    layer=Rut;
    if(patches){
     // No displacement material on this path. Keep the rim within 3 cm.
     const bool snow=Region==1;
     const float lip=minr(.029f,.014f+.18f*cut);
     quad(spot(-.22f,-.13f,.009f),spot(.22f,-.13f,.009f),spot(.22f,.13f,.009f),spot(-.22f,.13f,.009f),snow?0x809bb6:0x3e261a);
     for(int edge=-1;edge<=1;edge+=2){
      const float u=.13f*edge;
      quad(spot(-.22f,u,.009f),spot(.22f,u,.009f),spot(.22f,u*1.4f,lip),spot(-.22f,u*1.4f,lip),snow?0xbfccdb:0x513821);
      for(int j=-1;j<=1;j++){
       const float d=j*.135f;
       quad(spot(d,0,.013f),spot(d+.033f,0,.013f),spot(d-.01f,u,.013f),spot(d-.043f,u,.013f),snow?0x607d98:0x211810);
      }
     }
     layer=-1;continue;
    }
    quad(spot(-.26f,-.16f,.018f),spot(.26f,-.16f,.018f),spot(.26f,.16f,.018f),spot(-.26f,.16f,.018f),0x3e261a);
    for(int edge=-1;edge<=1;edge+=2){
     const float u=.18f*edge;
     Vec a=spot(-.22f,u,.025f), b=spot(.22f,u,.025f), c=spot(.03f,u*1.16f,.05f+r.depth*.38f);
     face(a,b,c,0x4a3120);
     face(c,b,spot(-.19f,u*1.7f,.005f),0x513821);
     for(int j=-1;j<2;++j){
      float d=j*.144f;
      quad(spot(d,0,.025f),spot(d+.038f,0,.026f),spot(d-.013f,u,.033f),spot(d-.051f,u,.033f),0x211810);
     }
    }
    layer=-1;
   }
  }
 }
};
struct Pose { Vec point;float yaw,pitch,roll; };
inline Pose partPose(const State& s,int wheel){
 const Vec base{s.x,s.y,s.z};
 if(wheel<0)return {base,s.yaw,s.pitch,s.roll};
 Vec center={axisX(wheel),axisY(wheel),s.wheelZ[wheel]};
 return {base+rotate(center,s.yaw,s.pitch,s.roll),s.yaw+wheelSteer(s,wheel),s.pitch-s.spin,s.roll};
}
inline Pose semitrailer(const State& s){
 const Vec hitch=Vec{s.x,s.y,s.z}+rotate({-HalfBase+.105f,0,1.238f},s.yaw,s.pitch,s.roll);
 float yaw=s.yaw+s.spin;
 auto floor=[&](float side){
  Vec p=hitch+rotate({-5.52f,side,0},yaw,0,0);
  return ground(p.x,p.y);
 };
 const float a=floor(-.939f),b=floor(.939f);
 return {hitch,yaw,clampr((hitch.z-1.238f-(a+b)*.5f)/5.52f,-.39f,.39f),clampr((b-a)/1.878f,-.26f,.26f)};
}
inline Vec trailerHub(const Pose& t,int i){
 Vec p=t.point+rotate({-4.34f-1.18f*float(i/2),i%2?.939f:-.939f,.483f-1.238f},t.yaw,t.pitch,t.roll);
 p.z+=clampr(ground(p.x,p.y)+.483f-p.z,-.105f,.08f);
 return p;
}
inline Vec eye(const State& s,float orbit,float distance,float elevation){
 float a=s.yaw+orbit;
 Vec p{s.x-distance*cosr(a),s.y-distance*sinr(a),s.z+elevation};
 p.z=maxr(p.z,ground(p.x,p.y)+1.1f);
 return p;
}
}
