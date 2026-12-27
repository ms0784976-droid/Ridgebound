using UnrealBuildTool;

public class Ridgebound : ModuleRules
{
    public Ridgebound(ReadOnlyTargetRules Target) : base(Target)
    {
        foreach (string Model in new[] { "Asterion", "Vale", "Roam", "Brink", "Drift", "Cirque", "Regent", "Dune", "Summit", "Skarn", "Larch", "Timber", "Cistern", "Talus" })
            RuntimeDependencies.Add("$(ProjectDir)/Content/S5Drive/" + Model + ".rbm", StagedFileType.UFS);
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new [] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
    }
}
