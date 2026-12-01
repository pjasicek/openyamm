#pragma once

#include "game/gameplay/GameplayActorAiTypes.h"

namespace OpenYAMM::Game
{
class GameplayActorAiSystem
{
public:
    ActorAiFrameResult updateActors(const ActorAiFrameFacts &facts) const;
    ActorAiUpdate updateActorAfterWorldMovement(const ActorAiFacts &facts) const;
};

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
