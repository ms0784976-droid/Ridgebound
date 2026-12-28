#pragma once
#include "MathRB.h"
#include "Catalog.h"
#include "Forest.h"
#include "Fleet.h"
#include "Tire.h"
#include "Impact.h"

namespace rb {
// Units: metres, newtons, kilograms and seconds. One authoritative 120 Hz simulation.
// UI actions use rising edges. Continuous axes are sampled by the owning client.
enum Action {Interact=1,Hook,LowGear,Recover,Drill,Handbrake,NextAnchor,Neutral,CycleDrive,Repair};
enum Notice {Quiet,Loaded,StopFirst,AtMill,AtCamp,Paid,Attached,Released,OutOfReach,
 Repositioned,WinchHint,TooHot,Cleared,NoShortcut,AtLimit,Serviced};
constexpr float dt=1.f/120.f;
// One vehicle per simulation instance. Configure before beginning the trial.
inline float axisX(int i){return i<2?HalfBase:-HalfBase;}
inline float axisY(int i){return (i%2)?HalfTrack:-HalfTrack;}
// Rounded vehicle footprint against scaled stand obstacles. The same seeded
// stand owns the render instance and the proxy in both driving modes.
inline float obstacleMargin(float x,float y,float yaw,const pine::Stand& item){
 const float c=cosr(yaw),s=sinr(yaw),dx=item.x-x,dy=item.y-y;
 const float a=dx*c+dy*s,b=dy*c-dx*s;
 const float corner=.24f;
 const float u=a-clampr(a,-FleetSpecs[Selected].nose+corner,FleetSpecs[Selected].nose-corner);
 const float v=b-clampr(b,-HalfTrack-.15f+corner,HalfTrack+.15f-corner);
 if(pine::windthrow(item)){
  const float angle=pine::unit(item.seed)*6.28f-yaw;
  float closest=10;
  for(int j=-4;j<=4;j++){
   const float du=maxr(0,absr(a+.3225f*j*cosr(angle))-FleetSpecs[Selected].nose+corner);
   const float dv=maxr(0,absr(b+.3225f*j*sinr(angle))-HalfTrack-.15f+corner);
   closest=minr(closest,hypot2(du,dv));
  }
  return closest-corner-.205f;
 }
 if(!item.rock)return hypot2(u,v)-corner-.225f*item.h;
 const float angle=pine::unit(item.seed)*6.28f-yaw;
 const float along=cosr(angle)*u+sinr(angle)*v,across=cosr(angle)*v-sinr(angle)*u;
 return (hypot2(along/(2.45f*item.h+corner),across/(1.94f*item.h+corner))-1.f)*item.h;
}
inline float clearance(float x,float y,float yaw){
 if(Region!=0)return blocked(x,y)?-1.f:1.f;
 if(tour::grid?!tour::inside(x,y):(x< -22 || x>1225 || absr(y)>90 || pine::structure(x,y)))return -10.f;
 float result=10;
 const float span=tour::grid?8.f:10.f;
 const int a=pine::cell(x/span),b=pine::cell(y/span);
 for(int i=a-1;i<=a+1;i++)for(int j=b-1;j<=b+1;j++){
  pine::Stand item{};
  if(tour::grid){
   if(!tour::stand(i,j,Region,item.x,item.y))continue;
   item.seed=tour::hash(i,j);item.rock=item.seed%11==0;
   item.h=.62f+.55f*pine::unit(item.seed);
  }else if(!pine::stand(i,j,item))continue;
  if(absr(x-item.x)<7.5f && absr(y-item.y)<7.5f)
   result=minr(result,obstacleMargin(x,y,yaw,item));
 }
 return result;
}
constexpr int RutCells=768;
struct Track {float x=0,y=0,yaw=0,depth=0;};
struct State {
 float x=0,y=0,yaw=0,speed=0,steer=0,z=0,pitch=0,roll=0,spin=0;
 float slip=0,soft=0,sink=0,ford=0,rpm=800,elapsed=0;
 float checkpoint=0,winchLength=0,heat=0,tension=0,stuck=0;
 float grime=0,wetness=0,dust=0,stopLight=0;
 float heaveRate=0,pitchRate=0,rollRate=0,accel=0,rotation[4]={};
 float wheelZ[4]={},travel[4]={},loads[4]={};
 int stage=0,credits=6000,branch=0,passed=0,low=0,hand=1,anchor=-1,hot=0,hinted=0;
 int gear=1,neutral=0,rutNext=0,rutCount=0,route=0;
 Track ruts[RutCells]={};
 // Append only: the first 12520 bytes match the v2 payload.
 float cut[4]={},spinSlip[4]={};
 int driveMode=0,immersion=0,stalled=0;
 unsigned char groove[RutCells][4]={};
 float frameLoss=0,axleLoss=0,engineLoss=0,coolantHeat=0;
 float boxX=5,boxY=-5,boxVX=0,boxVY=0;
 int fenceDown=0;
};
// Test runs have their own wallet. Completing the sample cannot pay a campaign contract.
constexpr int SlicePay=180;
constexpr int AnchorCount=16;
inline Vec hookPoint(int i){
 const float x=382.f+19.f*float(i);
 const float y=road(x)+((i%2)?4.45f:-4.45f);
 return {x,y,ground(x,y)+.84f};
}
inline float torqueNm(float rpm){
 if(rpm<800)return 0;
 if(rpm<2000)return 390.f+(rpm-800.f)*.20f;
 if(rpm<3600)return 630.f-(rpm-2000.f)*.045f;
 return maxr(0,558.f-(rpm-3600.f)*.93f);
}
inline float nearRoad(float x,float y){
 return minr(absr(y-road(x)),absr(y-bypass(x)));
}
inline bool validState(const State& q){
 if(!(q.frameLoss>=0 && q.frameLoss<=1 && q.axleLoss>=0 && q.axleLoss<=1 &&
      q.engineLoss>=0 && q.engineLoss<=1 && q.coolantHeat>=0 && q.coolantHeat<=1 &&
      q.boxX>=-10 && q.boxX<=14 && absr(q.boxY)<=6 && absr(q.boxVX)<90 && absr(q.boxVY)<90 &&
      (q.fenceDown==0 || q.fenceDown==1)))return false;
 if(q.driveMode<0 || q.driveMode>2 || q.immersion<0 || q.immersion>240 || (q.stalled!=0 && q.stalled!=1))return false;
 for(int i=0;i<4;i++)if(!(q.cut[i]>=0 && q.cut[i]<=.35f && absr(q.spinSlip[i])<=1 &&
   absr(q.loads[i])<1e7f && absr(q.wheelZ[i])<2 && absr(q.travel[i])<2))return false;
 if(!((tour::grid?tour::inside(q.x,q.y):(q.x>=-15 && q.x<=1218 && absr(q.y)<=110)) && absr(q.yaw)<=3.142f && absr(q.speed)<=31 &&
 absr(q.pitch)<2 && absr(q.roll)<2 && q.sink>=0 && q.sink<=.5f && q.elapsed>=0 && q.heat>=0 && q.heat<=1.1f))return false;
 if(!(q.grime>=0 && q.grime<=1 && q.wetness>=0 && q.wetness<=1 && q.dust>=0 && q.dust<=1))return false;
 if(!(absr(q.heaveRate)<100 && absr(q.pitchRate)<100 && absr(q.rollRate)<100 && absr(q.accel)<100 && q.stopLight>=0 && q.stopLight<=1))return false;
 if(!(absr(q.spin)<3.15f))return false;
 for(float angle:q.rotation)if(!(absr(angle)<=3.142f))return false;
 if(q.stage<0 || q.stage>2 || q.credits!=6000+(q.stage==2?SlicePay:0) || q.anchor< -1 || q.anchor>=AnchorCount ||
 q.rutNext<0 || q.rutNext>=RutCells || q.rutCount<0 || q.rutCount>RutCells || q.gear<1 || q.gear>4 ||
 q.passed<0 || q.passed>4 || q.branch<0 || q.branch>2 || q.route<0 || q.route>2 ||
 !(q.checkpoint>=0 && q.checkpoint<=1200) || !(q.winchLength>=0 && q.winchLength<=35))return false;
 for(int i=0;i<q.rutCount;i++){
  const Track& t=q.ruts[i];
  if(!((tour::grid?(absr(t.x)<2620 && absr(t.y)<2020):(absr(t.x)<1300 && absr(t.y)<120)) && absr(t.yaw)<3.15f && t.depth>=0 && t.depth<.5f))return false;
 }
 return true;
}
inline float wheelSteer(const State& s,int wheel){
 if(wheel>=2)return 0;
 const float k=s.steer*.458f/(1+.012f*s.speed*s.speed);
 const float t=k/(1-axisY(wheel)*k/(2*HalfBase));
 return clampr(t*(1-t*t*(.3333333f-.18f*t*t)),-28*deg,28*deg);
}
struct Drive {
 State s{};
 int notice=Quiet;
 float noticeTime=0;
 bool saveDue=false;
 void tell(int id){notice=id;noticeTime=3.1f;}
 float mass()const{return S5Mass+(s.stage==1?CargoMass:0);}
 Vec nose()const{return Vec{s.x,s.y,s.z}+rotate({FleetSpecs[Selected].nose,0,.572f},s.yaw,s.pitch,s.roll);}
 float anchorRange(int i)const{return (hookPoint(i)-nose()).length();}
 bool usable(int i)const{
  Vec a=nose(),v=hookPoint(i)-a;
  if(v.length()>32 || v.length()<1.7f || v.x*cosr(s.yaw)+v.y*sinr(s.yaw)<1)return false;
  for(int j=1;j<12;++j){
   Vec p=a+v*(float(j)/12);
   if(ground(p.x,p.y)>p.z || blocked(p.x,p.y))return false;
  }
  return true;
 }
 int candidate(int after=-1)const{
  int best=-1;float score=1e6f;
  for(int k=0;k<AnchorCount;++k){
   int i=(k+after+1)%AnchorCount;
   if(!usable(i))continue;
   if(after>=0)return i;
   Vec d=hookPoint(i)-nose();
   float cost=absr(21.f-d.length())+2*absr(d.y*cosr(s.yaw)-d.x*sinr(s.yaw));
   if(cost<score){best=i;score=cost;}
  }
  return best;
 }
 void letGo(){s.anchor=-1;s.tension=0;s.winchLength=0;}
 #include "WheelForces.inl"
 #include "ImpactWorld.inl"
 float wheelSink(int i)const{
  if(wheelModel())return s.cut[i];
  if(Region!=0 || s.sink<=0)return s.sink;
  const Vec v=rotate({axisX(i),axisY(i),0},s.yaw,0,0);
  return minr(.34f*mud(s.x+v.x,s.y+v.y),s.sink);
 }
 void contacts(bool snap){
  float h[4],mean=0;
  for(int i=0;i<4;++i){
   Vec v=rotate({axisX(i),axisY(i),0},s.yaw,0,0);
   h[i]=ground(s.x+v.x,s.y+v.y)-wheelSink(i);mean+=.25f*h[i];
  }
  const float targetPitch=clampr((h[0]+h[1]-h[2]-h[3])/(4*HalfBase),-.53f,.53f);
  const float targetRoll=clampr((h[1]+h[3]-h[0]-h[2])/(4*HalfTrack),-.55f,.55f);
  // Damped body modes, with rear cargo sag and signed acceleration pitch.
  if(snap)s.accel=0;
  auto damp=[snap](float& x,float& rate,float goal,float omega){
   if(snap){x=goal;rate=0;return;}
   rate+=dt*((goal-x)*omega*omega-1.58f*omega*rate);
   x+=dt*rate;
  };
  const float lateral=wheelSteer(s,0)*s.speed*s.speed/(2*HalfBase);
  damp(s.pitch,s.pitchRate,targetPitch+(s.stage==1?.006f:0.f)+.0042f*s.accel,13.5f);
  damp(s.roll,s.rollRate,targetRoll+clampr(lateral*.013f,-.118f,.118f),11.4f);
  damp(s.z,s.heaveRate,mean-(s.stage==1?.018f:0),15.2f);
  for(int i=0;i<4;++i){
   const float plane=s.z+axisX(i)*s.pitch+axisY(i)*s.roll;
   const float travel=h[i]-plane;
   const float compression=clampr(travel,-.105f,.08f);
   const float rate=snap?0.f:(compression-s.travel[i])/dt;
   s.loads[i]=maxr(0,mass()*2.4525f+compression*34200.f+rate*(rate>0?2600.f:1800.f));
   if(wheelModel()){
    const float cg=centerHeight()+(s.stage==1?.07f:0);
    const float fore=(i<2?-1.f:1.f)*mass()*cg*(s.accel+9.81f*sinr(s.pitch))/(4*HalfBase);
    const float side=(i%2?-1.f:1.f)*mass()*cg*(lateral+9.81f*sinr(s.roll))/(4*HalfTrack);
    const float bump=clampr(travel-.055f,0,.09f);
    s.loads[i]=travel<-.105f?0:maxr(0,s.loads[i]+fore+side+bump*bump*720000);
   }
   s.wheelZ[i]=Radius+compression;s.travel[i]=compression;
  }
 }
 void place(float x,int path){
  const int nearest=tour::grid?tour::nearest(s.x,s.y):0;
  s.x=x;s.y=path==2?bypass(x):road(x);
  s.yaw=((path==2?bypass(x+1):road(x+1))-s.y);
  if(tour::grid){
   const auto& p=tour::route[nearest];
   s.x=p.x;s.y=p.y;s.yaw=p.yaw;
  }
  s.spin=0;s.speed=0;s.steer=0;s.sink=0;s.slip=0;s.stuck=0;s.hand=1;s.neutral=0;s.gear=1;
  for(int i=0;i<4;i++)s.cut[i]=s.spinSlip[i]=0;
  recoveryWait=blockedTime=shock=0;s.immersion=s.stalled=0;dash=Instruments{};
  letGo();contacts(true);
 }
 void begin(){s=State{};if(wheelModel() && Selected==10)s.driveMode=2;if(tour::grid){s.x=tour::route[0].x;s.y=tour::route[0].y;}place(0,0);notice=Quiet;noticeTime=0;saveDue=false;}
 bool restore(const State& q){
  if(!validState(q))return false;
  s=q;s.speed=0;s.hand=1;s.steer=0;s.tension=0;
  if(solids()?query({},s.yaw).part>=0:clearance(s.x,s.y,s.yaw)<0){place(s.checkpoint,s.route);tell(Repositioned);}
  if(s.anchor>=0 && (!usable(s.anchor) || anchorRange(s.anchor)>s.winchLength+1.25f))letGo();
  contacts(true);saveDue=false;return true;
 }
 void act(int action){
  if(tour::grid && (action==Hook || action==NextAnchor || action==Interact || action==Drill))return;
  if(action==Interact){
   if(absr(s.speed)>.44f){tell(StopFirst);return;}
   if(s.stage==0){
    if(hypot2(s.x,s.y-road(0))>8){tell(AtMill);return;}
    s.stage=1;s.hand=1;tell(Loaded);saveDue=true;
   }else if(s.stage==1){
    if(hypot2(s.x-1200,s.y-road(1200))>10){tell(AtCamp);return;}
    if(s.passed<4){tell(NoShortcut);return;}
    s.stage=2;s.speed=0;s.hand=1;s.credits+=SlicePay;letGo();tell(Paid);saveDue=true;
   }
  }else if(action==Hook || action==NextAnchor){
   if(action==Hook && s.anchor>=0){letGo();tell(Released);return;}
   int n=candidate(action==NextAnchor?s.anchor:-1);
   if(n<0){tell(OutOfReach);return;}
   s.anchor=n;s.winchLength=anchorRange(n)+.08f;tell(Attached);
  }else if(action==Handbrake)s.hand=!s.hand;
  else if(action==CycleDrive && wheelModel() && absr(s.speed)<.25f){
   s.driveMode=(s.driveMode+1)%3;saveDue=true;
  }
  else if(action==Repair && solids()){
   if(absr(s.speed)>.05f || !s.hand){tell(StopFirst);return;}
   if(s.stalled || s.immersion)return;
   s.frameLoss=s.axleLoss=s.engineLoss=s.coolantHeat=0;saveDue=true;tell(Serviced);
  }
  else if(action==Neutral)s.neutral=!s.neutral;
  else if(action==LowGear){s.low=!s.low;s.gear=1;s.neutral=0;}
  else if(action==Recover){
   place(s.stage==0?0:s.checkpoint,s.route);tell(Repositioned);saveDue=true;
  }else if(action==Drill){
   // Caller owns a separate sandbox. No mission state or autosave is carried over.
   begin();place(495,1);s.sink=.29f;s.grime=.92f;s.wetness=.88f;s.dust=.14f;s.stage=1;s.low=1;s.checkpoint=410;
   for(auto& d:s.cut)d=s.sink;
   s.branch=1;s.route=1;s.passed=2;contacts(true);tell(WinchHint);
  }
 }
 float pull(float reel){
  s.heat=approach(s.heat,0,dt*.027f);
  if(s.hot && s.heat<.45f){s.hot=0;tell(Cleared);}
  s.tension=0;if(s.anchor<0)return 0;
  Vec d=hookPoint(s.anchor)-nose();const float len=d.length();
  if(len>33 || len<1.65f || !usable(s.anchor)){letGo();tell(Released);return 0;}
  if(reel>0&&!s.hot){
   s.winchLength=maxr(1.8f,s.winchLength-dt*1.48f);
   s.heat=minr(1,s.heat+dt*.092f);
   if(s.heat>=1){s.hot=1;tell(TooHot);}
  }else if(reel<0)s.winchLength=minr(32,s.winchLength+dt*1.8f);
  const float ux=d.x/len,uy=d.y/len;
  const float front=ux*cosr(s.yaw)+uy*sinr(s.yaw);
  const float extension=len-s.winchLength;
  if(extension>0)s.tension=clampr(48000*extension-6600*s.speed*front,0,29500)*(articulated()?mass()/2600.f:1.f);
  s.yaw=wrap(s.yaw+dt*(uy*cosr(s.yaw)-ux*sinr(s.yaw))*s.tension/(articulated()?214000.f:42000.f));
  return s.tension*front;
 }
 float rutDepth()const{
  float prev=0;
  for(int j=0;j<s.rutCount;++j){
   const auto& v=s.ruts[j];
   if(absr(v.x-s.x)<.46f && absr(v.y-s.y)<.48f)prev=maxr(prev,v.depth);
  }
  return prev;
 }
 void stamp(){
  if(s.soft<.08f)return;
  int j=(s.rutNext+RutCells-1)%RutCells;
  Track& last=s.ruts[j];
  if(s.rutCount && hypot2(last.x-s.x,last.y-s.y)<.40f)last.depth=maxr(last.depth,s.sink);
  else{
   j=s.rutNext;
   s.ruts[j]={s.x,s.y,s.yaw,s.sink};
   for(auto& b:s.groove[j])b=0;
   s.rutNext=(j+1)%RutCells;
   if(s.rutCount<RutCells)++s.rutCount;
  }
  for(int i=0;i<4;i++){
   auto& b=s.groove[j][i];
   b=static_cast<unsigned char>(maxr(float(b),minr(255.f,wheelSink(i)*750.f+.5f)));
  }
 }
 void progress(){
  if(s.stage!=1)return;
  const float gates[4]={275,442,693,1030};
  if(s.passed<4 && absr(s.x-gates[s.passed])<8 && nearRoad(s.x,s.y)<9){
   if(s.passed==1)s.branch=absr(s.y-road(s.x))<absr(s.y-bypass(s.x))?1:2;
   ++s.passed;saveDue=true;
  }
  // Never record a recovery point beyond a gate the player has missed.
  if((s.passed==4 || s.x<gates[s.passed]) && s.x>s.checkpoint+65 && s.x<1180 && s.soft<.19f && nearRoad(s.x,s.y)<2.7f){
   s.route=absr(s.y-road(s.x))<absr(s.y-bypass(s.x))?1:2;
   s.checkpoint=s.x;
  }
 }
 void step(float pedal,float steer,float brake,float reel){
  noticeTime=maxr(0,noticeTime-dt);s.elapsed+=dt;
  s.steer=approach(s.steer,clampr(steer,-1,1),dt*3.4f);
  s.soft=mud(s.x,s.y);s.ford=water(s.x,s.y);
  if(Region==0 || wheelModel()){
   float soil=0,depth=0;
   for(int i=0;i<4;i++){
    Vec w=rotate({axisX(i),axisY(i),0},s.yaw,0,0);
    soil+=.25f*mud(s.x+w.x,s.y+w.y);
    depth+=.25f*water(s.x+w.x,s.y+w.y);
   }
   s.soft=soil;s.ford=depth;
  }
  if(recoveryWait>0){
   recoveryWait=maxr(0,recoveryWait-dt);pedal=0;brake=1;reel=0;s.hand=1;
  }
  if(absr(pedal)>.08f || reel>0)s.hand=0;
  if(pedal*s.speed<0 && absr(s.speed)>.25f){brake=1;pedal=0;}
  if(s.hand)brake=1;
  if(wheelModel()){
   const int before=s.stalled;
   flood(water(s.x+cosr(s.yaw)*HalfBase,s.y+sinr(s.yaw)*HalfBase));
   if(s.stalled && !before)s.engineLoss=minr(1,s.engineLoss+.20f);
   s.coolantHeat=clampr(s.coolantHeat+dt*(s.engineLoss*absr(pedal)*.18f-.018f),0,1);
  }
  if(s.stalled || s.neutral || brake>.1f)pedal=0;
  const float previousSpeed=s.speed;
  const float v=absr(s.speed),weight=mass()*9.81f;
  const float gears[4]={4.15f,2.49f,1.62f,1.12f};
  if(s.low || pedal<0)s.gear=1;
  else if(s.rpm>3150 && s.gear<4 && v>7)++s.gear;
  else if(s.rpm<1450 && s.gear>1)--s.gear;
  const float ratio=(wheelModel() && pedal<0 && !s.low?3.72f:gears[s.gear-1])*(articulated()?5.21f:4.12f)*(s.low?2.32f:1.f);
  s.rpm=approach(s.rpm,clampr(v*ratio*(9.5492966f/Radius)+absr(pedal)*(450+750*s.slip),800,4200),dt*4800);
  if(s.stalled)s.rpm=0;
  const float force=absr(pedal)*minr(torqueNm(s.rpm)*(FleetSpecs[Selected].peak/630.f),FleetSpecs[Selected].hp*7121.f/maxr(1.f,s.rpm))*ratio*.84f/Radius;
  if(wheelModel()){
   // Progressive launch on firm surfaces, full torque in low range and deep clay.
   const float clutch=s.low?1.f:.70f+.30f*maxr(s.soft,clampr(v/11.f,0,1));
   const float limit=pedal<0?(s.low?4.6f:8.4f):(s.low?4.6f:27.f);
   const float governor=clampr((limit-v)*1.6f,0,1);
   wheelStep(pedal,brake,ratio,force*clutch*governor*(1-.44f*maxr(0,s.coolantHeat-.5f)*2-.15f*s.engineLoss),reel);
  }else{
   float grip=0;
   for(int i=0;i<4;i++)grip+=minr(weight*.25f,s.loads[i]);
   const float wet=s.soft*s.soft;
   grip*=maxr(.08f,.85f-.69f*wet-.5f*s.sink+(s.low?.10f*s.soft:0.f));
   if(Region==3)grip*=.94f;
   if(Region==1)grip*=.84f;
   const float side=clampr(v*v*absr(s.steer)*.0032f,0,.8f);
   grip*=sqrtr(1-side*side);
   s.slip=approach(s.slip,clampr((force-grip)/maxr(1,force),0,1),dt*4);
   const float pullN=pull(reel);
   const float bed=s.soft>.1f?rutDepth():0;
   const float digging=wet*(.023f+s.slip*.27f)*absr(pedal)*(s.low?.4f:1.f);
   const float previousSink=s.sink;
   s.sink=clampr(s.sink+dt*(digging-(v*.055f+.014f+pullN*.000005f)),0,.34f*s.soft);
   s.sink=maxr(s.sink,minr(.34f*s.soft,bed*.87f));
   if(Region==0 && s.soft>.02f){
    // Fresh soil compresses even at rolling speed. A spinning wheel cuts deeper.
    const float pressure=clampr(mass()/2700.f,.72f,1.35f);
    const float support=wet*(.018f+.060f/(1.f+.55f*v))*pressure;
    const float cut=wet*s.slip*absr(pedal)*(s.low?.06f:.145f)/(1.f+.6f*v*v);
    const float limit=minr(.34f*s.soft, support+cut);
    if(pullN<1 && s.sink<limit)s.sink=minr(limit,maxr(s.sink,previousSink+dt*(.26f+.18f*s.slip)));
   }
   stamp();
   const float sinkDrag=Region==0?.87f/(1.f+.35f*v):.87f;
   const float drag=weight*((Region==2?.041f:.021f)+.16f*wet+sinkDrag*s.sink+.095f*s.ford)+v*v*3.7f;
   const float motor=(pedal<0?-1.f:1.f)*minr(force,grip);
   const float applied=motor+pullN-weight*sinr(s.pitch);
   const float resist=drag+brake*weight*(s.hand?1.15f:.68f);
   s.speed=approach(s.speed+dt*applied/mass(),0,dt*resist/mass());
  }
  s.speed=wheelModel()?clampr(s.speed,-8.4f,27.f):clampr(s.speed,-5.4f,articulated()?16.f:22.f);
  const float turn=s.steer*.458f/(1+.012f*v*v)*(wheelModel()?dash.steering*(1-.28f*s.axleLoss):1.f);
  s.stopLight=brake>.1f?1.f:0.f;
  // Film adheres with rotation and slip. Ford water washes it off. Persist in the trial slot.
  const float wash=s.ford*(.08f+.038f*v);
  s.grime=clampr(s.grime+dt*(s.soft*(v+.7f*s.slip)*.016f+(wheelModel()?s.soft*s.slip*(.06f+.43f*s.sink):0.f)-wash),0,1);
  s.dust=clampr(s.dust+dt*(v*.0014f*(1-s.soft)-wash-s.soft*.035f),0,1);
  s.wetness=clampr(s.wetness+dt*(s.ford*1.15f+s.soft*.21f-.015f),0,1);
  const float previousYaw=s.yaw;
  s.yaw=wrap(s.yaw+s.speed*dt*turn/(2*HalfBase)*(1-.4f*s.slip));
  // Rotate the velocity instead of adding lateral velocity (no extra energy).
  const float course=s.yaw-(wheelModel()?(s.speed<0?-dash.drift:dash.drift):0.f);
  float nx=s.x+dt*s.speed*cosr(course),ny=s.y+dt*s.speed*sinr(course);
  if(solids())solidMove(nx,ny,previousYaw);
  else{
  const float gap=clearance(nx,ny,s.yaw);
  const bool collision=gap<0 && (Region!=0 || gap<=clearance(s.x,s.y,previousYaw));
  if((!tour::grid && (nx< -12 || nx>1214 || absr(ny)>90)) || collision){
   if(Region==0){
    s.yaw=previousYaw;
    if(collision && gap> -1.f && v>.18f){
     // Resolve glancing contact along the obstacle tangent. Never accept
     // a slide that penetrates a second stand or leaves the play area.
     const float gx=clearance(nx+.03f,ny,s.yaw)-clearance(nx-.03f,ny,s.yaw);
     const float gy=clearance(nx,ny+.03f,s.yaw)-clearance(nx,ny-.03f,s.yaw);
     const float len=hypot2(gx,gy);
     if(len>.0001f){
      const float tx=-gy/len,ty=gx/len;
      const float travel=(nx-s.x)*tx+(ny-s.y)*ty;
      const float px=s.x+travel*tx,py=s.y+travel*ty;
      if((tour::grid || (px>=-12 && px<=1214 && absr(py)<=90)) && clearance(px,py,s.yaw)>=0){
       s.x=px;s.y=py;
       s.speed*=absr(tx*cosr(s.yaw)+ty*sinr(s.yaw))*.985f;
       if(absr(s.speed)<.18f)s.speed=0;
      }else s.speed=0;
     }else s.speed=0;
    }else s.speed=0;
   }else s.speed=0;
   if(noticeTime<.2f)tell(AtLimit);
  }else{s.x=nx;s.y=ny;}
  }
  s.accel+=dt*12.f*(clampr((s.speed-previousSpeed)/dt,-9,6)-s.accel);
  for(int i=0;i<4;i++){
   float vLocal=s.speed*(1-axisY(i)*turn/(2*HalfBase))/cosr(wheelSteer(s,i));
   s.rotation[i]=wrap(s.rotation[i]+dt*(vLocal+(wheelModel()?dash.tire[i].slip:pedal*s.slip*4))/Radius);
  }
  // The legacy spare angle now stores the trailer hinge for tractors. Wheel roll is already per corner.
  if(articulated()){
   const float yawRate=s.speed*turn/(2*HalfBase)*(1-.4f*s.slip);
   const float kingSpeed=(.105f-HalfBase)*yawRate;
   s.spin=clampr(s.spin+dt*((kingSpeed*cosr(s.spin)-s.speed*sinr(s.spin))/5.52f-yawRate),-1.04f,1.04f);
  }else s.spin=s.rotation[0];
  if(s.soft>.45f && v<.45f && absr(pedal)>.4f)s.stuck+=dt;else s.stuck=0;
  if(!tour::grid && s.stuck>1.6f && !s.hinted){tell(WinchHint);s.hinted=1;}
  contacts(false);if(!tour::grid)progress();
 }
};
}
