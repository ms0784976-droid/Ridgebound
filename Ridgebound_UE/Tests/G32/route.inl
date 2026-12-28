// Benchmark only. Use the game's accumulator, chase camera and refresh path.
 static const bool AutoDrive=FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark"));
 if(AutoDrive){
  static double Start=0,Last=0;
  static int Lap=0,Steps=0,Frames=0,Duration=600;
  static FString Csv,Label;
  const double Now=FPlatformTime::Seconds();
  if(!Start){
   FParse::Value(FCommandLine::Get(),TEXT("G32Label="),Label);
   FParse::Value(FCommandLine::Get(),TEXT("G32Seconds="),Duration);
   Csv.Reserve(14000000);
   Csv=TEXT("sec,ms,gpu,calls,primitives,localMiB,lap,steps,x,y,speed,ford,sink,hook,gates\n");
   Start=Now+10;Last=Now;
   Drive->begin();Drive->act(rb::Interact);bExercise=true;
  }
  const auto& S=Drive->s;
  if(Now>=Start){
   FRHIMemoryStats Mem{};RHIGetMemoryStats(Mem);
   Csv+=FString::Printf(TEXT("%.6f,%.5f,%.5f,%d,%d,%.2f,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%d,%d\n"),
    Now-Start,1000*(Now-Last),FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()),
    GNumDrawCallsRHI[0],GNumPrimitivesDrawnRHI[0],Mem.UsedLocal/1048576.,Lap,Steps,S.x,S.y,S.speed,S.ford,S.sink,S.anchor,S.passed);
   if(!(Frames++%1200))UE_LOG(LogTemp,Display,TEXT("G32 t=%.1f lap=%d x=%.1f speed=%.2f"),Now-Start,Lap,S.x,S.speed);
   if(Now-Start>=Duration){
    const auto Path=FPaths::ProjectSavedDir()/(Label+TEXT(".csv"));
    if(!FFileHelper::SaveStringToFile(Csv,*Path,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
     UE_LOG(LogTemp,Error,TEXT("G32 CSV failed"));
    UE_LOG(LogTemp,Display,TEXT("G32 complete laps=%d frames=%d"),Lap,Frames);
    FPlatformMisc::RequestExit(false);return;
   }
  }
  Last=Now;
  Accum+=Seconds;
  while(Accum>=rb::dt){
   if(S.x>1196 && S.speed==0){
    Drive->act(rb::Interact);
    if(S.stage!=2){UE_LOG(LogTemp,Error,TEXT("Delivery failed"));FPlatformMisc::RequestExit(false);return;}
    ++Lap;Drive->begin();Drive->act(rb::Interact);
    LastStamp=-1;StampNext=-1;LastSpray=-1;Rebuild=1;
   }
   const float Look=FMath::Clamp(S.speed*.83f+3,6.f,14.f);
   const float Aim=2.7f*(FMath::Atan2(rb::road(S.x+Look)-S.y,Look)-S.yaw);
   const float Target=S.x>1197?0.f:FMath::Min((S.x>305 && S.x<680)?9.f:13.f,FMath::Sqrt(FMath::Max(0.f,5*(1200-S.x))));
   if((S.soft>.75f && S.speed<1 && S.anchor<0)||(S.anchor>=0 && S.soft<.65f))Drive->act(rb::Hook);
   Drive->step(FMath::Clamp((Target-S.speed)*.55f,0.f,1.f),FMath::Clamp(Aim,-1.f,1.f),
    Target==0 || S.speed>Target+1?1.f:0.f,S.anchor>=0?1.f:0.f);
   Accum-=rb::dt;++Steps;
  }
 }else
