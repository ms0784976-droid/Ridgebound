#include "Trail.h"
#include "Components/InputComponent.h"
#include "InputKeyEventArgs.h"
#include "GameFramework/PlayerInput.h"
#include "UnrealClient.h"
#include "Sound/SoundWaveProcedural.h"
#include "Components/AudioComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Sim/LandDetail.h"
#include "FleetAssets.h"
#include "Sim/Geometry.h"
#include "Sim/Snapshot.h"
#include "Sim/S5Stream.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/SpotLightComponent.h"
#include "ProceduralMeshComponent.h"
#include "InputCoreTypes.h"
#include "Misc/ConfigCacheIni.h"

// Owned by the terrain pawn for the duration of one standalone game.
struct FRidgeTerrainData
{
 TArray<uint16> Elevation;
 TArray<uint8> SurfaceMask;
 TArray<rb::tour::Point> Path;
 bool Open(int32 Area)
 {
  const FString SourcePath=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Traverse"),FString::Printf(TEXT("Area%d.bin"),Area));
  TArray<uint8> File;
  if(!FFileHelper::LoadFileToArray(File,*SourcePath)||File.Num()<16)return false;
  uint32 Header[4];FMemory::Memcpy(Header,File.GetData(),16);
  constexpr int32 N=rb::tour::Count;
  static_assert(sizeof(rb::tour::Point)==12);
  if(Header[0]!=0x52425431u||Header[1]!=uint32(Area)||!Header[2]||Header[2]>400u||
     Header[3]<2u||Header[3]>uint32(rb::tour::MaxPoints)||File.Num()!=16+3*N+12*int32(Header[3]))return false;
  Elevation.SetNumUninitialized(N);SurfaceMask.SetNumUninitialized(N);Path.SetNumUninitialized(int32(Header[3]));
  FMemory::Memcpy(Elevation.GetData(),File.GetData()+16,N*2);
  FMemory::Memcpy(SurfaceMask.GetData(),File.GetData()+16+2*N,N);
  FMemory::Memcpy(Path.GetData(),File.GetData()+16+3*N,Path.Num()*12);
  for(const rb::tour::Point& P:Path)if(!rb::tour::inside(P.x,P.y)||!(rb::absr(P.yaw)<=3.142f))return false;
  rb::tour::grid=Elevation.GetData();rb::tour::roadMask=SurfaceMask.GetData();
  rb::tour::route=Path.GetData();rb::tour::count=Path.Num();rb::tour::unit=float(Header[2])/12800.f;
  return true;
 }
 ~FRidgeTerrainData(){
  if(rb::tour::grid==Elevation.GetData()){
   rb::tour::grid=nullptr;rb::tour::roadMask=nullptr;rb::tour::route=nullptr;rb::tour::count=0;
  }
 }
};

