#pragma once

#include "game/gameplay/PlayerId.h"

#include <cmath>
#include <limits>
#include <optional>
#include <span>

namespace OpenYAMM::Game
{
// One player's party as a monster weighs it when it picks whom to fight (a co-op host's game).
struct MonsterTargetCandidate
{
    PlayerId player = LocalPlayer;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    bool canAct = true;
    bool invisible = false;
};

// For how long a player who hurt a monster is the one it fights (its hold), in game minutes (six seconds of play).
constexpr float MonsterThreatGameMinutes = 3.0f;
// How much nearer to the monster another player must be than the one that holds it for that player's blow to take
// the hold (MMMerge's own multiplayer hands a monster to a player that much nearer in the same way).
constexpr float MonsterHoldBreakDistance = 1600.0f;

// A swing can still connect after its victim steps back. Keep that victim until impact so a change of
// threat or distance cannot hand the blow to a different player. If the victim left, the swing misses.
inline bool keepMeleeTarget(PlayerId victim, std::span<const MonsterTargetCandidate> candidates,
                            bool &impactTriggered)
{
    if (impactTriggered)
    {
        return false;
    }

    for (const MonsterTargetCandidate &candidate : candidates)
    {
        if (candidate.player == victim)
        {
            return true;
        }
    }

    impactTriggered = true;
    return false;
}

// Whether a blow or missile of `striker` that hurt a monster at (x, y, z) gives the striker its hold: the monster
// fights that player for MonsterThreatGameMinutes from the blow. `holder` is the player whose hold still runs, none
// when it has run out. The blow counts when
// - the striker holds it already (its own blows keep the hold going),
// - nobody does, or the holder is no party the monster may fight any more (down, gone from the map, or invisible
//   while a visible party stands),
// - or the striker is MonsterHoldBreakDistance nearer to the monster than the holder, in three dimensions.
// Any other blow leaves the hold alone: two players who both hurt a monster no longer pass it to and fro with every
// blow (it ran between them and struck neither).
inline bool monsterBlowTakesHold(
    float x,
    float y,
    float z,
    PlayerId striker,
    std::optional<PlayerId> holder,
    std::span<const MonsterTargetCandidate> candidates)
{
    if (!holder || *holder == striker)
    {
        return true;
    }

    bool anyVisible = false;
    const MonsterTargetCandidate *pHolder = nullptr;
    const MonsterTargetCandidate *pStriker = nullptr;

    for (const MonsterTargetCandidate &candidate : candidates)
    {
        anyVisible = anyVisible || (candidate.canAct && !candidate.invisible);
        pHolder = candidate.player == *holder ? &candidate : pHolder;
        pStriker = candidate.player == striker ? &candidate : pStriker;
    }

    if (pHolder == nullptr || !pHolder->canAct || (pHolder->invisible && anyVisible))
    {
        return true;
    }

    if (pStriker == nullptr)
    {
        return false;
    }

    const auto distance = [x, y, z](const MonsterTargetCandidate &candidate)
    {
        return std::sqrt((candidate.x - x) * (candidate.x - x) + (candidate.y - y) * (candidate.y - y)
            + (candidate.z - z) * (candidate.z - z));
    };
    return distance(*pHolder) - distance(*pStriker) >= MonsterHoldBreakDistance;
}

// Whom a monster at (x, y, z) fights among several players' parties:
// - only a party that can act, and not an invisible one while a visible one stands (an invisible nearest player
//   would otherwise switch the monster off for everyone);
// - the player that holds it (monsterBlowTakesHold), while `threat` names that player;
// - else the nearest, in three dimensions (a player on the floor above is not near), keeping its present target
//   until another is clearly nearer (a quarter), so that two players at a like distance do not pass it to and fro.
// LocalPlayer when no party fits, as in a game of one.
inline PlayerId chooseMonsterTarget(
    float x,
    float y,
    float z,
    PlayerId current,
    std::optional<PlayerId> threat,
    std::span<const MonsterTargetCandidate> candidates)
{
    bool anyVisible = false;

    for (const MonsterTargetCandidate &candidate : candidates)
    {
        anyVisible = anyVisible || (candidate.canAct && !candidate.invisible);
    }

    constexpr float KeepFactorSquared = 1.25f * 1.25f;
    std::optional<PlayerId> nearest;
    float nearestSquared = std::numeric_limits<float>::max();
    std::optional<float> currentSquared;

    for (const MonsterTargetCandidate &candidate : candidates)
    {
        if (!candidate.canAct || (candidate.invisible && anyVisible))
        {
            continue;
        }

        if (threat && candidate.player == *threat)
        {
            return candidate.player;
        }

        const float deltaX = candidate.x - x;
        const float deltaY = candidate.y - y;
        const float deltaZ = candidate.z - z;
        const float distanceSquared = deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ;

        if (candidate.player == current)
        {
            currentSquared = distanceSquared;
        }

        if (distanceSquared < nearestSquared)
        {
            nearestSquared = distanceSquared;
            nearest = candidate.player;
        }
    }

    if (!nearest)
    {
        return LocalPlayer;
    }

    return currentSquared && *currentSquared <= nearestSquared * KeepFactorSquared ? current : *nearest;
}
}
