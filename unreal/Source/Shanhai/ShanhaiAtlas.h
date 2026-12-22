#pragma once
#include "CoreMinimal.h"
#include "ShanhaiAtlasData.inl"

namespace ShanhaiAtlas
{
    // Same design-space city anchors and label boxes for mouse input and rendering.
    inline FVector2f Center(int32 City, bool bDetail)
    {
        const float* P = bDetail ? Regional[City] : National[City];
        return FVector2f(P[0], P[1]);
    }
    inline FVector2f Label(int32 City, bool bDetail)
    {
        const FVector2f P = Center(City, bDetail);
        return P + FVector2f(City == 2 ? -72.f : 14.f, -13.f);
    }
    inline int32 HitCity(const FVector2D& P)
    {
        for (int32 Pass = 0; Pass < 2; ++Pass)
        {
            const bool bDetail = Pass != 0;
            for (int32 I = 0; I < 3; ++I)
            {
                const FVector2f Offset = FVector2f(P) - Label(I, bDetail);
                if ((FVector2f(P) - Center(I, bDetail)).SizeSquared() <= (bDetail ? 324.f : 169.f)
                    || (Offset.X >= 0 && Offset.Y >= 0 && Offset.X <= 58 && Offset.Y <= 26)) return I;
            }
        }
        return INDEX_NONE;
    }
}
