#include "game/rules/DoomfallAffixes.h"

#include "engine/Localization.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/rules/ActorRulesetFacts.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/BossRuntime.h"
#include "game/rules/CombatRules.h"
#include "game/rules/RandomStreams.h"
#include "game/rules/maw/MawMonsterLevels.h"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using Affix = DoomfallAffix;

constexpr std::array<DoomfallAffixEntry, 55> Entries = {{
    {Affix::Berserker, Engine::trcNoop("monster affix", "Berserker")},
    {Affix::Bleeder, Engine::trcNoop("monster affix", "Bleeder")},
    {Affix::Blinker, Engine::trcNoop("monster affix", "Blinker")},
    {Affix::Brewmaster, Engine::trcNoop("monster affix", "Brewmaster")},
    {Affix::Clayey, Engine::trcNoop("monster affix", "Clayey")},
    {Affix::Demoralizer, Engine::trcNoop("monster affix", "Demoralizer")},
    {Affix::Diamondskin, Engine::trcNoop("monster affix", "Diamondskin")},
    {Affix::Elusive, Engine::trcNoop("monster affix", "Elusive")},
    {Affix::Enfeebler, Engine::trcNoop("monster affix", "Enfeebler")},
    {Affix::Grounder, Engine::trcNoop("monster affix", "Grounder")},
    {Affix::Healer, Engine::trcNoop("monster affix", "Healer")},
    {Affix::Horror, Engine::trcNoop("monster affix", "Horror")},
    {Affix::Immolator, Engine::trcNoop("monster affix", "Immolator")},
    {Affix::Ironram, Engine::trcNoop("monster affix", "Ironram")},
    {Affix::Leecher, Engine::trcNoop("monster affix", "Leecher")},
    {Affix::Lifedrinker, Engine::trcNoop("monster affix", "Lifedrinker")},
    {Affix::ManaLeecher, Engine::trcNoop("monster affix", "Mana Leecher")},
    {Affix::ManaVampire, Engine::trcNoop("monster affix", "Mana Vampire")},
    {Affix::Morpheus, Engine::trcNoop("monster affix", "Morpheus")},
    {Affix::Mudguard, Engine::trcNoop("monster affix", "Mudguard")},
    {Affix::Paralyser, Engine::trcNoop("monster affix", "Paralyser")},
    {Affix::Petrifier, Engine::trcNoop("monster affix", "Petrifier")},
    {Affix::Plagueborn, Engine::trcNoop("monster affix", "Plagueborn")},
    {Affix::Puller, Engine::trcNoop("monster affix", "Puller")},
    {Affix::Punisher, Engine::trcNoop("monster affix", "Punisher")},
    {Affix::Reflecting, Engine::trcNoop("monster affix", "Reflecting")},
    {Affix::Regenerating, Engine::trcNoop("monster affix", "Regenerating")},
    {Affix::Shadow, Engine::trcNoop("monster affix", "Shadow")},
    {Affix::Skyshaker, Engine::trcNoop("monster affix", "Skyshaker")},
    {Affix::Smasher, Engine::trcNoop("monster affix", "Smasher")},
    {Affix::Souldrinker, Engine::trcNoop("monster affix", "Souldrinker")},
    {Affix::Stinky, Engine::trcNoop("monster affix", "Stinky")},
    {Affix::Stormshell, Engine::trcNoop("monster affix", "Stormshell")},
    {Affix::Summoner, Engine::trcNoop("monster affix", "Summoner")},
    {Affix::Survivor, Engine::trcNoop("monster affix", "Survivor")},
    {Affix::Swapper, Engine::trcNoop("monster affix", "Swapper")},
    {Affix::Swift, Engine::trcNoop("monster affix", "Swift")},
    {Affix::Terror, Engine::trcNoop("monster affix", "Terror")},
    {Affix::Thorn, Engine::trcNoop("monster affix", "Thorn")},
    {Affix::Venomous, Engine::trcNoop("monster affix", "Venomous")},
    {Affix::VoidStalker, Engine::trcNoop("monster affix", "Void Stalker")},
    {Affix::Voodoo, Engine::trcNoop("monster affix", "Voodoo")},
    {Affix::Watcher, Engine::trcNoop("monster affix", "Watcher")},
    {Affix::EliteDestroyer, Engine::trcNoop("monster affix", "Elite Destroyer"),
        {Affix::Puller, Affix::Berserker, Affix::Punisher}, 1.25f},
    {Affix::EliteMassacror, Engine::trcNoop("monster affix", "Elite Massacror"),
        {Affix::Swift, Affix::Bleeder, Affix::Ironram}, 1.25f},
    {Affix::EliteGladiator, Engine::trcNoop("monster affix", "Elite Gladiator"),
        {Affix::Elusive, Affix::Lifedrinker, Affix::Survivor}, 1.25f},
    {Affix::EliteLordOfTheMarshes, Engine::trcNoop("monster affix", "Elite Marshlord"),
        {Affix::Mudguard, Affix::Clayey, Affix::Shadow}, 1.25f},
    {Affix::EliteBonecrusher, Engine::trcNoop("monster affix", "Elite Bonecrusher"),
        {Affix::Smasher, Affix::Skyshaker, Affix::Berserker}, 1.25f},
    {Affix::EliteBastion, Engine::trcNoop("monster affix", "Elite Bastion"),
        {Affix::Stormshell, Affix::Regenerating, Affix::Survivor}, 1.25f},
    {Affix::ElitePhantom, Engine::trcNoop("monster affix", "Elite Phantom"),
        {Affix::VoidStalker, Affix::Shadow, Affix::Terror, Affix::Elusive}, 1.25f},
    {Affix::EliteWarbringer, Engine::trcNoop("monster affix", "Elite Warbringer"),
        {Affix::Demoralizer, Affix::Berserker, Affix::Bleeder}, 1.25f},
    {Affix::EliteRadioactive, Engine::trcNoop("monster affix", "Elite Radioactive"),
        {Affix::Venomous, Affix::Plagueborn, Affix::Leecher}, 1.25f},
    {Affix::EliteSpectralOverlord, Engine::trcNoop("monster affix", "Elite Spectral Overlord"),
        {Affix::VoidStalker, Affix::ManaVampire, Affix::Lifedrinker}, 1.25f},
    {Affix::EliteColossus, Engine::trcNoop("monster affix", "Elite Colossus"),
        {Affix::Smasher, Affix::Clayey}, 1.5f},
    {Affix::EliteMonstrous, Engine::trcNoop("monster affix", "Elite Monstrous"),
        {Affix::Horror, Affix::Lifedrinker}, 1.5f},
}};

