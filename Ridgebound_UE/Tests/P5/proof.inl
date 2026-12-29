// Automated inputs, separate save names, no placement or teleportation.
#if WITH_EDITOR
bool ATrailRig::Prove(){
 static const bool Proof=FParse::Param(FCommandLine::Get(),TEXT("P5Proof"));
 if(!Proof)return false;
 static const bool Resume=FParse::Param(FCommandLine::Get(),TEXT("ResumeProof"));
 static const bool Verify=FParse::Param(FCommandLine::Get(),TEXT("VerifyProof"));
 static const bool Safe=FParse::Param(FCommandLine::Get(),TEXT("Blue"));
 static int Frame=0,Step=0,Shot=0,Hold=0;
 const auto& S=Drive->s;
 if(!Frame++){
  UE_LOG(LogTemp,Display,TEXT("P5 open %s car=%d stage=%d serial=%d x=%.3f credits=%d"),jobs::Board[Contract].Id,rb::Selected,S.stage,Generation,S.x,S.credits);
  checkf(Verify?(S.stage==2 && S.credits==6000+rb::SlicePay):Resume?(S.stage==1 && S.x>2599 && S.passed==3):(S.stage==0&&!Generation),TEXT("Unexpected proof save"));
 }
 auto Photo=[&](const TCHAR* Tag){
  FString Name=FString::Printf(TEXT("%s_%d_%s"),jobs::Board[Contract].Id,rb::Selected,Tag);
  int Run=0;FParse::Value(FCommandLine::Get(),TEXT("ProofRun="),Run);
  FString Dir=FPaths::ProjectSavedDir()/FString::Printf(TEXT("Proof%d"),Run);
  IFileManager::Get().MakeDirectory(*Dir,true);
  FScreenshotRequest::RequestScreenshot(Dir/(Name+TEXT(".png")),true,false);
  UE_LOG(LogTemp,Display,TEXT("P5 photo %s x=%.2f stage=%d gates=%d credits=%d"),*Name,S.x,S.stage,S.passed,S.credits);
 };
 if(Frame<65){
  if(!Resume&&!Verify && Frame==10)ShowGuide=true;
  if(!Resume&&!Verify && Frame==17)Photo(TEXT("Guide"));
  if(!Resume&&!Verify && Frame==20){ShowGuide=false;bStopped=true;}
  if(!Resume&&!Verify && Frame==38)Photo(TEXT("Board"));
  if(Frame==45)bStopped=false;
  if(Frame==60)Photo(Verify?TEXT("Verified"):Resume?TEXT("Resumed"):TEXT("Start"));
 }else if(Verify){
  Drive->act(rb::Interact);
  check(S.credits==6000+rb::SlicePay);
  if(Frame>80)FPlatformMisc::RequestExit(false);
 }else if((!Resume && S.x>=2600) || S.stage==2){
  if(!bWriting && !Drive->saveDue && ++Hold>20){
   Save(true);
   rb::Record File;
   check(TrailRuntime::Read(TrailRuntime::SlotName(Slot,Generation+1),File));
   check(File.data.stage==S.stage && File.data.credits==S.credits);
   UE_LOG(LogTemp,Display,TEXT("P5 verified x=%.3f stage=%d credits=%d time=%.2f impacts=%d"),S.x,S.stage,S.credits,S.elapsed,Drive->impactSerial);
   FPlatformMisc::RequestExit(false);
  }
 }else{
  if(S.stage==0)Drive->act(rb::Interact);
  if(S.x>3196 && S.speed==0)Drive->act(rb::Interact);
  for(int I=0;I<12 && S.stage==1;I++){
   ++Step;check(Step<120*600);
   const float Look=rb::clampr(S.speed*.83f+3,6,14);
   const float Line=Safe?rb::bypass(S.x+Look):rb::road(S.x+Look);
   const float Aim=2.7f*(FMath::Atan2(Line-S.y,Look)-S.yaw);
   float Target=S.x>3197?0.f:rb::minr(((S.x>305 && S.x<680)||(S.x>1490 && S.x<2000))?9.f:13.f,rb::sqrtr(rb::maxr(0,5*(3200-S.x))));
   if(rb::Survey && S.passed<3 && rb::posts[S.passed]-S.x<72)Target=rb::minr(Target,3.4f);
   if((S.soft>.75f && S.speed<1 && S.anchor<0)||(S.anchor>=0 && S.soft<.65f))Drive->act(rb::Hook);
   float X=S.x;
   Drive->step(rb::clampr((Target-S.speed)*.55f,0,1),rb::clampr(Aim,-1,1),Target==0||S.speed>Target+1?1:0,S.anchor>=0?1:0);
   check(rb::absr(S.x-X)<.3f);
  }
  if(!Resume){
   const float Stops[]={85,310,476,1352,1540,1746,2525};
   if(Shot<7 && S.x>=Stops[Shot]){Photo(*FString::FromInt(Shot));Shot++;}
  }else if(S.stage==2)Photo(TEXT("Paid"));
 }
 Rebuild+=.1f;Refresh();
 if(Drive->saveDue)Save();
 return true;
}
#endif
