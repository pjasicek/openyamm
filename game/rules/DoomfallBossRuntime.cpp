// The powers of Doomfall's bosses that act between blows (DoomfallAffixes.h): auras, healing, blinks and buds.
// Standard's rules run them; devdocs/hotn/MUTATORS.md has the numbers.
#include "game/rules/BossRuntime.h"

#include "engine/Localization.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/tables/MonsterTable.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <random>

namespace OpenYAMM::Game
{
namespace
{
using Affix = DoomfallAffix;

constexpr uint8_t ClayeyBuds = 4;
constexpr uint32_t ClayeyDeathBuds = 5;
constexpr uint8_t HealerSelfHeals = 6;

void announce(IGameplayWorldRuntime &world, const std::string &text)
{
    if (EventRuntimeState *pEventState = world.eventRuntimeState())
    {
        pEventState->statusMessages.push_back(text);
    }
}

bool standing(const Character &member)
{
    return member.health > 0 && !member.conditions.test(size_t(CharacterCondition::Unconscious))
        && !member.conditions.test(size_t(CharacterCondition::Dead))
        && !member.conditions.test(size_t(CharacterCondition::Petrified))
        && !member.conditions.test(size_t(CharacterCondition::Eradicated));
}

// Damage that is no monster's attack roll: the member's resistances and armour still count.
void damageMember(Party &party, size_t memberIndex, int amount, CombatDamageType type, std::mt19937 &rng)
{
    CharacterDamageHit hit = {};
    hit.amount = amount;
    hit.type = type;
    hit.pCharacter = &party.members()[memberIndex];
    hit.pItemTable = party.itemTable();
    hit.pStandardItemEnchantTable = party.standardItemEnchantTable();
    hit.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    hit.partyCount = int(std::max<size_t>(1, party.members().size()));
    hit.pRng = &rng;
    party.applyDamageToMember(memberIndex, party.rules().combat.damageToCharacter(hit), "", true);
}

void spawnBuds(IGameplayWorldRuntime &world, int16_t monsterId, float x, float y, float z, uint32_t count,
    std::mt19937 &rng)
{
    const MawMonsterFamily family = mawMonsterFamily(world.monsterTable(), monsterId);

    for (uint32_t bud = 0; bud < count; ++bud)
    {
        GameplayMonsterSpawnRequest request;
        request.monsterId = int16_t(family.row(std::uniform_int_distribution<int>(1, 100)(rng) <= 80 ? 1 : 2));
        request.x = x;
        request.y = y;
        request.z = z;
        request.radius = 192.0f;
        request.seed = (uint64_t(rng()) << 32) | rng();
        world.spawnMonsters(request);
    }
}

// Beside the party, on the boss's side of it or behind its back as the boss sees it. False where no spot is free.
bool blinkToParty(IGameplayWorldRuntime &world, size_t actorIndex, const GameplayActorRulesView &boss,
    const GameplayWorldPoint &feet, bool behind)
{
    constexpr std::array<float, 7> Turns = {0.0f, 0.4f, -0.4f, 0.8f, -0.8f, 1.2f, -1.2f};
    const float distance = 160.0f + boss.radius;
    const float side = std::atan2(boss.preciseY - feet.y, boss.preciseX - feet.x)
        + (behind ? std::numbers::pi_v<float> : 0.0f);

    for (const float turn : Turns)
    {
        if (world.blinkActorTo(actorIndex, feet.x + std::cos(side + turn) * distance,
                feet.y + std::sin(side + turn) * distance, std::abs(boss.preciseZ - feet.z) + 256.0f))
        {
            return true;
        }
    }

    return false;
}

void backstab(IGameplayWorldRuntime &world, Party &party, const GameplayActorRulesView &boss, std::mt19937 &rng)
{
    std::vector<size_t> victims;

    for (size_t index = 0; index < party.members().size(); ++index)
    {
        if (standing(party.members()[index]))
        {
            victims.push_back(index);
        }
    }

    const MonsterTable *pTable = world.monsterTable();
    const MonsterTable::MonsterStatsEntry *pStats =
        pTable != nullptr ? pTable->findStatsById(boss.monsterId) : nullptr;

    if (victims.empty() || pStats == nullptr)
    {
        return;
    }

    // Twice its blow's average, with the boss's and the difficulty's multipliers.
    const auto &blow = pStats->attack1Damage;
    const double average = blow.diceRolls * (blow.diceSides + 1) / 2.0 + blow.bonus;
    const double damage =
        2 * average * boss.rulesetFacts.bossDamageMultiplier * party.doomfall().factors().damage;
    const size_t victim = victims[std::uniform_int_distribution<size_t>(0, victims.size() - 1)(rng)];
    damageMember(party, victim, int(std::lround(damage)), CombatDamageType::Physical, rng);
    announce(world, Engine::tr("{name} is stabbed in the back!", {{"name", party.members()[victim].displayName()}}));
}

// Puts out the party's buffs of one kind near the boss that forbids them; true when one burned.
bool putOut(Party &party, std::initializer_list<PartyBuffId> buffs)
{
    bool any = false;

    for (const PartyBuffId buff : buffs)
    {
        if (party.hasPartyBuff(buff))
        {
            party.clearPartyBuff(buff);
            any = true;
        }
    }

    return any;
}
}

bool BossRuntime::powerReady(uint32_t actorId, DoomfallAffix power, float seconds)
{
    const auto [ready, first] = m_powerReadyAt.try_emplace(uint64_t(actorId) << 8 | uint8_t(power), 0.0);

    if (!first && m_powerClock < ready->second)
    {
        return false;
    }

    ready->second = m_powerClock + seconds;
    return true;
}

void BossRuntime::updateDoomfall(IGameplayWorldRuntime &world, float deltaSeconds)
{
    constexpr float TickSeconds = 0.25f;
    m_powerClock += deltaSeconds;
    m_doomfallSeconds += deltaSeconds;

    if (m_doomfallSeconds < TickSeconds)
    {
        return;
    }

    const float elapsed = m_doomfallSeconds;
    m_doomfallSeconds = 0;
    m_mudNearby = false;
    indexBosses(world);

    // Buds spawned on the way are no bosses: the list does not grow while it is walked.
    for (size_t i = 0; i < m_bossIndices.size(); ++i)
    {
        GameplayActorRulesView boss = {};

        if (!world.actorRulesView(m_bossIndices[i], boss) || findDoomfallAffix(boss.rulesetFacts.bossAffix) == nullptr)
        {
            continue;
        }

        // The host's map acts once; every party feels the auras at its own place, in its own game.
        if (!world.replica())
        {
            updateDoomfallBoss(world, m_bossIndices[i], boss, elapsed);
        }

        if (!boss.isDead && boss.currentHp > 0 && !boss.partyAlly && world.party() != nullptr)
        {
            applyDoomfallAuras(world, *world.party(), m_bossIndices[i], boss, elapsed);
        }
    }
}

void BossRuntime::updateDoomfallBoss(
    IGameplayWorldRuntime &world, size_t actorIndex, const GameplayActorRulesView &boss, float elapsed)
{
    static thread_local std::mt19937 rng(std::random_device{}());
    const ActorRulesetFacts &facts = boss.rulesetFacts;
    const auto has = [&facts](Affix affix) { return doomfallHasAffix(facts, affix); };

    if (boss.isDead || boss.currentHp <= 0)
    {
        // A Clayey boss seen alive bursts where it last stood.
        if (m_livingClayey.erase(boss.actorId) != 0)
        {
            spawnBuds(world, boss.monsterId, boss.preciseX, boss.preciseY, boss.preciseZ, ClayeyDeathBuds, rng);
            announce(world, Engine::tr("The boss bursts into smaller ones!"));
        }

        return;
    }

    const auto countUse = [&world, actorIndex]()
    {
        if (ActorRulesetFacts *pFacts = world.mutableActorRulesetFacts(actorIndex))
        {
            ++pFacts->bossPowerUses;
        }
    };
    const double share = double(boss.currentHp) / std::max(1, boss.maxHp);

    if (has(Affix::Clayey))
    {
        m_livingClayey.insert(boss.actorId);

        // A bud at 80, 60, 40 and 20 % of its health.
        if (facts.bossPowerUses < ClayeyBuds && share <= 0.8 - 0.2 * facts.bossPowerUses + 1e-6)
        {
            countUse();
            spawnBuds(world, boss.monsterId, boss.preciseX, boss.preciseY, boss.preciseZ, 1, rng);
        }
    }

    if (has(Affix::Regenerating) && boss.currentHp < boss.maxHp)
    {
        double &carry = m_healCarry[boss.actorId];
        carry += 0.02 * boss.maxHp * elapsed / (1 + facts.level / 80.0);
        const int heal = int(carry);
        carry -= heal;

        if (heal > 0)
        {
            world.healMapActor(actorIndex, heal);
        }
    }

    if (has(Affix::Survivor))
    {
        const auto recovery = m_survivorRecoversAt.find(boss.actorId);

        if (recovery != m_survivorRecoversAt.end())
        {
            if (m_powerClock >= recovery->second)
            {
                m_survivorRecoversAt.erase(recovery);
                countUse();
                world.healMapActor(actorIndex, boss.maxHp);
                announce(world, Engine::tr("The Survivor is whole again!"));
            }
        }
        else if (facts.bossPowerUses == 0 && share <= 0.3)
        {
            m_survivorRecoversAt[boss.actorId] = m_powerClock + 10.0;
            announce(world, Engine::tr("The Survivor will recover in 10 seconds!"));
        }
    }

    if (has(Affix::Healer))
    {
        constexpr float HealSeconds = 25.0f;

        if (share < 0.5 && facts.bossPowerUses < HealerSelfHeals)
        {
            if (powerReady(boss.actorId, Affix::Healer, HealSeconds))
            {
                countUse();
                world.healMapActor(actorIndex, std::max(1, boss.maxHp / 4));
            }
        }
        else if (const std::optional<size_t> ally = woundedBossNear(world, actorIndex, boss))
        {
            GameplayActorRulesView other = {};

            if (world.actorRulesView(*ally, other) && powerReady(boss.actorId, Affix::Healer, HealSeconds))
            {
                world.healMapActor(*ally, std::max(1, int(other.maxHp * 0.3)));
            }
        }
    }

    const bool behind = has(Affix::VoidStalker);

    if ((behind || has(Affix::Blinker)) && boss.hostileToParty && boss.hasDetectedParty && !boss.partyAlly)
    {
        constexpr float MinimumDistance = 480.0f;
        constexpr float MaximumDistance = 2000.0f;
        const GameplayWorldPoint feet = world.actorPartyFeet(actorIndex);
        const float distance = std::hypot(boss.preciseX - feet.x, boss.preciseY - feet.y);

        if (distance >= MinimumDistance && distance <= MaximumDistance
            && powerReady(boss.actorId, behind ? Affix::VoidStalker : Affix::Blinker, behind ? 3.0f : 5.0f)
            && blinkToParty(world, actorIndex, boss, feet, behind) && behind && world.party() != nullptr
            && world.actorPartyTarget(actorIndex).player == LocalPlayer)
        {
            backstab(world, *world.party(), boss, rng);
        }
    }
}

std::optional<size_t> BossRuntime::woundedBossNear(
    const IGameplayWorldRuntime &world, size_t healerIndex, const GameplayActorRulesView &healer) const
{
    constexpr float HealerRange = 1200.0f;
    std::optional<size_t> worst;
    double worstShare = 0.999;

    for (const size_t index : m_bossIndices)
    {
        GameplayActorRulesView other = {};

        if (index == healerIndex || !world.actorRulesView(index, other) || other.isDead || other.currentHp <= 0
            || other.partyAlly != healer.partyAlly
            || std::hypot(other.preciseX - healer.preciseX, other.preciseY - healer.preciseY) > HealerRange)
        {
            continue;
        }

        const double share = double(other.currentHp) / std::max(1, other.maxHp);

        if (share < worstShare)
        {
            worst = index;
            worstShare = share;
        }
    }

    return worst;
}

void BossRuntime::applyDoomfallAuras(IGameplayWorldRuntime &world, Party &party, size_t actorIndex,
    const GameplayActorRulesView &boss, float elapsed)
{
    static thread_local std::mt19937 rng(std::random_device{}());
    const ActorRulesetFacts &facts = boss.rulesetFacts;
    const auto has = [&facts](Affix affix) { return doomfallHasAffix(facts, affix); };
    const bool indoor = world.isIndoorMap();
    const float dx = boss.preciseX - world.partyX();
    const float dy = boss.preciseY - world.partyY();
    const float dz = boss.preciseZ - world.partyFootZ();
    const float distance = std::sqrt(dx * dx + dy * dy + dz * dz);
    const bool sensed = distance <= (indoor ? 4096.0f : 6144.0f);

    if (has(Affix::Shadow) && sensed && putOut(party, {PartyBuffId::TorchLight, PartyBuffId::WizardEye}))
    {
        announce(world, Engine::tr("A shadow swallows your light."));
    }

    if (has(Affix::Watcher) && sensed && putOut(party, {PartyBuffId::Invisibility}))
    {
        announce(world, Engine::tr("Something sees through your invisibility."));
    }

    if (has(Affix::Grounder) && sensed && putOut(party, {PartyBuffId::Fly}))
    {
        announce(world, Engine::tr("Something drags you down from the air."));
    }

    if (has(Affix::Demoralizer) && distance <= (indoor ? 3072.0f : 5120.0f))
    {
        bool lost = putOut(party, {PartyBuffId::Heroism});

        for (size_t index = 0; index < party.members().size(); ++index)
        {
            for (const CharacterBuffId buff : {CharacterBuffId::Bless, CharacterBuffId::Heroism})
            {
                if (party.hasCharacterBuff(index, buff))
                {
                    party.clearCharacterBuff(index, buff);
                    lost = true;
                }
            }
        }

        if (lost)
        {
            announce(world, Engine::tr("Your courage fails you."));
        }
    }

    m_mudNearby = m_mudNearby || (has(Affix::Mudguard) && distance <= (indoor ? 900.0f : 1200.0f));

    const bool leecher = has(Affix::Leecher);
    const float leechRange = indoor ? 1280.0f : 1536.0f;

    if ((leecher || has(Affix::ManaLeecher)) && distance < leechRange)
    {
        // At arm's length 10 % of the health and spell points a second, or 20 % of the spell points alone.
        const double closeness = (leechRange - distance) / leechRange;
        const double drain = std::min(1.0, closeness * closeness * elapsed * (leecher ? 0.1 : 0.2));
        int stolen = 0;
        m_doomfallLeechCarry.resize(std::max(m_doomfallLeechCarry.size(), party.members().size()));

        for (size_t index = 0; index < party.members().size(); ++index)
        {
            Character *pMember = party.member(index);

            if (pMember == nullptr || !standing(*pMember))
            {
                continue;
            }

            auto &[healthCarry, manaCarry] = m_doomfallLeechCarry[index];

            if (leecher)
            {
                healthCarry += pMember->maxHealth * drain * ClassWeapons::damageTakenScale(*pMember);
                const int taken = std::min(int(healthCarry), pMember->health - 1);
                healthCarry -= int(healthCarry);
                pMember->health -= taken;
                stolen += taken;
            }

            manaCarry += pMember->spellPoints * drain;
            const int drained = std::min(int(manaCarry), pMember->spellPoints);
            manaCarry -= int(manaCarry);
            pMember->spellPoints -= drained;
        }

        if (stolen > 0 && boss.currentHp < boss.maxHp)
        {
            world.healMapActor(actorIndex, stolen);
        }
    }

    const auto forStanding = [&party](const auto &apply)
    {
        for (size_t index = 0; index < party.members().size(); ++index)
        {
            if (standing(party.members()[index]))
            {
                apply(index);
            }
        }
    };

    if (has(Affix::Immolator) && distance <= 600.0f && powerReady(boss.actorId, Affix::Immolator, 10.0f))
    {
        forStanding([&](size_t index)
        {
            damageMember(party, index, std::max(1, party.members()[index].maxHealth / 10), CombatDamageType::Fire,
                rng);
        });
        announce(world, Engine::tr("A wave of fire bursts from the Immolator!"));
    }

    if (has(Affix::Stinky) && distance <= 1400.0f && powerReady(boss.actorId, Affix::Stinky, 2.0f))
    {
        bool sickened = false;

        forStanding([&](size_t index)
        {
            const bool sick = party.members()[index].conditions.test(size_t(CharacterCondition::PoisonSevere));

            if (!party.rules().combat.immuneToMonsterSpecialAttacks(party.members()[index]))
            {
                party.applyMemberCondition(index, CharacterCondition::PoisonSevere);
                party.applyMemberCondition(index, CharacterCondition::DiseaseSevere);
                sickened = sickened || !sick;
            }
        });

        if (sickened)
        {
            announce(world, Engine::tr("What a stench! It makes you sick."));
        }
    }
}
}