constexpr size_t EliteCount = 12;
constexpr size_t SingleCount = Entries.size() - EliteCount;

// ActorRulesetFacts::bossPowerUses counts one power's uses, so no elite may have two powers that need it.
constexpr bool onePowerCountsUses()
{
    for (const DoomfallAffixEntry &entry : Entries)
    {
        int counting = 0;

        for (const Affix power : entry.powers)
        {
            counting += power == Affix::Clayey || power == Affix::Healer || power == Affix::Survivor ? 1 : 0;
        }

        if (counting > 1)
        {
            return false;
        }
    }

    return true;
}

static_assert(onePowerCountsUses());

double unitRoll(std::mt19937 &rng)
{
    return std::uniform_real_distribution<double>(0, 1)(rng);
}

// Throws the party as the event Jump does: the elevation in a 2048-step turn.
void throwParty(IGameplayWorldRuntime &world, float heading, float speed, float elevationSteps)
{
    const float elevation = elevationSteps / 2048.0f * 2.0f * std::numbers::pi_v<float>;
    world.launchParty(heading, speed * std::cos(elevation), speed * std::sin(elevation));
}

void jumpPartyAt(IGameplayWorldRuntime &world, float x, float y)
{
    throwParty(world, std::atan2(y - world.partyY(), x - world.partyX()), 1000.0f, 128.0f);
}

void announce(IGameplayWorldRuntime &world, const std::string &text)
{
    if (EventRuntimeState *pEventState = world.eventRuntimeState())
    {
        pEventState->statusMessages.push_back(text);
    }
}

