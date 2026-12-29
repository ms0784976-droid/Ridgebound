#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Dispatch.generated.h"

UCLASS()
class UDispatch : public UUserWidget {
 GENERATED_BODY()
public:
 virtual TSharedRef<SWidget> RebuildWidget() override;
 virtual void ReleaseSlateResources(bool Children) override;
 void Update(class ATrailRig& Rig);
private:
 TSharedPtr<class STextBlock> Title,Hint,Menu;
 TSharedPtr<class SBorder> Card;
 FString Last[3];
};
