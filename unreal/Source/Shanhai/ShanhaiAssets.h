// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

class UStaticMesh;
class UMaterialInterface;
class UTexture2D;

namespace ShanhaiAssets
{
	// All imported StaticMesh object paths for a GLB group key, e.g. "truck/tractor".
	const TArray<FString>& GetMeshPaths(const FString& GroupKey);
	UStaticMesh* LoadMeshByPath(const FString& ObjectPath);
	// Find first mesh in a group whose object name contains NamePart (case-insensitive).
	UStaticMesh* FindMesh(const FString& GroupKey, const FString& NamePart);
	UMaterialInterface* LoadMaterial(const FString& AssetName);
	UTexture2D* LoadTexture(const FString& AssetName);
}
