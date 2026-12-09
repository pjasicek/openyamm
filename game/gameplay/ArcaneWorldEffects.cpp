#include "game/gameplay/ArcaneWorldEffects.h"

#include "engine/Localization.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SpellRules.h"
#include "game/tables/MonsterModifiers.h"
#include "game/tables/MonsterTable.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <numbers>
#include <optional>
#include <vector>

namespace OpenYAMM::Game
{
bool jumpArcaneMarkOnDeath(IGameplayWorldRuntime &world, size_t actorIndex)
{
    GameplayActorInspectState dying = {};
    GameplayRuntimeActorState dyingPlace = {};

    if (!world.actorInspectState(actorIndex, 0, dying) || !dying.arcane.markJumps
        || dying.arcane.markRemainingSeconds <= 0.0f || !world.actorRuntimeState(actorIndex, dyingPlace))
    {
        return false;
    }

    const std::vector<size_t> candidates = world.collectMapActorIndicesWithinRadius(dyingPlace.preciseX,
        dyingPlace.preciseY, dyingPlace.preciseZ, ArcaneSpell::MarkJumpRange, false, dyingPlace.preciseX,
        dyingPlace.preciseY, dyingPlace.preciseZ);
    std::optional<size_t> nearest;
    float nearestDistance = std::numeric_limits<float>::max();

    for (const size_t candidateIndex : candidates)
    {
        GameplayRuntimeActorState candidate = {};

        if (candidateIndex == actorIndex || !world.actorRuntimeState(candidateIndex, candidate) || candidate.isDead
            || candidate.isInvisible || candidate.currentHp <= 0 || !candidate.hostileToParty)
        {
            continue;
        }

        const float distance = std::hypot(candidate.preciseX - dyingPlace.preciseX,
            candidate.preciseY - dyingPlace.preciseY, candidate.preciseZ - dyingPlace.preciseZ);

        if (distance < nearestDistance)
        {
            nearestDistance = distance;
            nearest = candidateIndex;
        }
    }

    if (!nearest)
    {
        return false;
    }

    GameplayActorArcaneEffect mark = {};
    mark.kind = GameplayActorArcaneEffectKind::Mark;
    mark.seconds = dying.arcane.markRemainingSeconds;
    mark.percent = dying.arcane.markDamagePercent;
    mark.jumps = true;
    return world.applyActorArcaneEffect(*nearest, mark);
}

std::optional<size_t> nearestVisibleHostileActor(
    const IGameplayWorldRuntime &world,
    float x,
    float y,
    float z,
    float range,
    std::optional<size_t> exceptActorIndex,
    std::optional<std::array<float, 2>> ahead)
{
    std::optional<size_t> nearest;
    float nearestDistance = std::numeric_limits<float>::max();
    const float aheadLength = ahead ? std::hypot((*ahead)[0], (*ahead)[1]) : 0.0f;
    const float minCos = std::cos(ArcaneSpell::MissilesRetargetHalfAngleDegrees * std::numbers::pi_v<float> / 180.0f);

    for (const size_t candidateIndex : world.collectMapActorIndicesWithinRadius(x, y, z, range, true, x, y, z))
    {
        GameplayRuntimeActorState candidate = {};

        if (candidateIndex == exceptActorIndex || !world.actorRuntimeState(candidateIndex, candidate)
            || candidate.isDead || candidate.isInvisible || candidate.currentHp <= 0 || !candidate.hostileToParty)
        {
            continue;
        }

        const float distance = std::hypot(candidate.preciseX - x, candidate.preciseY - y, candidate.preciseZ - z);

        if (aheadLength > 0.0f)
        {
            const float dx = candidate.preciseX - x;
            const float dy = candidate.preciseY - y;
            const float across = std::hypot(dx, dy);

            if (across > 0.0f && (dx * (*ahead)[0] + dy * (*ahead)[1]) < minCos * across * aheadLength)
            {
                continue;
            }
        }

        if (distance < nearestDistance)
        {
            nearestDistance = distance;
            nearest = candidateIndex;
        }
    }

    return nearest;
}

bool startTimeStop(
    IGameplayWorldRuntime &world,
    TimeStopState &state,
    Party *pParty,
    size_t casterMemberIndex,
    uint32_t skillLevel,
    std::string &failureText)
{
    failureText.clear();
    Character *pCaster = pParty != nullptr ? pParty->member(casterMemberIndex) : nullptr;

    if (pCaster == nullptr)
    {
        failureText = Engine::tr("Spell failed");
        return false;
    }

    if (state.active())
    {
        failureText = Engine::tr("Time already stands still");
        return false;
    }

    refreshDailySpellCasts(*pCaster, world.gameMinutes());

    if (pCaster->timeStopCastsToday >= ArcaneSpell::timeStopCastsPerDay(skillLevel))
    {
        failureText = Engine::tr("No Time Stop casts left today");
        return false;
    }

    const float seconds = ArcaneSpell::timeStopSeconds(skillLevel);
    const MonsterTable *pMonsterTable = world.monsterTable();
    const SpellRules &spellRules = gameRulesFor(pParty).spells;

    for (size_t actorIndex = 0; actorIndex < world.mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState actor = {};

        if (!world.actorRuntimeState(actorIndex, actor) || actor.isDead || actor.currentHp <= 0
            || actor.summonerMemberIndex >= 0)
        {
            continue;
        }

        const MonsterModifierSet *pModifiers =
            pMonsterTable != nullptr ? pMonsterTable->findModifiers(actor.monsterId) : nullptr;
        const bool boss = (pModifiers != nullptr && pModifiers->boss) || actor.rulesetFacts.bossAffix != 0
            || spellRules.ignoresCrowdControl(actor.rulesetFacts);
        GameplayActorArcaneEffect freeze = {};
        freeze.kind = GameplayActorArcaneEffectKind::TimeStop;
        freeze.seconds = ArcaneSpell::timeStopActorSeconds(seconds, boss);
        world.applyActorArcaneEffect(actorIndex, freeze);
    }

    ++pCaster->timeStopCastsToday;
    state.remainingSeconds = seconds;
    state.totalSeconds = seconds;
    state.casterMemberIndex = uint32_t(casterMemberIndex);
    return true;
}

bool advanceTimeStop(TimeStopState &state, float deltaSeconds)
{
    if (!state.active() || deltaSeconds <= 0.0f)
    {
        return false;
    }

    state.remainingSeconds = std::max(0.0f, state.remainingSeconds - deltaSeconds);
    return !state.active();
}

void followReplicaTimeStop(TimeStopState &state, float longestFreezeSeconds)
{
    if (longestFreezeSeconds <= 0.0f)
    {
        state = {};
        return;
    }

    // A new stop: its length is the longest freeze when it is first seen.
    if (!state.active() || longestFreezeSeconds > state.remainingSeconds + 0.5f)
    {
        state.totalSeconds = longestFreezeSeconds;
    }

    state.remainingSeconds = longestFreezeSeconds;
}
}
