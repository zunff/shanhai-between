// M4 world recipes — aggregator (included once by ShanhaiWorld.cpp).
// Files: ShanhaiRecipeHelpers.inl (schema helpers) · ShanhaiCityRecipe_Chongqing.inl · ShanhaiCityRecipe_Xian.inl ·
// ShanhaiCityRecipe_Chengdu.inl · ShanhaiCorridors.inl.  City agents edit only their own city file.
#include "ShanhaiRecipeHelpers.inl"
#include "ShanhaiCityRecipe_Chongqing.inl"
#include "ShanhaiCityRecipe_Xian.inl"
#include "ShanhaiCityRecipe_Chengdu.inl"
#include "ShanhaiCorridors.inl"

inline TArray<FShanhaiCityRecipe> ShanhaiBuildCityRecipes()
{
	TArray<FShanhaiCityRecipe> Out;
	Out.Add(ShanhaiBuildRecipeChongqing());
	Out.Add(ShanhaiBuildRecipeXian());
	Out.Add(ShanhaiBuildRecipeChengdu());
	return Out;
}
