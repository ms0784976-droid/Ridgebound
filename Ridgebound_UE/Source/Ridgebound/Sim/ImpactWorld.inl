// Members of Drive. Fixed objects are re-created from the rendering seeds.
 impact::Hit contact{};
 float shock=0,blockedTime=0,recoveryWait=0;
 int impactSerial=0;
 impact::Kind lastMaterial=impact::Steel;
 Vec strike{};
 bool solids()const{return wheelModel();}
 impact::Box yardProp(int i)const{
  using namespace impact;
  const Kind kinds[]={Steel,Concrete,Fence,Crate};
  const float x[]={21,21,9,s.boxX},y[]={4.4f,-4.4f,5,s.boxY};
  const Vec sizes[]={{.16f,1.25f,.53f},{.27f,1.25f,.46f},{.08f,1.15f,.55f},{.46f,.46f,.46f}};
  return box(kinds[i],{x[i],y[i],ground(x[i],y[i])+sizes[i].z},sizes[i]);
 }
 impact::Hit query(Vec travel,float oldYaw,const impact::Box* fixture=nullptr)const{
  using namespace impact;
  Hit hit;
  Hull hull(s,oldYaw);
  if(fixture){hull.cast(travel,*fixture,hit);return hit;}
  auto test=[&](Kind k,float x,float y,float z,Vec half,float yaw=0.f){
   hull.cast(travel,box(k,{x,y,z},half,yaw),hit);
  };
  if(!tour::grid){
   if(s.x<31 || s.x>1175){
    const float x=s.x<31?16.f:1185.f,z=ground(x,0);
    for(int j=-1;j<=1;j+=2)test(Gate,x,j*6.6f,z+2.7f,{.38f,.38f,3.2f});
    test(Gate,x,0,z+5.56f,{.35f,7.4f,.78f});
    if(s.x<31){
     test(Concrete,1,-12,ground(1,-12)+2,{8.7f,4.4f,3});
     test(Tree,6,10.3f,ground(6,10.3f)+1,{6.2f,2.5f,2});
     for(int i=0;i<3;i++)if(i!=2 || !s.fenceDown)hull.cast(travel,yardProp(i),hit);
    }else{
     test(Concrete,1209,-12,ground(1209,-12)+5,{4.3f,4.3f,6});
     test(Concrete,1201,12,ground(1201,12)+2,{7,4,3});
    }
   }
   if(absr(s.x-s.boxX)<5 && absr(s.y-s.boxY)<5)hull.cast(travel,yardProp(3),hit);
   if(absr(s.x-477)<26)test(Concrete,477,8,ground(477,8)+1,{19,2.5f,3});
  }
  const float span=tour::grid?8.f:10.f;
  const int a=pine::cell(s.x/span),b=pine::cell(s.y/span);
  for(int i=a-1;i<=a+1;i++)for(int j=b-1;j<=b+1;j++){
   pine::Stand p{};
   if(tour::grid){
    if(!tour::stand(i,j,Region,p.x,p.y))continue;
    p.seed=tour::hash(i,j);p.rock=p.seed%11==0;p.h=.62f+.55f*pine::unit(p.seed);
   }else if(!pine::stand(i,j,p))continue;
   if(absr(p.x-s.x)>7.5f || absr(p.y-s.y)>7.5f)continue;
   float z=ground(p.x,p.y),angle=pine::unit(p.seed)*6.28f;
   if(p.rock)test(Rock,p.x,p.y,z+.23f*p.h,{2.45f*p.h,1.94f*p.h,2.12f*p.h},angle);
   else if(pine::windthrow(p))test(Tree,p.x,p.y,z+.16f,{1.5f,.205f,.205f},angle);
   else test(Tree,p.x,p.y,z+5*p.h,{.225f*p.h,.225f*p.h,5*p.h+1});
  }
  return hit;
 }
 void advanceCrate(){
  if(tour::grid || (!s.boxVX && !s.boxVY))return;
  const float v=hypot2(s.boxVX,s.boxVY);
  const float scale=maxr(0,1-impact::specs[impact::Crate].friction*9.81f*dt/maxr(.0001f,v));
  s.boxX+=s.boxVX*dt;s.boxY+=s.boxVY*dt;
  s.boxVX*=scale;s.boxVY*=scale;
  // Keep the movable load inside the sawmill loading bay.
  if(s.boxX< -10 || s.boxX>14){s.boxX=clampr(s.boxX,-10,14);s.boxVX=0;}
  if(absr(s.boxY)>6){s.boxY=clampr(s.boxY,-6,6);s.boxVY=0;}
 }
 void solidMove(float nx,float ny,float oldYaw,const impact::Box* fixture=nullptr){
  using namespace impact;
  shock=maxr(0,shock-dt*3.6f);
  advanceCrate();
  const Vec fwd{cosr(s.yaw),sinr(s.yaw),0},move{nx-s.x,ny-s.y,0};
  contact=query(move,oldYaw,fixture);
  if(!fixture && (tour::grid?!tour::inside(nx,ny):(nx< -12 || nx>1214 || absr(ny)>90))){
   s.speed=0;s.yaw=oldYaw;tell(AtLimit);return;
  }
  if(contact.part<0){
   s.x=nx;s.y=ny;blockedTime=0;return;
  }
  const float u=maxr(0,contact.fraction-.001f/maxr(.001f,move.length()));
  s.x+=move.x*u;s.y+=move.y*u;
  const Vec prop=contact.kind==Crate?Vec{s.boxVX,s.boxVY,0}:Vec{};
  const auto r=resolve(mass(),s.speed,fwd,contact,prop);
  s.yaw=oldYaw;
  if(r.broken)s.fenceDown=1;
  if(contact.kind==Crate){s.boxVX=r.propVelocity.x;s.boxVY=r.propVelocity.y;}
  if(r.broken || r.impulse>mass()*(contact.kind==Crate?.1f:.4f)){
   lastMaterial=contact.kind;impactSerial++;
   shock=minr(1,r.impulse/(mass()*9.f));
   strike=Vec{s.x,s.y,s.z+.78f}+fwd*((s.speed<0?-1.f:1.f)*FleetSpecs[Selected].nose);
   const float damage=maxr(0,r.loss/mass()-1.f);
   s.frameLoss=minr(1,s.frameLoss+damage*.009f);
   s.axleLoss=minr(1,s.axleLoss+damage*(contact.part>=2 && contact.part<6?.015f:.004f));
   if(s.speed>0)s.engineLoss=minr(1,s.engineLoss+damage*.005f);
   saveDue=true;
  }
  s.speed=r.speed;
  if(!r.broken && contact.kind!=Crate){
   if(noticeTime<.2f)tell(AtLimit);
   blockedTime+=dt;
   if(!fixture && (contact.overlap>.02f || blockedTime>4)){
    // Search outward from the pre-impact pose. Never move to another occupied spot.
    const float x=s.x,y=s.y;
    for(int ring=1;ring<=8;ring++)for(int j=0;j<12;j++){
     const float angle=s.yaw+pi+j*pi/6;
     s.x=x+.55f*ring*cosr(angle);s.y=y+.55f*ring*sinr(angle);
     if(contact.overlap<=.02f && dot(Vec{s.x-x,s.y-y,0},contact.normal)<.1f)continue;
     if(clearance(s.x,s.y,s.yaw)<0 || (!tour::grid && (s.x< -12 || s.x>1214)))continue;
     contacts(true);
     if(query({},s.yaw).part>=0)continue;
     // Charge time rather than touching the fixed trial wallet.
     recoveryWait=2.f;
     s.speed=0;s.hand=1;letGo();blockedTime=0;saveDue=true;tell(Repositioned);return;
    }
    s.x=x;s.y=y;contacts(true);s.speed=0;
   }
  }
 }
