// Isolated editor spike. Build via stage.py only. All distances in SI except UE API boundaries.
#include "Sim/Snapshot.h"
#include "Misc/AutomationTest.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Engine/World.h"
#include "Components/BoxComponent.h"
#include "Components/SphereComponent.h"
#include "ProceduralMeshComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Tests/AutomationEditorCommon.h"
#include "Serialization/Archive.h"
#include "Misc/Crc.h"

namespace G1 {
using namespace rb;
static const FVector Origin(200000,200000,100000);
static FVector point(float X,float Y,float Z){return Origin+100.*FVector(X,Y,Z);}
static FString folder(){return FPaths::ProjectSavedDir()/TEXT("G1");}
struct TrackWorld {
 UWorld* World=nullptr;
 AActor* Owner=nullptr;
 TArray<uint8> Heights,Surfaces,Depth;
 int32 Misses=0;
 float Worst=0;
 int index(int X,int Y)const{return (Y+100)*1401+X+100;}
 float Z(int X,int Y)const{return (int(reinterpret_cast<const uint16*>(Heights.GetData())[index(X,Y)])-32768)*.005f;}
 int surface(float X,float Y)const{return Surfaces[index(FMath::RoundToInt(X),FMath::RoundToInt(Y))];}
 bool init(UWorld* W){
  World=W;
  if(!W || !FFileHelper::LoadFileToArray(Heights,*(folder()/TEXT("Lab.r16"))) ||
     !FFileHelper::LoadFileToArray(Surfaces,*(folder()/TEXT("Surface.raw"))) ||
     !FFileHelper::LoadFileToArray(Depth,*(folder()/TEXT("WaterMM.raw"))) ||
     Heights.Num()!=563202 || Depth.Num()!=563202 || Surfaces.Num()!=281601)return false;
  FActorSpawnParameters Params;
  Params.ObjectFlags|=RF_Transient;
  Owner=W->SpawnActor<AActor>(AActor::StaticClass(),FTransform::Identity,Params);
  if(!Owner)return false;
  auto* Road=NewObject<UProceduralMeshComponent>(Owner);
  Owner->SetRootComponent(Road);
  Road->SetWorldLocation(Origin);
  Road->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
  Road->SetCollisionResponseToAllChannels(ECR_Ignore);
  Road->SetCollisionResponseToChannel(ECC_Camera,ECR_Block);
  Road->bUseComplexAsSimpleCollision=true;
  Road->bUseAsyncCooking=false;
  Road->RegisterComponent();
  TArray<FVector> V;TArray<int32> F;
  // Constant cross sections, joined at each level end of the course.
  for(int Y=-75;Y<=78;Y+=17){
   for(int X=-35;X<=1230;X++){
    int K=V.Num();
    V.Add(FVector(X,Y-7,Z(X,Y))*100.);
    V.Add(FVector(X,Y+7,Z(X,Y))*100.);
    if(X<1230)F.Append({K,K+1,K+2,K+2,K+1,K+3});
   }
  }
  // Connect consecutive lanes across the two level aprons.
  for(int Y=-75;Y<78;Y+=17)for(float X:{-35.f,1140.f}){
   int K=V.Num();
   V.Add(FVector(X,Y+7,0)*100.); V.Add(FVector(X,Y+10,0)*100.);
   V.Add(FVector(X+90,Y+7,0)*100.); V.Add(FVector(X+90,Y+10,0)*100.);
   F.Append({K,K+1,K+2,K+2,K+1,K+3});
  }
  Road->CreateMeshSection(0,V,F,TArray<FVector>(),TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>(),true);
  auto fixture=[this](UPrimitiveComponent* Shape,FVector Pos){
   Shape->SetWorldLocation(Pos);
   Shape->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
   Shape->SetCollisionResponseToAllChannels(ECR_Ignore);
   Shape->SetCollisionResponseToChannel(ECC_Visibility,ECR_Block);
   Shape->RegisterComponent();
  };
  for(int I=0;I<3;I++){
   auto* Wall=NewObject<UBoxComponent>(Owner);
   Wall->InitBoxExtent(I==2?FVector(60,8400,220):FVector(12,480,80));
   fixture(Wall,I==2?point(1210,0,2.2f):point(I==0?50:150,27,I==0?.8f:4.f));
  }
  for(int I=0;I<3;I++){
   auto* Boundary=NewObject<UBoxComponent>(Owner);
   Boundary->InitBoxExtent(I==0?FVector(50,8500,220):FVector(62000,50,3400));
   fixture(Boundary,I==0?point(-11,1,2):point(600,I==1?-81:84,30));
  }
  for(int Y=-75;Y<78;Y+=17){
   auto* Divider=NewObject<UBoxComponent>(Owner);
   Divider->InitBoxExtent(FVector(54250,150,3400));
   fixture(Divider,point(597.5f,Y+8.5f,30));
  }
  auto* Rock=NewObject<USphereComponent>(Owner);
  Rock->InitSphereRadius(108);
  fixture(Rock,point(100,27,.44f));
  return true;
 }
 float sample(float X,float Y){
  FHitResult H;
  if(!World->LineTraceSingleByChannel(H,point(X,Y,45),point(X,Y,-4),ECC_Camera,FCollisionQueryParams(NAME_None,true))){
   Misses++;return 0;
  }
  float Elevation=float((H.ImpactPoint.Z-Origin.Z)*.01);
  int L=FMath::FloorToInt(X),Row=FMath::RoundToInt(Y);
  Worst=FMath::Max(Worst,FMath::Abs(Elevation-FMath::Lerp(Z(L,Row),Z(L+1,Row),X-L)));
  return Elevation;
 }
};
static TrackWorld* Site;
struct Adapter {
 bool plugin=false,hitObstacle=false;
 float Impact=0,EngineNm=0,Resistance=0,Slip[4]={},Applied[4]={},Capacity[4]={};
 Chaos::FSimpleWheelConfig Config;
 TUniquePtr<UChaosWheeledVehicleSimulation> ChaosSim;
 void configure(bool B){
  plugin=B;
  if(!B)return;
  Config.WheelRadius=Radius*100.f;
  Config.EngineEnabled=true;Config.FrictionMultiplier=1;
  TUniquePtr<Chaos::FSimpleWheeledVehicle> Car=MakeUnique<Chaos::FSimpleWheeledVehicle>();
  for(int I=0;I<4;I++)Car->Wheels.Emplace(&Config);
  ChaosSim=MakeUnique<UChaosWheeledVehicleSimulation>();
  ChaosSim->Init(Car);
  ChaosSim->VehicleState.VehicleRightAxis=FVector::RightVector;
  ChaosSim->VehicleState.VehicleWorldTransform=FTransform::Identity;
 }
 float ground(float X,float Y)const{return Site->sample(X,Y);}
 float mud(float X,float Y)const{return Site->surface(X,Y)==3?.76f:0.f;}
 float water(float X,float Y)const{
  int L=FMath::FloorToInt(X),J=Site->index(L,FMath::RoundToInt(Y));
  const auto* MM=reinterpret_cast<const uint16*>(Site->Depth.GetData());
  return FMath::Lerp(float(MM[J]),float(MM[J+1]),X-L)*.001f;
 }
 float surfaceFactor(float X,float Y)const{
  const int Kind=Site->surface(X,Y);
  return Kind==2?.9f:Kind==5?.84f:1.f;
 }
 float traction(const State& S,float Force,float Grip,float Ratio,float Pedal,float Brake,float Drag){
  EngineNm=Force*Radius/(Ratio*.84f);
  Resistance=Drag;
  float Sum=0;
  for(int I=0;I<4;I++){
   const float WheelX=S.x+axisX(I),WheelY=S.y+axisY(I);
   const float M=mud(WheelX,WheelY);
   const float Mu=surfaceFactor(WheelX,WheelY)*maxr(.08f,.85f-.69f*M*M-.5f*minr(S.sink,.34f*M)+(S.low?.1f*M:0.f));
   Capacity[I]=Mu*S.loads[I];
   if(plugin){
    auto& Wheel=ChaosSim->PVehicle->Wheels[I];
    Wheel.SetWheelIndex(I);if(S.elapsed<=dt)Wheel.SetAngularVelocity(S.speed/Radius);Wheel.SetOnGround(true);Wheel.SetMassPerWheel(S5Mass*.25f);
    Wheel.SetSurfaceFriction(Mu);Wheel.SetWheelLoadForce(S.loads[I]*100);
    Wheel.SetDriveTorque(Force*Radius*2500.f);
    Wheel.SetBrakeTorque(Brake*S5Mass*9.81f*.68f*Radius*2500.f);
    Wheel.SetSteeringAngle(0);
    ChaosSim->WheelState.LocalWheelVelocity[I]=FVector(S.speed*100,0,0);
    auto& Trace=ChaosSim->WheelState.TraceResult[I];
    Trace.Normal=FVector::UpVector;Trace.ImpactPoint=point(WheelX,WheelY,S.z);
   }
  }
  if(plugin){
   // Call the installed plugin, not a reimplementation. Consume the longitudinal
   // force here; discard its pending rigid-body commands in this fixed-step rig.
   ChaosSim->ApplyWheelFrictionForces(dt);
   ChaosSim->DeferredForces=FDeferredForces();
  }
  for(int I=0;I<4;I++){
   if(plugin){
    auto& Wheel=ChaosSim->PVehicle->Wheels[I];
    Applied[I]=float(Wheel.GetForceFromFriction().X*.01);
    Slip[I]=Wheel.GetAngularVelocity()*Radius-S.speed;
   }else{
    Applied[I]=minr(Force,Grip)*.25f;
    Slip[I]=Pedal*S.slip*4.f;
   }
   Sum+=Applied[I];
  }
  return Sum;
 }
 void sweep(State& S,float& X,float& Y){
  const float Nose=FleetSpecs[Selected].nose;
  const FQuat Q=FRotator(S.pitch/deg,S.yaw/deg,S.roll/deg).Quaternion();
  const FVector Up=Q.RotateVector(FVector(0,0,100));
  const FVector A=point(S.x,S.y,S.z)+Up,B=point(X,Y,S.z)+Up;
  FHitResult H;
  if(Site->World->SweepSingleByChannel(H,A,B,Q,ECC_Visibility,FCollisionShape::MakeBox(FVector(Nose*100,(HalfTrack+.15f)*100,74)))){
   Impact=maxr(Impact,absr(S.speed));hitObstacle=true;
   X=S.x+(X-S.x)*H.Time;Y=S.y+(Y-S.y)*H.Time;
   S.speed=0;
  }
 }
};
}
namespace rb {
#include "G1Drive.inl"
}
namespace G1 {
struct Case {
 const TCHAR* Name;
 int Lane;
 float X,Initial,Throttle,Brake;
 int Ticks,Grade=0;
 bool Low=false;
};
static bool run(const Case& C,int Id,bool Plugin,int Group,FString& Summary,FString& Series,bool EngageAWD=false){
 selectVehicle(Id);
 LabDrive D;
 D.configure(Plugin);
 if(!Plugin && Id==10){
  D.s.driveMode=2;
  if(EngageAWD)D.act(CycleDrive);
 }
 auto& S=D.s;
 S.x=C.X;S.y=float(C.Lane);S.low=C.Low?1:0;S.hand=0;S.speed=C.Initial;
 D.contacts(true);
 float MaxSpeed=0,MaxSink=0,MaxWater=0,Time60=-1,TimeStop=-1,BrakeDistance=-1,Climb=-1,At30=-1,MaxLoadGap=0;
 uint32 Hash=0;
 double Cost=0;
 int Steps=0;
 const TCHAR* Kind=Plugin?TEXT("B"):TEXT("A");
 TArray<double> Samples;Samples.Reserve(C.Ticks);
 bool SaveValid=false;
 for(int Frame=0;Frame<C.Ticks;Frame+=Group){
  for(int K=0;K<Group && Frame+K<C.Ticks;K++){
   const double Start=FPlatformTime::Seconds();
   D.step(C.Throttle,0,C.Brake,0);
   const double Us=(FPlatformTime::Seconds()-Start)*1.e6;
   Samples.Add(Us);Cost+=Us;
   if(!Plugin){
    D.EngineNm=D.dash.torque;D.Resistance=D.dash.drag;
    for(int I=0;I<4;I++){
     auto& T=D.dash.tire[I];
     D.Applied[I]=T.longN;D.Capacity[I]=T.limit;D.Slip[I]=T.slip;
    }
   }
   Steps++;
   if(!validState(S) || !FMath::IsFinite(S.z))return false;
   Hash=FCrc::MemCrc32(&S,sizeof(S),Hash);
   for(int I=0;I<4;I++){
    if(!FMath::IsFinite(S.loads[I]) || !FMath::IsFinite(D.Applied[I]) || !FMath::IsFinite(D.Slip[I]))return false;
    if(Plugin){
     auto& Wheel=D.ChaosSim->PVehicle->Wheels[I];
     float Pair[]={Wheel.GetAngularVelocity(),Wheel.GetAngularPosition()};
     Hash=FCrc::MemCrc32(Pair,sizeof(Pair),Hash);
    }
   }
   if(Steps==120){
    Record R;R.data=S;R.serial=1;R.guard=R.digest();
    SaveValid=R.ok();R.data.x+=.5f;
    SaveValid=SaveValid && !R.ok();
   }
   const float T=Steps*dt;
   MaxSpeed=maxr(MaxSpeed,S.speed);
   MaxWater=maxr(MaxWater,S.ford);MaxSink=maxr(MaxSink,S.sink);
   MaxLoadGap=maxr(MaxLoadGap,absr(D.Capacity[0]-D.Capacity[1]));
   if(S.speed*3.6f>=60 && Time60<0)Time60=T;
   if(C.Brake && absr(S.speed)<.01f && TimeStop<0){TimeStop=T;BrakeDistance=S.x-C.X;}
   if(S.x-C.X>=30 && Climb<0){Climb=T;At30=S.speed*3.6f;}
   if(Group==2 && (Steps%12==0 || Steps==1)){
    Series+=FString::Printf(TEXT("%s,%d,%s,%d,%d,%d,%.4f,%.5f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f"),
       Kind,Id,C.Name,C.Grade,int(C.Low),Steps,T,S.x,S.speed,S.ford,S.sink,D.EngineNm,D.Resistance,C.Throttle,C.Brake);
    for(int I=0;I<4;I++)
     Series+=FString::Printf(TEXT(",%.5f,%.4f,%.5f,%.4f,%.4f"),D.Slip[I],S.loads[I],D.wheelSink(I),D.Capacity[I],D.Applied[I]);
    Series+=TEXT("\n");
   }
  }
 }
 Samples.Sort();
 Summary+=FString::Printf(TEXT("%s,%d,%s,%d,%d,%d,%d,%u,%d,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%d,%.5f,%.5f,%.5f,%.5f\n"),
   Kind,Id,C.Name,C.Grade,int(C.Low),Group,Steps,Hash,int(SaveValid),Time60,TimeStop,BrakeDistance,MaxSpeed*3.6f,
   MaxSink,MaxWater,Climb,At30,S.x,S.speed,MaxLoadGap,int(D.hitObstacle),D.Impact,Cost/Steps,Samples[Steps/2],Samples[Steps*95/100]);
 return SaveValid;
}
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRidgeLab,"Ridgebound.G1.DrivingLab",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRidgeLab::RunTest(const FString& Parameters){
 using namespace G1;
 TrackWorld Context;
 Site=&Context;
 if(!Context.init(FAutomationEditorCommonUtils::CreateNewMap())){AddError(TEXT("Lab initialization"));return false;}
 const int OldId=Selected,OldRegion=Region;
 setRegion(0);
 TArray<Case> Suite;
 for(int Lane:{-75,-58,-41,-7}){
  const TCHAR* Name=Lane==-75?TEXT("dry"):Lane==-58?TEXT("gravel"):Lane==-41?TEXT("mud"):TEXT("snow");
  Suite.Add(Case{Name,Lane,20,0,1,0,2400});
  Suite.Add(Case{Name,Lane,20,60.f/3.6f,0,1,960});
 }
 Suite.Add(Case{TEXT("ford"),-24,20,7,.45f,0,1440});
 Suite.Add(Case{TEXT("split"),10,20,0,.75f,0,960});
 Suite.Add(Case{TEXT("steel"),27,40,10,0,0,360});
 Suite.Add(Case{TEXT("rock"),27,90,10,0,0,360});
 Suite.Add(Case{TEXT("overhead"),27,140,10,0,0,360});
 for(int Lane:{44,61,78})for(int Grade=1;Grade<=5;Grade++)for(bool Low:{false,true})
  Suite.Add(Case{Lane==44?TEXT("gravel"):Lane==61?TEXT("mud"):TEXT("snow"),Lane,108.f+160*(Grade-1),0,1,0,1440,Grade*10,Low});
 FString Summary=TEXT("model,id,scenario,grade,low,stepsPerFrame,ticks,crc,saveValid,t60,stopSec,stopM,peakKmh,sinkM,depthM,t30,kph30,endX,endMps,capacityGapN,hit,impactMps,meanUs,medianUs,p95Us\n");
 FString Series=TEXT("model,id,scenario,grade,low,tick,sec,x,mps,depthM,sinkM,engineNm,resistanceN,pedal,brake");
 for(int I=0;I<4;I++)Series+=FString::Printf(TEXT(",slipMps%d,loadN%d,sinkM%d,limitN%d,driveN%d"),I,I,I,I,I);
 Series+=TEXT("\n");
 FString FourWheel=Summary;
 bool OK=true;
 for(const Case& Test:Suite)if(Test.Lane==-41 || Test.Lane==61){
  for(int Group:{2,8}){
   FString Auxiliary;
   if(!run(Test,10,false,Group,FourWheel,Auxiliary,true)){
    AddError(TEXT("U2 AWD mud control failed"));OK=false;
   }
  }
 }
 OK&=FFileHelper::SaveStringToFile(FourWheel,*(folder()/TEXT("U2AWD.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
 for(int Id:{8,0,10})for(const Case& Test:Suite)for(int Group:{2,8})for(bool B:{false,true}){
  if(!run(Test,Id,B,Group,Summary,Series)){
   AddError(FString::Printf(TEXT("Invalid state %d %s %d"),Id,Test.Name,int(B)));
   OK=false;
  }
 }
 Summary.TrimEndInline();
 OK&=FFileHelper::SaveStringToFile(Summary,*(folder()/TEXT("Runs.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
 OK&=FFileHelper::SaveStringToFile(Series,*(folder()/TEXT("Wheels.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
 UE_LOG(LogTemp,Display,TEXT("Lab height misses %d maxErrorCm %.6f"),Context.Misses,100*Context.Worst);
 TestEqual(TEXT("Wheel ray misses"),Context.Misses,0);
 TestTrue(TEXT("Height within 3 cm"),Context.Worst<=.03f);
 selectVehicle(OldId);setRegion(OldRegion);
 Context.Owner->Destroy();Site=nullptr;
 return OK;
}
