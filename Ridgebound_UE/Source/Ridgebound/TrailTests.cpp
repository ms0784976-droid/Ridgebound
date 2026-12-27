#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#include "FleetAssets.h"
#include "Sim/TrialTests.h"
#include "Sim/S5Stream.h"
#include "Materials/MaterialInterface.h"
#include "RidgeboundMenuTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FBlackpineAcceptance,"Ridgebound.Blackpine.Acceptance",
 EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FBlackpineAcceptance::RunTest(const FString& Parameters)
{
#if WITH_EDITOR
 // Prove that the existing menu row types can read the new interchange tables.
 // Transient tables keep this automation test from changing designer assets.
 auto CheckTable=[this](const TCHAR* File,UScriptStruct* Schema,int32 Expected)
 {
  FString Raw;
  const FString Filename=FPaths::Combine(FPaths::ProjectContentDir(),TEXT("Data/Blueprint"),File);
  if(!FFileHelper::LoadFileToString(Raw,*Filename)){
   AddError(TEXT("Cannot read ")+Filename);return;
  }
  UDataTable* Data=NewObject<UDataTable>(GetTransientPackage());
  Data->RowStruct=Schema;
  for(int32 Pass=0;Pass<2;++Pass){
   for(const FString& Problem:Data->CreateTableFromJSONString(Raw))AddError(Problem);
   TestEqual(File,Data->GetRowNames().Num(),Expected);
  }
 };
 CheckTable(TEXT("DT_Vehicles.json"),FRidgeboundVehicleRow::StaticStruct(),36);
 CheckTable(TEXT("DT_Regions.json"),FRidgeboundRegionRow::StaticStruct(),4);
 CheckTable(TEXT("DT_Missions.json"),FRidgeboundMissionRow::StaticStruct(),54);
 CheckTable(TEXT("DT_MenuLabels.json"),FRidgeboundLabelRow::StaticStruct(),104);
#endif
 for(const TCHAR* LayerName:{TEXT("Needles"),TEXT("Stream"),TEXT("Dirt"),TEXT("Moss"),TEXT("Granite"),TEXT("Wood"),TEXT("Sludge")}){
  FString SurfacePath=FString::Printf(TEXT("/Game/Ridgebound/Look06/M_RB_%s.M_RB_%s"),LayerName,LayerName);
  TestNotNull(*SurfacePath,LoadObject<UMaterialInterface>(nullptr,*SurfacePath));
 }
 for(int32 AreaID=0;AreaID<4;++AreaID){
  for(const TCHAR* Label:{TEXT("Dirt"),TEXT("Moss")}){
   FString RegionPath=FString::Printf(TEXT("/Game/Ridgebound/Habitat06_%02d/M_RB_%s.M_RB_%s"),AreaID,Label,Label);
   TestNotNull(*RegionPath,LoadObject<UMaterialInterface>(nullptr,*RegionPath));
  }
 }
 int Previous=rb::Selected;
 int PreviousRegion=rb::Region;
 for(int CarIndex=0;CarIndex<rb::FleetCount;CarIndex++){
 rb::selectVehicle(CarIndex);
 AddInfo(TrailFleet::Title());
 for(int32 RegionId=0; RegionId<4; ++RegionId){
 rb::setRegion(RegionId);
 TestEqual(TEXT("Generated meshes, collision lanes, water"),rb::sceneTest(),0);
 TestEqual(TEXT("Rescue, restoration, tamper checks"),rb::recoveryTest(),0);
 TestEqual(TEXT("Supply delivery via high trail"),rb::driveTest(true),0);
 TestEqual(TEXT("Supply delivery via ford"),rb::driveTest(false),0);
 }
 TArray<uint8> Bytes;
 const FString Payload=FPaths::Combine(FPaths::ProjectContentDir(),TrailFleet::MeshPath());
 rb::S5Verify CheckRig;
 TestTrue(TEXT("S5 asset, joints and material indices"), FFileHelper::LoadFileToArray(Bytes,*Payload) &&
  rb::S5Stream{Bytes.GetData(),unsigned(Bytes.Num())}.read(CheckRig));
 for(const TCHAR* Kind:{TEXT("Body"),TEXT("Glass"),TEXT("Lens"),TEXT("Rear"),TEXT("Front")}){
  FString Path=TrailFleet::MaterialPath(Kind);
  TestNotNull(*Path,LoadObject<UMaterialInterface>(nullptr,*Path));
 }
 }
 rb::setRegion(PreviousRegion);
 rb::selectVehicle(Previous);
 return !HasAnyErrors();
}
#endif
