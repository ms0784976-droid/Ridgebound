using UnrealBuildTool;

public class RidgeboundTarget : TargetRules
{
    public RidgeboundTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("Ridgebound");
    }
}