// A Summoner calls a weaker one of its family, unless six already stand around the spot.
bool summonerCrowded(const IGameplayWorldRuntime &world, const GameplayRuntimeActorState &boss,
    const GameplayWorldPoint &partyFeet)
{
    constexpr float NearbyRadius = 768.0f;
    constexpr int NearbyLimit = 6;
    const MawMonsterFamily family = mawMonsterFamily(world.monsterTable(), boss.monsterId);
    const float x = (boss.preciseX + partyFeet.x) / 2;
    const float y = (boss.preciseY + partyFeet.y) / 2;
    int nearby = 0;

    for (size_t index = 0; index < world.mapActorCount(); ++index)
    {
        GameplayActorRulesView other = {};

        if (world.actorRulesView(index, other) && !other.isDead && other.currentHp > 0
            && other.rulesetFacts.bossAffix == 0
            && (other.monsterId == family.row(1) || other.monsterId == family.row(2))
            && std::hypot(other.preciseX - x, other.preciseY - y) <= NearbyRadius && ++nearby >= NearbyLimit)
        {
            return true;
        }
    }

    return false;
}

// A Swapper's swap also shuffles up to three pairs of the monsters around it.
void shuffleMonstersAround(IGameplayWorldRuntime &world, size_t bossIndex, float x, float y)
{
    constexpr float ShuffleRadius = 3000.0f;
    constexpr size_t ShuffledMonsters = 6;
    std::vector<size_t> pool;

    for (size_t index = 0; index < world.mapActorCount() && pool.size() < ShuffledMonsters; ++index)
    {
        GameplayActorRulesView other = {};

        if (index != bossIndex && world.actorRulesView(index, other) && !other.isDead && other.currentHp > 0
            && !other.isInvisible && other.hostileToParty && !other.partyAlly && other.rulesetFacts.bossAffix == 0
            && std::hypot(other.preciseX - x, other.preciseY - y) <= ShuffleRadius)
        {
            pool.push_back(index);
        }
    }

    for (size_t pair = 0; pair + 1 < pool.size(); pair += 2)
    {
        world.swapActorPlaces(pool[pair], pool[pair + 1]);
    }
}

struct ConditionOnHit
{
    Affix affix;
    CharacterCondition condition;
    double chance;
};

constexpr std::array<ConditionOnHit, 10> ConditionsOnHit = {{
    {Affix::Enfeebler, CharacterCondition::Weak, 1.0},
    {Affix::Morpheus, CharacterCondition::Asleep, 1.0},
    {Affix::Terror, CharacterCondition::Fear, 1.0},
    {Affix::Brewmaster, CharacterCondition::Drunk, 1.0},
    {Affix::Horror, CharacterCondition::Insane, 1.0},
    {Affix::Venomous, CharacterCondition::PoisonSevere, 1.0},
    {Affix::Plagueborn, CharacterCondition::DiseaseSevere, 1.0},
    {Affix::Paralyser, CharacterCondition::Paralyzed, 0.5},
    {Affix::Petrifier, CharacterCondition::Petrified, 0.5},
    {Affix::Voodoo, CharacterCondition::Zombie, 0.5},
}};
}

std::span<const DoomfallAffixEntry> doomfallAffixes()
{
    return Entries;
}

const DoomfallAffixEntry *findDoomfallAffix(uint8_t bossAffix)
{
    size_t index = Entries.size();

    if (bossAffix >= uint8_t(Affix::EliteDestroyer))
    {
        index = SingleCount + bossAffix - uint8_t(Affix::EliteDestroyer);
    }
    else if (bossAffix >= uint8_t(Affix::Berserker) && size_t(bossAffix - uint8_t(Affix::Berserker)) < SingleCount)
    {
        index = bossAffix - uint8_t(Affix::Berserker);
    }

    return index < Entries.size() ? &Entries[index] : nullptr;
}

bool doomfallHasAffix(const ActorRulesetFacts &facts, DoomfallAffix affix)
{
    if (affix == Affix::None || facts.bossAffix < uint8_t(Affix::Berserker))
    {
        return false;
    }

    if (facts.bossAffix == uint8_t(affix))
    {
        return true;
    }

    const DoomfallAffixEntry *pEntry = findDoomfallAffix(facts.bossAffix);
    return pEntry != nullptr && std::find(pEntry->powers.begin(), pEntry->powers.end(), affix) != pEntry->powers.end();
}

