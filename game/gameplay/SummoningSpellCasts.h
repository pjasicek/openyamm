#pragma once

#include "game/party/SkillData.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class IGameplayWorldRuntime;
class MonsterTable;
class Party;

// A cast of one of the Summoning school's spells beyond the two summons (Ward Ally 145 to Greater Summoning 154;
// devdocs/plans/SUMMONER_IMPLEMENTATION.md phase 3): what PartySpellSystem::castSpell gives it. The numbers are
// SummoningSpellRules.h's; the pets are the party's records (Party::summonedPets) and their bodies the world's.
struct SummoningSpellCast
{
    uint32_t spellId = 0;
    size_t casterMemberIndex = 0;
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;
    // The actor the cast was aimed at (Swap, Sacrifice Ally: a pet of the caster's, else its nearest is taken).
    std::optional<size_t> targetActorIndex;
    // Where the caster stands (feet).
    float casterX = 0.0f;
    float casterY = 0.0f;
    float casterZ = 0.0f;
};

// Why a cast is refused before it costs anything, or none: a spell on the caster's pets without one (Ward, Mend,
// Empower, Swap, Spirit Link, Sacrifice), Bulwark without a Beast, Greater Summoning a second time between rests.
// Reads only the party's records, so a co-op guest's trial cast refuses as its host would.
std::optional<std::string> summoningCastRefusal(const Party &party, const SummoningSpellCast &cast);

// For Battle Orders and Upkeep, including the lowest HP share of the caster's living pets.
bool summoningOrderDue(const Party &party, size_t memberIndex, uint32_t spellId, float &lowestPetHealth);

struct SummoningCastResult
{
    bool succeeded = false;
    // Why it failed (a status line; the cast then costs nothing).
    std::string failure;
    // The spell's own cooldown does not start (a solo Summoner's Bloodied Pact: Sacrifice Ally's blast killed).
    bool cooldownReset = false;
};

// Carries the cast out: Ward Ally shields, Mend Ally heals and Empower Ally speeds each of the caster's pets; Swap
// trades the places of the caster's party and the pet; Spirit Link starts on the caster; Bulwark makes the hostile
// monsters around the caster's Beasts attack them; Sacrifice Ally bursts the pet on the monsters around it; Conjure
// Swarm and Greater Summoning add their timed pets. In a co-op guest's trial cast the world calls change nothing.
SummoningCastResult castSummoningSpell(Party &party, IGameplayWorldRuntime &world, const SummoningSpellCast &cast);

// The cost shown for a sustained summon. Empty for spells paid per cast.
std::string summoningReservationText(const Party &party, uint32_t spellId);

// The spellbook's computed line of a Summoning spell (the gold line other spells' damage takes): what the member's cast
// would give now, at its own skill and mastery: the creature a summon calls (its HP, blow, armour and the resistance its
// mastery adds; a pair from Expert), the ward, the heal, Empower's and Spirit Link's share and time, Bulwark's time,
// Sacrifice's blast from its creature now, Conjure Swarm's minions and the champion. Empty for Swap, any other spell,
// or without the layer, the skill or the creature.
std::string summoningSpellPreview(
    const Party &party,
    size_t memberIndex,
    uint32_t spellId,
    const MonsterTable &monsterTable);
}
