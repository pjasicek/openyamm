#pragma once

#include "game/maps/BackFaceCulling.h"

#include <vector>

namespace OpenYAMM::Game
{
struct IndoorMapData;
struct OutdoorMapData;

// A map's faces for the culling decision (game/maps/BackFaceCulling.h), in face order (an outdoor map's BModels one
// after another). Faces the renderers never draw from one side only are ineligible: portals, translucent faces. A face
// invisible at load has no corners: it neither twins another face nor is culled.
std::vector<BackFaceCullingFace> backFaceCullingFaces(const OutdoorMapData &map);
std::vector<BackFaceCullingFace> backFaceCullingFaces(const IndoorMapData &map);

// Boards, wagon sides and bulwarks of outdoor BModels up to this thick count as one back-to-back pair in `twins`.
constexpr float OutdoorSlabThickness = 8.0f;

// Sets every face's backCulled for the world's mode, once when the map loads.
void applyBackFaceCulling(OutdoorMapData &map, BackFaceCulling mode);
void applyBackFaceCulling(IndoorMapData &map, BackFaceCulling mode);
}
