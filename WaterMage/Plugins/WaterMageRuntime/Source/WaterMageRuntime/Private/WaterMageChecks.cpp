#include "WaterMageCastComponent.h"
#if !UE_BUILD_SHIPPING
#include "Engine/World.h"
#include "EngineUtils.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "NiagaraActor.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/PlatformTime.h"

// Only installed by -WMCase= on the supplied game map. No hooks during normal play.
class FWaterMageChecks
{
    FDelegateHandle Handle;
    FString Mode;
    TWeakObjectPtr<UWorld> TestWorld;
    TWeakObjectPtr<UWaterMageCastComponent> First;
    TWeakObjectPtr<AActor> Victim;
    TWeakObjectPtr<const UNiagaraComponent> Pooled;
    TArray<TWeakObjectPtr<UWaterMageCastComponent>> Slots;
    double Age=0;
    int32 Phase=0;
    int32 Still=0;
    double WallStart=0.;
    int32 Failures=0;
    const FVector Goal=FVector(1120,0,0);

    void Check(bool Pass,const TCHAR* What)
    {
        if (!Pass) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("WM_CHECK %s %s %.3fs"),Pass?TEXT("PASS"):TEXT("FAIL"),What,Age);
    }
    void Start(UWorld* W)
    {
        TestWorld=W;
        WallStart=FPlatformTime::Seconds();
        int32 Removed=0;
        for (TActorIterator<ANiagaraActor> It(W);It;++It)
        {
            UNiagaraComponent* FX=It->GetNiagaraComponent();
            if (FX && FX->GetAsset() && FX->GetAsset()->GetName()==TEXT("NS_WaterMage"))
            {
                FX->DeactivateImmediate();
                ++Removed;
            }
        }
        Check(Removed==1,TEXT("demo skill muted"));
        if (Mode.StartsWith(TEXT("Bright")) || Mode==TEXT("Pattern"))
        {
            const TCHAR* Path=Mode.StartsWith(TEXT("Bright"))?TEXT("/Game/WaterMage/Art/M_SunTile.M_SunTile"):TEXT("/Game/WaterMage/Art/M_Riverbed.M_Riverbed");
            UMaterialInterface* Back=LoadObject<UMaterialInterface>(nullptr,Path);
            int32 Applied=0;
            if (Back) for (TActorIterator<AStaticMeshActor> It(W);It;++It)
            {
                UStaticMeshComponent* M=It->GetStaticMeshComponent();
                if (M && M->GetMaterial(0) && M->GetMaterial(0)->GetName()==TEXT("M_Tiles")) { M->SetMaterial(0,Back); ++Applied; }
            }
            Check(Applied==1,TEXT("ground variant applied"));
        }
        const int32 N=Mode==TEXT("Empty")?0:(Mode.Contains(TEXT("Three"))?3:1);
        const bool Lite=Mode.Contains(TEXT("Lite"));
        for (int32 i=0;i<N;++i)
        {
            AActor* Owner=W->SpawnActor<AActor>();
            auto* Cast=NewObject<UWaterMageCastComponent>(Owner);
            Owner->SetRootComponent(Cast);
            Cast->RegisterComponent();
            FVector Offset(0,i==0 ? 0 : (i==1?-252:252),0);
            Cast->SetWorldLocation(Offset);
            if (!i) First=Cast;
            Slots.Add(Cast);
            if (N>1) Cast->Tune(.73f,.78f);
            if (Mode==TEXT("BrightTuned")) Cast->Tune(1.f,.53f);
            const double Begin=FPlatformTime::Seconds();
            const bool Ok=Cast->PlayAt(Goal+Offset,Lite,Mode!=TEXT("Cycle"),Mode==TEXT("Cycle")?8.f:0.f);
            const double Ms=(FPlatformTime::Seconds()-Begin)*1000.;
            Check(Ok && Cast->GetInstance() && Cast->GetInstance()->IsActive(),TEXT("spawn active"));
            UE_LOG(LogTemp,Display,TEXT("WM_INSTANCE %s %d start_ms=%.4f asset=%s"),*Mode,i,Ms,Ok?*Cast->GetInstance()->GetAsset()->GetName():TEXT("missing"));
        }
        if (Mode==TEXT("Cycle") && First.IsValid())
        {
            Pooled=First->GetInstance();
            Check(!First->PlayAt(FVector(40,0,0)) && First->IsCasting(),TEXT("invalid range leaves active cast intact"));
        }
    }
    void Frame(UWorld* W, ELevelTick Type,float Dt)
    {
        if (!W || !W->IsGameWorld() || !W->HasBegunPlay() || !W->GetMapName().EndsWith(TEXT("L_WaterMage"))) return;
        if (!TestWorld.IsValid()) { Start(W); return; }
        if (TestWorld.Get()!=W) return;
        Age+=Dt;
        if (FParse::Param(FCommandLine::Get(),TEXT("WMRealTime")) &&
            (Mode==TEXT("Full") || Mode==TEXT("BrightTuned")))
        {
            static constexpr double Marks[]={2.68,5.42,8.89,10.32,13.93,23.89,25.32,29.1};
            if (Still<8 && Age>=Marks[Still])
            {
                const FString File=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("TideChecks")/
                    FString::Printf(TEXT("Live%s%d.png"),*Mode,Still));
                FScreenshotRequest::RequestScreenshot(File,false,false);
                UE_LOG(LogTemp,Display,TEXT("WM_LIVE %d game=%.3f wall=%.3f"),Still,Age,FPlatformTime::Seconds()-WallStart);
                ++Still;
            }
        }
        if (Mode.StartsWith(TEXT("Pair")))
        {
            // 15 s warm-up followed by eight runs. Both tiers see each camera twice.
            constexpr bool Reduced[8]={false,true,true,false,true,false,false,true};
            if (Phase<8 && Age+0.0001>=(Phase+1)*15.)
            {
                const bool Low=Reduced[Phase];
                for (const auto& Slot:Slots)
                {
                    auto* Cast=Slot.Get();
                    if (!Cast) { Check(false,TEXT("paired slot missing")); return; }
                    const UNiagaraComponent* Before=Cast->GetInstance();
                    const FVector Where=Cast->GetComponentLocation()+Goal;
                    const bool Ok=Cast->PlayAt(Where,Low);
                    Check(Ok && Before==Cast->GetInstance() && Before && Before->GetAsset()==(Low?Cast->LiteSystem.Get():Cast->FullSystem.Get()),TEXT("paired quality"));
                }
                UE_LOG(LogTemp,Display,TEXT("WM_PAIR %d tier=%s slots=%d start=%.4f"),Phase,Low?TEXT("Lite"):TEXT("Full"),Slots.Num(),Age);
                ++Phase;
            }
            return;
        }
        if (Mode!=TEXT("Cycle"))
        {
            if (Age>15.32 && Phase==0 && First.IsValid())
            {
                Check(First->IsCasting() && First->GetCastTime()<.55f && First->GetInstance() && First->GetInstance()->IsActive(),TEXT("loop crossed 15s"));
                ++Phase;
            }
            return;
        }
        UWaterMageCastComponent* C=First.Get();
        if (Phase<8 && !C) return;
        if (Phase==0 && Age>=1.)
        {
            double Begin=FPlatformTime::Seconds();
            C->StopCast();
            UE_LOG(LogTemp,Display,TEXT("WM_STOP %.4fms"),1000.*(FPlatformTime::Seconds()-Begin));
            Check(!C->IsCasting() && Pooled.IsValid() && !Pooled->IsActive(),TEXT("cancel drained"));
            ++Phase;
        }
        else if (Phase==1 && Age>=1.50)
        {
            Check(C->PlayAt(Goal,true,false,8.f) && C->GetInstance()==Pooled.Get(),TEXT("reuse lite"));
            C->Tune(.8f,.7f);
            Check(FMath::IsNearlyEqual(C->Intensity,.7f) && FMath::IsNearlyEqual(C->Radius,.8f),TEXT("live tuning"));
            ++Phase;
        }
        else if (Phase==2 && Age>=2.35)
        {
            AActor* Target=W->SpawnActor<AActor>();
            auto* Root=NewObject<USceneComponent>(Target);
            Target->SetRootComponent(Root); Root->RegisterComponent(); Target->SetActorLocation(Goal);
            Victim=Target;
            Check(C->PlayOn(Target,false,false,9.9f) && C->GetInstance()==Pooled.Get(),TEXT("replace active cast"));
            double Begin=FPlatformTime::Seconds();
            for (int i=0;i<10;++i) Check(C->PlayOn(Target,false,false,9.9f) && C->GetInstance()==Pooled.Get(),TEXT("same slot"));
            UE_LOG(LogTemp,Display,TEXT("WM_TEN_RESTART %.4fms"),1000.*(FPlatformTime::Seconds()-Begin));
            ++Phase;
        }
        else if (Phase==3 && Age>=3.13)
        {
            if (Victim.IsValid()) Victim->Destroy();
            ++Phase;
        }
        else if (Phase==4 && Age>=3.56)
        {
            Check(!C->IsCasting() && Pooled.IsValid() && !Pooled->IsActive(),TEXT("lost target"));
            Check(C->PlayAt(Goal,false,false,13.5f),TEXT("short one shot"));
            ++Phase;
        }
        else if (Phase==5 && Age>=5.25)
        {
            Check(!C->IsCasting() && Pooled.IsValid() && !Pooled->IsActive(),TEXT("automatic end"));
            Check(C->PlayAt(Goal,false,true,14.65f),TEXT("seek before loop"));
            ++Phase;
        }
        else if (Phase==6 && Age>=6.41)
        {
            Check(C->IsCasting() && C->GetCastTime()>.50f && C->GetCastTime()<1.1f,TEXT("repeat phase"));
            ++Phase;
        }
        else if (Phase==7 && Age>=6.90)
        {
            C->GetOwner()->Destroy();
            ++Phase;
        }
        else if (Phase==8 && Age>=7.20)
        {
            Check(!First.IsValid() && !Pooled.IsValid(),TEXT("owner released"));
            UE_LOG(LogTemp,Display,TEXT("WM_RESULT failures=%d"),Failures);
            ++Phase;
        }
    }
public:
    void Install()
    {
        if (FParse::Value(FCommandLine::Get(),TEXT("WMCase="),Mode))
            Handle=FWorldDelegates::OnWorldPostActorTick.AddRaw(this,&FWaterMageChecks::Frame);
    }
    void Remove() { if (Handle.IsValid()) FWorldDelegates::OnWorldPostActorTick.Remove(Handle); }
};
static FWaterMageChecks Checks;
void InstallWaterMageChecks() { Checks.Install(); }
void RemoveWaterMageChecks() { Checks.Remove(); }
#endif
