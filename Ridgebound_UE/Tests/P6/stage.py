"""Only patch a dedicated copy of P5. Never modify the delivered P5 build."""
from pathlib import Path
import sys,shutil
base,stage=map(lambda s:Path(s).resolve(),sys.argv[1:])
here=Path(__file__).resolve().parent
src=base/'Source/Ridgebound'
dst=stage/'Source/Ridgebound'
assert base!=stage and not (stage/'.git').exists() and (stage/'Content/P43/Whitefall.r16').exists()
assert 'P5Proof' in (src/'Trail.cpp').read_text(encoding='utf-8-sig')
def get(name):return (src/name).read_text(encoding="utf-8-sig")
def put(name,text):
    file=dst/name
    if not file.exists() or file.read_text(encoding='utf-8-sig')!=text:file.write_text(text,encoding='utf-8-sig')
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
s=get("Ridgebound.Build.cs").replace('"UMG","Slate"','"AudioMixer","UMG","Slate"')
change('PCHUsage =', '''foreach (string Model in new[] { "Asterion", "Vale", "Roam", "Brink", "Drift", "Cirque", "Summit", "Larch" })
            RuntimeDependencies.Add("$(ProjectDir)/Content/Distance/" + Model + ".rbm", StagedFileType.UFS);
        PCHUsage =''')
put('Ridgebound.Build.cs',s)
s=get("Trail.h").replace('#if WITH_EDITOR','#if !UE_BUILD_SHIPPING')
change(' int32 LastImpact=0;', ''' int32 LastImpact=0;
 UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Distant;
 UPROPERTY() TObjectPtr<class USoundWaveProcedural> Motor;
 UPROPERTY() TObjectPtr<class UAudioComponent> MotorVoice;
 FRandomStream MotorRandom{8407};
 float MotorHz=12,MotorPhase=0,MotorGain=0,MotorSlow=0,MotorFast=0;
 bool FarView=false;
 void UpdateMotor();''')
change(' void UpdateMotor();',' void UpdateMotor();\n void ApplyProfile();')
put("Trail.h",s)
s=get("proof.inl").replace('#if WITH_EDITOR','#if !UE_BUILD_SHIPPING')
change('if(!Frame++){','''if(!Frame++){
  if(FParse::Param(FCommandLine::Get(),TEXT("MixerProof")))UAudioMixerBlueprintLibrary::StartRecordingOutput(this,5.f);''')
change('if(!Resume&&!Verify && Frame==10)', '''if(Frame==2 && FParse::Param(FCommandLine::Get(),TEXT("ZoomProof")))Distance=Zoom=11.f;
  if(!Resume&&!Verify && Frame==10)''')
change('if(S.stage==0)Drive->act(rb::Interact);','''if(Frame==230 && FParse::Param(FCommandLine::Get(),TEXT("MixerProof")))
   UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,TEXT("RidgeboundMix"),TEXT(""));
  if(S.stage==0)Drive->act(rb::Interact);''')
put('proof.inl',s)
put('sound.inl',(here/'sound.inl').read_text())
s=get('Trail.cpp')
change('#include "Trail.h"','#include "Trail.h"\n#include "AudioMixerBlueprintLibrary.h"\n#include "HAL/IConsoleManager.h"')
change('FPaths::ProjectSavedDir()/(rb::Region?', 'FPaths::ProjectContentDir()/(rb::Region?')
change('int32 FleetIndex=0;', 'int32 FleetIndex=8;')
change(' rb::selectVehicle(FleetIndex);',''' if(FleetIndex!=8 && FleetIndex!=0 && FleetIndex!=10)FleetIndex=8;
 rb::selectVehicle(FleetIndex);''')
change('static bool Value=FParse::Param(FCommandLine::Get(),TEXT("Stitched"));return Value &&','return')
change(' if(ReviewIndex>=0){ReviewFrameTick();return;}', ' if(ReviewIndex>=0){ReviewFrameTick();return;}\n UpdateMotor();')
change('#if WITH_EDITOR\n if(Prove())','#if !UE_BUILD_SHIPPING\n if(Prove())')
change('void ATrailRig::Refresh()\n', '#include "sound.inl"\nvoid ATrailRig::Refresh()\n')
change(' Scene();\n Board=', ''' const double StartClock=FPlatformTime::Seconds();
 Scene();
 if(!FParse::Param(FCommandLine::Get(),TEXT("nosound"))){
  Motor=NewObject<USoundWaveProcedural>(this);
  Motor->NumChannels=1;Motor->SetSampleRate(24000);Motor->bLooping=false;
  Motor->Duration=INDEFINITELY_LOOPING_DURATION;
  UpdateMotor();
  MotorVoice=UGameplayStatics::SpawnSound2D(this,Motor,.64f);
 }
 UE_LOG(LogTemp,Display,TEXT("P6 scene %.2f ms, fleet=%d map=%d loaded=%d paint=%d motor=%d"),(FPlatformTime::Seconds()-StartClock)*1000,FleetIndex,rb::Region,bS5Loaded,!bMissingPaint,MotorVoice!=nullptr);
 Board=''')
