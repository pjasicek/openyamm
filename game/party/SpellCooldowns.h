#pragma once

#include <cstdint>
#include <vector>

namespace OpenYAMM::Game
{
struct Character;

// A spell's cooldown on one character, beside the recovery every cast costs. A spell has one when spells.txt gives it
// Cooldown Seconds (the one place for every spell's; 0: none, as most have); after a cast from the character's own
// spell points (not a scroll's) the character cannot cast that spell again until it runs out. It runs in the world's
// time, as the party's other timed states do (Party::advanceTimedStates): while the world runs, through a rest or a
// journey, and in turn-based combat by each completed turn's time (213 ticks, about 1.66 s a turn). Saved with the
// character; in co-op the host's game keeps it (the cast is the host's) and a guest's game shows the host's seconds.
struct SpellCooldown
{
    uint32_t spellId = 0;
    float remainingSeconds = 0.0f;

    bool operator==(const SpellCooldown &) const = default;
};

// The world's clock runs 30 game seconds for each second of real time (half a game minute); a cooldown counts the
// seconds of real time the party's timed states are given in game seconds.
constexpr float GameSecondsPerCooldownSecond = 30.0f;

// The seconds before the character may cast the spell again; 0 when it may.
float spellCooldownRemaining(const Character &character, uint32_t spellId);
// Starts (or restarts) the spell's cooldown on the character.
void startSpellCooldown(Character &character, uint32_t spellId, float seconds);
// Ends the spell's cooldown on the character (Sacrifice Ally readies its pet's summon).
void clearSpellCooldown(Character &character, uint32_t spellId);
// Runs the character's cooldowns down by seconds of the world's time; those that run out are gone.
void advanceSpellCooldowns(Character &character, float seconds);
}
