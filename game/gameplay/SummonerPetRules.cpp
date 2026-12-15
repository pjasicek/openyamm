#include "game/gameplay/SummonerPetRules.h"

#include "game/gameplay/GameplayActorAiTypes.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"

#include <algorithm>
#include <cmath>
#include <limits>

namespace OpenYAMM::Game
{
namespace
{
constexpr float Pi = 3.14159265f;
// How far to the side of straight behind its summoner a pet walks.
constexpr float FollowSideAngle = Pi / 4.0f;
// A pet starts walking when it is this share of the follow distance from its point, and arrives within the scripted
// walk's arrival gap of it (not its radius: a big Beast stopped a radius short, in the view, 2026-12-10).
constexpr float FollowArrivalGap = 32.0f;
// A threat whose party stands this near the summoner fights the summoner's party.
constexpr float SamePartyDistance = 128.0f;
// The target a pet holds wins over another of the same rank unless that one is this much nearer.
constexpr float KeepTargetBonus = 128.0f;
// A flying pet climbs or sinks to its spot's height once it is this far off it, whatever its distance on the ground.
constexpr float FlyerHeightSlack = 96.0f;
// Both worlds steer a flyer's chest to a point (the movement target's height): its feet plus this share of its
// height, at least FlyerChestMinimum.
constexpr float FlyerChestShare = 0.7f;
constexpr float FlyerChestMinimum = 24.0f;
// Catch-up: a pet away from its spot that comes this much nearer is still on its way (pacing along a wall is not).
constexpr float CatchUpProgress = 32.0f;

float distance2d(float ax, float ay, float bx, float by)
{
    return std::hypot(ax - bx, ay - by);
}

bool fightingMotion(ActorAiMotionState state)
{
    return state == ActorAiMotionState::Pursuing || state == ActorAiMotionState::Attacking;
}

bool fightsOwnersParty(const PetActorOrders &orders, const PetThreat &threat)
{
    return threat.fightsParty
        && distance2d(threat.partyX, threat.partyY, orders.ownerX, orders.ownerY) <= SamePartyDistance;
}

template <typename Fn>
void forEachActor(ActorAiFrameFacts &facts, Fn &&fn)
{
    for (ActorAiFacts &actor : facts.activeActors)
    {
        fn(actor);
    }

    for (ActorAiFacts &actor : facts.backgroundActors)
    {
        fn(actor);
    }
}

float wrapAngle(float angle)
{
    while (angle > Pi)
    {
        angle -= 2 * Pi;
    }

    while (angle < -Pi)
    {
        angle += 2 * Pi;
    }

    return angle;
}

// The angle either side of the summoner's facing a body at `distance` covers in the view: the clear cone and the
// body's own width.
float viewConeHalf(const PetActorOrders &orders, float distance, float radius)
{
    const float width = distance > radius ? std::asin(std::clamp(radius / distance, 0.0f, 1.0f)) : Pi / 2;
    return orders.viewClearDegrees * Pi / 180.0f + width;
}

void walkPetTo(ActorAiFacts &actor, const PetActorOrders &orders, float x, float y, float z, bool force)
{
    actor.target.currentKind = ActorAiTargetKind::None;
    actor.target.candidates.clear();
    const float distance = distance2d(x, y, actor.movement.position.x, actor.movement.position.y);

    if (!force && distance <= orders.followDistance * PetFollowStartShare)
    {
        actor.movement.movementAllowed = false;
        return;
    }

    actor.movement.scriptedMoveTarget = GameplayWorldPoint{x, y, z};
    actor.movement.scriptedMoveArrivalDistance = FollowArrivalGap;
    actor.movement.scriptedMoveRun = distance > orders.followDistance * 2.0f;
}
}

void petDamageDice(int damage, int &diceRolls, int &diceSides, int &bonus)
{
    diceRolls = 1;
    // An odd die has an integer mean. Widen even ratings by one side to avoid losing half a point per hit.
    const int rating = std::max(1, damage);
    diceSides = rating % 2 == 0 ? rating + 1 : rating;
    bonus = (rating - 1) / 2;
}

bool petReaches(const PetReach &pet, float targetFootZ, float reachHeight)
{
    return pet.flies || pet.ranged || targetFootZ <= pet.footZ + pet.height + reachHeight;
}

float petHomeFootZ(const PetActorOrders &orders, bool flies)
{
    if (orders.movingToPoint || orders.mode == PetMode::Stay)
    {
        return orders.stayZ;
    }

    return orders.ownerAirborne && !flies ? orders.ownerFloorZ : orders.ownerZ;
}

void petFollowPoint(const PetActorOrders &orders, float &x, float &y)
{
    const float side = orders.slot % 2 == 0 ? 1.0f : -1.0f;
    const float angle = orders.ownerYawRadians + Pi - side * FollowSideAngle;
    x = orders.ownerX + std::cos(angle) * orders.followDistance;
    y = orders.ownerY + std::sin(angle) * orders.followDistance;
}

bool petTaunts(
    const GameplayActorTargetPolicyState &chooser,
    const GameplayActorTargetPolicyState &candidate,
    float edgeDistance)
{
    if (candidate.petKind == SummonedPetKind::None)
    {
        return false;
    }

    if (chooser.tauntedByActorId != 0 && chooser.tauntedByActorId == candidate.actorId)
    {
        return true;
    }

    return candidate.petTauntReach > 0.0f && edgeDistance <= candidate.petTauntReach;
}

int petTargetRank(
    const GameplayActorTargetPolicyState &chooser,
    const GameplayActorTargetPolicyState &candidate,
    float edgeDistance)
{
    if (!chooser.hostileToParty || !petTaunts(chooser, candidate, edgeDistance))
    {
        return PetTargetRankNearest;
    }

    return chooser.tauntedByActorId != 0 && chooser.tauntedByActorId == candidate.actorId ? PetTargetRankBulwark
                                                                                           : PetTargetRankTaunt;
}

std::vector<PetThreat> collectPetThreats(const ActorAiFrameFacts &facts, PetThreatMemory &memory, float memorySeconds)
{
    std::unordered_map<size_t, const ActorAiFacts *> byIndex;
    std::vector<uint32_t> petAttackers;
    const auto index = [&byIndex, &petAttackers](const ActorAiFacts &actor)
    {
        byIndex[actor.actorIndex] = &actor;

        if (actor.pet && actor.identity.targetPolicy.lastActorAttackerId)
        {
            petAttackers.push_back(*actor.identity.targetPolicy.lastActorAttackerId);
        }
    };

    for (const ActorAiFacts &actor : facts.activeActors)
    {
        index(actor);
    }

    for (const ActorAiFacts &actor : facts.backgroundActors)
    {
        index(actor);
    }

    std::vector<PetThreat> threats;
    PetThreatMemory nextMemory;

    for (const auto &[actorIndex, pActor] : byIndex)
    {
        const ActorAiFacts &actor = *pActor;

        if (actor.pet || actor.status.dead || actor.runtime.motionState == ActorAiMotionState::Dying
            || actor.runtime.motionState == ActorAiMotionState::Dead
            || actor.identity.targetPolicy.controlMode != GameplayActorControlMode::None)
        {
            continue;
        }

        const ActorTargetFacts &target = actor.target;
        const bool fightsParty = target.currentKind == ActorAiTargetKind::Party && target.currentCanSense;
        const auto targetActor = target.currentKind == ActorAiTargetKind::Actor
            ? byIndex.find(target.currentActorIndex) : byIndex.end();
        // On a pet only with a clear line to it: a monster that knows of a pet behind a wall cannot strike or shoot
        // it (choosePetTarget waives the party's sight only for one in melee with a pet or shooting one).
        const bool attackingPet = targetActor != byIndex.end() && targetActor->second->pet.has_value()
            && target.currentCanSense && target.currentHasAttackLineOfSight;
        const bool hitPet = std::find(petAttackers.begin(), petAttackers.end(), actor.actorId) != petAttackers.end();

        if (!actor.status.hostileToParty && !attackingPet)
        {
            continue;
        }

        const bool fightingNow = fightingMotion(actor.runtime.motionState) && (fightsParty || attackingPet || hitPet);
        // The party sees it whatever it targets (a chaser on the Beast in the open is in sight as one on the party).
        const bool visibleNow = target.partyLineOfSight || (fightsParty && target.currentHasAttackLineOfSight);
        PetThreat threat;
        threat.actorIndex = actor.actorIndex;
        threat.actorId = actor.actorId;
        threat.x = actor.movement.position.x;
        threat.y = actor.movement.position.y;
        threat.radius = float(actor.stats.radius);
        threat.z = actor.movement.position.z;
        threat.height = float(actor.stats.height);
        const GameplayWorldPoint &party = actor.party ? actor.party->position : facts.party.position;
        threat.partyX = party.x;
        threat.partyY = party.y;
        threat.fightsParty = fightsParty;
        threat.partyEdgeDistance = fightsParty ? target.currentEdgeDistance : std::numeric_limits<float>::max();
        threat.attackingPet = attackingPet;
        threat.petEdgeDistance = attackingPet ? target.currentEdgeDistance : std::numeric_limits<float>::max();
        threat.ranged = actor.stats.attackConstraints.attack1IsRanged || actor.stats.hasSpell1
            || actor.stats.hasSpell2;

        if (fightingNow)
        {
            nextMemory[actor.actorId] = PetThreatTrace{memorySeconds, attackingPet ? targetActor->second->actorId : 0};
        }
        else if (const auto remembered = memory.find(actor.actorId); remembered != memory.end())
        {
            PetThreatTrace trace = remembered->second;
            trace.seconds -= facts.deltaSeconds;

            if (trace.seconds > 0.0f)
            {
                nextMemory[actor.actorId] = trace;
            }
        }

        threat.aggressive = nextMemory.contains(actor.actorId);
        threat.visible = visibleNow;
        threats.push_back(threat);
    }

    memory = std::move(nextMemory);
    std::sort(threats.begin(), threats.end(),
        [](const PetThreat &left, const PetThreat &right) { return left.actorId < right.actorId; });
    return threats;
}

uint32_t choosePetTarget(
    const PetActorOrders &orders,
    SummonedPetKind kind,
    float petX,
    float petY,
    uint32_t currentTargetId,
    const std::vector<PetThreat> &threats,
    bool &attackEnded,
    const PetReach &reach)
{
    attackEnded = false;
    const bool beast = kind != SummonedPetKind::Fiend;
    const float petToParty = distance2d(petX, petY, orders.ownerX, orders.ownerY);
    const auto reaches = [&reach, &orders](const PetThreat &threat)
    {
        return petReaches(reach, threat.z, orders.meleeReachHeight);
    };

    if (orders.attackActorId != 0)
    {
        const auto ordered = std::find_if(threats.begin(), threats.end(),
            [&orders](const PetThreat &threat) { return threat.actorId == orders.attackActorId; });

        if (ordered == threats.end()
            || distance2d(ordered->x, ordered->y, orders.ownerX, orders.ownerY) > orders.leash)
        {
            attackEnded = true;
        }
        else if (beast)
        {
            // A walking Beast under a flier holds its spot; the pets that reach it fight it.
            return petToParty > orders.leash || !reaches(*ordered) ? 0 : ordered->actorId;
        }
        else
        {
            // A Fiend keeps its place by the party and shoots when the target comes in range.
            return distance2d(ordered->x, ordered->y, petX, petY) <= orders.fiendRange ? ordered->actorId : 0;
        }
    }

    const bool aggressive = orders.mode == PetMode::Aggressive;

    if (orders.movingToPoint || orders.mode == PetMode::Follow)
    {
        return 0;
    }

    // Deal with the enemy that stopped the trip, even beyond Defend's usual radius.
    if (orders.interceptedBy != 0)
    {
        for (const PetThreat &threat : threats)
        {
            if (threat.actorId == orders.interceptedBy && reaches(threat)
                && distance2d(threat.x, threat.y, petX, petY) <= orders.stayReach)
            {
                return threat.actorId;
            }
        }
    }

    if ((orders.mode == PetMode::Defend && petToParty > orders.leash)
        || (aggressive && petToParty > orders.aggressiveLeash))
    {
        return 0;
    }

    uint32_t best = 0;
    int bestRank = std::numeric_limits<int>::max();
    float bestDistance = std::numeric_limits<float>::max();

    for (const PetThreat &threat : threats)
    {
        if (!reaches(threat))
        {
            continue;
        }

        const bool fightsParty = fightsOwnersParty(orders, threat);

        // Aggressive also takes a monster that has the party as its target and senses it, fighting or not yet.
        const bool assisting = !beast && threat.actorId == orders.assistActorId;
        if (!assisting && ((!threat.aggressive && !(aggressive && fightsParty))
            || (!fightsParty && !threat.attackingPet)))
        {
            continue;
        }

        const float toParty = distance2d(threat.x, threat.y, orders.ownerX, orders.ownerY);

        if (aggressive)
        {
            if (assisting && toParty <= orders.aggressiveEngageRadius)
            {
                return threat.actorId;
            }

            // Otherwise cover the nearest threat to the party.
            if (toParty <= orders.aggressiveEngageRadius
                && (toParty < bestDistance || (toParty == bestDistance && threat.actorId == currentTargetId)))
            {
                best = threat.actorId;
                bestDistance = toParty;
            }

            continue;
        }

        const bool meleeOnMember = fightsParty && threat.partyEdgeDistance <= orders.meleeReach;
        const bool meleeOnPet = threat.attackingPet && threat.petEdgeDistance <= orders.meleeReach;
        const float toPet = distance2d(threat.x, threat.y, petX, petY);
        int rank = 0;

        if (orders.mode == PetMode::Stay)
        {
            const float toStay = distance2d(threat.x, threat.y, orders.stayX, orders.stayY);

            if ((beast && toStay > orders.stayReach) || (!beast && toPet > orders.fiendRange))
            {
                continue;
            }
        }
        else
        {
            // Defend: aggressive, seen by the party (or attacking a pet: in melee with one, or shooting one along its
            // clear line) and within the engage radius of the party. A melee monster that only chases a pet out of
            // the party's sight is waited for, as a chaser of the party is.
            const bool strikesPet = meleeOnPet || (threat.attackingPet && threat.ranged);

            if ((!threat.visible && !strikesPet) || toParty > orders.engageRadius)
            {
                continue;
            }

            if ((beast && !meleeOnMember && !meleeOnPet && toParty > orders.guardRadius)
                || (!beast && toPet > orders.fiendRange))
            {
                continue;
            }
        }

        if (beast)
        {
            rank = meleeOnMember ? 0 : meleeOnPet || threat.attackingPet ? 1 : 2;
        }
        else if (assisting)
        {
            return threat.actorId;
        }

        const float distance = toPet - (threat.actorId == currentTargetId ? KeepTargetBonus : 0.0f);

        if (rank < bestRank || (rank == bestRank && distance < bestDistance))
        {
            best = threat.actorId;
            bestRank = rank;
            bestDistance = distance;
        }
    }

    return best;
}

bool petBlocksView(const PetActorOrders &orders, float x, float y, float radius)
{
    const float dx = x - orders.ownerX;
    const float dy = y - orders.ownerY;
    const float distance = std::hypot(dx, dy);

    if (orders.viewClearDegrees <= 0.0f || distance <= 1.0f)
    {
        return false;
    }

    const float off = std::abs(wrapAngle(std::atan2(dy, dx) - orders.ownerYawRadians));
    return off < viewConeHalf(orders, distance, radius);
}

void petHomePoint(
    const PetActorOrders &orders,
    SummonedPetKind kind,
    const std::vector<PetThreat> &threats,
    float radius,
    float &x,
    float &y)
{
    if (orders.movingToPoint || orders.mode == PetMode::Stay)
    {
        x = orders.stayX;
        y = orders.stayY;
        return;
    }

    if (orders.mode == PetMode::Follow || kind == SummonedPetKind::Fiend)
    {
        petFollowPoint(orders, x, y);
        return;
    }

    // A Beast stands in front of the party, toward the nearest threat it sees.
    float angle = orders.ownerYawRadians;
    float nearest = orders.engageRadius;

    for (const PetThreat &threat : threats)
    {
        const float toParty = distance2d(threat.x, threat.y, orders.ownerX, orders.ownerY);

        if (threat.aggressive && threat.visible && fightsOwnersParty(orders, threat) && toParty < nearest
            && toParty > 1.0f)
        {
            nearest = toParty;
            angle = std::atan2(threat.y - orders.ownerY, threat.x - orders.ownerX);
        }
    }

    // A Beast keeps the side its follow point has (petFollowPoint: the summoner's other pet, a Fiend or a second
    // Beast, keeps the other side); a bigger body stands further out.
    const float side = orders.slot % 2 == 0 ? 1.0f : -1.0f;
    const float distance = orders.guardDistance + orders.guardSizeShare * std::max(0.0f, radius);
    angle += side * orders.guardAngleDegrees * Pi / 180.0f;

    // Never in the crosshair's line: a spot inside the view's clear cone turns out to the cone's edge on its side.
    const float off = wrapAngle(angle - orders.ownerYawRadians);
    const float half = viewConeHalf(orders, distance, radius);

    if (orders.viewClearDegrees > 0.0f && std::abs(off) < half)
    {
        angle = orders.ownerYawRadians + (off < 0.0f || (off == 0.0f && side < 0.0f) ? -half : half);
    }

    x = orders.ownerX + std::cos(angle) * distance;
    y = orders.ownerY + std::sin(angle) * distance;
}

std::vector<PetStepDecision> applySummonerPets(ActorAiFrameFacts &facts, PetThreatMemory &memory)
{
    std::vector<PetStepDecision> decisions;
    float memorySeconds = 0.0f;

    forEachActor(facts, [&memorySeconds](const ActorAiFacts &actor)
    {
        if (actor.pet)
        {
            memorySeconds = std::max(memorySeconds, actor.pet->threatMemorySeconds);
        }
    });

    if (memorySeconds <= 0.0f)
    {
        memory.clear();
        return decisions;
    }

    const std::vector<PetThreat> threats = collectPetThreats(facts, memory, memorySeconds);

    forEachActor(facts, [&](ActorAiFacts &actor)
    {
        if (!actor.pet || actor.status.dead)
        {
            return;
        }

        const PetActorOrders &orders = *actor.pet;
        const SummonedPetKind kind = orders.role;

        // A Fiend is artillery: a row whose first attack is a blow shoots its missile every time. A Beast is a
        // bodyguard: it fights with its blows alone (its row's spells, an earth elemental's Rock Blast, would strike
        // from afar and wake the monsters around its target).
        if (kind == SummonedPetKind::Fiend && !actor.stats.attackConstraints.attack1IsRanged
            && actor.stats.attackConstraints.attack2IsRanged)
        {
            actor.stats.attack2Chance = 100;
        }
        else if (kind == SummonedPetKind::Beast)
        {
            actor.stats.hasSpell1 = false;
            actor.stats.hasSpell2 = false;

            if (actor.stats.attackConstraints.attack2IsRanged)
            {
                actor.stats.attack2Chance = 0;
            }
        }

        const auto current = actor.target.currentKind == ActorAiTargetKind::Actor
            ? std::find_if(threats.begin(), threats.end(), [&actor](const PetThreat &threat)
                { return threat.actorIndex == actor.target.currentActorIndex; })
            : threats.end();
        const uint32_t currentTargetId = current != threats.end() ? current->actorId : 0;
        // A Fiend shoots; a Beast fights with blows, so on the ground it reaches only what comes near the ground.
        const PetReach reach{.flies = actor.stats.canFly, .ranged = kind == SummonedPetKind::Fiend,
            .footZ = actor.movement.position.z, .height = float(actor.stats.height)};
        PetStepDecision decision;
        decision.actorIndex = actor.actorIndex;
        if (kind == SummonedPetKind::Fiend && actor.runtime.motionState == ActorAiMotionState::Attacking
            && actor.runtime.actionSeconds > 0.0f && currentTargetId != 0 && orders.mode != PetMode::Follow
            && !orders.movingToPoint && orders.attackActorId == 0 && actor.target.currentCanSense)
        {
            decision.targetActorId = currentTargetId;
        }
        else
        {
            decision.targetActorId = choosePetTarget(orders, kind, actor.movement.position.x, actor.movement.position.y,
                currentTargetId, threats, decision.attackEnded, reach);
        }
        decisions.push_back(decision);

        float homeX = 0.0f;
        float homeY = 0.0f;
        const float radius = float(actor.stats.radius);
        petHomePoint(orders, kind, threats, radius, homeX, homeY);
        // A walking pet keeps its spot on the floor under a flying party; a flying pet at the party's height (the
        // worlds steer a flyer's chest to the point, so its feet come to the spot's height).
        const float homeFootZ = petHomeFootZ(orders, actor.stats.canFly);
        const float homeZ = actor.stats.canFly
            ? homeFootZ + std::max(FlyerChestMinimum, float(actor.stats.height) * FlyerChestShare) : homeFootZ;
        const bool offHeight =
            actor.stats.canFly && std::abs(actor.movement.position.z - homeFootZ) > FlyerHeightSlack;

        const bool intercept = orders.interceptedBy != 0 && decision.targetActorId == orders.interceptedBy;
        const bool aggressive = intercept || (orders.mode == PetMode::Aggressive && orders.attackActorId == 0);
        const auto chosen = decision.targetActorId == 0 ? threats.end() : std::find_if(threats.begin(), threats.end(),
            [&decision](const PetThreat &threat) { return threat.actorId == decision.targetActorId; });
        const bool holdsChosen =
            currentTargetId != 0 && currentTargetId == decision.targetActorId && actor.target.currentCanSense;

        if (holdsChosen)
        {
            if (kind != SummonedPetKind::Fiend)
            {
                return;
            }

            // Aggressive: a Fiend stands and shoots once its target is within its range with a clear shot.
            if (aggressive && chosen != threats.end()
                && distance2d(chosen->x, chosen->y, actor.movement.position.x, actor.movement.position.y)
                    <= orders.fiendRange
                && actor.target.currentHasAttackLineOfSight)
            {
                actor.movement.movementAllowed = false;
                return;
            }

            // A Fiend shoots from its place: it stands, and walks back once pushed fightSlack past it.
            if (!aggressive
                && distance2d(homeX, homeY, actor.movement.position.x, actor.movement.position.y)
                    <= orders.fightSlack + orders.followDistance * PetFollowStartShare)
            {
                actor.movement.movementAllowed = false;
                return;
            }
        }

        // Aggressive: toward the target it chose (a Fiend until it has its shot; a pet the world has not given it yet).
        if (aggressive && chosen != threats.end())
        {
            const float targetZ = actor.stats.canFly ? chosen->z + chosen->height * 0.5f : chosen->z;
            walkPetTo(actor, orders, chosen->x, chosen->y, targetZ, true);
            return;
        }

        // An idle pet in the summoner's line of sight walks out of it, however near its spot (not on Stay: there
        // it holds where it was told).
        const bool inView = decision.targetActorId == 0 && !orders.movingToPoint && orders.mode != PetMode::Stay
            && petBlocksView(orders, actor.movement.position.x, actor.movement.position.y, radius);
        walkPetTo(actor, orders, homeX, homeY, homeZ, inView || offHeight);
    });

    return decisions;
}

bool petMayTarget(uint32_t chosenTargetId, uint32_t candidateActorId)
{
    return chosenTargetId != 0 && candidateActorId == chosenTargetId;
}

bool advancePetCatchUp(PetCatchUpWatch &watch, const PetCatchUpFacts &facts)
{
    if (facts.stay || facts.fighting)
    {
        watch = PetCatchUpWatch{};
        return false;
    }

    if (facts.distance > facts.teleportDistance)
    {
        return true;
    }

    watch.leashSeconds = facts.distance > facts.leash ? watch.leashSeconds + facts.deltaSeconds : 0.0f;
    // While the party is airborne only the ground counts: a walking pet under it is where it should be.
    const bool otherFloor = !facts.ownerAirborne && facts.height >= PetOtherFloorHeight;
    const bool away = otherFloor || facts.distance > facts.spotRange + facts.spotSlack;
    const float gap = facts.distance + (facts.ownerAirborne ? 0.0f : facts.height);

    if (!away)
    {
        watch.stuckSeconds = 0.0f;
        watch.bestGap = -1.0f;
    }
    else if (watch.bestGap < 0.0f || gap < watch.bestGap - CatchUpProgress)
    {
        watch.stuckSeconds = 0.0f;
        watch.bestGap = gap;
    }
    else
    {
        watch.stuckSeconds += facts.deltaSeconds;
    }

    return watch.leashSeconds >= facts.limitSeconds || watch.stuckSeconds >= facts.limitSeconds;
}
}
