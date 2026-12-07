#pragma once
#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "WaterMageCastComponent.generated.h"

class UNiagaraSystem;
class UNiagaraComponent;

UENUM(BlueprintType)
enum class EWaterMageCue : uint8
{
    FirstContact, SecondContact, VolleyEnd, WaveContact, WellsRise, CrownBreak, Recede, Finished, Cancelled
};
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWaterMageCue, EWaterMageCue, Cue);

/** One cast per component. Place the component at the caster's ground pivot. */
UCLASS(ClassGroup=(VFX), meta=(BlueprintSpawnableComponent))
class WATERMAGERUNTIME_API UWaterMageCastComponent : public USceneComponent
{
    GENERATED_BODY()
public:
    UWaterMageCastComponent();

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Water Mage")
    TObjectPtr<UNiagaraSystem> FullSystem;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Water Mage")
    TObjectPtr<UNiagaraSystem> LiteSystem;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Water Mage", meta=(ClampMin="0.1", ClampMax="3"))
    float Radius = 1.f;
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category="Water Mage", meta=(ClampMin="0", ClampMax="3"))
    float Intensity = 1.f;
    UPROPERTY(BlueprintAssignable, Category="Water Mage")
    FWaterMageCue OnCue;

    /** Snapshot the destination projected onto the caster's horizontal plane. */
    UFUNCTION(BlueprintCallable, Category="Water Mage")
    bool PlayAt(FVector Destination, bool LowDetail=false, bool Loop=false, float StartAt=0.f);
    /** Same snapshot semantics, but loss of the target cancels the cast. */
    UFUNCTION(BlueprintCallable, Category="Water Mage")
    bool PlayOn(AActor* Target, bool LowDetail=false, bool Loop=false, float StartAt=0.f);
    UFUNCTION(BlueprintCallable, Category="Water Mage")
    void Tune(float NewRadius, float NewIntensity);
    UFUNCTION(BlueprintCallable, Category="Water Mage")
    void StopCast();
    UFUNCTION(BlueprintPure, Category="Water Mage")
    bool IsCasting() const { return bPlaying; }
    UFUNCTION(BlueprintPure, Category="Water Mage")
    float GetCastTime() const { return Clock; }
    const UNiagaraComponent* GetInstance() const { return Effect; }

    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTick) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void OnComponentDestroyed(bool bDestroyingHierarchy) override;
private:
    UPROPERTY(Transient)
    TObjectPtr<UNiagaraComponent> Effect;
    TWeakObjectPtr<AActor> Watched;
    float Clock=0.f;
    float InstanceAge=0.f;
    uint32 Revision=0;
    bool bPlaying=false, bLoop=false, bWatching=false;
    void Release();
    void Halt(bool Finished);
};
