 if(FParse::Param(FCommandLine::Get(),TEXT("G3Drive"))){
  const int N=ReviewFrame++;
  constexpr int Warm=150,Frames=660,End=Warm+Frames;
  static double Last=0;
  static FString Data=TEXT("frame,ms,gpuMs,calls,primitives,localMiB,budgetMiB,processMiB,x,y,speed,water,mud\n");
  static FString Label;
  if(!N){
   FParse::Value(FCommandLine::Get(),TEXT("G3Label="),Label);
   Data.Reserve(120000);
   Drive->place(424,1);
   Rebuild=1;
  }
  const FString Dir=FPaths::ProjectSavedDir()/TEXT("G3")/Label;
  if(N<End){
   const double Now=FPlatformTime::Seconds();
   const auto& S=Drive->s;
   if(N>=Warm){
    FRHIMemoryStats Mem{};
    RHIGetMemoryStats(Mem);
    const auto Proc=FPlatformMemory::GetStats();
    Data+=FString::Printf(TEXT("%d,%.5f,%.5f,%d,%d,%.2f,%.2f,%.2f,%.4f,%.4f,%.4f,%.4f,%.4f\n"),
      N-Warm,1000*(Now-Last),FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()),GNumDrawCallsRHI[0],GNumPrimitivesDrawnRHI[0],
      Mem.UsedLocal/1048576.,Mem.BudgetLocal/1048576.,Proc.UsedPhysical/1048576.,S.x,S.y,S.speed,S.ford,S.sink);
   }
   Last=Now;
   for(int I=0;I<2;I++){
    const float Look=FMath::Max(6.f,S.speed*.83f+3.f);
    const float Steer=2.7f*(FMath::Atan2(rb::road(S.x+Look)-S.y,Look)-S.yaw);
    Drive->step(FMath::Clamp((9.f-S.speed)*.55f,0.f,1.f),FMath::Clamp(Steer,-1.f,1.f),S.speed>10?1.f:0.f,0);
   }
   Rebuild+=2*rb::dt;Refresh();
  }else{
   const int Phase=(N-End)/65,Local=(N-End)%65;
   if(N==End){
    IFileManager::Get().MakeDirectory(*Dir,true);
    check(FFileHelper::SaveStringToFile(Data,*(Dir/TEXT("Frames.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM));
    UE_LOG(LogTemp,Display,TEXT("G3 measured %d endX=%.3f"),Frames,Drive->s.x);
   }
   if(Phase>=2){if(!FScreenshotRequest::IsScreenshotRequested())FPlatformMisc::RequestExit(false);return;}
   if(Local==0){
    Drive->place(Phase?495:472,1);Rebuild=1;Refresh();
    const FVector P=GetActorLocation();
    const FVector View=P+(Phase?FVector(-836,-428,193):FVector(-1340,1590,1090));
    const FVector Aim=P+(Phase?FVector(480,0,93):FVector(310,0,0));
    Follow->SetWorldLocationAndRotation(View,(Aim-View).Rotation());
   }
   if(Local==57)FScreenshotRequest::RequestScreenshot(Dir/(Phase?TEXT("Road.png"):TEXT("Ford.png")),false,false);
  }
  return;
 }
