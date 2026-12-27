#include "game/gameplay/GameplayMonsterSpawn.h"

#include "game/events/EvtEnums.h"
#include "game/maps/MapDeltaData.h"
#include "game/party/Party.h"
#include "game/rules/DoomfallEligibility.h"
#include "game/rules/GameRules.h"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace OpenYAMM::Game
{
DoomfallPack doomfallPack(const DoomfallOptions &options, const MonsterTable::MonsterStatsEntry &stats,
    const MapDeltaActor *pPlacement, size_t index, size_t population, float x, float y, float radius)
{
    constexpr uint32_t ProtectedBits = uint32_t(EvtActorAttribute::QuestTarget) | uint32_t(EvtActorAttribute::Invisible)
        | uint32_t(EvtActorAttribute::HasItem);
    // A monster that never walks and was placed by hand is a turret or a guard of one spot; a spawn point's (the
    // Tularean Forest's Treants) is an encounter like any other.
    if (!doomfallTieredMonster(stats) || population >= PackPopulationLimit
        || stats.aiType == MonsterTable::MonsterAiType::Wimp
        || (pPlacement && (stats.movementType == MonsterTable::MonsterMovementType::Stationary
            || pPlacement->npcId || pPlacement->uniqueNameIndex || pPlacement->carriedItemId
            || pPlacement->ally || pPlacement->mm9Ai || pPlacement->mm9SourceObjectIndex || pPlacement->mm9RudeId
            || pPlacement->mm9Guard || pPlacement->mm9Civilian || !pPlacement->mm9CanReceiveDamage
            || pPlacement->posed || pPlacement->immobile || pPlacement->dormant || !pPlacement->respawnsOnRefill
            || !pPlacement->patrolPoints.empty() || (pPlacement->attributes & ProtectedBits) != 0)))
    {
        return {};
    }

    // Distribute fractional additions across the original actors, including one-member encounters.
    const double extra = (pPlacement ? options.reserveFactor() : options.encounterFactor()) - 1.0;
    DoomfallPack pack = {};
    pack.wanted = std::min(PackPopulationLimit - population, size_t((index + 1) * extra) - size_t(index * extra));
    if (!pack.wanted)
    {
        return pack;
    }

    pack.candidates = packCandidates(index, x, y, radius);
    return pack;
}

PackCandidates packCandidates(size_t index, float x, float y, float radius)
{
    PackCandidates candidates;
    // The world's body probe rejects blocked spots. Spread larger groups over wider rings.
    const float step = std::max(144.0f, radius * 2.0f + 32.0f);
    for (size_t i = 0; i < candidates.size(); ++i)
    {
        const float angle = float((i * 3 + index) % 8) * (std::numbers::pi_v<float> / 4.0f);
        const float distance = step * float(1 + i / 8);
        candidates[i] = {std::round(x + distance * std::cos(angle)), std::round(y + distance * std::sin(angle))};
    }
    return candidates;
}

bool applySpawnRules(const GameplayMonsterSpawnRequest &request, const Party *pParty,
    const MonsterTable::MonsterStatsEntry *pStats, ActorRulesetFacts &facts, uint64_t seed)
{
    if (facts.empty())
    {
        if (!request.boss || pParty == nullptr || pParty->doomfall().bosses == 0 || pStats == nullptr)
        {
            return false;
        }

        facts.level = std::max(1, pStats->level);
    }

    facts.level += request.levelBonus;
    facts.familyLevel += request.levelBonus;
    facts.bossHealthMultiplier *= request.healthMultiplier;

    if (request.boss)
    {
        gameRulesFor(pParty).monsters.makeBoss(facts, seed, request.bossAffix);
    }

    return true;
}

int16_t gameplaySpawnMonsterId(
    const GameplayMonsterSpawnRequest &request, std::mt19937_64 &rng, const MonsterTable *pMonsterTable)
{
    const int total = request.tierWeights[0] + request.tierWeights[1] + request.tierWeights[2];

    if (total <= 0 || request.monsterId <= 0)
    {
        return request.monsterId;
    }

    int roll = std::uniform_int_distribution<int>(1, total)(rng);
    int tier = 0;

    while (tier < 2 && roll > request.tierWeights[size_t(tier)])
    {
        roll -= request.tierWeights[size_t(tier)];
        ++tier;
    }

    // A world's row (from 1000) goes by its picture's tier letter; a family without that tier keeps the monster.
    constexpr int WorldMonsterRows = 1000;
    const MonsterTable::MonsterStatsEntry *pStats =
        pMonsterTable != nullptr && request.monsterId >= WorldMonsterRows ? pMonsterTable->findStatsById(request.monsterId)
                                                                          : nullptr;

    if (pStats != nullptr)
    {
        const std::string &picture = pStats->pictureName;

        if (picture.size() < 2 || picture[picture.size() - 2] != ' ' || picture.back() < 'A' || picture.back() > 'C')
        {
            return request.monsterId;
        }

        const std::string tierPicture = picture.substr(0, picture.size() - 1) + char('A' + tier);
        const MonsterTable::MonsterStatsEntry *pTier = pMonsterTable->findStatsByPictureName(tierPicture);
        return pTier != nullptr && pTier->pictureName == tierPicture ? int16_t(pTier->id) : request.monsterId;
    }

    // MM6-MM8's monster ids come in families of three: A, B and C.
    const int familyFirst = (request.monsterId - 1) / 3 * 3 + 1;
    return int16_t(familyFirst + tier);
}

std::array<float, 2> gameplaySpawnOffset(const GameplayMonsterSpawnRequest &request, std::mt19937_64 &rng)
{
    if (request.radius <= 1.0f)
    {
        return {request.x, request.y};
    }

    const float angle = std::uniform_real_distribution<float>(0.0f, 2.0f * std::numbers::pi_v<float>)(rng);
    const float distance = std::uniform_real_distribution<float>(1.0f, request.radius)(rng);
    return {request.x + std::cos(angle) * distance, request.y + std::sin(angle) * distance};
}

std::mt19937_64 gameplaySpawnRng(const GameplayMonsterSpawnRequest &request)
{
    std::random_device device;
    return std::mt19937_64(request.seed != 0 ? request.seed : device() ^ (uint64_t(device()) << 32));
}
}