namespace TrailRuntime
{
 bool BlackpineDetail(){
  static const bool Baseline=FParse::Param(FCommandLine::Get(),TEXT("HabitatBaseline"));
  return rb::Region==0 && !rb::tour::grid && !Baseline;
 }
 FVector Unit(rb::Vec V){return FVector(V.x,V.y,V.z);}
 FVector WorldPos(rb::Vec V){return 100.0*Unit(V);}
 using Palette=TArray<TObjectPtr<UMaterialInterface>>;
 struct Kit
 {
  struct Group { UStaticMesh* Mesh=nullptr; TArray<FTransform> Transforms; };
  Group Groups[66];
  static bool Place(void* Context,int Id,rb::Vec Pos,rb::Vec Scale,float Angle)
  {
   auto& GroupData=static_cast<Kit*>(Context)->Groups[Id];
   if(!GroupData.Mesh)return false;
   GroupData.Transforms.Emplace(FRotator(0,Angle/rb::deg,0),WorldPos(Pos),Unit(Scale));
   return true;
  }
 };
 struct Section
 {
  TArray<FVector> Points,Normals;
  TArray<FVector2D> UV;
  TArray<FProcMeshTangent> Tangents;
  TArray<FColor> Colors;
  TArray<int32> Indices;
 };
 struct Batch
 {
  Section Set[rb::FinishCount];
  void emit(rb::Vec A,rb::Vec B,rb::Vec C,rb::Vec N,unsigned Color,int Surface,int Corner)
  {
   if(Surface==rb::Stream && BlackpineDetail() && A.z==4 && B.z==4 && C.z==4 &&
      ((A-B).length()>1.2f || (B-C).length()>1.2f || (A-C).length()>1.2f)){
    const rb::Vec AB=(A+B)*.5f,BC=(B+C)*.5f,CA=(C+A)*.5f;
    emit(A,AB,CA,N,Color,Surface,Corner);
    emit(AB,B,BC,N,Color,Surface,Corner);
    emit(CA,BC,C,N,Color,Surface,Corner);
    emit(AB,BC,CA,N,Color,Surface,Corner);
    return;
   }
   Section& S=Set[Surface];
   const int32 First=S.Points.Num();
   S.Indices.Add(First);S.Indices.Add(First+2);S.Indices.Add(First+1);
   const FLinearColor Source=FLinearColor::FromSRGBColor(FColor(uint8(Color>>16),uint8(Color>>8),uint8(Color)));
   const FVector Normal=Unit(N);
   const bool IsFlat=rb::absr(N.z)>.57f || Surface==rb::Dirt || Surface==rb::Sludge || Surface==rb::Rut || Surface==rb::Gravel || Surface==rb::Moss;
   const FVector U=IsFlat || rb::absr(N.x)<=rb::absr(N.y)?FVector::ForwardVector:FVector::RightVector;
   const FVector V=IsFlat?FVector::RightVector:-FVector::UpVector;
   const FVector T=(U-Normal*FVector::DotProduct(U,Normal)).GetSafeNormal();
   const bool bFlip=FVector::DotProduct(FVector::CrossProduct(Normal,T),V)<0.;
   const rb::Vec Points[3]={A,B,C};
   for(rb::Vec P:Points){
    const rb::Vec ST=rb::coords(P,N,Surface,Corner++);
    S.Points.Add(WorldPos(P));S.Normals.Add(Normal);
    // Keep half precision UVs local around the ford. The offset is an
    // integer number of repeats in each material, shared by all corners.
    float Offset=0;
    if(BlackpineDetail()){
     if(Surface==rb::Stream)Offset=215;
     if(Surface==rb::Sludge)Offset=170;
     if(Surface==rb::Dirt || Surface==rb::Moss || Surface==rb::Gravel)Offset=130;
    }
    S.Tangents.Emplace(T,bFlip);S.UV.Emplace(ST.x-Offset,ST.y);
    FLinearColor Tone=Source;
    if(Surface>=rb::Dirt && Surface<=rb::Sludge){
     Tone=FLinearColor::White*.69f+Source*.31f;
     if(BlackpineDetail()){
      if(Surface==rb::Moss){
       const float Cover=.5f+.25f*rb::sinr(P.x*.16f+P.y*.27f)+.25f*rb::sinr(P.x*.41f-P.y*.18f);
       const float Amount=Cover*rb::clampr((N.z-.52f)*2.5f,0.f,1.f);
       Tone*=FLinearColor(.31f-.18f*Amount,.31f+.10f*Amount,.205f-.12f*Amount);
      }else if(Surface==rb::Dirt || Surface==rb::Gravel)Tone*=FLinearColor(.69f,.54f,.41f);
     }
     if(!rb::tour::grid && (Surface==rb::Sludge||Surface==rb::Dirt||Surface==rb::Gravel)){
      const float Track=rb::absr(rb::nearRoad(P.x,P.y)-.91f);
      Tone*=.60f+.40f*rb::clampr((Track-.16f)*3.6f,0.f,1.f);
     }
    }
    Tone.A=Surface==rb::Rubber?1.f:rb::clampr(1.65f-P.z*1.23f,0.f,1.f);
    // Environment alpha carries water saturation, independent of the chassis masks.
    if(Surface==rb::Dirt || Surface==rb::Gravel || Surface==rb::Sludge || Surface==rb::Moss){
     const float Soil=rb::mud(P.x,P.y);
     const float Swale=rb::Region==3?rb::clampr((5.45f-P.z)*.64f,0.f,1.f):0.f;
     const float Film=rb::Region==0?.18f:rb::Region==3?.24f:.03f;
     const float Breakup=.081f*rb::sinr(P.x*.63f+P.y*.27f)+.094f*rb::sinr(P.y*.75f-P.x*.19f);
     Tone.A=rb::clampr(Film+Breakup+Swale+Soil*.84f,0.f,1.f);
    }
    if(Surface==rb::Stream && BlackpineDetail() && P.z==4)
     Tone.A=rb::clampr(4.5f-rb::ground(P.x,P.y),0.f,1.f);
    S.Colors.Add(Tone.ToFColor(false));
   }
  }
  void Apply(UProceduralMeshComponent* Component,const Palette& Materials,UMaterialInterface* Spray=nullptr)
  {
   Component->ClearAllMeshSections();
   int32 Index=0;
   for(int32 I=0;I<rb::FinishCount;++I){
    Section& S=Set[I];
    if(S.Points.IsEmpty())continue;
    Component->CreateMeshSection(Index,S.Points,S.Indices,S.Normals,S.UV,S.Colors,S.Tangents,false);
    Component->SetMaterial(Index,Spray && I==rb::Stream?Spray:Materials[I].Get());++Index;
   }
  }
 };
 // A component per rigid body; the wheel rotates locally, the caliper only steers.
 struct S5Upload
 {
  const TArray<TObjectPtr<UProceduralMeshComponent>>& Rig;
  const TArray<TObjectPtr<UMaterialInstanceDynamic>>& Materials;
  Section S;
  TArray<FVector2D> Mask,Empty;
  int32 Part=0,Layer=0;
  S5Upload(const TArray<TObjectPtr<UProceduralMeshComponent>>& InRig,
           const TArray<TObjectPtr<UMaterialInstanceDynamic>>& InMaterials):Rig(InRig),Materials(InMaterials){}
  void start(unsigned InPart,unsigned InLayer,unsigned Count,unsigned Indices){
   Part=int32(InPart);Layer=int32(InLayer);
   S.Points.Reset(Count);S.Normals.Reset(Count);S.Tangents.Reset(Count);
   S.UV.Reset(Count);Mask.Reset(Count);S.Indices.Reset(Indices);
  }
  void push(const rb::S5Vertex& V){
   FVector N=Unit(V.n);
   FVector Direction=FMath::Abs(N.Z)>.96 ? FVector::ForwardVector:FVector::UpVector;
   S.Points.Add(WorldPos(V.p));S.Normals.Add(N);
   S.Tangents.Emplace(FVector::CrossProduct(Direction,N).GetSafeNormal(),false);
   S.UV.Emplace(V.u,V.v);Mask.Emplace(V.maskU,V.maskV);
  }
  void index(unsigned Id){S.Indices.Add(int32(Id));}
  void finish(){
   Rig[Part]->CreateMeshSection(Layer,S.Points,S.Indices,S.Normals,S.UV,Mask,Empty,Empty,S.Colors,S.Tangents,false);
   Rig[Part]->SetMaterial(Layer,Materials[Layer]);
  }
 };
 FString SlotName(int32 Index,int32 Number){
  if(rb::tour::grid)return FString::Printf(TEXT("RB_Tour_%s_%d_%d_%c"),TrailFleet::Name(),rb::Region,Index,(Number%2==0)?'A':'B');
  if(rb::Region)return FString::Printf(TEXT("RB14_%s_%d_%d_%c"),TrailFleet::Name(),rb::Region,Index,(Number%2==0)?'A':'B');
  if(rb::Selected)return FString::Printf(TEXT("RB_Fleet_%s_%d_%c"),TrailFleet::Name(),Index,(Number%2==0)?'A':'B');
  return FString::Printf(TEXT("RB_S5_Blackpine_v2_%d_%c"),Index,(Number%2==0)?'A':'B');
 }
 bool Read(const FString& Key,rb::Record& Data)
 {
  if(!UGameplayStatics::DoesSaveGameExist(Key,0))return false;
  auto* Entry=Cast<UTrailSlot>(UGameplayStatics::LoadGameFromSlot(Key,0));
  return Entry && Data.decode(Entry->Bytes.GetData(),Entry->Bytes.Num());
 }
}
ATrailGameMode::ATrailGameMode()
{
 DefaultPawnClass=ATrailRig::StaticClass();
 HUDClass=ATrailHUD::StaticClass();
}
AActor* ATrailGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
 if(AActor* Spot=Super::ChoosePlayerStart_Implementation(Player))return Spot;
 return GetWorld()->SpawnActor<APlayerStart>(FVector(0,0,300),FRotator::ZeroRotator);
}
ATrailRig::ATrailRig()
{
 PrimaryActorTick.bCanEverTick=true;
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Frame")));
 Follow=CreateDefaultSubobject<UCameraComponent>(TEXT("Chase"));
 Follow->SetupAttachment(GetRootComponent());
 Follow->FieldOfView=73;
 Follow->PostProcessSettings.bOverride_VignetteIntensity=true;
 Follow->PostProcessSettings.VignetteIntensity=.28f;
 Follow->PostProcessSettings.bOverride_BloomIntensity=true;
 Follow->PostProcessSettings.BloomIntensity=.31f;
 Follow->PostProcessSettings.bOverride_AutoExposureBias=true;
 Follow->PostProcessSettings.AutoExposureBias=.35f;
 Follow->bUsePawnControlRotation=false;
 bUseControllerRotationYaw=false;
 bFindCameraComponentWhenViewTarget=true;
}
UProceduralMeshComponent* ATrailRig::NewMesh()
{
 UProceduralMeshComponent* C=NewObject<UProceduralMeshComponent>(this);
 C->SetupAttachment(GetRootComponent());
 C->SetAbsolute(true,true,true);
 C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
 C->SetCanEverAffectNavigation(false);
 C->RegisterComponent();
 if(Paint)C->SetMaterial(0,Paint);
 return C;
}
void ATrailRig::Scene()
{
 UWorld* W=GetWorld();
 int32 Quality=2;
 if(TrailRuntime::BlackpineDetail()){
  FParse::Value(FCommandLine::Get(),TEXT("HabitatQuality="),Quality);
  Quality=FMath::Clamp(Quality,0,3);
 }
 Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridgebound/M_Trail.M_Trail"));
 bMissingPaint=!Paint;
 if(!Paint)Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/EngineDebugMaterials/VertexColorViewMode_ColorOnly.VertexColorViewMode_ColorOnly"));
 const TCHAR* Labels[]={TEXT("Plain"),TEXT("Dirt"),TEXT("Moss"),TEXT("Wood"),TEXT("Granite"),TEXT("Deck"),TEXT("Gravel"),TEXT("Sludge"),TEXT("Needles"),TEXT("Stream"),TEXT("Lacquer"),TEXT("Windshield"),TEXT("AlloyMetal"),TEXT("Rubber"),TEXT("HeadLamp"),TEXT("TailLamp"),TEXT("Rut")};
 static_assert(UE_ARRAY_COUNT(Labels)==rb::FinishCount);
 for(int32 I=0;I<rb::FinishCount;++I){
  const FString Path=FString::Printf(TEXT("/Game/Ridgebound/Look06/M_RB_%s.M_RB_%s"),Labels[I],Labels[I]);
  auto* Base=LoadObject<UMaterialInterface>(nullptr,*Path);
  if(I==rb::Dirt || I==rb::Moss){
   const FString Regional=FString::Printf(TEXT("/Game/Ridgebound/Habitat06_%02d/M_RB_%s.M_RB_%s"),rb::Region,Labels[I],Labels[I]);
   if(auto* Surface=LoadObject<UMaterialInterface>(nullptr,*Regional))Base=Surface;
  }
  if(TrailRuntime::BlackpineDetail() && (I==rb::Sludge || I==rb::Moss || I==rb::Gravel || I==rb::Dirt || I==rb::Needles)){
   const FString Graph=FString::Printf(TEXT("/Game/Ridgebound/Habitat2/Blackpine/Contact/M_%s.M_%s"),Labels[I],Labels[I]);
   if(auto* Master=LoadObject<UMaterialInterface>(nullptr,*Graph,nullptr,LOAD_NoWarn)){
    auto* Instance=UMaterialInstanceDynamic::Create(Master,this);
    if(I==rb::Needles)GroundCover=Instance;
    else Soil.Add(Instance);
    Base=Instance;
   }
  }
  if(I==rb::Stream && TrailRuntime::BlackpineDetail()){
   const TCHAR* FordPath=TEXT("/Game/Ridgebound/Habitat2/Blackpine/M_FordContact.M_FordContact");
   if(auto* Ford=LoadObject<UMaterialInterface>(nullptr,FordPath,nullptr,LOAD_NoWarn)){
    FordMaterial=UMaterialInstanceDynamic::Create(Ford,this);
    if(FordMaterial)Base=FordMaterial;
   }
  }
  if(!Base)bMissingPaint=true;

  Palette.Add(Base?Base:Paint.Get());
 }
 if(Soil.Num()==4){
  Tracks=UTexture2D::CreateTransient(1024,512,PF_B8G8R8A8);
  Tracks->SRGB=false;
  Tracks->NeverStream=true;
  Tracks->Filter=TF_Bilinear;
  Tracks->UpdateResource();
  for(auto& M:Soil)M->SetTextureParameterValue(TEXT("Tracks"),Tracks);
 }
 if(ADirectionalLight* Sun=W->SpawnActor<ADirectionalLight>(FVector::ZeroVector,FRotator(rb::Region==3?-23.f:rb::Region==1?-37.f:-31.f,141.f,0.f))){
  auto* Light=CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
  Light->SetMobility(EComponentMobility::Movable);
  Light->SetIntensity(rb::Region==2?19.f:rb::Region==3?8.5f:13.5f);
  Light->SetLightColor(rb::Region==1?FLinearColor(.97f,.96f,1.f):rb::Region==3?FLinearColor(1.f,.932f,.83f):FLinearColor(1.f,.847f,.691f));
  if(TrailRuntime::BlackpineDetail()){
   Sun->SetActorRotation(FRotator(-18.f,161.f,0.f));
   Light->SetIntensity(7.6f);
   Light->SetVolumetricScatteringIntensity(1.65f);
   Follow->PostProcessSettings.AutoExposureBias=-.45f;
  }
  Light->SetAtmosphereSunLight(true);
  Light->SetLightSourceAngle(rb::Region==3?2.45f:rb::Region==1?1.8f:.92f);
 }
 W->SpawnActor<ASkyAtmosphere>();
 if(Quality==3){
  auto* Clouds=NewObject<UVolumetricCloudComponent>(this);
  Clouds->SetMaterial(LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst")));
  Clouds->SetViewSampleCountScale(.42f);
  Clouds->SetReflectionViewSampleCountScale(.18f);
  Clouds->RegisterComponent();
 }
 if(AExponentialHeightFog* Haze=W->SpawnActor<AExponentialHeightFog>()){
  Haze->GetComponent()->SetMobility(EComponentMobility::Movable);
  Haze->GetComponent()->SetFogDensity(rb::Region==1?.087f:rb::Region==2?.023f:rb::Region==3?.072f:.045f);
  if(TrailRuntime::BlackpineDetail()){
   Haze->GetComponent()->SetFogDensity(.063f);
   Haze->GetComponent()->SetFogHeightFalloff(.34f);
  }
  Haze->GetComponent()->SetStartDistance(1150.f);
  Haze->GetComponent()->SetVolumetricFog(true);
  Haze->GetComponent()->SetFogInscatteringColor(rb::Region==2?FLinearColor(.74f,.57f,.39f):rb::Region==3?FLinearColor(.50f,.57f,.52f):FLinearColor(.45f,.58f,.66f));
 }
 TrailRuntime::Kit Library;
 const bool UseKit=TrailRuntime::BlackpineDetail() && !FParse::Param(FCommandLine::Get(),TEXT("LegacyPlants"));
 if(UseKit){
  for(int32 Id=0;Id<66;Id++){
   const FString Label=FString::Printf(TEXT("BP_%02d_%d"),Id<48?Id/3:Id-32,Id<48?Id%3:0);
   const FString Asset=FString::Printf(TEXT("/Game/Ridgebound/Habitat2/Blackpine/Kit/%s.%s"),*Label,*Label);
   Library.Groups[Id].Mesh=LoadObject<UStaticMesh>(nullptr,*Asset,nullptr,LOAD_NoWarn);
  }
  if(auto* Parent=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridgebound/Habitat2/Blackpine/Kit/M_Foliage.M_Foliage"),nullptr,LOAD_NoWarn))
   BendingPlants=UMaterialInstanceDynamic::Create(Parent,this);
 }
 if(!Exploration)for(int32 K=-1;K<=12;K++){
  TrailRuntime::Batch Chunk;rb::Builder<TrailRuntime::Batch> G{Chunk};
  if(UseKit){G.instanceContext=&Library;G.place=TrailRuntime::Kit::Place;}
  G.landscape(K,!TrailRuntime::BlackpineDetail());
  UProceduralMeshComponent* C=NewMesh();Chunk.Apply(C,Palette);
 }
 if(UseKit){
  for(int32 Id=0;Id<66;Id++){
   auto& Group=Library.Groups[Id];
   if(!Group.Mesh || Group.Transforms.IsEmpty())continue;
   auto* Instances=NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
   Instances->SetupAttachment(GetRootComponent());
   Instances->SetAbsolute(true,true,true);
   Instances->SetStaticMesh(Group.Mesh);
   Instances->SetCollisionEnabled(ECollisionEnabled::NoCollision);
   Instances->SetCanEverAffectNavigation(false);
   const bool Herb=Id>=18 && Id<48;
   if(Herb && BendingPlants)Instances->SetMaterial(0,BendingPlants);
   if((Id>=18 && Id<24) || (Id>=48 && Id<60)){
    FVector& Focus=Herb?LeafTarget:RockTarget;
    const FVector Road(19200,rb::road(192)*100,rb::ground(192,rb::road(192))*100);
    for(const FTransform& Instance:Group.Transforms){
     const FVector Pt=Instance.GetLocation();
     if((Herb || Instance.GetScale3D().X>1.05) && FVector::DistSquared(Pt,Road)<FVector::DistSquared(Focus,Road))Focus=Pt;
    }
   }
   // Keep every blocking proxy visible. Thin only pliable undergrowth.
   constexpr int32 Keep[]={35,65,100,100};
   constexpr int32 Reach[]={2600,3500,4600,6100};
   constexpr int32 TreeRange[]={13000,17000,23500,31000};
   if(Herb){
    if(Quality<2)Group.Transforms.RemoveAll([&](const FTransform& T){
     const auto Location=T.GetLocation();
     return rb::pine::hash(uint32(FMath::RoundToInt(Location.X*3+Location.Y)))%100u>=uint32(Keep[Quality]);
    });
    Instances->SetCullDistances(Reach[Quality]*3/4,Reach[Quality]);
   }else if(Id<18)Instances->SetCullDistances(TreeRange[Quality]*3/4,TreeRange[Quality]);
   else if(Id<60)Instances->SetCullDistances(14000,21000);
   Instances->RegisterComponent();
   Instances->AddInstances(Group.Transforms,false,false,false);
   UE_LOG(LogTemp,Display,TEXT("BlackpineKit %d %d"),Id,Group.Transforms.Num());
  }
 }
 for(int32 I=0;I<17;++I)Parts.Add(NewMesh());
 for(const TCHAR* Kind:{TEXT("Body"),TEXT("Glass"),TEXT("Lens"),TEXT("Rear"),TEXT("Front")}){
  FString Name=TrailFleet::MaterialPath(Kind);
  auto* Base=LoadObject<UMaterialInterface>(nullptr,*Name);
  if(!Base)bMissingPaint=true;
  DirtMaterials.Add(UMaterialInstanceDynamic::Create(Base?Base:Paint.Get(),this));
 }
 TArray<uint8> File;
 const FString Filename=FPaths::Combine(FPaths::ProjectContentDir(),TrailFleet::MeshPath());
 if(FFileHelper::LoadFileToArray(File,*Filename)){
  rb::S5Stream Stream{File.GetData(),unsigned(File.Num())};
  rb::S5Verify Verify;
  TrailRuntime::S5Upload Upload(Parts,DirtMaterials);
  bS5Loaded=Stream.read(Verify)&&Stream.read(Upload);
 }
 if(bS5Loaded && Drive->wheelModel()){
  auto* Rubber=LoadObject<UMaterialInterface>(nullptr,*TrailFleet::MaterialPath(TEXT("Pneumatic")));
  auto* Sills=LoadObject<UMaterialInterface>(nullptr,*TrailFleet::MaterialPath(TEXT("Sills")));
  if(Rubber && Sills){
   DirtMaterials[0]=UMaterialInstanceDynamic::Create(Sills,this);
   DirtMaterials[0]->SetScalarParameterValue(TEXT("BaseCm"),100*rb::HalfBase);
   Parts[0]->SetMaterial(0,DirtMaterials[0]);
   for(int I=0;I<4;I++){
    auto* Tire=UMaterialInstanceDynamic::Create(Rubber,this);
    TireMats.Add(Tire);
    Parts[1+I]->SetMaterial(0,Tire);
    Parts[1+I]->SetBoundsScale(1.12f);
   }
  }else UE_LOG(LogTemp,Warning,TEXT("Using original wheel materials. Run Tools/ue_tires.py"));
 }
 if(!bS5Loaded){
  UE_LOG(LogTemp,Error,TEXT("Fleet geometry missing or invalid. Extract the entire package."));
  bMissingPaint=true;
 }
 // Three strapped cases in the luggage area. Keep the existing 350 kg delivery.
 {
  TrailRuntime::Batch Cargo;rb::Builder<TrailRuntime::Batch> G{Cargo};
  for(int32 I=-1;I<=1;I++){
   const float Y=I*.43f;
   G.box(-1.65f,Y,1.31f,.62f,.405f,.23f,0x575840);
   G.box(-1.65f,Y,1.428f,.64f,.414f,.025f,0x858779);
   G.box(-1.65f,Y,1.321f,.65f,.044f,.252f,0xce7120);
  }
  Cargo.Apply(Parts[16],Palette);
 }
 Lines=NewMesh();
 Lines->SetCastShadow(false);
 for(int32 I=0;I<2;I++){
  USpotLightComponent* Beam=NewObject<USpotLightComponent>(this);
  Beam->SetupAttachment(Parts[0]);
  Beam->SetMobility(EComponentMobility::Movable);
  Beam->SetRelativeLocation(FVector(100.f*rb::FleetSpecs[rb::Selected].nose,I?60:-60,94));
  Beam->SetRelativeRotation(FRotator(-6,I?4:-4,0));
  Beam->SetLightColor(FLinearColor(1.f,.80f,.56f));
  Beam->SetIntensity(26000.f);
  Beam->SetAttenuationRadius(4700.f);
  Beam->SetInnerConeAngle(15.f);Beam->SetOuterConeAngle(28.f);
  Beam->SetCastShadows(false);Beam->RegisterComponent();
  Headlights.Add(Beam);
 }
 if(ASkyLight* Sky=W->SpawnActor<ASkyLight>()){
  Sky->GetLightComponent()->SetMobility(EComponentMobility::Movable);
  Sky->GetLightComponent()->SetIntensity(rb::Region==1?1.29f:rb::Region==3?1.57f:1.35f);
  Sky->GetLightComponent()->RecaptureSky();
 }
}
void ATrailRig::StreamWorld(float X,float Y)
{
 const int32 Key=FMath::FloorToInt((X+1536.f)/128.f)+40*FMath::FloorToInt((Y+2048.f)/128.f);
 if(Key==LastTile)return;
 LastTile=Key;
 TArray<int32> Required;
 for(int32 J=-2;J<=2;++J)for(int32 I=-2;I<=2;++I){
  if(FMath::Abs(I)+FMath::Abs(J)<=3)Required.Add(Key+40*J+I);
 }
 for(int32 K=0;K<TileIDs.Num();++K)if(!Required.Contains(TileIDs[K]))TileIDs[K]=-1;
 for(int32 ID:Required){
  if(TileIDs.Contains(ID))continue;
  int32 SlotID=TileIDs.IndexOfByKey(-1);
  if(SlotID==INDEX_NONE){SlotID=TileIDs.Add(ID);Tiles.Add(NewMesh());}
  TileIDs[SlotID]=ID;
  TrailRuntime::Batch Data;
  rb::Builder<TrailRuntime::Batch> Builder{Data};
  Builder.sector(ID);
  Data.Apply(Tiles[SlotID].Get(),Palette);
 }
}
void ATrailRig::UpdateLand(float X)
{
 constexpr int32 Width=rb::detail::Width;
 constexpr int32 Radius=rb::detail::Radius;
 const int32 Center=FMath::FloorToInt(X/Width);
 if(Center==LandCenter)return;
 for(int32 Id=-100/Width;Id<1300/Width;Id++){
  const bool Close=FMath::Abs(Id-Center)<=Radius;
  const int32 Index=Id+100/Width;
  if(!LandStrips.IsValidIndex(Index))LandStrips.Add(NewMesh());
  else if(Close==(FMath::Abs(Id-LandCenter)<=Radius))continue;
  TrailRuntime::Batch SectionData;
  rb::Builder<TrailRuntime::Batch> Builder{SectionData};
  rb::detail::Surface<decltype(Builder)> Strip{Builder,Close,Id};
  const int32 ChunkIndex=FMath::FloorToInt(float(Id*Width)/100.f);
  rb::pine::land(Strip,ChunkIndex,Id*Width-ChunkIndex*100,Width);
  SectionData.Apply(LandStrips[Index],Palette);
 }
 LandCenter=Center;
}

// A camera-local 5 cm texture reconstructed from saved 120 Hz stamps.
// R stores rut depth in 34 cm units, G displaced shoulder, B wet contact.
void ATrailRig::RefreshTracks()
{
 const auto& S=Drive->s;
 if(BendingPlants){
  BendingPlants->SetVectorParameterValue(TEXT("Car"),FLinearColor(S.x,S.y,rb::FleetSpecs[rb::Selected].nose));
  BendingPlants->SetVectorParameterValue(TEXT("Heading"),FLinearColor(rb::cosr(S.yaw),rb::sinr(S.yaw),rb::HalfTrack+.16f));
 }
 if(GroundCover){
  GroundCover->SetVectorParameterValue(TEXT("Car"),FLinearColor(S.x,S.y,rb::FleetSpecs[rb::Selected].nose));
  GroundCover->SetVectorParameterValue(TEXT("Heading"),FLinearColor(rb::cosr(S.yaw),rb::sinr(S.yaw),rb::HalfTrack+.16f));
 }
 if(!Tracks || (S.elapsed>=LastStamp && S.elapsed-LastStamp<.075f && ReviewIndex<0))return;
 const bool Forward=S.elapsed>=LastStamp;
 LastStamp=S.elapsed;
 constexpr int32 W=1024,H=512;
 const float X=FMath::GridSnap(S.x,4.f),Y=FMath::GridSnap(S.y,4.f);
 const float Latest=S.rutCount?S.ruts[(S.rutNext+rb::RutCells-1)%rb::RutCells].depth:0.f;
 uint32 Grooves=0;
 if(S.rutCount)FMemory::Memcpy(&Grooves,S.groove[(S.rutNext+rb::RutCells-1)%rb::RutCells],sizeof(Grooves));
 if(Grooves==StampGrooves && Forward && ReviewIndex<0 && StampNext==S.rutNext && StampCount==S.rutCount &&
    Latest==StampDepth && (!S.rutCount || (StampX==X && StampY==Y)))return;
 StampGrooves=Grooves;StampX=X;StampY=Y;StampDepth=Latest;StampNext=S.rutNext;StampCount=S.rutCount;
 auto* Data=static_cast<FColor*>(FMemory::MallocZeroed(W*H*sizeof(FColor)));
 auto Stamp=[&](float Px,float Py,float Yaw,float Depth){
  if(rb::absr(Px-X)>26 || rb::absr(Py-Y)>13.3f)return;
  const float C=rb::cosr(Yaw),D=rb::sinr(Yaw);
  const float U=(Px-X)*20+W/2-.5f,V=(Py-Y)*20+H/2-.5f;
  for(int32 J=FMath::Max(0,int32(V)-9);J<=FMath::Min(H-1,int32(V)+9);J++)
   for(int32 I=FMath::Max(0,int32(U)-9);I<=FMath::Min(W-1,int32(U)+9);I++){
    const float A=(I-U)*C+(J-V)*D,B=rb::absr((J-V)*C-(I-U)*D);
    const float Edge=rb::pine::bell(A,3.9f,5.7f);
    const float Core=Edge*rb::pine::bell(B,2.1f,4.0f);
    FColor& T=Data[J*W+I];
    T.R=FMath::Max(T.R,uint8(FMath::Min(255.f,750.f*Depth*Core)));
    T.G=FMath::Max(T.G,uint8(Edge*rb::pine::bell(B-4.6f,.3f,1.75f)*FMath::Min(255.f,1900.f*Depth)));
    T.B=FMath::Max(T.B,uint8(Core*230));
   }
 };
 for(int32 J=0;J<S.rutCount;J++){
  const auto& R=S.ruts[J];
  if(rb::absr(R.x-X)>29 || rb::absr(R.y-Y)>17)continue;
  for(int32 I=0;I<4;I++){
   const auto Offset=rb::rotate({rb::axisX(I),rb::axisY(I),0},R.yaw,0,0);
   const float Px=R.x+Offset.x,Py=R.y+Offset.y;
   const float Mud=rb::mud(Px,Py);
   if(Mud>.04f)Stamp(Px,Py,R.yaw,rb::minr(Drive->grooveDepth(J,I),.34f*Mud));
  }
 }
 for(auto& M:Soil)M->SetVectorParameterValue(TEXT("Center"),FLinearColor(X-500.f,Y,0));
 auto* Rect=new FUpdateTextureRegion2D(0,0,0,0,W,H);
 Tracks->UpdateTextureRegions(0,1,Rect,W*4,4,reinterpret_cast<uint8*>(Data),
  [](uint8* Bytes,const FUpdateTextureRegion2D* Area){FMemory::Free(Bytes);delete Area;});
}

// Original non-musical impact transient. No imported recordings.
static void PlaySurfaceHit(ATrailRig* Rig,const rb::Drive& Drive)
{
 const float Force=FMath::Clamp(Drive.shock,.10f,1.f);
 if(auto* PC=Cast<APlayerController>(Rig->GetController()))
  PC->PlayDynamicForceFeedback(Force,.17f,true,true,true,true);
 if(FParse::Param(FCommandLine::Get(),TEXT("nosound")))return;
 auto* Wave=NewObject<USoundWaveProcedural>(Rig);
 constexpr int Rate=24000;
 Wave->NumChannels=1;Wave->SetSampleRate(uint32(Rate));Wave->bLooping=false;
 Wave->Duration=.25f;
 TArray<int16> Samples;Samples.SetNumUninitialized(Rate/4);
 const float Hz=rb::impact::specs[Drive.lastMaterial].hz;
 const bool Ring=Drive.lastMaterial==rb::impact::Steel;
 for(int32 I=0;I<Samples.Num();I++){
  const float T=float(I)/Rate;
  const float Noise=2*rb::pine::unit(rb::pine::hash(I+1u))-1;
  const float Body=FMath::Sin(6.283185f*Hz*T)*FMath::Exp(-31*T);
  const float Edge=Ring?FMath::Sin(6.283185f*Hz*4.73f*T)*FMath::Exp(-19*T):0.f;
  Samples[I]=int16(12500*Body+15000*Noise*FMath::Exp(-65*T)+4500*Edge);
 }
 Wave->QueueAudio(reinterpret_cast<const uint8*>(Samples.GetData()),Samples.Num()*sizeof(int16));
 if(auto* Component=UGameplayStatics::SpawnSound2D(Rig,Wave,Force))Component->StopDelayed(.26f);
}
void ATrailRig::Refresh()
{
 const auto& S=Drive->s;
 if(LastImpact!=Drive->impactSerial){
  LastImpact=Drive->impactSerial;
  PlaySurfaceHit(this,*Drive);
  Rebuild=1;
 }
 if(Tracks || GroundCover || BendingPlants)RefreshTracks();
 if(Exploration)StreamWorld(S.x,S.y);
 else if(TrailRuntime::BlackpineDetail())UpdateLand(S.x);
 for(auto& M:DirtMaterials)if(M){
  M->SetScalarParameterValue(TEXT("Mud"),S.grime);
  M->SetScalarParameterValue(TEXT("Wet"),S.wetness);
  M->SetScalarParameterValue(TEXT("Dust"),S.dust);
 }
 const bool bLamps=Headlights[0]->IsVisible();
 if(DirtMaterials[3])DirtMaterials[3]->SetScalarParameterValue(TEXT("Power"),(bLamps?.55f:0.f)+S.stopLight*4.5f);
 if(DirtMaterials[4])DirtMaterials[4]->SetScalarParameterValue(TEXT("Power"),
  bLamps && Drive->shock<.4f ? 3.f*(1-.75f*S.frameLoss):0.f);
 const FVector Location=TrailRuntime::WorldPos({S.x,S.y,S.z});
 const FQuat Body=FRotator(S.pitch/rb::deg,S.yaw/rb::deg,-S.roll/rb::deg).Quaternion();
 SetActorLocation(Location);
 Parts[0]->SetWorldLocationAndRotation(Location,Body);
 auto RGB=[](FVector V){return FLinearColor(float(V.X),float(V.Y),float(V.Z));};
 if(TireMats.Num()){
  // Coverage grows fastest on clean lower panels, then saturates. Water
  // already removes the same saved film in the fixed-step integrator.
  DirtMaterials[0]->SetScalarParameterValue(TEXT("Mud"),S.grime*(1.85f-.85f*S.grime));
  DirtMaterials[0]->SetVectorParameterValue(TEXT("OriginCm"),RGB(Location));
  DirtMaterials[0]->SetVectorParameterValue(TEXT("ForwardDir"),RGB(Body.GetForwardVector()));
  DirtMaterials[0]->SetVectorParameterValue(TEXT("RightDir"),RGB(Body.GetRightVector()));
 }
 const float SprayDt=S.elapsed-LastSpray;
 if(LastSpray<0 || SprayDt<0 || SprayDt>.15f){
  Drops.Reset();
  for(float& Fraction:Emission)Fraction=0;
 }
 LastSpray=S.elapsed;
 const float Step=FMath::Clamp(SprayDt,0.f,.05f);
 for(int K=Drops.Num()-1;K>=0;--K){
  auto& Drop=Drops[K];
  Drop.Age+=Step;
  Drop.P+=Drop.V*Step;
  Drop.P.Z-=4.905f*Step*Step;
  Drop.V.Z-=9.81f*Step;
  if(Drop.Age>.74f || Drop.P.Z<rb::ground(Drop.P.X,Drop.P.Y))
   Drops.RemoveAtSwap(K,1,EAllowShrinking::No);
 }
 for(int32 I=0;I<4;I++){
  const float Flex=TireMats.Num()?rb::tireFlex(S.loads[I]):0;
  const FVector Center=Location+Body.RotateVector(TrailRuntime::WorldPos({rb::axisX(I),rb::axisY(I),S.wheelZ[I]-Flex}));
  if(FordMaterial){
   static const FName Hubs[]={TEXT("Hub0"),TEXT("Hub1"),TEXT("Hub2"),TEXT("Hub3")};
   const float HubX=float(Center.X*.01),HubY=float(Center.Y*.01);
   const float Submerged=FMath::Clamp(rb::water(HubX,HubY)*7.f,0.f,1.f);
   FordMaterial->SetVectorParameterValue(Hubs[I],FLinearColor(HubX-500.f,HubY,Submerged));
   if(I==0){
    const float Sign=S.speed<0?-1.f:1.f;
    FordMaterial->SetVectorParameterValue(TEXT("Motion"),FLinearColor(Sign*rb::cosr(S.yaw),Sign*rb::sinr(S.yaw),S.speed));
    FordMaterial->SetScalarParameterValue(TEXT("DrivePower"),FMath::Min(1.f,FMath::Abs(S.speed)*.16f+S.slip*.45f));
   }
  }
  const FQuat Carrier=Body*FQuat(FVector::UpVector,rb::wheelSteer(S,I));
  if(TireMats.Num()){
   auto* M=TireMats[I].Get();
   M->SetScalarParameterValue(TEXT("Compression"),Flex*100);
   M->SetVectorParameterValue(TEXT("Hub"),RGB(Center));
   M->SetVectorParameterValue(TEXT("WheelUp"),RGB(Carrier.GetUpVector()));
   M->SetVectorParameterValue(TEXT("Axle"),RGB(Carrier.GetRightVector()));
   M->SetScalarParameterValue(TEXT("Mud"),FMath::Min(1.f,S.grime+3*S.cut[I]));
   M->SetScalarParameterValue(TEXT("Wet"),S.wetness);
   M->SetScalarParameterValue(TEXT("Dust"),S.dust);
  }
  if(Drive->wheelModel() && S.soft>.12f && S.ford<=.02f && S.loads[I]>0){
   const auto& Tire=Drive->dash.tire[I];
   const float Spin=S.speed+Tire.slip;
   const float Power=FMath::Clamp((FMath::Abs(Spin)*.12f+FMath::Abs(Tire.slip)*.27f)*S.soft,0.f,1.f);
   const float Sign=Spin<0?-1.f:1.f,Side=I%2?1.f:-1.f;
   Emission[I]+=Step*Power*(36+95*FMath::Min(.34f,S.cut[I]));
   while(Emission[I]>=1){
    Emission[I]-=1;
    if(Drops.Num()>=112 || Power<=.01f)continue;
    FVector3f P(Center*.01+Carrier.RotateVector(FVector(-Sign*.26,Side*.155,-.24)));
    const float Floor=rb::ground(P.X,P.Y);
    if(rb::mud(P.X,P.Y)<.12f)continue;
    P.Z=FMath::Max(P.Z,Floor+.025f);
    const float Speed=FMath::Abs(Spin);
    const float Up=SprayRandom.FRandRange(1.4f,4.8f)*FMath::Sqrt(Power);
    const FVector Local(-Sign*(Speed*.74f+Power*SprayRandom.FRandRange(1,3)),Side*SprayRandom.FRandRange(-.38f,1.9f),Up);
    const FVector3f Velocity(Body.GetForwardVector()*S.speed+Carrier.RotateVector(Local));
    Drops.Add(FMudDrop{P,Velocity,0,float(SprayRandom.FRandRange(.004f,.020f))*(.5f+Power*.6f)});
   }
  }
  Parts[I+1]->SetWorldLocationAndRotation(Center,Carrier*FQuat(FVector::RightVector,S.rotation[I]));
  Parts[I+5]->SetWorldLocationAndRotation(Center,Carrier);
 }
 Parts[16]->SetWorldLocationAndRotation(Location,Body);
 Parts[16]->SetVisibility(S.stage==1&&!rb::articulated());
 if(rb::Selected==10) Parts[16]->SetWorldLocation(Location+Body.RotateVector(FVector(0,0,-34.7)));
 if(rb::articulated()){
  const rb::Pose T=rb::semitrailer(S);
  const FQuat Swing=FRotator(T.pitch/rb::deg,T.yaw/rb::deg,-T.roll/rb::deg).Quaternion();
  Parts[9]->SetWorldLocationAndRotation(TrailRuntime::WorldPos(T.point),Swing);
  for(int32 J=0;J<6;++J){
   Parts[10+J]->SetWorldLocationAndRotation(TrailRuntime::WorldPos(rb::trailerHub(T,J)),Swing*FQuat(FVector::RightVector,S.rotation[2+J%2]));
  }
 }
 if(Drops.Num() || Drive->shock>0 || rb::absr(S.boxVX)+rb::absr(S.boxVY)>.1f || Rebuild>.085f || S.anchor>=0 || S.ford>.02f || S.soft>.12f){
  TrailRuntime::Batch Cable;rb::Builder<TrailRuntime::Batch> G{Cable};
  G.dynamic(*Drive,TrailRuntime::BlackpineDetail(),Tracks!=nullptr,Drive->wheelModel());
  G.layer=rb::Rut;
  for(const auto& Drop:Drops){
   const rb::Vec P{Drop.P.X,Drop.P.Y,Drop.P.Z};
   const auto U=Drop.V.GetSafeNormal();
   const rb::Vec D=rb::Vec{U.X,U.Y,U.Z}*Drop.Radius;
   const float Stretch=FMath::Clamp(Drop.V.Size()*.49f,1.1f,3.7f);
   const unsigned Color=Drop.Radius>.016f?0x52321c:0x704a2e;
   G.tube(P,P-D*Stretch,Drop.Radius*.83f,0,Color,6);
   G.tube(P,P+D*.72f,Drop.Radius*.83f,0,Color,6);
  }
  Cable.Apply(Lines,Palette,TrailRuntime::BlackpineDetail()?Paint.Get():nullptr);
  Rebuild=0;
 }
 const FVector Shake=FVector(0,4*rb::sinr(91*S.elapsed),7*rb::cosr(74*S.elapsed))*Drive->shock;
 const FVector Eye=Shake+TrailRuntime::WorldPos(rb::eye(S,Orbit+(rb::articulated()?.17f:0.f),Distance+(rb::articulated()?11.1f:0.f),1.28f+(.24f+Tilt)*Distance+(rb::articulated()?3.25f:0.f)));
 const FVector Aim=GetActorLocation()+FVector((rb::articulated()?-350:75)*rb::cosr(S.yaw),(rb::articulated()?-350:75)*rb::sinr(S.yaw),rb::articulated()?178:119);
 Follow->SetWorldLocationAndRotation(Eye,(Aim-Eye).Rotation());
}
void ATrailRig::BeginPlay()
{
 Super::BeginPlay();
 int32 FleetIndex=0;
 FParse::Value(FCommandLine::Get(),TEXT("Fleet="),FleetIndex);
 rb::selectVehicle(FleetIndex);
 int32 MapIndex=0;
 FParse::Value(FCommandLine::Get(),TEXT("TerrainID="),MapIndex);
 rb::setRegion(MapIndex);
 if(FParse::Param(FCommandLine::Get(),TEXT("Explore"))){
  Exploration=new FRidgeTerrainData();
  if(!Exploration->Open(rb::Region)){
   delete Exploration;Exploration=nullptr;
   UE_LOG(LogTemp,Error,TEXT("Ridgebound terrain data unavailable. Starting delivery instead."));
  }
 }
#if !UE_BUILD_SHIPPING
 bTelemetry=FParse::Param(FCommandLine::Get(),TEXT("TireDebug"));
#endif
 Drive=new rb::Drive();Drive->begin();
 int32 Recent=1;
 GConfig->GetInt(*TrailFleet::Settings(),TEXT("Slot"),Recent,GGameUserSettingsIni);
 Scene();
#if WITH_EDITOR
 if(!Exploration && FleetIndex==8 && FParse::Param(FCommandLine::Get(),TEXT("HabitatReview"))){
  ReviewIndex=0;
  Drive->act(rb::Interact);
  return;
 }
#endif
 Load(FMath::Clamp(Recent,1,5),true);Refresh();
}
void ATrailRig::Status(const FString& Value){Message=Value;MessageSeconds=3;}
bool ATrailRig::Load(int32 Index,bool bInitialize)
{
 using namespace TrailRuntime;
 if(bWriting){Status(TEXT("Saving..."));return false;}
 rb::Record A,B;
 const bool HasA=Read(SlotName(Index,0),A),HasB=Read(SlotName(Index,1),B);
 if(!HasA && !HasB && !bInitialize){Status(TEXT("No valid save in this slot"));return false;}
 Slot=Index;
 if(HasA || HasB){
  const rb::Record& Best=(HasA && (!HasB || A.serial>B.serial))?A:B;
  Drive->begin();Drive->restore(Best.data);Generation=int32(Best.serial);
  Status(TEXT("Trail restored  /  Brake on"));
 }else{
  Drive->begin();Generation=0;MessageSeconds=0;
 }
 LastStamp=-1;StampNext=-1;
 bExercise=false;SaveClock=0;Accum=0;Rebuild=1;
 return true;
}
void ATrailRig::Save(bool bFinal)
{
 if(!Drive || bExercise)return;
 if(bWriting && !bFinal){bQueued=true;return;}
 if(!rb::validState(Drive->s)){Status(TEXT("Invalid state  /  Save kept"));return;}
 rb::Record R;
 // If exiting with a write pending, close into the opposite generation.
 const int32 Next=Generation+(bWriting?2:1);
 R.capture(*Drive,unsigned(Next));
 auto* Data=CastChecked<UTrailSlot>(UGameplayStatics::CreateSaveGameObject(UTrailSlot::StaticClass()));
 Data->Bytes.SetNumUninitialized(int32(sizeof(R)));FMemory::Memcpy(Data->Bytes.GetData(),&R,sizeof(R));
 const FString Key=TrailRuntime::SlotName(Slot,Next);
 Drive->saveDue=false;SaveClock=0;
 if(bFinal){
  if(!UGameplayStatics::SaveGameToSlot(Data,Key,0))UE_LOG(LogTemp,Error,TEXT("Blackpine: failed closing %s"),*Key);
  return;
 }
 Pending=Data;bWriting=true;
 FAsyncSaveGameToSlotDelegate OnWrite;
 OnWrite.BindUObject(this,&ATrailRig::Written);
 UGameplayStatics::AsyncSaveGameToSlot(Pending,Key,0,OnWrite);
}
void ATrailRig::Written(const FString& Name,int32 UserIndex,bool bSuccess)
{
 bWriting=false;Pending=nullptr;
 if(!Drive)return;
 rb::Record File;
 if(bSuccess && TrailRuntime::Read(Name,File) && File.serial==unsigned(Generation+1)){
  Generation++;Status(TEXT("Saved and verified"));
 }else Status(TEXT("Write failed  /  Previous save retained"));
 if(bQueued){bQueued=false;Save();}
}
void ATrailRig::SwitchSlot()
{
 if(bWriting){Status(TEXT("Saving..."));return;}
 if(!bExercise){
  Save(true);rb::Record Check;
  if(!TrailRuntime::Read(TrailRuntime::SlotName(Slot,Generation+1),Check) || Check.serial!=unsigned(Generation+1)){
   Status(TEXT("Cannot switch  /  Save failed"));return;
  }
 }
 if(Load(Slot%5+1,true)){
  GConfig->SetInt(*TrailFleet::Settings(),TEXT("Slot"),Slot,GGameUserSettingsIni);
  GConfig->Flush(false,GGameUserSettingsIni);
 }
}
void ATrailRig::SetupPlayerInputComponent(UInputComponent* Input)
{
 Super::SetupPlayerInputComponent(Input);
 Input->BindAxisKey(EKeys::MouseX);
 Input->BindAxisKey(EKeys::MouseY);
 bInputReady=false;
}
void ATrailRig::ReadControls(APlayerController* P,float Seconds)
{
 auto Held=[P](FKey K){return P->IsInputKeyDown(K);};
 auto Tap=[P](FKey K){return P->WasInputKeyJustPressed(K);};
 auto Axis=[P](FKey K){return P->GetInputAnalogKeyState(K);};
 const bool Toggle=Tap(EKeys::P)||Tap(EKeys::Gamepad_Special_Right);
 if(Toggle)bStopped=!bStopped;
 if(!bInputReady || Toggle || (!bStopped && Tap(EKeys::LeftMouseButton))){
  if(bStopped)P->SetInputMode(FInputModeGameAndUI());
  else P->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
  P->SetShowMouseCursor(bStopped);
  bInputReady=true;
 }
 if(!Held(EKeys::BackSpace))ResetHeld=0;
 if(bStopped && !bExercise && !bWriting && Held(EKeys::BackSpace) && ResetHeld<2){
  ResetHeld+=Seconds;
  Status(FString::Printf(TEXT("Hold to restart this slot   %d%%"),FMath::Min(100,int32(ResetHeld*50))));
  if(ResetHeld>=2){Drive->begin();Rebuild=1;Save();Status(TEXT("New journey"));}
 }
 if(Tap(EKeys::F5))Save();
 if(Tap(EKeys::F9))Load(Slot,false);
 if(Tap(EKeys::F6))SwitchSlot();
#if !UE_BUILD_SHIPPING
 if(!Exploration && Drive->solids() && Tap(EKeys::F4) && !bWriting && bS5Loaded){
  if(bExercise)Load(Slot,true);
  else {
   Save();bExercise=true;Drive->begin();Drive->place(12.25f,0);
   Drive->s.y=4.4f;Drive->s.yaw=0;Drive->contacts(true);Rebuild=1;Accum=0;
   Status(TEXT("Steel barrier ahead   /   W  Drive    F4  Exit"));
  }
 }
 if(Tap(EKeys::F3))bTelemetry=!bTelemetry;
 if(!Exploration && rb::Region==0 && Drive->wheelModel() && Tap(EKeys::F7) && !bWriting && bS5Loaded){
  if(bExercise)Load(Slot,true);
  else {
   Save();bExercise=true;Drive->begin();Drive->act(rb::Interact);
   Drive->place(495,1);Drive->s.driveMode=0;
   Accum=0;LastStamp=-1;StampNext=-1;Rebuild=1;
  }
 }
#endif
 if(!Exploration && Tap(EKeys::F8) && !bWriting){
  if(bExercise)Load(Slot,true);
  else {Save();bExercise=true;Drive->act(rb::Drill);}
 }
 if(bStopped || !bS5Loaded)return;
 if(Tap(EKeys::E)||Tap(EKeys::Gamepad_FaceButton_Bottom))Drive->act(rb::Interact);
 if(Tap(EKeys::F)||Tap(EKeys::Gamepad_FaceButton_Left))Drive->act(rb::Hook);
 if(Tap(EKeys::C)||Tap(EKeys::Gamepad_DPad_Right))Drive->act(rb::NextAnchor);
 if(Tap(EKeys::L)||Tap(EKeys::Gamepad_FaceButton_Top))Drive->act(rb::LowGear);
 if(Tap(EKeys::H)||Tap(EKeys::Gamepad_DPad_Down))Drive->act(rb::Handbrake);
 if(Tap(EKeys::N))Drive->act(rb::Neutral);
 if(Tap(EKeys::T))Drive->act(rb::Repair);
 if(Tap(EKeys::J))Drive->act(rb::CycleDrive);
 if(Tap(EKeys::R)||Tap(EKeys::Gamepad_DPad_Up))Drive->act(rb::Recover);
 if(Tap(EKeys::B)||Tap(EKeys::Gamepad_DPad_Left)){
  for(auto& Lamp:Headlights)Lamp->SetVisibility(!Lamp->IsVisible());
 }
 if(Tap(EKeys::V)||Tap(EKeys::Gamepad_RightThumbstick))Zoom=Zoom<8?9.8f:6.45f;
 if(Tap(EKeys::MouseScrollUp))Zoom=FMath::Max(4.2f,Zoom-.65f);
 if(Tap(EKeys::MouseScrollDown))Zoom=FMath::Min(13.f,Zoom+.65f);
 // Mouse deltas are device counts. Apply sensitivity once, independent of frame time.
 const float DX=P->PlayerInput?P->PlayerInput->GetRawKeyValue(EKeys::MouseX):0;
 const float DY=P->PlayerInput?P->PlayerInput->GetRawKeyValue(EKeys::MouseY):0;
 auto Stick=[&](FKey K){const float V=Axis(K);return FMath::Abs(V)>.15f?V:0.f;};
 TargetOrbit=rb::wrap(TargetOrbit+DX*.004f+Stick(EKeys::Gamepad_RightX)*Seconds*2);
 TargetTilt=FMath::Clamp(TargetTilt-DY*.003f-Stick(EKeys::Gamepad_RightY)*Seconds,-.28f,1.35f);
 if(Tap(EKeys::MiddleMouseButton)){TargetOrbit=TargetTilt=0;Zoom=6.45f;}
 const float Ease=1.f-FMath::Exp(-22.f*Seconds);
 Orbit=rb::wrap(Orbit+Ease*rb::wrap(TargetOrbit-Orbit));
 Tilt+=Ease*(TargetTilt-Tilt);
 Distance+=Ease*(Zoom-Distance);
 const bool Crawl=Drive->wheelModel() && (Held(EKeys::LeftShift)||Held(EKeys::RightShift));
 const float Gas=(Held(EKeys::W)||Held(EKeys::Up)?(Crawl?.33f:1.f):0.f)
    -(Held(EKeys::S)||Held(EKeys::Down)?(Crawl?.115f:1.f):0.f)
    +Axis(EKeys::Gamepad_RightTriggerAxis)-Axis(EKeys::Gamepad_LeftTriggerAxis);
 const float Wheel=Axis(EKeys::Gamepad_LeftX);
 const float Steering=(Held(EKeys::D)||Held(EKeys::Right)?1.f:0.f)-(Held(EKeys::A)||Held(EKeys::Left)?1.f:0.f)
    +(FMath::Abs(Wheel)>.14f?Wheel:0.f);
 const float Brake=Held(EKeys::SpaceBar)||Held(EKeys::Gamepad_FaceButton_Right)?1.f:0.f;
 const float Reel=Held(EKeys::Q)||Held(EKeys::Gamepad_RightShoulder)?1.f:
    (Held(EKeys::Z)||Held(EKeys::Gamepad_LeftShoulder)?-1.f:0.f);
 Accum+=Seconds;
 while(Accum>=rb::dt){Drive->step(rb::clampr(Gas,-1,1),Steering,Brake,Reel);Accum-=rb::dt;}
}
// Replay the driving inputs in Tests/scenery.py in an isolated, unsaved session.
void ATrailRig::ReviewFrameTick()
{
#if WITH_EDITOR
 if(FParse::Param(FCommandLine::Get(),TEXT("TireReview"))){
  const int Frame=ReviewFrame++;
  if(Frame==302){
   Drive->begin();Drive->act(rb::Interact);Drive->place(125,1);
   Rebuild=1;
  }
  if(Frame==0){
   Drive->place(495,1);
   Drive->s.driveMode=2;
   Rebuild=1;
  }
  for(int I=0;I<2;I++)Drive->step(Frame<60 || Frame>=302?0:1,0,0,0);
  Refresh();
  const auto& S=Drive->s;
  const FVector Hub=Parts[3]->GetComponentLocation();
  const FQuat Heading=FRotator(0,S.yaw/rb::deg,0).Quaternion();
  const FVector View=Hub+Heading.RotateVector(FVector(-175,-233,65));
  const FVector Target=Hub+Heading.RotateVector(FVector(35,0,19));
  if(Frame>=302){
   const FVector CloseView=Hub+Heading.RotateVector(FVector(-83,-111,-9));
   Follow->SetWorldLocationAndRotation(CloseView,(Hub-CloseView).Rotation());
  }else Follow->SetWorldLocationAndRotation(View,(Target-View).Rotation());
  if(Frame==50 || Frame==122 || Frame==276 || Frame==380){
   UE_LOG(LogTemp,Display,TEXT("TireReview %d count=%d drops=%d load=%.1f flex=%.4f depth=%.4f mud=%.4f"),Frame,TireMats.Num(),Drops.Num(),S.loads[2],rb::tireFlex(S.loads[2]),S.cut[2],S.grime);
   if(TireMats.Num()!=4 || (Frame==276 && (!Drops.Num() || S.grime<=0))){
    UE_LOG(LogTemp,Error,TEXT("TireReview failed"));FPlatformMisc::RequestExitWithStatus(false,1);return;
   }
   const FString Dir=FPaths::ProjectSavedDir()/TEXT("TireFinal");
   IFileManager::Get().MakeDirectory(*Dir,true);
   FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("Frame%d.png"),Frame),false,false);
  }
  if(Frame>397 && !FScreenshotRequest::IsScreenshotRequested())FPlatformMisc::RequestExit(false);
  return;
 }
 if(FParse::Param(FCommandLine::Get(),TEXT("CameraCheck"))){
  auto* PC=Cast<APlayerController>(GetController());
  if(!PC){FPlatformMisc::RequestExitWithStatus(false,1);return;}
  const int32 Frame=ReviewFrame++;
  auto Send=[&](FKey K,EInputEvent Event,float Amount){
   PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Event,Amount,1));
  };
  ReadControls(PC,1.f/60);
  Refresh();
  if(Frame==30){
   Send(EKeys::MouseX,IE_Axis,215);
   Send(EKeys::MouseY,IE_Axis,-120);
   Send(EKeys::MouseScrollUp,IE_Pressed,1);
  }
  if(Frame==31)Send(EKeys::MouseScrollUp,IE_Released,0);
  if(Frame==84)Send(EKeys::Tab,IE_Pressed,1);
  if(Frame==108){
   Send(EKeys::Tab,IE_Released,0);
   Send(EKeys::MiddleMouseButton,IE_Pressed,1);
  }
  if(Frame==109)Send(EKeys::MiddleMouseButton,IE_Released,0);
  if(Frame==76 || Frame==98 || Frame==154){
   UE_LOG(LogTemp,Display,TEXT("CameraCheck %d yaw=%.4f tilt=%.4f distance=%.4f"),Frame,Orbit,Tilt,Distance);
   const bool Ok=Frame==154?(FMath::Abs(Orbit)+FMath::Abs(Tilt)+FMath::Abs(Distance-6.45f)<.01f):
    (FMath::Abs(Orbit-.86f)<.01f && FMath::Abs(Tilt-.36f)<.01f && FMath::Abs(Distance-5.8f)<.01f && (Frame!=98 || PC->IsInputKeyDown(EKeys::Tab)));
   if(!Ok){UE_LOG(LogTemp,Error,TEXT("CameraCheck failed"));FPlatformMisc::RequestExitWithStatus(false,1);return;}
   const FString Dir=FPaths::ProjectSavedDir()/TEXT("CameraCheck");
   IFileManager::Get().MakeDirectory(*Dir,true);
   FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("Frame%d.png"),Frame),true,false);
  }
  if(Frame>170 && !FScreenshotRequest::IsScreenshotRequested())FPlatformMisc::RequestExit(false);
  return;
 }
