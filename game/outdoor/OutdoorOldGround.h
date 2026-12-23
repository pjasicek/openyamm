#pragma once

#include "game/outdoor/OutdoorMapData.h"
#include "game/outdoor/OutdoorPartyRuntime.h"
#include "game/outdoor/OutdoorWorldRuntime.h"

#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// Saved states of maps whose ground was smoothed since (docs/TERRAIN_SMOOTHING.md). The map ships its old heights
// (<map>.oldheights); what a state holds on the old ground is put on the new one when the map is entered. It goes by
// the height alone, so a state from after the change stays as it is and no save version is needed.

// The heights of a <map>.oldheights file of a map of this side; none, with error, for any other content.
std::optional<std::vector<uint8_t>> parseOldTerrainHeights(
    const std::vector<uint8_t> &bytes, int terrainSide, std::string &error);

// Where something saved at (x, y, z) belongs now: on the new ground when it stood on the old one or would be under
// the new one, else z. inAir: it flies, so only new ground above it moves it.
float heightOnNewGround(const OutdoorMapData &map, float x, float y, float z, bool inAir = false);

// The height of a content mod's object set at z by hand: moved with the ground when it stood by the old ground
// (oldGround) and not by the new one, for which a newer mod may have set it.
int placedHeightOnNewGround(int z, int oldGround, int newGround);

// The saved actors and their homes, floor items, traps and blood, and the saved party.
void moveToNewGround(const OutdoorMapData &map, OutdoorWorldRuntime::Snapshot &snapshot);
void moveToNewGround(const OutdoorMapData &map, OutdoorPartyRuntime::Snapshot &snapshot);
}
