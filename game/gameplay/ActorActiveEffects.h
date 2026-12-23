#pragma once

#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
struct GameplayActorInspectState;

// One effect that holds a monster now, as the monster popup lists it.
struct ActorActiveEffect
{
    // English: a spell's, a talent's or a condition's name; shown through Engine::tr.
    std::string_view name;
    // Real seconds left; 0 for an effect without an end.
    float remainingSeconds = 0.0f;
};

// What the list needs that the actor's own state does not hold.
struct ActorEffectSurroundings
{
    // The world's clock (IGameplayWorldRuntime::gameMinutes): Expose Weakness ends at a game minute.
    float gameMinutes = 0.0f;
    // Real seconds left of the party's Mark Prey on this monster (SoloTalentState::markActorId); 0 without one.
    float markPreySeconds = 0.0f;
};

// Every timed effect on the monster, from the one table that knows them all (ActorActiveEffects.cpp): first the
// party's, then the monster's own buffs, so a list that is too long loses those first. A new timed state of
// GameplayActorSpellEffectState or GameplayActorArcaneState takes a row there. Left out: Power Draw's flag, which does
// nothing to the monster, and the damage a ruleset's blows stack on it, which the ruleset's own lines show.
std::vector<ActorActiveEffect> actorActiveEffects(
    const GameplayActorInspectState &actor,
    const ActorEffectSurroundings &surroundings);
}
