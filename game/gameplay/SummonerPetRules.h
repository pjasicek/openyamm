#pragma once

#include "game/party/SummonedPetTypes.h"

#include <cstddef>
#include <cstdint>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
struct ActorAiFrameFacts;
struct GameplayActorTargetPolicyState;

// What the party tells a pet's body each frame (SummonerPetRuntime -> IGameplayWorldRuntime::updatePetBody): the
// party's order, the actor the party sent its pets at, where the summoner stands, where the pet stays, and the
// distances of pets.yml for the map (indoors or outdoors). The world keeps them on the actor (not saved); the pets'
// step in both worlds (applySummonerPets) reads them (devdocs/plans/SUMMONER_IMPLEMENTATION.md, "Pets: behaviour").
struct PetActorOrders
{
    PetMode mode = PetMode::Defend;
    // The kind it fights as: its own (Beast, Fiend), or a Swarm minion's and a champion's (SummonedPet::role).
    SummonedPetKind role = SummonedPetKind::Beast;
    // pet_attack: the actor every pet of the party goes for, 0 for none.
    uint32_t attackActorId = 0;
    uint32_t assistActorId = 0;
    float ownerHaste = 1.0f;
    // Its summoner's feet and facing (radians, the world's yaw), and its place among the summoner's pets (0 or 1: the
    // side it keeps).
    float ownerX = 0.0f;
    float ownerY = 0.0f;
    float ownerZ = 0.0f;
    float ownerYawRadians = 0.0f;
    uint32_t slot = 0;
    // Move To overrides the home point until arrival or melee contact, leaving mode unchanged.
    bool movingToPoint = false;
    uint32_t interceptedBy = 0;
    // Where to walk for Move To, otherwise the Stay anchor.
    float stayX = 0.0f;
    float stayY = 0.0f;
    float stayZ = 0.0f;
    // pets.yml, the map's values (SummonerPetTable).
    float followDistance = 200.0f;
    float guardDistance = 200.0f;
    float guardSizeShare = 1.5f;
    float guardAngleDegrees = 40.0f;
    float viewClearDegrees = 12.0f;
    float engageRadius = 1536.0f;
    float guardRadius = 1536.0f;
    float leash = 2048.0f;
    // Aggressive: how far from the party a monster fighting it is taken, and the stance's leash.
    float aggressiveEngageRadius = 5120.0f;
    float aggressiveLeash = 5632.0f;
    float stayReach = 768.0f;
    float fiendRange = 1536.0f;
    float fightSlack = 150.0f;
    float meleeReach = 320.0f;
    float threatMemorySeconds = 4.0f;
    float tauntReach = 512.0f;
    // The party is off the ground for a walking pet ("Flying and water"): it flies, or it stands on water a walker
    // would sink in (Water Walk). The floor under it (ownerFloorZ) is where a walking pet keeps its spot; a flying pet
    // keeps its spot at the party's height. Every distance is horizontal (as they all are but the "another floor" test).
    bool ownerAirborne = false;
    float ownerFloorZ = 0.0f;
    // pets.yml melee_reach_height: how far above a walking melee pet's head a monster's feet may be for its blow.
    float meleeReachHeight = 128.0f;
};

inline constexpr float PetFollowStartShare = 0.25f;

// A pet body's reach (petReaches): whether it flies or shoots, its feet and its height.
struct PetReach
{
    bool flies = true;
    bool ranged = false;
    float footZ = 0.0f;
    float height = 0.0f;
};

// Whether a pet reaches a monster whose feet are at targetFootZ: a flying or a ranged pet always, a walking melee pet
// (a Beast on the ground) when those feet are at most reachHeight above its head.
bool petReaches(const PetReach &pet, float targetFootZ, float reachHeight);

// The height a pet keeps its feet at while it fights no one: on Stay its stay point's; a flying pet the party's feet
// (in the air while the party flies); a walking pet the floor under the party (ownerFloorZ) while the party is
// airborne, else the party's feet.
float petHomeFootZ(const PetActorOrders &orders, bool flies);

// A pet body's hold on the party's side (Enslaved), renewed every frame while its record lives.
inline constexpr float PetControlSeconds = 3600.0f;

// One die plus a flat bonus with an exact mean of damage, or 1 for a nonpositive rating.
void petDamageDice(int damage, int &diceRolls, int &diceSides, int &bonus);

// The point a Fiend keeps (and every pet on Follow): followDistance behind its summoner and to the side, the first pet
// to the left, the second to the right.
void petFollowPoint(const PetActorOrders &orders, float &x, float &y);

