#pragma once

#include "game/maps/MapDeltaData.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// A map's layout identity (devdocs/SAVED_MAP_STATE_IDENTITY.md): a hash of what its saved state is laid out against,
// computed from the loaded map (MapAssetInfo::layoutIdentity) and recorded with the map's state in a save. Geometry
// (vertex positions, faces with their vertex lists, flags and event cogs, sectors, outlines), doors and movers,
// destructibles, decorations, spawns, outdoor mechanisms and the counts of placed actors, chests and floor items.
// Texture names, lighting, terrain heights, scripts and actor stats are not part of it: changing them keeps saves.
// Never 0, which a save without identities reads as.
uint64_t computeIndoorMapLayoutIdentity(const IndoorMapData &map, const std::optional<MapDeltaData> &initialState);
uint64_t computeOutdoorMapLayoutIdentity(const OutdoorMapData &map, const std::optional<MapDeltaData> &initialState);
// The identity over the map's first bmodelCount BModels only: the one the map had before BModels were added after them.
// faceAttributes, when not empty, stands for the faces' own (flattened over the BModels, MapAssetInfo::
// outdoorLayoutFaceAttributes: the map's as loaded, which its scripts change since).
uint64_t computeOutdoorMapLayoutIdentity(
    const OutdoorMapData &map,
    const std::optional<MapDeltaData> &initialState,
    size_t bmodelCount,
    const std::vector<uint32_t> &faceAttributes = {});

enum class SavedMapStateVerdict
{
    Keep,
    // Saved against another layout of the map: its state is reset.
    ResetChanged,
    // A save from before identities (version 160) of a map whose world rebuilds its maps: its state is reset.
    ResetUnknown,
};

// What happens to a map's saved state when the map is entered. A state without identity (savedIdentity 0, saves
// before version 160) is kept for the native MM6-MM8 worlds, whose maps are the original games' and did not change,
// and reset for every other world (MM9 and newer), whose maps were rebuilt since.
SavedMapStateVerdict judgeSavedMapState(uint64_t savedIdentity, uint64_t currentIdentity, const std::string &worldId);

// Whether an outdoor map's saved state of another identity was saved before the map only gained BModels after its last
// one (a new building), everything else unchanged: the identity over the map's first BModels is the saved one. Such a
// state indexes nothing that moved and is kept; the new BModels' faces take the map's attributes. savedFaceCount is
// the length of the state's face attributes, which tells how many BModels it knew; faceAttributes as above.
bool outdoorMapOnlyGainedBModels(
    uint64_t savedIdentity,
    size_t savedFaceCount,
    const OutdoorMapData &map,
    const std::optional<MapDeltaData> &initialState,
    const std::vector<uint32_t> &faceAttributes = {});
}
