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
 Panel(35,32,395,117,Ink);Panel(35,32,5,117,Gold);
 Text(56,46,Rig->bExercise?TEXT("DRIVING DRILL   /   UNSAVED"):(rb::Region==1?TEXT("WHITEFALL MOUNTAINS"):rb::Region==2?TEXT("RED MESA DESERT"):rb::Region==3?TEXT("TIDEWATER DELTA"):TEXT("BLACKPINE FOREST   /   01")),Gold);
 if(rb::tour::grid){
  const int32 Nearest=rb::tour::nearest(S.x,S.y);
  const auto& P=rb::tour::route[Nearest];
  Text(56,73,TEXT("Free exploration   /   Perimeter"),White,1.48f);
  Text(56,105,FString::Printf(TEXT("Trail offset %.0f m     Elevation %.0f m"),rb::hypot2(P.x-S.x,P.y-S.y),S.z),White);
  Panel(56,133,349,4,FLinearColor::Gray);
  Panel(56,133,349.f*Nearest/rb::tour::count,4,Gold);
  const float MX=W-156,MY=268;
  Panel(MX-110,MY-110,220,220,Ink);
  for(int32 K=0;K<rb::tour::count;K+=8){
   const auto& A=rb::tour::route[K];
   const auto& B=rb::tour::route[(K+8)%rb::tour::count];
   DrawLine((MX+A.y*.055f)*Scale,(MY-(A.x-600)*.055f)*Scale,(MX+B.y*.055f)*Scale,(MY-(B.x-600)*.055f)*Scale,Gold,2.f*Scale);
  }
  Panel(MX+S.y*.055f-4,MY-(S.x-600)*.055f-4,8,8,White);
 }else{
 Text(56,73,Rig->bExercise && S.stage==0?TEXT("F4   Leave impact drill"):S.stage==0?TEXT("E   Secure the supply crates"):(S.stage==2?TEXT("DELIVERED   +180 trial CR"):
     S.x>1190?TEXT("Stop and press E to unload"):TEXT("Reach the fire lookout")),White,1.48f);
 Text(56,105,FString::Printf(TEXT("%d m left    |    %d / 4 gates    |    %d kg"),
  FMath::Max(0,FMath::RoundToInt(1200-S.x)),S.passed,S.stage==1?350:0),White);
 Panel(56,133,349,4,FLinearColor::Gray);
 Panel(56,133,349*rb::clampr(S.x/1200,0,1),4,Gold);
 }
 Panel(W-332,32,298,108,Ink);
 Text(W-315,45,FString::Printf(TEXT("%s    /    SLOT %d    %d CR"),TrailFleet::Title(),Rig->Slot,S.credits),Gold);
 Text(W-315,68,FString::Printf(TEXT("%02d km/h    %s    %d rpm"),FMath::RoundToInt(rb::absr(S.speed)*3.6f),
  S.hand?TEXT("P"):S.neutral?TEXT("N"):S.speed<-.1f?TEXT("R"):S.low?TEXT("LOW"):S.driveMode==2?TEXT("RWD"):S.driveMode==1?TEXT("FWD"):TEXT("4WD"),int(S.rpm)),White,1.5f);
 Text(W-315,104,FString::Printf(TEXT("Mud %d cm   Water %d cm   Slip %d%%"),int(S.sink*100),int(S.ford*100),int(S.slip*100)),White);
 if(!rb::tour::grid && S.x>280 && S.x<355)Text(W*.5f-163,76,TEXT("LEFT   High trail      /      RIGHT   River ford"),Gold);
 if(S.anchor>=0){
  Panel(W-332,150,298,68,Ink);
  Text(W-315,160,FString::Printf(TEXT("Cable %.1f m   %.1f kN   Heat %d%%"),S.winchLength,S.tension*.001f,int(S.heat*100)),Gold);
  Text(W-315,185,S.hot?TEXT("Cooling down"):TEXT("Q   Pull     Z   Pay out     F   Unhook"),White);
 }
 const TCHAR* Alerts[]={TEXT(""),TEXT("Cargo secured   /   350 kg"),TEXT("Stop before handling cargo"),
  TEXT("Return to the sawmill"),TEXT("Unload at the camp"),TEXT("Cargo delivered   /   +180 trial CR"),
  TEXT("Line attached   /   Hold Q to pull"),TEXT("Winch detached"),TEXT("No clear anchor ahead within 32 m"),
  TEXT("Recovered to last safe point"),TEXT("Try F then hold Q to winch"),TEXT("Winch cooling"),
  TEXT("Winch ready"),TEXT("Cross each gate before delivery"),TEXT("Obstacle   /   Reverse or press R"),TEXT("Field service complete")};
 FString Note=Rig->MessageSeconds>0?Rig->Message:TEXT("");
 if(D.noticeTime>0 && D.notice>0 && D.notice<int32(UE_ARRAY_COUNT(Alerts)))Note=Alerts[D.notice];
 if(D.solids() && (S.frameLoss>0 || S.axleLoss>0 || S.engineLoss>0)){
  const float Y=rb::tour::grid?392.f:235.f;
  Panel(W-332,Y,298,105,Ink);
  Text(W-315,Y+9,TEXT("VEHICLE HEALTH"),Gold);
  Text(W-315,Y+35,FString::Printf(TEXT("Body %.0f%%    Axles %.0f%%    Engine %.0f%%"),
   100*(1-S.frameLoss),100*(1-S.axleLoss),100*(1-S.engineLoss)),White,1.03f);
  Text(W-315,Y+60,FString::Printf(TEXT("Cooling load %.0f%%"),100*S.coolantHeat),S.coolantHeat>.35f?Gold:White,1.03f);
  Text(W-315,Y+80,TEXT("Stop   /   H  Park    T  Repair"),Gold,1.06f);
 }
 if(D.recoveryWait>0)Note=TEXT("Repositioning   /   Please wait");
 else if(S.coolantHeat>.35f)Note=TEXT("Hot engine   /   Park and repair");
 if(S.stalled)Note=TEXT("Engine flooded   /   R  Recover");
 else if(S.immersion)Note=TEXT("Intake submerged   /   Reverse now");
