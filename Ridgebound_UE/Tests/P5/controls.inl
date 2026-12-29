// Includes physical buttons only. Analog triggers and stick axes stay continuous.
static const TArray<FKey> DefaultKeys={
 EKeys::W,EKeys::S,EKeys::A,EKeys::D,EKeys::E,EKeys::L,EKeys::F,EKeys::Q,EKeys::R,
 EKeys::Gamepad_FaceButton_Bottom,EKeys::Gamepad_FaceButton_Top,EKeys::Gamepad_FaceButton_Left,
 EKeys::Gamepad_RightShoulder,EKeys::Gamepad_DPad_Up
};
static int NextJob=-1;
static FString PrefKey(int I){return FString::Printf(TEXT("Bind%d"),I);}
static const TCHAR* Pref=TEXT("Ridgebound.P5");
static void InitBoard(ATrailRig& R){
 R.Bindings=DefaultKeys;
 for(int I=0;I<R.Bindings.Num();I++){
  FString Saved;
  if(GConfig->GetString(Pref,*PrefKey(I),Saved,GGameUserSettingsIni)){
   FKey K{FName(*Saved)};
   if(K.IsValid() && DefaultKeys.Contains(K) && K.IsGamepadKey()==DefaultKeys[I].IsGamepadKey())R.Bindings[I]=K;
  }
 }
 for(int I=0;I<R.Bindings.Num();I++)if(R.Bindings.Find(R.Bindings[I])!=I){R.Bindings=DefaultKeys;break;}
 GConfig->GetBool(Pref,TEXT("Arabic"),R.Arabic,GGameUserSettingsIni);
 if(FParse::Param(FCommandLine::Get(),TEXT("English")))R.Arabic=false;
 R.Fast=FParse::Param(FCommandLine::Get(),TEXT("Fast"));
}
void ATrailRig::BoardInput(APlayerController* P){
 auto Tap=[P](FKey K){return P->WasInputKeyJustPressed(K);};
 ShowGuide=P->IsInputKeyDown(EKeys::Tab);
 if(Tap(EKeys::F2)){
  Arabic=!Arabic;
  GConfig->SetBool(Pref,TEXT("Arabic"),Arabic,GGameUserSettingsIni);
  GConfig->Flush(false,GGameUserSettingsIni);
 }
 if(!bStopped){Listening=false;return;}
 if(Listening){
  if(Tap(EKeys::Enter)){Listening=false;return;}
  for(int I=0;I<Bindings.Num();I++){
   if(Bindings[I].IsGamepadKey()!=Bindings[BindIndex].IsGamepadKey() || !Tap(Bindings[I]))continue;
   Bindings.Swap(I,BindIndex);
   for(int N=0;N<Bindings.Num();N++)GConfig->SetString(Pref,*PrefKey(N),*Bindings[N].ToString(),GGameUserSettingsIni);
   GConfig->Flush(false,GGameUserSettingsIni);
   Listening=false;break;
  }
  return;
 }
 if(Tap(EKeys::K))BindIndex=(BindIndex+1)%Bindings.Num();
 if(Tap(EKeys::Enter))Listening=true;
 if(Tap(EKeys::F1)){
  Fast=!Fast;
  P->ConsoleCommand(Fast?TEXT("r.ShadowQuality 3"):TEXT("r.ShadowQuality 5"));
  P->ConsoleCommand(Fast?TEXT("r.AmbientOcclusionLevels 0"):TEXT("r.AmbientOcclusionLevels 1"));
  P->ConsoleCommand(Fast?TEXT("r.SSR.Quality 0"):TEXT("r.SSR.Quality 1"));
 }
 int Chosen=Tap(EKeys::One)?0:Tap(EKeys::Two)?1:Tap(EKeys::Three)?2:-1;
 if(Chosen>=0 && Chosen!=Contract && !bExercise && !bWriting && !TravelPending){
  Save(true);
  rb::Record Check;
  if(!TrailRuntime::Read(TrailRuntime::SlotName(Slot,Generation+1),Check)||Check.serial!=unsigned(Generation+1)){
   Status(TEXT("Save failed"));return;
  }
  TravelPending=true;NextJob=Chosen;
  UGameplayStatics::OpenLevel(this,FName(TEXT("/Engine/Maps/Entry")));
 }
}
