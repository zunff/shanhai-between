// M4 world recipe schema helpers (included by ShanhaiCityRecipes.inl before the per-city tables).
// City agents: use MkStop / MkLm / MkBand / MkDistrict / MkDistrictT / MkRiver / MkRoad inside the tables.
namespace ShanhaiRecipes
{
	inline FShanhaiStopDef MkStop(const TCHAR* Id, const TCHAR* Name, const TCHAR* Type, float S, float Lat, const TCHAR* District = TEXT(""), const TCHAR* Landmark = TEXT(""), float Radius = 18.f)
	{
		FShanhaiStopDef D;
		D.Id = Id; D.Name = Name; D.Type = Type; D.S = S; D.Lat = Lat; D.DistrictId = District; D.LandmarkSlug = Landmark; D.Radius = Radius;
		return D;
	}

	inline FShanhaiLandmarkDef MkLm(const TCHAR* Slug, const TCHAR* Name, const TCHAR* Folder, float S, float Lat, float Yaw, float Gap, float Scale = 1.f, float Z = 0.f)
	{
		FShanhaiLandmarkDef L;
		L.Slug = Slug; L.Name = Name; L.CityFolder = Folder; L.S = S; L.Lat = Lat; L.Yaw = Yaw; L.Gap = Gap; L.Scale = Scale; L.Z = Z;
		return L;
	}

	inline FShanhaiThemeBand MkBand(int32 Side, float S0, float S1, const TCHAR* Theme)
	{
		FShanhaiThemeBand B; B.Side = Side; B.S0 = S0; B.S1 = S1; B.Theme = Theme; return B;
	}

	inline FShanhaiDistrictDef MkDistrict(const TCHAR* Id, const TCHAR* Name, float S0, float S1, FLinearColor Accent, const TCHAR* Blurb)
	{
		FShanhaiDistrictDef D; D.Id = Id; D.Name = Name; D.S0 = S0; D.S1 = S1; D.Accent = Accent; D.Blurb = Blurb; return D;
	}

	inline FShanhaiRoadSpline MkRoad(const TCHAR* Id, const TCHAR* Name, std::initializer_list<FVector2D> Control)
	{
		FShanhaiRoadSpline R;
		R.Id = Id; R.Name = Name;
		for (const FVector2D& P : Control) { R.Control.Add(P); }
		return R;
	}

	inline FShanhaiCorridorFeatureDef MkFeature(const TCHAR* Slug, const TCHAR* Name, const TCHAR* Kind, float S0, float S1, float Lat = 0.f, const TCHAR* LandmarkSlug = TEXT(""), const TCHAR* Folder = TEXT(""), float Yaw = 0.f, float Scale = 1.f)
	{
		FShanhaiCorridorFeatureDef F;
		F.Slug = Slug; F.Name = Name; F.Kind = Kind; F.S0 = S0; F.S1 = S1; F.Lat = Lat; F.LandmarkSlug = LandmarkSlug; F.CityFolder = Folder; F.Yaw = Yaw; F.Scale = Scale;
		return F;
	}

	// XL-A helpers: per-district overrides + river bands. Anything left at its default inherits from the road.
	inline FShanhaiDistrictDef MkDistrictT(const TCHAR* Id, const TCHAR* Name, float S0, float S1, FLinearColor Accent, const TCHAR* Blurb,
		const TCHAR* Theme = TEXT(""), float BuildDensity = -1.f, float Setback = 0.f, float MinH = 0.f, float MaxH = 0.f, float Skyline = -1.f, float LotGap = 0.f, float Ped = -1.f, float Veh = -1.f)
	{
		FShanhaiDistrictDef D = MkDistrict(Id, Name, S0, S1, Accent, Blurb);
		D.Theme = Theme; D.BuildDensity = BuildDensity; D.Setback = Setback; D.BuildMinH = MinH; D.BuildMaxH = MaxH; D.SkylineDensity = Skyline; D.LotGap = LotGap; D.PedDensity = Ped; D.VehDensity = Veh;
		return D;
	}
	inline FShanhaiRiverBand MkRiver(float S0, float S1, float Lat = -58.f, float Width = 60.f)
	{
		FShanhaiRiverBand R; R.S0 = S0; R.S1 = S1; R.Lat = Lat; R.Width = Width; return R;
	}

	// M5 branch / loop road: world control points that start on the artery at StartS and rejoin it at EndS.
	inline FShanhaiBranchRoad MkBranch(const TCHAR* Id, const TCHAR* Name, const TCHAR* DistrictId, int32 Side,
		float StartS, float EndS, std::initializer_list<FVector2D> Control,
		float HalfWidth = 6.2f, float SpeedLimit = 35.f, float ElevBumpM = 5.f, float InternalCrossing = 0.f,
		float BuildDensity = 0.075f, float LotGap = 12.f)
	{
		FShanhaiBranchRoad B;
		B.Id = Id; B.Name = Name; B.DistrictId = DistrictId; B.Side = Side; B.StartS = StartS; B.EndS = EndS;
		for (const FVector2D& P : Control) { B.Control.Add(P); }
		B.HalfWidth = HalfWidth; B.Sidewalk = 2.4f; B.Lanes = 2; B.SpeedLimit = SpeedLimit;
		B.ElevBumpM = ElevBumpM; B.InternalCrossing = InternalCrossing; B.BuildDensity = BuildDensity; B.LotGap = LotGap;
		return B;
	}

	// M5 elevation profile knots: (S metres, Z metres). Smooth Hermite between knots.
	inline TArray<FVector2D> MkElev(std::initializer_list<FVector2D> Knots)
	{
		TArray<FVector2D> Out;
		for (const FVector2D& K : Knots) { Out.Add(K); }
		return Out;
	}
}
