"""Instrument only an isolated git archive. No gameplay source in the worktree is changed."""
from pathlib import Path
import sys
stage=Path(sys.argv[1]).resolve()
assert not (stage.parent/'.git').exists() and not (stage/'.git').exists()
file=stage/'Source/Ridgebound/Trail.cpp'
original=Path(__file__).resolve().parents[1]/'Source/Ridgebound/Trail.cpp'
assert file.read_bytes()==original.read_bytes() and not file.samefile(original)
code=file.read_text()
def insert(marker,s):
    global code
    assert code.count(marker)==1
    code=code.replace(marker,s+'\n'+marker)
insert(' Load(FMath::Clamp(Recent,1,5),true);Refresh();',r'''
 if(FParse::Param(FCommandLine::Get(),TEXT("P0Drive"))){
  bExercise=true;
  Drive->act(rb::Interact);
  return;
 }''')
insert(' if(ReviewIndex>=0){ReviewFrameTick();return;}',r'''
 if(bExercise && FParse::Param(FCommandLine::Get(),TEXT("P0Drive"))){
  static double Start=FPlatformTime::Seconds();
  static double Previous=Start;
  static int32 Pass=0;
  static FString Log=TEXT("wallSec,tickMs,frame,pass,x,y,speed,depth,sink,anchor,stage\n");
  const double Now=FPlatformTime::Seconds();
  if(Now-Start>=15.){
   Log+=FString::Printf(TEXT("%.7f,%.6f,%llu,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%d,%d\n"),Now-Start-15.,1000.*(Now-Previous),
    (unsigned long long)GFrameCounter,Pass,Drive->s.x,Drive->s.y,Drive->s.speed,Drive->s.ford,Drive->s.sink,Drive->s.anchor,Drive->s.stage);
  }
  Previous=Now;
  if(Now-Start>=315.){
   const bool SavedOK=FFileHelper::SaveStringToFile(Log,*(FPaths::ProjectSavedDir()/TEXT("Driving.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
   UE_LOG(LogTemp,Display,TEXT("P0Drive complete passes=%d saved=%d"),Pass,int(SavedOK));
   FPlatformMisc::RequestExit(false);return;
  }
  const float ElapsedSec=FMath::Min(DeltaSeconds,.125f);
  Accum+=ElapsedSec;
  while(Accum>=rb::dt){
   const auto& StateNow=Drive->s;
   const float X=StateNow.x,V=StateNow.speed;
   const float Look=FMath::Clamp(V*.83f+3.f,6.f,14.f);
   const float GoalY=Pass%2?rb::bypass(X+Look):rb::road(X+Look);
   const float Steering=FMath::Clamp(2.7f*(FMath::Atan2(GoalY-StateNow.y,Look)-StateNow.yaw),-1.f,1.f);
   const float Target=X>1197?0.f:FMath::Min(X>305&&X<680?9.f:13.f,FMath::Sqrt(FMath::Max(0.f,5.f*(1200-X))));
   if(StateNow.soft>.75f && V<1 && StateNow.anchor<0)Drive->act(rb::Hook);
   if(StateNow.anchor>=0 && StateNow.soft<.65f)Drive->act(rb::Hook);
   Drive->step(FMath::Clamp((Target-V)*.55f,0.f,1.f),Steering,(Target==0 || V>Target+1)?1.f:0.f,StateNow.anchor>=0?1.f:0.f);
   Accum-=rb::dt;
   if(StateNow.x>1196 && StateNow.speed==0){
    Drive->act(rb::Interact);
    if(StateNow.stage==2){++Pass;Drive->begin();Drive->act(rb::Interact);}
   }
  }
  Rebuild+=ElapsedSec; Refresh();return;
 }''')
file.write_text(code.replace('if(ReviewIndex<0)Save(true);','if(ReviewIndex<0 && !bExercise)Save(true);'))