// Taunt: a hostile monster (`chooser`) prefers a pet with a taunt reach (a Beast's; a Fiend's is 0) within that reach
// (edge to edge) over the party and over every other target, and the pet body its Bulwark names
// (GameplayActorTargetPolicyState::tauntedByActorId) at any distance.
bool petTaunts(
    const GameplayActorTargetPolicyState &chooser,
    const GameplayActorTargetPolicyState &candidate,
    float edgeDistance);

// The order in which a monster takes its targets, the lower rank first and the nearer among equals (both worlds' target
// choice): a monster hostile to the party takes the pet body its Bulwark names, then a Beast whose taunt reaches it, then
// the nearest of the rest (the party ranks with the rest).
inline constexpr int PetTargetRankBulwark = 0;
inline constexpr int PetTargetRankTaunt = 1;
inline constexpr int PetTargetRankNearest = 2;
int petTargetRank(
    const GameplayActorTargetPolicyState &chooser,
    const GameplayActorTargetPolicyState &candidate,
    float edgeDistance);

// A hostile monster as the pets see it (the threat rule, SUMMONER_IMPLEMENTATION.md "Pets: behaviour"), from one AI
// step's facts.
struct PetThreat
{
    size_t actorIndex = static_cast<size_t>(-1);
    uint32_t actorId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float radius = 0.0f;
    // Its feet and height (a walking melee pet reaches it only near the ground: petReaches).
    float z = 0.0f;
    float height = 0.0f;
    // The party it deals with (its position).
    float partyX = 0.0f;
    float partyY = 0.0f;
    // It fights the party or a pet (pursues or attacks it, or did so within threatMemorySeconds).
    bool aggressive = false;
    // The party sees it now (its line to the party is clear, whatever it targets: ActorTargetFacts::partyLineOfSight).
    bool visible = false;
    // Its target now: the party (with the gap between them, edge to the party's centre) or a pet (edge to edge). On a
    // pet only with a clear line to it (one behind a wall cannot strike or shoot it).
    bool fightsParty = false;
    float partyEdgeDistance = 0.0f;
    bool attackingPet = false;
    float petEdgeDistance = 0.0f;
    // It can shoot or cast.
    bool ranged = false;
};

// What a monster did lately, kept by the world between AI steps (runtime only): seconds it stays aggressive.
struct PetThreatTrace
{
    float seconds = 0.0f;
    uint32_t pursuedPetId = 0;
};

using PetThreatMemory = std::unordered_map<uint32_t, PetThreatTrace>;

// The threats of one AI step: every living monster that is no pet and fights the party's side, or did within
// `memorySeconds` (the memory is aged by the step and refreshed).
std::vector<PetThreat> collectPetThreats(const ActorAiFrameFacts &facts, PetThreatMemory &memory, float memorySeconds);

// Whom a pet fights now (0: no one), by the party's order and its kind: Follow none; the Attack command its actor
// while it lives and stays within the leash of the party (a Fiend only within its range; `attackEnded` when it is
// gone or past the leash); Defend a Beast the threats in melee with a member or a pet, else the nearest within the
// guard radius of the party, a Fiend the party's target or the nearest threat in range. Stay takes threats within
// stayReach of its stay point, a Fiend those in its range. Defend's threats are aggressive, seen by the party (or
// attacking a pet: in melee with one, or shooting one along a clear line; a melee monster merely chasing a pet out of
// the party's sight is waited for) and within the engage radius of the party; Stay's are aggressive. Aggressive picks
// the closest monster to the party within the aggressive engage radius that targets the party (seen or unseen) or is
// a threat attacking a pet. Both kinds use this rule (the Fiend walks into its range:
// applySummonerPets). A pet past its leash (Defend, Attack; Aggressive's own) fights no one. `currentTargetId` is
// kept among equals. Every distance is horizontal. A pet that does not reach a monster (`reach`, petReaches: a walking
// Beast under a flier) leaves it alone, the Attack command's too (the command goes on for the pets that reach it).
uint32_t choosePetTarget(
    const PetActorOrders &orders,
    SummonedPetKind kind,
    float petX,
    float petY,
    uint32_t currentTargetId,
    const std::vector<PetThreat> &threats,
    bool &attackEnded,
    const PetReach &reach = {});

// The point a pet keeps while it fights no one: on Stay its stay point; on Follow (and a Fiend always) its follow
// point; a Beast guardDistance + guardSizeShare x its radius out from the party, guardAngleDegrees to its follow
// point's side (so away from the summoner's other pet) of the nearest threat or else of where the summoner faces. A point within viewClearDegrees of the summoner's facing (plus the body's own width there) is turned
// out to that edge, so an idle pet never stands in the crosshair's line.
void petHomePoint(
    const PetActorOrders &orders,
    SummonedPetKind kind,
    const std::vector<PetThreat> &threats,
    float radius,
    float &x,
    float &y);
