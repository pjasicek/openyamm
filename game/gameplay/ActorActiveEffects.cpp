#include "game/gameplay/ActorActiveEffects.h"

#include "engine/Localization.h"
#include "game/gameplay/ActorEffectTime.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"

#include <algorithm>

namespace OpenYAMM::Game
{
namespace
{
struct EffectRow
{
    std::string_view name;
    float (*pSeconds)(const GameplayActorInspectState &actor);
};

using Actor = GameplayActorInspectState;

// Arcane Cage's hold is the paralysis; what outlasts the cage is another spell's.
float cageSeconds(const Actor &actor)
{
    return std::min(actor.arcane.cageRemainingSeconds, actor.paralyzeRemainingSeconds);
}

float paralyzeSeconds(const Actor &actor)
{
    return actor.paralyzeRemainingSeconds > actor.arcane.cageRemainingSeconds ? actor.paralyzeRemainingSeconds : 0.0f;
}

const EffectRow EffectRows[] = {
    // The party's effects. First those that only this list names.
    {Engine::trNoop("Time Stop"), [](const Actor &actor) { return actor.arcane.timeStopRemainingSeconds; }},
    {Engine::trNoop("Arcane Cage"), cageSeconds},
    {Engine::trNoop("Arcane Mark"), [](const Actor &actor) { return actor.arcane.markRemainingSeconds; }},
    {Engine::trNoop("Spell Reaver"), [](const Actor &actor) { return actor.arcane.reaverRemainingSeconds; }},
    {Engine::trNoop("Silence"), [](const Actor &actor) { return actor.arcane.silenceRemainingSeconds; }},
    // Warding Rune's root.
    {Engine::trNoop("Warding Rune"), [](const Actor &actor) { return actor.arcane.rootRemainingSeconds; }},
    // Bulwark, a Summoner's spell: the monster attacks the pet first.
    {Engine::trNoop("Bulwark"), [](const Actor &actor) { return actor.arcane.tauntRemainingSeconds; }},
    {Engine::trNoop("Blind"), [](const Actor &actor) { return actor.blindRemainingSeconds; }},
    {Engine::trNoop("Armor Halved"), [](const Actor &actor) { return actor.armorClassHalvedRemainingSeconds; }},
    // A solo run's talents.
    {Engine::trNoop("Challenge"), [](const Actor &actor) { return actor.silenceRemainingSeconds; }},
    {Engine::trNoop("Hamstring"), [](const Actor &actor) { return actor.moveSlowRemainingSeconds; }},
    {Engine::trNoop("Demoralizing Shout"), [](const Actor &actor) { return actor.demoralizeRemainingSeconds; }},
    // Then those with an icon under the health bar (EnemyHealthBarRenderer).
    {Engine::trNoop("Stunned"), [](const Actor &actor) { return actor.stunRemainingSeconds; }},
    {Engine::trNoop("Paralyzed"), paralyzeSeconds},
    {Engine::trNoop("Slow"), [](const Actor &actor) { return actor.slowRemainingSeconds; }},
    {Engine::trNoop("Afraid"), [](const Actor &actor) { return actor.fearRemainingSeconds; }},
    {Engine::trNoop("Shrunk"), [](const Actor &actor) { return actor.shrinkRemainingSeconds; }},
    {Engine::trNoop("Dark Grasp"), [](const Actor &actor) { return actor.darkGraspRemainingSeconds; }},
    // The monster's own buffs.
    {Engine::trNoop("Day of Protection"),
        [](const Actor &actor) { return actor.dayOfProtectionRemainingSeconds; }},
    {Engine::trNoop("Hour of Power"), [](const Actor &actor) { return actor.hourOfPowerRemainingSeconds; }},
    {Engine::trNoop("Pain Reflection"), [](const Actor &actor) { return actor.painReflectionRemainingSeconds; }},
    {Engine::trNoop("Hammerhands"), [](const Actor &actor) { return actor.hammerhandsRemainingSeconds; }},
    {Engine::trNoop("Haste"), [](const Actor &actor) { return actor.hasteRemainingSeconds; }},
    {Engine::trNoop("Shield"), [](const Actor &actor) { return actor.shieldRemainingSeconds; }},
    {Engine::trNoop("Stoneskin"), [](const Actor &actor) { return actor.stoneskinRemainingSeconds; }},
    {Engine::trNoop("Bless"), [](const Actor &actor) { return actor.blessRemainingSeconds; }},
    {Engine::trNoop("Fate"), [](const Actor &actor) { return actor.fateRemainingSeconds; }},
    {Engine::trNoop("Heroism"), [](const Actor &actor) { return actor.heroismRemainingSeconds; }},
};

std::string_view controlName(GameplayActorControlMode mode)
{
    switch (mode)
    {
        case GameplayActorControlMode::Charm: return Engine::trNoop("Charmed");
        case GameplayActorControlMode::Berserk: return Engine::trNoop("Berserk");
        case GameplayActorControlMode::Enslaved: return Engine::trNoop("Enslaved");
        case GameplayActorControlMode::ControlUndead: return Engine::trNoop("Controlled");
        case GameplayActorControlMode::Reanimated: return Engine::trNoop("Reanimated");
        case GameplayActorControlMode::None: break;
    }

    return {};
}

// A control with no end to show: a reanimated ally's, evt.TurnActor's "for good", and a Charm or Control Undead "until
// the party leaves the map" (ActorEffectUntilMapLeftSeconds, which runs down like any other). Only those two spells use
// that time, and their longest real one is far below half of it: 20 seconds a point of skill under Standard rules
// (Master Charm), under MAW 40 seconds x 1.015 to the power of the skill.
bool controlHasNoEnd(const Actor &actor)
{
    switch (actor.controlMode)
    {
        case GameplayActorControlMode::Reanimated:
            return true;

        case GameplayActorControlMode::Charm:
        case GameplayActorControlMode::ControlUndead:
            return actor.controlRemainingSeconds > ActorEffectUntilMapLeftSeconds * 0.5f;

        default:
            return actor.controlRemainingSeconds > TurnedForGoodSeconds * 0.5f;
    }
}

// Expose Weakness ends at a game minute; the list counts an actor's real seconds.
float exposedSeconds(const Actor &actor, float gameMinutes)
{
    const ActorRulesetFacts &facts = actor.rulesetFacts;
    return facts.exposedPercent > 0.0f
        ? std::max(0.0f, actorEffectSecondsFromGameMinutes(facts.exposedUntilGameMinutes - gameMinutes))
        : 0.0f;
}
}

std::vector<ActorActiveEffect> actorActiveEffects(
    const GameplayActorInspectState &actor,
    const ActorEffectSurroundings &surroundings)
{
    std::vector<ActorActiveEffect> effects;
    const std::string_view control = controlName(actor.controlMode);

    if (!control.empty())
    {
        effects.push_back({control, controlHasNoEnd(actor) ? 0.0f : actor.controlRemainingSeconds});
    }

    // Two talents of a solo run that are not timers of the actor.
    if (const float seconds = exposedSeconds(actor, surroundings.gameMinutes); seconds > 0.0f)
    {
        effects.push_back({Engine::trNoop("Expose Weakness"), seconds});
    }

    if (surroundings.markPreySeconds > 0.0f)
    {
        effects.push_back({Engine::trNoop("Mark Prey"), surroundings.markPreySeconds});
    }

    for (const EffectRow &row : EffectRows)
    {
        const float seconds = row.pSeconds(actor);

        if (seconds > 0.0f)
        {
            effects.push_back({row.name, seconds});
        }
    }

    return effects;
}
}
