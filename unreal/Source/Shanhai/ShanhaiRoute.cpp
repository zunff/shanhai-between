// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#include "ShanhaiRoute.h"

static FVector2D CatmullRom(const FVector2D& P0, const FVector2D& P1, const FVector2D& P2, const FVector2D& P3, float T)
{
	const float T2 = T * T;
	const float T3 = T2 * T;
	return 0.5f * ((2.f * P1) + (-P0 + P2) * T + (2.f * P0 - 5.f * P1 + 4.f * P2 - P3) * T2 + (-P0 + 3.f * P1 - 3.f * P2 + P3) * T3);
}

void FShanhaiRoute::Build(const TArray<FVector2D>& Control, float SpacingMeters)
{
	Pts.Reset();
	Arc.Reset();
	Length = 0.f;
	if (Control.Num() < 2)
	{
		return;
	}
	// Dense raw sampling from Catmull-Rom, then uniform arc-length resampling.
	TArray<FVector2D> Raw;
	const int32 SegSteps = 24;
	for (int32 i = 0; i < Control.Num() - 1; ++i)
	{
		const FVector2D& P0 = Control[FMath::Max(i - 1, 0)];
		const FVector2D& P1 = Control[i];
		const FVector2D& P2 = Control[i + 1];
		const FVector2D& P3 = Control[FMath::Min(i + 2, Control.Num() - 1)];
		for (int32 k = 0; k < SegSteps; ++k)
		{
			Raw.Add(CatmullRom(P0, P1, P2, P3, (float)k / SegSteps));
		}
	}
	Raw.Add(Control.Last());

	TArray<float> RawArc;
	RawArc.SetNum(Raw.Num());
	RawArc[0] = 0.f;
	for (int32 i = 1; i < Raw.Num(); ++i)
	{
		RawArc[i] = RawArc[i - 1] + FVector2D::Distance(Raw[i - 1], Raw[i]);
	}
	const float Total = RawArc.Last();
	Length = Total;
	const int32 N = FMath::Max(2, FMath::CeilToInt(Total / FMath::Max(0.25f, SpacingMeters)) + 1);
	Pts.SetNum(N);
	Arc.SetNum(N);
	int32 J = 0;
	for (int32 i = 0; i < N; ++i)
	{
		const float Target = Total * (float)i / (float)(N - 1);
		while (J < Raw.Num() - 2 && RawArc[J + 1] < Target)
		{
			++J;
		}
		const float Span = FMath::Max(1e-4f, RawArc[J + 1] - RawArc[J]);
		const float A = FMath::Clamp((Target - RawArc[J]) / Span, 0.f, 1.f);
		Pts[i] = FMath::Lerp(Raw[J], Raw[J + 1], A);
		Arc[i] = Target;
	}
}

FVector2D FShanhaiRoute::PointAt(float S) const
{
	if (Pts.Num() == 0)
	{
		return FVector2D::ZeroVector;
	}
	const float Clamped = FMath::Clamp(S, 0.f, Length);
	int32 Lo = 0, Hi = Arc.Num() - 1;
	while (Hi - Lo > 1)
	{
		const int32 Mid = (Lo + Hi) / 2;
		if (Arc[Mid] <= Clamped) Lo = Mid; else Hi = Mid;
	}
	const float Span = FMath::Max(1e-4f, Arc[Hi] - Arc[Lo]);
	const float A = FMath::Clamp((Clamped - Arc[Lo]) / Span, 0.f, 1.f);
	return FMath::Lerp(Pts[Lo], Pts[Hi], A);
}

FShanhaiRouteFrame FShanhaiRoute::FrameAt(float S) const
{
	FShanhaiRouteFrame F;
	F.S = FMath::Clamp(S, 0.f, Length);
	if (Pts.Num() < 2)
	{
		return F;
	}
	F.Pos = PointAt(F.S);
	const FVector2D A = PointAt(FMath::Max(0.f, F.S - 1.2f));
	const FVector2D B = PointAt(FMath::Min(Length, F.S + 1.2f));
	FVector2D T = B - A;
	if (!T.Normalize())
	{
		T = FVector2D(0, 1);
	}
	F.Tangent = T;
	F.Yaw = FMath::Atan2(-T.X, T.Y);
	// Right vector for our vehicle convention: (-cos(yaw), -sin(yaw))
	F.Right = FVector2D(-FMath::Cos(F.Yaw), -FMath::Sin(F.Yaw));
	return F;
}

void FShanhaiRoute::Nearest(const FVector2D& P, float& OutS, float& OutLat) const
{
	if (Pts.Num() < 2)
	{
		OutS = 0.f; OutLat = 0.f;
		return;
	}
	int32 Best = 0;
	float BestD = TNumericLimits<float>::Max();
	for (int32 i = 0; i < Pts.Num(); ++i)
	{
		const float D = FVector2D::DistSquared(P, Pts[i]);
		if (D < BestD) { BestD = D; Best = i; }
	}
	const int32 I0 = FMath::Max(Best - 1, 0);
	const int32 I1 = FMath::Min(Best + 1, Pts.Num() - 1);
	// project onto closest segment
	float BestSegD = TNumericLimits<float>::Max();
	float BestSegT = 0.f;
	int32 BestI = I0;
	for (int32 i = I0; i < I1; ++i)
	{
		const FVector2D A = Pts[i], B = Pts[i + 1];
		const FVector2D AB = B - A;
		const float L2 = FMath::Max(1e-6f, AB.SizeSquared());
		const float T = FMath::Clamp(FVector2D::DotProduct(P - A, AB) / L2, 0.f, 1.f);
		const FVector2D Q = A + AB * T;
		const float D = FVector2D::DistSquared(P, Q);
		if (D < BestSegD) { BestSegD = D; BestSegT = T; BestI = i; }
	}
	OutS = FMath::Lerp(Arc[BestI], Arc[BestI + 1], BestSegT);
	const FShanhaiRouteFrame Fr = FrameAt(OutS);
	OutLat = FVector2D::DotProduct(P - Fr.Pos, Fr.Right);
}

void FShanhaiRoute::OffsetSamples(float Lat, float Step, TArray<FVector2D>& OutPts) const
{
	OutPts.Reset();
	const float St = FMath::Max(0.5f, Step);
	for (float S = 0.f; S <= Length + 0.01f; S += St)
	{
		const FShanhaiRouteFrame F = FrameAt(FMath::Min(S, Length));
		OutPts.Add(F.Pos + F.Right * Lat);
	}
}
