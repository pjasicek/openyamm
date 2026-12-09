#pragma once

#include "game/indoor/IndoorMapData.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

namespace OpenYAMM::Game
{
// What the party keeps of a map whose saved state is reset because the map was rebuilt since the save
// (devdocs/SAVED_MAP_STATE_IDENTITY.md): the explored automap and the monsters it killed, matched by what a rebuild
// does not move instead of by index.

// The indoor automap lines the party revealed (visibleOutlines, one bit per outline), each as a key of its two end
// points, sorted: a rebuilt map's lines with the same end points are revealed again, whatever their indices.
std::vector<uint64_t> revealedIndoorOutlineKeys(const IndoorMapData &map, const std::vector<uint8_t> &visibleOutlines);
void revealIndoorOutlinesByKeys(
    const IndoorMapData &map,
    const std::vector<uint64_t> &keys,
    std::vector<uint8_t> &visibleOutlines);

// A monster of a map's state where it was placed (its home), to find a killed one again on the rebuilt map.
struct MapActorHome
{
    int16_t monsterId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    // Placed by a spawn point (not by the map itself): a spawn point fills anew with its own count and monster levels.
    bool fromSpawnPoint = false;
};

// A living monster of a fresh state that the party killed in the reset one.
struct MapKillMatch
{
    size_t livingIndex = 0;
    // The killed monster it is, whose corpse it takes; none for another monster of a spawn point the party cleared.
    std::optional<size_t> previousIndex;
};

// The living monsters of a fresh state (living) that the party killed in the reset state (previous, with killed per
// entry). First each killed one takes the nearest living one not yet taken within `tolerance` of its home: a placed
// one the same placed monster, a spawn point's any spawn point monster (it rolls its level anew), the same one
// first. Then a spawn point's living monster dies too when the nearest of the previous spawn point monsters within
// `tolerance` was killed: a cleared spawn point stays clear, whatever count it rolled.
std::vector<MapKillMatch> matchKilledMapActors(
    const std::vector<MapActorHome> &previous,
    const std::vector<bool> &killed,
    const std::vector<MapActorHome> &living,
    float tolerance);
}
