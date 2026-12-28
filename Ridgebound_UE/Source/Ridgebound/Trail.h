#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/SaveGame.h"
#include "Trail.generated.h"

class UCameraComponent;
class UProceduralMeshComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class USpotLightComponent;
namespace rb { struct Drive; }
struct FRidgeTerrainData;

// The test wallet is independent of profiles and preview time in the menu.
UCLASS()
class UTrailSlot : public USaveGame
{
 GENERATED_BODY()
public:
 UPROPERTY(SaveGame) TArray<uint8> Bytes;
};

UCLASS()
class ATrailGameMode : public AGameModeBase
{
 GENERATED_BODY()
public:
 ATrailGameMode();
 virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;
};

UCLASS()
class ATrailRig : public APawn
{
 GENERATED_BODY()
public:
 ATrailRig();
 virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
 virtual void BeginPlay() override;
 virtual void Tick(float DeltaSeconds) override;
 virtual void EndPlay(const EEndPlayReason::Type Reason) override;

 rb::Drive* Drive=nullptr;
 bool bTelemetry=false;
 uint32 StampGrooves=0;
 bool bExercise=false, bStopped=false, bMissingPaint=false;
 int32 Slot=1;
 int32 LastImpact=0;
 FString Message;
 float MessageSeconds=0;
private:
 UPROPERTY() TObjectPtr<UCameraComponent> Follow;
 UPROPERTY() TObjectPtr<UMaterialInterface> Paint;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> FordMaterial;
 UPROPERTY() TObjectPtr<UTexture2D> Tracks;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> GroundCover;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> BendingPlants;
 UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Soil;
 float LastStamp=-1,StampX=0,StampY=0,StampDepth=-1;
 int StampNext=-1,StampCount=-1;
 void RefreshTracks();
 UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Palette;
 UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> DirtMaterials;
 UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> Headlights;
 UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> TireMats;
 struct FMudDrop { FVector3f P,V; float Age,Radius; };
 TArray<FMudDrop> Drops;
 float LastSpray=-1,Emission[4]={};
 FRandomStream SprayRandom{12345};
 bool bS5Loaded=false;
 UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Parts;
 UPROPERTY() TObjectPtr<UProceduralMeshComponent> Lines;
 UPROPERTY() TObjectPtr<UTrailSlot> Pending;
 bool bWriting=false,bQueued=false;
 int32 Generation=0;
 bool bInputReady=false;
 float TargetOrbit=0, Tilt=0, TargetTilt=0, Zoom=6.45f;
 float Accum=0, SaveClock=0, Orbit=0, Distance=6.45f, Rebuild=1, ResetHeld=0;
 FRidgeTerrainData* Exploration=nullptr;
 UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Tiles;
 TArray<int32> TileIDs;
 int32 LastTile=-1;
 void StreamWorld(float X,float Y);
 UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> LandStrips;
 int32 LandCenter=-10000;
 void UpdateLand(float X);
 FVector LeafTarget=FVector::ZeroVector,RockTarget=FVector::ZeroVector;
 int32 ReviewIndex=-1,ReviewFrame=0;
 void ReviewFrameTick();
 void Scene();
 UProceduralMeshComponent* NewMesh();
 void Refresh();
 void ReadControls(APlayerController* P,float DeltaSeconds);
 void Status(const FString& Value);
 void Save(bool bFinal=false);
 void Written(const FString& Name,int32 UserIndex,bool bSuccess);
 bool Load(int32 Index,bool bInitialize);
 void SwitchSlot();
};

UCLASS()
class ATrailHUD : public AHUD
{
 GENERATED_BODY()
public:
 virtual void DrawHUD() override;
};