#if !UE_BUILD_SHIPPING
 if(D.wheelModel() && Rig->bTelemetry){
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
 if(!Note.IsEmpty()){
  Panel(W*.5f-206,H-165,412,46,Ink);Text(W*.5f-189,H-154,Note,White,1.45f);
 }
#if !UE_BUILD_SHIPPING
 if(D.wheelModel() && !Rig->bTelemetry)Text(55,H-131,TEXT("F3   Tire telemetry     J   Drive mode     Shift   Crawl"),Gold);
#endif
 Panel(35,H-105,W-70,72,Ink);
 if(rb::tour::grid){
  Text(55,H-95,TEXT("WASD  Drive    SPACE  Brake    L  Low range    H  Park    R  Return to trail    V  Camera    B  Lights"),White);
  Text(55,H-66,TEXT("F5  Save    F9  Load    F6  Next slot    P  Pause    RMB  Orbit    N  Neutral"),Gold);
 }else{
 Text(55,H-95,TEXT("WASD  Drive     SPACE  Brake     E  Cargo     L  Low range     F  Winch     C  Next anchor     Q/Z  Reel     H  Park     R  Recover     V  Camera    B  Lights"),White);
 Text(55,H-66,TEXT("F5  Save     F9  Load     F6  Next slot     F8  Toggle rescue drill     P  Pause     Hold RMB to orbit     N  Neutral"),Gold);
 }
 if(Rig->bMissingPaint)Text(41,167,TEXT("Material missing   /   Run Tools/Unreal.ps1 Build"),Gold);
 if(Rig->bStopped){
  Panel(W*.5f-194,H*.5f-50,388,100,Ink);
  Text(W*.5f-160,H*.5f-28,TEXT("PAUSED    /    P  Resume"),Gold,2);
  Text(W*.5f-160,H*.5f+3,TEXT("F5  Save     F9  Load     F6  Switch slot"),White);
  Text(W*.5f-160,H*.5f+26,TEXT("Hold Backspace for 2s to restart slot"),White,1.f);
 }
}
