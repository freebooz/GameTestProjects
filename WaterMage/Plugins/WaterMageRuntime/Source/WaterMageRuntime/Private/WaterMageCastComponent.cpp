#include "WaterMageCastComponent.h"
#include "NiagaraComponent.h"
#include "NiagaraSystem.h"
#include "GameFramework/Actor.h"
#include "UObject/ConstructorHelpers.h"

UWaterMageCastComponent::UWaterMageCastComponent()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.bStartWithTickEnabled=false;
    PrimaryComponentTick.TickGroup=TG_PrePhysics;
    static ConstructorHelpers::FObjectFinderOptional<UNiagaraSystem> Full(TEXT("/Game/WaterMage/Systems/NS_WaterMage.NS_WaterMage"));
    static ConstructorHelpers::FObjectFinderOptional<UNiagaraSystem> Lite(TEXT("/Game/WaterMage/Systems/NS_WaterMage_Lite.NS_WaterMage_Lite"));
    FullSystem=Full.Get();
    LiteSystem=Lite.Get();
}

bool UWaterMageCastComponent::PlayAt(FVector Destination, bool LowDetail, bool Loop, float StartAt)
{
    UNiagaraSystem* System=LowDetail ? LiteSystem.Get() : FullSystem.Get();
    if (!IsRegistered() || !IsValid(GetOwner()) || !IsValid(System) || !FMath::IsFinite(StartAt) ||
        StartAt<0.f || StartAt>14.9f || Destination.ContainsNaN()) return false;
    FVector Heading=Destination-GetComponentLocation();
    Heading.Z=0.;
    const double Distance=Heading.Size();
    // Reject unreachable positions instead of indicating a false point of contact.
    if (Distance<350. || Distance>4000.) return false;
    ++Revision;
    if (!IsValid(Effect))
    {
        Effect=NewObject<UNiagaraComponent>(GetOwner());
        Effect->SetAutoActivate(false);
        Effect->SetAutoDestroy(false);
        Effect->SetAbsolute(true,true,true);
        // The engine clamps normal Niagara delta time after a hitch. Drive simulation
        // to the same accumulated time as the cue dispatcher, including catch-up steps.
        Effect->SetForceSolo(true);
        Effect->SetAgeUpdateMode(ENiagaraAgeUpdateMode::DesiredAge);
        Effect->SetLockDesiredAgeDeltaTimeToSeekDelta(false);
        Effect->SetSeekDelta(1.f/30.f);
        Effect->SetMaxSimTime(.009f);
        Effect->SetCanRenderWhileSeeking(true);
        Effect->RegisterComponent();
        Effect->AddTickPrerequisiteComponent(this);
    }
    else Effect->DeactivateImmediate();

    bWatching=false;
    Watched.Reset();
    bLoop=Loop;
    Clock=StartAt;
    InstanceAge=0.f;
    if (Effect->GetAsset()!=System) Effect->SetAsset(System);
    Effect->SetWorldLocationAndRotation(GetComponentLocation(),Heading.Rotation());
    Effect->SetVariableFloat(TEXT("User.RangeCm"),float(Distance));
    Effect->SetVariableFloat(TEXT("User.StartAt"),Clock);
    Effect->SetVariableFloat(TEXT("User.Repeat"),Loop ? 1.f : 0.f);
    Effect->SetDesiredAge(0.f);
    Tune(Radius,Intensity);
    Effect->Activate(true);
    bPlaying=true;
    SetComponentTickEnabled(true);
    return true;
}

bool UWaterMageCastComponent::PlayOn(AActor* Target, bool LowDetail, bool Loop, float StartAt)
{
    if (!IsValid(Target) || Target->GetWorld()!=GetWorld() ||
        !PlayAt(Target->GetActorLocation(),LowDetail,Loop,StartAt)) return false;
    Watched=Target;
    bWatching=true;
    return true;
}

void UWaterMageCastComponent::Tune(float NewRadius, float NewIntensity)
{
    if (!FMath::IsFinite(NewRadius) || !FMath::IsFinite(NewIntensity)) return;
    Radius=FMath::Clamp(NewRadius,.1f,3.f);
    Intensity=FMath::Clamp(NewIntensity,0.f,3.f);
    if (IsValid(Effect))
    {
        Effect->SetVariableFloat(TEXT("User.Radius"),Radius);
        Effect->SetVariableFloat(TEXT("User.Intensity"),Intensity);
    }
}

void UWaterMageCastComponent::Halt(bool Finished)
{
    if (!bPlaying) return;
    ++Revision;
    bPlaying=bWatching=false;
    Watched.Reset();
    SetComponentTickEnabled(false);
    if (IsValid(Effect)) Effect->DeactivateImmediate();
    OnCue.Broadcast(Finished ? EWaterMageCue::Finished : EWaterMageCue::Cancelled);
}
void UWaterMageCastComponent::StopCast() { Halt(false); }
void UWaterMageCastComponent::Release()
{
    ++Revision;
    bPlaying=bWatching=false;
    Watched.Reset();
    SetComponentTickEnabled(false);
    if (IsValid(Effect)) { Effect->DeactivateImmediate(); Effect->DestroyComponent(); }
    Effect=nullptr;
}
void UWaterMageCastComponent::EndPlay(const EEndPlayReason::Type Reason)
{
    Release();
    Super::EndPlay(Reason);
}
void UWaterMageCastComponent::OnComponentDestroyed(bool bHierarchy)
{
    Release();
    Super::OnComponentDestroyed(bHierarchy);
}

void UWaterMageCastComponent::TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* Tick)
{
    Super::TickComponent(Dt,Type,Tick);
    if (!bPlaying) return;
    if (!IsValid(Effect) || (bWatching && (!Watched.IsValid() || Watched->IsActorBeingDestroyed())))
    {
        StopCast();
        return;
    }
    struct FCue { float Time; EWaterMageCue Kind; };
    static constexpr FCue Schedule[]={
        {1.176f,EWaterMageCue::FirstContact},{1.736f,EWaterMageCue::SecondContact},
        {3.435f,EWaterMageCue::VolleyEnd},{5.684f,EWaterMageCue::WaveContact},
        {8.165f,EWaterMageCue::WellsRise},{9.92f,EWaterMageCue::CrownBreak},{11.04f,EWaterMageCue::Recede}};
    const uint32 Serial=Revision;
    InstanceAge+=Dt;
    Effect->SetDesiredAge(InstanceAge);
    while (Dt>0.f)
    {
        const float Prev=Clock;
        const float Step=FMath::Min(15.f-Clock,Dt);
        Clock+=Step;
        Dt-=Step;
        for (const FCue& Cue:Schedule)
        {
            if (Prev<Cue.Time && Clock>=Cue.Time)
            {
                OnCue.Broadcast(Cue.Kind);
                if (Serial!=Revision) return;
            }
        }
        if (Clock>=15.f)
        {
            if (!bLoop) { Halt(true); return; }
            Clock=0.f;
            // Re-arm the long-running emitters during the quiet seam, before their 3600 s limit.
            if (InstanceAge>=3550.f)
            {
                Effect->SetVariableFloat(TEXT("User.StartAt"),0.f);
                Effect->SetDesiredAge(0.f);
                Effect->Activate(true);
                InstanceAge=0.f;
            }
        }
    }
}
