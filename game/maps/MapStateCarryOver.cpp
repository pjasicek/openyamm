#include "game/maps/MapStateCarryOver.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <tuple>

namespace OpenYAMM::Game
{
namespace
{
uint64_t mixKey(uint64_t hash, int64_t value)
{
    const uint64_t bits = static_cast<uint64_t>(value);

    for (int byteIndex = 0; byteIndex < 8; ++byteIndex)
    {
        hash ^= (bits >> (byteIndex * 8)) & 0xffu;
        hash *= 0x100000001b3ull;
    }

    return hash;
}

uint64_t outlineKey(const IndoorVertex &first, const IndoorVertex &second)
{
    const bool firstIsLower = std::tie(first.x, first.y, first.z) <= std::tie(second.x, second.y, second.z);
    const IndoorVertex &lower = firstIsLower ? first : second;
    const IndoorVertex &upper = firstIsLower ? second : first;
    uint64_t hash = 0xcbf29ce484222325ull;
    hash = mixKey(hash, lower.x);
    hash = mixKey(hash, lower.y);
    hash = mixKey(hash, lower.z);
    hash = mixKey(hash, upper.x);
    hash = mixKey(hash, upper.y);
    hash = mixKey(hash, upper.z);
    return hash;
}

// The bit order of MapDeltaData::visibleOutlines: the first outline is a byte's highest bit.
uint8_t outlineBit(size_t outlineIndex)
{
    return static_cast<uint8_t>(1u << (7u - outlineIndex % 8));
}
}

std::vector<uint64_t> revealedIndoorOutlineKeys(const IndoorMapData &map, const std::vector<uint8_t> &visibleOutlines)
{
    std::vector<uint64_t> keys;

    for (size_t outlineIndex = 0; outlineIndex < map.outlines.size(); ++outlineIndex)
    {
        const size_t byteIndex = outlineIndex / 8;

        if (byteIndex >= visibleOutlines.size())
        {
            break;
        }

        const IndoorOutline &outline = map.outlines[outlineIndex];

        if ((visibleOutlines[byteIndex] & outlineBit(outlineIndex)) == 0
            || outline.vertex1Id >= map.vertices.size() || outline.vertex2Id >= map.vertices.size())
        {
            continue;
        }

        keys.push_back(outlineKey(map.vertices[outline.vertex1Id], map.vertices[outline.vertex2Id]));
    }

    std::sort(keys.begin(), keys.end());
    keys.erase(std::unique(keys.begin(), keys.end()), keys.end());
    return keys;
}

void revealIndoorOutlinesByKeys(
    const IndoorMapData &map,
    const std::vector<uint64_t> &keys,
    std::vector<uint8_t> &visibleOutlines)
{
    if (keys.empty())
    {
        return;
    }

    const size_t byteCount = (map.outlines.size() + 7) / 8;

    if (visibleOutlines.size() < byteCount)
    {
        visibleOutlines.resize(byteCount, 0);
    }

    for (size_t outlineIndex = 0; outlineIndex < map.outlines.size(); ++outlineIndex)
    {
        const IndoorOutline &outline = map.outlines[outlineIndex];

        if (outline.vertex1Id >= map.vertices.size() || outline.vertex2Id >= map.vertices.size())
        {
            continue;
        }

        const uint64_t key = outlineKey(map.vertices[outline.vertex1Id], map.vertices[outline.vertex2Id]);

        if (std::binary_search(keys.begin(), keys.end(), key))
        {
            visibleOutlines[outlineIndex / 8] |= outlineBit(outlineIndex);
        }
    }
}

std::vector<MapKillMatch> matchKilledMapActors(
    const std::vector<MapActorHome> &previous,
    const std::vector<bool> &killed,
    const std::vector<MapActorHome> &living,
    float tolerance)
{
    std::vector<MapKillMatch> matches;
    std::vector<bool> taken(living.size(), false);
    const auto distanceSquared = [](const MapActorHome &first, const MapActorHome &second)
    {
        const float dx = first.x - second.x;
        const float dy = first.y - second.y;
        const float dz = first.z - second.z;
        return dx * dx + dy * dy + dz * dz;
    };
    const float toleranceSquared = tolerance * tolerance;

    for (size_t previousIndex = 0; previousIndex < previous.size() && previousIndex < killed.size(); ++previousIndex)
    {
        if (!killed[previousIndex])
        {
            continue;
        }

        const MapActorHome &dead = previous[previousIndex];
        size_t best = living.size();
        float bestScore = std::numeric_limits<float>::max();

        for (size_t livingIndex = 0; livingIndex < living.size(); ++livingIndex)
        {
            const MapActorHome &candidate = living[livingIndex];
            const bool sameMonster = candidate.monsterId == dead.monsterId;
            const float candidateDistanceSquared = distanceSquared(candidate, dead);

            if (taken[livingIndex] || candidateDistanceSquared > toleranceSquared
                || candidate.fromSpawnPoint != dead.fromSpawnPoint || !(sameMonster || dead.fromSpawnPoint))
            {
                continue;
            }

            // The same monster first, then the nearest.
            const float score = std::sqrt(candidateDistanceSquared) + (sameMonster ? 0.0f : tolerance);

            if (score < bestScore)
            {
                best = livingIndex;
                bestScore = score;
            }
        }

        if (best < living.size())
        {
            taken[best] = true;
            matches.push_back({best, previousIndex});
        }
    }

    for (size_t livingIndex = 0; livingIndex < living.size(); ++livingIndex)
    {
        if (taken[livingIndex] || !living[livingIndex].fromSpawnPoint)
        {
            continue;
        }

        size_t nearest = previous.size();
        float nearestDistanceSquared = toleranceSquared;

        for (size_t previousIndex = 0; previousIndex < previous.size(); ++previousIndex)
        {
            const float candidateDistanceSquared = distanceSquared(previous[previousIndex], living[livingIndex]);

            if (previous[previousIndex].fromSpawnPoint && candidateDistanceSquared <= nearestDistanceSquared)
            {
                nearest = previousIndex;
                nearestDistanceSquared = candidateDistanceSquared;
            }
        }

        if (nearest < previous.size() && nearest < killed.size() && killed[nearest])
        {
            matches.push_back({livingIndex, std::nullopt});
        }
    }

    return matches;
}
}
