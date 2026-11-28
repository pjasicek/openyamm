#pragma once

#include <array>
#include <cstdint>
#include <string_view>

namespace OpenYAMM::Game
{
// One ward link the world draws (WorldFxSystem::syncWardLinks): a beam from what holds a ward up (a link-emitting
// actor, a map's destructible ward source) to the actor it wards, while both stand.
struct GameplayWardLink
{
    // Stable while the pair holds: the source (WardLinkObjectBit set: a map object's id) and the warded actor index.
    static constexpr uint64_t WardLinkObjectBit = uint64_t(1) << 63;
    uint64_t key = 0;
    // The beam effect; it points into data that lives as long as the map (a shield profile, a scene entry).
    std::string_view effectId;
    std::array<float, 3> from = {};
    std::array<float, 3> to = {};
};
}
