// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

using UnrealBuildTool;
using System.Collections.Generic;

public class ShanhaiEditorTarget : TargetRules
{
	public ShanhaiEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("Shanhai");
	}
}
