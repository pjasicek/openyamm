#include "game/rules/BossAffixes.h"

#include "engine/Localization.h"
#include "game/rules/CombatRules.h"
#include "game/rules/DoomfallAffixes.h"
#include "game/rules/DoomfallEligibility.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/RandomStreams.h"
#include "game/rules/maw/MawMonsterLevels.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
std::string mawBossAffixName(MawBossAffix affix)
{
    // English identities (badges, actor names); shown through localizedActorName.
    static constexpr std::array<std::string_view, 22> Names = {
        "",
        Engine::trcNoop("monster affix", "Summoner"),
        Engine::trcNoop("monster affix", "Venomous"),
        Engine::trcNoop("monster affix", "Plagueborn"),
        Engine::trcNoop("monster affix", "Fixator"),
        Engine::trcNoop("monster affix", "Exploding"),
        Engine::trcNoop("monster affix", "Thorn"),
        Engine::trcNoop("monster affix", "Reflecting"),
        Engine::trcNoop("monster affix", "Adamantite"),
        Engine::trcNoop("monster affix", "Swapper"),
        Engine::trcNoop("monster affix", "Regenerating"),
        Engine::trcNoop("monster affix", "Puller"),
        Engine::trcNoop("monster affix", "Leecher"),
        Engine::trcNoop("monster affix", "Swift"),
        Engine::trcNoop("monster affix", "Shadow"),
        Engine::trcNoop("monster affix", "Broodlord"),
        Engine::trcNoop("monster affix", "Broodling"),
        Engine::trcNoop("monster affix", "Omnipotent"),
        Engine::trcNoop("monster affix", "Unstoppable"),
        Engine::trcNoop("monster affix", "Berserker"),
        Engine::trcNoop("monster affix", "Cryptic"),
        Engine::trcNoop("monster affix", "Skilled"),
    };
    return size_t(affix) < Names.size() ? std::string(Names[size_t(affix)]) : std::string();
}

std::string bossAffixName(uint8_t bossAffix)
{
    const DoomfallAffixEntry *pDoomfall = findDoomfallAffix(bossAffix);
    return pDoomfall != nullptr ? std::string(pDoomfall->name) : mawBossAffixName(MawBossAffix(bossAffix));
}

MawBossAffix mawBossEffectAffix(const ActorRulesetFacts &facts)
{
    return facts.bossAffix == uint8_t(MawBossAffix::Cryptic) ? MawBossAffix(facts.crypticAffix)
                                                              : MawBossAffix(facts.bossAffix);
}

bool mawHasBossAffix(const ActorRulesetFacts &facts, MawBossAffix affix)
{
    const MawBossAffix effect = mawBossEffectAffix(facts);
    return (affix != MawBossAffix::None && effect == affix)
        || (omnipotentCovers(affix) && effect == MawBossAffix::Omnipotent);
}

bool mawIgnoresCrowdControl(const ActorRulesetFacts &facts)
{
    return mawHasBossAffix(facts, MawBossAffix::Unstoppable);
}

double mawBerserkerDamageMultiplier(int currentHp, int maxHp)
{
    return 2 - std::clamp(double(currentHp) / std::max(maxHp, 1), 0.0, 1.0);
}

void rollBossAffix(ActorRulesetFacts &facts, uint64_t seed, uint8_t forcedAffix, int baseLevel, bool austerity,
    double chances, RandomStream &affix, const std::vector<MawBossAffix> *allowed)
{
    const auto permitted = [allowed](MawBossAffix candidate)
    {
        return allowed == nullptr || std::find(allowed->begin(), allowed->end(), candidate) != allowed->end();
    };
    const auto &pool = allowed != nullptr ? *allowed
                                          : std::vector<MawBossAffix>(RolledBossAffixes.begin(), RolledBossAffixes.end());
    constexpr int BossLevelCap = 255;
    const auto unitDraw = [](RandomStream &stream)
    {
        return double(stream() >> 11) / double(1ull << 53);
    };
    RandomStream stats(randomStreamKey(seed, RandomDomain::BossStats));
    const double healthDraw = unitDraw(stats);
    const double damageDraw = unitDraw(stats);
    facts.bossLevelDraw = float(unitDraw(stats));
    // The health multiplier reads the base level, before the band draw (generateBoss, MON:2999-3008).
    const double cappedLevel = std::min(baseLevel, BossLevelCap);
    const double flatten = austerity ? 4 : 1;
    // A forced affix the map excludes is rolled instead; a forced special one (Broodlord, Broodling, Omnipotent) is
    // never in the rolled list and stays.
    const bool forcedKept = forcedAffix != 0
        && (permitted(MawBossAffix(forcedAffix))
            || std::find(RolledBossAffixes.begin(), RolledBossAffixes.end(), MawBossAffix(forcedAffix))
                == RolledBossAffixes.end());
    facts.bossAffix = forcedKept ? forcedAffix : uint8_t(pool[affix.uniform(0, uint32_t(pool.size() - 1))]);
    // A script's health scale stays on top of the boss's.
    facts.bossHealthMultiplier *=
        float(2.5 * (1 + cappedLevel / BossLevelCap / flatten) * (1 + 0.5 * healthDraw / flatten));
    facts.bossDamageMultiplier = float(1.2 + 0.2 * damageDraw);

    // A Broodlord (1 %) and then an Omnipotent one (0.1 %, over a Broodlord's numbers too).
    if (forcedAffix == 0 && chances > 0)
    {
        if (unitDraw(affix) < 0.01 * chances)
        {
            facts.bossAffix = uint8_t(MawBossAffix::Broodlord);
            facts.bossHealthMultiplier *= 1.5f;
            facts.bossDamageMultiplier = float(1.5 + 0.3 * unitDraw(stats));
        }

        if (unitDraw(affix) < 0.001 * chances)
        {
            facts.bossAffix = uint8_t(MawBossAffix::Omnipotent);
            facts.bossHealthMultiplier *= 4.0f;
            facts.bossDamageMultiplier = float(2 + 0.5 * unitDraw(stats));
        }
    }

    // A Cryptic boss fights with one of the other rolled affixes, drawn from its own stream so the rolls above stay
    // as they were (getCrypticSkill, zzMaw-Monsters.lua:3074-3077, 3192-3209).
    facts.crypticAffix = 0;

    if (facts.bossAffix == uint8_t(MawBossAffix::Cryptic))
    {
        std::vector<MawBossAffix> hiddenPool;

        for (const MawBossAffix candidate : RolledBossAffixes)
        {
            if (candidate != MawBossAffix::Cryptic && permitted(candidate))
            {
                hiddenPool.push_back(candidate);
            }
        }

        RandomStream hidden(randomStreamKey(seed, RandomDomain::BossAffix, uint64_t(MawBossAffix::Cryptic)));

        if (!hiddenPool.empty())
        {
            facts.crypticAffix = uint8_t(hiddenPool[hidden.uniform(0, uint32_t(hiddenPool.size() - 1))]);
        }
    }
}

