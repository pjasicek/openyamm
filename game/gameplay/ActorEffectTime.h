#pragma once

#include <algorithm>
#include <cstdint>

namespace OpenYAMM::Game
{
// The time of the effects on monsters. Their timers (GameplayActorSpellEffectState, a summoned ally's control) run down
// in real seconds, while the spell and skill descriptions and the original's rules count game minutes: a game minute is
// two real seconds (256 ticks of 128 a second). The party's own buffs are kept in game seconds instead, so the
// conversions here are not for them.
constexpr float ActorEffectSecondsPerGameMinute = 2.0f;
constexpr float ActorEffectTicksPerSecond = 128.0f;
// "Until the party leaves the map" (a Grandmaster's Charm and Control Undead, Reanimate): a day of real time.
constexpr float ActorEffectUntilMapLeftSeconds = 24.0f * 60.0f * 60.0f;

constexpr float actorEffectSecondsFromGameMinutes(float gameMinutes)
{
    return gameMinutes * ActorEffectSecondsPerGameMinute;
}

// How long a weapon blow's paralysis, fear, berserk or halved Armor Class lasts under Standard rules: one game minute a
// point of the skill that caused it (the Grandmaster mace's paralysis, MM8-Rel 0x4382c8).
constexpr float blowEffectSeconds(uint32_t skillLevel)
{
    return actorEffectSecondsFromGameMinutes(float(std::max<uint32_t>(1, skillLevel)));
}
}
