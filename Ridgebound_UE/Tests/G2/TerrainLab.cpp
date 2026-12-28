// Editor-only spike copied by run.ps1. Never add these dependencies to the game.
#include "Sim/LandDetail.h"
#include "Misc/AutomationTest.h"
#include "Tests/AutomationEditorCommon.h"
#include "Engine/World.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "ProceduralMeshComponent.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeComponent.h"
#include "LandscapeHeightfieldCollisionComponent.h"
#include "LandscapeLayerInfoObject.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/Material.h"
#include "AssetCompilingManager.h"
#include "RenderingThread.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace G2 {
constexpr int X0=414,Y0=-63,N=127;
struct Mesh {
 int layer=-1;
 TArray<FVector> Points[2];
 TArray<int32> Faces[2];
 void face(rb::Vec A,rb::Vec B,rb::Vec C,unsigned){
  if((A.x+B.x+C.x)/3<X0 || (A.x+B.x+C.x)/3>X0+126 ||
     FMath::Min3(A.y,B.y,C.y)>=63 || FMath::Max3(A.y,B.y,C.y)<=-63)return;
  int L=rb::mud((A.x+B.x+C.x)/3,(A.y+B.y+C.y)/3)>.25f;
  int I=Points[L].Num();
  for(auto P:{A,B,C})Points[L].Add(FVector(P.x,P.y,P.z)*100.);
  if((B-A).cross(C-A).z<0)Faces[L].Append({I,I+1,I+2});
  else Faces[L].Append({I,I+2,I+1});
 }
 void tri(float X,float Y,float Z,float U,float V,float W,float A,float B,float C,unsigned Color){
  face({X,Y,Z},{U,V,W},{A,B,C},Color);
 }
};
static FVector ray(float X,float Y,float Z){return FVector(X,Y,Z)*100.;}
static bool bench(int Map,int Mode,const TArray<uint16>& Heights,FString& Summary,FString& Samples,FString& Times,const FString& Out){
 UWorld* W=FAutomationEditorCommonUtils::CreateNewMap();
 rb::setRegion(Map);
 const float Scale=Map?300:225;
 const TCHAR* Label=Mode==0?TEXT("Current"):Mode==1?TEXT("Grid"):Mode==2?TEXT("Landscape"):Mode==3?TEXT("LOD0"):TEXT("Adaptive");
 UPhysicalMaterial* Phys[2]={NewObject<UPhysicalMaterial>(),NewObject<UPhysicalMaterial>()};
 AActor* Owner=nullptr;
 int Tris=0,Sections=0,Allocations=0;
 double Start=FPlatformTime::Seconds();
 if(Mode==2 || Mode==3){
  auto* Land=W->SpawnActor<ALandscape>(ray(X0,Y0,0),FRotator::ZeroRotator);
  Owner=Land;
  Land->SetActorRelativeScale3D(FVector(100,100,Scale));
  TMap<FGuid,TArray<uint16>> HeightData;
  HeightData.Add(FGuid(),Heights);
  TMap<FGuid,TArray<FLandscapeImportLayerInfo>> Layers;
  auto& Paint=Layers.Add(FGuid());
  for(int L=0;L<2;L++){
   auto* Info=NewObject<ULandscapeLayerInfoObject>();
   FName Name=L?TEXT("Clay"):TEXT("Firm");
   Info->SetLayerName(Name,false);Info->SetPhysicalMaterial(Phys[L],false);
   auto& Entry=Paint.Emplace_GetRef(Name);
   Entry.LayerInfo=Info;
   for(int Y=0;Y<N;Y++)for(int X=0;X<N;X++)
    Entry.LayerData.Add(int(rb::mud(X+X0,Y+Y0)>.25f)==L?255:0);
  }
  Land->Import(FGuid::NewGuid(),0,0,N-1,N-1,1,63,HeightData,TEXT(""),Layers,
   ELandscapeImportAlphamapType::Additive,TArrayView<const FLandscapeLayer>());
  Land->GetLandscapeInfo()->UpdateLayerInfoMap(Land);
  for(auto& Entry:Paint)Land->AddTargetLayer(Entry.LayerName,FLandscapeTargetLayerSettings(Entry.LayerInfo),false);
  Land->ForceLayersFullUpdate();
  Land->RecreateCollisionComponents();
  TInlineComponentArray<ULandscapeComponent*> Comps(Land);
  for(auto* C:Comps){
   if(Mode==3)C->SetForcedLOD(0);
   C->UpdateCollisionLayerData();
   if(auto* Collision=C->GetCollisionComponent()){
    Collision->RecreateCollision();
    UE_LOG(LogTemp,Display,TEXT("G2 paint %d %d %d %.2f"),Collision->ComponentLayerInfos.Num(),
      int(Collision->DominantLayerData.GetElementCount()),Collision->CookedPhysicalMaterials.Num(),
      C->GetLayerWeightAtLocation(ray(495,rb::road(495),0),Paint[1].LayerInfo));
   }
   Sections++;Tris+=2*63*63;Allocations+=C->GetWeightmapLayerAllocations().Num();
  }
 }else{
  Owner=W->SpawnActor<AActor>();
  Mesh M;
  if(Mode==0 || Mode==4){
   for(int I=41;I<54;I++){
    if(!Map || Mode==4){
     rb::detail::Surface<Mesh> Strip{M,FMath::Abs(I-47)<=4,I};
     rb::pine::land(Strip,I/10,I%10*10,10);
    }else rb::pine::land(M,I/10,I%10*10,10);
   }
  }else{
   auto V=[&](int X,int Y){return rb::Vec{float(X+X0),float(Y+Y0),(Heights[Y*N+X]-32768)*Scale/12800.f};};
   for(int Y=0;Y<N-1;Y++)for(int X=0;X<N-1;X++){
    M.face(V(X,Y),V(X+1,Y),V(X+1,Y+1),0);
    M.face(V(X,Y),V(X+1,Y+1),V(X,Y+1),0);
   }
  }
  for(int L=0;L<2;L++){
   if(!M.Faces[L].Num())continue;
   auto* Comp=NewObject<UProceduralMeshComponent>(Owner);
   Comp->bUseAsyncCooking=false;Comp->bUseComplexAsSimpleCollision=true;
   Comp->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
   Comp->SetCollisionResponseToAllChannels(ECR_Block);
   Comp->RegisterComponent();
   auto* Mat=UMaterialInstanceDynamic::Create(UMaterial::GetDefaultMaterial(MD_Surface),Comp);
   Mat->bOverridePhysMaterial=true;Mat->PhysMaterial=Phys[L];Comp->SetMaterial(0,Mat);
   Comp->CreateMeshSection(0,M.Points[L],M.Faces[L],TArray<FVector>(),TArray<FVector2D>(),TArray<FColor>(),TArray<FProcMeshTangent>(),true);
   Tris+=M.Faces[L].Num()/3;Sections++;Allocations++;
  }
 }
 FAssetCompilingManager::Get().FinishAllCompilation();
 W->SendAllEndOfFrameUpdates();FlushRenderingCommands();
 // The automation body runs within one editor frame. Publish Chaos material
 // handles to the scene query thread before the first measured trace.
 auto* Scene=W->GetPhysicsScene();
 const FVector Gravity(0,0,-980);
 for(int K=0;K<2;K++){
  Scene->SetUpForFrame(&Gravity,1.f/60,0,.05f,.0167f,1,false);
  Scene->StartFrame();Scene->WaitPhysScenes();Scene->EndFrame();
 }
 const double BuildMs=1000*(FPlatformTime::Seconds()-Start);
 FCollisionQueryParams Q(NAME_None,true);Q.bReturnPhysicalMaterial=true;Q.bReturnFaceIndex=true;
 // ECC_Visibility also intersects the editor-only default-material heightfield.
 auto Trace=[&](float X,float Y,FHitResult& H){
  return W->LineTraceSingleByChannel(H,ray(X,Y,200),ray(X,Y,-100),ECC_Camera,Q) && H.GetActor()==Owner;
 };
 FRandomStream Rng(5817);
 int Miss=0,Matched=0,Known=0,Soft=0;
 TArray<FVector2D> Locations;
 for(int I=0;I<2000;I++){
  float X=Rng.FRandRange(415,539);
  float Y=I<1000?rb::road(X)+Rng.FRandRange(-3.4f,3.4f):Rng.FRandRange(-62,62);
  Locations.Add({X,Y});
 }
 Start=FPlatformTime::Seconds();
 for(int K=0;K<5;K++)for(auto P:Locations){FHitResult H;if(!Trace(P.X,P.Y,H))Miss++;}
 const double Us=1.e6*(FPlatformTime::Seconds()-Start)/10000;
 for(int I=0;I<Locations.Num();I++){
  float X=Locations[I].X,Y=Locations[I].Y;
  FHitResult H;bool OK=Trace(X,Y,H);
  int L=rb::mud(X,Y)>.25f;
  int Got=H.PhysMaterial.Get()==Phys[1]?1:H.PhysMaterial.Get()==Phys[0]?0:-1;
  if(!I)UE_LOG(LogTemp,Display,TEXT("G2 first %s %s"),Label,*GetNameSafe(H.PhysMaterial.Get()));
  Soft+=Got==1;Matched+=Got==L;Known+=Got>=0;
  Samples+=FString::Printf(TEXT("%d,%s,%d,%.6f,%.6f,%.6f,%.6f,%d,%d,%d\n"),Map,Label,I,X,Y,100*rb::ground(X,Y),H.ImpactPoint.Z,int(OK),L,Got);
 }
 auto* Plants=NewObject<UInstancedStaticMeshComponent>(Owner);
 Plants->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
 Plants->SetCollisionEnabled(ECollisionEnabled::NoCollision);Plants->RegisterComponent();
 for(int I=41;I<=54;I++)for(int J=-7;J<=6;J++){
  rb::pine::Stand P{};
  if(!rb::pine::stand(I,J,P) || P.rock || P.x<415 || P.x>539 || rb::absr(P.y)>62)continue;
  FHitResult H;if(!Trace(P.x,P.y,H))continue;
  Plants->AddInstance(FTransform(FQuat::Identity,H.ImpactPoint+FVector(0,0,200*P.h),FVector(.4,.4,4*P.h)),true);
 }
 // Identical orthographic depth-only workload. Read back the whole target each sample.
 auto* View=NewObject<USceneCaptureComponent2D>(Owner);
 auto* RT=NewObject<UTextureRenderTarget2D>(View);
 RT->InitCustomFormat(512,512,PF_A32B32G32R32F,true);RT->UpdateResourceImmediate(true);
 View->TextureTarget=RT;View->CaptureSource=SCS_SceneDepth;
 View->ProjectionType=ECameraProjectionMode::Orthographic;View->OrthoWidth=12000;
 View->bAutoCalculateOrthoPlanes=false;
 View->bCaptureEveryFrame=false;View->bCaptureOnMovement=false;
 View->SetWorldLocationAndRotation(ray(477,0,200),FRotator(-90,0,0));View->RegisterComponent();
 W->SendAllEndOfFrameUpdates();FlushRenderingCommands();
 TArray<FLinearColor> Pixels;
 FReadSurfaceDataFlags Flags(RCM_MinMax);Flags.SetLinearToGamma(false);
 for(int I=-5;I<24;I++){
  Start=FPlatformTime::Seconds();
  View->CaptureScene();
  if(!RT->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(Pixels,Flags))return false;
  if(I>=0)Times+=FString::Printf(TEXT("%d,%s,%d,%.6f\n"),Map,Label,I,1000*(FPlatformTime::Seconds()-Start));
 }
 int Valid=0;
 for(auto P:Pixels)Valid+=P.R>1000 && P.R<30000;
 FString Path=Out/FString::Printf(TEXT("%d-%s.raw"),Map,Label);
 if(!FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(Pixels.GetData()),Pixels.Num()*sizeof(FLinearColor)),*Path))return false;
 Summary+=FString::Printf(TEXT("%d,%s,%d,%d,%d,%d,%d,%d,%d,%.6f,%.6f,%d\n"),Map,Label,Tris,Sections,Allocations,Plants->GetInstanceCount(),Miss,Known,Matched,BuildMs,Us,Valid);
 UE_LOG(LogTemp,Display,TEXT("G2 result %d %s misses=%d pixels=%d physical=%d"),Map,Label,Miss,Valid,Known);
 View->DestroyComponent();Plants->DestroyComponent();Owner->Destroy();
 return !Miss && Valid>250000 && Known==Locations.Num() && Soft>0 && Soft<Known;
}
}
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FG2Terrain,"Ridgebound.G2.Terrain",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FG2Terrain::RunTest(const FString& Parameters){
 FString Tag;
 if(!FParse::Value(FCommandLine::Get(),TEXT("G2Tag="),Tag))return false;
 const FString Root=FPaths::ProjectSavedDir()/TEXT("G2"),Out=Root/Tag;
 IFileManager::Get().MakeDirectory(*Out,true);
 FString Summary=TEXT("map,mode,maxTriangles,components,allocations,instances,misses,known,matched,buildMs,traceUs,pixels\n");
 FString Samples=TEXT("map,mode,id,x,y,simCm,hitCm,ok,expected,actual\n"),Times=TEXT("map,mode,index,captureMs\n");
 const int Old=rb::Region;
 bool OK=true;
 const bool Reverse=FParse::Param(FCommandLine::Get(),TEXT("G2Reverse"));
 for(int Index=0;Index<2;Index++){
  const int Map=Reverse?1-Index:Index;
  TArray<uint8> Bytes;
  if(!FFileHelper::LoadFileToArray(Bytes,*(Root/(Map?TEXT("Whitefall.r16"):TEXT("Blackpine.r16")))) || Bytes.Num()!=4033*4033*2)return false;
  TArray<uint16> Heights;
  for(int Y=0;Y<G2::N;Y++)Heights.Append(reinterpret_cast<const uint16*>(Bytes.GetData())+(2016+G2::Y0+Y)*4033+1416+G2::X0,G2::N);
  for(int Trial=0;Trial<(Map?5:4);Trial++){
   const int M=Reverse?(Map?4:3)-Trial:Trial;
   OK&=G2::bench(Map,M,Heights,Summary,Samples,Times,Out);
   OK&=FFileHelper::SaveStringToFile(Summary,*(Out/TEXT("Summary.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
   OK&=FFileHelper::SaveStringToFile(Samples,*(Out/TEXT("Samples.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
   OK&=FFileHelper::SaveStringToFile(Times,*(Out/TEXT("Times.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
  }
 }
 rb::setRegion(Old);
 TestTrue(TEXT("All surfaces render and return a physical material for every query"),OK);
 return OK;
}
