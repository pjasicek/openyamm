#pragma once

#include <cstdint>

namespace OpenYAMM::Game
{
// What the class abilities left running on a character (game/rules/ClassAbilities.h; the Barbarian's Fury and the
// Jarl's Runes pages). Times are in cooldown seconds (SpellCooldowns.h): they run in the world's time, by each turn's
// time in turn-based combat. Saved with the character; in co-op the host's game runs them.
struct ClassAbilityState
{
    // Cleave: the blows left that also strike the monsters beside the target.
    uint8_t cleaveBlows = 0;
    // Thunder Rune's seconds left.
    float thunderRuneSeconds = 0.0f;
    // Frenzy: its seconds left and its whole length (kills add to both; the bar shows left / whole), the bar it began
    // with (the timer's full bar) and the seconds kills added (at most the ability's cap).
    float frenzySeconds = 0.0f;
    float frenzyTotalSeconds = 0.0f;
    float frenzyBar = 0.0f;
    float frenzyKillSeconds = 0.0f;
    // Whirlwind (the Barbarian's solo page): the spins still to strike and the spin's seconds left (spins x interval
    // from the cast; a spin is due once no more than its share of them is left).
    uint8_t whirlwindSpinsLeft = 0;
    float whirlwindSeconds = 0.0f;
    // Enrage (ClassResources::enrage: a spend of the class bar): its seconds left and its per cent on the melee blows.
    float enrageSeconds = 0.0f;
    float enragePercent = 0.0f;

    bool operator==(const ClassAbilityState &) const = default;
};
}
