// Members of Drive. The lab binds ground, mud, surface and water to its R16 lanes.
 Instruments dash{};
 bool wheelModel()const{return Region<2 && calibrated();}
 Bed surface(float x,float y,float softness,float depth)const{
  if(depth>.025f)return Bed::Ford;
  if(softness>.25f && (Region!=1 || softness>.55f))return Bed::Clay;
  if(Region==1)return Bed::Snow;
  return pine::yard(x)>.66f || absr(y-bypass(x))<absr(y-road(x))?Bed::Gravel:Bed::Dry;
 }
 // The saved path is a sparse field of four contact patches per sample.
 // Renderer and solver both consume grooveDepth and the same axle transform.
 float grooveDepth(int j,int i)const{return s.groove[j][i]/750.f;}
 float bedAt(float x,float y)const{
  float deepest=0;
  for(int j=0;j<s.rutCount;j++){
   const auto& r=s.ruts[j];
   float dx=x-r.x,dy=y-r.y;
   if(absr(dx)>2.7f || absr(dy)>2.7f)continue;
   float c=cosr(r.yaw),a=sinr(r.yaw),u=c*dx+a*dy,v=c*dy-a*dx;
   int i=(u>=0?0:2)+(v>=0?1:0);
   float cover=pine::bell(u-axisX(i),.195f,.285f)*pine::bell(v-axisY(i),.105f,.20f);
   deepest=maxr(deepest,cover*grooveDepth(j,i));
  }
  return deepest;
 }
 void flood(float depth){
  if(s.stalled)return;
  s.immersion=depth>floodLimit()?s.immersion+1:0;
  if(s.immersion>=240){s.stalled=1;s.rpm=0;saveDue=true;}
 }
 void wheelStep(float pedal,float brake,float ratio,float force,float reel){
  const float speed=absr(s.speed),weight=mass()*9.81f,nominal=.25f*weight;
  const float direction=pedal<0?-1.f:1.f;
  const float pullN=pull(reel);
  dash=Instruments{};
  // Accumulate delivered shaft torque after the low-range governor.
  dash.bodyWater=water(s.x,s.y);
  const float steer=s.steer*.458f/(1+.012f*speed*speed);
  const float lateral=speed*speed*steer/(2*HalfBase);
  const float cg=centerHeight()+(s.stage==1?.07f:0);
  dash.rollRisk=absr(lateral/9.81f+sinr(s.roll))*cg/HalfTrack;
  float motor=0,rolling=0,axleDepth=0,avgSlip=0,avgCut=0;
  const float bodyGap=underbody()-(s.stage==1?.018f:0);
  dash.belly=clampr((s.sink-.68f*bodyGap)/(.42f*bodyGap),0,1);
  // Soft clay yields under the skid plate. Model its share of the weight
  // separately from friction, so contact never subtracts that load twice.
  const float supported=dash.belly*(.56f-.38f*s.soft);
  const int driven=s.driveMode==0?4:2;
  for(int i=0;i<4;i++){
   auto& t=dash.tire[i];
   const Vec off=rotate({axisX(i),axisY(i),0},s.yaw,0,0);
   const float x=s.x+off.x,y=s.y+off.y;
   const float soft=mud(x,y);
   t.waterM=water(x,y);axleDepth+=.25f*t.waterM;
   t.bed=surface(x,y,soft,t.waterM);
   const Soil& soil=Soils[int(t.bed)-1];
   const float wet=clampr(.75f*soft+.25f*s.wetness+2*t.waterM,0,1);
   const float old=soft>.04f?bedAt(x,y):0;
   const float depthLimit=.34f*soft;
   const float compact=clampr(old/.22f,0,1);
   const float pressure=s.loads[i]/(1000.f*patchArea());
   const float bearing=soil.kPa*(1-.52f*wet)*(1+.23f*compact);
   const float yieldRatio=maxr(0,pressure/bearing-1);
   const float speedScale=1/(1+speed*.64f);
   const float support=soft*soft*speedScale*(.034f+.087f*yieldRatio);
   const float tracks=old*(.93f-.15f*compact);
   const float floorDepth=minr(depthLimit,maxr(support,tracks));
   const float shear=s.spinSlip[i]*absr(pedal)*soft*soft*soft;
   const float excavation=soil.settle*yieldRatio+.32f*shear*(s.low?.48f:1.f);
   float depth=s.cut[i];
   if(depth<floorDepth)depth=minr(floorDepth,depth+dt*(.13f+excavation));
   else depth=maxr(floorDepth,depth-dt*(speed*.115f+pullN*.000003f));
   depth+=dt*shear*speedScale*(.24f+.10f*yieldRatio)*(s.low?.32f:1.f);
   s.cut[i]=t.depth=clampr(depth,0,depthLimit);
   avgCut+=.25f*t.depth;

   const bool powered=s.driveMode==0 || (s.driveMode==1?i<2:i>=2);
   const float demand=powered?force/driven:0;
   const float wheelBrake=brake*nominal*(s.hand?1.15f:.86f);
   const float overrun=powered && !s.neutral && !s.stalled && !s.hand && absr(pedal)<.015f?
     minr(speed*260.f,weight*(s.low?.14f:.039f)/driven):0;
   t.normal=s.loads[i]*(1-supported);
   const float loadFactor=clampr(1-.12f*(t.normal/nominal-1),.76f,1.08f);
   const float bite=(1-wet*soil.wetLoss)*loadFactor*(1-.4f*t.depth);
   const float peak=t.normal*soil.peak*bite;
   const float lateralRequest=t.normal*lateral/9.81f;
   // Meter torque near breakaway in crawl range. Never add grip or engine power.
   const float crawl=s.driveMode==0?clampr((soft-.55f)*3,0,1)*clampr((s.sink-.115f)*12,0,1)*clampr((3-speed)*.5f,0,1):0;
   const float metered=minr(demand,(s.low?1.06f:1.13f)*axleLimit(peak,lateralRequest));
   const float request=s.low?metered:demand-crawl*(demand-metered);
   dash.torque+=request*Radius/(ratio*.84f);
   if(request<demand)dash.limited=true;
   const float excess=clampr(1-axleLimit(peak,lateralRequest)/maxr(1.f,request),0,1);
   s.spinSlip[i]=approach(s.spinSlip[i],request>0?excess:0,dt*5);
   const float skid=clampr((wheelBrake+overrun-peak)/maxr(1.f,wheelBrake+overrun),0,1);
   const float sliding=maxr(s.spinSlip[i],skid*.48f);
   t.limit=t.normal*bite*(soil.peak-(soil.peak-soil.slide)*sliding);
   t.lateralN=clampr(lateralRequest,-t.limit*.93f,t.limit*.93f);
   const float budget=axleLimit(t.limit,t.lateralN);
   const float drive=minr(request,budget),stop=minr(wheelBrake+overrun,maxr(0,budget-drive));
   t.longN=direction*drive-(s.speed<0?-stop:stop);
   // Tread shear starts below breakaway. Resolve the combined demand before
   // computing slip, keeping the same traction circle for braking and drive.
   const float use=clampr(hypot2(drive-stop,t.lateralN)/maxr(1.f,t.limit),0,1);
   const float compliance=.027f+.20f*(1-soil.peak)+.066f*soft+.03f*wet;
   const float angle=clampr(lateralRequest/maxr(1.f,t.limit),-1.5f,1.5f)
     *compliance*(.42f+.58f*use+.55f*s.spinSlip[i]);
   dash.drift+=.25f*angle;
   const float tread=minr(speed,12.f)*compliance*.46f*drive/maxr(1.f,t.limit);
   t.slip=direction*(s.spinSlip[i]*4.f+tread)-(s.speed<0?-1.f:1.f)*skid*speed;
   if(absr(lateralRequest)>1 && t.normal>1)dash.steering=minr(dash.steering,absr(t.lateralN/lateralRequest));
   if(request>budget+.01f || wheelBrake>budget+.01f)dash.limited=true;
   t.rollingN=t.normal*(soil.rolling+.025f*soft+soft*speed*speed*.00145f+(.48f-.32f*soft)*t.depth*(1-.30f*compact));
   motor+=direction*drive;rolling+=t.rollingN+absr(t.lateralN*angle);dash.braking+=stop;
   avgSlip+=s.spinSlip[i]/driven;
  }
  dash.drift=clampr(dash.drift,-.30f,.30f);
  dash.steering*=1-.42f*absr(dash.drift);
  s.sink=avgCut;s.slip=clampr(avgSlip,0,1);s.ford=axleDepth;
  stamp();
  dash.waterDrag=fluidDrag(speed,.6f*axleDepth+.4f*dash.bodyWater);
  dash.drag=rolling+weight*.025f*s.frameLoss+weight*.145f*supported+dash.waterDrag+speed*speed*3.7f;
  const float net=motor+pullN-weight*sinr(s.pitch);
  s.speed=approach(s.speed+dt*net/mass(),0,dt*(dash.drag+dash.braking)/mass());
 }
