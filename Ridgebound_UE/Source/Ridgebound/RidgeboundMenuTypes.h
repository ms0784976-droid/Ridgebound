#pragma once

// Copy this header into the UE game module. Row properties mirror UMG/Data/*.csv.
// Name is the DataTable key. Resolve Backdrop through a project texture registry.
#include "CoreMinimal.h"
#include "Engine/DataTable.h"
#include "GameFramework/SaveGame.h"
#include "RidgeboundMenuTypes.generated.h"

USTRUCT(BlueprintType)
struct FRidgeboundVehicleRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DisplayName;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString ClassEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString ClassAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString Engine;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString Drivetrain;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 PowerHP = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 TorqueNm = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 ClearanceMm = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString Backdrop;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionAR;
};

USTRUCT(BlueprintType)
struct FRidgeboundRegionRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FName SceneVehicleId;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString RegionEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString RegionAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 ElevationM = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 TempC = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FName WeatherIcon;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString ForecastEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString ForecastAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString TerrainEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString TerrainAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    float DistanceKm = 0.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 Difficulty = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString AdvisoryEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString AdvisoryAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString Backdrop;
};

USTRUCT(BlueprintType)
struct FRidgeboundMissionRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FName MapId;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FName Kind;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString TitleEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString TitleAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionEN;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString DescriptionAR;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 Difficulty = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    float DistanceKm = 0.0f;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 DurationMin = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    int32 Reward = 0;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString RecommendedVehicleIds;
};

USTRUCT(BlueprintType)
struct FRidgeboundLabelRow : public FTableRowBase
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString English;

    UPROPERTY(EditAnywhere, BlueprintReadOnly, Category="Ridgebound")
    FString Arabic;
};

// Keep a missing support truck as NAME_None, preserving all three positions.
// Fill the snapshot only after validating references against the current tables.
UCLASS(BlueprintType)
class URidgeboundJourneySave : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    int32 Version = 1;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    FString Revision;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    FString SaveName;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    int64 UpdatedAtMs = 0;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    TArray<FName> Convoy;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    FName MapId;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    FName MissionId;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    double PlaySeconds = 0.0;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    TArray<FName> Unlocked;

    UPROPERTY(SaveGame, BlueprintReadWrite, Category="Journey")
    float Progress = 0.0f;
};
