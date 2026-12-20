// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#include "ShanhaiMesh.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"

void FShanhaiMeshBuf::Reset()
{
	V.Reset(); Idx.Reset(); N.Reset(); UV.Reset(); Col.Reset();
}

void FShanhaiMeshBuf::AddTri(const FVector& A, const FVector& B, const FVector& C,
	const FVector2D& UA, const FVector2D& UB, const FVector2D& UC, const FLinearColor& Color)
{
	const int32 Base = V.Num();
	const FVector Nrm = FVector::CrossProduct(B - A, C - A).GetSafeNormal();
	V.Add(A); V.Add(B); V.Add(C);
	N.Add(Nrm); N.Add(Nrm); N.Add(Nrm);
	UV.Add(UA); UV.Add(UB); UV.Add(UC);
	Col.Add(Color); Col.Add(Color); Col.Add(Color);
	// UE front faces are clockwise viewed from the front; flip relative to CCW input.
	Idx.Add(Base); Idx.Add(Base + 2); Idx.Add(Base + 1);
}

void FShanhaiMeshBuf::AddQuad(const FVector& A, const FVector& B, const FVector& C, const FVector& D,
	const FVector2D& UA, const FVector2D& UB, const FVector2D& UC, const FVector2D& UD, const FLinearColor& Color)
{
	// A,B,C,D counter-clockwise when viewed from the front.
	const int32 Base = V.Num();
	const FVector Nrm = FVector::CrossProduct(B - A, C - A).GetSafeNormal();
	V.Add(A); V.Add(B); V.Add(C); V.Add(D);
	N.Add(Nrm); N.Add(Nrm); N.Add(Nrm); N.Add(Nrm);
	UV.Add(UA); UV.Add(UB); UV.Add(UC); UV.Add(UD);
	Col.Add(Color); Col.Add(Color); Col.Add(Color); Col.Add(Color);
	// clockwise from the front (A, D, C, B) in UE's left-handed projection.
	Idx.Add(Base); Idx.Add(Base + 3); Idx.Add(Base + 2);
	Idx.Add(Base); Idx.Add(Base + 2); Idx.Add(Base + 1);
}

void FShanhaiMeshBuf::AddBox(const FTransform& Xf, const FVector& H, const FLinearColor& Color, float TileMeters, float UVOffset)
{
	const float T = 100.f * FMath::Max(0.05f, TileMeters);
	auto P = [&Xf, &H](float SX, float SY, float SZ) { return Xf.TransformPosition(FVector(SX * H.X, SY * H.Y, SZ * H.Z)); };
	auto U = [T, UVOffset](float A, float B) { return FVector2D(A / T + UVOffset, B / T + UVOffset); };

	const FVector P000 = P(-1, -1, -1), P100 = P(1, -1, -1), P110 = P(1, 1, -1), P010 = P(-1, 1, -1);
	const FVector P001 = P(-1, -1, 1), P101 = P(1, -1, 1), P111 = P(1, 1, 1), P011 = P(-1, 1, 1);
	const float W = 2.f * H.X, D = 2.f * H.Y, Hh = 2.f * H.Z;

	// +Z top
	AddQuad(P001, P101, P111, P011, U(0, 0), U(W, 0), U(W, D), U(0, D), Color);
	// -Z bottom
	AddQuad(P010, P110, P100, P000, U(0, 0), U(W, 0), U(W, D), U(0, D), Color);
	// +Y side
	AddQuad(P010, P011, P111, P110, U(0, 0), U(0, Hh), U(W, Hh), U(W, 0), Color);
	// -Y side
	AddQuad(P100, P101, P001, P000, U(0, 0), U(0, Hh), U(W, Hh), U(W, 0), Color);
	// +X side
	AddQuad(P110, P111, P101, P100, U(0, 0), U(0, Hh), U(D, Hh), U(D, 0), Color);
	// -X side
	AddQuad(P000, P001, P011, P010, U(0, 0), U(0, Hh), U(D, Hh), U(D, 0), Color);
}

