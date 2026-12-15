#pragma once

#include "game/gameplay/GameplayActorAiTypes.h"

namespace OpenYAMM::Game
{
// A background actor partway through an ordinary stand needs only three clock writes and the stand
// intent. Keep these records in step order, then feed the world's normal application and physics pass.
class BackgroundIdleSteps
{
public:
    bool hold(size_t actorIndex, const ActorAiFrameFacts &frame, ActorAiAnimationState animation,
        float actionSeconds, float animationTicks);
    size_t size() const { return m_holds.size(); }
    // The returned update is valid until the next call.
    const ActorAiUpdate *next(const ActorAiFrameResult &result);
    bool isHold(const ActorAiUpdate &update) const { return &update == &m_stand; }

    // Both world representations share these fields on a stationary, held stand.
    template<class Actor>
    void applyHold(Actor &actor) const
    {
        actor.animationTimeTicks = *m_stand.animation.animationTimeTicks;
        actor.actionSeconds = *m_stand.state.actionSeconds;
        actor.idleDecisionSeconds = *m_stand.state.idleDecisionSeconds;
        actor.moveDirectionX = actor.moveDirectionY = actor.intendedSpeed = 0.0f;
    }

private:
    struct Hold
    {
        size_t actorIndex;
        size_t precedingUpdates;
        ActorAiAnimationState animation;
        float seconds;
        float ticks;
    };
    std::vector<Hold> m_holds;
    size_t m_holdIndex = 0;
    size_t m_updateIndex = 0;
    ActorAiUpdate m_stand;
};

class GameplayActorAiSystem
{
public:
    ActorAiFrameResult updateActors(const ActorAiFrameFacts &facts) const;
    ActorAiUpdate updateActorAfterWorldMovement(const ActorAiFacts &facts) const;
};

// Give a visible opponent of a party ally full AI next step even when the party is hidden or far away.
// The opponent still chooses its own target and does not learn where the party is.
template<class Actor>
void markPartyAllyTargets(const ActorAiFrameFacts &frame, std::vector<Actor> &actors)
{
    for (const ActorAiFacts &ally : frame.activeActors)
    {
        const ActorTargetFacts &target = ally.target;
        if (target.currentKind == ActorAiTargetKind::Actor && target.currentHasAttackLineOfSight
            && gameplayActorFightsForParty(ally.identity.targetPolicy.controlMode)
            && target.currentActorIndex < actors.size())
        {
            actors[target.currentActorIndex].targetedByPartyAlly = true;
        }
    }
}

// A post's leash on the step a world finally takes (ActorMovementIntent::leashRadius, D-54): once the actor is at or
// beyond the leash from home (measured level), the part of its direction that leads further out is dropped, so it
// slides along the circle or stands; a step back inside, or any step within the leash, is kept. One that ended
// beyond it anyway (pushed by another body, slid along a wall) is drawn back in, at full speed 128 out. A flyer still
// climbs or sinks (keepFlightInBand).
void keepStepOnLeash(float leashRadius, const GameplayWorldPoint &home, float positionX, float positionY,
    float &directionX, float &directionY);
// A leashed flyer's height band (D-217 rule 5, Xeen RQ-1): from its post's z - 128 to its post's z + 1,024. Returns
// the share of its speed it climbs (+) or sinks (-) by on a step of stepLength: in the band its own wish, cut so the
// step ends at the band's edge; outside the band straight back at full speed. Without a leash (leashRadius 0) the
// wish is kept.
float keepFlightInBand(float leashRadius, const GameplayWorldPoint &home, float footZ, float stepLength,
    float desiredMoveZ);
}
