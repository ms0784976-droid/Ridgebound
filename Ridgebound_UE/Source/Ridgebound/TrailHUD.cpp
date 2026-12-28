#include "Trail.h"
#include "FleetAssets.h"
#include "Sim/Drive.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "GameFramework/PlayerController.h"

void ATrailHUD::DrawHUD()
{
 Super::DrawHUD();
#if WITH_EDITOR
 if(FParse::Param(FCommandLine::Get(),TEXT("HabitatReview")) && !FParse::Param(FCommandLine::Get(),TEXT("WheelHUD")))return;
#endif
 ATrailRig* Rig=PlayerOwner ? Cast<ATrailRig>(PlayerOwner->GetPawn()) : nullptr;
 if(!Rig || !Rig->Drive || !Canvas)return;
 const auto& D=*Rig->Drive;
 const auto& S=D.s;
 const float Scale=FMath::Min(Canvas->SizeX/1366.f,Canvas->SizeY/768.f);
 if(Scale<=0)return;
 const float W=Canvas->SizeX/Scale,H=Canvas->SizeY/Scale;
 const FLinearColor Ink(.011f,.019f,.018f,.86f),Gold(1,.43f,.09f),White(.91f,.91f,.80f);
 auto Panel=[&](float X,float Y,float Width,float Height,FLinearColor Tint){
  DrawRect(Tint,X*Scale,Y*Scale,Width*Scale,Height*Scale);
 };
 auto Text=[&](float X,float Y,const FString& Label,FLinearColor Tint,float Size=1.25f){
  DrawText(Label,Tint,X*Scale,Y*Scale,GEngine->GetSmallFont(),Scale*Size,false);
 };
 const bool Details=Rig->bStopped || PlayerOwner->IsInputKeyDown(EKeys::Tab);
 const TCHAR* Mode=S.driveMode==0?TEXT("AWD"):S.driveMode==1?TEXT("FWD"):TEXT("RWD");
 const FLinearColor Dim(.54f,.61f,.60f),Track(.12f,.15f,.14f);
 const float GaugeX=W-205,GaugeY=H-111;
 Panel(GaugeX,GaugeY,177,83,Ink);
 for(int I=0;I<16;I++)Panel(GaugeX+11+I*9.8f,GaugeY+10,8,4,I*262.5f<S.rpm?Gold:Track);
 Text(GaugeX+12,GaugeY+15,FString::Printf(TEXT("%02d"),FMath::RoundToInt(rb::absr(S.speed)*3.6f)),White,2.8f);
 Text(GaugeX+14,GaugeY+59,TEXT("KM/H"),Dim,1.03f);
 const FString Gear=S.hand?TEXT("PARK"):S.neutral?TEXT("N"):S.speed<-.1f?TEXT("REV"):S.low?TEXT("LOW"):FString::Printf(TEXT("D%d"),S.gear);
 Text(GaugeX+102,GaugeY+22,Gear,Gold,1.75f);
 Text(GaugeX+103,GaugeY+56,Mode,White,1.18f);
 if(S.sink>.035f || S.ford>.04f){
  Panel(GaugeX,GaugeY-30,177,27,Ink);
  Text(GaugeX+11,GaugeY-26,FString::Printf(TEXT("%s    %d cm"),S.ford>.04f?TEXT("WATER"):TEXT("MUD"),FMath::RoundToInt(100*(S.ford>.04f?S.ford:S.sink))),Gold);
 }
 FString Objective=Rig->bExercise?TEXT("DRILL    /    UNSAVED"):rb::tour::grid?TEXT("EXPLORE"):
  S.stage==0?TEXT("E    Load supplies"):S.stage==2?TEXT("Delivery complete"):S.x>1190?TEXT("E    Unload at camp"):
  FString::Printf(TEXT("Lookout     %d m"),FMath::Max(0,FMath::RoundToInt(1200-S.x)));
 Panel(28,26,248,42,Ink);Panel(28,26,4,42,Gold);
 Text(45,35,Objective,White,1.36f);
 if(S.stage==1 && !rb::tour::grid && !Rig->bExercise){
  for(int I=0;I<4;I++)Panel(32+61*I,65,58,3,S.passed>I?Gold:Track);
 }
 if(!Details){
  Panel(28,H-61,133,33,Ink);Text(39,H-55,TEXT("TAB   Controls"),White,1.14f);
 }
 if(rb::tour::grid && Details){
  const float MX=W-156,MY=268;
  Panel(MX-110,MY-110,220,220,Ink);
  for(int32 K=0;K<rb::tour::count;K+=8){
   const auto& A=rb::tour::route[K];
   const auto& B=rb::tour::route[(K+8)%rb::tour::count];
   DrawLine((MX+A.y*.055f)*Scale,(MY-(A.x-600)*.055f)*Scale,(MX+B.y*.055f)*Scale,(MY-(B.x-600)*.055f)*Scale,Gold,2.f*Scale);
  }
  Panel(MX+S.y*.055f-4,MY-(S.x-600)*.055f-4,8,8,White);
 }
 if(!rb::tour::grid && S.x>280 && S.x<355)Text(W*.5f-163,76,TEXT("LEFT   High trail      /      RIGHT   River ford"),Gold);
 if(S.anchor>=0 && !Details){
  Panel(28,H-133,340,68,Ink);
  Text(41,H-124,FString::Printf(TEXT("%.1f m      %.1f kN     Heat %d%%"),S.winchLength,S.tension*.001f,int(S.heat*100)),Gold);
  Text(41,H-97,S.hot?TEXT("Cooling down"):TEXT("Q   Pull     Z   Pay out     F   Unhook"),White);
 }
 const TCHAR* Alerts[]={TEXT(""),TEXT("Cargo secured   /   350 kg"),TEXT("Stop before handling cargo"),
  TEXT("Return to the sawmill"),TEXT("Unload at the camp"),TEXT("Cargo delivered   /   +180 trial CR"),
  TEXT("Line attached   /   Hold Q to pull"),TEXT("Winch detached"),TEXT("No clear anchor ahead within 32 m"),
  TEXT("Recovered to last safe point"),TEXT("Try F then hold Q to winch"),TEXT("Winch cooling"),
  TEXT("Winch ready"),TEXT("Cross each gate before delivery"),TEXT("Obstacle   /   Reverse or press R"),TEXT("Field service complete")};
 FString Note=Rig->MessageSeconds>0?Rig->Message:TEXT("");
 if(D.noticeTime>0 && D.notice>0 && D.notice<int32(UE_ARRAY_COUNT(Alerts)))Note=Alerts[D.notice];
 if(D.wheelModel() && S.stuck>1.6f && S.anchor<0)
  Note=S.driveMode!=0?TEXT("Stop   /   J to select AWD"):!S.low?TEXT("L   Low range    /    W to climb out"):TEXT("Reverse straight, then ease forward");
 if(D.recoveryWait>0)Note=TEXT("Repositioning   /   Please wait");
 else if(S.coolantHeat>.35f)Note=TEXT("Hot engine   /   Park and repair");
 if(S.stalled)Note=TEXT("Engine flooded   /   R  Recover");
 else if(S.immersion)Note=TEXT("Intake submerged   /   Reverse now");
#if !UE_BUILD_SHIPPING
 if(D.wheelModel() && Rig->bTelemetry && !Details){
  const auto& M=D.dash;
  const TCHAR* Corners[]={TEXT("FL"),TEXT("FR"),TEXT("RL"),TEXT("RR")};
  const TCHAR* Beds[]={TEXT("--"),TEXT("Dry"),TEXT("Gravel"),TEXT("Mud"),TEXT("Ford"),TEXT("Snow")};
  Panel(35,192,395,257,Ink);
  Text(53,205,FString::Printf(TEXT("%s    %d Nm    %s"),S.driveMode==0?TEXT("AWD"):S.driveMode==1?TEXT("FWD"):TEXT("RWD"),
    FMath::RoundToInt(M.torque),M.limited?TEXT("Grip limit"):TEXT("Power range")),Gold);
  Text(53,235,TEXT("Tire   Surface      Slip m/s      Load N      Cut cm"),White,1.15f);
  for(int I=0;I<4;I++){
   const auto& T=M.tire[I];const float Y=260+23*I;
   Text(53,Y,Corners[I],Gold);Text(93,Y,Beds[int(T.bed)],White);
   Text(184,Y,FString::Printf(TEXT("%.2f"),T.slip),rb::absr(T.slip)>1?Gold:White);
   Text(268,Y,FString::FromInt(FMath::RoundToInt(T.normal)),White);
   Text(355,Y,FString::Printf(TEXT("%.1f"),100*T.depth),White);
  }
  Text(53,360,FString::Printf(TEXT("Belly %.0f%%    Roll index %.2f    Water %.2f m"),100*M.belly,M.rollRisk,M.bodyWater),Gold,1.15f);
  Text(53,389,TEXT("J   Drive mode at rest     Shift   Crawl"),White,1.15f);
  Text(53,415,rb::Region==0 && !rb::tour::grid?TEXT("F4  Impact    F7  Mud    F3  Hide"):rb::tour::grid?TEXT("F3  Hide telemetry"):TEXT("F4  Impact    F3  Hide"),White,1.15f);
 }
#endif
 if(Details){
  const float Left=W*.5f-310,Top=H*.5f-204;
  Panel(Left,Top,620,408,FLinearColor(.009f,.014f,.014f,.96f));
  Panel(Left,Top,620,4,Gold);
  auto Row=[&](int I,const FString& Key,const FString& Label){
   Text(Left+24,Top+61+25*I,Key,Gold,1.13f);
   Text(Left+196,Top+61+25*I,Label,White,1.15f);
  };
  Text(Left+24,Top+17,Rig->bStopped?TEXT("PAUSED    /    P   Resume"):TrailFleet::Title(),White,1.65f);
  Text(Left+394,Top+22,FString::Printf(TEXT("Slot %d     %d CR"),Rig->Slot,S.credits),Gold);
  Row(0,TEXT("WASD   Space   H"),TEXT("Drive    /    Brake    /    Park"));
  Row(1,TEXT("Mouse   Wheel   V"),TEXT("Look    /    Zoom    /    Camera distance"));
  Row(2,TEXT("Middle click   B"),TEXT("Reset camera    /    Lights"));
  Row(3,TEXT("L   Shift   N   J"),TEXT("Low    /    Crawl    /    Neutral    /    Drive at rest"));
  Row(4,TEXT("E   F   C   Q/Z"),TEXT("Cargo    /    Hook    /    Anchor    /    Reel"));
  Row(5,TEXT("R   H + T"),TEXT("Recover    /    Park, then repair"));
  Row(6,TEXT("P   F5   F9   F6"),TEXT("Pause    /    Save    /    Load    /    Next slot"));
  Row(7,TEXT("Backspace"),TEXT("Hold 2 seconds while paused to reset slot"));
#if !UE_BUILD_SHIPPING
  if(D.wheelModel() && !rb::tour::grid)
   Row(8,TEXT("F3   F4   F8"),rb::Region==0?TEXT("Tires    /    Impact    /    Rescue      F7   Mud"):TEXT("Tires    /    Impact    /    Rescue"));
#endif
  Panel(Left+24,Top+299,572,1,Track);
  Row(10,TEXT("Condition"),FString::Printf(TEXT("Body %.0f%%    Axles %.0f%%    Engine %.0f%%"),100*(1-S.frameLoss),100*(1-S.axleLoss),100*(1-S.engineLoss)));
  Row(11,TEXT("Route"),FString::Printf(TEXT("%d / 4 gates     %d kg     %.0f m elevation"),S.passed,S.stage==1?350:0,S.z));
  Row(12,TEXT("Traction"),FString::Printf(TEXT("Slip %.0f%%    Mud %.0f cm    Water %.0f cm"),S.slip*100,S.sink*100,S.ford*100));
 }
 if(Rig->bMissingPaint)Note=TEXT("Material missing   /   Run Unreal Build");
 if(!Note.IsEmpty()){
  const float TY=Details?H*.5f+214:H-89;
  Panel(W*.5f-218,TY,436,39,Ink);Text(W*.5f-201,TY+8,Note,White,1.24f);
 }
}
