#include "game/rules/BossRuntime.h"

#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/maw/MawMonsterLevels.h"

#include <algorithm>
#include <cmath>
#include <random>

namespace OpenYAMM::Game
{
namespace
{
// MAW's special bosses, which hatch or spawn others on death.
bool specialBoss(uint8_t affix)
{
    return affix == uint8_t(MawBossAffix::Broodlord) || affix == uint8_t(MawBossAffix::Broodling)
        || affix == uint8_t(MawBossAffix::Omnipotent);
}
}

void BossRuntime::hatchBoss(IGameplayWorldRuntime &world, uint64_t seed, uint32_t actorId, const HatchingBoss &boss,
    const std::vector<MawBossAffix> *allowed)
{
    std::mt19937_64 rng(seed ^ (uint64_t(actorId) * 0x9e3779b97f4a7c15ull));
    GameplayMonsterSpawnRequest request;
    request.x = boss.x;
    request.y = boss.y;
    request.z = boss.z;
    request.radius = 256;
    request.boss = true;
    request.moveSpeed = 350;
    const MawMonsterFamily family = mawMonsterFamily(world.monsterTable(), boss.monsterId);
    const uint8_t tier = family.tier;
    const int16_t familyC = int16_t(family.row(3));

    if (boss.affix == uint8_t(MawBossAffix::Omnipotent))
    {
        for (const MawBossAffix affix : RolledBossAffixes)
        {
            // Not the later four (OmnipotentExcluded, zzMaw-Monsters.lua:4149-4154).
            if (!omnipotentCovers(affix)
                || (allowed != nullptr && std::find(allowed->begin(), allowed->end(), affix) == allowed->end()))
            {
                continue;
            }

            request.monsterId = familyC;
            request.bossAffix = uint8_t(affix);
            request.seed = rng();
            world.spawnMonsters(request);
        }
    }

    // A missing lower tier must end the chain, or a one-row family would hatch itself forever.
    if (boss.affix == uint8_t(MawBossAffix::Broodling) && (tier <= 1 || family.rows[tier - 2] == 0))
    {
        return;
    }

    request.monsterId = boss.affix == uint8_t(MawBossAffix::Broodling) ? int16_t(family.row(tier - 1)) : familyC;
    request.count = 3;
    request.bossAffix = uint8_t(MawBossAffix::Broodling);
    request.seed = rng();
    world.spawnMonsters(request);
}

void BossRuntime::invalidateActorIndex()
{
    m_bossIndices.clear();
    m_hatchingIndices.clear();
    m_indexedActors = 0;
}

void BossRuntime::indexBosses(const IGameplayWorldRuntime &world)
{
    const size_t count = world.mapActorCount();
    if (count < m_indexedActors)
    {
        invalidateActorIndex();
    }

    for (; m_indexedActors < count; ++m_indexedActors)
    {
        GameplayActorRulesView actor = {};
        if (world.actorRulesView(m_indexedActors, actor) && actor.rulesetFacts.bossAffix != 0)
        {
            m_bossIndices.push_back(m_indexedActors);
            if (specialBoss(actor.rulesetFacts.bossAffix))
            {
                m_hatchingIndices.push_back(m_indexedActors);
            }
        }
    }
}

void BossRuntime::updateHatching(
    IGameplayWorldRuntime &world, uint64_t seed, const std::vector<MawBossAffix> *allowed)
{
    if (world.replica())
    {
        return;
    }

    // The special bosses seen alive hatch when they are found dead.
    indexBosses(world);
    for (size_t i = 0; i < m_hatchingIndices.size(); ++i)
    {
        const size_t actorIndex = m_hatchingIndices[i];
        GameplayActorRulesView state = {};

        if (!world.actorRulesView(actorIndex, state)
            || !specialBoss(state.rulesetFacts.bossAffix))
        {
            continue;
        }

        if (!state.isDead && state.currentHp > 0)
        {
            m_hatchingBosses[state.actorId] = HatchingBoss{
                state.monsterId, state.rulesetFacts.bossAffix, state.preciseX, state.preciseY, state.preciseZ};
            continue;
        }

        const auto hatching = m_hatchingBosses.find(state.actorId);

        if (hatching != m_hatchingBosses.end() && hatching->second.monsterId == state.monsterId)
        {
            const HatchingBoss boss = hatching->second;
            m_hatchingBosses.erase(hatching);
            hatchBoss(world, seed, state.actorId, boss, allowed);
            // A hatch can append more Broodlings. Observe them alive in this pass too.
            indexBosses(world);
        }
    }
}

void BossRuntime::updateAuras(IGameplayWorldRuntime &world, float deltaSeconds)
{
    constexpr float RegenerationTickSeconds = 0.1f;
    constexpr float AuraTickSeconds = 0.5f;
    constexpr float LeecherRange = 1500.0f;
    constexpr float ShadowRange = 2000.0f;
    constexpr double LevelCap = 255;

    Party *pParty = world.party();
    m_regenerationSeconds += deltaSeconds;
    m_auraSeconds += deltaSeconds;
    const int regenerationTicks = int(m_regenerationSeconds / RegenerationTickSeconds);
    const bool auraTick = m_auraSeconds >= AuraTickSeconds;
    m_regenerationSeconds -= float(regenerationTicks) * RegenerationTickSeconds;
    m_auraSeconds = auraTick ? 0.0f : m_auraSeconds;
    // The host heals the boss once. Each party feels Leecher and Shadow at its own position.
    const bool regenerate = regenerationTicks > 0 && !world.replica();
    if (!regenerate && !auraTick)
    {
        return;
    }

    // Every Leecher (and Omnipotent) boss in range drains on its own (leecher, MON:3390-3428).
    std::vector<double> leechStrengths;
    bool shadowNearby = false;

    indexBosses(world);
    for (size_t actorIndex : m_bossIndices)
    {
        GameplayActorRulesView state = {};

        if (!world.actorRulesView(actorIndex, state) || state.rulesetFacts.bossAffix == 0 || state.isDead
            || state.currentHp <= 0)
        {
            continue;
        }

        const ActorRulesetFacts &facts = state.rulesetFacts;

        if (regenerate && mawHasBossAffix(facts, MawBossAffix::Regenerating))
        {
            double &carry = m_healCarry[state.actorId];
            // It regenerates once the party hit it, 1 % slower for each percent of its health dealt, counted with the
            // actor (FCOR-2-6; MAW: for each hit, DEVIATIONS 201).
            const double percentDealt = facts.regeneratingDamage / 100.0;

            if (facts.regeneratingDamage > 0)
            {
                const double level = std::min(double(state.rulesetFacts.level), LevelCap);
                carry += regenerationTicks * 0.01 * state.maxHp * std::pow(0.99, percentDealt)
                    / (1 + level / 50);
                const int heal = int(carry);
                carry -= heal;

                if (heal > 0)
                {
                    world.healMapActor(actorIndex, heal);
                }
            }
        }

        if (!auraTick || pParty == nullptr)
        {
            continue;
        }

        const float dx = state.preciseX - world.partyX();
        const float dy = state.preciseY - world.partyY();
        const float dz = state.preciseZ - world.partyFootZ();
        const float distance = std::sqrt(dx * dx + dy * dy + dz * dz);

        if (mawHasBossAffix(facts, MawBossAffix::Leecher) && distance < LeecherRange)
        {
            const double closeness = (LeecherRange - distance) / LeecherRange;
            leechStrengths.push_back(closeness * closeness * 0.05);
        }

        shadowNearby = shadowNearby || (mawHasBossAffix(facts, MawBossAffix::Shadow) && distance < ShadowRange);
    }

    if (pParty == nullptr || !auraTick)
    {
        return;
    }

    m_leechCarry.resize(pParty->members().size());

    for (const double strength : leechStrengths)
    {
        for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
        {
            Character *pMember = pParty->member(memberIndex);
            auto &[healthCarry, manaCarry] = m_leechCarry[memberIndex];

            if (pMember == nullptr)
            {
                continue;
            }

            // Fractions carry to the next tick; spell points drain even from a member below one hit point.
            if (pMember->health >= 1)
            {
                // A class's share more of every damage (the Barbarian's 15 %) takes the leech too.
                healthCarry += pMember->maxHealth * strength * ClassWeapons::damageTakenScale(*pMember);
                const int taken = int(std::floor(healthCarry));
                pMember->health = std::max(1, pMember->health - taken);
                healthCarry -= taken;
            }

            manaCarry += pMember->spellPoints * strength;
            const int drained = int(std::floor(manaCarry));
            pMember->spellPoints = std::max(0, pMember->spellPoints - drained);
            manaCarry -= drained;
        }
    }

    // The aura pass leaves Wizard Eye off while the Shadow is near.
    m_shadowNearby = shadowNearby;

    if (shadowNearby && pParty->hasPartyBuff(PartyBuffId::WizardEye))
    {
        pParty->clearPartyBuff(PartyBuffId::WizardEye);
    }
}
}
