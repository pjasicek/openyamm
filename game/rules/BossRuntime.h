#pragma once

#include <cstdint>
#include <cstddef>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class IGameplayWorldRuntime;

// Per-map state between updates. Actor ids are local to the loaded world.
class BossRuntime
{
public:
    void updateHatching(IGameplayWorldRuntime &world, uint64_t seed);
    void updateAuras(IGameplayWorldRuntime &world, float deltaSeconds);
    bool shadowNearby() const { return m_shadowNearby; }
    // Appends are picked up automatically. Rebuild after replacing existing actors or changing their affixes.
    void invalidateActorIndex();

private:
    // A Broodlord, Broodling or Omnipotent boss seen alive, where it last stood.
    struct HatchingBoss
    {
        int16_t monsterId = 0;
        uint8_t affix = 0;
        float x = 0;
        float y = 0;
        float z = 0;
    };

    void hatchBoss(IGameplayWorldRuntime &world, uint64_t seed, uint32_t actorId, const HatchingBoss &boss);
    void indexBosses(const IGameplayWorldRuntime &world);

    size_t m_indexedActors = 0;
    std::vector<size_t> m_bossIndices;
    std::vector<size_t> m_hatchingIndices;
    std::unordered_map<uint32_t, HatchingBoss> m_hatchingBosses;
    std::unordered_map<uint32_t, double> m_healCarry;
    std::vector<std::pair<double, double>> m_leechCarry;
    float m_regenerationSeconds = 0;
    float m_auraSeconds = 0;
    bool m_shadowNearby = false;
};
}
