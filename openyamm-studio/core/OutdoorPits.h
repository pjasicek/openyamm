#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Studio
{
// Land the party walks into and cannot walk out of (the modder's report after v3.27, item 8: the party fell into a
// pit at a waterfall's foot). Terrain only, by the game's rules for the party on the ground
// (game/outdoor/OutdoorMovementController.cpp, docs/reverse_engineering/PARTY_SLOPE_CLIMBING.md):
// - the land is the two triangles of each cell, split as the game splits them (north-west to south-east);
// - a triangle whose corners lie more than 512 apart in height is steep (terrainSlopeTooHigh): a party on gentle
//   ground does not step up into one (the floor across the edge stands over it), while a party on a steep one hops
//   up it and may leave it any way;
// - water (the land at the water's level, level) is entered and left like any gentle ground: a walking party does
//   not step in, but it jumps in;
// - every other step between two triangles that share an edge is allowed (down a steep one it slides).
// A model's stairs, ramp or bridge out of a pit is not counted, nor a jump up onto a steep slope.
struct OutdoorPitLand
{
    // Height samples along each side.
    int side = 128;
    // Per node (y * side + x), map units.
    std::vector<double> heights;
    // The square the party walks, map units from the middle each way; 0: the whole map.
    double bounds = 0.0;
    // Per cell (the cell whose north-west corner is the node of the same index): not land, 1 where the world ends
    // (the sketch's `void`). Empty: none.
    std::vector<uint8_t> voidCells;
};

// A pit: triangles the party reaches from its start and from which it cannot walk back to it, side by side.
struct OutdoorPit
{
    // Its middle in the sketch's cells (x east, y south, as `at` is written).
    std::array<double, 2> cell = {0.0, 0.0};
    // How many cells of land it covers (two triangles a cell).
    double cells = 0.0;
    // Its lowest ground: the lowest middle of its triangles, map units.
    double floor = 0.0;
};

// The pits reachable from the party's start (`start` in map units), largest first.
std::vector<OutdoorPit> findOutdoorPits(const OutdoorPitLand &land, const std::array<double, 2> &start);

// Whether a party on the gentle land of `region` (node indices: the triangles with a corner among them) walks out
// to a triangle none of whose corners is in the region: false for a pit.
bool outdoorRegionHasWayOut(const OutdoorPitLand &land, const std::vector<size_t> &region);

// The build's warning for a pit, with what to change.
std::string outdoorPitWarning(const OutdoorPit &pit);
}