#endif
 if(FParse::Param(FCommandLine::Get(),TEXT("ImpactReview"))){
  if(ReviewFrame==0){
   Drive->begin();Drive->place(12.25f,0);Drive->s.y=4.4f;Drive->s.yaw=0;Drive->contacts(true);
   if(Drive->query({},0).part>=0){
    UE_LOG(LogTemp,Error,TEXT("P3 occupied spawn"));FPlatformMisc::RequestExitWithStatus(false,1);return;
   }
   Drive->step(0,0,0,0);
   bExercise=true;Rebuild=1;Refresh();
  }
  if(ReviewFrame==110){
   for(int I=0;I<600 && !Drive->impactSerial;I++)Drive->step(1,0,0,0);
   if(!Drive->impactSerial || Drive->lastMaterial!=rb::impact::Steel || Drive->s.frameLoss<=0){
    UE_LOG(LogTemp,Error,TEXT("P3 impact missed"));FPlatformMisc::RequestExitWithStatus(false,1);return;
   }
   UE_LOG(LogTemp,Display,TEXT("P3 steel x=%.5f after=%.5f frame=%.5f axle=%.5f engine=%.5f"),
    Drive->s.x,Drive->s.speed,Drive->s.frameLoss,Drive->s.axleLoss,Drive->s.engineLoss);
   Refresh();
  }
  if(ReviewFrame==0 || ReviewFrame==110){
   const float Z=rb::ground(16,0);
   const FVector View=TrailRuntime::WorldPos({20.8f,-7.6f,Z+6.5f});
   const FVector Focus=TrailRuntime::WorldPos({18.3f,4.4f,Z+1.f});
   Follow->SetWorldLocationAndRotation(View,(Focus-View).Rotation());
  }
  if(ReviewFrame==90 || ReviewFrame==145){
   const FString Output=FPaths::ProjectSavedDir()/TEXT("P3Clear");
   IFileManager::Get().MakeDirectory(*Output,true);
   FScreenshotRequest::RequestScreenshot(Output/(ReviewFrame==90?TEXT("Before.png"):TEXT("Impact.png")),true,false);
  }
  if(++ReviewFrame>160 && !FScreenshotRequest::IsScreenshotRequested())FPlatformMisc::RequestExit(false);
  return;
 }
 static constexpr int Stops[4][3]={{192,472,495},{230,458,0},{208,464,0},{134,472,0}};
 static constexpr int DetailStops[]={192,192,192,192,192,472,472,495};
 static constexpr const TCHAR* Names[]={TEXT("Ground"),TEXT("Leaf"),TEXT("Rock"),TEXT("Cliff"),TEXT("Sky"),TEXT("Shore"),TEXT("Ford"),TEXT("Ruts")};
 const bool Close=rb::Region==0 && FParse::Param(FCommandLine::Get(),TEXT("HabitatClose"));
 if(Close?ReviewIndex>=8:(ReviewIndex>=3 || !Stops[rb::Region][ReviewIndex])){
  FPlatformMisc::RequestExit(false);return;
 }
 const int Stop=Close?DetailStops[ReviewIndex]:Stops[rb::Region][ReviewIndex];
 const auto& S=Drive->s;
 if(ReviewFrame==0){
  for(int I=0;I<18000 && S.x<Stop;I++){
   const float Look=FMath::Max(6.f,S.speed*.83f+3.f);
   const float Angle=2.7f*(FMath::Atan2(rb::road(S.x+Look)-S.y,Look)-S.yaw);
   const float Pace=S.x>305?9.f:13.f;
   const float Gas=FMath::Clamp((Pace-S.speed)*.55f,0.f,1.f);
   const float Brake=S.speed>Pace+1?1.f:0.f;
   for(int J=0;J<6;J++)Drive->step(Gas,FMath::Clamp(Angle,-1.f,1.f),Brake,0);
  }
  if(S.x<Stop){
   UE_LOG(LogTemp,Error,TEXT("Habitat review stopped at %.3f"),S.x);
   FPlatformMisc::RequestExit(false);return;
  }
  const float Delta=ReviewIndex==0?.125f:0.f;
  for(int J=0;J<int(Delta*120);J++)Drive->step(0,0,0,0);
  Rebuild=1;Refresh();
  const float Intro=1.f-.125f*1.35f;
  const float Blend=Intro*Intro*(3.f-2.f*Intro);
  const float Yaw=S.yaw-Blend*.55f;
  const float Range=6.45f-Blend*.9f;
  const float X=S.x-Range*rb::cosr(Yaw),Y=S.y-Range*rb::sinr(Yaw);
  const float Z=FMath::Max(S.z+1.34f+6.45f*.245f-Blend*1.52f,rb::ground(X,Y)+1.1f);
  Follow->SetFieldOfView(2.f*FMath::Atan(.456f*16.f/9.f)/rb::deg);
  Follow->SetWorldLocationAndRotation(FVector(X,Y,Z)*100.,FRotator(FMath::Atan2(S.z+1.17f-Z,Range+.72f)/rb::deg,Yaw/rb::deg,0));
  if(Close){
   const FVector P=GetActorLocation();
   FVector Camera,Target;
   float Lens=58;
   switch(ReviewIndex){
    case 0: Camera=P+FVector(588,234,43);Target=P+FVector(0,0,64);break;
    case 1: Camera=LeafTarget+FVector(-96,44,76);Target=LeafTarget+FVector(0,0,27);Lens=49;break;
    case 2: Camera=RockTarget+FVector(-532,-315,278);Target=RockTarget+FVector(0,0,53);break;
    case 3: Camera=FVector(14300,8560,2830);Target=FVector(13300,11200,3370);break;
    case 4: Camera=P+FVector(-110,0,289);Target=P+FVector(1690,-650,830);Lens=80;break;
    case 5: Camera=FVector(46800,-928,430);Target=FVector(47050,-1560,411);break;
    case 6: Camera=P+FVector(459,365,100);Target=P+FVector(45,0,103);break;
    default: Camera=P+FVector(-475,-146,64);Target=P+FVector(-117,-106,18);Lens=50;break;
   }
   Camera.Z=FMath::Max(Camera.Z,100.*rb::ground(float(Camera.X*.01),float(Camera.Y*.01))+15.);
   Follow->SetFieldOfView(Lens);
   Follow->SetWorldLocationAndRotation(Camera,(Target-Camera).Rotation());
  }
  UE_LOG(LogTemp,Display,TEXT("Habitat M%d-%d vehicle %.4f %.4f %.4f"),rb::Region,Stop,S.x,S.y,S.z);
 }
 if(ReviewFrame==5 && Tracks)RefreshTracks();
 if(++ReviewFrame==(Close?180:100)){
  const TCHAR* Folder=FParse::Param(FCommandLine::Get(),TEXT("HabitatBaseline"))?TEXT("Before"):TEXT("After");
  const FString Output=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Habitat2"),Close?TEXT("Close"):Folder);
  IFileManager::Get().MakeDirectory(*Output,true);
  FScreenshotRequest::RequestScreenshot(Output/(Close?FString(Names[ReviewIndex])+TEXT(".png"):FString::Printf(TEXT("M%d-%d.png"),rb::Region,Stop)),bTelemetry || FParse::Param(FCommandLine::Get(),TEXT("WheelHUD")),false);
 }
 if(ReviewFrame>(Close?190:110) && !FScreenshotRequest::IsScreenshotRequested()){ReviewFrame=0;ReviewIndex++;}
}

void ATrailRig::Tick(float DeltaSeconds)
{
 Super::Tick(DeltaSeconds);
 if(ReviewIndex>=0){ReviewFrameTick();return;}
 if(!Drive)return;
 const float Seconds=FMath::Min(DeltaSeconds,.125f);
 MessageSeconds-=Seconds;
 if(auto* PC=Cast<APlayerController>(GetController()))ReadControls(PC,Seconds);
 if(!bStopped){Rebuild+=Seconds;SaveClock+=Seconds;}
 if(!bStopped || Rebuild>=1)Refresh();
 if(!bExercise && (Drive->saveDue || SaveClock>=25.f)){
  Drive->saveDue=false;SaveClock=0;Save();
 }
}
void ATrailRig::EndPlay(const EEndPlayReason::Type Reason)
{
 if(Reason==EEndPlayReason::Quit || Reason==EEndPlayReason::EndPlayInEditor || Reason==EEndPlayReason::LevelTransition) {if(ReviewIndex<0)Save(true);}
 delete Drive;Drive=nullptr;
 delete Exploration;Exploration=nullptr;
 Super::EndPlay(Reason);
}
