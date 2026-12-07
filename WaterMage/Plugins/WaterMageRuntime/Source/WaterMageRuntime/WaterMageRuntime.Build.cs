using UnrealBuildTool;

public class WaterMageRuntime : ModuleRules
{
    public WaterMageRuntime(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new [] { "Core", "CoreUObject", "Engine", "Niagara" });
    }
}
