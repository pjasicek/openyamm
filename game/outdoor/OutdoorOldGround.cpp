#include "game/outdoor/OutdoorOldGround.h"

#include "game/outdoor/OutdoorGeometryUtils.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdlib>

namespace OpenYAMM::Game
{
namespace
{
constexpr std::array<uint8_t, 8> OldHeightsMagic = {'O', 'Y', 'O', 'H', 1, 0, 0, 0};
// The drawn ground, which creatures and items stand on, lies up to 32 units off the native triangles.
constexpr float StandingTolerance = 48.0f;
}

std::optional<std::vector<uint8_t>> parseOldTerrainHeights(
    const std::vector<uint8_t> &bytes, int terrainSide, std::string &error)
{
    const size_t headerSize = OldHeightsMagic.size() + 4;
    const size_t count = size_t(terrainSide) * size_t(terrainSide);

    if (bytes.size() != headerSize + count || !std::equal(OldHeightsMagic.begin(), OldHeightsMagic.end(), bytes.begin())
        || (uint32_t(bytes[8]) | uint32_t(bytes[9]) << 8 | uint32_t(bytes[10]) << 16 | uint32_t(bytes[11]) << 24)
            != uint32_t(terrainSide))
    {
        error = "not the old heights of a map of this size";
        return std::nullopt;
    }

    return std::vector<uint8_t>(bytes.begin() + ptrdiff_t(headerSize), bytes.end());
}

float heightOnNewGround(const OutdoorMapData &map, float x, float y, float z, bool inAir)
{
    if (map.oldHeightMap.size() != map.heightMap.size() || map.oldHeightMap.empty())
    {
        return z;
    }

    const float oldGround = sampleOutdoorTerrainHeight(map, map.oldHeightMap, x, y);
    const float newGround = sampleOutdoorTerrainHeight(map, x, y);

    // Unchanged ground, or something kept under the old ground on purpose.
    if (std::abs(newGround - oldGround) < 0.5f || z < oldGround - StandingTolerance)
    {
        return z;
    }

    const bool stood = !inAir && z <= oldGround + StandingTolerance;
    return stood || z < newGround ? newGround : z;
}

int placedHeightOnNewGround(int z, int oldGround, int newGround)
{
    const int above = std::abs(z - oldGround);
    return float(above) <= StandingTolerance && above < std::abs(z - newGround) ? z + newGround - oldGround : z;
}

void moveToNewGround(const OutdoorMapData &map, OutdoorWorldRuntime::Snapshot &snapshot)
{
    if (map.oldHeightMap.empty())
    {
        return;
    }

    for (OutdoorWorldRuntime::MapActorState &actor : snapshot.mapActors)
    {
        const bool flies = actor.canFly && !actor.isDead;
        const float z = heightOnNewGround(map, actor.preciseX, actor.preciseY, actor.preciseZ, flies);

        if (z != actor.preciseZ)
        {
            // Its walking state holds the height too: the next step, and a click on a corpse, go by that one.
            actor.movementState.footZ += z - actor.preciseZ;
            actor.movementState.fallStartZ = actor.movementState.footZ;
            actor.movementState.fallDistance = 0.0f;
            actor.preciseZ = z;
            actor.z = int(std::lround(z));
        }

        const float homeZ =
            heightOnNewGround(map, actor.homePreciseX, actor.homePreciseY, actor.homePreciseZ, actor.canFly);

        if (homeZ != actor.homePreciseZ)
        {
            actor.homePreciseZ = homeZ;
            actor.homeZ = int(std::lround(homeZ));
        }
    }

    for (OutdoorWorldRuntime::WorldItemState &item : snapshot.worldItems)
    {
        item.z = heightOnNewGround(map, item.x, item.y, item.z);
        item.initialZ = heightOnNewGround(map, item.initialX, item.initialY, item.initialZ);
    }

    for (OutdoorWorldRuntime::FireSpikeTrapState &trap : snapshot.fireSpikeTraps)
    {
        trap.z = heightOnNewGround(map, trap.x, trap.y, trap.z);
    }

    for (OutdoorWorldRuntime::BloodSplatState &splat : snapshot.bloodSplats)
    {
        splat.z = heightOnNewGround(map, splat.x, splat.y, splat.z);

        for (OutdoorWorldRuntime::BloodSplatState::Vertex &vertex : splat.vertices)
        {
            vertex.z = heightOnNewGround(map, vertex.x, vertex.y, vertex.z);
        }
    }
}

void moveToNewGround(const OutdoorMapData &map, OutdoorPartyRuntime::Snapshot &snapshot)
{
    OutdoorMoveState &state = snapshot.movementState;
    const bool inAir = state.airborne || snapshot.partyMovementState.flying;
    const float footZ = heightOnNewGround(map, state.x, state.y, state.footZ, inAir);

    if (footZ != state.footZ)
    {
        state.footZ = footZ;
        state.fallStartZ = footZ;
        state.fallDistance = 0.0f;
    }
}
}
