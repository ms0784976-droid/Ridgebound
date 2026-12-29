from pathlib import Path
import sys,shutil
root=Path(__file__).resolve().parent
u=root.parents[1]
out=u/'Intermediate/P5'
base,dst=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert dst!=base and not (dst/'.git').exists() and (dst/'Saved/P5').is_dir()
src=base/'Source/Ridgebound'
target=dst/'Source/Ridgebound'
assert 'P43 contact' in (src/'Trail.cpp').read_text()
for name in ('P42','P43'):
    shutil.copytree(u/'Evidence'/name/'Inputs',dst/'Saved'/name,dirs_exist_ok=True)
shutil.copytree(out/'Sim',target/'Sim',dirs_exist_ok=True)
shutil.copyfile(out/'Jobs.h',target/'Jobs.h')
for name in ('Dispatch.h','Dispatch.cpp','controls.inl','proof.inl'):
    (target/name).write_text((root/name).read_text(encoding='utf8'),encoding='utf-8-sig')
def put(file,s):
    path=target/file
    if not path.exists() or path.read_text(encoding='utf-8-sig')!=s:path.write_text(s,encoding='utf-8-sig')
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
s=(src/'Ridgebound.Build.cs').read_text().replace('"RenderCore"','"RenderCore","UMG","Slate","SlateCore"')
put('Ridgebound.Build.cs',s)
s=(src/'Trail.h').read_text()
change(' int32 Slot=1;', ''' int32 Slot=1;
 UPROPERTY() TObjectPtr<class UDispatch> Board;
 int Contract=0,BindIndex=0;
 bool Arabic=true,ShowGuide=false,Listening=false,Fast=false,TravelPending=false;
 TArray<FKey> Bindings;
 void BoardInput(APlayerController* P);
 const TCHAR* SaveFlag()const{return bWriting?TEXT("..."):Generation?TEXT("SAVED"):TEXT("--");}
#if WITH_EDITOR
 bool Prove();
#endif''')
put('Trail.h',s)
s=(src/'Trail.cpp').read_text()
change('#include "Trail.h"','#include "Trail.h"\n#include "Dispatch.h"\n#include "Jobs.h"')
change(' rb::setRegion(1);',''' InitBoard(*this);
 int Requested=0;
 FParse::Value(FCommandLine::Get(),TEXT("Contract="),Requested);
 Contract=NextJob>=0?NextJob:FMath::Clamp(Requested,0,2);
 NextJob=-1;
 TrailRuntime::ActiveJob=Contract;
 rb::setRegion(jobs::Board[Contract].Map);
 rb::SlicePay=jobs::Board[Contract].Pay;
 rb::Survey=Contract==2;''')
a=s.index(' FString SlotName(');b=s.index(' bool Read(',a)
s=s[:a]+''' static int ActiveJob=0;
 FString SlotName(int32 Index,int32 Number){
  FString Proof;
  if(FParse::Param(FCommandLine::Get(),TEXT("P5Proof"))){
   int Run=0;FParse::Value(FCommandLine::Get(),TEXT("ProofRun="),Run);
   Proof=FString::Printf(TEXT("Test%d_"),Run);
  }
  return FString::Printf(TEXT("P5_%s%s_%d_%d_%c"),*Proof,jobs::Board[ActiveJob].Id,rb::Selected,Index,Number%2?'B':'A');
 }
'''+s[b:]
change('FPaths::ProjectSavedDir()/TEXT("P43")','FPaths::ProjectSavedDir()/(rb::Region?TEXT("P43"):TEXT("P42"))')
change('Dir/TEXT("Whitefall.r16")','Dir/(rb::Region?TEXT("Whitefall.r16"):TEXT("Blackpine.r16"))')
change('rb::mud(P.x,P.y),FMath::Min(1.f,Side*.5f),1)', '''rb::mud(P.x,P.y),rb::Region?FMath::Min(1.f,Side*.5f):
    FMath::Min(1.f,Side*.5f)*.45f+.55f*FMath::Clamp((FMath::Abs(P.y-rb::road(P.x))-Side)*.25f,0.f,1.f),1)''')
change('if(rb::Region==1){\n   Haze','if(rb::Region<2){\n   Haze')
change('bell(S.x-2210,105,430)','bell(S.x-(rb::Region?2210:1750),rb::Region?105:48,rb::Region?430:175)')
change('.061f+Level*.0011f','rb::Region?.061f+Level*.0011f:.056f+Level*.00084f')
change('S.stage==1&&!rb::articulated()', 'S.stage==1&&!rb::Survey&&!rb::articulated()')
change('void ATrailRig::BeginPlay()', '#include "controls.inl"\n#include "proof.inl"\nvoid ATrailRig::BeginPlay()')
change(' Scene();\n#if WITH_EDITOR',''' if(FParse::Param(FCommandLine::Get(),TEXT("P5Proof")))Recent=1;
 Scene();
 Board=CreateWidget<UDispatch>(GetWorld(),UDispatch::StaticClass());
 if(Board){Board->AddToViewport(4);Board->SetVisibility(ESlateVisibility::HitTestInvisible);}
#if WITH_EDITOR''')
change(' if(Toggle)bStopped=!bStopped;',' if(Toggle)bStopped=!bStopped;\n BoardInput(P);\n if(TravelPending)return;')
change(' if(!Drive)return;\n const float Seconds',''' if(!Drive)return;
 if(Board)Board->Update(*this);
#if WITH_EDITOR
 if(Prove())return;
#endif
 const float Seconds''')
change(' delete Drive;Drive=nullptr;', ' if(Board){Board->RemoveFromParent();Board=nullptr;}\n delete Drive;Drive=nullptr;')
change(' if(!Drive || bExercise)return;',' if(!Drive || bExercise || TravelPending)return;')

change(' if(!HasA && !HasB && !bInitialize)', ''' if(!HasA && !HasB && (UGameplayStatics::DoesSaveGameExist(SlotName(Index,0),0)||UGameplayStatics::DoesSaveGameExist(SlotName(Index,1),0))){
  if(bInitialize && !Generation)bExercise=true;
  Status(TEXT("Read failed / saves preserved"));return false;
 }
 if(!HasA && !HasB && !bInitialize)''')

s=s.replace('*TrailFleet::Settings(),TEXT("Slot")','*FString::Printf(TEXT("P5.%d.%d"),Contract,rb::Selected),TEXT("Slot")')
a=s.index(' if(bStopped || !bS5Loaded)return;');b=s.index('// Replay the driving inputs',a)
controls=s[a:b]
for i,key in enumerate(['W','S','A','D','E','L','F','Q','R','Gamepad_FaceButton_Bottom','Gamepad_FaceButton_Top','Gamepad_FaceButton_Left','Gamepad_RightShoulder','Gamepad_DPad_Up']):
    assert 'EKeys::'+key+')' in controls,key
    controls=controls.replace('EKeys::'+key+')','Bindings['+str(i)+'])')
s=s[:a]+controls+s[b:]
put('Trail.cpp',s)
s=(src/'TrailHUD.cpp').read_text()
a=s.index(' FString Objective=');b=s.index('#if !UE_BUILD_SHIPPING',a)
s=s[:a]+(root/'map.inl').read_text()+'\n'+s[b:]
s=s[:s.index(' if(Details){')]+'}\n'
put('TrailHUD.cpp',s)
