// Copyright (c) 2026 Shanhai Between. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"

struct FShanhaiRouteFrame
{
	FVector2D Pos = FVector2D::ZeroVector;      // meters (X left-ish, Y forward-ish in world)
	FVector2D Tangent = FVector2D(0, 1);        // unit
	FVector2D Right = FVector2D(-1, 0);         // unit vector to the right of travel
	float Yaw = 0.f;                            // UE actor yaw (radians) for forward = local +Y
	float S = 0.f;                              // arc length in meters at this frame
};

// Dense arc-length parameterised polyline for road / canal centre lines.
class FShanhaiRoute
{
public:
	TArray<FVector2D> Pts;      // sampled points, meters
	TArray<float> Arc;          // cumulative arc length at each point, meters
	float Length = 0.f;

	void Build(const TArray<FVector2D>& Control, float SpacingMeters = 2.f);
	FVector2D PointAt(float S) const;
	FShanhaiRouteFrame FrameAt(float S) const;
	// Closest point on route. OutLat is signed: positive = right of centreline.
	void Nearest(const FVector2D& P, float& OutS, float& OutLat) const;
	// Sample points along a parallel offset line (+lat = right).
	void OffsetSamples(float Lat, float Step, TArray<FVector2D>& OutPts) const;
};
