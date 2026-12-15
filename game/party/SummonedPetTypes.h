#pragma once

#include <algorithm>
#include <array>
#include <cstdint>

namespace OpenYAMM::Game
{
// The kinds of a Summoner's pet (devdocs/plans/SUMMONER_IMPLEMENTATION.md, "Pets"): Summon Beast's body pet and Summon
// Fiend's gun pet; Conjure Swarm's minions and Greater Summoning's champion come in phase 3. None marks an actor that
// is no pet. Saved as their numbers.
enum class SummonedPetKind : uint8_t
{
    None = 0,
    Beast = 1,
    Fiend = 2,
    Swarm = 3,
    Champion = 4,
};

// The party's order to all of its pets (devdocs/plans/SUMMONER_IMPLEMENTATION.md, "Pets: behaviour"; one for the
// whole party, saved with it as its number): Defend fights the threats around the party and keeps its leash; Stay holds
// where the pets stand and fights the threats that come near them; Follow disengages, follows and never fights;
// Aggressive, Defend's other stance (its button toggles them), goes out after whatever fights the party within its
// yellow alert, on a longer leash. The Attack command (pet_attack) is no mode: it sends the pets at a target until it
// ends, then the mode goes on. Never renumber (saves, co-op).
enum class PetMode : uint8_t
{
    Defend = 0,
    Stay = 1,
    Follow = 2,
    Aggressive = 3,
};

// A pet body's numbers from its record (SummonedPet), which replace its monster row's while it is a pet: maximum HP,
// the damage of a blow, armour class, the level it fights at (its summoner's: a monster's armour roll on it uses it in
// every ruleset, petArmorRollLevel), the resistance its summoner's Summoning mastery adds to each of its row's
// (petBodyResistance), and whether the ruleset also fights it by its level and damage (MAW's actor facts). Set by the
// pet runtime; not saved (a load spawns fresh bodies).
struct PetBodyNumbers
{
    int32_t maxHp = 0;
    int32_t damage = 0;
    int32_t armorClass = 0;
    int32_t level = 0;
    int32_t resistanceBonus = 0;
    // Fire through Body in CombatDamageType order, in addition to the flat mastery bonus.
    std::array<uint8_t, 7> resistanceBuffs = {};
    bool setsRulesetFacts = false;
    // Beast melee skips the target's armour roll. Damage resistance still applies.
    bool meleeAlwaysHits = false;

    bool operator==(const PetBodyNumbers &) const = default;
};

// The level a monster's armour roll on an actor uses (GameMechanics::monsterAttackHitsArmorClass): on a pet's body its
// summoner's level, in every ruleset (the user, 2026-12-11), else the attacking monster's own.
inline int petArmorRollLevel(const PetBodyNumbers &target, int attackerLevel)
{
    return target.maxHp > 0 && target.level > 0 ? target.level : attackerLevel;
}

// A pet body's resistance to a damage type: its monster row's plus its summoner's mastery bonus, never up to the
// immunity value (200; a row immune to the type stays immune).
inline int petBodyResistance(int rowResistance, int resistanceBonus)
{
    constexpr int Immunity = 200;
    return rowResistance >= Immunity || resistanceBonus <= 0
        ? rowResistance
        : std::min(rowResistance + resistanceBonus, Immunity - 1);
}
}