bool skilledTargetDodges(const ActorRulesetFacts &target, std::mt19937 &rng)
{
    return mawHasBossAffix(target, MawBossAffix::Skilled) && std::uniform_real_distribution<double>(0, 1)(rng) < 0.4;
}

void applyAdamantite(MonsterDamageHit &hit)
{
    if (hit.amount > 0 && mawHasBossAffix(hit.targetFacts, MawBossAffix::Adamantite))
    {
        const double level = std::min(hit.targetFacts.level, 255);
        hit.amount = int(std::round(std::max(hit.amount - 4 * std::pow(level, 1.15), hit.amount / 4.0)));
    }
}

void applyBossAbilities(GameplayMonsterBolsterResult &result, const ActorRulesetFacts &facts)
{
    // A Swift boss moves three times as fast (MAW doubles its step each frame; DEVIATIONS.md 205).
    if (mawHasBossAffix(facts, MawBossAffix::Swift))
    {
        result.moveSpeed = uint16_t(std::min(3 * int(result.moveSpeed), 65535));
    }

    result.moveSpeed = doomfallBaseMoveSpeed(facts, uint16_t(result.moveSpeed));

    // A boss's first spell is cast at its skill times the boss's damage multiplier (generateBoss, MON:3074-3075).
    if (facts.bossAffix != 0 && result.spell1SkillLevel > 0)
    {
        result.spell1SkillLevel = uint32_t(std::floor(result.spell1SkillLevel * facts.bossDamageMultiplier));
    }
}

static bool doomfallBossCandidate(const MapMonsterPlacement &monster, const MonsterTable *pTable)
{
    if (!monster.hostile || monster.named || monster.scripted || monster.protectedActor || monster.uniqueNameId != 0
        || monster.pStats == nullptr || monster.pFacts == nullptr || monster.pFacts->bossAffix != 0
        || monster.pFacts->unique || monster.pStats->aiType == MonsterTable::MonsterAiType::Wimp
        || !doomfallTieredMonster(*monster.pStats))
    {
        return false;
    }

    const MonsterModifierSet *pModifiers = pTable != nullptr ? pTable->findModifiers(monster.pStats->id) : nullptr;
    return pModifiers == nullptr || !pModifiers->boss;
}

static int doomfallBossCount(uint8_t setting, size_t eligible)
{
    constexpr std::array<size_t, 4> PerBoss = {200, 120, 60, 30};

    if (setting == 0 || setting > PerBoss.size() || eligible < 5)
    {
        return 0;
    }

    const size_t rate = PerBoss[setting - 1];
    return std::min(20, int(1 + (eligible - 1) / rate));
}

std::vector<size_t> doomfallBosses(const GameplayBolsterRuntimeContext &context,
    const std::vector<MapMonsterPlacement> &monsters, uint8_t setting, uint64_t seed, double density)
{
    // The group of a monster place_mon makes a boss has that one boss (Amber Island's Julius Cheeser and his wererats).
    std::vector<uint32_t> forcedGroups;

    for (const MapMonsterPlacement &monster : monsters)
    {
        if (monster.forcedBoss && monster.group != 0)
        {
            forcedGroups.push_back(monster.group);
        }
    }

    std::vector<size_t> candidates;

    for (size_t index = 0; index < monsters.size(); ++index)
    {
        const MapMonsterPlacement &monster = monsters[index];

        if (doomfallBossCandidate(monster, context.pMonsterTable)
            && (monster.group == 0
                || std::find(forcedGroups.begin(), forcedGroups.end(), monster.group) == forcedGroups.end()))
        {
            candidates.push_back(index);
        }
    }

    const int count = int(std::ceil(doomfallBossCount(setting, candidates.size()) * density));

    if (count <= 0)
    {
        return {};
    }

    // Prefer C-tier monsters. A world or encounter with no top tier still gets bosses of its own.
    const auto rest = std::partition(candidates.begin(), candidates.end(), [&](size_t index)
    {
        return mawMonsterFamily(context.pMonsterTable, monsters[index].pStats->id).tier == 3;
    });
    const size_t top = size_t(rest - candidates.begin());
    const size_t chosen = std::min(candidates.size(), size_t(count));
    RandomStream selection(seed);

    for (size_t index = 0; index < chosen; ++index)
    {
        const size_t limit = index < top ? top : candidates.size();
        const size_t pick = index + selection.uniform(0, uint32_t(limit - index - 1));
        std::swap(candidates[index], candidates[pick]);
    }

    candidates.resize(chosen);
    return candidates;
}
}