change(' if(Board){Board->RemoveFromParent();', ' if(MotorVoice)MotorVoice->Stop();\n if(Board){Board->RemoveFromParent();')
change(' if(!bS5Loaded){', ''' if(bS5Loaded){
  TArray<uint8> FarFile;
  if(FFileHelper::LoadFileToArray(FarFile,*(FPaths::ProjectContentDir()/TEXT("Distance")/(FString(TrailFleet::Name())+TEXT(".rbm"))))){
   rb::S5Stream FarStream{FarFile.GetData(),unsigned(FarFile.Num())};
   rb::S5Verify Check;
   if(FarStream.read(Check)){
    for(int I=0;I<9;I++){
     auto* Part=NewMesh();
     Part->SetVisibility(false);
     Part->SetAbsolute(false,false,false);
     Part->AttachToComponent(Parts[I],FAttachmentTransformRules::SnapToTargetNotIncludingScale);
     Part->SetBoundsScale(1.12f);
     Distant.Add(Part);
    }
    TrailRuntime::S5Upload UploadFar(Distant,DirtMaterials);
    if(!FarStream.read(UploadFar))Distant.Reset();
    else for(int I=0;I<9;I++)for(int J=0;J<Parts[I]->GetNumMaterials();J++)
      Distant[I]->SetMaterial(J,Parts[I]->GetMaterial(J));
   }
  }
 }
 if(!bS5Loaded){''')
change(' Parts[0]->SetWorldLocationAndRotation(Location,Body);',''' if(Distant.Num()==9 && (FarView?Distance<8.6f:Distance>9.3f)){
  FarView=!FarView;
  for(int I=0;I<9;I++){Parts[I]->SetVisibility(!FarView,false);Distant[I]->SetVisibility(FarView,false);}
  UE_LOG(LogTemp,Display,TEXT("P6 distance LOD=%d"),FarView);
 }
 Parts[0]->SetWorldLocationAndRotation(Location,Body);''')
change('  void index(unsigned Id){S.Indices.Add(int32(Id));}', '''  unsigned Triangle[3]={},Cursor=0;
  void index(unsigned Id){
   Triangle[Cursor++]=Id;if(Cursor<3)return;Cursor=0;
   const FVector& A=S.Points[Triangle[0]];
   if(!FVector::CrossProduct(S.Points[Triangle[1]]-A,S.Points[Triangle[2]]-A).IsZero())
    for(unsigned I:Triangle)S.Indices.Add(int32(I));
  }''')
change('2600,3500,3900,6100','2600,3200,3600,6100')
change('13000,17000,18500,31000','13000,15500,17800,31000')
change('C->SetCullDistance(29000.f)','C->SetCullDistance(25000.f)')
change(' InitBoard(*this);',''' InitBoard(*this);
 ApplyProfile();''')
change(' static const bool AutoDrive=FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark"));','''#if UE_BUILD_SHIPPING
 constexpr bool AutoDrive=false;
#else
 static const bool AutoDrive=FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark"));
#endif''')
change('   FParse::Value(FCommandLine::Get(),TEXT("G32Seconds="),Duration);','''   Label=FPaths::MakeValidFileName(Label);
   FParse::Value(FCommandLine::Get(),TEXT("G32Seconds="),Duration);''')
s=s.replace('FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark"))','(!UE_BUILD_SHIPPING && FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark")))')
s=s.replace('FParse::Param(FCommandLine::Get(),TEXT("P5Proof"))','(!UE_BUILD_SHIPPING && FParse::Param(FCommandLine::Get(),TEXT("P5Proof")))')
put('Trail.cpp',s)
s=get('controls.inl')
a=s.index('  P->ConsoleCommand(');b=s.index('\n }',a)
s=s[:a]+'  ApplyProfile();'+s[b:]
s+='''
void ATrailRig::ApplyProfile(){
 auto Set=[](const TCHAR* Name,int32 V){
  if(auto* Var=IConsoleManager::Get().FindConsoleVariable(Name))Var->Set(V,ECVF_SetByCode);
 };
 const bool Medium=FParse::Param(FCommandLine::Get(),TEXT("Medium"));
 const int32 Level=Medium?1:2;
 for(const TCHAR* Key:{TEXT("sg.ViewDistanceQuality"),TEXT("sg.AntiAliasingQuality"),TEXT("sg.ShadowQuality"),TEXT("sg.GlobalIlluminationQuality"),TEXT("sg.ReflectionQuality"),TEXT("sg.PostProcessQuality"),TEXT("sg.TextureQuality"),TEXT("sg.EffectsQuality"),TEXT("sg.FoliageQuality"),TEXT("sg.ShadingQuality")})Set(Key,Level);
 Set(TEXT("r.ShadowQuality"),Medium?2:3);
 Set(TEXT("r.AmbientOcclusionLevels"),0);
 Set(TEXT("r.SSR.Quality"),Fast||Medium?0:1);
 Set(TEXT("r.MotionBlurQuality"),0);
 Set(TEXT("r.DepthOfFieldQuality"),0);
 Set(TEXT("r.BloomQuality"),3);
 Set(TEXT("r.Lumen.DiffuseIndirect.Allow"),0);
 Set(TEXT("r.DynamicRes.OperationMode"),0);
 Set(TEXT("r.ScreenPercentage"),100);
 Set(TEXT("r.VSync"),0);
 Set(TEXT("t.MaxFPS"),0);
#if !UE_BUILD_SHIPPING
 for(const TCHAR* Name:{TEXT("sg.ShadowQuality"),TEXT("r.ShadowQuality"),TEXT("r.AmbientOcclusionLevels"),TEXT("r.SSR.Quality"),TEXT("r.ScreenPercentage"),TEXT("r.PSOPrecaching"),TEXT("r.AntiAliasingMethod"),TEXT("r.VSync")}){
  if(auto* Var=IConsoleManager::Get().FindConsoleVariable(Name)){
   UE_LOG(LogTemp,Display,TEXT("P6 setting %s=%d"),Name,Var->GetInt());
  }
 }
#endif
}
'''
put('controls.inl',s)
