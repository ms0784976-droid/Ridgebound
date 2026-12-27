#pragma once
#include "CoreMinimal.h"
#include "Sim/Fleet.h"
#include "Sim/Forest.h"
namespace TrailFleet {
inline const TCHAR* Name(){
 static const TCHAR* const Names[]={TEXT("Asterion"),TEXT("Vale"),TEXT("Roam"),TEXT("Brink"),TEXT("Drift"),TEXT("Cirque"),TEXT("Regent"),TEXT("Dune"),TEXT("Summit"),TEXT("Skarn"),TEXT("Larch"),TEXT("Timber"),TEXT("Cistern"),TEXT("Talus")};
 return Names[rb::Selected];
}
inline const TCHAR* Title(){
 static const TCHAR* const Titles[]={TEXT("ASTERION S5"),TEXT("VALE V5"),TEXT("ROAM R6"),TEXT("BRINK C3"),TEXT("DRIFT F4"),TEXT("CIRQUE T7"),TEXT("REGENT L8"),TEXT("DUNE G8"),TEXT("SUMMIT K4"),TEXT("SKARN I2"),TEXT("LARCH U2"),TEXT("TIMBER C4"),TEXT("CISTERN F4"),TEXT("TALUS D4")};
 return Titles[rb::Selected];
}
inline FString MaterialPath(const TCHAR* Kind){
 FString Folder=rb::Selected?FString::Printf(TEXT("Fleet/%s"),Name()):FString(TEXT("S5_02"));
 return FString::Printf(TEXT("/Game/Ridgebound/%s/M_S5_%s.M_S5_%s"),*Folder,Kind,Kind);
}
inline FString Settings(){
 if(rb::Region)return FString::Printf(TEXT("Ridgebound.Expedition.%s.%d"),Name(),rb::Region);
 return rb::Selected?FString::Printf(TEXT("Ridgebound.Fleet.%s.Blackpine"),Name()):FString(TEXT("Ridgebound.S5.Blackpine"));
}
inline FString MeshPath(){return FString::Printf(TEXT("S5Drive/%s.rbm"),Name());}
}