DoomfallAffix rollDoomfallAffix(RandomStream &random)
{
    if (random.uniform(1, 100) <= 15)
    {
        return Entries[SingleCount + random.uniform(0, uint32_t(EliteCount - 1))].affix;
    }

    const auto weight = [](const DoomfallAffixEntry &entry) { return entry.affix == Affix::Stinky ? 1u : 10u; };
    uint32_t total = 0;

    for (size_t index = 0; index < SingleCount; ++index)
    {
        total += weight(Entries[index]);
    }

    uint32_t roll = random.uniform(1, total);

    for (size_t index = 0; index < SingleCount; ++index)
    {
        if (roll <= weight(Entries[index]))
        {
            return Entries[index].affix;
        }

        roll -= weight(Entries[index]);
    }

    return Affix::Terror;
}

uint16_t doomfallBaseMoveSpeed(const ActorRulesetFacts &facts, uint16_t moveSpeed)
{
    if (!doomfallHasAffix(facts, Affix::Swift) || moveSpeed == 0)
    {
        return moveSpeed;
    }

    return uint16_t(std::clamp(int(moveSpeed) * 7 / 4, 250, 65535));
}

float doomfallMoveSpeedFactor(const ActorRulesetFacts &facts, int currentHp, int maxHp)
{
    return doomfallHasAffix(facts, Affix::Berserker) && maxHp > 0 && currentHp * 10LL < maxHp * 3LL ? 1.25f : 1.0f;
}

double doomfallBerserkerFactor(double healthShare)
{
    constexpr double AtThirty = 1.56;
    constexpr double Highest = 2.5;
    const double share = std::clamp(healthShare, 0.0, 1.0);

    if (share >= 0.3)
    {
        return 1 + 0.8 * (1 - share);
    }

    const double steep = std::min((0.3 - share) / 0.2, 1.0);
    return AtThirty + (Highest - AtThirty) * steep * steep;
}

void applyDoomfallWards(MonsterDamageHit &hit)
{
    const ActorRulesetFacts &facts = hit.targetFacts;

    if (hit.amount <= 0 || findDoomfallAffix(facts.bossAffix) == nullptr)
    {
        return;
    }

    const auto nothingLands = [&hit]()
    {
        hit.amount = 0;
        hit.weaponElements.reset();
    };

    if (doomfallHasAffix(facts, Affix::Elusive) && hit.pRng != nullptr && unitRoll(*hit.pRng) < 0.33)
    {
        nothingLands();
        return;
    }

    const int elements = hit.weaponElements ? hit.weaponElements->total() : 0;

    if (doomfallHasAffix(facts, Affix::Stormshell))
    {
        // Only physical damage passes: a weapon's blow loses its elements, everything else does nothing.
        if (hit.type != CombatDamageType::Physical)
        {
            nothingLands();
            return;
        }

        hit.amount = std::max(0, hit.amount - elements);
        hit.weaponElements.reset();
    }
    else if (doomfallHasAffix(facts, Affix::Diamondskin) && hit.type == CombatDamageType::Physical)
    {
        const double physical = std::max(0, hit.amount - elements);
        const double ward = 2.2 * std::pow(std::max(1, facts.level), 1.05);
        hit.amount = int(std::lround(std::max(physical - ward, physical * 0.45))) + elements;
    }
}

void applyDoomfallBlow(CharacterDamageHit &hit)
{
    if (doomfallHasAffix(hit.attackerFacts, Affix::Berserker) && hit.attackerMaxHp > 0)
    {
        hit.amount = int(std::lround(
            hit.amount * doomfallBerserkerFactor(double(hit.attackerCurrentHp) / hit.attackerMaxHp)));
    }

    if (doomfallHasAffix(hit.attackerFacts, Affix::Smasher) && hit.pRng != nullptr && unitRoll(*hit.pRng) < 0.33)
    {
        hit.amount *= 3;
    }
}