// Whether a body (its feet and radius) stands in the summoner's line of sight: in front, within viewClearDegrees of
// the facing plus its own angular width.
bool petBlocksView(const PetActorOrders &orders, float x, float y, float radius);

// A pet's choice in one step, for the world to keep (its next step's target filter: petMayTarget).
struct PetStepDecision
{
    size_t actorIndex = static_cast<size_t>(-1);
    uint32_t targetActorId = 0;
    bool attackEnded = false;
};

// The pets' step in both worlds after their scripted moves: threats, targets and walks. A pet keeps only the target it
// chose (a newly chosen one comes in the world's next step); a Fiend stands while it shoots (it walks back when it is
// fightSlack past its point; in Aggressive it walks toward its target until it is within fiendRange with a clear shot),
// and one whose first attack is a blow always uses its missile; in Aggressive a pet walks toward a target it chose but
// does not hold yet; a Beast fights with blows
// alone (no spells, no missile); a pet with no one to fight
// walks to its home point while it is more than a quarter of the follow distance from it (or while it blocks the
// summoner's view), running when farther than twice the distance.
std::vector<PetStepDecision> applySummonerPets(ActorAiFrameFacts &facts, PetThreatMemory &memory);

// The background actors (outside the active set) the pets' step reads by id. Such an actor has no target (outdoors,
// only one fleeing from the party targets it; the world keeps those out itself), so the pets take one only by id
// (choosePetTarget): the actor the party ordered them onto, the one a pet assists, the one that stopped a pet's trip,
// a pet's current target, or one they still remember fighting. Each world keeps these out of the held stand
// (BackgroundIdleSteps); every other idle background actor is held while pets are out, as without them. `Actor` is a
// world's actor state (petKind, petOrders, petTargetActorId).
template<class Actor>
std::vector<uint32_t> petWatchedActorIds(const std::vector<Actor> &actors, const PetThreatMemory &memory)
{
    std::vector<uint32_t> actorIds;

    for (const auto &[actorId, trace] : memory)
    {
        actorIds.push_back(actorId);
    }

    for (const Actor &actor : actors)
    {
        if (actor.petKind == SummonedPetKind::None)
        {
            continue;
        }

        const PetActorOrders &orders = actor.petOrders;

        for (const uint32_t actorId :
            {orders.attackActorId, orders.assistActorId, orders.interceptedBy, actor.petTargetActorId})
        {
            if (actorId != 0)
            {
                actorIds.push_back(actorId);
            }
        }
    }

    return actorIds;
}

// The world's target filter for a pet: only the actor its last step chose.
bool petMayTarget(uint32_t chosenTargetId, uint32_t candidateActorId);

// A pet more than this above or below the party (which is not airborne) stands on another floor.
inline constexpr float PetOtherFloorHeight = 384.0f;

// Catch-up ("Flying and water"; SummonerPetRuntime keeps one per body): a pet beyond its leash for `limitSeconds`, or
// with no way to its spot for as long (it stays away from its spot and comes no nearer: a cliff, deep water, the party
// flew over a lake or a wall, or it falls behind), reappears beside the party. Never on Stay, nor while it fights.
struct PetCatchUpWatch
{
    float leashSeconds = 0.0f;
    float stuckSeconds = 0.0f;
    // The nearest it came while away.
    float bestGap = -1.0f;
};

struct PetCatchUpFacts
{
    // Its horizontal distance and height difference from its summoner.
    float distance = 0.0f;
    float height = 0.0f;
    // How far from the party its spot lies (petHomePoint).
    float spotRange = 0.0f;
    bool ownerAirborne = false;
    bool stay = false;
    bool fighting = false;
    float leash = 2048.0f;
    // Away: farther from the party than its spot by this much (pets.yml follow_distance), or on another floor.
    float spotSlack = 200.0f;
    // Farther than this it comes at once (pets.yml teleport_distance).
    float teleportDistance = 3072.0f;
    // pets.yml stuck_seconds.
    float limitSeconds = 4.0f;
    float deltaSeconds = 0.0f;
};

// Advances the watch by one frame; true when the pet should catch up now (it stays true until the runtime resets the
// watch after placing it: a walking pet waits while the party is over water).
bool advancePetCatchUp(PetCatchUpWatch &watch, const PetCatchUpFacts &facts);
}
