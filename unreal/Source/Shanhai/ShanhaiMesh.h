// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

class UProceduralMeshComponent;
class UMaterialInterface;

// Small helper to accumulate procedural geometry (centimetre units) for UProceduralMeshComponent.
struct FShanhaiMeshBuf
{
	TArray<FVector> V;
	TArray<int32> Idx;
	TArray<FVector> N;
	TArray<FVector2D> UV;
	TArray<FLinearColor> Col;
	bool bNoShadow = false;

	void Reset();
	int32 NumVerts() const { return V.Num(); }

	// Counter-clockwise when viewed from the front (standard cross product normal).
	void AddTri(const FVector& A, const FVector& B, const FVector& C,
		const FVector2D& UA, const FVector2D& UB, const FVector2D& UC, const FLinearColor& Color = FLinearColor::White);
	void AddQuad(const FVector& A, const FVector& B, const FVector& C, const FVector& D,
		const FVector2D& UA, const FVector2D& UB, const FVector2D& UC, const FVector2D& UD, const FLinearColor& Color = FLinearColor::White);
	// Adds an axis-aligned box (in a local frame given by Transform) with planar UVs.
	void AddBox(const FTransform& Xf, const FVector& HalfExtent, const FLinearColor& Color, float TileMeters = 2.f, float UVOffset = 0.f);
	// Adds a vertical prism between two 2D polylines with constant Z range [Z0,Z1] and tiling.
	void AddStrip(const TArray<FVector2D>& Left, const TArray<FVector2D>& Right, float Z, float TileMeters, const FLinearColor& Color, float UOffset = 0.f, bool bFlip = false);
	void AddVerticalWall(const TArray<FVector2D>& Line, float Z0, float Z1, float TileMeters, const FLinearColor& Color, float UOffset = 0.f, bool bFaceRight = false);

	void Build(UProceduralMeshComponent* Comp, int32 Section, UMaterialInterface* Mat, bool bCreateCollision = false) const;
};