void applyDoomfallHitEffects(Party &party, IGameplayWorldRuntime *pWorld, size_t memberIndex,
    const ActorRulesetFacts &facts, size_t actorIndex, const GameplayRuntimeActorState &actor, CombatDamageType type,
    bool specialAttacksLand, bool ownBodyStruck, std::mt19937 &rng)
{
    Character *pMember = party.combatant(memberIndex);

    if (pMember == nullptr || findDoomfallAffix(facts.bossAffix) == nullptr)
    {
        return;
    }

    const auto has = [&facts](Affix affix) { return doomfallHasAffix(facts, affix); };

    if (has(Affix::Bleeder))
    {
        party.applyDamageToMember(memberIndex, int(std::lround(pMember->maxHealth * 0.1)), "", true);
    }

    if (specialAttacksLand)
    {
        // Past Protection from Magic, as MAW's Venomous and Plagueborn; a member immune to the condition is spared.
        for (const ConditionOnHit &onHit : ConditionsOnHit)
        {
            if (has(onHit.affix) && (onHit.chance >= 1 || unitRoll(rng) < onHit.chance))
            {
                party.applyMemberCondition(memberIndex, onHit.condition);
            }
        }

        // The blow must leave its victim standing: a Punisher finishes the weakened, not the fallen.
        if (has(Affix::Punisher) && type == CombatDamageType::Physical && pMember->health > 0
            && pMember->health * 10LL <= pMember->maxHealth * 3LL)
        {
            party.applyMemberCondition(memberIndex, CharacterCondition::Eradicated);
        }

        if (has(Affix::ManaVampire))
        {
            pMember->spellPoints = 0;
        }

        if (has(Affix::Souldrinker))
        {
            ++pMember->ageModifier;
        }
    }

    if (pWorld == nullptr)
    {
        return;
    }

    BossRuntime &bosses = pWorld->bossRuntime();

    // Once for an attack that strikes the whole party.
    if (has(Affix::Lifedrinker) && bosses.powerReady(actor.actorId, Affix::Lifedrinker, 0.5f))
    {
        pWorld->healMapActor(actorIndex, std::max(1, int(actor.maxHp * 0.07)));
    }

    if (has(Affix::Summoner) && unitRoll(rng) < 0.5)
    {
        const GameplayWorldPoint feet = pWorld->actorPartyFeet(actorIndex);

        if (!summonerCrowded(*pWorld, actor, feet) && bosses.powerReady(actor.actorId, Affix::Summoner, 8.0f))
        {
            summonBossFamilyMember(*pWorld, actor, feet, rng);
        }
    }

    // These move the body of the party that was struck: the local one only (MULTIPLAYER_OPEN_ITEMS.md CO-139).
    if (!ownBodyStruck)
    {
        return;
    }

    if (has(Affix::Swapper) && unitRoll(rng) < 0.5 && bosses.powerReady(actor.actorId, Affix::Swapper, 6.0f)
        && pWorld->swapActorPlaces(actorIndex, std::nullopt))
    {
        shuffleMonstersAround(*pWorld, actorIndex, pWorld->partyX(), pWorld->partyY());
    }

    const bool indoor = pWorld->isIndoorMap();

    if (has(Affix::Puller) && bosses.powerReady(actor.actorId, Affix::Puller, 1.5f))
    {
        jumpPartyAt(*pWorld, actor.preciseX, actor.preciseY);
    }

    const float away = std::atan2(pWorld->partyY() - actor.preciseY, pWorld->partyX() - actor.preciseX);

    if (has(Affix::Ironram) && bosses.powerReady(actor.actorId, Affix::Ironram, 1.0f))
    {
        throwParty(*pWorld, away, indoor ? 300.0f : 1200.0f, 128.0f);
        announce(*pWorld, Engine::tr("The blow hurls you back!"));
    }

    if (has(Affix::Skyshaker) && bosses.powerReady(actor.actorId, Affix::Skyshaker, 2.0f))
    {
        throwParty(*pWorld, away, indoor ? 560.0f : 1600.0f, indoor ? 220.0f : 300.0f);
        announce(*pWorld, Engine::tr("The blow throws you into the air!"));
    }
}

void applyDoomfallStruckEffects(Party &party, const PartyHitOnMonster &hit)
{
    GameplayRuntimeActorState boss = {};

    if (hit.pWorld == nullptr || !hit.targetActorIndex || hit.killed || hit.pWorld->party() != &party
        || !doomfallHasAffix(*hit.pTarget, Affix::Puller) || !hit.pWorld->actorRuntimeState(*hit.targetActorIndex, boss)
        || boss.isDead || !hit.pWorld->bossRuntime().powerReady(boss.actorId, Affix::Puller, 1.5f))
    {
        return;
    }

    jumpPartyAt(*hit.pWorld, boss.preciseX, boss.preciseY);
}
}