void FShanhaiMeshBuf::AddStrip(const TArray<FVector2D>& Left, const TArray<FVector2D>& Right, float Z, float TileMeters, const FLinearColor& Color, float UOffset, bool bFlip)
{
	const int32 Count = FMath::Min(Left.Num(), Right.Num());
	if (Count < 2)
	{
		return;
	}
	const float T = 100.f * FMath::Max(0.05f, TileMeters);
	float Run = 0.f;
	for (int32 i = 0; i < Count - 1; ++i)
	{
		const FVector2D L0 = Left[i], L1 = Left[i + 1], R0 = Right[i], R1 = Right[i + 1];
		const float SegLen = FVector2D::Distance((L0 + R0) * 0.5f, (L1 + R1) * 0.5f);
		const float Width = FVector2D::Distance(L0, R0);
		const FVector A(L0.X * 100.f, L0.Y * 100.f, Z), B(L1.X * 100.f, L1.Y * 100.f, Z), C(R1.X * 100.f, R1.Y * 100.f, Z), D(R0.X * 100.f, R0.Y * 100.f, Z);
		const float U0 = UOffset + Run / T, U1 = UOffset + (Run + SegLen) / T, V1 = Width / T;
		if (!bFlip)
			AddQuad(A, B, C, D, FVector2D(U0, 0), FVector2D(U1, 0), FVector2D(U1, V1), FVector2D(U0, V1), Color);
		else
			AddQuad(D, C, B, A, FVector2D(0, U0), FVector2D(V1, U0), FVector2D(V1, U1), FVector2D(0, U1), Color);
		Run += SegLen;
	}
}

void FShanhaiMeshBuf::AddVerticalWall(const TArray<FVector2D>& Line, float Z0, float Z1, float TileMeters, const FLinearColor& Color, float UOffset, bool bFaceRight)
{
	const int32 Count = Line.Num();
	if (Count < 2)
	{
		return;
	}
	const float T = 100.f * FMath::Max(0.05f, TileMeters);
	float Run = 0.f;
	for (int32 i = 0; i < Count - 1; ++i)
	{
		const FVector2D A2 = Line[i], B2 = Line[i + 1];
		const float SegLen = FVector2D::Distance(A2, B2);
		// Tangent T = B - A. For a wall along the canal, "viewer side" is the canal center.
		const FVector A(A2.X * 100.f, A2.Y * 100.f, Z0), B(B2.X * 100.f, B2.Y * 100.f, Z0);
		const FVector C(B2.X * 100.f, B2.Y * 100.f, Z1), D(A2.X * 100.f, A2.Y * 100.f, Z1);
		const float U0 = UOffset + Run / T, U1 = UOffset + (Run + SegLen) / T, V0 = 0.f, V1 = (Z1 - Z0) / T;
		if (!bFaceRight)
			AddQuad(A, B, C, D, FVector2D(U0, V0), FVector2D(U1, V0), FVector2D(U1, V1), FVector2D(U0, V1), Color);
		else
			AddQuad(B, A, D, C, FVector2D(U1, V0), FVector2D(U0, V0), FVector2D(U0, V1), FVector2D(U1, V1), Color);
		Run += SegLen;
	}
}

void FShanhaiMeshBuf::Build(UProceduralMeshComponent* Comp, int32 Section, UMaterialInterface* Mat, bool bCreateCollision) const
{
	if (!Comp || V.Num() == 0)
	{
		return;
	}
	if (bNoShadow)
	{
		Comp->SetCastShadow(false);
	}
	Comp->CreateMeshSection_LinearColor(Section, V, Idx, N, UV, Col, TArray<FProcMeshTangent>(), bCreateCollision);
	if (Mat)
	{
		Comp->SetMaterial(Section, Mat);
	}
}
