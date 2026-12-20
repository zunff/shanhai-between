// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

using UnrealBuildTool;
using System.Collections.Generic;

public class ShanhaiTarget : TargetRules
{
	public ShanhaiTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("Shanhai");
	}
}
