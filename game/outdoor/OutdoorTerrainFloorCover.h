#pragma once

#include <array>
#include <cstdint>
#include <span>
#include <vector>

namespace OpenYAMM::Game
{
struct OutdoorMapData;

// Terrain under building floors (pin 099, Ravenshore's crystal plaza): a horizontal BModel face laid exactly on flat
// ground coincides with the terrain there. The two z-fight, and the terrain's own bake is black under the floor (its
// rays hit the floor at zero distance; tools/lighting/baked_outdoors/README.md "Terrain under building floors"). The
// drawn terrain leaves out what such a floor covers: the same candidates as the bake's terrain_triangles_on_floors
// (faces the bake charts: textured, not invisible, three corners or more, every corner at one height; facing up here)
// over terrain in their plane. The covered pieces are kept apart and drawn only while their floor is hidden (an event
// takes Escaton's crystal and its plaza away).
struct OutdoorTerrainFloor
{
    // The face's index over the map's BModels, one after another (the renderers' face id).
    uint32_t faceId = 0;
    uint32_t bModelIndex = 0;
    uint32_t faceIndex = 0;
    float z = 0.0f;
    // Counter-clockwise seen from above, convex.
    std::vector<std::array<double, 2>> points;
    std::array<double, 2> boundsMin = {0.0, 0.0};
    std::array<double, 2> boundsMax = {0.0, 0.0};
};

// The map's floors that may cover terrain: horizontal, facing up, convex (a non-convex face covers nothing).
std::vector<OutdoorTerrainFloor> collectOutdoorTerrainFloors(const OutdoorMapData &map);

// How far a terrain triangle's corners may lie from a floor's height and still count as in its plane.
constexpr float TerrainFloorPlaneSlack = 1.0f;
// Pieces smaller than this (square units) are slivers of the clipping and dropped.
constexpr double TerrainFloorMinPieceArea = 0.01;

// A convex piece of a terrain triangle, as barycentric weights of the triangle's corners per piece corner.
struct OutdoorTerrainPiece
{
    // The covering floor (index into the floors given), or -1 for a piece left uncovered.
    int32_t floor = -1;
    std::vector<std::array<double, 3>> corners;
};

// Splits a flat terrain triangle (2D corners) by the floors over it: each floor in turn takes what it covers of the
// pieces still uncovered. Returns nothing when no floor covers any of it (the triangle stays as it is). The pieces
// keep the triangle's winding.
std::vector<OutdoorTerrainPiece> splitOutdoorTerrainTriangle(const std::array<std::array<double, 2>, 3> &triangle,
    std::span<const OutdoorTerrainFloor> floors, std::span<const uint32_t> candidates);
}
