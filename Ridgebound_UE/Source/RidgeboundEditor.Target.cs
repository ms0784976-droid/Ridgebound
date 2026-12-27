using UnrealBuildTool;

public class RidgeboundEditorTarget : TargetRules
{
    public RidgeboundEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("Ridgebound");
    }
}
