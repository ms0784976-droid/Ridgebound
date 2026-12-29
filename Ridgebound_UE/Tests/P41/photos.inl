if(FParse::Param(FCommandLine::Get(),TEXT("PassPhotos"))){
  const int N=ReviewFrame++,I=N/86,Local=N%86;
  static const int Stops[]={472,495,1194,1373,1744,1760,2525,3192};
  static const TCHAR* Names[]={TEXT("Ford"),TEXT("Road"),TEXT("OldCamp"),TEXT("Bridge"),TEXT("Marsh"),TEXT("Bypass"),TEXT("Trestle"),TEXT("Camp")};
  if(I>=8){if(!FScreenshotRequest::IsScreenshotRequested())FPlatformMisc::RequestExit(false);return;}
  const FString Dir=FPaths::ProjectSavedDir()/TEXT("FinalPhotos");
  if(Local==0){
   IFileManager::Get().MakeDirectory(*Dir,true);
   Drive->place(float(Stops[I]),I==5?2:1);Rebuild=1;Refresh();
   const FVector P=GetActorLocation();
   const FVector View=P+(I==0?FVector(-1340,1590,1090):I==3?FVector(-1390,1040,640):
      I==4?FVector(-1220,-2170,2540):I==6?FVector(-900,600,395):FVector(-836,-428,193));
   const FVector Aim=P+(I==0?FVector(310,0,0):I==4?FVector(480,-980,0):FVector(480,0,93));
   Follow->SetWorldLocationAndRotation(View,(Aim-View).Rotation());
  }
  if(Local==76)FScreenshotRequest::RequestScreenshot(Dir/(FString(Names[I])+TEXT(".png")),false,false);
  return;
 }
