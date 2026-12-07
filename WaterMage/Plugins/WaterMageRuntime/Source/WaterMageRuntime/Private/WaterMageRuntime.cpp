#include "Modules/ModuleManager.h"
#if !UE_BUILD_SHIPPING
void InstallWaterMageChecks();
void RemoveWaterMageChecks();
#endif
class FWaterMageRuntimeModule final : public IModuleInterface
{
public:
    virtual void StartupModule() override
    {
#if !UE_BUILD_SHIPPING
        InstallWaterMageChecks();
#endif
    }
    virtual void ShutdownModule() override
    {
#if !UE_BUILD_SHIPPING
        RemoveWaterMageChecks();
#endif
    }
};
IMPLEMENT_MODULE(FWaterMageRuntimeModule, WaterMageRuntime)
