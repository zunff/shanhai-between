// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#include "ShanhaiAssets.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInterface.h"

#include "ShanhaiAssets.generated.inl"

namespace
{
	TMap<FString, TArray<FString>> BuildRegistry()
	{
		TMap<FString, TArray<FString>> Map;
		const int32 Count = UE_ARRAY_COUNT(GShanhaiGlbMeshes);
		for (int32 i = 0; i < Count; ++i)
		{
			TArray<FString>& Arr = Map.FindOrAdd(FString(GShanhaiGlbMeshes[i].Key));
			Arr.AddUnique(FString(GShanhaiGlbMeshes[i].Mesh));
		}
		return Map;
	}

	const TMap<FString, TArray<FString>>& Registry()
	{
		static const TMap<FString, TArray<FString>> Map = BuildRegistry();
		return Map;
	}
}

namespace ShanhaiAssets
{
	const TArray<FString>& GetMeshPaths(const FString& GroupKey)
	{
		static const TArray<FString> Empty;
		const TArray<FString>* Found = Registry().Find(GroupKey);
		return Found ? *Found : Empty;
	}

	UStaticMesh* LoadMeshByPath(const FString& ObjectPath)
	{
		UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, *ObjectPath);
		if (!Mesh)
		{
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Missing mesh asset: %s"), *ObjectPath);
		}
		return Mesh;
	}

	UStaticMesh* FindMesh(const FString& GroupKey, const FString& NamePart)
	{
		// Prefer an exact object-name match first (so "tractor_cab" never resolves to "tractor_cab_decals").
		for (const FString& Path : GetMeshPaths(GroupKey))
		{
			const FString ObjName = FPackageName::ObjectPathToObjectName(Path);
			if (ObjName.Equals(NamePart, ESearchCase::IgnoreCase))
			{
				if (UStaticMesh* Mesh = LoadMeshByPath(Path))
				{
					return Mesh;
				}
			}
		}
		for (const FString& Path : GetMeshPaths(GroupKey))
		{
			const FString ObjName = FPackageName::ObjectPathToObjectName(Path);
			if (NamePart.IsEmpty() || ObjName.Contains(NamePart, ESearchCase::IgnoreCase))
			{
				if (UStaticMesh* Mesh = LoadMeshByPath(Path))
				{
					return Mesh;
				}
			}
		}
		UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Mesh part '%s' not found in group '%s'"), *NamePart, *GroupKey);
		return nullptr;
	}

	UMaterialInterface* LoadMaterial(const FString& AssetName)
	{
		const FString Path = FString::Printf(TEXT("/Game/Shanhai/Materials/%s.%s"), *AssetName, *AssetName);
		UMaterialInterface* Mat = LoadObject<UMaterialInterface>(nullptr, *Path);
		if (!Mat)
		{
			UE_LOG(LogTemp, Warning, TEXT("[Shanhai] Missing material asset: %s"), *Path);
		}
		return Mat;
	}

	UTexture2D* LoadTexture(const FString& AssetName)
	{
		const FString Path = FString::Printf(TEXT("/Game/Shanhai/Textures/%s.%s"), *AssetName, *AssetName);
		return LoadObject<UTexture2D>(nullptr, *Path);
	}
}
