#pragma once

#include "game/gameplay/PlayerId.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class IGameplayWorldRuntime;
class Party;

// Arcane Mark at Grandmaster (ArcaneSpellRules.h): as a marked monster starts to die, its mark jumps with the time it
// had left to the nearest living hostile monster within ArcaneSpell::MarkJumpRange. Both worlds call it at the start
// of an actor's death, before its effects are cleared; nothing happens on a co-op guest (the host's record brings it).
// True when the mark jumped.
bool jumpArcaneMarkOnDeath(IGameplayWorldRuntime &world, size_t actorIndex);

// The nearest living hostile monster in sight of a point within `range`, but `exceptActorIndex`, and with `ahead`
// (a direction seen from above, any length) only one within ArcaneSpell::MissilesRetargetHalfAngleDegrees of it:
// where an Arcane missile whose target died turns, and the target of a volley's next missile once the first target is
// dead.
std::optional<size_t> nearestVisibleHostileActor(
    const IGameplayWorldRuntime &world,
    float x,
    float y,
    float z,
    float range,
    std::optional<size_t> exceptActorIndex,
    std::optional<std::array<float, 2>> ahead = std::nullopt);

// Time Stop (spell 143, ArcaneSpellRules.h) on a map: one at a time, run by the world that owns the map (a co-op
// host's), saved with the map. Each monster's own freeze is GameplayActorArcaneState::timeStopRemainingSeconds; this
// is the stop's clock, for the screen and the refusal of a second cast. It runs in real time: turn-based combat ends
// when a stop starts and waits for its end (ArcaneSpellRules.h).
struct TimeStopState
{
    float remainingSeconds = 0.0f;
    float totalSeconds = 0.0f;
    PlayerId sourcePlayer = LocalPlayer;
    uint32_t casterMemberIndex = 0;

    bool active() const
    {
        return remainingSeconds > 0.0f;
    }
};

// Starts a stop for the party's caster: refused while one runs and when the caster has no casts left today
// (refreshDailySpellCasts); a start counts one. Freezes every living monster that does not fight for a party, a boss
// (a boss modifier or affix, or one no crowd control holds) for half the time.
bool startTimeStop(
    IGameplayWorldRuntime &world,
    TimeStopState &state,
    Party *pParty,
    size_t casterMemberIndex,
    uint32_t skillLevel,
    std::string &failureText);
// Runs the stop's clock down; true in the step it ends, when the world thaws every monster.
bool advanceTimeStop(TimeStopState &state, float deltaSeconds);
// A co-op guest's replica: the stop as its monsters show it (the longest freeze among them, which their records
// bring), for the screen.
void followReplicaTimeStop(TimeStopState &state, float longestFreezeSeconds);
}
