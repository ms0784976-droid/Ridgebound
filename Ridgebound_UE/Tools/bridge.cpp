#include "Drive.h"
#include "Snapshot.h"
#ifndef SIM_ONLY
#include "Geometry.h"
#endif
extern "C" void* memset(void* p,int n,decltype(sizeof(int)) count){
 auto* dst=(volatile unsigned char*)p;
 for(decltype(count) i=0;i<count;i++)dst[i]=(unsigned char)n;
 return p;
}
extern "C" void* memcpy(void* p,const void* src,decltype(sizeof(int)) count){
 auto* dst=(volatile unsigned char*)p;
 for(decltype(count) i=0;i<count;i++)dst[i]=((const unsigned char*)src)[i];
 return p;
}
namespace {
rb::Drive car;
rb::Record snapshot;
float info[98];
#ifndef SIM_ONLY
struct Output {
 float buffer[12*3*48000];int total=0;
 void emit(rb::Vec a,rb::Vec b,rb::Vec c,rb::Vec n,unsigned rgb,int surface,int corner){
  rb::Vec points[3]={a,b,c};
  for(auto p:points){
   if(total<144000){
    auto v=buffer+total*12;v[0]=p.x;v[1]=p.y;v[2]=p.z;v[3]=n.x;v[4]=n.y;v[5]=n.z;
    v[6]=float(rgb>>16&255)/255;v[7]=float(rgb>>8&255)/255;v[8]=float(rgb&255)/255;
    const auto uv=rb::coords(p,n,surface,corner++);v[9]=uv.x;v[10]=uv.y;v[11]=float(surface);
    // A bounded fractional channel preserves the integer material identity.
    if(!rb::tour::grid && (surface==rb::Dirt||surface==rb::Sludge||surface==rb::Moss||surface==rb::Gravel))
     v[11]+=.39f*rb::clampr(rb::mud(p.x,p.y),0.f,1.f);
   }
   total++;
  }
 }
} out;
#endif
}
#define API(name) extern "C" __attribute__((export_name(#name)))
namespace {
 unsigned short terrainGrid[rb::tour::Count];
 unsigned char terrainCover[rb::tour::Count];
 rb::tour::Point terrainRoute[rb::tour::MaxPoints];
}
API(field) void* field(int mode){
 if(mode==0)return terrainGrid;
 if(mode==1)return terrainCover;
 return terrainRoute;
}
API(explore) int explore(int count,float scale){
 if(count<2||count>rb::tour::MaxPoints||!(scale>0&&scale<=400))return 0;
 rb::tour::count=count;rb::tour::unit=scale/12800.f;
 rb::tour::grid=terrainGrid;rb::tour::roadMask=terrainCover;rb::tour::route=terrainRoute;
 return 1;
}
API(selectCar) void selectCar(int i){rb::selectVehicle(i);}
API(region) void region(int i){rb::setRegion(i);}
API(start) void start(){car.begin();}
API(act) void act(int event){car.act(event);}
API(step) void step(float a,float b,float c,float d,int count){
 for(int i=0;i<count;i++)car.step(a,b,c,d);
}
API(road) float roadY(float x,int side){return side?rb::bypass(x):rb::road(x);}
API(ground) float floorZ(float x,float y){return rb::ground(x,y);}
API(record) unsigned char* record(){return (unsigned char*)&snapshot;}
API(bytes) int bytes(){return sizeof(snapshot);}
API(capture) void capture(unsigned serial){snapshot.capture(car,serial);}
API(ack) void ack(){car.saveDue=false;}
API(decode) unsigned decode(unsigned n){return snapshot.decode((unsigned char*)&snapshot,n)?snapshot.serial:0;}
API(check) unsigned check(){return snapshot.ok()?snapshot.serial:0;}
API(restore) int restore(){return snapshot.ok() && car.restore(snapshot.data);}
API(status) float* status(){
 auto& s=car.s;
 float v[]={s.x,s.y,s.z,s.yaw,s.pitch,s.roll,s.speed,s.rpm,s.sink,s.soft,s.slip,s.ford,
 float(s.stage),float(s.credits),float(s.gear),float(s.hand),float(s.low),float(s.neutral),float(s.anchor),
 s.tension,s.heat,s.winchLength,float(s.passed),float(s.branch),s.elapsed,float(s.rutCount),car.mass(),
 float(car.noticeTime>0?car.notice:0),float(car.saveDue),float(s.hot),s.checkpoint,s.spin};
 for(int i=0;i<32;i++)info[i]=v[i];
#ifndef SIM_ONLY
 if(rb::articulated()){
  const auto rig=rb::semitrailer(s);
  info[74]=rig.point.x;info[75]=rig.point.y;info[76]=rig.point.z;
  info[77]=rig.yaw;info[78]=rig.pitch;info[79]=rig.roll;
  for(int i=0;i<6;++i){const auto p=rb::trailerHub(rig,i);info[80+3*i]=p.x;info[81+3*i]=p.y;info[82+3*i]=p.z;}
 }
 info[62]=s.dust;info[63]=s.grime;info[64]=s.wetness;info[65]=s.stopLight;
 for(int j=0;j<4;++j){info[66+j]=rb::wheelSteer(s,j);info[70+j]=s.rotation[j];}
 for(int i=0;i<5;i++){
  auto p=rb::partPose(s,i-1);float* m=info+32+i*6;
  m[0]=p.point.x;m[1]=p.point.y;m[2]=p.point.z;m[3]=p.yaw;m[4]=p.pitch;m[5]=p.roll;
 }
#endif
 return info;
}
#ifndef SIM_ONLY
API(verts) float* verts(){return out.buffer;}
API(mesh) int mesh(int which){
 out.total=0;rb::Builder<Output> builder{out};
 if(which==102){
  for(int i=-1;i<=1;i++){
   float y=i*.43f;
   builder.box(-1.65f,y,1.31f,.62f,.405f,.23f,0x575840);
   builder.box(-1.65f,y,1.428f,.64f,.414f,.025f,0x858779);
   builder.box(-1.65f,y,1.321f,.65f,.044f,.252f,0xce7120);
  }
 }
 else if(which>=100 && which<=101)rb::MakeK4(builder,which-100);
 else if(which==103)builder.dynamic(car);
 else if(which>=1000&&rb::tour::grid)builder.sector(which-1000);
 else builder.landscape(which);
 return out.total;
}
#endif
