// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

using UnrealBuildTool;

public class Shanhai : ModuleRules
{
	public Shanhai(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[]
		{
			"Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput"
		});

		PrivateDependencyModuleNames.AddRange(new string[]
		{
			"Slate", "SlateCore", "ApplicationCore", "RenderCore",
			"ProceduralMeshComponent", "Json", "JsonUtilities"
		});
	}
}
