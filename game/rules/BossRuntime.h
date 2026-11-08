#pragma once

#include "game/rules/BossAffixes.h"
#include "game/rules/DoomfallAffixes.h"

#include <cstdint>
#include <cstddef>
#include <optional>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class IGameplayWorldRuntime;
class Party;
struct GameplayActorRulesView;

// Per-map state between updates. Actor ids are local to the loaded world.
class BossRuntime
{
public:
    // allowed, when given, holds the rolled affixes the map permits: an Omnipotent boss spawns no offspring of others.
    void updateHatching(
        IGameplayWorldRuntime &world, uint64_t seed, const std::vector<MawBossAffix> *allowed = nullptr);
    void updateAuras(IGameplayWorldRuntime &world, float deltaSeconds);
    bool shadowNearby() const { return m_shadowNearby; }
    // The powers of Standard's Doomfall bosses that act between blows (DoomfallBossRuntime.cpp).
    void updateDoomfall(IGameplayWorldRuntime &world, float deltaSeconds);
    // Whether a boss may use a power again; if so, not for the next seconds of the rules' clock.
    bool powerReady(uint32_t actorId, DoomfallAffix power, float seconds);
    // A Mudguard slows the party.
    bool mudNearby() const { return m_mudNearby; }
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

    void hatchBoss(IGameplayWorldRuntime &world, uint64_t seed, uint32_t actorId, const HatchingBoss &boss,
        const std::vector<MawBossAffix> *allowed);
    void indexBosses(const IGameplayWorldRuntime &world);
    // What a boss does to the map, on the host; and to the party of this game.
    void updateDoomfallBoss(
        IGameplayWorldRuntime &world, size_t actorIndex, const GameplayActorRulesView &boss, float elapsed);
    void applyDoomfallAuras(IGameplayWorldRuntime &world, Party &party, size_t actorIndex,
        const GameplayActorRulesView &boss, float elapsed);
    std::optional<size_t> woundedBossNear(
        const IGameplayWorldRuntime &world, size_t healerIndex, const GameplayActorRulesView &healer) const;

    size_t m_indexedActors = 0;
    std::vector<size_t> m_bossIndices;
    std::vector<size_t> m_hatchingIndices;
    std::unordered_map<uint32_t, HatchingBoss> m_hatchingBosses;
    std::unordered_map<uint32_t, double> m_healCarry;
    std::vector<std::pair<double, double>> m_leechCarry;
    float m_regenerationSeconds = 0;
    float m_auraSeconds = 0;
    bool m_shadowNearby = false;
    // By actor id and power: when it is ready again on m_powerClock, which turn-based combat moves by the turn.
    std::unordered_map<uint64_t, double> m_powerReadyAt;
    double m_powerClock = 0;
    float m_doomfallSeconds = 0;
    std::unordered_set<uint32_t> m_livingClayey;
    std::unordered_map<uint32_t, double> m_survivorRecoversAt;
    std::vector<std::pair<double, double>> m_doomfallLeechCarry;
    bool m_mudNearby = false;
};
}
