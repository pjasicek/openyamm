#include "game/outdoor/OutdoorWorldRuntime.h"

#include "engine/Localization.h"
#include "game/coop/ReplicaWorldCalls.h"
#include "game/maps/SaveSections.h"

#include "game/gameplay/MonsterTargetChoice.h"
#include "game/gameplay/CinematicRuntime.h"
#include "game/gameplay/ArcaneWorldEffects.h"
#include "game/party/PlaythroughStatistics.h"
#include "game/gameplay/Mm9ActorRules.h"
#include "game/gameplay/ActorAiTrace.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/ScriptedActorMoves.h"
#include "game/gameplay/ActorVocalizationRules.h"
#include "game/audio/ActorAudioRules.h"
#include "game/data/ActorNameResolver.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/tables/ChestTable.h"
#include "game/fx/ParticleRecipes.h"
#include "game/fx/WorldFxSystem.h"
#include "game/gameplay/BountyHuntRuntime.h"
#include "game/gameplay/ChestRuntime.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/gameplay/GameplayBolsterRuntime.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayActorAiSystem.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/gameplay/GameplayFxService.h"
#include "game/gameplay/GameplayWorldItemPolicy.h"
#include "game/gameplay/LootContainerRuntime.h"
#include "game/gameplay/MonsterSpellSupport.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/gameplay/StealingRuntime.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemGenerator.h"
#include "game/items/ItemRuntime.h"
#include "game/items/WorldItemShape.h"
#include "game/mm9/Mm9HirelingServices.h"
#include "game/mm9/Mm9RudeDialogue.h"
#include "game/mm9/Mm9BarrelRuntime.h"
#include "game/gameplay/TreasureRuntime.h"
#include "game/events/EventProjectileSpells.h"
#include "game/outdoor/OutdoorGameView.h"
#include "game/tables/ItemTable.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorGameplayInputController.h"
#include "game/outdoor/OutdoorInteractionController.h"
#include "game/events/MechanismAudio.h"
#include "game/outdoor/OutdoorMechanismRuntime.h"
#include "game/outdoor/OutdoorPathfindingBuilder.h"
#include "game/outdoor/OutdoorPartyRuntime.h"
#include "game/party/EventSpellBuffs.h"
#include "game/scene/OutdoorSceneRuntime.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/SummoningSpellRules.h"
#include "game/rules/GameRules.h"
#include "game/audio/SoundIds.h"
#include "game/SpriteObjectDefs.h"
#include "game/party/SkillData.h"
#include "game/tables/ObjectTable.h"
#include "game/StringUtils.h"
#include "game/ui/GameplayOverlayTypes.h"
#include "game/ui/GameplayMinimapTransform.h"
#include "game/ui/WizardEyeMinimapRules.h"


#include <SDL3/SDL.h>
#include <bx/math.h>

#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr float GameMinutesPerRealSecond = 0.5f;
constexpr float CollisionEpsilon = 0.01f;
constexpr float OutdoorMechanismGeometryRefreshStepSeconds = 1.0f / 30.0f;
constexpr uint32_t OutdoorEnvironmentFlagNoTerrain = 0x08;
constexpr float ImmolationTickGameMinutes = 5.0f;
constexpr float ImmolationEffectRange = 307.0f;
constexpr float ImmolationEffectRangeSquared = ImmolationEffectRange * ImmolationEffectRange;
constexpr size_t ImmolationMaxAffectedActors = 100;

int rollImmolationDamage(uint32_t skillLevel, uint32_t seed)
{
    const uint32_t diceCount = std::max<uint32_t>(1, skillLevel);
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> die(1, 6);
    int damage = 0;

    for (uint32_t diceIndex = 0; diceIndex < diceCount; ++diceIndex)
    {
        damage += die(rng);
    }

    return damage;
}

std::string resolveSpawnedMapActorName(
    const MonsterTable &monsterTable,
    const MonsterTable::MonsterStatsEntry &stats,
    uint32_t uniqueNameId)
{
    if (uniqueNameId != 0)
    {
        const std::optional<std::string> uniqueName =
            monsterTable.getUniqueName(static_cast<int32_t>(uniqueNameId));

        if (uniqueName && !uniqueName->empty())
        {
            return *uniqueName;
        }
    }

    return stats.name;
}

int32_t cookedOutdoorNavigationSourceId(
    const OutdoorMapData &outdoorMapData,
    size_t bModelIndex,
    size_t faceIndex)
{
    if (!outdoorMapData.navigationData)
    {
        return -1;
    }

    const uint64_t sourceKey = OutdoorPathfindingBuilder::bModelSourceKey(bModelIndex, faceIndex);

    if (sourceKey == InvalidOutdoorNavigationSourceKey)
    {
        return -1;
    }

    const std::vector<OutdoorNavigationFacetReference> &facets = outdoorMapData.navigationData->facets;
    const std::vector<OutdoorNavigationFacetReference>::const_iterator facetIterator = std::lower_bound(
        facets.begin(),
        facets.end(),
        sourceKey,
        [](const OutdoorNavigationFacetReference &facet, uint64_t key)
        {
            return facet.sourceKey < key;
        });

    if (facetIterator == facets.end()
        || facetIterator->sourceKey != sourceKey)
    {
        return -1;
    }

    return facetIterator->pathSourceId;
}

constexpr int MinutesPerDay = 24 * 60;
constexpr int DaysPerMonth = 28;
constexpr uint32_t ActorInvisibleBit = static_cast<uint32_t>(EvtActorAttribute::Invisible);
constexpr uint32_t ActorAggressorBit = static_cast<uint32_t>(EvtActorAttribute::Aggressor);
constexpr uint32_t ActorHostileBit = static_cast<uint32_t>(EvtActorAttribute::Hostile);
constexpr uint32_t ActorAlertStatusBit = static_cast<uint32_t>(EvtActorAttribute::AlertStatus);
constexpr float TicksPerSecond = 128.0f;
constexpr float OeRealtimeRecoveryScale = 2.133333333333333f;
constexpr float HostilityCloseRange = 1024.0f;
constexpr float HostilityShortRange = 2560.0f;
constexpr float HostilityMediumRange = 5120.0f;
constexpr float HostilityLongRange = GameplayActorService::MaximumPartyEngagementRange;
constexpr float OutdoorActorAiTraceIntervalSeconds = 0.5f;
constexpr size_t OutdoorActorAiTraceDefaultActorLimit = 16;

bool outdoorMapActorCorpseWasConsumed(
    const std::vector<std::optional<GameplayCorpseViewState>> &corpseViews,
    size_t actorIndex)
{
    return actorIndex < corpseViews.size() && isConsumedCorpseView(corpseViews[actorIndex]);
}

bool environmentFlagEnabled(const char *pName)
{
    const char *pValue = std::getenv(pName);

    if (pValue == nullptr || *pValue == '\0')
    {
        return false;
    }

    const std::string value(pValue);
    return value != "0" && value != "false" && value != "FALSE" && value != "off" && value != "OFF";
}

std::optional<size_t> environmentSizeValue(const char *pName)
{
    const char *pValue = std::getenv(pName);

    if (pValue == nullptr || *pValue == '\0')
    {
        return std::nullopt;
    }

    char *pEnd = nullptr;
    const unsigned long long value = std::strtoull(pValue, &pEnd, 10);

    if (pEnd == pValue || (pEnd != nullptr && *pEnd != '\0'))
    {
        return std::nullopt;
    }

    return static_cast<size_t>(value);
}

const char *actorAiMovementActionName(ActorAiMovementAction action)
{
    switch (action)
    {
        case ActorAiMovementAction::None:
            return "none";
        case ActorAiMovementAction::Stand:
            return "stand";
        case ActorAiMovementAction::Move:
            return "move";
        case ActorAiMovementAction::Pursue:
            return "pursue";
        case ActorAiMovementAction::Flee:
            return "flee";
        case ActorAiMovementAction::Wander:
            return "wander";
    }

    return "unknown";
}

const char *actorAiTargetKindName(ActorAiTargetKind kind)
{
    switch (kind)
    {
        case ActorAiTargetKind::None:
            return "none";
        case ActorAiTargetKind::Party:
            return "party";
        case ActorAiTargetKind::Actor:
            return "actor";
    }

    return "unknown";
}

const char *pathPlanStatusName(PathPlanStatus status)
{
    switch (status)
    {
        case PathPlanStatus::NotRequested:
            return "not_requested";
        case PathPlanStatus::Success:
            return "success";
        case PathPlanStatus::Partial:
            return "partial";
        case PathPlanStatus::NoRoute:
            return "no_route";
        case PathPlanStatus::NodeLimitExceeded:
            return "node_limit";
        case PathPlanStatus::StaleRevision:
            return "stale_revision";
    }

    return "unknown";
}

const char *pathDiscardReasonName(ActorPathDiscardReason reason)
{
    switch (reason)
    {
        case ActorPathDiscardReason::None:
            return "none";
        case ActorPathDiscardReason::StaleGeneration:
            return "stale_generation";
        case ActorPathDiscardReason::StaleTarget:
            return "stale_target";
        case ActorPathDiscardReason::StaleSource:
            return "stale_source";
    }

    return "unknown";
}

const char *pathFacetKindName(PathFacetKind kind)
{
    switch (kind)
    {
        case PathFacetKind::Generic:
            return "generic";
        case PathFacetKind::Floor:
            return "floor";
        case PathFacetKind::Wall:
            return "wall";
        case PathFacetKind::Ceiling:
            return "ceiling";
        case PathFacetKind::Portal:
            return "portal";
    }

    return "unknown";
}

int pathFacetLogIndex(size_t facetIndex)
{
    return facetIndex == static_cast<size_t>(-1) ? -1 : static_cast<int>(facetIndex);
}

int pathFacetSourceId(const PathMap &pathMap, size_t facetIndex)
{
    const std::vector<PathFacet> &facets = pathMap.facets();

    if (facetIndex == static_cast<size_t>(-1) || facetIndex >= facets.size())
    {
        return -1;
    }

    return facets[facetIndex].sourceId;
}

const char *pathFacetKind(const PathMap &pathMap, size_t facetIndex)
{
    const std::vector<PathFacet> &facets = pathMap.facets();

    if (facetIndex == static_cast<size_t>(-1) || facetIndex >= facets.size())
    {
        return "none";
    }

    return pathFacetKindName(facets[facetIndex].kind);
}

void appendPathFloorSampleDebug(
    std::ostream &stream,
    const char *label,
    const PathMap &pathMap,
    const PathFloorSample &sample)
{
    stream << ' ' << label
        << "=(has=" << (sample.hasFloor ? 1 : 0)
        << ",void=" << (sample.inVoid ? 1 : 0)
        << ",z=" << sample.z
        << ",normal_z=" << sample.normalZ
        << ",facet=" << (sample.hasFloor ? pathFacetLogIndex(sample.facetIndex) : -1)
        << ",source=" << (sample.hasFloor ? pathFacetSourceId(pathMap, sample.facetIndex) : -1)
        << ",kind=" << (sample.hasFloor ? pathFacetKind(pathMap, sample.facetIndex) : "none")
        << ')';
}

void appendPathFloorQueryDebug(
    std::ostream &stream,
    const char *label,
    const PathMap &pathMap,
    const PathFloorQueryDebug &debug)
{
    stream << ' ' << label
        << "=(pos=" << debug.position.x << ',' << debug.position.y << ',' << debug.position.z
        << ",has=" << (debug.result.hasFloor ? 1 : 0)
        << ",void=" << (debug.result.inVoid ? 1 : 0)
        << ",z=" << debug.result.z
        << ",normal_z=" << debug.result.normalZ
        << ",facet=" << (debug.result.hasFloor ? pathFacetLogIndex(debug.result.facetIndex) : -1)
        << ",source=" << (debug.result.hasFloor ? pathFacetSourceId(pathMap, debug.result.facetIndex) : -1)
        << ",kind=" << (debug.result.hasFloor ? pathFacetKind(pathMap, debug.result.facetIndex) : "none")
        << ",candidates=" << debug.candidateCount
        << ",invalid=" << debug.invalidFacetCount
        << ",non_walkable=" << debug.nonWalkableCount
        << ",bounds_reject=" << debug.boundsRejectCount
        << ",polygon_reject=" << debug.polygonRejectCount
        << ",below=" << debug.belowCount
        << ",above=" << debug.aboveCount;
    appendPathFloorSampleDebug(stream, "best_below", pathMap, debug.bestBelow);
    appendPathFloorSampleDebug(stream, "best_above", pathMap, debug.bestAbove);
    stream << ')';
}

const char *outdoorSupportKindName(OutdoorSupportKind kind)
{
    switch (kind)
    {
        case OutdoorSupportKind::None:
            return "none";
        case OutdoorSupportKind::Terrain:
            return "terrain";
        case OutdoorSupportKind::BModelFace:
            return "bmodel";
    }

    return "unknown";
}

const ActorAiUpdate *findActorAiUpdate(const ActorAiFrameResult &result, size_t actorIndex)
{
    for (const ActorAiUpdate &update : result.actorUpdates)
    {
        if (update.actorIndex == actorIndex)
        {
            return &update;
        }
    }

    return nullptr;
}

bool outdoorActorAiTraceActorIncluded(const ActorAiFacts &facts, size_t emittedCount)
{
    if (const std::optional<size_t> tracedActorIndex =
            environmentSizeValue("OPENYAMM_OUTDOOR_ACTOR_AI_TRACE_ACTOR"))
    {
        return facts.actorIndex == *tracedActorIndex;
    }

    if (emittedCount >= OutdoorActorAiTraceDefaultActorLimit)
    {
        return false;
    }

    if (!environmentFlagEnabled("OPENYAMM_OUTDOOR_ACTOR_AI_TRACE_ALL") && facts.status.hostileToParty)
    {
        return false;
    }

    return facts.world.active || facts.movement.distanceToParty <= HostilityMediumRange;
}

uint16_t actorInspectPreviewSpriteFrameIndex(
    const OutdoorWorldRuntime::MapActorState &actor,
    OutdoorWorldRuntime::ActorAnimation animation)
{
    const size_t animationIndex = static_cast<size_t>(animation);

    if (animationIndex < actor.actionSpriteFrameIndices.size()
        && actor.actionSpriteFrameIndices[animationIndex] != 0)
    {
        return actor.actionSpriteFrameIndices[animationIndex];
    }

    return actor.spriteFrameIndex;
}

std::optional<int32_t> localMonsterRelation(
    const EventRuntimeState *pEventRuntimeState,
    uint32_t leftMonsterId,
    uint32_t rightMonsterId)
{
    if (pEventRuntimeState == nullptr)
    {
        return std::nullopt;
    }

    const auto iterator =
        pEventRuntimeState->monsterRelationOverrides.find(
            EventRuntime::monsterRelationOverrideKey(leftMonsterId, rightMonsterId));
    return iterator != pEventRuntimeState->monsterRelationOverrides.end()
        ? std::optional<int32_t>(iterator->second)
        : std::nullopt;
}

bool chestViewContainsItem(const GameplayChestViewState &view, uint32_t itemId)
{
    for (const GameplayChestItemState &item : view.items)
    {
        if (!item.isGold && (item.itemId == itemId || item.item.objectDescriptionId == itemId))
        {
            return true;
        }
    }

    for (const GameplayChestItemState &item : view.hiddenItems)
    {
        if (!item.isGold && (item.itemId == itemId || item.item.objectDescriptionId == itemId))
        {
            return true;
        }
    }

    return false;
}

std::optional<GameplayChestItemState> buildFixedChestItem(uint32_t itemId, const ItemTable *pItemTable)
{
    if (itemId == 0 || pItemTable == nullptr)
    {
        return std::nullopt;
    }

    GameplayChestItemState item = {};
    item.item = ItemGenerator::makeInventoryItem(itemId, *pItemTable, ItemGenerationMode::ChestLoot);
    item.itemId = item.item.objectDescriptionId;
    item.quantity = item.item.quantity;

    const ItemDefinition *pDefinition = pItemTable->get(item.itemId);
    item.width = pDefinition != nullptr ? std::max<uint8_t>(1, pDefinition->inventoryWidth) : 1;
    item.height = pDefinition != nullptr ? std::max<uint8_t>(1, pDefinition->inventoryHeight) : 1;
    return item;
}
constexpr float ActorMeleeRange = 307.2f;
// An Energy Guns Grandmaster's shots turn onto their target at most this fast, for this long.
constexpr float WeaponHomingRadiansPerSecond = 6.2831853f;
constexpr float WeaponHomingSeconds = 1.5f;
constexpr float ActiveActorUpdateRange = 5632.0f;
constexpr size_t MaxActiveActorUpdates = 48;
constexpr float TurnBasedActorStandMinSeconds = 1.0f;
constexpr float TurnBasedActorStandMaxSeconds = 2.0f;
constexpr float TurnBasedActorBoredFallbackSeconds = 2.0f;
constexpr float PeasantAggroRadius = 4096.0f;
constexpr float Mm9CivilianRunawayDistance = 2560.0f;
constexpr float Mm9GuardHelpRadius = 4096.0f;
constexpr float Mm9CivilianRunawaySeconds = 15.0f;
constexpr float Mm9CivilianHelpIntervalSeconds = 0.5f;
constexpr uint8_t Mm9GuardPlayerHitTolerance = 3;
constexpr float OutdoorFaceSpatialCellSize = 2048.0f;
constexpr uint16_t LevelDecorationVisibleOnMap = 0x0008;
constexpr bool DebugProjectileSpawnLogging = false;
constexpr bool DebugProjectileCollisionLogging = false;
constexpr bool DebugProjectileLifetimeLogging = false;
constexpr bool DebugProjectileImpactLogging = false;
constexpr bool DebugProjectileAoeLogging = false;
constexpr float ActorInertiaVelocityDecay = 0.8392334f;
constexpr float ActorInertiaReferenceFrameRate = 60.0f;
constexpr float ActorStopVelocitySquared = 400.0f;
constexpr float ActorKnockbackVelocityStep = 50.0f;
constexpr int ActorMaxKnockbackSteps = 10;

bool blasterProjectileTraceEnabled()
{
    static const bool environmentEnabled =
        []()
        {
            const char *pValue = std::getenv("OPENYAMM_BLASTER_PROJECTILE_TRACE");
            return pValue != nullptr && pValue[0] != '\0' && std::strcmp(pValue, "0") != 0;
        }();
    return environmentEnabled || gameplayCombatTraceEnabled();
}

void writeBlasterProjectileTrace(const std::string &message)
{
    if (gameplayCombatTraceEnabled())
    {
        gameplayCombatTraceWrite(message);
        return;
    }

    gameplayDebugTraceWrite(message);
}

bool projectileLooksLikeBlasterTraceTarget(const OutdoorWorldRuntime::ProjectileState &projectile)
{
    return projectile.sourceKind == OutdoorWorldRuntime::ProjectileState::SourceKind::Party
        && (projectile.objectDescriptionId == 555
            || projectile.objectName.find("Laser") != std::string::npos
            || projectile.objectName.find("laser") != std::string::npos
            || projectile.objectSpriteName.find("lzrbolt") != std::string::npos);
}

bool outdoorActorIsTerminalCorpse(const OutdoorWorldRuntime::MapActorState &actor)
{
    return actor.isDead
        || actor.currentHp <= 0
        || actor.aiState == OutdoorWorldRuntime::ActorAiState::Dying
        || actor.aiState == OutdoorWorldRuntime::ActorAiState::Dead;
}

bool outdoorActorCorpsePhysicsNeedsStep(const OutdoorWorldRuntime::MapActorState &actor)
{
    if (actor.anchored || !outdoorActorIsTerminalCorpse(actor) || actor.isInvisible)
    {
        return false;
    }

    return !actor.movementStateInitialized
        || actor.movementState.airborne
        || actor.velocityX * actor.velocityX + actor.velocityY * actor.velocityY >= ActorStopVelocitySquared
        || actor.velocityZ * actor.velocityZ >= ActorStopVelocitySquared;
}

float actorInertiaDecayForStep(float deltaSeconds)
{
    return std::pow(ActorInertiaVelocityDecay, deltaSeconds * ActorInertiaReferenceFrameRate);
}

float actorDamageKnockbackMagnitude(int damage, int maxHp)
{
    if (damage <= 0 || maxHp <= 0)
    {
        return 0.0f;
    }

    const int knockbackSteps =
        std::min(ActorMaxKnockbackSteps, static_cast<int>((20LL * damage) / maxHp));
    return ActorKnockbackVelocityStep * static_cast<float>(knockbackSteps);
}

bx::Vec3 actorKnockbackVelocityFromMagnitude(
    float actorX,
    float actorY,
    float actorZ,
    float sourceX,
    float sourceY,
    float sourceZ,
    float magnitude)
{
    if (magnitude <= 0.0f)
    {
        return {0.0f, 0.0f, 0.0f};
    }

    bx::Vec3 direction = {actorX - sourceX, actorY - sourceY, actorZ - sourceZ};
    const float length = std::sqrt(direction.x * direction.x + direction.y * direction.y + direction.z * direction.z);

    if (length <= 0.001f)
    {
        direction = {1.0f, 0.0f, 0.0f};
    }
    else
    {
        direction.x /= length;
        direction.y /= length;
        direction.z /= length;
    }

    return {direction.x * magnitude, direction.y * magnitude, direction.z * magnitude};
}

// A new map visit's own seed (normal play; scenarios set one from the root seed: setVisitSeed).
uint32_t drawVisitSeed()
{
    std::random_device randomDevice;
    const uint64_t timeSeed = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    return randomDevice() ^ uint32_t(timeSeed) ^ uint32_t(timeSeed >> 32);
}

// An immobile monster (MM8's Immobile kind, a Stationary one, a placed post: MapActorState::immobile holds all three)
// is never moved by a blow or a push; it still staggers. The originals never move a monster that cannot walk
// (OpenEnroth's movement step skips a speed of 0), and ours could never walk back.
bool actorKeepsItsPlace(const OutdoorWorldRuntime::MapActorState &actor)
{
    return actor.immobile;
}

bx::Vec3 actorKnockbackVelocity(
    const OutdoorWorldRuntime::MapActorState &actor,
    float sourceX,
    float sourceY,
    float sourceZ,
    int damage,
    int maxHp)
{
    if (actor.anchored || actorKeepsItsPlace(actor))
    {
        return {0.0f, 0.0f, 0.0f};
    }
    return actorKnockbackVelocityFromMagnitude(
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ + static_cast<float>(actor.height) * 0.5f,
        sourceX,
        sourceY,
        sourceZ,
        actorDamageKnockbackMagnitude(damage, maxHp));
}

int monsterResistanceForDamageType(
    const MonsterTable::MonsterStatsEntry &stats,
    CombatDamageType damageType)
{
    switch (damageType)
    {
        case CombatDamageType::Fire: return stats.fireResistance;
        case CombatDamageType::Air: return stats.airResistance;
        case CombatDamageType::Water: return stats.waterResistance;
        case CombatDamageType::Earth: return stats.earthResistance;
        case CombatDamageType::Spirit: return stats.spiritResistance;
        case CombatDamageType::Mind: return stats.mindResistance;
        case CombatDamageType::Body: return stats.bodyResistance;
        case CombatDamageType::Light: return stats.lightResistance;
        case CombatDamageType::Dark: return stats.darkResistance;
        case CombatDamageType::Energy: return 0;
        case CombatDamageType::Irresistible: return 0;
        case CombatDamageType::Arcane:
            return arcaneResistanceFromMagicResistances({stats.fireResistance, stats.airResistance,
                stats.waterResistance, stats.earthResistance, stats.spiritResistance, stats.mindResistance,
                stats.bodyResistance, stats.lightResistance, stats.darkResistance, stats.physicalResistance});
        case CombatDamageType::Physical:
        default:
            return stats.physicalResistance;
    }
}

// A party missile's resistance: a fire arrow takes the lower of physical and fire (MAW's Grandmaster bow).
int partyMissileResistance(
    const MonsterTable::MonsterStatsEntry &stats,
    CombatDamageType damageType,
    bool weakerOfPhysicalAndFire)
{
    return weakerOfPhysicalAndFire
        ? std::min(monsterResistanceForDamageType(stats, CombatDamageType::Physical),
            monsterResistanceForDamageType(stats, CombatDamageType::Fire))
        : monsterResistanceForDamageType(stats, damageType);
}

// The party's distance to an actor's edge on the ground, its radius off (MAW's Spellstrike picks bow or melee by it).
float partyEdgeDistance(float partyX, float partyY, const OutdoorWorldRuntime::MapActorState &actor)
{
    return std::hypot(partyX - actor.preciseX, partyY - actor.preciseY) - float(actor.radius);
}

int monsterHourOfPowerResistanceBonus(const OutdoorWorldRuntime::MapActorState &actor)
{
    if (actor.hourOfPowerRemainingSeconds <= 0.0f)
    {
        return 0;
    }

    return std::max(0, actor.hourOfPowerPower);
}

uint32_t monsterActorAttackSeed(
    uint32_t sourceActorId,
    uint32_t targetActorId,
    uint32_t attackDecisionCount,
    int damage,
    CombatDamageType damageType,
    uint32_t salt)
{
    return sourceActorId * 1103515245u
        ^ targetActorId * 2654435761u
        ^ attackDecisionCount * 2246822519u
        ^ static_cast<uint32_t>(std::max(0, damage)) * 3266489917u
        ^ static_cast<uint32_t>(damageType) * 668265263u
        ^ salt;
}

constexpr std::array<std::array<int, 3>, 6> EncounterDifficultyTierWeights = {{
    {{100, 0, 0}},
    {{90, 8, 2}},
    {{70, 20, 10}},
    {{50, 30, 20}},
    {{30, 40, 30}},
    {{10, 50, 40}},
}};
constexpr float GroundSnapHeight = 1.0f;
constexpr float OeNonFlyingActorRadius = 40.0f;
constexpr float ActorUpdateStepSeconds = 1.0f / 128.0f;
constexpr bool OutdoorActorPathfindingEnabled = true;
constexpr size_t OutdoorActorPathNodeLimit = 8000;
constexpr size_t OutdoorActorPathPlanBudgetPerStep = 2;
constexpr size_t OutdoorActorPathWorkerCount = 2;
constexpr float OutdoorGroundPathStepLength = 64.0f;
constexpr float OutdoorGroundPathStepHeight = 128.0f;
constexpr float OutdoorGroundPathSourceSnapDistance = static_cast<float>(OutdoorMapData::TerrainTileSize);
constexpr float OutdoorGroundPathPlanningRange = 12000.0f;
constexpr float OutdoorFlyingPathPlanningRange = 6000.0f;
constexpr double OutdoorPathFailedRetrySeconds = 3.0;
constexpr double OutdoorPathDirectCheckIntervalSeconds = 0.25;
constexpr double OutdoorPathMinReplanIntervalSeconds = 1.0;
constexpr double OutdoorPathShortcutCheckIntervalSeconds = 0.5;
constexpr float OutdoorPathSpatialGridCellSize = 512.0f;
constexpr float OutdoorGroundPathMinWaypointReachDistance = 48.0f;
constexpr float OutdoorGroundPathMaxWaypointReachDistance = 128.0f;
// A walker's deck over water lies from 32 under its feet to this over them (a step onto a dock; a deck it walks under
// is no support), and a step's centre within this reach of it.
constexpr float OutdoorActorWaterRestrictionBModelSupportRise = 32.0f;
constexpr float OutdoorActorWaterRestrictionStepReach = 8.0f;
// Catch-up limits per frame in real time; the game speed (setGameSpeed) multiplies them.
constexpr float MaxAccumulatedActorUpdateSeconds = 0.1f;
constexpr float ProjectileUpdateStepSeconds = 1.0f / 60.0f;
constexpr int MaxProjectileUpdateStepsPerFrame = 4;
// The journal reveal mask: side x side cells (88 on a classic map, 968 bytes) as packed bits, over the terrain frame
// (+/-32768 on a classic map).
size_t journalRevealMaskBytes(int side)
{
    return size_t(side) * size_t((side + 7) / 8);
}

void ensureJournalRevealMaskSize(std::vector<uint8_t> &bytes, int side)
{
    const size_t expectedSize = journalRevealMaskBytes(side);

    if (bytes.size() != expectedSize)
    {
        bytes.assign(expectedSize, 0);
    }
}

void setPackedRevealBit(std::vector<uint8_t> &bytes, int side, int cellX, int cellY)
{
    if (cellX < 0 || cellX >= side || cellY < 0 || cellY >= side)
    {
        return;
    }

    const size_t index = static_cast<size_t>(cellY * side + cellX);
    const size_t byteIndex = index / 8;

    if (byteIndex >= bytes.size())
    {
        return;
    }

    const uint8_t mask = static_cast<uint8_t>(1u << (7u - static_cast<unsigned>(index % 8)));
    bytes[byteIndex] |= mask;
}

void updateOutdoorJournalRevealMask(
    int side,
    float halfExtent,
    const OutdoorPartyRuntime &partyRuntime,
    MapDeltaData &outdoorMapDeltaData)
{
    ensureJournalRevealMaskSize(outdoorMapDeltaData.fullyRevealedCells, side);
    ensureJournalRevealMaskSize(outdoorMapDeltaData.partiallyRevealedCells, side);

    const OutdoorMoveState &moveState = partyRuntime.movementState();
    const float centerU = std::clamp(
        (moveState.x + halfExtent) / (halfExtent * 2.0f),
        0.0f,
        0.999999f);
    const float centerV = std::clamp(
        (halfExtent - moveState.y) / (halfExtent * 2.0f),
        0.0f,
        0.999999f);
    const int centerCellX = static_cast<int>(std::floor(centerU * static_cast<float>(side)));
    const int centerCellY = static_cast<int>(std::floor(centerV * static_cast<float>(side)));

    for (int offsetY = -10; offsetY < 10; ++offsetY)
    {
        const int cellY = centerCellY + offsetY;

        for (int offsetX = -10; offsetX < 10; ++offsetX)
        {
            const int cellX = centerCellX + offsetX;
            const int distanceSquared = offsetX * offsetX + offsetY * offsetY;

            if (distanceSquared > 100)
            {
                continue;
            }

            setPackedRevealBit(outdoorMapDeltaData.partiallyRevealedCells, side, cellX, cellY);

            if (distanceSquared <= 49)
            {
                setPackedRevealBit(outdoorMapDeltaData.fullyRevealedCells, side, cellX, cellY);
            }
        }
    }
}
constexpr float Pi = 3.14159265358979323846f;
constexpr float SpecialJumpAngleUnitsPerTurn = 2048.0f;
constexpr float LegacyOutdoorSpecialJumpGravity = 800.0f;
constexpr float OutdoorMovementGravity = 1280.0f;

int16_t legacyEventMonsterIdToStatsId(uint32_t eventMonsterId)
{
    if (eventMonsterId >= static_cast<uint32_t>(std::numeric_limits<int16_t>::max()))
    {
        return 0;
    }

    return static_cast<int16_t>(eventMonsterId + 1u);
}
constexpr float PartyTargetHeightOffset = 96.0f;
constexpr float ChestTrapForwardDepth = 96.0f;
constexpr float ChestTrapForwardPitchScale = 0.70710678f;
constexpr float ChestTrapCenterSpriteZOffset = 32.0f;
constexpr float OeTurnAwayFromWaterAngleRadians = Pi / 32.0f;
constexpr int DaggerWoundIslandMapId = 1;
constexpr uint32_t EventSpellSourceId = std::numeric_limits<uint32_t>::max();
constexpr float ProjectileFacePlaneEpsilon = 0.0001f;
constexpr float WorldItemThrowPitchRadians = Pi * 2.0f * (184.0f / 2048.0f);
constexpr float WorldItemThrowSpeed = 200.0f;
constexpr int MonsterDeathDropMinThrowSpeed = 200;
constexpr int MonsterDeathDropMaxThrowSpeed = 399;
constexpr float WorldItemGravity = 900.0f;
constexpr float WorldItemBounceFactor = 0.5f;
constexpr float WorldItemGroundDamping = 0.89263916f;
constexpr float WorldItemRestingHorizontalSpeedSquared = 400.0f;
constexpr float WorldItemBounceStopVelocity = 10.0f;
constexpr float WorldItemGroundClearance = 1.0f;
constexpr float WorldItemSupportFloorProbeHeight = 96.0f;
constexpr float WorldItemSupportFloorXySlack = 5.0f;
constexpr int32_t MapWeatherFoggy = 1;
constexpr int32_t MapWeatherSnowing = 2;
constexpr int32_t MapWeatherRaining = 4;
constexpr float DefaultOutdoorVisibilityDistance = 200000.0f;
constexpr uint8_t UnderwaterFogRed = 33;
constexpr uint8_t UnderwaterFogGreen = 142;
constexpr uint8_t UnderwaterFogBlue = 90;
constexpr size_t MaxOutdoorBloodSplats = 64;
constexpr size_t BloodSplatGridResolution = 10;
constexpr float BloodSplatHeightOffset = 2.0f;
constexpr float BloodSplatMinSurfaceHeightTolerance = 32.0f;
constexpr float ReanimatedActorWanderRadius = 1024.0f;

enum class InactiveActorDeathAction : uint8_t
{
    Continue = 0,
    HoldDead = 1,
    MarkDead = 2,
    AdvanceDying = 3,
};

struct InactiveActorDeathFrame
{
    InactiveActorDeathAction action = InactiveActorDeathAction::Continue;
    float actionSeconds = 0.0f;
    bool finishedDying = false;
};

struct OutdoorActiveActorCandidate
{
    size_t actorIndex = static_cast<size_t>(-1);
    float distanceToParty = 0.0f;
    // Its own update range beyond the shared one (an MM9 monster's senses; 0: the shared range).
    float activeRange = 0.0f;
    bool eligible = false;
    bool provoked = false;
    // The player whose party it fights: each party has its own number of active monsters.
    PlayerId partyPlayer = LocalPlayer;
};

InactiveActorDeathFrame resolveInactiveActorDeathFrame(
    bool dead,
    bool hpDepleted,
    bool dying,
    float actionSeconds,
    float deltaSeconds)
{
    InactiveActorDeathFrame result = {};

    if (dead)
    {
        result.action = InactiveActorDeathAction::HoldDead;
        return result;
    }

    if (!hpDepleted && !dying)
    {
        return result;
    }

    if (!dying)
    {
        result.action = InactiveActorDeathAction::MarkDead;
        return result;
    }

    result.action = InactiveActorDeathAction::AdvanceDying;
    result.actionSeconds = std::max(0.0f, actionSeconds - std::max(0.0f, deltaSeconds));
    result.finishedDying = result.actionSeconds <= 0.0f;
    return result;
}

uint32_t makeTintedFogColor(
    uint8_t brightness,
    bool hasFogTint,
    uint8_t tintRed,
    uint8_t tintGreen,
    uint8_t tintBlue)
{
    if (!hasFogTint)
    {
        return 0xff000000u
            | (static_cast<uint32_t>(brightness) << 16)
            | (static_cast<uint32_t>(brightness) << 8)
            | static_cast<uint32_t>(brightness);
    }

    const uint8_t red =
        static_cast<uint8_t>(std::clamp(std::lround(static_cast<float>(brightness) * tintRed / 255.0f), 0l, 255l));
    const uint8_t green =
        static_cast<uint8_t>(std::clamp(std::lround(static_cast<float>(brightness) * tintGreen / 255.0f), 0l, 255l));
    const uint8_t blue =
        static_cast<uint8_t>(std::clamp(std::lround(static_cast<float>(brightness) * tintBlue / 255.0f), 0l, 255l));
    return 0xff000000u
        | (static_cast<uint32_t>(blue) << 16)
        | (static_cast<uint32_t>(green) << 8)
        | static_cast<uint32_t>(red);
}

bx::Vec3 approximateOutdoorTerrainNormal(const OutdoorMapData &outdoorMapData, float x, float y)
{
    constexpr float SampleOffset = 32.0f;
    const float heightLeft = sampleOutdoorTerrainHeight(outdoorMapData, x - SampleOffset, y);
    const float heightRight = sampleOutdoorTerrainHeight(outdoorMapData, x + SampleOffset, y);
    const float heightDown = sampleOutdoorTerrainHeight(outdoorMapData, x, y - SampleOffset);
    const float heightUp = sampleOutdoorTerrainHeight(outdoorMapData, x, y + SampleOffset);
    const bx::Vec3 normal = {
        heightLeft - heightRight,
        heightDown - heightUp,
        SampleOffset * 2.0f
    };
    const float lengthSquared = normal.x * normal.x + normal.y * normal.y + normal.z * normal.z;

    if (lengthSquared <= 0.0001f)
    {
        return {0.0f, 0.0f, 1.0f};
    }

    const float inverseLength = 1.0f / std::sqrt(lengthSquared);
    return {normal.x * inverseLength, normal.y * inverseLength, normal.z * inverseLength};
}

float worldItemFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z)
{
    const float supportHeight = sampleOutdoorPlacementFloorHeight(outdoorMapData, x, y, z);
    const float renderedTerrainHeight = sampleOutdoorRenderedTerrainHeight(outdoorMapData, x, y);
    return std::max(supportHeight, renderedTerrainHeight) + WorldItemGroundClearance;
}

uint32_t makeAbgr(uint8_t red, uint8_t green, uint8_t blue)
{
    return 0xff000000u
        | (static_cast<uint32_t>(blue) << 16)
        | (static_cast<uint32_t>(green) << 8)
        | static_cast<uint32_t>(red);
}

SkillMastery normalizeEventSkillMastery(uint32_t rawSkillMastery)
{
    if (rawSkillMastery >= static_cast<uint32_t>(SkillMastery::Grandmaster))
    {
        return SkillMastery::Grandmaster;
    }

    return static_cast<SkillMastery>(rawSkillMastery);
}
std::vector<size_t> buildAllPartyMemberIndices(const Party &party)
{
    std::vector<size_t> memberIndices;
    memberIndices.reserve(party.members().size());

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        memberIndices.push_back(memberIndex);
    }

    return memberIndices;
}

std::string resolveFallbackSkyTextureName(const MapStatsEntry &map, const std::optional<OutdoorMapData> &outdoorMapData)
{
    if (outdoorMapData && !outdoorMapData->skyTexture.empty())
    {
        return toLowerCopy(outdoorMapData->skyTexture);
    }

    const std::string environmentName = toLowerCopy(map.environmentName);

    if (environmentName == "plains" || environmentName == "forest" || environmentName == "city")
    {
        return "plansky3";
    }

    if (environmentName == "underwater")
    {
        return "sky01";
    }

    return "plansky1";
}

bool isGenericSkySourceTextureName(const std::string &textureName)
{
    if (textureName.empty())
    {
        return true;
    }

    if (textureName.starts_with("plansky"))
    {
        return true;
    }

    return textureName == "sky01"
        || textureName == "sky03"
        || textureName == "sky04"
        || textureName == "sky05"
        || textureName == "sky06"
        || textureName == "cloudsabove";
}

std::string resolveRenderedSkyTextureName(const std::string &sourceSkyTextureName, float minutesOfDay)
{
    const std::string normalizedSourceSkyTextureName = toLowerCopy(sourceSkyTextureName);

    if (!isGenericSkySourceTextureName(normalizedSourceSkyTextureName))
    {
        return normalizedSourceSkyTextureName;
    }

    if (minutesOfDay >= 1200.0f && minutesOfDay < 1260.0f)
    {
        return "sunsetclouds";
    }

    if (minutesOfDay >= 1260.0f || minutesOfDay < 300.0f)
    {
        return "sky6pm";
    }

    if (minutesOfDay >= 300.0f && minutesOfDay < 360.0f)
    {
        return "sunsetclouds";
    }

    if (normalizedSourceSkyTextureName.starts_with("plansky") || normalizedSourceSkyTextureName.empty())
    {
        return "sky05";
    }

    return normalizedSourceSkyTextureName;
}

int monthFromGameMinutes(float gameMinutes)
{
    const int totalMinutes = std::max(0, static_cast<int>(std::floor(gameMinutes)));
    const int totalDays = totalMinutes / MinutesPerDay;
    return 1 + (totalDays / DaysPerMonth) % 12;
}

int mergedSeasonalWeatherOffset(int month)
{
    if (month < 3)
    {
        return 1;
    }

    if (month < 6)
    {
        return 2;
    }

    if (month < 9)
    {
        return 0;
    }

    return 1;
}

int mergedWeatherStateForProfile(const OutdoorWeatherProfile &profile, float gameMinutes, int mapId)
{
    if (profile.mergedSkyTextureNames.empty())
    {
        return 0;
    }

    const float minutesOfDay = std::fmod(std::max(gameMinutes, 0.0f), static_cast<float>(MinutesPerDay));
    const int hour = static_cast<int>(minutesOfDay / 60.0f);
    int weatherState = (hour > 21 || hour < 5) ? 1 : 0;
    weatherState += mergedSeasonalWeatherOffset(monthFromGameMinutes(gameMinutes));

    const int randomMax = std::max(0, static_cast<int>(profile.mergedSkyTextureNames.size()) - 2);
    const int dayIndex = std::max(0, static_cast<int>(std::floor(gameMinutes / static_cast<float>(MinutesPerDay))));
    uint32_t seed = 0x6d2b79f5u;
    seed ^= static_cast<uint32_t>(std::max(mapId, 0)) * 2246822519u;
    seed ^= static_cast<uint32_t>(dayIndex) * 3266489917u;
    std::mt19937 rng(seed);
    weatherState += std::uniform_int_distribution<int>(0, randomMax)(rng);

    return std::clamp(weatherState, 0, static_cast<int>(profile.mergedSkyTextureNames.size()) - 1);
}

std::string mergedSkyTextureNameForProfile(const OutdoorWeatherProfile &profile, int weatherState)
{
    if (!profile.mergedCustomSkyTextureName.empty())
    {
        return profile.mergedCustomSkyTextureName;
    }

    if (profile.mergedSkyTextureNames.empty())
    {
        return {};
    }

    const int skyIndex = std::clamp(weatherState, 0, static_cast<int>(profile.mergedSkyTextureNames.size()) - 1);
    return profile.mergedSkyTextureNames[static_cast<size_t>(skyIndex)];
}

OutdoorWorldRuntime::AtmosphereState buildAtmosphereSourceState(
    const MapStatsEntry &map,
    const std::optional<OutdoorMapData> &outdoorMapData,
    const std::optional<MapDeltaData> &outdoorMapDeltaData)
{
    OutdoorWorldRuntime::AtmosphereState result = {};
    bool noTerrainShell = false;

    if (outdoorMapDeltaData)
    {
        result.sourceSkyTextureName = toLowerCopy(outdoorMapDeltaData->locationTime.skyTextureName);
        result.weatherFlags = outdoorMapDeltaData->locationTime.weatherFlags;
        result.fogWeakDistance = outdoorMapDeltaData->locationTime.fogWeakDistance;
        result.fogStrongDistance = outdoorMapDeltaData->locationTime.fogStrongDistance;

        if (outdoorMapDeltaData->locationTime.reserved.size() >= sizeof(uint32_t))
        {
            uint32_t mapExtraBitsRaw = 0;
            std::memcpy(&mapExtraBitsRaw, outdoorMapDeltaData->locationTime.reserved.data(), sizeof(mapExtraBitsRaw));
            noTerrainShell = (mapExtraBitsRaw & OutdoorEnvironmentFlagNoTerrain) != 0;
        }
    }

    if (result.sourceSkyTextureName.empty() && !noTerrainShell)
    {
        result.sourceSkyTextureName = resolveFallbackSkyTextureName(map, outdoorMapData);
    }

    result.skyTextureName = result.sourceSkyTextureName;

    return result;
}

bool hasConfiguredFogState(const OutdoorWorldRuntime::AtmosphereState &atmosphereState)
{
    return (atmosphereState.weatherFlags & MapWeatherFoggy) != 0
        || atmosphereState.fogWeakDistance != 0
        || atmosphereState.fogStrongDistance != 0;
}

OutdoorFogDistances fallbackFogDistancesForProfile(const OutdoorWeatherProfile &profile)
{
    if (profile.defaultFog.strongDistance > 0)
    {
        return profile.defaultFog;
    }

    if (profile.redFog)
    {
        return profile.denseFog.strongDistance > 0 ? profile.denseFog : OutdoorFogDistances{0, 2048};
    }

    if (profile.underwater)
    {
        return profile.averageFog.strongDistance > 0 ? profile.averageFog : OutdoorFogDistances{0, 4096};
    }

    return profile.averageFog.strongDistance > 0 ? profile.averageFog : OutdoorFogDistances{0, 4096};
}

void applyAlwaysFoggyProfile(
    OutdoorWorldRuntime::AtmosphereState &atmosphereState,
    const OutdoorWeatherProfile &profile)
{
    if (!profile.alwaysFoggy)
    {
        return;
    }

    const OutdoorFogDistances distances = fallbackFogDistancesForProfile(profile);
    atmosphereState.weatherFlags |= MapWeatherFoggy;
    atmosphereState.fogWeakDistance = std::max(distances.weakDistance, 0);
    atmosphereState.fogStrongDistance = std::max(distances.strongDistance, 0);
}

void applyAuthoredDayNightFogProfile(
    OutdoorWorldRuntime::AtmosphereState &atmosphereState,
    const OutdoorWeatherProfile &profile)
{
    if (profile.fogMode != OutdoorFogMode::AuthoredDayNight)
    {
        return;
    }

    const OutdoorAuthoredFogState &fogState = atmosphereState.isNight
        ? profile.authoredNightFog
        : profile.authoredDayFog;

    if (!fogState.configured)
    {
        return;
    }

    atmosphereState.directFog = true;
    atmosphereState.hasAuthoredFogColor = true;
    atmosphereState.authoredFogRed = fogState.colorRgb[0];
    atmosphereState.authoredFogGreen = fogState.colorRgb[1];
    atmosphereState.authoredFogBlue = fogState.colorRgb[2];

    if (fogState.enabled)
    {
        atmosphereState.weatherFlags |= MapWeatherFoggy;
        atmosphereState.fogWeakDistance = fogState.distances.weakDistance;
        atmosphereState.fogStrongDistance = fogState.distances.strongDistance;
    }
    else
    {
        atmosphereState.weatherFlags &= ~MapWeatherFoggy;
        atmosphereState.fogWeakDistance = 0;
        atmosphereState.fogStrongDistance = 0;
    }
}

uint32_t underwaterFogColor()
{
    return makeAbgr(UnderwaterFogRed, UnderwaterFogGreen, UnderwaterFogBlue);
}

float normalizedAmbientBrightness(float minutesOfDay)
{
    const float ambient =
        0.15f + (std::sin(((minutesOfDay - 360.0f) * 2.0f * Pi) / 1440.0f) + 1.0f) * 0.27f;
    return std::clamp(ambient, 0.15f, 0.69f);
}

bool readInt32FromBytes(const std::vector<uint8_t> &bytes, size_t offset, int32_t &value)
{
    if (offset + sizeof(value) > bytes.size())
    {
        return false;
    }

    std::memcpy(&value, bytes.data() + offset, sizeof(value));
    return true;
}

std::string debugStringOrNone(const std::string &value)
{
    if (value.empty())
    {
        return "<none>";
    }

    return value;
}

const char *monsterAttackAbilityName(OutdoorWorldRuntime::MonsterAttackAbility ability)
{
    switch (ability)
    {
        case OutdoorWorldRuntime::MonsterAttackAbility::Attack1:
            return "attack1";
        case OutdoorWorldRuntime::MonsterAttackAbility::Attack2:
            return "attack2";
        case OutdoorWorldRuntime::MonsterAttackAbility::Spell1:
            return "spell1";
        case OutdoorWorldRuntime::MonsterAttackAbility::Spell2:
            return "spell2";

        default:
            return "unknown";
    }
}

const char *spellSourceKindName(OutdoorWorldRuntime::RuntimeSpellSourceKind sourceKind)
{
    switch (sourceKind)
    {
        case OutdoorWorldRuntime::RuntimeSpellSourceKind::Actor:
            return "monster";
        case OutdoorWorldRuntime::RuntimeSpellSourceKind::Event:
            return "event";
        case OutdoorWorldRuntime::RuntimeSpellSourceKind::Party:
            return "party";
        default:
            return "unknown";
    }
}

const char *projectileSourceKindName(OutdoorWorldRuntime::ProjectileState::SourceKind sourceKind)
{
    switch (sourceKind)
    {
        case OutdoorWorldRuntime::ProjectileState::SourceKind::Actor:
            return "monster";
        case OutdoorWorldRuntime::ProjectileState::SourceKind::Event:
            return "event";
        case OutdoorWorldRuntime::ProjectileState::SourceKind::Party:
            return "party";
        default:
            return "unknown";
    }
}

GameplayProjectileService::ProjectileDefinition buildGameplayProjectileDefinition(
    const OutdoorWorldRuntime::ResolvedProjectileDefinition &definition,
    uint16_t objectSpriteFrameIndex)
{
    GameplayProjectileService::ProjectileDefinition result = {};
    result.objectDescriptionId = definition.objectDescriptionId;
    result.objectSpriteId = definition.objectSpriteId;
    result.objectSpriteFrameIndex = objectSpriteFrameIndex;
    result.impactObjectDescriptionId = definition.impactObjectDescriptionId;
    result.objectFlags = definition.objectFlags;
    result.visualMode = definition.visualMode;
    result.radius = definition.radius;
    result.height = definition.height;
    result.spellId = definition.spellId;
    result.effectSoundId = definition.effectSoundId;
    result.lifetimeTicks = definition.lifetimeTicks;
    result.speed = definition.speed;
    result.objectName = definition.objectName;
    result.objectSpriteName = definition.objectSpriteName;
    return result;
}

OutdoorWorldRuntime::ProjectileState::SourceKind projectileSourceKindFromSpellSource(
    OutdoorWorldRuntime::RuntimeSpellSourceKind sourceKind)
{
    if (sourceKind == OutdoorWorldRuntime::RuntimeSpellSourceKind::Party)
    {
        return OutdoorWorldRuntime::ProjectileState::SourceKind::Party;
    }

    if (sourceKind == OutdoorWorldRuntime::RuntimeSpellSourceKind::Event)
    {
        return OutdoorWorldRuntime::ProjectileState::SourceKind::Event;
    }

    return OutdoorWorldRuntime::ProjectileState::SourceKind::Actor;
}

void logProjectileSpawn(
    const char *sourceKind,
    const OutdoorWorldRuntime::ProjectileState &projectile,
    float directionX,
    float directionY,
    float directionZ,
    float speed)
{
    if (!DebugProjectileSpawnLogging)
    {
        return;
    }

    std::cout
        << "Projectile spawn kind=" << sourceKind
        << " projectile=" << projectile.projectileId
        << " source=" << projectile.sourceId
        << " ability=" << monsterAttackAbilityName(projectile.ability)
        << " object=\"" << debugStringOrNone(projectile.objectName) << "\""
        << " sprite=\"" << debugStringOrNone(projectile.objectSpriteName) << "\""
        << " spriteId=" << projectile.objectSpriteId
        << " pos=(" << projectile.x << ", " << projectile.y << ", " << projectile.z << ")"
        << " dir=(" << directionX << ", " << directionY << ", " << directionZ << ")"
        << " speed=" << speed
        << " velocity=(" << projectile.velocityX << ", " << projectile.velocityY << ", " << projectile.velocityZ << ")"
        << " radius=" << projectile.radius
        << " height=" << projectile.height
        << " lifetimeTicks=" << projectile.lifetimeTicks
        << " spellId=" << projectile.spellId
        << '\n';
}

void logProjectileCollision(
    const OutdoorWorldRuntime::ProjectileState &projectile,
    const char *colliderKind,
    const std::string &colliderName,
    const bx::Vec3 &point)
{
    if (!DebugProjectileCollisionLogging)
    {
        return;
    }

    std::cout
        << "Projectile collision projectile=" << projectile.projectileId
        << " source=" << projectile.sourceId
        << " ability=" << monsterAttackAbilityName(projectile.ability)
        << " object=\"" << debugStringOrNone(projectile.objectName) << "\""
        << " sprite=\"" << debugStringOrNone(projectile.objectSpriteName) << "\""
        << " collider=" << colliderKind
        << " target=\"" << debugStringOrNone(colliderName) << "\""
        << " pos=(" << point.x << ", " << point.y << ", " << point.z << ")"
        << '\n';
}

void logProjectileLifetimeExpiry(const OutdoorWorldRuntime::ProjectileState &projectile)
{
    if (!DebugProjectileLifetimeLogging)
    {
        return;
    }

    std::cout
        << "Projectile expired projectile=" << projectile.projectileId
        << " source=" << projectile.sourceId
        << " ability=" << monsterAttackAbilityName(projectile.ability)
        << " object=\"" << debugStringOrNone(projectile.objectName) << "\""
        << " sprite=\"" << debugStringOrNone(projectile.objectSpriteName) << "\""
        << " pos=(" << projectile.x << ", " << projectile.y << ", " << projectile.z << ")"
        << " lifetimeTicks=" << projectile.lifetimeTicks
        << " ageTicks=" << projectile.timeSinceCreatedTicks
        << '\n';
}

void logProjectileImpactEffect(
    const OutdoorWorldRuntime::ProjectileState &projectile,
    const OutdoorWorldRuntime::ProjectileImpactState &effect)
{
    if (!DebugProjectileImpactLogging)
    {
        return;
    }

    std::cout
        << "Projectile impact effect projectile=" << projectile.projectileId
        << " effect=" << effect.effectId
        << " object=\"" << debugStringOrNone(effect.objectName) << "\""
        << " sprite=\"" << debugStringOrNone(effect.objectSpriteName) << "\""
        << " spriteId=" << effect.objectSpriteId
        << " pos=(" << effect.x << ", " << effect.y << ", " << effect.z << ")"
        << '\n';
}

void logProjectileAoeHit(
    const OutdoorWorldRuntime::ProjectileState &projectile,
    const char *pTargetKind,
    const bx::Vec3 &impactPoint,
    float radius)
{
    if (!DebugProjectileAoeLogging)
    {
        return;
    }

    std::cout
        << "Projectile aoe hit projectile=" << projectile.projectileId
        << " source=" << projectile.sourceId
        << " ability=" << monsterAttackAbilityName(projectile.ability)
        << " object=\"" << debugStringOrNone(projectile.objectName) << "\""
        << " sprite=\"" << debugStringOrNone(projectile.objectSpriteName) << "\""
        << " spellId=" << projectile.spellId
        << " target=" << pTargetKind
        << " radius=" << radius
        << " pos=(" << impactPoint.x << ", " << impactPoint.y << ", " << impactPoint.z << ")"
        << '\n';
}

float clampLength(float value, float maxValue)
{
    if (value > maxValue)
    {
        return maxValue;
    }

    if (value < -maxValue)
    {
        return -maxValue;
    }

    return value;
}

float length2d(float x, float y)
{
    return std::sqrt(x * x + y * y);
}

float length3d(float x, float y, float z)
{
    return std::sqrt(x * x + y * y + z * z);
}

float pointSegmentDistanceSquared2d(
    float pointX,
    float pointY,
    float segmentStartX,
    float segmentStartY,
    float segmentEndX,
    float segmentEndY,
    float &projectionFactor)
{
    const float segmentDeltaX = segmentEndX - segmentStartX;
    const float segmentDeltaY = segmentEndY - segmentStartY;
    const float segmentLengthSquared = segmentDeltaX * segmentDeltaX + segmentDeltaY * segmentDeltaY;

    if (segmentLengthSquared <= 0.0001f)
    {
        projectionFactor = 0.0f;
        const float deltaX = pointX - segmentStartX;
        const float deltaY = pointY - segmentStartY;
        return deltaX * deltaX + deltaY * deltaY;
    }

    projectionFactor =
        ((pointX - segmentStartX) * segmentDeltaX + (pointY - segmentStartY) * segmentDeltaY) / segmentLengthSquared;
    projectionFactor = std::clamp(projectionFactor, 0.0f, 1.0f);
    const float closestX = segmentStartX + segmentDeltaX * projectionFactor;
    const float closestY = segmentStartY + segmentDeltaY * projectionFactor;
    const float deltaX = pointX - closestX;
    const float deltaY = pointY - closestY;
    return deltaX * deltaX + deltaY * deltaY;
}

struct OutdoorProjectileActorProbe
{
    float progress = 0.0f;
    bx::Vec3 closest = {0.0f, 0.0f, 0.0f};
    float horizontalDistanceSquared = 0.0f;
    float collisionZ = 0.0f;
    float minZ = 0.0f;
    float maxZ = 0.0f;
    bool withinHorizontal = false;
    bool withinVertical = false;
};

OutdoorProjectileActorProbe probeOutdoorProjectileActor(
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    const OutdoorWorldRuntime::MapActorState &actor,
    float radius,
    float verticalPadding)
{
    OutdoorProjectileActorProbe probe = {};
    probe.horizontalDistanceSquared =
        pointSegmentDistanceSquared2d(
            actor.preciseX,
            actor.preciseY,
            segmentStart.x,
            segmentStart.y,
            segmentEnd.x,
            segmentEnd.y,
            probe.progress);
    probe.closest = {
        segmentStart.x + (segmentEnd.x - segmentStart.x) * probe.progress,
        segmentStart.y + (segmentEnd.y - segmentStart.y) * probe.progress,
        segmentStart.z + (segmentEnd.z - segmentStart.z) * probe.progress
    };
    probe.collisionZ = probe.closest.z;
    probe.minZ = actor.preciseZ - verticalPadding;
    probe.maxZ = actor.preciseZ + static_cast<float>(actor.height) + verticalPadding;
    probe.withinHorizontal = probe.horizontalDistanceSquared <= radius * radius;
    probe.withinVertical = probe.collisionZ >= probe.minZ && probe.collisionZ <= probe.maxZ;
    return probe;
}

bool outdoorProjectileActorProbeIsTraceWorthy(const OutdoorProjectileActorProbe &probe, float radius)
{
    const float expandedRadius = radius + 192.0f;
    return probe.horizontalDistanceSquared <= expandedRadius * expandedRadius
        && probe.collisionZ >= probe.minZ - 512.0f
        && probe.collisionZ <= probe.maxZ + 512.0f;
}

const char *outdoorProjectileTraceCollisionKindName(OutdoorWorldRuntime::ProjectileCollisionKind kind)
{
    switch (kind)
    {
        case OutdoorWorldRuntime::ProjectileCollisionKind::None: return "none";
        case OutdoorWorldRuntime::ProjectileCollisionKind::Party: return "party";
        case OutdoorWorldRuntime::ProjectileCollisionKind::Actor: return "actor";
        case OutdoorWorldRuntime::ProjectileCollisionKind::BModel: return "bmodel";
        case OutdoorWorldRuntime::ProjectileCollisionKind::Terrain: return "terrain";
    }

    return "unknown";
}

void traceOutdoorBlasterProjectileActorProbe(
    const OutdoorWorldRuntime::ProjectileState &projectile,
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    size_t actorIndex,
    const OutdoorWorldRuntime::MapActorState &actor,
    const char *pDecision,
    const OutdoorProjectileActorProbe &probe,
    float hitRadius,
    const OutdoorWorldRuntime::ProjectileCollisionFacts &bestCollision)
{
    std::ostringstream out;
    out
        << "blaster_projectile_actor_probe scene=outdoor"
        << " projectile=" << projectile.projectileId
        << " object_id=" << projectile.objectDescriptionId
        << " object=\"" << projectile.objectName << "\""
        << " sprite=\"" << projectile.objectSpriteName << "\""
        << " actor_index=" << actorIndex
        << " actor_id=" << actor.actorId
        << " monster_id=" << actor.monsterId
        << " decision=" << pDecision
        << " start=(" << segmentStart.x << "," << segmentStart.y << "," << segmentStart.z << ")"
        << " end=(" << segmentEnd.x << "," << segmentEnd.y << "," << segmentEnd.z << ")"
        << " closest=(" << probe.closest.x << "," << probe.closest.y << "," << probe.closest.z << ")"
        << " progress=" << probe.progress
        << " horizontal_distance=" << std::sqrt(probe.horizontalDistanceSquared)
        << " collision_z=" << probe.collisionZ
        << " actor_min_z=" << probe.minZ
        << " actor_max_z=" << probe.maxZ
        << " hit_radius=" << hitRadius
        << " within_horizontal=" << (probe.withinHorizontal ? 1 : 0)
        << " within_vertical=" << (probe.withinVertical ? 1 : 0);

    if (bestCollision.hit)
    {
        out
            << " current_best_kind=" << outdoorProjectileTraceCollisionKindName(bestCollision.kind)
            << " current_best_factor=" << bestCollision.factor
            << " current_best_actor=" << bestCollision.actorIndex
            << " current_best_face=" << bestCollision.faceIndex
            << " current_best_collider=\"" << bestCollision.colliderName << "\"";
    }
    else
    {
        out << " current_best_kind=none";
    }

    writeBlasterProjectileTrace(out.str());
}

float normalizeAngleRadians(float angle)
{
    while (angle <= -Pi)
    {
        angle += 2.0f * Pi;
    }

    while (angle > Pi)
    {
        angle -= 2.0f * Pi;
    }

    return angle;
}

uint32_t inactiveActorDecisionSeed(uint32_t actorId, uint32_t counter, uint32_t salt)
{
    return static_cast<uint32_t>(actorId + 1) * 1103515245u
        + counter * 2654435761u
        + salt;
}

float turnBasedActorStandSeconds(uint32_t decisionSeed)
{
    constexpr uint32_t Resolution = 1000u;
    const float spanSeconds = TurnBasedActorStandMaxSeconds - TurnBasedActorStandMinSeconds;
    return TurnBasedActorStandMinSeconds
        + spanSeconds * static_cast<float>(decisionSeed % (Resolution + 1u)) / static_cast<float>(Resolution);
}

float shortestAngleDistanceRadians(float left, float right)
{
    return std::abs(normalizeAngleRadians(left - right));
}

float lengthSquared3d(float x, float y, float z)
{
    return x * x + y * y + z * z;
}

void faceDirection(OutdoorWorldRuntime::MapActorState &actor, float deltaX, float deltaY);

bool isWithinRange3d(float x, float y, float z, float range)
{
    return range > 0.0f && lengthSquared3d(x, y, z) <= range * range;
}

bool isOutdoorLandMaskWater(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    if (!outdoorLandMask || outdoorLandMask->empty())
    {
        return false;
    }

    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int tileX = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int tileY = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    const int landMaskWidth = outdoorMapData.terrainSide - 1;
    const size_t tileIndex = static_cast<size_t>(tileY * landMaskWidth + tileX);

    if (tileIndex >= outdoorLandMask->size())
    {
        return false;
    }

    return (*outdoorLandMask)[tileIndex] == 0;
}

bool isOutdoorMonsterWaterTile(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float x,
    float y)
{
    return isOutdoorTerrainWater(outdoorMapData, x, y)
        || isOutdoorLandMaskWater(outdoorMapData, outdoorLandMask, x, y);
}

bool canMonsterWalkOnWater(const MonsterTable::MonsterStatsEntry *pStats)
{
    return pStats != nullptr && pStats->hasKind(MonsterKind::Swimmer);
}

bx::Vec3 outdoorTerrainTileCenter(const OutdoorMapData &outdoorMapData, int tileX, int tileY)
{
    return {
        outdoorGridCornerWorldX(outdoorMapData, tileX) + static_cast<float>(OutdoorMapData::TerrainTileSize) * 0.5f,
        outdoorGridCornerWorldY(outdoorMapData, tileY) - static_cast<float>(OutdoorMapData::TerrainTileSize) * 0.5f,
        0.0f
    };
}

bool findNearbyLandDirection(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    float actorX,
    float actorY,
    float &directionX,
    float &directionY)
{
    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, actorX);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, actorY);
    const int tileX = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int tileY = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    float bestDistanceSquared = std::numeric_limits<float>::max();
    bool found = false;

    for (int candidateY = tileY - 1; candidateY <= tileY + 1; ++candidateY)
    {
        if (candidateY < 0 || candidateY >= outdoorMapData.terrainSide - 1)
        {
            continue;
        }

        for (int candidateX = tileX - 1; candidateX <= tileX + 1; ++candidateX)
        {
            if (candidateX < 0 || candidateX >= outdoorMapData.terrainSide - 1)
            {
                continue;
            }

            const bx::Vec3 center = outdoorTerrainTileCenter(outdoorMapData, candidateX, candidateY);

            if (isOutdoorMonsterWaterTile(outdoorMapData, outdoorLandMask, center.x, center.y))
            {
                continue;
            }

            const float deltaX = center.x - actorX;
            const float deltaY = center.y - actorY;
            const float distanceSquared = deltaX * deltaX + deltaY * deltaY;

            if (distanceSquared >= bestDistanceSquared || distanceSquared <= 0.01f)
            {
                continue;
            }

            bestDistanceSquared = distanceSquared;
            directionX = deltaX;
            directionY = deltaY;
            found = true;
        }
    }

    if (!found)
    {
        return false;
    }

    const float distance = length2d(directionX, directionY);

    if (distance <= 0.01f)
    {
        return false;
    }

    directionX /= distance;
    directionY /= distance;
    return true;
}

enum class OutdoorWaterRestrictionResult
{
    None,
    RedirectedToLand,
    BlockedByWater,
};

const char *outdoorWaterRestrictionResultName(OutdoorWaterRestrictionResult result)
{
    switch (result)
    {
        case OutdoorWaterRestrictionResult::None:
            return "none";
        case OutdoorWaterRestrictionResult::RedirectedToLand:
            return "redirected_to_land";
        case OutdoorWaterRestrictionResult::BlockedByWater:
            return "blocked_by_water";
    }

    return "unknown";
}

void rotateDirectionClockwise(float &directionX, float &directionY, float radians)
{
    const float cosine = std::cos(radians);
    const float sine = std::sin(radians);
    const float rotatedX = directionX * cosine + directionY * sine;
    const float rotatedY = -directionX * sine + directionY * cosine;
    directionX = rotatedX;
    directionY = rotatedY;
}

// A deck over water (a bridge, a dock) is land for a walker: a body still on one stands where it is, and a step goes
// on while its centre stays over one. The test asks the map's faces near the feet, not the body's support state,
// which a walker on a humped deck can lose a hair under its surface (P2 F24, X1 p1: a guard on Vertigo Bridge,
// airborne by its state on the deck, was held there as over water for good).
bool outdoorWalkerHasDeckUnder(
    const OutdoorMovementController *pMovementController,
    const OutdoorWorldRuntime::MapActorState &actor,
    float x,
    float y,
    float reach)
{
    const float footZ = actor.movementStateInitialized ? actor.movementState.footZ : actor.preciseZ;
    return pMovementController != nullptr
        && pMovementController->hasNonFluidBModelFloorUnder(
            x, y, footZ, reach, OutdoorActorWaterRestrictionBModelSupportRise);
}

// The water rule's test of where a walker stands: its centre over a water tile, no deck under its body.
bool outdoorWalkerStandsOverWater(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const OutdoorMovementController *pMovementController,
    const OutdoorWorldRuntime::MapActorState &actor,
    float bodyRadius)
{
    return isOutdoorMonsterWaterTile(outdoorMapData, outdoorLandMask, actor.preciseX, actor.preciseY)
        && !outdoorWalkerHasDeckUnder(pMovementController, actor, actor.preciseX, actor.preciseY, bodyRadius);
}

// The most a push lowers a walker in one step, as indoors (IndoorActorMaxDropHeight): further is a ledge.
constexpr float OutdoorActorPushMaxDropHeight = 100.0f;

// Whether a push's step (from `startState` to the actor's resolved movement state) takes a living walker where the
// indoor ledge guard would not let it go: over a drop, onto water or lava (a swimmer aside) or the void, unless a deck
// carries it there. A walker already over water may be pushed on.
bool outdoorPushStepRefused(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const OutdoorMovementController *pMovementController,
    const MonsterTable::MonsterStatsEntry &stats,
    const OutdoorWorldRuntime::MapActorState &actor,
    const OutdoorMoveState &startState,
    float bodyRadius)
{
    const float endX = actor.movementState.x;
    const float endY = actor.movementState.y;

    if (std::abs(endX - startState.x) <= 0.001f && std::abs(endY - startState.y) <= 0.001f)
    {
        return false;
    }

    const OutdoorSupportFloorSample floor = sampleOutdoorSupportFloor(
        outdoorMapData, endX, endY, startState.footZ, OutdoorActorPushMaxDropHeight, 0.0f);

    if (!floor.hasFloor || floor.height < startState.footZ - OutdoorActorPushMaxDropHeight)
    {
        return true;
    }

    if (canMonsterWalkOnWater(&stats))
    {
        return false;
    }

    const auto barred = [&outdoorMapData, &outdoorLandMask](float x, float y)
    {
        const int cellX = static_cast<int>(std::floor(outdoorWorldToGridXFloat(outdoorMapData, x)));
        const int cellY = static_cast<int>(std::floor(outdoorWorldToGridYFloat(outdoorMapData, y)));
        return isOutdoorMonsterWaterTile(outdoorMapData, outdoorLandMask, x, y)
            || isOutdoorVoidCell(outdoorMapData, cellX, cellY);
    };
    const bool startOverWater = isOutdoorMonsterWaterTile(outdoorMapData, outdoorLandMask, startState.x, startState.y)
        && !outdoorWalkerHasDeckUnder(pMovementController, actor, startState.x, startState.y, bodyRadius);
    return !startOverWater && barred(endX, endY)
        && !outdoorWalkerHasDeckUnder(
            pMovementController, actor, endX, endY, OutdoorActorWaterRestrictionStepReach);
}

OutdoorWaterRestrictionResult applyOutdoorWaterRestriction(
    const OutdoorMapData &outdoorMapData,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const OutdoorMovementController *pMovementController,
    const MonsterTable::MonsterStatsEntry *pStats,
    OutdoorWorldRuntime::MapActorState &actor,
    float bodyRadius,
    float moveSpeed,
    float &desiredMoveX,
    float &desiredMoveY,
    OutdoorWorldRuntime::ActorAiState &nextAiState,
    OutdoorWorldRuntime::ActorAnimation &nextAnimation)
{
    if (pStats == nullptr
        || pStats->canFly
        || canMonsterWalkOnWater(pStats)
        || (std::abs(desiredMoveX) <= 0.001f && std::abs(desiredMoveY) <= 0.001f))
    {
        return OutdoorWaterRestrictionResult::None;
    }

    const auto hasNonFluidBModelSupport =
        [pMovementController, &actor](float x, float y) -> bool
    {
        return outdoorWalkerHasDeckUnder(pMovementController, actor, x, y, OutdoorActorWaterRestrictionStepReach);
    };

    const bool onWater =
        outdoorWalkerStandsOverWater(outdoorMapData, outdoorLandMask, pMovementController, actor, bodyRadius);

    if (onWater)
    {
        float shoreDirectionX = 0.0f;
        float shoreDirectionY = 0.0f;

        if (!findNearbyLandDirection(
                outdoorMapData,
                outdoorLandMask,
                actor.preciseX,
                actor.preciseY,
                shoreDirectionX,
                shoreDirectionY))
        {
            desiredMoveX = 0.0f;
            desiredMoveY = 0.0f;
            return OutdoorWaterRestrictionResult::BlockedByWater;
        }

        desiredMoveX = shoreDirectionX;
        desiredMoveY = shoreDirectionY;
        faceDirection(actor, desiredMoveX, desiredMoveY);
        nextAiState = OutdoorWorldRuntime::ActorAiState::Fleeing;
        nextAnimation = OutdoorWorldRuntime::ActorAnimation::Walking;
        return OutdoorWaterRestrictionResult::RedirectedToLand;
    }

    // A walker keeps off the void past the world's edge (terrain.void) as off water, unless a deck carries it there
    // (F75, X6 p14: Xeen's sand worms walked off the land into the Sphinx cove).
    const auto barred = [&outdoorMapData, &outdoorLandMask](float x, float y)
    {
        const int cellX = static_cast<int>(std::floor(outdoorWorldToGridXFloat(outdoorMapData, x)));
        const int cellY = static_cast<int>(std::floor(outdoorWorldToGridYFloat(outdoorMapData, y)));
        return isOutdoorMonsterWaterTile(outdoorMapData, outdoorLandMask, x, y)
            || isOutdoorVoidCell(outdoorMapData, cellX, cellY);
    };
    const float moveDeltaX = desiredMoveX * moveSpeed * ActorUpdateStepSeconds;
    const float moveDeltaY = desiredMoveY * moveSpeed * ActorUpdateStepSeconds;
    const float candidateX = actor.preciseX + moveDeltaX;
    const float candidateY = actor.preciseY + moveDeltaY;

    if (!barred(candidateX, candidateY) || hasNonFluidBModelSupport(candidateX, candidateY))
    {
        return OutdoorWaterRestrictionResult::None;
    }

    rotateDirectionClockwise(desiredMoveX, desiredMoveY, OeTurnAwayFromWaterAngleRadians);
    const float rotatedLength = length2d(desiredMoveX, desiredMoveY);

    if (rotatedLength > 0.01f)
    {
        desiredMoveX /= rotatedLength;
        desiredMoveY /= rotatedLength;
    }
    else
    {
        desiredMoveX = 0.0f;
        desiredMoveY = 0.0f;
    }

    const float rotatedCandidateX = actor.preciseX + desiredMoveX * moveSpeed * ActorUpdateStepSeconds;
    const float rotatedCandidateY = actor.preciseY + desiredMoveY * moveSpeed * ActorUpdateStepSeconds;

    if (length2d(desiredMoveX, desiredMoveY) <= 0.001f
        || (barred(rotatedCandidateX, rotatedCandidateY)
            && !hasNonFluidBModelSupport(rotatedCandidateX, rotatedCandidateY)))
    {
        desiredMoveX = 0.0f;
        desiredMoveY = 0.0f;
        return OutdoorWaterRestrictionResult::BlockedByWater;
    }

    faceDirection(actor, desiredMoveX, desiredMoveY);
    nextAiState = OutdoorWorldRuntime::ActorAiState::Fleeing;
    nextAnimation = OutdoorWorldRuntime::ActorAnimation::Walking;
    return OutdoorWaterRestrictionResult::RedirectedToLand;
}

void faceDirection(OutdoorWorldRuntime::MapActorState &actor, float deltaX, float deltaY)
{
    if (std::abs(deltaX) <= 0.01f && std::abs(deltaY) <= 0.01f)
    {
        return;
    }

    actor.yawRadians = std::atan2(deltaY, deltaX);
}

void faceMoveDirection(OutdoorWorldRuntime::MapActorState &actor, float directionX, float directionY)
{
    const float directionLength = length2d(directionX, directionY);

    if (directionLength <= 0.01f)
    {
        return;
    }

    actor.moveDirectionX = directionX / directionLength;
    actor.moveDirectionY = directionY / directionLength;
    actor.yawRadians = std::atan2(actor.moveDirectionY, actor.moveDirectionX);
}

float monsterRecoverySeconds(int recoveryTicks)
{
    return std::max(0.3f, static_cast<float>(recoveryTicks) / TicksPerSecond * OeRealtimeRecoveryScale);
}

bool isProjectileSpellName(const std::string &spellName)
{
    return isMonsterProjectileSpellName(spellName);
}

GameplayProjectileVisualMode outdoorProjectileVisualModeForFxRecipe(
    int spellId,
    const std::string &objectName,
    const std::string &spriteName,
    uint16_t objectFlags)
{
    const FxRecipes::ProjectileRecipe recipe =
        FxRecipes::classifyProjectileRecipe(spellId, objectName, spriteName, objectFlags);
    const FxRecipes::ProjectileFxRecipe &fxRecipe = FxRecipes::projectileFxRecipe(recipe);

    return fxRecipe.renderProjectileBillboard
        ? GameplayProjectileVisualMode::SpriteBillboard
        : GameplayProjectileVisualMode::FxOnly;
}

bool outdoorMonsterSelfBuffSpellName(const std::string &spellName)
{
    return isMonsterSelfActionSpellName(spellName);
}

bool outdoorMonsterSpellCastSupported(const std::string &spellName)
{
    return isProjectileSpellName(spellName)
        || toLowerCopy(spellName) == "meteor shower"
        || toLowerCopy(spellName) == "starburst"
        || outdoorMonsterSelfBuffSpellName(spellName);
}

bool resolveProjectileDefinition(
    const MonsterTable::MonsterStatsEntry &stats,
    OutdoorWorldRuntime::MonsterAttackAbility ability,
    const MonsterProjectileTable &projectileTable,
    const ObjectTable &objectTable,
    const SpellTable &spellTable,
    OutdoorWorldRuntime::ResolvedProjectileDefinition &definition)
{
    definition = {};

    if (ability == OutdoorWorldRuntime::MonsterAttackAbility::Attack1
        || ability == OutdoorWorldRuntime::MonsterAttackAbility::Attack2)
    {
        const std::string &projectileToken =
            ability == OutdoorWorldRuntime::MonsterAttackAbility::Attack1
                ? stats.attack1MissileType
                : stats.attack2MissileType;
        const MonsterProjectileEntry *pProjectileEntry = projectileTable.findByToken(projectileToken);

        if (pProjectileEntry == nullptr)
        {
            return false;
        }

        const ObjectEntry *pObjectEntry = objectTable.findByObjectId(static_cast<int16_t>(pProjectileEntry->objectId));

        if (pObjectEntry == nullptr)
        {
            return false;
        }

        const std::optional<uint16_t> objectDescriptionId =
            objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(pProjectileEntry->objectId));

        if (!objectDescriptionId)
        {
            return false;
        }

        definition.objectDescriptionId = *objectDescriptionId;
        definition.objectSpriteId = pObjectEntry->spriteId;
        definition.objectFlags = pObjectEntry->flags;
        definition.visualMode =
            GameplayProjectileService::monsterProjectileVisualModeForObjectId(pProjectileEntry->objectId);
        definition.radius = static_cast<uint16_t>(std::max<int>(pObjectEntry->radius, 16));
        definition.height = static_cast<uint16_t>(std::max<int>(pObjectEntry->height, 16));
        definition.lifetimeTicks = static_cast<uint32_t>(std::max<int>(pObjectEntry->lifetimeTicks, 64));
        definition.speed = static_cast<float>(std::max<int>(pObjectEntry->speed, 2000));
        definition.objectName = pObjectEntry->internalName;
        definition.objectSpriteName = pObjectEntry->spriteName;
        definition.shieldTier = pProjectileEntry->shieldTier;
        definition.impactSoundId = pProjectileEntry->impactSoundId;

        if (pProjectileEntry->impactObjectId > 0)
        {
            const ObjectEntry *pImpactEntry =
                objectTable.findByObjectId(static_cast<int16_t>(pProjectileEntry->impactObjectId));
            const std::optional<uint16_t> impactDescriptionId =
                objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(pProjectileEntry->impactObjectId));

            if (pImpactEntry != nullptr && impactDescriptionId)
            {
                definition.impactObjectDescriptionId = *impactDescriptionId;
                definition.impactObjectSpriteId = pImpactEntry->spriteId;
                definition.impactObjectName = pImpactEntry->internalName;
                definition.impactObjectSpriteName = pImpactEntry->spriteName;
            }
        }

        return true;
    }

    const std::string &spellName =
        ability == OutdoorWorldRuntime::MonsterAttackAbility::Spell1 ? stats.spell1Name : stats.spell2Name;

    // A condition spell flies only for a monster that may cast it (spell1CastSupported, spell_conditions).
    if (!isProjectileSpellName(spellName) && !isMonsterConditionSpellName(spellName))
    {
        return false;
    }

    const SpellEntry *pSpellEntry = spellTable.findByName(spellName);

    if (pSpellEntry == nullptr || pSpellEntry->displayObjectId <= 0)
    {
        return false;
    }

    const ObjectEntry *pObjectEntry = objectTable.findByObjectId(static_cast<int16_t>(pSpellEntry->displayObjectId));
    const std::optional<uint16_t> objectDescriptionId =
        objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(pSpellEntry->displayObjectId));

    if (pObjectEntry == nullptr || !objectDescriptionId)
    {
        return false;
    }

    definition.objectDescriptionId = *objectDescriptionId;
    definition.objectSpriteId = pObjectEntry->spriteId;
    definition.objectFlags = pObjectEntry->flags;
    definition.radius = static_cast<uint16_t>(std::max<int>(pObjectEntry->radius, 16));
    definition.height = static_cast<uint16_t>(std::max<int>(pObjectEntry->height, 16));
    definition.lifetimeTicks = static_cast<uint32_t>(std::max<int>(pObjectEntry->lifetimeTicks, 64));
    definition.speed = static_cast<float>(std::max<int>(pObjectEntry->speed, 2000));
    definition.spellId = pSpellEntry->id;
    definition.effectSoundId = pSpellEntry->effectSoundId;
    definition.objectName = pObjectEntry->internalName;
    definition.objectSpriteName = pObjectEntry->spriteName;
    definition.visualMode = outdoorProjectileVisualModeForFxRecipe(
        definition.spellId,
        definition.objectName,
        definition.objectSpriteName,
        definition.objectFlags);

    if (pSpellEntry->impactDisplayObjectId > 0)
    {
        const ObjectEntry *pImpactEntry =
            objectTable.findByObjectId(static_cast<int16_t>(pSpellEntry->impactDisplayObjectId));
        const std::optional<uint16_t> impactDescriptionId =
            objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(pSpellEntry->impactDisplayObjectId));

        if (pImpactEntry != nullptr && impactDescriptionId)
        {
            definition.impactObjectDescriptionId = *impactDescriptionId;
            definition.impactObjectSpriteId = pImpactEntry->spriteId;
            definition.impactObjectName = pImpactEntry->internalName;
            definition.impactObjectSpriteName = pImpactEntry->spriteName;
        }
    }

    return true;
}

bool resolveSpellDefinition(
    const SpellEntry &spell,
    const ObjectTable &objectTable,
    OutdoorWorldRuntime::ResolvedProjectileDefinition &definition)
{
    definition = {};

    if (spell.displayObjectId <= 0)
    {
        return false;
    }

    const ObjectEntry *pObjectEntry = objectTable.findByObjectId(static_cast<int16_t>(spell.displayObjectId));
    const std::optional<uint16_t> objectDescriptionId =
        objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(spell.displayObjectId));

    if (pObjectEntry == nullptr || !objectDescriptionId)
    {
        return false;
    }

    definition.objectDescriptionId = *objectDescriptionId;
    definition.objectSpriteId = pObjectEntry->spriteId;
    definition.objectFlags = pObjectEntry->flags;
    definition.radius = static_cast<uint16_t>(std::max<int>(pObjectEntry->radius, 16));
    definition.height = static_cast<uint16_t>(std::max<int>(pObjectEntry->height, 16));
    definition.lifetimeTicks = static_cast<uint32_t>(std::max<int>(pObjectEntry->lifetimeTicks, 64));
    definition.speed = static_cast<float>(std::max<int>(pObjectEntry->speed, 2000));
    definition.spellId = spell.id;
    definition.effectSoundId = spell.effectSoundId;
    definition.objectName = pObjectEntry->internalName;
    definition.objectSpriteName = pObjectEntry->spriteName;
    definition.visualMode = outdoorProjectileVisualModeForFxRecipe(
        definition.spellId,
        definition.objectName,
        definition.objectSpriteName,
        definition.objectFlags);
    const SpellId resolvedSpellId = spellIdFromValue(std::max(spell.id, 0));

    if (resolvedSpellId == SpellId::Sparks)
    {
        definition.objectFlags |= ObjectDescBounce;
    }
    else if (resolvedSpellId == SpellId::RockBlast)
    {
        definition.objectFlags |= ObjectDescBounce;
        definition.objectFlags &= ~ObjectDescNoGravity;
    }

    if (spell.impactDisplayObjectId > 0)
    {
        const ObjectEntry *pImpactEntry =
            objectTable.findByObjectId(static_cast<int16_t>(spell.impactDisplayObjectId));
        const std::optional<uint16_t> impactDescriptionId =
            objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(spell.impactDisplayObjectId));

        if (pImpactEntry != nullptr && impactDescriptionId)
        {
            definition.impactObjectDescriptionId = *impactDescriptionId;
            definition.impactObjectSpriteId = pImpactEntry->spriteId;
            definition.impactObjectName = pImpactEntry->internalName;
            definition.impactObjectSpriteName = pImpactEntry->spriteName;
        }
    }

    return true;
}

bool resolveObjectProjectileDefinition(
    int objectId,
    int impactObjectId,
    const ObjectTable &objectTable,
    OutdoorWorldRuntime::ResolvedProjectileDefinition &definition)
{
    definition = {};

    if (objectId <= 0)
    {
        return false;
    }

    const ObjectEntry *pObjectEntry = objectTable.findByObjectId(static_cast<int16_t>(objectId));
    const std::optional<uint16_t> objectDescriptionId =
        objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(objectId));

    if (pObjectEntry == nullptr || !objectDescriptionId)
    {
        return false;
    }

    definition.objectDescriptionId = *objectDescriptionId;
    definition.objectSpriteId = pObjectEntry->spriteId;
    definition.objectFlags = pObjectEntry->flags;
    definition.radius = static_cast<uint16_t>(std::max<int>(pObjectEntry->radius, 16));
    definition.height = static_cast<uint16_t>(std::max<int>(pObjectEntry->height, 16));
    definition.lifetimeTicks = static_cast<uint32_t>(std::max<int>(pObjectEntry->lifetimeTicks, 64));
    definition.speed = static_cast<float>(std::max<int>(pObjectEntry->speed, 2000));
    definition.objectName = pObjectEntry->internalName;
    definition.objectSpriteName = pObjectEntry->spriteName;

    if (impactObjectId > 0)
    {
        const ObjectEntry *pImpactEntry = objectTable.findByObjectId(static_cast<int16_t>(impactObjectId));
        const std::optional<uint16_t> impactDescriptionId =
            objectTable.findDescriptionIdByObjectId(static_cast<int16_t>(impactObjectId));

        if (pImpactEntry != nullptr && impactDescriptionId)
        {
            definition.impactObjectDescriptionId = *impactDescriptionId;
            definition.impactObjectSpriteId = pImpactEntry->spriteId;
            definition.impactObjectName = pImpactEntry->internalName;
            definition.impactObjectSpriteName = pImpactEntry->spriteName;
        }
    }

    return true;
}

float minutesToSeconds(float minutes)
{
    return minutes * 60.0f;
}

float hoursToSeconds(float hours)
{
    return hours * 3600.0f;
}

GameplayProjectileService::ProjectilePartyImpactDamageInput buildProjectilePartyImpactDamageInput(
    const OutdoorWorldRuntime::ProjectileState &projectile,
    const MonsterTable *pMonsterTable,
    const SpellTable *pSpellTable,
    const std::vector<OutdoorWorldRuntime::MapActorState> &mapActors)
{
    GameplayProjectileService::ProjectilePartyImpactDamageInput input = {};
    input.sourceKind = projectile.sourceKind;
    input.eventSource = projectile.sourceId == EventSpellSourceId;
    input.projectileDamage = projectile.damage;
    input.spellId = projectile.spellId;
    input.skillLevel = projectile.skillLevel;
    input.monsterAbility = projectile.ability;

    if (projectile.sourceKind == OutdoorWorldRuntime::ProjectileState::SourceKind::Party)
    {
        return input;
    }

    if (pMonsterTable == nullptr)
    {
        return input;
    }

    const MonsterTable::MonsterStatsEntry *pStats = nullptr;

    if (projectile.sourceMonsterId != 0)
    {
        pStats = pMonsterTable->findStatsById(projectile.sourceMonsterId);
    }
    else
    {
        for (const OutdoorWorldRuntime::MapActorState &actor : mapActors)
        {
            if (actor.actorId != projectile.sourceId)
            {
                continue;
            }

            pStats = pMonsterTable->findStatsById(actor.monsterId);
            break;
        }
    }

    if (pStats == nullptr)
    {
        return input;
    }

    input.hasMonsterFacts = true;
    input.monsterLevel = pStats->level;
    input.attack1Damage.diceRolls = pStats->attack1Damage.diceRolls;
    input.attack1Damage.diceSides = pStats->attack1Damage.diceSides;
    input.attack1Damage.bonus = pStats->attack1Damage.bonus;
    input.attack2Damage.diceRolls = pStats->attack2Damage.diceRolls;
    input.attack2Damage.diceSides = pStats->attack2Damage.diceSides;
    input.attack2Damage.bonus = pStats->attack2Damage.bonus;

    if (pSpellTable != nullptr)
    {
        if (const SpellEntry *pSpellEntry = pSpellTable->findByName(pStats->spell1Name))
        {
            input.spell1Damage.baseDamage = pSpellEntry->damageBase;
            input.spell1Damage.diceSides = pSpellEntry->damageDiceSides;
            input.spell1Damage.skillLevel = pStats->spell1SkillLevel;
            input.spell1Damage.skillMastery = pStats->spell1SkillMastery;
        }

        if (const SpellEntry *pSpellEntry = pSpellTable->findByName(pStats->spell2Name))
        {
            input.spell2Damage.baseDamage = pSpellEntry->damageBase;
            input.spell2Damage.diceSides = pSpellEntry->damageDiceSides;
            input.spell2Damage.skillLevel = pStats->spell2SkillLevel;
            input.spell2Damage.skillMastery = pStats->spell2SkillMastery;
        }
    }

    return input;
}

float resolveActorGroundZ(
    const OutdoorMapData *pOutdoorMapData,
    const MonsterTable::MonsterStatsEntry *pStats,
    uint16_t radius,
    float x,
    float y,
    float currentZ
)
{
    if (pOutdoorMapData == nullptr)
    {
        return currentZ;
    }

    const OutdoorSupportFloorSample supportFloor = sampleOutdoorSupportFloor(
        *pOutdoorMapData,
        x,
        y,
        currentZ,
        5.0f,
        std::max(5.0f, static_cast<float>(radius)));
    const bool bModelGround = outdoorMapUsesBModelGround(*pOutdoorMapData);
    const float terrainFloorZ = bModelGround ? currentZ : sampleOutdoorRenderedTerrainHeight(*pOutdoorMapData, x, y);
    float floorZ = terrainFloorZ;

    if (supportFloor.fromBModel && currentZ + CollisionEpsilon >= supportFloor.height)
    {
        floorZ = bModelGround ? supportFloor.height : std::max(floorZ, supportFloor.height);
    }

    if (pStats != nullptr && pStats->canFly)
    {
        return std::max(currentZ, floorZ);
    }

    return floorZ;
}

float actorCollisionRadius(
    const OutdoorWorldRuntime::MapActorState &actor,
    const MonsterTable::MonsterStatsEntry *pStats)
{
    if (pStats != nullptr && !pStats->canFly)
    {
        return OeNonFlyingActorRadius;
    }

    if (actor.radius > 0)
    {
        return static_cast<float>(actor.radius);
    }

    return OeNonFlyingActorRadius;
}

// The actor's own height, even below its width (indoorActorCollisionHeight explains why).
float actorCollisionHeight(
    const OutdoorWorldRuntime::MapActorState &actor,
    float collisionRadius)
{
    return actor.height > 0 ? static_cast<float>(actor.height) : collisionRadius * 2.0f + 2.0f;
}

bool isActorUnavailableForCombat(const OutdoorWorldRuntime::MapActorState &actor);

std::vector<OutdoorActorCollision> buildNearbyActorMovementColliders(
    const std::vector<OutdoorWorldRuntime::MapActorState> &mapActors,
    const std::vector<bool> &activeActorMask,
    const MonsterTable &monsterTable)
{
    std::vector<OutdoorActorCollision> colliders;

    if (mapActors.empty())
    {
        return colliders;
    }

    colliders.reserve(mapActors.size());

    for (size_t actorIndex = 0; actorIndex < mapActors.size(); ++actorIndex)
    {
        if (actorIndex >= activeActorMask.size() || !activeActorMask[actorIndex])
        {
            continue;
        }

        const OutdoorWorldRuntime::MapActorState &actor = mapActors[actorIndex];

        if (isActorUnavailableForCombat(actor))
        {
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(actor.monsterId);
        const float collisionRadius = actorCollisionRadius(actor, pStats);
        const float collisionHeight = actorCollisionHeight(actor, collisionRadius);

        if (collisionRadius <= 0.0f || collisionHeight <= 0.0f)
        {
            continue;
        }

        OutdoorActorCollision collider = {};
        collider.source = OutdoorActorCollisionSource::MapDelta;
        collider.sourceIndex = actorIndex;
        collider.radius = static_cast<uint16_t>(std::lround(collisionRadius));
        collider.height = static_cast<uint16_t>(std::lround(collisionHeight));
        collider.worldX = actor.preciseX;
        collider.worldY = actor.preciseY;
        collider.worldZ = actor.preciseZ + GroundSnapHeight;
        collider.group = actor.group;
        collider.name = actor.displayName;
        colliders.push_back(std::move(collider));
    }

    return colliders;
}

void syncActorFromMovementState(OutdoorWorldRuntime::MapActorState &actor)
{
    actor.preciseX = actor.movementState.x;
    actor.preciseY = actor.movementState.y;
    actor.preciseZ = actor.movementState.footZ - GroundSnapHeight;
    actor.x = static_cast<int>(std::lround(actor.preciseX));
    actor.y = static_cast<int>(std::lround(actor.preciseY));
    actor.z = static_cast<int>(std::lround(actor.preciseZ));
}

void applyResolvedActorHorizontalVelocity(
    OutdoorWorldRuntime::MapActorState &actor,
    const bx::Vec3 &resolvedVelocity,
    bool updateMoveDirection)
{
    actor.velocityX = resolvedVelocity.x;
    actor.velocityY = resolvedVelocity.y;

    if (!updateMoveDirection)
    {
        return;
    }

    const float horizontalSpeed = length2d(resolvedVelocity.x, resolvedVelocity.y);

    if (horizontalSpeed <= CollisionEpsilon)
    {
        return;
    }

    actor.moveDirectionX = resolvedVelocity.x / horizontalSpeed;
    actor.moveDirectionY = resolvedVelocity.y / horizontalSpeed;
    actor.yawRadians = std::atan2(actor.moveDirectionY, actor.moveDirectionX);
}

bool outdoorFaceBlocksMovement(const OutdoorFaceGeometryData &face)
{
    return !hasFaceAttribute(face.attributes, FaceAttribute::Untouchable);
}

bool tryMoveActorInWorld(
    OutdoorWorldRuntime::MapActorState &actor,
    const OutdoorMapData &outdoorMapData,
    const std::vector<OutdoorFaceGeometryData> &faces,
    const MonsterTable::MonsterStatsEntry *pStats,
    float deltaX,
    float deltaY
)
{
    const float candidateX = actor.preciseX + deltaX;
    const float candidateY = actor.preciseY + deltaY;
    const bool canFly = pStats != nullptr && pStats->canFly;

    if (!canFly && outdoorTerrainSlopeTooHigh(outdoorMapData, candidateX, candidateY))
    {
        const float terrainHeight = sampleOutdoorRenderedTerrainHeight(outdoorMapData, candidateX, candidateY);

        if (terrainHeight > actor.preciseZ + 8.0f)
        {
            return false;
        }
    }

    const float candidateZ = resolveActorGroundZ(
        &outdoorMapData,
        pStats,
        actor.radius,
        candidateX,
        candidateY,
        actor.preciseZ);
    const float radius = static_cast<float>(actor.radius > 0 ? actor.radius : 40);
    const float height = static_cast<float>(actor.height > 0 ? actor.height : 120);

    for (const OutdoorFaceGeometryData &face : faces)
    {
        if (!outdoorFaceBlocksMovement(face) || face.isWalkable)
        {
            continue;
        }

        if (isOutdoorCylinderBlockedByFace(face, candidateX, candidateY, candidateZ, radius, height))
        {
            return false;
        }
    }

    actor.preciseX = candidateX;
    actor.preciseY = candidateY;
    actor.preciseZ = candidateZ;
    return true;
}

void applyOeOutdoorSteepSlopeResponse(
    OutdoorWorldRuntime::MapActorState &actor,
    const OutdoorMapData &outdoorMapData,
    const MonsterTable::MonsterStatsEntry *pStats)
{
    if (pStats == nullptr || pStats->canFly)
    {
        return;
    }

    const float terrainFloorZ = sampleOutdoorRenderedTerrainHeight(
        outdoorMapData,
        actor.preciseX,
        actor.preciseY);

    if (actor.preciseZ > terrainFloorZ + GroundSnapHeight + 2.0f)
    {
        return;
    }

    if (!outdoorTerrainSlopeTooHigh(outdoorMapData, actor.preciseX, actor.preciseY))
    {
        return;
    }

    actor.preciseZ = terrainFloorZ;

    const bx::Vec3 terrainNormal = approximateOutdoorTerrainNormal(
        outdoorMapData,
        actor.preciseX,
        actor.preciseY);
    const bx::Vec3 actorVelocity = {actor.velocityX, actor.velocityY, actor.velocityZ};
    const float slopeResponse = std::abs(
        actorVelocity.x * terrainNormal.x
        + actorVelocity.y * terrainNormal.y
        + actorVelocity.z * terrainNormal.z) * 2.0f;

    actor.velocityX += slopeResponse * terrainNormal.x;
    actor.velocityY += slopeResponse * terrainNormal.y;
    actor.yawRadians -= OeTurnAwayFromWaterAngleRadians;
}

bool segmentMayTouchFaceBounds(
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    const OutdoorFaceGeometryData &face,
    float padding)
{
    const float segmentMinX = std::min(segmentStart.x, segmentEnd.x) - padding;
    const float segmentMaxX = std::max(segmentStart.x, segmentEnd.x) + padding;
    const float segmentMinY = std::min(segmentStart.y, segmentEnd.y) - padding;
    const float segmentMaxY = std::max(segmentStart.y, segmentEnd.y) + padding;
    const float segmentMinZ = std::min(segmentStart.z, segmentEnd.z) - padding;
    const float segmentMaxZ = std::max(segmentStart.z, segmentEnd.z) + padding;

    if (segmentMaxX < face.minX || segmentMinX > face.maxX)
    {
        return false;
    }

    if (segmentMaxY < face.minY || segmentMinY > face.maxY)
    {
        return false;
    }

    if (segmentMaxZ < face.minZ || segmentMinZ > face.maxZ)
    {
        return false;
    }

    return true;
}

std::vector<int> parseCsvIntegers(const std::optional<std::string> &note)
{
    std::vector<int> values;

    if (!note || note->empty())
    {
        return values;
    }

    std::istringstream stream(*note);
    std::string token;

    while (std::getline(stream, token, ','))
    {
        if (token.empty())
        {
            values.push_back(0);
            continue;
        }

        try
        {
            values.push_back(std::stoi(token));
        }
        catch (...)
        {
            values.push_back(0);
        }
    }

    return values;
}

const MapEncounterInfo *getEncounterInfo(const MapStatsEntry &map, int encounterSlot)
{
    if (encounterSlot == 1)
    {
        return &map.encounter1;
    }

    if (encounterSlot == 2)
    {
        return &map.encounter2;
    }

    if (encounterSlot == 3)
    {
        return &map.encounter3;
    }

    return nullptr;
}

int16_t resolveMapActorMonsterId(const MapDeltaActor &actor)
{
    if (actor.monsterInfoId > 0)
    {
        return actor.monsterInfoId;
    }

    if (actor.monsterId > 0)
    {
        return actor.monsterId;
    }

    return 0;
}

GameplayActorAiType gameplayActorAiTypeFromMonster(MonsterTable::MonsterAiType aiType);
float wanderRadiusForMovementType(MonsterTable::MonsterMovementType movementType);

const MonsterEntry *resolveMonsterEntry(
    const MonsterTable &monsterTable,
    int16_t monsterId,
    const MonsterTable::MonsterStatsEntry *pStats
)
{
    if (pStats != nullptr && !pStats->pictureName.empty())
    {
        if (const MonsterEntry *pEntry = monsterTable.findByInternalName(pStats->pictureName))
        {
            return pEntry;
        }
    }

    return monsterTable.findById(monsterId);
}

void populateOutdoorActorStaticCombatFacts(
    OutdoorWorldRuntime::MapActorState &state,
    const MonsterTable::MonsterStatsEntry *pStats,
    const SpellTable *pSpellTable,
    const MonsterModifierSet *pModifiers)
{
    if (pStats == nullptr)
    {
        return;
    }

    state.aiType = gameplayActorAiTypeFromMonster(pStats->aiType);
    state.anchored = pModifiers != nullptr && pModifiers->anchored;
    if (state.anchored)
    {
        state.velocityX = state.velocityY = state.velocityZ = state.intendedSpeed = 0.0f;
        state.movementState.verticalVelocity = 0.0f;
    }
    state.canFly = pStats->canFly;
    state.attack1DamageType = GameMechanics::parseCombatDamageType(pStats->attack1Type);
    state.attack2DamageType = GameMechanics::parseCombatDamageType(pStats->attack2Type);
    state.spell1CastSupported = outdoorMonsterSpellCastSupported(pStats->spell1Name)
        || monsterConditionSpellCastSupported(pStats->spell1Name, pModifiers, 1);
    state.spell2CastSupported = outdoorMonsterSpellCastSupported(pStats->spell2Name)
        || monsterConditionSpellCastSupported(pStats->spell2Name, pModifiers, 2);
    state.wanderRadius = pModifiers != nullptr && pModifiers->wanderRadius
        ? *pModifiers->wanderRadius
        : wanderRadiusForMovementType(pStats->movementType);

    if (pSpellTable != nullptr)
    {
        if (const SpellEntry *pSpellEntry = pSpellTable->findByName(pStats->spell1Name))
        {
            state.spell1Id = static_cast<uint32_t>(std::max(pSpellEntry->id, 0));
            state.spell1DamageType = GameMechanics::spellCombatDamageType(state.spell1Id, pSpellTable);
        }

        if (const SpellEntry *pSpellEntry = pSpellTable->findByName(pStats->spell2Name))
        {
            state.spell2Id = static_cast<uint32_t>(std::max(pSpellEntry->id, 0));
            state.spell2DamageType = GameMechanics::spellCombatDamageType(state.spell2Id, pSpellTable);
        }
    }
}

void refreshOutdoorMapActorAiStaticFields(
    OutdoorWorldRuntime::MapActorState &state,
    size_t actorIndex,
    const MapDeltaData *pMapDeltaData,
    const MonsterTable *pMonsterTable,
    const SpellTable *pSpellTable)
{
    if (!state.spawnedAtRuntime
        && pMapDeltaData != nullptr
        && actorIndex < pMapDeltaData->actors.size())
    {
        const MapDeltaActor &actor = pMapDeltaData->actors[actorIndex];
        state.npcId = actor.npcId;
        state.mm9RudeId = actor.mm9RudeId;
        state.usesMm9ActorRules = actor.mm9SourceObjectIndex != 0
            || actor.mm9RudeId > 0
            || !actor.mm9CanReceiveDamage
            || actor.mm9Civilian
            || actor.mm9Guard;
        state.canReceiveDamage = actor.mm9CanReceiveDamage;
        state.mm9Civilian = actor.mm9Civilian;
        state.mm9Guard = actor.mm9Guard;
        state.drawScale = actor.drawScale;
        state.heldItems = actor.heldItems;
        state.proceduralDeathLoot = actor.proceduralDeathLoot;
        state.immobile = state.immobile || actor.immobile;
        state.alertStatusBit = (actor.attributes & ActorAlertStatusBit) != 0;
    }

    if (pMonsterTable == nullptr)
    {
        return;
    }

    const MonsterTable::MonsterStatsEntry *pStats = pMonsterTable->findStatsById(state.monsterId);

    if (pStats == nullptr)
    {
        return;
    }

    populateOutdoorActorStaticCombatFacts(
        state, pStats, pSpellTable, pMonsterTable->findModifiers(state.monsterId));
}

void applyOutdoorBolsterAbilityOverrides(
    OutdoorWorldRuntime::MapActorState &state,
    const GameplayMonsterBolsterResult &bolster,
    const SpellTable *pSpellTable)
{
    state.generatedAttack2 = bolster.generatedAttack2;
    state.generatedAttack2IsRanged = bolster.generatedAttack2IsRanged;
    state.copyAttack1DamageToAttack2 = bolster.copyAttack1DamageToAttack2;
    state.generatedAttack2MissileType = bolster.generatedAttack2MissileType;
    state.generatedAttack2Chance = bolster.generatedAttack2Chance;
    state.generatedSpell1UseChance = bolster.generatedSpell1UseChance;
    state.generatedSpell2UseChance = bolster.generatedSpell2UseChance;

    if (pSpellTable != nullptr && bolster.generatedSpell1Id != 0)
    {
        if (const SpellEntry *pSpellEntry = pSpellTable->findById(static_cast<int>(bolster.generatedSpell1Id)))
        {
            state.spell1Id = static_cast<uint32_t>(std::max(pSpellEntry->id, 0));
            state.spell1DamageType = GameMechanics::spellCombatDamageType(state.spell1Id, pSpellTable);
            state.spell1CastSupported = outdoorMonsterSpellCastSupported(pSpellEntry->name);
        }
    }

    if (pSpellTable != nullptr && bolster.generatedSpell2Id != 0)
    {
        if (const SpellEntry *pSpellEntry = pSpellTable->findById(static_cast<int>(bolster.generatedSpell2Id)))
        {
            state.spell2Id = static_cast<uint32_t>(std::max(pSpellEntry->id, 0));
            state.spell2DamageType = GameMechanics::spellCombatDamageType(state.spell2Id, pSpellTable);
            state.spell2CastSupported = outdoorMonsterSpellCastSupported(pSpellEntry->name);
        }
    }
}

OutdoorWorldRuntime::MapActorState buildMapActorState(
    const MonsterTable &monsterTable,
    const SpellTable *pSpellTable,
    const MapDeltaActor &actor,
    uint32_t actorId,
    const OutdoorMapData * /*pOutdoorMapData*/,
    float attackAnimationSeconds,
    const GameplayBolsterRuntimeContext &bolsterContext,
    const ActorNpcNameTables &npcNames
)
{
    OutdoorWorldRuntime::MapActorState state = {};
    state.actorId = actor.diagnosticSourceActorIndex != static_cast<size_t>(-1)
        ? static_cast<uint32_t>(actor.diagnosticSourceActorIndex)
        : actorId;
    state.monsterId = resolveMapActorMonsterId(actor);
    state.npcId = actor.npcId;
    state.mm9RudeId = actor.mm9RudeId;
    state.usesMm9ActorRules = actor.mm9SourceObjectIndex != 0
        || actor.mm9RudeId > 0
        || !actor.mm9CanReceiveDamage
        || actor.mm9Civilian
        || actor.mm9Guard;
    state.canReceiveDamage = actor.mm9CanReceiveDamage;
    state.mm9Civilian = actor.mm9Civilian;
    state.mm9Guard = actor.mm9Guard;
    state.drawScale = actor.drawScale;
    state.heldItems = actor.heldItems;
    state.uniqueNameId = static_cast<uint32_t>(std::max(0, actor.uniqueNameIndex));
    state.group = actor.group;
    state.ally = actor.ally;
    state.specialItemId = actor.carriedItemId;
    state.proceduralDeathLoot = actor.proceduralDeathLoot;

    const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(state.monsterId);
    const MonsterEntry *pMonsterEntry = resolveMonsterEntry(monsterTable, state.monsterId, pStats);
    const GameplayMonsterBolsterResult bolster =
        pStats != nullptr
            ? gameRulesFor(bolsterContext.pParty).monsters.resolveMonster(bolsterContext, *pStats, pMonsterEntry)
            : GameplayMonsterBolsterResult {};
    const int baseMaxHp = pStats != nullptr ? pStats->hitPoints : std::max(0, static_cast<int>(actor.hp));
    state.displayName = resolveMapDeltaActorName(monsterTable, actor, npcNames);
    state.maxHp = pStats != nullptr ? bolster.maxHp : std::max(0, static_cast<int>(actor.hp));
    state.currentHp = actor.hp > 0 && actor.hp > baseMaxHp ? actor.hp : state.maxHp;
    state.bolsterRewardMultiplier =
        pStats != nullptr ? std::max(actor.bolsterRewardMultiplier, bolster.rewardMultiplier) : 1.0f;
    state.rulesetFacts = bolster.rulesetFacts;
    state.x = actor.x;
    state.y = actor.y;
    state.z = actor.z;
    state.preciseX = static_cast<float>(actor.x);
    state.preciseY = static_cast<float>(actor.y);
    state.preciseZ = static_cast<float>(actor.z);
    state.homeX = actor.x;
    state.homeY = actor.y;
    state.homeZ = actor.z;
    state.homePreciseX = static_cast<float>(actor.x);
    state.homePreciseY = static_cast<float>(actor.y);
    state.homePreciseZ = static_cast<float>(actor.z);
    state.radius = actor.radius;
    state.height = actor.height;
    state.moveSpeed = static_cast<uint16_t>(pStats != nullptr ? bolster.moveSpeed : 0);
    state.calmMoveSpeed = pStats != nullptr ? bolster.calmMoveSpeed : 0;
    state.armorClass = pStats != nullptr ? bolster.armorClass : 0;
    state.immobile = actor.immobile || (pStats != nullptr && bolster.immobile);
    state.dormant = actor.dormant;
    state.attack1DamageDiceRolls = pStats != nullptr ? bolster.attack1DamageDiceRolls : 0;
    state.attack1DamageDiceSides = pStats != nullptr ? bolster.attack1DamageDiceSides : 0;
    state.attack1DamageBonus = pStats != nullptr ? bolster.attack1DamageBonus : 0;
    state.attack2DamageDiceRolls = pStats != nullptr ? bolster.attack2DamageDiceRolls : 0;
    state.attack2DamageDiceSides = pStats != nullptr ? bolster.attack2DamageDiceSides : 0;
    state.attack2DamageBonus = pStats != nullptr ? bolster.attack2DamageBonus : 0;
    state.spell1SkillLevel = pStats != nullptr ? bolster.spell1SkillLevel : 0;
    state.spell1SkillMastery = pStats != nullptr ? bolster.spell1SkillMastery : SkillMastery::None;
    state.spell2SkillLevel = pStats != nullptr ? bolster.spell2SkillLevel : 0;
    state.spell2SkillMastery = pStats != nullptr ? bolster.spell2SkillMastery : SkillMastery::None;
    populateOutdoorActorStaticCombatFacts(
        state, pStats, pSpellTable, monsterTable.findModifiers(state.monsterId));
    applyOutdoorBolsterAbilityOverrides(state, bolster, pSpellTable);
    GameplayActorService actorService = {};
    const int16_t relationMonsterId = actorService.relationMonsterId(state.monsterId, state.ally);
    const bool authoredAggressor = (actor.attributes & ActorAggressorBit) != 0;
    const bool authoredMm9CivilianHostility = state.mm9Civilian && actor.hostilityType != 0;
    const bool templateHostility = !state.mm9Civilian && monsterTable.isHostileToParty(relationMonsterId);
    state.hostileToParty = authoredAggressor || authoredMm9CivilianHostility || templateHostility;
    state.aggressor = authoredAggressor;
    state.hostilityType = actor.hostilityType;

    if (state.hostilityType == 0 && state.hostileToParty && pStats != nullptr)
    {
        state.hostilityType = static_cast<uint8_t>(pStats->hostility);
    }

    state.isInvisible = (actor.attributes & ActorInvisibleBit) != 0;
    state.questTarget = (actor.attributes & static_cast<uint32_t>(EvtActorAttribute::QuestTarget)) != 0;
    state.alertStatusBit = (actor.attributes & ActorAlertStatusBit) != 0;
    state.animation = actor.hp <= 0 ? OutdoorWorldRuntime::ActorAnimation::Dead
        : static_cast<OutdoorWorldRuntime::ActorAnimation>(std::clamp<int>(actor.currentActionAnimation, 0, 7));
    state.aiState = actor.hp <= 0 ? OutdoorWorldRuntime::ActorAiState::Dead : OutdoorWorldRuntime::ActorAiState::Standing;
    state.recoverySeconds = monsterRecoverySeconds(pStats != nullptr ? pStats->recovery : 100);
    state.attackAnimationSeconds = std::max(0.1f, attackAnimationSeconds);
    state.attackCooldownSeconds = actorService.initialAttackCooldownSeconds(actorId, state.recoverySeconds);
    state.idleDecisionSeconds = actorService.initialIdleDecisionSeconds(actorId);
    state.yawRadians = static_cast<float>(actor.initialYawUnits % 2048u) * (Pi * 2.0f / 2048.0f);

    return state;
}

float attackAnimationSecondsForBillboard(
    const ActorPreviewBillboardSet &billboardSet,
    const ActorPreviewBillboard &billboard)
{
    uint16_t attackFrameIndex =
        billboard.actionSpriteFrameIndices[static_cast<size_t>(OutdoorWorldRuntime::ActorAnimation::AttackMelee)];

    if (attackFrameIndex == 0)
    {
        attackFrameIndex =
            billboard.actionSpriteFrameIndices[static_cast<size_t>(OutdoorWorldRuntime::ActorAnimation::AttackRanged)];
    }

    if (attackFrameIndex == 0)
    {
        return 0.3f;
    }

    const SpriteFrameEntry *pAttackFrame = billboardSet.spriteFrameTable.getFrame(attackFrameIndex, 0);

    if (pAttackFrame == nullptr || pAttackFrame->animationLengthTicks <= 0)
    {
        return 0.3f;
    }

    return static_cast<float>(pAttackFrame->animationLengthTicks) / TicksPerSecond;
}

float animationSecondsForSpriteFrame(
    const SpriteFrameTable *pSpriteFrameTable,
    uint16_t spriteFrameIndex,
    float fallbackSeconds)
{
    if (pSpriteFrameTable == nullptr || spriteFrameIndex == 0)
    {
        return fallbackSeconds;
    }

    const SpriteFrameEntry *pFrame = pSpriteFrameTable->getFrame(spriteFrameIndex, 0);

    if (pFrame == nullptr || pFrame->animationLengthTicks <= 0)
    {
        return fallbackSeconds;
    }

    return std::max(0.05f, static_cast<float>(pFrame->animationLengthTicks) / TicksPerSecond);
}

float actorAnimationSeconds(
    const SpriteFrameTable *pSpriteFrameTable,
    const OutdoorWorldRuntime::MapActorState &actor,
    OutdoorWorldRuntime::ActorAnimation animation,
    float fallbackSeconds)
{
    const size_t animationIndex = static_cast<size_t>(animation);

    if (animationIndex >= actor.actionSpriteFrameIndices.size())
    {
        return fallbackSeconds;
    }

    return animationSecondsForSpriteFrame(
        pSpriteFrameTable,
        actor.actionSpriteFrameIndices[animationIndex],
        fallbackSeconds);
}

// Seconds from the start of an attack animation to its sprite's contact frame; 0 when none is authored.
float actorAttackImpactSeconds(
    const SpriteFrameTable *pSpriteFrameTable,
    const OutdoorWorldRuntime::MapActorState &actor,
    OutdoorWorldRuntime::ActorAnimation animation)
{
    const size_t animationIndex = static_cast<size_t>(animation);

    if (pSpriteFrameTable == nullptr || animationIndex >= actor.actionSpriteFrameIndices.size())
    {
        return 0.0f;
    }

    const std::optional<int32_t> impactTicks =
        pSpriteFrameTable->attackImpactTicks(actor.actionSpriteFrameIndices[animationIndex]);
    return impactTicks ? static_cast<float>(*impactTicks) / TicksPerSecond : 0.0f;
}

// Authored delay of an attack animation's sound after the attack starts; 0 when none.
float actorAttackSoundDelaySeconds(
    const SpriteFrameTable *pSpriteFrameTable,
    const OutdoorWorldRuntime::MapActorState &actor,
    OutdoorWorldRuntime::ActorAnimation animation)
{
    const size_t animationIndex = static_cast<size_t>(animation);

    if (pSpriteFrameTable == nullptr || animationIndex >= actor.actionSpriteFrameIndices.size())
    {
        return 0.0f;
    }

    return pSpriteFrameTable->attackSoundDelaySeconds(actor.actionSpriteFrameIndices[animationIndex]);
}

bool isActorUnavailableForCombat(const OutdoorWorldRuntime::MapActorState &actor)
{
    GameplayActorService actorService = {};
    return actorService.isActorUnavailableForCombat(
        actor.isInvisible,
        actor.isDead,
        actor.currentHp <= 0,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Dying,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Dead);
}

std::vector<bool> selectOutdoorActiveActorMask(
    const std::vector<OutdoorActiveActorCandidate> &candidates,
    size_t actorCount,
    size_t maxActiveActors,
    float activeRange)
{
    std::vector<bool> activeActorMask(actorCount, false);

    if (actorCount == 0 || maxActiveActors == 0)
    {
        return activeActorMask;
    }

    std::vector<const OutdoorActiveActorCandidate *> activeCandidates;
    activeCandidates.reserve(candidates.size());

    for (const OutdoorActiveActorCandidate &candidate : candidates)
    {
        if (!candidate.eligible || candidate.actorIndex >= actorCount)
        {
            continue;
        }

        if (candidate.distanceToParty <= std::max(activeRange, candidate.activeRange) || candidate.provoked)
        {
            activeCandidates.push_back(&candidate);
        }
    }

    // Provoked monsters first, so a crowd near the party does not take the slot of the one it just hit.
    std::stable_sort(
        activeCandidates.begin(),
        activeCandidates.end(),
        [](const OutdoorActiveActorCandidate *pLeft, const OutdoorActiveActorCandidate *pRight)
        {
            if (pLeft->provoked != pRight->provoked)
            {
                return pLeft->provoked;
            }

            return pLeft->distanceToParty < pRight->distanceToParty;
        });

    // The nearest `maxActiveActors` of each player's party (as indoors, where each party has its own): players far
    // apart each meet monsters that act, and players together share the same nearest ones.
    std::vector<std::pair<PlayerId, size_t>> activePerParty;

    for (const OutdoorActiveActorCandidate *pCandidate : activeCandidates)
    {
        auto count = std::find_if(activePerParty.begin(), activePerParty.end(),
            [pCandidate](const std::pair<PlayerId, size_t> &known) { return known.first == pCandidate->partyPlayer; });

        if (count == activePerParty.end())
        {
            activePerParty.emplace_back(pCandidate->partyPlayer, 0);
            count = std::prev(activePerParty.end());
        }

        if (count->second < maxActiveActors)
        {
            ++count->second;
            activeActorMask[pCandidate->actorIndex] = true;
        }
    }

    return activeActorMask;
}

bool canEnterHitReaction(const OutdoorWorldRuntime::MapActorState &actor, bool force)
{
    GameplayActorService actorService = {};
    return actorService.canActorEnterHitReaction(
        actor.isInvisible,
        actor.isDead,
        actor.currentHp <= 0,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Dying,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Dead,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Stunned,
        actor.aiState == OutdoorWorldRuntime::ActorAiState::Attacking,
        force);
}

void beginHitReaction(
    OutdoorWorldRuntime::MapActorState &actor,
    const SpriteFrameTable *pSpriteFrameTable)
{
    actor.aiState = OutdoorWorldRuntime::ActorAiState::Stunned;
    actor.animation = OutdoorWorldRuntime::ActorAnimation::GotHit;
    actor.animationTimeTicks = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    if (!actor.movementStateInitialized || !actor.movementState.airborne)
    {
        actor.velocityZ = 0.0f;
    }
    actor.actionSeconds = actorAnimationSeconds(
        pSpriteFrameTable,
        actor,
        OutdoorWorldRuntime::ActorAnimation::GotHit,
        0.25f);
    actor.idleDecisionSeconds = std::max(actor.idleDecisionSeconds, actor.actionSeconds);
    actor.attackImpactTriggered = false;
}

void beginDyingState(
    OutdoorWorldRuntime::MapActorState &actor,
    const SpriteFrameTable *pSpriteFrameTable)
{
    actor.currentHp = 0;
    actor.aiState = OutdoorWorldRuntime::ActorAiState::Dying;
    actor.animation = OutdoorWorldRuntime::ActorAnimation::Dying;
    actor.animationTimeTicks = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.stunRemainingSeconds = 0.0f;
    actor.paralyzeRemainingSeconds = 0.0f;
    actor.actionSeconds = actorAnimationSeconds(
        pSpriteFrameTable,
        actor,
        OutdoorWorldRuntime::ActorAnimation::Dying,
        0.35f);
    actor.idleDecisionSeconds = 0.0f;
    actor.attackImpactTriggered = false;
}

std::array<uint16_t, 8> buildMonsterActionSpriteFrameIndices(
    const SpriteFrameTable &spriteFrameTable,
    const MonsterEntry *pMonsterEntry)
{
    std::array<uint16_t, 8> spriteFrameIndices = {};

    if (pMonsterEntry == nullptr)
    {
        return spriteFrameIndices;
    }

    for (size_t actionIndex = 0; actionIndex < spriteFrameIndices.size(); ++actionIndex)
    {
        const std::string &spriteName = pMonsterEntry->spriteNames[actionIndex];

        if (spriteName.empty())
        {
            continue;
        }

        const std::optional<uint16_t> frameIndex = spriteFrameTable.findFrameIndexBySpriteName(spriteName);

        if (frameIndex)
        {
            spriteFrameIndices[actionIndex] = *frameIndex;
        }
    }

    return spriteFrameIndices;
}

OutdoorWorldRuntime::MonsterVisualState buildMonsterVisualState(
    const SpriteFrameTable &spriteFrameTable,
    const MonsterEntry *pMonsterEntry)
{
    OutdoorWorldRuntime::MonsterVisualState state = {};

    if (pMonsterEntry == nullptr)
    {
        return state;
    }

    for (const std::string &spriteName : pMonsterEntry->spriteNames)
    {
        if (spriteName.empty())
        {
            continue;
        }

        const std::optional<uint16_t> frameIndex = spriteFrameTable.findFrameIndexBySpriteName(spriteName);

        if (frameIndex)
        {
            state.spriteFrameIndex = *frameIndex;
            break;
        }
    }

    state.actionSpriteFrameIndices = buildMonsterActionSpriteFrameIndices(spriteFrameTable, pMonsterEntry);
    return state;
}

void applyMonsterVisualState(
    OutdoorWorldRuntime::MapActorState &actor,
    const OutdoorWorldRuntime::MonsterVisualState &visualState)
{
    actor.spriteFrameIndex = visualState.spriteFrameIndex;
    actor.actionSpriteFrameIndices = visualState.actionSpriteFrameIndices;
    actor.useStaticSpriteFrame = visualState.useStaticFrame;
}

bool monsterEntryHasCorpseSprite(const MonsterEntry *pMonsterEntry)
{
    const size_t actionIndex = static_cast<size_t>(OutdoorWorldRuntime::ActorAnimation::Dead);

    if (pMonsterEntry == nullptr || actionIndex >= pMonsterEntry->spriteNames.size())
    {
        return false;
    }

    const std::string spriteName = toLowerCopy(pMonsterEntry->spriteNames[actionIndex]);
    return !spriteName.empty() && spriteName != "null";
}

bool monsterStatsLeavesNoCorpse(const MonsterTable::MonsterStatsEntry *pStats)
{
    if (pStats == nullptr)
    {
        return false;
    }

    return pStats->hasKind(MonsterKind::NoCorpse);
}

bool actorShouldLeaveCorpse(const MonsterTable *pMonsterTable, const OutdoorWorldRuntime::MapActorState &actor)
{
    if (pMonsterTable == nullptr)
    {
        return true;
    }

    const MonsterTable::MonsterStatsEntry *pStats = pMonsterTable->findStatsById(actor.monsterId);

    if (monsterStatsLeavesNoCorpse(pStats))
    {
        return false;
    }

    return monsterEntryHasCorpseSprite(resolveMonsterEntry(*pMonsterTable, actor.monsterId, pStats));
}

uint16_t resolveRuntimeSpriteFrameIndex(
    const SpriteFrameTable *pSpriteFrameTable,
    uint16_t spriteId,
    const std::string &spriteName)
{
    if (pSpriteFrameTable != nullptr && !spriteName.empty())
    {
        const std::optional<uint16_t> frameIndex = pSpriteFrameTable->findFrameIndexBySpriteName(spriteName);

        if (frameIndex)
        {
            return *frameIndex;
        }
    }

    return spriteId;
}

void applyImmediateSpellVisualFallback(
    SpellId spellId,
    uint16_t &spriteId,
    std::string &spriteName)
{
    switch (spellId)
    {
        case SpellId::Slow:
            spriteId = 714;
            spriteName = "spell41";
            break;

        case SpellId::Paralyze:
            spriteId = 786;
            spriteName = "spell84";
            break;

        case SpellId::MassFear:
        case SpellId::Fear:
            spriteId = 722;
            spriteName = "spell57";
            break;

        default:
            break;
    }
}

GameplayActorControlMode gameplayActorControlModeFromOutdoor(OutdoorWorldRuntime::ActorControlMode mode)
{
    switch (mode)
    {
        case OutdoorWorldRuntime::ActorControlMode::Charm:
            return GameplayActorControlMode::Charm;

        case OutdoorWorldRuntime::ActorControlMode::Berserk:
            return GameplayActorControlMode::Berserk;

        case OutdoorWorldRuntime::ActorControlMode::Enslaved:
            return GameplayActorControlMode::Enslaved;

        case OutdoorWorldRuntime::ActorControlMode::ControlUndead:
            return GameplayActorControlMode::ControlUndead;

        case OutdoorWorldRuntime::ActorControlMode::Reanimated:
            return GameplayActorControlMode::Reanimated;

        case OutdoorWorldRuntime::ActorControlMode::None:
        default:
            return GameplayActorControlMode::None;
    }
}

GameplayActorAiType gameplayActorAiTypeFromMonster(MonsterTable::MonsterAiType aiType)
{
    switch (aiType)
    {
        case MonsterTable::MonsterAiType::Wimp:
            return GameplayActorAiType::Wimp;

        case MonsterTable::MonsterAiType::Normal:
            return GameplayActorAiType::Normal;

        case MonsterTable::MonsterAiType::Aggressive:
            return GameplayActorAiType::Aggressive;

        case MonsterTable::MonsterAiType::Suicide:
        default:
            return GameplayActorAiType::Suicide;
    }
}

enum class OutdoorTargetKind : uint8_t
{
    None = 0,
    Party = 1,
    Actor = 2,
};

ActorAiTargetKind actorAiTargetKindFromOutdoorTarget(OutdoorTargetKind kind)
{
    switch (kind)
    {
        case OutdoorTargetKind::Party:
            return ActorAiTargetKind::Party;

        case OutdoorTargetKind::Actor:
            return ActorAiTargetKind::Actor;

        case OutdoorTargetKind::None:
        default:
            return ActorAiTargetKind::None;
    }
}

ActorAiMotionState actorAiMotionStateFromOutdoor(OutdoorWorldRuntime::ActorAiState state)
{
    switch (state)
    {
        case OutdoorWorldRuntime::ActorAiState::Wandering:
            return ActorAiMotionState::Wandering;

        case OutdoorWorldRuntime::ActorAiState::Pursuing:
            return ActorAiMotionState::Pursuing;

        case OutdoorWorldRuntime::ActorAiState::Fleeing:
            return ActorAiMotionState::Fleeing;

        case OutdoorWorldRuntime::ActorAiState::Stunned:
            return ActorAiMotionState::Stunned;

        case OutdoorWorldRuntime::ActorAiState::Attacking:
            return ActorAiMotionState::Attacking;

        case OutdoorWorldRuntime::ActorAiState::Dying:
            return ActorAiMotionState::Dying;

        case OutdoorWorldRuntime::ActorAiState::Dead:
            return ActorAiMotionState::Dead;

        case OutdoorWorldRuntime::ActorAiState::Standing:
        default:
            return ActorAiMotionState::Standing;
    }
}

ActorAiAnimationState actorAiAnimationStateFromOutdoor(OutdoorWorldRuntime::ActorAnimation animation)
{
    switch (animation)
    {
        case OutdoorWorldRuntime::ActorAnimation::Walking:
            return ActorAiAnimationState::Walking;

        case OutdoorWorldRuntime::ActorAnimation::AttackMelee:
            return ActorAiAnimationState::AttackMelee;

        case OutdoorWorldRuntime::ActorAnimation::AttackRanged:
            return ActorAiAnimationState::AttackRanged;

        case OutdoorWorldRuntime::ActorAnimation::GotHit:
            return ActorAiAnimationState::GotHit;

        case OutdoorWorldRuntime::ActorAnimation::Dying:
            return ActorAiAnimationState::Dying;

        case OutdoorWorldRuntime::ActorAnimation::Dead:
            return ActorAiAnimationState::Dead;

        case OutdoorWorldRuntime::ActorAnimation::Bored:
            return ActorAiAnimationState::Bored;

        case OutdoorWorldRuntime::ActorAnimation::Standing:
        default:
            return ActorAiAnimationState::Standing;
    }
}

OutdoorWorldRuntime::ActorAiState outdoorActorAiStateFromGameplay(ActorAiMotionState state)
{
    switch (state)
    {
        case ActorAiMotionState::Wandering:
            return OutdoorWorldRuntime::ActorAiState::Wandering;

        case ActorAiMotionState::Pursuing:
            return OutdoorWorldRuntime::ActorAiState::Pursuing;

        case ActorAiMotionState::Fleeing:
            return OutdoorWorldRuntime::ActorAiState::Fleeing;

        case ActorAiMotionState::Stunned:
            return OutdoorWorldRuntime::ActorAiState::Stunned;

        case ActorAiMotionState::Attacking:
            return OutdoorWorldRuntime::ActorAiState::Attacking;

        case ActorAiMotionState::Dying:
            return OutdoorWorldRuntime::ActorAiState::Dying;

        case ActorAiMotionState::Dead:
            return OutdoorWorldRuntime::ActorAiState::Dead;

        case ActorAiMotionState::Standing:
        default:
            return OutdoorWorldRuntime::ActorAiState::Standing;
    }
}

OutdoorWorldRuntime::ActorAnimation outdoorActorAnimationFromGameplay(ActorAiAnimationState animation)
{
    switch (animation)
    {
        case ActorAiAnimationState::Walking:
            return OutdoorWorldRuntime::ActorAnimation::Walking;

        case ActorAiAnimationState::AttackMelee:
            return OutdoorWorldRuntime::ActorAnimation::AttackMelee;

        case ActorAiAnimationState::AttackRanged:
            return OutdoorWorldRuntime::ActorAnimation::AttackRanged;

        case ActorAiAnimationState::GotHit:
            return OutdoorWorldRuntime::ActorAnimation::GotHit;

        case ActorAiAnimationState::Dying:
            return OutdoorWorldRuntime::ActorAnimation::Dying;

        case ActorAiAnimationState::Dead:
            return OutdoorWorldRuntime::ActorAnimation::Dead;

        case ActorAiAnimationState::Bored:
            return OutdoorWorldRuntime::ActorAnimation::Bored;

        case ActorAiAnimationState::Standing:
        default:
            return OutdoorWorldRuntime::ActorAnimation::Standing;
    }
}

// A summon, controlled undead or a reanimated monster (MAW's Ally 9999); outdoor summons are Enslaved.
bool outdoorActorFightsForParty(const OutdoorWorldRuntime::MapActorState &actor)
{
    return actor.ally == 999u || gameplayActorFightsForParty(gameplayActorControlModeFromOutdoor(actor.controlMode));
}

bool outdoorActorIsPartyControlled(OutdoorWorldRuntime::ActorControlMode mode)
{
    switch (mode)
    {
        case OutdoorWorldRuntime::ActorControlMode::Charm:
        case OutdoorWorldRuntime::ActorControlMode::Enslaved:
        case OutdoorWorldRuntime::ActorControlMode::ControlUndead:
        case OutdoorWorldRuntime::ActorControlMode::Reanimated:
            return true;

        default:
            return false;
    }
}

GameplayActorTargetPolicyState buildGameplayActorTargetPolicyState(const OutdoorWorldRuntime::MapActorState &actor)
{
    GameplayActorTargetPolicyState state = {};
    state.monsterId = actor.monsterId;
    GameplayActorService actorService = {};
    state.relationMonsterId = actorService.relationMonsterId(actor.monsterId, actor.ally);
    state.group = actor.group;
    state.preciseZ = actor.preciseZ;
    state.height = actor.height;
    state.controlMode = gameplayActorControlModeFromOutdoor(actor.controlMode);
    state.hostileToParty = actor.hostileToParty && !outdoorActorIsPartyControlled(actor.controlMode);
    state.actorId = actor.actorId;
    state.lastActorAttackerId = actor.lastActorAttackerId;
    state.petKind = actor.petKind;
    state.engagedWithParty =
        state.hostileToParty && (actor.hasDetectedParty || actor.angeredByParty || actor.provokedByParty);
    state.petTauntReach = actor.petKind != SummonedPetKind::None ? actor.petOrders.tauntReach : 0.0f;
    state.tauntedByActorId = actor.arcane.tauntRemainingSeconds > 0.0f ? actor.arcane.tauntActorId : 0;
    return state;
}

OutdoorWorldRuntime::MonsterAttackAbility outdoorAttackAbilityFromGameplay(GameplayActorAttackAbility ability)
{
    switch (ability)
    {
        case GameplayActorAttackAbility::Attack2:
            return OutdoorWorldRuntime::MonsterAttackAbility::Attack2;

        case GameplayActorAttackAbility::Spell1:
            return OutdoorWorldRuntime::MonsterAttackAbility::Spell1;

        case GameplayActorAttackAbility::Spell2:
            return OutdoorWorldRuntime::MonsterAttackAbility::Spell2;

        case GameplayActorAttackAbility::Attack1:
        default:
            return OutdoorWorldRuntime::MonsterAttackAbility::Attack1;
    }
}

GameplayActorAttackAbility gameplayAttackAbilityFromOutdoor(OutdoorWorldRuntime::MonsterAttackAbility ability)
{
    switch (ability)
    {
        case OutdoorWorldRuntime::MonsterAttackAbility::Attack2:
            return GameplayActorAttackAbility::Attack2;

        case OutdoorWorldRuntime::MonsterAttackAbility::Spell1:
            return GameplayActorAttackAbility::Spell1;

        case OutdoorWorldRuntime::MonsterAttackAbility::Spell2:
            return GameplayActorAttackAbility::Spell2;

        case OutdoorWorldRuntime::MonsterAttackAbility::Attack1:
        default:
            return GameplayActorAttackAbility::Attack1;
    }
}

OutdoorWorldRuntime::ActorControlMode outdoorActorControlModeFromGameplay(GameplayActorControlMode mode)
{
    switch (mode)
    {
        case GameplayActorControlMode::Charm:
            return OutdoorWorldRuntime::ActorControlMode::Charm;

        case GameplayActorControlMode::Berserk:
            return OutdoorWorldRuntime::ActorControlMode::Berserk;

        case GameplayActorControlMode::Enslaved:
            return OutdoorWorldRuntime::ActorControlMode::Enslaved;

        case GameplayActorControlMode::ControlUndead:
            return OutdoorWorldRuntime::ActorControlMode::ControlUndead;

        case GameplayActorControlMode::Reanimated:
            return OutdoorWorldRuntime::ActorControlMode::Reanimated;

        case GameplayActorControlMode::None:
        default:
            return OutdoorWorldRuntime::ActorControlMode::None;
    }
}

GameplayActorSpellEffectState buildGameplayActorSpellEffectState(const OutdoorWorldRuntime::MapActorState &actor)
{
    GameplayActorSpellEffectState state = {};
    state.slowRemainingSeconds = actor.slowRemainingSeconds;
    state.slowMoveMultiplier = actor.slowMoveMultiplier;
    state.slowRecoveryMultiplier = actor.slowRecoveryMultiplier;
    state.stunRemainingSeconds = actor.stunRemainingSeconds;
    state.paralyzeRemainingSeconds = actor.paralyzeRemainingSeconds;
    state.fearRemainingSeconds = actor.fearRemainingSeconds;
    state.blindRemainingSeconds = actor.blindRemainingSeconds;
    state.controlRemainingSeconds = actor.controlRemainingSeconds;
    state.controlMode = gameplayActorControlModeFromOutdoor(actor.controlMode);
    state.shrinkRemainingSeconds = actor.shrinkRemainingSeconds;
    state.shrinkDamageMultiplier = actor.shrinkDamageMultiplier;
    state.shrinkArmorClassMultiplier = actor.shrinkArmorClassMultiplier;
    state.armorClassHalvedRemainingSeconds = actor.armorClassHalvedRemainingSeconds;
    state.darkGraspRemainingSeconds = actor.darkGraspRemainingSeconds;
    state.silenceRemainingSeconds = actor.silenceRemainingSeconds;
    state.moveSlowRemainingSeconds = actor.moveSlowRemainingSeconds;
    state.moveSlowMultiplier = actor.moveSlowMultiplier;
    state.demoralizeRemainingSeconds = actor.demoralizeRemainingSeconds;
    state.dayOfProtectionRemainingSeconds = actor.dayOfProtectionRemainingSeconds;
    state.dayOfProtectionPower = actor.dayOfProtectionPower;
    state.hourOfPowerRemainingSeconds = actor.hourOfPowerRemainingSeconds;
    state.hourOfPowerPower = actor.hourOfPowerPower;
    state.painReflectionRemainingSeconds = actor.painReflectionRemainingSeconds;
    state.hammerhandsRemainingSeconds = actor.hammerhandsRemainingSeconds;
    state.hammerhandsPower = actor.hammerhandsPower;
    state.hasteRemainingSeconds = actor.hasteRemainingSeconds;
    state.shieldRemainingSeconds = actor.shieldRemainingSeconds;
    state.stoneskinRemainingSeconds = actor.stoneskinRemainingSeconds;
    state.stoneskinPower = actor.stoneskinPower;
    state.blessRemainingSeconds = actor.blessRemainingSeconds;
    state.blessPower = actor.blessPower;
    state.fateRemainingSeconds = actor.fateRemainingSeconds;
    state.fatePower = actor.fatePower;
    state.heroismRemainingSeconds = actor.heroismRemainingSeconds;
    state.heroismPower = actor.heroismPower;
    state.arcane = actor.arcane;
    state.hostileToParty = actor.hostileToParty && !outdoorActorIsPartyControlled(actor.controlMode);
    state.hasDetectedParty = actor.hasDetectedParty;
    return state;
}

bool partyHasDispellableBuffs(const Party *pParty)
{
    return pParty != nullptr && pParty->hasDispellableBuffs();
}

void queuePartySpellFx(EventRuntimeState *pEventRuntimeState, uint32_t spellId, const Party *pParty)
{
    if (pEventRuntimeState == nullptr || pParty == nullptr)
    {
        return;
    }

    EventRuntimeState::SpellFxRequest request = {};
    request.spellId = spellId;

    for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
    {
        request.memberIndices.push_back(memberIndex);
    }

    pEventRuntimeState->spellFxRequests.push_back(std::move(request));
}

void applyGameplayActorSpellEffectState(
    const GameplayActorSpellEffectState &state,
    OutdoorWorldRuntime::MapActorState &actor)
{
    actor.slowRemainingSeconds = state.slowRemainingSeconds;
    actor.slowMoveMultiplier = state.slowMoveMultiplier;
    actor.slowRecoveryMultiplier = state.slowRecoveryMultiplier;
    actor.stunRemainingSeconds = state.stunRemainingSeconds;
    actor.paralyzeRemainingSeconds = state.paralyzeRemainingSeconds;
    actor.fearRemainingSeconds = state.fearRemainingSeconds;
    actor.blindRemainingSeconds = state.blindRemainingSeconds;
    actor.controlRemainingSeconds = state.controlRemainingSeconds;
    actor.controlMode = outdoorActorControlModeFromGameplay(state.controlMode);
    actor.shrinkRemainingSeconds = state.shrinkRemainingSeconds;
    actor.shrinkDamageMultiplier = state.shrinkDamageMultiplier;
    actor.shrinkArmorClassMultiplier = state.shrinkArmorClassMultiplier;
    actor.armorClassHalvedRemainingSeconds = state.armorClassHalvedRemainingSeconds;
    actor.darkGraspRemainingSeconds = state.darkGraspRemainingSeconds;
    actor.silenceRemainingSeconds = state.silenceRemainingSeconds;
    actor.moveSlowRemainingSeconds = state.moveSlowRemainingSeconds;
    actor.moveSlowMultiplier = state.moveSlowMultiplier;
    actor.demoralizeRemainingSeconds = state.demoralizeRemainingSeconds;
    actor.dayOfProtectionRemainingSeconds = state.dayOfProtectionRemainingSeconds;
    actor.dayOfProtectionPower = state.dayOfProtectionPower;
    actor.hourOfPowerRemainingSeconds = state.hourOfPowerRemainingSeconds;
    actor.hourOfPowerPower = state.hourOfPowerPower;
    actor.painReflectionRemainingSeconds = state.painReflectionRemainingSeconds;
    actor.hammerhandsRemainingSeconds = state.hammerhandsRemainingSeconds;
    actor.hammerhandsPower = state.hammerhandsPower;
    actor.hasteRemainingSeconds = state.hasteRemainingSeconds;
    actor.shieldRemainingSeconds = state.shieldRemainingSeconds;
    actor.stoneskinRemainingSeconds = state.stoneskinRemainingSeconds;
    actor.stoneskinPower = state.stoneskinPower;
    actor.blessRemainingSeconds = state.blessRemainingSeconds;
    actor.blessPower = state.blessPower;
    actor.fateRemainingSeconds = state.fateRemainingSeconds;
    actor.fatePower = state.fatePower;
    actor.heroismRemainingSeconds = state.heroismRemainingSeconds;
    actor.arcane = state.arcane;
    actor.heroismPower = state.heroismPower;
    actor.hostileToParty = state.hostileToParty && !outdoorActorIsPartyControlled(actor.controlMode);
    actor.hasDetectedParty = state.hasDetectedParty;
}

struct EncounterSpawnDescriptor
{
    int encounterSlot = 0;
    char fixedTier = '\0';
};

std::string encounterPictureBase(const MapEncounterInfo &encounter);

EncounterSpawnDescriptor resolveEncounterSpawnDescriptor(uint16_t index)
{
    EncounterSpawnDescriptor descriptor = {};

    if (index >= 1 && index <= 3)
    {
        descriptor.encounterSlot = index;
        return descriptor;
    }

    if (index >= 4 && index <= 12)
    {
        descriptor.encounterSlot = static_cast<int>((index - 4) % 3) + 1;
        descriptor.fixedTier = static_cast<char>('A' + (index - 4) / 3);
    }

    return descriptor;
}

const MonsterTable::MonsterStatsEntry *resolveEncounterMonsterStats(
    const MapStatsEntry &map,
    const MonsterTable &monsterTable,
    int encounterSlot,
    char tierLetter
)
{
    const MapEncounterInfo *pEncounter = getEncounterInfo(map, encounterSlot);

    if (pEncounter == nullptr)
    {
        return nullptr;
    }

    std::string pictureName = encounterPictureBase(*pEncounter);

    if (pictureName.empty())
    {
        return nullptr;
    }

    pictureName += " ";
    pictureName.push_back(tierLetter);
    return monsterTable.findStatsByPictureName(pictureName);
}

char resolveEncounterTierLetter(
    const MapStatsEntry &map,
    int encounterSlot,
    char fixedTier,
    uint32_t seed)
{
    if (fixedTier != '\0')
    {
        return fixedTier;
    }

    const MapEncounterInfo *pEncounter = getEncounterInfo(map, encounterSlot);

    if (pEncounter == nullptr)
    {
        return 'A';
    }

    const int difficulty = std::clamp(pEncounter->difficulty, 0, 5);
    const std::array<int, 3> &weights = EncounterDifficultyTierWeights[difficulty];
    const int aWeight = weights[0];
    const int bWeight = weights[1];
    const int totalWeight = std::max(1, aWeight + bWeight + weights[2]);
    std::mt19937 rng(seed);
    const int roll = std::uniform_int_distribution<int>(0, totalWeight - 1)(rng);

    if (roll < aWeight)
    {
        return 'A';
    }

    if (roll < aWeight + bWeight)
    {
        return 'B';
    }

    return 'C';
}

uint32_t resolveEncounterSpawnCount(
    const MapStatsEntry &map,
    int encounterSlot,
    uint32_t countOverride,
    uint32_t sessionSeed,
    uint32_t salt
)
{
    if (countOverride > 0)
    {
        return countOverride;
    }

    const MapEncounterInfo *pEncounter = getEncounterInfo(map, encounterSlot);

    if (pEncounter == nullptr)
    {
        return 0;
    }

    const int minCount = std::max(0, std::min(pEncounter->minCount, pEncounter->maxCount));
    const int maxCount = std::max(0, std::max(pEncounter->minCount, pEncounter->maxCount));

    if (maxCount <= 0)
    {
        return 0;
    }

    if (minCount == maxCount)
    {
        return static_cast<uint32_t>(maxCount);
    }

    std::mt19937 rng(sessionSeed ^ salt ^ static_cast<uint32_t>(encounterSlot * 2654435761u));
    return static_cast<uint32_t>(std::uniform_int_distribution<int>(minCount, maxCount)(rng));
}

bx::Vec3 calculateEncounterSpawnPosition(
    float centerX,
    float centerY,
    float centerZ,
    uint16_t spawnRadius,
    uint16_t actorRadius,
    uint32_t spawnOrdinal
)
{
    if (spawnOrdinal == 0)
    {
        return {centerX, centerY, centerZ};
    }

    const uint32_t ringOrdinal = spawnOrdinal - 1;
    const uint32_t ringIndex = ringOrdinal / 8;
    const uint32_t slotIndex = ringOrdinal % 8;
    const float baseRadius = std::max(
        static_cast<float>(std::max<uint16_t>(spawnRadius, static_cast<uint16_t>(96))),
        static_cast<float>(actorRadius) * 2.0f + 16.0f);
    const float radius = baseRadius + static_cast<float>(ringIndex) * (baseRadius * 0.75f);
    const float angle = (2.0f * Pi * static_cast<float>(slotIndex)) / 8.0f;
    return {
        centerX + std::cos(angle) * radius,
        centerY + std::sin(angle) * radius,
        centerZ
    };
}

OutdoorWorldRuntime::MapActorState buildSpawnedMapActorState(
    const MonsterTable &monsterTable,
    const SpellTable *pSpellTable,
    const OutdoorMapData * /*pOutdoorMapData*/,
    const MonsterTable::MonsterStatsEntry &stats,
    const GameplayBolsterRuntimeContext &bolsterContext,
    uint32_t actorId,
    uint32_t uniqueNameId,
    bool fromSpawnPoint,
    size_t spawnPointIndex,
    uint32_t group,
    uint16_t attributes,
    float x,
    float y,
    float z
)
{
    OutdoorWorldRuntime::MapActorState state = {};
    state.actorId = actorId;
    state.monsterId = static_cast<int16_t>(stats.id);
    state.displayName = resolveSpawnedMapActorName(monsterTable, stats, uniqueNameId);
    state.uniqueNameId = uniqueNameId;
    state.spawnedAtRuntime = true;
    state.fromSpawnPoint = fromSpawnPoint;
    state.spawnPointIndex = spawnPointIndex;
    state.group = group;
    // Spawn group is AI grouping, not an ally/faction override.
    state.ally = 0;
    state.hostilityType = static_cast<uint8_t>(stats.hostility);
    const MonsterEntry *pMonsterEntry = resolveMonsterEntry(monsterTable, state.monsterId, &stats);
    const GameplayMonsterBolsterResult bolster =
        gameRulesFor(bolsterContext.pParty).monsters.resolveMonster(bolsterContext, stats, pMonsterEntry);
    state.maxHp = bolster.maxHp;
    state.currentHp = bolster.maxHp;
    state.bolsterRewardMultiplier = bolster.rewardMultiplier;
    state.rulesetFacts = bolster.rulesetFacts;
    state.x = static_cast<int>(std::lround(x));
    state.y = static_cast<int>(std::lround(y));
    state.z = static_cast<int>(std::lround(z));
    state.preciseX = x;
    state.preciseY = y;
    state.preciseZ = z;
    state.homeX = state.x;
    state.homeY = state.y;
    state.homeZ = state.z;
    state.homePreciseX = state.preciseX;
    state.homePreciseY = state.preciseY;
    state.homePreciseZ = state.preciseZ;

    state.radius = pMonsterEntry != nullptr ? pMonsterEntry->radius : 32;
    state.height = pMonsterEntry != nullptr ? pMonsterEntry->height : 128;
    state.moveSpeed = bolster.moveSpeed;
    state.calmMoveSpeed = bolster.calmMoveSpeed;
    state.armorClass = bolster.armorClass;
    state.immobile = bolster.immobile;
    state.attack1DamageDiceRolls = bolster.attack1DamageDiceRolls;
    state.attack1DamageDiceSides = bolster.attack1DamageDiceSides;
    state.attack1DamageBonus = bolster.attack1DamageBonus;
    state.attack2DamageDiceRolls = bolster.attack2DamageDiceRolls;
    state.attack2DamageDiceSides = bolster.attack2DamageDiceSides;
    state.attack2DamageBonus = bolster.attack2DamageBonus;
    state.spell1SkillLevel = bolster.spell1SkillLevel;
    state.spell1SkillMastery = bolster.spell1SkillMastery;
    state.spell2SkillLevel = bolster.spell2SkillLevel;
    state.spell2SkillMastery = bolster.spell2SkillMastery;
    populateOutdoorActorStaticCombatFacts(state, &stats, pSpellTable, monsterTable.findModifiers(state.monsterId));
    state.hostileToParty =
        (attributes & ActorAggressorBit) != 0 || monsterTable.isHostileToParty(state.monsterId);
    state.isInvisible = (attributes & ActorInvisibleBit) != 0;
    state.alertStatusBit = (attributes & ActorAlertStatusBit) != 0;
    state.animation = OutdoorWorldRuntime::ActorAnimation::Standing;
    state.aiState = OutdoorWorldRuntime::ActorAiState::Standing;
    state.recoverySeconds = monsterRecoverySeconds(stats.recovery);
    state.attackAnimationSeconds = 0.3f;
    GameplayActorService actorService = {};
    state.attackCooldownSeconds = actorService.initialAttackCooldownSeconds(actorId, state.recoverySeconds);
    state.idleDecisionSeconds = actorService.initialIdleDecisionSeconds(actorId);

    return state;
}

struct OutdoorCombatTargetCandidate
{
    size_t actorIndex = static_cast<size_t>(-1);
    GameplayActorTargetPolicyState policyState = {};
    float preciseX = 0.0f;
    float preciseY = 0.0f;
    float targetZ = 0.0f;
    uint16_t radius = 0;
    bool unavailable = false;
    bool lineOfSightChecked = false;
    bool hasLineOfSight = false;
};

struct OutdoorTargetFacts
{
    OutdoorTargetKind kind = OutdoorTargetKind::None;
    size_t actorIndex = static_cast<size_t>(-1);
    int relationToTarget = 0;
    float targetX = 0.0f;
    float targetY = 0.0f;
    float targetZ = 0.0f;
    float deltaX = 0.0f;
    float deltaY = 0.0f;
    float deltaZ = 0.0f;
    float horizontalDistanceToTarget = 0.0f;
    float distanceToTarget = 0.0f;
    float edgeDistance = 0.0f;
    bool canSense = false;
    bool attackLineOfSight = false;
    bool partyCanSense = false;
    // The line to the party is clear, whatever the target (ActorTargetFacts::partyLineOfSight).
    bool partyLineOfSight = false;
};

struct OutdoorEngagementState
{
    bool shouldEngageTarget = false;
    bool shouldPromoteHostility = false;
    float promotionRange = 0.0f;
    bool shouldFlee = false;
    bool inMeleeRange = false;
    bool friendlyNearParty = false;
};

float meleeRangeForCombatTarget(bool targetIsActor)
{
    return targetIsActor ? ActorMeleeRange * 0.5f : ActorMeleeRange;
}

std::vector<OutdoorCombatTargetCandidate> buildCombatTargetCandidates(
    const GameplayActorService *pGameplayActorService,
    const OutdoorWorldRuntime::MapActorState &actor,
    size_t actorIndex,
    const std::vector<OutdoorWorldRuntime::MapActorState> &mapActors)
{
    std::vector<OutdoorCombatTargetCandidate> candidates;

    if (pGameplayActorService == nullptr)
    {
        return candidates;
    }

    candidates.reserve(mapActors.size() > 0 ? mapActors.size() - 1 : 0);

    for (size_t otherActorIndex = 0; otherActorIndex < mapActors.size(); ++otherActorIndex)
    {
        if (otherActorIndex == actorIndex)
        {
            continue;
        }

        const OutdoorWorldRuntime::MapActorState &otherActor = mapActors[otherActorIndex];

        if (isActorUnavailableForCombat(otherActor))
        {
            continue;
        }

        const float deltaX = otherActor.preciseX - actor.preciseX;
        const float deltaY = otherActor.preciseY - actor.preciseY;

        if (std::abs(deltaX) > HostilityLongRange || std::abs(deltaY) > HostilityLongRange)
        {
            continue;
        }

        const float otherActorTargetZ =
            otherActor.preciseZ + std::max(24.0f, static_cast<float>(otherActor.height) * 0.7f);
        OutdoorCombatTargetCandidate candidate = {};
        candidate.actorIndex = otherActorIndex;
        candidate.policyState = buildGameplayActorTargetPolicyState(otherActor);
        candidate.preciseX = otherActor.preciseX;
        candidate.preciseY = otherActor.preciseY;
        candidate.targetZ = otherActorTargetZ;
        candidate.radius = otherActor.radius;
        candidates.push_back(candidate);
    }

    return candidates;
}

// An MM9 monster's sight of the party (MM9_AI_NATIVE_RE.md section 5.1): as far as its senses reach (beyond the
// world's engagement range), from its eye to the party's centre.
struct OutdoorMm9Sight
{
    float range = 0.0f;
    float eyeZ = 0.0f;
    float partyCentreZ = 0.0f;
};

template <typename VisibilityFn>
OutdoorTargetFacts resolveOutdoorTargetFacts(
    const GameplayActorService *pGameplayActorService,
    const EventRuntimeState *pEventRuntimeState,
    const OutdoorWorldRuntime::MapActorState &actor,
    size_t actorIndex,
    std::vector<OutdoorCombatTargetCandidate> &candidates,
    float partyX,
    float partyY,
    float partyZ,
    bool partyInvisible,
    const std::optional<OutdoorMm9Sight> &mm9Sight,
    VisibilityFn &&hasClearOutdoorLineOfSight)
{
    OutdoorTargetFacts target = {};

    if (pGameplayActorService == nullptr)
    {
        return target;
    }

    float bestPriorityDistanceSquared = std::numeric_limits<float>::max();
    int bestRank = PetTargetRankNearest;
    const GameplayActorTargetPolicyState actorPolicyState = buildGameplayActorTargetPolicyState(actor);
    const float actorTargetZ = actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
    const float partyTargetZ = partyZ + PartyTargetHeightOffset;
    // Until it has noticed the party, a monster senses it only within the range of its relation to the party.
    const float worldSenseRange = mm9Sight
        ? pGameplayActorService->partyEngagementRange(actorPolicyState)
        : pGameplayActorService->partyNoticeRange(actorPolicyState,
            actor.hasDetectedParty || actor.angeredByParty || actor.provokedByParty || actor.aggressor,
            pEventRuntimeState != nullptr ? &pEventRuntimeState->monsterRelationOverrides : nullptr);
    const float partySenseRange = mm9Sight && worldSenseRange > 0.0f
        ? mm9SenseRange(worldSenseRange, mm9Sight->range, GameplayActorService::MaximumPartyEngagementRange)
        : worldSenseRange;

    if (!partyInvisible && partySenseRange > 0.0f)
    {
        const float deltaPartyX = partyX - actor.preciseX;
        const float deltaPartyY = partyY - actor.preciseY;
        const float deltaPartyZ = partyTargetZ - actorTargetZ;
        const bool canSenseParty =
            std::abs(deltaPartyX) <= partySenseRange
            && std::abs(deltaPartyY) <= partySenseRange
            && std::abs(deltaPartyZ) <= partySenseRange
            && isWithinRange3d(deltaPartyX, deltaPartyY, deltaPartyZ, partySenseRange);

        target.partyCanSense = canSenseParty;

        if (canSenseParty)
        {
            const bool hasPartyLineOfSight =
                hasClearOutdoorLineOfSight(
                    actorIndex,
                    static_cast<size_t>(-1),
                    bx::Vec3{actor.preciseX, actor.preciseY, mm9Sight ? mm9Sight->eyeZ : actorTargetZ},
                    bx::Vec3{partyX, partyY, mm9Sight ? mm9Sight->partyCentreZ : partyTargetZ});
            const float horizontalDistanceToParty = length2d(deltaPartyX, deltaPartyY);
            const float distanceToParty = length3d(deltaPartyX, deltaPartyY, deltaPartyZ);
            // Like OE, the melee gap to the party subtracts only the actor radius, not the party's.
            const float edgeDistanceToParty = std::max(0.0f, distanceToParty - static_cast<float>(actor.radius));
            target.kind = OutdoorTargetKind::Party;
            target.targetX = partyX;
            target.targetY = partyY;
            target.targetZ = partyTargetZ;
            target.deltaX = deltaPartyX;
            target.deltaY = deltaPartyY;
            target.deltaZ = deltaPartyZ;
            target.horizontalDistanceToTarget = horizontalDistanceToParty;
            target.distanceToTarget = distanceToParty;
            target.edgeDistance = edgeDistanceToParty;
            target.canSense = true;
            target.attackLineOfSight = hasPartyLineOfSight;
            target.partyCanSense = true;
            target.partyLineOfSight = hasPartyLineOfSight;
            bestPriorityDistanceSquared = distanceToParty * distanceToParty;
        }
    }

    for (OutdoorCombatTargetCandidate &candidate : candidates)
    {
        if (candidate.actorIndex == actorIndex || candidate.unavailable)
        {
            continue;
        }

        const float deltaX = candidate.preciseX - actor.preciseX;
        const float deltaY = candidate.preciseY - actor.preciseY;

        if (std::abs(deltaX) > HostilityLongRange || std::abs(deltaY) > HostilityLongRange)
        {
            continue;
        }

        const GameplayActorTargetPolicyResult effectiveTargetPolicy =
            pGameplayActorService->resolveActorTargetPolicy(actorPolicyState, candidate.policyState,
                pEventRuntimeState != nullptr ? &pEventRuntimeState->monsterRelationOverrides : nullptr);

        if (!effectiveTargetPolicy.canTarget)
        {
            continue;
        }

        // A pet fights only the actor its last step chose (SummonerPetRules.h); a monster notices a pet only as it
        // notices the party, or once the pet hit it (a pet never starts a fight).
        if (actor.petKind != SummonedPetKind::None
            && !petMayTarget(actor.petTargetActorId, candidate.policyState.actorId))
        {
            continue;
        }

        if (candidate.policyState.petKind != SummonedPetKind::None && actor.petKind == SummonedPetKind::None
            && actor.lastActorAttackerId != candidate.policyState.actorId
            && actorPolicyState.tauntedByActorId != candidate.policyState.actorId
            && length2d(deltaX, deltaY) > worldSenseRange)
        {
            continue;
        }

        const float deltaZ = candidate.targetZ - actorTargetZ;
        const float distanceSquaredToCandidate = lengthSquared3d(deltaX, deltaY, deltaZ);
        // A Beast near a hostile monster draws it from the party and every other target (taunt), its Bulwark first.
        const int rank = petTargetRank(actorPolicyState, candidate.policyState,
            std::sqrt(distanceSquaredToCandidate) - float(actor.radius) - float(candidate.radius));

        if (rank > bestRank || (rank == bestRank && distanceSquaredToCandidate >= bestPriorityDistanceSquared))
        {
            continue;
        }

        if (!isWithinRange3d(deltaX, deltaY, deltaZ, effectiveTargetPolicy.engagementRange))
        {
            continue;
        }

        if (!candidate.lineOfSightChecked)
        {
            candidate.hasLineOfSight =
                hasClearOutdoorLineOfSight(
                    actorIndex,
                    candidate.actorIndex,
                    bx::Vec3{actor.preciseX, actor.preciseY, actorTargetZ},
                    bx::Vec3{candidate.preciseX, candidate.preciseY, candidate.targetZ});
            candidate.lineOfSightChecked = true;
        }

        if (!candidate.hasLineOfSight)
        {
            continue;
        }

        const float horizontalDistanceToCandidate = length2d(deltaX, deltaY);
        const float distanceToCandidate = length3d(deltaX, deltaY, deltaZ);
        const float edgeDistance =
            std::max(
                0.0f,
                distanceToCandidate - static_cast<float>(actor.radius) - static_cast<float>(candidate.radius));
        target.kind = OutdoorTargetKind::Actor;
        target.actorIndex = candidate.actorIndex;
        target.relationToTarget = effectiveTargetPolicy.relationToTarget;
        target.targetX = candidate.preciseX;
        target.targetY = candidate.preciseY;
        target.targetZ = candidate.targetZ;
        target.deltaX = deltaX;
        target.deltaY = deltaY;
        target.deltaZ = deltaZ;
        target.horizontalDistanceToTarget = horizontalDistanceToCandidate;
        target.distanceToTarget = distanceToCandidate;
        target.edgeDistance = edgeDistance;
        target.canSense = true;
        target.attackLineOfSight = true;
        bestPriorityDistanceSquared = distanceSquaredToCandidate;
        bestRank = rank;
    }

    return target;
}

OutdoorEngagementState resolveOutdoorEngagementState(
    const GameplayActorService &actorService,
    const GameplayActorTargetPolicyState &actorPolicyState,
    const OutdoorTargetFacts &combatTarget,
    GameplayActorAiType aiType,
    uint8_t hostilityType,
    int currentHp,
    int maxHp,
    bool hostileToParty,
    bool partyIsVeryNearActor,
    bool suppressLowHealthFlee)
{
    OutdoorEngagementState engagement = {};
    const bool targetIsActor = combatTarget.kind == OutdoorTargetKind::Actor;
    const bool hasCombatTarget = combatTarget.kind != OutdoorTargetKind::None;
    engagement.shouldEngageTarget = hasCombatTarget && combatTarget.canSense;
    engagement.inMeleeRange = combatTarget.edgeDistance <= meleeRangeForCombatTarget(targetIsActor);

    if (targetIsActor && hostilityType == 0 && !actorService.isPartyControlledActor(actorPolicyState.controlMode))
    {
        engagement.promotionRange =
            actorService.hostilityPromotionRangeForFriendlyActor(combatTarget.relationToTarget);
        engagement.shouldPromoteHostility =
            combatTarget.relationToTarget == 1
            || (engagement.promotionRange >= 0.0f
                && lengthSquared3d(combatTarget.deltaX, combatTarget.deltaY, combatTarget.deltaZ)
                    <= engagement.promotionRange * engagement.promotionRange);

        if (!engagement.shouldPromoteHostility)
        {
            engagement.shouldEngageTarget = false;
        }
    }

    engagement.shouldFlee =
        engagement.shouldEngageTarget
        && combatTarget.distanceToTarget <= HostilityLongRange
        && actorService.shouldFleeForAiType(aiType, currentHp, maxHp)
        && !(suppressLowHealthFlee && aiType != GameplayActorAiType::Wimp);
    engagement.friendlyNearParty =
        !engagement.shouldEngageTarget
        && !hostileToParty
        && !actorService.isPartyControlledActor(actorPolicyState.controlMode)
        && partyIsVeryNearActor;
    return engagement;
}

void resetCrowdSteeringState(OutdoorWorldRuntime::MapActorState &actor)
{
    actor.crowdSideLockRemainingSeconds = 0.0f;
    actor.crowdNoProgressSeconds = 0.0f;
    actor.crowdLastEdgeDistance = 0.0f;
    actor.crowdRetreatRemainingSeconds = 0.0f;
    actor.crowdStandRemainingSeconds = 0.0f;
    actor.crowdProbeX = actor.preciseX;
    actor.crowdProbeY = actor.preciseY;
    actor.crowdProbeEdgeDistance = 0.0f;
    actor.crowdProbeElapsedSeconds = 0.0f;
    actor.crowdEscapeAttempts = 0;
    actor.crowdSideSign = 0;
}

// facesParty: it turns to the party while it waits (MM8's TurnEngine); an actor on MM9's loop that is not hostile keeps
// its facing (MM9 never turns an idle actor back).
bool updateTurnBasedActorWaitingPresentation(
    OutdoorWorldRuntime::MapActorState &actor,
    float partyX,
    float partyY,
    float deltaSeconds,
    const SpriteFrameTable *pActorSpriteFrameTable,
    bool facesParty)
{
    if (actor.isDead || actor.aiState == OutdoorWorldRuntime::ActorAiState::Dead)
    {
        actor.aiState = OutdoorWorldRuntime::ActorAiState::Dead;
        actor.animation = OutdoorWorldRuntime::ActorAnimation::Dead;
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
        actor.actionSeconds = 0.0f;
        actor.attackImpactTriggered = false;
        return false;
    }

    actor.aiState = OutdoorWorldRuntime::ActorAiState::Standing;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.attackImpactTriggered = false;

    const float deltaX = partyX - actor.preciseX;
    const float deltaY = partyY - actor.preciseY;

    if (facesParty && (std::abs(deltaX) > 0.01f || std::abs(deltaY) > 0.01f))
    {
        actor.yawRadians = std::atan2(deltaY, deltaX);
    }

    const bool wasBored = actor.animation == OutdoorWorldRuntime::ActorAnimation::Bored;

    if (!wasBored)
    {
        if (actor.idleDecisionSeconds <= 0.0f && actor.actionSeconds <= 0.0f)
        {
            const uint32_t standSeed = inactiveActorDecisionSeed(actor.actorId, actor.idleDecisionCount, 0x95f2a5f1u);
            const float standSeconds = turnBasedActorStandSeconds(standSeed);
            actor.idleDecisionSeconds = standSeconds;
            actor.actionSeconds = standSeconds;
        }
        else
        {
            actor.idleDecisionSeconds = std::min(actor.idleDecisionSeconds, TurnBasedActorStandMaxSeconds);
            actor.actionSeconds = std::min(actor.actionSeconds, TurnBasedActorStandMaxSeconds);
        }
    }

    const float stepSeconds = std::max(0.0f, deltaSeconds);
    actor.animationTimeTicks += stepSeconds * TicksPerSecond;
    actor.actionSeconds = std::max(0.0f, actor.actionSeconds - stepSeconds);
    actor.idleDecisionSeconds = std::max(0.0f, actor.idleDecisionSeconds - stepSeconds);

    if (wasBored && actor.actionSeconds > 0.0f)
    {
        return false;
    }

    actor.animation = OutdoorWorldRuntime::ActorAnimation::Standing;

    if (wasBored)
    {
        const uint32_t standSeed = inactiveActorDecisionSeed(actor.actorId, actor.idleDecisionCount, 0x95f2a5f1u);
        const float standSeconds = turnBasedActorStandSeconds(standSeed);
        actor.idleDecisionSeconds = standSeconds;
        actor.actionSeconds = standSeconds;
        actor.animationTimeTicks = 0.0f;
        return false;
    }

    if (actor.idleDecisionSeconds > 0.0f)
    {
        return false;
    }

    const uint32_t decisionSeed = inactiveActorDecisionSeed(actor.actorId, actor.idleDecisionCount, 0x7f4a7c15u);
    const uint32_t decisionCount = actor.idleDecisionCount++;

    if (actorChoosesBored(actor.actorId, decisionCount)
        && actorFidgetFacesListener(actor.yawRadians, deltaX, deltaY))
    {
        const float boredSeconds = actorAnimationSeconds(
            pActorSpriteFrameTable,
            actor,
            OutdoorWorldRuntime::ActorAnimation::Bored,
            TurnBasedActorBoredFallbackSeconds);
        actor.actionSeconds = boredSeconds;
        actor.idleDecisionSeconds = boredSeconds;
        actor.animation = OutdoorWorldRuntime::ActorAnimation::Bored;
        actor.animationTimeTicks = 0.0f;
        return actorBoredSoundRoll(actor.actorId, decisionCount);
    }

    const float standSeconds = turnBasedActorStandSeconds(decisionSeed >> 8u);
    actor.actionSeconds = standSeconds;
    actor.idleDecisionSeconds = standSeconds;
    actor.animationTimeTicks = 0.0f;
    return false;
}

char tierLetterForSummonLevel(uint32_t level)
{
    const uint32_t clampedLevel = std::clamp(level, 1u, 3u);
    return static_cast<char>('A' + (clampedLevel - 1u));
}

std::string encounterPictureBase(const MapEncounterInfo &encounter)
{
    return encounter.pictureName.empty() ? encounter.monsterName : encounter.pictureName;
}

OutdoorWorldRuntime::SpawnPointState buildSpawnPointState(
    const MapStatsEntry &map,
    const MonsterTable &monsterTable,
    const OutdoorSpawn &spawn
)
{
    OutdoorWorldRuntime::SpawnPointState state = {};
    state.x = spawn.x;
    state.y = spawn.y;
    state.z = spawn.z;
    state.radius = spawn.radius;
    state.typeId = spawn.typeId;
    state.index = spawn.index;
    state.attributes = spawn.attributes;
    state.group = spawn.group;

    if (spawn.typeId != 3)
    {
        return state;
    }

    const EncounterSpawnDescriptor descriptor = resolveEncounterSpawnDescriptor(spawn.index);
    state.encounterSlot = descriptor.encounterSlot;
    state.isFixedTier = descriptor.fixedTier != '\0';
    state.fixedTier = descriptor.fixedTier;

    const MapEncounterInfo *pEncounter = getEncounterInfo(map, descriptor.encounterSlot);

    if (pEncounter == nullptr)
    {
        return state;
    }

    state.minCount = pEncounter->minCount;
    state.maxCount = pEncounter->maxCount;
    state.monsterFamilyName = pEncounter->monsterName;

    const MonsterTable::MonsterStatsEntry *pStats =
        resolveEncounterMonsterStats(
            map,
            monsterTable,
            descriptor.encounterSlot,
            descriptor.fixedTier != '\0' ? descriptor.fixedTier : 'A');

    if (pStats == nullptr)
    {
        return state;
    }

    state.representativePictureName = pStats->pictureName;
    state.representativeMonsterId = static_cast<int16_t>(pStats->id);
    state.hostilityType = static_cast<uint8_t>(pStats->hostility);
    state.hostileToParty = monsterTable.isHostileToParty(state.representativeMonsterId);
    return state;
}

float wanderRadiusForMovementType(MonsterTable::MonsterMovementType movementType)
{
    switch (movementType)
    {
        case MonsterTable::MonsterMovementType::Short:
            return 1024.0f;

        case MonsterTable::MonsterMovementType::Medium:
            return 2560.0f;

        case MonsterTable::MonsterMovementType::Long:
            return 5120.0f;

        case MonsterTable::MonsterMovementType::Global:
        case MonsterTable::MonsterMovementType::Free:
            return 10240.0f;

        case MonsterTable::MonsterMovementType::Stationary:
            return 0.0f;
    }

    return 0.0f;
}

bool isRangedAttackAbility(
    const MonsterTable::MonsterStatsEntry &stats,
    OutdoorWorldRuntime::MonsterAttackAbility ability)
{
    switch (ability)
    {
        case OutdoorWorldRuntime::MonsterAttackAbility::Attack1:
            return stats.attack1HasMissile;

        case OutdoorWorldRuntime::MonsterAttackAbility::Attack2:
            return stats.attack2HasMissile;

        case OutdoorWorldRuntime::MonsterAttackAbility::Spell1:
        case OutdoorWorldRuntime::MonsterAttackAbility::Spell2:
            return true;
    }

    return false;
}

OutdoorWorldRuntime::ActorAnimation attackAnimationForAbility(
    const MonsterTable::MonsterStatsEntry &stats,
    OutdoorWorldRuntime::MonsterAttackAbility ability)
{
    return isRangedAttackAbility(stats, ability)
        ? OutdoorWorldRuntime::ActorAnimation::AttackRanged
        : OutdoorWorldRuntime::ActorAnimation::AttackMelee;
}

bool isMeleeAttackAbility(
    const MonsterTable::MonsterStatsEntry &stats,
    OutdoorWorldRuntime::MonsterAttackAbility ability)
{
    return !isRangedAttackAbility(stats, ability);
}

bool shouldMaterializeEncounterSpawnsOnInitialize(const std::optional<MapDeltaData> &outdoorMapDeltaData)
{
    return outdoorMapDeltaData.has_value() && outdoorMapDeltaData->locationInfo.lastRespawnDay == 0;
}
}

void OutdoorWorldRuntime::pushAudioEvent(
    uint32_t soundId,
    uint32_t sourceId,
    const std::string &reason,
    float x,
    float y,
    float z,
    bool positional,
    SoundScope soundScope)
{
    if (soundId == 0)
    {
        return;
    }

    AudioEvent event = {};
    event.soundScope = soundScope;
    event.soundId = soundId;
    event.sourceId = sourceId;
    event.reason = reason;
    event.x = x;
    event.y = y;
    event.z = z;
    event.positional = positional;
    m_pendingAudioEvents.push_back(std::move(event));
}

void OutdoorWorldRuntime::pushOutdoorMonsterSound(size_t actorIndex, uint32_t soundId, const char *pReason)
{
    // A monster a Time Stop holds makes no sound (a death cry waits for the thaw).
    if (soundId == 0 || actorIndex >= m_mapActors.size() || actorTimeStopped(m_mapActors[actorIndex]))
    {
        return;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    AudioEvent event = {};
    event.soundScope = SoundScope::World;
    event.soundId = soundId;
    event.sourceId = actor.actorId;
    event.reason = pReason;
    event.actorIndex = actorIndex;
    event.pitch = actorVoicePitch(actor.shrinkRemainingSeconds, actor.shrinkDamageMultiplier);
    event.x = actor.preciseX;
    event.y = actor.preciseY;
    event.z = actor.preciseZ;
    m_pendingAudioEvents.push_back(std::move(event));
}

bool OutdoorWorldRuntime::beginMapActorHitReaction(size_t actorIndex, bool force, bool emitAudio, bool melee)
{
    MapActorState &actor = m_mapActors[actorIndex];
    const Mm9AiProfile *pMm9Profile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);

    // A monster a Time Stop holds takes its hits without flinching.
    if (!canEnterHitReaction(actor, force) || actorTimeStopped(actor))
    {
        return false;
    }

    // An MM9 walker winces by MM9's native roll (never for `Always Wince? = 1`, else 20-50 % at 20 % health or less)
    // instead of the stagger rules; its AI traces the roll (ActorMm9WorldFacts::winceSerial).
    if (!force && pMm9Profile != nullptr)
    {
        ActorMm9WorldFacts &world = actor.mm9World;
        const float chance = mm9WinceChance(pMm9Profile->wince, actor.currentHp, actor.maxHp,
            mm9Unit(actor.actorId, world.damageSerial, 0x2f6b9a1du));

        if (chance <= 0.0f)
        {
            return false;
        }

        const float roll = mm9Unit(actor.actorId, world.damageSerial, 0x68e31da4u);
        ++world.winceSerial;
        world.winceChance = chance;
        world.winceRoll = roll;

        if (roll >= chance)
        {
            return false;
        }
    }
    else if ((!force && monsterNeverStaggers(actor.monsterId))
        || (!force && !m_actorModifiers.allowsStagger(actorIndex, actor.monsterId, actor.actorId, actor.maxHp)))
    {
        return false;
    }

    // The rules may refuse a missile's or a spell's (MAW: once per 3 game minutes per monster); asked last, so a refusal
    // above never counts as a reaction.
    if (!force && !gameRulesFor(m_pParty).monsters.allowsHitReaction(mapActorKey(mapName(), actorIndex), melee,
            gameMinutes()))
    {
        return false;
    }

    beginHitReaction(actor, m_pActorSpriteFrameTable);
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    if (emitAudio && pStats != nullptr)
    {
        pushOutdoorMonsterSound(actorIndex, pStats->winceSoundId, "monster_hit");
    }
    return true;
}

void OutdoorWorldRuntime::noteMm9ActorHit(
    size_t actorIndex, ActorAiTargetKind attackerKind, size_t attackerActorIndex, int damage)
{
    if (damage <= 0 || actorIndex >= m_mapActors.size())
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (m_actorBehaviors.mm9LoopProfile(actor.monsterId) == nullptr)
    {
        return;
    }

    // The attacker's edge distance as the AI measures its target's (the party's radius stays in).
    float distance = 0.0f;

    if (attackerKind == ActorAiTargetKind::Party && m_pPartyRuntime != nullptr)
    {
        const OutdoorMoveState &party = m_pPartyRuntime->movementState();
        distance = length3d(party.x - actor.preciseX, party.y - actor.preciseY, party.footZ - actor.preciseZ)
            - float(actor.radius);
    }
    else if (attackerKind == ActorAiTargetKind::Actor && attackerActorIndex < m_mapActors.size()
        && attackerActorIndex != actorIndex)
    {
        const MapActorState &attacker = m_mapActors[attackerActorIndex];
        distance = length3d(attacker.preciseX - actor.preciseX, attacker.preciseY - actor.preciseY,
            attacker.preciseZ - actor.preciseZ) - float(actor.radius) - float(attacker.radius);
    }
    else
    {
        return;
    }

    ActorMm9WorldFacts &world = actor.mm9World;
    ++world.damageSerial;
    world.attackerKind = attackerKind;
    world.attackerActorIndex = attackerKind == ActorAiTargetKind::Actor ? attackerActorIndex : static_cast<size_t>(-1);
    world.attackerDistance = std::max(0.0f, distance);
    world.largestHit = std::max(world.largestHit, damage);
}

void OutdoorWorldRuntime::pushProjectileAudioEvent(
    const GameplayProjectileService::ProjectileAudioRequest &request)
{
    if (request.alreadyQueued(m_pendingAudioEvents))
    {
        return;
    }
    pushAudioEvent(
        request.soundId,
        request.sourceId,
        request.reason,
        request.x,
        request.y,
        request.z,
        request.positional);
}

OutdoorWorldRuntime::ChestViewState OutdoorWorldRuntime::buildChestView(uint32_t chestId) const
{
    if (chestId >= m_chests.size())
    {
        return {};
    }

    return buildMaterializedChestView(
        chestId,
        m_chests[chestId],
        m_mapTreasureLevel,
        m_mapId,
        m_sessionChestSeed,
        m_pChestTable,
        m_pItemTable,
        m_pParty,
        m_map.worldId);
}

void OutdoorWorldRuntime::activateChestView(uint32_t chestId)
{
    if (chestId >= m_chests.size())
    {
        return;
    }

    if (chestId >= m_materializedChestViews.size())
    {
        return;
    }

    const bool cached = m_materializedChestViews[chestId].has_value();

    if (!cached)
    {
        m_materializedChestViews[chestId] = buildChestView(chestId);
    }

    m_activeChestView = *m_materializedChestViews[chestId];

    if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
    {
        pEventRuntimeState->lastChestOpened = EventRuntimeState::ChestOpenedTrace{
            .sceneKind = "outdoor",
            .map = mapName(),
            .chestId = chestId,
            .itemCount = m_activeChestView->items.size(),
            .hiddenItemCount = m_activeChestView->hiddenItems.size(),
        };
    }

    GAMEPLAY_DEBUG_TRACE(
        "chest_opened scene_kind=outdoor map=\"" + mapName() + "\""
        + " chest_id=" + std::to_string(chestId)
        + " item_count=" + std::to_string(m_activeChestView->items.size())
        + " hidden_item_count=" + std::to_string(m_activeChestView->hiddenItems.size()));

    for (const GameplayChestItemState &item : m_activeChestView->items)
    {
        const uint32_t itemId = item.item.objectDescriptionId != 0 ? item.item.objectDescriptionId : item.itemId;
        const bool questLike = !item.isGold && gameplayDebugTraceItemLooksQuestRelevant(itemId, m_pItemTable);

        if (!item.isGold && itemId != 0)
        {
            GAMEPLAY_DEBUG_TRACE(
                "chest_contains_item scene_kind=outdoor map=\"" + mapName() + "\""
                + " chest_id=" + std::to_string(chestId)
                + " item_id=" + std::to_string(itemId)
                + gameplayDebugTraceItemSummary(itemId, m_pItemTable)
                + " quest_like=" + (questLike ? "true" : "false")
                + " grid=(" + std::to_string(item.gridX)
                + "," + std::to_string(item.gridY) + ")");
        }

        if (questLike)
        {
            GAMEPLAY_DEBUG_TRACE(
                "chest_contains_quest_item scene_kind=outdoor map=\"" + mapName() + "\""
                + " chest_id=" + std::to_string(chestId)
                + " item_id=" + std::to_string(itemId)
                + gameplayDebugTraceItemSummary(itemId, m_pItemTable)
                + " grid=(" + std::to_string(item.gridX)
                + "," + std::to_string(item.gridY) + ")");
        }
    }

    if (m_pParty != nullptr)
    {
        m_pParty->requestSound(SoundId::OpenChest);
    }
}

void OutdoorWorldRuntime::setPendingEventSourcePoint(std::optional<GameplayWorldPoint> point)
{
    m_pendingEventSourcePoint = point;
}

bool OutdoorWorldRuntime::attemptOpenChest(uint32_t chestId, bool openedByTelekinesis)
{
    if (chestId >= m_chests.size() || m_pParty == nullptr)
    {
        return false;
    }

    MapDeltaChest &chest = m_chests[chestId];
    const GameplayWorldPoint sourcePoint = chestTrapSourcePoint();
    const GameplayWorldPoint visualPoint = chestTrapVisualPoint(sourcePoint);
    ChestTrapOpenContext trapContext = {};
    trapContext.trapX = visualPoint.x;
    trapContext.trapY = visualPoint.y;
    trapContext.trapZ = visualPoint.z;
    trapContext.partyX = partyX();
    trapContext.partyY = partyY();
    trapContext.openedByTelekinesis = openedByTelekinesis;

    if (m_pPartyRuntime != nullptr)
    {
        trapContext.partyZ = partyFootZ() + PartyTargetHeightOffset;
    }

    trapContext.seed =
        m_sessionChestSeed
        ^ (chestId + 1u) * 2654435761u
        ^ static_cast<uint32_t>(std::lround(m_gameMinutes * TicksPerSecond));

    const ChestTrapOpenResult trapResult = resolveChestTrapOpen(
        *m_pParty,
        m_map,
        chest.flags,
        trapContext,
        m_pItemTable,
        m_pStandardItemEnchantTable,
        m_pSpecialItemEnchantTable);

    if (!trapResult.refusal.empty())
    {
        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
        {
            pEventRuntimeState->statusMessages.push_back(trapResult.refusal);
        }

        m_pParty->requestSpeech(m_pParty->activeMemberIndex(), SpeechId::DoorLocked);
        return false;
    }

    if (!trapResult.trapWasPresent)
    {
        recordChestOpenedStatistics(m_pParty, mapName(), chestId);
        return true;
    }

    applyChestTrapState(chestId, trapResult);
    applyChestTrapOpenResultToParty(*m_pParty, trapResult);

    if (trapResult.trapDischarged)
    {
        spawnObjectBurstVisual(visualPoint, trapResult.trapObjectId, trapResult.damageType);
    }

    if (trapResult.shouldOpenChest)
    {
        recordChestOpenedStatistics(m_pParty, mapName(), chestId);
    }

    return trapResult.shouldOpenChest;
}

GameplayWorldPoint OutdoorWorldRuntime::chestTrapSourcePoint() const
{
    if (m_pendingEventSourcePoint)
    {
        return *m_pendingEventSourcePoint;
    }

    GameplayWorldPoint point = {};
    point.x = partyX();
    point.y = partyY();
    point.z = partyFootZ() + PartyTargetHeightOffset;
    return point;
}

GameplayWorldPoint OutdoorWorldRuntime::chestTrapVisualPoint(const GameplayWorldPoint &sourcePoint) const
{
    GameplayWorldPoint point = sourcePoint;
    const float deltaX = partyX() - sourcePoint.x;
    const float deltaY = partyY() - sourcePoint.y;
    const float length = std::sqrt(deltaX * deltaX + deltaY * deltaY);

    if (length > 1.0f)
    {
        const float depth = std::min(ChestTrapForwardDepth, length);
        const float horizontalDepth = depth * ChestTrapForwardPitchScale;
        point.x += (deltaX / length) * horizontalDepth;
        point.y += (deltaY / length) * horizontalDepth;
        point.z += depth * ChestTrapForwardPitchScale;
    }

    point.z += ChestTrapCenterSpriteZOffset;
    return point;
}

void OutdoorWorldRuntime::applyChestTrapState(uint32_t chestId, const ChestTrapOpenResult &trapResult)
{
    if (chestId >= m_chests.size())
    {
        return;
    }

    MapDeltaChest &chest = m_chests[chestId];
    chest.flags &= ~static_cast<uint16_t>(EvtChestFlag::Trapped);

    if (!trapResult.shouldOpenChest)
    {
        chest.flags &= ~static_cast<uint16_t>(EvtChestFlag::Opened);

        if (chestId < m_openedChests.size())
        {
            m_openedChests[chestId] = false;
        }
    }

    if (m_eventRuntimeState)
    {
        m_eventRuntimeState->chestSetMasks[chestId] &= ~static_cast<uint32_t>(EvtChestFlag::Trapped);
        m_eventRuntimeState->chestClearMasks[chestId] |= static_cast<uint32_t>(EvtChestFlag::Trapped);

        if (!trapResult.shouldOpenChest)
        {
            m_eventRuntimeState->chestSetMasks[chestId] &= ~static_cast<uint32_t>(EvtChestFlag::Opened);
            m_eventRuntimeState->chestClearMasks[chestId] |= static_cast<uint32_t>(EvtChestFlag::Opened);
        }
    }

    if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
    {
        m_materializedChestViews[chestId]->flags = chest.flags;
    }

    if (m_activeChestView && m_activeChestView->chestId == chestId)
    {
        m_activeChestView->flags = chest.flags;
    }
}

void OutdoorWorldRuntime::spawnObjectBurstVisual(
    const GameplayWorldPoint &point,
    uint16_t objectId,
    CombatDamageType damageType)
{
    if (objectId == 0)
    {
        return;
    }

    if (m_pObjectTable == nullptr)
    {
        return;
    }

    const std::optional<uint16_t> objectDescriptionId =
        m_pObjectTable->findDescriptionIdByObjectId(static_cast<int16_t>(objectId));
    const ObjectEntry *pObject = m_pObjectTable->findByObjectId(static_cast<int16_t>(objectId));

    if (!objectDescriptionId || pObject == nullptr)
    {
        return;
    }

    ProjectileState projectile = {};
    projectile.sourceKind = ProjectileState::SourceKind::Event;
    projectile.sourceId = EventSpellSourceId;
    // The object is the burst's source, so it plays the object's named effect (engine/effects/projectiles.yml).
    projectile.objectName = pObject->internalName;
    projectile.objectSpriteName = pObject->spriteName;
    projectile.impactObjectDescriptionId = *objectDescriptionId;
    projectile.impactSoundIdOverride = static_cast<uint32_t>(SoundId::Fireball);
    projectile.sourceX = point.x;
    projectile.sourceY = point.y;
    projectile.sourceZ = point.z;
    projectile.x = point.x;
    projectile.y = point.y;
    projectile.z = point.z;
    projectile.damageType = damageType;

    spawnProjectileImpact(projectile, point.x, point.y, point.z, true);
}

void OutdoorWorldRuntime::beginOutdoorActorDeath(size_t actorIndex)
{
    MapActorState &actor = m_mapActors[actorIndex];

    // A Time Stop holds the death: the monster stays standing as it froze until it thaws (updateTimeStop).
    if (actorTimeStopped(actor))
    {
        actor.currentHp = 0;
        return;
    }

    jumpArcaneMarkOnDeath(*this, actorIndex);
    beginDyingState(actor, m_pActorSpriteFrameTable);
    queueMonsterKilledEvent(actorIndex, actor.monsterId, actor.killedByParty);
    activateOutdoorActorCorpsePhysics(actorIndex);
    spawnMonsterDeathDropsForActor(actorIndex, actor);

    if (std::optional<PendingMonsterDeathExplosion> explosion = monsterDeathExplosionFor(*this, actorIndex))
    {
        m_pendingDeathExplosions.push_back(*explosion);
    }
}

void OutdoorWorldRuntime::detonatePendingDeathExplosions()
{
    if (m_pendingDeathExplosions.empty() || m_pGameplayActorService == nullptr)
    {
        m_pendingDeathExplosions.clear();
        return;
    }

    // A blast that kills records the next one, detonated on the next update.
    const std::vector<PendingMonsterDeathExplosion> pending = std::move(m_pendingDeathExplosions);
    m_pendingDeathExplosions.clear();

    for (const PendingMonsterDeathExplosion &explosion : pending)
    {
        std::mt19937 rng(explosion.actorId * 2654435761u ^ m_sessionChestSeed);
        const MonsterDeathExplosion result =
            resolveMonsterDeathExplosion(*this, *this, *m_pGameplayActorService, explosion, rng);
        spawnObjectBurstVisual(explosion.point, MonsterDeathExplosionObjectId, result.actorDamageType);

        if (result.hitsParty && m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->recordMonsterBlastImpact(
                explosion.actorId, result.partyDamage, result.partyDamageType, !explosion.detonation);
        }

        // The other players of a co-op session, each where they stand.
        const float bodyHeight = partyEyeZ() - partyFootZ();

        for (const GameplayGuestBody &guest : m_guestBodies)
        {
            const std::optional<int> guestDamage = m_pGameplayCombatController != nullptr
                ? monsterDeathExplosionDamageAt(
                    *this,
                    explosion,
                    guest.body.x,
                    guest.body.y,
                    guest.body.footZ,
                    guest.body.footZ + bodyHeight,
                    rng)
                : std::nullopt;

            if (guestDamage)
            {
                m_pGameplayCombatController->setRecordingPlayer(guest.player);
                m_pGameplayCombatController->recordMonsterBlastImpact(
                    explosion.actorId, *guestDamage, result.partyDamageType, !explosion.detonation);
                m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
            }
        }

        for (const MonsterDeathExplosionActorHit &hit : result.actorHits)
        {
            applyMonsterAttackToMapActor(
                hit.actorIndex,
                hit.damage,
                explosion.actorId,
                shieldAttackTierForDamageType(result.actorDamageType, false));
        }
    }
}

void OutdoorWorldRuntime::initialize(
    const MapStatsEntry &map,
    const MonsterTable &monsterTable,
    const MonsterProjectileTable &monsterProjectileTable,
    const ObjectTable &objectTable,
    const SpellTable &spellTable,
    const ItemTable &itemTable,
    Party *pParty,
    OutdoorPartyRuntime *pPartyRuntime,
    const StandardItemEnchantTable &standardItemEnchantTable,
    const SpecialItemEnchantTable &specialItemEnchantTable,
    const ChestTable *pChestTable,
    const std::optional<OutdoorMapData> &outdoorMapData,
    const std::optional<MapDeltaData> &outdoorMapDeltaData,
    const std::optional<OutdoorWeatherProfile> &outdoorWeatherProfile,
    const std::optional<EventRuntimeState> &eventRuntimeState,
    const std::optional<ActorPreviewBillboardSet> &outdoorActorPreviewBillboardSet,
    const std::optional<std::vector<uint8_t>> &outdoorLandMask,
    const std::optional<OutdoorDecorationCollisionSet> &outdoorDecorationCollisionSet,
    const std::optional<OutdoorActorCollisionSet> &outdoorActorCollisionSet,
    const std::optional<OutdoorSpriteObjectCollisionSet> &outdoorSpriteObjectCollisionSet,
    const std::optional<SpriteObjectBillboardSet> &outdoorSpriteObjectBillboardSet,
    GameplayActorService *pGameplayActorService,
    GameplayProjectileService *pGameplayProjectileService,
    GameplayCombatController *pGameplayCombatController,
    GameplayFxService *pGameplayFxService,
    const MergedBolsterMapTable *pMergedBolsterMapTable,
    const MergedBolsterMonsterTable *pMergedBolsterMonsterTable,
    const MapItemSourceData *pItemSourceData
)
{
    m_worldItemSpotter.reset();
    m_mapId = map.id;
    m_map = map;
    gameRulesFor(pParty).monsters.adjustMapEncounters(m_map);
    m_mapName = map.name;
    m_mapTreasureLevel = map.treasureLevel;
    m_gameMinutes = 9.0f * 60.0f;
    m_atmosphereState = buildAtmosphereSourceState(map, outdoorMapData, outdoorMapDeltaData);
    m_outdoorWeatherProfile = outdoorWeatherProfile;
    m_mergedWeatherStateCacheValid = false;
    m_cachedWetnessMinute = -1;
    m_timers.clear();
    m_timerDefinitionsInitialized = false;
    m_resetLegacyTimersOnInitialize = false;
    m_mapActors.clear();
    m_actorBehaviors.reset();
    m_monsterKilledHooksEnabled = false;
    m_pendingMonsterKilledEvents.clear();
    m_pendingDeathExplosions.clear();
    m_mm9FoundPlayerActorIndices.clear();
    m_mm9FoundPlayerEventAttempted.clear();
    m_mm9CivilianActorIndices.clear();
    m_mm9GuardActorIndices.clear();
    m_yellFleeingActorIndices.clear();
    m_spawnPoints.clear();
    m_mapActorCorpseViews.clear();
    m_mapActorRevealedLoot.clear();
    m_activeCorpseView.reset();
    m_actorCorpsePhysicsActorIndices.clear();
    m_pendingAudioEvents.clear();
    m_worldItems.clear();
    m_chests = outdoorMapDeltaData ? outdoorMapDeltaData->chests : std::vector<MapDeltaChest>();
    m_openedChests.assign(outdoorMapDeltaData ? outdoorMapDeltaData->chests.size() : 0, false);
    m_materializedChestViews.assign(m_chests.size(), std::nullopt);
    m_activeChestView.reset();
    m_eventRuntimeState = eventRuntimeState;
    if (m_eventRuntimeState)
    {
        m_eventRuntimeState->mapFileName = map.fileName;
        setActiveHistoryContinent(*m_eventRuntimeState, map.mergedContinentId);
        m_eventRuntimeState->mapWorldId = map.worldId;
    }
    m_pItemTable = &itemTable;
    m_pParty = pParty;
    if (m_pParty != nullptr)
    {
        m_pParty->setGameMinutes(gameMinutes());
        m_pParty->setPersonalShieldRules(&monsterTable.shields().partyRules());
    }
    if (m_eventRuntimeState && m_pParty != nullptr)
    {
        m_pParty->applyGlobalNpcStateTo(*m_eventRuntimeState);
    }
    m_pPartyRuntime = pPartyRuntime;
    m_pStandardItemEnchantTable = &standardItemEnchantTable;
    m_pSpecialItemEnchantTable = &specialItemEnchantTable;
    m_itemSourceData = pItemSourceData != nullptr ? *pItemSourceData : MapItemSourceData{};
    m_searchableLootPropState = {};
    m_pChestTable = pChestTable;
    m_pMonsterTable = &monsterTable;
    m_actorShields.bind(&monsterTable.shields(), &monsterTable);
    m_actorModifiers.bind(&monsterTable.modifiers());
    m_blinkDecorationColliders.clear();
    if (monsterTable.modifiers().hasBlink() && outdoorDecorationCollisionSet)
    {
        m_blinkDecorationColliders = outdoorDecorationCollisionSet->colliders;
    }
    m_decorationClearRules = outdoorDecorationCollisionSet
        ? outdoorDecorationCollisionSet->clearRules : std::vector<DecorationClearRule>{};
    m_hiddenDecorationEntities.clear();
    m_appliedRelationRevision = UINT64_MAX;
    m_landShadeSurfaceRevision = UINT64_MAX;
    m_appliedConditionalHostility.clear();
    m_pMergedBolsterMapTable = pMergedBolsterMapTable;
    m_pMergedBolsterMonsterTable = pMergedBolsterMonsterTable;
    m_pMonsterProjectileTable = &monsterProjectileTable;
    m_pObjectTable = &objectTable;
    m_pOutdoorMapData = outdoorMapData ? const_cast<OutdoorMapData *>(&*outdoorMapData) : nullptr;
    m_usesBModelGround = m_pOutdoorMapData != nullptr && outdoorMapUsesBModelGround(*m_pOutdoorMapData);
    m_pOutdoorMapDeltaData = outdoorMapDeltaData ? const_cast<MapDeltaData *>(&*outdoorMapDeltaData) : nullptr;
    m_enclosedMinimapLinesValid = false;
    m_cachedEnclosedMinimapLines.clear();
    initializeOutdoorModelMechanismsFromMapData();
    initializeOutdoorDestructiblesFromMapData();
    m_outdoorLandMask = outdoorLandMask;
    m_pSpellTable = &spellTable;
    m_pGameplayActorService = pGameplayActorService;
    m_pGameplayProjectileService = pGameplayProjectileService;
    m_pGameplayCombatController = pGameplayCombatController;
    m_pGameplayFxService = pGameplayFxService;
    projectileService().clear();
    if (m_pGameplayCombatController != nullptr)
    {
        m_pGameplayCombatController->clearPendingCombatEvents();
    }
    m_pActorSpriteFrameTable = outdoorActorPreviewBillboardSet ? &outdoorActorPreviewBillboardSet->spriteFrameTable : nullptr;
    m_pProjectileSpriteFrameTable = outdoorSpriteObjectBillboardSet
        ? &outdoorSpriteObjectBillboardSet->spriteFrameTable
        : m_pActorSpriteFrameTable;
    m_pWorldFxSystem = nullptr;
    m_monsterVisualsById.clear();
    m_outdoorFaces.clear();
    m_outdoorFaceGridCells.clear();
    m_outdoorFaceGridMinX = 0.0f;
    m_outdoorFaceGridMinY = 0.0f;
    m_outdoorFaceGridWidth = 0;
    m_outdoorFaceGridHeight = 0;
    m_outdoorMovementController.reset();
    m_outdoorPathMapValid = false;
    m_outdoorLandPathMapValid = false;
    m_outdoorPathfindingEnabled = false;
    m_logOutdoorPathfinding = false;
    m_outdoorPathMapSnapshot.reset();
    m_outdoorLandPathMapSnapshot.reset();
    m_actorPathRuntime.clear();
    m_actorPathRuntimeSeconds = 0.0;
    m_actorSightCache.clear();
    m_actorPathPlansThisStep = 0;
    m_actorUpdateAccumulatorSeconds = 0.0f;
    m_actorHitFeedback.clear();
    bossRuntime() = {};
    m_mm9FoundPlayerAccumulatorSeconds = 0.0f;
    m_immolationTickAccumulatorGameMinutes = 0.0f;
    m_immolationTickSequence = 0;
    m_nextWorldItemId = 1;
    m_armageddonState = {};
    m_timeStopState = {};
    m_arcaneHeldActors.clear();

    materializeMapDeltaWorldItems();
    materializeSemanticWorldItems();
    settleRestingWorldItems();
    applyInitialWeatherProfile();
    refreshAtmosphereState();

    if (outdoorActorPreviewBillboardSet)
    {
        for (const ActorPreviewBillboard &billboard : outdoorActorPreviewBillboardSet->billboards)
        {
            if (billboard.monsterId <= 0)
            {
                continue;
            }

            MonsterVisualState &visualState = m_monsterVisualsById[billboard.monsterId];

            if (visualState.spriteFrameIndex == 0 && billboard.spriteFrameIndex != 0)
            {
                visualState.spriteFrameIndex = billboard.spriteFrameIndex;
            }

            for (size_t actionIndex = 0; actionIndex < visualState.actionSpriteFrameIndices.size(); ++actionIndex)
            {
                if (visualState.actionSpriteFrameIndices[actionIndex] == 0
                    && billboard.actionSpriteFrameIndices[actionIndex] != 0)
                {
                    visualState.actionSpriteFrameIndices[actionIndex] = billboard.actionSpriteFrameIndices[actionIndex];
                }
            }
        }
    }

    rebuildOutdoorFaceGeometryCache();

    if (outdoorMapData)
    {
        // The map's travel edge holds monsters in as it does the party; MAW pulls strays back the same way (OY-176).
        m_outdoorMovementController.emplace(
            *outdoorMapData,
            m_map.outdoorBounds.enabled ? std::optional<MapBounds>(m_map.outdoorBounds) : std::nullopt,
            outdoorLandMask,
            outdoorDecorationCollisionSet,
            outdoorActorCollisionSet,
            outdoorSpriteObjectCollisionSet);
        syncOutdoorFaceGeometryAttributesFromMapDelta();
        resyncOutdoorModelMechanismGeometry();
    }
    m_nextActorId = 0;
    projectileService().clear();

    if (outdoorMapDeltaData)
    {
        const GameplayBolsterRuntimeContext bolsterContext{
            .pMap = &m_map,
            .pMonsterTable = m_pMonsterTable,
            .pBolsterMapTable = m_pMergedBolsterMapTable,
            .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
            .pParty = m_pParty,
            .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
            .playerCount = m_monsterHealthPlayerCount,
        };
        std::vector<float> mapActorAttackAnimationSeconds(outdoorMapDeltaData->actors.size(), 0.3f);

        if (outdoorActorPreviewBillboardSet)
        {
            for (const ActorPreviewBillboard &billboard : outdoorActorPreviewBillboardSet->billboards)
            {
                if (billboard.source != ActorPreviewSource::Companion
                    || billboard.runtimeActorIndex >= mapActorAttackAnimationSeconds.size())
                {
                    continue;
                }

                uint16_t attackFrameIndex =
                    billboard.actionSpriteFrameIndices[static_cast<size_t>(ActorAnimation::AttackMelee)];

                if (attackFrameIndex == 0)
                {
                    attackFrameIndex =
                        billboard.actionSpriteFrameIndices[static_cast<size_t>(ActorAnimation::AttackRanged)];
                }

                if (attackFrameIndex == 0)
                {
                    continue;
                }

                const SpriteFrameEntry *pAttackFrame =
                    outdoorActorPreviewBillboardSet->spriteFrameTable.getFrame(attackFrameIndex, 0);

                if (pAttackFrame == nullptr || pAttackFrame->animationLengthTicks <= 0)
                {
                    continue;
                }

                mapActorAttackAnimationSeconds[billboard.runtimeActorIndex] =
                    static_cast<float>(pAttackFrame->animationLengthTicks) / TicksPerSecond;
            }
        }

        m_mapActors.reserve(outdoorMapDeltaData->actors.size());
        m_mapActorCorpseViews.assign(outdoorMapDeltaData->actors.size(), std::nullopt);
        m_mapActorRevealedLoot.clear();
        m_corpseLootPending = true;

        for (size_t actorIndex = 0; actorIndex < outdoorMapDeltaData->actors.size(); ++actorIndex)
        {
            MapActorState actorState = buildMapActorState(
                monsterTable,
                &spellTable,
                outdoorMapDeltaData->actors[actorIndex],
                static_cast<uint32_t>(actorIndex),
                m_pOutdoorMapData,
                mapActorAttackAnimationSeconds[actorIndex],
                bolsterContext,
                m_actorNpcNames);
            const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(actorState.monsterId);

            if (outdoorActorPreviewBillboardSet)
            {
                for (const ActorPreviewBillboard &billboard : outdoorActorPreviewBillboardSet->billboards)
                {
                    if (billboard.source != ActorPreviewSource::Companion
                        || billboard.runtimeActorIndex != actorIndex)
                    {
                        continue;
                    }

                    actorState.spriteFrameIndex = billboard.spriteFrameIndex;
                    actorState.actionSpriteFrameIndices = billboard.actionSpriteFrameIndices;
                    actorState.useStaticSpriteFrame = billboard.useStaticFrame;
                    break;
                }
            }

            m_mapActors.push_back(std::move(actorState));

            if (m_mapActors.back().mm9RudeId > 0)
            {
                m_mm9FoundPlayerActorIndices.push_back(actorIndex);
                m_mm9FoundPlayerEventAttempted.push_back(false);
            }
            if (m_mapActors.back().mm9Civilian)
            {
                m_mm9CivilianActorIndices.push_back(actorIndex);
            }
            if (m_mapActors.back().mm9Guard)
            {
                m_mm9GuardActorIndices.push_back(actorIndex);
            }
        }

        for (MapActorState &actor : m_mapActors)
        {
            const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(actor.monsterId);

            if (pStats != nullptr)
            {
                applyOeOutdoorActorFloorCorrection(actor, *pStats);
            }

            if (m_outdoorMovementController)
            {
                const float collisionRadius = actorCollisionRadius(actor, pStats);
                actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
                    actor.preciseX,
                    actor.preciseY,
                    actor.preciseZ + GroundSnapHeight,
                    collisionRadius);
                actor.movementStateInitialized = true;
                actor.movementState.verticalVelocity = actor.velocityZ;
                syncActorFromMovementState(actor);
            }
        }

        m_nextActorId = static_cast<uint32_t>(m_mapActors.size());
    }

    m_sessionChestSeed = m_visitSeed ? *m_visitSeed : drawVisitSeed();
    initializeMm9Barrels();
    if (!m_itemSourceData.lootContainers.empty())
    {
        const uint32_t maximumContainerId = std::max_element(
            m_itemSourceData.lootContainers.begin(),
            m_itemSourceData.lootContainers.end(),
            [](const MapLootContainerSource &left, const MapLootContainerSource &right)
            {
                return left.containerId < right.containerId;
            })->containerId;
        m_chests.resize(std::max(m_chests.size(), static_cast<size_t>(maximumContainerId) + 1));
        for (const MapLootContainerSource &source : m_itemSourceData.lootContainers)
        {
            m_chests[source.containerId] = buildLootContainerChest(
                source,
                m_mapTreasureLevel,
                m_mapId,
                m_sessionChestSeed,
                m_pItemTable,
                m_pChestTable);
        }
        m_openedChests.assign(m_chests.size(), false);
        m_materializedChestViews.assign(m_chests.size(), std::nullopt);
    }

    if (outdoorMapData)
    {
        m_spawnPoints.reserve(outdoorMapData->spawns.size());

        for (const OutdoorSpawn &spawn : outdoorMapData->spawns)
        {
            m_spawnPoints.push_back(buildSpawnPointState(map, monsterTable, spawn));
        }

        if (shouldMaterializeEncounterSpawnsOnInitialize(outdoorMapDeltaData))
        {
            for (size_t spawnIndex = 0; spawnIndex < m_spawnPoints.size(); ++spawnIndex)
            {
                const SpawnPointState &spawn = m_spawnPoints[spawnIndex];

                if (spawn.typeId == 2)
                {
                    materializeTreasureSpawnFromSpawnPoint(spawnIndex);
                    continue;
                }

                if (spawn.typeId != 3 || spawn.encounterSlot <= 0)
                {
                    continue;
                }

                const uint32_t resolvedCount = resolveEncounterSpawnCount(
                    m_map,
                    spawn.encounterSlot,
                    0,
                    m_sessionChestSeed,
                    static_cast<uint32_t>(spawnIndex));

                spawnEncounterFromResolvedData(
                    spawn.encounterSlot,
                    spawn.fixedTier,
                    resolvedCount,
                    static_cast<float>(spawn.x),
                    static_cast<float>(spawn.y),
                    static_cast<float>(spawn.z),
                    spawn.radius,
                    spawn.attributes,
                    spawn.group,
                    0,
                    true,
                    spawnIndex,
                    false);
            }
        }
    }

    applyEventRuntimeState(true);

    if (m_pParty && m_pParty->doomfall().density && shouldMaterializeEncounterSpawnsOnInitialize(outdoorMapDeltaData))
    {
        growDoomfallPacks();
    }

    // The ruleset places the map's monsters once its spawn points have filled it, so the bosses count them too.
    if (outdoorMapDeltaData)
    {
        placeRulesetMapMonsters();
    }

    applyOutdoorDestructibleStates(false);
    groundMm9LoadedPlacements(true, true);
    updateLandShade();
}

void OutdoorWorldRuntime::setWorldFxSystem(WorldFxSystem *pWorldFxSystem)
{
    m_pWorldFxSystem = pWorldFxSystem;
}

bool OutdoorWorldRuntime::resolveWorldItemVisual(
    uint32_t itemId,
    uint16_t &objectDescriptionId,
    uint16_t &objectSpriteId,
    uint16_t &objectSpriteFrameIndex,
    uint16_t &objectFlags,
    uint16_t &radius,
    uint16_t &height,
    std::string &objectName,
    std::string &objectSpriteName) const
{
    if (m_pItemTable == nullptr || m_pObjectTable == nullptr || itemId == 0)
    {
        return false;
    }

    const ItemDefinition *pItemDefinition = m_pItemTable->get(itemId);

    if (pItemDefinition == nullptr || pItemDefinition->spriteIndex == 0)
    {
        return false;
    }

    const std::optional<uint16_t> descriptionId =
        m_pObjectTable->findDescriptionIdByObjectId(static_cast<int16_t>(pItemDefinition->spriteIndex));

    if (!descriptionId)
    {
        return false;
    }

    const ObjectEntry *pObjectEntry = m_pObjectTable->get(*descriptionId);

    if (pObjectEntry == nullptr || (pObjectEntry->flags & ObjectDescNoSprite) != 0 || pObjectEntry->spriteId == 0)
    {
        return false;
    }

    objectDescriptionId = *descriptionId;
    objectSpriteId = pObjectEntry->spriteId;
    objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        pObjectEntry->spriteId,
        pObjectEntry->spriteName);
    objectFlags = pObjectEntry->flags;
    radius = static_cast<uint16_t>(std::max<int16_t>(0, pObjectEntry->radius));
    height = static_cast<uint16_t>(std::max<int16_t>(0, pObjectEntry->height));
    objectName = pObjectEntry->internalName;
    objectSpriteName = pObjectEntry->spriteName;
    return true;
}

bool OutdoorWorldRuntime::materializeTreasureSpawnFromSpawnPoint(size_t spawnPointIndex)
{
    if (spawnPointIndex >= m_spawnPoints.size()
        || m_pItemTable == nullptr
        || m_pObjectTable == nullptr
        || m_pStandardItemEnchantTable == nullptr
        || m_pSpecialItemEnchantTable == nullptr)
    {
        return false;
    }

    const SpawnPointState &spawn = m_spawnPoints[spawnPointIndex];

    if (spawn.typeId != 2)
    {
        return false;
    }

    const auto canMaterializeAsWorldItem =
        [this](const ItemDefinition &entry)
        {
            uint16_t objectDescriptionId = 0;
            uint16_t objectSpriteId = 0;
            uint16_t objectSpriteFrameIndex = 0;
            uint16_t objectFlags = 0;
            uint16_t radius = 0;
            uint16_t height = 0;
            std::string objectName;
            std::string objectSpriteName;
            return resolveWorldItemVisual(
                entry.itemId,
                objectDescriptionId,
                objectSpriteId,
                objectSpriteFrameIndex,
                objectFlags,
                radius,
                height,
                objectName,
                objectSpriteName);
        };

    const std::optional<GameplayTreasureSpawnResult> treasure =
        generateTreasureSpawnItem(
            spawn.index,
            m_mapTreasureLevel,
            m_sessionChestSeed,
            m_mapId,
            static_cast<uint32_t>(spawnPointIndex),
            *m_pItemTable,
            *m_pStandardItemEnchantTable,
            *m_pSpecialItemEnchantTable,
            m_pParty,
            m_map.worldId,
            canMaterializeAsWorldItem);

    if (!treasure || treasure->item.objectDescriptionId == 0)
    {
        return false;
    }

    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t objectFlags = 0;
    uint16_t radius = 0;
    uint16_t height = 0;
    std::string objectName;
    std::string objectSpriteName;

    if (!resolveWorldItemVisual(
            treasure->item.objectDescriptionId,
            objectDescriptionId,
            objectSpriteId,
            objectSpriteFrameIndex,
            objectFlags,
            radius,
            height,
            objectName,
            objectSpriteName))
    {
        return false;
    }

    float worldZ = static_cast<float>(spawn.z);

    if (m_pOutdoorMapData != nullptr)
    {
        worldZ = worldItemFloorHeight(
            *m_pOutdoorMapData,
            static_cast<float>(spawn.x),
            static_cast<float>(spawn.y),
            worldZ);
    }

    WorldItemState worldItem = {};
    worldItem.worldItemId = m_nextWorldItemId++;
    worldItem.item = treasure->item;
    worldItem.goldAmount = treasure->goldAmount;
    worldItem.isGold = treasure->isGold;
    worldItem.objectDescriptionId = objectDescriptionId;
    worldItem.objectSpriteId = objectSpriteId;
    worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
    worldItem.objectFlags = objectFlags;
    worldItem.radius = radius;
    worldItem.height = height;
    worldItem.attributes = spawn.attributes;
    worldItem.objectName = objectName;
    worldItem.objectSpriteName = objectSpriteName;
    worldItem.x = static_cast<float>(spawn.x);
    worldItem.y = static_cast<float>(spawn.y);
    worldItem.z = worldZ;
    worldItem.initialX = worldItem.x;
    worldItem.initialY = worldItem.y;
    worldItem.initialZ = worldItem.z;
    m_worldItems.push_back(std::move(worldItem));
    return true;
}

void OutdoorWorldRuntime::materializeMapDeltaWorldItems()
{
    if (m_pOutdoorMapDeltaData == nullptr || m_pItemTable == nullptr || m_pObjectTable == nullptr)
    {
        return;
    }

    std::mt19937 rng(std::random_device{}());

    for (const MapDeltaSpriteObject &spriteObject : m_pOutdoorMapDeltaData->spriteObjects)
    {
        if (!hasContainingItemPayload(spriteObject.rawContainingItem))
        {
            continue;
        }

        const ObjectEntry *pObjectEntry = m_pObjectTable->get(spriteObject.objectDescriptionId);

        if (pObjectEntry == nullptr || (pObjectEntry->flags & ObjectDescUnpickable) != 0)
        {
            continue;
        }

        int32_t rawItemId = 0;
        int32_t rawGoldAmount = 0;

        if (!readInt32FromBytes(spriteObject.rawContainingItem, 0x00, rawItemId)
            || !readInt32FromBytes(spriteObject.rawContainingItem, 0x0c, rawGoldAmount)
            || rawItemId <= 0)
        {
            continue;
        }

        rawItemId = int32_t(gameRulesFor(m_pParty).items.placedItemId(uint32_t(rawItemId), rng));
        uint16_t objectDescriptionId = 0;
        uint16_t objectSpriteId = 0;
        uint16_t objectSpriteFrameIndex = 0;
        uint16_t objectFlags = 0;
        uint16_t radius = 0;
        uint16_t height = 0;
        std::string objectName;
        std::string objectSpriteName;

        if (!resolveWorldItemVisual(
                static_cast<uint32_t>(rawItemId),
                objectDescriptionId,
                objectSpriteId,
                objectSpriteFrameIndex,
                objectFlags,
                radius,
                height,
                objectName,
                objectSpriteName))
        {
            continue;
        }

        const ItemDefinition *pItemDefinition = m_pItemTable->get(static_cast<uint32_t>(rawItemId));

        if (pItemDefinition == nullptr)
        {
            continue;
        }

        WorldItemState worldItem = {};
        worldItem.worldItemId = m_nextWorldItemId++;
        worldItem.item.objectDescriptionId = static_cast<uint32_t>(rawItemId);
        worldItem.item.quantity = 1;
        worldItem.item.width = pItemDefinition->inventoryWidth;
        worldItem.item.height = pItemDefinition->inventoryHeight;
        ItemGenerator::assignPlacedPotionPower(worldItem.item, *m_pItemTable, rng);
        ItemGenerator::assignSpecialItemEnchants(worldItem.item, *pItemDefinition);
        worldItem.goldAmount = pItemDefinition->isGold() ? static_cast<uint32_t>(std::max(0, rawGoldAmount)) : 0;
        worldItem.isGold = worldItem.goldAmount > 0;
        worldItem.objectDescriptionId = objectDescriptionId;
        worldItem.objectSpriteId = objectSpriteId;
        worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
        worldItem.objectFlags = objectFlags;
        worldItem.radius = radius;
        worldItem.height = height;
        worldItem.soundId = spriteObject.soundId;
        worldItem.attributes = spriteObject.attributes;
        worldItem.sectorId = spriteObject.sectorId;
        worldItem.objectName = objectName;
        worldItem.objectSpriteName = objectSpriteName;
        worldItem.x = static_cast<float>(spriteObject.x);
        worldItem.y = static_cast<float>(spriteObject.y);
        worldItem.z = static_cast<float>(spriteObject.z);
        worldItem.velocityX = static_cast<float>(spriteObject.velocityX);
        worldItem.velocityY = static_cast<float>(spriteObject.velocityY);
        worldItem.velocityZ = static_cast<float>(spriteObject.velocityZ);
        worldItem.initialX = static_cast<float>(spriteObject.initialX);
        worldItem.initialY = static_cast<float>(spriteObject.initialY);
        worldItem.initialZ = static_cast<float>(spriteObject.initialZ);
        worldItem.timeSinceCreatedTicks = uint32_t(spriteObject.timeSinceCreated) * 8;
        worldItem.lifetimeTicks = spriteObject.temporaryLifetime > 0
            ? uint32_t(spriteObject.temporaryLifetime) * 8
            : 0;
        m_worldItems.push_back(std::move(worldItem));
    }
}

void OutdoorWorldRuntime::settleRestingWorldItems()
{
    if (m_pOutdoorMapData == nullptr)
    {
        return;
    }

    std::vector<size_t> candidateFaceIndices;

    for (WorldItemState &worldItem : m_worldItems)
    {
        if (worldItem.isExpired
            || (worldItem.objectFlags & ObjectDescNoGravity) != 0
            || worldItem.velocityX != 0.0f
            || worldItem.velocityY != 0.0f
            || worldItem.velocityZ != 0.0f)
        {
            continue;
        }

        // The floor the fall step would land the item on (stepWorldItem).
        std::optional<float> floorZ;

        if (m_usesBModelGround)
        {
            const std::optional<float> supportFloorHeight = sampleBModelWorldItemFloorHeight(
                worldItem.x,
                worldItem.y,
                worldItem.z + WorldItemGroundClearance,
                candidateFaceIndices);

            if (supportFloorHeight)
            {
                floorZ = *supportFloorHeight + WorldItemGroundClearance;
            }
        }
        else
        {
            const float terrainFloorZ =
                sampleOutdoorRenderedTerrainHeight(*m_pOutdoorMapData, worldItem.x, worldItem.y)
                + WorldItemGroundClearance;
            const float supportFloorZ =
                sampleOutdoorSupportFloorHeight(*m_pOutdoorMapData, worldItem.x, worldItem.y, worldItem.z)
                + WorldItemGroundClearance;
            floorZ = supportFloorZ <= worldItem.z ? std::max(terrainFloorZ, supportFloorZ) : terrainFloorZ;
        }

        if (floorZ && worldItem.z > *floorZ)
        {
            worldItem.z = *floorZ;
        }
    }
}

void OutdoorWorldRuntime::materializeSemanticWorldItems()
{
    if (m_pItemTable == nullptr || m_pObjectTable == nullptr)
    {
        return;
    }

    for (const MapWorldItemSource &source : m_itemSourceData.worldItems)
    {
        if (m_pOutdoorMapDeltaData != nullptr
            && std::find(
                   m_pOutdoorMapDeltaData->takenWorldItems.begin(),
                   m_pOutdoorMapDeltaData->takenWorldItems.end(),
                   source.sourceId) != m_pOutdoorMapDeltaData->takenWorldItems.end())
        {
            continue;
        }

        uint32_t visualItemId = source.itemId;
        if (visualItemId == 0 && !source.randomItemPool.empty())
        {
            std::mt19937 rng(searchableLootPropSeed(m_sessionChestSeed, source.sourceId));
            visualItemId = source.randomItemPool[
                std::uniform_int_distribution<size_t>(0, source.randomItemPool.size() - 1)(rng)];
        }
        if (visualItemId == 0)
        {
            continue;
        }

        uint16_t objectDescriptionId = 0;
        uint16_t objectSpriteId = 0;
        uint16_t objectSpriteFrameIndex = 0;
        uint16_t objectFlags = 0;
        uint16_t radius = 0;
        uint16_t height = 0;
        std::string objectName;
        std::string objectSpriteName;
        if (!resolveWorldItemVisual(
                visualItemId,
                objectDescriptionId,
                objectSpriteId,
                objectSpriteFrameIndex,
                objectFlags,
                radius,
                height,
                objectName,
                objectSpriteName))
        {
            continue;
        }

        WorldItemState worldItem = {};
        worldItem.worldItemId = m_nextWorldItemId++;
        worldItem.item = ItemGenerator::makeInventoryItem(
            visualItemId,
            *m_pItemTable,
            ItemGenerationMode::Generic);
        worldItem.objectDescriptionId = objectDescriptionId;
        worldItem.objectSpriteId = objectSpriteId;
        worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
        worldItem.objectFlags = objectFlags;
        worldItem.radius = radius;
        worldItem.height = height;
        worldItem.objectName = objectName;
        worldItem.objectSpriteName = objectSpriteName;
        worldItem.x = static_cast<float>(source.position.x);
        worldItem.y = static_cast<float>(source.position.y);
        worldItem.z = static_cast<float>(source.position.z);
        worldItem.initialX = worldItem.x;
        worldItem.initialY = worldItem.y;
        worldItem.initialZ = worldItem.z;
        worldItem.semanticSourceId = source.sourceId;
        worldItem.semanticPlacedPickup = true;
        if (source.poseDegrees)
        {
            constexpr float DegreesToRadians = 3.14159265358979f / 180.0f;
            worldItem.semanticPose = WorldItemPose{(*source.poseDegrees)[0] * DegreesToRadians,
                (*source.poseDegrees)[1] * DegreesToRadians, (*source.poseDegrees)[2] * DegreesToRadians};
        }
        m_worldItems.push_back(std::move(worldItem));
    }

    size_t bagObjectDescriptionId = m_pObjectTable->entries().size();
    for (size_t objectIndex = 0; objectIndex < m_pObjectTable->entries().size(); ++objectIndex)
    {
        if (toLowerCopy(m_pObjectTable->entries()[objectIndex].internalName) == "mm9 treasure bag")
        {
            bagObjectDescriptionId = objectIndex;
            break;
        }
    }
    if (bagObjectDescriptionId >= m_pObjectTable->entries().size()
        || bagObjectDescriptionId > std::numeric_limits<uint16_t>::max())
    {
        return;
    }

    const ObjectEntry &bagObject = m_pObjectTable->entries()[bagObjectDescriptionId];
    for (const MapLootContainerSource &source : m_itemSourceData.lootContainers)
    {
        if (source.kind != LootContainerKind::TreasureBag)
        {
            continue;
        }

        WorldItemState worldItem = {};
        worldItem.worldItemId = m_nextWorldItemId++;
        worldItem.objectDescriptionId = static_cast<uint16_t>(bagObjectDescriptionId);
        worldItem.objectSpriteId = static_cast<uint16_t>(bagObject.objectId);
        worldItem.objectSpriteFrameIndex = bagObject.spriteId;
        worldItem.objectFlags = bagObject.flags;
        worldItem.radius = static_cast<uint16_t>(std::max<int16_t>(1, bagObject.radius));
        worldItem.height = static_cast<uint16_t>(std::max<int16_t>(1, bagObject.height));
        worldItem.objectName = source.sourceName;
        worldItem.objectSpriteName = bagObject.spriteName;
        worldItem.x = static_cast<float>(source.position.x);
        worldItem.y = static_cast<float>(source.position.y);
        worldItem.z = static_cast<float>(source.position.z);
        worldItem.initialX = worldItem.x;
        worldItem.initialY = worldItem.y;
        worldItem.initialZ = worldItem.z;
        worldItem.semanticSourceId = source.sourceId;
        worldItem.semanticLootContainerId = source.containerId;
        worldItem.semanticLootContainer = true;
        m_worldItems.push_back(std::move(worldItem));
    }
}

bool OutdoorWorldRuntime::groundMm9WorldItemPlacement(WorldItemState &worldItem) const
{
    if (toLowerCopy(m_map.worldId) != "mm9"
        || m_pOutdoorMapData == nullptr
        || (!worldItem.semanticPlacedPickup && !worldItem.semanticLootContainer))
    {
        return false;
    }

    const OutdoorSupportFloorSample support = sampleOutdoorSupportFloor(
        *m_pOutdoorMapData,
        worldItem.x,
        worldItem.y,
        worldItem.z,
        5.0f,
        std::max(5.0f, static_cast<float>(worldItem.radius)));

    if (!support.hasFloor)
    {
        return false;
    }

    worldItem.z = support.height + WorldItemGroundClearance;
    worldItem.initialZ = worldItem.z;
    worldItem.velocityZ = 0.0f;
    return true;
}

bool OutdoorWorldRuntime::groundMm9ActorPlacement(MapActorState &actor)
{
    if (toLowerCopy(m_map.worldId) != "mm9"
        || actor.canFly
        || !m_outdoorMovementController)
    {
        return false;
    }

    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const float collisionRadius = actorCollisionRadius(actor, pStats);
    actor.velocityZ = 0.0f;
    actor.movementState = m_outdoorMovementController->initializeActorStateForBody(
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ + GroundSnapHeight,
        collisionRadius);
    actor.movementStateInitialized = true;
    syncActorFromMovementState(actor);
    return true;
}

void OutdoorWorldRuntime::groundMm9LoadedPlacements(bool updateActorHomes, bool includeRuntimeActors)
{
    if (toLowerCopy(m_map.worldId) != "mm9" || m_pOutdoorMapData == nullptr)
    {
        return;
    }

    for (WorldItemState &worldItem : m_worldItems)
    {
        groundMm9WorldItemPlacement(worldItem);
    }

    if (!m_outdoorMovementController)
    {
        return;
    }

    for (MapActorState &actor : m_mapActors)
    {
        if (actor.canFly || (!includeRuntimeActors && actor.spawnedAtRuntime))
        {
            continue;
        }

        groundMm9ActorPlacement(actor);

        if (updateActorHomes)
        {
            actor.homeZ = actor.z;
            actor.homePreciseZ = actor.preciseZ;
        }
    }
}

bool OutdoorWorldRuntime::spawnWorldItem(
    const InventoryItem &item,
    float sourceX,
    float sourceY,
    float sourceZ,
    float yawRadians)
{
    if (item.objectDescriptionId == 0)
    {
        return false;
    }

    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t objectFlags = 0;
    uint16_t radius = 0;
    uint16_t height = 0;
    uint32_t lifetimeTicks = 0;
    std::string objectName;
    std::string objectSpriteName;

    if (!resolveWorldItemVisual(
            item.objectDescriptionId,
            objectDescriptionId,
            objectSpriteId,
            objectSpriteFrameIndex,
            objectFlags,
            radius,
            height,
            objectName,
            objectSpriteName))
    {
        return false;
    }

    const float directionX = std::cos(yawRadians);
    const float directionY = std::sin(yawRadians);
    const float horizontalSpeed = WorldItemThrowSpeed * std::cos(WorldItemThrowPitchRadians);
    const float verticalSpeed = WorldItemThrowSpeed * std::sin(WorldItemThrowPitchRadians);

    WorldItemState worldItem = {};
    worldItem.worldItemId = m_nextWorldItemId++;
    worldItem.item = item;
    worldItem.objectDescriptionId = objectDescriptionId;
    worldItem.objectSpriteId = objectSpriteId;
    worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
    worldItem.objectFlags = objectFlags;
    worldItem.radius = radius;
    worldItem.height = height;
    worldItem.objectName = objectName;
    worldItem.objectSpriteName = objectSpriteName;
    worldItem.attributes = SpriteAttrDroppedByPlayer;
    worldItem.x = sourceX;
    worldItem.y = sourceY;
    worldItem.z = sourceZ;
    worldItem.velocityX = directionX * horizontalSpeed;
    worldItem.velocityY = directionY * horizontalSpeed;
    worldItem.velocityZ = verticalSpeed;
    worldItem.initialX = sourceX;
    worldItem.initialY = sourceY;
    worldItem.initialZ = sourceZ;
    worldItem.spawnedByPlayer = true;
    m_worldItems.push_back(std::move(worldItem));
    return true;
}

void OutdoorWorldRuntime::spawnMonsterDeathDropsForActor(size_t actorIndex, const MapActorState &actor)
{
    if (m_pMonsterTable == nullptr || m_pItemTable == nullptr)
    {
        return;
    }

    if (m_pGameplayActorService != nullptr
        && m_pGameplayActorService->isPartyControlledActor(gameplayActorControlModeFromOutdoor(actor.controlMode)))
    {
        return;
    }

    const std::vector<MonsterTable::MonsterDeathDropEntry> &drops =
        m_pMonsterTable->deathDropsForMonsterId(actor.monsterId);

    const bool leaveCorpse = actorShouldLeaveCorpse(m_pMonsterTable, actor);
    const float dropX = actor.preciseX;
    const float dropY = actor.preciseY;
    const float dropZ = actor.preciseZ + 16.0f;

    if (actor.specialItemId != 0
        && gameplayDebugTraceItemLooksQuestRelevant(actor.specialItemId, m_pItemTable))
    {
        GAMEPLAY_DEBUG_TRACE(
            "actor_quest_item_death scene_kind=outdoor map=\"" + mapName() + "\""
            + " actor_index=" + std::to_string(actorIndex)
            + " actor_id=" + std::to_string(actor.actorId)
            + " monster_id=" + std::to_string(actor.monsterId)
            + " name=\"" + actor.displayName + "\""
            + " delivery=" + std::string(leaveCorpse ? "corpse" : "world_item")
            + " pos=(" + std::to_string(actor.preciseX)
            + "," + std::to_string(actor.preciseY)
            + "," + std::to_string(actor.preciseZ) + ")"
            + " item_id=" + std::to_string(actor.specialItemId)
            + gameplayDebugTraceItemSummary(actor.specialItemId, m_pItemTable));
    }

    // Without a corpse, what the rules add to the loot (MAW's crafting drops) lands on the ground or with the party
    // (in its pouch, as a pickup), from the rolls the corpse would have made.
    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (!leaveCorpse && actor.proceduralDeathLoot && pStats != nullptr)
    {
        const LootWithoutCorpse loot = gameRulesFor(m_pParty).monsters.lootWithoutCorpse(CorpseLootContext{
            .pStats = pStats,
            .pMonsterTable = m_pMonsterTable,
            .pFacts = &actor.rulesetFacts,
            .bolsterRewardMultiplier = actor.bolsterRewardMultiplier,
            .pMap = &m_map,
            .visitSeed = m_sessionChestSeed,
            .actorIndex = uint32_t(actorIndex),
            .pParty = m_pParty,
            .uniqueNameId = actor.uniqueNameId,
        });

        for (size_t itemIndex = 0; itemIndex < loot.items.size(); ++itemIndex)
        {
            const InventoryItem item = corpseExtraInventoryItem(loot.items[itemIndex], *m_pItemTable);

            if (!loot.toParty || m_pParty == nullptr || !storePickedUpItem(*m_pParty, item, m_pItemTable))
            {
                spawnMonsterDeathDropWorldItem(item, dropX, dropY, dropZ,
                    m_sessionChestSeed ^ actor.actorId * 2654435761u ^ uint32_t(itemIndex * 40503u));
            }
        }
    }

    if (drops.empty())
    {
        if (leaveCorpse || actor.specialItemId == 0)
        {
            return;
        }
    }

    const uint32_t timeSeed = static_cast<uint32_t>(std::lround(m_gameMinutes * TicksPerSecond));

    if (!leaveCorpse && actor.specialItemId != 0)
    {
        const uint32_t seed =
            m_sessionChestSeed ^ actor.actorId * 2654435761u ^ actor.specialItemId * 3266489917u ^ timeSeed;
        InventoryItem item =
            ItemGenerator::makeInventoryItem(actor.specialItemId, *m_pItemTable, ItemGenerationMode::Generic);
        std::mt19937 potionRng(seed);
        ItemGenerator::assignMonsterPotionPower(item, *m_pItemTable, potionRng);
        spawnMonsterDeathDropWorldItem(
            item,
            dropX,
            dropY,
            dropZ,
            seed);
    }

    for (size_t dropIndex = 0; dropIndex < drops.size(); ++dropIndex)
    {
        const MonsterTable::MonsterDeathDropEntry &drop = drops[dropIndex];
        const uint32_t seed =
            m_sessionChestSeed
            ^ actor.actorId * 2654435761u
            ^ static_cast<uint32_t>(std::max<int>(0, actor.monsterId) * 2246822519u)
            ^ drop.itemId * 3266489917u
            ^ static_cast<uint32_t>((dropIndex + 1u) * 668265263u)
            ^ timeSeed;
        std::mt19937 rng(seed);

        const ItemDefinition *pDropDefinition = m_pItemTable->get(drop.itemId);

        if (std::uniform_int_distribution<int>(0, 99)(rng) >= drop.chancePercent
            || (pDropDefinition != nullptr && !gameRulesFor(m_pParty).monsters.keepsDeathDrop(*pDropDefinition, rng)))
        {
            continue;
        }

        if (gameplayDebugTraceItemLooksQuestRelevant(drop.itemId, m_pItemTable))
        {
            GAMEPLAY_DEBUG_TRACE(
                "actor_quest_item_death scene_kind=outdoor map=\"" + mapName() + "\""
                + " actor_index=" + std::to_string(actorIndex)
                + " actor_id=" + std::to_string(actor.actorId)
                + " monster_id=" + std::to_string(actor.monsterId)
                + " name=\"" + actor.displayName + "\""
                + " delivery=world_item death_drop_index=" + std::to_string(dropIndex)
                + " pos=(" + std::to_string(actor.preciseX)
                + "," + std::to_string(actor.preciseY)
                + "," + std::to_string(actor.preciseZ) + ")"
                + " item_id=" + std::to_string(drop.itemId)
                + gameplayDebugTraceItemSummary(drop.itemId, m_pItemTable));
        }

        InventoryItem item =
            ItemGenerator::makeInventoryItem(drop.itemId, *m_pItemTable, ItemGenerationMode::Generic);
        ItemGenerator::assignMonsterPotionPower(item, *m_pItemTable, rng);
        spawnMonsterDeathDropWorldItem(
            item,
            dropX,
            dropY,
            dropZ,
            seed ^ 0x9e3779b9u);
    }
}

bool OutdoorWorldRuntime::spawnMonsterDeathDropWorldItem(
    const InventoryItem &item,
    float x,
    float y,
    float z,
    uint32_t seed)
{
    if (item.objectDescriptionId == 0)
    {
        return false;
    }

    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t objectFlags = 0;
    uint16_t radius = 0;
    uint16_t height = 0;
    uint32_t lifetimeTicks = 0;
    std::string objectName;
    std::string objectSpriteName;

    if (!resolveWorldItemVisual(
            item.objectDescriptionId,
            objectDescriptionId,
            objectSpriteId,
            objectSpriteFrameIndex,
            objectFlags,
            radius,
            height,
            objectName,
            objectSpriteName))
    {
        return false;
    }

    std::mt19937 rng(seed);
    const float angleRadians = std::uniform_real_distribution<float>(0.0f, Pi * 2.0f)(rng);
    const float speed = static_cast<float>(
        std::uniform_int_distribution<int>(MonsterDeathDropMinThrowSpeed, MonsterDeathDropMaxThrowSpeed)(rng));
    const float horizontalSpeed = speed * std::cos(WorldItemThrowPitchRadians);
    const float verticalSpeed = speed * std::sin(WorldItemThrowPitchRadians);

    WorldItemState worldItem = {};
    worldItem.worldItemId = m_nextWorldItemId++;
    worldItem.item = item;
    worldItem.objectDescriptionId = objectDescriptionId;
    worldItem.objectSpriteId = objectSpriteId;
    worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
    worldItem.objectFlags = objectFlags;
    worldItem.radius = radius;
    worldItem.height = height;
    worldItem.objectName = objectName;
    worldItem.objectSpriteName = objectSpriteName;
    worldItem.x = x;
    worldItem.y = y;
    worldItem.z = z;
    worldItem.velocityX = std::cos(angleRadians) * horizontalSpeed;
    worldItem.velocityY = std::sin(angleRadians) * horizontalSpeed;
    worldItem.velocityZ = verticalSpeed;
    worldItem.initialX = x;
    worldItem.initialY = y;
    worldItem.initialZ = z;
    worldItem.lifetimeTicks = lifetimeTicks;
    m_worldItems.push_back(std::move(worldItem));

    if (gameplayDebugTraceItemLooksQuestRelevant(item.objectDescriptionId, m_pItemTable))
    {
        GAMEPLAY_DEBUG_TRACE(
            "world_item_spawned source=monster_death scene_kind=outdoor map=\"" + mapName() + "\""
            + " world_item_index=" + std::to_string(m_worldItems.size() - 1)
            + " item_id=" + std::to_string(item.objectDescriptionId)
            + gameplayDebugTraceItemSummary(item.objectDescriptionId, m_pItemTable)
            + " pos=(" + std::to_string(x)
            + "," + std::to_string(y)
            + "," + std::to_string(z) + ")");
    }

    return true;
}

bool OutdoorWorldRuntime::spawnPartyFireSpikeTrap(
    uint32_t casterMemberIndex,
    uint32_t spellId,
    uint32_t skillLevel,
    uint32_t skillMastery,
    float x,
    float y,
    float z)
{
    if (m_pSpellTable == nullptr || m_pObjectTable == nullptr || m_pParty == nullptr)
    {
        return false;
    }

    // A guest's game trying a cast it then asks the host for: the map is the host's to change, and the try leaves
    // its copy as it is.
    if (m_replicaDryRun)
    {
        return true;
    }

    const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(spellId));

    if (pSpellEntry == nullptr
        || (spellIdFromValue(spellId) != SpellId::FireSpike && spellIdFromValue(spellId) != SpellId::ArcaneWardingRune))
    {
        return false;
    }

    ResolvedProjectileDefinition definition = {};

    if (!resolveSpellDefinition(*pSpellEntry, *m_pObjectTable, definition))
    {
        return false;
    }

    GameplayProjectileService::FireSpikeTrapSpawnLimitInput spawnLimitInput = {};
    spawnLimitInput.sourceKind = ProjectileState::SourceKind::Party;
    spawnLimitInput.sourcePartyMemberIndex = casterMemberIndex;
    spawnLimitInput.sourcePlayer = actingPlayer();
    spawnLimitInput.spellId = spellId;
    spawnLimitInput.skillMastery = skillMastery;
    spawnLimitInput.replaceOldest = m_pParty->rules().spells.fireSpikeReplacesOldest();
    spawnLimitInput.traps.reserve(m_fireSpikeTraps.size());

    for (const FireSpikeTrapState &trap : m_fireSpikeTraps)
    {
        GameplayProjectileService::FireSpikeActiveTrapFacts trapFacts = {};
        trapFacts.sourceKind = trap.sourceKind;
        trapFacts.sourcePartyMemberIndex = trap.sourcePartyMemberIndex;
        trapFacts.sourcePlayer = trap.sourcePlayer;
        trapFacts.spellId = uint32_t(std::max(0, trap.spellId));
        trapFacts.trapId = trap.trapId;
        trapFacts.expired = trap.isExpired;
        spawnLimitInput.traps.push_back(trapFacts);
    }

    const GameplayProjectileService::FireSpikeTrapSpawnResult spawnResult =
        projectileService().buildFireSpikeTrapSpawn(spawnLimitInput);

    if (!spawnResult.accepted)
    {
        return false;
    }

    // Spikes the rules take away to make room for this one (MAW): gone without a blast.
    for (FireSpikeTrapState &oldTrap : m_fireSpikeTraps)
    {
        if (std::find(spawnResult.removedTrapIds.begin(), spawnResult.removedTrapIds.end(), oldTrap.trapId)
            != spawnResult.removedTrapIds.end())
        {
            oldTrap.isExpired = true;
        }
    }

    const float supportZ = sampleSupportFloorHeight(x, y, z + 256.0f, 512.0f, 32.0f);
    FireSpikeTrapState trap = {};
    trap.trapId = spawnResult.trapId;
    trap.sourceKind = ProjectileState::SourceKind::Party;
    trap.sourceId = casterMemberIndex + 1;
    trap.sourcePartyMemberIndex = casterMemberIndex;
    trap.sourcePlayer = actingPlayer();
    trap.objectDescriptionId = definition.objectDescriptionId;
    trap.objectSpriteId = definition.objectSpriteId;
    trap.objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    trap.impactObjectDescriptionId = definition.impactObjectDescriptionId;
    trap.objectFlags = definition.objectFlags | ObjectDescBounce;
    trap.radius = definition.radius;
    trap.height = definition.height;
    trap.spellId = definition.spellId;
    trap.effectSoundId = definition.effectSoundId;
    trap.skillLevel = skillLevel;
    trap.skillMastery = skillMastery;
    trap.objectName = definition.objectName;
    trap.objectSpriteName = definition.objectSpriteName;
    trap.x = x;
    trap.y = y;
    trap.z = supportZ + 1.0f;

    ProjectileState audioSource = {};
    audioSource.sourceKind = trap.sourceKind;
    audioSource.sourceId = trap.sourceId;
    audioSource.effectSoundId = trap.effectSoundId;
    m_fireSpikeTraps.push_back(std::move(trap));

    if (const std::optional<GameplayProjectileService::ProjectileAudioRequest> audioRequest =
            projectileService().buildProjectileReleaseAudioRequest(audioSource, x, y, supportZ))
    {
        pushProjectileAudioEvent(*audioRequest);
    }

    return true;
}

std::optional<uint32_t> OutdoorWorldRuntime::worldItemKey(size_t worldItemIndex) const
{
    if (worldItemIndex >= m_worldItems.size())
    {
        return std::nullopt;
    }

    return m_worldItems[worldItemIndex].worldItemId;
}

std::optional<size_t> OutdoorWorldRuntime::worldItemIndexOfKey(uint32_t key) const
{
    for (size_t worldItemIndex = 0; worldItemIndex < m_worldItems.size(); ++worldItemIndex)
    {
        if (m_worldItems[worldItemIndex].worldItemId == key && !m_worldItems[worldItemIndex].isExpired)
        {
            return worldItemIndex;
        }
    }

    return std::nullopt;
}

void OutdoorWorldRuntime::collectWorldItemPresentationStates(
    std::vector<GameplayWorldItemPresentationState> &items) const
{
    items.clear();

    for (size_t worldItemIndex = 0; worldItemIndex < m_worldItems.size(); ++worldItemIndex)
    {
        // worldItemState hides placed pickups the party may not see. Gold heaps carry their heap item's id.
        const WorldItemState *pWorldItem = worldItemState(worldItemIndex);

        if (pWorldItem == nullptr || pWorldItem->isExpired)
        {
            continue;
        }

        GameplayWorldItemPresentationState state = {};
        state.key = pWorldItem->worldItemId;
        state.itemId = pWorldItem->item.objectDescriptionId;
        state.x = pWorldItem->x;
        state.y = pWorldItem->y;
        state.z = pWorldItem->z;
        state.moving = pWorldItem->velocityX != 0.0f || pWorldItem->velocityY != 0.0f || pWorldItem->velocityZ != 0.0f;
        state.floating = (pWorldItem->objectFlags & ObjectDescNoGravity) != 0;
        state.lootBag = pWorldItem->semanticLootContainer;
        state.pose = pWorldItem->semanticPose;
        const ItemDefinition *pItemDefinition =
            m_pItemTable != nullptr ? m_pItemTable->get(pWorldItem->item.objectDescriptionId) : nullptr;
        if (pItemDefinition != nullptr && !placedWorldItemLocked(*pWorldItem))
        {
            state.sparkle = worldItemSparkle(pWorldItem->item, *pItemDefinition, ItemEnchantRuntime::itemValue(
                pWorldItem->item, *pItemDefinition, m_pParty != nullptr ? m_pParty->standardItemEnchantTable() : nullptr,
                m_pParty != nullptr ? m_pParty->specialItemEnchantTable() : nullptr));
        }
        items.push_back(state);
    }
}

const ItemModelBinding &OutdoorWorldRuntime::worldItemModel(const ItemTable &itemTable, const WorldItemState &worldItem)
{
    return worldItem.semanticLootContainer
        ? lootBagModelBinding()
        : itemTable.groundModel(worldItem.item.objectDescriptionId);
}

void OutdoorWorldRuntime::collectFireSpikeTrapPresentationStates(
    std::vector<GameplayProjectilePresentationState> &traps) const
{
    traps.clear();
    traps.reserve(m_fireSpikeTraps.size());

    for (const FireSpikeTrapState &trap : m_fireSpikeTraps)
    {
        if (trap.isExpired)
        {
            continue;
        }

        GameplayProjectilePresentationState state = {};
        state.projectileId = trap.trapId;
        state.objectDescriptionId = trap.objectDescriptionId;
        state.objectSpriteId = trap.objectSpriteId;
        state.objectSpriteFrameIndex = trap.objectSpriteFrameIndex;
        state.objectFlags = trap.objectFlags;
        state.radius = trap.radius;
        state.height = trap.height;
        state.spellId = trap.spellId;
        state.objectName = trap.objectName;
        state.objectSpriteName = trap.objectSpriteName;
        state.x = trap.x;
        state.y = trap.y;
        state.z = trap.z;
        state.timeSinceCreatedTicks = trap.timeSinceCreatedTicks;
        state.isSettled = true;
        traps.push_back(std::move(state));
    }
}

std::optional<float> OutdoorWorldRuntime::sampleBModelWorldItemFloorHeight(
    float x,
    float y,
    float maximumZ,
    std::vector<size_t> &candidateFaceIndices) const
{
    std::optional<float> floorHeight;
    collectOutdoorFaceCandidates(
        x - WorldItemSupportFloorXySlack,
        y - WorldItemSupportFloorXySlack,
        x + WorldItemSupportFloorXySlack,
        y + WorldItemSupportFloorXySlack,
        candidateFaceIndices);

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &geometry = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(geometry)
            || !geometry.isWalkable
            || x < geometry.minX - WorldItemSupportFloorXySlack
            || x > geometry.maxX + WorldItemSupportFloorXySlack
            || y < geometry.minY - WorldItemSupportFloorXySlack
            || y > geometry.maxY + WorldItemSupportFloorXySlack
            || !isPointInsideOrNearOutdoorPolygon(
                x,
                y,
                geometry.vertices,
                WorldItemSupportFloorXySlack))
        {
            continue;
        }

        const float faceHeight = calculateOutdoorFaceHeight(geometry, x, y);

        if (faceHeight > maximumZ || (floorHeight && faceHeight <= *floorHeight))
        {
            continue;
        }

        floorHeight = faceHeight;
    }

    return floorHeight;
}

void OutdoorWorldRuntime::updateWorldItems(float deltaSeconds)
{
    // Moving items advance in sub-steps no longer than the indoor world's, so a fast throw cannot pass a wall.
    constexpr float MaxStepSeconds = 1.0f / 128.0f;
    constexpr int MaxSteps = 16;

    if (deltaSeconds <= 0.0f || m_pOutdoorMapData == nullptr)
    {
        return;
    }

    std::vector<size_t> candidateFaceIndices;
    const int stepCount = std::clamp(int(std::ceil(deltaSeconds / MaxStepSeconds)), 1, MaxSteps);
    const float stepSeconds = deltaSeconds / float(stepCount);

    for (WorldItemState &worldItem : m_worldItems)
    {
        if (worldItem.isExpired)
        {
            continue;
        }

        worldItem.timeSinceCreatedTicks += static_cast<uint32_t>(std::lround(deltaSeconds * TicksPerSecond));

        if (worldItem.lifetimeTicks > 0 && worldItem.timeSinceCreatedTicks >= worldItem.lifetimeTicks)
        {
            worldItem.isExpired = true;
            continue;
        }

        if (worldItem.velocityX == 0.0f && worldItem.velocityY == 0.0f && worldItem.velocityZ == 0.0f)
        {
            continue;
        }

        // An item collides with walls as its model's sphere chain, not as a point (GROUND_ITEMS_3D_BEHAVIOUR.md).
        std::optional<WorldItemSphereChain> chain;

        if (!worldItem.semanticLootContainer && m_pItemTable != nullptr)
        {
            chain = worldItemSphereChain(
                m_pItemTable->groundModel(worldItem.item.objectDescriptionId),
                worldItemYawRadians(worldItem.worldItemId));
        }

        for (int step = 0; step < stepCount && !worldItem.isExpired; ++step)
        {
            if (worldItem.velocityX == 0.0f && worldItem.velocityY == 0.0f && worldItem.velocityZ == 0.0f)
            {
                break;
            }

            stepWorldItem(worldItem, stepSeconds, chain ? &*chain : nullptr, candidateFaceIndices);
        }
    }

    m_worldItems.erase(
        std::remove_if(
            m_worldItems.begin(),
            m_worldItems.end(),
            [](const WorldItemState &worldItem)
            {
                return worldItem.isExpired;
            }),
        m_worldItems.end());
}

void OutdoorWorldRuntime::stepWorldItem(
    WorldItemState &worldItem,
    float deltaSeconds,
    const WorldItemSphereChain *pChain,
    std::vector<size_t> &candidateFaceIndices)
{
    if ((worldItem.objectFlags & ObjectDescNoGravity) == 0)
    {
        worldItem.velocityZ -= WorldItemGravity * deltaSeconds;
    }

    const float previousZ = worldItem.z;
    const bx::Vec3 start = {worldItem.x, worldItem.y, worldItem.z};
    const bx::Vec3 end = {
        worldItem.x + worldItem.velocityX * deltaSeconds,
        worldItem.y + worldItem.velocityY * deltaSeconds,
        worldItem.z + worldItem.velocityZ * deltaSeconds
    };
    const std::optional<std::pair<float, bx::Vec3>> wallHit =
        pChain != nullptr ? sweepWorldItemAgainstWalls(*pChain, start, end, candidateFaceIndices) : std::nullopt;

    if (wallHit)
    {
        const float moveDistance = std::sqrt(
            (end.x - start.x) * (end.x - start.x)
            + (end.y - start.y) * (end.y - start.y)
            + (end.z - start.z) * (end.z - start.z));
        const float travelled = moveDistance > 0.0f ? wallHit->first / moveDistance : 0.0f;
        worldItem.x = start.x + (end.x - start.x) * travelled;
        worldItem.y = start.y + (end.y - start.y) * travelled;
        worldItem.z = start.z + (end.z - start.z) * travelled;
        const std::array<float, 3> reflected = reflectWorldItemVelocity(
            {worldItem.velocityX, worldItem.velocityY, worldItem.velocityZ},
            {wallHit->second.x, wallHit->second.y, wallHit->second.z});
        worldItem.velocityX = reflected[0] * WorldItemGroundDamping;
        worldItem.velocityY = reflected[1] * WorldItemGroundDamping;
        worldItem.velocityZ = reflected[2] * WorldItemGroundDamping;
    }
    else
    {
        worldItem.x = end.x;
        worldItem.y = end.y;
        worldItem.z = end.z;
    }

    if (isOutdoorTerrainWater(*m_pOutdoorMapData, worldItem.x, worldItem.y))
    {
        worldItem.isExpired = true;
        return;
    }

    float floorZ = 0.0f;
    bool hasFloor = false;

    if (m_usesBModelGround)
    {
        // B-model worlds have no terrain floor. Use the pre-step height so falling items cannot skip a floor,
        // while upward-moving items do not snap to a higher deck that they have not crossed.
        const std::optional<float> supportFloorHeight = sampleBModelWorldItemFloorHeight(
            worldItem.x,
            worldItem.y,
            previousZ + WorldItemGroundClearance,
            candidateFaceIndices);

        if (supportFloorHeight)
        {
            floorZ = *supportFloorHeight + WorldItemGroundClearance;
            hasFloor = true;
        }
    }
    else
    {
        const float terrainFloorZ = sampleOutdoorRenderedTerrainHeight(
            *m_pOutdoorMapData,
            worldItem.x,
            worldItem.y) + WorldItemGroundClearance;
        floorZ = terrainFloorZ;
        hasFloor = true;

        if (worldItem.z <= terrainFloorZ + WorldItemSupportFloorProbeHeight)
        {
            const float supportFloorZ = sampleOutdoorSupportFloorHeight(
                *m_pOutdoorMapData,
                worldItem.x,
                worldItem.y,
                worldItem.z) + WorldItemGroundClearance;
            floorZ = std::max(floorZ, supportFloorZ);
        }
    }

    if (hasFloor && worldItem.z <= floorZ)
    {
        worldItem.z = floorZ;

        if ((worldItem.objectFlags & ObjectDescBounce) != 0
            && std::abs(worldItem.velocityZ) >= WorldItemBounceStopVelocity)
        {
            worldItem.velocityZ = -worldItem.velocityZ * WorldItemBounceFactor;
        }
        else
        {
            worldItem.velocityZ = 0.0f;
        }

        worldItem.velocityX *= WorldItemGroundDamping;
        worldItem.velocityY *= WorldItemGroundDamping;

        const float horizontalSpeedSquared =
            worldItem.velocityX * worldItem.velocityX + worldItem.velocityY * worldItem.velocityY;

        if (horizontalSpeedSquared < WorldItemRestingHorizontalSpeedSquared)
        {
            worldItem.velocityX = 0.0f;
            worldItem.velocityY = 0.0f;
        }
    }
}

std::optional<std::pair<float, bx::Vec3>> OutdoorWorldRuntime::sweepWorldItemAgainstWalls(
    const WorldItemSphereChain &chain,
    const bx::Vec3 &start,
    const bx::Vec3 &end,
    std::vector<size_t> &candidateFaceIndices) const
{
    // Stop a hair short of the wall so the next step does not start touching it.
    constexpr float WallBackoff = 1.0f;
    const bx::Vec3 move = {end.x - start.x, end.y - start.y, end.z - start.z};
    const float moveDistance = std::sqrt(move.x * move.x + move.y * move.y + move.z * move.z);

    if (moveDistance <= 0.001f || chain.count == 0)
    {
        return std::nullopt;
    }

    const bx::Vec3 direction = {move.x / moveDistance, move.y / moveDistance, move.z / moveDistance};
    float reach = chain.radius;

    for (size_t index = 0; index < chain.count; ++index)
    {
        const std::array<float, 3> &offset = chain.offsets[index];
        reach = std::max(reach, std::sqrt(offset[0] * offset[0] + offset[1] * offset[1]) + chain.radius);
    }

    collectOutdoorFaceCandidates(
        std::min(start.x, end.x) - reach,
        std::min(start.y, end.y) - reach,
        std::max(start.x, end.x) + reach,
        std::max(start.y, end.y) + reach,
        candidateFaceIndices);
    std::optional<std::pair<float, bx::Vec3>> bestHit;

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(face)
            || !face.hasPlane
            || face.isWalkable
            || face.vertices.empty()
            || !segmentMayTouchFaceBounds(start, end, face, reach))
        {
            continue;
        }

        for (size_t index = 0; index < chain.count; ++index)
        {
            const bx::Vec3 center = {
                start.x + chain.offsets[index][0],
                start.y + chain.offsets[index][1],
                start.z + chain.offsets[index][2]
            };
            const float centerDistance =
                (center.x - face.vertices[0].x) * face.normal.x
                + (center.y - face.vertices[0].y) * face.normal.y
                + (center.z - face.vertices[0].z) * face.normal.z;

            // A BModel wall stops only what is in front of it.
            if (centerDistance <= 0.0f)
            {
                continue;
            }

            float hitDistance = 0.0f;
            bx::Vec3 contact = {0.0f, 0.0f, 0.0f};

            if (collideSphereWithFace(
                    face,
                    center,
                    chain.radius,
                    direction,
                    moveDistance,
                    false,
                    hitDistance,
                    contact))
            {
                const float travelled = std::max(hitDistance - WallBackoff, 0.0f);

                if (!bestHit || travelled < bestHit->first)
                {
                    bestHit = std::make_pair(travelled, face.normal);
                }
            }
        }
    }

    return bestHit;
}

void OutdoorWorldRuntime::updateFireSpikeTraps(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    for (FireSpikeTrapState &trap : m_fireSpikeTraps)
    {
        if (trap.isExpired)
        {
            continue;
        }

        trap.timeSinceCreatedTicks =
            projectileService().advanceFireSpikeTrapLifetime(trap.timeSinceCreatedTicks, deltaSeconds);

        if (m_pOutdoorMapData != nullptr)
        {
            trap.z = sampleSupportFloorHeight(trap.x, trap.y, trap.z + 64.0f, 128.0f, 24.0f) + 1.0f;
        }

        GameplayProjectileService::FireSpikeTrapTriggerInput triggerInput = {};
        triggerInput.sourceKind = trap.sourceKind;
        triggerInput.spellId = uint32_t(std::max(0, trap.spellId));
        triggerInput.trapId = trap.trapId;
        triggerInput.trapRadius = trap.radius;
        triggerInput.skillLevel = trap.skillLevel;
        triggerInput.skillMastery = trap.skillMastery;
        triggerInput.x = trap.x;
        triggerInput.y = trap.y;
        triggerInput.z = trap.z;
        triggerInput.actors.reserve(m_mapActors.size());

        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            const MapActorState &actor = m_mapActors[actorIndex];

            GameplayProjectileService::FireSpikeTrapActorFacts actorFacts = {};
            actorFacts.actorIndex = actorIndex;
            actorFacts.actorId = actor.actorId;
            actorFacts.x = actor.preciseX;
            actorFacts.y = actor.preciseY;
            actorFacts.z = actor.preciseZ;
            actorFacts.radius = actor.radius;
            actorFacts.height = actor.height;
            actorFacts.unavailableForCombat = actor.isDead || isActorUnavailableForCombat(actor);
            actorFacts.hostileToParty = actor.hostileToParty;
            actorFacts.friendlyToTrapSource = projectileSourceIsFriendlyToActor(
                ProjectileState{
                    .sourceKind = trap.sourceKind,
                    .sourceId = trap.sourceId,
                    .sourcePartyMemberIndex = trap.sourcePartyMemberIndex,
                    .sourceMonsterId = trap.sourceMonsterId,
                    .fromSummonedMonster = trap.fromSummonedMonster,
                    .ability = trap.ability},
                actor);
            triggerInput.actors.push_back(actorFacts);
        }

        const GameplayProjectileService::FireSpikeTrapTriggerResult triggerResult =
            projectileService().buildFireSpikeTrapTrigger(triggerInput);

        if (triggerResult.triggered)
        {
            applyFireSpikeTrapTriggerResult(trap, triggerResult);
        }
    }

    std::erase_if(
        m_fireSpikeTraps,
        [](const FireSpikeTrapState &trap)
        {
            return trap.isExpired;
        });
}

void OutdoorWorldRuntime::applyFireSpikeTrapHit(
    FireSpikeTrapState &trap,
    const GameplayProjectileService::FireSpikeTrapHit &hit)
{
    if (hit.actorIndex >= m_mapActors.size())
    {
        return;
    }

    const size_t triggeredActorIndex = hit.actorIndex;
    const int damage = trap.sourceKind == ProjectileState::SourceKind::Party
        ? GameplayProjectileService::partyWorldSpellDamage(m_pParty, m_pSpellTable,
              trap.sourcePartyMemberIndex, trap.spellId, trap.skillLevel, trap.skillMastery, hit.damage,
              spellDamagePercent())
        : hit.damage;
    const int beforeHp = m_mapActors[triggeredActorIndex].currentHp;

    if (trap.sourceKind == ProjectileState::SourceKind::Party)
    {
        int appliedDamage = damage;
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr
                ? m_pMonsterTable->findStatsById(m_mapActors[triggeredActorIndex].monsterId)
                : nullptr;
        const CombatDamageType damageType = GameMechanics::spellCombatDamageType(trap.spellId, m_pSpellTable);

        if (pStats != nullptr)
        {
            std::mt19937 rng(
                trap.trapId
                ^ static_cast<uint32_t>((triggeredActorIndex + 1) * 2654435761u)
                ^ static_cast<uint32_t>(std::max(0, damage)));
            appliedDamage = resolveDamageToMonster(
                gameRulesFor(m_pParty).combat,
                damage,
                damageType,
                monsterResistanceForDamageType(*pStats, damageType),
                monsterHourOfPowerResistanceBonus(m_mapActors[triggeredActorIndex]),
                rng,
                m_mapActors[triggeredActorIndex].rulesetFacts);
        }

        applyPartyAttackToMapActor(
            triggeredActorIndex,
            appliedDamage,
            trap.x,
            trap.y,
            trap.z,
            ShieldAttackTier::Spell);

        if (m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->setRecordingPlayer(trap.sourcePlayer);
            m_pGameplayCombatController->recordPartyProjectileActorImpact(
                trap.sourceId,
                trap.sourcePartyMemberIndex,
                m_mapActors[triggeredActorIndex].actorId,
                appliedDamage,
                damageType,
                trap.spellId,
                true,
                beforeHp > 0 && m_mapActors[triggeredActorIndex].currentHp <= 0);
            m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
        }
    }
    else
    {
        applyMonsterAttackToMapActor(triggeredActorIndex, damage, trap.sourceId, ShieldAttackTier::Spell);
    }

    // Warding Rune: whoever its blast leaves standing is rooted (it can still act), through diminishing returns.
    if (spellIdFromValue(trap.spellId) == SpellId::ArcaneWardingRune
        && trap.sourceKind == ProjectileState::SourceKind::Party)
    {
        const MapActorState &actor = m_mapActors[triggeredActorIndex];
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
        const int resistance = pStats != nullptr
            ? monsterResistanceForDamageType(*pStats, GameMechanics::spellCombatDamageType(trap.spellId, m_pSpellTable))
            : 0;
        const std::optional<float> rootSeconds = !actor.isDead && actor.currentHp > 0
            ? partyCrowdControlSeconds(playerParty(trap.sourcePlayer), trap.sourcePartyMemberIndex, trap.spellId,
                  trap.skillLevel, static_cast<SkillMastery>(trap.skillMastery), resistance, actor.rulesetFacts,
                  pStats != nullptr ? pStats->level : 0, false, mapName(), triggeredActorIndex, m_gameMinutes,
                  m_actorModifiers.bossCrowdControl(actor.monsterId), &m_actorModifiers.crowdControlHistory())
            : std::nullopt;

        if (rootSeconds && *rootSeconds > 0.0f)
        {
            applyActorArcaneEffect(
                triggeredActorIndex, {.kind = GameplayActorArcaneEffectKind::Root, .seconds = *rootSeconds});
        }
    }
}

void OutdoorWorldRuntime::applyFireSpikeTrapTriggerResult(
    FireSpikeTrapState &trap,
    const GameplayProjectileService::FireSpikeTrapTriggerResult &result)
{
    if (!result.triggered || result.actorIndex >= m_mapActors.size())
    {
        return;
    }

    if (result.applyActorImpact)
    {
        for (const GameplayProjectileService::FireSpikeTrapHit &hit : result.hits)
        {
            applyFireSpikeTrapHit(trap, hit);
        }
    }

    if (result.spawnImpactVisual)
    {
        GameplayProjectileService::FireSpikeTrapImpactProjectileInput impactInput = {};
        impactInput.sourceKind = trap.sourceKind;
        impactInput.sourceId = trap.sourceId;
        impactInput.sourcePartyMemberIndex = trap.sourcePartyMemberIndex;
        impactInput.sourceMonsterId = trap.sourceMonsterId;
        impactInput.fromSummonedMonster = trap.fromSummonedMonster;
        impactInput.ability = trap.ability;
        impactInput.objectDescriptionId = trap.objectDescriptionId;
        impactInput.objectSpriteId = trap.objectSpriteId;
        impactInput.objectSpriteFrameIndex = trap.objectSpriteFrameIndex;
        impactInput.impactObjectDescriptionId = trap.impactObjectDescriptionId;
        impactInput.objectFlags = trap.objectFlags;
        impactInput.radius = trap.radius;
        impactInput.height = trap.height;
        impactInput.spellId = trap.spellId;
        impactInput.effectSoundId = trap.effectSoundId;
        impactInput.skillLevel = trap.skillLevel;
        impactInput.skillMastery = trap.skillMastery;
        impactInput.objectName = trap.objectName;
        impactInput.objectSpriteName = trap.objectSpriteName;
        impactInput.x = trap.x;
        impactInput.y = trap.y;
        impactInput.z = trap.z;
        impactInput.damage = result.damage;

        const ProjectileState impactSource = projectileService().buildFireSpikeTrapImpactProjectile(impactInput);
        spawnProjectileImpact(impactSource, trap.x, trap.y, trap.z);
    }

    if (result.expireTrap)
    {
        trap.isExpired = true;
    }
}

bool OutdoorWorldRuntime::isInitialized() const
{
    return m_mapId != 0 || !m_mapName.empty() || m_eventRuntimeState.has_value();
}

void OutdoorWorldRuntime::setBolsterMonstersEnabled(bool enabled)
{
    m_bolsterMonstersEnabled = enabled;
}

void OutdoorWorldRuntime::setVisitSeed(std::optional<uint32_t> seed)
{
    m_visitSeed = seed;
}

void OutdoorWorldRuntime::setActorNpcNames(const ActorNpcNameTables &npcNames)
{
    m_actorNpcNames = npcNames;
}

void OutdoorWorldRuntime::setPartyCollisionDimensions(float radius, float height)
{
    m_partyCollisionRadius = radius;
    m_partyCollisionHeight = height;
}

void OutdoorWorldRuntime::bindInteractionView(OutdoorGameView *pView)
{
    m_pInteractionView = pView;
    m_pActorSpriteFrameTable = pView != nullptr ? pView->actorSpriteFrameTable() : nullptr;
    refreshRuntimeActorVisualResources();
}

void OutdoorWorldRuntime::refreshRuntimeActorVisualResources()
{
    if (m_pInteractionView == nullptr || m_pMonsterTable == nullptr)
    {
        return;
    }

    std::set<int16_t> monsterIds;

    for (const MapActorState &actor : m_mapActors)
    {
        const bool missingCurrentFrame =
            m_pActorSpriteFrameTable == nullptr
            || actor.spriteFrameIndex == 0
            || m_pActorSpriteFrameTable->getFrame(actor.spriteFrameIndex, 0) == nullptr;

        if (actor.monsterId > 0 && (actor.spawnedAtRuntime || missingCurrentFrame))
        {
            monsterIds.insert(actor.monsterId);
        }
    }

    for (int16_t monsterId : monsterIds)
    {
        m_pInteractionView->ensureMonsterVisualResources(monsterId);
    }

    m_pActorSpriteFrameTable = m_pInteractionView->actorSpriteFrameTable();

    if (m_pActorSpriteFrameTable == nullptr)
    {
        return;
    }

    for (MapActorState &actor : m_mapActors)
    {
        if (!monsterIds.contains(actor.monsterId))
        {
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);
        const MonsterEntry *pMonsterEntry = resolveMonsterEntry(*m_pMonsterTable, actor.monsterId, pStats);
        const MonsterVisualState visualState = buildMonsterVisualState(*m_pActorSpriteFrameTable, pMonsterEntry);

        if (visualState.spriteFrameIndex == 0)
        {
            continue;
        }

        m_monsterVisualsById[actor.monsterId] = visualState;

        if (actor.spriteFrameIndex == 0 || m_pActorSpriteFrameTable->getFrame(actor.spriteFrameIndex, 0) == nullptr)
        {
            applyMonsterVisualState(actor, visualState);
        }
    }
}

void OutdoorWorldRuntime::bindEventPrograms(
    const std::optional<ScriptedEventProgram> *pLocalEventProgram,
    const std::optional<ScriptedEventProgram> *pGlobalEventProgram)
{
    m_pLocalEventProgram = pLocalEventProgram;
    m_pGlobalEventProgram = pGlobalEventProgram;
}

void OutdoorWorldRuntime::faceMapActorReaction(MapActorState &actor, float deltaX, float deltaY) const
{
    // A monster a Time Stop holds does not turn.
    if (!m_actorBehaviors.turnsAtTraverseRate(actor.monsterId) && !actorTimeStopped(actor))
    {
        faceDirection(actor, deltaX, deltaY);
    }
}

void OutdoorWorldRuntime::bindActorBehaviorCatalog(const ActorBehaviorCatalog *pCatalog)
{
    m_actorBehaviors.bind(pCatalog, m_pSpellTable);
}

ActorBehaviorRuntime *OutdoorWorldRuntime::actorBehaviorRuntime()
{
    return &m_actorBehaviors;
}

const ActorBehaviorRuntime *OutdoorWorldRuntime::actorBehaviorRuntime() const
{
    return &m_actorBehaviors;
}

bool OutdoorWorldRuntime::triggerMapActor(size_t actorIndex, const std::string &message)
{
    return m_actorBehaviors.trigger(actorIndex, message);
}

bool OutdoorWorldRuntime::setMapActorBehavior(size_t actorIndex, const std::string &behaviorId)
{
    std::string error;

    if (!m_actorBehaviors.attachToWorldActor(*this, actorIndex, behaviorId, error))
    {
        std::cerr << "SetActorBehavior failed: " << error << '\n';
        return false;
    }

    return true;
}

const std::optional<ScriptedEventProgram> *OutdoorWorldRuntime::globalEventProgram() const
{
    return m_pGlobalEventProgram;
}

const std::optional<ScriptedEventProgram> *OutdoorWorldRuntime::localEventProgram() const
{
    return m_pLocalEventProgram;
}

std::vector<GameplayHouseDoor> OutdoorWorldRuntime::houseDoors() const
{
    GameplayHouseDoorCollector collector(m_pLocalEventProgram);

    if (m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            if (!collector.entersHouse(face.cogTriggeredNumber) || face.vertexIndices.empty())
            {
                continue;
            }

            float x = 0.0f;
            float y = 0.0f;
            float topZ = -1.0e9f;
            size_t vertexCount = 0;

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                if (vertexIndex < bmodel.vertices.size())
                {
                    const bx::Vec3 vertex = outdoorBModelVertexToWorld(bmodel.vertices[vertexIndex]);
                    x += vertex.x;
                    y += vertex.y;
                    topZ = std::max(topZ, vertex.z);
                    ++vertexCount;
                }
            }

            if (vertexCount > 0)
            {
                collector.add(face.cogTriggeredNumber, x / float(vertexCount), y / float(vertexCount), topZ,
                    float(face.planeNormalX), float(face.planeNormalY));
            }
        }
    }

    for (const OutdoorEntity &entity : m_pOutdoorMapData->entities)
    {
        // A decoration's door is the event a click runs, never its cog number (eventIdPrimary): MM7 numbers fruit
        // trees and flowers with cogs that match house events. Its top is not known here, so the marker floats a
        // little above its foot.
        collector.add(entity.scriptEventId(), float(entity.x), float(entity.y), float(entity.z) + 160.0f);
    }

    return collector.doors();
}

void OutdoorWorldRuntime::updateWorldMovement(
    const GameplayInputFrame &input,
    float deltaSeconds,
    bool allowWorldInput)
{
    (void)allowWorldInput;

    if (m_pInteractionView == nullptr)
    {
        return;
    }

    const bool collectPerformanceDiagnostics = m_pInteractionView->settingsSnapshot().performanceTrace;
    const uint64_t beginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    GameplayWorldMovementFrameDiagnostics *pPerformanceDiagnostics =
        collectPerformanceDiagnostics ? &m_lastWorldMovementFrameDiagnostics : nullptr;

    if (pPerformanceDiagnostics != nullptr)
    {
        *pPerformanceDiagnostics = {};
        pPerformanceDiagnostics->collected = true;
    }
    else if (m_lastWorldMovementFrameDiagnostics.collected)
    {
        m_lastWorldMovementFrameDiagnostics = {};
    }

    OutdoorGameplayInputController::updateCameraFromInput(
        *m_pInteractionView,
        input,
        deltaSeconds,
        pPerformanceDiagnostics);

    if (pPerformanceDiagnostics != nullptr)
    {
        const uint64_t elapsedNanoseconds = SDL_GetTicksNS() - beginTickCount;
        pPerformanceDiagnostics->controllerNanoseconds = elapsedNanoseconds;
        pPerformanceDiagnostics->totalNanoseconds = elapsedNanoseconds;
    }
}

const GameplayWorldMovementFrameDiagnostics *OutdoorWorldRuntime::lastWorldMovementFrameDiagnostics() const
{
    return m_lastWorldMovementFrameDiagnostics.collected ? &m_lastWorldMovementFrameDiagnostics : nullptr;
}

void OutdoorWorldRuntime::updateActorAi(float deltaSeconds)
{
    refreshConditionalMonsterRelations();

    if (!m_actorAiUpdateQueued)
    {
        if (deltaSeconds > 0.0f)
        {
            updateMapActors(deltaSeconds, partyX(), partyY(), partyFootZ());
            updateActorShields(deltaSeconds);
        }

        return;
    }

    const float queuedDeltaSeconds = m_queuedActorAiDeltaSeconds;
    const float partyX = m_queuedActorAiPartyX;
    const float partyY = m_queuedActorAiPartyY;
    const float partyZ = m_queuedActorAiPartyZ;

    m_actorAiUpdateQueued = false;
    m_queuedActorAiDeltaSeconds = 0.0f;
    m_queuedActorAiPartyX = 0.0f;
    m_queuedActorAiPartyY = 0.0f;
    m_queuedActorAiPartyZ = 0.0f;

    updateMapActors(queuedDeltaSeconds, partyX, partyY, partyZ);
    updateActorShields(queuedDeltaSeconds);
    updateActorModifiers(queuedDeltaSeconds);
}

void OutdoorWorldRuntime::updateActorShields(float deltaSeconds)
{
    if (!m_actorShields.active())
    {
        return;
    }

    m_actorShields.update(deltaSeconds, m_mapActors.size(), [this](size_t actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        return GameplayActorShields::ActorFacts{
            .monsterId = actor.monsterId,
            .alive = !actor.isDead && actor.currentHp > 0,
            .center = {actor.preciseX, actor.preciseY, actor.preciseZ + static_cast<float>(actor.height) * 0.5f},
            .hostileToParty = actor.hostileToParty,
            .group = actor.group,
            .maxHp = actor.maxHp,
        };
    });

    if (m_eventRuntimeState)
    {
        m_actorShields.queueSounds(*m_eventRuntimeState);
    }
}

void OutdoorWorldRuntime::refreshConditionalMonsterRelations()
{
    if (m_pMonsterTable == nullptr || m_pParty == nullptr || !m_pMonsterTable->relationAddOns().hasConditions())
    {
        return;
    }

    const MonsterRelationAddOns &relations = m_pMonsterTable->relationAddOns();
    const Party *pParty = m_pParty;
    relations.refreshConditions([pParty](uint32_t questBitId)
    {
        return pParty->campaign().hasQuestBit(questBitId);
    });

    if (m_appliedRelationRevision == relations.revision())
    {
        return;
    }

    // A QBit switched a faction's relation to the party, or the map was loaded: its actors take the current rule.
    m_appliedRelationRevision = relations.revision();
    const GameplayActorService actorService = {};
    // The factions whose relation changed since the last apply (all of them after a load).
    std::unordered_map<int16_t, bool> changed;
    const auto relationChanged = [this, &changed](int16_t relationMonsterId)
    {
        if (const auto known = changed.find(relationMonsterId); known != changed.end())
        {
            return known->second;
        }

        const bool hostile = m_pMonsterTable->isHostileToParty(relationMonsterId);
        const auto applied = m_appliedConditionalHostility.find(relationMonsterId);
        const bool switched = applied == m_appliedConditionalHostility.end() || applied->second != hostile;
        m_appliedConditionalHostility[relationMonsterId] = hostile;
        changed.emplace(relationMonsterId, switched);
        return switched;
    };

    for (MapActorState &actor : m_mapActors)
    {
        const int16_t relationMonsterId = actorService.relationMonsterId(actor.monsterId, actor.ally);

        if (actor.isDead || outdoorActorIsPartyControlled(actor.controlMode)
            || !relations.partyRelationIsConditional(relationMonsterId) || !relationChanged(relationMonsterId))
        {
            continue;
        }

        const bool hostile = m_pMonsterTable->isHostileToParty(relationMonsterId);
        actor.angeredByParty = false;
        actor.aggressor = actor.aggressor && hostile;
        actor.hostileToParty = hostile;
        actor.hasDetectedParty = actor.hasDetectedParty && hostile;
    }
}

GameplayActorShieldHit OutdoorWorldRuntime::applyActorShieldHit(
    size_t actorIndex,
    int damage,
    ShieldAttackTier shieldTier,
    float sourceX,
    float sourceY,
    float sourceZ,
    const ShieldHitModifiers &shieldModifiers)
{
    // An actor script's self:setInvulnerable: nothing reaches it, shield included (an MM9 script's physical
    // immunity: no physical hit). A raised shield (a Ward boss's) still ripples where the hit meets it.
    if (m_actorBehaviors.invulnerable(actorIndex, shieldTier))
    {

        if (m_actorShields.active() && actorIndex < m_mapActors.size())
        {
            const MapActorState &actor = m_mapActors[actorIndex];
            const std::array<float, 3> impact = actorShieldImpactPoint({actor.preciseX, actor.preciseY,
                actor.preciseZ}, float(actor.radius), float(actor.height), {sourceX, sourceY, sourceZ});
            // Only a picture: the hit stays refused (no damage, no effects of the blow).
            m_actorShields.rippleRaised(actorIndex, &impact);
        }

        return GameplayActorShieldHit{.bodyDamage = 0};
    }

    // A hit wakes a resting actor and its group.
    if (actorIndex < m_mapActors.size() && m_mapActors[actorIndex].dormant)
    {
        const uint32_t group = m_mapActors[actorIndex].group;
        wakeMapActors(actorIndex, 0);

        if (group != 0)
        {
            wakeMapActors(std::nullopt, group);
        }
    }

    // An armoured front (self:setArmoredFront) takes its share off a hit from ahead.
    if (actorIndex < m_mapActors.size())
    {
        const MapActorState &front = m_mapActors[actorIndex];
        damage = static_cast<int>(std::lround(float(damage) * m_actorBehaviors.incomingDamageMultiplier(actorIndex,
            {front.preciseX, front.preciseY, front.preciseZ}, front.yawRadians, {sourceX, sourceY, sourceZ})));
    }

    if (actorIndex >= m_mapActors.size())
    {
        return GameplayActorShieldHit{.bodyDamage = damage};
    }

    // A Summoner's Ward Ally on a pet body takes what it can of the hit first; a hit it takes whole leaves no mark.
    if (m_mapActors[actorIndex].petWardHp > 0 && damage > 0)
    {
        damage = SummoningSpell::absorbByWard(m_mapActors[actorIndex].petWardHp, damage);

        if (damage <= 0)
        {
            return GameplayActorShieldHit{.bodyDamage = 0, .absorbed = true};
        }
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (!m_actorShields.active() && !m_actorModifiers.active())
    {
        // The damage counts toward the stagger rules (MonsterModifierSet::stagger).
        m_actorModifiers.recordDamage(actorIndex, actor.monsterId, actor.actorId, damage);
        return GameplayActorShieldHit{.bodyDamage = damage};
    }
    GameplayActorShieldHit hit{.bodyDamage = damage};

    if (m_actorShields.active())
    {
        const std::array<float, 3> impact = actorShieldImpactPoint(
            {actor.preciseX, actor.preciseY, actor.preciseZ},
            float(actor.radius),
            float(actor.height),
            {sourceX, sourceY, sourceZ});
        hit = m_actorShields.applyHit(actorIndex, actor.monsterId, damage, shieldTier, &impact, shieldModifiers);
    }

    // A blinking monster may blink away from the hit (GameplayActorModifiers).
    m_actorModifiers.observeHit(actorIndex, actor.monsterId, actor.actorId, {sourceX, sourceY, sourceZ},
        hit.bodyDamage > 0 || hit.shieldDamage > 0.0f, hit.broke);
    m_actorModifiers.recordDamage(actorIndex, actor.monsterId, actor.actorId, hit.bodyDamage);
    return hit;
}

bool OutdoorWorldRuntime::monsterNeverStaggers(int16_t monsterId) const
{
    const MonsterModifierSet *pModifiers =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(monsterId) : nullptr;
    return pModifiers != nullptr && pModifiers->neverStaggers;
}

void OutdoorWorldRuntime::attachTrueAim(
    uint32_t firstProjectileId,
    const MapActorState &actor,
    ActorAiTargetKind targetKind,
    size_t targetActorIndex,
    uint32_t spellId)
{
    using TargetKind = GameplayProjectileService::ProjectileHoming::TargetKind;
    const MonsterModifierSet *pModifiers =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(actor.monsterId) : nullptr;

    // Without true aim, the rules may let missiles at the party keep their aim while it moves slowly (MAW).
    if (pModifiers == nullptr || !pModifiers->trueAim)
    {
        const float lockRate = gameRulesFor(m_pParty).combat.monsterMissileHomingLockRate(spellId);

        if (lockRate > 0.0f && targetKind == ActorAiTargetKind::Party)
        {
            GameplayProjectileService::ProjectileHoming homing = {};
            homing.targetKind = TargetKind::Party;
            homing.turnRadiansPerSecond = 1000.0f;
            homing.lockRadiansPerSecond = lockRate;
            projectileService().attachHoming(firstProjectileId, actor.actorId, homing);
        }

        return;
    }

    std::optional<GameplayProjectileService::ProjectileHoming> homing;

    if (targetKind == ActorAiTargetKind::Party)
    {
        homing = trueAimProjectileHoming(pModifiers, TargetKind::Party, static_cast<size_t>(-1), 0);
    }
    else if (targetKind == ActorAiTargetKind::Actor && targetActorIndex < m_mapActors.size())
    {
        homing = trueAimProjectileHoming(
            pModifiers, TargetKind::Actor, targetActorIndex, m_mapActors[targetActorIndex].actorId);
    }

    if (homing)
    {
        projectileService().attachHoming(firstProjectileId, actor.actorId, *homing);
    }
}

bool OutdoorWorldRuntime::steerOutdoorHomingProjectile(
    ProjectileState &projectile,
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ)
{
    using TargetKind = GameplayProjectileService::ProjectileHoming::TargetKind;
    const GameplayProjectileService::ProjectileHoming &homing = *projectile.homing;
    std::optional<GameplayWorldPoint> target;

    if (homing.targetKind == TargetKind::Party)
    {
        // Where the actors aim at the party.
        target = GameplayWorldPoint{partyX, partyY, partyZ + PartyTargetHeightOffset};
    }
    else if (homing.targetActorIndex < m_mapActors.size())
    {
        const MapActorState &actor = m_mapActors[homing.targetActorIndex];

        if (actor.actorId == homing.targetActorId && !actor.isDead && actor.currentHp > 0)
        {
            const float aimHeight = homing.targetAimHeight > 0.0f
                ? homing.targetAimHeight
                : std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
            target = GameplayWorldPoint{actor.preciseX, actor.preciseY, actor.preciseZ + aimHeight};
        }
    }

    // An Arcane missile whose monster is gone turns on the nearest other one in sight ahead of where it flies.
    if (!target && homing.targetKind == TargetKind::Actor && homing.retarget && !homing.lost)
    {
        const std::optional<size_t> next = nearestVisibleHostileActor(*this, projectile.x, projectile.y,
            projectile.z, ArcaneSpell::MissilesRetargetRange, std::nullopt,
            std::array<float, 2>{projectile.velocityX, projectile.velocityY});

        if (next && *next < m_mapActors.size())
        {
            const MapActorState &actor = m_mapActors[*next];
            projectile.homing->targetActorIndex = *next;
            projectile.homing->targetActorId = actor.actorId;
            projectile.homing->targetAimHeight = 0.0f;
            const float aimHeight = std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
            target = GameplayWorldPoint{actor.preciseX, actor.preciseY, actor.preciseZ + aimHeight};
        }
    }

    return GameplayProjectileService::steerHomingProjectile(
        projectile, target ? &*target : nullptr, deltaSeconds);
}

bool OutdoorWorldRuntime::debugDamageActorUnattributed(size_t actorIndex, int damage)
{
    if (actorIndex >= m_mapActors.size() || damage <= 0 || isActorUnavailableForCombat(m_mapActors[actorIndex]))
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const int previousHp = actor.currentHp;
    actor.currentHp = std::max(0, previousHp
        - applyActorShieldHit(actorIndex, damage, ShieldAttackTier::Physical, actor.preciseX, actor.preciseY,
            actor.preciseZ + float(actor.height) * 0.5f).bodyDamage);

    if (actor.currentHp <= 0)
    {
        beginOutdoorActorDeath(actorIndex);
    }
    else if (actor.currentHp < previousHp)
    {
        beginMapActorHitReaction(actorIndex);
    }

    return actor.currentHp != previousHp;
}

bool OutdoorWorldRuntime::debugFireActorProjectileAtParty(
    size_t actorIndex,
    GameplayActorAttackAbility ability,
    int damage)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    ActorProjectileRequest request = {};
    request.sourceActorIndex = actorIndex;
    request.ability = ability;
    request.targetKind = ActorAiTargetKind::Party;
    request.spellId = ability == GameplayActorAttackAbility::Spell1 ? actor.spell1Id
        : ability == GameplayActorAttackAbility::Spell2 ? actor.spell2Id : 0;
    request.damage = damage;
    request.damageType = ability == GameplayActorAttackAbility::Attack2 ? actor.attack2DamageType
        : actor.attack1DamageType;
    request.target = {partyX(), partyY(), partyFootZ() + PartyTargetHeightOffset};
    const uint32_t firstProjectileId = projectileService().nextProjectileId();
    applyOutdoorActorProjectileRequest(request);
    return projectileService().nextProjectileId() != firstProjectileId;
}

void OutdoorWorldRuntime::updateActorModifiers(float deltaSeconds)
{
    if (!m_actorModifiers.active())
    {
        return;
    }

    const std::vector<GameplayActorModifiers::BlinkRequest> requests =
        m_actorModifiers.update(deltaSeconds, m_mapActors.size(), [this](size_t actorIndex)
        {
            const MapActorState &actor = m_mapActors[actorIndex];
            return GameplayActorModifiers::ActorFacts{
                .monsterId = actor.monsterId,
                .actorId = actor.actorId,
                .canAct = !actor.isDead && actor.currentHp > 0 && !actor.isInvisible
                    && actor.aiState != ActorAiState::Dying && actor.aiState != ActorAiState::Dead
                    && actor.aiState != ActorAiState::Stunned && actor.aiState != ActorAiState::Attacking
                    && actor.paralyzeRemainingSeconds <= 0.0f,
                .position = {actor.preciseX, actor.preciseY, actor.preciseZ},
            };
        });

    for (const GameplayActorModifiers::BlinkRequest &request : requests)
    {
        m_actorModifiers.finishBlink(request, blinkMapActor(request));
    }
}

bool OutdoorWorldRuntime::blinkMapActor(const GameplayActorModifiers::BlinkRequest &request)
{
    if (request.actorIndex >= m_mapActors.size() || request.pBlink == nullptr)
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[request.actorIndex];
    const float halfHeight = static_cast<float>(actor.height) * 0.5f;
    const std::array<float, 3> fromCenter = {actor.preciseX, actor.preciseY, actor.preciseZ + halfHeight};
    const std::vector<std::array<float, 3>> candidates = GameplayActorModifiers::blinkCandidates(request, 16);

    // Spots that keep the threat in sight first, then any free spot.
    for (int pass = 0; pass < (request.threat ? 2 : 1); ++pass)
    {
        for (const std::array<float, 3> &candidate : candidates)
        {
            const std::optional<std::array<float, 3>> keepSightOf =
                pass == 0 ? request.threat : std::optional<std::array<float, 3>>();

            if (blinkMapActorTo(request.actorIndex, candidate[0], candidate[1], request.pBlink->maxHeightChange,
                    keepSightOf))
            {
                const MapActorState &moved = m_mapActors[request.actorIndex];

                if (m_eventRuntimeState)
                {
                    GameplayActorModifiers::queueBlinkPresentation(*m_eventRuntimeState, *request.pBlink, fromCenter,
                        {moved.preciseX, moved.preciseY, moved.preciseZ + halfHeight});
                }

                return true;
            }
        }
    }

    return false;
}

bool OutdoorWorldRuntime::swapActorPlaces(size_t actorIndex, std::optional<size_t> otherActorIndex)
{
    if (actorIndex >= m_mapActors.size() || isActorUnavailableForCombat(m_mapActors[actorIndex])
        || (otherActorIndex && (*otherActorIndex >= m_mapActors.size() || *otherActorIndex == actorIndex))
        || (!otherActorIndex && m_pPartyRuntime == nullptr))
    {
        return false;
    }

    const MapActorState actor = m_mapActors[actorIndex];

    if (otherActorIndex)
    {
        const MapActorState other = m_mapActors[*otherActorIndex];
        placeMapActor(actorIndex, other.preciseX, other.preciseY, other.preciseZ);
        placeMapActor(*otherActorIndex, actor.preciseX, actor.preciseY, actor.preciseZ);
        return true;
    }

    // The acting party's place (another player's, whose own game moves it: teleportParty keeps the order).
    const float x = partyX();
    const float y = partyY();
    const float z = partyFootZ();
    // A walker takes a flying party's place on the floor under it (it drops there, unhurt); a flier in the air.
    const float actorZ = actor.canFly ? z : eventFloorHeight(x, y, z).value_or(z);

    // A flying party takes a flier's place in the air and flies on; a walker's place on its floor lands it.
    const bool partyFlying = m_actingBody ? m_actingBody->flying : m_pPartyRuntime->partyMovementState().flying;

    if (actor.canFly && partyFlying)
    {
        teleportPartyFlying(actor.preciseX, actor.preciseY, actor.preciseZ);
    }
    else
    {
        teleportParty(actor.preciseX, actor.preciseY, actor.preciseZ);
    }

    placeMapActor(actorIndex, x, y, actorZ);
    return true;
}

bool OutdoorWorldRuntime::pushActor(
    size_t actorIndex, float directionX, float directionY, float distance, ActorPushStagger stagger)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::pushActor(actorIndex, directionX, directionY, distance, stagger));
    }

    if (actorIndex >= m_mapActors.size() || distance <= 0.0f || isActorUnavailableForCombat(m_mapActors[actorIndex])
        || m_mapActors[actorIndex].currentHp <= 0 || m_mapActors[actorIndex].anchored)
    {
        return false;
    }

    // One impulse that the physics step's inertia decay spends over the distance. Force staggers whatever the actor
    // was doing, as MAW's overrides its velocity; Normal asks the ordinary hit-reaction rules (a blow's).
    const float speed = distance * (1.0f - actorInertiaDecayForStep(ActorUpdateStepSeconds)) / ActorUpdateStepSeconds;

    if (stagger != ActorPushStagger::None)
    {
        beginMapActorHitReaction(actorIndex, stagger == ActorPushStagger::Force, false, true);
    }

    // An immobile monster staggers but keeps its place (actorKeepsItsPlace).
    MapActorState &actor = m_mapActors[actorIndex];

    if (actorKeepsItsPlace(actor))
    {
        return true;
    }

    actor.velocityX = directionX * speed;
    actor.velocityY = directionY * speed;
    actor.pushed = true;
    return true;
}

std::optional<float> OutdoorWorldRuntime::actorPartyMeleeReach(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size() || isActorUnavailableForCombat(m_mapActors[actorIndex])
        || m_mapActors[actorIndex].currentHp <= 0)
    {
        return std::nullopt;
    }

    // As the AI's melee range (the gap to the party less the actor's radius only, as OE's), an MM9 walker's its own.
    const MapActorState &actor = m_mapActors[actorIndex];
    const Mm9AiProfile *pMm9Profile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
    const float reach = pMm9Profile != nullptr && pMm9Profile->attackReach > 0.0f
        ? mm9MeleeReach(pMm9Profile->attackReach, false, m_partyCollisionRadius)
        : meleeRangeForCombatTarget(false);
    return float(actor.radius) + reach;
}

bool OutdoorWorldRuntime::interruptActorWindUp(size_t actorIndex, float cooldownSeconds)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::interruptActorWindUp(actorIndex, cooldownSeconds));
    }

    if (actorIndex >= m_mapActors.size() || isActorUnavailableForCombat(m_mapActors[actorIndex])
        || m_mapActors[actorIndex].currentHp <= 0 || m_mapActors[actorIndex].anchored)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    // A game minute is two seconds.
    const double nowSeconds = double(gameMinutes()) * 2.0;

    if (actor.aiState != ActorAiState::Attacking || nowSeconds < actor.windUpInterruptReadySeconds
        || monsterNeverStaggers(actor.monsterId)
        || !m_actorModifiers.allowsStagger(actorIndex, actor.monsterId, actor.actorId, actor.maxHp)
        || !beginMapActorHitReaction(actorIndex, true, false, true))
    {
        return false;
    }

    actor.windUpInterruptReadySeconds = nowSeconds + double(std::max(0.0f, cooldownSeconds));
    return true;
}

void OutdoorWorldRuntime::placeMapActor(size_t actorIndex, float x, float y, float z)
{
    MapActorState &actor = m_mapActors[actorIndex];
    actor.preciseX = x;
    actor.preciseY = y;
    actor.preciseZ = z;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.movementStateInitialized = false;
    resetCrowdSteeringState(actor);
    syncOutdoorActorIntegerPosition(actor);

    if (MapDeltaData *pDeltaData = mapDeltaData(); pDeltaData != nullptr && actorIndex < pDeltaData->actors.size())
    {
        pDeltaData->actors[actorIndex].x = actor.x;
        pDeltaData->actors[actorIndex].y = actor.y;
        pDeltaData->actors[actorIndex].z = actor.z;
    }
}

std::vector<size_t> OutdoorWorldRuntime::lootableCorpseActorIndices() const
{
    std::vector<size_t> actorIndices;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (actor.isDead && !actor.isInvisible && actorShouldLeaveCorpse(m_pMonsterTable, actor)
            && !outdoorMapActorCorpseWasConsumed(m_mapActorCorpseViews, actorIndex))
        {
            actorIndices.push_back(actorIndex);
        }
    }

    return actorIndices;
}

std::vector<size_t> OutdoorWorldRuntime::collectableSpottedWorldItemIndices() const
{
    std::vector<size_t> indices;

    for (size_t index = m_worldItems.size(); index-- > 0;)
    {
        const WorldItemState &worldItem = m_worldItems[index];

        if ((worldItem.attributes & SpriteAttrSpotted) == 0 || !spottableWorldItem(worldItem))
        {
            continue;
        }

        indices.push_back(index);
    }

    return indices;
}

bool OutdoorWorldRuntime::spottableWorldItem(const WorldItemState &worldItem) const
{
    if (worldItem.isExpired || worldItem.semanticLootContainer || worldItem.item.rulesetFields.lootFiltered != 0)
    {
        return false;
    }

    if (!worldItem.semanticPlacedPickup)
    {
        return true;
    }

    const auto sourceIt = std::find_if(
        m_itemSourceData.worldItems.begin(),
        m_itemSourceData.worldItems.end(),
        [&worldItem](const MapWorldItemSource &source)
        {
            return source.sourceId == worldItem.semanticSourceId;
        });
    return sourceIt != m_itemSourceData.worldItems.end() && m_pParty != nullptr
        && worldItemCollectable(*sourceIt, *m_pParty);
}

bool OutdoorWorldRuntime::hasSpottedWorldItems() const
{
    return std::any_of(
        m_worldItems.begin(),
        m_worldItems.end(),
        [](const WorldItemState &worldItem)
        {
            return (worldItem.attributes & SpriteAttrSpotted) != 0 && !worldItem.isExpired;
        });
}

void OutdoorWorldRuntime::unspotWorldItem(size_t worldItemIndex)
{
    if (worldItemIndex < m_worldItems.size())
    {
        m_worldItems[worldItemIndex].attributes &= ~SpriteAttrSpotted;
    }
}

void OutdoorWorldRuntime::updateWorldItemSpotting(float deltaSeconds)
{
    const std::optional<WorldItemSpotting> spotting =
        m_pParty != nullptr ? m_pParty->rules().items.worldItemSpotting() : std::nullopt;

    if (!spotting || m_pPartyRuntime == nullptr)
    {
        return;
    }

    // The ray ends a little above where the item lies, clear of the ground it rests on.
    constexpr float SpotPointHeight = 32.0f;
    const bx::Vec3 eye = {partyX(), partyY(), partyEyeZ()};
    m_worldItemSpotter.update(
        deltaSeconds,
        spotting->outdoorRadius,
        eye,
        m_worldItems.size(),
        [this](size_t index) -> std::optional<bx::Vec3>
        {
            const WorldItemState &worldItem = m_worldItems[index];

            if ((worldItem.attributes & SpriteAttrSpotted) != 0 || worldItem.isExpired
                || worldItem.semanticLootContainer || worldItem.item.rulesetFields.lootFiltered != 0)
            {
                return std::nullopt;
            }

            return bx::Vec3{worldItem.x, worldItem.y, worldItem.z + SpotPointHeight};
        },
        [this](size_t index, const bx::Vec3 &from, const bx::Vec3 &to)
        {
            // Only what the gather key may take is spotted: a placed item its quest hides or locks, or whose pickup
            // runs an event, is tried again on later passes.
            if (spottableWorldItem(m_worldItems[index]) && hasClearOutdoorLineOfSight(from, to))
            {
                m_worldItems[index].attributes |= SpriteAttrSpotted;
            }
        });
}

bool OutdoorWorldRuntime::openActorCorpseView(size_t actorIndex)
{
    return openMapActorCorpseView(actorIndex);
}

bx::Vec3 OutdoorWorldRuntime::lootGatherSpot() const
{
    constexpr float SightHeight = 48.0f;
    constexpr float MaxRise = 64.0f;
    constexpr float MaxDrop = 256.0f;
    const float partyFoot = partyFootZ();
    const float yaw = gameplayCameraYawRadians();

    if (m_pOutdoorMapData != nullptr)
    {
        for (const float distance : LootGatherDistances)
        {
            const float x = partyX() + std::cos(yaw) * distance;
            const float y = partyY() + std::sin(yaw) * distance;
            const float z = sampleOutdoorActorPlacementFloorHeight(*m_pOutdoorMapData, x, y, partyFoot + MaxRise, 0.0f);

            if (z <= partyFoot + MaxRise && z >= partyFoot - MaxDrop
                && hasLineOfSight(partyX(), partyY(), partyFoot + SightHeight, x, y, z + SightHeight))
            {
                return {x, y, z};
            }
        }
    }

    return {partyX(), partyY(), partyFoot};
}

size_t OutdoorWorldRuntime::gatherCorpsesToParty(size_t maxCount)
{
    if (m_pPartyRuntime == nullptr)
    {
        return 0;
    }

    const bx::Vec3 spot = lootGatherSpot();
    size_t moved = 0;

    for (size_t actorIndex : lootableCorpseActorIndices())
    {
        if (moved >= maxCount)
        {
            break;
        }

        placeMapActor(actorIndex, spot.x, spot.y, spot.z);
        ++moved;
    }

    return moved;
}

size_t OutdoorWorldRuntime::gatherWorldItemsToParty(
    size_t maxCount,
    const std::function<bool(const InventoryItem &)> &gathers)
{
    if (m_pPartyRuntime == nullptr)
    {
        return 0;
    }

    const bx::Vec3 spot = lootGatherSpot();
    size_t moved = 0;

    for (WorldItemState &worldItem : m_worldItems)
    {
        if (moved >= maxCount)
        {
            break;
        }

        if (worldItem.isGold || worldItem.isExpired || worldItem.semanticLootContainer || !gathers(worldItem.item))
        {
            continue;
        }

        worldItem.x = spot.x;
        worldItem.y = spot.y;
        worldItem.z = spot.z;
        worldItem.velocityX = 0.0f;
        worldItem.velocityY = 0.0f;
        worldItem.velocityZ = 0.0f;
        ++moved;
    }

    return moved;
}

bool OutdoorWorldRuntime::liftParty(float height)
{
    if (m_pPartyRuntime == nullptr)
    {
        return false;
    }

    m_pPartyRuntime->lift(height);
    return true;
}

bool OutdoorWorldRuntime::dashParty(float directionX, float directionY, float distance)
{
    if (m_pPartyRuntime == nullptr || distance <= 0.0f)
    {
        return false;
    }

    // A third of a second: MAW's twenty frames.
    constexpr float DashSeconds = 1.0f / 3.0f;
    m_pPartyRuntime->requestDash(directionX * distance / DashSeconds, directionY * distance / DashSeconds, DashSeconds);
    return true;
}

bool OutdoorWorldRuntime::launchParty(float headingRadians, float horizontalSpeed, float verticalSpeed)
{
    if (m_pPartyRuntime == nullptr)
    {
        return false;
    }

    const float verticalScale = std::sqrt(OutdoorMovementGravity / LegacyOutdoorSpecialJumpGravity);
    m_pPartyRuntime->requestSpecialJump(std::cos(headingRadians) * horizontalSpeed,
        std::sin(headingRadians) * horizontalSpeed, verticalSpeed * verticalScale);
    return true;
}

bool OutdoorWorldRuntime::suspendActorShield(size_t actorIndex, float seconds)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::suspendActorShield(actorIndex, seconds));
    }

    return actorIndex < m_mapActors.size()
        && m_actorShields.suspend(actorIndex, m_mapActors[actorIndex].monsterId, seconds);
}

bool OutdoorWorldRuntime::restoreActorShield(size_t actorIndex)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::restoreActorShield(actorIndex));
    }

    return m_actorShields.restore(actorIndex);
}

bool OutdoorWorldRuntime::blinkActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const MonsterModifierSet *pModifiers = m_pMonsterTable->findModifiers(actor.monsterId);

    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    GameplayActorModifiers::BlinkRequest request = {};
    request.actorIndex = actorIndex;
    request.actorId = actor.actorId;
    request.pBlink = pModifiers != nullptr && pModifiers->blink ? &*pModifiers->blink
                                                                : &GameplayActorModifiers::defaultBlink();
    request.origin = {actor.preciseX, actor.preciseY, actor.preciseZ};
    const ActorPartyBody threatBody = actorPartyBody(actor);
    request.threat =
        std::array<float, 3>{threatBody.x, threatBody.y, threatBody.footZ + PartyTargetHeightOffset};
    request.seed = actor.actorId * 0x9e3779b9u ^ m_actorModifiers.blinkCount() * 0x85ebca6bu;
    const bool blinked = blinkMapActor(request);
    m_actorModifiers.finishBlink(request, blinked);
    return blinked;
}

void OutdoorWorldRuntime::updateActorCharges(float deltaSeconds)
{
    if (!m_actorModifiers.chargeActive() && !m_actorModifiers.frenzyActive())
    {
        return;
    }

    const GameplayActorModifiers::ChargeWorld world = chargeWorld();
    const auto facts = [this](size_t actorIndex) { return chargeActorFacts(actorIndex); };
    m_actorModifiers.updateFrenzies(deltaSeconds, m_mapActors.size(), facts, world);
    m_actorModifiers.updateCharges(deltaSeconds, m_mapActors.size(), facts, world);
}

GameplayActorModifiers::ChargeActorFacts OutdoorWorldRuntime::chargeActorFacts(size_t actorIndex) const
{
    const MapActorState &actor = m_mapActors[actorIndex];
    GameplayActorModifiers::ChargeActorFacts facts = {};
    facts.monsterId = actor.monsterId;
    facts.actorId = actor.actorId;
    facts.canAct = !actor.isDead && actor.currentHp > 0 && !actor.isInvisible
        && actor.aiState != ActorAiState::Dying && actor.aiState != ActorAiState::Dead
        && actor.aiState != ActorAiState::Stunned && actor.aiState != ActorAiState::Attacking
        && actor.paralyzeRemainingSeconds <= 0.0f;
    facts.alive = !actor.isDead && actor.currentHp > 0 && actor.aiState != ActorAiState::Dying
        && actor.aiState != ActorAiState::Dead;
    facts.incapacitated = actor.aiState == ActorAiState::Stunned || actor.paralyzeRemainingSeconds > 0.0f;
    facts.healthShare = actor.maxHp > 0 ? float(actor.currentHp) / float(actor.maxHp) : 1.0f;
    facts.hostileToParty = actor.hostileToParty && actor.controlMode == ActorControlMode::None;
    facts.engagesParty = facts.hostileToParty && actor.hasDetectedParty;
    facts.position = {actor.preciseX, actor.preciseY, actor.preciseZ};
    // The party the monster fights (another player's with several players), not the host's wherever it stands.
    const ActorPartyBody target = actorPartyBody(actor);
    facts.partyPosition = {target.x, target.y, target.footZ};
    facts.partyEdgeDistance = std::max(0.0f,
        std::sqrt((target.x - actor.preciseX) * (target.x - actor.preciseX)
            + (target.y - actor.preciseY) * (target.y - actor.preciseY))
            - float(actor.radius) - m_partyCollisionRadius);

    // A post (placed `immobile`, tactics with a leash) dashes no further than its leash.
    if (!actor.spawnedAtRuntime && m_pOutdoorMapDeltaData != nullptr
        && actorIndex < m_pOutdoorMapDeltaData->actors.size() && m_pOutdoorMapDeltaData->actors[actorIndex].immobile)
    {
        facts.leashRadius = m_actorBehaviors.postLeashRadius(actor.monsterId);
        facts.homePosition = {actor.homePreciseX, actor.homePreciseY, actor.homePreciseZ};
    }

    return facts;
}

GameplayActorModifiers::ChargeWorld OutdoorWorldRuntime::chargeWorld()
{
    GameplayActorModifiers::ChargeWorld world = {};
    world.hasLineOfSightToParty = [this](size_t actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        const ActorPartyBody target = actorPartyBody(actor);
        return hasClearOutdoorLineOfSight(
            bx::Vec3{actor.preciseX, actor.preciseY, actor.preciseZ + std::max(24.0f, float(actor.height) * 0.7f)},
            bx::Vec3{target.x, target.y, target.footZ + PartyTargetHeightOffset});
    };
    world.step = [this](size_t actorIndex, float x, float y, float maxHeightChange, float yaw)
    {
        bool blockedByParty = false;

        if (!blinkMapActorTo(actorIndex, x, y, maxHeightChange, std::nullopt, &blockedByParty))
        {
            return blockedByParty ? GameplayActorModifiers::ChargeStepResult::Contact
                                  : GameplayActorModifiers::ChargeStepResult::Blocked;
        }

        m_mapActors[actorIndex].yawRadians = yaw;
        return GameplayActorModifiers::ChargeStepResult::Moved;
    };
    world.handle = [this](const GameplayActorModifiers::ChargeEvent &event) { handleChargeEvent(event); };
    world.detonated = [this](const GameplayActorModifiers::DetonateEvent &event) { handleDetonateEvent(event); };
    world.frenzyRoared = [this](size_t actorIndex, const FrenzyModifier &frenzy)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (m_eventRuntimeState)
        {
            GameplayActorModifiers::queueFrenzyPresentation(*m_eventRuntimeState, frenzy,
                {actor.preciseX, actor.preciseY, actor.preciseZ + float(actor.height) * 0.5f});
        }
    };
    return world;
}

void OutdoorWorldRuntime::handleChargeEvent(const GameplayActorModifiers::ChargeEvent &event)
{
    if (event.actorIndex >= m_mapActors.size() || event.pCharge == nullptr)
    {
        return;
    }

    const MapActorState &actor = m_mapActors[event.actorIndex];
    const std::array<float, 3> center = {actor.preciseX, actor.preciseY, actor.preciseZ + float(actor.height) * 0.5f};

    if (event.kind == GameplayActorModifiers::ChargeEventKind::WindupStarted)
    {
        if (m_eventRuntimeState)
        {
            GameplayActorModifiers::queueChargeWindupPresentation(*m_eventRuntimeState, *event.pCharge, center);
        }

        return;
    }

    // Its script hears how the charge ended (Kore E-3: onChargeEnd).
    m_actorBehaviors.chargeEnded(event.actorIndex, event.kind == GameplayActorModifiers::ChargeEventKind::Hit);

    if (event.kind != GameplayActorModifiers::ChargeEventKind::Hit)
    {
        return;
    }

    // The hit goes through the monster melee impact (armour, the party's reactions) and throws the party back.
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const GameplayActorModifiers::ChargeHit hit = GameplayActorModifiers::chargeHit(*event.pCharge, pStats,
        actor.actorId * 0x9e3779b9u ^ m_actorModifiers.chargeCount() * 0x85ebca6bu);

    // Struck is the player it ran into: the one it charged, or another who stood in the way.
    const PlayerId struckPlayer = nearestPartyPlayer(actor.preciseX, actor.preciseY);

    if (m_pGameplayCombatController != nullptr)
    {
        m_pGameplayCombatController->setRecordingPlayer(struckPlayer);
        m_pGameplayCombatController->recordMonsterMeleeImpact(
            actor.actorId, hit.damage, hit.attackBonus, hit.damageType, hit.ability);
        m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
    }

    // Thrown back is the player struck. Another player's body is its own game's to move, and no order for a throw
    // exists yet: the host's own party is not thrown for it.
    if (m_pPartyRuntime != nullptr && event.pCharge->knockback > 0.0f && struckPlayer == LocalPlayer)
    {
        // The hop goes up at once; its horizontal speed lasts the whole flight (a jump's lasts one frame).
        const std::array<float, 3> impulse = GameplayActorModifiers::chargeKnockbackImpulse(
            event.directionX, event.directionY, event.pCharge->knockback, OutdoorMovementGravity);
        m_pPartyRuntime->requestSpecialJump(0.0f, 0.0f, impulse[2]);
        m_pPartyRuntime->requestDash(impulse[0], impulse[1], 2.0f * impulse[2] / OutdoorMovementGravity);
    }

    if (m_eventRuntimeState)
    {
        GameplayActorModifiers::queueChargeHitPresentation(*m_eventRuntimeState, *event.pCharge, center);
    }
}

void OutdoorWorldRuntime::updateActorDetonations(float deltaSeconds)
{
    if (!m_actorModifiers.detonateActive())
    {
        return;
    }

    // Turn-based: a charge starts on the monster's turn and explodes at the start of its next.
    const std::vector<size_t> *pGrants = m_turnBasedActorFacts.mode != ActorTurnBasedMode::RealTime
        ? &m_turnBasedActorFacts.actionGrantActorIndices
        : nullptr;
    m_actorModifiers.updateDetonations(deltaSeconds, m_mapActors.size(),
        [this](size_t actorIndex) { return chargeActorFacts(actorIndex); }, chargeWorld(), pGrants);
}

void OutdoorWorldRuntime::handleDetonateEvent(const GameplayActorModifiers::DetonateEvent &event)
{
    if (event.actorIndex >= m_mapActors.size() || event.pDetonate == nullptr)
    {
        return;
    }

    const MapActorState &actor = m_mapActors[event.actorIndex];
    const std::array<float, 3> center = {actor.preciseX, actor.preciseY, actor.preciseZ + float(actor.height) * 0.5f};

    // The blast strikes on the next update, as a death blast does (MonsterDeathExplosion.h).
    if (event.kind == GameplayActorModifiers::DetonateEventKind::Exploded)
    {
        if (std::optional<PendingMonsterDeathExplosion> blast = monsterDetonationFor(*this, event.actorIndex))
        {
            m_pendingDeathExplosions.push_back(*blast);
        }
    }

    if (!m_eventRuntimeState)
    {
        return;
    }

    switch (event.kind)
    {
        case GameplayActorModifiers::DetonateEventKind::ChargeStarted:
            GameplayActorModifiers::queueDetonateChargePresentation(
                *m_eventRuntimeState, *event.pDetonate, event.actorIndex, center, float(actor.height));
            break;
        case GameplayActorModifiers::DetonateEventKind::Exploded:
            GameplayActorModifiers::queueDetonateBlastPresentation(
                *m_eventRuntimeState, *event.pDetonate, event.actorIndex, center);
            break;
        case GameplayActorModifiers::DetonateEventKind::Cancelled:
            GameplayActorModifiers::queueDetonateStopPresentation(
                *m_eventRuntimeState, *event.pDetonate, event.actorIndex);
            break;
    }
}

bool OutdoorWorldRuntime::chargeActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    const ActorPartyBody target = actorPartyBody(actor);
    return m_actorModifiers.startCharge(actorIndex, actor.monsterId, actor.actorId,
        {actor.preciseX, actor.preciseY, actor.preciseZ}, {target.x, target.y, target.footZ}, chargeWorld());
}

bool OutdoorWorldRuntime::frenzyActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    return m_actorModifiers.startFrenzy(actorIndex, actor.monsterId, actor.actorId, chargeWorld());
}

bool OutdoorWorldRuntime::detonateActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    return m_actorModifiers.startDetonation(actorIndex, actor.monsterId, actor.actorId, chargeWorld());
}

std::optional<GameplayChargeCounts> OutdoorWorldRuntime::chargeCounts() const
{
    return GameplayChargeCounts{m_actorModifiers.chargeCount(), m_actorModifiers.chargeHitCount(),
        m_actorModifiers.chargeMissCount(), m_actorModifiers.frenzyCount(), m_actorModifiers.detonationCount(),
        m_actorModifiers.detonationBlastCount(), m_actorModifiers.detonationCancelCount()};
}

bool OutdoorWorldRuntime::outdoorBodySpotFree(float x, float y, float z, float radius, float height) const
{
    if (m_pOutdoorMapData == nullptr)
    {
        return true;
    }

    constexpr float StepClearance = 4.0f;
    const float footZ = std::max(z, sampleOutdoorActorPlacementFloorHeight(*m_pOutdoorMapData, x, y, z));
    const float middle = footZ + height * 0.5f;
    std::vector<size_t> faceIndices;
    collectOutdoorFaceCandidates(x - radius, y - radius, x + radius, y + radius, faceIndices);
    // A decoration's collision model (`collision:<id>`, a closed solid): the faces over the body's middle crossed
    // by a line straight up, per model; an odd count holds the body inside it.
    std::unordered_map<size_t, int> crossings;

    for (const size_t faceIndex : faceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(face))
        {
            continue;
        }

        // A wall, or a slope too steep to stand on whatever its type (a glass spire's facets), tested at the body's
        // foot, middle and head.
        if (!face.isWalkable || std::abs(face.normal.z) < 0.7f)
        {
            const float lowest = footZ + StepClearance;
            const float highest = std::max(lowest, footZ + height - 2.0f * radius);

            for (const float bottom : {lowest, (lowest + highest) * 0.5f, highest})
            {
                if (isOutdoorCylinderBlockedByFace(face, x, y, bottom, radius, 2.0f * radius))
                {
                    return false;
                }
            }
        }

        if (face.hasPlane && std::abs(face.normal.z) > 0.001f && face.maxZ > middle
            && face.modelName.rfind("collision:", 0) == 0 && isPointInsideOutdoorPolygon(x, y, face.vertices)
            && calculateOutdoorFaceHeight(face, x, y) > middle)
        {
            ++crossings[face.bModelIndex];
        }
    }

    for (const std::pair<const size_t, int> &model : crossings)
    {
        if (model.second % 2 == 1)
        {
            return false;
        }
    }

    for (const OutdoorDecorationCollision &decoration : m_blinkDecorationColliders)
    {
        if (decoration.radius <= 0 || (decoration.entityIndex < m_hiddenDecorationEntities.size()
            && m_hiddenDecorationEntities[decoration.entityIndex]))
        {
            continue;
        }

        const float reach = radius + float(decoration.radius);
        const float deltaX = float(decoration.worldX) - x;
        const float deltaY = float(decoration.worldY) - y;

        if (deltaX * deltaX + deltaY * deltaY < reach * reach && float(decoration.worldZ) < footZ + height
            && float(decoration.worldZ) + float(decoration.height) > footZ)
        {
            return false;
        }
    }

    return true;
}

bx::Vec3 OutdoorWorldRuntime::freeEncounterSpawnPosition(float x, float y, float z, uint16_t spawnRadius,
    const MonsterTable::MonsterStatsEntry &stats, const MonsterEntry *pMonsterEntry, uint32_t ordinal,
    uint32_t count) const
{
    // Lane SP (2026-11-27): Kreegfall's spawn rings put Brood and Troopers inside skulls and ribs, where they stayed.
    constexpr uint32_t LaterPlaces = 16;
    const uint16_t ringRadius = pMonsterEntry != nullptr ? std::max<uint16_t>(pMonsterEntry->radius, 32) : 32;
    const float bodyRadius = stats.canFly && pMonsterEntry != nullptr && pMonsterEntry->radius > 0
        ? float(pMonsterEntry->radius) : OeNonFlyingActorRadius;
    const float bodyHeight = pMonsterEntry != nullptr && pMonsterEntry->height > 0 ? float(pMonsterEntry->height)
        : bodyRadius * 2.0f + 2.0f;
    const bx::Vec3 first = calculateEncounterSpawnPosition(x, y, z, spawnRadius, ringRadius, ordinal);

    for (uint32_t later = 0; later <= LaterPlaces; ++later)
    {
        const bx::Vec3 place = later == 0 ? first : calculateEncounterSpawnPosition(
            x, y, z, spawnRadius, ringRadius, ordinal + later * std::max<uint32_t>(count, 1));

        if (outdoorBodySpotFree(place.x, place.y, place.z, bodyRadius, bodyHeight))
        {
            return place;
        }
    }

    return first;
}

bool OutdoorWorldRuntime::blinkMapActorTo(
    size_t actorIndex,
    float x,
    float y,
    float maxHeightChange,
    const std::optional<std::array<float, 3>> &keepSightOf,
    bool *pBlockedByParty)
{
    const std::optional<float> spotFootZ =
        checkMapActorSpot(actorIndex, x, y, maxHeightChange, keepSightOf, pBlockedByParty, std::nullopt, nullptr);

    if (!spotFootZ)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const float footZ = *spotFootZ;
    actor.preciseX = x;
    actor.preciseY = y;
    actor.preciseZ = footZ;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.movementStateInitialized = false;
    resetCrowdSteeringState(actor);
    m_actorPathRuntime.resetActor(actorIndex);
    syncOutdoorActorIntegerPosition(actor);

    if (keepSightOf)
    {
        actor.yawRadians = std::atan2((*keepSightOf)[1] - y, (*keepSightOf)[0] - x);
    }

    MapDeltaData *pDeltaData = mapDeltaData();

    if (pDeltaData != nullptr && actorIndex < pDeltaData->actors.size())
    {
        MapDeltaActor &deltaActor = pDeltaData->actors[actorIndex];
        deltaActor.x = actor.x;
        deltaActor.y = actor.y;
        deltaActor.z = actor.z;
    }

    return true;
}

std::optional<float> OutdoorWorldRuntime::checkMapActorSpot(
    size_t actorIndex,
    float x,
    float y,
    float maxHeightChange,
    const std::optional<std::array<float, 3>> &keepSightOf,
    bool *pBlockedByParty,
    std::optional<float> eyeBelowTop,
    int *pSightChecks)
{
    if (actorIndex >= m_mapActors.size() || m_pOutdoorMapData == nullptr)
    {
        return std::nullopt;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0)
    {
        return std::nullopt;
    }

    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const bool canFly = pStats != nullptr ? pStats->canFly : actor.canFly;
    const float radius = static_cast<float>(actor.radius > 0 ? actor.radius : 40);
    const float height = static_cast<float>(actor.height > 0 ? actor.height : 120);
    const float mapHalfExtent = m_pOutdoorMapData->terrainHalfExtent();
    const MapBounds &bounds = m_map.outdoorBounds;

    if (std::abs(x) > mapHalfExtent - radius - 512.0f || std::abs(y) > mapHalfExtent - radius - 512.0f
        || (bounds.enabled
            && (x - radius < float(bounds.minX) || x + radius > float(bounds.maxX)
                || y - radius < float(bounds.minY) || y + radius > float(bounds.maxY))))
    {
        return std::nullopt;
    }

    // The floor under the spot: the highest walkable floor no more than maxHeightChange above the actor's own.
    const auto floorAt = [&](float sampleX, float sampleY, float probeZ, bool &onBModel) -> std::optional<float>
    {
        const OutdoorSupportFloorSample support = sampleOutdoorSupportFloor(
            *m_pOutdoorMapData, sampleX, sampleY, probeZ, 0.0f, std::max(5.0f, radius));

        if (!support.hasFloor)
        {
            return std::nullopt;
        }

        onBModel = support.fromBModel;
        return support.height;
    };
    bool originOnBModel = false;
    const std::optional<float> originFloor = floorAt(actor.preciseX, actor.preciseY, actor.preciseZ + 8.0f,
        originOnBModel);
    const float originFloorZ = originFloor.value_or(actor.preciseZ);
    bool destinationOnBModel = false;
    const std::optional<float> destinationFloor =
        floorAt(x, y, originFloorZ + maxHeightChange + 8.0f, destinationOnBModel);

    if (!destinationFloor || std::abs(*destinationFloor - originFloorZ) > maxHeightChange + 8.0f)
    {
        return std::nullopt;
    }

    if (!canFly && !destinationOnBModel
        && (isOutdoorTerrainWater(*m_pOutdoorMapData, x, y)
            || isOutdoorLandMaskWater(*m_pOutdoorMapData, m_outdoorLandMask, x, y)
            || outdoorTerrainSlopeTooHigh(*m_pOutdoorMapData, x, y)))
    {
        return std::nullopt;
    }

    // A flyer keeps its height above the floor.
    const float footZ = canFly ? std::max(*destinationFloor, *destinationFloor + (actor.preciseZ - originFloorZ))
                               : *destinationFloor;
    constexpr float StepClearance = 4.0f;
    std::vector<size_t> faceIndices;
    collectOutdoorFaceCandidates(x - radius, y - radius, x + radius, y + radius, faceIndices);

    for (size_t faceIndex : faceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];

        if (outdoorFaceBlocksMovement(face) && !face.isWalkable
            && isOutdoorCylinderBlockedByFace(face, x, y, footZ + StepClearance, radius, height - StepClearance))
        {
            return std::nullopt;
        }
    }

    const auto overlaps = [&](float otherX, float otherY, float otherBottom, float otherRadius, float otherHeight)
    {
        const float reach = radius + otherRadius;
        const float deltaX = otherX - x;
        const float deltaY = otherY - y;
        return deltaX * deltaX + deltaY * deltaY < reach * reach
            && otherBottom < footZ + height && otherBottom + otherHeight > footZ;
    };

    for (const OutdoorDecorationCollision &decoration : m_blinkDecorationColliders)
    {
        if (decoration.entityIndex < m_hiddenDecorationEntities.size()
            && m_hiddenDecorationEntities[decoration.entityIndex])
        {
            continue;
        }

        if (overlaps(float(decoration.worldX), float(decoration.worldY), float(decoration.worldZ),
                float(std::max<int16_t>(decoration.radius, 0)), float(decoration.height)))
        {
            return std::nullopt;
        }
    }

    for (size_t otherIndex = 0; otherIndex < m_mapActors.size(); ++otherIndex)
    {
        const MapActorState &other = m_mapActors[otherIndex];

        if (otherIndex != actorIndex && !other.isDead && other.currentHp > 0
            && overlaps(other.preciseX, other.preciseY, other.preciseZ, float(other.radius) + 8.0f,
                float(std::max<uint16_t>(other.height, 1))))
        {
            return std::nullopt;
        }
    }

    // Any player's party stands in the way as the local one does. With several players a party that is down is
    // out of the fight: nothing stops at it.
    bool partyInTheWay = (m_guestBodies.empty() || m_pParty == nullptr || m_pParty->hasActableMember())
        && overlaps(partyX(), partyY(), partyFootZ(), m_partyCollisionRadius + 16.0f, m_partyCollisionHeight);

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        partyInTheWay = partyInTheWay
            || (guest.pParty != nullptr && guest.pParty->hasActableMember()
                && overlaps(guest.body.x, guest.body.y, guest.body.footZ, m_partyCollisionRadius + 16.0f,
                    m_partyCollisionHeight));
    }

    if (partyInTheWay)
    {
        if (pBlockedByParty != nullptr)
        {
            *pBlockedByParty = true;
        }

        return std::nullopt;
    }

    // No blinking through walls, and (when asked) a spot that keeps the threat in sight.
    const bx::Vec3 fromCenter = {actor.preciseX, actor.preciseY, actor.preciseZ + height * 0.5f};
    const bx::Vec3 toCenter = {x, y, footZ + height * 0.5f};

    if (pSightChecks != nullptr)
    {
        ++*pSightChecks;
    }

    if (!hasClearOutdoorLineOfSight(fromCenter, toCenter))
    {
        return std::nullopt;
    }

    if (keepSightOf)
    {
        if (pSightChecks != nullptr)
        {
            ++*pSightChecks;
        }

        const float eyeZ = eyeBelowTop ? mm9EyeZ(footZ, height, *eyeBelowTop) : footZ + std::max(24.0f, height * 0.7f);

        if (!hasClearOutdoorLineOfSight({x, y, eyeZ}, {(*keepSightOf)[0], (*keepSightOf)[1], (*keepSightOf)[2]}))
        {
            return std::nullopt;
        }
    }

    return footZ;
}

void OutdoorWorldRuntime::updateTurnBasedPausedActorAnimations(float deltaSeconds)
{
    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    updateProjectiles(deltaSeconds, partyX(), partyY(), partyFootZ());

    const float animationTickDelta = deltaSeconds * TicksPerSecond;
    const std::vector<bool> inactiveActorMask(m_mapActors.size(), false);

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        // Held by a Time Stop: nothing of it runs, a death it took included.
        if (actor.isInvisible || actor.paralyzeRemainingSeconds > 0.0f || actorTimeStopped(actor))
        {
            continue;
        }

        const float actorTickDelta = m_actorHitFeedback.hitstopActive(actorIndex) ? 0.0f : animationTickDelta;
        const InactiveActorDeathFrame deathFrame = resolveInactiveActorDeathFrame(
            actor.isDead,
            actor.currentHp <= 0,
            actor.currentHp <= 0 && actor.aiState == ActorAiState::Dying,
            actor.actionSeconds,
            deltaSeconds);

        if (deathFrame.action == InactiveActorDeathAction::HoldDead)
        {
            actor.aiState = ActorAiState::Dead;
            actor.animation = ActorAnimation::Dead;
            actor.moveDirectionX = 0.0f;
            actor.moveDirectionY = 0.0f;
            actor.actionSeconds = 0.0f;
            actor.attackImpactTriggered = false;
            continue;
        }

        if (deathFrame.action == InactiveActorDeathAction::MarkDead)
        {
            setMapActorDead(actorIndex, true, false);
            continue;
        }

        if (deathFrame.action != InactiveActorDeathAction::AdvanceDying)
        {
            const bool activePresentation =
                actor.aiState == ActorAiState::Stunned
                || actor.aiState == ActorAiState::Attacking
                || actor.animation == ActorAnimation::GotHit
                || actor.animation == ActorAnimation::AttackMelee
                || actor.animation == ActorAnimation::AttackRanged;

            if (activePresentation && actor.actionSeconds > 0.0f)
            {
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.velocityX = 0.0f;
                actor.velocityY = 0.0f;
                actor.velocityZ = 0.0f;
                actor.animationTimeTicks += actorTickDelta;
                actor.actionSeconds = std::max(0.0f, actor.actionSeconds - deltaSeconds);

                if (actor.actionSeconds <= 0.0f)
                {
                    actor.aiState = ActorAiState::Standing;
                    actor.animation = ActorAnimation::Standing;
                    actor.attackImpactTriggered = false;
                }

                continue;
            }

            if (updateTurnBasedActorWaitingPresentation(
                    actor, partyX(), partyY(), deltaSeconds, m_pActorSpriteFrameTable,
                    actor.hostileToParty || m_actorBehaviors.mm9LoopProfile(actor.monsterId) == nullptr))
            {
                const MonsterTable::MonsterStatsEntry *pStats =
                    m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
                if (pStats != nullptr)
                {
                    pushOutdoorMonsterSound(actorIndex, pStats->boredSoundId, "monster_bored");
                }
            }
            continue;
        }

        spawnBloodSplatForActorIfNeeded(actorIndex);
        actor.aiState = ActorAiState::Dying;
        actor.animation = ActorAnimation::Dying;
        actor.animationTimeTicks += actorTickDelta;
        actor.actionSeconds = deathFrame.actionSeconds;
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
        actor.attackImpactTriggered = false;

        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
        if (pStats != nullptr)
        {
            applyOutdoorActorPhysicsStep(actorIndex, *pStats, inactiveActorMask);
        }

        if (deathFrame.finishedDying)
        {
            setMapActorDead(actorIndex, true, false);
        }
    }
}

size_t OutdoorWorldRuntime::turnBasedPendingWorldActionCount() const
{
    return static_cast<size_t>(
        std::count_if(
            projectileService().projectiles().begin(),
            projectileService().projectiles().end(),
            [](const ProjectileState &projectile)
            {
                return GameplayProjectileService::holdsTurnBasedQueue(projectile);
            }));
}

void OutdoorWorldRuntime::scareNearbyPeasants(float radius, float seconds)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        replicaWorldCall(ReplicaWorldCalls::scareNearbyPeasants(radius, seconds));
        return;
    }

    if (m_pMonsterTable == nullptr)
    {
        return;
    }

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

        if (actor.isDead
            || actor.isInvisible
            || actor.hostileToParty
            || actor.currentHp <= 0
            || actor.paralyzeRemainingSeconds > 0.0f
            || actor.stunRemainingSeconds > 0.0f
            || pStats == nullptr
            || !pStats->hasKind(MonsterKind::Peasant)
            || pStats->movementType == MonsterTable::MonsterMovementType::Stationary
            || length3d(partyX() - actor.preciseX, partyY() - actor.preciseY, partyFootZ() - actor.preciseZ) > radius)
        {
            continue;
        }

        if (actor.yellFleeRemainingSeconds <= 0.0f)
        {
            m_yellFleeingActorIndices.push_back(actorIndex);
        }

        actor.yellFleeRemainingSeconds = std::max(actor.yellFleeRemainingSeconds, seconds);
    }
}

void OutdoorWorldRuntime::updateYellFleeing(float deltaSeconds)
{
    std::erase_if(
        m_yellFleeingActorIndices,
        [this, deltaSeconds](size_t actorIndex)
        {
            if (actorIndex >= m_mapActors.size())
            {
                return true;
            }

            MapActorState &actor = m_mapActors[actorIndex];
            actor.yellFleeRemainingSeconds = std::max(0.0f, actor.yellFleeRemainingSeconds - deltaSeconds);
            return actor.yellFleeRemainingSeconds <= 0.0f;
        });
}

bool OutdoorWorldRuntime::turnBasedActorActionInProgress() const
{
    return std::any_of(
        m_mapActors.begin(),
        m_mapActors.end(),
        [](const MapActorState &actor)
        {
            if (actor.isDead || actor.aiState == ActorAiState::Dead || actor.aiState == ActorAiState::Dying
                || actorTimeStopped(actor))
            {
                return false;
            }

            const bool activeAttackPresentation =
                actor.aiState == ActorAiState::Attacking
                || actor.animation == ActorAnimation::AttackMelee
                || actor.animation == ActorAnimation::AttackRanged;
            return activeAttackPresentation && actor.actionSeconds > 0.0f;
        });
}

void OutdoorWorldRuntime::advanceTurnBasedWorldTime(float seconds)
{
    updateImmolation(seconds);

    if (m_pPartyRuntime != nullptr && seconds > 0.0f)
    {
        m_pPartyRuntime->advanceTurnBasedHazards();

        if (m_pInteractionView != nullptr && !m_pPartyRuntime->movementStatusText().empty())
        {
            m_pInteractionView->setStatusBarEvent(m_pPartyRuntime->movementStatusText());
        }
    }

    if (m_pGameplayActorService == nullptr || m_pMonsterTable == nullptr || seconds <= 0.0f)
    {
        return;
    }

    for (MapActorState &actor : m_mapActors)
    {
        if (actor.isDead || actorTimeStopped(actor))
        {
            continue;
        }

        GameplayActorSpellEffectState state = buildGameplayActorSpellEffectState(actor);
        const bool defaultHostileToParty = m_pMonsterTable->isHostileToParty(
            m_pGameplayActorService->relationMonsterId(actor.monsterId, actor.ally));
        m_pGameplayActorService->updateSpellEffectTimers(state, seconds, defaultHostileToParty);
        applyGameplayActorSpellEffectState(state, actor);
    }

    // A Time Stop counts the turns: its free rounds end with them.
    if (!m_replica)
    {
        updateTimeStop(seconds);
    }

    hideExpiredSummons();
}

void OutdoorWorldRuntime::setGameSpeed(float speed)
{
    m_gameSpeed = std::max(1.0f, speed);
}

void OutdoorWorldRuntime::setTurnBasedActorMode(ActorTurnBasedMode mode)
{
    const bool enteringWait =
        mode == ActorTurnBasedMode::MoveOnly && m_turnBasedActorFacts.mode != ActorTurnBasedMode::MoveOnly;
    m_turnBasedActorFacts.mode = mode;

    // Like the original, standing actors decide afresh when the wait stage starts instead of finishing a stand
    // timer chosen while they were held.
    if (enteringWait)
    {
        for (MapActorState &actor : m_mapActors)
        {
            if (!actor.isDead
                && actor.aiState == ActorAiState::Standing
                && actor.stunRemainingSeconds <= 0.0f
                && actor.paralyzeRemainingSeconds <= 0.0f)
            {
                actor.actionSeconds = 0.0f;
                actor.idleDecisionSeconds = 0.0f;
            }
        }
    }

    if (mode == ActorTurnBasedMode::RealTime)
    {
        m_turnBasedActorFacts.actionGrantActorIndices.clear();
    }
}

void OutdoorWorldRuntime::grantTurnBasedActorAction(size_t actorIndex)
{
    // A monster Time Stop holds loses its turn.
    if (actorIndex < m_mapActors.size() && !actorTimeStopped(m_mapActors[actorIndex]))
    {
        m_turnBasedActorFacts.actionGrantActorIndices.push_back(actorIndex);
    }
}

bool OutdoorWorldRuntime::turnBasedActorActionGrantPending() const
{
    return !m_turnBasedActorFacts.actionGrantActorIndices.empty();
}

int OutdoorWorldRuntime::turnBasedActorRecoveryTicks(size_t actorIndex) const
{
    const MapActorState *pActor = mapActorState(actorIndex);
    const MonsterTable::MonsterStatsEntry *pStats =
        pActor != nullptr && m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(pActor->monsterId) : nullptr;
    const int recoveryTicks = pStats != nullptr ? pStats->recovery : 100;
    return pActor != nullptr && pActor->slowRemainingSeconds > 0.0f ? recoveryTicks * 2 : recoveryTicks;
}

void OutdoorWorldRuntime::setActorAttackCooldownSeconds(size_t actorIndex, float seconds)
{
    if (actorIndex < m_mapActors.size())
    {
        m_mapActors[actorIndex].attackCooldownSeconds = std::max(0.0f, seconds);
    }
}

void OutdoorWorldRuntime::stopTurnBasedActorMovement()
{
    size_t stoppedActors = 0;
    size_t skippedTerminalActors = 0;

    for (MapActorState &actor : m_mapActors)
    {
        if (actor.isDead || actor.aiState == ActorAiState::Dead || actor.aiState == ActorAiState::Dying)
        {
            ++skippedTerminalActors;
            continue;
        }

        const bool activeAttackPresentation =
            actor.aiState == ActorAiState::Attacking
            || actor.animation == ActorAnimation::AttackMelee
            || actor.animation == ActorAnimation::AttackRanged;
        if (activeAttackPresentation && actor.actionSeconds > 0.0f)
        {
            actor.moveDirectionX = 0.0f;
            actor.moveDirectionY = 0.0f;
            actor.velocityX = 0.0f;
            actor.velocityY = 0.0f;
            actor.velocityZ = 0.0f;
            ++skippedTerminalActors;
            continue;
        }

        if (actor.aiState != ActorAiState::Standing
            || actor.animation != ActorAnimation::Standing
            || actor.velocityX != 0.0f
            || actor.velocityY != 0.0f
            || actor.velocityZ != 0.0f
            || actor.moveDirectionX != 0.0f
            || actor.moveDirectionY != 0.0f
            || actor.actionSeconds != 0.0f)
        {
            ++stoppedActors;
        }

        actor.aiState = ActorAiState::Standing;
        actor.animation = ActorAnimation::Standing;
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
        actor.velocityZ = 0.0f;
        actor.actionSeconds = 0.0f;
        actor.attackImpactTriggered = false;
    }

    GAMEPLAY_DEBUG_TRACE(
        "turn_based_outdoor_stop_actor_movement actor_count=" + std::to_string(m_mapActors.size())
        + " stopped=" + std::to_string(stoppedActors)
        + " skipped_terminal=" + std::to_string(skippedTerminalActors));
}

void OutdoorWorldRuntime::runPendingScriptedActorArrivals()
{
    if (!m_eventRuntimeState || m_eventRuntimeState->pendingActorArrivals.empty())
    {
        return;
    }

    std::vector<EventRuntimeState::ScriptedActorArrival> arrivals;
    arrivals.swap(m_eventRuntimeState->pendingActorArrivals);

    for (const EventRuntimeState::ScriptedActorArrival &arrival : arrivals)
    {
        EventRuntimeState::ActiveHookContext hookContext = {};
        hookContext.actorIndex = arrival.actorIndex;
        const std::optional<EventRuntimeState::ActiveHookContext> previousHookContext =
            m_eventRuntimeState->activeHookContext;
        m_eventRuntimeState->activeHookContext = std::move(hookContext);
        size_t previousMessageCount = m_eventRuntimeState->messages.size();
        executeMapEvent(arrival.eventId, previousMessageCount);
        m_eventRuntimeState->activeHookContext = previousHookContext;
    }
}

void OutdoorWorldRuntime::updateWorld(float deltaSeconds)
{
    if (m_pWorldFxSystem != nullptr)
    {
        m_pWorldFxSystem->updateWhirlwindLoop(deltaSeconds);
    }

    for (const ReplicaWorldLook &look : std::exchange(m_guestWorldLooks, {}))
    {
        showSpellAreaVisual(look);
    }

    // In turn-based combat the aura burns only by each completed turn's game time (advanceTurnBasedWorldTime), as the
    // original burns it from the turn's timed effects; wall-clock time on the party's turn must not burn monsters.
    // A replica's host burns, triggers and scripts; here the map only shows.
    if (!m_replica)
    {
        if (m_turnBasedActorFacts.mode == ActorTurnBasedMode::RealTime)
        {
            updateImmolation(deltaSeconds);
        }

        updateOutdoorTriggerVolumes();
        runPendingDestructibleEvents();
        runPendingScriptedActorArrivals();
    }

    if (m_pOutdoorMapDeltaData != nullptr && m_pPartyRuntime != nullptr)
    {
        const OutdoorMapData *pMap = m_pOutdoorMapData;
        updateOutdoorJournalRevealMask(
            pMap != nullptr ? pMap->journalRevealSide() : OutdoorMapData::ClassicJournalRevealSide,
            pMap != nullptr ? pMap->terrainHalfExtent() : 32768.0f,
            *m_pPartyRuntime,
            *m_pOutdoorMapDeltaData);
    }

    updateWorldItemSpotting(deltaSeconds);
    updateLandShade();

    if (!m_eventRuntimeState || m_eventRuntimeState->outdoorModelMechanisms.empty())
    {
        return;
    }

    bool movedAnyMechanism = false;
    bool completedAnyMechanism = false;

    for (const std::pair<const uint32_t, EventRuntimeState::OutdoorModelMechanismDefinition> &entry :
        m_eventRuntimeState->outdoorModelMechanisms)
    {
        std::unordered_map<uint32_t, RuntimeMechanismState>::iterator mechanismIterator =
            m_eventRuntimeState->mechanisms.find(entry.first);

        if (mechanismIterator == m_eventRuntimeState->mechanisms.end())
        {
            continue;
        }

        RuntimeMechanismState &mechanism = mechanismIterator->second;
        const bool wasMoving = mechanism.isMoving;

        if (!mechanism.isMoving)
        {
            mechanism.currentDistance = outdoorMechanismOpenFraction(mechanism, entry.second);
            continue;
        }

        mechanism.timeSinceTriggeredMs += deltaSeconds * 1000.0f;
        const float moveTimeMs = std::max(1.0f, static_cast<float>(entry.second.moveTimeMs));

        if (mechanism.timeSinceTriggeredMs >= moveTimeMs)
        {
            const float elapsedMs = mechanism.timeSinceTriggeredMs;
            mechanism.timeSinceTriggeredMs = 0.0f;
            mechanism.isMoving = false;

            if (mechanism.state == static_cast<uint16_t>(EvtMechanismState::Opening))
            {
                mechanism.state = static_cast<uint16_t>(EvtMechanismState::Open);
            }
            else if (mechanism.state == static_cast<uint16_t>(EvtMechanismState::Closing))
            {
                mechanism.state = static_cast<uint16_t>(EvtMechanismState::Closed);
            }

            queueMechanismCompletionAudio(
                *m_eventRuntimeState,
                outdoorMechanismAudioKey(entry.first),
                entry.second.audio,
                mechanism);

            GAMEPLAY_DEBUG_TRACE(
                "mechanism_completed kind=outdoor_model id=" + std::to_string(entry.first)
                + " state=" + gameplayDebugTraceMechanismStateName(mechanism.state)
                + " elapsed_seconds=" + std::to_string(elapsedMs / 1000.0f)
                + " model=\"" + entry.second.modelName + "\""
                + " bmodel_index=" + std::to_string(entry.second.bmodelIndex)
                + " move_time_ms=" + std::to_string(entry.second.moveTimeMs)
                + " delta=(" + std::to_string(entry.second.dx) + "," + std::to_string(entry.second.dy)
                + "," + std::to_string(entry.second.dz) + ")"
                + " move_party=" + (entry.second.moveParty ? "true" : "false"));
        }

        movedAnyMechanism = true;
        mechanism.currentDistance = outdoorMechanismOpenFraction(mechanism, entry.second);
        completedAnyMechanism = completedAnyMechanism || (wasMoving && !mechanism.isMoving);
    }

    if (movedAnyMechanism)
    {
        m_outdoorMechanismGeometryRefreshAccumulatorSeconds += deltaSeconds;

        if (completedAnyMechanism
            || m_outdoorMechanismGeometryRefreshAccumulatorSeconds >= OutdoorMechanismGeometryRefreshStepSeconds)
        {
            refreshOutdoorModelMechanismGeometry();
            m_outdoorMechanismGeometryRefreshAccumulatorSeconds = 0.0f;
        }
    }
}

void OutdoorWorldRuntime::updateLandShade()
{
    if (m_pOutdoorMapData == nullptr || !m_pOutdoorMapData->lightingData
        || m_pOutdoorMapData->lightingData->landShadeGroups.empty())
    {
        return;
    }

    const uint64_t revision = m_pOutdoorMapDeltaData != nullptr ? m_pOutdoorMapDeltaData->surfaceRevision : 0;

    if (revision == m_landShadeSurfaceRevision)
    {
        return;
    }

    m_landShadeSurfaceRevision = revision;
    OutdoorLightingData &lighting = *m_pOutdoorMapData->lightingData;
    // A group's faces stand at load (the base attributes), so only the map's current flags can hide them.
    const auto hidden = [this](uint32_t faceId)
    {
        return m_pOutdoorMapDeltaData != nullptr && faceId < m_pOutdoorMapDeltaData->faceAttributes.size()
            && hasFaceAttribute(m_pOutdoorMapDeltaData->faceAttributes[faceId], FaceAttribute::Invisible);
    };
    std::vector<bool> applied(lighting.landShadeGroups.size(), false);

    for (size_t group = 0; group < applied.size(); ++group)
    {
        const std::vector<uint32_t> &faceIds = lighting.landShadeGroups[group].faceIds;
        applied[group] = std::all_of(faceIds.begin(), faceIds.end(), hidden);
    }

    lighting.selectLandShade(applied);
}

void OutdoorWorldRuntime::updateImmolation(float deltaSeconds)
{
    // Every player's party that holds the aura burns what stands near that player.
    bool anyBurning = m_pParty != nullptr && m_pParty->partyBuff(PartyBuffId::Immolation) != nullptr;

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        anyBurning = anyBurning
            || (guest.pParty != nullptr && guest.pParty->partyBuff(PartyBuffId::Immolation) != nullptr);
    }

    if (!anyBurning || m_pPartyRuntime == nullptr)
    {
        m_immolationTickAccumulatorGameMinutes = 0.0f;
        return;
    }

    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    m_immolationTickAccumulatorGameMinutes += deltaSeconds * GameMinutesPerRealSecond;

    if (m_immolationTickAccumulatorGameMinutes < ImmolationTickGameMinutes)
    {
        return;
    }

    m_immolationTickAccumulatorGameMinutes = 0.0f;
    ++m_immolationTickSequence;

    if (m_pParty != nullptr)
    {
        const OutdoorMoveState &moveState = m_pPartyRuntime->movementState();
        burnWithImmolation(LocalPlayer, *m_pParty, moveState.x, moveState.y, moveState.footZ);
    }

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.pParty != nullptr)
        {
            burnWithImmolation(guest.player, *guest.pParty, guest.body.x, guest.body.y, guest.body.footZ);
        }
    }
}

void OutdoorWorldRuntime::burnWithImmolation(PlayerId player, const Party &party, float partyX, float partyY, float partyZ)
{
    const PartyBuffState *pBuff = party.partyBuff(PartyBuffId::Immolation);

    if (pBuff == nullptr)
    {
        return;
    }

    const uint32_t spellId = spellIdValue(SpellId::Immolation);
    const uint32_t skillLevel = std::max<uint32_t>(1, pBuff->skillLevel != 0 ? pBuff->skillLevel : pBuff->power);
    const CombatDamageType damageType = GameMechanics::spellCombatDamageType(spellId, m_pSpellTable);
    size_t affectedActors = 0;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size() && affectedActors < ImmolationMaxAffectedActors;
        ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];

        if (isActorUnavailableForCombat(actor))
        {
            continue;
        }

        const float deltaX = actor.preciseX - partyX;
        const float deltaY = actor.preciseY - partyY;
        const float deltaZ = actor.preciseZ - partyZ;

        if (deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ > ImmolationEffectRangeSquared)
        {
            continue;
        }

        if (party.rules().spells.immolationRequiresSight()
            && !hasLineOfSight(partyX, partyY, partyZ + PartyTargetHeightOffset, actor.preciseX, actor.preciseY,
                actor.preciseZ + std::max(24.0f, actor.height * 0.5f)))
        {
            continue;
        }

        ++affectedActors;
        spawnImmediateSpellVisual(
            spellId,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + static_cast<float>(actor.height) * 0.5f,
            true,
            true,
            actorIndex);

        const uint32_t seed =
            actor.actorId * 2654435761u
            ^ m_immolationTickSequence * 2246822519u
            ^ skillLevel * 3266489917u;
        // The party's rules may burn by their own spell damage (MAW).
        const std::optional<int> rulesDamage = party.rules().spells.auraDamage(party, spellId);
        const int damage = rulesDamage ? *rulesDamage : rollImmolationDamage(skillLevel, seed);
        int appliedDamage = damage;
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

        if (pStats != nullptr)
        {
            std::mt19937 rng(seed ^ 0x9e3779b9u);
            appliedDamage = resolveDamageToMonster(
                gameRulesFor(&party).combat,
                damage,
                damageType,
                monsterResistanceForDamageType(*pStats, damageType),
                monsterHourOfPowerResistanceBonus(actor),
                rng,
                actor.rulesetFacts);
        }

        const int beforeHp = actor.currentHp;
        const bool applied =
            applyPartyAttackToMapActor(actorIndex, appliedDamage, partyX, partyY, partyZ, ShieldAttackTier::Spell);

        if (applied && m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->setRecordingPlayer(player);
            m_pGameplayCombatController->recordPartyProjectileActorImpact(
                0,
                pBuff->casterMemberIndex,
                actor.actorId,
                appliedDamage,
                damageType,
                static_cast<int>(spellId),
                true,
                beforeHp > 0 && actor.currentHp <= 0);
            m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
        }
    }
}

void OutdoorWorldRuntime::renderWorld(
    int width,
    int height,
    const GameplayInputFrame &input,
    float deltaSeconds)
{
    if (m_pInteractionView != nullptr)
    {
        m_pInteractionView->render(width, height, input, deltaSeconds);
    }
}

GameplayWorldUiRenderState OutdoorWorldRuntime::gameplayUiRenderState(int width, int height) const
{
    if (m_pInteractionView == nullptr)
    {
        return GameplayWorldUiRenderState{.renderGameplayHud = false};
    }

    return m_pInteractionView->gameplayUiRenderState(width, height);
}

bool OutdoorWorldRuntime::requestTravelAutosave()
{
    return m_pInteractionView != nullptr
        && OutdoorInteractionController::requestTravelAutosave(*m_pInteractionView);
}

void OutdoorWorldRuntime::presentPendingEventDialog(size_t previousMessageCount, bool allowNpcFallbackContent)
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::presentPendingEventDialog(
            *m_pInteractionView,
            previousMessageCount,
            allowNpcFallbackContent);
    }
}

void OutdoorWorldRuntime::handleDialogueCloseRequest()
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::handleDialogueCloseRequest(*m_pInteractionView);
    }
}

void OutdoorWorldRuntime::executeActiveDialogAction()
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::executeActiveDialogAction(*m_pInteractionView);
    }
}

void OutdoorWorldRuntime::openDebugNpcDialogue(uint32_t npcId)
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::openDebugNpcDialogue(*m_pInteractionView, npcId);
    }
}

void OutdoorWorldRuntime::applyGrantedEventItemsToHeldInventory()
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::applyGrantedEventItemsToHeldInventory(*m_pInteractionView);
    }
}

bool OutdoorWorldRuntime::tryTriggerLocalEventById(uint16_t eventId)
{
    if (m_pInteractionView == nullptr)
    {
        return false;
    }

    return OutdoorInteractionController::tryTriggerLocalEventById(*m_pInteractionView, eventId);
}

int OutdoorWorldRuntime::mapId() const
{
    return m_mapId;
}

const std::string &OutdoorWorldRuntime::mapName() const
{
    return m_mapName;
}

const MonsterTable *OutdoorWorldRuntime::monsterTable() const
{
    return m_pMonsterTable;
}

const SpellTable *OutdoorWorldRuntime::spellTable() const
{
    return m_pSpellTable;
}

const MergedBolsterMonsterTable *OutdoorWorldRuntime::mergedBolsterMonsterTable() const
{
    return m_pMergedBolsterMonsterTable;
}

bool OutdoorWorldRuntime::isIndoorMap() const
{
    return m_pOutdoorMapData != nullptr
        && outdoorLocationUsesIndoorGameplay(m_pOutdoorMapData->locationType);
}

bool OutdoorWorldRuntime::reputationTurnsGuards() const
{
    return m_map.reputationTurnsGuards;
}

bool OutdoorWorldRuntime::isUnderwaterMap() const
{
    return m_outdoorWeatherProfile.has_value() && m_outdoorWeatherProfile->underwater;
}

bool OutdoorWorldRuntime::allowsLloydsBeacon() const
{
    return m_map.runtimeRestrictions.allowLloydsBeacon && !m_map.noTeleport;
}

bool OutdoorWorldRuntime::allowsTownPortal() const
{
    return !m_map.noTeleport;
}

bool OutdoorWorldRuntime::allowsRest() const
{
    return m_map.runtimeRestrictions.allowRest;
}

bool OutdoorWorldRuntime::allowsSpellcasting() const
{
    return m_map.runtimeRestrictions.allowsSpellcasting(m_pParty != nullptr && m_pParty->soloRun());
}

bool OutdoorWorldRuntime::allowsMonsterSpellcasting() const
{
    return m_map.runtimeRestrictions.allowsMonsterSpellcasting(m_pParty != nullptr && m_pParty->soloRun());
}

int OutdoorWorldRuntime::spellDamagePercent() const
{
    return m_map.runtimeRestrictions.spellDamagePercent(m_pParty != nullptr && m_pParty->soloRun());
}

const std::vector<uint8_t> *OutdoorWorldRuntime::journalMapFullyRevealedCells() const
{
    return m_pOutdoorMapDeltaData != nullptr ? &m_pOutdoorMapDeltaData->fullyRevealedCells : nullptr;
}

const std::vector<uint8_t> *OutdoorWorldRuntime::journalMapPartiallyRevealedCells() const
{
    return m_pOutdoorMapDeltaData != nullptr ? &m_pOutdoorMapDeltaData->partiallyRevealedCells : nullptr;
}

int OutdoorWorldRuntime::restFoodRequired() const
{
    int foodRequired = 2;

    if (m_pPartyRuntime != nullptr)
    {
        const OutdoorMoveState &moveState = m_pPartyRuntime->movementState();

        if (moveState.supportKind == OutdoorSupportKind::Terrain
            && !moveState.airborne
            && !moveState.supportOnWater
            && m_pOutdoorMapData != nullptr)
        {
            const std::string tilesetName = toLowerCopy(m_pOutdoorMapData->groundTilesetName);

            if (tilesetName.find("grass") != std::string::npos || tilesetName.find("gras") != std::string::npos)
            {
                foodRequired = 1;
            }
            else if (tilesetName.find("desert") != std::string::npos
                     || tilesetName.find("dsrt") != std::string::npos
                     || tilesetName.find("sand") != std::string::npos)
            {
                foodRequired = 5;
            }
            else if (tilesetName.find("snow") != std::string::npos
                     || tilesetName.find("snw") != std::string::npos
                     || tilesetName.find("ice") != std::string::npos
                     || tilesetName.find("swamp") != std::string::npos
                     || tilesetName.find("swmp") != std::string::npos)
            {
                foodRequired = 3;
            }
            else if (tilesetName.find("badland") != std::string::npos || tilesetName.find("bad") != std::string::npos)
            {
                foodRequired = 4;
            }
        }

        const Party &partyState = m_pPartyRuntime->party();

        for (const Character &member : partyState.members())
        {
            constexpr uint32_t DragonRaceId = 5;

            if (member.raceId == DragonRaceId)
            {
                ++foodRequired;
                break;
            }
        }
    }

    return std::max(1, foodRequired);
}

OutdoorWorldRuntime::Snapshot OutdoorWorldRuntime::snapshot() const
{
    Snapshot snapshot = {};
    const GameplayProjectileService::Snapshot projectileSnapshot = projectileService().snapshot();
    snapshot.gameMinutes = m_gameMinutes;
    if (m_pOutdoorMapDeltaData != nullptr)
    {
        snapshot.locationInfo = m_pOutdoorMapDeltaData->locationInfo;
        snapshot.locationTime = m_pOutdoorMapDeltaData->locationTime;
        snapshot.hasLocationTime = true;
    }
    snapshot.atmosphere = m_atmosphereState;
    snapshot.timers = m_timers;
    snapshot.mapActors = m_mapActors;
    snapshot.monsterHealthPlayerCount = uint8_t(m_monsterHealthPlayerCount);
    snapshot.chests = m_chests;
    snapshot.materializedChestViews = m_materializedChestViews;
    snapshot.activeChestView = m_activeChestView;
    snapshot.eventRuntimeState = m_eventRuntimeState;
    if (snapshot.eventRuntimeState)
    {
        clearTransientEventRuntimeState(*snapshot.eventRuntimeState);
    }
    snapshot.actorUpdateAccumulatorSeconds = m_actorUpdateAccumulatorSeconds;
    snapshot.sessionChestSeed = m_sessionChestSeed;
    snapshot.nextActorId = m_nextActorId;
    snapshot.mapActorCorpseViews = m_mapActorCorpseViews;
    snapshot.mapActorRevealedLoot = m_mapActorRevealedLoot;
    snapshot.activeCorpseView = m_activeCorpseView;
    snapshot.worldItems = m_worldItems;
    snapshot.nextWorldItemId = m_nextWorldItemId;
    snapshot.nextProjectileId = projectileSnapshot.nextProjectileId;
    snapshot.nextProjectileImpactId = projectileSnapshot.nextProjectileImpactId;
    snapshot.nextFireSpikeTrapId = projectileSnapshot.nextFireSpikeTrapId;
    snapshot.gameplayOverlayRemainingSeconds = m_gameplayOverlayRemainingSeconds;
    snapshot.gameplayOverlayDurationSeconds = m_gameplayOverlayDurationSeconds;
    snapshot.gameplayOverlayPeakAlpha = m_gameplayOverlayPeakAlpha;
    snapshot.gameplayOverlayColorAbgr = m_gameplayOverlayColorAbgr;
    snapshot.projectiles = projectileSnapshot.projectiles;
    snapshot.projectileImpacts = projectileSnapshot.projectileImpacts;
    snapshot.fireSpikeTraps = m_fireSpikeTraps;
    // Without their triangles, which restoreSnapshot bakes again from the map: they were most of a save's size.
    snapshot.bloodSplats.reserve(m_bloodSplats.size());

    for (const BloodSplatState &splat : m_bloodSplats)
    {
        snapshot.bloodSplats.push_back({splat.sourceActorId, splat.x, splat.y, splat.z, splat.radius, {}});
    }

    snapshot.armageddon = m_armageddonState;
    snapshot.timeStop = m_timeStopState;
    snapshot.hasOutdoorRuntimeSaveParityFields = true;
    if (m_pOutdoorMapDeltaData != nullptr)
    {
        snapshot.fullyRevealedCells = m_pOutdoorMapDeltaData->fullyRevealedCells;
        snapshot.partiallyRevealedCells = m_pOutdoorMapDeltaData->partiallyRevealedCells;
        snapshot.faceAttributes = m_pOutdoorMapDeltaData->faceAttributes;
    }
    snapshot.openedChestFlags.reserve(m_openedChests.size());

    for (bool opened : m_openedChests)
    {
        snapshot.openedChestFlags.push_back(opened ? 1u : 0u);
    }

    snapshot.searchedLootPropSourceIds.assign(
        m_searchableLootPropState.searchedSourceIds.begin(),
        m_searchableLootPropState.searchedSourceIds.end());
    std::sort(snapshot.searchedLootPropSourceIds.begin(), snapshot.searchedLootPropSourceIds.end());

    snapshot.actorBehaviors = m_actorBehaviors.snapshot();
    return snapshot;
}

void OutdoorWorldRuntime::restoreSnapshot(const Snapshot &snapshot)
{
    // The restored monsters may name players who are no longer here: the next assignment names them anew.
    m_actorPartyPlayersAssigned = true;
    m_worldItemSpotter.reset();
    m_pendingMonsterKilledEvents.clear();
    m_pendingDeathExplosions.clear();
    m_actorSightCache.clear();
    m_actorShields.clear();
    m_actorModifiers.clear();
    m_appliedRelationRevision = UINT64_MAX;
    m_landShadeSurfaceRevision = UINT64_MAX;
    m_appliedConditionalHostility.clear();

    std::unordered_map<uint32_t, EventRuntimeState::OutdoorModelMechanismDefinition>
        mapDerivedOutdoorModelMechanisms;

    if (m_eventRuntimeState)
    {
        mapDerivedOutdoorModelMechanisms = m_eventRuntimeState->outdoorModelMechanisms;
    }

    GameplayProjectileService::Snapshot projectileSnapshot = {};
    projectileSnapshot.nextProjectileId = snapshot.nextProjectileId;
    projectileSnapshot.nextProjectileImpactId = snapshot.nextProjectileImpactId;
    projectileSnapshot.nextFireSpikeTrapId = snapshot.nextFireSpikeTrapId;
    projectileSnapshot.projectiles = snapshot.projectiles;
    projectileSnapshot.projectileImpacts = snapshot.projectileImpacts;

    m_gameMinutes = snapshot.gameMinutes;

    if (m_pParty != nullptr)
    {
        m_pParty->setGameMinutes(gameMinutes());
    }

    if (m_pOutdoorMapDeltaData != nullptr)
    {
        m_pOutdoorMapDeltaData->locationInfo = snapshot.locationInfo;
        if (snapshot.hasLocationTime)
        {
            m_pOutdoorMapDeltaData->locationTime = snapshot.locationTime;
        }
    }
    m_atmosphereState = snapshot.atmosphere;
    m_timers = snapshot.timers;
    m_timerDefinitionsInitialized = false;
    m_resetLegacyTimersOnInitialize = false;
    m_mapActors = snapshot.mapActors;
    m_monsterHealthPlayerCount = std::max<size_t>(1, snapshot.monsterHealthPlayerCount);
    // A yell's short flight does not outlive a restored state.
    m_yellFleeingActorIndices.clear();
    for (MapActorState &actor : m_mapActors)
    {
        actor.yellFleeRemainingSeconds = 0.0f;

        // A saved name is the one its game gave; an actor with an NPC goes by that NPC's name as this game's tables
        // give it (a save from before actors took their NPC's name kept the body's row: "Peasant").
        if (actor.uniqueNameId == 0 && actor.mm9RudeId == 0)
        {
            if (std::optional<std::string> npcName = resolveActorNpcName(actor.npcId, m_actorNpcNames))
            {
                actor.displayName = std::move(*npcName);
            }
        }
    }
    m_chests = snapshot.chests;
    m_materializedChestViews = snapshot.materializedChestViews;
    m_activeChestView = snapshot.activeChestView;
    m_waitingPlayerViews.clear();
    m_eventRuntimeState = snapshot.eventRuntimeState;
    if (m_eventRuntimeState)
    {
        m_eventRuntimeState->outdoorModelMechanisms = std::move(mapDerivedOutdoorModelMechanisms);
        m_eventRuntimeState->mapFileName = m_map.fileName;
        setActiveHistoryContinent(*m_eventRuntimeState, m_map.mergedContinentId);
        m_eventRuntimeState->mapWorldId = m_map.worldId;
        clearTransientEventRuntimeState(*m_eventRuntimeState);
        if (m_pParty != nullptr)
        {
            m_pParty->applyGlobalNpcStateTo(*m_eventRuntimeState);
        }
    }
    initializeOutdoorDestructiblesFromMapData();
    m_actorUpdateAccumulatorSeconds = snapshot.actorUpdateAccumulatorSeconds;
    m_immolationTickAccumulatorGameMinutes = 0.0f;
    m_immolationTickSequence = 0;
    m_sessionChestSeed = snapshot.sessionChestSeed;
    m_nextActorId = snapshot.nextActorId;
    m_mapActorCorpseViews = snapshot.mapActorCorpseViews;
    m_mapActorRevealedLoot = snapshot.mapActorRevealedLoot;
    m_corpseLootPending = true;
    m_activeCorpseView = snapshot.activeCorpseView;
    m_worldItems = snapshot.worldItems;
    m_nextWorldItemId = snapshot.nextWorldItemId;
    settleRestingWorldItems();
    m_searchableLootPropState.searchedSourceIds = {
        snapshot.searchedLootPropSourceIds.begin(),
        snapshot.searchedLootPropSourceIds.end()};
    projectileService().restoreSnapshot(projectileSnapshot);
    m_actorBehaviors.restoreSnapshot(snapshot.actorBehaviors);
    m_gameplayOverlayRemainingSeconds = snapshot.gameplayOverlayRemainingSeconds;
    m_gameplayOverlayDurationSeconds = snapshot.gameplayOverlayDurationSeconds;
    m_gameplayOverlayPeakAlpha = snapshot.gameplayOverlayPeakAlpha;
    m_gameplayOverlayColorAbgr = snapshot.gameplayOverlayColorAbgr;
    m_fireSpikeTraps = snapshot.fireSpikeTraps;
    m_bloodSplats.clear();

    for (BloodSplatState splat : snapshot.bloodSplats)
    {
        bakeBloodSplatGeometry(splat);

        if (!splat.vertices.empty())
        {
            m_bloodSplats.push_back(std::move(splat));
        }
    }

    ++m_bloodSplatRevision;
    m_armageddonState = snapshot.armageddon;
    m_timeStopState = snapshot.timeStop;
    m_arcaneHeldActors.clear();
    if (m_pOutdoorMapDeltaData != nullptr
        && (!snapshot.fullyRevealedCells.empty() || !snapshot.partiallyRevealedCells.empty()))
    {
        m_pOutdoorMapDeltaData->fullyRevealedCells = snapshot.fullyRevealedCells;
        m_pOutdoorMapDeltaData->partiallyRevealedCells = snapshot.partiallyRevealedCells;
    }
    if (m_pOutdoorMapDeltaData != nullptr
        && !snapshot.faceAttributes.empty()
        && m_pOutdoorMapDeltaData->faceAttributes != snapshot.faceAttributes)
    {
        m_pOutdoorMapDeltaData->faceAttributes = snapshot.faceAttributes;
        ++m_pOutdoorMapDeltaData->surfaceRevision;
        syncOutdoorFaceGeometryAttributesFromMapDelta();
    }
    resyncOutdoorModelMechanismGeometry();
    m_openedChests.clear();
    m_openedChests.reserve(snapshot.openedChestFlags.size());

    for (uint8_t opened : snapshot.openedChestFlags)
    {
        m_openedChests.push_back(opened != 0);
    }

    m_pendingAudioEvents.clear();
    clearPendingCombatEvents();

    if (!snapshot.hasOutdoorRuntimeSaveParityFields)
    {
        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            refreshOutdoorMapActorAiStaticFields(
                m_mapActors[actorIndex],
                actorIndex,
                m_pOutdoorMapDeltaData,
                m_pMonsterTable,
                m_pSpellTable);
        }
    }

    refreshAtmosphereState();
    applyEventRuntimeState(true);
    applyOutdoorDestructibleStates(false);
    groundMm9LoadedPlacements(false, false);
    refreshRuntimeActorVisualResources();
    // Ruleset numbers follow the game's current difficulty, which may have changed since the map was saved.
    refreshRulesetMonsters();
}

void OutdoorWorldRuntime::stampLastVisitTime()
{
    if (m_pOutdoorMapDeltaData != nullptr)
    {
        m_pOutdoorMapDeltaData->locationTime.lastVisitTime =
            legacyTimerTicksFromGameMinutes(static_cast<double>(m_gameMinutes));
    }
}

void OutdoorWorldRuntime::applyMapReentryReset()
{
    m_timerDefinitionsInitialized = false;
    m_resetLegacyTimersOnInitialize = true;

    for (MapActorState &actor : m_mapActors)
    {
        const bool canAct =
            actor.currentHp > 0
            && actor.aiState != ActorAiState::Dying
            && actor.aiState != ActorAiState::Dead;

        if (!canAct)
        {
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
        actor.preciseX = actor.homePreciseX;
        actor.preciseY = actor.homePreciseY;
        actor.preciseZ = actor.homePreciseZ;
        actor.x = actor.homeX;
        actor.y = actor.homeY;
        actor.z = actor.homeZ;
        actor.currentHp = std::max(1, actor.maxHp);
        actor.aiState = ActorAiState::Standing;
        actor.animation = ActorAnimation::Standing;
        actor.animationTimeTicks = 0.0f;
        actor.actionSeconds = 0.0f;
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
        actor.velocityZ = 0.0f;
        actor.attackImpactTriggered = false;
        resetCrowdSteeringState(actor);

        if (pStats != nullptr)
        {
            applyOeOutdoorActorFloorCorrection(actor, *pStats);
        }

        if (m_outdoorMovementController)
        {
            const float collisionRadius = actorCollisionRadius(actor, pStats);
            actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
                actor.preciseX,
                actor.preciseY,
                actor.preciseZ + GroundSnapHeight,
                collisionRadius);
            actor.movementStateInitialized = true;
            actor.movementState.verticalVelocity = actor.velocityZ;
            syncActorFromMovementState(actor);
            actor.velocityX = 0.0f;
            actor.velocityY = 0.0f;
        }
    }

    if (m_pGameplayProjectileService != nullptr)
    {
        m_pGameplayProjectileService->clearActiveProjectiles();
    }
    m_fireSpikeTraps.clear();

    if (m_pObjectTable != nullptr)
    {
        std::erase_if(
            m_worldItems,
            [this](const WorldItemState &worldItem)
            {
                const ObjectEntry *pObjectEntry = m_pObjectTable->get(worldItem.objectDescriptionId);
                return (worldItem.soundId & 8u) != 0
                    || pObjectEntry == nullptr
                    || (pObjectEntry->flags & ObjectDescUnpickable) != 0;
            });
    }

    if (m_outdoorMovementController && m_pMonsterTable != nullptr)
    {
        const std::vector<bool> activeActorMask(m_mapActors.size(), true);
        m_outdoorMovementController->setActorColliders(
            buildNearbyActorMovementColliders(m_mapActors, activeActorMask, *m_pMonsterTable));
    }
}

std::vector<bool> OutdoorWorldRuntime::hiddenDecorationEntities() const
{
    if (m_pOutdoorMapData == nullptr || !m_eventRuntimeState)
    {
        return {};
    }

    return Game::hiddenDecorationEntities(
        std::span<const OutdoorEntity>(m_pOutdoorMapData->entities),
        m_decorationClearRules,
        m_pOutdoorMapDeltaData != nullptr ? &m_pOutdoorMapDeltaData->decorationFlags : nullptr,
        *m_eventRuntimeState);
}

const std::vector<bool> &OutdoorWorldRuntime::refreshHiddenDecorationEntities()
{
    m_hiddenDecorationEntities = hiddenDecorationEntities();

    if (m_outdoorMovementController)
    {
        m_outdoorMovementController->setHiddenDecorationEntities(m_hiddenDecorationEntities);
    }

    return m_hiddenDecorationEntities;
}

float OutdoorWorldRuntime::gameMinutes() const
{
    return m_gameMinutes;
}

float OutdoorWorldRuntime::currentGameMinutes() const
{
    return gameMinutes();
}

const OutdoorMapData *OutdoorWorldRuntime::mapData() const
{
    return m_pOutdoorMapData;
}

double OutdoorWorldRuntime::shownGameMinutes() const
{
    return m_outdoorWeatherProfile ? heldGameMinutes(m_gameMinutes, m_outdoorWeatherProfile->weatherMap.holdMinuteOfDay)
                                   : m_gameMinutes;
}

int OutdoorWorldRuntime::currentHour() const
{
    int currentHour = static_cast<int>(shownGameMinutes() / 60.0f) % 24;

    if (currentHour < 0)
    {
        currentHour += 24;
    }

    return currentHour;
}

int OutdoorWorldRuntime::currentLocationReputation() const
{
    if (m_pOutdoorMapDeltaData == nullptr)
    {
        return 0;
    }

    return m_pOutdoorMapDeltaData->locationInfo.reputation;
}

void OutdoorWorldRuntime::setCurrentLocationReputation(int reputation)
{
    reputation = clampReputation(reputation);

    if (m_pOutdoorMapDeltaData == nullptr)
    {
        return;
    }

    m_pOutdoorMapDeltaData->locationInfo.reputation = reputation;

    if (m_eventRuntimeState)
    {
        m_eventRuntimeState->currentLocationReputation = reputation;
    }
}

const OutdoorWorldRuntime::AtmosphereState &OutdoorWorldRuntime::atmosphereState() const
{
    return m_atmosphereState;
}

void OutdoorWorldRuntime::setDebugSkyOverrides(const DebugSkyOverrides &overrides)
{
    m_debugSkyOverrides = overrides;
    m_mergedWeatherStateCacheValid = false;
    refreshAtmosphereState();
}

const OutdoorWorldRuntime::DebugSkyOverrides &OutdoorWorldRuntime::debugSkyOverrides() const
{
    return m_debugSkyOverrides;
}

const WeatherRules &OutdoorWorldRuntime::weatherRules() const
{
    static const WeatherRules DefaultRules;
    return m_outdoorWeatherProfile ? m_outdoorWeatherProfile->weatherRules : DefaultRules;
}

WeatherMapSettings OutdoorWorldRuntime::weatherMapSettings() const
{
    if (isMergedWeatherMap() && m_outdoorWeatherProfile->mergedWeatherEnabled)
    {
        return m_outdoorWeatherProfile->weatherMap;
    }

    // No rolled rain or snow, but the map still has a daily calm wind, and ash where weather.yml gives it.
    WeatherMapSettings settings;
    settings.mapId = static_cast<uint32_t>(std::max(m_mapId, 0));

    if (m_outdoorWeatherProfile.has_value())
    {
        const WeatherMapSettings &map = m_outdoorWeatherProfile->weatherMap;
        settings.ashEnabled = map.ashEnabled;
        settings.ashChancePercent = map.ashChancePercent;
        settings.ashLook = map.ashLook;
        settings.snowLook = map.snowLook;
        settings.emberLook = map.emberLook;
        settings.dryLightningPercent = map.dryLightningPercent;

        // Ash that never stops (weather.yml `always: ash`) needs no rain or snow weather.
        if (map.always == PrecipitationKind::Ash)
        {
            settings.always = map.always;
            settings.alwaysPeak = map.alwaysPeak;
        }
        settings.rainColor = map.rainColor;
        settings.lightning = map.lightning;
    }

    return settings;
}

WeatherLightningLook OutdoorWorldRuntime::lightningLook() const
{
    return m_outdoorWeatherProfile.has_value() ? m_outdoorWeatherProfile->weatherMap.lightning : WeatherLightningLook{};
}

bool OutdoorWorldRuntime::isMergedWeatherMap() const
{
    return m_outdoorWeatherProfile.has_value()
        && m_outdoorWeatherProfile->mergedWeatherConfigured
        && m_outdoorWeatherProfile->mergedMapId == static_cast<uint32_t>(std::max(m_mapId, 0));
}

WeatherSample OutdoorWorldRuntime::rolledWeatherAt(double gameMinutes) const
{
    return sampleRolledWeather(weatherRules(), weatherMapSettings(), gameMinutes);
}

WeatherSample OutdoorWorldRuntime::currentWeatherSample()
{
    const WeatherRules &rules = weatherRules();
    const WeatherMapSettings settings = weatherMapSettings();
    WeatherSample sample = sampleRolledWeather(rules, settings, m_gameMinutes);
    const int64_t wetnessMinute = static_cast<int64_t>(std::floor(m_gameMinutes));

    if (wetnessMinute != m_cachedWetnessMinute || m_cachedWetnessMapId != m_mapId)
    {
        m_cachedWetness = sampleWetness(rules, settings, static_cast<double>(wetnessMinute));
        m_cachedWetnessMinute = wetnessMinute;
        m_cachedWetnessMapId = m_mapId;
    }

    sample.wetness = m_cachedWetness;
    bool forced = false;
    const auto hold = [&sample, &rules, &forced](PrecipitationKind kind)
    {
        forced = true;

        if (sample.precipitation != kind)
        {
            sample.precipitation = kind;
            sample.intensity = 0.0f;
        }

        sample.intensity = std::max(sample.intensity, rules.eventIntensity);
        sample.cloudCover = std::max(sample.cloudCover, 0.6f + 0.4f * sample.intensity);
    };
    const auto stop = [&sample](PrecipitationKind kind)
    {
        if (sample.precipitation == kind)
        {
            sample.precipitation = PrecipitationKind::None;
            sample.intensity = 0.0f;
        }
    };

    if (!isMergedWeatherMap() && m_outdoorWeatherProfile.has_value())
    {
        if (m_outdoorWeatherProfile->defaultPrecipitation == OutdoorPrecipitationKind::Snow)
        {
            hold(PrecipitationKind::Snow);
        }
        else if (m_outdoorWeatherProfile->defaultPrecipitation == OutdoorPrecipitationKind::Rain)
        {
            hold(PrecipitationKind::Rain);
        }
    }

    if (m_eventRuntimeState && m_eventRuntimeState->snowEnabled.has_value())
    {
        *m_eventRuntimeState->snowEnabled ? hold(PrecipitationKind::Snow) : stop(PrecipitationKind::Snow);
    }

    if (m_eventRuntimeState && m_eventRuntimeState->rainEnabled.has_value())
    {
        *m_eventRuntimeState->rainEnabled ? hold(PrecipitationKind::Rain) : stop(PrecipitationKind::Rain);
    }

    if (m_debugSkyOverrides.precipitation.has_value())
    {
        forced = true;
        sample.precipitation = *m_debugSkyOverrides.precipitation;
        sample.intensity = sample.precipitation != PrecipitationKind::None
            ? std::clamp(m_debugSkyOverrides.precipitationIntensity, 0.0f, 1.0f) : 0.0f;
        sample.cloudCover = sample.precipitation != PrecipitationKind::None
            ? std::max(sample.cloudCover, 0.6f + 0.4f * sample.intensity) : sample.cloudCover;
    }

    if (forced && sample.precipitation == PrecipitationKind::Rain)
    {
        // Held rain has no rolled history to soak surfaces from; treat it as having fallen for a while.
        sample.wetness = std::max(sample.wetness, std::min(1.0f, sample.intensity * 1.6f));
    }

    sample.storm = sample.precipitation == PrecipitationKind::Rain && sample.intensity >= rules.stormThreshold;
    sample.dryLightning = sample.dryLightning && sample.precipitation != PrecipitationKind::Rain;

    if (m_debugSkyOverrides.storm.has_value())
    {
        sample.storm = *m_debugSkyOverrides.storm && sample.precipitation == PrecipitationKind::Rain;
    }

    if (m_debugSkyOverrides.wind.has_value())
    {
        sample.windX = m_debugSkyOverrides.wind->first;
        sample.windY = m_debugSkyOverrides.wind->second;
    }

    if (isIndoorMap())
    {
        sample = {};
    }

    return sample;
}

void OutdoorWorldRuntime::advanceGameMinutes(float minutes)
{
    if (minutes <= 0.0f)
    {
        return;
    }

    advanceGameMinutesInternal(minutes);
    refreshAtmosphereState();
}

void OutdoorWorldRuntime::advanceGameMinutesInternal(float minutes)
{
    if (minutes <= 0.0f)
    {
        return;
    }

    const int previousWeatherDay = weatherDayIndexForMinutes(m_gameMinutes);
    m_gameMinutes += minutes;
    const int currentWeatherDay = weatherDayIndexForMinutes(m_gameMinutes);

    if (currentWeatherDay > previousWeatherDay)
    {
        applyDailyWeatherRollover(currentWeatherDay);
    }

    if (m_pParty != nullptr)
    {
        m_pParty->setGameMinutes(gameMinutes());
        m_pParty->updateDaysWithoutRest(m_gameMinutes);

        // MM9 hirelings' 28-day wages (MM9 world only: the table is empty elsewhere).
        if (!m_pParty->hirelings().empty() && m_pParty->mm9HirelingTable() != nullptr)
        {
            payMm9HirelingWages(*m_pParty, *m_pParty->mm9HirelingTable());
        }
    }
}

void OutdoorWorldRuntime::applyInitialWeatherProfile()
{
    if (!m_outdoorWeatherProfile.has_value())
    {
        return;
    }

    if (applyMergedWeatherProfile())
    {
        return;
    }

    const OutdoorWeatherProfile &profile = *m_outdoorWeatherProfile;
    applyPrecipitationState(currentWeatherSample());
    m_atmosphereState.redFog = profile.redFog;
    m_atmosphereState.alwaysDark = profile.alwaysDark;
    m_atmosphereState.alwaysLight = profile.alwaysLight;
    m_atmosphereState.hasFogTint = profile.hasFogTint;
    m_atmosphereState.fogTintRed = profile.fogTintRgb[0];
    m_atmosphereState.fogTintGreen = profile.fogTintRgb[1];
    m_atmosphereState.fogTintBlue = profile.fogTintRgb[2];
    m_atmosphereState.underwater = profile.underwater;

    if (profile.alwaysFoggy)
    {
        applyAlwaysFoggyProfile(m_atmosphereState, profile);
        syncAtmosphereStateToMapDelta();
        return;
    }

    if (profile.fogMode == OutdoorFogMode::DailyRandom)
    {
        if (!hasConfiguredFogState(m_atmosphereState))
        {
            applyDailyWeatherRollover(weatherDayIndexForMinutes(m_gameMinutes));
            return;
        }
    }

    syncAtmosphereStateToMapDelta();
}

int OutdoorWorldRuntime::cachedMergedWeatherState(const OutdoorWeatherProfile &profile)
{
    const double shownMinutes = shownGameMinutes();
    const int hourIndex = std::max(0, static_cast<int>(std::floor(shownMinutes / 60.0)));

    if (!m_mergedWeatherStateCacheValid
        || m_cachedMergedWeatherMapId != m_mapId
        || m_cachedMergedWeatherHourIndex != hourIndex)
    {
        m_cachedMergedWeatherState = mergedWeatherStateForProfile(profile, shownMinutes, m_mapId);
        m_cachedMergedWeatherMapId = m_mapId;
        m_cachedMergedWeatherHourIndex = hourIndex;
        m_mergedWeatherStateCacheValid = true;
    }

    return m_cachedMergedWeatherState;
}

int OutdoorWorldRuntime::mergedLadderState(const OutdoorWeatherProfile &profile, const WeatherSample &sample)
{
    const int stateCount = static_cast<int>(profile.mergedSkyTextureNames.size());

    if (m_debugSkyOverrides.mergedWeatherState.has_value() && stateCount > 0)
    {
        return std::clamp(*m_debugSkyOverrides.mergedWeatherState, 0, stateCount - 1);
    }

    if (!profile.mergedWeatherEnabled)
    {
        return cachedMergedWeatherState(profile);
    }

    return weatherLadderState(cachedMergedWeatherState(profile), stateCount, sample,
        profile.weatherRules.stormThreshold);
}

void OutdoorWorldRuntime::applyPrecipitationState(const WeatherSample &sample)
{
    m_atmosphereState.precipitation = sample.precipitation;
    m_atmosphereState.precipitationIntensity = sample.intensity;
    m_atmosphereState.cloudCover = sample.cloudCover;
    m_atmosphereState.windX = sample.windX;
    m_atmosphereState.windY = sample.windY;
    m_atmosphereState.storm = sample.storm;
    m_atmosphereState.dryLightning = sample.dryLightning;
    m_atmosphereState.wetness = sample.wetness;
    const WeatherMapSettings settings = weatherMapSettings();
    const WeatherFogDistances haze = weatherPrecipitationHaze(weatherRules(), sample, &settings);
    m_atmosphereState.hazeWeakDistance = haze.foggy ? haze.weakDistance : 0;
    m_atmosphereState.hazeStrongDistance = haze.foggy ? haze.strongDistance : 0;
    m_atmosphereState.weatherFlags &= ~(MapWeatherSnowing | MapWeatherRaining);

    if (sample.precipitation == PrecipitationKind::Snow)
    {
        m_atmosphereState.weatherFlags |= MapWeatherSnowing;
    }
    else if (sample.precipitation == PrecipitationKind::Rain)
    {
        m_atmosphereState.weatherFlags |= MapWeatherRaining;
    }
}

bool OutdoorWorldRuntime::applyMergedWeatherProfile()
{
    if (!isMergedWeatherMap())
    {
        return false;
    }

    const OutdoorWeatherProfile &profile = *m_outdoorWeatherProfile;
    const WeatherSample sample = currentWeatherSample();
    const int weatherState = mergedLadderState(profile, sample);
    const std::string skyTextureName = mergedSkyTextureNameForProfile(profile, weatherState);

    if (!skyTextureName.empty())
    {
        m_atmosphereState.sourceSkyTextureName = skyTextureName;
        m_atmosphereState.skyTextureName = skyTextureName;
    }

    m_atmosphereState.redFog = profile.redFog;
    m_atmosphereState.alwaysDark = profile.alwaysDark;
    m_atmosphereState.alwaysLight = profile.alwaysLight;
    m_atmosphereState.hasFogTint = profile.hasFogTint;
    m_atmosphereState.fogTintRed = profile.fogTintRgb[0];
    m_atmosphereState.fogTintGreen = profile.fogTintRgb[1];
    m_atmosphereState.fogTintBlue = profile.fogTintRgb[2];
    m_atmosphereState.underwater = profile.underwater;
    applyPrecipitationState(sample);

    if (!profile.mergedWeatherEnabled)
    {
        applyAlwaysFoggyProfile(m_atmosphereState, profile);
        syncAtmosphereStateToMapDelta();
        return false;
    }

    // MMerge fog thickens up the clear-to-storm ladder; clouds and rain move along it smoothly.
    const int stateCount = static_cast<int>(profile.mergedSkyTextureNames.size());
    const float fogPosition = m_debugSkyOverrides.mergedWeatherState.has_value()
        ? static_cast<float>(weatherState)
        : weatherFogLadderPosition(cachedMergedWeatherState(profile), stateCount, sample,
            profile.weatherRules.stormThreshold);
    const WeatherFogDistances fog = weatherLadderFog(fogPosition, stateCount);

    if (fog.foggy)
    {
        m_atmosphereState.weatherFlags |= MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = fog.weakDistance;
        m_atmosphereState.fogStrongDistance = fog.strongDistance;
    }
    else
    {
        m_atmosphereState.weatherFlags &= ~MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = 0;
        m_atmosphereState.fogStrongDistance = 0;
    }

    applyAlwaysFoggyProfile(m_atmosphereState, profile);
    syncAtmosphereStateToMapDelta();
    return true;
}

void OutdoorWorldRuntime::applyDailyWeatherRollover(int weatherDayIndex)
{
    if (!m_outdoorWeatherProfile.has_value())
    {
        return;
    }

    const OutdoorWeatherProfile &profile = *m_outdoorWeatherProfile;

    if (profile.alwaysFoggy)
    {
        applyFogDistances(fallbackFogDistancesForProfile(profile), true);
        return;
    }

    if (profile.mergedWeatherConfigured
        && profile.mergedMapId == static_cast<uint32_t>(std::max(m_mapId, 0))
        && applyMergedWeatherProfile())
    {
        return;
    }

    if (profile.fogMode != OutdoorFogMode::DailyRandom)
    {
        return;
    }

    const int clampedWeatherDayIndex = std::max(weatherDayIndex, 0);
    uint32_t seed = 0x9e3779b9u;
    seed ^= static_cast<uint32_t>(m_mapId) * 2246822519u;
    seed ^= static_cast<uint32_t>(clampedWeatherDayIndex) * 3266489917u;
    std::mt19937 rng(seed);
    const int roll = std::uniform_int_distribution<int>(0, 99)(rng);
    const int smallThreshold = std::max(profile.smallFogChance, 0);
    const int averageThreshold = smallThreshold + std::max(profile.averageFogChance, 0);
    const int denseThreshold = averageThreshold + std::max(profile.denseFogChance, 0);

    if (roll < smallThreshold)
    {
        applyFogDistances(profile.smallFog, true);
        return;
    }

    if (roll < averageThreshold)
    {
        applyFogDistances(profile.averageFog, true);
        return;
    }

    if (roll < denseThreshold)
    {
        applyFogDistances(profile.denseFog, true);
        return;
    }

    applyFogDistances({}, false);
}

void OutdoorWorldRuntime::applyFogDistances(const OutdoorFogDistances &distances, bool foggy)
{
    if (foggy)
    {
        m_atmosphereState.weatherFlags |= MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = std::max(distances.weakDistance, 0);
        m_atmosphereState.fogStrongDistance = std::max(distances.strongDistance, 0);
    }
    else
    {
        m_atmosphereState.weatherFlags &= ~MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = 0;
        m_atmosphereState.fogStrongDistance = 0;
    }

    syncAtmosphereStateToMapDelta();
}

void OutdoorWorldRuntime::syncAtmosphereStateToMapDelta()
{
    if (m_pOutdoorMapDeltaData == nullptr)
    {
        return;
    }

    m_pOutdoorMapDeltaData->locationTime.weatherFlags = m_atmosphereState.weatherFlags;
    m_pOutdoorMapDeltaData->locationTime.fogWeakDistance = m_atmosphereState.fogWeakDistance;
    m_pOutdoorMapDeltaData->locationTime.fogStrongDistance = m_atmosphereState.fogStrongDistance;
}

int OutdoorWorldRuntime::weatherDayIndexForMinutes(float gameMinutes) const
{
    const float safeGameMinutes = std::max(gameMinutes, 0.0f);
    const float shiftedMinutes = safeGameMinutes - 180.0f;
    return static_cast<int>(std::floor(shiftedMinutes / 1440.0f));
}

void OutdoorWorldRuntime::refreshAtmosphereState()
{
    const bool enclosedEnvironment = isIndoorMap();
    m_atmosphereState.directFog = false;
    m_atmosphereState.hasAuthoredFogColor = false;

    if (m_outdoorWeatherProfile.has_value())
    {
        m_atmosphereState.redFog = m_outdoorWeatherProfile->redFog;
        m_atmosphereState.alwaysDark = m_outdoorWeatherProfile->alwaysDark;
        m_atmosphereState.alwaysLight = m_outdoorWeatherProfile->alwaysLight;
        m_atmosphereState.hasFogTint = m_outdoorWeatherProfile->hasFogTint;
        m_atmosphereState.fogTintRed = m_outdoorWeatherProfile->fogTintRgb[0];
        m_atmosphereState.fogTintGreen = m_outdoorWeatherProfile->fogTintRgb[1];
        m_atmosphereState.fogTintBlue = m_outdoorWeatherProfile->fogTintRgb[2];
        m_atmosphereState.underwater = m_outdoorWeatherProfile->underwater;

        applyAlwaysFoggyProfile(m_atmosphereState, *m_outdoorWeatherProfile);

        if (isMergedWeatherMap())
        {
            applyMergedWeatherProfile();
        }
    }

    // Rolled weather, then scene, event and debug overrides; enclosed maps have none.
    const WeatherSample weatherSample = currentWeatherSample();
    applyPrecipitationState(weatherSample);

    if (m_eventRuntimeState && m_eventRuntimeState->outdoorFogWeakDistanceOverride.has_value())
    {
        m_atmosphereState.weatherFlags |= MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = *m_eventRuntimeState->outdoorFogWeakDistanceOverride;
        m_atmosphereState.fogStrongDistance =
            m_eventRuntimeState->outdoorFogStrongDistanceOverride.value_or(m_atmosphereState.fogStrongDistance);
    }

    if (m_debugSkyOverrides.fogDistances.has_value())
    {
        m_atmosphereState.weatherFlags |= MapWeatherFoggy;
        m_atmosphereState.fogWeakDistance = m_debugSkyOverrides.fogDistances->first;
        m_atmosphereState.fogStrongDistance = m_debugSkyOverrides.fogDistances->second;
    }

    const float minutesOfDay = std::fmod(std::max(shownGameMinutes(), 0.0), 1440.0);

    if (minutesOfDay < 300.0f || minutesOfDay >= 1260.0f)
    {
        m_atmosphereState.isNight = true;
        m_atmosphereState.fogDensity = 1.0f;
    }
    else if (minutesOfDay < 360.0f)
    {
        m_atmosphereState.isNight = false;
        m_atmosphereState.fogDensity = (360.0f - minutesOfDay) / 60.0f;
    }
    else if (minutesOfDay < 1200.0f)
    {
        m_atmosphereState.isNight = false;
        m_atmosphereState.fogDensity = 0.0f;
    }
    else if (minutesOfDay < 1260.0f)
    {
        m_atmosphereState.isNight = false;
        m_atmosphereState.fogDensity = (minutesOfDay - 1200.0f) / 60.0f;
    }
    else
    {
        m_atmosphereState.isNight = true;
        m_atmosphereState.fogDensity = 1.0f;
    }

    if (m_atmosphereState.alwaysLight)
    {
        m_atmosphereState.isNight = false;
        m_atmosphereState.fogDensity = 0.0f;
    }
    else if (m_atmosphereState.alwaysDark)
    {
        m_atmosphereState.isNight = true;
        m_atmosphereState.fogDensity = 1.0f;
    }

    if (enclosedEnvironment && !m_atmosphereState.alwaysLight)
    {
        m_atmosphereState.isNight = true;
        m_atmosphereState.fogDensity = 1.0f;
    }

    if (m_outdoorWeatherProfile.has_value())
    {
        applyAuthoredDayNightFogProfile(m_atmosphereState, *m_outdoorWeatherProfile);
    }

    if (isMergedWeatherMap())
    {
        const int weatherState = mergedLadderState(*m_outdoorWeatherProfile, weatherSample);
        const std::string skyTextureName = mergedSkyTextureNameForProfile(*m_outdoorWeatherProfile, weatherState);
        m_atmosphereState.skyTextureName = !skyTextureName.empty()
            ? skyTextureName
            : m_atmosphereState.sourceSkyTextureName;
        m_atmosphereState.weatherSkyTextureName = m_atmosphereState.skyTextureName;

        if (m_outdoorWeatherProfile->mergedCustomSkyTextureName.empty()
            && !m_outdoorWeatherProfile->mergedSkyTextureNames.empty())
        {
            m_atmosphereState.mergedWeatherState = weatherState;
            m_atmosphereState.mergedWeatherStateCount =
                static_cast<int>(m_outdoorWeatherProfile->mergedSkyTextureNames.size());
        }
        else
        {
            m_atmosphereState.mergedWeatherState = -1;
            m_atmosphereState.mergedWeatherStateCount = 0;
        }
    }
    else
    {
        m_atmosphereState.skyTextureName = enclosedEnvironment
            ? m_atmosphereState.sourceSkyTextureName
            : resolveRenderedSkyTextureName(m_atmosphereState.sourceSkyTextureName, minutesOfDay);
        m_atmosphereState.weatherSkyTextureName = m_atmosphereState.sourceSkyTextureName;
        m_atmosphereState.mergedWeatherState = -1;
        m_atmosphereState.mergedWeatherStateCount = 0;
    }

    if (m_mapId == DaggerWoundIslandMapId)
    {
        m_atmosphereState.skyTextureName = "sunsetclouds";
        m_atmosphereState.weatherSkyTextureName = "sunsetclouds";
        m_atmosphereState.mergedWeatherState = -1;
    }

    if (m_eventRuntimeState && m_eventRuntimeState->outdoorSkyTextureOverride.has_value())
    {
        m_atmosphereState.sourceSkyTextureName = *m_eventRuntimeState->outdoorSkyTextureOverride;
        m_atmosphereState.skyTextureName = *m_eventRuntimeState->outdoorSkyTextureOverride;
        m_atmosphereState.weatherSkyTextureName = *m_eventRuntimeState->outdoorSkyTextureOverride;
        m_atmosphereState.mergedWeatherState = -1;
    }

    if (m_debugSkyOverrides.skyTextureName.has_value())
    {
        m_atmosphereState.skyTextureName = *m_debugSkyOverrides.skyTextureName;
        m_atmosphereState.weatherSkyTextureName = *m_debugSkyOverrides.skyTextureName;
        m_atmosphereState.mergedWeatherState = -1;
    }

    if (m_atmosphereState.alwaysLight)
    {
        m_atmosphereState.ambientBrightness = 0.69f;
    }
    else if (enclosedEnvironment)
    {
        m_atmosphereState.ambientBrightness = 0.25f;
    }
    else if (m_atmosphereState.alwaysDark)
    {
        m_atmosphereState.ambientBrightness = 0.15f;
    }
    else
    {
        m_atmosphereState.ambientBrightness = normalizedAmbientBrightness(minutesOfDay);
    }
    const float normalizedBrightness = std::clamp(
        (m_atmosphereState.ambientBrightness - 0.15f) / (0.69f - 0.15f),
        0.0f,
        1.0f);
    // Retain the serialized fields, but apply day/night illumination before local lights in the shaders.
    m_atmosphereState.darknessOverlayAlpha = 0.0f;
    m_atmosphereState.darknessOverlayColorAbgr = 0;

    m_atmosphereState.gameplayOverlayAlpha = 0.0f;
    m_atmosphereState.gameplayOverlayColorAbgr = m_gameplayOverlayColorAbgr;

    if (enclosedEnvironment)
    {
        m_atmosphereState.sunDirectionX = 0.0f;
        m_atmosphereState.sunDirectionY = 0.0f;
        m_atmosphereState.sunDirectionZ = 1.0f;
    }
    else if (minutesOfDay >= 300.0f && minutesOfDay < 1260.0f)
    {
        const float daylightMinutes = minutesOfDay - 300.0f;
        const float sunlightRadians = (daylightMinutes * Pi) / 960.0f;
        m_atmosphereState.sunDirectionX = std::cos(sunlightRadians);
        m_atmosphereState.sunDirectionY = 0.0f;
        m_atmosphereState.sunDirectionZ = std::sin(sunlightRadians);
    }
    else
    {
        m_atmosphereState.sunDirectionX = 0.0f;
        m_atmosphereState.sunDirectionY = 0.0f;
        m_atmosphereState.sunDirectionZ = 1.0f;
    }

    m_atmosphereState.visibilityDistance = DefaultOutdoorVisibilityDistance;

    if (m_atmosphereState.fogStrongDistance > 0 && (m_atmosphereState.weatherFlags & MapWeatherFoggy) != 0)
    {
        m_atmosphereState.visibilityDistance =
            std::min(m_atmosphereState.visibilityDistance, static_cast<float>(m_atmosphereState.fogStrongDistance) * 2.0f);
    }

    if (m_atmosphereState.fogDensity > 0.0f)
    {
        const float dayNightVisibility =
            DefaultOutdoorVisibilityDistance
            - (DefaultOutdoorVisibilityDistance - 24576.0f) * std::min(m_atmosphereState.fogDensity, 1.0f);
        m_atmosphereState.visibilityDistance = std::min(m_atmosphereState.visibilityDistance, dayNightVisibility);
    }

    m_atmosphereState.visibilityDistance = std::max(m_atmosphereState.visibilityDistance, 4096.0f);

    if ((m_atmosphereState.weatherFlags & MapWeatherFoggy) != 0)
    {
        if (m_atmosphereState.hasAuthoredFogColor)
        {
            m_atmosphereState.clearColorAbgr = makeAbgr(
                m_atmosphereState.authoredFogRed,
                m_atmosphereState.authoredFogGreen,
                m_atmosphereState.authoredFogBlue);
        }
        else if (m_atmosphereState.underwater)
        {
            m_atmosphereState.clearColorAbgr = underwaterFogColor();
        }
        else if (m_atmosphereState.isNight)
        {
            if (m_atmosphereState.hasFogTint)
            {
                m_atmosphereState.clearColorAbgr = makeTintedFogColor(
                    48,
                    true,
                    m_atmosphereState.fogTintRed,
                    m_atmosphereState.fogTintGreen,
                    m_atmosphereState.fogTintBlue);
            }
            else if (m_atmosphereState.redFog)
            {
                m_atmosphereState.clearColorAbgr = makeAbgr(64, 24, 24);
            }
            else
            {
                m_atmosphereState.clearColorAbgr = makeAbgr(48, 48, 56);
            }
        }
        else
        {
            const uint8_t fogLevel = static_cast<uint8_t>(std::clamp(
                std::lround((1.0f - m_atmosphereState.fogDensity) * 200.0f + m_atmosphereState.fogDensity * 31.0f),
                0l,
                255l));

            if (m_atmosphereState.hasFogTint)
            {
                m_atmosphereState.clearColorAbgr = makeTintedFogColor(
                    fogLevel,
                    true,
                    m_atmosphereState.fogTintRed,
                    m_atmosphereState.fogTintGreen,
                    m_atmosphereState.fogTintBlue);
            }
            else if (m_atmosphereState.redFog)
            {
                const uint8_t green = static_cast<uint8_t>(std::lround(static_cast<float>(fogLevel) * 0.35f));
                const uint8_t blue = static_cast<uint8_t>(std::lround(static_cast<float>(fogLevel) * 0.35f));
                m_atmosphereState.clearColorAbgr = makeAbgr(fogLevel, green, blue);
            }
            else
            {
                m_atmosphereState.clearColorAbgr = makeAbgr(fogLevel, fogLevel, fogLevel);
            }
        }
    }
    else if (m_atmosphereState.isNight)
    {
        m_atmosphereState.clearColorAbgr = makeAbgr(8, 16, 32);
    }
    else
    {
        const float skyBias = std::clamp(normalizedBrightness, 0.0f, 1.0f);
        const float twilightFactor = std::clamp(m_atmosphereState.fogDensity, 0.0f, 1.0f);
        const float dayRed = 24.0f + skyBias * 76.0f;
        const float dayGreen = 48.0f + skyBias * 96.0f;
        const float dayBlue = 84.0f + skyBias * 132.0f;
        const uint8_t red = static_cast<uint8_t>(std::clamp(
            std::lround(dayRed * (1.0f - twilightFactor) + 112.0f * twilightFactor),
            0l,
            255l));
        const uint8_t green = static_cast<uint8_t>(std::clamp(
            std::lround(dayGreen * (1.0f - twilightFactor) + 60.0f * twilightFactor),
            0l,
            255l));
        const uint8_t blue = static_cast<uint8_t>(std::clamp(
            std::lround(dayBlue * (1.0f - twilightFactor) + 72.0f * twilightFactor),
            0l,
            255l));
        m_atmosphereState.clearColorAbgr = makeAbgr(red, green, blue);
    }
}

void OutdoorWorldRuntime::updateGameplayScreenOverlay(float deltaSeconds)
{
    float overlayAlpha = 0.0f;
    uint32_t overlayColor = m_gameplayOverlayColorAbgr;

    if (m_gameplayOverlayRemainingSeconds > 0.0f && m_gameplayOverlayDurationSeconds > 0.0f)
    {
        m_gameplayOverlayRemainingSeconds = std::max(0.0f, m_gameplayOverlayRemainingSeconds - deltaSeconds);
        const float elapsedSeconds = m_gameplayOverlayDurationSeconds - m_gameplayOverlayRemainingSeconds;
        const float normalizedTime =
            std::clamp(elapsedSeconds / m_gameplayOverlayDurationSeconds, 0.0f, 1.0f);
        overlayAlpha = std::sin(normalizedTime * Pi) * m_gameplayOverlayPeakAlpha;
    }

    if (m_armageddonState.active())
    {
        const float armageddonPulse = 0.55f + 0.45f * std::sin(m_armageddonState.remainingSeconds * 12.0f);
        const float armageddonAlpha = 0.24f + 0.14f * armageddonPulse;

        if (armageddonAlpha >= overlayAlpha)
        {
            overlayAlpha = armageddonAlpha;
            overlayColor = makeAbgr(196, 18, 12);
        }
    }

    m_atmosphereState.gameplayOverlayAlpha = overlayAlpha;
    m_atmosphereState.gameplayOverlayColorAbgr = overlayColor;
}

void OutdoorWorldRuntime::updateActorFrameGlobalEffects(
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ)
{
    updateGameplayScreenOverlay(deltaSeconds);
    updateArmageddon(deltaSeconds, partyX, partyY, partyZ);
    showArcaneHolds();
    showPetLooks(deltaSeconds);

    // Turn-based combat runs a stop down by its turns (advanceTurnBasedWorldTime).
    if (m_turnBasedActorFacts.mode == ActorTurnBasedMode::RealTime)
    {
        updateTimeStop(deltaSeconds);
    }

    m_actorUpdateAccumulatorSeconds =
        std::min(m_actorUpdateAccumulatorSeconds + deltaSeconds, MaxAccumulatedActorUpdateSeconds * m_gameSpeed);
}

std::vector<bool> OutdoorWorldRuntime::selectOutdoorActiveActors(float partyX, float partyY, float partyZ)
{
    std::vector<OutdoorActiveActorCandidate> activeActorCandidates;
    activeActorCandidates.reserve(m_mapActors.size());

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        OutdoorActiveActorCandidate candidate = {};
        candidate.actorIndex = actorIndex;
        candidate.partyPlayer = actor.partyPlayer;
        candidate.eligible = !actor.isDead && !actor.isInvisible;

        if (candidate.eligible)
        {
            const ActorPartyBody body = actorPartyBody(actor, partyX, partyY, partyZ);
            const float deltaX = body.x - actor.preciseX;
            const float deltaY = body.y - actor.preciseY;
            const float deltaZ = body.footZ - actor.preciseZ;
            candidate.distanceToParty = std::sqrt(deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ)
                - static_cast<float>(actor.radius);

            if (candidate.distanceToParty < 0.0f)
            {
                candidate.distanceToParty = 0.0f;
            }
        }

        // An MM9 monster thinks as far as its senses reach (MM9_AI_NATIVE_RE.md section 5.4).
        if (const float mm9Range = mm9PerceptionRangeOf(actorIndex); candidate.eligible && mm9Range > 0.0f)
        {
            candidate.activeRange =
                mm9SenseRange(ActiveActorUpdateRange, mm9Range, GameplayActorService::MaximumPartyEngagementRange);
        }

        // A provoked monster acts until the full-AI range takes it over or it loses the party.
        actor.provokedByParty = actor.provokedByParty
            && candidate.eligible
            && actor.hostileToParty
            && candidate.distanceToParty > ActiveActorUpdateRange
            && candidate.distanceToParty <= HostilityLongRange;
        candidate.provoked = actor.provokedByParty;

        activeActorCandidates.push_back(candidate);
    }

    std::vector<bool> activeActorMask = selectOutdoorActiveActorMask(
        activeActorCandidates,
        m_mapActors.size(),
        MaxActiveActorUpdates,
        ActiveActorUpdateRange);

    // MM8's full AI update sets Nearby on every actor it runs (0x4020de).
    for (size_t actorIndex = 0; actorIndex < activeActorMask.size(); ++actorIndex)
    {
        if (activeActorMask[actorIndex])
        {
            m_mapActors[actorIndex].nearby = true;
        }
    }

    return activeActorMask;
}

bool OutdoorWorldRuntime::cachedActorLineOfSight(
    size_t startActorIndex,
    size_t endActorIndex,
    const bx::Vec3 &start,
    const bx::Vec3 &end) const
{
    constexpr float ReuseDistance = 48.0f;
    constexpr double ReuseSeconds = 0.125;
    // Line of sight is symmetric; endActorIndex SIZE_MAX means the party.
    const uint64_t first = std::min<uint64_t>(startActorIndex, endActorIndex);
    const uint64_t second = std::max<uint64_t>(startActorIndex, endActorIndex);
    const uint64_t key = (first << 32) ^ (second & 0xffffffffu);
    const bool swapped = first != startActorIndex;
    const std::array<float, 3> from = swapped ? std::array<float, 3>{end.x, end.y, end.z}
        : std::array<float, 3>{start.x, start.y, start.z};
    const std::array<float, 3> to = swapped ? std::array<float, 3>{start.x, start.y, start.z}
        : std::array<float, 3>{end.x, end.y, end.z};
    const auto near = [&](const std::array<float, 3> &left, const std::array<float, 3> &right)
    {
        const float dx = left[0] - right[0], dy = left[1] - right[1], dz = left[2] - right[2];
        return dx * dx + dy * dy + dz * dz <= ReuseDistance * ReuseDistance;
    };
    ActorSightCacheEntry &entry = m_actorSightCache[key];
    // Expiry is staggered per pair (0.125-0.23 s) so re-checks of a crowd spread over many AI steps.
    const double lifetime = ReuseSeconds * (1.0 + double(key % 7) / 8.0);
    if (entry.checkedSeconds > 0.0 && m_actorPathRuntimeSeconds - entry.checkedSeconds < lifetime
        && near(entry.start, from) && near(entry.end, to))
    {
        return entry.visible;
    }
    entry.visible = hasClearOutdoorLineOfSight(start, end);
    entry.checkedSeconds = std::max(m_actorPathRuntimeSeconds, 1e-9);
    entry.start = from;
    entry.end = to;
    return entry.visible;
}

ActorAiFrameFacts OutdoorWorldRuntime::collectOutdoorActorAiFrameFacts(
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ,
    const std::vector<bool> &activeActorMask) const
{
    ActorAiFrameFacts facts = {};
    facts.meleeVerticalReach =
        m_pGameplayActorService != nullptr ? m_pGameplayActorService->meleeVerticalReach() : 0.0f;
    facts.partyHitReach = partyHitReach();
    facts.monsterSpellcastingAllowed = allowsMonsterSpellcasting();
    facts.deltaSeconds = deltaSeconds;
    facts.fixedStepSeconds = ActorUpdateStepSeconds;
    facts.party.position = GameplayWorldPoint{partyX, partyY, partyZ};
    facts.party.velocityX = m_actorAiPartyVelocity.velocityX;
    facts.party.velocityY = m_actorAiPartyVelocity.velocityY;
    facts.party.collisionRadius = m_partyCollisionRadius;
    facts.party.collisionHeight = m_partyCollisionHeight;
    facts.party.invisible = m_pParty != nullptr && m_pParty->hasPartyBuff(PartyBuffId::Invisibility);
    facts.party.hasDispellableBuffs = partyHasDispellableBuffs(m_pParty);
    facts.turnBased = m_turnBasedActorFacts;

    // Forget sight results that have not been reused for a second (dead, removed or distant pairs).
    std::erase_if(m_actorSightCache, [&](const auto &entry)
    {
        return m_actorPathRuntimeSeconds - entry.second.checkedSeconds > 1.0;
    });

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        // A monster Time Stop holds does not think, move or act.
        if (actorTimeStopped(m_mapActors[actorIndex]))
        {
            continue;
        }

        const bool active = actorIndex < activeActorMask.size() && activeActorMask[actorIndex];
        const ActorPartyBody body = actorPartyBody(m_mapActors[actorIndex], partyX, partyY, partyZ);
        std::optional<ActorAiFacts> actorFacts =
            collectOutdoorActorAiFacts(actorIndex, active, body.x, body.y, body.footZ);

        if (!actorFacts)
        {
            continue;
        }

        if (body.player != LocalPlayer)
        {
            // Another player's party: where it stands, with the local party's size, and how fast it moves between
            // the places its game tells (for a shot led at it).
            ActorPartyFacts guestParty = facts.party;
            const ActorPartyVelocityTracker guestVelocity = m_guestPartyVelocities.of(body.player);
            guestParty.position = GameplayWorldPoint{body.x, body.y, body.footZ};
            guestParty.velocityX = guestVelocity.velocityX;
            guestParty.velocityY = guestVelocity.velocityY;
            guestParty.invisible = body.pParty != nullptr && body.pParty->hasPartyBuff(PartyBuffId::Invisibility);
            guestParty.hasDispellableBuffs = partyHasDispellableBuffs(body.pParty);
            actorFacts->party = guestParty;
        }

        if (active)
        {
            facts.activeActors.push_back(*actorFacts);
        }
        else
        {
            facts.backgroundActors.push_back(*actorFacts);
        }
    }

    return facts;
}

const Mm9AiPlacementRecord *OutdoorWorldRuntime::mm9PlacementRecord(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return nullptr;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (actor.spawnedAtRuntime)
    {
        return actor.mm9Ai ? &*actor.mm9Ai : nullptr;
    }

    if (m_pOutdoorMapDeltaData != nullptr && actorIndex < m_pOutdoorMapDeltaData->actors.size()
        && m_pOutdoorMapDeltaData->actors[actorIndex].mm9Ai)
    {
        return &*m_pOutdoorMapDeltaData->actors[actorIndex].mm9Ai;
    }

    return nullptr;
}

float OutdoorWorldRuntime::mm9PerceptionRangeOf(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size()
        || m_actorBehaviors.mm9LoopProfile(m_mapActors[actorIndex].monsterId) == nullptr)
    {
        return 0.0f;
    }

    const Mm9AiPlacementRecord *pRecord = mm9PlacementRecord(actorIndex);
    const Mm9AiPlacement placement = pRecord != nullptr ? pRecord->settings : Mm9AiPlacement{};
    return mm9PerceptionRange(placement.sight, placement.hearing, m_mapActors[actorIndex].mm9.partyContact);
}

std::optional<ActorAiFacts> OutdoorWorldRuntime::collectOutdoorActorAiFacts(
    size_t actorIndex,
    bool active,
    float partyX,
    float partyY,
    float partyZ) const
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return std::nullopt;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr)
    {
        return std::nullopt;
    }
    // The party this monster deals with; the position given is already that party's.
    const ActorPartyBody actorParty = actorPartyBody(actor, partyX, partyY, partyZ);
    const auto hasClearOutdoorLineOfSight =
        [this](size_t startActorIndex, size_t endActorIndex, const bx::Vec3 &start, const bx::Vec3 &end) -> bool
    {
        return cachedActorLineOfSight(startActorIndex, endActorIndex, start, end);
    };

    std::vector<OutdoorCombatTargetCandidate> combatCandidates;
    OutdoorTargetFacts combatTarget = {};

    // An MM9 walker that holds the party is offered only the party, and it perceives the party by its placement's
    // sight (a 180 degree view) and hearing through a clear line from its eye to the party's centre, doubled once it
    // has targeted the party (outdoors as far as its senses reach, beyond the world's engagement range; a held actor
    // target is not forced: MM9 maps are BLVs).
    const Mm9AiProfile *pMm9TargetProfile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
    const bool mm9HoldsParty =
        pMm9TargetProfile != nullptr && actor.mm9.targetKind == ActorAiTargetKind::Party;
    const Mm9AiPlacementRecord *pMm9Record = mm9PlacementRecord(actorIndex);
    const Mm9AiPlacement mm9Placement = pMm9Record != nullptr ? pMm9Record->settings : Mm9AiPlacement{};
    std::optional<OutdoorMm9Sight> mm9Sight;
    // D-36: a swimmer outdoors knows whether it and its targets are in water (BaseSwim.inc, AISwimFly): in water it
    // notices only what is in water, and it runs from a target that is not.
    const bool swimmerWaterKnown =
        pMm9TargetProfile != nullptr && pMm9TargetProfile->archetype == Mm9AiArchetype::Swimmer
        && m_pOutdoorMapData != nullptr;
    const bool swimmerInWater = swimmerWaterKnown && outdoorActorInWater(actor);
    const bool swimmerPartyInWater = swimmerWaterKnown && outdoorPartyBodyInWater(actorParty);

    if (pMm9TargetProfile != nullptr)
    {
        mm9Sight = OutdoorMm9Sight{
            .range = mm9PerceptionRange(mm9Placement.sight, mm9Placement.hearing, actor.mm9.partyContact),
            .eyeZ = mm9EyeZ(actor.preciseZ, float(actor.height), pMm9TargetProfile->eyeBelowTop),
            .partyCentreZ = partyZ + m_partyCollisionHeight * 0.5f};
    }

    if (active)
    {
        if (!mm9HoldsParty)
        {
            combatCandidates =
                buildCombatTargetCandidates(
                    m_pGameplayActorService,
                    actor,
                    actorIndex,
                    m_mapActors);

            if (swimmerInWater)
            {
                std::erase_if(combatCandidates, [this, &actor](const OutdoorCombatTargetCandidate &candidate)
                {
                    const bool held = actor.mm9.targetKind == ActorAiTargetKind::Actor
                        && actor.mm9.targetActorIndex == candidate.actorIndex;
                    return !held && candidate.actorIndex < m_mapActors.size()
                        && !outdoorActorInWater(m_mapActors[candidate.actorIndex]);
                });
            }
        }

        combatTarget =
            resolveOutdoorTargetFacts(
                m_pGameplayActorService,
                eventRuntimeState(),
                actor,
                actorIndex,
                combatCandidates,
                partyX,
                partyY,
                partyZ,
                actorParty.pParty != nullptr && actorParty.pParty->hasPartyBuff(PartyBuffId::Invisibility),
                mm9Sight,
                hasClearOutdoorLineOfSight);

        if (pMm9TargetProfile != nullptr && combatTarget.kind == OutdoorTargetKind::Party)
        {
            const Mm9AiPlacement &placement = mm9Placement;
            Mm9PerceptionInput perception = {};
            perception.distance = length3d(
                combatTarget.deltaX, combatTarget.deltaY, mm9Sight->partyCentreZ - mm9Sight->eyeZ);
            perception.lineOfSight = combatTarget.attackLineOfSight;
            perception.inFront = std::cos(actor.yawRadians) * combatTarget.deltaX
                + std::sin(actor.yawRadians) * combatTarget.deltaY > 0.0f;
            perception.sight = placement.sight;
            perception.hearing = placement.hearing;
            perception.doubled = actor.mm9.partyContact;
            const float heldSight = placement.sight * (actor.mm9.partyContact ? 2.0f : 1.0f);
            const bool perceived = actor.mm9.targetKind != ActorAiTargetKind::Actor
                && (mm9HoldsParty ? combatTarget.distanceToTarget <= heldSight
                        : mm9Perceives(perception)
                            && (!swimmerWaterKnown || mm9SwimmerCanTarget(swimmerInWater, swimmerPartyInWater)));

            if (!perceived)
            {
                const bool partyCanSense = combatTarget.partyCanSense;
                const bool partyLineOfSight = combatTarget.partyLineOfSight;
                combatTarget = {};
                combatTarget.partyCanSense = partyCanSense;
                combatTarget.partyLineOfSight = partyLineOfSight;
            }
        }
    }

    if (actor.mm9FleeingFromParty || actor.yellFleeRemainingSeconds > 0.0f)
    {
        const float actorTargetZ = actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
        const float partyTargetZ = partyZ + PartyTargetHeightOffset;
        combatTarget.kind = OutdoorTargetKind::Party;
        combatTarget.actorIndex = static_cast<size_t>(-1);
        combatTarget.targetX = partyX;
        combatTarget.targetY = partyY;
        combatTarget.targetZ = partyTargetZ;
        combatTarget.deltaX = partyX - actor.preciseX;
        combatTarget.deltaY = partyY - actor.preciseY;
        combatTarget.deltaZ = partyTargetZ - actorTargetZ;
        combatTarget.horizontalDistanceToTarget = length2d(combatTarget.deltaX, combatTarget.deltaY);
        combatTarget.distanceToTarget =
            length3d(combatTarget.deltaX, combatTarget.deltaY, combatTarget.deltaZ);
        combatTarget.edgeDistance =
            std::max(0.0f, combatTarget.distanceToTarget - static_cast<float>(actor.radius));
        combatTarget.canSense = true;
        combatTarget.attackLineOfSight = true;
        combatTarget.partyCanSense = true;
    }

    ActorAiFacts facts = {};
    facts.actorIndex = actorIndex;
    facts.actorId = actor.actorId;

    facts.identity.actorId = actor.actorId;
    facts.identity.monsterId = actor.monsterId;
    facts.identity.displayName = actor.displayName;
    facts.identity.group = actor.group;
    facts.identity.ally = actor.ally;
    facts.identity.hostilityType = actor.hostilityType;
    facts.identity.targetPolicy = buildGameplayActorTargetPolicyState(actor);

    if (actor.petKind != SummonedPetKind::None)
    {
        facts.pet = actor.petOrders;
    }

    facts.stats.aiType = actor.aiType;
    facts.stats.monsterLevel = pStats->level;
    facts.stats.currentHp = actor.currentHp;
    facts.stats.maxHp = actor.maxHp;
    facts.stats.armorClass = effectiveMapActorArmorClass(actorIndex);
    facts.stats.radius = actor.radius;
    facts.stats.height = actor.height;
    // Calm actors walk at their calm speed; hostile ones and the party's allies close in faster (audit FMON-2-3).
    facts.stats.moveSpeed = !actor.hostileToParty && !outdoorActorFightsForParty(actor) && actor.calmMoveSpeed != 0
        ? actor.calmMoveSpeed
        : actor.moveSpeed;
    facts.stats.canFly = actor.canFly;
    facts.stats.hasSpell1 = pStats->hasSpell1 || actor.spell1Id != 0;
    facts.stats.hasSpell2 = pStats->hasSpell2 || actor.spell2Id != 0;
    facts.stats.spell1Name = pStats->spell1Name;
    facts.stats.spell2Name = pStats->spell2Name;
    if (actor.spell1Id != 0 && !pStats->hasSpell1 && m_pSpellTable != nullptr)
    {
        if (const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(actor.spell1Id)))
        {
            facts.stats.spell1Name = pSpellEntry->name;
        }
    }
    if (actor.spell2Id != 0 && !pStats->hasSpell2 && m_pSpellTable != nullptr)
    {
        if (const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(actor.spell2Id)))
        {
            facts.stats.spell2Name = pSpellEntry->name;
        }
    }
    facts.stats.attack1DamageType = actor.attack1DamageType;
    facts.stats.attack2DamageType = actor.attack2DamageType;
    facts.stats.spell1Id = actor.spell1Id;
    facts.stats.spell1DamageType = actor.spell1DamageType;
    facts.stats.spell1CastSupported = actor.spell1CastSupported;
    facts.stats.spell2Id = actor.spell2Id;
    facts.stats.spell2DamageType = actor.spell2DamageType;
    facts.stats.spell2CastSupported = actor.spell2CastSupported;
    facts.stats.spell1SkillLevel = actor.spell1SkillLevel;
    facts.stats.spell1SkillMastery = actor.spell1SkillMastery;
    facts.stats.spell2SkillLevel = actor.spell2SkillLevel;
    facts.stats.spell2SkillMastery = actor.spell2SkillMastery;
    facts.stats.spell1UseChance =
        actor.generatedSpell1UseChance > 0 ? actor.generatedSpell1UseChance : pStats->spell1UseChance;
    facts.stats.spell2UseChance =
        actor.generatedSpell2UseChance > 0 ? actor.generatedSpell2UseChance : pStats->spell2UseChance;
    facts.stats.attack2Chance =
        actor.generatedAttack2Chance > 0 ? actor.generatedAttack2Chance : pStats->attack2Chance;
    facts.stats.attack1Damage.diceRolls =
        actor.attack1DamageDiceRolls > 0 ? actor.attack1DamageDiceRolls : pStats->attack1Damage.diceRolls;
    facts.stats.attack1Damage.diceSides =
        actor.attack1DamageDiceSides > 0 ? actor.attack1DamageDiceSides : pStats->attack1Damage.diceSides;
    facts.stats.attack1Damage.bonus = actor.attack1DamageBonus;
    facts.stats.attack2Damage.diceRolls =
        actor.copyAttack1DamageToAttack2
            ? facts.stats.attack1Damage.diceRolls
            : actor.attack2DamageDiceRolls > 0 ? actor.attack2DamageDiceRolls : pStats->attack2Damage.diceRolls;
    facts.stats.attack2Damage.diceSides =
        actor.copyAttack1DamageToAttack2
            ? facts.stats.attack1Damage.diceSides
            : actor.attack2DamageDiceSides > 0 ? actor.attack2DamageDiceSides : pStats->attack2Damage.diceSides;
    facts.stats.attack2Damage.bonus = actor.attack2DamageBonus;
    facts.stats.attackConstraints.attack1IsRanged = pStats->attack1HasMissile;
    facts.stats.attackConstraints.attack2IsRanged = pStats->attack2HasMissile || actor.generatedAttack2IsRanged;
    facts.stats.attack2MissileTypeOverride = actor.generatedAttack2MissileType;
    facts.stats.attackConstraints.blindActive = actor.blindRemainingSeconds > 0.0f;
    facts.stats.attackConstraints.darkGraspActive = actor.darkGraspRemainingSeconds > 0.0f;
    facts.stats.attackConstraints.silenced = actor.silenceRemainingSeconds > 0.0f;
    facts.stats.attackConstraints.spellSilenced = actor.arcane.silenceRemainingSeconds > 0.0f;
    facts.stats.attackConstraints.attack1IsMagical = actor.attack1DamageType != CombatDamageType::Physical;
    facts.stats.attackConstraints.attack2IsMagical = actor.attack2DamageType != CombatDamageType::Physical;
    facts.stats.attackConstraints.rangedCommitAllowed = combatTarget.attackLineOfSight;

    facts.runtime.motionState = actorAiMotionStateFromOutdoor(actor.aiState);
    facts.runtime.animationState = actorAiAnimationStateFromOutdoor(actor.animation);
    facts.runtime.queuedAttackAbility = gameplayAttackAbilityFromOutdoor(actor.queuedAttackAbility);
    facts.runtime.animationTimeTicks = actor.animationTimeTicks;
    facts.runtime.hitstopActive = m_actorHitFeedback.hitstopActive(actorIndex);
    facts.runtime.recoverySeconds = actor.recoverySeconds;
    facts.runtime.attackAnimationSeconds = actor.attackAnimationSeconds;
    const ActorAttackTiming meleeTiming = mapActorAttackTiming(actor, ActorModelManifest::AttackRole::Melee);
    const ActorAttackTiming rangedTiming = mapActorAttackTiming(actor, ActorModelManifest::AttackRole::Ranged);
    const ActorAttackTiming spellTiming = mapActorAttackTiming(actor, ActorModelManifest::AttackRole::Cast);
    facts.runtime.meleeAttackAnimationSeconds = meleeTiming.actionSeconds;
    facts.runtime.rangedAttackAnimationSeconds = rangedTiming.actionSeconds;
    facts.runtime.meleeAttackImpactSeconds = meleeTiming.impactSeconds;
    facts.runtime.rangedAttackImpactSeconds = rangedTiming.impactSeconds;
    facts.runtime.spellAttackAnimationSeconds = spellTiming.actionSeconds;
    facts.runtime.spellAttackImpactSeconds = spellTiming.impactSeconds;
    facts.runtime.meleeAttackSoundDelaySeconds =
        actorAttackSoundDelaySeconds(m_pActorSpriteFrameTable, actor, ActorAnimation::AttackMelee);
    facts.runtime.rangedAttackSoundDelaySeconds =
        actorAttackSoundDelaySeconds(m_pActorSpriteFrameTable, actor, ActorAnimation::AttackRanged);

    // A telegraphed attack's long wind-up (MonsterModifierSet::telegraphedAttack).
    if (const MonsterModifierSet *pTelegraph =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(actor.monsterId) : nullptr;
        pTelegraph != nullptr && pTelegraph->telegraphedAttack)
    {
        applyAttackTelegraph(pTelegraph->telegraphedAttack->meleeSeconds, facts.runtime.meleeAttackAnimationSeconds,
            facts.runtime.meleeAttackImpactSeconds);
        applyAttackTelegraph(pTelegraph->telegraphedAttack->rangedSeconds, facts.runtime.rangedAttackAnimationSeconds,
            facts.runtime.rangedAttackImpactSeconds);
    }
    facts.runtime.boredAnimationSeconds = actorAnimationSeconds(
        m_pActorSpriteFrameTable, actor, ActorAnimation::Bored, 2.0f);
    facts.runtime.fidgetClips =
        actorFidgetClips(m_pMonsterTable != nullptr ? m_pMonsterTable->actorModels() : nullptr, actor.monsterId);
    facts.runtime.convClips =
        actorConvClips(m_pMonsterTable != nullptr ? m_pMonsterTable->actorModels() : nullptr, actor.monsterId);
    facts.runtime.attackCooldownSeconds = actor.attackCooldownSeconds;
    facts.runtime.idleDecisionSeconds = actor.idleDecisionSeconds;
    facts.runtime.actionSeconds = actor.actionSeconds;
    facts.runtime.crowdSideLockRemainingSeconds = actor.crowdSideLockRemainingSeconds;
    facts.runtime.crowdNoProgressSeconds = actor.crowdNoProgressSeconds;
    facts.runtime.crowdLastEdgeDistance = actor.crowdLastEdgeDistance;
    facts.runtime.crowdRetreatRemainingSeconds = actor.crowdRetreatRemainingSeconds;
    facts.runtime.crowdStandRemainingSeconds = actor.crowdStandRemainingSeconds;
    facts.runtime.crowdProbeEdgeDistance = actor.crowdProbeEdgeDistance;
    facts.runtime.crowdProbeElapsedSeconds = actor.crowdProbeElapsedSeconds;
    facts.runtime.yawRadians = actor.yawRadians;
    facts.runtime.idleDecisionCount = actor.idleDecisionCount;
    facts.runtime.pursueDecisionCount = actor.pursueDecisionCount;
    facts.runtime.attackDecisionCount = actor.attackDecisionCount;
    facts.runtime.crowdEscapeAttempts = actor.crowdEscapeAttempts;
    facts.runtime.crowdSideSign = actor.crowdSideSign;
    facts.runtime.attackImpactTriggered = actor.attackImpactTriggered;
    facts.runtime.skirmishPhase = actor.skirmishPhase;
    facts.runtime.skirmishSeconds = actor.skirmishSeconds;
    facts.runtime.skirmishSide = actor.skirmishSide;

    // An MM9 monster on its loop (MM9_MONSTER_AI_PLAN.md phases 2 and 3): its loop's state and world facts (a
    // swimmer's water facts from the terrain's water tiles, D-36).
    const Mm9AiProfile *pMm9Profile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);

    if (pMm9Profile != nullptr)
    {
        facts.runtime.mm9 = actor.mm9;
        facts.mm9World = actor.mm9World;
        facts.mm9World.waterKnown = swimmerWaterKnown;
        facts.mm9World.inWater = swimmerInWater;
        facts.mm9World.targetInWater = swimmerWaterKnown
            && (combatTarget.kind == OutdoorTargetKind::Party ? swimmerPartyInWater
                : combatTarget.kind == OutdoorTargetKind::Actor && combatTarget.actorIndex < m_mapActors.size()
                    && outdoorActorInWater(m_mapActors[combatTarget.actorIndex]));
        const size_t heldIndex = actor.mm9.targetActorIndex;
        facts.mm9World.heldTargetGone = actor.mm9.targetKind == ActorAiTargetKind::Actor
            && (heldIndex >= m_mapActors.size() || isActorUnavailableForCombat(m_mapActors[heldIndex]));

        // A Lobber's pods alive (MM9's CanLob allows five).
        if (pMm9Profile->podLaunchMonsterId != 0)
        {
            facts.mm9World.livePods = 0;

            for (const MapActorState &pod : m_mapActors)
            {
                if (pod.mm9World.podOwnerActorIndex == actorIndex && !isActorUnavailableForCombat(pod))
                {
                    ++facts.mm9World.livePods;
                }
            }
        }

        if (const Mm9AiPlacementRecord *pRecord = mm9PlacementRecord(actorIndex))
        {
            // Outdoors no line of sight is tested: every named hiding place counts as out of sight.
            facts.mm9World.hidingPlacesUnseen =
                uint8_t((1u << std::min<size_t>(pRecord->hidingPlaces.size(), 3u)) - 1u);
        }
    }

    facts.status.spellEffects = buildGameplayActorSpellEffectState(actor);
    facts.status.invisible = actor.isInvisible;
    facts.status.dead = actor.isDead;
    facts.status.hostileToParty = actor.hostileToParty;
    facts.status.bloodSplatSpawned = actor.bloodSplatSpawned;
    facts.status.hasDetectedParty = actor.hasDetectedParty;
    const int16_t actorRelationMonsterId =
        m_pGameplayActorService->relationMonsterId(actor.monsterId, actor.ally);
    facts.status.defaultHostileToParty = m_pMonsterTable->isHostileToParty(actorRelationMonsterId);
    facts.status.suppressLowHealthFlee = actor.suppressLowHealthFlee;
    facts.status.neverFlees =
        actor.aiType != GameplayActorAiType::Wimp && !gameRulesFor(m_pParty).monsters.monstersFlee();
    facts.status.forceFleeFromParty = actor.mm9FleeingFromParty || actor.yellFleeRemainingSeconds > 0.0f;
    facts.status.shieldDownSinceBreakSeconds = m_actorShields.secondsDownSinceBreak(actorIndex);

    facts.target.currentKind = actorAiTargetKindFromOutdoorTarget(combatTarget.kind);
    facts.target.currentActorIndex = combatTarget.actorIndex;
    facts.target.currentRelationToTarget = combatTarget.relationToTarget;
    facts.target.currentPosition = GameplayWorldPoint{combatTarget.targetX, combatTarget.targetY, combatTarget.targetZ};
    facts.target.currentAudioPosition = facts.target.currentPosition;

    const bool partyFlying = actorParty.flying;
    const bool useOutdoorFlyingRangedPursuitHeight =
        combatTarget.kind == OutdoorTargetKind::Party
        && actor.canFly
        && !partyFlying
        && (facts.stats.attackConstraints.attack1IsRanged || facts.stats.attackConstraints.attack2IsRanged);

    if (useOutdoorFlyingRangedPursuitHeight)
    {
        facts.target.currentMovementPosition = facts.target.currentPosition;
        facts.target.currentMovementPosition.z = partyZ + static_cast<float>(actor.radius) + 512.0f;
        facts.target.hasCurrentMovementPosition = true;
    }

    if (combatTarget.kind == OutdoorTargetKind::Actor
        && combatTarget.actorIndex < m_mapActors.size())
    {
        const MapActorState &targetActor = m_mapActors[combatTarget.actorIndex];
        facts.target.currentHp = targetActor.currentHp;
        facts.target.currentVelocityX = targetActor.velocityX;
        facts.target.currentVelocityY = targetActor.velocityY;
        facts.target.currentAudioPosition =
        GameplayWorldPoint{
            targetActor.preciseX,
            targetActor.preciseY,
            targetActor.preciseZ + static_cast<float>(targetActor.height) * 0.5f};
    }

    facts.target.currentDistance = combatTarget.distanceToTarget;
    facts.target.currentEdgeDistance = combatTarget.edgeDistance;
    facts.target.currentCanSense = combatTarget.canSense;
    facts.target.currentHasAttackLineOfSight = combatTarget.attackLineOfSight;
    facts.target.partyCanSenseActor = combatTarget.partyCanSense;
    facts.target.partyLineOfSight = combatTarget.partyLineOfSight;
    facts.target.candidates.reserve(combatCandidates.size());

    for (const OutdoorCombatTargetCandidate &combatCandidate : combatCandidates)
    {
        ActorTargetCandidateFacts candidate = {};
        candidate.kind = ActorAiTargetKind::Actor;
        candidate.actorIndex = combatCandidate.actorIndex;
        candidate.policy = combatCandidate.policyState;
        candidate.position =
        GameplayWorldPoint{combatCandidate.preciseX, combatCandidate.preciseY, combatCandidate.targetZ};
        candidate.radius = combatCandidate.radius;
        candidate.unavailable = combatCandidate.unavailable;
        candidate.hasLineOfSight = combatCandidate.hasLineOfSight;

        if (combatCandidate.actorIndex < m_mapActors.size())
        {
        const MapActorState &targetActor = m_mapActors[combatCandidate.actorIndex];
        candidate.actorId = targetActor.actorId;
        candidate.monsterId = targetActor.monsterId;
        candidate.currentHp = targetActor.currentHp;
        candidate.height = targetActor.height;
        candidate.audioPosition =
            GameplayWorldPoint{
                targetActor.preciseX,
                targetActor.preciseY,
                targetActor.preciseZ + static_cast<float>(targetActor.height) * 0.5f};
        }

        facts.target.candidates.push_back(candidate);
    }

    facts.movement.position = GameplayWorldPoint{actor.preciseX, actor.preciseY, actor.preciseZ};
    facts.movement.homePosition = GameplayWorldPoint{actor.homePreciseX, actor.homePreciseY, actor.homePreciseZ};
    facts.movement.moveDirectionX = actor.moveDirectionX;
    facts.movement.moveDirectionY = actor.moveDirectionY;
    facts.movement.velocityX = actor.velocityX;
    facts.movement.velocityY = actor.velocityY;
    facts.movement.velocityZ = actor.velocityZ;
    facts.movement.wanderRadius = actor.wanderRadius;
    if (actor.controlMode == ActorControlMode::Reanimated && facts.movement.wanderRadius > 0.0f)
    {
        facts.movement.wanderRadius = std::min(facts.movement.wanderRadius, ReanimatedActorWanderRadius);
    }
    {
        const GameplayActorService *pActorService = m_pGameplayActorService;
        GameplayActorService fallbackActorService = {};

        if (pActorService == nullptr)
        {
            pActorService = &fallbackActorService;
        }

        facts.movement.effectiveMoveSpeed =
            pActorService->effectiveActorMoveSpeed(
                facts.stats.moveSpeed,
                pStats->speed,
                actor.slowMoveMultiplier * actor.moveSlowMultiplier,
                actor.darkGraspRemainingSeconds > 0.0f);
    }
    facts.movement.distanceToParty = length2d(partyX - actor.preciseX, partyY - actor.preciseY);
    facts.movement.edgeDistanceToParty =
        std::max(0.0f, facts.movement.distanceToParty - static_cast<float>(actor.radius) - m_partyCollisionRadius);
    facts.movement.allowIdleWander = m_pGameplayActorService != nullptr;
    // A Warding Rune's root holds it where it stands.
    facts.movement.movementAllowed =
        !actor.anchored && pStats->movementType != MonsterTable::MonsterMovementType::Stationary
        && (!actor.immobile || actor.mm9FleeingFromParty) && actor.arcane.rootRemainingSeconds <= 0.0f;
    facts.movement.movementBlocked = false;
    facts.movement.dormant = actor.dormant;

    // The placement (posts and their facing) for tactics; actors spawned at runtime have none.
    if (!actor.spawnedAtRuntime && m_pOutdoorMapDeltaData != nullptr
        && actorIndex < m_pOutdoorMapDeltaData->actors.size())
    {
        const MapDeltaActor &placement = m_pOutdoorMapDeltaData->actors[actorIndex];
        facts.movement.placedImmobile = placement.immobile;
        facts.movement.placedLeashRadius = float(placement.leashRadius);

        if (!placement.patrolPoints.empty())
        {
            facts.movement.patrolTarget = nextPatrolWaypoint(
                placement.patrolPoints, m_actorPatrolIndices[actorIndex], actor.preciseX, actor.preciseY);
        }

        facts.movement.hasHomeYaw = true;
        facts.movement.homeYawRadians =
            static_cast<float>(placement.initialYawUnits % 2048u) * (Pi * 2.0f / 2048.0f);
    }
    else if (actor.spawnedAtRuntime && !actor.patrolPoints.empty())
    {
        // A script's summon walks the patrol it was given (evt.SummonMonstersById patrol).
        facts.movement.patrolTarget = nextPatrolWaypoint(
            actor.patrolPoints, m_actorPatrolIndices[actorIndex], actor.preciseX, actor.preciseY);
    }

    // The MM9 placement: a map actor's, or a runtime spawn's own (an arena's mm9_ai, a death spawn's).
    if (const Mm9AiPlacementRecord *pRecord = mm9PlacementRecord(actorIndex))
    {
        facts.movement.mm9Placement = pRecord->settings;
        facts.movement.mm9PathPoints = pRecord->pathPoints;
        facts.movement.mm9PathStops = pRecord->pathStops;
        facts.movement.mm9HidingPlaces = pRecord->hidingPlaces;
        facts.movement.mm9Spawned = mm9SpawnedWithParam(*pRecord);
        // Its MM9 routine: a map script's choice, else its `default`.
        const EventRuntimeState *pRoutineEvents = eventRuntimeState();
        const auto chosen = pRoutineEvents != nullptr ? pRoutineEvents->actorRoutines.find(uint32_t(actorIndex))
                                                      : std::unordered_map<uint32_t, std::string>::const_iterator{};
        facts.movement.mm9Routines = pRecord->routines;
        facts.movement.mm9Routine = mm9RoutineIndex(pRecord->routines,
            pRoutineEvents != nullptr && chosen != pRoutineEvents->actorRoutines.end() ? &chosen->second : nullptr);
    }
    {
        const GameplayActorService *pActorService = m_pGameplayActorService;
        GameplayActorService fallbackActorService = {};

        if (pActorService == nullptr)
        {
            pActorService = &fallbackActorService;
        }

        const bool partyIsVeryNearActor =
            pActorService->partyIsVeryNearActor(
                facts.movement.distanceToParty,
                partyZ - actor.preciseZ,
                actor.radius,
                actor.height,
                m_partyCollisionRadius);
        const OutdoorEngagementState engagement =
            resolveOutdoorEngagementState(
                *pActorService,
                facts.identity.targetPolicy,
                combatTarget,
                facts.stats.aiType,
                actor.hostilityType,
                actor.currentHp,
                actor.maxHp,
                actor.hostileToParty,
                partyIsVeryNearActor,
                actor.suppressLowHealthFlee);

        // A party on a ledge out of the monster's vertical reach is not in melee range (world.yml actorCombat). An
        // MM9 walker reaches as far as its own attack range.
        const bool mm9InReach = pMm9Profile != nullptr && pMm9Profile->attackReach > 0.0f
            && combatTarget.canSense && combatTarget.attackLineOfSight
            && combatTarget.edgeDistance <= mm9MeleeReach(pMm9Profile->attackReach,
                combatTarget.kind == OutdoorTargetKind::Actor, m_partyCollisionRadius);
        facts.movement.inMeleeRange = (pMm9Profile != nullptr ? mm9InReach : engagement.inMeleeRange)
            && (combatTarget.kind != OutdoorTargetKind::Party
                || pActorService->meleeReachesVertically(actor.preciseZ, float(actor.height), partyZ,
                    m_partyCollisionHeight));
    }

    facts.world.listenerPosition = {partyX, partyY, partyZ};
    facts.world.targetZ = actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
    facts.world.floorZ = actor.preciseZ;
    facts.world.active = active;
    facts.world.activeByDistance = active;

    return facts;
}

void OutdoorWorldRuntime::applyOutdoorActorAiFrameResult(
    const ActorAiFrameResult &result,
    const std::vector<bool> &activeActorMask,
    const GameplayActorAiSystem &actorAiSystem)
{
    // Queue action-entry voices first; resolved hit/death requests must replace them in the same frame.
    applyOutdoorActorAudioRequests(result.audioRequests);
    std::vector<uint8_t> actorPhysicsApplied;
    if (!m_actorCorpsePhysicsActorIndices.empty())
    {
        actorPhysicsApplied.assign(m_mapActors.size(), 0);
    }

    for (const ActorAiUpdate &update : result.actorUpdates)
    {
        if (update.actorIndex >= m_mapActors.size())
        {
            continue;
        }

        MapActorState &actor = m_mapActors[update.actorIndex];
        const bool activeActor =
            update.actorIndex < activeActorMask.size()
            && activeActorMask[update.actorIndex];
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
        const bool behaviorUpdate = hasOutdoorActorBehaviorUpdate(update);

        if (activeActor && pStats != nullptr)
        {
            ensureOutdoorActorMovementState(actor, *pStats);
        }

        // Background idle decisions own their timers and animation just like active decisions.
        applyOutdoorActorStateUpdate(actor, update.state);
        applyOutdoorActorAnimationUpdate(actor, update.animation);

        if (behaviorUpdate)
        {
            applyOutdoorActorMovementIntent(
                update.actorIndex,
                actor,
                pStats,
                update.movementIntent,
                activeActorMask,
                actorAiSystem);

            if (!actorPhysicsApplied.empty() && update.movementIntent.applyMovement && pStats != nullptr)
            {
                actorPhysicsApplied[update.actorIndex] = 1;
            }
        }

        if (activeActor)
        {
            syncOutdoorActorIntegerPosition(actor);
            applyOutdoorActorAttackRequest(actor, update.attackRequest);
        }

        applyOutdoorActorTerminalUpdate(update.actorIndex, actor, update);

        if (actorPhysicsApplied.empty() && !m_actorCorpsePhysicsActorIndices.empty())
        {
            actorPhysicsApplied.assign(m_mapActors.size(), 0);
        }

        if (!actorPhysicsApplied.empty()
            && behaviorUpdate
            && update.movementIntent.applyMovement
            && pStats != nullptr)
        {
            actorPhysicsApplied[update.actorIndex] = 1;
        }

        if (activeActor && pStats != nullptr && !update.movementIntent.applyMovement)
        {
            applyOutdoorActorPhysicsStep(update.actorIndex, *pStats, activeActorMask);

            if (!actorPhysicsApplied.empty())
            {
                actorPhysicsApplied[update.actorIndex] = 1;
            }
        }
    }

    applyOutdoorActorCorpsePhysicsSteps(activeActorMask, actorPhysicsApplied);
    applyOutdoorActorRequests(result, activeActorMask);
}

void OutdoorWorldRuntime::applyOutdoorActorRequests(
    const ActorAiFrameResult &result,
    const std::vector<bool> &activeActorMask)
{
    applyOutdoorActorProjectileRequests(result.projectileRequests, activeActorMask);
    applyOutdoorActorFxRequests(result.fxRequests);

    // The reposition modifier's queries (the MM9 loop's only request the outdoor world answers).
    for (const ActorAiUpdate &update : result.actorUpdates)
    {
        if (update.mm9Request && update.mm9Request->reposition && update.actorIndex < m_mapActors.size())
        {
            answerRepositionQuery(update.actorIndex, *update.mm9Request->reposition);
        }
    }

    applyActorSpawnRequests(result.spawnRequests);
}

void OutdoorWorldRuntime::applyActorSpawnRequests(const std::vector<ActorSpawnRequest> &spawnRequests)
{
    // A Lobber's pods (MM9_MONSTER_AI_PLAN.md phase 3): placed as script spawns are, each remembering its launcher
    // (ActorMm9WorldFacts::podOwnerActorIndex, runtime only).
    for (const ActorSpawnRequest &spawnRequest : spawnRequests)
    {
        if (spawnRequest.sourceActorIndex >= m_mapActors.size())
        {
            continue;
        }

        const MapActorState &source = m_mapActors[spawnRequest.sourceActorIndex];
        GameplayMonsterSpawnRequest request = {};

        // MM9's Spawn with ScriptParams 1 (a death spawn): its row's script with p0 = 1 and MM9's placement defaults;
        // it is no pod.
        if (spawnRequest.mm9Spawned)
        {
            Mm9AiPlacementRecord record = {};
            record.scriptParams = "1";
            request.mm9Ai = record;
        }

        request.monsterId = spawnRequest.monsterId;
        request.x = spawnRequest.position.x;
        request.y = spawnRequest.position.y;
        request.z = spawnRequest.position.z;
        request.radius = 0.0f;
        request.group = spawnRequest.group;
        request.hostile = spawnRequest.hostile;
        request.yawRadians = spawnRequest.yawRadians;
        request.seed = (uint64_t(source.actorId) << 32) | source.attackDecisionCount;

        for (size_t podIndex : spawnMonsters(request))
        {
            if (!spawnRequest.mm9Spawned)
            {
                m_mapActors[podIndex].mm9World.podOwnerActorIndex = spawnRequest.sourceActorIndex;
            }
        }
    }
}

void OutdoorWorldRuntime::spawnAtMissileImpact(
    GameplayProjectileService::ProjectileState &projectile,
    const GameplayProjectileService::ProjectileFrameResult &frameResult)
{
    // Only a frame that ends a monster's missile or bounces it asks the shooter's modifiers.
    if ((!frameResult.expireProjectile && !frameResult.bounce) || projectile.missileSpawned
        || projectile.sourceKind != GameplayProjectileService::ProjectileState::SourceKind::Actor)
    {
        return;
    }

    const MonsterModifierSet *pModifiers =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(projectile.sourceMonsterId) : nullptr;
    const std::optional<MissileImpactSpawn> spawn = missileImpactSpawn(pModifiers, projectile, frameResult);

    if (!spawn)
    {
        return;
    }

    size_t sourceIndex = m_mapActors.size();

    for (size_t index = 0; index < m_mapActors.size(); ++index)
    {
        if (m_mapActors[index].actorId == projectile.sourceId)
        {
            sourceIndex = index;
            break;
        }
    }

    GameplayRuntimeActorState source = {};

    if (sourceIndex >= m_mapActors.size() || !actorRuntimeState(sourceIndex, source) || source.isDead
        || launchedActorsAlive(sourceIndex) >= size_t(spawn->maxAlive))
    {
        return;
    }

    projectile.missileSpawned = true;
    ActorSpawnRequest request = {};
    request.sourceActorIndex = sourceIndex;
    request.monsterId = spawn->monsterId;
    request.position = spawn->point;
    request.yawRadians = source.yawRadians;
    request.hostile = source.hostileToParty;
    request.group = m_mapActors[sourceIndex].group;
    applyActorSpawnRequests({request});
}

size_t OutdoorWorldRuntime::launchedActorsAlive(size_t sourceActorIndex) const
{
    size_t alive = 0;

    for (const MapActorState &actor : m_mapActors)
    {
        alive += actor.mm9World.podOwnerActorIndex == sourceActorIndex && !isActorUnavailableForCombat(actor) ? 1 : 0;
    }

    return alive;
}

// The reposition modifier's query (ActorRepositionRules.h): its spots in the AI's order, each tested with the blink's
// checks (a floor within RepositionMaxHeightChange, no water or steep slope for a walker, no face, decoration, body or
// party in the way, a clear line from where the actor stands), the path map's direct walk to it, and for a sight query
// a line from its eye there to the query's target point (where it last saw its target) at least minTargetDistance
// away. The first spot that passes is the answer; the search stops before a spot whose sight lines would pass
// maxSightChecks.
void OutdoorWorldRuntime::answerRepositionQuery(size_t actorIndex, const ActorRepositionQuery &query)
{
    constexpr float RepositionMaxHeightChange = 96.0f;
    MapActorState &actor = m_mapActors[actorIndex];
    ActorMm9WorldFacts &world = actor.mm9World;
    ++world.repositionSerial;
    world.repositionFound = false;
    world.repositionSightChecks = 0;
    // A sight query's spot must see where the actor last saw its target (the AI's query.target), not where it is now.
    const std::optional<std::array<float, 3>> target = query.needsSight
        ? std::optional<std::array<float, 3>>(std::array<float, 3>{query.target.x, query.target.y, query.target.z})
        : std::nullopt;

    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const Mm9AiProfile *pProfile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
    const std::optional<float> eyeBelowTop =
        pProfile != nullptr ? std::optional<float>(pProfile->eyeBelowTop) : std::nullopt;
    const bool canFly = pStats != nullptr ? pStats->canFly : actor.canFly;
    const std::shared_ptr<const PathMap> pathMap = outdoorPathMap(!(canFly || canMonsterWalkOnWater(pStats)));
    const float collisionRadius = float(actor.radius > 0 ? actor.radius : 40);
    PathObject pathObject = {};
    pathObject.canFly = canFly;
    pathObject.radius = collisionRadius;
    pathObject.height = actorCollisionHeight(actor, collisionRadius);
    pathObject.stepLength = canFly ? std::max(collisionRadius, 24.0f) : OutdoorGroundPathStepLength;
    pathObject.stepHeight = OutdoorGroundPathStepHeight;
    pathObject.dropHeight = std::max(pathObject.stepHeight, std::min(collisionRadius, pathObject.stepHeight * 2.0f));
    const int sightLinesPerSpot = query.needsSight ? 2 : 1;
    int checks = 0;

    for (size_t index = 0; index < query.count && index < query.candidates.size(); ++index)
    {
        const GameplayWorldPoint &candidate = query.candidates[index];

        if (checks + sightLinesPerSpot > int(query.maxSightChecks))
        {
            break;
        }

        if (target && std::hypot(candidate.x - (*target)[0], candidate.y - (*target)[1]) < query.minTargetDistance)
        {
            continue;
        }

        const std::optional<float> footZ = checkMapActorSpot(actorIndex, candidate.x, candidate.y,
            RepositionMaxHeightChange, target, nullptr, eyeBelowTop, &checks);

        if (!footZ)
        {
            continue;
        }

        if (pathMap != nullptr
            && !pathMap->canReachDirectly({actor.preciseX, actor.preciseY, actor.preciseZ},
                {candidate.x, candidate.y, *footZ}, pathObject))
        {
            continue;
        }

        world.repositionFound = true;
        world.repositionSpot = {candidate.x, candidate.y, *footZ};
        break;
    }

    world.repositionSightChecks = checks;
}

void OutdoorWorldRuntime::applyOutdoorActorProjectileRequests(
    const std::vector<ActorProjectileRequest> &projectileRequests,
    const std::vector<bool> &activeActorMask)
{
    for (const ActorProjectileRequest &projectileRequest : projectileRequests)
    {
        if (projectileRequest.sourceActorIndex >= m_mapActors.size()
            || projectileRequest.sourceActorIndex >= activeActorMask.size()
            || !activeActorMask[projectileRequest.sourceActorIndex])
        {
            continue;
        }

        applyOutdoorActorProjectileRequest(projectileRequest);
    }
}

void OutdoorWorldRuntime::applyOutdoorActorProjectileRequest(const ActorProjectileRequest &projectileRequest)
{
    if (projectileRequest.sourceActorIndex >= m_mapActors.size())
    {
        return;
    }

    const MapActorState &actor = m_mapActors[projectileRequest.sourceActorIndex];
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

    if (pStats == nullptr)
    {
        return;
    }

    if (m_pGameplayCombatController != nullptr)
    {
        m_pGameplayCombatController->recordMonsterRangedRelease(
            actor.actorId,
            projectileRequest.damage,
            projectileRequest.damageType);
    }

    if (isSpellId(projectileRequest.spellId, SpellId::DispelMagic)
        && projectileRequest.targetKind == ActorAiTargetKind::Party
        && m_pParty != nullptr)
    {
        // The party the monster deals with; only the local party's loss shows on this game's portraits.
        Party *pTargetParty = actor.partyPlayer != LocalPlayer ? actorPartyBody(actor).pParty : m_pParty;
        const bool cleared = pTargetParty != nullptr && pTargetParty->clearDispellableBuffs();
        if (cleared && pTargetParty == m_pParty)
        {
            queuePartySpellFx(eventRuntimeState(), projectileRequest.spellId, m_pParty);
        }
        return;
    }

    if (projectileRequest.targetKind != ActorAiTargetKind::None)
    {
        const uint32_t firstProjectileId = projectileService().nextProjectileId();
        spawnProjectileFromMapActor(
            actor,
            *pStats,
            outdoorAttackAbilityFromGameplay(projectileRequest.ability),
            projectileRequest.target.x,
            projectileRequest.target.y,
            projectileRequest.target.z,
            projectileRequest.damage,
            projectileRequest.attackBonus,
            projectileRequest.spellId,
            projectileRequest.skillLevel,
            projectileRequest.skillMastery,
            projectileRequest.projectileTokenOverride);
        attachTrueAim(firstProjectileId, actor, projectileRequest.targetKind, projectileRequest.targetActorIndex,
            projectileRequest.spellId);
        m_actorModifiers.observeAttack(projectileRequest.sourceActorIndex, actor.monsterId, actor.actorId,
            {projectileRequest.target.x, projectileRequest.target.y, projectileRequest.target.z});
    }
}

void OutdoorWorldRuntime::applyOutdoorActorAudioRequests(const std::vector<ActorAudioRequest> &audioRequests)
{
    for (const ActorAudioRequest &audioRequest : audioRequests)
    {
        if (audioRequest.actorIndex >= m_mapActors.size())
        {
            continue;
        }

        const MapActorState &actor = m_mapActors[audioRequest.actorIndex];
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

        if (pStats == nullptr)
        {
            continue;
        }

        if (audioRequest.kind == ActorAiAudioRequestKind::Bored)
        {
            pushOutdoorMonsterSound(audioRequest.actorIndex, pStats->boredSoundId, "monster_bored");
        }
        else if (audioRequest.kind == ActorAiAudioRequestKind::Attack)
        {
            pushOutdoorMonsterSound(audioRequest.actorIndex, pStats->attackSoundId, "monster_attack");
        }
        else if (audioRequest.kind == ActorAiAudioRequestKind::Hit)
        {
            pushOutdoorMonsterSound(audioRequest.actorIndex, pStats->winceSoundId, "monster_hit");
        }
        else if (audioRequest.kind == ActorAiAudioRequestKind::Death)
        {
            pushOutdoorMonsterSound(audioRequest.actorIndex, pStats->deathSoundId, "monster_death");
        }
    }
}

void OutdoorWorldRuntime::applyOutdoorActorFxRequests(const std::vector<ActorFxRequest> &fxRequests)
{
    for (const ActorFxRequest &fxRequest : fxRequests)
    {
        if (fxRequest.kind == ActorAiFxRequestKind::Death)
        {
            spawnBloodSplatForActorIfNeeded(fxRequest.actorIndex);
        }
        else if (fxRequest.kind == ActorAiFxRequestKind::Buff
            && fxRequest.actorIndex < m_mapActors.size()
            && m_pWorldFxSystem != nullptr)
        {
            const MapActorState &actor = m_mapActors[fxRequest.actorIndex];
            const uint32_t seed =
                actor.actorId * 2246822519u
                ^ fxRequest.spellId * 3266489917u
                ^ projectileService().allocateProjectileImpactId();
            m_pWorldFxSystem->spawnActorBuffFx(
                fxRequest.spellId,
                seed,
                actor.preciseX,
                actor.preciseY,
                actor.preciseZ,
                static_cast<float>(actor.height),
                std::cos(actor.yawRadians),
                std::sin(actor.yawRadians),
                fxRequest.actorIndex);

            const SpellEntry *pSpellEntry =
                m_pSpellTable != nullptr ? m_pSpellTable->findById(static_cast<int>(fxRequest.spellId)) : nullptr;

            if (pSpellEntry != nullptr && pSpellEntry->effectSoundId > 0)
            {
                pushAudioEvent(
                    static_cast<uint32_t>(pSpellEntry->effectSoundId),
                    actor.actorId,
                    "monster_buff_spell",
                    actor.preciseX,
                    actor.preciseY,
                    actor.preciseZ + static_cast<float>(actor.height) * 0.5f);
            }
        }
    }
}

bool OutdoorWorldRuntime::hasOutdoorActorBehaviorUpdate(const ActorAiUpdate &update) const
{
    return update.state.motionState
        || update.animation.animationState
        || update.state.queuedAttackAbility
        || update.movementIntent.action != ActorAiMovementAction::None
        || update.movementIntent.updateYaw
        || update.movementIntent.applyMovement;
}

void OutdoorWorldRuntime::ensureOutdoorActorMovementState(
    MapActorState &actor,
    const MonsterTable::MonsterStatsEntry &stats)
{
    if (!m_outdoorMovementController || actor.movementStateInitialized || actor.anchored)
    {
        return;
    }

    const float collisionRadius = actorCollisionRadius(actor, &stats);
    actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ + GroundSnapHeight,
        collisionRadius);
    actor.movementStateInitialized = true;
    actor.movementState.verticalVelocity = actor.velocityZ;
    syncActorFromMovementState(actor);
}

void OutdoorWorldRuntime::applyOeOutdoorActorFloorCorrection(
    MapActorState &actor,
    const MonsterTable::MonsterStatsEntry &stats)
{
    if (m_pOutdoorMapData == nullptr || actor.moveSpeed == 0 || actor.anchored)
    {
        return;
    }

    const float floorZ = sampleOutdoorActorPlacementFloorHeight(
        *m_pOutdoorMapData,
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ,
        std::max(5.0f, static_cast<float>(actor.radius)));

    if (actor.preciseZ >= floorZ)
    {
        return;
    }

    actor.preciseZ = floorZ;
    actor.z = static_cast<int>(std::lround(actor.preciseZ));
    actor.velocityZ = stats.canFly ? 20.0f : 0.0f;

    if (m_outdoorMovementController && actor.movementStateInitialized)
    {
        const float collisionRadius = actorCollisionRadius(actor, &stats);
        actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + GroundSnapHeight,
            collisionRadius);
        actor.movementStateInitialized = true;
        actor.movementState.verticalVelocity = actor.velocityZ;
        syncActorFromMovementState(actor);
    }
}

void OutdoorWorldRuntime::applyOutdoorActorStateUpdate(
    MapActorState &actor,
    const ActorStateUpdate &state)
{
    if (state.spellEffects)
    {
        applyGameplayActorSpellEffectState(*state.spellEffects, actor);
    }

    if (state.hostilityType)
    {
        actor.hostilityType = *state.hostilityType;
    }

    if (state.hostileToParty)
    {
        actor.hostileToParty = *state.hostileToParty;
    }

    if (state.hasDetectedParty)
    {
        actor.hasDetectedParty = *state.hasDetectedParty;
    }

    if (state.bloodSplatSpawned)
    {
        actor.bloodSplatSpawned = *state.bloodSplatSpawned;
    }

    if (state.currentHp)
    {
        actor.currentHp = std::clamp(*state.currentHp, 0, std::max(1, actor.maxHp));
    }

    if (state.recoverySeconds)
    {
        actor.recoverySeconds = *state.recoverySeconds;
    }

    if (state.idleDecisionSeconds)
    {
        actor.idleDecisionSeconds = *state.idleDecisionSeconds;
    }

    if (state.attackCooldownSeconds)
    {
        actor.attackCooldownSeconds = *state.attackCooldownSeconds;
    }

    if (state.actionSeconds)
    {
        actor.actionSeconds = *state.actionSeconds;
    }

    if (state.attackDecisionCount)
    {
        actor.attackDecisionCount = *state.attackDecisionCount;
    }

    if (state.idleDecisionCount)
    {
        actor.idleDecisionCount = *state.idleDecisionCount;
    }

    if (state.pursueDecisionCount)
    {
        actor.pursueDecisionCount = *state.pursueDecisionCount;
    }

    if (state.crowdSideLockRemainingSeconds)
    {
        actor.crowdSideLockRemainingSeconds = *state.crowdSideLockRemainingSeconds;
    }

    if (state.crowdRetreatRemainingSeconds)
    {
        actor.crowdRetreatRemainingSeconds = *state.crowdRetreatRemainingSeconds;
    }

    if (state.crowdStandRemainingSeconds)
    {
        actor.crowdStandRemainingSeconds = *state.crowdStandRemainingSeconds;
    }

    if (state.attackImpactTriggered)
    {
        actor.attackImpactTriggered = *state.attackImpactTriggered;
    }

    if (state.skirmishPhase)
    {
        actor.skirmishPhase = *state.skirmishPhase;
    }

    if (state.skirmishSeconds)
    {
        actor.skirmishSeconds = *state.skirmishSeconds;
    }

    if (state.skirmishSide)
    {
        actor.skirmishSide = *state.skirmishSide;
    }

    if (state.mm9)
    {
        actor.mm9 = *state.mm9;
    }

    if (state.motionState)
    {
        actor.aiState = outdoorActorAiStateFromGameplay(*state.motionState);
    }

    if (state.queuedAttackAbility)
    {
        actor.queuedAttackAbility = outdoorAttackAbilityFromGameplay(*state.queuedAttackAbility);
    }
}

void OutdoorWorldRuntime::applyOutdoorActorAnimationUpdate(
    MapActorState &actor,
    const ActorAnimationUpdate &animation)
{
    const ActorAnimation previousAnimation = actor.animation;

    if (animation.animationState)
    {
        actor.animation = outdoorActorAnimationFromGameplay(*animation.animationState);
    }

    if (animation.resetOnAnimationChange
        && previousAnimation != actor.animation
        && actor.aiState != ActorAiState::Attacking)
    {
        actor.animationTimeTicks = 0.0f;
    }

    if (animation.animationTimeTicks)
    {
        actor.animationTimeTicks = *animation.animationTimeTicks;
    }

    if (animation.resetAnimationTime)
    {
        actor.animationTimeTicks = 0.0f;
    }
}

void OutdoorWorldRuntime::applyOutdoorActorMovementIntent(
    size_t actorIndex,
    MapActorState &actor,
    const MonsterTable::MonsterStatsEntry *pStats,
    const ActorMovementIntent &movementIntent,
    const std::vector<bool> &activeActorMask,
    const GameplayActorAiSystem &actorAiSystem)
{
    if (movementIntent.action != ActorAiMovementAction::None)
    {
        actor.moveDirectionX = movementIntent.moveDirectionX;
        actor.moveDirectionY = movementIntent.moveDirectionY;
    }

    if (movementIntent.updateYaw)
    {
        actor.yawRadians = movementIntent.yawRadians;
    }

    if (movementIntent.resetCrowdSteering)
    {
        resetCrowdSteeringState(actor);
    }

    // A push carries a monster that stands its ground (a blow into its wind-up starts no hit reaction) on its own
    // inertia, through the physics step's guards; its own walk takes over from a push.
    const bool carriedByPush = actor.pushed
        && (movementIntent.action == ActorAiMovementAction::None
            || movementIntent.action == ActorAiMovementAction::Stand);

    if (movementIntent.clearVelocity
        && !carriedByPush
        && !outdoorActorIsTerminalCorpse(actor)
        && actor.aiState != ActorAiState::Dying
        && actor.aiState != ActorAiState::Dead
        && actor.aiState != ActorAiState::Stunned)
    {
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;

        if (pStats == nullptr
            || pStats->canFly
            || !actor.movementState.airborne
            || actor.aiState == ActorAiState::Dead)
        {
            actor.velocityZ = 0.0f;
        }
    }

    actor.intendedSpeed = 0.0f;

    if (!movementIntent.applyMovement || pStats == nullptr || actor.anchored)
    {
        return;
    }

    if (carriedByPush)
    {
        applyOutdoorActorPhysicsStep(actorIndex, *pStats, activeActorMask);
        return;
    }

    ActorAiState nextAiState = actor.aiState;
    ActorAnimation nextAnimation = actor.animation;
    float desiredMoveX = movementIntent.desiredMoveX;
    float desiredMoveY = movementIntent.desiredMoveY;

    applyOutdoorActorMovementIntegration(
        actorIndex,
        pStats,
        activeActorMask,
        movementIntent.action,
        movementIntent.moveSpeed,
        movementIntent.desiredMoveZ,
        movementIntent.meleePursuitActive,
        movementIntent.crowdSteeringActive,
        movementIntent.inMeleeRange,
        movementIntent.targetPosition,
        movementIntent.targetEdgeDistance,
        movementIntent.targetHasAttackLineOfSight,
        movementIntent.leashRadius,
        movementIntent.leashHome,
        actorAiSystem,
        nextAiState,
        nextAnimation,
        desiredMoveX,
        desiredMoveY);

    // Outdoors a moving actor turns to its movement; a tactics back-off keeps facing its target.
    if (movementIntent.keepYawWhileMoving && movementIntent.updateYaw)
    {
        actor.yawRadians = movementIntent.yawRadians;
    }
}

void OutdoorWorldRuntime::applyOutdoorActorAttackRequest(
    MapActorState &actor,
    const std::optional<ActorAttackRequest> &attackRequest)
{
    if (!attackRequest)
    {
        return;
    }

    if (attackRequest->kind == ActorAiAttackRequestKind::PartyMelee)
    {
        if (!outdoorActorCanApplyPartyMeleeImpact(actor))
        {
            return;
        }

        if (m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->setRecordingPlayer(actor.partyPlayer);
            m_pGameplayCombatController->recordMonsterMeleeImpact(
                actor.actorId,
                attackRequest->damage,
                attackRequest->attackBonus,
                attackRequest->damageType,
                attackRequest->ability);
            m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
        }
    }
    else if (attackRequest->kind == ActorAiAttackRequestKind::ActorMelee)
    {
        applyMonsterActorMeleeAttackToMapActor(
            attackRequest->targetActorIndex,
            attackRequest->damage,
            actor.actorId,
            attackRequest->attackBonus,
            attackRequest->damageType);
    }
}

bool OutdoorWorldRuntime::outdoorActorCanApplyPartyMeleeImpact(const MapActorState &actor) const
{
    if (m_pPartyRuntime == nullptr || actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    const OutdoorMoveState &localMoveState = m_pPartyRuntime->movementState();
    const ActorPartyBody body = actorPartyBody(actor, localMoveState.x, localMoveState.y, localMoveState.footZ);

    struct
    {
        float x;
        float y;
        float footZ;
    } const partyMoveState = {body.x, body.y, body.footZ};

    const float actorTargetZ =
        actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
    const float partyTargetZ = partyMoveState.footZ + PartyTargetHeightOffset;
    const float deltaX = partyMoveState.x - actor.preciseX;
    const float deltaY = partyMoveState.y - actor.preciseY;
    const float deltaZ = partyTargetZ - actorTargetZ;

    if (length3d(deltaX, deltaY, deltaZ) > GameplayActorService::MonsterMeleeImpactReach
        || (m_pGameplayActorService != nullptr && !m_pGameplayActorService->meleeReachesVertically(
            actor.preciseZ, float(actor.height), partyMoveState.footZ, m_partyCollisionHeight)))
    {
        return false;
    }

    // An MM9 walker's blow lands only within its sweep (a party that stepped back during the wind-up is missed).
    if (const Mm9AiProfile *pMm9Profile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
        pMm9Profile != nullptr && pMm9Profile->attackReach > 0.0f
        && !mm9MeleeSweepReaches(pMm9Profile->meleeSweep, pMm9Profile->attackReach, float(actor.radius),
            m_partyCollisionRadius, length2d(deltaX, deltaY)))
    {
        return false;
    }

    return hasClearOutdoorLineOfSight(
        bx::Vec3{actor.preciseX, actor.preciseY, actorTargetZ},
        bx::Vec3{partyMoveState.x, partyMoveState.y, partyTargetZ});
}

void OutdoorWorldRuntime::applyOutdoorActorTerminalUpdate(
    size_t actorIndex,
    MapActorState &actor,
    const ActorAiUpdate &update)
{
    const bool terminalActor =
        actor.isDead
        || actor.currentHp <= 0
        || actor.aiState == ActorAiState::Dying
        || actor.aiState == ActorAiState::Dead;

    if (!terminalActor)
    {
        return;
    }

    resetCrowdSteeringState(actor);

    if (update.movementIntent.clearVelocity
        && actor.aiState != ActorAiState::Dying
        && actor.aiState != ActorAiState::Dead
        && actor.aiState != ActorAiState::Stunned)
    {
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
    }

    if (update.state.attackImpactTriggered)
    {
        actor.attackImpactTriggered = *update.state.attackImpactTriggered;
    }
    else
    {
        actor.attackImpactTriggered = false;
    }

    if (update.state.dead && *update.state.dead)
    {
        setMapActorDead(actorIndex, true, false);
        return;
    }

    if (update.state.motionState)
    {
        actor.aiState = outdoorActorAiStateFromGameplay(*update.state.motionState);
    }

    if (update.animation.animationState)
    {
        actor.animation = outdoorActorAnimationFromGameplay(*update.animation.animationState);
    }

    if (update.animation.animationTimeTicks)
    {
        actor.animationTimeTicks = *update.animation.animationTimeTicks;
    }

    if (update.state.actionSeconds)
    {
        actor.actionSeconds = *update.state.actionSeconds;
    }

    syncOutdoorActorIntegerPosition(actor);
}

void OutdoorWorldRuntime::syncOutdoorActorIntegerPosition(MapActorState &actor) const
{
    actor.x = static_cast<int>(std::lround(actor.preciseX));
    actor.y = static_cast<int>(std::lround(actor.preciseY));
    actor.z = static_cast<int>(std::lround(actor.preciseZ));
}

void OutdoorWorldRuntime::activateOutdoorActorCorpsePhysics(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

    if (pStats != nullptr && pStats->canFly && m_outdoorMovementController)
    {
        ensureOutdoorActorMovementState(actor, *pStats);
        actor.movementState.airborne = true;
    }

    if (std::find(
            m_actorCorpsePhysicsActorIndices.begin(),
            m_actorCorpsePhysicsActorIndices.end(),
            actorIndex)
        == m_actorCorpsePhysicsActorIndices.end())
    {
        m_actorCorpsePhysicsActorIndices.push_back(actorIndex);
    }
}

void OutdoorWorldRuntime::applyOutdoorActorCorpsePhysicsSteps(
    const std::vector<bool> &activeActorMask,
    const std::vector<uint8_t> &actorPhysicsApplied)
{
    if (m_actorCorpsePhysicsActorIndices.empty())
    {
        return;
    }

    if (m_outdoorMovementController && m_pMonsterTable != nullptr)
    {
        m_outdoorMovementController->setActorColliders(
            buildNearbyActorMovementColliders(m_mapActors, activeActorMask, *m_pMonsterTable));
    }

    size_t writeIndex = 0;

    for (size_t actorIndex : m_actorCorpsePhysicsActorIndices)
    {
        if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
        {
            continue;
        }

        MapActorState &actor = m_mapActors[actorIndex];

        if (!outdoorActorCorpsePhysicsNeedsStep(actor))
        {
            continue;
        }

        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

        if (pStats == nullptr)
        {
            continue;
        }

        const bool alreadyApplied =
            actorIndex < actorPhysicsApplied.size() && actorPhysicsApplied[actorIndex] != 0;

        if (!alreadyApplied)
        {
            applyOutdoorActorPhysicsStep(actorIndex, *pStats, activeActorMask, false);
        }

        if (outdoorActorCorpsePhysicsNeedsStep(actor))
        {
            m_actorCorpsePhysicsActorIndices[writeIndex] = actorIndex;
            ++writeIndex;
        }
    }

    m_actorCorpsePhysicsActorIndices.resize(writeIndex);
}

bool OutdoorWorldRuntime::applyOutdoorActorPhysicsStep(
    size_t actorIndex,
    const MonsterTable::MonsterStatsEntry &stats,
    const std::vector<bool> &activeActorMask,
    bool refreshActorColliders)
{
    if (actorIndex >= m_mapActors.size() || !m_outdoorMovementController || m_pMonsterTable == nullptr)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    if (actor.anchored)
    {
        actor.velocityX = actor.velocityY = actor.velocityZ = actor.intendedSpeed = 0.0f;
        actor.movementState.verticalVelocity = 0.0f;
        return false;
    }
    ensureOutdoorActorMovementState(actor, stats);

    const bool terminalCorpse = outdoorActorIsTerminalCorpse(actor);
    const bool actorCanFly = stats.canFly && !terminalCorpse;
    const bool airborne = !actorCanFly && actor.movementState.airborne;
    const bool hasVelocity =
        std::abs(actor.velocityX) > 0.001f
        || std::abs(actor.velocityY) > 0.001f
        || std::abs(actor.velocityZ) > 0.001f;

    if (!airborne && !hasVelocity)
    {
        return false;
    }

    if (refreshActorColliders)
    {
        m_outdoorMovementController->setActorColliders(
            buildNearbyActorMovementColliders(m_mapActors, activeActorMask, *m_pMonsterTable));
    }
    std::vector<size_t> contactedActorIndices;
    const float collisionRadius = actorCollisionRadius(actor, &stats);
    bx::Vec3 resolvedVelocity = {actor.velocityX, actor.velocityY, actor.velocityZ};
    // A push's step for a living walker on the ground is refused where an indoor one would be (preventGroundActorLedge
    // Drop): over a drop, into water or lava (a swimmer aside) or the void. Its own walk is never guarded here.
    const bool guardPush = actor.pushed && !terminalCorpse && !actorCanFly && !airborne && m_pOutdoorMapData != nullptr
        && actor.currentHp > 0 && !actor.isDead;
    const OutdoorMoveState pushStartState = actor.movementState;
    actor.movementState = m_outdoorMovementController->resolveOutdoorActorMove(
        actor.movementState,
        OutdoorBodyDimensions{collisionRadius, actorCollisionHeight(actor, collisionRadius)},
        actor.velocityX,
        actor.velocityY,
        actor.velocityZ,
        actorCanFly,
        ActorUpdateStepSeconds,
        &contactedActorIndices,
        OutdoorIgnoredActorCollider{OutdoorActorCollisionSource::MapDelta, actorIndex},
        &resolvedVelocity);

    if (guardPush
        && outdoorPushStepRefused(*m_pOutdoorMapData, m_outdoorLandMask, &*m_outdoorMovementController, stats,
            actor, pushStartState, collisionRadius))
    {
        actor.movementState = pushStartState;
        resolvedVelocity = {0.0f, 0.0f, 0.0f};
        actor.pushed = false;
    }

    syncActorFromMovementState(actor);
    applyResolvedActorHorizontalVelocity(actor, resolvedVelocity, false);
    actor.velocityZ = actor.movementState.verticalVelocity;
    const float inertiaDecay = actorInertiaDecayForStep(ActorUpdateStepSeconds);
    actor.velocityX *= inertiaDecay;
    actor.velocityY *= inertiaDecay;

    if (actorCanFly)
    {
        actor.velocityZ *= inertiaDecay;
    }

    if (actor.velocityX * actor.velocityX + actor.velocityY * actor.velocityY < ActorStopVelocitySquared)
    {
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
        actor.pushed = false;
    }

    if ((actorCanFly || (terminalCorpse && !actor.movementState.airborne))
        && actor.velocityZ * actor.velocityZ < ActorStopVelocitySquared)
    {
        actor.velocityZ = 0.0f;
    }

    if (!terminalCorpse && actor.movementState.airborne)
    {
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
    }

    return true;
}

void OutdoorWorldRuntime::applyOutdoorActorPostMovementAiUpdate(
    MapActorState &actor,
    const ActorAiUpdate &movementUpdate,
    float &desiredMoveX,
    float &desiredMoveY)
{
    if (movementUpdate.state.idleDecisionCount)
    {
        actor.idleDecisionCount = *movementUpdate.state.idleDecisionCount;
    }

    if (movementUpdate.state.pursueDecisionCount)
    {
        actor.pursueDecisionCount = *movementUpdate.state.pursueDecisionCount;
    }

    if (movementUpdate.state.crowdSideLockRemainingSeconds)
    {
        actor.crowdSideLockRemainingSeconds = *movementUpdate.state.crowdSideLockRemainingSeconds;
    }

    if (movementUpdate.state.crowdNoProgressSeconds)
    {
        actor.crowdNoProgressSeconds = *movementUpdate.state.crowdNoProgressSeconds;
    }

    if (movementUpdate.state.crowdLastEdgeDistance)
    {
        actor.crowdLastEdgeDistance = *movementUpdate.state.crowdLastEdgeDistance;
    }

    if (movementUpdate.state.crowdRetreatRemainingSeconds)
    {
        actor.crowdRetreatRemainingSeconds = *movementUpdate.state.crowdRetreatRemainingSeconds;
    }

    if (movementUpdate.state.crowdStandRemainingSeconds)
    {
        actor.crowdStandRemainingSeconds = *movementUpdate.state.crowdStandRemainingSeconds;
    }

    if (movementUpdate.state.crowdProbeEdgeDistance)
    {
        actor.crowdProbeEdgeDistance = *movementUpdate.state.crowdProbeEdgeDistance;
    }

    if (movementUpdate.state.crowdProbeElapsedSeconds)
    {
        actor.crowdProbeElapsedSeconds = *movementUpdate.state.crowdProbeElapsedSeconds;
    }

    if (movementUpdate.state.crowdEscapeAttempts)
    {
        actor.crowdEscapeAttempts = *movementUpdate.state.crowdEscapeAttempts;
    }

    if (movementUpdate.state.crowdSideSign)
    {
        actor.crowdSideSign = *movementUpdate.state.crowdSideSign;
    }

    if (movementUpdate.movementIntent.updateCrowdProbePosition)
    {
        actor.crowdProbeX = actor.preciseX;
        actor.crowdProbeY = actor.preciseY;
        desiredMoveX = movementUpdate.movementIntent.desiredMoveX;
        desiredMoveY = movementUpdate.movementIntent.desiredMoveY;
    }

    if (movementUpdate.movementIntent.clearVelocity)
    {
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
    }

    if (movementUpdate.movementIntent.action == ActorAiMovementAction::Stand
        || movementUpdate.movementIntent.action == ActorAiMovementAction::Pursue
        || movementUpdate.movementIntent.action == ActorAiMovementAction::Flee)
    {
        actor.moveDirectionX = movementUpdate.movementIntent.moveDirectionX;
        actor.moveDirectionY = movementUpdate.movementIntent.moveDirectionY;
    }

    if (movementUpdate.movementIntent.updateYaw)
    {
        actor.yawRadians = movementUpdate.movementIntent.yawRadians;
    }

    if (movementUpdate.state.actionSeconds)
    {
        actor.actionSeconds = *movementUpdate.state.actionSeconds;
    }

    if (movementUpdate.state.motionState)
    {
        actor.aiState = outdoorActorAiStateFromGameplay(*movementUpdate.state.motionState);
    }

    if (movementUpdate.animation.animationState)
    {
        actor.animation = outdoorActorAnimationFromGameplay(*movementUpdate.animation.animationState);
    }

    if (movementUpdate.animation.animationTimeTicks)
    {
        actor.animationTimeTicks = *movementUpdate.animation.animationTimeTicks;
    }

    if (movementUpdate.state.idleDecisionSeconds)
    {
        actor.idleDecisionSeconds = *movementUpdate.state.idleDecisionSeconds;
    }

    if (movementUpdate.state.attackImpactTriggered)
    {
        actor.attackImpactTriggered = *movementUpdate.state.attackImpactTriggered;
    }
}

void OutdoorWorldRuntime::applyOutdoorActorMovementIntegration(
    size_t actorIndex,
    const MonsterTable::MonsterStatsEntry *pStats,
    const std::vector<bool> &activeActorMask,
    ActorAiMovementAction movementAction,
    float moveSpeed,
    float desiredMoveZ,
    bool meleePursuitActive,
    bool crowdSteeringActive,
    bool inMeleeRange,
    const GameplayWorldPoint &targetPosition,
    float targetEdgeDistance,
    bool targetHasAttackLineOfSight,
    float leashRadius,
    const GameplayWorldPoint &leashHome,
    const GameplayActorAiSystem &actorAiSystem,
    ActorAiState &nextAiState,
    ActorAnimation &nextAnimation,
    float &desiredMoveX,
    float &desiredMoveY)
{
    if (actorIndex >= m_mapActors.size() || pStats == nullptr)
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    PathPoint movementTarget = {targetPosition.x, targetPosition.y, targetPosition.z};
    const float collisionRadius = actorCollisionRadius(actor, pStats);
    const bool actorPathfindingEnabled = OutdoorActorPathfindingEnabled && outdoorActorPathfindingEnabled();
    bool actorPathPlanPending =
        actorPathfindingEnabled && m_actorPathRuntime.actorHasPendingPlan(actorIndex);
    bool actorPathActiveBeforeResolve =
        actorPathfindingEnabled && m_actorPathRuntime.actorHasActivePath(actorIndex);
    const bool actorPathCanUsePursuit =
        meleePursuitActive || !targetHasAttackLineOfSight;
    const bool actorPathCanUseIntent =
        movementAction == ActorAiMovementAction::Pursue
        && moveSpeed > 0.0f
        && actorPathCanUsePursuit
        && !inMeleeRange
        && actor.movementStateInitialized
        && m_outdoorMovementController
        && m_pOutdoorMapData != nullptr;
    ActorPathResolveResult pathResult = {};
    ActorPathResolveRequest pathRequest = {};
    PathObject pathObject = {};
    std::shared_ptr<const PathMap> pathDebugMap;
    bool actorPathMapAvailable = false;
    bool pathRequestReady = false;
    bool pathWaterCapable = false;

    if (!actorPathfindingEnabled)
    {
        m_actorPathRuntime.setWorkerCount(0);
    }

    if (actorPathfindingEnabled && !actorPathCanUseIntent && (actorPathPlanPending || actorPathActiveBeforeResolve))
    {
        m_actorPathRuntime.resetActor(actorIndex);
        actorPathPlanPending = false;
        actorPathActiveBeforeResolve = false;
    }

    if (actorPathfindingEnabled && actorPathCanUseIntent)
    {
        const bool waterCapable = pStats->canFly || canMonsterWalkOnWater(pStats);
        std::shared_ptr<const PathMap> pathMap = outdoorPathMap(!waterCapable);
        actorPathMapAvailable = pathMap != nullptr;
        pathWaterCapable = waterCapable;
        pathDebugMap = pathMap;

        if (pathMap != nullptr)
        {
            m_actorPathRuntime.setWorkerCount(OutdoorActorPathWorkerCount);

            pathObject = {};
            pathObject.canFly = pStats->canFly;
            pathObject.radius = collisionRadius;
            pathObject.height = actorCollisionHeight(actor, collisionRadius);
            pathObject.stepLength =
                pStats->canFly ? std::max(collisionRadius, 24.0f) : OutdoorGroundPathStepLength;
            pathObject.stepHeight = OutdoorGroundPathStepHeight;
            pathObject.dropHeight =
                std::max(pathObject.stepHeight, std::min(collisionRadius, pathObject.stepHeight * 2.0f));

            pathRequest = {};
            pathRequest.actorIndex = actorIndex;
            pathRequest.source = {
                actor.movementState.x,
                actor.movementState.y,
                actor.movementState.footZ
            };
            pathRequest.target = movementTarget;
            pathRequest.object = pathObject;
            pathRequest.preferredSourceFacetSourceId =
                !pStats->canFly
                    && actor.movementState.supportKind == OutdoorSupportKind::BModelFace
                        ? (m_pOutdoorMapData->sceneProfile == OutdoorSceneProfile::BModelWorld
                            ? cookedOutdoorNavigationSourceId(
                                *m_pOutdoorMapData,
                                actor.movementState.supportBModelIndex,
                                actor.movementState.supportFaceIndex)
                            : OutdoorPathfindingBuilder::bModelSourceId(
                                actor.movementState.supportBModelIndex,
                                actor.movementState.supportFaceIndex))
                        : -1;
            pathRequest.nodeLimit = OutdoorActorPathNodeLimit;
            pathRequest.mapRevision = pathMap->revision();
            pathRequest.sourceSnapDistance = waterCapable ? 0.0f : OutdoorGroundPathSourceSnapDistance;
            pathRequest.planningRange =
                pStats->canFly ? OutdoorFlyingPathPlanningRange : OutdoorGroundPathPlanningRange;
            pathRequest.waypointReachDistance =
                pStats->canFly
                    ? std::max(collisionRadius, OutdoorGroundPathMinWaypointReachDistance)
                    : std::clamp(
                        collisionRadius * 0.5f,
                        OutdoorGroundPathMinWaypointReachDistance,
                        OutdoorGroundPathMaxWaypointReachDistance);
            pathRequest.nowSeconds = m_actorPathRuntimeSeconds;
            pathRequest.failedRetrySeconds = OutdoorPathFailedRetrySeconds;
            pathRequest.directCheckIntervalSeconds = OutdoorPathDirectCheckIntervalSeconds;
            pathRequest.minReplanIntervalSeconds = OutdoorPathMinReplanIntervalSeconds;
            pathRequest.shortcutCheckIntervalSeconds = OutdoorPathShortcutCheckIntervalSeconds;
            pathRequest.allowPartialPath = !waterCapable;
            pathRequest.allowDirect = pStats->canFly;
            // Each actor replans at most once a second (minReplanIntervalSeconds); the step budget only spreads the
            // new plans over the steps.
            pathRequest.allowPlan = m_actorPathPlansThisStep < OutdoorActorPathPlanBudgetPerStep;
            pathRequestReady = true;

            pathResult = m_actorPathRuntime.resolveWaypoint(pathMap, pathRequest);

            if (pathResult.requested)
            {
                ++m_actorPathPlansThisStep;
            }

            if (pathResult.pathActive)
            {
                const float waypointDeltaX = pathResult.waypoint.x - actor.movementState.x;
                const float waypointDeltaY = pathResult.waypoint.y - actor.movementState.y;
                const float waypointDistance = length2d(waypointDeltaX, waypointDeltaY);

                if (waypointDistance > 0.001f && !crowdSteeringActive)
                {
                    desiredMoveX = waypointDeltaX / waypointDistance;
                    desiredMoveY = waypointDeltaY / waypointDistance;
                    movementTarget = pathResult.waypoint;
                }
            }

            if (logOutdoorPathfindingEnabled()
                && (pathResult.planned || pathResult.queued || pathResult.discarded || pathResult.failed))
            {
                std::cout << "[OutdoorPathfinding] plan actor=" << actorIndex
                    << " actor_id=" << actor.actorId
                    << " monster_id=" << actor.monsterId
                    << " name=\"" << actor.displayName << '"'
                    << " map_available=" << (actorPathMapAvailable ? 1 : 0)
                    << " water_capable=" << (waterCapable ? 1 : 0)
                    << " status=" << pathPlanStatusName(pathResult.planStatus)
                    << " planned=" << (pathResult.planned ? 1 : 0)
                    << " queued=" << (pathResult.queued ? 1 : 0)
                    << " active=" << (pathResult.pathActive ? 1 : 0)
                    << " waypoints=" << pathResult.waypointCount
                    << " waypoint_index=" << pathResult.waypointIndex
                    << " direct=" << (pathResult.directReachable ? 1 : 0)
                    << " discarded=" << (pathResult.discarded ? 1 : 0)
                    << " discard_reason=" << pathDiscardReasonName(pathResult.discardReason)
                    << " failed=" << (pathResult.failed ? 1 : 0)
                    << " nodes=" << pathResult.analyzedNodeCount
                    << " source=(" << pathRequest.source.x << ',' << pathRequest.source.y
                    << ',' << pathRequest.source.z << ')'
                    << " target=(" << pathRequest.target.x << ',' << pathRequest.target.y
                    << ',' << pathRequest.target.z << ')'
                    << " revision=" << pathRequest.mapRevision
                    << " allow_partial=" << (pathRequest.allowPartialPath ? 1 : 0)
                    << " source_snap=" << pathRequest.sourceSnapDistance
                    << " preferred_source=" << pathRequest.preferredSourceFacetSourceId
                    << " radius=" << pathObject.radius
                    << " step_length=" << pathObject.stepLength
                    << " step_height=" << pathObject.stepHeight;

                if (pathResult.planned || pathResult.failed || pathResult.discarded)
                {
                    const PathPlanDebugInfo &debug = pathResult.planDebug;
                    std::cout << " plan_source=(" << debug.requestSource.x << ','
                        << debug.requestSource.y << ',' << debug.requestSource.z << ')'
                        << " plan_target=(" << debug.requestTarget.x << ','
                        << debug.requestTarget.y << ',' << debug.requestTarget.z << ')'
                        << " snapped_source=(" << debug.snappedSource.x << ','
                        << debug.snappedSource.y << ',' << debug.snappedSource.z << ')'
                        << " snapped_target=(" << debug.snappedTarget.x << ','
                        << debug.snappedTarget.y << ',' << debug.snappedTarget.z << ')'
                        << " source_valid=" << (debug.sourceValid ? 1 : 0)
                        << " target_valid=" << (debug.targetValid ? 1 : 0)
                        << " plan_direct=" << (debug.directReachable ? 1 : 0)
                        << " preferred_source_snap=" << (debug.preferredSourceSnapUsed ? 1 : 0)
                        << " source_facet=" << pathFacetLogIndex(debug.sourceFloorFacet)
                        << " source_face=" << pathFacetSourceId(*pathMap, debug.sourceFloorFacet)
                        << " source_kind=" << pathFacetKind(*pathMap, debug.sourceFloorFacet)
                        << " target_facet=" << pathFacetLogIndex(debug.targetFloorFacet)
                        << " target_face=" << pathFacetSourceId(*pathMap, debug.targetFloorFacet)
                        << " target_kind=" << pathFacetKind(*pathMap, debug.targetFloorFacet)
                        << " best=(" << debug.bestPoint.x << ',' << debug.bestPoint.y
                        << ',' << debug.bestPoint.z << ')'
                        << " best_facet=" << pathFacetLogIndex(debug.bestFloorFacet)
                        << " best_face=" << pathFacetSourceId(*pathMap, debug.bestFloorFacet)
                        << " best_kind=" << pathFacetKind(*pathMap, debug.bestFloorFacet)
                        << " best_dist2d=" << debug.bestDistance2d
                        << " best_dist3d=" << debug.bestDistance3d
                        << " candidates=" << debug.generatedCandidates
                        << " accepted=" << debug.acceptedCandidates
                        << " reject_no_floor=" << debug.rejectedNoFloor
                        << " reject_step=" << debug.rejectedStepHeight
                        << " reject_walk=" << debug.rejectedWalkSegment
                        << " reject_fly=" << debug.rejectedFlyingInvalid
                        << " reject_dup=" << debug.rejectedDuplicate
                        << " reopened=" << debug.reopenedCandidates
                        << " skipped_closed=" << debug.skippedClosedNodes
                        << " max_step_dz=" << debug.maxRejectedStepDeltaZ
                        << " max_step_from=(" << debug.maxStepRejectFrom.x << ','
                        << debug.maxStepRejectFrom.y << ',' << debug.maxStepRejectFrom.z << ')'
                        << " max_step_to=(" << debug.maxStepRejectTo.x << ','
                        << debug.maxStepRejectTo.y << ',' << debug.maxStepRejectTo.z << ')';

                    const PathFloorQueryDebug sourceRawFloor =
                        pathMap->debugFloorQuery(pathRequest.source);
                    const PathFloorQueryDebug sourceStepFloor =
                        pathMap->debugFloorQuery({
                            pathRequest.source.x,
                            pathRequest.source.y,
                            pathRequest.source.z + pathObject.stepHeight
                        });
                    const PathFloorQueryDebug targetRawFloor =
                        pathMap->debugFloorQuery(pathRequest.target);
                    const PathFloorQueryDebug targetStepFloor =
                        pathMap->debugFloorQuery({
                            pathRequest.target.x,
                            pathRequest.target.y,
                            pathRequest.target.z + pathObject.stepHeight
                        });

                    appendPathFloorQueryDebug(std::cout, "source_raw_floor", *pathMap, sourceRawFloor);
                    appendPathFloorQueryDebug(std::cout, "source_step_floor", *pathMap, sourceStepFloor);
                    appendPathFloorQueryDebug(std::cout, "target_raw_floor", *pathMap, targetRawFloor);
                    appendPathFloorQueryDebug(std::cout, "target_step_floor", *pathMap, targetStepFloor);
                }

                if (pathResult.pathActive)
                {
                    std::cout << " waypoint=(" << pathResult.waypoint.x << ','
                        << pathResult.waypoint.y << ',' << pathResult.waypoint.z << ')';
                }

                std::cout << '\n';
            }
        }
    }

    const float desiredBeforeWaterX = desiredMoveX;
    const float desiredBeforeWaterY = desiredMoveY;
    const float candidateBeforeWaterX = actor.preciseX + desiredBeforeWaterX * moveSpeed * ActorUpdateStepSeconds;
    const float candidateBeforeWaterY = actor.preciseY + desiredBeforeWaterY * moveSpeed * ActorUpdateStepSeconds;
    bool actorWaterBefore = false;
    bool candidateWaterBefore = false;
    bool candidateWaterAfter = false;
    OutdoorWaterRestrictionResult waterRestrictionResult = OutdoorWaterRestrictionResult::None;

    if (m_pOutdoorMapData != nullptr)
    {
        actorWaterBefore =
            isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, actor.preciseX, actor.preciseY);
        candidateWaterBefore =
            isOutdoorMonsterWaterTile(
                *m_pOutdoorMapData,
                m_outdoorLandMask,
                candidateBeforeWaterX,
                candidateBeforeWaterY);
        waterRestrictionResult = applyOutdoorWaterRestriction(
            *m_pOutdoorMapData,
            m_outdoorLandMask,
            m_outdoorMovementController ? &*m_outdoorMovementController : nullptr,
            pStats,
            actor,
            collisionRadius,
            moveSpeed,
            desiredMoveX,
            desiredMoveY,
            nextAiState,
            nextAnimation);

        const float candidateAfterWaterX = actor.preciseX + desiredMoveX * moveSpeed * ActorUpdateStepSeconds;
        const float candidateAfterWaterY = actor.preciseY + desiredMoveY * moveSpeed * ActorUpdateStepSeconds;
        candidateWaterAfter =
            isOutdoorMonsterWaterTile(
                *m_pOutdoorMapData,
                m_outdoorLandMask,
                candidateAfterWaterX,
                candidateAfterWaterY);
    }

    // D-36: a swimmer in its water stays there: a step whose centre would leave the water tiles, or its placement's
    // home radius, slides along the shore or the radius, else stops; it keeps to the surface.
    const bool outdoorSwimmer = isOutdoorSwimmer(actor);

    if (outdoorSwimmer && outdoorActorInWater(actor)
        && (std::abs(desiredMoveX) > 0.001f || std::abs(desiredMoveY) > 0.001f))
    {
        float leashRadius = 0.0f;

        if (!actor.spawnedAtRuntime && m_pOutdoorMapDeltaData != nullptr
            && actorIndex < m_pOutdoorMapDeltaData->actors.size())
        {
            leashRadius = float(m_pOutdoorMapDeltaData->actors[actorIndex].leashRadius);
        }

        const auto stepAllowed = [&](float directionX, float directionY)
        {
            const float candidateX = actor.preciseX + directionX * moveSpeed * ActorUpdateStepSeconds;
            const float candidateY = actor.preciseY + directionY * moveSpeed * ActorUpdateStepSeconds;
            return outdoorSwimmerStepAllowed(
                isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, candidateX, candidateY), leashRadius,
                actor.preciseX - actor.homePreciseX, actor.preciseY - actor.homePreciseY,
                candidateX - actor.homePreciseX, candidateY - actor.homePreciseY);
        };

        if (!stepAllowed(desiredMoveX, desiredMoveY))
        {
            const bool alongXFirst = std::abs(desiredMoveX) >= std::abs(desiredMoveY);
            const float firstX = alongXFirst ? desiredMoveX : 0.0f;
            const float firstY = alongXFirst ? 0.0f : desiredMoveY;
            const float secondX = alongXFirst ? 0.0f : desiredMoveX;
            const float secondY = alongXFirst ? desiredMoveY : 0.0f;

            if (std::abs(firstX) + std::abs(firstY) > 0.001f && stepAllowed(firstX, firstY))
            {
                desiredMoveX = firstX;
                desiredMoveY = firstY;
            }
            else if (std::abs(secondX) + std::abs(secondY) > 0.001f && stepAllowed(secondX, secondY))
            {
                desiredMoveX = secondX;
                desiredMoveY = secondY;
            }
            else
            {
                desiredMoveX = 0.0f;
                desiredMoveY = 0.0f;
            }
        }
    }

    // A post's leash holds the step whatever steered it (D-54: a flyer's orbit or a path took it out of its circle).
    keepStepOnLeash(leashRadius, leashHome, actor.preciseX, actor.preciseY, desiredMoveX, desiredMoveY);

    float effectiveDesiredMoveZ = desiredMoveZ;

    if (pStats->canFly && std::abs(effectiveDesiredMoveZ) <= 0.001f)
    {
        const float actorTargetZ =
            actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
        const float verticalTargetDelta = movementTarget.z - actorTargetZ;

        if (std::abs(verticalTargetDelta) > 8.0f)
        {
            const float horizontalDistance =
                length2d(movementTarget.x - actor.preciseX, movementTarget.y - actor.preciseY);
            const float distance = length3d(horizontalDistance, 0.0f, verticalTargetDelta);

            if (distance > 0.001f)
            {
                effectiveDesiredMoveZ = std::clamp(verticalTargetDelta / distance, -1.0f, 1.0f);
            }
        }
    }

    if (outdoorSwimmer && pStats->canFly && m_pOutdoorMapData != nullptr)
    {
        const float surfaceZ = sampleOutdoorTerrainHeight(*m_pOutdoorMapData, actor.preciseX, actor.preciseY);
        effectiveDesiredMoveZ = std::clamp((surfaceZ - actor.preciseZ) / 64.0f, -1.0f, 1.0f);
    }

    if (moveSpeed > 0.0f && (std::abs(desiredMoveX) > 0.001f || std::abs(desiredMoveY) > 0.001f))
    {
        faceMoveDirection(actor, desiredMoveX, desiredMoveY);
    }

    actor.velocityX = desiredMoveX * moveSpeed;
    actor.velocityY = desiredMoveY * moveSpeed;
    // Its own walk takes over from a push: its steps keep their own rules for drops and water.
    actor.pushed = false;
    actor.intendedSpeed = length2d(actor.velocityX, actor.velocityY);
    if (pStats->canFly)
    {
        // A leashed flyer's step stays in its post's height band (keepFlightInBand).
        effectiveDesiredMoveZ = keepFlightInBand(
            leashRadius, leashHome, actor.preciseZ, moveSpeed * ActorUpdateStepSeconds, effectiveDesiredMoveZ);
        actor.velocityZ = effectiveDesiredMoveZ * moveSpeed;
    }
    const float movementStartX = actor.preciseX;
    const float movementStartY = actor.preciseY;
    const float movementStartZ = actor.preciseZ;
    const OutdoorMoveState movementStartState = actor.movementState;
    const bool wantedHorizontalMove =
        std::abs(desiredMoveX) > 0.001f || std::abs(desiredMoveY) > 0.001f;

    if (m_pOutdoorMapData != nullptr)
    {
        applyOeOutdoorSteepSlopeResponse(actor, *m_pOutdoorMapData, pStats);
    }

    const float moveDeltaX = actor.velocityX * ActorUpdateStepSeconds;
    const float moveDeltaY = actor.velocityY * ActorUpdateStepSeconds;
    bool moved = false;
    size_t contactedActorCount = 0;
    std::vector<size_t> contactedActorIndices;

    if (m_outdoorMovementController && actor.movementStateInitialized && m_pMonsterTable != nullptr)
    {
        m_outdoorMovementController->setActorColliders(
            buildNearbyActorMovementColliders(m_mapActors, activeActorMask, *m_pMonsterTable));
        const float collisionRadius = actorCollisionRadius(actor, pStats);
        const float collisionHeight = actorCollisionHeight(actor, collisionRadius);
        bx::Vec3 resolvedVelocity = {actor.velocityX, actor.velocityY, actor.velocityZ};
        bool resolvedVelocityUpdatesYaw = false;
        actor.movementState = m_outdoorMovementController->resolveOutdoorActorMove(
            actor.movementState,
            OutdoorBodyDimensions{collisionRadius, collisionHeight},
            actor.velocityX,
            actor.velocityY,
            actor.velocityZ,
            pStats->canFly,
            ActorUpdateStepSeconds,
            &contactedActorIndices,
            OutdoorIgnoredActorCollider{OutdoorActorCollisionSource::MapDelta, actorIndex},
            &resolvedVelocity,
            &resolvedVelocityUpdatesYaw);
        syncActorFromMovementState(actor);
        applyResolvedActorHorizontalVelocity(actor, resolvedVelocity, resolvedVelocityUpdatesYaw);
        actor.velocityZ = actor.movementState.verticalVelocity;
        moved = true;

        std::sort(contactedActorIndices.begin(), contactedActorIndices.end());
        contactedActorCount = static_cast<size_t>(
            std::distance(
                contactedActorIndices.begin(),
                std::unique(contactedActorIndices.begin(), contactedActorIndices.end())));
    }
    else
    {
        if (m_pOutdoorMapData != nullptr)
        {
        moved = tryMoveActorInWorld(
            actor,
            *m_pOutdoorMapData,
            m_outdoorFaces,
            pStats,
            moveDeltaX,
            moveDeltaY);

        if (!moved && std::abs(moveDeltaX) > 0.001f)
        {
            moved = tryMoveActorInWorld(
                actor,
                *m_pOutdoorMapData,
                m_outdoorFaces,
                pStats,
                moveDeltaX,
                0.0f);
        }

        if (!moved && std::abs(moveDeltaY) > 0.001f)
        {
            moved = tryMoveActorInWorld(
                actor,
                *m_pOutdoorMapData,
                m_outdoorFaces,
                pStats,
                0.0f,
                moveDeltaY);
        }
        }
        else
        {
        actor.preciseX += moveDeltaX;
        actor.preciseY += moveDeltaY;
        moved = true;
        }
    }

    const float actualMoveX = actor.preciseX - movementStartX;
    const float actualMoveY = actor.preciseY - movementStartY;
    const float actualMoveZ = actor.preciseZ - movementStartZ;
    const float actualMoveDistance = length2d(actualMoveX, actualMoveY);
    const bool movedHorizontally = actualMoveDistance > 0.001f;
    if (m_pWorldFxSystem != nullptr && movedHorizontally && m_pWorldFxSystem->waterRipples().enabled())
    {
        const OutdoorMoveState &state = actor.movementState;
        const bool onWater = !state.airborne && state.supportOnWater && !state.supportOnBurning;
        m_pWorldFxSystem->waterRipples().observe(uint32_t(actorIndex + 1),
            {actor.preciseX, actor.preciseY, actor.preciseZ}, onWater, collisionRadius);
    }
    bool actorWaterAfter = false;

    if (movedHorizontally && wantedHorizontalMove)
    {
        faceMoveDirection(actor, actualMoveX, actualMoveY);
    }

    if (m_pOutdoorMapData != nullptr)
    {
        actorWaterAfter =
            isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, actor.preciseX, actor.preciseY);
    }

    const bool pathMovementInteresting =
        pathResult.pathActive
        || pathResult.failed
        || pathResult.cooldown
        || pathResult.deferred
        || pathResult.discarded
        || pathResult.reachedWaypointCount > 0
        || pathResult.shortcutWaypointCount > 0
        || pathResult.stalledWaypointCount > 0;
    const bool waterRestrictionInteresting = waterRestrictionResult != OutdoorWaterRestrictionResult::None;
    const bool blockedInteresting = wantedHorizontalMove && !movedHorizontally;

    if (logOutdoorPathfindingEnabled()
        && (pathMovementInteresting || waterRestrictionInteresting || blockedInteresting))
    {
        std::cout << "[OutdoorPathfinding] move actor=" << actorIndex
            << " actor_id=" << actor.actorId
            << " monster_id=" << actor.monsterId
            << " name=\"" << actor.displayName << '"'
            << " action=" << actorAiMovementActionName(movementAction)
            << " path_enabled=" << (actorPathfindingEnabled ? 1 : 0)
            << " path_can_use=" << (actorPathCanUseIntent ? 1 : 0)
            << " path_map=" << (actorPathMapAvailable ? 1 : 0)
            << " water_capable=" << (pathWaterCapable ? 1 : 0)
            << " melee_pursuit=" << (meleePursuitActive ? 1 : 0)
            << " target_los=" << (targetHasAttackLineOfSight ? 1 : 0)
            << " in_melee=" << (inMeleeRange ? 1 : 0)
            << " path_active=" << (pathResult.pathActive ? 1 : 0)
            << " path_status=" << pathPlanStatusName(pathResult.planStatus)
            << " path_failed=" << (pathResult.failed ? 1 : 0)
            << " path_cooldown=" << (pathResult.cooldown ? 1 : 0)
            << " path_deferred=" << (pathResult.deferred ? 1 : 0)
            << " path_discarded=" << (pathResult.discarded ? 1 : 0)
            << " path_direct=" << (pathResult.directReachable ? 1 : 0)
            << " reached=" << pathResult.reachedWaypointCount
            << " shortcut=" << pathResult.shortcutWaypointCount
            << " stalled=" << pathResult.stalledWaypointCount
            << " wanted=" << (wantedHorizontalMove ? 1 : 0)
            << " moved_flag=" << (moved ? 1 : 0)
            << " moved_horizontal=" << (movedHorizontally ? 1 : 0)
            << " desired_before_water=(" << desiredBeforeWaterX << ',' << desiredBeforeWaterY << ')'
            << " desired_after_water=(" << desiredMoveX << ',' << desiredMoveY << ')'
            << " velocity=(" << actor.velocityX << ',' << actor.velocityY << ',' << actor.velocityZ << ')'
            << " start=(" << movementStartX << ',' << movementStartY << ',' << movementStartZ << ')'
            << " final=(" << actor.preciseX << ',' << actor.preciseY << ',' << actor.preciseZ << ')'
            << " delta=(" << actualMoveX << ',' << actualMoveY << ',' << actualMoveZ << ')'
            << " dist=" << actualMoveDistance
            << " water_result=" << outdoorWaterRestrictionResultName(waterRestrictionResult)
            << " actor_water_before=" << (actorWaterBefore ? 1 : 0)
            << " candidate_water_before=" << (candidateWaterBefore ? 1 : 0)
            << " candidate_water_after=" << (candidateWaterAfter ? 1 : 0)
            << " actor_water_after=" << (actorWaterAfter ? 1 : 0)
            << " start_support=" << outdoorSupportKindName(movementStartState.supportKind)
            << " start_support_bmodel=" << movementStartState.supportBModelIndex
            << " start_support_face=" << movementStartState.supportFaceIndex
            << " start_support_fluid=" << (movementStartState.supportIsFluid ? 1 : 0)
            << " start_support_water=" << (movementStartState.supportOnWater ? 1 : 0)
            << " start_airborne=" << (movementStartState.airborne ? 1 : 0)
            << " final_support=" << outdoorSupportKindName(actor.movementState.supportKind)
            << " final_support_bmodel=" << actor.movementState.supportBModelIndex
            << " final_support_face=" << actor.movementState.supportFaceIndex
            << " final_support_fluid=" << (actor.movementState.supportIsFluid ? 1 : 0)
            << " final_support_water=" << (actor.movementState.supportOnWater ? 1 : 0)
            << " final_airborne=" << (actor.movementState.airborne ? 1 : 0)
            << " contacts=" << contactedActorCount
            << " target=(" << targetPosition.x << ',' << targetPosition.y << ',' << targetPosition.z << ')'
            << " target_edge=" << targetEdgeDistance;

        if (pathRequestReady)
        {
            std::cout << " path_source=(" << pathRequest.source.x << ','
                << pathRequest.source.y << ',' << pathRequest.source.z << ')'
                << " path_target=(" << pathRequest.target.x << ','
                << pathRequest.target.y << ',' << pathRequest.target.z << ')'
                << " source_snap=" << pathRequest.sourceSnapDistance
                << " allow_partial=" << (pathRequest.allowPartialPath ? 1 : 0);
        }

        if (pathResult.pathActive)
        {
            std::cout << " waypoint=(" << pathResult.waypoint.x << ','
                << pathResult.waypoint.y << ',' << pathResult.waypoint.z << ')';
        }

        if (pathDebugMap != nullptr)
        {
            const PathFloorQueryDebug startPathFloor =
                pathDebugMap->debugFloorQuery({movementStartX, movementStartY, movementStartZ});
            const PathFloorQueryDebug finalPathFloor =
                pathDebugMap->debugFloorQuery({actor.preciseX, actor.preciseY, actor.preciseZ});

            appendPathFloorQueryDebug(std::cout, "start_path_floor", *pathDebugMap, startPathFloor);
            appendPathFloorQueryDebug(std::cout, "final_path_floor", *pathDebugMap, finalPathFloor);
        }

        std::cout << '\n';
    }

    ActorAiFacts movementFacts = {};
    movementFacts.actorIndex = actorIndex;
    movementFacts.actorId = actor.actorId;
    movementFacts.identity.hostilityType = actor.hostilityType;
    movementFacts.stats.canFly = pStats->canFly;
    movementFacts.runtime.motionState = actorAiMotionStateFromOutdoor(actor.aiState);
    movementFacts.runtime.actionSeconds = actor.actionSeconds;
    movementFacts.runtime.crowdNoProgressSeconds = actor.crowdNoProgressSeconds;
    movementFacts.runtime.crowdLastEdgeDistance = actor.crowdLastEdgeDistance;
    movementFacts.runtime.crowdRetreatRemainingSeconds = actor.crowdRetreatRemainingSeconds;
    movementFacts.runtime.crowdStandRemainingSeconds = actor.crowdStandRemainingSeconds;
    movementFacts.runtime.crowdProbeEdgeDistance = actor.crowdProbeEdgeDistance;
    movementFacts.runtime.crowdProbeElapsedSeconds = actor.crowdProbeElapsedSeconds;
    movementFacts.runtime.pursueDecisionCount = actor.pursueDecisionCount;
    movementFacts.runtime.crowdEscapeAttempts = actor.crowdEscapeAttempts;
    movementFacts.runtime.crowdSideSign = actor.crowdSideSign;
    movementFacts.runtime.yawRadians = actor.yawRadians;
    movementFacts.world.listenerPosition = {partyX(), partyY(), partyFootZ()};
    movementFacts.runtime.idleDecisionCount = actor.idleDecisionCount;
    movementFacts.runtime.boredAnimationSeconds = actorAnimationSeconds(
        m_pActorSpriteFrameTable, actor, ActorAnimation::Bored, 2.0f);
    movementFacts.movement.position = GameplayWorldPoint{actor.preciseX, actor.preciseY, actor.preciseZ};
    movementFacts.movement.moveDirectionX = actor.moveDirectionX;
    movementFacts.movement.moveDirectionY = actor.moveDirectionY;
    movementFacts.movement.velocityX = actor.velocityX;
    movementFacts.movement.velocityY = actor.velocityY;
    movementFacts.movement.velocityZ = actor.velocityZ;
    movementFacts.movement.contactedActorCount = contactedActorCount;

    if (!contactedActorIndices.empty())
    {
        const size_t contactedActorIndex = contactedActorIndices.front();

        if (contactedActorIndex < m_mapActors.size())
        {
            const MapActorState &contactedActor = m_mapActors[contactedActorIndex];
            movementFacts.movement.hasContactedActor = true;
            movementFacts.movement.contactedActorHostilityType = contactedActor.hostilityType;
            movementFacts.movement.contactedActorPosition =
                GameplayWorldPoint{contactedActor.preciseX, contactedActor.preciseY, contactedActor.preciseZ};
        }
    }

    movementFacts.movement.meleePursuitActive = meleePursuitActive;
    movementFacts.movement.inMeleeRange = inMeleeRange;
    movementFacts.movement.allowCrowdSteering = m_pGameplayActorService != nullptr;
    movementFacts.movement.movementBlocked = wantedHorizontalMove && !movedHorizontally;
    movementFacts.target.currentPosition = targetPosition;
    movementFacts.target.hasCurrentMovementPosition = pathResult.pathActive;
    movementFacts.target.currentMovementPosition =
        GameplayWorldPoint{pathResult.waypoint.x, pathResult.waypoint.y, pathResult.waypoint.z};
    movementFacts.target.currentEdgeDistance = targetEdgeDistance;
    const ActorAiUpdate movementUpdate = actorAiSystem.updateActorAfterWorldMovement(movementFacts);
    applyOutdoorActorPostMovementAiUpdate(actor, movementUpdate, desiredMoveX, desiredMoveY);
    applyOutdoorActorAudioRequests(movementUpdate.audioRequests);
}

void OutdoorWorldRuntime::updateOutdoorInactiveAndInvalidActors(
    const std::vector<bool> &activeActorMask)
{
    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

        // Held by a Time Stop: nothing of it runs, its timers included.
        if (actorTimeStopped(actor))
        {
            continue;
        }

        if (pStats == nullptr)
        {
            const InactiveActorDeathFrame earlyDeathFrame = resolveInactiveActorDeathFrame(
                actor.isDead,
                actor.currentHp <= 0,
                actor.currentHp <= 0 && actor.aiState == ActorAiState::Dying,
                actor.actionSeconds,
                ActorUpdateStepSeconds);

            if (earlyDeathFrame.action == InactiveActorDeathAction::HoldDead)
            {
                resetCrowdSteeringState(actor);
                actor.aiState = ActorAiState::Dead;
                actor.animation = ActorAnimation::Dead;
                continue;
            }

            if (earlyDeathFrame.action == InactiveActorDeathAction::MarkDead
                || earlyDeathFrame.action == InactiveActorDeathAction::AdvanceDying)
            {
                spawnBloodSplatForActorIfNeeded(actorIndex);
                resetCrowdSteeringState(actor);
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.attackImpactTriggered = false;

                if (earlyDeathFrame.action == InactiveActorDeathAction::AdvanceDying)
                {
                    actor.animation = ActorAnimation::Dying;
                    actor.animationTimeTicks += ActorUpdateStepSeconds * TicksPerSecond;
                    actor.actionSeconds = earlyDeathFrame.actionSeconds;

                    if (earlyDeathFrame.finishedDying)
                    {
                        setMapActorDead(actorIndex, true, false);
                    }
                }
                else
                {
                    setMapActorDead(actorIndex, true, false);
                }

                continue;
            }

            resetCrowdSteeringState(actor);
            actor.animation = ActorAnimation::Standing;
            continue;
        }

        const bool selectedForActiveUpdate = actorIndex < activeActorMask.size() && activeActorMask[actorIndex];

        if (!selectedForActiveUpdate)
        {
            resetCrowdSteeringState(actor);

            const InactiveActorDeathFrame inactiveDeathFrame = resolveInactiveActorDeathFrame(
                actor.isDead,
                actor.currentHp <= 0,
                actor.currentHp <= 0 && actor.aiState == ActorAiState::Dying,
                actor.actionSeconds,
                ActorUpdateStepSeconds);

            if (inactiveDeathFrame.action == InactiveActorDeathAction::HoldDead)
            {
                actor.aiState = ActorAiState::Dead;
                actor.animation = ActorAnimation::Dead;
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.actionSeconds = 0.0f;
                actor.attackImpactTriggered = false;
                continue;
            }

            if (inactiveDeathFrame.action == InactiveActorDeathAction::MarkDead
                || inactiveDeathFrame.action == InactiveActorDeathAction::AdvanceDying)
            {
                spawnBloodSplatForActorIfNeeded(actorIndex);
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.attackImpactTriggered = false;

                if (inactiveDeathFrame.action == InactiveActorDeathAction::AdvanceDying)
                {
                    actor.aiState = ActorAiState::Dying;
                    actor.animation = ActorAnimation::Dying;
                    actor.animationTimeTicks += ActorUpdateStepSeconds * TicksPerSecond;
                    actor.actionSeconds = inactiveDeathFrame.actionSeconds;
                    applyOutdoorActorPhysicsStep(actorIndex, *pStats, activeActorMask);

                    if (inactiveDeathFrame.finishedDying)
                    {
                        setMapActorDead(actorIndex, true, false);
                    }
                }
                else
                {
                    setMapActorDead(actorIndex, true, false);
                }

                continue;
            }

            // Spell effects run out whether or not the actor's AI runs this step, as MM8's actor buffs expire on game
            // time: a summon outside the active set would otherwise never leave (indoors every actor's run down).
            if (m_turnBasedActorFacts.mode == ActorTurnBasedMode::RealTime && m_pGameplayActorService != nullptr)
            {
                GameplayActorSpellEffectState state = buildGameplayActorSpellEffectState(actor);

                if (GameplayActorService::hasRunningSpellEffectTimer(state))
                {
                    const bool defaultHostileToParty = m_pMonsterTable->isHostileToParty(
                        m_pGameplayActorService->relationMonsterId(actor.monsterId, actor.ally));
                    m_pGameplayActorService->updateSpellEffectTimers(
                        state, ActorUpdateStepSeconds, defaultHostileToParty);
                    applyGameplayActorSpellEffectState(state, actor);
                }
            }

            if (!pStats->canFly && actor.movementStateInitialized && actor.movementState.airborne)
            {
                applyOutdoorActorPhysicsStep(actorIndex, *pStats, activeActorMask);
            }
            continue;
        }
    }
}

void OutdoorWorldRuntime::applyActorFrameSideEffects(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    updateWorldItems(deltaSeconds);
    updateProjectiles(deltaSeconds, partyX, partyY, partyZ);
    updateFireSpikeTraps(deltaSeconds, partyX, partyY, partyZ);
}

void OutdoorWorldRuntime::updateMm9ActorReactions(
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ)
{
    for (size_t actorIndex : m_mm9CivilianActorIndices)
    {
        if (actorIndex >= m_mapActors.size())
        {
            continue;
        }

        MapActorState &actor = m_mapActors[actorIndex];
        if (!actor.mm9FleeingFromParty)
        {
            continue;
        }

        const float partyDistance = length3d(
            partyX - actor.preciseX,
            partyY - actor.preciseY,
            partyZ - actor.preciseZ);
        actor.mm9FleeRemainingSeconds = std::max(0.0f, actor.mm9FleeRemainingSeconds - deltaSeconds);
        actor.mm9HelpCooldownSeconds -= deltaSeconds;

        if (actor.isDead
            || actor.hostileToParty
            || actor.mm9FleeRemainingSeconds <= 0.0f
            || partyDistance >= Mm9CivilianRunawayDistance)
        {
            actor.mm9FleeingFromParty = false;
            actor.mm9FleeRemainingSeconds = 0.0f;
            actor.mm9HelpCooldownSeconds = 0.0f;

            if (!actor.isDead && !actor.hostileToParty)
            {
                actor.aiState = ActorAiState::Standing;
                actor.animation = ActorAnimation::Standing;
                actor.actionSeconds = 0.0f;
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.velocityX = 0.0f;
                actor.velocityY = 0.0f;
                actor.velocityZ = 0.0f;
            }
            continue;
        }

        if (actor.mm9HelpCooldownSeconds > 0.0f)
        {
            continue;
        }

        actor.mm9HelpCooldownSeconds = Mm9CivilianHelpIntervalSeconds;

        for (size_t guardIndex : m_mm9GuardActorIndices)
        {
            if (guardIndex >= m_mapActors.size())
            {
                continue;
            }

            MapActorState &guard = m_mapActors[guardIndex];

            if (!guard.usesMm9ActorRules
                || !guard.mm9Guard
                || guard.hostileToParty
                || isActorUnavailableForCombat(guard))
            {
                continue;
            }

            const float guardDistance = length3d(
                guard.preciseX - actor.preciseX,
                guard.preciseY - actor.preciseY,
                guard.preciseZ - actor.preciseZ);

            if (guardDistance <= Mm9GuardHelpRadius)
            {
                setMapActorHostileToParty(guardIndex, partyX, partyY, partyZ, true);
            }
        }
    }
}

void OutdoorWorldRuntime::startMm9CivilianFlee(MapActorState &actor)
{
    actor.mm9FleeingFromParty = true;
    actor.mm9FleeRemainingSeconds = Mm9CivilianRunawaySeconds;
    actor.mm9HelpCooldownSeconds = 0.0f;
    actor.hasDetectedParty = false;
}

bool OutdoorWorldRuntime::shouldTraceOutdoorActorAi(float deltaSeconds)
{
    if (!environmentFlagEnabled("OPENYAMM_OUTDOOR_ACTOR_AI_TRACE"))
    {
        m_actorAiTraceAccumulatorSeconds = 0.0f;
        return false;
    }

    m_actorAiTraceAccumulatorSeconds += std::max(0.0f, deltaSeconds);

    if (m_actorAiTraceAccumulatorSeconds < OutdoorActorAiTraceIntervalSeconds)
    {
        return false;
    }

    m_actorAiTraceAccumulatorSeconds = 0.0f;
    return true;
}

void OutdoorWorldRuntime::traceOutdoorActorAiDecisions(
    const ActorAiFrameFacts &facts,
    const ActorAiFrameResult &result,
    const std::vector<bool> &activeActorMask) const
{
    size_t emittedCount = 0;
    const auto traceActorFacts =
        [&](const ActorAiFacts &actorFacts)
    {
        if (!outdoorActorAiTraceActorIncluded(actorFacts, emittedCount))
        {
            return;
        }

        ++emittedCount;

        const ActorAiUpdate *pUpdate = findActorAiUpdate(result, actorFacts.actorIndex);
        const bool active =
            actorFacts.actorIndex < activeActorMask.size() && activeActorMask[actorFacts.actorIndex];
        std::ostringstream line;
        line << "outdoor_actor_ai_decision"
             << " map=\"" << m_map.fileName << "\""
             << " actor=" << actorFacts.actorIndex
             << " actor_id=" << actorFacts.actorId
             << " monster=" << actorFacts.identity.monsterId
             << " name=\"" << actorFacts.identity.displayName << "\""
             << " active=" << (active ? "true" : "false")
             << " service=" << (m_pGameplayActorService != nullptr ? "true" : "false")
             << " hostile_party=" << (actorFacts.status.hostileToParty ? "true" : "false")
             << " default_hostile=" << (actorFacts.status.defaultHostileToParty ? "true" : "false")
             << " detected_party=" << (actorFacts.status.hasDetectedParty ? "true" : "false")
             << " motion=" << static_cast<int>(actorFacts.runtime.motionState)
             << " anim=" << static_cast<int>(actorFacts.runtime.animationState)
             << " idle_secs=" << actorFacts.runtime.idleDecisionSeconds
             << " action_secs=" << actorFacts.runtime.actionSeconds
             << " idle_count=" << actorFacts.runtime.idleDecisionCount
             << " pos=(" << actorFacts.movement.position.x
             << "," << actorFacts.movement.position.y
             << "," << actorFacts.movement.position.z << ")"
             << " party_dist=" << actorFacts.movement.distanceToParty
             << " movement_allowed=" << (actorFacts.movement.movementAllowed ? "true" : "false")
             << " allow_idle_wander=" << (actorFacts.movement.allowIdleWander ? "true" : "false")
             << " wander_radius=" << actorFacts.movement.wanderRadius
             << " move_speed=" << actorFacts.movement.effectiveMoveSpeed
             << " target=" << actorAiTargetKindName(actorFacts.target.currentKind)
             << " target_actor=" << actorFacts.target.currentActorIndex
             << " target_can_sense=" << (actorFacts.target.currentCanSense ? "true" : "false")
             << " target_los=" << (actorFacts.target.currentHasAttackLineOfSight ? "true" : "false")
             << " target_dist=" << actorFacts.target.currentDistance
             << " target_edge=" << actorFacts.target.currentEdgeDistance;

        if (pUpdate != nullptr)
        {
            line << " update=true"
                 << " move_action=" << actorAiMovementActionName(pUpdate->movementIntent.action)
                 << " apply_move=" << (pUpdate->movementIntent.applyMovement ? "true" : "false")
                 << " desired=(" << pUpdate->movementIntent.desiredMoveX
                 << "," << pUpdate->movementIntent.desiredMoveY
                 << "," << pUpdate->movementIntent.desiredMoveZ << ")"
                 << " update_motion=" << (pUpdate->state.motionState
                     ? std::to_string(static_cast<int>(*pUpdate->state.motionState))
                     : "none")
                 << " update_idle_secs=" << (pUpdate->state.idleDecisionSeconds
                     ? std::to_string(*pUpdate->state.idleDecisionSeconds)
                     : "none")
                 << " update_action_secs=" << (pUpdate->state.actionSeconds
                     ? std::to_string(*pUpdate->state.actionSeconds)
                     : "none");
        }
        else
        {
            line << " update=false";
        }

        GAMEPLAY_DEBUG_TRACE(line.str());
    };

    for (const ActorAiFacts &actorFacts : facts.activeActors)
    {
        traceActorFacts(actorFacts);
    }

    for (const ActorAiFacts &actorFacts : facts.backgroundActors)
    {
        traceActorFacts(actorFacts);
    }
}

void OutdoorWorldRuntime::traceOutdoorActorAiAfter(const std::vector<bool> &activeActorMask) const
{
    size_t emittedCount = 0;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        ActorAiFacts facts = {};
        facts.actorIndex = actorIndex;
        facts.status.hostileToParty = actor.hostileToParty && !outdoorActorIsPartyControlled(actor.controlMode);
        facts.world.active = actorIndex < activeActorMask.size() && activeActorMask[actorIndex];
        facts.movement.distanceToParty = 0.0f;

        if (!outdoorActorAiTraceActorIncluded(facts, emittedCount))
        {
            continue;
        }

        ++emittedCount;

        GAMEPLAY_DEBUG_TRACE(
            "outdoor_actor_ai_after map=\"" + m_map.fileName + "\""
            + " actor=" + std::to_string(actorIndex)
            + " actor_id=" + std::to_string(actor.actorId)
            + " monster=" + std::to_string(actor.monsterId)
            + " name=\"" + actor.displayName + "\""
            + " active=" + (facts.world.active ? "true" : "false")
            + " pos=(" + std::to_string(actor.preciseX)
            + "," + std::to_string(actor.preciseY)
            + "," + std::to_string(actor.preciseZ) + ")"
            + " int_pos=(" + std::to_string(actor.x)
            + "," + std::to_string(actor.y)
            + "," + std::to_string(actor.z) + ")"
            + " ai=" + std::to_string(static_cast<int>(actor.aiState))
            + " anim=" + std::to_string(static_cast<int>(actor.animation))
            + " hostile_party=" + (facts.status.hostileToParty ? "true" : "false")
            + " detected_party=" + (actor.hasDetectedParty ? "true" : "false")
            + " idle_secs=" + std::to_string(actor.idleDecisionSeconds)
            + " action_secs=" + std::to_string(actor.actionSeconds)
            + " idle_count=" + std::to_string(actor.idleDecisionCount)
            + " velocity=(" + std::to_string(actor.velocityX)
            + "," + std::to_string(actor.velocityY)
            + "," + std::to_string(actor.velocityZ) + ")"
            + " move_dir=(" + std::to_string(actor.moveDirectionX)
            + "," + std::to_string(actor.moveDirectionY) + ")");
    }
}

void OutdoorWorldRuntime::updateMm9FoundPlayerEvents(
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ)
{
    if (m_pInteractionView == nullptr
        || !m_eventRuntimeState.has_value()
        || m_eventRuntimeState->pendingDialogueContext.has_value()
        || m_mm9FoundPlayerActorIndices.empty())
    {
        return;
    }

    m_mm9FoundPlayerAccumulatorSeconds += std::max(0.0f, deltaSeconds);
    if (m_mm9FoundPlayerAccumulatorSeconds < Mm9TargetSearchSeconds)
    {
        return;
    }
    m_mm9FoundPlayerAccumulatorSeconds = 0.0f;

    for (size_t candidateIndex = 0; candidateIndex < m_mm9FoundPlayerActorIndices.size(); ++candidateIndex)
    {
        if (candidateIndex >= m_mm9FoundPlayerEventAttempted.size()
            || m_mm9FoundPlayerEventAttempted[candidateIndex])
        {
            continue;
        }

        const size_t actorIndex = m_mm9FoundPlayerActorIndices[candidateIndex];
        if (actorIndex >= m_mapActors.size()
            || m_pOutdoorMapDeltaData == nullptr
            || actorIndex >= m_pOutdoorMapDeltaData->actors.size())
        {
            m_mm9FoundPlayerEventAttempted[candidateIndex] = true;
            continue;
        }

        // MM9's player search perceives as its target search does: hearing all round, sight in front, a clear line.
        // A dead or dying actor fires no OnFoundPlayer (object.lto 0x10018380: only OnDeath and OnDeathDone).
        const MapActorState &actor = m_mapActors[actorIndex];
        if (actor.isDead || actor.currentHp <= 0)
        {
            continue;
        }

        const Mm9AiPlacementRecord *pPlacementRecord = mm9PlacementRecord(actorIndex);
        const Mm9AiPlacement placement = pPlacementRecord != nullptr ? pPlacementRecord->settings : Mm9AiPlacement{};
        const bx::Vec3 actorEye = {
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + std::max(32.0f, static_cast<float>(actor.height) * 0.75f),
        };
        const bx::Vec3 partyCentre = {partyX, partyY, partyZ + 96.0f};
        const float deltaX = partyCentre.x - actorEye.x;
        const float deltaY = partyCentre.y - actorEye.y;
        Mm9PerceptionInput perception = {};
        perception.distance = bx::length(bx::sub(partyCentre, actorEye));
        perception.inFront = std::cos(actor.yawRadians) * deltaX + std::sin(actor.yawRadians) * deltaY > 0.0f;
        perception.sight = placement.sight;
        perception.hearing = placement.hearing;
        perception.lineOfSight = perception.distance <= mm9PerceptionRange(placement.sight, placement.hearing, false)
            && hasClearOutdoorLineOfSight(actorEye, partyCentre);

        if (!mm9Perceives(perception))
        {
            continue;
        }

        m_mm9FoundPlayerEventAttempted[candidateIndex] = true;
        const MapDeltaActor &sourceActor = m_pOutdoorMapDeltaData->actors[actorIndex];
        const std::optional<uint16_t> eventId =
            mm9RudeFoundPlayerEventIdForSourceObject(sourceActor.mm9SourceObjectIndex);
        if (!eventId.has_value())
        {
            continue;
        }

        EventRuntimeState::ActiveHookContext hookContext = {};
        hookContext.actorIndex = static_cast<uint32_t>(actorIndex);
        const std::optional<EventRuntimeState::ActiveHookContext> previousHookContext =
            m_eventRuntimeState->activeHookContext;
        m_eventRuntimeState->activeHookContext = std::move(hookContext);
        size_t previousMessageCount = m_eventRuntimeState->messages.size();
        const bool executed = executeMapEvent(*eventId, previousMessageCount);
        m_eventRuntimeState->activeHookContext = previousHookContext;

        if (executed)
        {
            faceMapActorTowardPoint(actorIndex, partyX, partyY);
        }

        GAMEPLAY_DEBUG_TRACE(
            "outdoor_mm9_found_player"
            " actor=" + std::to_string(actorIndex)
            + " source_object_index=" + std::to_string(sourceActor.mm9SourceObjectIndex)
            + " event_id=" + std::to_string(*eventId)
            + " executed=" + std::string(executed ? "true" : "false")
            + " opened_dialog="
            + std::string(m_eventRuntimeState->pendingDialogueContext.has_value() ? "true" : "false"));

        if (m_eventRuntimeState->pendingDialogueContext.has_value())
        {
            break;
        }
    }
}

bool OutdoorWorldRuntime::sharedWithOtherPlayers() const
{
    return m_replica || !m_guestBodies.empty();
}

void OutdoorWorldRuntime::setGuestBodies(std::vector<GameplayGuestBody> bodies)
{
    m_guestBodies = std::move(bodies);
    m_waitingPlayerViews.keepPlayers(m_guestBodies);
}

uint32_t OutdoorWorldRuntime::grantKillExperienceToPlayers(const MonsterKillReward &reward)
{
    if (m_pParty == nullptr)
    {
        return 0;
    }

    const uint32_t granted = m_pParty->grantMonsterKillExperience(reward);

    if (m_guestBodies.empty())
    {
        return granted;
    }

    // The party that made the kill is the world's while its command runs: the local one, or a guest acting.
    MonsterKillReward otherReward = reward;
    otherReward.banksExperience = false;
    Party *pLocalParty = m_pPartyRuntime != nullptr ? &m_pPartyRuntime->party() : nullptr;

    if (pLocalParty != nullptr && pLocalParty != m_pParty)
    {
        pLocalParty->grantMonsterKillExperience(otherReward);
    }

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.pParty != nullptr && guest.pParty != m_pParty)
        {
            guest.pParty->grantMonsterKillExperience(otherReward);
        }
    }

    return granted;
}

Party *OutdoorWorldRuntime::swapActingParty(Party *pParty)
{
    Party *pPrevious = m_pParty;
    PlayerId player = LocalPlayer;

    // While another player's party acts, the party's place is where that player stands.
    m_actingBody.reset();

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.pParty == pParty)
        {
            player = guest.player;
            m_actingBody = guest.body;
        }
    }

    // Each player has their own open chest and corpse.
    m_waitingPlayerViews.exchange(m_actingPlayer, player, m_activeChestView, m_activeCorpseView);
    m_actingPlayer = player;
    m_pParty = pParty;
    return pPrevious;
}

void OutdoorWorldRuntime::assignActorPartyPlayers()
{
    const auto meleeSwing = [](const MapActorState &actor)
    {
        return actor.aiState == ActorAiState::Attacking
            && actor.animation == ActorAnimation::AttackMelee;
    };

    if (m_guestBodies.empty())
    {
        if (m_actorPartyPlayersAssigned)
        {
            for (MapActorState &actor : m_mapActors)
            {
                if (actor.partyPlayer != LocalPlayer && meleeSwing(actor))
                {
                    actor.attackImpactTriggered = true;
                }
                actor.partyPlayer = LocalPlayer;
            }

            m_actorPartyPlayersAssigned = false;
        }

        return;
    }

    // Whom each monster fights (chooseMonsterTarget): a party that can act and can be seen, the player that holds
    // it by having hurt it, else the nearest with some keep on its present target.
    m_actorPartyPlayersAssigned = true;
    const std::vector<MonsterTargetCandidate> candidates = monsterTargetCandidates();

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        if (meleeSwing(actor) && keepMeleeTarget(actor.partyPlayer, candidates, actor.attackImpactTriggered))
        {
            continue;
        }

        const std::optional<PlayerId> threat = m_gameMinutes < actor.threatUntilGameMinutes
            ? std::optional<PlayerId>(actor.threatPlayer) : std::nullopt;
        const PlayerId chosen = chooseMonsterTarget(
            actor.preciseX, actor.preciseY, actor.preciseZ, actor.partyPlayer, threat, candidates);

        if (chosen != actor.partyPlayer)
        {
            // Its route led to the party it fought before: it plans anew, with no wait left from a plan that
            // failed towards that one.
            actor.partyPlayer = chosen;
            ++actor.partyPlayerSwitches;
            m_actorPathRuntime.resetActor(actorIndex);
        }
    }
}

std::vector<MonsterTargetCandidate> OutdoorWorldRuntime::monsterTargetCandidates() const
{
    // The local player's own party and place, also while another player's party acts in its stead (a blow of that
    // player's is noted then).
    std::vector<MonsterTargetCandidate> candidates;

    if (m_pPartyRuntime != nullptr)
    {
        const Party &localParty = m_pPartyRuntime->party();
        candidates.push_back(MonsterTargetCandidate{LocalPlayer, m_pPartyRuntime->partyX(), m_pPartyRuntime->partyY(),
            m_pPartyRuntime->partyFootZ(), localParty.hasActableMember(),
            localParty.hasPartyBuff(PartyBuffId::Invisibility)});
    }

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.pParty != nullptr)
        {
            candidates.push_back(MonsterTargetCandidate{guest.player, guest.body.x, guest.body.y, guest.body.footZ,
                guest.pParty->hasActableMember(), guest.pParty->hasPartyBuff(PartyBuffId::Invisibility)});
        }
    }

    return candidates;
}

GameplayActorPartyTarget OutdoorWorldRuntime::actorPartyTarget(size_t actorIndex) const
{
    return actorIndex < m_mapActors.size()
        ? GameplayActorPartyTarget{m_mapActors[actorIndex].partyPlayer, m_mapActors[actorIndex].partyPlayerSwitches}
        : GameplayActorPartyTarget{};
}

GameplayWorldPoint OutdoorWorldRuntime::actorPartyFeet(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return GameplayWorldPoint{partyX(), partyY(), partyFootZ()};
    }

    const ActorPartyBody body = actorPartyBody(m_mapActors[actorIndex]);
    return GameplayWorldPoint{body.x, body.y, body.footZ};
}

PlayerId OutdoorWorldRuntime::nearestPartyPlayer(float x, float y) const
{
    PlayerId nearest = LocalPlayer;
    float nearestSquared = (partyX() - x) * (partyX() - x) + (partyY() - y) * (partyY() - y);

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        const float distanceSquared = (guest.body.x - x) * (guest.body.x - x) + (guest.body.y - y) * (guest.body.y - y);

        if (distanceSquared < nearestSquared)
        {
            nearestSquared = distanceSquared;
            nearest = guest.player;
        }
    }

    return nearest;
}

void OutdoorWorldRuntime::noteActorThreat(size_t actorIndex, PlayerId player)
{
    if (actorIndex >= m_mapActors.size() || m_guestBodies.empty())
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const std::optional<PlayerId> holder = m_gameMinutes < actor.threatUntilGameMinutes
        ? std::optional<PlayerId>(actor.threatPlayer) : std::nullopt;

    if (monsterBlowTakesHold(actor.preciseX, actor.preciseY, actor.preciseZ, player, holder, monsterTargetCandidates()))
    {
        actor.threatPlayer = player;
        actor.threatUntilGameMinutes = m_gameMinutes + MonsterThreatGameMinutes;
    }
}

OutdoorWorldRuntime::ActorPartyBody OutdoorWorldRuntime::actorPartyBody(
    const MapActorState &actor,
    float partyX,
    float partyY,
    float partyZ) const
{
    if (actor.partyPlayer != LocalPlayer)
    {
        for (const GameplayGuestBody &guest : m_guestBodies)
        {
            if (guest.player == actor.partyPlayer)
            {
                return ActorPartyBody{
                    guest.player, guest.pParty, guest.body.x, guest.body.y, guest.body.footZ, guest.body.flying};
            }
        }
    }

    return ActorPartyBody{LocalPlayer, m_pParty, partyX, partyY, partyZ,
        m_pPartyRuntime != nullptr && m_pPartyRuntime->partyMovementState().flying};
}

OutdoorWorldRuntime::ActorPartyBody OutdoorWorldRuntime::actorPartyBody(const MapActorState &actor) const
{
    return actorPartyBody(actor, partyX(), partyY(), partyFootZ());
}

bool OutdoorWorldRuntime::isOutdoorSwimmer(const MapActorState &actor) const
{
    const Mm9AiProfile *pProfile = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
    return m_pOutdoorMapData != nullptr && pProfile != nullptr && pProfile->archetype == Mm9AiArchetype::Swimmer;
}

bool OutdoorWorldRuntime::outdoorActorInWater(const MapActorState &actor) const
{
    return m_pOutdoorMapData != nullptr
        && outdoorBodyInWater(
            isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, actor.preciseX, actor.preciseY), false,
            actor.preciseZ, sampleOutdoorTerrainHeight(*m_pOutdoorMapData, actor.preciseX, actor.preciseY));
}

bool OutdoorWorldRuntime::outdoorPartyBodyInWater(const ActorPartyBody &party) const
{
    return m_pOutdoorMapData != nullptr
        && outdoorBodyInWater(isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, party.x, party.y),
            party.flying, party.footZ, sampleOutdoorTerrainHeight(*m_pOutdoorMapData, party.x, party.y));
}

void OutdoorWorldRuntime::updateMapActors(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    // A replica's monsters are its host's: here they only move on between the host's messages.
    if (m_replica)
    {
        updateGameplayScreenOverlay(deltaSeconds);
        updateReplicaActors(deltaSeconds);
        showPetLooks(deltaSeconds);
        return;
    }

    rollPendingCorpseLoot();
    if (deltaSeconds <= 0.0f || m_pMonsterTable == nullptr)
    {
        return;
    }

    detonatePendingDeathExplosions();
    m_actorAiPartyVelocity.update(partyX, partyY, deltaSeconds);
    m_guestPartyVelocities.update(m_guestBodies, deltaSeconds);

    updateMm9FoundPlayerEvents(deltaSeconds, partyX, partyY, partyZ);
    refreshHiddenDecorationEntities();

    updateActorFrameGlobalEffects(deltaSeconds, partyX, partyY, partyZ);
    bool traceActorAiThisFrame = shouldTraceOutdoorActorAi(deltaSeconds);

    while (m_actorUpdateAccumulatorSeconds >= ActorUpdateStepSeconds)
    {
        m_actorPathRuntimeSeconds += ActorUpdateStepSeconds;
        m_actorPathPlansThisStep = 0;
        if (!m_mm9CivilianActorIndices.empty())
        {
            updateMm9ActorReactions(ActorUpdateStepSeconds, partyX, partyY, partyZ);
        }

        if (!m_yellFleeingActorIndices.empty())
        {
            updateYellFleeing(ActorUpdateStepSeconds);
        }

        if (!OutdoorActorPathfindingEnabled || !outdoorActorPathfindingEnabled())
        {
            m_actorPathRuntime.setWorkerCount(0);
        }

        m_actorBehaviors.step(*this, ActorUpdateStepSeconds);
        assignActorPartyPlayers();
        const std::vector<bool> activeActorMask = selectOutdoorActiveActors(partyX, partyY, partyZ);
        ActorAiFrameFacts actorAiFacts =
            collectOutdoorActorAiFrameFacts(ActorUpdateStepSeconds, partyX, partyY, partyZ, activeActorMask);
        m_actorBehaviors.applyAiFacts(actorAiFacts);

        if (m_eventRuntimeState)
        {
            applyScriptedActorMoves(*m_eventRuntimeState, actorAiFacts);
            applyScriptedActorTargets(*m_eventRuntimeState, actorAiFacts);
        }

        for (const PetStepDecision &decision : applySummonerPets(actorAiFacts, m_petThreatMemory))
        {
            if (decision.actorIndex < m_mapActors.size())
            {
                m_mapActors[decision.actorIndex].petTargetActorId = decision.targetActorId;
                m_mapActors[decision.actorIndex].petAttackEnded |= decision.attackEnded;
            }
        }

        m_actorModifiers.applyChargeHolds(actorAiFacts);
        m_actorModifiers.applyFrenzies(actorAiFacts);
        updateActorDetonations(ActorUpdateStepSeconds);
        m_actorModifiers.applyDetonationHolds(actorAiFacts);

        if (m_pActorAiTrace != nullptr)
        {
            m_pActorAiTrace->applyOverrides(actorAiFacts);
        }

        const GameplayActorAiSystem actorAiSystem = {};
        const ActorAiFrameResult actorAiResult = actorAiSystem.updateActors(actorAiFacts);
        m_actorBehaviors.observeAiResult(actorAiResult);

        if (m_pActorAiTrace != nullptr)
        {
            m_pActorAiTrace->observe(actorAiFacts, actorAiResult);
            m_pActorAiTrace->runDueActions(*this);
        }

        if (traceActorAiThisFrame)
        {
            traceOutdoorActorAiDecisions(actorAiFacts, actorAiResult, activeActorMask);
        }
        applyOutdoorActorAiFrameResult(actorAiResult, activeActorMask, actorAiSystem);
        updateActorCharges(ActorUpdateStepSeconds);
        m_actorModifiers.tickStagger(ActorUpdateStepSeconds);
        // A turn-based action grant covers one AI decision.
        m_turnBasedActorFacts.actionGrantActorIndices.clear();
        if (traceActorAiThisFrame)
        {
            traceOutdoorActorAiAfter(activeActorMask);
            traceActorAiThisFrame = false;
        }

        updateOutdoorInactiveAndInvalidActors(activeActorMask);
        applyActorFrameSideEffects(ActorUpdateStepSeconds, partyX, partyY, partyZ);
        hideExpiredSummons();
        m_actorUpdateAccumulatorSeconds -= ActorUpdateStepSeconds;
    }
}

// A party member's summon whose time ran out is removed, as MM8 removes it (AIState Removed when its Summoned buff
// expires): hidden, it no longer acts, leaves no corpse and no longer counts against its caster's summon limit.
void OutdoorWorldRuntime::hideExpiredSummons()
{
    for (MapActorState &actor : m_mapActors)
    {
        if (actor.summonerMemberIndex >= 0 && !actor.isDead && !actor.isInvisible
            && actor.controlMode == ActorControlMode::None)
        {
            actor.isInvisible = true;
        }
    }
}

void OutdoorWorldRuntime::queueActorAiUpdate(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    m_actorAiUpdateQueued = true;
    m_queuedActorAiDeltaSeconds += deltaSeconds;
    m_queuedActorAiPartyX = partyX;
    m_queuedActorAiPartyY = partyY;
    m_queuedActorAiPartyZ = partyZ;
}

bool OutdoorWorldRuntime::spawnProjectileFromMapActor(
    const MapActorState &actor,
    const MonsterTable::MonsterStatsEntry &stats,
    MonsterAttackAbility ability,
    float targetX,
    float targetY,
    float targetZ,
    int damage,
    int attackBonus,
    uint32_t spellId,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    const std::string &projectileTokenOverride
)
{
    if (ability == MonsterAttackAbility::Spell1 || ability == MonsterAttackAbility::Spell2)
    {
        if (spellId != 0 && m_pSpellTable != nullptr)
        {
            const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(spellId));

            if (pSpellEntry != nullptr)
            {
                SpellCastRequest request = {};
                request.sourceKind = RuntimeSpellSourceKind::Actor;
                request.sourceId = actor.actorId;
                request.sourceMonsterId = actor.monsterId;
                request.fromSummonedMonster =
                    m_pGameplayActorService != nullptr
                    && m_pGameplayActorService->isPartyControlledActor(
                        gameplayActorControlModeFromOutdoor(actor.controlMode));
                request.ability = ability;
                request.spellId = spellId;
                request.damageType = GameMechanics::spellCombatDamageType(request.spellId, m_pSpellTable);
                request.skillLevel = skillLevel != 0 ? skillLevel : static_cast<uint32_t>(std::max(stats.level, 1));
                request.skillMastery = static_cast<uint32_t>(skillMastery);
                const std::array<float, 3> source =
                    mapActorModelLaunchPoint(actor, true).value_or(mapActorBodyLaunchPoint(actor));
                request.sourceX = source[0];
                request.sourceY = source[1];
                request.sourceZ = source[2];
                request.targetX = targetX;
                request.targetY = targetY;
                request.targetZ = targetZ;
                return castSpell(request);
            }
        }

        return castSpellFromMapActor(actor, stats, ability, targetX, targetY, targetZ);
    }

    if (m_pMonsterProjectileTable == nullptr || m_pObjectTable == nullptr || m_pSpellTable == nullptr)
    {
        std::cout
            << "Projectile spawn skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " reason=missing_runtime_tables"
            << '\n';
        return false;
    }

    ResolvedProjectileDefinition definition = {};

    MonsterTable::MonsterStatsEntry projectileStats = stats;
    if (!projectileTokenOverride.empty() && ability == MonsterAttackAbility::Attack2)
    {
        projectileStats.attack2MissileType = projectileTokenOverride;
    }

    if (!resolveProjectileDefinition(
            projectileStats,
            ability,
            *m_pMonsterProjectileTable,
            *m_pObjectTable,
            *m_pSpellTable,
            definition))
    {
        const std::string projectileToken =
            ability == MonsterAttackAbility::Attack1
                ? stats.attack1MissileType
                : ability == MonsterAttackAbility::Attack2 ? stats.attack2MissileType : std::string();
        const std::string spellName =
            ability == MonsterAttackAbility::Spell1
                ? stats.spell1Name
                : ability == MonsterAttackAbility::Spell2 ? stats.spell2Name : std::string();

        std::cout
            << "Projectile spawn skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " missile=\"" << debugStringOrNone(projectileToken) << "\""
            << " spell=\"" << debugStringOrNone(spellName) << "\""
            << " reason=unresolved_definition"
            << '\n';
        return false;
    }

    const std::optional<std::array<float, 3>> modelSource = mapActorModelLaunchPoint(actor, false);
    const std::array<float, 3> source = modelSource.value_or(mapActorBodyLaunchPoint(actor));
    const float sourceX = source[0];
    const float sourceY = source[1];
    const float sourceZ = source[2];
    const float aimX = targetX;
    const float aimY = targetY;
    const float aimZ = targetZ;
    const uint16_t objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    GameplayProjectileService::ProjectileSpawnRequest spawnRequest = {};
    spawnRequest.sourceKind = ProjectileState::SourceKind::Actor;
    spawnRequest.sourceId = actor.actorId;
    spawnRequest.sourceMonsterId = actor.monsterId;
    spawnRequest.fromSummonedMonster =
        m_pGameplayActorService != nullptr
        && m_pGameplayActorService->isPartyControlledActor(gameplayActorControlModeFromOutdoor(actor.controlMode));
    spawnRequest.ability = ability;
    spawnRequest.definition = buildGameplayProjectileDefinition(definition, objectSpriteFrameIndex);
    spawnRequest.damage = damage;
    spawnRequest.attackBonus = attackBonus;
    spawnRequest.damageType =
        ability == MonsterAttackAbility::Attack2
            ? GameMechanics::parseCombatDamageType(stats.attack2Type)
            : GameMechanics::parseCombatDamageType(stats.attack1Type);
    spawnRequest.shieldTier = definition.shieldTier;
    spawnRequest.impactSoundIdOverride = definition.impactSoundId;
    spawnRequest.sourceX = sourceX;
    spawnRequest.sourceY = sourceY;
    spawnRequest.sourceZ = sourceZ;
    spawnRequest.targetX = aimX;
    spawnRequest.targetY = aimY;
    spawnRequest.targetZ = aimZ;
    // A socket (staff head, bow) is already clear of the body; the body origin steps out of the actor's cylinder.
    spawnRequest.spawnForwardOffset = modelSource ? 0.0f : static_cast<float>(actor.radius) + 8.0f;
    // An attack missile with a burst (missile_blast, MM9's damageRadius) hits everyone around where it strikes.
    spawnRequest.explosionRadius = missileBlastRadius(
        m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(actor.monsterId) : nullptr, ability);
    const GameplayProjectileService::ProjectileSpawnResult spawnResult =
        projectileService().spawnProjectile(spawnRequest);
    const GameplayProjectileService::ProjectileSpawnEffects spawnEffects =
        projectileService().buildProjectileSpawnEffects(spawnResult);

    if (!applyProjectileSpawnEffects(
            spawnResult,
            spawnEffects,
            "monster",
            "monster_projectile_zero_distance"))
    {
        std::cout
            << "Projectile spawn skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " reason=zero_distance_target"
            << '\n';
        return false;
    }

    return true;
}

bool OutdoorWorldRuntime::castSpellFromMapActor(
    const MapActorState &actor,
    const MonsterTable::MonsterStatsEntry &stats,
    MonsterAttackAbility ability,
    float targetX,
    float targetY,
    float targetZ
)
{
    if (m_pSpellTable == nullptr)
    {
        std::cout
            << "Spell cast skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " reason=missing_spell_table"
            << '\n';
        return false;
    }

    const std::string &spellName =
        ability == MonsterAttackAbility::Spell1 ? stats.spell1Name : stats.spell2Name;

    if (spellName.empty())
    {
        std::cout
            << "Spell cast skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " reason=empty_spell_name"
            << '\n';
        return false;
    }

    if (!isProjectileSpellName(spellName) && !isMonsterConditionSpellName(spellName) && spellName != "meteor shower"
        && spellName != "starburst")
    {
        std::cout
            << "Spell cast skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " spell=\"" << spellName << "\""
            << " reason=unsupported_nonprojectile_spell"
            << '\n';
        return false;
    }

    const SpellEntry *pSpellEntry = m_pSpellTable->findByName(spellName);

    if (pSpellEntry == nullptr)
    {
        std::cout
            << "Spell cast skipped actor=" << actor.actorId
            << " ability=" << monsterAttackAbilityName(ability)
            << " spell=\"" << spellName << "\""
            << " reason=spell_not_found"
            << '\n';
        return false;
    }

    SpellCastRequest request = {};
    request.sourceKind = RuntimeSpellSourceKind::Actor;
    request.sourceId = actor.actorId;
    request.sourceMonsterId = actor.monsterId;
    request.fromSummonedMonster =
        m_pGameplayActorService != nullptr
        && m_pGameplayActorService->isPartyControlledActor(gameplayActorControlModeFromOutdoor(actor.controlMode));
    request.ability = ability;
    request.spellId = static_cast<uint32_t>(pSpellEntry->id);
    request.damageType = GameMechanics::spellCombatDamageType(request.spellId, m_pSpellTable);
    request.skillLevel = static_cast<uint32_t>(std::max(stats.level, 1));
    const SpellId resolvedSpellId = spellIdFromValue(std::max(pSpellEntry->id, 0));
    request.skillMastery = resolvedSpellId == SpellId::MeteorShower
        ? static_cast<uint32_t>(SkillMastery::Master)
        : resolvedSpellId == SpellId::Starburst
        ? static_cast<uint32_t>(SkillMastery::Grandmaster)
        : static_cast<uint32_t>(SkillMastery::None);
    const std::array<float, 3> source = mapActorModelLaunchPoint(actor, true).value_or(mapActorBodyLaunchPoint(actor));
    request.sourceX = source[0];
    request.sourceY = source[1];
    request.sourceZ = source[2];
    request.targetX = targetX;
    request.targetY = targetY;
    request.targetZ = targetZ;
    return castSpell(request);
}

std::array<float, 3> OutdoorWorldRuntime::mapActorBodyLaunchPoint(const MapActorState &actor) const
{
    constexpr float LaunchHeightFactor = 0.7f;
    const float launchHeight = m_pMonsterTable != nullptr
        ? actorLaunchHeight(*m_pMonsterTable, m_pActorSpriteFrameTable, actor.monsterId, actor.height, actor.height,
            actor.drawScale, mapActorVisualScale(actor), LaunchHeightFactor)
        : GameMechanics::actorLaunchHeight(actor.height, LaunchHeightFactor, 0.0f);
    return {actor.preciseX, actor.preciseY, actor.preciseZ + std::max(24.0f, launchHeight)};
}

ActorAttackTiming OutdoorWorldRuntime::mapActorAttackTiming(
    const MapActorState &actor, ActorModelManifest::AttackRole role) const
{
    const ActorAnimation animation =
        role == ActorModelManifest::AttackRole::Melee ? ActorAnimation::AttackMelee : ActorAnimation::AttackRanged;
    return actorAttackTiming(m_pMonsterTable != nullptr ? m_pMonsterTable->actorModels() : nullptr, actor.monsterId,
        role, actorAnimationSeconds(m_pActorSpriteFrameTable, actor, animation, actor.attackAnimationSeconds),
        actorAttackImpactSeconds(m_pActorSpriteFrameTable, actor, animation));
}

std::optional<std::array<float, 3>> OutdoorWorldRuntime::mapActorModelLaunchPoint(
    const MapActorState &actor, bool spell) const
{
    if (m_pWorldFxSystem == nullptr)
    {
        return std::nullopt;
    }
    for (size_t index = 0; index < m_mapActors.size(); ++index)
    {
        if (m_mapActors[index].actorId == actor.actorId)
        {
            return m_pWorldFxSystem->actorLaunchPoint(index, spell, actor.preciseX, actor.preciseY, actor.preciseZ,
                static_cast<float>(actor.radius), static_cast<float>(actor.height));
        }
    }
    return std::nullopt;
}

bool OutdoorWorldRuntime::castSpell(const SpellCastRequest &request)
{
    if (request.sourceKind == RuntimeSpellSourceKind::Event)
    {
        if (const EventProjectileSpellDefinition *pEventProjectile =
                eventProjectileSpellDefinition(request.spellId))
        {
            if (m_pObjectTable == nullptr)
            {
                return false;
            }

            ResolvedProjectileDefinition definition = {};

            if (!::OpenYAMM::Game::resolveObjectProjectileDefinition(
                    pEventProjectile->objectId,
                    pEventProjectile->impactObjectId,
                    *m_pObjectTable,
                    definition))
            {
                return false;
            }

            definition.spellId = static_cast<int>(request.spellId);
            return castDirectSpellProjectile(request, definition);
        }
    }

    if (m_pObjectTable == nullptr || m_pSpellTable == nullptr)
    {
        return false;
    }

    const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(request.spellId));

    if (pSpellEntry == nullptr)
    {
        return false;
    }

    ResolvedProjectileDefinition definition = {};

    if (!resolveSpellDefinition(*pSpellEntry, *m_pObjectTable, definition))
    {
        return false;
    }

    if (isSpellId(request.spellId, SpellId::MeteorShower))
    {
        if (request.sourceKind == RuntimeSpellSourceKind::Actor && petBodyIndex(request.sourceId))
        {
            definition.objectFlags |= ObjectDescSparesParty;
        }

        return castMeteorShower(request, definition);
    }

    if (isSpellId(request.spellId, SpellId::Starburst))
    {
        return castStarburst(request, definition);
    }

    // A monster's Sparks is a volley over a fan (monsterSpellProjectileCount, monsterSpellVolleyTarget).
    const uint32_t projectileCount = request.sourceKind == RuntimeSpellSourceKind::Actor
        ? monsterSpellProjectileCount(request.spellId, static_cast<SkillMastery>(request.skillMastery))
        : 1;

    if (projectileCount > 1)
    {
        bool anySpawned = false;

        for (uint32_t projectileIndex = 0; projectileIndex < projectileCount; ++projectileIndex)
        {
            SpellCastRequest shot = request;
            const std::array<float, 3> target = monsterSpellVolleyTarget({request.sourceX, request.sourceY,
                request.sourceZ}, {request.targetX, request.targetY, request.targetZ}, projectileCount,
                projectileIndex);
            shot.targetX = target[0];
            shot.targetY = target[1];
            shot.targetZ = target[2];
            anySpawned = castDirectSpellProjectile(shot, definition) || anySpawned;
        }

        return anySpawned;
    }

    return castDirectSpellProjectile(request, definition);
}

bool OutdoorWorldRuntime::resolveObjectProjectileDefinition(
    int objectId,
    int impactObjectId,
    ResolvedProjectileDefinition &definition) const
{
    if (m_pObjectTable == nullptr)
    {
        return false;
    }

    return ::OpenYAMM::Game::resolveObjectProjectileDefinition(objectId, impactObjectId, *m_pObjectTable, definition);
}

bool OutdoorWorldRuntime::castDirectSpellProjectile(
    const SpellCastRequest &request,
    const ResolvedProjectileDefinition &definition
)
{
    return spawnSpellProjectile(
        request,
        definition,
        request.sourceX,
        request.sourceY,
        request.sourceZ,
        request.targetX,
        request.targetY,
        request.targetZ,
        0.0f);
}

bool OutdoorWorldRuntime::spawnDeathBlossomFalloutProjectiles(
    const ProjectileState &projectile,
    float x,
    float y,
    float z)
{
    ResolvedProjectileDefinition definition = {};

    if (!resolveObjectProjectileDefinition(4092, 4091, definition))
    {
        return false;
    }

    const uint16_t objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    const GameplayProjectileService::ProjectileDefinition projectileDefinition =
        buildGameplayProjectileDefinition(definition, objectSpriteFrameIndex);
    const std::vector<GameplayProjectileService::ProjectileSpawnResult> falloutResults =
        projectileService().spawnDeathBlossomFalloutProjectiles(projectile, projectileDefinition, x, y, z);
    bool spawnedAny = false;

    for (const GameplayProjectileService::ProjectileSpawnResult &spawnResult : falloutResults)
    {
        const GameplayProjectileService::ProjectileSpawnEffects spawnEffects =
            projectileService().buildProjectileSpawnEffects(spawnResult);

        if (applyProjectileSpawnEffects(
                spawnResult,
                spawnEffects,
                projectileSourceKindName(spawnResult.projectile.sourceKind),
                "death_blossom_fallout_zero_distance"))
        {
            spawnedAny = true;
        }
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::castMeteorShower(
    const SpellCastRequest &request,
    const ResolvedProjectileDefinition &definition
)
{
    const std::vector<GameplayProjectileService::AreaSpellProjectileShot> shots =
        projectileService().buildMeteorShowerProjectileShots(
            request.skillMastery,
            projectileService().nextProjectileId(),
            request.targetX,
            request.targetY,
            request.targetZ);
    bool spawnedAny = false;

    for (const GameplayProjectileService::AreaSpellProjectileShot &shot : shots)
    {
        float meteorTargetZ = shot.targetZ;

        if (m_pOutdoorMapData != nullptr && !m_pOutdoorMapData->noTerrain)
        {
            meteorTargetZ = std::max(
                meteorTargetZ,
                sampleOutdoorTerrainHeight(*m_pOutdoorMapData, shot.targetX, shot.targetY));
        }

        const float meteorSourceZ = meteorTargetZ + shot.sourceHeightOffset;
        spawnedAny = spawnSpellProjectile(
            request,
            definition,
            shot.sourceX,
            shot.sourceY,
            meteorSourceZ,
            shot.targetX,
            shot.targetY,
            meteorTargetZ,
            0.0f)
            || spawnedAny;
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::castStarburst(
    const SpellCastRequest &request,
    const ResolvedProjectileDefinition &definition
)
{
    const std::vector<GameplayProjectileService::AreaSpellProjectileShot> shots =
        projectileService().buildStarburstProjectileShots(
            projectileService().nextProjectileId(),
            request.targetX,
            request.targetY,
            request.targetZ);
    bool spawnedAny = false;

    for (const GameplayProjectileService::AreaSpellProjectileShot &shot : shots)
    {
        float starTargetZ = shot.targetZ;
        float starSourceBaseZ = shot.targetZ;

        if (m_pOutdoorMapData != nullptr && !m_pOutdoorMapData->noTerrain)
        {
            starTargetZ = std::max(
                starTargetZ,
                sampleOutdoorTerrainHeight(*m_pOutdoorMapData, shot.targetX, shot.targetY));
            starSourceBaseZ = std::max(
                starSourceBaseZ,
                sampleOutdoorTerrainHeight(*m_pOutdoorMapData, shot.sourceX, shot.sourceY));
        }

        const float starSourceZ = starSourceBaseZ + shot.sourceHeightOffset;
        spawnedAny = spawnSpellProjectile(
            request,
            definition,
            shot.sourceX,
            shot.sourceY,
            starSourceZ,
            shot.targetX,
            shot.targetY,
            starTargetZ,
            0.0f)
            || spawnedAny;
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::spawnSpellProjectile(
    const SpellCastRequest &request,
    const ResolvedProjectileDefinition &definition,
    float sourceX,
    float sourceY,
    float sourceZ,
    float targetX,
    float targetY,
    float targetZ,
    float spawnForwardOffset
)
{
    const uint16_t objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    GameplayProjectileService::ProjectileSpawnRequest spawnRequest = {};
    spawnRequest.sourceKind = projectileSourceKindFromSpellSource(request.sourceKind);
    spawnRequest.sourceId = request.sourceId;
    spawnRequest.sourcePartyMemberIndex = request.sourcePartyMemberIndex;

    // Hesper's Kinetic Coil: the wearer's spells fly faster.
    if (spawnRequest.sourceKind == ProjectileState::SourceKind::Party && m_pParty != nullptr)
    {
        spawnRequest.speedMultiplier =
            implantProjectileSpeedMultiplier(m_pParty->member(request.sourcePartyMemberIndex));
    }
    spawnRequest.sourceMonsterId = request.sourceMonsterId;
    spawnRequest.fromSummonedMonster = request.fromSummonedMonster;
    spawnRequest.ability = request.ability;
    spawnRequest.definition = buildGameplayProjectileDefinition(definition, objectSpriteFrameIndex);
    if (request.effectSoundIdOverride > 0)
    {
        spawnRequest.definition.effectSoundId = static_cast<int>(request.effectSoundIdOverride);
    }
    spawnRequest.impactSoundIdOverride = request.impactSoundIdOverride;
    spawnRequest.skillLevel = request.skillLevel;
    spawnRequest.skillMastery = request.skillMastery;
    spawnRequest.damage = request.damage;
    spawnRequest.critical = request.critical;
    spawnRequest.chainCount = request.chainCount;
    spawnRequest.chainShare = request.chainShare;
    spawnRequest.chainRadius = request.chainRadius;
    spawnRequest.partyBlast = request.partyBlast;
    spawnRequest.attackBonus = request.attackBonus;
    spawnRequest.useActorHitChance = request.useActorHitChance;
    spawnRequest.damageType = request.damageType;
    spawnRequest.turnBasedPendingAction = request.turnBasedPendingAction;
    spawnRequest.sourceX = sourceX;
    spawnRequest.sourceY = sourceY;
    spawnRequest.sourceZ = sourceZ;
    spawnRequest.targetX = targetX;
    spawnRequest.targetY = targetY;
    spawnRequest.targetZ = targetZ;
    spawnRequest.spawnForwardOffset = spawnForwardOffset;
    spawnRequest.allowInstantImpact = true;
    const GameplayProjectileService::ProjectileSpawnResult spawnResult =
        projectileService().spawnProjectile(spawnRequest);
    const GameplayProjectileService::ProjectileSpawnEffects spawnEffects =
        projectileService().buildProjectileSpawnEffects(spawnResult);

    return applyProjectileSpawnEffects(
        spawnResult,
        spawnEffects,
        spellSourceKindName(request.sourceKind),
        "spell_zero_distance");
}

void OutdoorWorldRuntime::spawnProjectileImpact(
    const ProjectileState &projectile,
    float x,
    float y,
    float z,
    bool centerVertically,
    size_t targetActorIndex)
{
    if (const std::optional<GameplayProjectileService::ProjectileAudioRequest> audioRequest =
            projectileService().buildProjectileImpactAudioRequest(projectile, x, y, z))
    {
        pushProjectileAudioEvent(*audioRequest);
    }

    std::optional<GameplayProjectileService::ProjectileImpactVisualDefinition> impactDefinition;
    if (projectile.impactObjectDescriptionId != 0 && m_pObjectTable != nullptr)
    {
        impactDefinition = projectileService().buildProjectileImpactVisualDefinition(
            projectile.impactObjectDescriptionId,
            m_pObjectTable,
            m_pProjectileSpriteFrameTable);
    }
    else if (GameplayProjectileService::projectileVisualModeUsesDedicatedFxImpact(projectile))
    {
        GameplayProjectileService::ProjectileImpactVisualDefinition fallbackDefinition = {};
        fallbackDefinition.lifetimeTicks = 32;
        fallbackDefinition.objectName = projectile.objectName;
        fallbackDefinition.objectSpriteName = projectile.objectSpriteName;
        impactDefinition = std::move(fallbackDefinition);
    }

    if (!impactDefinition)
    {
        return;
    }

    const GameplayProjectileService::ProjectileImpactSpawnResult result =
        spawnProjectileImpactVisual(projectile, *impactDefinition, x, y, z, centerVertically, targetActorIndex);

    if (result.spawned && result.pImpact != nullptr)
    {
        logProjectileImpactEffect(projectile, *result.pImpact);
    }
}

bool OutdoorWorldRuntime::spawnWaterSplashImpact(float x, float y, float z)
{
    if (m_pObjectTable == nullptr || m_pProjectileSpriteFrameTable == nullptr)
    {
        return false;
    }

    const std::optional<GameplayProjectileService::ProjectileImpactVisualDefinition> splashDefinition =
        projectileService().buildWaterSplashImpactVisualDefinition(m_pObjectTable, m_pProjectileSpriteFrameTable);

    if (!splashDefinition)
    {
        return false;
    }

    spawnWaterSplashImpactVisual(*splashDefinition, x, y, z);

    if (const std::optional<GameplayProjectileService::ProjectileAudioRequest> audioRequest =
            projectileService().buildWaterSplashAudioRequest(x, y, z))
    {
        pushProjectileAudioEvent(*audioRequest);
    }
    return true;
}

bool OutdoorWorldRuntime::projectileSourceIsFriendlyToActor(
    const ProjectileState &projectile,
    const MapActorState &actor) const
{
    GameplayProjectileService::ProjectileActorRelationFacts facts = {};
    facts.eventSource = projectile.sourceId == EventSpellSourceId;
    facts.targetHostileToParty = actor.hostileToParty;

    if (m_pGameplayActorService != nullptr)
    {
        facts.targetPartyControlled = m_pGameplayActorService->isPartyControlledActor(
            gameplayActorControlModeFromOutdoor(actor.controlMode));

        if (facts.targetPartyControlled
            && !projectile.fromSummonedMonster
            && projectile.sourceKind == ProjectileState::SourceKind::Actor)
        {
            // A shot whose shooter is gone came from the party's enemy: nobody else shoots near its summons.
            facts.sourceHostileToParty = true;

            for (const MapActorState &source : m_mapActors)
            {
                if (source.actorId == projectile.sourceId)
                {
                    facts.sourceHostileToParty = source.hostileToParty;
                    break;
                }
            }
        }
        // The map's evt.SetMonsterRelation rows decide, as they do whom the shooter targets.
        const EventRuntimeState *pRelationEvents = eventRuntimeState();
        facts.sourceMonsterKnown = projectile.sourceMonsterId != 0;
        facts.sourceMonsterFriendlyToTarget = facts.sourceMonsterKnown
            && m_pGameplayActorService->monsterIdsAreFriendly(projectile.sourceMonsterId, actor.monsterId,
                pRelationEvents != nullptr ? &pRelationEvents->monsterRelationOverrides : nullptr);
    }

    return projectileService().isProjectileSourceFriendlyToActor(projectile, facts);
}

int OutdoorWorldRuntime::resolveProjectilePartyImpactDamage(const ProjectileState &projectile) const
{
    GameplayProjectileService::ProjectilePartyImpactDamageInput input =
        buildProjectilePartyImpactDamageInput(projectile, m_pMonsterTable, m_pSpellTable, m_mapActors);
    input.spellDamagePercent = spellDamagePercent();
    return projectileService().resolveProjectilePartyImpactDamage(input);
}

GameplayProjectileService::ProjectileAreaImpactInput OutdoorWorldRuntime::buildProjectileAreaImpactInput(
    const ProjectileState &projectile,
    const bx::Vec3 &impactPoint,
    float impactRadius,
    float partyX,
    float partyY,
    float partyZ,
    bool canHitParty,
    size_t directActorIndex) const
{
    GameplayProjectileService::ProjectileAreaImpactInput input = {};
    input.impactX = impactPoint.x;
    input.impactY = impactPoint.y;
    input.impactZ = impactPoint.z;
    input.impactRadius = impactRadius;
    input.partyX = partyX;
    input.partyY = partyY;
    input.partyZ = partyZ;
    input.partyCollisionRadius = m_partyCollisionRadius;
    input.partyCollisionHeight = m_partyCollisionHeight;
    input.canHitParty = canHitParty;
    input.nonPartyProjectileDamage = resolveProjectilePartyImpactDamage(projectile);
    input.actors.reserve(m_mapActors.size());

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        GameplayProjectileService::ProjectileAreaImpactActorFacts actorFacts = {};
        actorFacts.actorIndex = actorIndex;
        actorFacts.actorId = actor.actorId;
        actorFacts.x = actor.preciseX;
        actorFacts.y = actor.preciseY;
        actorFacts.z = actor.preciseZ;
        actorFacts.radius = actor.radius;
        actorFacts.height = actor.height;
        actorFacts.unavailableForCombat = isActorUnavailableForCombat(actor);
        actorFacts.friendlyToProjectileSource = projectile.sourceKind != ProjectileState::SourceKind::Party
            ? projectileSourceIsFriendlyToActor(projectile, actor)
            : actor.petKind != SummonedPetKind::None && !gameRulesFor(m_pParty).combat.harmsPets();
        actorFacts.directImpactActor = actorIndex == directActorIndex;
        input.actors.push_back(actorFacts);
    }

    return input;
}

Party *OutdoorWorldRuntime::playerParty(PlayerId player) const
{
    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.player == player && guest.pParty != nullptr)
        {
            return guest.pParty;
        }
    }

    return m_pParty;
}

PlayerId OutdoorWorldRuntime::actingPlayer() const
{
    return m_pGameplayProjectileService != nullptr ? m_pGameplayProjectileService->spawningPlayer() : LocalPlayer;
}

const Party *OutdoorWorldRuntime::missileParty(const GameplayProjectileService::ProjectileState &projectile) const
{
    // The party that shot it: another player's where the host's game shot it for that player.
    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.player == projectile.sourcePlayer && guest.pParty != nullptr)
        {
            return guest.pParty;
        }
    }

    return m_pParty;
}

int OutdoorWorldRuntime::resolvePartyProjectileDamageMultiplier(
    const ProjectileState &projectile,
    size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size()
        || m_pParty == nullptr
        || m_pMonsterTable == nullptr)
    {
        return 1;
    }

    const Character *pSourceMember = missileParty(projectile)->member(projectile.sourcePartyMemberIndex);
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable->findStatsById(m_mapActors[actorIndex].monsterId);

    if (pSourceMember == nullptr || pStats == nullptr)
    {
        return 1;
    }

    return projectileService().resolvePartyProjectileDamageMultiplier(
        projectile,
        pSourceMember,
        m_pItemTable,
        m_pSpecialItemEnchantTable,
        pStats->kindFlags,
        gameRulesFor(m_pParty).combat);
}

GameplayProjectileService::ProjectileDirectActorImpactInput
OutdoorWorldRuntime::buildProjectileDirectActorImpactInput(
    const ProjectileState &projectile,
    size_t actorIndex) const
{
    GameplayProjectileService::ProjectileDirectActorImpactInput input = {};

    if (actorIndex >= m_mapActors.size())
    {
        return input;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const float distanceToTarget = std::max(
        0.0f,
        length3d(
            actor.preciseX - projectile.sourceX,
            actor.preciseY - projectile.sourceY,
            actor.preciseZ - projectile.sourceZ)
            - static_cast<float>(actor.radius));

    input.actorIndex = actorIndex;
    input.actorId = actor.actorId;
    input.targetMonsterId = actor.monsterId;
    input.targetArmorClass = effectiveMapActorArmorClass(actorIndex);
    input.damageMultiplier = resolvePartyProjectileDamageMultiplier(projectile, actorIndex);
    input.pCombatRules = &gameRulesFor(m_pParty).combat;
    input.targetFacts = actor.rulesetFacts;
    input.partyCount = m_pParty != nullptr ? int(std::max<size_t>(1, m_pParty->members().size())) : 1;
    input.pShooter =
        m_pParty != nullptr && projectile.sourceKind == GameplayProjectileService::ProjectileState::SourceKind::Party
        ? missileParty(projectile)->member(projectile.sourcePartyMemberIndex)
        : nullptr;
    input.halfIncomingMissileDamage =
        m_pGameplayActorService != nullptr
            && m_pGameplayActorService->halveIncomingMissileDamage(buildGameplayActorSpellEffectState(actor));
    input.targetDistance = distanceToTarget;
    input.nonPartyProjectileDamage = resolveProjectilePartyImpactDamage(projectile);
    return input;
}

void OutdoorWorldRuntime::buildOutdoorFaceSpatialIndex()
{
    m_outdoorFaceGridCells.clear();
    m_outdoorFaceVisitGenerations.clear();
    m_outdoorFaceVisitGenerationCounter = 1;
    m_outdoorFaceGridMinX = 0.0f;
    m_outdoorFaceGridMinY = 0.0f;
    m_outdoorFaceGridWidth = 0;
    m_outdoorFaceGridHeight = 0;

    if (m_outdoorFaces.empty())
    {
        return;
    }

    float minX = m_outdoorFaces.front().minX;
    float maxX = m_outdoorFaces.front().maxX;
    float minY = m_outdoorFaces.front().minY;
    float maxY = m_outdoorFaces.front().maxY;

    for (const OutdoorFaceGeometryData &face : m_outdoorFaces)
    {
        minX = std::min(minX, face.minX);
        maxX = std::max(maxX, face.maxX);
        minY = std::min(minY, face.minY);
        maxY = std::max(maxY, face.maxY);
    }

    m_outdoorFaceGridMinX = minX;
    m_outdoorFaceGridMinY = minY;
    m_outdoorFaceGridWidth = std::max<size_t>(
        1,
        static_cast<size_t>(std::floor((maxX - minX) / OutdoorFaceSpatialCellSize)) + 1);
    m_outdoorFaceGridHeight = std::max<size_t>(
        1,
        static_cast<size_t>(std::floor((maxY - minY) / OutdoorFaceSpatialCellSize)) + 1);
    m_outdoorFaceGridCells.assign(m_outdoorFaceGridWidth * m_outdoorFaceGridHeight, {});
    m_outdoorFaceVisitGenerations.assign(m_outdoorFaces.size(), 0);

    for (size_t faceIndex = 0; faceIndex < m_outdoorFaces.size(); ++faceIndex)
    {
        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];
        const size_t minCellX = std::min(
            m_outdoorFaceGridWidth - 1,
            static_cast<size_t>(std::floor((face.minX - minX) / OutdoorFaceSpatialCellSize)));
        const size_t maxCellX = std::min(
            m_outdoorFaceGridWidth - 1,
            static_cast<size_t>(std::floor((face.maxX - minX) / OutdoorFaceSpatialCellSize)));
        const size_t minCellY = std::min(
            m_outdoorFaceGridHeight - 1,
            static_cast<size_t>(std::floor((face.minY - minY) / OutdoorFaceSpatialCellSize)));
        const size_t maxCellY = std::min(
            m_outdoorFaceGridHeight - 1,
            static_cast<size_t>(std::floor((face.maxY - minY) / OutdoorFaceSpatialCellSize)));

        for (size_t cellY = minCellY; cellY <= maxCellY; ++cellY)
        {
            for (size_t cellX = minCellX; cellX <= maxCellX; ++cellX)
            {
                m_outdoorFaceGridCells[cellY * m_outdoorFaceGridWidth + cellX].push_back(faceIndex);
            }
        }
    }
}

void OutdoorWorldRuntime::rebuildOutdoorFaceGeometryCache()
{
    m_outdoorFaces.clear();
    m_outdoorFaceGridCells.clear();
    m_outdoorFaceVisitGenerations.clear();

    if (m_pOutdoorMapData == nullptr)
    {
        invalidateOutdoorPathMaps(true);
        return;
    }

    for (size_t bModelIndex = 0; bModelIndex < m_pOutdoorMapData->bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel *pBModel = &m_pOutdoorMapData->bmodels[bModelIndex];
        OutdoorBModel translatedBModel = {};

        if (m_eventRuntimeState && !m_eventRuntimeState->outdoorModelMechanisms.empty())
        {
            translatedBModel = transformOutdoorBModelForRuntime(*pBModel, &*m_eventRuntimeState, bModelIndex);
            pBModel = &translatedBModel;
        }

        for (size_t faceIndex = 0; faceIndex < pBModel->faces.size(); ++faceIndex)
        {
            OutdoorFaceGeometryData geometry = {};

            if (buildOutdoorFaceGeometry(
                    *pBModel,
                    bModelIndex,
                    pBModel->faces[faceIndex],
                    faceIndex,
                    geometry,
                    true))
            {
                m_outdoorFaces.push_back(std::move(geometry));
            }
        }
    }

    buildOutdoorFaceSpatialIndex();
    invalidateOutdoorPathMaps(true);
}

void OutdoorWorldRuntime::collectOutdoorFaceCandidates(
    float minX,
    float minY,
    float maxX,
    float maxY,
    std::vector<size_t> &indices) const
{
    indices.clear();

    if (m_outdoorFaceGridCells.empty() || m_outdoorFaceGridWidth == 0 || m_outdoorFaceGridHeight == 0)
    {
        indices.reserve(m_outdoorFaces.size());

        for (size_t faceIndex = 0; faceIndex < m_outdoorFaces.size(); ++faceIndex)
        {
            indices.push_back(faceIndex);
        }

        return;
    }

    const float clampedMinX = std::max(minX, m_outdoorFaceGridMinX);
    const float clampedMinY = std::max(minY, m_outdoorFaceGridMinY);
    const float clampedMaxX = std::max(maxX, m_outdoorFaceGridMinX);
    const float clampedMaxY = std::max(maxY, m_outdoorFaceGridMinY);
    const size_t minCellX = std::min(
        m_outdoorFaceGridWidth - 1,
        static_cast<size_t>(std::floor((clampedMinX - m_outdoorFaceGridMinX) / OutdoorFaceSpatialCellSize)));
    const size_t maxCellX = std::min(
        m_outdoorFaceGridWidth - 1,
        static_cast<size_t>(std::floor((clampedMaxX - m_outdoorFaceGridMinX) / OutdoorFaceSpatialCellSize)));
    const size_t minCellY = std::min(
        m_outdoorFaceGridHeight - 1,
        static_cast<size_t>(std::floor((clampedMinY - m_outdoorFaceGridMinY) / OutdoorFaceSpatialCellSize)));
    const size_t maxCellY = std::min(
        m_outdoorFaceGridHeight - 1,
        static_cast<size_t>(std::floor((clampedMaxY - m_outdoorFaceGridMinY) / OutdoorFaceSpatialCellSize)));

    if (m_outdoorFaceVisitGenerations.size() != m_outdoorFaces.size())
    {
        m_outdoorFaceVisitGenerations.assign(m_outdoorFaces.size(), 0);
        m_outdoorFaceVisitGenerationCounter = 1;
    }

    if (m_outdoorFaceVisitGenerationCounter == std::numeric_limits<uint32_t>::max())
    {
        std::fill(m_outdoorFaceVisitGenerations.begin(), m_outdoorFaceVisitGenerations.end(), 0);
        m_outdoorFaceVisitGenerationCounter = 1;
    }

    const uint32_t visitGeneration = m_outdoorFaceVisitGenerationCounter++;

    for (size_t cellY = minCellY; cellY <= maxCellY; ++cellY)
    {
        for (size_t cellX = minCellX; cellX <= maxCellX; ++cellX)
        {
            const std::vector<size_t> &cellFaces = m_outdoorFaceGridCells[cellY * m_outdoorFaceGridWidth + cellX];

            for (size_t faceIndex : cellFaces)
            {
                if (faceIndex >= m_outdoorFaceVisitGenerations.size()
                    || m_outdoorFaceVisitGenerations[faceIndex] == visitGeneration)
                {
                    continue;
                }

                m_outdoorFaceVisitGenerations[faceIndex] = visitGeneration;
                indices.push_back(faceIndex);
            }
        }
    }

}

const OutdoorFaceGeometryData *OutdoorWorldRuntime::outdoorFace(size_t faceIndex) const
{
    if (faceIndex >= m_outdoorFaces.size())
    {
        return nullptr;
    }

    return &m_outdoorFaces[faceIndex];
}

void OutdoorWorldRuntime::invalidateOutdoorPathMaps(bool clearActorPaths)
{
    m_outdoorPathMapValid = false;
    m_outdoorLandPathMapValid = false;
    m_outdoorPathMapSnapshot.reset();
    m_outdoorLandPathMapSnapshot.reset();

    if (clearActorPaths)
    {
        m_actorPathRuntime.clear();
    }

    if (logOutdoorPathfindingEnabled())
    {
        std::cout << "[OutdoorPathfinding] path_map_dirty map=\"" << m_mapName
            << "\" clear_actor_paths=" << (clearActorPaths ? 1 : 0)
            << '\n';
    }
}

std::shared_ptr<const PathMap> OutdoorWorldRuntime::outdoorPathMap(bool landOnly)
{
    if (m_pOutdoorMapData == nullptr)
    {
        return nullptr;
    }

    bool &pathMapValid = landOnly ? m_outdoorLandPathMapValid : m_outdoorPathMapValid;
    std::shared_ptr<const PathMap> &pathMapSnapshot =
        landOnly ? m_outdoorLandPathMapSnapshot : m_outdoorPathMapSnapshot;

    if (!pathMapValid || pathMapSnapshot == nullptr)
    {
        OutdoorPathMapBuildOptions options = {};
        options.terrainMode = landOnly ? OutdoorPathTerrainMode::LandOnly : OutdoorPathTerrainMode::Full;
        options.spatialGridCellSize = OutdoorPathSpatialGridCellSize;
        OutdoorPathMapBuildResult buildResult =
            OutdoorPathfindingBuilder::buildPathMap(
                *m_pOutdoorMapData,
                m_pOutdoorMapDeltaData,
                &m_outdoorFaces,
                options,
                m_outdoorLandMask ? &*m_outdoorLandMask : nullptr);

        pathMapSnapshot = std::make_shared<PathMap>(std::move(buildResult.pathMap));
        pathMapValid = true;

        if (logOutdoorPathfindingEnabled())
        {
            std::cout << "[OutdoorPathfinding] map_build map=\"" << m_mapName
                << "\" mode=" << (landOnly ? "land" : "full")
                << " terrain_triangles=" << buildResult.terrainTriangleCount
                << " skipped_water_triangles=" << buildResult.skippedWaterTerrainTriangleCount
                << " skipped_void_triangles=" << buildResult.skippedVoidTerrainTriangleCount
                << " void_rim_walls=" << buildResult.voidRimWallCount
                << " source_bmodel_faces=" << buildResult.sourceBModelFaceCount
                << " bmodel_facets=" << buildResult.bModelPathFacetCount
                << " cooked_facets=" << buildResult.cookedNavigationFacetCount
                << " dynamic_facets=" << buildResult.dynamicNavigationFacetCount
                << " skipped_bmodel_faces=" << buildResult.skippedBModelFaceCount
                << " path_facets=" << buildResult.pathFacetCount
                << " revision=" << pathMapSnapshot->revision()
                << '\n';
        }
    }

    return pathMapSnapshot;
}

void OutdoorWorldRuntime::setOutdoorPathfindingSettings(bool enabled, bool logEnabled)
{
    m_outdoorPathfindingEnabled = enabled;
    m_logOutdoorPathfinding = logEnabled;
}

bool OutdoorWorldRuntime::outdoorActorPathfindingEnabled() const
{
    if (m_pInteractionView != nullptr)
    {
        return m_pInteractionView->settingsSnapshot().outdoorPathfinding;
    }

    return m_outdoorPathfindingEnabled;
}

bool OutdoorWorldRuntime::logOutdoorPathfindingEnabled() const
{
    if (!outdoorActorPathfindingEnabled())
    {
        return false;
    }

    if (m_pInteractionView != nullptr)
    {
        return m_pInteractionView->settingsSnapshot().logOutdoorPathfinding;
    }

    return m_logOutdoorPathfinding;
}

void OutdoorWorldRuntime::syncOutdoorFaceGeometryAttributesFromMapDelta()
{
    if (m_pOutdoorMapData == nullptr || m_pOutdoorMapDeltaData == nullptr)
    {
        return;
    }

    std::vector<size_t> bModelFaceOffsets;
    bModelFaceOffsets.reserve(m_pOutdoorMapData->bmodels.size());
    size_t flattenedFaceIndex = 0;

    for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
    {
        bModelFaceOffsets.push_back(flattenedFaceIndex);
        flattenedFaceIndex += bmodel.faces.size();
    }

    for (OutdoorFaceGeometryData &geometry : m_outdoorFaces)
    {
        if (geometry.bModelIndex >= bModelFaceOffsets.size())
        {
            continue;
        }

        const size_t effectiveFaceIndex = bModelFaceOffsets[geometry.bModelIndex] + geometry.faceIndex;

        if (effectiveFaceIndex >= m_pOutdoorMapDeltaData->faceAttributes.size())
        {
            continue;
        }

        const uint32_t attributes = m_pOutdoorMapDeltaData->faceAttributes[effectiveFaceIndex];
        geometry.attributes = attributes;

        if (m_outdoorMovementController)
        {
            m_outdoorMovementController->setFaceAttributes(geometry.bModelIndex, geometry.faceIndex, attributes);
        }

        if (m_pPartyRuntime != nullptr)
        {
            m_pPartyRuntime->setFaceAttributes(geometry.bModelIndex, geometry.faceIndex, attributes);
        }
    }

    invalidateOutdoorPathMaps(false);
}

bool OutdoorWorldRuntime::setOutdoorFaceGeometry(const OutdoorFaceGeometryData &geometry)
{
    for (OutdoorFaceGeometryData &existingGeometry : m_outdoorFaces)
    {
        if (existingGeometry.bModelIndex == geometry.bModelIndex
            && existingGeometry.faceIndex == geometry.faceIndex)
        {
            const bool preservesSpatialCells = outdoorFaceOccupiesSameGridCells(
                existingGeometry,
                geometry,
                m_outdoorFaceGridMinX,
                m_outdoorFaceGridMinY,
                m_outdoorFaceGridWidth,
                m_outdoorFaceGridHeight,
                OutdoorFaceSpatialCellSize);
            existingGeometry = geometry;
            return preservesSpatialCells;
        }
    }

    m_outdoorFaces.push_back(geometry);
    return false;
}

void OutdoorWorldRuntime::refreshOutdoorModelMechanismGeometry()
{
    if (m_pOutdoorMapData == nullptr || !m_eventRuntimeState || m_eventRuntimeState->outdoorModelMechanisms.empty())
    {
        return;
    }

    std::vector<OutdoorFaceGeometryData> updatedGeometries;
    bool navigationEndpointChanged = false;
    bool spatialIndexNeedsRebuild = false;

    for (const std::pair<const uint32_t, EventRuntimeState::OutdoorModelMechanismDefinition> &entry :
        m_eventRuntimeState->outdoorModelMechanisms)
    {
        const EventRuntimeState::OutdoorModelMechanismDefinition &definition = entry.second;

        if (definition.bmodelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        const OutdoorBModel translatedBModel = transformOutdoorBModelForRuntime(
            m_pOutdoorMapData->bmodels[definition.bmodelIndex],
            &*m_eventRuntimeState,
            definition.bmodelIndex);

        const std::unordered_map<uint32_t, RuntimeMechanismState>::const_iterator mechanismStateIterator =
            m_eventRuntimeState->mechanisms.find(entry.first);
        std::array<int32_t, 3> currentOffset = {0, 0, 0};

        if (mechanismStateIterator != m_eventRuntimeState->mechanisms.end())
        {
            const bool isMoving = mechanismStateIterator->second.isMoving;
            const std::unordered_map<uint32_t, bool>::const_iterator previousMovingState =
                m_outdoorNavigationMechanismMovingStates.find(entry.first);

            if (previousMovingState != m_outdoorNavigationMechanismMovingStates.end()
                && previousMovingState->second
                && !isMoving)
            {
                navigationEndpointChanged = true;
            }

            m_outdoorNavigationMechanismMovingStates[entry.first] = isMoving;
            const float fraction = outdoorMechanismOpenFraction(mechanismStateIterator->second, definition);
            currentOffset = {
                static_cast<int32_t>(std::lround(static_cast<float>(definition.dx) * fraction)),
                static_cast<int32_t>(std::lround(static_cast<float>(definition.dy) * fraction)),
                static_cast<int32_t>(std::lround(static_cast<float>(definition.dz) * fraction))
            };
        }

        const std::array<int32_t, 3> previousOffset = m_outdoorMechanismOffsets.contains(entry.first)
            ? m_outdoorMechanismOffsets.at(entry.first)
            : currentOffset;
        m_outdoorMechanismOffsets[entry.first] = currentOffset;
        const int32_t carryDeltaX = currentOffset[0] - previousOffset[0];
        const int32_t carryDeltaY = currentOffset[1] - previousOffset[1];
        const int32_t carryDeltaZ = currentOffset[2] - previousOffset[2];

        if (definition.moveParty && (carryDeltaX != 0 || carryDeltaY != 0 || carryDeltaZ != 0))
        {
            if (m_pPartyRuntime != nullptr)
            {
                m_pPartyRuntime->translateWithSupportedBModel(
                    definition.bmodelIndex,
                    static_cast<float>(carryDeltaX),
                    static_cast<float>(carryDeltaY),
                    static_cast<float>(carryDeltaZ));
            }

            for (MapActorState &actor : m_mapActors)
            {
                if (!actor.movementStateInitialized
                    || actor.movementState.airborne
                    || actor.movementState.supportKind != OutdoorSupportKind::BModelFace
                    || actor.movementState.supportBModelIndex != definition.bmodelIndex)
                {
                    continue;
                }

                actor.movementState.x += static_cast<float>(carryDeltaX);
                actor.movementState.y += static_cast<float>(carryDeltaY);
                actor.movementState.footZ += static_cast<float>(carryDeltaZ);
                actor.movementState.fallStartZ += static_cast<float>(carryDeltaZ);
                syncActorFromMovementState(actor);
            }
        }

        for (size_t faceIndex = 0; faceIndex < translatedBModel.faces.size(); ++faceIndex)
        {
            OutdoorFaceGeometryData geometry = {};

            if (!buildOutdoorFaceGeometry(
                    translatedBModel,
                    definition.bmodelIndex,
                    translatedBModel.faces[faceIndex],
                    faceIndex,
                    geometry,
                    true))
            {
                continue;
            }

            const bool preservesSpatialCells = setOutdoorFaceGeometry(geometry);
            spatialIndexNeedsRebuild = spatialIndexNeedsRebuild || !preservesSpatialCells;
            updatedGeometries.push_back(std::move(geometry));
        }
    }

    if (updatedGeometries.empty())
    {
        return;
    }

    if (spatialIndexNeedsRebuild)
    {
        buildOutdoorFaceSpatialIndex();
    }

    if (m_outdoorMovementController)
    {
        m_outdoorMovementController->updateFaceGeometries(updatedGeometries);
    }

    if (m_pPartyRuntime != nullptr)
    {
        m_pPartyRuntime->updateFaceGeometries(updatedGeometries);
    }

    // Actor paths follow a mechanism's endpoints, not its motion: the path map is rebuilt once a mechanism settles,
    // and a rebuilt map starts its own revision sequence, so the routes planned on the old one are dropped.
    if (navigationEndpointChanged)
    {
        invalidateOutdoorPathMaps(true);
    }
}

void OutdoorWorldRuntime::resyncOutdoorModelMechanismGeometry()
{
    if (m_pOutdoorMapData == nullptr || !m_eventRuntimeState || m_eventRuntimeState->outdoorModelMechanisms.empty())
    {
        return;
    }

    // Restored or initially open mechanisms: place every mechanism's collision at its current state without
    // carrying anything standing on it, then rebuild the actor path map once.
    m_outdoorMechanismOffsets.clear();
    m_outdoorNavigationMechanismMovingStates.clear();
    refreshOutdoorModelMechanismGeometry();
    m_outdoorMechanismGeometryRefreshAccumulatorSeconds = 0.0f;
    invalidateOutdoorPathMaps(true);
}

void OutdoorWorldRuntime::initializeOutdoorModelMechanismsFromMapData()
{
    m_outdoorMechanismOffsets.clear();
    m_outdoorNavigationMechanismMovingStates.clear();

    if (!m_eventRuntimeState)
    {
        return;
    }

    m_eventRuntimeState->outdoorModelMechanisms.clear();

    if (m_pOutdoorMapData == nullptr)
    {
        return;
    }

    for (const OutdoorBModelMechanism &mechanismDefinition : m_pOutdoorMapData->mechanisms)
    {
        if (!mechanismDefinition.hasRuntimeEndpointMotion()
            || !mechanismDefinition.hasBModelBinding
            || mechanismDefinition.mechanismId == 0
            || mechanismDefinition.bmodelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        EventRuntimeState::OutdoorModelMechanismDefinition runtimeDefinition = {};
        runtimeDefinition.mechanismId = mechanismDefinition.mechanismId;
        runtimeDefinition.interactionEventId = mechanismDefinition.interactionEventId;
        runtimeDefinition.modelName = mechanismDefinition.sourceName;
        runtimeDefinition.bmodelIndex = mechanismDefinition.bmodelIndex;

        if (runtimeDefinition.interactionEventId == 0)
        {
            const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[mechanismDefinition.bmodelIndex];

            for (const OutdoorBModelFace &face : bmodel.faces)
            {
                if (face.cogTriggeredNumber != 0)
                {
                    runtimeDefinition.interactionEventId = face.cogTriggeredNumber;
                    break;
                }
            }
        }

        runtimeDefinition.dx = mechanismDefinition.deltaX;
        runtimeDefinition.dy = mechanismDefinition.deltaY;
        runtimeDefinition.dz = mechanismDefinition.deltaZ;
        runtimeDefinition.pivotX = mechanismDefinition.pivotX;
        runtimeDefinition.pivotY = mechanismDefinition.pivotY;
        runtimeDefinition.pivotZ = mechanismDefinition.pivotZ;
        runtimeDefinition.rotationDegreesX = mechanismDefinition.rotationDegreesX;
        runtimeDefinition.rotationDegreesY = mechanismDefinition.rotationDegreesY;
        runtimeDefinition.rotationDegreesZ = mechanismDefinition.rotationDegreesZ;
        runtimeDefinition.moveTimeMs = std::max<uint32_t>(1, mechanismDefinition.moveTimeMs);
        runtimeDefinition.closed = !mechanismDefinition.startOpen;
        runtimeDefinition.openAway = mechanismDefinition.openAway;
        runtimeDefinition.moveParty = mechanismDefinition.moveParty;
        runtimeDefinition.audio = mechanismDefinition.audio;
        m_eventRuntimeState->outdoorModelMechanisms[mechanismDefinition.mechanismId] = runtimeDefinition;

        if (m_eventRuntimeState->mechanisms.find(mechanismDefinition.mechanismId)
            == m_eventRuntimeState->mechanisms.end())
        {
            RuntimeMechanismState mechanismState = {};
            mechanismState.state = mechanismDefinition.startOpen
                ? static_cast<uint16_t>(EvtMechanismState::Open)
                : static_cast<uint16_t>(EvtMechanismState::Closed);
            mechanismState.currentDistance = mechanismDefinition.startOpen ? 1.0f : 0.0f;
            m_eventRuntimeState->mechanisms[mechanismDefinition.mechanismId] = mechanismState;
        }

        const RuntimeMechanismState &mechanismState =
            m_eventRuntimeState->mechanisms.at(mechanismDefinition.mechanismId);
        m_outdoorNavigationMechanismMovingStates[mechanismDefinition.mechanismId] = mechanismState.isMoving;
        const float fraction = outdoorMechanismOpenFraction(mechanismState, runtimeDefinition);
        m_outdoorMechanismOffsets[mechanismDefinition.mechanismId] = {
            static_cast<int32_t>(std::lround(static_cast<float>(runtimeDefinition.dx) * fraction)),
            static_cast<int32_t>(std::lround(static_cast<float>(runtimeDefinition.dy) * fraction)),
            static_cast<int32_t>(std::lround(static_cast<float>(runtimeDefinition.dz) * fraction))
        };
    }
}

void OutdoorWorldRuntime::initializeOutdoorDestructiblesFromMapData()
{
    m_outdoorDestructibleDefinitionBySourceObject.clear();
    m_outdoorDestructibleSourceObjectByBModel.clear();
    m_outdoorTriggerWasInside.clear();
    m_pendingDestructibleEvents.clear();

    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr)
    {
        return;
    }

    for (size_t definitionIndex = 0;
         definitionIndex < m_pOutdoorMapData->destructibles.size();
         ++definitionIndex)
    {
        const OutdoorDestructible &definition = m_pOutdoorMapData->destructibles[definitionIndex];
        if (definition.bmodelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        m_outdoorDestructibleDefinitionBySourceObject[definition.sourceObjectIndex] = definitionIndex;
        m_outdoorDestructibleSourceObjectByBModel[definition.bmodelIndex] = definition.sourceObjectIndex;
        for (size_t auxiliaryBmodelIndex : definition.auxiliaryBmodelIndices)
        {
            if (auxiliaryBmodelIndex < m_pOutdoorMapData->bmodels.size())
            {
                m_outdoorDestructibleSourceObjectByBModel[auxiliaryBmodelIndex] = definition.sourceObjectIndex;
            }
        }
        m_eventRuntimeState->destructibles.try_emplace(
            definition.sourceObjectIndex,
            RuntimeDestructibleState{
                .hp = definition.initialHp,
                .damageEnabled = definition.initiallyDamageEnabled,
                .destroyed = false,
            });
    }
}

const RuntimeDestructibleState *OutdoorWorldRuntime::outdoorDestructibleState(
    uint32_t sourceObjectIndex) const
{
    if (!m_eventRuntimeState)
    {
        return nullptr;
    }

    const auto stateIterator = m_eventRuntimeState->destructibles.find(sourceObjectIndex);
    return stateIterator != m_eventRuntimeState->destructibles.end() ? &stateIterator->second : nullptr;
}

void OutdoorWorldRuntime::projectOutdoorDestructibleGeometry(
    const OutdoorDestructible &definition,
    bool destroyed)
{
    if (m_pOutdoorMapData == nullptr || definition.bmodelIndex >= m_pOutdoorMapData->bmodels.size())
    {
        return;
    }

    const uint32_t disabledAttributes =
        faceAttributeBit(FaceAttribute::Invisible) | faceAttributeBit(FaceAttribute::Untouchable);
    std::vector<size_t> affectedBmodelIndices = {definition.bmodelIndex};
    affectedBmodelIndices.insert(
        affectedBmodelIndices.end(),
        definition.auxiliaryBmodelIndices.begin(),
        definition.auxiliaryBmodelIndices.end());
    for (size_t affectedBmodelIndex : affectedBmodelIndices)
    {
        if (affectedBmodelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        size_t flattenedFaceIndex = 0;
        for (size_t bModelIndex = 0; bModelIndex < affectedBmodelIndex; ++bModelIndex)
        {
            flattenedFaceIndex += m_pOutdoorMapData->bmodels[bModelIndex].faces.size();
        }

        const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[affectedBmodelIndex];
        for (size_t faceIndex = 0; faceIndex < bmodel.faces.size(); ++faceIndex)
        {
            uint32_t attributes = bmodel.faces[faceIndex].attributes;
            if (destroyed)
            {
                attributes |= disabledAttributes;
            }

            if (m_pOutdoorMapDeltaData != nullptr
                && flattenedFaceIndex + faceIndex < m_pOutdoorMapDeltaData->faceAttributes.size())
            {
                m_pOutdoorMapDeltaData->faceAttributes[flattenedFaceIndex + faceIndex] = attributes;
            }

            for (OutdoorFaceGeometryData &geometry : m_outdoorFaces)
            {
                if (geometry.bModelIndex == affectedBmodelIndex && geometry.faceIndex == faceIndex)
                {
                    geometry.attributes = attributes;
                    break;
                }
            }

            if (m_outdoorMovementController)
            {
                m_outdoorMovementController->setFaceAttributes(affectedBmodelIndex, faceIndex, attributes);
            }
            if (m_pPartyRuntime != nullptr)
            {
                m_pPartyRuntime->setFaceAttributes(affectedBmodelIndex, faceIndex, attributes);
            }
        }
    }

    if (m_pOutdoorMapDeltaData != nullptr)
    {
        ++m_pOutdoorMapDeltaData->surfaceRevision;
    }
    if (m_eventRuntimeState)
    {
        ++m_eventRuntimeState->outdoorSurfaceRevision;
    }
    m_enclosedMinimapLinesValid = false;
    invalidateOutdoorPathMaps(true);
}

void OutdoorWorldRuntime::applyOutdoorDestructibleStates(bool playEffects)
{
    (void)playEffects;
    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr)
    {
        return;
    }

    for (const OutdoorDestructible &definition : m_pOutdoorMapData->destructibles)
    {
        const RuntimeDestructibleState *pState = outdoorDestructibleState(definition.sourceObjectIndex);
        if (pState != nullptr)
        {
            projectOutdoorDestructibleGeometry(definition, pState->destroyed);
        }
    }
}

void OutdoorWorldRuntime::applyOutdoorDestructibleDeathOutput(const OutdoorDestructible &definition)
{
    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr || m_pParty == nullptr
        || toLowerCopy(definition.deathMessage) != "onedown")
    {
        return;
    }

    const auto receiverIterator = std::find_if(
        m_pOutdoorMapData->destructibleReceivers.begin(),
        m_pOutdoorMapData->destructibleReceivers.end(),
        [&definition](const OutdoorDestructibleReceiver &receiver)
        {
            return receiver.sourceObjectIndex == definition.deathTargetSourceObjectIndex;
        });
    if (receiverIterator == m_pOutdoorMapData->destructibleReceivers.end())
    {
        return;
    }

    uint32_t destroyedCount = 0;
    for (const OutdoorDestructible &candidate : m_pOutdoorMapData->destructibles)
    {
        if (candidate.deathTargetSourceObjectIndex != receiverIterator->sourceObjectIndex
            || toLowerCopy(candidate.deathMessage) != "onedown")
        {
            continue;
        }

        const RuntimeDestructibleState *pState = outdoorDestructibleState(candidate.sourceObjectIndex);
        if (pState != nullptr && pState->destroyed)
        {
            ++destroyedCount;
        }
    }

    if (destroyedCount != receiverIterator->requiredDestructionCount)
    {
        return;
    }

    const std::optional<uint32_t> rewardQBit = mm9QBitForRawQuestKey(receiverIterator->rewardRawQuestKey);
    if (!rewardQBit || m_pParty->campaign().hasQuestBit(*rewardQBit))
    {
        return;
    }

    m_pParty->campaign().setQuestBit(*rewardQBit, true);
    m_pParty->grantSharedExperience(receiverIterator->rewardExperience, ExperienceReason::Event);
    m_pParty->requestSound(SoundId::Quest);
}

bool OutdoorWorldRuntime::destroyOutdoorDestructible(uint32_t sourceObjectIndex, bool playEffects)
{
    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr)
    {
        return false;
    }

    const auto definitionIterator = m_outdoorDestructibleDefinitionBySourceObject.find(sourceObjectIndex);
    const auto stateIterator = m_eventRuntimeState->destructibles.find(sourceObjectIndex);
    if (definitionIterator == m_outdoorDestructibleDefinitionBySourceObject.end()
        || stateIterator == m_eventRuntimeState->destructibles.end()
        || stateIterator->second.destroyed)
    {
        return false;
    }

    const OutdoorDestructible &definition = m_pOutdoorMapData->destructibles[definitionIterator->second];
    stateIterator->second.hp = 0;
    stateIterator->second.destroyed = true;
    projectOutdoorDestructibleGeometry(definition, true);

    const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[definition.bmodelIndex];
    const std::array<int32_t, 3> centre = {
        (bmodel.minX + bmodel.maxX) / 2, (bmodel.minY + bmodel.maxY) / 2, (bmodel.minZ + bmodel.maxZ) / 2};

    if (playEffects && !definition.destructionSound.empty())
    {
        EventRuntimeState::PendingSound sound = {};
        sound.soundScope = SoundScope::World;
        sound.soundName = definition.destructionSound;
        sound.positional = true;
        sound.x = centre[0];
        sound.y = centre[1];
        sound.z = centre[2];
        sound.hasExplicitZ = true;
        m_eventRuntimeState->pendingSounds.push_back(std::move(sound));
    }

    // The debris at its centre (Kore W-9, as indoors).
    if (playEffects && !definition.effect.empty())
    {
        EventRuntimeState::WorldEffectRequest request;
        request.id = definition.effect;
        request.position = {float(centre[0]), float(centre[1]), float(centre[2])};
        request.scale = definition.effectScale;
        m_eventRuntimeState->worldEffectRequests.push_back(std::move(request));
    }

    if (playEffects)
    {
        applyOutdoorDestructibleDeathOutput(definition);
    }

    // Its event runs once, at the next world update (a quiet removal by a trigger volume runs it too).
    if (definition.destroyedEvent != 0)
    {
        m_pendingDestructibleEvents.push_back(definition.destroyedEvent);
    }

    return true;
}

bool OutdoorWorldRuntime::damageDestructible(uint32_t id, int damage)
{
    return damageOutdoorDestructible(id, damage);
}

bool OutdoorWorldRuntime::destroyDestructible(uint32_t id)
{
    return destroyOutdoorDestructible(id, true);
}

bool OutdoorWorldRuntime::setDestructibleDamageEnabled(uint32_t id, bool enabled)
{
    if (!m_eventRuntimeState || !m_outdoorDestructibleDefinitionBySourceObject.contains(id))
    {
        return false;
    }

    const auto stateIterator = m_eventRuntimeState->destructibles.find(id);

    if (stateIterator == m_eventRuntimeState->destructibles.end() || stateIterator->second.destroyed
        || stateIterator->second.damageEnabled == enabled)
    {
        return false;
    }

    stateIterator->second.damageEnabled = enabled;
    return true;
}

bool OutdoorWorldRuntime::damageOutdoorDestructible(uint32_t sourceObjectIndex, int damage)
{
    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr || damage <= 0)
    {
        return false;
    }

    const auto definitionIterator = m_outdoorDestructibleDefinitionBySourceObject.find(sourceObjectIndex);
    const auto stateIterator = m_eventRuntimeState->destructibles.find(sourceObjectIndex);
    if (definitionIterator == m_outdoorDestructibleDefinitionBySourceObject.end()
        || stateIterator == m_eventRuntimeState->destructibles.end()
        || stateIterator->second.destroyed
        || !stateIterator->second.damageEnabled)
    {
        return false;
    }

    const OutdoorDestructible &definition = m_pOutdoorMapData->destructibles[definitionIterator->second];
    if (definition.triggerDestroyOnly)
    {
        return false;
    }

    if (definition.damagedEvent != 0)
    {
        m_pendingDestructibleEvents.push_back(definition.damagedEvent);
    }

    stateIterator->second.hp = std::max(0, stateIterator->second.hp - damage);
    if (stateIterator->second.hp == 0)
    {
        destroyOutdoorDestructible(sourceObjectIndex, true);
    }
    return true;
}

void OutdoorWorldRuntime::updateOutdoorTriggerVolumes()
{
    if (!m_eventRuntimeState || m_pOutdoorMapData == nullptr || m_pPartyRuntime == nullptr)
    {
        return;
    }

    for (const OutdoorTriggerVolume &trigger : m_pOutdoorMapData->triggerVolumes)
    {
        const bool inside = partyInsideTriggerVolume(trigger);
        const bool wasInside = m_outdoorTriggerWasInside[trigger.sourceObjectIndex];
        m_outdoorTriggerWasInside[trigger.sourceObjectIndex] = inside;
        if (!inside || wasInside)
        {
            continue;
        }

        for (const OutdoorTriggerOutput &output : trigger.outputs)
        {
            RuntimeDestructibleState *pState = nullptr;
            const auto stateIterator = m_eventRuntimeState->destructibles.find(output.targetSourceObjectIndex);
            if (stateIterator != m_eventRuntimeState->destructibles.end())
            {
                pState = &stateIterator->second;
            }

            switch (output.action)
            {
                case OutdoorTriggerAction::DamageOn:
                    if (pState != nullptr)
                    {
                        pState->damageEnabled = true;
                    }
                    break;
                case OutdoorTriggerAction::DamageOff:
                    if (pState != nullptr)
                    {
                        pState->damageEnabled = false;
                    }
                    break;
                case OutdoorTriggerAction::Damage:
                    damageOutdoorDestructible(output.targetSourceObjectIndex, output.damage);
                    break;
                case OutdoorTriggerAction::Destroy:
                case OutdoorTriggerAction::Remove:
                    destroyOutdoorDestructible(
                        output.targetSourceObjectIndex,
                        output.action == OutdoorTriggerAction::Destroy);
                    break;
                case OutdoorTriggerAction::Event:
                    m_pendingDestructibleEvents.push_back(output.eventId);
                    break;
            }
        }
    }
}

bool OutdoorWorldRuntime::partyInsideTriggerVolume(const OutdoorTriggerVolume &trigger) const
{
    const float x = partyX();
    const float y = partyY();
    const float z = partyFootZ() + m_partyCollisionHeight * 0.5f;
    return trigger.startOn
        && std::abs(x - static_cast<float>(trigger.x)) <= static_cast<float>(trigger.halfExtentX)
        && std::abs(y - static_cast<float>(trigger.y)) <= static_cast<float>(trigger.halfExtentY)
        && std::abs(z - static_cast<float>(trigger.z)) <= static_cast<float>(trigger.halfExtentZ);
}

void OutdoorWorldRuntime::runPendingDestructibleEvents()
{
    if (m_pendingDestructibleEvents.empty() || !m_eventRuntimeState)
    {
        return;
    }

    std::vector<uint16_t> eventIds;
    eventIds.swap(m_pendingDestructibleEvents);

    for (uint16_t eventId : eventIds)
    {
        size_t previousMessageCount = m_eventRuntimeState->messages.size();
        executeMapEvent(eventId, previousMessageCount);
    }
}

bool OutdoorWorldRuntime::worldObjectInspectState(
    const GameplayWorldHit &hit,
    GameplayWorldObjectInspectState &state) const
{
    if (!hit.hasHit || hit.kind != GameplayWorldHitKind::EventTarget || !hit.eventTarget
        || hit.eventTarget->targetKind != GameplayWorldEventTargetKind::Surface || m_pOutdoorMapData == nullptr)
    {
        return false;
    }

    // An outdoor surface hit names its BModel (targetIndex) and face (secondaryIndex).
    const auto destructibleIterator = m_outdoorDestructibleSourceObjectByBModel.find(hit.eventTarget->targetIndex);

    if (destructibleIterator == m_outdoorDestructibleSourceObjectByBModel.end())
    {
        return false;
    }

    const auto definitionIterator = m_outdoorDestructibleDefinitionBySourceObject.find(destructibleIterator->second);
    const RuntimeDestructibleState *pState = outdoorDestructibleState(destructibleIterator->second);

    if (definitionIterator == m_outdoorDestructibleDefinitionBySourceObject.end() || pState == nullptr
        || pState->destroyed)
    {
        return false;
    }

    const OutdoorDestructible &definition = m_pOutdoorMapData->destructibles[definitionIterator->second];

    if (definition.title.empty())
    {
        return false;
    }

    state.title = definition.title;
    state.description = definition.description;
    state.maxHp = definition.initialHp;
    state.currentHp = std::max(0, pState->hp);
    return true;
}

void OutdoorWorldRuntime::updateOutdoorMechanismOpenAwayDirections()
{
    if (m_pOutdoorMapData == nullptr || !m_eventRuntimeState || m_eventRuntimeState->lastAffectedMechanismIds.empty())
    {
        return;
    }

    const bx::Vec3 partyPosition = {partyX(), partyY(), partyFootZ() + PartyTargetHeightOffset};

    for (uint32_t mechanismId : m_eventRuntimeState->lastAffectedMechanismIds)
    {
        const std::unordered_map<uint32_t, EventRuntimeState::OutdoorModelMechanismDefinition>::const_iterator
            definitionIterator = m_eventRuntimeState->outdoorModelMechanisms.find(mechanismId);
        std::unordered_map<uint32_t, RuntimeMechanismState>::iterator mechanismIterator =
            m_eventRuntimeState->mechanisms.find(mechanismId);

        if (definitionIterator == m_eventRuntimeState->outdoorModelMechanisms.end()
            || mechanismIterator == m_eventRuntimeState->mechanisms.end())
        {
            continue;
        }

        const EventRuntimeState::OutdoorModelMechanismDefinition &definition = definitionIterator->second;
        RuntimeMechanismState &mechanism = mechanismIterator->second;

        if (!definition.openAway
            || mechanism.state != static_cast<uint16_t>(EvtMechanismState::Opening)
            || definition.bmodelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[definition.bmodelIndex];

        if (bmodel.vertices.empty())
        {
            continue;
        }

        bx::Vec3 minimum = outdoorBModelVertexToWorld(bmodel.vertices.front());
        bx::Vec3 maximum = minimum;

        for (const OutdoorBModelVertex &vertex : bmodel.vertices)
        {
            const bx::Vec3 point = outdoorBModelVertexToWorld(vertex);
            minimum.x = std::min(minimum.x, point.x);
            minimum.y = std::min(minimum.y, point.y);
            minimum.z = std::min(minimum.z, point.z);
            maximum.x = std::max(maximum.x, point.x);
            maximum.y = std::max(maximum.y, point.y);
            maximum.z = std::max(maximum.z, point.z);
        }

        const bx::Vec3 closedCenter = {
            (minimum.x + maximum.x) * 0.5f,
            (minimum.y + maximum.y) * 0.5f,
            (minimum.z + maximum.z) * 0.5f,
        };
        mechanism.rotationDirection =
            outdoorMechanismOpenAwayRotationDirection(definition, closedCenter, partyPosition);
        GAMEPLAY_DEBUG_TRACE(
            "mechanism_open_away id=" + std::to_string(mechanismId)
            + " model=\"" + definition.modelName + "\""
            + " direction=" + std::to_string(mechanism.rotationDirection)
            + " party=(" + std::to_string(partyPosition.x) + "," + std::to_string(partyPosition.y) + ","
            + std::to_string(partyPosition.z) + ")");
    }
}

void OutdoorWorldRuntime::setOutdoorFaceGeometryAttributes(size_t bModelIndex, size_t faceIndex, uint32_t attributes)
{
    for (OutdoorFaceGeometryData &geometry : m_outdoorFaces)
    {
        if (geometry.bModelIndex == bModelIndex && geometry.faceIndex == faceIndex)
        {
            geometry.attributes = attributes;
            break;
        }
    }

    if (m_outdoorMovementController)
    {
        m_outdoorMovementController->setFaceAttributes(bModelIndex, faceIndex, attributes);
    }

    if (m_pPartyRuntime != nullptr)
    {
        m_pPartyRuntime->setFaceAttributes(bModelIndex, faceIndex, attributes);
    }

    invalidateOutdoorPathMaps(false);
}

bool OutdoorWorldRuntime::hasClearOutdoorLineOfSight(
    const bx::Vec3 &start, const bx::Vec3 &end, bool includeWalkableFaces) const
{
    // A BModel-ground map (MM9) has a flat placeholder terrain that is not its ground: its floors can lie below it, and
    // only the faces below block sight there.
    if (m_pOutdoorMapData != nullptr && !m_usesBModelGround)
    {
        constexpr float TerrainLosSampleSpacing = static_cast<float>(OutdoorMapData::TerrainTileSize) * 0.5f;
        constexpr float TerrainLosHeightSlack = 12.0f;
        const float deltaX = end.x - start.x;
        const float deltaY = end.y - start.y;
        const float deltaZ = end.z - start.z;
        const float horizontalDistance = std::sqrt(deltaX * deltaX + deltaY * deltaY);

        if (horizontalDistance > TerrainLosSampleSpacing)
        {
            const int sampleCount = std::max(2, static_cast<int>(std::ceil(horizontalDistance / TerrainLosSampleSpacing)));

            for (int sampleIndex = 1; sampleIndex < sampleCount; ++sampleIndex)
            {
                const float factor = static_cast<float>(sampleIndex) / static_cast<float>(sampleCount);
                const float sampleX = start.x + deltaX * factor;
                const float sampleY = start.y + deltaY * factor;
                const float sampleZ = start.z + deltaZ * factor;
                const float terrainHeight = sampleOutdoorTerrainHeight(*m_pOutdoorMapData, sampleX, sampleY);

                if (terrainHeight >= sampleZ - TerrainLosHeightSlack)
                {
                    return false;
                }
            }
        }
    }

    if (m_outdoorFaces.empty())
    {
        return true;
    }

    constexpr float FaceCollisionPadding = 16.0f;
    constexpr float EdgeFactorEpsilon = 0.01f;
    std::vector<size_t> candidateFaceIndices;
    collectOutdoorFaceCandidates(
        std::min(start.x, end.x) - FaceCollisionPadding,
        std::min(start.y, end.y) - FaceCollisionPadding,
        std::max(start.x, end.x) + FaceCollisionPadding,
        std::max(start.y, end.y) + FaceCollisionPadding,
        candidateFaceIndices);

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(face) || !face.hasPlane || (!includeWalkableFaces && face.isWalkable))
        {
            continue;
        }

        if (!segmentMayTouchFaceBounds(start, end, face, FaceCollisionPadding))
        {
            continue;
        }

        float factor = 0.0f;
        bx::Vec3 point = {0.0f, 0.0f, 0.0f};

        if (intersectOutdoorSegmentWithFace(face, start, end, factor, point)
            && factor > EdgeFactorEpsilon
            && factor < 1.0f - EdgeFactorEpsilon)
        {
            return false;
        }
    }

    return true;
}

float OutdoorWorldRuntime::sampleSupportFloorHeight(float x, float y, float z, float maxRise, float xySlack) const
{
    if (m_pOutdoorMapData == nullptr)
    {
        return z;
    }

    const bool bModelGround = outdoorMapUsesBModelGround(*m_pOutdoorMapData);
    const float effectiveMaxRise = bModelGround ? std::max(maxRise, 128.0f) : maxRise;
    const float terrainHeight = bModelGround ? std::numeric_limits<float>::lowest()
                                             : sampleOutdoorTerrainHeight(*m_pOutdoorMapData, x, y);
    float bestHeight = bModelGround ? z : terrainHeight;
    bool hasFloor = !bModelGround;
    std::vector<size_t> candidateFaceIndices;
    collectOutdoorFaceCandidates(x - xySlack, y - xySlack, x + xySlack, y + xySlack, candidateFaceIndices);

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &geometry = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(geometry)
            || !geometry.isWalkable
            || x < geometry.minX - xySlack
            || x > geometry.maxX + xySlack
            || y < geometry.minY - xySlack
            || y > geometry.maxY + xySlack
            || !isPointInsideOrNearOutdoorPolygon(x, y, geometry.vertices, xySlack))
        {
            continue;
        }

        const float faceHeight = calculateOutdoorFaceHeight(geometry, x, y);

        if (faceHeight < terrainHeight
            || faceHeight > z + effectiveMaxRise
            || (geometry.notAStep && faceHeight > z + maxRise))
        {
            continue;
        }

        if (!hasFloor || faceHeight >= bestHeight)
        {
            bestHeight = faceHeight;
            hasFloor = true;
        }
    }

    return bestHeight;
}

OutdoorWorldRuntime::ProjectileCollisionFacts OutdoorWorldRuntime::buildProjectileCollisionFacts(
    const ProjectileState &projectile,
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    float partyX,
    float partyY,
    float partyZ) const
{
    ProjectileCollisionFacts best = {};
    best.point = segmentEnd;

    auto considerImpact = [&best](
        float factor,
        const bx::Vec3 &point,
        ProjectileCollisionKind kind,
        std::string colliderName,
        size_t actorIndex,
        size_t faceIndex)
    {
        if (factor < 0.0f || factor > 1.0f || factor >= best.factor)
        {
            return;
        }

        best.hit = true;
        best.factor = factor;
        best.point = point;
        best.kind = kind;
        best.colliderName = std::move(colliderName);
        best.actorIndex = actorIndex;
        best.faceIndex = faceIndex;
    };

    // The local party's body, then every other player's: the nearest along the segment is the one hit.
    const auto considerPartyBody = [&](PlayerId player, float bodyX, float bodyY, float bodyZ)
    {
        float projectionFactor = 0.0f;
        const float distanceSquared = pointSegmentDistanceSquared2d(
            bodyX,
            bodyY,
            segmentStart.x,
            segmentStart.y,
            segmentEnd.x,
            segmentEnd.y,
            projectionFactor);
        const float collisionRadius =
            m_partyCollisionRadius + static_cast<float>(std::max<uint16_t>(projectile.radius, 8));

        if (distanceSquared <= collisionRadius * collisionRadius)
        {
            const float collisionZ = segmentStart.z + (segmentEnd.z - segmentStart.z) * projectionFactor;
            const float partyMinZ = bodyZ;
            const float partyMaxZ = bodyZ + m_partyCollisionHeight;

            if (collisionZ >= partyMinZ - static_cast<float>(projectile.height)
                && collisionZ <= partyMaxZ + static_cast<float>(projectile.height))
            {
                const float factorBefore = best.factor;
                considerImpact(
                    projectionFactor,
                    {
                        segmentStart.x + (segmentEnd.x - segmentStart.x) * projectionFactor,
                        segmentStart.y + (segmentEnd.y - segmentStart.y) * projectionFactor,
                        collisionZ
                    },
                    ProjectileCollisionKind::Party,
                    "party",
                    static_cast<size_t>(-1),
                    static_cast<size_t>(-1));

                if (best.factor != factorBefore)
                {
                    best.partyPlayer = player;
                }
            }
        }
    };

    if (projectileService().canProjectileCollideWithParty(projectile))
    {
        // With several players a party that is down is out of the fight: a missile flies through where it lies.
        if (m_guestBodies.empty() || m_pParty == nullptr || m_pParty->hasActableMember())
        {
            considerPartyBody(LocalPlayer, partyX, partyY, partyZ);
        }

        for (const GameplayGuestBody &guest : m_guestBodies)
        {
            if (guest.pParty == nullptr || guest.pParty->hasActableMember())
            {
                considerPartyBody(guest.player, guest.body.x, guest.body.y, guest.body.footZ);
            }
        }
    }

    const bool traceBlasterProjectile =
        blasterProjectileTraceEnabled() && projectileLooksLikeBlasterTraceTarget(projectile);

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        const float collisionRadius =
            GameplayProjectileService::directActorProjectileHitRadius(projectile, static_cast<float>(actor.radius))
            + static_cast<float>(std::max<uint16_t>(projectile.radius, 8));
        const OutdoorProjectileActorProbe actorProbe =
            probeOutdoorProjectileActor(
                segmentStart,
                segmentEnd,
                actor,
                collisionRadius,
                static_cast<float>(projectile.height));

        const auto traceActorDecision = [&](const char *pDecision)
        {
            if (traceBlasterProjectile && outdoorProjectileActorProbeIsTraceWorthy(actorProbe, collisionRadius))
            {
                traceOutdoorBlasterProjectileActorProbe(
                    projectile,
                    segmentStart,
                    segmentEnd,
                    actorIndex,
                    actor,
                    pDecision,
                    actorProbe,
                    collisionRadius,
                    best);
            }
        };

        GameplayProjectileService::ProjectileCollisionActorFacts actorFacts = {};
        actorFacts.actorId = actor.actorId;
        actorFacts.dead = actor.isDead;
        actorFacts.unavailableForCombat = isActorUnavailableForCombat(actor);
        actorFacts.friendlyToProjectileSource = projectile.sourceKind != ProjectileState::SourceKind::Party
            ? projectileSourceIsFriendlyToActor(projectile, actor)
            : actor.petKind != SummonedPetKind::None && !gameRulesFor(m_pParty).combat.harmsPets();

        if (!projectileService().canProjectileCollideWithActor(projectile, actorFacts))
        {
            const char *pDecision =
                actorFacts.dead ? "skip_dead"
                : actorFacts.unavailableForCombat ? "skip_unavailable"
                : actorFacts.friendlyToProjectileSource ? "skip_friendly"
                : "skip_cannot_collide";
            traceActorDecision(pDecision);
            continue;
        }

        if (actorProbe.horizontalDistanceSquared > collisionRadius * collisionRadius)
        {
            traceActorDecision("skip_horizontal");
            continue;
        }

        if (!actorProbe.withinVertical)
        {
            traceActorDecision("skip_vertical");
            continue;
        }

        std::ostringstream colliderNameStream;
        colliderNameStream << actor.displayName << " #" << actor.actorId;
        traceActorDecision("hit_candidate");
        considerImpact(
            actorProbe.progress,
            {
                actorProbe.closest.x,
                actorProbe.closest.y,
                actorProbe.collisionZ
            },
            ProjectileCollisionKind::Actor,
            colliderNameStream.str(),
            actorIndex,
            static_cast<size_t>(-1));
    }

    const float faceCollisionPadding =
        static_cast<float>(std::max<uint16_t>(projectile.radius, projectile.height)) + 16.0f;
    std::vector<size_t> candidateFaceIndices;
    collectOutdoorFaceCandidates(
        std::min(segmentStart.x, segmentEnd.x) - faceCollisionPadding,
        std::min(segmentStart.y, segmentEnd.y) - faceCollisionPadding,
        std::max(segmentStart.x, segmentEnd.x) + faceCollisionPadding,
        std::max(segmentStart.y, segmentEnd.y) + faceCollisionPadding,
        candidateFaceIndices);

    for (size_t faceIndex : candidateFaceIndices)
    {
        if (faceIndex >= m_outdoorFaces.size())
        {
            continue;
        }

        const OutdoorFaceGeometryData &face = m_outdoorFaces[faceIndex];

        if (!outdoorFaceBlocksMovement(face)
            || !segmentMayTouchFaceBounds(segmentStart, segmentEnd, face, faceCollisionPadding))
        {
            continue;
        }

        // As in the original engine (and the indoor path), projectiles never hit a face from behind: event
        // spells start inside invisible collision boxes, e.g. the Emerald Island cannon fires from inside its
        // B0x_W blocker and must leave through the box's wall.
        const float segmentDotNormal =
            (segmentEnd.x - segmentStart.x) * face.normal.x
            + (segmentEnd.y - segmentStart.y) * face.normal.y
            + (segmentEnd.z - segmentStart.z) * face.normal.z;

        if (segmentDotNormal >= -ProjectileFacePlaneEpsilon)
        {
            continue;
        }

        float factor = 0.0f;
        bx::Vec3 point = {0.0f, 0.0f, 0.0f};

        if (intersectOutdoorSegmentWithFace(face, segmentStart, segmentEnd, factor, point))
        {
            std::ostringstream colliderNameStream;
            colliderNameStream << face.modelName << " face=" << face.faceIndex;
            considerImpact(
                factor,
                point,
                ProjectileCollisionKind::BModel,
                colliderNameStream.str(),
                static_cast<size_t>(-1),
                faceIndex);
        }
    }

    if (m_pOutdoorMapData != nullptr && !m_pOutdoorMapData->noTerrain)
    {
        const float terrainZ = sampleOutdoorTerrainHeight(*m_pOutdoorMapData, segmentEnd.x, segmentEnd.y);

        if (segmentEnd.z <= terrainZ)
        {
            float factor = 1.0f;

            if (std::abs(segmentEnd.z - segmentStart.z) > 0.01f)
            {
                factor = std::clamp(
                    (terrainZ - segmentStart.z) / (segmentEnd.z - segmentStart.z),
                    0.0f,
                    1.0f);
            }

            considerImpact(
                factor,
                {
                    segmentStart.x + (segmentEnd.x - segmentStart.x) * factor,
                    segmentStart.y + (segmentEnd.y - segmentStart.y) * factor,
                    terrainZ
                },
                ProjectileCollisionKind::Terrain,
                "terrain",
                static_cast<size_t>(-1),
                static_cast<size_t>(-1));
        }
    }

    if (best.hit
        && best.kind == ProjectileCollisionKind::Terrain
        && m_pOutdoorMapData != nullptr)
    {
        best.waterTerrainImpact =
            isOutdoorTerrainWater(*m_pOutdoorMapData, best.point.x, best.point.y)
            || isOutdoorLandMaskWater(*m_pOutdoorMapData, m_outdoorLandMask, best.point.x, best.point.y);
    }

    return best;
}

OutdoorWorldRuntime::ProjectileFrameWorldFacts OutdoorWorldRuntime::collectProjectileFrameFacts(
    const ProjectileState &projectile,
    float deltaSeconds,
    float partyX,
    float partyY,
    float partyZ) const
{
    ProjectileState predictedProjectile = projectile;
    const bool lifetimeExpired = projectileService().advanceProjectileLifetime(predictedProjectile, deltaSeconds);

    ProjectileFrameWorldFacts worldFacts = {};
    worldFacts.frame.deltaSeconds = deltaSeconds;
    worldFacts.frame.gravity = WorldItemGravity;
    worldFacts.frame.bounceFactor = WorldItemBounceFactor;
    worldFacts.frame.bounceStopVelocity = WorldItemBounceStopVelocity;
    worldFacts.frame.groundDamping = WorldItemGroundDamping;
    worldFacts.frame.partyPosition = {partyX, partyY, partyZ};
    worldFacts.frame.partyCollisionRadius = m_partyCollisionRadius;
    worldFacts.frame.partyCollisionHeight = m_partyCollisionHeight;
    worldFacts.frame.canHitParty = true;
    worldFacts.frame.turnBasedActive = m_turnBasedActorFacts.mode != ActorTurnBasedMode::RealTime;
    worldFacts.frame.partyShotReach = partyHitReach();
    worldFacts.frame.nonPartyProjectileDamage = resolveProjectilePartyImpactDamage(projectile);

    size_t directActorIndex = static_cast<size_t>(-1);
    bx::Vec3 areaImpactPoint = {projectile.x, projectile.y, projectile.z};

    if (!lifetimeExpired)
    {
        worldFacts.frame.motion =
            projectileService().advanceProjectileMotion(predictedProjectile, deltaSeconds, WorldItemGravity);
        const bx::Vec3 segmentStart = {
            worldFacts.frame.motion.startX,
            worldFacts.frame.motion.startY,
            worldFacts.frame.motion.startZ
        };
        const bx::Vec3 segmentEnd = {
            worldFacts.frame.motion.endX,
            worldFacts.frame.motion.endY,
            worldFacts.frame.motion.endZ
        };

        areaImpactPoint = segmentEnd;
        worldFacts.collision =
            buildProjectileCollisionFacts(projectile, segmentStart, segmentEnd, partyX, partyY, partyZ);

        if (worldFacts.collision.hit)
        {
            areaImpactPoint = worldFacts.collision.point;
            directActorIndex = worldFacts.collision.kind == ProjectileCollisionKind::Actor
                ? worldFacts.collision.actorIndex
                : static_cast<size_t>(-1);

            worldFacts.frame.hasCollision = true;
            worldFacts.frame.collision.point = {
                worldFacts.collision.point.x,
                worldFacts.collision.point.y,
                worldFacts.collision.point.z
            };
            worldFacts.frame.collision.colliderName = worldFacts.collision.colliderName;
            worldFacts.frame.collision.actorIndex = worldFacts.collision.actorIndex;
            worldFacts.frame.collision.worldFaceIndex = worldFacts.collision.faceIndex;
            worldFacts.frame.collision.bounceSurface = buildProjectileBounceSurfaceFacts(worldFacts.collision);
            worldFacts.frame.collision.waterTerrainImpact = worldFacts.collision.waterTerrainImpact;

            switch (worldFacts.collision.kind)
            {
                case ProjectileCollisionKind::Party:
                    worldFacts.frame.collision.kind =
                        GameplayProjectileService::ProjectileFrameCollisionKind::Party;
                    break;

                case ProjectileCollisionKind::Actor:
                {
                    worldFacts.frame.collision.kind =
                        GameplayProjectileService::ProjectileFrameCollisionKind::Actor;

                    const GameplayProjectileService::ProjectileDirectActorImpactInput directInput =
                        buildProjectileDirectActorImpactInput(projectile, worldFacts.collision.actorIndex);
                    worldFacts.frame.collision.actorId = directInput.actorId;
                    worldFacts.frame.collision.targetArmorClass = directInput.targetArmorClass;
                    worldFacts.frame.collision.damageMultiplier = directInput.damageMultiplier;
                    worldFacts.frame.collision.targetDistance = directInput.targetDistance;
                    worldFacts.frame.collision.pCombatRules = directInput.pCombatRules;
                    worldFacts.frame.collision.targetFacts = directInput.targetFacts;
                    worldFacts.frame.collision.partyCount = directInput.partyCount;
                    worldFacts.frame.collision.pShooter = directInput.pShooter;
                    worldFacts.frame.collision.targetMonsterId = directInput.targetMonsterId;
                    break;
                }

                case ProjectileCollisionKind::BModel:
                case ProjectileCollisionKind::Terrain:
                    worldFacts.frame.collision.kind =
                        GameplayProjectileService::ProjectileFrameCollisionKind::World;
                    break;

                case ProjectileCollisionKind::None:
                default:
                    worldFacts.frame.collision.kind =
                        GameplayProjectileService::ProjectileFrameCollisionKind::None;
                    break;
            }
        }
    }

    const GameplayProjectileService::ProjectileAreaImpactInput areaInput =
        buildProjectileAreaImpactInput(
            projectile,
            areaImpactPoint,
            0.0f,
            partyX,
            partyY,
            partyZ,
            true,
            directActorIndex);
    worldFacts.frame.areaActors = areaInput.actors;

    return worldFacts;
}

GameplayProjectileService::ProjectileBounceSurfaceFacts OutdoorWorldRuntime::buildProjectileBounceSurfaceFacts(
    const ProjectileCollisionFacts &collision) const
{
    GameplayProjectileService::ProjectileBounceSurfaceFacts facts = {};

    if (!collision.hit)
    {
        return facts;
    }

    if (collision.kind == ProjectileCollisionKind::Terrain && !collision.waterTerrainImpact)
    {
        bx::Vec3 surfaceNormal = {0.0f, 0.0f, 1.0f};
        if (m_pOutdoorMapData != nullptr)
        {
            surfaceNormal = approximateOutdoorTerrainNormal(*m_pOutdoorMapData, collision.point.x, collision.point.y);
        }

        facts.canBounce = true;
        facts.requiresDownwardVelocity = true;
        facts.normalX = surfaceNormal.x;
        facts.normalY = surfaceNormal.y;
        facts.normalZ = surfaceNormal.z;
        return facts;
    }

    if (collision.kind != ProjectileCollisionKind::BModel || collision.faceIndex >= m_outdoorFaces.size())
    {
        return facts;
    }

    const OutdoorFaceGeometryData &face = m_outdoorFaces[collision.faceIndex];

    if (!face.hasPlane)
    {
        return facts;
    }

    facts.canBounce = true;
    facts.normalX = face.normal.x;
    facts.normalY = face.normal.y;
    facts.normalZ = face.normal.z;
    return facts;
}

void OutdoorWorldRuntime::removeAreaImpactHitsBehindCover(
    GameplayProjectileService::ProjectileFrameResult &frameResult,
    const ProjectileCollisionFacts &collision,
    float partyX,
    float partyY,
    float partyZ) const
{
    if (!frameResult.areaImpact)
    {
        return;
    }

    GameplayProjectileService::ProjectileFrameAreaImpactResult &areaImpact = *frameResult.areaImpact;

    if (!areaImpact.impact.hitParty && areaImpact.impact.actorHits.empty())
    {
        return;
    }

    // A blast on the ground or a wall looks out from just off the face it struck, so that face hides nothing.
    constexpr float BlastSightOffset = 16.0f;
    bx::Vec3 origin = {areaImpact.point.x, areaImpact.point.y, areaImpact.point.z};
    const GameplayProjectileService::ProjectileBounceSurfaceFacts surface = buildProjectileBounceSurfaceFacts(collision);

    if (surface.canBounce)
    {
        const bx::Vec3 normal = {surface.normalX, surface.normalY, surface.normalZ};
        origin = bx::add(origin, bx::mul(normal, BlastSightOffset));
    }
    else if (collision.kind == ProjectileCollisionKind::Terrain)
    {
        origin.z += BlastSightOffset;
    }

    if (areaImpact.impact.hitParty
        && !hasClearOutdoorLineOfSight(origin, {partyX, partyY, partyZ + m_partyCollisionHeight * 0.5f}))
    {
        areaImpact.impact.hitParty = false;
    }

    std::erase_if(
        areaImpact.impact.actorHits,
        [this, &origin](const GameplayProjectileService::ProjectileAreaImpactActorHit &hit)
        {
            if (hit.actorIndex >= m_mapActors.size())
            {
                return false;
            }

            const MapActorState &actor = m_mapActors[hit.actorIndex];
            const bx::Vec3 target = {
                actor.preciseX,
                actor.preciseY,
                actor.preciseZ + std::max(24.0f, float(actor.height) * 0.75f)};
            return !hasClearOutdoorLineOfSight(origin, target);
        });
}

void OutdoorWorldRuntime::applyProjectileFrameResult(
    ProjectileState &projectile,
    const ProjectileCollisionFacts &collision,
    const GameplayProjectileService::ProjectileFrameResult &frameResult)
{
    const ProjectileState projectileSnapshot = projectile;
    // A spell leaping on from the monster it hit; spawned last, when nothing holds `projectile` any more.
    std::optional<GameplayProjectileService::ProjectileSpawnRequest> chainRequest;

    // A shootable face (TriggerByObject, as indoors) runs its event when a missile strikes it.
    if (m_pOutdoorMapData != nullptr && collision.kind == ProjectileCollisionKind::BModel
        && collision.faceIndex < m_outdoorFaces.size()
        && (m_outdoorFaces[collision.faceIndex].attributes & faceAttributeBit(FaceAttribute::TriggerByObject)) != 0)
    {
        const OutdoorFaceGeometryData &geometry = m_outdoorFaces[collision.faceIndex];
        const uint16_t eventId = geometry.bModelIndex < m_pOutdoorMapData->bmodels.size()
                && geometry.faceIndex < m_pOutdoorMapData->bmodels[geometry.bModelIndex].faces.size()
            ? m_pOutdoorMapData->bmodels[geometry.bModelIndex].faces[geometry.faceIndex].cogTriggeredNumber
            : 0;

        if (eventId != 0 && m_eventRuntimeState)
        {
            size_t previousMessageCount = m_eventRuntimeState->messages.size();
            executeMapEvent(eventId, previousMessageCount);
        }
    }

    if (m_pOutdoorMapData != nullptr
        && projectile.sourceKind == ProjectileState::SourceKind::Party
        && collision.kind == ProjectileCollisionKind::BModel
        && collision.faceIndex < m_outdoorFaces.size())
    {
        const OutdoorFaceGeometryData &geometry = m_outdoorFaces[collision.faceIndex];
        if (geometry.bModelIndex < m_pOutdoorMapData->bmodels.size())
        {
            const auto destructibleIterator =
                m_outdoorDestructibleSourceObjectByBModel.find(geometry.bModelIndex);
            if (destructibleIterator != m_outdoorDestructibleSourceObjectByBModel.end())
            {
                damageOutdoorDestructible(
                    destructibleIterator->second,
                    std::max(1, projectile.damage));
            }

            const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[geometry.bModelIndex];
            const uint16_t eventId = geometry.faceIndex < bmodel.faces.size()
                ? bmodel.faces[geometry.faceIndex].cogNumber
                : 0;
            if (eventId >= 30000u)
            {
                const uint32_t sourceObjectIndex = static_cast<uint32_t>(eventId) - 30000u;
                const auto sourceIt = std::find_if(
                    m_itemSourceData.spawnedLootContainers.begin(),
                    m_itemSourceData.spawnedLootContainers.end(),
                    [sourceObjectIndex](const MapSpawnedLootContainerSource &source)
                    {
                        return source.sourceObjectIndex == sourceObjectIndex;
                    });
                if (sourceIt != m_itemSourceData.spawnedLootContainers.end())
                {
                    spawnLootContainer(sourceIt->sourceId);
                }
            }
        }
    }

    if (frameResult.directPartyDamage)
    {
        if (m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->setRecordingPlayer(collision.partyPlayer);
            m_pGameplayCombatController->recordPartyProjectileImpact(
                projectile,
                *frameResult.directPartyDamage,
                false,
                gameplayAttackAbilityFromOutdoor(projectile.ability));
            m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
        }
    }

    if (frameResult.directActorImpact && frameResult.directActorImpact->actorIndex < m_mapActors.size())
    {
        const GameplayProjectileService::ProjectileDirectActorImpact &impact =
            *frameResult.directActorImpact;

        bool killed = false;
        int appliedDamage = impact.damage;
        double weaponShare = 0.0;
        if (impact.applyPartyProjectileDamage)
        {
            const MonsterTable::MonsterStatsEntry *pStats =
                m_pMonsterTable != nullptr
                    ? m_pMonsterTable->findStatsById(m_mapActors[impact.actorIndex].monsterId)
                    : nullptr;

            if (pStats != nullptr)
            {
                std::mt19937 rng(
                    projectile.projectileId
                    ^ static_cast<uint32_t>(impact.actorId * 2654435761u)
                    ^ static_cast<uint32_t>(std::max(0, impact.damage)));
                PartyMissileSource missileSource = GameplayProjectileService::partyMissileSource(
                    projectile, m_pParty, m_pItemTable, *pStats, m_mapActors[impact.actorIndex].currentHp);
                missileSource.carnageTargets = GameplayProjectileService::impactMonsterCount(frameResult);
                missileSource.targetEdgeDistance =
                    partyEdgeDistance(partyX(), partyY(), m_mapActors[impact.actorIndex]);
                missileSource.arcane = GameplayActorService::arcaneHitModifiers(m_mapActors[impact.actorIndex].arcane);
                GameplayProjectileService::addPartyArrowElements(
                    missileSource, projectile, m_pParty, m_pItemTable, rng);
                appliedDamage = resolveDamageToMonster(
                    gameRulesFor(m_pParty).combat,
                    impact.damage,
                    projectile.damageType,
                    partyMissileResistance(*pStats, projectile.damageType, projectile.weakerOfPhysicalAndFire),
                    monsterHourOfPowerResistanceBonus(m_mapActors[impact.actorIndex]),
                    rng,
                    m_mapActors[impact.actorIndex].rulesetFacts,
                    {},
                    missileSource,
                    &weaponShare);
            }

            const int beforeHp = m_mapActors[impact.actorIndex].currentHp;

            // A hit the actor did not take (friendly fire refused) deals nothing and leeches nothing.
            if (!applyPartyAttackToMapActor(
                    impact.actorIndex,
                    appliedDamage,
                    projectile.sourceX,
                    projectile.sourceY,
                    projectile.sourceZ,
                    GameplayProjectileService::projectileShieldTier(projectile),
                    GameplayProjectileService::partyShieldModifiers(projectile, m_pParty),
                    projectile.critical,
                    // An arrow's Chaining Arrows leap (it struck a monster before) makes no flinch.
                    projectile.chainStruckActorIds.empty()))
            {
                appliedDamage = 0;
            }

            const OutdoorWorldRuntime::MapActorState &afterActor = m_mapActors[impact.actorIndex];
            killed = beforeHp > 0 && afterActor.currentHp <= 0;

            if (impact.hit)
            {
                chainRequest = projectileService().buildChainSpawnRequest(
                    projectileSnapshot, gameRulesFor(m_pParty).combat, *this, impact.actorIndex);
            }
        }

        if (impact.queuePartyProjectileActorEvent)
        {
            // A missile whose hit roll failed floats "Miss" over the monster.
            if (!impact.hit)
            {
                recordPartyAttackWorldResult(impact.actorIndex, false, true, true);
            }

            if (m_pGameplayCombatController != nullptr)
            {
                noteActorThreat(impact.actorIndex, projectile.sourcePlayer);
                m_pGameplayCombatController->setRecordingPlayer(projectile.sourcePlayer);
                m_pGameplayCombatController->recordPartyProjectileActorImpact(
                    projectile.sourceId,
                    projectile.sourcePartyMemberIndex,
                    impact.actorId,
                    impact.applyPartyProjectileDamage ? appliedDamage : impact.damage,
                    projectile.damageType,
                    projectile.spellId,
                    impact.hit,
                    killed,
                    projectile.critical,
                    projectile.hitCredit,
                    impact.applyPartyProjectileDamage ? appliedDamage * weaponShare : 0.0,
                    projectile.infusionDamage > 0 ? projectile.infusionType : CombatDamageType::Physical);
                m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
            }
        }
        else if (impact.applyNonPartyProjectileDamage)
        {
            applyMonsterAttackToMapActor(
                impact.actorIndex,
                impact.damage,
                projectile.sourceId,
                GameplayProjectileService::projectileShieldTier(projectile));
        }
    }

    // A blast (a fireball, an exploding arrow) damages every standing destructible BModel within its radius, as it
    // damages the actors there; a party's or an event's only, the struck one by its direct hit alone.
    if (frameResult.areaImpact && m_pOutdoorMapData != nullptr && !m_pOutdoorMapData->destructibles.empty()
        && projectile.sourceKind != ProjectileState::SourceKind::Actor)
    {
        std::optional<uint32_t> directSourceObject;

        if (collision.kind == ProjectileCollisionKind::BModel && collision.faceIndex < m_outdoorFaces.size())
        {
            const auto directIterator =
                m_outdoorDestructibleSourceObjectByBModel.find(m_outdoorFaces[collision.faceIndex].bModelIndex);

            if (directIterator != m_outdoorDestructibleSourceObjectByBModel.end())
            {
                directSourceObject = directIterator->second;
            }
        }

        std::vector<GameplayProjectileService::ProjectileAreaImpactDestructibleFacts> destructibles;

        for (const OutdoorDestructible &definition : m_pOutdoorMapData->destructibles)
        {
            if (!isPartyAttackMeleeBModelTarget(definition.bmodelIndex))
            {
                continue;
            }

            GameplayProjectileService::ProjectileAreaImpactDestructibleFacts fact = {};
            fact.id = definition.sourceObjectIndex;
            fact.directImpact = directSourceObject == definition.sourceObjectIndex;
            bool bounded = false;
            const auto include = [this, &fact, &bounded](size_t bModelIndex)
            {
                if (bModelIndex >= m_pOutdoorMapData->bmodels.size())
                {
                    return;
                }

                const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[bModelIndex];
                const GameplayWorldPoint low = {float(bmodel.minX), float(bmodel.minY), float(bmodel.minZ)};
                const GameplayWorldPoint high = {float(bmodel.maxX), float(bmodel.maxY), float(bmodel.maxZ)};
                fact.boundsMin = bounded
                    ? GameplayWorldPoint{std::min(fact.boundsMin.x, low.x), std::min(fact.boundsMin.y, low.y),
                        std::min(fact.boundsMin.z, low.z)}
                    : low;
                fact.boundsMax = bounded
                    ? GameplayWorldPoint{std::max(fact.boundsMax.x, high.x), std::max(fact.boundsMax.y, high.y),
                        std::max(fact.boundsMax.z, high.z)}
                    : high;
                bounded = true;
            };
            include(definition.bmodelIndex);

            for (const size_t auxiliaryBModelIndex : definition.auxiliaryBmodelIndices)
            {
                include(auxiliaryBModelIndex);
            }

            if (bounded)
            {
                destructibles.push_back(fact);
            }
        }

        const int nonPartyDamage = projectile.sourceKind == ProjectileState::SourceKind::Party
            ? 0
            : resolveProjectilePartyImpactDamage(projectile);

        for (const GameplayProjectileService::ProjectileAreaImpactDestructibleHit &hit :
            GameplayProjectileService::buildProjectileAreaDestructibleHits(projectile, frameResult.areaImpact->point,
                frameResult.areaImpact->radius, nonPartyDamage, destructibles))
        {
            damageOutdoorDestructible(hit.id, hit.damage);
        }
    }

    if (frameResult.areaImpact)
    {
        const GameplayProjectileService::ProjectileFrameAreaImpactResult &areaImpact = *frameResult.areaImpact;

        // Every other player's party the blast reaches takes it as the local party does, a player's own blast and
        // another player's included (the user, 2026-11-21: a Fireball thrown into a fight burns the friend who
        // stands in it, as a party's own blast always burned that party). Not an event's missile that is not
        // meant for parties.
        // A missile that struck one party itself gave that party its own damage and no blast on top, as in a game
        // of one; the other parties its blast reaches take the blast.
        const bool struckParty = frameResult.directPartyDamage.has_value();
        const int blastDamage = areaImpact.impact.partyDamage > 0 ? areaImpact.impact.partyDamage
            : struckParty ? resolveProjectilePartyImpactDamage(projectile) : 0;

        if (m_pGameplayCombatController != nullptr && blastDamage > 0
            && (!projectile.eventMissile || projectile.eventMissileStrikesParty)
            && !GameplayProjectileService::blastSparesParties(projectile))
        {
            if (struckParty && collision.partyPlayer != LocalPlayer
                && GameplayProjectileService::areaImpactReachesParty(
                    GameplayWorldPoint{partyX(), partyY(), partyFootZ()},
                    m_partyCollisionRadius,
                    m_partyCollisionHeight,
                    areaImpact.point,
                    areaImpact.radius))
            {
                m_pGameplayCombatController->recordPartyProjectileImpact(
                    projectile,
                    blastDamage,
                    true,
                    gameplayAttackAbilityFromOutdoor(projectile.ability),
                    GameplayProjectileService::blastDistanceToParty(
                        GameplayWorldPoint{partyX(), partyY(), partyFootZ()}, areaImpact.point));
            }

            for (const GameplayGuestBody &guest : m_guestBodies)
            {
                if ((struckParty && guest.player == collision.partyPlayer)
                    || !GameplayProjectileService::areaImpactReachesParty(
                        GameplayWorldPoint{guest.body.x, guest.body.y, guest.body.footZ},
                        m_partyCollisionRadius,
                        m_partyCollisionHeight,
                        areaImpact.point,
                        areaImpact.radius))
                {
                    continue;
                }

                m_pGameplayCombatController->setRecordingPlayer(guest.player);
                m_pGameplayCombatController->recordPartyProjectileImpact(
                    projectile,
                    blastDamage,
                    true,
                    gameplayAttackAbilityFromOutdoor(projectile.ability),
                    GameplayProjectileService::blastDistanceToParty(
                        GameplayWorldPoint{guest.body.x, guest.body.y, guest.body.footZ}, areaImpact.point));
                m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
            }
        }

        if (areaImpact.impact.hitParty)
        {
            if (m_pGameplayCombatController != nullptr)
            {
                m_pGameplayCombatController->recordPartyProjectileImpact(
                    projectile,
                    areaImpact.impact.partyDamage,
                    true,
                    gameplayAttackAbilityFromOutdoor(projectile.ability),
                    GameplayProjectileService::blastDistanceToParty(
                        GameplayWorldPoint{partyX(), partyY(), partyFootZ()}, areaImpact.point));
            }

            if (areaImpact.logHits)
            {
                const bx::Vec3 impactPoint = {areaImpact.point.x, areaImpact.point.y, areaImpact.point.z};
                logProjectileAoeHit(projectile, "party", impactPoint, areaImpact.radius);
            }
        }

        for (const GameplayProjectileService::ProjectileAreaImpactActorHit &actorHit :
             areaImpact.impact.actorHits)
        {
            if (actorHit.actorIndex >= m_mapActors.size())
            {
                continue;
            }

            bool killed = false;
            if (projectile.sourceKind == ProjectileState::SourceKind::Party)
            {
                const int blastDamage = projectile.blastMaximumDamage > 0
                    ? projectileService().partyBlastDamageToActor(
                        projectile,
                        actorHit.damage,
                        buildProjectileDirectActorImpactInput(projectile, actorHit.actorIndex))
                    : actorHit.damage;
                int appliedDamage = blastDamage;
                double weaponShare = 0.0;
                const MonsterTable::MonsterStatsEntry *pStats =
                    m_pMonsterTable != nullptr
                        ? m_pMonsterTable->findStatsById(m_mapActors[actorHit.actorIndex].monsterId)
                        : nullptr;

                if (pStats != nullptr)
                {
                    std::mt19937 rng(
                        projectile.projectileId
                        ^ static_cast<uint32_t>((actorHit.actorIndex + 1) * 2654435761u)
                        ^ static_cast<uint32_t>(std::max(0, blastDamage)));
                    // The blast knows how many monsters it damages (a solo run's Overload).
                    PartyMissileSource blastSource = GameplayProjectileService::partyMissileSource(
                        projectile, m_pParty, m_pItemTable, *pStats, m_mapActors[actorHit.actorIndex].currentHp);
                    blastSource.blastMonsters = int(areaImpact.impact.actorHits.size());
                    blastSource.carnageTargets = GameplayProjectileService::impactMonsterCount(frameResult);
                    blastSource.targetEdgeDistance =
                        partyEdgeDistance(partyX(), partyY(), m_mapActors[actorHit.actorIndex]);
                    blastSource.arcane =
                        GameplayActorService::arcaneHitModifiers(m_mapActors[actorHit.actorIndex].arcane);
                    appliedDamage = resolveDamageToMonster(
                        gameRulesFor(m_pParty).combat,
                        blastDamage,
                        projectile.damageType,
                        partyMissileResistance(*pStats, projectile.damageType, projectile.weakerOfPhysicalAndFire),
                        monsterHourOfPowerResistanceBonus(m_mapActors[actorHit.actorIndex]),
                        rng,
                        m_mapActors[actorHit.actorIndex].rulesetFacts,
                        {},
                        blastSource,
                        &weaponShare);
                }

                const int beforeHp = m_mapActors[actorHit.actorIndex].currentHp;

                if (!applyPartyAttackToMapActor(
                        actorHit.actorIndex,
                        appliedDamage,
                        projectile.sourceX,
                        projectile.sourceY,
                        projectile.sourceZ,
                        GameplayProjectileService::projectileShieldTier(projectile),
                        GameplayProjectileService::partyShieldModifiers(projectile, m_pParty),
                        projectile.critical,
                        projectile.chainStruckActorIds.empty() && !projectile.quietBlast))
                {
                    appliedDamage = 0;
                }

                killed = beforeHp > 0 && m_mapActors[actorHit.actorIndex].currentHp <= 0;

                if (m_pGameplayCombatController != nullptr)
                {
                    noteActorThreat(actorHit.actorIndex, projectile.sourcePlayer);
                    m_pGameplayCombatController->setRecordingPlayer(projectile.sourcePlayer);
                    m_pGameplayCombatController->recordPartyProjectileActorImpact(
                        projectile.sourceId,
                        projectile.sourcePartyMemberIndex,
                        m_mapActors[actorHit.actorIndex].actorId,
                        appliedDamage,
                        projectile.damageType,
                        projectile.spellId,
                        true,
                        killed,
                        projectile.critical,
                        nullptr,
                        appliedDamage * weaponShare);
                    m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
                }
            }
            else
            {
                applyMonsterAttackToMapActor(
                    actorHit.actorIndex,
                    actorHit.damage,
                    projectile.sourceId,
                    GameplayProjectileService::projectileShieldTier(projectile));
            }

            if (areaImpact.logHits)
            {
                const bx::Vec3 impactPoint = {areaImpact.point.x, areaImpact.point.y, areaImpact.point.z};
                logProjectileAoeHit(projectile, "actor", impactPoint, areaImpact.radius);
            }
        }
    }

    if (frameResult.logCollision)
    {
        logProjectileCollision(
            projectile,
            projectileCollisionKindName(collision.kind),
            collision.colliderName,
            collision.point);
    }

    if (frameResult.fxRequest)
    {
        switch (frameResult.fxRequest->kind)
        {
            case GameplayProjectileService::ProjectileFrameFxKind::WaterSplash:
                spawnWaterSplashImpact(
                    frameResult.fxRequest->point.x,
                    frameResult.fxRequest->point.y,
                    frameResult.fxRequest->point.z);
                break;

            case GameplayProjectileService::ProjectileFrameFxKind::ProjectileImpact:
            {
                const size_t targetActorIndex = frameResult.directActorImpact
                    ? frameResult.directActorImpact->actorIndex
                    : static_cast<size_t>(-1);
                spawnProjectileImpact(
                    projectile,
                    frameResult.fxRequest->point.x,
                    frameResult.fxRequest->point.y,
                    frameResult.fxRequest->point.z,
                    frameResult.fxRequest->centerVertically,
                    targetActorIndex);
                break;
            }
        }
    }

    if (frameResult.audioRequest)
    {
        pushProjectileAudioEvent(*frameResult.audioRequest);
    }

    if (frameResult.logLifetimeExpiry)
    {
        logProjectileLifetimeExpiry(projectile);
    }

    if (frameResult.bounce)
    {
        projectileService().applyProjectileBounce(
            projectile,
            frameResult.bounce->point.x,
            frameResult.bounce->point.y,
            frameResult.bounce->point.z,
            frameResult.bounce->normalX,
            frameResult.bounce->normalY,
            frameResult.bounce->normalZ,
            frameResult.bounce->bounceFactor,
            frameResult.bounce->stopVelocity,
            frameResult.bounce->groundDamping);
    }

    if (frameResult.applyMotionEnd)
    {
        projectileService().applyProjectileMotionEnd(projectile, frameResult.motion);
    }

    if (frameResult.expireProjectile)
    {
        projectileService().recordHomingEnd(projectile, frameResult);
        projectileService().expireProjectile(projectile, frameResult.endPoint);
    }

    spawnAtMissileImpact(projectile, frameResult);

    if (frameResult.chainArrow && frameResult.directActorImpact)
    {
        projectileService().chainArrow(
            projectile,
            *this,
            *frameResult.directActorImpact,
            frameResult.endPoint.value_or(GameplayWorldPoint{projectile.x, projectile.y, projectile.z}));
    }

    if (frameResult.deathBlossomFalloutPoint)
    {
        spawnDeathBlossomFalloutProjectiles(
            projectileSnapshot,
            frameResult.deathBlossomFalloutPoint->x,
            frameResult.deathBlossomFalloutPoint->y,
            frameResult.deathBlossomFalloutPoint->z);
    }

    for (const GameplayProjectileService::ProjectileSpawnRequest &spawnRequest : frameResult.spawnedProjectiles)
    {
        projectileService().spawnProjectile(spawnRequest);
    }

    if (chainRequest)
    {
        projectileService().spawnProjectile(*chainRequest);
    }
}

bool OutdoorWorldRuntime::applyProjectileSpawnEffects(
    const GameplayProjectileService::ProjectileSpawnResult &spawnResult,
    const GameplayProjectileService::ProjectileSpawnEffects &effects,
    const std::string &spawnKindName,
    const std::string &instantColliderName)
{
    if (!effects.accepted)
    {
        return false;
    }

    if (effects.spawnInstantImpact)
    {
        logProjectileCollision(
            spawnResult.projectile,
            "instant",
            instantColliderName,
            {effects.impactX, effects.impactY, effects.impactZ});
        spawnProjectileImpact(
            spawnResult.projectile,
            effects.impactX,
            effects.impactY,
            effects.impactZ);
    }

    if (effects.playReleaseAudio && effects.releaseAudioRequest)
    {
        pushProjectileAudioEvent(*effects.releaseAudioRequest);
    }

    if (effects.logSpawn)
    {
        logProjectileSpawn(
            spawnKindName.c_str(),
            spawnResult.projectile,
            spawnResult.directionX,
            spawnResult.directionY,
            spawnResult.directionZ,
            spawnResult.speed);
    }

    return true;
}

const char *OutdoorWorldRuntime::projectileCollisionKindName(ProjectileCollisionKind kind)
{
    switch (kind)
    {
        case ProjectileCollisionKind::Party:
            return "party";
        case ProjectileCollisionKind::Actor:
            return "actor";
        case ProjectileCollisionKind::BModel:
            return "bmodel";
        case ProjectileCollisionKind::Terrain:
            return "terrain";
        case ProjectileCollisionKind::None:
        default:
            return "unknown";
    }
}

void OutdoorWorldRuntime::updateProjectiles(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    const GameplayWorldPoint partyNow = {partyX, partyY, partyZ};
    const GameplayWorldPoint partyPreviousFrame = m_projectilePreviousFramePartyPosition.value_or(partyNow);
    m_projectilePreviousFramePartyPosition = partyNow;

    const bool hasActiveProjectile =
        std::any_of(
            projectileService().projectiles().begin(),
            projectileService().projectiles().end(),
            [](const ProjectileState &projectile)
            {
                return !projectile.isExpired;
            });

    if (!hasActiveProjectile)
    {
        m_projectileUpdateAccumulatorSeconds = 0.0f;
        return;
    }

    const int maxProjectileUpdateSteps =
        static_cast<int>(std::ceil(static_cast<float>(MaxProjectileUpdateStepsPerFrame) * m_gameSpeed));
    m_projectileUpdateAccumulatorSeconds = std::min(
        m_projectileUpdateAccumulatorSeconds + deltaSeconds,
        ProjectileUpdateStepSeconds * static_cast<float>(maxProjectileUpdateSteps));

    const int projectileStepsThisFrame = std::min(
        maxProjectileUpdateSteps,
        static_cast<int>(m_projectileUpdateAccumulatorSeconds / ProjectileUpdateStepSeconds));
    int projectileUpdateStepCount = 0;

    while (m_projectileUpdateAccumulatorSeconds >= ProjectileUpdateStepSeconds
        && projectileUpdateStepCount < maxProjectileUpdateSteps)
    {
        std::vector<ProjectileState> &projectiles = projectileService().projectiles();
        const size_t projectileCount = projectiles.size();
        const GameplayWorldPoint partyAtStep = GameplayProjectileService::partyPositionAtStep(
            partyPreviousFrame, partyNow, projectileUpdateStepCount, projectileStepsThisFrame);

        for (size_t projectileIndex = 0;
             projectileIndex < projectileCount && projectileIndex < projectiles.size();
             ++projectileIndex)
        {
            ProjectileState &projectile = projectiles[projectileIndex];

            if (projectile.isExpired)
            {
                continue;
            }

            // A Time Stop holds the monsters' missiles where they are; the party's fly on.
            if (m_timeStopState.active() && projectile.sourceKind == ProjectileState::SourceKind::Actor
                && !projectile.fromSummonedMonster)
            {
                continue;
            }

            if (projectile.homing
                && steerOutdoorHomingProjectile(
                    projectile, ProjectileUpdateStepSeconds, partyAtStep.x, partyAtStep.y, partyAtStep.z))
            {
                projectileService().expireProjectile(projectile);
                continue;
            }

            ProjectileFrameWorldFacts worldFacts =
                collectProjectileFrameFacts(projectile, ProjectileUpdateStepSeconds, partyX, partyY, partyZ);
            worldFacts.frame.pWards = &m_actorBehaviors.projectileWards();
            GameplayProjectileService::ProjectileFrameResult frameResult =
                projectileService().updateProjectileFrame(projectile, worldFacts.frame);

            if (frameResult.wardBlock)
            {
                // The ward stopped it before the world collision was reached.
                m_actorBehaviors.recordWardBlock(*frameResult.wardBlock);
                removeAreaImpactHitsBehindCover(frameResult, ProjectileCollisionFacts{}, partyX, partyY, partyZ);
                applyProjectileFrameResult(projectile, ProjectileCollisionFacts{}, frameResult);
                continue;
            }

            removeAreaImpactHitsBehindCover(frameResult, worldFacts.collision, partyX, partyY, partyZ);
            applyProjectileFrameResult(projectile, worldFacts.collision, frameResult);
        }

        m_projectileUpdateAccumulatorSeconds -= ProjectileUpdateStepSeconds;
        ++projectileUpdateStepCount;
    }

    projectileService().eraseExpiredProjectiles();
}

void OutdoorWorldRuntime::runMapHookRequests()
{
    EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    // Without its view a map event cannot run here: the requests wait for the next event (executeMapEvent).
    if (pEventRuntimeState == nullptr || pEventRuntimeState->mapHookRequests.empty()
        || m_pLocalEventProgram == nullptr || !*m_pLocalEventProgram || m_pInteractionView == nullptr)
    {
        return;
    }

    std::vector<std::string> requests;
    requests.swap(pEventRuntimeState->mapHookRequests);

    for (const std::string &name : requests)
    {
        if (const std::optional<uint16_t> eventId = (*m_pLocalEventProgram)->findEventByTitle("hook:" + name))
        {
            size_t previousMessageCount = 0;
            executeMapEvent(*eventId, previousMessageCount);
        }
    }
}

void OutdoorWorldRuntime::refreshStoryWeather()
{
    if (!m_outdoorWeatherProfile || m_outdoorWeatherProfile->weatherMap.conditionQBits.empty() || m_pParty == nullptr)
    {
        return;
    }

    const Party *pParty = m_pParty;
    std::optional<WeatherMapSettings> settings = reresolveWeatherMapSettings(m_outdoorWeatherProfile->weatherRules,
        m_outdoorWeatherProfile->weatherMap,
        [pParty](uint32_t questBitId)
        {
            return pParty->campaign().hasQuestBit(questBitId);
        });

    if (settings)
    {
        m_outdoorWeatherProfile->weatherMap = std::move(*settings);
        m_cachedWetnessMinute = -1;
    }
}

void OutdoorWorldRuntime::applyEventRuntimeState(bool syncPersistentHostilityMasks)
{
    if (!m_eventRuntimeState)
    {
        return;
    }

    runMapHookRequests();
    refreshStoryWeather();

    if (m_pOutdoorMapDeltaData != nullptr)
    {
        const int reputation = clampReputation(m_eventRuntimeState->currentLocationReputation);
        m_eventRuntimeState->currentLocationReputation = reputation;
        m_pOutdoorMapDeltaData->locationInfo.reputation = reputation;

        std::vector<uint32_t> appliedFacetSetMasks;
        appliedFacetSetMasks.reserve(m_eventRuntimeState->facetSetMasks.size());

        for (const std::pair<const uint32_t, uint32_t> &entry : m_eventRuntimeState->facetSetMasks)
        {
            if (setFacetBit(entry.first, entry.second, true))
            {
                appliedFacetSetMasks.push_back(entry.first);
            }
        }

        for (uint32_t cogNumber : appliedFacetSetMasks)
        {
            m_eventRuntimeState->facetSetMasks.erase(cogNumber);
        }

        std::vector<uint32_t> appliedFacetClearMasks;
        appliedFacetClearMasks.reserve(m_eventRuntimeState->facetClearMasks.size());

        for (const std::pair<const uint32_t, uint32_t> &entry : m_eventRuntimeState->facetClearMasks)
        {
            if (setFacetBit(entry.first, entry.second, false))
            {
                appliedFacetClearMasks.push_back(entry.first);
            }
        }

        for (uint32_t cogNumber : appliedFacetClearMasks)
        {
            m_eventRuntimeState->facetClearMasks.erase(cogNumber);
        }
    }

    std::vector<std::optional<bool>> persistentHostilityOverrides(m_mapActors.size(), std::nullopt);
    const auto setActorHostilityFromEvent =
        [this](size_t actorIndex, bool hostileToParty)
        {
            if (actorIndex >= m_mapActors.size())
            {
                return;
            }

            MapActorState &actor = m_mapActors[actorIndex];
            if (outdoorActorIsPartyControlled(actor.controlMode))
            {
                actor.hostileToParty = false;
                actor.hasDetectedParty = false;
                return;
            }

            actor.angeredByParty = false;
            actor.aggressor = actor.aggressor && hostileToParty;
            actor.hostileToParty = hostileToParty;
            actor.hasDetectedParty = hostileToParty;
            if (hostileToParty)
            {
                actor.mm9FleeingFromParty = false;
                actor.mm9FleeRemainingSeconds = 0.0f;
                actor.mm9HelpCooldownSeconds = 0.0f;
            }
        };

    for (auto &[actorId, setMask] : m_eventRuntimeState->actorSetMasks)
    {
        if (actorId < m_mapActors.size() && (setMask & ActorInvisibleBit) != 0)
        {
            m_mapActors[actorId].isInvisible = true;
        }

        if (actorId < m_mapActors.size() && (setMask & static_cast<uint32_t>(EvtActorAttribute::QuestTarget)) != 0)
        {
            m_mapActors[actorId].questTarget = true;
        }

        if (actorId < m_mapActors.size()
            && (setMask & static_cast<uint32_t>(EvtActorAttribute::HasItem)) != 0)
        {
            m_mapActors[actorId].specialItemId =
                m_eventRuntimeState->actorItemOverrides.contains(actorId)
                    ? m_eventRuntimeState->actorItemOverrides.at(actorId)
                    : 0;
        }

        if (actorId < m_mapActors.size() && (setMask & ActorHostileBit) != 0)
        {
            persistentHostilityOverrides[actorId] = true;
        }
    }

    for (auto &[actorId, clearMask] : m_eventRuntimeState->actorClearMasks)
    {
        if (actorId < m_mapActors.size()
            && (clearMask & ActorInvisibleBit) != 0
            && !outdoorMapActorCorpseWasConsumed(m_mapActorCorpseViews, actorId))
        {
            m_mapActors[actorId].isInvisible = false;
        }

        if (actorId < m_mapActors.size()
            && (clearMask & static_cast<uint32_t>(EvtActorAttribute::HasItem)) != 0)
        {
            m_mapActors[actorId].specialItemId = 0;
        }

        if (actorId < m_mapActors.size() && (clearMask & static_cast<uint32_t>(EvtActorAttribute::QuestTarget)) != 0)
        {
            m_mapActors[actorId].questTarget = false;
        }

        if (actorId < m_mapActors.size() && (clearMask & ActorHostileBit) != 0)
        {
            persistentHostilityOverrides[actorId] = false;
        }
    }

    for (auto &[actorId, groupId] : m_eventRuntimeState->actorIdGroupOverrides)
    {
        if (actorId < m_mapActors.size())
        {
            m_mapActors[actorId].group = groupId;
        }
    }

    for (auto &[fromGroupId, toGroupId] : m_eventRuntimeState->actorGroupOverrides)
    {
        for (MapActorState &actor : m_mapActors)
        {
            if (actor.group == fromGroupId)
            {
                actor.group = toGroupId;
            }
        }
    }

    for (auto &[groupId, allyId] : m_eventRuntimeState->actorGroupAllyOverrides)
    {
        for (MapActorState &actor : m_mapActors)
        {
            if (actor.group == groupId)
            {
                actor.ally = allyId;
            }
        }
    }

    for (auto &[groupId, setMask] : m_eventRuntimeState->actorGroupSetMasks)
    {
        if ((setMask & (ActorInvisibleBit | ActorHostileBit)) == 0)
        {
            continue;
        }

        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            MapActorState &actor = m_mapActors[actorIndex];

            if (actor.group == groupId)
            {
                if ((setMask & ActorInvisibleBit) != 0)
                {
                    actor.isInvisible = true;
                }

                if ((setMask & ActorHostileBit) != 0)
                {
                    persistentHostilityOverrides[actorIndex] = true;
                }
            }
        }

    }

    for (auto &[groupId, clearMask] : m_eventRuntimeState->actorGroupClearMasks)
    {
        if ((clearMask & (ActorInvisibleBit | ActorHostileBit)) == 0)
        {
            continue;
        }

        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            MapActorState &actor = m_mapActors[actorIndex];

            if (actor.group == groupId)
            {
                if ((clearMask & ActorInvisibleBit) != 0)
                {
                    if (!outdoorMapActorCorpseWasConsumed(m_mapActorCorpseViews, actorIndex))
                    {
                        actor.isInvisible = false;
                    }
                }

                if ((clearMask & ActorHostileBit) != 0)
                {
                    persistentHostilityOverrides[actorIndex] = false;
                }
            }
        }

    }

    if (syncPersistentHostilityMasks)
    {
        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            if (persistentHostilityOverrides[actorIndex].has_value())
            {
                setActorHostilityFromEvent(actorIndex, *persistentHostilityOverrides[actorIndex]);
            }
        }
    }

    for (const auto &[actorId, hostileToParty] : m_eventRuntimeState->actorHostilityRequests)
    {
        setActorHostilityFromEvent(actorId, hostileToParty);
    }

    for (const auto &[groupId, hostileToParty] : m_eventRuntimeState->actorGroupHostilityRequests)
    {
        for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
        {
            if (m_mapActors[actorIndex].group == groupId)
            {
                setActorHostilityFromEvent(actorIndex, hostileToParty);
            }
        }
    }

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const GameplayActorTargetPolicyState policyState =
            buildGameplayActorTargetPolicyState(m_mapActors[actorIndex]);
        const uint32_t relationMonsterId = policyState.relationMonsterId > 0
            ? static_cast<uint32_t>(policyState.relationMonsterId)
            : static_cast<uint32_t>(policyState.monsterId);
        const std::optional<int32_t> partyRelation =
            localMonsterRelation(&*m_eventRuntimeState, relationMonsterId, 0);

        if (partyRelation)
        {
            setActorHostilityFromEvent(actorIndex, *partyRelation > 0);
        }
    }

    for (auto &[chestId, setMask] : m_eventRuntimeState->chestSetMasks)
    {
        if (chestId >= m_chests.size())
        {
            continue;
        }

        m_chests[chestId].flags |= static_cast<uint16_t>(setMask);

        if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
        {
            m_materializedChestViews[chestId]->flags = m_chests[chestId].flags;
        }

        if (m_activeChestView && m_activeChestView->chestId == chestId)
        {
            m_activeChestView->flags = m_chests[chestId].flags;
        }
    }

    for (auto &[chestId, clearMask] : m_eventRuntimeState->chestClearMasks)
    {
        if (chestId >= m_chests.size())
        {
            continue;
        }

        m_chests[chestId].flags &= ~static_cast<uint16_t>(clearMask);

        if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
        {
            m_materializedChestViews[chestId]->flags = m_chests[chestId].flags;
        }

        if (m_activeChestView && m_activeChestView->chestId == chestId)
        {
            m_activeChestView->flags = m_chests[chestId].flags;
        }
    }

    for (const auto &[chestId, requests] : m_eventRuntimeState->chestItemRequests)
    {
        if (chestId >= m_chests.size())
        {
            continue;
        }

        if (chestId >= m_materializedChestViews.size())
        {
            m_materializedChestViews.resize(chestId + 1);
        }

        if (!m_materializedChestViews[chestId].has_value())
        {
            m_materializedChestViews[chestId] = buildChestView(chestId);
        }

        GameplayChestViewState &view = *m_materializedChestViews[chestId];

        for (const EventRuntimeState::ChestItemRequest &request : requests)
        {
            if (chestViewContainsItem(view, request.itemId))
            {
                continue;
            }

            const std::optional<GameplayChestItemState> item = buildFixedChestItem(request.itemId, m_pItemTable);

            if (item)
            {
                tryPlaceChestItemAt(view, *item, request.gridX, request.gridY);
            }
        }

        if (m_activeChestView && m_activeChestView->chestId == chestId)
        {
            m_activeChestView = view;
        }
    }

    const std::vector<EventRuntimeState::OpenedChestRequest> openedChestRequests =
        consumeOpenedChestRequests(*m_eventRuntimeState);

    for (const EventRuntimeState::OpenedChestRequest &openedChestRequest : openedChestRequests)
    {
        const uint32_t chestId = openedChestRequest.chestId;

        if (m_waitingPlayerViews.holdsChest(chestId))
        {
            m_eventRuntimeState->statusMessages.push_back(Engine::tr("Another player is using this"));
            continue;
        }

        if (chestId < m_openedChests.size())
        {
            if (attemptOpenChest(chestId, openedChestRequest.openedByTelekinesis))
            {
                m_openedChests[chestId] = true;
                m_chests[chestId].flags |= static_cast<uint16_t>(EvtChestFlag::Opened);
                activateChestView(chestId);
                openChestDecoration(*m_eventRuntimeState, openedChestRequest);
            }
        }
    }

    updateOutdoorMechanismOpenAwayDirections();
    m_pendingEventSourcePoint.reset();
}

bool OutdoorWorldRuntime::updateTimers(
    float deltaSeconds,
    const EventRuntime &eventRuntime,
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram,
    GameplayWorldMovementFrameDiagnostics *pPerformanceDiagnostics
)
{
    if (!m_eventRuntimeState || deltaSeconds <= 0.0f)
    {
        return false;
    }

    const float deltaGameMinutes = deltaSeconds * GameMinutesPerRealSecond;
    const double registrationGameMinutes = static_cast<double>(m_gameMinutes);
    advanceGameMinutesInternal(deltaGameMinutes);
    refreshAtmosphereState();

    if (!m_timerDefinitionsInitialized)
    {
        initializeTimers(localEventProgram, globalEventProgram, registrationGameMinutes);
    }

    if (m_timers.empty())
    {
        m_eventRuntimeState->timerControls.clear();
        return false;
    }

    return updateScriptedEventTimers(
        m_timers,
        static_cast<double>(m_gameMinutes),
        [this, &eventRuntime, &localEventProgram, &globalEventProgram, pPerformanceDiagnostics](
            const ScriptedEventTimerDefinition &definition)
        {
            if (pPerformanceDiagnostics != nullptr)
            {
                ++pPerformanceDiagnostics->timerEventsFired;

                if (pPerformanceDiagnostics->storedTimerEventIdCount
                    < pPerformanceDiagnostics->timerEventIds.size())
                {
                    pPerformanceDiagnostics->timerEventIds[pPerformanceDiagnostics->storedTimerEventIdCount] =
                        definition.eventId;
                    ++pPerformanceDiagnostics->storedTimerEventIdCount;
                }
            }

            GAMEPLAY_DEBUG_TRACE(
                "timer_event_fired world=outdoor event_id=" + std::to_string(definition.eventId)
                + " source_event_id=" + std::to_string(definition.sourceEventId)
                + " trigger_step=" + std::to_string(definition.triggerStep));

            const uint64_t executionBeginTickCount = pPerformanceDiagnostics != nullptr ? SDL_GetTicksNS() : 0;
            const bool executed = eventRuntime.executeEventById(
                localEventProgram,
                globalEventProgram,
                definition.eventId,
                *m_eventRuntimeState,
                m_pParty,
                this,
                std::nullopt,
                true,
                definition.scope,
                true);

            if (pPerformanceDiagnostics != nullptr)
            {
                pPerformanceDiagnostics->timerEventExecutionNanoseconds +=
                    SDL_GetTicksNS() - executionBeginTickCount;
            }

            if (executed)
            {
                const uint64_t applyBeginTickCount = pPerformanceDiagnostics != nullptr ? SDL_GetTicksNS() : 0;
                applyEventRuntimeState();

                if (pPerformanceDiagnostics != nullptr)
                {
                    pPerformanceDiagnostics->timerEventApplyNanoseconds += SDL_GetTicksNS() - applyBeginTickCount;
                }
            }

            return executed;
        },
        &m_eventRuntimeState->timerControls);
}

void OutdoorWorldRuntime::prepareTimers(
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram
)
{
    initializeTimers(
        localEventProgram,
        globalEventProgram,
        static_cast<double>(m_gameMinutes));
}

void OutdoorWorldRuntime::initializeTimers(
    const std::optional<ScriptedEventProgram> &localEventProgram,
    const std::optional<ScriptedEventProgram> &globalEventProgram,
    double registrationGameMinutes
)
{
    const std::vector<ScriptedEventTimerDefinition> definitions =
        scriptedEventTimerDefinitionsFromPrograms(localEventProgram, globalEventProgram);
    const int64_t lastVisitTime = m_pOutdoorMapDeltaData != nullptr
        ? m_pOutdoorMapDeltaData->locationTime.lastVisitTime
        : 0;
    m_timers = reconcileScriptedEventTimers(
        m_timers,
        definitions,
        registrationGameMinutes,
        lastVisitTime,
        m_resetLegacyTimersOnInitialize);
    m_timerDefinitionsInitialized = true;
    m_resetLegacyTimersOnInitialize = false;
}

bool OutdoorWorldRuntime::isChestOpened(uint32_t chestId) const
{
    return chestId < m_openedChests.size() ? m_openedChests[chestId] : false;
}

size_t OutdoorWorldRuntime::mapActorCount() const
{
    return m_mapActors.size();
}

bool OutdoorWorldRuntime::actorStandsOverWater(size_t actorIndex) const
{
    const MapActorState *pActor = mapActorState(actorIndex);
    return pActor != nullptr
        && m_pOutdoorMapData != nullptr
        && outdoorWalkerStandsOverWater(*m_pOutdoorMapData, m_outdoorLandMask,
            m_outdoorMovementController ? &*m_outdoorMovementController : nullptr, *pActor, OeNonFlyingActorRadius);
}

bool OutdoorWorldRuntime::actorRuntimeState(size_t actorIndex, GameplayRuntimeActorState &state) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr)
    {
        return false;
    }

    state.actorId = pActor->actorId;
    state.yawRadians = pActor->yawRadians;
    state.placementYawRadians = !pActor->spawnedAtRuntime && m_pOutdoorMapDeltaData != nullptr
        && actorIndex < m_pOutdoorMapDeltaData->actors.size()
        ? static_cast<float>(m_pOutdoorMapDeltaData->actors[actorIndex].initialYawUnits % 2048u) * (Pi * 2.0f / 2048.0f)
        : pActor->spawnYawRadians;
    state.animationState = ActorAiAnimationState(pActor->animation);
    state.animationTimeTicks = pActor->animationTimeTicks;
    state.hitFlash = m_actorHitFeedback.flashAmount(actorIndex);
    m_actorShields.view(actorIndex, state.shield);
    state.actionSeconds = pActor->actionSeconds;
    state.velocityX = pActor->velocityX;
    state.velocityY = pActor->velocityY;
    state.intendedSpeed = pActor->intendedSpeed;
    state.hurrying = pActor->aiState == ActorAiState::Pursuing || pActor->aiState == ActorAiState::Fleeing;
    state.castingSpell = pActor->queuedAttackAbility == MonsterAttackAbility::Spell1
        || pActor->queuedAttackAbility == MonsterAttackAbility::Spell2;
    state.secondaryAttack = pActor->queuedAttackAbility == MonsterAttackAbility::Attack2;
    state.castingSpellId = pActor->queuedAttackAbility == MonsterAttackAbility::Spell1
        ? pActor->spell1Id : pActor->spell2Id;
    state.attackImpactTriggered = pActor->attackImpactTriggered;

    if (pActor->animation == ActorAnimation::AttackMelee || pActor->animation == ActorAnimation::AttackRanged)
    {
        // As the AI applies it (attackImpactLeadSecondsForAbility).
        const ActorAttackTiming timing = mapActorAttackTiming(*pActor,
            pActor->animation == ActorAnimation::AttackMelee ? ActorModelManifest::AttackRole::Melee
            : state.castingSpell ? ActorModelManifest::AttackRole::Cast : ActorModelManifest::AttackRole::Ranged);
        state.attackImpactLeadSeconds = actorAttackImpactLeadSeconds(timing.actionSeconds, timing.impactSeconds);
    }

    state.visualScale = mapActorVisualScale(*pActor);
    state.monsterId = pActor->monsterId;
    state.npcId = pActor->npcId;
    state.mm9RudeId = pActor->mm9RudeId;
    state.mm9SourceObjectIndex = !pActor->spawnedAtRuntime
        && m_pOutdoorMapDeltaData != nullptr
        && actorIndex < m_pOutdoorMapDeltaData->actors.size()
        ? m_pOutdoorMapDeltaData->actors[actorIndex].mm9SourceObjectIndex
        : 0;
    state.preciseX = pActor->preciseX;
    state.preciseY = pActor->preciseY;
    state.preciseZ = pActor->preciseZ;
    state.radius = pActor->radius;
    state.height = pActor->height;
    state.bodyHeight = pActor->height;
    state.drawScale = pActor->drawScale;
    state.targetHeight = mapActorTargetHeight(*pActor);
    state.pHeldItems = &pActor->heldItems;
    state.isDead = pActor->isDead;
    state.isInvisible = pActor->isInvisible;
    state.dormant = pActor->dormant;
    state.hostileToParty = pActor->hostileToParty;
    state.hasDetectedParty = pActor->hasDetectedParty;
    state.combatTargetingParty = pActor->hostileToParty
        && pActor->hasDetectedParty
        && (pActor->aiState == ActorAiState::Pursuing || pActor->aiState == ActorAiState::Attacking);
    state.currentHp = pActor->currentHp;
    state.maxHp = pActor->maxHp;
    state.rulesetFacts = pActor->rulesetFacts;
    state.summonerMemberIndex = pActor->summonerMemberIndex;
    state.petKind = pActor->petKind;
    state.petOwnerPlayer = pActor->petOwnerPlayer;
    state.petResistanceBonus = pActor->petKind != SummonedPetKind::None ? pActor->petNumbers.resistanceBonus : 0;
    state.arcane = pActor->arcane;
    m_actorBehaviors.applyPresentation(actorIndex, state);

    // MM9's head look: only toward the target its AI holds (GameplayRuntimeActorState::looksAtHeldTarget).
    if (const Mm9AiProfile *pMm9Row = m_actorBehaviors.mm9LoopProfile(pActor->monsterId))
    {
        state.looksAtHeldTarget = true;
        state.headTurn = pMm9Row->headTurn;
        state.holdsPartyTarget = pActor->mm9.targetKind == ActorAiTargetKind::Party;

        if (const MapActorState *pTarget = pActor->mm9.targetKind == ActorAiTargetKind::Actor
                ? mapActorState(pActor->mm9.targetActorIndex) : nullptr)
        {
            state.holdsActorTarget = true;
            state.heldTargetX = pTarget->preciseX;
            state.heldTargetY = pTarget->preciseY;
            state.heldTargetZ = pTarget->preciseZ + 0.85f * float(pTarget->height);
        }
    }

    // A frenzy's roar and spent hold, and a charge's strike, play their clips unless a behaviour script plays one.
    const char *pModifierClip = nullptr;
    float modifierClipSeconds = 0.0f;

    if (state.scriptedClip.empty()
        && m_actorModifiers.scriptedClip(actorIndex, pActor->actorId, pModifierClip, modifierClipSeconds))
    {
        state.scriptedClip = pModifierClip;
        state.scriptedClipSeconds = modifierClipSeconds;
    }

    // A skirmisher's taunt (ActorSkirmishPhase::Taunt) plays its model's taunt clip.
    if (state.scriptedClip.empty() && pActor->skirmishPhase == ActorSkirmishPhase::Taunt
        && pActor->skirmishSeconds > 0.0f && m_pMonsterTable != nullptr)
    {
        const MonsterModifierSet *pModifiers = m_pMonsterTable->findModifiers(pActor->monsterId);

        if (pModifiers != nullptr && pModifiers->skirmisher)
        {
            state.scriptedClip = "taunt";
            state.scriptedClipSeconds = std::max(0.0f, pModifiers->skirmisher->tauntSeconds - pActor->skirmishSeconds);
        }
    }

    // A skirmisher's footwork and its backpedal, as its AI moves it (any world).
    if (m_pMonsterTable != nullptr && pActor->skirmishSeconds > 0.0f)
    {
        const MonsterModifierSet *pModifiers = m_pMonsterTable->findModifiers(pActor->monsterId);
        const ActorSkirmishPhase phase = pActor->skirmishPhase;
        // A reposition back-off (the reposition modifier) is a back-off phase too.
        state.footwork = pModifiers != nullptr && (pModifiers->skirmisher || pModifiers->reposition)
            && pActor->skirmishSeconds > 0.0f && phase != ActorSkirmishPhase::None
            && phase != ActorSkirmishPhase::Taunt;
        state.backpedalling = state.footwork
            && skirmishBackpedals(pActor->skirmishPhase, pActor->skirmishSeconds,
                pModifiers->skirmisher ? pModifiers->skirmisher->evadeSeconds : 0.0f);
    }

    // An MM9 turret noticing a target plays its Aware clip (lobber.scr).
    if (state.scriptedClip.empty() && pActor->mm9.awareSeconds > 0.0f)
    {
        state.scriptedClip = "aware";
        state.scriptedClipSeconds = std::max(0.0f, Mm9TurretAwareSeconds - pActor->mm9.awareSeconds);
    }

    // A path marker's clip (ActorMm9State::markerStop, BaseWander.inc's PlayAnim and LoopAnim) until the next walk.
    const Mm9AiPlacementRecord *pMarkerRecord = mm9PlacementRecord(actorIndex);

    if (state.scriptedClip.empty() && pActor->mm9.markerStop >= 0 && pMarkerRecord != nullptr
        && size_t(pActor->mm9.markerStop) < pMarkerRecord->pathStops.size())
    {
        const Mm9AiPathStop &stop = pMarkerRecord->pathStops[size_t(pActor->mm9.markerStop)];
        state.scriptedClip = stop.clip;
        state.scriptedClipSeconds = pActor->mm9.markerClipSeconds;
        state.scriptedClipEnd = stop.loop ? GameplayRuntimeActorState::ScriptedClipEnd::Loop
                                          : GameplayRuntimeActorState::ScriptedClipEnd::Release;
    }

    // Its MM9 routine's clip step (ActorMm9State::routine) while it holds no target, and its items put down.
    if (pMarkerRecord != nullptr && pActor->mm9.routine >= 0
        && size_t(pActor->mm9.routine) < pMarkerRecord->routines.size())
    {
        const Mm9AiRoutine &routine = pMarkerRecord->routines[size_t(pActor->mm9.routine)];
        state.heldItemsHidden = pActor->mm9.routineItemsHidden;
        const Mm9AiRoutineStep *pStep =
            pActor->mm9.routineStep < routine.steps.size() ? &routine.steps[pActor->mm9.routineStep] : nullptr;

        if (state.scriptedClip.empty() && pActor->mm9.targetKind == ActorAiTargetKind::None && pStep != nullptr
            && pStep->kind == Mm9AiRoutineStep::Kind::Clip && pActor->mm9.routineClip >= 0
            && size_t(pActor->mm9.routineClip) < pStep->clips.size()
            && state.animationState == ActorAiAnimationState::Standing)
        {
            state.scriptedClip = pStep->clips[size_t(pActor->mm9.routineClip)].clip;
            state.scriptedClipSeconds = pActor->mm9.routineSeconds;
            state.scriptedClipEnd = GameplayRuntimeActorState::ScriptedClipEnd::Loop;
        }
    }

    // Its placement's idle clip (Mm9AiPlacement::idleClip, its script's LoopAnim between walks) while it stands without
    // a target, its AI awake or not (a far actor's AI sleeps, as MM9's: it stays at its chore).
    if (state.scriptedClip.empty() && state.animationState == ActorAiAnimationState::Standing
        && pActor->mm9.targetKind == ActorAiTargetKind::None && pMarkerRecord != nullptr
        && !pMarkerRecord->settings.idleClip.empty())
    {
        state.scriptedClip = pMarkerRecord->settings.idleClip;
        state.scriptedClipSeconds = std::max(0.0f, state.animationTimeTicks) / 128.0f;
        state.scriptedClipEnd = GameplayRuntimeActorState::ScriptedClipEnd::Loop;
    }

    // An MM9 idle fidget that picked a variant other than the binding's own fidget plays that script clip
    // (actors.yml fidget_variants).
    if (state.scriptedClip.empty() && pActor->mm9.fidgetVariant > 0
        && state.animationState == ActorAiAnimationState::Bored && m_pMonsterTable != nullptr)
    {
        state.scriptedClip =
            actorFidgetRole(m_pMonsterTable->actorModels(), pActor->monsterId, pActor->mm9.fidgetVariant);
        state.scriptedClipSeconds = std::max(0.0f, state.animationTimeTicks) / 128.0f;
    }

    // A telegraphed attack plays its own wind-up clip (MonsterModifierSet::telegraphedAttack).
    const bool meleeAttack = state.animationState == ActorAiAnimationState::AttackMelee;
    const bool rangedAttack = state.animationState == ActorAiAnimationState::AttackRanged;

    if (state.scriptedClip.empty() && (meleeAttack || rangedAttack) && m_pMonsterTable != nullptr)
    {
        const MonsterModifierSet *pTelegraph = m_pMonsterTable->findModifiers(pActor->monsterId);

        if (pTelegraph != nullptr && pTelegraph->telegraphedAttack
            && (meleeAttack ? pTelegraph->telegraphedAttack->meleeSeconds
                            : pTelegraph->telegraphedAttack->rangedSeconds) > 0.0f)
        {
            state.scriptedClip = meleeAttack ? "telegraphed_melee" : "telegraphed_ranged";
            state.scriptedClipSeconds = std::max(0.0f, state.animationTimeTicks) / 128.0f;
        }
    }

    state.emissionMultiplier = m_actorModifiers.emissionMultiplier(actorIndex, pActor->actorId);
    // A cinematic's (or evt.PlayActorClip's) clip and facing, over all of the above.
    applyActorPresentation(eventRuntimeState(), actorIndex, state);

    return true;
}

bool OutdoorWorldRuntime::actorRulesView(size_t actorIndex, GameplayActorRulesView &view) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr)
    {
        return false;
    }

    view.actorId = pActor->actorId;
    view.monsterId = pActor->monsterId;
    view.preciseX = pActor->preciseX;
    view.preciseY = pActor->preciseY;
    view.preciseZ = pActor->preciseZ;
    view.radius = pActor->radius;
    view.isDead = pActor->isDead;
    view.isInvisible = pActor->isInvisible;
    view.hostileToParty = pActor->hostileToParty;
    view.hasDetectedParty = pActor->hasDetectedParty;
    view.partyAlly = outdoorActorFightsForParty(*pActor);
    view.currentHp = pActor->currentHp;
    view.maxHp = pActor->maxHp;
    view.rulesetFacts = pActor->rulesetFacts;
    return true;
}

bool OutdoorWorldRuntime::setMm9ActorCanReceiveDamage(size_t actorIndex, bool canReceiveDamage)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    actor.canReceiveDamage = canReceiveDamage;
    actor.usesMm9ActorRules = actor.usesMm9ActorRules || !canReceiveDamage;

    // The placement's record too, so an old save's refresh of the static fields keeps it.
    if (!actor.spawnedAtRuntime && m_pOutdoorMapDeltaData != nullptr
        && actorIndex < m_pOutdoorMapDeltaData->actors.size())
    {
        m_pOutdoorMapDeltaData->actors[actorIndex].mm9CanReceiveDamage = canReceiveDamage;
    }

    return true;
}

bool OutdoorWorldRuntime::setMapActorPosition(size_t actorIndex, float x, float y, float z)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    actor.preciseX = x;
    actor.preciseY = y;
    actor.preciseZ = z;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.movementStateInitialized = false;
    resetCrowdSteeringState(actor);
    syncOutdoorActorIntegerPosition(actor);
    groundMm9ActorPlacement(actor);
    actor.homePreciseX = actor.preciseX;
    actor.homePreciseY = actor.preciseY;
    actor.homePreciseZ = actor.preciseZ;
    actor.homeX = actor.x;
    actor.homeY = actor.y;
    actor.homeZ = actor.z;

    MapDeltaData *pDeltaData = mapDeltaData();
    if (pDeltaData != nullptr && actorIndex < pDeltaData->actors.size())
    {
        MapDeltaActor &deltaActor = pDeltaData->actors[actorIndex];
        deltaActor.x = actor.x;
        deltaActor.y = actor.y;
        deltaActor.z = actor.z;
    }

    return true;
}

bool OutdoorWorldRuntime::isMapActorHostile(size_t actorIndex) const
{
    const MapActorState *pActor = mapActorState(actorIndex);
    return pActor != nullptr && pActor->hostileToParty;
}

bool OutdoorWorldRuntime::isMapActorDead(size_t actorIndex) const
{
    const MapActorState *pActor = mapActorState(actorIndex);
    return pActor != nullptr && (pActor->isDead || pActor->currentHp <= 0);
}

bool OutdoorWorldRuntime::mapActorHp(size_t actorIndex, int &hp, int &maxHp) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr)
    {
        return false;
    }

    hp = pActor->currentHp;
    maxHp = pActor->maxHp;
    return true;
}

bool OutdoorWorldRuntime::isMapActorWithinPartyDistance(size_t actorIndex, float distance) const
{
    const MapActorState *pActor = mapActorState(actorIndex);
    if (pActor == nullptr || distance < 0.0f)
    {
        return false;
    }

    const float dx = pActor->preciseX - partyX();
    const float dy = pActor->preciseY - partyY();
    const float dz = pActor->preciseZ - partyFootZ();
    return dx * dx + dy * dy + dz * dz <= distance * distance;
}

void OutdoorWorldRuntime::applyMm9BarrelVisual(
    const MapMm9BarrelSource &source,
    const MapDeltaMm9BarrelState &state)
{
    EventRuntimeState *pRuntimeState = eventRuntimeState();
    const size_t textureIndex = mm9BarrelLiquidTextureIndex(state);
    if (pRuntimeState == nullptr || textureIndex >= source.liquidTextureAliases.size())
    {
        return;
    }
    const std::string &textureAlias = source.liquidTextureAliases[textureIndex];
    for (uint32_t faceIndex : source.liquidFaces)
    {
        const uint32_t key = EventRuntime::outdoorModelFacetTextureOverrideKey(source.bmodelIndex, faceIndex);
        pRuntimeState->outdoorModelFacetTextureOverrides[key] = textureAlias;
    }
    ++pRuntimeState->outdoorSurfaceRevision;
}

void OutdoorWorldRuntime::initializeMm9Barrels()
{
    MapDeltaData *pMapDeltaData = mapDeltaData();
    if (pMapDeltaData == nullptr)
    {
        return;
    }
    for (const MapMm9BarrelSource &source : m_itemSourceData.mm9Barrels)
    {
        std::mt19937 rng(mm9BarrelSeed(m_sessionChestSeed, source.sourceId));
        MapDeltaMm9BarrelState &state = ensureMm9BarrelState(
            pMapDeltaData->mm9Barrels,
            source.sourceObjectIndex,
            rng);
        applyMm9BarrelVisual(source, state);
    }
}

bool OutdoorWorldRuntime::useMm9Barrel(const std::string &sourceId)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.mm9Barrels.begin(),
        m_itemSourceData.mm9Barrels.end(),
        [&sourceId](const MapMm9BarrelSource &source)
        {
            return source.sourceId == sourceId;
        });
    MapDeltaData *pMapDeltaData = mapDeltaData();
    if (sourceIt == m_itemSourceData.mm9Barrels.end()
        || pMapDeltaData == nullptr
        || m_pParty == nullptr
        || m_pItemTable == nullptr)
    {
        return false;
    }
    std::mt19937 stateRng(mm9BarrelSeed(m_sessionChestSeed, sourceId));
    MapDeltaMm9BarrelState &state = ensureMm9BarrelState(
        pMapDeltaData->mm9Barrels,
        sourceIt->sourceObjectIndex,
        stateRng);
    std::mt19937 useRng(mm9BarrelSeed(m_sessionChestSeed, sourceId) ^ 0x555345u);
    const Mm9BarrelResult result = OpenYAMM::Game::useMm9Barrel(state, *m_pParty, *m_pItemTable, useRng);
    applyMm9BarrelVisual(*sourceIt, state);
    EventRuntimeState *pRuntimeState = eventRuntimeState();
    if (pRuntimeState != nullptr)
    {
        if (!result.statusMessage.empty())
        {
            pRuntimeState->statusMessages.push_back(result.statusMessage);
        }
        if (!result.soundName.empty())
        {
            EventRuntimeState::PendingSound sound = {};
            sound.soundScope = SoundScope::World;
            sound.soundName = result.soundName;
            pRuntimeState->pendingSounds.push_back(std::move(sound));
        }
    }
    return result.handled;
}

bool OutdoorWorldRuntime::useMm9BarrelEvent(uint16_t eventId)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.mm9Barrels.begin(),
        m_itemSourceData.mm9Barrels.end(),
        [eventId](const MapMm9BarrelSource &source)
        {
            return source.interactionEventId == eventId;
        });
    return sourceIt != m_itemSourceData.mm9Barrels.end() && useMm9Barrel(sourceIt->sourceId);
}

bool OutdoorWorldRuntime::searchLootProp(const std::string &sourceId)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.searchableLootProps.begin(),
        m_itemSourceData.searchableLootProps.end(),
        [&sourceId](const MapSearchableLootPropSource &source)
        {
            return source.sourceId == sourceId;
        });
    if (sourceIt == m_itemSourceData.searchableLootProps.end()
        || m_pItemTable == nullptr
        || m_pStandardItemEnchantTable == nullptr
        || m_pSpecialItemEnchantTable == nullptr
        || m_pParty == nullptr)
    {
        return false;
    }

    std::mt19937 rng(searchableLootPropSeed(m_sessionChestSeed, sourceId));
    const SearchableLootPropResult result = OpenYAMM::Game::searchLootProp(
        *sourceIt,
        m_searchableLootPropState,
        *m_pItemTable,
        *m_pStandardItemEnchantTable,
        *m_pSpecialItemEnchantTable,
        *m_pParty,
        m_map.worldId,
        rng);
    return result.handled;
}

bool OutdoorWorldRuntime::spawnLootContainer(const std::string &sourceId)
{
    if (m_pItemTable == nullptr || m_pObjectTable == nullptr)
    {
        return false;
    }

    const auto sourceIt = std::find_if(
        m_itemSourceData.spawnedLootContainers.begin(),
        m_itemSourceData.spawnedLootContainers.end(),
        [&sourceId](const MapSpawnedLootContainerSource &source)
        {
            return source.sourceId == sourceId;
        });
    if (sourceIt == m_itemSourceData.spawnedLootContainers.end()
        || std::any_of(
            m_worldItems.begin(),
            m_worldItems.end(),
            [&sourceId](const WorldItemState &item)
            {
                return item.semanticSourceId == sourceId;
            }))
    {
        return false;
    }

    size_t bagObjectDescriptionId = m_pObjectTable->entries().size();
    for (size_t objectIndex = 0; objectIndex < m_pObjectTable->entries().size(); ++objectIndex)
    {
        if (toLowerCopy(m_pObjectTable->entries()[objectIndex].internalName) == "mm9 treasure bag")
        {
            bagObjectDescriptionId = objectIndex;
            break;
        }
    }
    if (bagObjectDescriptionId >= m_pObjectTable->entries().size()
        || bagObjectDescriptionId > std::numeric_limits<uint16_t>::max())
    {
        return false;
    }

    const uint32_t containerId = static_cast<uint32_t>(m_chests.size());
    const MapLootContainerSource container = materializeSpawnedLootContainerSource(*sourceIt, containerId);
    m_chests.push_back(buildLootContainerChest(
        container,
        m_mapTreasureLevel,
        m_mapId,
        m_sessionChestSeed,
        m_pItemTable,
        m_pChestTable));

    const ObjectEntry &bagObject = m_pObjectTable->entries()[bagObjectDescriptionId];
    WorldItemState worldItem = {};
    worldItem.worldItemId = m_nextWorldItemId++;
    worldItem.objectDescriptionId = static_cast<uint16_t>(bagObjectDescriptionId);
    worldItem.objectSpriteId = static_cast<uint16_t>(bagObject.objectId);
    worldItem.objectSpriteFrameIndex = bagObject.spriteId;
    worldItem.objectFlags = bagObject.flags;
    worldItem.radius = static_cast<uint16_t>(std::max<int16_t>(1, bagObject.radius));
    worldItem.height = static_cast<uint16_t>(std::max<int16_t>(1, bagObject.height));
    worldItem.objectName = sourceIt->sourceName;
    worldItem.objectSpriteName = bagObject.spriteName;
    worldItem.x = static_cast<float>(sourceIt->position.x);
    worldItem.y = static_cast<float>(sourceIt->position.y);
    worldItem.z = static_cast<float>(sourceIt->position.z);
    worldItem.initialX = worldItem.x;
    worldItem.initialY = worldItem.y;
    worldItem.initialZ = worldItem.z;
    worldItem.semanticSourceId = sourceIt->sourceId;
    worldItem.semanticLootContainerId = containerId;
    worldItem.semanticLootContainer = true;
    groundMm9WorldItemPlacement(worldItem);
    m_worldItems.push_back(std::move(worldItem));

    const uint32_t eventId = 30000u + sourceIt->sourceObjectIndex;
    setFacetBit(eventId, faceAttributeBit(FaceAttribute::Invisible), true);
    setFacetBit(eventId, faceAttributeBit(FaceAttribute::Untouchable), true);
    return true;
}

bool OutdoorWorldRuntime::consumeWorldItem(const std::string &sourceId)
{
    const auto sourceIt = std::find_if(
        m_worldItems.begin(),
        m_worldItems.end(),
        [&sourceId](const WorldItemState &worldItem)
        {
            return worldItem.semanticPlacedPickup && worldItem.semanticSourceId == sourceId;
        });
    if (sourceIt == m_worldItems.end())
    {
        return false;
    }

    m_worldItems.erase(sourceIt);
    return true;
}

bool OutdoorWorldRuntime::setPersistentItemMechanismState(
    const std::string &sourceId,
    bool visible,
    bool solid)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.persistentItemMechanisms.begin(),
        m_itemSourceData.persistentItemMechanisms.end(),
        [&sourceId](const MapPersistentItemMechanismSource &source)
        {
            return source.sourceId == sourceId;
        });
    if (sourceIt == m_itemSourceData.persistentItemMechanisms.end())
    {
        return false;
    }

    const uint32_t eventId = 30000u + sourceIt->sourceObjectIndex;
    const bool visibilityMatched = setFacetBit(
        eventId,
        faceAttributeBit(FaceAttribute::Invisible),
        !visible);
    const bool solidityMatched = setFacetBit(
        eventId,
        faceAttributeBit(FaceAttribute::Untouchable),
        !solid);
    return visibilityMatched || solidityMatched;
}

bool OutdoorWorldRuntime::setPersistentItemMechanismVariant(
    const std::string &sourceId,
    uint32_t variantIndex)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.persistentItemMechanisms.begin(),
        m_itemSourceData.persistentItemMechanisms.end(),
        [&sourceId](const MapPersistentItemMechanismSource &source)
        {
            return source.sourceId == sourceId;
        });
    if (sourceIt == m_itemSourceData.persistentItemMechanisms.end()
        || variantIndex > sourceIt->modelVariants.size())
    {
        return false;
    }

    bool matchedAny = false;
    for (uint32_t candidateIndex = 0; candidateIndex <= sourceIt->modelVariants.size(); ++candidateIndex)
    {
        const uint32_t cogNumber = candidateIndex == 0
            ? 30000u + sourceIt->sourceObjectIndex
            : 60000u + sourceIt->sourceObjectIndex + candidateIndex - 1u;
        const bool selected = candidateIndex == variantIndex;
        matchedAny = setFacetBit(cogNumber, faceAttributeBit(FaceAttribute::Invisible), !selected) || matchedAny;
        matchedAny = setFacetBit(cogNumber, faceAttributeBit(FaceAttribute::Untouchable), !selected) || matchedAny;
    }
    return matchedAny;
}

bool OutdoorWorldRuntime::tryStealFromActor(size_t actorIndex, uint32_t successRoll, uint32_t caughtRoll)
{
    // A guest's copy of the map gives nothing: what a monster carries is the host's world's, and no command asks
    // the host for a theft yet.
    if (m_replica || actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr || m_pParty == nullptr)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.isInvisible)
    {
        return false;
    }

    Character *pMember = m_pParty->activeMember();

    if (pMember == nullptr)
    {
        return false;
    }

    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr)
    {
        return false;
    }

    if (!ensureMapActorCorpseView(actorIndex))
    {
        return false;
    }

    GameplayCorpseViewState &corpse = *m_mapActorCorpseViews[actorIndex];
    const float deltaX = partyX() - actor.preciseX;
    const float deltaY = partyY() - actor.preciseY;
    const float deltaZ = partyFootZ() - actor.preciseZ;
    const bool reputationSensitiveTarget =
        actor.group == 38
        || actor.group == 55
        || pStats->hasKind(MonsterKind::Peasant);

    StealingAttemptInput input = {};
    input.targetKind = StealingTargetKind::Monster;
    input.monsterLevel = static_cast<int>(pStats->level);
    input.distanceSquared = static_cast<int>(deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ);
    input.hasLoot = !corpse.items.empty();
    input.reputationSensitiveTarget = reputationSensitiveTarget;
    input.successRoll = successRoll;
    input.caughtRoll = caughtRoll;
    const StealingAttemptResult stealResult = resolveStealingAttempt(*pMember, input);

    applyStealingAttemptResult(*this, m_pParty, stealResult);

    if (!stealResult.handled)
    {
        if (m_pInteractionView != nullptr)
        {
            m_pInteractionView->setStatusBarEvent(Engine::tr("You need Stealing skill."));
        }

        return true;
    }

    if (stealResult.outcome != StealingOutcomeKind::Success)
    {
        if (m_pInteractionView != nullptr)
        {
            const std::string statusText = stealResult.outcome == StealingOutcomeKind::TooFar
                ? Engine::tr("Too far away.")
                : stealResult.outcome == StealingOutcomeKind::NothingToSteal
                    ? Engine::tr("Nothing to steal.")
                    : stealResult.caught
                        ? Engine::tr("Caught stealing!")
                        : Engine::tr("Failed to steal.");
            m_pInteractionView->setStatusBarEvent(statusText);
        }

        return true;
    }

    if (corpse.items.empty())
    {
        return true;
    }

    GameplayChestItemState stolenItem = corpse.items.front();

    if (stolenItem.isGold)
    {
        // Stolen gold is not shared with followers.
        const int stolenGold = static_cast<int>(stolenItem.goldAmount);
        m_pParty->addGold(stolenGold);
        corpse.items.erase(corpse.items.begin());

        if (m_pInteractionView != nullptr)
        {
            m_pInteractionView->setStatusBarEvent(
                Engine::tr("You found {gold} gold!", {{"gold", std::max(0, stolenGold)}}));
        }

        return true;
    }

    InventoryItem inventoryItem = stolenItem.item;
    inventoryItem.stolen = true;

    if (inventoryItem.objectDescriptionId == 0)
    {
        inventoryItem.objectDescriptionId = stolenItem.itemId;
    }

    if (inventoryItem.quantity == 0)
    {
        inventoryItem.quantity = stolenItem.quantity;
    }

    if (inventoryItem.width == 0)
    {
        inventoryItem.width = stolenItem.width;
    }

    if (inventoryItem.height == 0)
    {
        inventoryItem.height = stolenItem.height;
    }

    if (!m_pParty->tryGrantInventoryItemStartingAt(m_pParty->activeMemberIndex(), inventoryItem))
    {
        if (m_pInteractionView != nullptr)
        {
            m_pInteractionView->setStatusBarEvent(Engine::tr("Pack is Full!"));
        }

        return true;
    }

    corpse.items.erase(corpse.items.begin());

    if (m_pInteractionView != nullptr)
    {
        const ItemDefinition *pDefinition =
            m_pItemTable != nullptr ? m_pItemTable->get(inventoryItem.objectDescriptionId) : nullptr;
        const std::string itemName =
            pDefinition != nullptr ? ItemRuntime::foundItemName(*pDefinition) : Engine::tr("item");
        m_pInteractionView->setStatusBarEvent(Engine::tr("You found an item ({item})!", {{"item", itemName}}));
    }

    return true;
}

bool OutdoorWorldRuntime::actorInspectState(
    size_t actorIndex,
    uint32_t animationTicks,
    GameplayActorInspectState &state) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr)
    {
        return false;
    }

    state = {};
    state.displayName = pActor->displayName;
    state.uniqueActorIndex = pActor->actorId;
    state.monsterId = pActor->monsterId;
    state.rulesetFacts = pActor->rulesetFacts;
    const MonsterEntry *pMonsterEntry = m_pMonsterTable != nullptr
        ? resolveMonsterEntry(*m_pMonsterTable, pActor->monsterId, m_pMonsterTable->findStatsById(pActor->monsterId))
        : nullptr;
    state.previewYOffset = pMonsterEntry != nullptr ? pMonsterEntry->inspectYOffset : 0;
    state.currentHp = pActor->currentHp;
    state.maxHp = pActor->maxHp;
    state.armorClass = effectiveMapActorArmorClass(actorIndex);
    state.attack1Damage.diceRolls = pActor->attack1DamageDiceRolls;
    state.attack1Damage.diceSides = pActor->attack1DamageDiceSides;
    state.attack1Damage.bonus = pActor->attack1DamageBonus;
    state.attack2Damage.diceRolls =
        pActor->copyAttack1DamageToAttack2 ? pActor->attack1DamageDiceRolls : pActor->attack2DamageDiceRolls;
    state.attack2Damage.diceSides =
        pActor->copyAttack1DamageToAttack2 ? pActor->attack1DamageDiceSides : pActor->attack2DamageDiceSides;
    state.attack2Damage.bonus = pActor->attack2DamageBonus;
    state.attack2Chance = pActor->generatedAttack2Chance;
    state.spell1SkillLevel = pActor->spell1SkillLevel;
    state.spell1SkillMastery = pActor->spell1SkillMastery;
    state.spell2SkillLevel = pActor->spell2SkillLevel;
    state.spell2SkillMastery = pActor->spell2SkillMastery;

    if (m_pMonsterTable != nullptr)
    {
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(pActor->monsterId);

        if (pStats != nullptr)
        {
            state.attack2Chance = state.attack2Chance > 0 ? state.attack2Chance : pStats->attack2Chance;
            state.hasSpell1 = pStats->hasSpell1 || pActor->spell1Id != 0;
            state.hasSpell2 = pStats->hasSpell2 || pActor->spell2Id != 0;
            state.spell1Name = pStats->spell1Name;
            state.spell2Name = pStats->spell2Name;

            if (state.attack1Damage.diceRolls <= 0 || state.attack1Damage.diceSides <= 0)
            {
                state.attack1Damage = pStats->attack1Damage;
            }

            if (state.attack2Damage.diceRolls <= 0 || state.attack2Damage.diceSides <= 0)
            {
                state.attack2Damage = pStats->attack2Damage;
            }

            if (pActor->spell1Id != 0 && !pStats->hasSpell1 && m_pSpellTable != nullptr)
            {
                if (const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(pActor->spell1Id)))
                {
                    state.spell1Name = pSpellEntry->name;
                }
            }

            if (pActor->spell2Id != 0 && !pStats->hasSpell2 && m_pSpellTable != nullptr)
            {
                if (const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(pActor->spell2Id)))
                {
                    state.spell2Name = pSpellEntry->name;
                }
            }
        }
    }

    state.isDead = pActor->isDead;
    state.slowRemainingSeconds = pActor->slowRemainingSeconds;
    state.stunRemainingSeconds = pActor->stunRemainingSeconds;
    state.paralyzeRemainingSeconds = pActor->paralyzeRemainingSeconds;
    state.fearRemainingSeconds = pActor->fearRemainingSeconds;
    state.shrinkRemainingSeconds = pActor->shrinkRemainingSeconds;
    state.darkGraspRemainingSeconds = pActor->darkGraspRemainingSeconds;
    state.silenceRemainingSeconds = pActor->silenceRemainingSeconds;
    state.moveSlowRemainingSeconds = pActor->moveSlowRemainingSeconds;
    state.demoralizeRemainingSeconds = pActor->demoralizeRemainingSeconds;
    state.controlRemainingSeconds = pActor->controlRemainingSeconds;
    state.dayOfProtectionRemainingSeconds = pActor->dayOfProtectionRemainingSeconds;
    state.hourOfPowerRemainingSeconds = pActor->hourOfPowerRemainingSeconds;
    state.painReflectionRemainingSeconds = pActor->painReflectionRemainingSeconds;
    state.hammerhandsRemainingSeconds = pActor->hammerhandsRemainingSeconds;
    state.hasteRemainingSeconds = pActor->hasteRemainingSeconds;
    state.shieldRemainingSeconds = pActor->shieldRemainingSeconds;
    state.stoneskinRemainingSeconds = pActor->stoneskinRemainingSeconds;
    state.blessRemainingSeconds = pActor->blessRemainingSeconds;
    state.fateRemainingSeconds = pActor->fateRemainingSeconds;
    state.heroismRemainingSeconds = pActor->heroismRemainingSeconds;
    state.arcane = pActor->arcane;

    if (pActor->aiState == ActorAiState::Attacking && m_pMonsterTable != nullptr)
    {
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(pActor->monsterId);
        std::string pendingSpellName;

        if (pStats != nullptr && pActor->queuedAttackAbility == MonsterAttackAbility::Spell1)
        {
            pendingSpellName = pStats->spell1Name;
        }
        else if (pStats != nullptr && pActor->queuedAttackAbility == MonsterAttackAbility::Spell2)
        {
            pendingSpellName = pStats->spell2Name;
        }

        if (outdoorMonsterSelfBuffSpellName(pendingSpellName))
        {
            state.pendingSelfBuffName = pendingSpellName;
        }
    }

    switch (pActor->controlMode)
    {
        case ActorControlMode::Charm:
            state.controlMode = GameplayActorControlMode::Charm;
            break;
        case ActorControlMode::Berserk:
            state.controlMode = GameplayActorControlMode::Berserk;
            break;
        case ActorControlMode::Enslaved:
            state.controlMode = GameplayActorControlMode::Enslaved;
            break;
        case ActorControlMode::ControlUndead:
            state.controlMode = GameplayActorControlMode::ControlUndead;
            break;
        case ActorControlMode::Reanimated:
            state.controlMode = GameplayActorControlMode::Reanimated;
            break;
        case ActorControlMode::None:
            state.controlMode = GameplayActorControlMode::None;
            break;
    }

    if (m_pActorSpriteFrameTable == nullptr || pMonsterEntry == nullptr || animationTicks == 0)
    {
        return true;
    }

    m_actorInspectPreviewAnimation.advance(
        pActor->monsterId, pActor->aiState == ActorAiState::Wandering, *pMonsterEntry,
        pActor->actionSpriteFrameIndices, pActor->spriteFrameIndex, *m_pActorSpriteFrameTable, animationTicks);

    const uint16_t spriteFrameIndex =
        actorInspectPreviewSpriteFrameIndex(*pActor,
            static_cast<ActorAnimation>(m_actorInspectPreviewAnimation.animation));

    if (spriteFrameIndex == 0)
    {
        return true;
    }

    const SpriteFrameEntry *pFrame = m_pActorSpriteFrameTable->getFrame(spriteFrameIndex, 0);
    if (pFrame != nullptr)
    {
        pFrame = m_pActorSpriteFrameTable->getFrame(
            spriteFrameIndex, m_actorInspectPreviewAnimation.frameTimeTicks(*pFrame));
    }

    if (pFrame == nullptr)
    {
        pFrame = m_pActorSpriteFrameTable->getFrame(spriteFrameIndex, 0);
    }

    if (pFrame == nullptr)
    {
        return true;
    }

    static constexpr int PreviewFacingOctant = 0;
    const ResolvedSpriteTexture resolvedTexture = SpriteFrameTable::resolveTexture(*pFrame, PreviewFacingOctant);
    state.previewTextureName = resolvedTexture.textureName;
    state.previewPaletteId = pFrame->paletteId;
    return true;
}

std::optional<GameplayCombatActorInfo> OutdoorWorldRuntime::combatActorInfoById(uint32_t actorId) const
{
    if (m_pMonsterTable == nullptr)
    {
        return std::nullopt;
    }

    for (const MapActorState &actor : m_mapActors)
    {
        if (actor.actorId != actorId)
        {
            continue;
        }

        GameplayCombatActorInfo info = {};
        info.actorId = actor.actorId;
        info.monsterId = actor.monsterId;
        info.currentHp = actor.currentHp;
        info.maxHp = actor.maxHp;
        info.displayName = actor.displayName;
        info.damageDebuffed = actor.shrinkRemainingSeconds > 0.0f || actor.darkGraspRemainingSeconds > 0.0f
            || actor.demoralizeRemainingSeconds > 0.0f;
        if (m_pGameplayActorService != nullptr)
        {
            info.attackBonus = m_pGameplayActorService->effectiveAttackHitBonus(
                buildGameplayActorSpellEffectState(actor));
        }

        if (const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId))
        {
            const MonsterEntry *pMonsterEntry = resolveMonsterEntry(*m_pMonsterTable, actor.monsterId, pStats);
            const GameplayMonsterBolsterResult bolster =
                gameRulesFor(m_pParty).monsters.resolveMonster(
                    GameplayBolsterRuntimeContext{
                        .pMap = &m_map,
                        .pMonsterTable = m_pMonsterTable,
                        .pBolsterMapTable = m_pMergedBolsterMapTable,
                        .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
                        .pParty = m_pParty,
                        .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
                        .playerCount = healthPlayerCountFor(actor),
                        .pExistingFacts = &actor.rulesetFacts,
                    },
                    *pStats,
                    pMonsterEntry);
            info.monsterLevel = actor.rulesetFacts.level > 0 ? actor.rulesetFacts.level : pStats->level;
            info.rulesetFacts = actor.rulesetFacts;
            info.attackPreferences = pStats->attackPreferences;
            info.bolsterAffectsPlayerArmorClass = bolster.statsEnabled;
            info.specialAttackKind = bolster.specialAttackKind.value_or(pStats->specialAttackKind);
            info.specialAttackLevel = pStats->specialAttackLevel;
            applyHitConditionModifiers(m_pMonsterTable->findModifiers(actor.monsterId),
                bolster.generatedSpell1Id != 0, bolster.generatedSpell2Id != 0, info);
        }

        return info;
    }

    return std::nullopt;
}

bool OutdoorWorldRuntime::applyReflectedDamageToActor(
    uint32_t actorId,
    int damage,
    CombatDamageType damageType,
    uint32_t sourcePartyMemberIndex)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(
            ReplicaWorldCalls::reflectedDamage(actorId, damage, damageType, sourcePartyMemberIndex));
    }

    (void)sourcePartyMemberIndex;

    if (damage <= 0)
    {
        return false;
    }

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];

        if (actor.actorId != actorId)
        {
            continue;
        }

        if (isActorUnavailableForCombat(actor))
        {
            return false;
        }

        if (actor.usesMm9ActorRules && !actor.canReceiveDamage)
        {
            return true;
        }

        int appliedDamage = damage;
        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

        if (pStats != nullptr)
        {
            std::mt19937 rng(
                actor.actorId
                ^ static_cast<uint32_t>(std::max(0, damage)) * 2246822519u
                ^ static_cast<uint32_t>(damageType) * 3266489917u);
            appliedDamage = resolveDamageToMonster(
                gameRulesFor(m_pParty).combat,
                damage,
                damageType,
                monsterResistanceForDamageType(*pStats, damageType),
                monsterHourOfPowerResistanceBonus(actor),
                rng,
                actor.rulesetFacts);
        }

        appliedDamage = applyActorShieldHit(
            actorIndex, appliedDamage, ShieldAttackTier::Spell, partyX(), partyY(), partyEyeZ()).bodyDamage;
        const int previousHp = actor.currentHp;
        actor.currentHp = std::max(0, actor.currentHp - appliedDamage);
        noteMm9ActorHit(actorIndex, ActorAiTargetKind::Party, static_cast<size_t>(-1), previousHp - actor.currentHp);
        faceMapActorReaction(actor, partyX() - actor.preciseX, partyY() - actor.preciseY);

        if (actor.currentHp <= 0)
        {
            actor.killedByParty = true;
            beginOutdoorActorDeath(actorIndex);
            const bx::Vec3 knockback = actorKnockbackVelocity(
                actor,
                partyX(),
                partyY(),
                partyFootZ(),
                appliedDamage,
                actor.maxHp);
            actor.velocityX = knockback.x;
            actor.velocityY = knockback.y;
            actor.velocityZ = knockback.z;

            if (pStats != nullptr)
            {
                applyMonsterKillReputationPenalty(*this, pStats, actor.group);

                if (m_pParty != nullptr)
                {
                    grantKillExperienceToPlayers(killReward(actor, *pStats));
                    rewardRulesetMapProgress();
                }

                pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_death");
            }
        }
        else
        {
            if (appliedDamage > 0)
            {
                beginMapActorHitReaction(actorIndex);
            }

        }

        return actor.currentHp != previousHp;
    }

    return false;
}

const OutdoorWorldRuntime::MapActorState *OutdoorWorldRuntime::mapActorState(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return nullptr;
    }

    return &m_mapActors[actorIndex];
}

float OutdoorWorldRuntime::mapActorVisualScale(const MapActorState &actor) const
{
    return (actor.shrinkRemainingSeconds > 0 ? std::clamp(actor.shrinkDamageMultiplier, 0.25f, 1.0f) : 1.0f)
        * gameRulesFor(m_pParty).monsters.actorDrawScale(actor.rulesetFacts, false);
}

float OutdoorWorldRuntime::mapActorTargetHeight(const MapActorState &actor) const
{
    if (m_pMonsterTable == nullptr)
    {
        return GameMechanics::actorTargetHeight(actor.height);
    }
    return actorTargetHeight(*m_pMonsterTable, m_pActorSpriteFrameTable, actor.monsterId, actor.height, actor.height,
        actor.drawScale, mapActorVisualScale(actor));
}

std::optional<GameplayPartyAttackActorFacts> OutdoorWorldRuntime::partyAttackActorFacts(
    size_t actorIndex,
    bool visibleForFallback) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr)
    {
        return std::nullopt;
    }

    const std::optional<float> aimHeight = partyShotAimHeight(actorIndex);
    return GameplayPartyAttackActorFacts{
        .actorIndex = actorIndex,
        .monsterId = pActor->monsterId,
        .displayName = pActor->displayName,
        .position =
            GameplayWorldPoint{
                .x = pActor->preciseX,
                .y = pActor->preciseY,
                .z = pActor->preciseZ,
            },
        .radius = pActor->radius,
        .height = pActor->height,
        .targetHeight = aimHeight.value_or(mapActorTargetHeight(*pActor)),
        .currentHp = pActor->currentHp,
        .maxHp = pActor->maxHp,
        .effectiveArmorClass = effectiveMapActorArmorClass(actorIndex),
        .hourOfPowerPower = monsterHourOfPowerResistanceBonus(*pActor),
        .rulesetFacts = pActor->rulesetFacts,
        .isDead = pActor->isDead,
        .isInvisible = pActor->isInvisible,
        .hostileToParty = pActor->hostileToParty,
        .visibleForFallback = visibleForFallback,
        .lineOfSightToParty = aimHeight.has_value(),
        .protectedFromExecution = pActor->uniqueNameId != 0 || pActor->npcId != 0 || pActor->mm9Guard
            || pActor->mm9Civilian || !pActor->canReceiveDamage || pActor->specialItemId != 0
            || pActor->questTarget || isMMergeGuardGroup(pActor->group)
            || m_actorBehaviors.scripted(actorIndex, pActor->monsterId),
    };
}

bool OutdoorWorldRuntime::partyAttackActorHasLineOfSight(size_t actorIndex) const
{
    return partyShotAimHeight(actorIndex).has_value();
}

std::optional<float> OutdoorWorldRuntime::partyShotAimHeight(size_t actorIndex) const
{
    const MapActorState *pActor = mapActorState(actorIndex);

    if (pActor == nullptr || m_pPartyRuntime == nullptr || pActor->isDead || pActor->isInvisible)
    {
        return std::nullopt;
    }

    // From where the acting party stands (another player's, when the host's game shoots for it).
    const bx::Vec3 source = {
        partyX(),
        partyY(),
        partyFootZ() + m_partyCollisionHeight / 3.0f,
    };

    return GameMechanics::clearPartyShotAimHeight(
        mapActorTargetHeight(*pActor),
        pActor->height,
        [this, &source, pActor](float aimHeight)
        {
            return hasClearOutdoorLineOfSight(
                source, bx::Vec3{pActor->preciseX, pActor->preciseY, pActor->preciseZ + aimHeight});
        });
}

std::vector<GameplayPartyAttackActorFacts> OutdoorWorldRuntime::collectPartyAttackFallbackActors(
    const GameplayPartyAttackFallbackQuery &query) const
{
    std::vector<GameplayPartyAttackActorFacts> actors;
    float viewProjectionMatrix[16] = {};
    bx::mtxMul(viewProjectionMatrix, query.viewMatrix.data(), query.projectionMatrix.data());

    for (size_t actorIndex = 0; actorIndex < mapActorCount(); ++actorIndex)
    {
        const MapActorState *pActor = mapActorState(actorIndex);

        if (pActor == nullptr)
        {
            continue;
        }

        // Only an actor on screen can be the fallback target; its facts test the line to it.
        if (!GameMechanics::actorBoxInViewport(
                viewProjectionMatrix,
                pActor->preciseX,
                pActor->preciseY,
                pActor->preciseZ,
                float(pActor->radius),
                float(pActor->height)))
        {
            continue;
        }

        std::optional<GameplayPartyAttackActorFacts> facts = partyAttackActorFacts(actorIndex, true);

        if (facts)
        {
            facts->visibleForFallback = facts->lineOfSightToParty;
            actors.push_back(*facts);
        }
    }

    return actors;
}

std::optional<GameplayWorldPoint> OutdoorWorldRuntime::partyAttackActorContactPoint(
    size_t actorIndex,
    const GameplayPartyAttackFallbackQuery &query) const
{
    if (m_pInteractionView == nullptr)
    {
        return std::nullopt;
    }

    return OutdoorInteractionController::resolvePartyAttackActorContactPoint(
        *m_pInteractionView,
        actorIndex,
        query);
}

std::optional<OutdoorWorldRuntime::ActorDecisionDebugInfo> OutdoorWorldRuntime::debugActorDecisionInfo(
    size_t actorIndex,
    float partyX,
    float partyY,
    float partyZ
) const
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return std::nullopt;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr)
    {
        return std::nullopt;
    }

    ActorDecisionDebugInfo info = {};
    info.actorIndex = actorIndex;
    info.monsterId = actor.monsterId;
    info.hostilityType = actor.hostilityType;
    info.hostileToParty = actor.hostileToParty && !outdoorActorIsPartyControlled(actor.controlMode);
    info.hasDetectedParty = actor.hasDetectedParty;
    info.aiState = actor.aiState;
    info.animation = actor.animation;
    info.idleDecisionSeconds = actor.idleDecisionSeconds;
    info.actionSeconds = actor.actionSeconds;
    info.attackCooldownSeconds = actor.attackCooldownSeconds;
    info.idleDecisionCount = actor.idleDecisionCount;
    info.pursueDecisionCount = actor.pursueDecisionCount;
    info.attackDecisionCount = actor.attackDecisionCount;
    info.monsterAiType = static_cast<int>(pStats->aiType);
    info.movementAllowed = pStats->movementType != MonsterTable::MonsterMovementType::Stationary;

    const GameplayActorTargetPolicyState actorTargetPolicyState = buildGameplayActorTargetPolicyState(actor);
    const float partySenseRange =
        m_pGameplayActorService != nullptr
        ? m_pGameplayActorService->partyEngagementRange(actorTargetPolicyState)
        : 0.0f;
    const float deltaPartyX = partyX - actor.preciseX;
    const float deltaPartyY = partyY - actor.preciseY;
    const float distanceToParty = length2d(deltaPartyX, deltaPartyY);
    const auto hasClearOutdoorLineOfSight =
        [this](size_t, size_t, const bx::Vec3 &start, const bx::Vec3 &end) -> bool
    {
        return this->hasClearOutdoorLineOfSight(start, end);
    };
    std::vector<OutdoorCombatTargetCandidate> combatCandidates =
        buildCombatTargetCandidates(
            m_pGameplayActorService,
            actor,
            actorIndex,
            m_mapActors);
    const OutdoorTargetFacts combatTarget =
        resolveOutdoorTargetFacts(
            m_pGameplayActorService,
            eventRuntimeState(),
            actor,
            actorIndex,
            combatCandidates,
            partyX,
            partyY,
            partyZ,
            m_pParty != nullptr && m_pParty->hasPartyBuff(PartyBuffId::Invisibility),
            std::nullopt,
            hasClearOutdoorLineOfSight);
    const bool targetIsParty = combatTarget.kind == OutdoorTargetKind::Party;
    const bool targetIsActor = combatTarget.kind == OutdoorTargetKind::Actor;
    GameplayActorService fallbackActorService = {};
    const GameplayActorService *pActorService = m_pGameplayActorService;

    if (pActorService == nullptr)
    {
        pActorService = &fallbackActorService;
    }

    const bool partyIsVeryNearActor =
        pActorService->partyIsVeryNearActor(
            distanceToParty,
            partyZ - actor.preciseZ,
            actor.radius,
            actor.height,
            m_partyCollisionRadius);
    const OutdoorEngagementState engagement =
        resolveOutdoorEngagementState(
            *pActorService,
            actorTargetPolicyState,
            combatTarget,
            gameplayActorAiTypeFromMonster(pStats->aiType),
            actor.hostilityType,
            actor.currentHp,
            actor.maxHp,
            actor.hostileToParty,
            partyIsVeryNearActor,
            actor.suppressLowHealthFlee);

    info.partySenseRange = partySenseRange;
    info.distanceToParty = distanceToParty;
    info.canSenseParty = combatTarget.partyCanSense;
    info.targetKind = targetIsParty
        ? DebugTargetKind::Party
        : targetIsActor ? DebugTargetKind::Actor : DebugTargetKind::None;
    info.targetActorIndex = combatTarget.actorIndex;
    info.relationToTarget = combatTarget.relationToTarget;
    info.targetDistance = combatTarget.distanceToTarget;
    info.targetEdgeDistance = combatTarget.edgeDistance;
    info.targetCanSense = combatTarget.canSense;
    info.targetHasAttackLineOfSight = combatTarget.attackLineOfSight;

    if (targetIsActor && combatTarget.actorIndex < m_mapActors.size())
    {
        info.targetMonsterId = m_mapActors[combatTarget.actorIndex].monsterId;
    }

    const bool attacking = actor.aiState == ActorAiState::Attacking;
    const bool attackInProgress = attacking && actor.actionSeconds > 0.0f;
    const bool attackJustCompleted = attacking && !attackInProgress && !actor.attackImpactTriggered;

    info.promotionRange = engagement.promotionRange;
    info.shouldPromoteHostility = engagement.shouldPromoteHostility;
    info.shouldEngageTarget = engagement.shouldEngageTarget;
    info.shouldFlee = engagement.shouldFlee;
    info.inMeleeRange = engagement.inMeleeRange;
    info.attackJustCompleted = attackJustCompleted;
    info.attackInProgress = attackInProgress;
    info.friendlyNearParty = engagement.friendlyNearParty;
    return info;
}

bool OutdoorWorldRuntime::debugActorPathfindingActive(size_t actorIndex) const
{
    if (!outdoorActorPathfindingEnabled())
    {
        return false;
    }

    return m_actorPathRuntime.actorHasActivePath(actorIndex);
}

bool OutdoorWorldRuntime::debugActorPathfindingPending(size_t actorIndex) const
{
    if (!outdoorActorPathfindingEnabled())
    {
        return false;
    }

    return m_actorPathRuntime.actorHasPendingPlan(actorIndex);
}

bool OutdoorWorldRuntime::debugSpawnMapActorProjectile(
    size_t actorIndex,
    MonsterAttackAbility ability,
    float targetX,
    float targetY,
    float targetZ)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (m_pMonsterTable == nullptr)
    {
        return false;
    }

    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr)
    {
        return false;
    }

    return spawnProjectileFromMapActor(actor, *pStats, ability, targetX, targetY, targetZ);
}

bool OutdoorWorldRuntime::debugFireActorProjectile(
    size_t actorIndex,
    GameplayActorAttackAbility ability,
    const GameplayWorldPoint &target)
{
    return debugSpawnMapActorProjectile(
        actorIndex,
        outdoorAttackAbilityFromGameplay(ability),
        target.x,
        target.y,
        target.z);
}

bool OutdoorWorldRuntime::debugSpawnEncounterFromSpawnPoint(size_t spawnIndex, uint32_t countOverride)
{
    if (spawnIndex >= m_spawnPoints.size())
    {
        return false;
    }

    const SpawnPointState &spawn = m_spawnPoints[spawnIndex];
    const uint32_t resolvedCount = resolveEncounterSpawnCount(
        m_map,
        spawn.encounterSlot,
        countOverride,
        m_sessionChestSeed,
        static_cast<uint32_t>(spawnIndex));

    return spawnEncounterFromResolvedData(
        spawn.encounterSlot,
        spawn.fixedTier,
        resolvedCount,
        static_cast<float>(spawn.x),
        static_cast<float>(spawn.y),
        static_cast<float>(spawn.z),
        spawn.radius,
        spawn.attributes,
        spawn.group,
        0,
        true,
        spawnIndex,
        false);
}

bool OutdoorWorldRuntime::setMapActorDead(size_t actorIndex, bool isDead, bool emitAudio)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const bool wasDead = actor.isDead;
    const bool wasAlive = !wasDead && actor.currentHp > 0;
    actor.isDead = isDead;
    actor.currentHp = isDead ? 0 : actor.maxHp;
    actor.aiState = isDead ? ActorAiState::Dead : ActorAiState::Standing;
    actor.animation = isDead ? ActorAnimation::Dead : ActorAnimation::Standing;
    actor.animationTimeTicks = 0.0f;
    actor.actionSeconds = 0.0f;

    if (isDead && !actorShouldLeaveCorpse(m_pMonsterTable, actor))
    {
        actor.isInvisible = true;
        actor.velocityX = 0.0f;
        actor.velocityY = 0.0f;
        actor.velocityZ = 0.0f;
    }
    else if (isDead)
    {
        activateOutdoorActorCorpsePhysics(actorIndex);
    }
    else
    {
        m_actorCorpsePhysicsActorIndices.erase(
            std::remove(
                m_actorCorpsePhysicsActorIndices.begin(),
                m_actorCorpsePhysicsActorIndices.end(),
                actorIndex),
            m_actorCorpsePhysicsActorIndices.end());
    }

    const bool killedByParty = actor.killedByParty;

    if (!wasDead && isDead && m_pMonsterTable != nullptr)
    {
        recordMonsterDeathStatistics(party(), m_pMonsterTable, actor.monsterId, actor.killedByParty);

        // Hesper's evolving implants (H-83): a party-credited kill counts 1 (Hesper's script adds a boss's 9).
        if (actor.killedByParty && party() != nullptr)
        {
            for (std::string &line : party()->creditImplantKills(1))
            {
                if (m_eventRuntimeState)
                {
                    m_eventRuntimeState->statusMessages.push_back(std::move(line));
                }
            }
        }
        markRuntimeBountyHuntMonsterKilled(
            *this, actor.monsterId, m_pMonsterTable, actor.rulesetFacts, actor.killedByParty);
        actor.killedByParty = false;
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

        if (pStats != nullptr)
        {
            // The corpse's loot is rolled at death: its loot satchel shows what it holds.
            if (actorShouldLeaveCorpse(m_pMonsterTable, actor))
            {
                ensureMapActorCorpseView(actorIndex);
            }

            if (emitAudio)
            {
                pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_death");
            }
        }
    }

    if (wasDead && !isDead && actorIndex < m_mapActorCorpseViews.size())
    {
        m_mapActorCorpseViews[actorIndex].reset();
    }

    if (wasDead && !isDead)
    {
        actor.bloodSplatSpawned = false;
        removeBloodSplat(actor.actorId);
    }

    if (wasAlive && isDead)
    {
        queueMonsterKilledEvent(actorIndex, actor.monsterId, killedByParty);
    }

    return true;
}

void OutdoorWorldRuntime::queueMonsterKilledEvent(size_t actorIndex, int16_t monsterId, bool byParty)
{
    if (m_monsterKilledHooksEnabled && monsterId > 0)
    {
        m_pendingMonsterKilledEvents.push_back({uint32_t(actorIndex), uint32_t(monsterId), byParty});
    }
}

void OutdoorWorldRuntime::setMonsterKilledHooksEnabled(bool enabled)
{
    m_monsterKilledHooksEnabled = enabled;
    m_pendingMonsterKilledEvents.clear();
}

std::vector<OutdoorWorldRuntime::MonsterKilledEvent> OutdoorWorldRuntime::drainMonsterKilledEvents()
{
    std::vector<MonsterKilledEvent> events = std::move(m_pendingMonsterKilledEvents);
    m_pendingMonsterKilledEvents.clear();
    return events;
}

bool OutdoorWorldRuntime::applyMonsterActorMeleeAttackToMapActor(
    size_t actorIndex,
    int damage,
    uint32_t sourceActorId,
    int attackBonus,
    CombatDamageType damageType)
{
    if (actorIndex >= m_mapActors.size() || damage <= 0)
    {
        return false;
    }

    MapActorState &targetActor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(targetActor))
    {
        return false;
    }

    const MapActorState *pSourceActor = nullptr;

    for (const MapActorState &candidate : m_mapActors)
    {
        if (candidate.actorId == sourceActorId)
        {
            pSourceActor = &candidate;
            break;
        }
    }

    // An MM9 walker's blow lands only within its sweep.
    if (pSourceActor != nullptr)
    {
        const Mm9AiProfile *pMm9Profile = m_actorBehaviors.mm9LoopProfile(pSourceActor->monsterId);

        if (pMm9Profile != nullptr && pMm9Profile->attackReach > 0.0f
            && !mm9MeleeSweepReaches(pMm9Profile->meleeSweep, pMm9Profile->attackReach, float(pSourceActor->radius),
                float(targetActor.radius), length2d(targetActor.preciseX - pSourceActor->preciseX,
                    targetActor.preciseY - pSourceActor->preciseY)))
        {
            return false;
        }
    }

    const MonsterTable::MonsterStatsEntry *pSourceStats =
        pSourceActor != nullptr && m_pMonsterTable != nullptr
            ? m_pMonsterTable->findStatsById(pSourceActor->monsterId)
            : nullptr;

    if (pSourceStats != nullptr)
    {
        std::mt19937 hitRng(
            monsterActorAttackSeed(
                sourceActorId,
                targetActor.actorId,
                pSourceActor->attackDecisionCount,
                damage,
                damageType,
                0x9e3779b9u));

        // A pet's body is rolled against at its summoner's level.
        if (!GameMechanics::monsterAttackHitsArmorClass(
                effectiveMapActorArmorClass(actorIndex),
                petArmorRollLevel(targetActor.petNumbers, pSourceStats->level),
                attackBonus,
                hitRng))
        {
            return false;
        }
    }

    int appliedDamage = damage;
    const MonsterTable::MonsterStatsEntry *pTargetStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(targetActor.monsterId) : nullptr;

    if (pTargetStats != nullptr)
    {
        std::mt19937 damageRng(
            monsterActorAttackSeed(
                sourceActorId,
                targetActor.actorId,
                pSourceActor != nullptr ? pSourceActor->attackDecisionCount : 0,
                damage,
                damageType,
                0x85ebca6bu));
        appliedDamage = resolveDamageToMonster(
            gameRulesFor(m_pParty).combat,
            damage,
            damageType,
            petBodyResistance(
                monsterResistanceForDamageType(*pTargetStats, damageType), targetActor.petNumbers, damageType),
            monsterHourOfPowerResistanceBonus(targetActor),
            damageRng,
            targetActor.rulesetFacts,
            pSourceActor != nullptr ? pSourceActor->rulesetFacts : ActorRulesetFacts{});
    }

    return applyMonsterAttackToMapActor(
        actorIndex,
        appliedDamage,
        sourceActorId,
        shieldAttackTierForDamageType(damageType, false),
        true,
        true,
        true);
}

bool OutdoorWorldRuntime::applyMonsterAttackToMapActor(
    size_t actorIndex,
    int damage,
    uint32_t sourceActorId,
    ShieldAttackTier shieldTier,
    bool emitAudio,
    bool allowZeroDamageHit,
    bool melee)
{
    if (actorIndex >= m_mapActors.size()
        || damage < 0
        || (damage == 0 && !allowZeroDamageHit))
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor))
    {
        return false;
    }

    if (actor.usesMm9ActorRules && !actor.canReceiveDamage)
    {
        return true;
    }

    const MapActorState *pSourceActor = nullptr;

    for (const MapActorState &candidate : m_mapActors)
    {
        if (candidate.actorId == sourceActorId)
        {
            pSourceActor = &candidate;
            break;
        }
    }

    // A solo Summoner's talents on a hit by or on one of its pets (Mark Prey, Iron Hide, the bond meter).
    if (pSourceActor != nullptr
        && (pSourceActor->petKind != SummonedPetKind::None || actor.petKind != SummonedPetKind::None))
    {
        damage = summonerPetHitDamage(m_pParty, m_guestBodies, pSourceActor->actorId, actor.actorId, damage);
    }

    // A raised shield takes the hit (no hit reaction); an exposed body takes energy at the exposed multiplier.
    damage = applyActorShieldHit(
        actorIndex,
        damage,
        shieldTier,
        pSourceActor != nullptr ? pSourceActor->preciseX : actor.preciseX,
        pSourceActor != nullptr ? pSourceActor->preciseY : actor.preciseY,
        pSourceActor != nullptr
            ? pSourceActor->preciseZ + static_cast<float>(pSourceActor->height) * 0.5f
            : actor.preciseZ + static_cast<float>(actor.height) * 0.5f).bodyDamage;
    const int previousHp = actor.currentHp;
    actor.currentHp = std::max(0, actor.currentHp - damage);

    if (pSourceActor != nullptr)
    {
        faceMapActorReaction(actor, pSourceActor->preciseX - actor.preciseX, pSourceActor->preciseY - actor.preciseY);
        const size_t sourceActorIndex = static_cast<size_t>(pSourceActor - m_mapActors.data());
        actor.lastActorAttackerId = pSourceActor->actorId;
        noteMm9ActorHit(actorIndex, ActorAiTargetKind::Actor, sourceActorIndex, previousHp - actor.currentHp);

        // An MM9 walker's kill earns its taunt (ActorMm9WorldFacts::killSerial).
        if (previousHp > 0 && actor.currentHp <= 0
            && m_actorBehaviors.mm9LoopProfile(pSourceActor->monsterId) != nullptr)
        {
            ++m_mapActors[sourceActorIndex].mm9World.killSerial;
        }
    }

    // A pet's hit spreads aggro as a party blow does, no wider.
    if (pSourceActor != nullptr && pSourceActor->petKind != SummonedPetKind::None && !actor.usesMm9ActorRules)
    {
        aggroNearbyMapActorFaction(actorIndex, !actor.hostileToParty || actor.angeredByParty,
            pSourceActor->preciseX, pSourceActor->preciseY, pSourceActor->preciseZ);
    }

    if (actor.currentHp <= 0)
    {
        // A pet's kill is the party's (quests, bounties, statistics and the ruleset's map progress count it).
        const bool petKill = previousHp > 0 && pSourceActor != nullptr && pSourceActor != &actor
            && pSourceActor->petKind != SummonedPetKind::None;
        actor.killedByParty = actor.killedByParty || petKill;
        beginOutdoorActorDeath(actorIndex);
        const float sourceX = pSourceActor != nullptr ? pSourceActor->preciseX : actor.preciseX;
        const float sourceY = pSourceActor != nullptr ? pSourceActor->preciseY : actor.preciseY;
        const float sourceZ =
            pSourceActor != nullptr
                ? pSourceActor->preciseZ + static_cast<float>(pSourceActor->height) * 0.5f
                : actor.preciseZ + static_cast<float>(actor.height) * 0.5f;
        const bx::Vec3 knockback = actorKnockbackVelocity(
            actor,
            sourceX,
            sourceY,
            sourceZ,
            damage,
            actor.maxHp);
        actor.velocityX = knockback.x;
        actor.velocityY = knockback.y;
        actor.velocityZ = knockback.z;

        // A kill by a monster fighting for the party, or by or of a charmed or berserk one: the rules' reward.
        const bool byPartyAlly = pSourceActor != nullptr && outdoorActorFightsForParty(*pSourceActor);
        const bool mindControlled = pSourceActor != nullptr && pSourceActor != &actor
            && (gameplayActorMindControlled(gameplayActorControlModeFromOutdoor(pSourceActor->controlMode))
                || gameplayActorMindControlled(gameplayActorControlModeFromOutdoor(actor.controlMode)));

        if ((byPartyAlly || mindControlled) && m_pParty != nullptr && m_pMonsterTable != nullptr)
        {
            if (const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId))
            {
                MonsterKillReward reward = killReward(actor, *pStats);
                reward.byPartyAlly = byPartyAlly;
                reward.byPet = byPartyAlly && pSourceActor->petKind != SummonedPetKind::None;
                reward.mindControlled = mindControlled;
                grantKillExperienceToPlayers(reward);
            }
        }

        if (petKill)
        {
            rewardRulesetMapProgress();
        }

        if (emitAudio && m_pMonsterTable != nullptr)
        {
            if (const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId))
            {
                pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_death");
            }
        }

        return true;
    }

    if (damage > 0 && beginMapActorHitReaction(actorIndex, false, emitAudio, melee))
    {
        const float sourceX = pSourceActor != nullptr ? pSourceActor->preciseX : actor.preciseX;
        const float sourceY = pSourceActor != nullptr ? pSourceActor->preciseY : actor.preciseY;
        const float sourceZ =
            pSourceActor != nullptr
                ? pSourceActor->preciseZ + static_cast<float>(pSourceActor->height) * 0.5f
                : actor.preciseZ + static_cast<float>(actor.height) * 0.5f;
        const bx::Vec3 knockback = actorKnockbackVelocity(
            actor,
            sourceX,
            sourceY,
            sourceZ,
            damage,
            actor.maxHp);
        actor.velocityX = knockback.x;
        actor.velocityY = knockback.y;
        actor.velocityZ = knockback.z;
    }

    return true;
}

void OutdoorWorldRuntime::growDoomfallPacks()
{
    const size_t originalCount = m_mapActors.size();
    for (size_t index = 0; index < originalCount; ++index)
    {
        const MapActorState &source = m_mapActors[index];
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(source.monsterId);
        const MapDeltaActor *pPlacement = index < m_pOutdoorMapDeltaData->actors.size()
            ? &m_pOutdoorMapDeltaData->actors[index] : nullptr;
        if (!pStats || !source.hostileToParty || source.isDead || source.isInvisible || source.immobile
            || source.anchored || source.questTarget || source.dormant || (!pPlacement && !source.fromSpawnPoint)
            || m_actorBehaviors.scripted(index, source.monsterId))
        {
            continue;
        }

        DoomfallPack pack = doomfallPack(m_pParty->doomfall(), *pStats, pPlacement, index, m_mapActors.size(),
            source.preciseX, source.preciseY, float(source.radius));
        for (const auto &[x, y] : pack.candidates)
        {
            if (!pack.wanted)
            {
                break;
            }
            const std::optional<float> footZ =
                checkMapActorSpot(index, x, y, 24.0f, std::nullopt, nullptr, std::nullopt, nullptr);
            if (!footZ)
            {
                continue;
            }
            const MapActorState &anchor = m_mapActors[index];
            MapActorState actor = buildSpawnedMapActorState(*m_pMonsterTable, m_pSpellTable, m_pOutdoorMapData,
                *pStats, monsterRulesContext(), m_nextActorId++, 0, true, anchor.spawnPointIndex, anchor.group, 0,
                x, y, *footZ);
            actor.hostileToParty = true;
            appendEncounterActor(std::move(actor), *pStats, resolveMonsterEntry(*m_pMonsterTable,
                anchor.monsterId, pStats));
            --pack.wanted;
        }
    }
}

void OutdoorWorldRuntime::appendEncounterActor(MapActorState actor, const MonsterTable::MonsterStatsEntry &stats,
    const MonsterEntry *pMonsterEntry)
{
    const auto visualIt = m_monsterVisualsById.find(actor.monsterId);

    if (visualIt != m_monsterVisualsById.end())
    {
        applyMonsterVisualState(actor, visualIt->second);
    }
    else if (m_pActorSpriteFrameTable != nullptr)
    {
        const MonsterVisualState visualState = buildMonsterVisualState(*m_pActorSpriteFrameTable, pMonsterEntry);

        if (visualState.spriteFrameIndex != 0)
        {
            m_monsterVisualsById[actor.monsterId] = visualState;
            applyMonsterVisualState(actor, visualState);
        }
    }

    applyOeOutdoorActorFloorCorrection(actor, stats);

    if (m_outdoorMovementController)
    {
        const float collisionRadius = actorCollisionRadius(actor, &stats);
        actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + GroundSnapHeight,
            collisionRadius);
        actor.movementStateInitialized = true;
        actor.movementState.verticalVelocity = actor.velocityZ;
        syncActorFromMovementState(actor);
    }

    m_mapActors.push_back(std::move(actor));
}

bool OutdoorWorldRuntime::spawnEncounterFromResolvedData(
    int encounterSlot,
    char fixedTier,
    uint32_t count,
    float x,
    float y,
    float z,
    uint16_t radius,
    uint16_t attributes,
    uint32_t group,
    uint32_t uniqueNameId,
    bool fromSpawnPoint,
    size_t spawnPointIndex,
    bool aggro)
{
    if (m_pMonsterTable == nullptr || count == 0)
    {
        return false;
    }

    bool spawnedAny = false;

    for (uint32_t spawnOrdinal = 0; spawnOrdinal < count; ++spawnOrdinal)
    {
        const uint32_t tierSeed = m_sessionChestSeed
            ^ static_cast<uint32_t>(encounterSlot * 2654435761u)
            ^ static_cast<uint32_t>((spawnOrdinal + 1u) * 2246822519u)
            ^ static_cast<uint32_t>(group * 3266489917u)
            ^ static_cast<uint32_t>(uniqueNameId * 668265263u)
            ^ static_cast<uint32_t>(spawnPointIndex == static_cast<size_t>(-1) ? 0u : spawnPointIndex + 1u)
            ^ static_cast<uint32_t>(std::lround(x))
            ^ static_cast<uint32_t>(std::lround(y))
            ^ static_cast<uint32_t>(std::lround(z));
        const char resolvedTier = gameRulesFor(m_pParty).monsters.spawnTier(
            m_map,
            resolveEncounterTierLetter(m_map, encounterSlot, fixedTier, tierSeed),
            tierSeed);
        const MonsterTable::MonsterStatsEntry *pStats =
            resolveEncounterMonsterStats(m_map, *m_pMonsterTable, encounterSlot, resolvedTier);

        if (pStats == nullptr)
        {
            continue;
        }

        const MonsterEntry *pMonsterEntry =
            resolveMonsterEntry(*m_pMonsterTable, static_cast<int16_t>(pStats->id), pStats);
        const bx::Vec3 spawnPosition =
            freeEncounterSpawnPosition(x, y, z, radius, *pStats, pMonsterEntry, spawnOrdinal, count);
        MapActorState actor = buildSpawnedMapActorState(
            *m_pMonsterTable,
            m_pSpellTable,
            m_pOutdoorMapData,
            *pStats,
            GameplayBolsterRuntimeContext{
                .pMap = &m_map,
                .pMonsterTable = m_pMonsterTable,
                .pBolsterMapTable = m_pMergedBolsterMapTable,
                .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
                .pParty = m_pParty,
                .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
                .playerCount = m_monsterHealthPlayerCount,
            },
            m_nextActorId++,
            uniqueNameId,
            fromSpawnPoint,
            spawnPointIndex,
            group,
            attributes,
            spawnPosition.x,
            spawnPosition.y,
            spawnPosition.z);

        actor.hostileToParty = actor.hostileToParty || aggro;
        appendEncounterActor(std::move(actor), *pStats, pMonsterEntry);
        spawnedAny = true;
    }

    if (spawnedAny)
    {
        applyEventRuntimeState(true);
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::setMapActorHostileToParty(
    size_t actorIndex,
    float partyX,
    float partyY,
    float partyZ,
    bool resetActionState)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor))
    {
        return false;
    }

    actor.hostileToParty = true;
    actor.mm9FleeingFromParty = false;
    actor.mm9FleeRemainingSeconds = 0.0f;
    actor.mm9HelpCooldownSeconds = 0.0f;
    actor.hasDetectedParty = false;
    faceMapActorReaction(actor, partyX - actor.preciseX, partyY - actor.preciseY);

    // A monster a Time Stop holds keeps the pose it froze in.
    if (!resetActionState || actorTimeStopped(actor))
    {
        return true;
    }

    actor.aiState = ActorAiState::Standing;
    actor.animation = ActorAnimation::Standing;
    actor.animationTimeTicks = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.actionSeconds = 0.0f;
    actor.idleDecisionSeconds = 0.0f;
    actor.attackImpactTriggered = false;
    return true;
}

void OutdoorWorldRuntime::aggroNearbyMapActorFaction(
    size_t actorIndex,
    bool alertsFriendlyActors,
    float partyX,
    float partyY,
    float partyZ)
{
    // A monster hostile on its own rouses only allies that are hostile too: hitting a raiding warlock must not turn the
    // town warlocks of its class (see the indoor alert).
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return;
    }

    const MapActorState &victim = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pVictimStats = m_pMonsterTable->findStatsById(victim.monsterId);
    const GameplayActorService actorService = {};
    const int16_t victimRelationMonsterId = actorService.relationMonsterId(victim.monsterId, victim.ally);
    // An MM9 walker alerts its friends within its row's alert radius (SendAlert: scale x AlertRadius).
    const Mm9AiProfile *pVictimMm9Profile = m_actorBehaviors.mm9LoopProfile(victim.monsterId);
    const float aggroRange = pVictimMm9Profile != nullptr ? pVictimMm9Profile->alertRadius : PeasantAggroRadius;

    for (size_t otherActorIndex = 0; otherActorIndex < m_mapActors.size(); ++otherActorIndex)
    {
        if (otherActorIndex == actorIndex)
        {
            continue;
        }

        MapActorState &otherActor = m_mapActors[otherActorIndex];

        // MM9's CanDamage off: no hit turns such an actor, and neither does its kin's alert (see the indoor alert).
        if (isActorUnavailableForCombat(otherActor) || outdoorActorFightsForParty(otherActor)
            || (!alertsFriendlyActors && !otherActor.hostileToParty)
            || (otherActor.usesMm9ActorRules && !otherActor.canReceiveDamage))
        {
            continue;
        }

        // MM9 townsfolk and guards decide their attitude themselves: no other actor's alert turns them (see the
        // indoor alert).
        if (const Mm9AiProfile *pOtherMm9Profile =
                m_actorBehaviors.mm9LoopProfile(otherActor.monsterId, otherActor.mm9Civilian);
            pOtherMm9Profile != nullptr
            && (pOtherMm9Profile->archetype == Mm9AiArchetype::Civilian
                || pOtherMm9Profile->archetype == Mm9AiArchetype::Guard))
        {
            continue;
        }

        // An event group is not a faction: one map can spawn hostile and friendly monsters in the same group.
        const bool sameMonsterFaction = m_pMonsterTable->sharesAlertFaction(
            victimRelationMonsterId, actorService.relationMonsterId(otherActor.monsterId, otherActor.ally));
        const MonsterTable::MonsterStatsEntry *pOtherStats = m_pMonsterTable->findStatsById(otherActor.monsterId);
        const bool sameCivilianAggression =
            actorSharesCivilianAggression(victim.group, pVictimStats, otherActor.group, pOtherStats);

        if (!sameMonsterFaction && !sameCivilianAggression)
        {
            continue;
        }

        const float distance = length3d(
            otherActor.preciseX - victim.preciseX,
            otherActor.preciseY - victim.preciseY,
            otherActor.preciseZ - victim.preciseZ);

        if (distance > aggroRange)
        {
            continue;
        }

        // MM8's alert sets hostility type 4 and the Aggressor bit (0x439354, 0x43935a), not encounter memory: the
        // ally notices the party at the engagement range once its AI runs. Allies already hostile keep their current
        // action; resetting it on every party hit would cancel their attacks and snap their facing for the whole
        // group under rapid fire.
        if (!otherActor.hostileToParty)
        {
            setMapActorHostileToParty(otherActorIndex, partyX, partyY, partyZ, true);
            otherActor.angeredByParty = true;
        }

        otherActor.aggressor = true;
        otherActor.hostilityType = 4;
    }
}

GameplayBolsterRuntimeContext OutdoorWorldRuntime::monsterRulesContext() const
{
    return GameplayBolsterRuntimeContext{
        .pMap = &m_map,
        .pMonsterTable = m_pMonsterTable,
        .pBolsterMapTable = m_pMergedBolsterMapTable,
        .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
        .pParty = m_pParty,
        .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
        .playerCount = m_monsterHealthPlayerCount,
    };
}

void OutdoorWorldRuntime::placeRulesetMapMonsters()
{
    if (m_pMonsterTable == nullptr)
    {
        return;
    }

    std::vector<MapMonsterPlacement> placements;
    placements.reserve(m_mapActors.size());

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        placements.push_back(MapMonsterPlacement{
            .pStats = m_pMonsterTable->findStatsById(actor.monsterId),
            .named = actor.uniqueNameId != 0 || actor.npcId != 0,
            .hostile = actor.hostileToParty,
            .pFacts = &actor.rulesetFacts,
            .uniqueNameId = int32_t(actor.uniqueNameId),
            .scripted = m_actorBehaviors.scripted(actorIndex, actor.monsterId),
            .protectedActor = actor.isDead || actor.isInvisible || actor.currentHp <= 0 || actor.specialItemId != 0
                || actor.ally == 999 || actor.questTarget || !actor.canReceiveDamage || actor.mm9Guard
                || actor.mm9Civilian,
        });
    }

    const MonsterRules &monsterRules = gameRulesFor(m_pParty).monsters;

    GameplayBolsterRuntimeContext context = monsterRulesContext();
    context.visitSeed = m_sessionChestSeed;

    if (!monsterRules.placeMapMonsters(context, placements))
    {
        return;
    }

    for (MapActorState &actor : m_mapActors)
    {
        if (actor.rulesetFacts.bossAffix != 0 || actor.rulesetFacts.unique)
        {
            refreshRulesetMonster(actor);
            actor.displayName = monsterRules.actorDisplayName(actor.rulesetFacts, actor.displayName);
        }
    }
}

void OutdoorWorldRuntime::refreshRulesetMonsters()
{
    for (MapActorState &actor : m_mapActors)
    {
        if (!actor.isDead && !actor.rulesetFacts.empty())
        {
            refreshRulesetMonster(actor);
        }
    }
}

size_t OutdoorWorldRuntime::monsterHealthPlayerCount() const
{
    return m_monsterHealthPlayerCount;
}

bool OutdoorWorldRuntime::captureReplicaActorPose(size_t actorIndex, ReplicaActorPose &pose) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    pose.actorIndex = uint16_t(actorIndex);
    pose.x = actor.preciseX;
    pose.y = actor.preciseY;
    pose.z = actor.preciseZ;
    pose.yawRadians = actor.yawRadians;
    pose.velocityX = actor.velocityX;
    pose.velocityY = actor.velocityY;
    pose.velocityZ = actor.velocityZ;
    pose.intendedSpeed = actor.intendedSpeed;
    pose.animationTimeTicks = actor.animationTimeTicks;
    pose.actionSeconds = actor.actionSeconds;
    pose.skirmishSeconds = actor.skirmishSeconds;
    pose.hp = actor.currentHp;
    pose.animation = uint8_t(actor.animation);
    pose.aiState = uint8_t(actor.aiState);
    pose.attackAbility = uint8_t(actor.queuedAttackAbility);
    pose.skirmishPhase = uint8_t(actor.skirmishPhase);
    pose.flags = uint8_t((actor.isDead ? ReplicaActorPose::Dead : 0)
        | (actor.isInvisible ? ReplicaActorPose::Invisible : 0)
        | (actor.hostileToParty ? ReplicaActorPose::HostileToParty : 0)
        | (actor.hasDetectedParty ? ReplicaActorPose::DetectedParty : 0)
        | (actor.attackImpactTriggered ? ReplicaActorPose::AttackImpactTriggered : 0)
        | (actor.petWardHp > 0 ? ReplicaActorPose::PetWarded : 0)
        | GameplayActorModifiers::replicaPoseFlags(m_actorModifiers.detonatePhase(actorIndex, actor.actorId)));
    return true;
}

uint64_t OutdoorWorldRuntime::replicaActorSignature(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return 0;
    }

    // What of a monster changes seldom and is not in its pose: who it is, whose side it is on, how strong it is, what
    // it carries and which spells hold it.
    const MapActorState &actor = m_mapActors[actorIndex];
    uint64_t signature = 1469598103934665603ull;
    const auto mix = [&signature](uint64_t value)
    {
        signature = (signature ^ value) * 1099511628211ull;
    };
    mix(uint64_t(actor.monsterId));
    mix(uint64_t(actor.npcId));
    mix(std::hash<std::string>{}(actor.displayName));
    mix(actor.uniqueNameId);
    mix(actor.group);
    mix(actor.ally);
    mix(actor.hostilityType);
    mix(uint64_t(actor.summonerMemberIndex));
    // A Summoner's pet: its kind and the player whose party it serves.
    mix(uint64_t(actor.petKind) | uint64_t(actor.petOwnerPlayer) << 8);
    mix(uint64_t(actor.maxHp));
    mix(uint64_t(actor.rulesetFacts.maxHp));
    mix(uint64_t(actor.controlMode));
    mix(actor.heldItems.size());
    mix(actor.specialItemId);
    mix(actor.radius);
    mix(actor.height);
    mix(uint64_t((actor.dormant ? 1 : 0) | (actor.immobile ? 2 : 0) | (actor.canReceiveDamage ? 4 : 0)
        | (actor.angeredByParty ? 8 : 0) | (actor.killedByParty ? 16 : 0) | (actor.aggressor ? 32 : 0)));
    mix(uint64_t((actor.slowRemainingSeconds > 0.0f ? 1 : 0) | (actor.stunRemainingSeconds > 0.0f ? 2 : 0)
        | (actor.paralyzeRemainingSeconds > 0.0f ? 4 : 0) | (actor.fearRemainingSeconds > 0.0f ? 8 : 0)
        | (actor.blindRemainingSeconds > 0.0f ? 16 : 0) | (actor.shrinkRemainingSeconds > 0.0f ? 32 : 0)
        | (actor.darkGraspRemainingSeconds > 0.0f ? 64 : 0) | (actor.silenceRemainingSeconds > 0.0f ? 128 : 0)
        | (actor.moveSlowRemainingSeconds > 0.0f ? 256 : 0) | (actor.demoralizeRemainingSeconds > 0.0f ? 512 : 0)
        | (actor.armorClassHalvedRemainingSeconds > 0.0f ? 1024 : 0)
        | (actor.dayOfProtectionRemainingSeconds > 0.0f ? 2048 : 0)
        | (actor.hourOfPowerRemainingSeconds > 0.0f ? 4096 : 0)
        | (actor.painReflectionRemainingSeconds > 0.0f ? 8192 : 0)
        | (actor.hammerhandsRemainingSeconds > 0.0f ? 16384 : 0) | (actor.hasteRemainingSeconds > 0.0f ? 32768 : 0)
        | (actor.shieldRemainingSeconds > 0.0f ? 65536 : 0) | (actor.stoneskinRemainingSeconds > 0.0f ? 131072 : 0)
        | (actor.blessRemainingSeconds > 0.0f ? 262144 : 0) | (actor.fateRemainingSeconds > 0.0f ? 524288 : 0)
        | (actor.heroismRemainingSeconds > 0.0f ? 1048576 : 0)));
    mix(uint64_t((actor.arcane.silenceRemainingSeconds > 0.0f ? 1 : 0)
        | (actor.arcane.markRemainingSeconds > 0.0f ? 2 : 0) | (actor.arcane.reaverRemainingSeconds > 0.0f ? 4 : 0)
        | (actor.arcane.cageRemainingSeconds > 0.0f ? 8 : 0) | (actor.arcane.powerDrawn ? 16 : 0)
        | (actor.arcane.rootRemainingSeconds > 0.0f ? 32 : 0)
        | (actor.arcane.timeStopRemainingSeconds > 0.0f ? 64 : 0)));
    return signature;
}

std::vector<uint8_t> OutdoorWorldRuntime::encodeReplicaActor(size_t actorIndex) const
{
    return actorIndex < m_mapActors.size() ? SaveSections::encode(m_mapActors[actorIndex]) : std::vector<uint8_t>();
}

bool OutdoorWorldRuntime::applyReplicaActor(size_t actorIndex, std::span<const uint8_t> record)
{
    MapActorState actor;

    if (actorIndex > m_mapActors.size() || !SaveSections::decode(record, actor))
    {
        return false;
    }

    if (actorIndex == m_mapActors.size())
    {
        m_mapActors.push_back(std::move(actor));
        // A monster of a kind the map has not shown yet needs its pictures.
        refreshRuntimeActorVisualResources();
        return true;
    }

    // Where it is shown stays: the record's place is older than the last pose.
    MapActorState &shown = m_mapActors[actorIndex];
    actor.preciseX = shown.preciseX;
    actor.preciseY = shown.preciseY;
    actor.preciseZ = shown.preciseZ;
    actor.x = shown.x;
    actor.y = shown.y;
    actor.z = shown.z;
    actor.yawRadians = shown.yawRadians;
    actor.animation = shown.animation;
    actor.animationTimeTicks = shown.animationTimeTicks;
    actor.bloodSplatSpawned = shown.bloodSplatSpawned;
    const bool otherMonster = shown.monsterId != actor.monsterId;
    shown = std::move(actor);

    if (otherMonster)
    {
        refreshRuntimeActorVisualResources();
    }

    return true;
}

void OutdoorWorldRuntime::applyReplicaActorPose(const ReplicaActorPose &pose)
{
    if (pose.actorIndex >= m_mapActors.size())
    {
        return;
    }

    if (m_replicaActorSmoothing.size() < m_mapActors.size())
    {
        m_replicaActorSmoothing.resize(m_mapActors.size());
    }

    MapActorState &actor = m_mapActors[pose.actorIndex];
    m_replicaActorSmoothing[pose.actorIndex].correct(
        actor.preciseX, actor.preciseY, actor.preciseZ, pose.x, pose.y, pose.z);
    actor.yawRadians = pose.yawRadians;
    actor.velocityX = pose.velocityX;
    actor.velocityY = pose.velocityY;
    actor.velocityZ = pose.velocityZ;
    actor.intendedSpeed = pose.intendedSpeed;
    actor.actionSeconds = pose.actionSeconds;
    actor.skirmishSeconds = pose.skirmishSeconds;
    actor.currentHp = pose.hp;
    const ActorAnimation animation = ActorAnimation(pose.animation);

    // The clock of an animation that goes on runs here; one that started anew starts where the host has it.
    if (animation != actor.animation || pose.animationTimeTicks < actor.animationTimeTicks - 16.0f
        || pose.animationTimeTicks > actor.animationTimeTicks + 32.0f)
    {
        actor.animationTimeTicks = pose.animationTimeTicks;
    }

    actor.animation = animation;
    actor.aiState = ActorAiState(pose.aiState);
    actor.queuedAttackAbility = MonsterAttackAbility(pose.attackAbility);
    actor.skirmishPhase = ActorSkirmishPhase(pose.skirmishPhase);
    actor.isDead = (pose.flags & ReplicaActorPose::Dead) != 0;
    actor.isInvisible = (pose.flags & ReplicaActorPose::Invisible) != 0;
    actor.hostileToParty = (pose.flags & ReplicaActorPose::HostileToParty) != 0;
    actor.hasDetectedParty = (pose.flags & ReplicaActorPose::DetectedParty) != 0;
    actor.attackImpactTriggered = (pose.flags & ReplicaActorPose::AttackImpactTriggered) != 0;
    // Only whether a pet holds a ward (its look, showPetLooks): its HP is the host's.
    actor.petWardHp = (pose.flags & ReplicaActorPose::PetWarded) != 0 ? std::max(1, actor.petWardHp) : 0;

    if (actor.animation == ActorAnimation::Dying || actor.animation == ActorAnimation::Dead)
    {
        spawnBloodSplatForActorIfNeeded(pose.actorIndex);
    }

    // A detonation's charge and blast: the guest's own effects (the host's world sends the sounds).
    if (m_actorModifiers.detonateActive())
    {
        const GameplayActorModifiers::ReplicaDetonateEdges edges = m_actorModifiers.applyReplicaDetonation(
            pose.actorIndex, actor.monsterId, actor.actorId, (pose.flags & ReplicaActorPose::DetonateCharging) != 0,
            (pose.flags & ReplicaActorPose::DetonateBlasted) != 0);
        const MonsterModifierSet *pModifiers =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findModifiers(actor.monsterId) : nullptr;

        if (pModifiers != nullptr && pModifiers->detonate && m_eventRuntimeState)
        {
            const std::array<float, 3> center = {
                actor.preciseX, actor.preciseY, actor.preciseZ + float(actor.height) * 0.5f};

            if (edges.chargeStarted)
            {
                GameplayActorModifiers::queueDetonateChargePresentation(
                    *m_eventRuntimeState, *pModifiers->detonate, pose.actorIndex, center, float(actor.height), false);
            }
            else if (edges.exploded)
            {
                GameplayActorModifiers::queueDetonateBlastPresentation(
                    *m_eventRuntimeState, *pModifiers->detonate, pose.actorIndex, center, false);
            }
            else if (edges.cancelled)
            {
                GameplayActorModifiers::queueDetonateStopPresentation(
                    *m_eventRuntimeState, *pModifiers->detonate, pose.actorIndex);
            }
        }
    }
}

void OutdoorWorldRuntime::updateReplicaActors(float deltaSeconds)
{
    m_actorModifiers.tickReplicaDetonations(deltaSeconds);
    if (m_replicaActorSmoothing.size() < m_mapActors.size())
    {
        m_replicaActorSmoothing.resize(m_mapActors.size());
    }

    float longestFreezeSeconds = 0.0f;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];

        if (actor.isInvisible)
        {
            continue;
        }

        // A monster the host's Time Stop holds stands still here too until its record thaws it.
        if (actorTimeStopped(actor))
        {
            actor.arcane.timeStopRemainingSeconds =
                std::max(0.0f, actor.arcane.timeStopRemainingSeconds - deltaSeconds);
            longestFreezeSeconds = std::max(longestFreezeSeconds, actor.arcane.timeStopRemainingSeconds);
            continue;
        }

        // A corpse lies still.
        if (actor.animation != ActorAnimation::Dead)
        {
            actor.animationTimeTicks += deltaSeconds * TicksPerSecond;
        }

        m_replicaActorSmoothing[actorIndex].advance(
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ,
            actor.isDead ? 0.0f : actor.velocityX,
            actor.isDead ? 0.0f : actor.velocityY,
            actor.isDead ? 0.0f : actor.velocityZ,
            deltaSeconds);
        actor.x = int(std::lround(actor.preciseX));
        actor.y = int(std::lround(actor.preciseY));
        actor.z = int(std::lround(actor.preciseZ));
    }

    followReplicaTimeStop(m_timeStopState, longestFreezeSeconds);
}

std::vector<uint8_t> OutdoorWorldRuntime::encodeReplicaWorldItems() const
{
    // Without each thing's age, which a replica has no use for and which would make the list new every moment.
    std::vector<WorldItemState> worldItems = m_worldItems;

    for (WorldItemState &worldItem : worldItems)
    {
        worldItem.timeSinceCreatedTicks = 0;
    }

    return SaveSections::encode(worldItems);
}

bool OutdoorWorldRuntime::applyReplicaWorldItems(std::span<const uint8_t> bytes)
{
    std::vector<WorldItemState> worldItems;

    if (!SaveSections::decode(bytes, worldItems))
    {
        return false;
    }

    m_worldItems = std::move(worldItems);
    return true;
}

uint64_t OutdoorWorldRuntime::replicaFaceAttributesRevision() const
{
    return m_pOutdoorMapDeltaData != nullptr ? m_pOutdoorMapDeltaData->surfaceRevision : 0;
}

std::vector<uint32_t> OutdoorWorldRuntime::replicaFaceAttributes() const
{
    if (m_pOutdoorMapData == nullptr || m_pOutdoorMapDeltaData == nullptr)
    {
        return {};
    }

    // The BModels' faces one after another, as the map delta keeps them; a face it does not hold yet has the map's.
    const std::vector<uint32_t> &stored = m_pOutdoorMapDeltaData->faceAttributes;
    std::vector<uint32_t> attributes;

    for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            attributes.push_back(attributes.size() < stored.size() ? stored[attributes.size()] : face.attributes);
        }
    }

    return attributes;
}

bool OutdoorWorldRuntime::applyReplicaFaceAttributes(std::span<const ReplicaFaceAttributes> faces)
{
    if (m_pOutdoorMapData == nullptr || m_pOutdoorMapDeltaData == nullptr)
    {
        return false;
    }

    // Where each BModel's faces begin among all of them, and the map delta filled up to hold every face.
    std::vector<uint32_t> &stored = m_pOutdoorMapDeltaData->faceAttributes;
    std::vector<size_t> firstFaceOfBModel;
    size_t faceCount = 0;

    for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
    {
        firstFaceOfBModel.push_back(faceCount);

        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            if (faceCount == stored.size())
            {
                stored.push_back(face.attributes);
            }

            ++faceCount;
        }
    }

    if (faces.size() > faceCount)
    {
        return false;
    }

    for (const ReplicaFaceAttributes &face : faces)
    {
        if (face.faceIndex >= faceCount)
        {
            return false;
        }
    }

    bool changedAny = false;

    for (const ReplicaFaceAttributes &face : faces)
    {
        if (stored[face.faceIndex] == face.attributes)
        {
            continue;
        }

        stored[face.faceIndex] = face.attributes;
        changedAny = true;
        const size_t bModelIndex = size_t(std::distance(firstFaceOfBModel.begin(),
            std::upper_bound(firstFaceOfBModel.begin(), firstFaceOfBModel.end(), size_t(face.faceIndex)))) - 1;
        setOutdoorFaceGeometryAttributes(bModelIndex, face.faceIndex - firstFaceOfBModel[bModelIndex], face.attributes);
    }

    if (changedAny)
    {
        ++m_pOutdoorMapDeltaData->surfaceRevision;
        m_enclosedMinimapLinesValid = false;
    }

    return true;
}

void OutdoorWorldRuntime::setReplicaLootViews(
    std::optional<GameplayChestViewState> chestView,
    std::optional<GameplayCorpseViewState> corpseView)
{
    m_activeChestView = std::move(chestView);
    m_activeCorpseView = std::move(corpseView);
}

void OutdoorWorldRuntime::setReplicaGameMinutes(float gameMinutes)
{
    m_gameMinutes = gameMinutes;
}

void OutdoorWorldRuntime::applyReplicaMechanisms(std::unordered_map<uint32_t, RuntimeMechanismState> mechanisms)
{
    if (!m_eventRuntimeState)
    {
        return;
    }

    // The renderer draws a mover from its state each frame; its walls move here, which a mover that is not moving
    // would otherwise never do.
    m_eventRuntimeState->mechanisms = std::move(mechanisms);
    refreshOutdoorModelMechanismGeometry();
}

void OutdoorWorldRuntime::replicaPetOrder(uint8_t command, uint32_t targetActorId, float targetDistance)
{
    if (m_replica)
    {
        replicaWorldCall(ReplicaWorldCalls::petOrder(command, targetActorId, targetDistance));
    }
}

bool OutdoorWorldRuntime::replicaWorldCall(std::vector<uint8_t> call)
{
    if (!m_replicaDryRun)
    {
        m_replicaWorldCalls.push_back(std::move(call));
    }

    return true;
}

std::vector<std::vector<uint8_t>> OutdoorWorldRuntime::takeReplicaWorldCalls()
{
    return std::exchange(m_replicaWorldCalls, {});
}

void OutdoorWorldRuntime::setReplicaDryRun(bool dryRun)
{
    m_replicaDryRun = dryRun;
}

void OutdoorWorldRuntime::predictReplicaMeleeDamage(size_t actorIndex, int damage, bool critical)
{
    if (m_replicaDryRun || actorIndex >= m_mapActors.size() || damage <= 0)
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const int previousHp = actor.currentHp;
    actor.currentHp = std::max(0, actor.currentHp - damage);
    m_combatFeedbackEvents.push_back(
        GameplayCombatFeedbackEvent{
            .actorIndex = actorIndex,
            .damage = damage,
            .x = actor.preciseX,
            .y = actor.preciseY,
            .z = actor.preciseZ,
            .height = static_cast<float>(actor.height),
            .killed = previousHp > 0 && actor.currentHp <= 0,
            .critical = critical,
        });
}

void OutdoorWorldRuntime::noteReplicaPositionTrigger(const ReplicaPositionTrigger &trigger)
{
    m_replicaPositionTriggers.push_back(trigger);
}

std::vector<ReplicaPositionTrigger> OutdoorWorldRuntime::takeReplicaPositionTriggers()
{
    return std::exchange(m_replicaPositionTriggers, {});
}

bool OutdoorWorldRuntime::executeReplicaPositionTrigger(
    const ReplicaPositionTrigger &trigger,
    const GameplayPlayerBody &body)
{
    if (trigger.kind != ReplicaPositionTrigger::Kind::OutdoorFace || m_pOutdoorMapData == nullptr
        || trigger.first >= m_pOutdoorMapData->bmodels.size()
        || trigger.second >= m_pOutdoorMapData->bmodels[trigger.first].faces.size())
    {
        return false;
    }

    const OutdoorBModelFace &face = m_pOutdoorMapData->bmodels[trigger.first].faces[trigger.second];

    if (!hasFaceAttribute(face.attributes, FaceAttribute::PressurePlate) || face.cogTriggeredNumber == 0)
    {
        return false;
    }

    setPendingEventSourcePoint(GameplayWorldPoint{.x = body.x, .y = body.y, .z = body.footZ});
    size_t previousMessageCount = 0;

    if (!executeMapEvent(face.cogTriggeredNumber, previousMessageCount, std::nullopt))
    {
        setPendingEventSourcePoint(std::nullopt);
        return false;
    }

    return true;
}

size_t OutdoorWorldRuntime::healthPlayerCountFor(const MapActorState &actor) const
{
    return actor.summonerMemberIndex >= 0 ? 1 : m_monsterHealthPlayerCount;
}

void OutdoorWorldRuntime::resizeMonstersForPlayers(size_t playerCount)
{
    const size_t previousPlayerCount = m_monsterHealthPlayerCount;
    m_monsterHealthPlayerCount = std::max<size_t>(1, playerCount);

    if (m_monsterHealthPlayerCount == previousPlayerCount)
    {
        return;
    }

    for (MapActorState &actor : m_mapActors)
    {
        // What a player summoned is never sized.
        if (actor.isDead || actor.maxHp <= 0 || actor.summonerMemberIndex >= 0)
        {
            continue;
        }

        // The ruleset's own number, sized for the new count; the actor keeps the share of health it has left.
        const int maxHp = MonsterRules::healthForPlayers(
            m_monsterHealthPlayerCount, MonsterRules::healthWithoutPlayers(previousPlayerCount, actor.maxHp));

        if (actor.currentHp > 0)
        {
            actor.currentHp = std::max(1, int(std::lround(float(actor.currentHp) * float(maxHp) / float(actor.maxHp))));
        }

        actor.maxHp = maxHp;

        if (actor.rulesetFacts.maxHp > 0)
        {
            actor.rulesetFacts.maxHp = maxHp;
        }
    }
}

void OutdoorWorldRuntime::refreshRulesetMonster(MapActorState &actor)
{
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

    if (pStats == nullptr)
    {
        return;
    }

    GameplayBolsterRuntimeContext context = monsterRulesContext();
    context.playerCount = healthPlayerCountFor(actor);
    context.pExistingFacts = &actor.rulesetFacts;
    const GameplayMonsterBolsterResult bolster = gameRulesFor(m_pParty).monsters.resolveMonster(
        context,
        *pStats,
        resolveMonsterEntry(*m_pMonsterTable, actor.monsterId, pStats));
    // Keep the share of health the actor has left.
    const int previousMaxHp = actor.rulesetFacts.maxHp > 0 ? actor.rulesetFacts.maxHp : actor.maxHp;
    const float healthFraction = previousMaxHp > 0 ? float(actor.currentHp) / float(previousMaxHp) : 1.0f;
    actor.maxHp = bolster.maxHp;
    actor.currentHp = actor.currentHp > 0 ? std::max(1, int(std::lround(healthFraction * float(bolster.maxHp)))) : 0;
    actor.armorClass = bolster.armorClass;
    actor.moveSpeed = bolster.moveSpeed;
    actor.calmMoveSpeed = bolster.calmMoveSpeed;
    actor.attack1DamageDiceRolls = bolster.attack1DamageDiceRolls;
    actor.attack1DamageDiceSides = bolster.attack1DamageDiceSides;
    actor.attack1DamageBonus = bolster.attack1DamageBonus;
    actor.attack2DamageDiceRolls = bolster.attack2DamageDiceRolls;
    actor.attack2DamageDiceSides = bolster.attack2DamageDiceSides;
    actor.attack2DamageBonus = bolster.attack2DamageBonus;
    actor.spell1SkillLevel = bolster.spell1SkillLevel;
    actor.spell1SkillMastery = bolster.spell1SkillMastery;
    actor.spell2SkillLevel = bolster.spell2SkillLevel;
    actor.spell2SkillMastery = bolster.spell2SkillMastery;
    // Rules may give or take abilities with the difficulty (MAW's Hell ranged attack).
    applyOutdoorBolsterAbilityOverrides(actor, bolster, m_pSpellTable);
    actor.rulesetFacts = bolster.rulesetFacts;
}

void OutdoorWorldRuntime::attachPartyMissileHoming(
    uint32_t firstProjectileId,
    uint32_t sourcePartyMemberIndex,
    std::optional<size_t> targetActorIndex,
    float aimZ,
    bool weaponHoming,
    bool retarget)
{
    const float rulesTurnRate = gameRulesFor(m_pParty).combat.partyMissileHomingTurnRate();
    // An Arcane missile turns at its own rate, so its volley curves in (ArcaneSpell::missileWeaveAim).
    const float turnRate = retarget ? ArcaneSpell::MissilesTurnRadiansPerSecond
                                    : std::max(rulesTurnRate, weaponHoming ? WeaponHomingRadiansPerSecond : 0.0f);

    if (!targetActorIndex || turnRate <= 0.0f || *targetActorIndex >= m_mapActors.size())
    {
        return;
    }

    const MapActorState &actor = m_mapActors[*targetActorIndex];
    const float aimHeight = aimZ - actor.preciseZ;
    GameplayProjectileService::ProjectileHoming homing = {};
    homing.targetKind = GameplayProjectileService::ProjectileHoming::TargetKind::Actor;
    homing.targetActorIndex = *targetActorIndex;
    homing.targetActorId = actor.actorId;
    homing.targetAimHeight = aimHeight > 0.0f && aimHeight <= float(actor.height) ? aimHeight : 0.0f;
    homing.turnRadiansPerSecond = turnRate;
    // A weapon's homing lets go after a while; the ruleset's lasts the whole flight.
    homing.maxSeconds = rulesTurnRate > 0.0f ? 0.0f : WeaponHomingSeconds;
    // A missile that turns on another monster when its own is gone (Arcane Missiles) homes its whole flight.
    homing.maxSeconds = rulesTurnRate > 0.0f || retarget ? 0.0f : WeaponHomingSeconds;
    homing.retarget = retarget;
    projectileService().attachPartyHoming(firstProjectileId, sourcePartyMemberIndex, homing);
}

bool OutdoorWorldRuntime::mapKillProgress(MapKillProgress &progress) const
{
    if (m_pMonsterTable == nullptr)
    {
        return false;
    }

    progress = {};
    progress.mapFileName = m_map.fileName;
    progress.continentId = m_map.mergedContinentId;

    const MonsterRules &monsterRules = gameRulesFor(m_pParty).monsters;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

        if (pStats == nullptr || !monsterRules.countsForMapCompletion(m_map, *pStats))
        {
            continue;
        }

        // A risen monster counts as slain, alive or not (MAW's NameId > 300, zzMaw-Monsters.lua:2600).
        if (actor.isDead || actor.currentHp <= 0 || actor.rulesetFacts.risen)
        {
            ++progress.slainMonsters;
            ++progress.countedMonsters;
        }
        else if (actor.hostileToParty)
        {
            ++(actor.isInvisible ? progress.hiddenMonsters : progress.countedMonsters);
            progress.remainingActors.push_back(actorIndex);
        }
        else
        {
            continue;
        }

        progress.monsterLevelSum += actor.rulesetFacts.level > 0 ? actor.rulesetFacts.level : pStats->level;
        ++progress.levelledMonsters;
    }

    return true;
}

void OutdoorWorldRuntime::rewardRulesetMapProgress()
{
    MapKillProgress progress;

    if (m_pParty == nullptr || !mapKillProgress(progress))
    {
        return;
    }

    const std::string message = m_pParty->rules().experience.rewardMapProgress(*m_pParty, progress);
    EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    if (!message.empty() && pEventRuntimeState != nullptr)
    {
        pEventRuntimeState->statusMessages.push_back(message);
    }
}

MonsterKillReward OutdoorWorldRuntime::killReward(
    const MapActorState &actor,
    const MonsterTable::MonsterStatsEntry &stats) const
{
    MonsterKillReward reward;
    reward.baseExperience = stats.experience;
    reward.baseHitPoints = stats.hitPoints;
    reward.monsterId = int16_t(stats.id);
    reward.bolsterRewardMultiplier = actor.bolsterRewardMultiplier;
    // The rules that weigh a kill read the monster's health without the players' share.
    const size_t healthPlayerCount = healthPlayerCountFor(actor);
    reward.maxHp = MonsterRules::healthWithoutPlayers(healthPlayerCount, actor.maxHp);
    reward.facts = actor.rulesetFacts;
    reward.facts.maxHp = MonsterRules::healthWithoutPlayers(healthPlayerCount, reward.facts.maxHp);
    reward.continentId = m_map.mergedContinentId;
    reward.partyAlly = outdoorActorFightsForParty(actor);
    return reward;
}

bool OutdoorWorldRuntime::applyPartyAttackToMapActor(
    size_t actorIndex,
    int damage,
    float partyX,
    float partyY,
    float partyZ,
    ShieldAttackTier shieldTier,
    const ShieldHitModifiers &shieldModifiers,
    bool critical,
    bool hitReaction,
    bool melee)
{
    if (actorIndex >= m_mapActors.size() || damage <= 0)
    {
        return false;
    }

    // The monster turns on whoever hurt it (a missile's shooter is named where the missile lands).
    noteActorThreat(actorIndex, actingPlayer());
    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor))
    {
        return false;
    }

    if (actor.usesMm9ActorRules && !actor.canReceiveDamage)
    {
        return true;
    }

    // A Summoner's pet takes the party's hits only under the rules' friendly fire (else the party's missiles and
    // blasts pass it); then it is hurt (its ward first) and neither turns on the party nor rouses anyone.
    if (actor.petKind != SummonedPetKind::None)
    {
        if (!gameRulesFor(m_pParty).combat.harmsPets())
        {
            return false;
        }

        const int petHp = actor.currentHp;
        actor.currentHp = std::max(0, petHp
            - applyActorShieldHit(actorIndex, damage, shieldTier, partyX, partyY, partyZ, shieldModifiers).bodyDamage);

        if (petHp > 0 && actor.currentHp <= 0)
        {
            beginOutdoorActorDeath(actorIndex);
        }
        else if (hitReaction && actor.currentHp < petHp)
        {
            beginMapActorHitReaction(actorIndex, false, true, melee);
        }

        return actor.currentHp != petHp;
    }

    if (!actor.hostileToParty && !actor.questTarget && !gameRulesFor(m_pParty).combat.harmsFriendlyActors())
    {
        return false;
    }

    const bool alertsFriendlyActors = !actor.hostileToParty || actor.angeredByParty;

    // The rules may turn the hit aside (MAW's Swapper bosses).
    if (gameRulesFor(m_pParty).combat.deflectsPartyHit(*this, actorIndex))
    {
        return false;
    }

    if (m_pGameplayActorService != nullptr
        && m_pGameplayActorService->hasPainReflection(buildGameplayActorSpellEffectState(actor))
        && m_pParty != nullptr)
    {
        const int reflected = gameRulesFor(m_pParty).combat.reflectedDamage(
            *m_pParty, m_pParty->activeMemberIndex(), damage, CombatDamageType::Physical);
        m_pParty->applyDamageToActiveMember(reflected, "pain reflection");
    }

    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const bool suppressLowHealthFlee =
        actor.aiState == ActorAiState::Fleeing
        && pStats != nullptr
        && gameplayActorAiTypeFromMonster(pStats->aiType) != GameplayActorAiType::Wimp;

    GameplayActorService fallbackActorService = {};
    const GameplayActorService *pActorService =
        m_pGameplayActorService != nullptr ? m_pGameplayActorService : &fallbackActorService;
    // Whether it fought for the party before the hit breaks its control (MAW reads Ally 9999 at the kill).
    const bool partyAlly = outdoorActorFightsForParty(actor);
    GameplayActorSpellEffectState effectState = buildGameplayActorSpellEffectState(actor);
    pActorService->breakFearAndControlOnPartyDamage(effectState);
    applyGameplayActorSpellEffectState(effectState, actor);

    if (suppressLowHealthFlee)
    {
        actor.suppressLowHealthFlee = true;
    }

    // A monster a Time Stop holds keeps the pose it froze in.
    if (suppressLowHealthFlee && !actorTimeStopped(actor))
    {
        actor.aiState = ActorAiState::Standing;
        actor.animation = ActorAnimation::Standing;
        actor.actionSeconds = 0.0f;
        actor.moveDirectionX = 0.0f;
        actor.moveDirectionY = 0.0f;
    }

    // A raised shield takes the hit (no hit reaction); an exposed body takes energy at the exposed multiplier.
    const GameplayActorShieldHit shieldHit =
        applyActorShieldHit(actorIndex, damage, shieldTier, partyX, partyY, partyZ, shieldModifiers);
    damage = shieldHit.bodyDamage;
    const int shieldDamage = damage > 0 ? 0 : static_cast<int>(std::lround(shieldHit.shieldDamage));
    const int previousHp = actor.currentHp;
    actor.currentHp = std::max(0, actor.currentHp - damage);
    noteMm9ActorHit(actorIndex, ActorAiTargetKind::Party, static_cast<size_t>(-1), previousHp - actor.currentHp);
    int experienceReward = 0;
    faceMapActorReaction(actor, partyX - actor.preciseX, partyY - actor.preciseY);
    // Every party hit sets Nearby, from any distance (MM8 0x4379b8).
    actor.nearby = true;

    const bool died = actor.currentHp <= 0;

    if (!actor.usesMm9ActorRules)
    {
        setMapActorHostileToParty(actorIndex, partyX, partyY, partyZ, false);
        actor.angeredByParty = alertsFriendlyActors;
        actor.provokedByParty = !died;
        // MM8's hit reaction sets hostility type 4 (0x403366) and its faction alert the Aggressor bit (0x439298): it
        // comes for the party from any distance its AI runs at, not only within its relation's range.
        actor.aggressor = true;
        actor.hostilityType = 4;
    }
    else if (!died && !actor.hostileToParty && actor.mm9Civilian)
    {
        startMm9CivilianFlee(actor);
    }
    else if (!died && !actor.hostileToParty && actor.mm9Guard)
    {
        actor.mm9PlayerHitCount = static_cast<uint8_t>(std::min<int>(
            static_cast<int>(actor.mm9PlayerHitCount) + 1,
            std::numeric_limits<uint8_t>::max()));

        if (actor.mm9PlayerHitCount >= Mm9GuardPlayerHitTolerance)
        {
            setMapActorHostileToParty(actorIndex, partyX, partyY, partyZ, false);
        }
    }

    if (died)
    {
        actor.killedByParty = true;
        beginOutdoorActorDeath(actorIndex);
        const bx::Vec3 knockback = actorKnockbackVelocity(
            actor,
            partyX,
            partyY,
            partyZ,
            damage,
            actor.maxHp);
        actor.velocityX = knockback.x;
        actor.velocityY = knockback.y;
        actor.velocityZ = knockback.z;

        if (m_pMonsterTable != nullptr)
        {
            if (const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId))
            {
                applyMonsterKillReputationPenalty(*this, pStats, actor.group);

                if (m_pParty != nullptr)
                {
                    MonsterKillReward reward = killReward(actor, *pStats);
                    reward.partyAlly = reward.partyAlly || partyAlly;
                    experienceReward = static_cast<int>(grantKillExperienceToPlayers(reward));
                    rewardRulesetMapProgress();
                }

                pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_death");
            }
        }
    }
    else
    {
        if (hitReaction && damage > 0 && beginMapActorHitReaction(actorIndex, false, true, melee))
        {
            faceMapActorReaction(actor, partyX - actor.preciseX, partyY - actor.preciseY);
            const bx::Vec3 knockback = actorKnockbackVelocity(
                actor,
                partyX,
                partyY,
                partyZ,
                damage,
                actor.maxHp);
            actor.velocityX = knockback.x;
            actor.velocityY = knockback.y;
            actor.velocityZ = knockback.z;
        }

    }

    if (damage > 0 || shieldDamage > 0)
    {
        m_combatFeedbackEvents.push_back(
            GameplayCombatFeedbackEvent{
                .actorIndex = actorIndex,
                .damage = damage,
                .shieldDamage = shieldDamage,
                .experience = experienceReward,
                .x = actor.preciseX,
                .y = actor.preciseY,
                .z = actor.preciseZ,
                .height = static_cast<float>(actor.height),
                .killed = previousHp > 0 && actor.currentHp <= 0,
                .critical = critical,
            });
    }

    if (!actor.usesMm9ActorRules)
    {
        aggroNearbyMapActorFaction(actorIndex, alertsFriendlyActors, partyX, partyY, partyZ);
    }
    return true;
}

bool OutdoorWorldRuntime::applyPartyAttackMeleeDamage(
    size_t actorIndex,
    int damage,
    const GameplayWorldPoint &source,
    ShieldAttackTier shieldTier,
    const ShieldHitModifiers &shieldModifiers,
    bool critical,
    bool hitReaction,
    uint32_t weaponItemId)
{
    // Outdoor maps have no MonsterDamage hook yet (E11's outdoor half).
    (void)weaponItemId;

    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        predictReplicaMeleeDamage(actorIndex, damage, critical);
        return replicaWorldCall(
            ReplicaWorldCalls::meleeDamage(
                actorIndex, damage, source, shieldTier, shieldModifiers, critical, hitReaction));
    }

    return applyPartyAttackToMapActor(
        actorIndex, damage, source.x, source.y, source.z, shieldTier, shieldModifiers, critical, hitReaction, true);
}

bool OutdoorWorldRuntime::applyPartyAttackMeleeBModelDamage(size_t bModelIndex, int damage)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::meleeBModelDamage(bModelIndex, damage));
    }

    const auto destructibleIterator = m_outdoorDestructibleSourceObjectByBModel.find(bModelIndex);
    return destructibleIterator != m_outdoorDestructibleSourceObjectByBModel.end()
        && damageOutdoorDestructible(destructibleIterator->second, damage);
}

bool OutdoorWorldRuntime::isPartyAttackMeleeBModelTarget(size_t bModelIndex) const
{
    // Standing and taking damage (damageOutdoorDestructible's conditions).
    const auto destructibleIterator = m_outdoorDestructibleSourceObjectByBModel.find(bModelIndex);

    if (destructibleIterator == m_outdoorDestructibleSourceObjectByBModel.end() || m_pOutdoorMapData == nullptr)
    {
        return false;
    }

    const auto definitionIterator = m_outdoorDestructibleDefinitionBySourceObject.find(destructibleIterator->second);
    const RuntimeDestructibleState *pState = outdoorDestructibleState(destructibleIterator->second);
    return definitionIterator != m_outdoorDestructibleDefinitionBySourceObject.end()
        && !m_pOutdoorMapData->destructibles[definitionIterator->second].triggerDestroyOnly
        && pState != nullptr && !pState->destroyed && pState->damageEnabled;
}

bool OutdoorWorldRuntime::isOutdoorDestructibleBModel(size_t bModelIndex) const
{
    return m_outdoorDestructibleSourceObjectByBModel.contains(bModelIndex);
}

std::vector<GameplayCombatFeedbackEvent> OutdoorWorldRuntime::drainCombatFeedbackEvents()
{
    std::vector<GameplayCombatFeedbackEvent> events = std::move(m_combatFeedbackEvents);
    m_combatFeedbackEvents.clear();
    return events;
}

bool OutdoorWorldRuntime::stunActor(size_t actorIndex, float seconds)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::stunActor(actorIndex, seconds));
    }

    if (actorIndex >= m_mapActors.size() || seconds <= 0.0f)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor) || actor.currentHp <= 0
        || (actor.usesMm9ActorRules && !actor.canReceiveDamage))
    {
        return false;
    }

    actor.stunRemainingSeconds = std::max(actor.stunRemainingSeconds, seconds);
    actor.aiState = ActorAiState::Stunned;
    actor.animation = ActorAnimation::GotHit;
    actor.actionSeconds = std::max(actor.actionSeconds, actor.stunRemainingSeconds);
    return true;
}

bool OutdoorWorldRuntime::applyActorArcaneEffect(size_t actorIndex, const GameplayActorArcaneEffect &effect)
{
    // A guest's trial cast changes nothing; a guest never lays one itself: the host's actor record brings it.
    if (m_replicaDryRun)
    {
        return true;
    }

    if (m_replica || actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor) || actor.currentHp <= 0)
    {
        return false;
    }

    GameplayActorSpellEffectState state = buildGameplayActorSpellEffectState(actor);
    const bool applied = GameplayActorService::applyArcaneEffect(state, effect);
    applyGameplayActorSpellEffectState(state, actor);
    return applied;
}

bool OutdoorWorldRuntime::debuffActor(size_t actorIndex, GameplayActorHitDebuff debuff, float seconds, float power)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::debuffActor(actorIndex, debuff, seconds, power));
    }

    if (actorIndex >= m_mapActors.size() || seconds <= 0.0f)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor) || actor.currentHp <= 0
        || (actor.usesMm9ActorRules && !actor.canReceiveDamage))
    {
        return false;
    }

    if (debuff == GameplayActorHitDebuff::DarkGrasp)
    {
        actor.darkGraspRemainingSeconds = std::max(actor.darkGraspRemainingSeconds, seconds);
    }
    else if (debuff == GameplayActorHitDebuff::Silence)
    {
        actor.silenceRemainingSeconds = std::max(actor.silenceRemainingSeconds, seconds);
    }
    else if (debuff == GameplayActorHitDebuff::MoveSlow)
    {
        actor.moveSlowRemainingSeconds = std::max(actor.moveSlowRemainingSeconds, seconds);
        actor.moveSlowMultiplier = std::min(actor.moveSlowMultiplier, 1.0f / std::max(1.0f, power));
    }
    else if (debuff == GameplayActorHitDebuff::Demoralize)
    {
        actor.demoralizeRemainingSeconds = std::max(actor.demoralizeRemainingSeconds, seconds);
    }
    else if (debuff == GameplayActorHitDebuff::Fear)
    {
        actor.fearRemainingSeconds = std::max(actor.fearRemainingSeconds, seconds);
        actor.hasDetectedParty = false;
    }
    else
    {
        actor.slowRemainingSeconds = std::max(actor.slowRemainingSeconds, seconds);
        actor.slowMoveMultiplier = std::min(actor.slowMoveMultiplier, 1.0f / std::max(1.0f, power));
        actor.slowRecoveryMultiplier = std::max(actor.slowRecoveryMultiplier, std::max(1.0f, power));
    }

    return true;
}

void OutdoorWorldRuntime::applyPartyAttackMeleeEffects(
    size_t actorIndex,
    const CharacterAttackResult &attack,
    const GameplayWorldPoint &source)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        replicaWorldCall(ReplicaWorldCalls::meleeEffects(actorIndex, attack, source));
        return;
    }

    if (actorIndex >= m_mapActors.size()
        || (!attack.stunTarget
            && !attack.paralyzeTarget
            && !attack.fearTarget
            && !attack.enrageTarget
            && !attack.halveTargetArmorClass))
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    // A raised energy shield took the whole blow: its stun, paralysis and other effects never reach the body (a blow
    // that broke the shield does).
    if (actor.currentHp <= 0
        || actor.aiState == ActorAiState::Dying
        || actor.aiState == ActorAiState::Dead
        || actor.isDead
        || (actor.usesMm9ActorRules && !actor.canReceiveDamage)
        || m_actorShields.shieldPoints(actorIndex) > 0.0f)
    {
        return;
    }

    // A boss's stun or paralysis under Standard rules: MAW's weapon paralysis through diminishing returns; its fear
    // and berserk: MAW's spell durations through diminishing returns.
    CharacterAttackResult blow = attack;
    const GameplayActorModifiers::BossBlowControl bossControl = m_actorModifiers.applyBossBlowCrowdControl(
        blow, actor.monsterId, mapActorKey(mapName(), actorIndex), m_gameMinutes * 2.0);
    const uint32_t skillLevel = std::max<uint32_t>(1, blow.skillLevel);
    const float skillSeconds = static_cast<float>(skillLevel) * 60.0f;

    if (blow.stunTarget)
    {
        actor.stunRemainingSeconds = std::max(
            actor.stunRemainingSeconds, blow.stunSeconds.value_or(0.5f + 0.35f * static_cast<float>(skillLevel)));
        actor.aiState = ActorAiState::Stunned;
        actor.animation = ActorAnimation::GotHit;
        actor.actionSeconds = std::max(actor.actionSeconds, actor.stunRemainingSeconds);
        const bx::Vec3 knockback = actorKnockbackVelocity(
            actor,
            source.x,
            source.y,
            source.z,
            actor.maxHp,
            actor.maxHp);
        actor.velocityX = knockback.x;
        actor.velocityY = knockback.y;
        actor.velocityZ = knockback.z;
    }

    if (blow.paralyzeTarget)
    {
        actor.paralyzeRemainingSeconds =
            std::max(actor.paralyzeRemainingSeconds, blow.paralyzeSeconds.value_or(skillSeconds));
    }

    if (blow.fearTarget)
    {
        actor.fearRemainingSeconds =
            std::max(actor.fearRemainingSeconds, bossControl.fearSeconds.value_or(skillSeconds));
    }

    if (blow.enrageTarget)
    {
        actor.controlMode = ActorControlMode::Berserk;
        actor.controlRemainingSeconds =
            std::max(actor.controlRemainingSeconds, bossControl.berserkSeconds.value_or(skillSeconds));
    }

    if (blow.halveTargetArmorClass)
    {
        actor.armorClassHalvedRemainingSeconds = std::max(actor.armorClassHalvedRemainingSeconds, skillSeconds);
    }
}

bool OutdoorWorldRuntime::spawnPartyAttackProjectile(const GameplayPartyAttackProjectileRequest &request)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::attackProjectile(request));
    }

    PartyProjectileRequest worldRequest = {};
    worldRequest.sourcePartyMemberIndex = static_cast<uint32_t>(request.sourcePartyMemberIndex);
    worldRequest.objectId = request.objectId;
    worldRequest.impactObjectId = request.impactObjectId;
    worldRequest.impactSoundId = request.impactSoundId;
    worldRequest.damage = request.damage;
    worldRequest.attackBonus = request.attackBonus;
    worldRequest.useActorHitChance = request.useActorHitChance;
    worldRequest.damageType = request.damageType;
    worldRequest.shieldTier = request.shieldTier;
    worldRequest.shieldModifiers = request.shieldModifiers;
    worldRequest.weakerOfPhysicalAndFire = request.weakerOfPhysicalAndFire;
    worldRequest.infusionDamage = request.infusionDamage;
    worldRequest.infusionType = request.infusionType;
    worldRequest.explosionRadius = request.explosionRadius;
    worldRequest.blastMinimumDamage = request.blastMinimumDamage;
    worldRequest.blastMaximumDamage = request.blastMaximumDamage;
    worldRequest.critical = request.critical;
    worldRequest.chainCount = request.chainCount;
    worldRequest.chainShare = request.chainShare;
    worldRequest.chainRadius = request.chainRadius;
    worldRequest.hitCredit = request.hitCredit;
    worldRequest.quietBlast = request.quietBlast;
    worldRequest.sourceX = request.source.x;
    worldRequest.sourceY = request.source.y;
    worldRequest.sourceZ = request.source.z;
    worldRequest.targetX = request.target.x;
    worldRequest.targetY = request.target.y;
    worldRequest.targetZ = request.target.z;
    const uint32_t firstProjectileId = projectileService().nextProjectileId();
    const bool spawned = spawnPartyProjectile(worldRequest);

    if (spawned)
    {
        attachPartyMissileHoming(firstProjectileId, worldRequest.sourcePartyMemberIndex, request.targetActorIndex,
            request.target.z, request.homing);
    }

    return spawned;
}

bool OutdoorWorldRuntime::castPartyAttackSpell(const GameplayPartyAttackSpellRequest &request)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::attackSpell(request));
    }

    SpellCastRequest worldRequest = {};
    worldRequest.sourceKind = RuntimeSpellSourceKind::Party;
    worldRequest.sourceId = static_cast<uint32_t>(request.sourcePartyMemberIndex + 1);
    worldRequest.sourcePartyMemberIndex = static_cast<uint32_t>(request.sourcePartyMemberIndex);
    worldRequest.ability = MonsterAttackAbility::Spell1;
    worldRequest.spellId = request.spellId;
    worldRequest.skillLevel = request.skillLevel;
    worldRequest.skillMastery = request.skillMastery;
    worldRequest.damage = request.damage;
    worldRequest.attackBonus = request.attackBonus;
    worldRequest.useActorHitChance = request.useActorHitChance;
    worldRequest.sourceX = request.source.x;
    worldRequest.sourceY = request.source.y;
    worldRequest.sourceZ = request.source.z;
    worldRequest.targetX = request.target.x;
    worldRequest.targetY = request.target.y;
    worldRequest.targetZ = request.target.z;
    return castPartySpell(worldRequest);
}

void OutdoorWorldRuntime::recordPartyAttackWorldResult(
    std::optional<size_t> actorIndex,
    bool attacked,
    bool actionPerformed,
    bool missed)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        replicaWorldCall(ReplicaWorldCalls::attackResult(actorIndex, attacked, actionPerformed, missed));
    }

    if (actorIndex && actionPerformed && *actorIndex < m_mapActors.size())
    {
        const MapActorState &actor = m_mapActors[*actorIndex];
        m_combatFeedbackEvents.push_back(
            GameplayCombatFeedbackEvent{
                .actorIndex = *actorIndex,
                .damage = 0,
                .experience = 0,
                .x = actor.preciseX,
                .y = actor.preciseY,
                .z = actor.preciseZ,
                .height = static_cast<float>(actor.height),
                .killed = false,
                .miss = missed,
            });
    }

    if (!m_eventRuntimeState)
    {
        return;
    }

    if (actorIndex)
    {
        m_eventRuntimeState->lastActivationResult =
            attacked
                ? "actor " + std::to_string(*actorIndex) + " hit by party"
                : "actor " + std::to_string(*actorIndex) + " attacked by party";
        return;
    }

    m_eventRuntimeState->lastActivationResult =
        actionPerformed
            ? "party attack released"
            : "party attack failed";
}

bool OutdoorWorldRuntime::worldInteractionReady() const
{
    return m_pOutdoorMapData != nullptr;
}

bool OutdoorWorldRuntime::worldInspectModeActive() const
{
    return m_pInteractionView != nullptr && OutdoorInteractionController::worldInspectModeActive(*m_pInteractionView);
}

GameplayWorldPickRequest OutdoorWorldRuntime::buildWorldPickRequest(const GameplayWorldPickRequestInput &input) const
{
    if (m_pInteractionView == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::buildWorldPickRequest(*m_pInteractionView, input);
}

std::optional<GameplayHeldItemDropRequest> OutdoorWorldRuntime::buildHeldItemDropRequest() const
{
    if (m_pInteractionView == nullptr)
    {
        return std::nullopt;
    }

    return OutdoorInteractionController::buildHeldItemDropRequest(*m_pInteractionView);
}

GameplayPartyAttackFrameInput OutdoorWorldRuntime::buildPartyAttackFrameInput(
    const GameplayWorldPickRequest &pickRequest) const
{
    if (m_pInteractionView == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::buildPartyAttackFrameInput(*m_pInteractionView, pickRequest);
}

std::optional<size_t> OutdoorWorldRuntime::spellActionHoveredActorIndex() const
{
    if (m_pInteractionView == nullptr)
    {
        return std::nullopt;
    }

    const std::optional<size_t> actorIndex =
        OutdoorInteractionController::resolveSpellActionHoveredActorIndex(*m_pInteractionView);

    if (!actorIndex || !partyAttackActorHasLineOfSight(*actorIndex))
    {
        return std::nullopt;
    }

    return actorIndex;
}

std::vector<size_t> OutdoorWorldRuntime::spellActionVisibleHostileActorIndices() const
{
    if (m_pInteractionView == nullptr || m_pPartyRuntime == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::resolveVisibleHostileActorIndices(
        *m_pInteractionView,
        partyX(),
        partyY(),
        partyFootZ() + 96.0f);
}

std::optional<bx::Vec3> OutdoorWorldRuntime::spellActionActorTargetPoint(size_t actorIndex) const
{
    if (m_pInteractionView == nullptr)
    {
        return std::nullopt;
    }

    return OutdoorInteractionController::resolveSpellActionActorTargetPoint(*m_pInteractionView, actorIndex);
}

std::optional<bx::Vec3> OutdoorWorldRuntime::spellActionGroundTargetPoint(float screenX, float screenY) const
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return std::nullopt;
    }

    return OutdoorInteractionController::resolveQuickCastCursorTargetPoint(*m_pInteractionView, screenX, screenY);
}

bool OutdoorWorldRuntime::applyDirectSpellImpactToMapActor(
    size_t actorIndex,
    uint32_t spellId,
    float partyX,
    float partyY,
    float partyZ,
    uint32_t sourcePartyMemberIndex,
    const GameplayActorService::DirectSpellImpactResult &impact,
    bool critical,
    bool execution)
{
    if (actorIndex >= m_mapActors.size()
        || impact.disposition != GameplayActorService::DirectSpellImpactDisposition::ApplyDamage)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (impact.visualKind == GameplayActorService::DirectSpellImpactVisualKind::ActorCenter)
    {
        spawnImmediateSpellVisual(
            spellId,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + static_cast<float>(actor.height) * 0.5f,
            impact.centerVisual,
            impact.preferImpactObject,
            actorIndex);
    }
    else if (impact.visualKind == GameplayActorService::DirectSpellImpactVisualKind::ActorUpperBody)
    {
        spawnImmediateSpellVisual(
            spellId,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + static_cast<float>(actor.height) * 0.8f,
            impact.centerVisual,
            impact.preferImpactObject,
            actorIndex);
    }

    int appliedDamage = impact.damage;
    double weaponShare = 0.0;
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const CombatDamageType damageType = GameMechanics::spellCombatDamageType(spellId, m_pSpellTable);

    if (pStats != nullptr && !execution)
    {
        std::mt19937 rng(
            actor.actorId
            ^ spellId * 3266489917u
            ^ static_cast<uint32_t>(std::max(0, impact.damage)));
        PartyMissileSource spellSource{
            m_pParty != nullptr ? m_pParty->member(sourcePartyMemberIndex) : nullptr,
            m_pItemTable,
            spellId,
            actor.currentHp,
            GameplayProjectileService::monsterDamageResistances(*pStats)};
        spellSource.pParty = m_pParty;
        spellSource.attackerMemberIndex = sourcePartyMemberIndex;
        spellSource.targetEdgeDistance = partyEdgeDistance(partyX, partyY, actor);
        spellSource.arcane = GameplayActorService::arcaneHitModifiers(actor.arcane);
        appliedDamage = resolveDamageToMonster(
            gameRulesFor(m_pParty).combat,
            impact.damage,
            damageType,
            monsterResistanceForDamageType(*pStats, damageType),
            monsterHourOfPowerResistanceBonus(actor),
            rng,
            actor.rulesetFacts,
            {},
            spellSource,
            &weaponShare);
    }

    const int beforeHp = actor.currentHp;
    const Character *pCaster = m_pParty != nullptr ? m_pParty->member(sourcePartyMemberIndex) : nullptr;
    ShieldHitModifiers shieldModifiers =
        pCaster != nullptr ? GameMechanics::spellShieldModifiers(*pCaster) : ShieldHitModifiers{};

    // Spell Reaver breaks energy shields (ArcaneSpellRules.h).
    if (isSpellId(spellId, SpellId::ArcaneSpellReaver))
    {
        shieldModifiers.shieldDamageMultiplier *= ArcaneSpell::ReaverShieldDamageMultiplier;
    }

    const bool applied = applyPartyAttackToMapActor(actorIndex, appliedDamage, partyX, partyY, partyZ,
        ShieldAttackTier::Spell, shieldModifiers, critical);

    if (applied && m_pGameplayCombatController != nullptr)
    {
        m_pGameplayCombatController->recordPartyProjectileActorImpact(
            0,
            sourcePartyMemberIndex,
            actor.actorId,
            appliedDamage,
            damageType,
            static_cast<int>(spellId),
            true,
            beforeHp > 0 && actor.currentHp <= 0,
            critical,
            nullptr,
            appliedDamage * weaponShare,
            CombatDamageType::Physical,
            execution);
    }

    return applied;
}

bool OutdoorWorldRuntime::applyPartySpellToMapActor(
    size_t actorIndex,
    uint32_t spellId,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    int damage,
    float partyX,
    float partyY,
    float partyZ,
    uint32_t sourcePartyMemberIndex,
    bool critical,
    bool execution)
{
    if (actorIndex >= m_mapActors.size() || m_pSpellTable == nullptr)
    {
        return false;
    }

    const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(spellId));

    if (pSpellEntry == nullptr)
    {
        return false;
    }

    // A guest's game trying a cast it then asks the host for: the map is the host's to change, and the try leaves
    // its copy as it is.
    if (m_replicaDryRun)
    {
        return true;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    const std::string &spellName = pSpellEntry->normalizedName;

    if (length3d(partyX - actor.preciseX, partyY - actor.preciseY, partyZ - actor.preciseZ) - float(actor.radius)
        > partyHitReach())
    {
        return false;
    }

    if (spellName == "reanimate")
    {
        if (actor.isInvisible
            || (!actor.isDead
                && actor.currentHp > 0
                && actor.aiState != ActorAiState::Dying
                && actor.aiState != ActorAiState::Dead))
        {
            return false;
        }

        const int targetMonsterLevel =
            skillMastery == SkillMastery::Grandmaster
                ? static_cast<int>(5 * skillLevel)
                : skillMastery == SkillMastery::Master
                ? static_cast<int>(4 * skillLevel)
                : skillMastery == SkillMastery::Expert
                ? static_cast<int>(3 * skillLevel)
                : static_cast<int>(2 * skillLevel);

        spawnImmediateSpellVisual(
            spellId,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ + static_cast<float>(actor.height) * 0.8f,
            false,
            false);

        const MonsterTable::MonsterStatsEntry *pStats =
            m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

        if (pStats != nullptr && pStats->level > targetMonsterLevel)
        {
            return true;
        }

        return resurrectMapActor(actorIndex, targetMonsterLevel * 10, true);
    }

    if (isActorUnavailableForCombat(actor))
    {
        return false;
    }

    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

    const auto spawnTargetDebuffParticles = [this, spellId, actorIndex, &actor, partyX, partyY]()
    {
        if (m_pWorldFxSystem == nullptr)
        {
            return;
        }

        const uint32_t seed =
            actor.actorId * 2246822519u
            ^ spellId * 3266489917u
            ^ projectileService().allocateProjectileImpactId();
        m_pWorldFxSystem->spawnPartyActorDebuffFx(
            spellId,
            seed,
            actorIndex,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ,
            static_cast<float>(actor.height),
            partyX,
            partyY);
    };

    GameplayActorService fallbackActorService = {};
    const GameplayActorService *pActorService = m_pGameplayActorService;

    if (pActorService == nullptr)
    {
        fallbackActorService.bindTables(m_pMonsterTable, m_pSpellTable);
        pActorService = &fallbackActorService;
    }

    if (pActorService != nullptr)
    {
        const GameplayActorService::DirectSpellImpactResult directImpact =
            pActorService->resolveDirectSpellImpact(
                spellId,
                skillLevel,
                damage,
                pActorService->actorLooksUndead(actor.monsterId));

        if (directImpact.disposition == GameplayActorService::DirectSpellImpactDisposition::Rejected)
        {
            return false;
        }

        if (directImpact.disposition == GameplayActorService::DirectSpellImpactDisposition::ApplyDamage)
        {
            return applyDirectSpellImpactToMapActor(
                actorIndex,
                spellId,
                partyX,
                partyY,
                partyZ,
                sourcePartyMemberIndex,
                directImpact,
                critical,
                execution);
        }

        const bool baselineHostileToParty = actor.hostileToParty;
        GameplayActorSpellEffectState effectState = buildGameplayActorSpellEffectState(actor);
        const int spellResistance = pStats != nullptr
            ? monsterResistanceForDamageType(*pStats, GameMechanics::spellCombatDamageType(spellId, m_pSpellTable))
            : 0;
        const GameplayActorService::SharedSpellEffectResult effectResult =
            pActorService->tryApplySharedSpellEffect(
                spellId,
                skillLevel,
                skillMastery,
                pActorService->actorLooksUndead(actor.monsterId),
                baselineHostileToParty,
                spellResistance,
                effectState,
                partyCrowdControlSeconds(
                    m_pParty,
                    sourcePartyMemberIndex,
                    spellId,
                    skillLevel,
                    skillMastery,
                    spellResistance,
                    actor.rulesetFacts,
                    pStats != nullptr ? pStats->level : 0,
                    pActorService->actorLooksUndead(actor.monsterId),
                    mapName(),
                    actorIndex,
                    m_gameMinutes,
                    m_actorModifiers.bossCrowdControl(actor.monsterId),
                    &m_actorModifiers.crowdControlHistory()));

        if (effectResult.disposition == GameplayActorService::SharedSpellDisposition::Rejected)
        {
            return false;
        }

        if (effectResult.disposition == GameplayActorService::SharedSpellDisposition::Applied)
        {
            applyGameplayActorSpellEffectState(effectState, actor);

            const auto resetActorMotion =
                [&actor]()
            {
                actor.aiState = ActorAiState::Standing;
                actor.animation = ActorAnimation::Standing;
                actor.animationTimeTicks = 0.0f;
                actor.actionSeconds = 0.0f;
                actor.moveDirectionX = 0.0f;
                actor.moveDirectionY = 0.0f;
                actor.velocityX = 0.0f;
                actor.velocityY = 0.0f;
                actor.velocityZ = 0.0f;
                actor.attackImpactTriggered = false;
            };

            // A monster a Time Stop holds takes the effect but keeps the pose it froze in.
            if (actorTimeStopped(actor))
            {
                spawnTargetDebuffParticles();
                return true;
            }

            switch (effectResult.effectKind)
            {
                case GameplayActorService::SharedSpellEffectKind::Stun:
                {
                    actor.aiState = ActorAiState::Stunned;
                    actor.animation = ActorAnimation::GotHit;
                    actor.actionSeconds = std::max(actor.actionSeconds, actor.stunRemainingSeconds);
                    faceMapActorReaction(actor, partyX - actor.preciseX, partyY - actor.preciseY);
                    break;
                }

                case GameplayActorService::SharedSpellEffectKind::Paralyze:
                case GameplayActorService::SharedSpellEffectKind::Control:
                {
                    resetActorMotion();
                    break;
                }

                case GameplayActorService::SharedSpellEffectKind::Fear:
                {
                    if (spellName == "fear")
                    {
                        const float deltaX = actor.preciseX - partyX;
                        const float deltaY = actor.preciseY - partyY;
                        const float horizontalLength = std::sqrt(deltaX * deltaX + deltaY * deltaY);

                        if (!actor.anchored && horizontalLength > 0.01f)
                        {
                            const float pushStrength = 160.0f + 8.0f * static_cast<float>(skillLevel);
                            actor.velocityX = (deltaX / horizontalLength) * pushStrength;
                            actor.velocityY = (deltaY / horizontalLength) * pushStrength;
                        }

                        actor.animation = ActorAnimation::GotHit;
                        actor.actionSeconds = std::max(actor.actionSeconds, 0.3f);
                    }
                    else
                    {
                        resetActorMotion();
                    }

                    break;
                }

                case GameplayActorService::SharedSpellEffectKind::Blind:
                {
                    actor.animation = ActorAnimation::GotHit;
                    break;
                }

                case GameplayActorService::SharedSpellEffectKind::Slow:
                case GameplayActorService::SharedSpellEffectKind::Shrink:
                case GameplayActorService::SharedSpellEffectKind::DarkGrasp:
                case GameplayActorService::SharedSpellEffectKind::DispelMagic:
                case GameplayActorService::SharedSpellEffectKind::None:
                default:
                {
                    break;
                }
            }

            spawnTargetDebuffParticles();

            return true;
        }
    }

    if (spellName == "fear" || spellName == "wing buffet")
    {
        if (spellName == "fear")
        {
            actor.fearRemainingSeconds = std::max(
                actor.fearRemainingSeconds,
                skillMastery == SkillMastery::Expert
                    ? minutesToSeconds(5.0f + static_cast<float>(skillLevel))
                    : minutesToSeconds(3.0f + static_cast<float>(skillLevel)));
            actor.hasDetectedParty = false;
            spawnTargetDebuffParticles();
        }

        const float deltaX = actor.preciseX - partyX;
        const float deltaY = actor.preciseY - partyY;
        const float horizontalLength = std::sqrt(deltaX * deltaX + deltaY * deltaY);

        if (!actor.anchored && horizontalLength > 0.01f)
        {
            const float pushStrength =
                spellName == "wing buffet"
                    ? 320.0f + 24.0f * static_cast<float>(skillLevel)
                    : 160.0f + 8.0f * static_cast<float>(skillLevel);
            actor.velocityX = (deltaX / horizontalLength) * pushStrength;
            actor.velocityY = (deltaY / horizontalLength) * pushStrength;
        }

        if (!actorTimeStopped(actor))
        {
            actor.animation = ActorAnimation::GotHit;
            actor.actionSeconds = std::max(actor.actionSeconds, 0.3f);
        }

        return true;
    }

    return false;
}

bool OutdoorWorldRuntime::spawnImmediateSpellVisual(
    uint32_t spellId,
    float x,
    float y,
    float z,
    bool centerVertically,
    bool preferImpactObject,
    size_t targetActorIndex)
{
    if (m_pSpellTable == nullptr || m_pObjectTable == nullptr)
    {
        return false;
    }

    const SpellEntry *pSpellEntry = m_pSpellTable->findById(static_cast<int>(spellId));

    if (pSpellEntry == nullptr)
    {
        return false;
    }

    ResolvedProjectileDefinition definition = {};

    if (!resolveSpellDefinition(*pSpellEntry, *m_pObjectTable, definition))
    {
        return false;
    }

    uint16_t effectDescriptionId = preferImpactObject ? definition.impactObjectDescriptionId : definition.objectDescriptionId;
    uint16_t effectSpriteId = preferImpactObject ? definition.impactObjectSpriteId : definition.objectSpriteId;
    std::string effectObjectName = preferImpactObject ? definition.impactObjectName : definition.objectName;
    std::string effectSpriteName = preferImpactObject ? definition.impactObjectSpriteName : definition.objectSpriteName;

    if (effectDescriptionId == 0)
    {
        effectDescriptionId = preferImpactObject ? definition.objectDescriptionId : definition.impactObjectDescriptionId;
        effectSpriteId = preferImpactObject ? definition.objectSpriteId : definition.impactObjectSpriteId;
        effectObjectName = preferImpactObject ? definition.objectName : definition.impactObjectName;
        effectSpriteName = preferImpactObject ? definition.objectSpriteName : definition.impactObjectSpriteName;
    }

    if (effectDescriptionId == 0)
    {
        return false;
    }

    const SpellId resolvedSpellId = spellIdFromValue(spellId);
    uint16_t resolvedFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        effectSpriteId,
        effectSpriteName);

    if ((m_pProjectileSpriteFrameTable == nullptr
            || m_pProjectileSpriteFrameTable->getFrame(resolvedFrameIndex, 0) == nullptr)
        && !preferImpactObject)
    {
        applyImmediateSpellVisualFallback(resolvedSpellId, effectSpriteId, effectSpriteName);
        resolvedFrameIndex = resolveRuntimeSpriteFrameIndex(
            m_pProjectileSpriteFrameTable,
            effectSpriteId,
            effectSpriteName);
    }

    const ObjectEntry *pEffectEntry = m_pObjectTable->get(effectDescriptionId);

    if (pEffectEntry == nullptr)
    {
        return false;
    }

    GameplayProjectileService::ProjectileImpactVisualDefinition effectDefinition = {};
    effectDefinition.objectDescriptionId = effectDescriptionId;
    effectDefinition.objectSpriteId = effectSpriteId;
    effectDefinition.objectSpriteFrameIndex = resolvedFrameIndex;
    effectDefinition.objectHeight = pEffectEntry->height;
    effectDefinition.lifetimeTicks = static_cast<uint32_t>(std::max<int>(pEffectEntry->lifetimeTicks, 32));
    effectDefinition.hasVisual = effectSpriteId != 0 || !effectSpriteName.empty();
    effectDefinition.objectName = effectObjectName;
    effectDefinition.objectSpriteName = effectSpriteName;

    const GameplayProjectileService::ProjectileImpactSpawnResult result =
        spawnImmediateSpellImpactVisual(
            effectDefinition,
            static_cast<int>(spellId),
            definition.objectName,
            definition.objectSpriteName,
            x,
            y,
            z,
            centerVertically,
            !preferImpactObject,
            targetActorIndex);
    return result.spawned;
}

bool OutdoorWorldRuntime::applyPartySpellToActor(
    size_t actorIndex,
    uint32_t spellId,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    int damage,
    float partyX,
    float partyY,
    float partyZ,
    uint32_t sourcePartyMemberIndex,
    bool critical,
    bool execution)
{
    return applyPartySpellToMapActor(
        actorIndex,
        spellId,
        skillLevel,
        skillMastery,
        damage,
        partyX,
        partyY,
        partyZ,
        sourcePartyMemberIndex,
        critical,
        execution);
}

ActorRulesetFacts *OutdoorWorldRuntime::mutableActorRulesetFacts(size_t actorIndex)
{
    return actorIndex < m_mapActors.size() && !m_mapActors[actorIndex].isDead ? &m_mapActors[actorIndex].rulesetFacts
                                                                              : nullptr;
}

bool OutdoorWorldRuntime::addActorHitMarks(size_t actorIndex, const ActorHitMarks &marks)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::actorHitMarks(actorIndex, marks));
    }

    return IGameplayWorldRuntime::addActorHitMarks(actorIndex, marks);
}

bool OutdoorWorldRuntime::killMapActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0 || actor.aiState == ActorAiState::Dying
        || actor.aiState == ActorAiState::Dead)
    {
        return false;
    }

    // As any death (its dying clip, corpse and loot), with no experience to the party and no hostility (the script's
    // `Die`, as indoors).
    actor.killedByParty = false;
    beginOutdoorActorDeath(actorIndex);
    return true;
}

// evt.SetMapActorHp outdoors, as indoors: the living actor's hit points become hp, within 1 and its maximum.
bool OutdoorWorldRuntime::setMapActorHp(size_t actorIndex, int hp)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (actor.isDead || actor.currentHp <= 0 || actor.aiState == ActorAiState::Dying
        || actor.aiState == ActorAiState::Dead)
    {
        return false;
    }

    actor.currentHp = std::clamp(hp, 1, std::max(1, actor.maxHp));
    return true;
}

bool OutdoorWorldRuntime::healMapActor(size_t actorIndex, int amount)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::healActor(actorIndex, amount));
    }

    if (actorIndex >= m_mapActors.size() || amount <= 0)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    // As indoors: no healing for one at 0 HP (dying, or killed while a Time Stop holds it).
    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    const int previousHp = actor.currentHp;
    actor.currentHp = std::clamp(actor.currentHp + amount, 0, std::max(1, actor.maxHp));
    return actor.currentHp > previousHp;
}

// evt.ReviveMapActor: the dead actor stands again at its home (where the map placed it), at full hit points and seen,
// its corpse and blood gone; its attitude as it was.
bool OutdoorWorldRuntime::reviveMapActor(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (!actor.isDead && actor.currentHp > 0)
    {
        return false;
    }

    setMapActorDead(actorIndex, false, false);
    actor.isInvisible = false;
    actor.preciseX = actor.homePreciseX;
    actor.preciseY = actor.homePreciseY;
    actor.preciseZ = actor.homePreciseZ;
    actor.x = actor.homeX;
    actor.y = actor.homeY;
    actor.z = actor.homeZ;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.attackImpactTriggered = false;
    actor.attackCooldownSeconds = actor.recoverySeconds;
    return true;
}

bool OutdoorWorldRuntime::resurrectMapActor(size_t actorIndex, int health, bool friendlyToParty)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (!actor.isDead
        && actor.currentHp > 0
        && actor.aiState != ActorAiState::Dying
        && actor.aiState != ActorAiState::Dead)
    {
        return false;
    }

    setMapActorDead(actorIndex, false, false);
    actor.currentHp = std::clamp(health, 1, std::max(1, actor.maxHp));
    actor.homePreciseX = actor.preciseX;
    actor.homePreciseY = actor.preciseY;
    actor.homePreciseZ = actor.preciseZ;
    actor.homeX = actor.x;
    actor.homeY = actor.y;
    actor.homeZ = actor.z;
    actor.aiState = ActorAiState::Standing;
    actor.animation = ActorAnimation::Standing;
    actor.animationTimeTicks = 0.0f;
    actor.actionSeconds = 0.0f;
    actor.attackCooldownSeconds = actor.recoverySeconds;
    actor.idleDecisionSeconds = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.attackImpactTriggered = false;
    GameplayActorSpellEffectState effectState = buildGameplayActorSpellEffectState(actor);
    GameplayActorService fallbackActorService = {};
    const GameplayActorService *pActorService =
        m_pGameplayActorService != nullptr ? m_pGameplayActorService : &fallbackActorService;
    pActorService->clearSpellEffects(effectState, false);
    effectState.hostileToParty = false;
    effectState.hasDetectedParty = false;
    effectState.controlMode = friendlyToParty ? GameplayActorControlMode::Reanimated : GameplayActorControlMode::None;
    effectState.controlRemainingSeconds = friendlyToParty ? hoursToSeconds(24.0f) : 0.0f;
    applyGameplayActorSpellEffectState(effectState, actor);
    actor.hostilityType = friendlyToParty ? 0 : actor.hostilityType;
    actor.alertStatusBit = false;
    actor.angeredByParty = false;
    actor.aggressor = false;
    actor.hostileToParty = !friendlyToParty
        && m_pMonsterTable != nullptr
        && m_pGameplayActorService != nullptr
        && m_pMonsterTable->isHostileToParty(m_pGameplayActorService->relationMonsterId(actor.monsterId, actor.ally));
    actor.hasDetectedParty = false;
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    if (pStats != nullptr)
    {
        pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_resurrect");
    }
    return true;
}

bool OutdoorWorldRuntime::clearMapActorSpellEffects(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    if (m_pGameplayActorService == nullptr)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];
    GameplayActorSpellEffectState effectState = buildGameplayActorSpellEffectState(actor);
    const bool baselineHostileToParty = actor.hostileToParty;
    m_pGameplayActorService->clearSpellEffects(effectState, baselineHostileToParty);
    applyGameplayActorSpellEffectState(effectState, actor);
    return true;
}

int OutdoorWorldRuntime::effectiveMapActorArmorClass(size_t actorIndex) const
{
    if (actorIndex >= m_mapActors.size())
    {
        return 0;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const int baseArmorClass = actor.armorClass;

    if (m_pGameplayActorService == nullptr)
    {
        return std::max(0, baseArmorClass);
    }

    return m_pGameplayActorService->effectiveArmorClass(baseArmorClass, buildGameplayActorSpellEffectState(actor));
}

bool OutdoorWorldRuntime::hasClearLineBetween(const GameplayWorldPoint &from, const GameplayWorldPoint &to) const
{
    return hasClearOutdoorLineOfSight({from.x, from.y, from.z}, {to.x, to.y, to.z});
}

std::vector<size_t> OutdoorWorldRuntime::collectMapActorIndicesWithinRadius(
    float centerX,
    float centerY,
    float centerZ,
    float radius,
    bool requireLineOfSight,
    float sourceX,
    float sourceY,
    float sourceZ) const
{
    std::vector<size_t> result;

    if (radius <= 0.0f)
    {
        return result;
    }

    const bx::Vec3 source = {sourceX, sourceY, sourceZ};

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (isActorUnavailableForCombat(actor))
        {
            continue;
        }

        const float targetZ = actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
        const float deltaX = actor.preciseX - centerX;
        const float deltaY = actor.preciseY - centerY;
        const float deltaZ = targetZ - centerZ;
        const float edgeDistance =
            std::max(0.0f, length3d(deltaX, deltaY, deltaZ) - static_cast<float>(actor.radius));

        if (edgeDistance > radius)
        {
            continue;
        }

        if (requireLineOfSight)
        {
            const bx::Vec3 target = {actor.preciseX, actor.preciseY, targetZ};

            if (!hasClearOutdoorLineOfSight(source, target))
            {
                continue;
            }
        }

        result.push_back(actorIndex);
    }

    return result;
}

namespace
{
bool outdoorPointInsideViewCone(
    float viewX,
    float viewY,
    float viewZ,
    float viewYawRadians,
    float viewPitchRadians,
    float viewAspectRatio,
    float viewVerticalFovDegrees,
    float pointX,
    float pointY,
    float pointZ)
{
    const float cosPitch = std::cos(viewPitchRadians);
    const float sinPitch = std::sin(viewPitchRadians);
    const float cosYaw = std::cos(viewYawRadians);
    const float sinYaw = std::sin(viewYawRadians);
    const float forwardX = cosYaw * cosPitch;
    const float forwardY = sinYaw * cosPitch;
    const float forwardZ = sinPitch;
    const float rightX = -sinYaw;
    const float rightY = cosYaw;
    const float upX = -cosYaw * sinPitch;
    const float upY = -sinYaw * sinPitch;
    const float upZ = cosPitch;
    const float deltaX = pointX - viewX;
    const float deltaY = pointY - viewY;
    const float deltaZ = pointZ - viewZ;
    const float forwardDistance = deltaX * forwardX + deltaY * forwardY + deltaZ * forwardZ;

    if (forwardDistance <= 0.0f)
    {
        return false;
    }

    const float halfVerticalFovTan = std::tan(viewVerticalFovDegrees * Pi / 360.0f);
    const float halfHorizontalFovTan = halfVerticalFovTan * std::max(0.1f, viewAspectRatio);
    const float lateralDistance = std::abs(deltaX * rightX + deltaY * rightY);
    const float verticalDistance = std::abs(deltaX * upX + deltaY * upY + deltaZ * upZ);
    return lateralDistance <= forwardDistance * halfHorizontalFovTan
        && verticalDistance <= forwardDistance * halfVerticalFovTan;
}
}

std::vector<size_t> OutdoorWorldRuntime::collectVisibleMapActorIndicesWithinRadius(
    float centerX,
    float centerY,
    float centerZ,
    float radius,
    float sourceX,
    float sourceY,
    float sourceZ,
    float viewX,
    float viewY,
    float viewZ,
    float viewYawRadians,
    float viewPitchRadians,
    float viewAspectRatio,
    float viewVerticalFovDegrees) const
{
    std::vector<size_t> result;

    if (radius <= 0.0f)
    {
        return result;
    }

    const bx::Vec3 source = {sourceX, sourceY, sourceZ};

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (isActorUnavailableForCombat(actor))
        {
            continue;
        }

        const float targetZ = actor.preciseZ + std::max(24.0f, static_cast<float>(actor.height) * 0.7f);
        const float deltaX = actor.preciseX - centerX;
        const float deltaY = actor.preciseY - centerY;
        const float deltaZ = targetZ - centerZ;
        const float edgeDistance =
            std::max(0.0f, length3d(deltaX, deltaY, deltaZ) - static_cast<float>(actor.radius));

        if (edgeDistance > radius)
        {
            continue;
        }

        const float viewTargetZ = actor.preciseZ + mapActorTargetHeight(actor);
        if (!outdoorPointInsideViewCone(
                viewX,
                viewY,
                viewZ,
                viewYawRadians,
                viewPitchRadians,
                viewAspectRatio,
                viewVerticalFovDegrees,
                actor.preciseX,
                actor.preciseY,
                viewTargetZ))
        {
            continue;
        }

        const bx::Vec3 target = {actor.preciseX, actor.preciseY, targetZ};

        if (!hasClearOutdoorLineOfSight(source, target))
        {
            continue;
        }

        result.push_back(actorIndex);
    }

    return result;
}

bool OutdoorWorldRuntime::faceMapActorTowardPoint(size_t actorIndex, float targetX, float targetY)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (isActorUnavailableForCombat(actor) || actor.hostileToParty)
    {
        return false;
    }

    faceDirection(actor, targetX - actor.preciseX, targetY - actor.preciseY);
    actor.aiState = ActorAiState::Standing;
    actor.animation = ActorAnimation::Standing;
    actor.animationTimeTicks = 0.0f;
    actor.moveDirectionX = 0.0f;
    actor.moveDirectionY = 0.0f;
    actor.velocityX = 0.0f;
    actor.velocityY = 0.0f;
    actor.velocityZ = 0.0f;
    actor.actionSeconds = std::max(actor.actionSeconds, 2.0f);
    actor.idleDecisionSeconds = std::max(actor.idleDecisionSeconds, 2.0f);
    return true;
}

bool OutdoorWorldRuntime::faceMapActorForTalk(size_t actorIndex, float partyX, float partyY)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const float yawRadians = m_mapActors[actorIndex].yawRadians;

    if (!faceMapActorTowardPoint(actorIndex, partyX, partyY))
    {
        return false;
    }

    m_mapActors[actorIndex].mm9.beginTalk(yawRadians);
    return true;
}

bool OutdoorWorldRuntime::notifyPartyContactWithMapActor(size_t actorIndex, float partyX, float partyY, float partyZ)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (std::abs(partyZ - actor.preciseZ) > static_cast<float>(std::max<uint16_t>(actor.height, 192)))
    {
        return false;
    }

    if (m_pParty != nullptr)
    {
        m_pParty->clearPartyBuff(PartyBuffId::Invisibility);
    }

    return faceMapActorTowardPoint(actorIndex, partyX, partyY);
}

bool OutdoorWorldRuntime::mapActorBlocksPartyMovement(const MapActorState &actor) const
{
    if (m_pGameplayActorService == nullptr)
    {
        return actor.hostileToParty;
    }

    return m_pGameplayActorService->actorBlocksPartyMovement(
        actor.hostileToParty,
        gameplayActorControlModeFromOutdoor(actor.controlMode));
}

size_t OutdoorWorldRuntime::spawnPointCount() const
{
    return m_spawnPoints.size();
}

const OutdoorWorldRuntime::SpawnPointState *OutdoorWorldRuntime::spawnPointState(size_t spawnIndex) const
{
    if (spawnIndex >= m_spawnPoints.size())
    {
        return nullptr;
    }

    return &m_spawnPoints[spawnIndex];
}

size_t OutdoorWorldRuntime::chestCount() const
{
    return m_openedChests.size();
}

size_t OutdoorWorldRuntime::openedChestCount() const
{
    size_t count = 0;

    for (bool isOpened : m_openedChests)
    {
        if (isOpened)
        {
            ++count;
        }
    }

    return count;
}

OutdoorWorldRuntime::ChestViewState *OutdoorWorldRuntime::activeChestView()
{
    return m_activeChestView ? &*m_activeChestView : nullptr;
}

const OutdoorWorldRuntime::ChestViewState *OutdoorWorldRuntime::activeChestView() const
{
    if (!m_activeChestView)
    {
        return nullptr;
    }

    return &*m_activeChestView;
}

void OutdoorWorldRuntime::commitActiveChestView()
{
    if (!m_activeChestView)
    {
        return;
    }

    const uint32_t chestId = m_activeChestView->chestId;

    if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
    {
        m_materializedChestViews[chestId] = *m_activeChestView;
    }
    removeDepletedSemanticLootContainer(chestId);
}

bool OutdoorWorldRuntime::takeActiveChestItem(size_t itemIndex, ChestItemState &item)
{
    if (!m_activeChestView || !takeChestItem(*m_activeChestView, itemIndex, item))
    {
        return false;
    }

    const uint32_t chestId = m_activeChestView->chestId;

    if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
    {
        m_materializedChestViews[chestId] = *m_activeChestView;
    }
    removeDepletedSemanticLootContainer(chestId);

    return true;
}


bool OutdoorWorldRuntime::takeActiveChestItemAt(uint8_t gridX, uint8_t gridY, ChestItemState &item)
{
    if (!m_activeChestView || !takeChestItemAt(*m_activeChestView, gridX, gridY, item))
    {
        return false;
    }
    const uint32_t chestId = m_activeChestView->chestId;

    if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
    {
        m_materializedChestViews[chestId] = *m_activeChestView;
    }
    removeDepletedSemanticLootContainer(chestId);

    return true;
}

bool OutdoorWorldRuntime::tryPlaceActiveChestItemAt(const ChestItemState &item, uint8_t gridX, uint8_t gridY)
{
    if (!m_activeChestView || !tryPlaceChestItemAt(*m_activeChestView, item, gridX, gridY))
    {
        return false;
    }
    const uint32_t chestId = m_activeChestView->chestId;

    if (chestId < m_materializedChestViews.size() && m_materializedChestViews[chestId].has_value())
    {
        m_materializedChestViews[chestId] = *m_activeChestView;
    }

    return true;
}

void OutdoorWorldRuntime::closeActiveChestView()
{
    m_activeChestView.reset();
    if (EventRuntimeState *pEvents = eventRuntimeState())
    {
        closeChestDecoration(*pEvents);
    }
}

OutdoorWorldRuntime::CorpseViewState *OutdoorWorldRuntime::activeCorpseView()
{
    return m_activeCorpseView ? &*m_activeCorpseView : nullptr;
}

const OutdoorWorldRuntime::CorpseViewState *OutdoorWorldRuntime::activeCorpseView() const
{
    return m_activeCorpseView ? &*m_activeCorpseView : nullptr;
}

void OutdoorWorldRuntime::commitActiveCorpseView()
{
    if (!m_activeCorpseView)
    {
        return;
    }

    if (m_activeCorpseView->sourceIndex < m_mapActorCorpseViews.size())
    {
        m_mapActorCorpseViews[m_activeCorpseView->sourceIndex] = *m_activeCorpseView;
    }
}

bool OutdoorWorldRuntime::ensureMapActorCorpseView(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return false;
    }

    if (actorIndex >= m_mapActorCorpseViews.size())
    {
        m_mapActorCorpseViews.resize(actorIndex + 1);
    }

    if (m_mapActorCorpseViews[actorIndex].has_value())
    {
        return true;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr)
    {
        return false;
    }

    CorpseViewState corpse = {};

    if (actorIndex < m_mapActorRevealedLoot.size() && m_mapActorRevealedLoot[actorIndex])
    {
        corpse = std::move(*m_mapActorRevealedLoot[actorIndex]);
        m_mapActorRevealedLoot[actorIndex].reset();
        // Telepathy showed the table's loot; the ruleset's extra drops are rolled now, at the kill (audit ALC-13).
        CorpseViewState extras = rollMonsterCarriedLoot(
            actor.displayName,
            mapActorCorpseLoot(actorIndex, *pStats, CorpseLootPart::Extras),
            m_pItemTable,
            m_pParty,
            m_map.worldId);
        corpse.items.insert(corpse.items.end(), extras.items.begin(), extras.items.end());
    }
    else
    {
        corpse = rollMonsterCarriedLoot(
            actor.displayName,
            mapActorCorpseLoot(actorIndex, *pStats),
            m_pItemTable,
            m_pParty,
            m_map.worldId);
    }

    addGuaranteedCorpseItems(corpse, m_pItemTable, mapActorGuaranteedItemIds(actorIndex));

    for (const GameplayChestItemState &item : corpse.items)
    {
        const uint32_t itemId = item.item.objectDescriptionId != 0 ? item.item.objectDescriptionId : item.itemId;

        if (!item.isGold && gameplayDebugTraceItemLooksQuestRelevant(itemId, m_pItemTable))
        {
            GAMEPLAY_DEBUG_TRACE(
                "corpse_contains_quest_item scene_kind=outdoor map=\"" + mapName() + "\""
                + " actor_index=" + std::to_string(actorIndex)
                + " actor_id=" + std::to_string(actor.actorId)
                + " monster_id=" + std::to_string(actor.monsterId)
                + " name=\"" + actor.displayName + "\""
                + " corpse_index=" + std::to_string(actorIndex)
                + " item_id=" + std::to_string(itemId)
                + gameplayDebugTraceItemSummary(itemId, m_pItemTable));
        }
    }

    corpse.fromSummonedMonster = false;
    corpse.sourceIndex = static_cast<uint32_t>(actorIndex);
    m_mapActorCorpseViews[actorIndex] = std::move(corpse);
    return true;
}

bool OutdoorWorldRuntime::addMapActorLootItem(size_t actorIndex, const InventoryItem &item)
{
    if (actorIndex >= m_mapActors.size() || item.objectDescriptionId == 0 || m_pMonsterTable == nullptr)
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (!actor.isDead && actor.aiState != ActorAiState::Dying)
    {
        return false;
    }

    // An actor without a corpse is hidden at its death: the item falls where it died.
    if (!actorShouldLeaveCorpse(m_pMonsterTable, actor))
    {
        return spawnMonsterDeathDropWorldItem(item, actor.preciseX, actor.preciseY, actor.preciseZ + 16.0f,
            m_sessionChestSeed ^ actor.actorId * 2654435761u ^ item.objectDescriptionId * 3266489917u);
    }

    if (actor.isInvisible)
    {
        return false;
    }

    // A dying actor's loot is rolled now rather than at its death, so the item joins what it carries.
    if (!ensureMapActorCorpseView(actorIndex))
    {
        return false;
    }

    appendCorpseLootItem(*m_mapActorCorpseViews[actorIndex], item);

    if (m_activeCorpseView && m_activeCorpseView->sourceIndex == actorIndex)
    {
        appendCorpseLootItem(*m_activeCorpseView, item);
    }

    return true;
}

CorpseLoot OutdoorWorldRuntime::mapActorCorpseLoot(
    size_t actorIndex,
    const MonsterTable::MonsterStatsEntry &stats,
    CorpseLootPart part) const
{
    const MapActorState &actor = m_mapActors[actorIndex];

    if (!actor.proceduralDeathLoot)
    {
        return {};
    }

    return gameRulesFor(m_pParty).monsters.corpseLoot(CorpseLootContext{
        .pStats = &stats,
        .pMonsterTable = m_pMonsterTable,
        .pFacts = &actor.rulesetFacts,
        .bolsterRewardMultiplier = actor.bolsterRewardMultiplier,
        .pMap = &m_map,
        .visitSeed = m_sessionChestSeed,
        .actorIndex = uint32_t(actorIndex),
        .pParty = m_pParty,
        .uniqueNameId = actor.uniqueNameId,
        .part = part,
    });
}

std::vector<uint32_t> OutdoorWorldRuntime::mapActorGuaranteedItemIds(size_t actorIndex) const
{
    std::vector<uint32_t> guaranteedItemIds;

    if (actorIndex >= m_mapActors.size())
    {
        return guaranteedItemIds;
    }

    if (m_mapActors[actorIndex].specialItemId != 0)
    {
        guaranteedItemIds.push_back(m_mapActors[actorIndex].specialItemId);
    }

    if (m_eventRuntimeState)
    {
        const auto extraItemIterator =
            m_eventRuntimeState->actorExtraItemOverrides.find(static_cast<uint32_t>(actorIndex));

        if (extraItemIterator != m_eventRuntimeState->actorExtraItemOverrides.end())
        {
            guaranteedItemIds.insert(
                guaranteedItemIds.end(),
                extraItemIterator->second.begin(),
                extraItemIterator->second.end());
        }
    }

    return guaranteedItemIds;
}

std::optional<OutdoorWorldRuntime::CorpseViewState> OutdoorWorldRuntime::revealActorLoot(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return std::nullopt;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr || actor.isDead || actor.isInvisible)
    {
        return std::nullopt;
    }

    // An actor that leaves no corpse drops only its carried item.
    if (!actorShouldLeaveCorpse(m_pMonsterTable, actor))
    {
        CorpseViewState loot = {};
        addGuaranteedCorpseItems(loot, m_pItemTable, {actor.specialItemId});
        return loot;
    }

    if (actorIndex >= m_mapActorRevealedLoot.size())
    {
        m_mapActorRevealedLoot.resize(actorIndex + 1);
    }

    if (!m_mapActorRevealedLoot[actorIndex])
    {
        m_mapActorRevealedLoot[actorIndex] = rollMonsterCarriedLoot(
            actor.displayName,
            mapActorCorpseLoot(actorIndex, *pStats, CorpseLootPart::Table),
            m_pItemTable,
            m_pParty,
            m_map.worldId);
    }

    CorpseViewState loot = *m_mapActorRevealedLoot[actorIndex];
    addGuaranteedCorpseItems(loot, m_pItemTable, mapActorGuaranteedItemIds(actorIndex));
    return loot;
}

void OutdoorWorldRuntime::rollPendingCorpseLoot()
{
    if (!m_corpseLootPending)
    {
        return;
    }

    m_corpseLootPending = false;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (actor.isDead && !actor.isInvisible && actorShouldLeaveCorpse(m_pMonsterTable, actor))
        {
            ensureMapActorCorpseView(actorIndex);
        }
    }
}

std::optional<uint32_t> OutdoorWorldRuntime::corpseLootValue(size_t actorIndex) const
{
    if (actorIndex >= m_mapActorCorpseViews.size() || !m_mapActorCorpseViews[actorIndex])
    {
        return std::nullopt;
    }

    return Game::corpseLootValue(*m_mapActorCorpseViews[actorIndex], m_pItemTable, m_pParty);
}

bool OutdoorWorldRuntime::openMapActorCorpseView(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    const MapActorState &actor = m_mapActors[actorIndex];

    if (!actor.isDead || actor.isInvisible || !actorShouldLeaveCorpse(m_pMonsterTable, actor)
        || !ensureMapActorCorpseView(actorIndex))
    {
        return false;
    }

    if (isConsumedCorpseView(m_mapActorCorpseViews[actorIndex]))
    {
        m_mapActors[actorIndex].isInvisible = true;
        return false;
    }

    if (m_waitingPlayerViews.holdsCorpse(*m_mapActorCorpseViews[actorIndex]))
    {
        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
        {
            pEventRuntimeState->statusMessages.push_back(Engine::tr("Another player is using this"));
        }

        return false;
    }

    m_activeCorpseView = *m_mapActorCorpseViews[actorIndex];
    return true;
}

bool OutdoorWorldRuntime::takeActiveCorpseItem(size_t itemIndex, ChestItemState &item)
{
    if (!m_activeCorpseView || itemIndex >= m_activeCorpseView->items.size())
    {
        return false;
    }

    item = m_activeCorpseView->items[itemIndex];
    m_activeCorpseView->items.erase(m_activeCorpseView->items.begin() + static_cast<ptrdiff_t>(itemIndex));

    if (m_activeCorpseView->items.empty())
    {
        const uint32_t sourceIndex = m_activeCorpseView->sourceIndex;

        if (sourceIndex < m_mapActorCorpseViews.size())
        {
            CorpseViewState consumedCorpse = {};
            consumedCorpse.sourceIndex = sourceIndex;
            m_mapActorCorpseViews[sourceIndex] = std::move(consumedCorpse);
        }

        if (sourceIndex < m_mapActors.size())
        {
            m_mapActors[sourceIndex].isInvisible = true;
        }

        m_activeCorpseView.reset();
        return true;
    }

    if (m_activeCorpseView->sourceIndex < m_mapActorCorpseViews.size())
    {
        m_mapActorCorpseViews[m_activeCorpseView->sourceIndex] = *m_activeCorpseView;
    }

    return true;
}


void OutdoorWorldRuntime::closeActiveCorpseView()
{
    m_activeCorpseView.reset();
}

const std::vector<OutdoorWorldRuntime::AudioEvent> &OutdoorWorldRuntime::pendingAudioEvents() const
{
    return m_pendingAudioEvents;
}

void OutdoorWorldRuntime::clearPendingAudioEvents()
{
    m_pendingAudioEvents.clear();
}

const std::vector<OutdoorWorldRuntime::CombatEvent> &OutdoorWorldRuntime::pendingCombatEvents() const
{
    if (m_pGameplayCombatController == nullptr)
    {
        static const std::vector<CombatEvent> EmptyEvents;
        return EmptyEvents;
    }

    return m_pGameplayCombatController->pendingCombatEvents();
}

void OutdoorWorldRuntime::clearPendingCombatEvents()
{
    if (m_pGameplayCombatController != nullptr)
    {
        m_pGameplayCombatController->clearPendingCombatEvents();
    }
}

size_t OutdoorWorldRuntime::worldItemCount() const
{
    return m_worldItems.size();
}

const OutdoorWorldRuntime::WorldItemState *OutdoorWorldRuntime::worldItemState(size_t worldItemIndex) const
{
    if (worldItemIndex >= m_worldItems.size())
    {
        return nullptr;
    }

    const WorldItemState &worldItem = m_worldItems[worldItemIndex];
    if (worldItem.semanticPlacedPickup)
    {
        const auto sourceIt = std::find_if(
            m_itemSourceData.worldItems.begin(),
            m_itemSourceData.worldItems.end(),
            [&worldItem](const MapWorldItemSource &source)
            {
                return source.sourceId == worldItem.semanticSourceId;
            });
        if (sourceIt == m_itemSourceData.worldItems.end()
            || m_pParty == nullptr
            || !worldItemPolicyAvailable(*sourceIt, *m_pParty))
        {
            return nullptr;
        }
    }

    return &worldItem;
}

OutdoorWorldRuntime::WorldItemState *OutdoorWorldRuntime::worldItemStateMutable(size_t worldItemIndex)
{
    if (worldItemIndex >= m_worldItems.size())
    {
        return nullptr;
    }

    return &m_worldItems[worldItemIndex];
}

bool OutdoorWorldRuntime::takeWorldItem(size_t worldItemIndex, WorldItemState &item)
{
    if (worldItemIndex >= m_worldItems.size())
    {
        return false;
    }

    if (placedWorldItemLocked(m_worldItems[worldItemIndex]))
    {
        return false;
    }

    item = m_worldItems[worldItemIndex];
    m_worldItems.erase(m_worldItems.begin() + static_cast<std::ptrdiff_t>(worldItemIndex));
    if (item.semanticPlacedPickup)
    {
        onPlacedWorldItemTaken(item.semanticSourceId);
    }
    return true;
}

bool OutdoorWorldRuntime::hasCustomWorldItemActivation(size_t worldItemIndex) const
{
    return worldItemIndex < m_worldItems.size() && m_worldItems[worldItemIndex].semanticLootContainer;
}

bool OutdoorWorldRuntime::activateCustomWorldItem(size_t worldItemIndex)
{
    if (worldItemIndex >= m_worldItems.size())
    {
        return false;
    }

    return m_worldItems[worldItemIndex].semanticLootContainer && activateSemanticLootContainer(worldItemIndex);
}

bool OutdoorWorldRuntime::placedWorldItemLocked(const WorldItemState &worldItem) const
{
    if (!worldItem.semanticPlacedPickup || m_pParty == nullptr)
    {
        return false;
    }

    const auto sourceIt = std::find_if(
        m_itemSourceData.worldItems.begin(),
        m_itemSourceData.worldItems.end(),
        [&worldItem](const MapWorldItemSource &source)
        {
            return source.sourceId == worldItem.semanticSourceId;
        });
    return sourceIt != m_itemSourceData.worldItems.end() && !worldItemPickupAllowed(*sourceIt, *m_pParty);
}

void OutdoorWorldRuntime::onPlacedWorldItemTaken(const std::string &sourceId)
{
    const auto sourceIt = std::find_if(
        m_itemSourceData.worldItems.begin(),
        m_itemSourceData.worldItems.end(),
        [&sourceId](const MapWorldItemSource &source)
        {
            return source.sourceId == sourceId;
        });
    if (sourceIt == m_itemSourceData.worldItems.end())
    {
        return;
    }

    if (m_pOutdoorMapDeltaData != nullptr)
    {
        m_pOutdoorMapDeltaData->takenWorldItems.push_back(sourceId);
    }
    if (m_pParty != nullptr)
    {
        for (uint32_t qbit : sourceIt->setQBits)
        {
            m_pParty->campaign().setQuestBit(qbit, true);
        }
    }
    if (sourceIt->pickupEvent != 0)
    {
        tryTriggerLocalEventById(sourceIt->pickupEvent);
    }
}

bool OutdoorWorldRuntime::activateSemanticLootContainer(size_t worldItemIndex)
{
    if (worldItemIndex >= m_worldItems.size() || !m_worldItems[worldItemIndex].semanticLootContainer)
    {
        return false;
    }

    const uint32_t containerId = m_worldItems[worldItemIndex].semanticLootContainerId;
    m_pendingEventSourcePoint = GameplayWorldPoint{
        m_worldItems[worldItemIndex].x,
        m_worldItems[worldItemIndex].y,
        m_worldItems[worldItemIndex].z};
    const bool opened = attemptOpenChest(containerId);
    m_pendingEventSourcePoint.reset();
    if (opened)
    {
        activateChestView(containerId);
    }
    return opened;
}

void OutdoorWorldRuntime::removeDepletedSemanticLootContainer(uint32_t containerId)
{
    if (containerId >= m_materializedChestViews.size() || !m_materializedChestViews[containerId].has_value())
    {
        return;
    }
    const ChestViewState &view = *m_materializedChestViews[containerId];
    if (!view.items.empty() || !view.hiddenItems.empty())
    {
        return;
    }

    std::erase_if(
        m_worldItems,
        [containerId](const WorldItemState &worldItem)
        {
            return worldItem.semanticLootContainer
                && worldItem.semanticLootContainerId == containerId;
        });
}

bool OutdoorWorldRuntime::worldItemInspectState(size_t worldItemIndex, GameplayWorldItemInspectState &state) const
{
    const WorldItemState *pWorldItem = worldItemState(worldItemIndex);

    if (pWorldItem == nullptr)
    {
        return false;
    }

    state = {};
    state.item = pWorldItem->item;
    state.goldAmount = pWorldItem->goldAmount;
    state.isGold = pWorldItem->isGold;
    state.droppedByPlayer = (pWorldItem->attributes & SpriteAttrDroppedByPlayer) != 0;
    return true;
}

bool OutdoorWorldRuntime::updateWorldItemInspectState(size_t worldItemIndex, const InventoryItem &item)
{
    WorldItemState *pWorldItem = worldItemStateMutable(worldItemIndex);

    if (pWorldItem == nullptr || pWorldItem->isGold)
    {
        return false;
    }

    pWorldItem->item = item;
    return true;
}

bool OutdoorWorldRuntime::takeWorldItemInspectState(size_t worldItemIndex, GameplayWorldItemInspectState &state)
{
    const WorldItemState *pWorldItem = worldItemState(worldItemIndex);

    if (pWorldItem == nullptr)
    {
        return false;
    }

    state = {};
    state.item = pWorldItem->item;
    state.goldAmount = pWorldItem->goldAmount;
    state.isGold = pWorldItem->isGold;

    WorldItemState removedItem = {};
    return takeWorldItem(worldItemIndex, removedItem);
}

size_t OutdoorWorldRuntime::projectileCount() const
{
    return projectileService().projectileCount();
}

const OutdoorWorldRuntime::ProjectileState *OutdoorWorldRuntime::projectileState(size_t projectileIndex) const
{
    return projectileService().projectileState(projectileIndex);
}

size_t OutdoorWorldRuntime::projectileImpactCount() const
{
    return projectileService().projectileImpactCount();
}

const OutdoorWorldRuntime::ProjectileImpactState *OutdoorWorldRuntime::projectileImpactState(size_t effectIndex) const
{
    return projectileService().projectileImpactState(effectIndex);
}

size_t OutdoorWorldRuntime::bloodSplatCount() const
{
    return m_bloodSplats.size();
}

const OutdoorWorldRuntime::BloodSplatState *OutdoorWorldRuntime::bloodSplatState(size_t splatIndex) const
{
    if (splatIndex >= m_bloodSplats.size())
    {
        return nullptr;
    }

    return &m_bloodSplats[splatIndex];
}

uint64_t OutdoorWorldRuntime::bloodSplatRevision() const
{
    return m_bloodSplatRevision;
}

void OutdoorWorldRuntime::addBloodSplat(uint32_t sourceActorId, float x, float y, float z, float radius)
{
    if (radius <= 0.0f)
    {
        return;
    }

    removeBloodSplat(sourceActorId);

    BloodSplatState splat = {};
    splat.sourceActorId = sourceActorId;
    splat.x = x;
    splat.y = y;
    splat.z = z;
    splat.radius = radius;
    bakeBloodSplatGeometry(splat);

    if (splat.vertices.empty())
    {
        return;
    }

    if (m_bloodSplats.size() >= MaxOutdoorBloodSplats)
    {
        m_bloodSplats.erase(m_bloodSplats.begin());
    }

    m_bloodSplats.push_back(splat);
    ++m_bloodSplatRevision;
}

void OutdoorWorldRuntime::spawnBloodSplatForActorIfNeeded(size_t actorIndex)
{
    if (actorIndex >= m_mapActors.size() || m_pMonsterTable == nullptr)
    {
        return;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (actor.bloodSplatSpawned)
    {
        return;
    }

    if (!actorShouldLeaveCorpse(m_pMonsterTable, actor))
    {
        return;
    }

    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(actor.monsterId);

    if (pStats == nullptr || !pStats->bloodSplatOnDeath)
    {
        return;
    }

    const float terrainZ =
        m_pOutdoorMapData != nullptr
            ? sampleOutdoorRenderedTerrainHeight(*m_pOutdoorMapData, actor.preciseX, actor.preciseY)
            : actor.preciseZ;
    const float supportZ = sampleSupportFloorHeight(
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ + 256.0f,
        512.0f,
        24.0f);
    const float splatZ = std::max(terrainZ, supportZ);
    const float splatRadius = std::max(32.0f, static_cast<float>(actor.radius) * 1.5f);
    addBloodSplat(actor.actorId, actor.preciseX, actor.preciseY, splatZ, splatRadius);
    actor.bloodSplatSpawned = true;
}

void OutdoorWorldRuntime::bakeBloodSplatGeometry(BloodSplatState &splat) const
{
    splat.vertices.clear();

    if (splat.radius <= 0.0f)
    {
        return;
    }

    const float diameter = splat.radius * 2.0f;
    const float cellSize = diameter / static_cast<float>(BloodSplatGridResolution);
    const float cellHalfSize = cellSize * 0.5f;
    const float surfaceHeightTolerance =
        std::max(BloodSplatMinSurfaceHeightTolerance, splat.radius * 0.5f);

    splat.vertices.reserve(BloodSplatGridResolution * BloodSplatGridResolution * 12);

    const auto appendVertex =
        [&splat](const bx::Vec3 &position, float u, float v)
        {
            BloodSplatState::Vertex vertex = {};
            vertex.x = position.x;
            vertex.y = position.y;
            vertex.z = position.z;
            vertex.u = u;
            vertex.v = v;
            splat.vertices.push_back(vertex);
        };

    const auto sampleWorldPoint =
        [this, &splat, surfaceHeightTolerance](float x, float y, bx::Vec3 &point) -> bool
        {
            const float terrainZ =
                m_pOutdoorMapData != nullptr
                    ? sampleOutdoorRenderedTerrainHeight(*m_pOutdoorMapData, x, y)
                    : splat.z;
            const float supportZ = sampleSupportFloorHeight(
                x,
                y,
                splat.z + 256.0f,
                512.0f,
                24.0f);
            const float z = std::max(terrainZ, supportZ);

            if (std::abs(z - splat.z) > surfaceHeightTolerance)
            {
                return false;
            }

            point = {x, y, z + BloodSplatHeightOffset + 1.0f};
            return true;
        };

    for (size_t yIndex = 0; yIndex < BloodSplatGridResolution; ++yIndex)
    {
        const float v0 = static_cast<float>(yIndex) / static_cast<float>(BloodSplatGridResolution);
        const float v1 = static_cast<float>(yIndex + 1) / static_cast<float>(BloodSplatGridResolution);
        const float localY0 = (v0 - 0.5f) * diameter;
        const float localY1 = (v1 - 0.5f) * diameter;

        for (size_t xIndex = 0; xIndex < BloodSplatGridResolution; ++xIndex)
        {
            const float u0 = static_cast<float>(xIndex) / static_cast<float>(BloodSplatGridResolution);
            const float u1 = static_cast<float>(xIndex + 1) / static_cast<float>(BloodSplatGridResolution);
            const float localX0 = (u0 - 0.5f) * diameter;
            const float localX1 = (u1 - 0.5f) * diameter;
            const float localCenterX = (localX0 + localX1) * 0.5f;
            const float localCenterY = (localY0 + localY1) * 0.5f;
            const float nearestX = std::max(std::abs(localCenterX) - cellHalfSize, 0.0f);
            const float nearestY = std::max(std::abs(localCenterY) - cellHalfSize, 0.0f);

            if (nearestX * nearestX + nearestY * nearestY > splat.radius * splat.radius)
            {
                continue;
            }

            bx::Vec3 topLeft = {0.0f, 0.0f, 0.0f};
            bx::Vec3 topRight = {0.0f, 0.0f, 0.0f};
            bx::Vec3 bottomLeft = {0.0f, 0.0f, 0.0f};
            bx::Vec3 bottomRight = {0.0f, 0.0f, 0.0f};
            const float centerU = (u0 + u1) * 0.5f;
            const float centerV = (v0 + v1) * 0.5f;
            bx::Vec3 center = {0.0f, 0.0f, 0.0f};

            if (!sampleWorldPoint(splat.x + localX0, splat.y + localY0, topLeft)
                || !sampleWorldPoint(splat.x + localX1, splat.y + localY0, topRight)
                || !sampleWorldPoint(splat.x + localX0, splat.y + localY1, bottomLeft)
                || !sampleWorldPoint(splat.x + localX1, splat.y + localY1, bottomRight)
                || !sampleWorldPoint(splat.x + localCenterX, splat.y + localCenterY, center))
            {
                continue;
            }

            appendVertex(topLeft, u0, v0);
            appendVertex(topRight, u1, v0);
            appendVertex(center, centerU, centerV);

            appendVertex(topRight, u1, v0);
            appendVertex(bottomRight, u1, v1);
            appendVertex(center, centerU, centerV);

            appendVertex(bottomRight, u1, v1);
            appendVertex(bottomLeft, u0, v1);
            appendVertex(center, centerU, centerV);

            appendVertex(bottomLeft, u0, v1);
            appendVertex(topLeft, u0, v0);
            appendVertex(center, centerU, centerV);
        }
    }
}

void OutdoorWorldRuntime::removeBloodSplat(uint32_t sourceActorId)
{
    const size_t previousCount = m_bloodSplats.size();
    m_bloodSplats.erase(
        std::remove_if(
            m_bloodSplats.begin(),
            m_bloodSplats.end(),
            [sourceActorId](const BloodSplatState &splat)
            {
                return splat.sourceActorId == sourceActorId;
            }),
        m_bloodSplats.end());

    if (m_bloodSplats.size() != previousCount)
    {
        ++m_bloodSplatRevision;
    }
}

GameplayProjectileService &OutdoorWorldRuntime::projectileService()
{
    if (m_pGameplayProjectileService == nullptr)
    {
        return m_fallbackGameplayProjectileService;
    }

    return *m_pGameplayProjectileService;
}

const GameplayProjectileService &OutdoorWorldRuntime::projectileService() const
{
    if (m_pGameplayProjectileService == nullptr)
    {
        return m_fallbackGameplayProjectileService;
    }

    return *m_pGameplayProjectileService;
}

GameplayProjectileService::ProjectileImpactSpawnResult
OutdoorWorldRuntime::spawnProjectileImpactVisual(
    const ProjectileState &projectile,
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    float x,
    float y,
    float z,
    bool centerVertically,
    size_t targetActorIndex)
{
    if (m_pGameplayFxService != nullptr)
    {
        return m_pGameplayFxService->spawnProjectileImpactVisual(
            projectile,
            definition,
            x,
            y,
            z,
            centerVertically,
            targetActorIndex);
    }

    return projectileService().spawnProjectileImpactVisual(
        projectile,
        definition,
        x,
        y,
        z,
        centerVertically,
        targetActorIndex);
}

GameplayProjectileService::ProjectileImpactSpawnResult
OutdoorWorldRuntime::spawnWaterSplashImpactVisual(
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    float x,
    float y,
    float z)
{
    if (m_pGameplayFxService != nullptr)
    {
        return m_pGameplayFxService->spawnWaterSplashImpactVisual(definition, x, y, z);
    }

    return projectileService().spawnWaterSplashImpactVisual(definition, x, y, z);
}

GameplayProjectileService::ProjectileImpactSpawnResult
OutdoorWorldRuntime::spawnImmediateSpellImpactVisual(
    const GameplayProjectileService::ProjectileImpactVisualDefinition &definition,
    int sourceSpellId,
    const std::string &sourceObjectName,
    const std::string &sourceObjectSpriteName,
    float x,
    float y,
    float z,
    bool centerVertically,
    bool freezeAnimation,
    size_t targetActorIndex)
{
    if (m_pGameplayFxService != nullptr)
    {
        return m_pGameplayFxService->spawnImmediateSpellImpactVisual(
            definition,
            sourceSpellId,
            sourceObjectName,
            sourceObjectSpriteName,
            x,
            y,
            z,
            centerVertically,
            freezeAnimation,
            targetActorIndex);
    }

    return projectileService().spawnImmediateSpellImpactVisual(
        definition,
        sourceSpellId,
        sourceObjectName,
        sourceObjectSpriteName,
        x,
        y,
        z,
        centerVertically,
        freezeAnimation,
        targetActorIndex);
}

bool OutdoorWorldRuntime::summonMonsters(
    uint32_t typeIndexInMapStats,
    uint32_t level,
    uint32_t count,
    int32_t x,
    int32_t y,
    int32_t z,
    uint32_t group,
    uint32_t uniqueNameId
)
{
    if (m_pMonsterTable == nullptr || typeIndexInMapStats < 1 || typeIndexInMapStats > 3 || count == 0)
    {
        return false;
    }

    return spawnEncounterFromResolvedData(
        static_cast<int>(typeIndexInMapStats),
        tierLetterForSummonLevel(level),
        count,
        static_cast<float>(x),
        static_cast<float>(y),
        static_cast<float>(z),
        128,
        0,
        group,
        uniqueNameId,
        false,
        static_cast<size_t>(-1),
        false);
}

bool OutdoorWorldRuntime::summonEventItem(
    uint32_t itemId,
    int32_t x,
    int32_t y,
    int32_t z,
    int32_t speed,
    uint32_t count,
    bool randomRotate
)
{
    return summonEventPayload(itemId, false, x, y, z, speed, count, randomRotate);
}

bool OutdoorWorldRuntime::summonEventObject(
    uint32_t objectId,
    int32_t x,
    int32_t y,
    int32_t z,
    int32_t speed,
    uint32_t count,
    bool randomRotate
)
{
    return summonEventPayload(objectId, true, x, y, z, speed, count, randomRotate);
}

bool OutdoorWorldRuntime::summonEventInventoryItem(
    const InventoryItem &item,
    int32_t x,
    int32_t y,
    int32_t z,
    int32_t speed,
    bool randomRotate
)
{
    if (!summonEventPayload(item.objectDescriptionId, false, x, y, z, speed, 1, randomRotate))
    {
        return false;
    }

    m_worldItems.back().item = item;
    return true;
}

bool OutdoorWorldRuntime::summonEventPayload(
    uint32_t payloadId,
    bool payloadIsObjectId,
    int32_t x,
    int32_t y,
    int32_t z,
    int32_t speed,
    uint32_t count,
    bool randomRotate
)
{
    if (m_pObjectTable == nullptr || payloadId == 0 || count == 0)
    {
        return false;
    }

    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t objectFlags = 0;
    uint16_t radius = 0;
    uint16_t height = 0;
    uint32_t lifetimeTicks = 0;
    std::string objectName;
    std::string objectSpriteName;
    const ItemDefinition *pItemDefinition = nullptr;
    bool payloadResolved = false;

    if (payloadIsObjectId)
    {
        const std::optional<uint16_t> descriptionId =
            m_pObjectTable->findDescriptionIdByObjectId(static_cast<int16_t>(payloadId));
        const ObjectEntry *pObjectEntry = descriptionId ? m_pObjectTable->get(*descriptionId) : nullptr;

        if (pObjectEntry != nullptr && (pObjectEntry->flags & ObjectDescNoSprite) == 0 && pObjectEntry->spriteId != 0)
        {
            objectDescriptionId = *descriptionId;
            objectSpriteId = pObjectEntry->spriteId;
            objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
                m_pProjectileSpriteFrameTable,
                pObjectEntry->spriteId,
                pObjectEntry->spriteName);
            objectFlags = pObjectEntry->flags;
            radius = static_cast<uint16_t>(std::max<int16_t>(0, pObjectEntry->radius));
            height = static_cast<uint16_t>(std::max<int16_t>(0, pObjectEntry->height));
            lifetimeTicks = pObjectEntry->lifetimeTicks > 0 ? pObjectEntry->lifetimeTicks : 0;
            objectName = pObjectEntry->internalName;
            objectSpriteName = pObjectEntry->spriteName;
            payloadResolved = true;

            if (m_pItemTable != nullptr)
            {
                pItemDefinition = m_pItemTable->findBySpriteIndex(static_cast<uint16_t>(payloadId));
            }
        }
    }

    if (!payloadIsObjectId && m_pItemTable != nullptr)
    {
        pItemDefinition = m_pItemTable->get(payloadId);

        if (pItemDefinition != nullptr)
        {
            if (resolveWorldItemVisual(
                    payloadId,
                    objectDescriptionId,
                    objectSpriteId,
                    objectSpriteFrameIndex,
                    objectFlags,
                    radius,
                    height,
                    objectName,
                    objectSpriteName))
            {
                payloadResolved = true;
            }
            else
            {
                pItemDefinition = nullptr;
            }
        }
    }

    if (!payloadResolved)
    {
        std::cout << "Event summon unresolved payload=" << payloadId << '\n';
        return false;
    }

    if (lifetimeTicks == 0)
    {
        const ObjectEntry *pObjectEntry = m_pObjectTable->get(objectDescriptionId);

        if (pObjectEntry != nullptr)
        {
            lifetimeTicks = pObjectEntry->lifetimeTicks > 0 ? pObjectEntry->lifetimeTicks : 0;
        }
    }

    bool spawnedAny = false;
    const float baseX = static_cast<float>(x);
    const float baseY = static_cast<float>(y);
    const float baseZ = static_cast<float>(z);

    for (uint32_t itemIndex = 0; itemIndex < count; ++itemIndex)
    {
        WorldItemState worldItem = {};
        worldItem.worldItemId = m_nextWorldItemId++;
        worldItem.objectDescriptionId = objectDescriptionId;
        worldItem.objectSpriteId = objectSpriteId;
        worldItem.objectSpriteFrameIndex = objectSpriteFrameIndex;
        worldItem.objectFlags = objectFlags;
        worldItem.radius = radius;
        worldItem.height = height;
        worldItem.objectName = objectName;
        worldItem.objectSpriteName = objectSpriteName;
        worldItem.attributes = SpriteAttrTemporary;
        worldItem.x = baseX;
        worldItem.y = baseY;
        worldItem.z = baseZ;
        worldItem.initialX = baseX;
        worldItem.initialY = baseY;
        worldItem.initialZ = baseZ;
        worldItem.lifetimeTicks = lifetimeTicks;

        if (pItemDefinition != nullptr)
        {
            worldItem.item.objectDescriptionId = pItemDefinition->itemId;
            worldItem.item.quantity = 1;
            worldItem.item.width = pItemDefinition->inventoryWidth;
            worldItem.item.height = pItemDefinition->inventoryHeight;
            worldItem.goldAmount = pItemDefinition->isGold() ? 1u : 0u;
            worldItem.isGold = worldItem.goldAmount > 0;
        }

        if (speed > 0)
        {
            const float angleRadians = randomRotate
                ? (Pi * 2.0f * static_cast<float>((payloadId + itemIndex * 37u) % 2048u) / 2048.0f)
                : 0.0f;
            worldItem.velocityX = std::cos(angleRadians) * speed;
            worldItem.velocityY = std::sin(angleRadians) * speed;
            worldItem.velocityZ = 0.0f;
        }

        m_worldItems.push_back(std::move(worldItem));
        spawnedAny = true;
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::summonEventGold(uint32_t amount, int32_t x, int32_t y, int32_t z, int32_t speed)
{
    if (amount == 0 || !summonEventItem(amount <= 200 ? 187u : 189u, x, y, z, speed, 1, true)
        || m_worldItems.empty() || !m_worldItems.back().isGold)
    {
        return false;
    }

    m_worldItems.back().goldAmount = amount;
    return true;
}

bool OutdoorWorldRuntime::summonFriendlyMonsterById(
    int16_t monsterId,
    uint32_t count,
    float durationSeconds,
    float x,
    float y,
    float z,
    int32_t summonerMemberIndex)
{
    if (m_pMonsterTable == nullptr || count == 0)
    {
        return false;
    }

    // A guest's game trying a cast it then asks the host for: the map is the host's to change, and the try leaves
    // its copy as it is.
    if (m_replicaDryRun)
    {
        return true;
    }

    bool spawnedAny = false;

    for (uint32_t summonIndex = 0; summonIndex < count; ++summonIndex)
    {
        spawnedAny = spawnFriendlyActor(monsterId, x, y, z, summonIndex, count, durationSeconds, summonerMemberIndex)
            .has_value() || spawnedAny;
    }

    return spawnedAny;
}

std::optional<size_t> OutdoorWorldRuntime::spawnFriendlyActor(
    int16_t monsterId,
    float x,
    float y,
    float z,
    uint32_t ordinal,
    uint32_t count,
    float durationSeconds,
    int32_t summonerMemberIndex)
{
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(monsterId) : nullptr;

    if (pStats == nullptr)
    {
        return std::nullopt;
    }

    if (m_pInteractionView != nullptr)
    {
        m_pInteractionView->ensureMonsterVisualResources(monsterId);
        m_pActorSpriteFrameTable = m_pInteractionView->actorSpriteFrameTable();
    }

    const MonsterEntry *pMonsterEntry = resolveMonsterEntry(*m_pMonsterTable, monsterId, pStats);
    const bx::Vec3 spawnPosition = freeEncounterSpawnPosition(x, y, z, 128, *pStats, pMonsterEntry, ordinal, count);
    MapActorState actor = buildSpawnedMapActorState(
        *m_pMonsterTable,
        m_pSpellTable,
        m_pOutdoorMapData,
        *pStats,
        GameplayBolsterRuntimeContext{
            .pMap = &m_map,
            .pMonsterTable = m_pMonsterTable,
            .pBolsterMapTable = m_pMergedBolsterMapTable,
            .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
            .pParty = m_pParty,
            .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
            // What a player summons is never sized.
            .playerCount = 1,
        },
        m_nextActorId++,
        0,
        false,
        static_cast<size_t>(-1),
        0,
        0,
        spawnPosition.x,
        spawnPosition.y,
        spawnPosition.z);

    const auto visualIt = m_monsterVisualsById.find(actor.monsterId);

    if (visualIt != m_monsterVisualsById.end())
    {
        applyMonsterVisualState(actor, visualIt->second);
    }
    else if (m_pActorSpriteFrameTable != nullptr)
    {
        const MonsterVisualState visualState = buildMonsterVisualState(*m_pActorSpriteFrameTable, pMonsterEntry);

        if (visualState.spriteFrameIndex != 0)
        {
            m_monsterVisualsById[actor.monsterId] = visualState;
            applyMonsterVisualState(actor, visualState);
        }
    }

    actor.controlMode = ActorControlMode::Enslaved;
    actor.controlRemainingSeconds = std::max(durationSeconds, 1.0f);
    actor.summonerMemberIndex = summonerMemberIndex;
    actor.hostileToParty = false;
    actor.hasDetectedParty = false;
    applyOeOutdoorActorFloorCorrection(actor, *pStats);
    m_mapActors.push_back(std::move(actor));
    return m_mapActors.size() - 1;
}

std::optional<size_t> OutdoorWorldRuntime::petBodyIndex(uint32_t actorId) const
{
    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (actor.actorId == actorId && actor.petKind != SummonedPetKind::None && !actor.isInvisible)
        {
            return actorIndex;
        }
    }

    return std::nullopt;
}

std::optional<uint32_t> OutdoorWorldRuntime::spawnPetBody(const GameplayPetBodyRequest &request)
{
    if (m_replica || m_replicaDryRun || request.kind == SummonedPetKind::None)
    {
        return std::nullopt;
    }

    const std::optional<size_t> actorIndex = spawnFriendlyActor(request.monsterId, request.x, request.y, request.z, 0,
        1, PetControlSeconds, int32_t(request.ownerMemberIndex));

    if (!actorIndex)
    {
        return std::nullopt;
    }

    MapActorState &actor = m_mapActors[*actorIndex];
    actor.petKind = request.kind;
    actor.petOwnerPlayer = request.ownerPlayer;
    actor.drawScale = request.drawScale;
    applyPetBodyNumbers(actor, request.numbers);
    actor.currentHp = std::clamp(request.currentHp, 1, std::max(1, actor.maxHp));
    // A pet carries nothing and leaves nothing.
    actor.proceduralDeathLoot = false;
    actor.specialItemId = 0;
    const uint32_t actorId = actor.actorId;
    playPetLook(*actorIndex, true, m_petLooks.takeAppearSound() ? SummonerPetLooks::AppearSoundId : 0);
    return actorId;
}

void OutdoorWorldRuntime::playPetLook(size_t actorIndex, bool appearing, uint32_t soundId, bool death)
{
    if (actorIndex >= m_mapActors.size())
    {
        return;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    ReplicaWorldLook look;
    look.kind = ReplicaWorldLook::Kind::PetSummon;
    look.spellId = SummonerPetLooks::lookSpellId(actor.petKind);
    look.appearing = appearing;
    look.seed = actor.actorId * 2654435761u ^ (appearing ? 0x5157u : 0xd15du);
    look.x = actor.preciseX;
    look.y = actor.preciseY;
    look.z = actor.preciseZ;
    look.height = float(actor.height) * (actor.drawScale > 0.0f ? actor.drawScale : 1.0f);
    // A death's fade is counted as the death (SummonerPetLooks::Tracker).
    m_petLooks.counts().appear += appearing ? 1 : 0;
    m_petLooks.counts().fade += !appearing && !death ? 1 : 0;

    if (!death)
    {
        shareReplicaWorldLook(look);
    }

    if (m_pWorldFxSystem != nullptr)
    {
        m_pWorldFxSystem->spawnPetSummonFx(
            look.spellId, appearing, look.seed, look.x, look.y, look.z, look.height);
    }

    // A replica hears its host's world.
    if (m_replica)
    {
        return;
    }

    GameplayProjectileService::ProjectileAudioRequest request = {};
    request.soundId = soundId;
    request.reason = appearing ? "pet_appear" : "pet_fade";
    request.x = actor.preciseX;
    request.y = actor.preciseY;
    request.z = actor.preciseZ;
    pushProjectileAudioEvent(request);
}

void OutdoorWorldRuntime::shareReplicaWorldLook(const ReplicaWorldLook &look)
{
    // Kept for the guests while they play here, at most a few seconds' worth should none take them.
    constexpr size_t MaxKeptLooks = 256;

    if (!m_replica && sharedWithOtherPlayers() && m_replicaWorldLooks.size() < MaxKeptLooks)
    {
        m_replicaWorldLooks.push_back(look);
    }
}

std::vector<ReplicaWorldLook> OutdoorWorldRuntime::takeReplicaWorldLooks()
{
    return std::exchange(m_replicaWorldLooks, {});
}

void OutdoorWorldRuntime::playReplicaWorldLook(const ReplicaWorldLook &look)
{
    if (!m_replica)
    {
        return;
    }

    switch (look.kind)
    {
        case ReplicaWorldLook::Kind::SpellArea:
        case ReplicaWorldLook::Kind::FingerOfDeath:
            showSpellAreaVisual(look);
            break;
        case ReplicaWorldLook::Kind::ActorBuff:
            showActorSpellBuff(look.actorIndex, look.spellId);
            break;
        case ReplicaWorldLook::Kind::PetSummon:
            m_petLooks.counts().appear += look.appearing ? 1 : 0;
            m_petLooks.counts().fade += look.appearing ? 0 : 1;

            if (m_pWorldFxSystem != nullptr)
            {
                m_pWorldFxSystem->spawnPetSummonFx(
                    look.spellId, look.appearing, look.seed, look.x, look.y, look.z, look.height);
            }

            break;
    }
}

const SummonerPetLooks::Counts *OutdoorWorldRuntime::petLookCounts() const
{
    return &m_petLooks.counts();
}

void OutdoorWorldRuntime::showPetLooks(float deltaSeconds)
{
    m_petLooks.advance(deltaSeconds);
    std::vector<SummonerPetLooks::Body> bodies;

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];

        if (actor.petKind == SummonedPetKind::None || actor.isInvisible)
        {
            continue;
        }

        bodies.push_back({.actorIndex = actorIndex, .kind = actor.petKind,
            .alive = !actor.isDead && actor.currentHp > 0, .warded = actor.petWardHp > 0});
    }

    for (const SummonerPetLooks::Change &change : m_petLooks.update(bodies))
    {
        if (change.died)
        {
            playPetLook(change.actorIndex, false, SummonerPetLooks::DeathSoundId, true);
        }

        if (change.wardChanged && !change.warded && m_pWorldFxSystem != nullptr)
        {
            m_pWorldFxSystem->setActorHoldFx(
                SummonerPetLooks::WardSpellId, change.actorIndex, false, 0.0f, 0.0f, 0.0f, 0.0f);
        }
    }

    // A ward shows while it holds (started again should its look run out first: a ward cast anew).
    for (const SummonerPetLooks::Body &body : bodies)
    {
        if (body.alive && body.warded && m_pWorldFxSystem != nullptr)
        {
            const MapActorState &actor = m_mapActors[body.actorIndex];
            m_pWorldFxSystem->setActorHoldFx(SummonerPetLooks::WardSpellId, body.actorIndex, true, actor.preciseX,
                actor.preciseY, actor.preciseZ, float(actor.height));
        }
    }
}

void OutdoorWorldRuntime::applyPetBodyNumbers(MapActorState &actor, const PetBodyNumbers &numbers)
{
    if (numbers.maxHp <= 0)
    {
        return;
    }

    actor.petNumbers = numbers;
    actor.maxHp = numbers.maxHp;
    actor.currentHp = std::min(actor.currentHp, actor.maxHp);
    actor.armorClass = numbers.armorClass;
    petDamageDice(numbers.damage, actor.attack1DamageDiceRolls, actor.attack1DamageDiceSides,
        actor.attack1DamageBonus);
    actor.copyAttack1DamageToAttack2 = true;
    actor.attack2DamageBonus = actor.attack1DamageBonus;

    // MAW fights by the level and damage its rules read (monster versus monster: a third of attack 1).
    if (numbers.setsRulesetFacts)
    {
        actor.rulesetFacts.level = numbers.level;
        actor.rulesetFacts.attack1Damage = float(numbers.damage) * 3.0f;
        actor.rulesetFacts.attack2Damage = actor.rulesetFacts.attack1Damage;
        actor.rulesetFacts.maxHp = numbers.maxHp;
        actor.rulesetFacts.experience = 0;
    }
}

void OutdoorWorldRuntime::collectPetBodies(std::vector<GameplayPetBodyState> &bodies) const
{
    bodies.clear();

    for (const MapActorState &actor : m_mapActors)
    {
        if (actor.petKind == SummonedPetKind::None || actor.isInvisible)
        {
            continue;
        }

        GameplayPetBodyState body = {};
        body.actorId = actor.actorId;
        body.kind = actor.petKind;
        body.ownerPlayer = actor.petOwnerPlayer;
        body.ownerMemberIndex = actor.summonerMemberIndex;
        body.currentHp = actor.currentHp;
        body.dead = actor.isDead || actor.currentHp <= 0 || actor.aiState == ActorAiState::Dying
            || actor.aiState == ActorAiState::Dead;
        body.x = actor.preciseX;
        body.y = actor.preciseY;
        body.z = actor.preciseZ;
        body.radius = float(actor.radius);
        body.height = float(actor.height);
        body.flies = actor.canFly;
        body.targetActorId = actor.petTargetActorId;
        body.attackActorId = actor.petOrders.attackActorId;
        body.attackEnded = actor.petAttackEnded;
        body.wardHp = actor.petWardHp;
        bodies.push_back(body);
    }
}

bool OutdoorWorldRuntime::updatePetBody(
    uint32_t actorId,
    const PetActorOrders &orders,
    const PetBodyNumbers &numbers,
    std::optional<int> hp,
    const PetBodyEffects &effects)
{
    if (m_replica)
    {
        return false;
    }

    const std::optional<size_t> actorIndex = petBodyIndex(actorId);

    if (!actorIndex)
    {
        return false;
    }

    MapActorState &actor = m_mapActors[*actorIndex];

    if (actor.isDead || actor.currentHp <= 0)
    {
        return false;
    }

    // Last Stand: it dies for its summoner (as any death: its clip and corpse; the record ends with it).
    if (effects.kill)
    {
        return killMapActor(*actorIndex);
    }

    if (orders.attackActorId != actor.petOrders.attackActorId)
    {
        actor.petAttackEnded = false;
    }

    actor.petOrders = orders;

    if (actor.petNumbers != numbers)
    {
        applyPetBodyNumbers(actor, numbers);
    }

    if (hp)
    {
        actor.currentHp = std::clamp(*hp, 1, std::max(1, actor.maxHp));
    }

    // The party's spells on it: its ward, Empower's Haste, and what Spirit Link moved to it (never its death).
    if (effects.wardHp)
    {
        actor.petWardHp = std::max(0, *effects.wardHp);
    }

    actor.hasteRemainingSeconds = std::max(actor.hasteRemainingSeconds, effects.hasteSeconds);

    if (effects.pendingDamage > 0)
    {
        const int bodyDamage = SummoningSpell::absorbByWard(actor.petWardHp, effects.pendingDamage);
        actor.currentHp = std::max(1, actor.currentHp - bodyDamage);
    }

    // A pet serves until it dies or is dismissed: its hold never runs out, and it never turns on the party.
    actor.controlMode = ActorControlMode::Enslaved;
    actor.controlRemainingSeconds = PetControlSeconds;
    actor.hostileToParty = false;

    if (orders.mode == PetMode::Follow && orders.attackActorId == 0)
    {
        actor.lastActorAttackerId.reset();
    }

    return true;
}

bool OutdoorWorldRuntime::removePetBody(uint32_t actorId, bool fade)
{
    if (m_replica)
    {
        return false;
    }

    for (MapActorState &actor : m_mapActors)
    {
        if (actor.actorId == actorId && actor.petKind != SummonedPetKind::None && !actor.isInvisible)
        {
            // A living pet fades where it stands (dismissed, its time up, sacrificed); a dead one faded as it died.
            if (fade && !actor.isDead && actor.currentHp > 0)
            {
                playPetLook(size_t(&actor - m_mapActors.data()), false, SummonerPetLooks::DismissSoundId);
            }

            actor.isInvisible = true;
            return true;
        }
    }

    return false;
}

bool OutdoorWorldRuntime::movePetBody(uint32_t actorId, float x, float y, float z)
{
    const std::optional<size_t> actorIndex = m_replica ? std::nullopt : petBodyIndex(actorId);
    const MonsterTable::MonsterStatsEntry *pStats = actorIndex && m_pMonsterTable != nullptr
        ? m_pMonsterTable->findStatsById(m_mapActors[*actorIndex].monsterId)
        : nullptr;

    if (pStats == nullptr)
    {
        return false;
    }

    const MonsterEntry *pMonsterEntry =
        resolveMonsterEntry(*m_pMonsterTable, m_mapActors[*actorIndex].monsterId, pStats);
    const bx::Vec3 position = freeEncounterSpawnPosition(x, y, z, 128, *pStats, pMonsterEntry, 0, 1);
    // It fades where it was and steps out of its circle beside its summoner (a catch-up, Recall).
    playPetLook(*actorIndex, false, 0);
    placeMapActor(*actorIndex, position.x, position.y, position.z);
    MapActorState &actor = m_mapActors[*actorIndex];
    applyOeOutdoorActorFloorCorrection(actor, *pStats);
    // A new place, as indoors: no route left from the old one (it ran back along it), and its home here.
    m_actorPathRuntime.resetActor(*actorIndex);
    actor.homePreciseX = actor.preciseX;
    actor.homePreciseY = actor.preciseY;
    actor.homePreciseZ = actor.preciseZ;
    actor.homeX = actor.x;
    actor.homeY = actor.y;
    actor.homeZ = actor.z;
    playPetLook(*actorIndex, true, m_petLooks.takeAppearSound() ? SummonerPetLooks::AppearSoundId : 0);
    // It comes without its fight: its next step chooses again.
    m_mapActors[*actorIndex].petTargetActorId = 0;
    return true;
}

void OutdoorWorldRuntime::showActorSpellBuff(size_t actorIndex, uint32_t spellId)
{
    if (actorIndex >= m_mapActors.size())
    {
        return;
    }

    // A Summoner's spell on a pet shows in the guests' games too.
    if (isSummoningSpell(spellId))
    {
        ++m_petLooks.counts().buffs[spellId];
        shareReplicaWorldLook({.kind = ReplicaWorldLook::Kind::ActorBuff, .spellId = spellId,
            .actorIndex = uint32_t(actorIndex)});
    }

    if (m_pWorldFxSystem == nullptr)
    {
        return;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    const uint32_t seed =
        actor.actorId * 2246822519u ^ spellId * 3266489917u ^ projectileService().allocateProjectileImpactId();
    m_pWorldFxSystem->spawnActorBuffFx(spellId, seed, actor.preciseX, actor.preciseY, actor.preciseZ,
        float(actor.height), std::cos(actor.yawRadians), std::sin(actor.yawRadians), actorIndex);
}

void OutdoorWorldRuntime::showActorTalentLook(size_t actorIndex, const std::string &talentId)
{
    if (m_pWorldFxSystem == nullptr || actorIndex >= m_mapActors.size())
    {
        return;
    }

    const MapActorState &actor = m_mapActors[actorIndex];
    m_pWorldFxSystem->spawnActorTalentFx(talentId, actor.actorId * 2246822519u ^ 0x7a1e47u, actor.preciseX,
        actor.preciseY, actor.preciseZ, float(actor.height), actorIndex);
}

std::vector<size_t> OutdoorWorldRuntime::spawnMonsters(const GameplayMonsterSpawnRequest &request)
{
    std::vector<size_t> spawned;

    if (m_pMonsterTable == nullptr || request.count == 0)
    {
        return spawned;
    }

    std::mt19937_64 rng = gameplaySpawnRng(request);
    const MonsterRules &monsterRules = gameRulesFor(m_pParty).monsters;

    for (uint32_t index = 0; index < request.count; ++index)
    {
        const int16_t monsterId = gameplaySpawnMonsterId(request, rng, m_pMonsterTable);
        const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(monsterId);
        const std::array<float, 2> point = gameplaySpawnOffset(request, rng);
        const uint64_t bossSeed = rng();

        if (pStats == nullptr)
        {
            continue;
        }

        if (m_pInteractionView != nullptr)
        {
            m_pInteractionView->ensureMonsterVisualResources(monsterId);
            m_pActorSpriteFrameTable = m_pInteractionView->actorSpriteFrameTable();
        }

        const MonsterEntry *pMonsterEntry = resolveMonsterEntry(*m_pMonsterTable, monsterId, pStats);
        const float groundZ = m_pOutdoorMapData != nullptr
            ? std::max(request.z, sampleOutdoorTerrainHeight(*m_pOutdoorMapData, point[0], point[1]))
            : request.z;
        MapActorState actor = buildSpawnedMapActorState(
            *m_pMonsterTable,
            m_pSpellTable,
            m_pOutdoorMapData,
            *pStats,
            monsterRulesContext(),
            m_nextActorId++,
            uint32_t(std::max(0, request.uniqueNameIndex)),
            false,
            static_cast<size_t>(-1),
            request.group,
            0,
            point[0],
            point[1],
            groundZ);
        const auto visualIt = m_monsterVisualsById.find(actor.monsterId);

        if (visualIt != m_monsterVisualsById.end())
        {
            applyMonsterVisualState(actor, visualIt->second);
        }
        else if (m_pActorSpriteFrameTable != nullptr)
        {
            const MonsterVisualState visualState = buildMonsterVisualState(*m_pActorSpriteFrameTable, pMonsterEntry);

            if (visualState.spriteFrameIndex != 0)
            {
                m_monsterVisualsById[actor.monsterId] = visualState;
                applyMonsterVisualState(actor, visualState);
            }
        }

        // The rules' numbers again with the script's level, health and boss.
        if (applySpawnRules(request, m_pParty, pStats, actor.rulesetFacts, bossSeed))
        {
            refreshRulesetMonster(actor);
            actor.currentHp = actor.maxHp;
            actor.displayName = monsterRules.actorDisplayName(actor.rulesetFacts, actor.displayName);
        }
        else if (request.healthMultiplier != 1.0f)
        {
            actor.maxHp = std::max(1, int(std::lround(float(actor.maxHp) * request.healthMultiplier)));
            actor.currentHp = actor.maxHp;
        }

        if (request.moveSpeed)
        {
            actor.moveSpeed = *request.moveSpeed;
        }

        actor.specialItemId = request.carriedItemId;
        actor.proceduralDeathLoot = request.dropsLoot;
        actor.mm9Ai = request.mm9Ai;
        actor.patrolPoints = request.patrolPoints;

        // An MM9 spawn with a placement starts dormant as its placement or its row says, as indoors.
        if (const Mm9AiProfile *pMm9Row = m_actorBehaviors.mm9LoopProfile(actor.monsterId);
            pMm9Row != nullptr && request.mm9Ai)
        {
            actor.dormant = placedMm9AiProfile(*pMm9Row, request.mm9Ai->settings).dormantUntil
                != Mm9AiDormantUntil::None;
        }

        if (request.yawRadians)
        {
            actor.yawRadians = *request.yawRadians;
            actor.spawnYawRadians = *request.yawRadians;
        }

        if (request.hostile)
        {
            actor.hostileToParty = true;
            actor.hasDetectedParty = true;
            actor.nearby = true;
            actor.hostilityType = std::max<uint8_t>(actor.hostilityType, 4);
        }
        else if (request.peaceful)
        {
            actor.hostileToParty = false;
            actor.hostilityType = 0;
        }

        applyOeOutdoorActorFloorCorrection(actor, *pStats);

        if (m_outdoorMovementController)
        {
            const float collisionRadius = actorCollisionRadius(actor, pStats);
            actor.movementState = m_outdoorMovementController->initializeActorStateForBodyPreservingZ(
                actor.preciseX,
                actor.preciseY,
                actor.preciseZ + GroundSnapHeight,
                collisionRadius);
            actor.movementStateInitialized = true;
            actor.movementState.verticalVelocity = actor.velocityZ;
            syncActorFromMovementState(actor);
        }

        m_mapActors.push_back(std::move(actor));
        spawned.push_back(m_mapActors.size() - 1);
    }

    if (!spawned.empty())
    {
        applyEventRuntimeState(true);
    }

    return spawned;
}

void OutdoorWorldRuntime::bindActorAiTrace(ActorAiTrace *pTrace)
{
    m_pActorAiTrace = pTrace;
}

const ActorAiTrace *OutdoorWorldRuntime::actorAiTrace() const
{
    return m_pActorAiTrace;
}

bool OutdoorWorldRuntime::summonHostileMonsterById(
    int16_t monsterId,
    uint32_t count,
    float x,
    float y,
    float z,
    uint32_t group)
{
    if (m_pMonsterTable == nullptr || count == 0)
    {
        return false;
    }

    const MonsterTable::MonsterStatsEntry *pStats = m_pMonsterTable->findStatsById(monsterId);

    if (pStats == nullptr)
    {
        return false;
    }

    if (m_pInteractionView != nullptr)
    {
        m_pInteractionView->ensureMonsterVisualResources(monsterId);
        m_pActorSpriteFrameTable = m_pInteractionView->actorSpriteFrameTable();
    }

    bool spawnedAny = false;

    for (uint32_t summonIndex = 0; summonIndex < count; ++summonIndex)
    {
        const MonsterEntry *pMonsterEntry = resolveMonsterEntry(*m_pMonsterTable, monsterId, pStats);
        const bx::Vec3 spawnPosition =
            freeEncounterSpawnPosition(x, y, z, 128, *pStats, pMonsterEntry, summonIndex, count);
        MapActorState actor = buildSpawnedMapActorState(
            *m_pMonsterTable,
            m_pSpellTable,
            m_pOutdoorMapData,
            *pStats,
            GameplayBolsterRuntimeContext{
                .pMap = &m_map,
                .pMonsterTable = m_pMonsterTable,
                .pBolsterMapTable = m_pMergedBolsterMapTable,
                .pBolsterMonsterTable = m_pMergedBolsterMonsterTable,
                .pParty = m_pParty,
                .bolsterMonstersEnabled = m_bolsterMonstersEnabled,
                .playerCount = m_monsterHealthPlayerCount,
            },
            m_nextActorId++,
            0,
            false,
            static_cast<size_t>(-1),
            group,
            0,
            spawnPosition.x,
            spawnPosition.y,
            spawnPosition.z);

        const auto visualIt = m_monsterVisualsById.find(actor.monsterId);

        if (visualIt != m_monsterVisualsById.end())
        {
            applyMonsterVisualState(actor, visualIt->second);
        }
        else if (m_pActorSpriteFrameTable != nullptr)
        {
            const MonsterVisualState visualState = buildMonsterVisualState(*m_pActorSpriteFrameTable, pMonsterEntry);

            if (visualState.spriteFrameIndex != 0)
            {
                m_monsterVisualsById[actor.monsterId] = visualState;
                applyMonsterVisualState(actor, visualState);
            }
        }

        actor.hostileToParty = true;
        actor.hasDetectedParty = true;
        actor.nearby = true;
        actor.hostilityType = std::max<uint8_t>(actor.hostilityType, 4);
        applyOeOutdoorActorFloorCorrection(actor, *pStats);
        m_mapActors.push_back(std::move(actor));
        spawnedAny = true;
    }

    if (spawnedAny)
    {
        applyEventRuntimeState(true);
    }

    return spawnedAny;
}

bool OutdoorWorldRuntime::checkMonstersKilled(
    uint32_t checkType,
    uint32_t id,
    uint32_t count,
    bool invisibleAsDead
) const
{
    int totalActors = 0;
    int defeatedActors = 0;
    const bool currentAlertStatus =
        m_pOutdoorMapDeltaData != nullptr && m_pOutdoorMapDeltaData->locationInfo.alertStatus != 0;

    auto countMonster =
        [&](bool matches, bool isDefeated)
        {
            if (!matches)
            {
                return;
            }

            ++totalActors;

            if (isDefeated)
            {
                ++defeatedActors;
            }
        };

    for (const MapActorState &actor : m_mapActors)
    {
        if (actor.alertStatusBit != currentAlertStatus)
        {
            continue;
        }

        bool matches = false;

        switch (checkType)
        {
            case static_cast<uint32_t>(EvtActorKillCheck::Any):
                matches = true;
                break;

            case static_cast<uint32_t>(EvtActorKillCheck::Group):
                matches = actor.group == id;
                break;

            case static_cast<uint32_t>(EvtActorKillCheck::MonsterId):
                matches = actor.monsterId == legacyEventMonsterIdToStatsId(id);
                break;

            case static_cast<uint32_t>(EvtActorKillCheck::ActorIdOe):
                matches = actor.actorId == id;
                break;

            case static_cast<uint32_t>(EvtActorKillCheck::UniqueNameId):
                matches = actor.uniqueNameId == id;
                break;

            case static_cast<uint32_t>(EvtActorKillCheck::Hostile):
                matches = !outdoorActorFightsForParty(actor);
                break;

            default:
                break;
        }

        // A hidden actor counts as defeated only when the event says so (IndoorWorldRuntime::checkMonstersKilled).
        countMonster(matches, actor.isDead || actor.currentHp <= 0 || (invisibleAsDead && actor.isInvisible));
    }

    if (count > 0)
    {
        return defeatedActors >= static_cast<int>(count);
    }

    return totalActors == defeatedActors;
}

const EventRuntimeState::PendingMapMove *OutdoorWorldRuntime::pendingMapMove() const
{
    if (!m_eventRuntimeState || !m_eventRuntimeState->pendingMapMove)
    {
        return nullptr;
    }

    return &*m_eventRuntimeState->pendingMapMove;
}

std::optional<EventRuntimeState::PendingMapMove> OutdoorWorldRuntime::consumePendingMapMove()
{
    if (!m_eventRuntimeState || !m_eventRuntimeState->pendingMapMove)
    {
        return std::nullopt;
    }

    std::optional<EventRuntimeState::PendingMapMove> result = std::move(m_eventRuntimeState->pendingMapMove);
    m_eventRuntimeState->pendingMapMove.reset();
    return result;
}

Party *OutdoorWorldRuntime::party()
{
    return m_pParty;
}

const Party *OutdoorWorldRuntime::party() const
{
    return m_pParty;
}

GameplayWorldPoint OutdoorWorldRuntime::chooseBountyHuntSpawnPoint(uint32_t seed) const
{
    if (m_pOutdoorMapData == nullptr)
    {
        return IGameplayWorldRuntime::chooseBountyHuntSpawnPoint(seed);
    }

    constexpr int MinCoordinate = -22528;
    constexpr int MaxCoordinate = 22528;
    constexpr size_t MaxAttempts = 32;
    constexpr float MinimumPartyDistance = 8192.0f;
    constexpr float MinimumPartyDistanceSquared = MinimumPartyDistance * MinimumPartyDistance;
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> coordinateDistribution(MinCoordinate, MaxCoordinate);
    GameplayWorldPoint fallback = IGameplayWorldRuntime::chooseBountyHuntSpawnPoint(seed);
    bool foundLandFallback = false;

    for (size_t attempt = 0; attempt < MaxAttempts; ++attempt)
    {
        const float x = static_cast<float>(coordinateDistribution(rng));
        const float y = static_cast<float>(coordinateDistribution(rng));
        const float terrainZ = sampleOutdoorRenderedTerrainHeight(*m_pOutdoorMapData, x, y);
        GameplayWorldPoint candidate = {};
        candidate.x = x;
        candidate.y = y;
        candidate.z = std::max(
            terrainZ,
            sampleOutdoorPlacementFloorHeight(*m_pOutdoorMapData, x, y, terrainZ + 512.0f));

        if (isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, x, y))
        {
            continue;
        }

        fallback = candidate;
        foundLandFallback = true;

        const float partyDeltaX = x - partyX();
        const float partyDeltaY = y - partyY();

        if (partyDeltaX * partyDeltaX + partyDeltaY * partyDeltaY >= MinimumPartyDistanceSquared)
        {
            return candidate;
        }
    }

    return foundLandFallback ? fallback : IGameplayWorldRuntime::chooseBountyHuntSpawnPoint(seed);
}

float OutdoorWorldRuntime::partyX() const
{
    if (m_actingBody)
    {
        return m_actingBody->x;
    }

    return m_pPartyRuntime != nullptr ? m_pPartyRuntime->partyX() : 0.0f;
}

float OutdoorWorldRuntime::partyY() const
{
    if (m_actingBody)
    {
        return m_actingBody->y;
    }

    return m_pPartyRuntime != nullptr ? m_pPartyRuntime->partyY() : 0.0f;
}

std::optional<float> OutdoorWorldRuntime::eventFloorHeight(float x, float y, std::optional<float> z) const
{
    if (m_pOutdoorMapData == nullptr)
    {
        return std::nullopt;
    }

    const float gridX = outdoorWorldToGridXFloat(*m_pOutdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(*m_pOutdoorMapData, y);
    const float lastGridCorner = static_cast<float>(m_pOutdoorMapData->terrainSide - 1);

    if (gridX < 0.0f || gridY < 0.0f || gridX > lastGridCorner || gridY > lastGridCorner)
    {
        return std::nullopt;
    }

    // Without a height, the topmost floor (a roof, a bridge, else the terrain); with one, the floor the party would
    // stand on there (at most a step above it).
    constexpr float TopmostQueryHeight = 1.0e6f;
    constexpr float StepTolerance = 5.0f;
    const OutdoorSupportFloorSample support = sampleOutdoorSupportFloor(
        *m_pOutdoorMapData, x, y, z.value_or(TopmostQueryHeight), StepTolerance, StepTolerance);
    return support.hasFloor ? std::optional<float>(support.height) : std::nullopt;
}

std::optional<float> OutdoorWorldRuntime::walkerFloorHeight(float x, float y, float z) const
{
    const std::optional<float> floor = eventFloorHeight(x, y, z);

    if (!floor || m_pOutdoorMapData == nullptr)
    {
        return floor;
    }

    // Water terrain under it (a bridge or a deck over the water is a floor).
    const bool onTerrain = std::abs(*floor - sampleOutdoorTerrainHeight(*m_pOutdoorMapData, x, y)) <= 1.0f;
    return onTerrain && isOutdoorMonsterWaterTile(*m_pOutdoorMapData, m_outdoorLandMask, x, y) ? std::nullopt : floor;
}

float OutdoorWorldRuntime::partyFootZ() const
{
    if (m_actingBody)
    {
        return m_actingBody->footZ;
    }

    return m_pPartyRuntime != nullptr ? m_pPartyRuntime->partyFootZ() : 0.0f;
}

void OutdoorWorldRuntime::teleportParty(float x, float y, float footZ)
{
    // Another player's party is moved by its own game: the place is kept as an order for it (takeActingBodyOrder).
    // Placed so, it stands there, as the local party does.
    if (m_actingBody)
    {
        m_actingBody->x = x;
        m_actingBody->y = y;
        m_actingBody->footZ = footZ;
        m_actingBody->flying = false;
        m_actingBodyOrder = m_actingBody;
        return;
    }

    if (m_pPartyRuntime != nullptr)
    {
        m_pPartyRuntime->teleportTo(x, y, footZ);
    }
}

void OutdoorWorldRuntime::teleportPartyFlying(float x, float y, float footZ)
{
    // Another player's party flies on there: its game places it so (CoopSession::guestHandleMoveOrder).
    if (m_actingBody)
    {
        m_actingBody->x = x;
        m_actingBody->y = y;
        m_actingBody->footZ = footZ;
        m_actingBody->flying = true;
        m_actingBodyOrder = m_actingBody;
        return;
    }

    if (m_pPartyRuntime != nullptr)
    {
        m_pPartyRuntime->teleportFlying(x, y, footZ);
    }
}

std::optional<GameplayPlayerBody> OutdoorWorldRuntime::takeActingBodyOrder()
{
    return std::exchange(m_actingBodyOrder, std::nullopt);
}

float OutdoorWorldRuntime::partyEyeZ() const
{
    if (m_pPartyRuntime == nullptr)
    {
        return 0.0f;
    }

    // Another player's eyes are as high above its feet as the local party's.
    return m_actingBody ? m_actingBody->footZ + m_pPartyRuntime->partyEyeZ() - m_pPartyRuntime->partyFootZ()
        : m_pPartyRuntime->partyEyeZ();
}

float OutdoorWorldRuntime::partyEngagementRange() const
{
    return m_pGameplayActorService != nullptr
        ? m_pGameplayActorService->configuredPartyEngagementRange()
        : GameplayActorService::MaximumPartyEngagementRange;
}

float OutdoorWorldRuntime::partyHitReach() const
{
    return m_pGameplayActorService != nullptr ? m_pGameplayActorService->partyHitReach() : PartyYellowAlertDistance;
}

float OutdoorWorldRuntime::gameplayCameraYawRadians() const
{
    if (m_actingBody)
    {
        return m_actingBody->yawRadians;
    }

    return m_pInteractionView != nullptr ? m_pInteractionView->cameraYawRadians() : 0.0f;
}

float OutdoorWorldRuntime::gameplayCameraPitchRadians() const
{
    return m_pInteractionView != nullptr ? m_pInteractionView->cameraPitchRadians() : 0.0f;
}

float OutdoorWorldRuntime::gameplayViewAspectRatio() const
{
    return m_pInteractionView != nullptr ? m_pInteractionView->viewAspectRatio()
        : IGameplayWorldRuntime::gameplayViewAspectRatio();
}

float OutdoorWorldRuntime::gameplayViewVerticalFovDegrees() const
{
    return m_pInteractionView != nullptr ? m_pInteractionView->viewVerticalFovDegrees()
        : IGameplayWorldRuntime::gameplayViewVerticalFovDegrees();
}

bool OutdoorWorldRuntime::partyIsAirborneForRest() const
{
    return m_pPartyRuntime != nullptr
        && (m_pPartyRuntime->movementState().airborne || m_pPartyRuntime->partyMovementState().flying);
}

bool OutdoorWorldRuntime::partyIsFlyingForEventChecks() const
{
    return m_pPartyRuntime != nullptr
        && m_pPartyRuntime->movementState().airborne
        && m_pPartyRuntime->partyMovementState().flying;
}

bool OutdoorWorldRuntime::partyIsActivelyFlyingForHud() const
{
    return m_pPartyRuntime != nullptr && m_pPartyRuntime->partyMovementState().activelyFlying;
}

bool OutdoorWorldRuntime::partyIsWalkingOnWaterForHud() const
{
    return m_pPartyRuntime != nullptr
        && !m_pPartyRuntime->movementState().airborne
        && m_pPartyRuntime->movementState().supportOnDeepWater();
}

bool OutdoorWorldRuntime::partyNeedsTurnBasedPhysicsUpdate() const
{
    // A special jump (a MAW Puller's hit) launches the party at once in turn-based combat too, and carries it on
    // while it flies; without this it waited, grounded, for turn-based combat to end.
    return m_pPartyRuntime != nullptr
        && ((m_pPartyRuntime->movementState().airborne && !m_pPartyRuntime->partyMovementState().flying)
            || m_pPartyRuntime->specialJumpActive());
}

void OutdoorWorldRuntime::syncSpellMovementStatesFromPartyBuffs()
{
    // Another player's flight and water walk are its own game's to work out.
    if (m_pPartyRuntime != nullptr && !m_actingBody)
    {
        m_pPartyRuntime->syncSpellMovementStatesFromPartyBuffs();
    }
}

void OutdoorWorldRuntime::requestPartyJump(float verticalVelocity, float lift)
{
    // Another player's jump happens in its own game, which tried the spell before it asked for it.
    if (m_pPartyRuntime != nullptr && !m_actingBody)
    {
        const std::optional<float> velocityOverride =
            verticalVelocity > 0.0f ? std::optional<float>(verticalVelocity) : std::nullopt;
        m_pPartyRuntime->requestJump(velocityOverride, lift);
    }
}

bool OutdoorWorldRuntime::specialJump(uint32_t encodedHorizontalVelocity, uint32_t verticalVelocity)
{
    if (m_pPartyRuntime == nullptr)
    {
        return false;
    }

    const float horizontalSpeed = static_cast<float>(encodedHorizontalVelocity >> 16);
    const float angleRadians =
        static_cast<float>(encodedHorizontalVelocity & 0xffffu) * (Pi * 2.0f / SpecialJumpAngleUnitsPerTurn);
    const float verticalScale = std::sqrt(OutdoorMovementGravity / LegacyOutdoorSpecialJumpGravity);

    m_pPartyRuntime->requestSpecialJump(
        std::cos(angleRadians) * horizontalSpeed,
        std::sin(angleRadians) * horizontalSpeed,
        static_cast<float>(verticalVelocity) * verticalScale);
    return true;
}

void OutdoorWorldRuntime::setAlwaysRunEnabled(bool enabled)
{
    if (m_pPartyRuntime != nullptr)
    {
        m_pPartyRuntime->setRunning(enabled);
    }
}

void OutdoorWorldRuntime::cancelPendingMapTransition()
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::cancelPendingMapTransition(*m_pInteractionView);
        return;
    }

    if (m_pOutdoorMapData == nullptr || m_pPartyRuntime == nullptr)
    {
        return;
    }

    const MapBounds &bounds = m_map.outdoorBounds;

    if (!bounds.enabled)
    {
        return;
    }

    constexpr float CancelClampInset = 1.0f;
    const OutdoorMoveState &moveState = m_pPartyRuntime->movementState();
    const float clampedX = std::clamp(
        moveState.x,
        static_cast<float>(bounds.minX) + CancelClampInset,
        static_cast<float>(bounds.maxX) - CancelClampInset);
    const float clampedY = std::clamp(
        moveState.y,
        static_cast<float>(bounds.minY) + CancelClampInset,
        static_cast<float>(bounds.maxY) - CancelClampInset);

    if (clampedX == moveState.x && clampedY == moveState.y)
    {
        return;
    }

    m_pPartyRuntime->teleportTo(clampedX, clampedY, moveState.footZ);
}

bool OutdoorWorldRuntime::executeNpcTopicEvent(
    uint16_t eventId,
    size_t &previousMessageCount,
    std::optional<uint8_t> continueStep)
{
    return m_pInteractionView != nullptr
        && OutdoorInteractionController::executeNpcTopicEvent(
            *m_pInteractionView,
            eventId,
            previousMessageCount,
            continueStep);
}

bool OutdoorWorldRuntime::executeMapEvent(
    uint16_t eventId,
    size_t &previousMessageCount,
    std::optional<uint8_t> continueStep)
{
    if (useMm9BarrelEvent(eventId))
    {
        const EventRuntimeState *pRuntimeState = eventRuntimeState();
        previousMessageCount = pRuntimeState != nullptr ? pRuntimeState->messages.size() : 0;
        return true;
    }
    return m_pInteractionView != nullptr
        && OutdoorInteractionController::executeMapEvent(
            *m_pInteractionView,
            eventId,
            previousMessageCount,
            continueStep);
}

bool OutdoorWorldRuntime::executeEventHooks(EventRuntimeHookKind kind)
{
    return m_pInteractionView != nullptr
        && m_pInteractionView->executeEventHooks(kind);
}

const MapDeltaData *OutdoorWorldRuntime::mapDeltaData() const
{
    return m_pOutdoorMapDeltaData;
}

MapDeltaData *OutdoorWorldRuntime::mapDeltaData()
{
    return m_pOutdoorMapDeltaData;
}

std::optional<uint32_t> OutdoorWorldRuntime::decorationSpriteKeyForScriptEvent(uint16_t eventId) const
{
    if (m_pOutdoorMapData == nullptr || eventId == 0)
    {
        return std::nullopt;
    }

    std::optional<uint32_t> key;

    for (size_t entityIndex = 0; entityIndex < m_pOutdoorMapData->entities.size(); ++entityIndex)
    {
        if (m_pOutdoorMapData->entities[entityIndex].scriptEventId() != eventId)
        {
            continue;
        }

        if (key)
        {
            return std::nullopt;
        }

        key = m_pOutdoorMapData->entities[entityIndex].spriteOverrideKey(entityIndex);
    }

    return key;
}

bool OutdoorWorldRuntime::setFacetBit(uint32_t cogNumber, uint32_t bit, bool isOn)
{
    if (cogNumber == 0 || m_pOutdoorMapData == nullptr || m_pOutdoorMapDeltaData == nullptr)
    {
        return false;
    }

    size_t totalFaceCount = 0;

    for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
    {
        totalFaceCount += bmodel.faces.size();
    }

    while (m_pOutdoorMapDeltaData->faceAttributes.size() < totalFaceCount)
    {
        size_t remainingFaceIndex = m_pOutdoorMapDeltaData->faceAttributes.size();

        for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
        {
            if (remainingFaceIndex < bmodel.faces.size())
            {
                m_pOutdoorMapDeltaData->faceAttributes.push_back(bmodel.faces[remainingFaceIndex].attributes);
                break;
            }

            remainingFaceIndex -= bmodel.faces.size();
        }
    }

    bool matchedAny = false;
    bool changedAny = false;
    size_t flattenedFaceIndex = 0;

    for (size_t bModelIndex = 0; bModelIndex < m_pOutdoorMapData->bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[bModelIndex];

        for (size_t faceIndex = 0; faceIndex < bmodel.faces.size(); ++faceIndex)
        {
            const OutdoorBModelFace &face = bmodel.faces[faceIndex];

            if (face.cogNumber == cogNumber && flattenedFaceIndex < m_pOutdoorMapDeltaData->faceAttributes.size())
            {
                matchedAny = true;
                uint32_t &attributes = m_pOutdoorMapDeltaData->faceAttributes[flattenedFaceIndex];
                const uint32_t oldAttributes = attributes;

                if (isOn)
                {
                    attributes |= bit;
                }
                else
                {
                    attributes &= ~bit;
                }

                changedAny = changedAny || attributes != oldAttributes;
                setOutdoorFaceGeometryAttributes(bModelIndex, faceIndex, attributes);
            }

            ++flattenedFaceIndex;
        }
    }

    if (changedAny)
    {
        ++m_pOutdoorMapDeltaData->surfaceRevision;
    }

    return matchedAny;
}

bool OutdoorWorldRuntime::registerOutdoorModelMechanism(
    uint32_t mechanismId,
    const std::string &modelName,
    int32_t dx,
    int32_t dy,
    int32_t dz,
    uint32_t moveTimeMs,
    bool closed,
    bool moveParty)
{
    if (mechanismId == 0 || modelName.empty() || m_pOutdoorMapData == nullptr || !m_eventRuntimeState)
    {
        return false;
    }

    const std::string normalizedModelName = toLowerCopy(modelName);
    size_t matchedBModelIndex = static_cast<size_t>(-1);
    uint16_t interactionEventId = 0;

    if (mechanismId <= std::numeric_limits<uint16_t>::max())
    {
        interactionEventId = static_cast<uint16_t>(mechanismId);
    }

    const uint32_t clickableBit = faceAttributeBit(FaceAttribute::Clickable);
    const uint32_t hintBit = faceAttributeBit(FaceAttribute::HasHint);

    for (size_t bModelIndex = 0; bModelIndex < m_pOutdoorMapData->bmodels.size(); ++bModelIndex)
    {
        OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[bModelIndex];

        if (toLowerCopy(bmodel.name) != normalizedModelName)
        {
            continue;
        }

        matchedBModelIndex = bModelIndex;

        if (interactionEventId == 0)
        {
            for (const OutdoorBModelFace &face : bmodel.faces)
            {
                if (face.cogTriggeredNumber != 0)
                {
                    interactionEventId = face.cogTriggeredNumber;
                    break;
                }
            }
        }

        if (mechanismId <= std::numeric_limits<uint16_t>::max())
        {
            for (OutdoorBModelFace &face : bmodel.faces)
            {
                face.cogTriggeredNumber = interactionEventId;
                face.attributes |= clickableBit;
                face.attributes &= ~hintBit;
            }
        }

        break;
    }

    if (matchedBModelIndex == static_cast<size_t>(-1))
    {
        return false;
    }

    if (m_pOutdoorMapDeltaData != nullptr)
    {
        size_t totalFaceCount = 0;

        for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
        {
            totalFaceCount += bmodel.faces.size();
        }

        while (m_pOutdoorMapDeltaData->faceAttributes.size() < totalFaceCount)
        {
            size_t remainingFaceIndex = m_pOutdoorMapDeltaData->faceAttributes.size();

            for (const OutdoorBModel &bmodel : m_pOutdoorMapData->bmodels)
            {
                if (remainingFaceIndex < bmodel.faces.size())
                {
                    m_pOutdoorMapDeltaData->faceAttributes.push_back(bmodel.faces[remainingFaceIndex].attributes);
                    break;
                }

                remainingFaceIndex -= bmodel.faces.size();
            }
        }

        bool changedAny = false;
        size_t flattenedFaceIndex = 0;

        for (size_t bModelIndex = 0; bModelIndex < m_pOutdoorMapData->bmodels.size(); ++bModelIndex)
        {
            const OutdoorBModel &bmodel = m_pOutdoorMapData->bmodels[bModelIndex];

            for (size_t faceIndex = 0; faceIndex < bmodel.faces.size(); ++faceIndex)
            {
                if (bModelIndex == matchedBModelIndex
                    && flattenedFaceIndex < m_pOutdoorMapDeltaData->faceAttributes.size())
                {
                    const uint32_t attributes = bmodel.faces[faceIndex].attributes;
                    uint32_t &deltaAttributes = m_pOutdoorMapDeltaData->faceAttributes[flattenedFaceIndex];
                    changedAny = changedAny || deltaAttributes != attributes;
                    deltaAttributes = attributes;
                }

                ++flattenedFaceIndex;
            }
        }

        if (changedAny)
        {
            ++m_pOutdoorMapDeltaData->surfaceRevision;
        }
    }

    EventRuntimeState::OutdoorModelMechanismDefinition definition = {};
    definition.mechanismId = mechanismId;
    definition.interactionEventId = interactionEventId;
    definition.modelName = modelName;
    definition.bmodelIndex = matchedBModelIndex;
    definition.dx = dx;
    definition.dy = dy;
    definition.dz = dz;
    definition.moveTimeMs = std::max<uint32_t>(1, moveTimeMs);
    definition.closed = closed;
    definition.moveParty = moveParty;
    m_eventRuntimeState->outdoorModelMechanisms[mechanismId] = definition;

    if (m_eventRuntimeState->mechanisms.find(mechanismId) == m_eventRuntimeState->mechanisms.end())
    {
        RuntimeMechanismState mechanism = {};
        mechanism.state = closed
            ? static_cast<uint16_t>(EvtMechanismState::Closed)
            : static_cast<uint16_t>(EvtMechanismState::Open);
        mechanism.currentDistance = closed ? 0.0f : 1.0f;
        mechanism.isMoving = false;
        m_eventRuntimeState->mechanisms[mechanismId] = mechanism;
    }

    ++m_eventRuntimeState->outdoorSurfaceRevision;
    rebuildOutdoorFaceGeometryCache();
    syncOutdoorFaceGeometryAttributesFromMapDelta();
    refreshOutdoorModelMechanismGeometry();
    m_outdoorMechanismGeometryRefreshAccumulatorSeconds = 0.0f;

    return true;
}

const std::vector<WorldAmbientSound> *OutdoorWorldRuntime::ambientSounds() const
{
    return m_pOutdoorMapData != nullptr && !m_pOutdoorMapData->ambientSounds.empty()
        ? &m_pOutdoorMapData->ambientSounds : nullptr;
}

EventRuntimeState *OutdoorWorldRuntime::eventRuntimeState()
{
    if (!m_eventRuntimeState)
    {
        return nullptr;
    }

    return &*m_eventRuntimeState;
}

bool OutdoorWorldRuntime::castEventSpell(
    uint32_t spellId,
    uint32_t skillLevel,
    uint32_t skillMastery,
    int32_t fromX,
    int32_t fromY,
    int32_t fromZ,
    int32_t toX,
    int32_t toY,
    int32_t toZ
)
{
    if (m_pParty != nullptr
        && tryApplyEventSpellBuffs(*m_pParty, spellId, skillLevel, skillMastery))
    {
        if (m_eventRuntimeState)
        {
            EventRuntimeState::SpellFxRequest request = {};
            request.spellId = spellId;
            request.memberIndices = buildAllPartyMemberIndices(*m_pParty);
            m_eventRuntimeState->spellFxRequests.push_back(std::move(request));
        }

        return true;
    }

    SpellCastRequest request = {};
    request.sourceKind = RuntimeSpellSourceKind::Event;
    request.sourceId = EventSpellSourceId;
    request.ability = MonsterAttackAbility::Spell1;
    request.spellId = spellId;
    request.skillLevel = skillLevel;
    request.skillMastery = static_cast<uint32_t>(normalizeEventSkillMastery(skillMastery));
    request.sourceX = static_cast<float>(fromX);
    request.sourceY = static_cast<float>(fromY);
    request.sourceZ = static_cast<float>(fromZ);

    if (toX == 0 && toY == 0 && toZ == 0 && m_pPartyRuntime != nullptr)
    {
        request.targetX = partyX();
        request.targetY = partyY();
        request.targetZ = partyFootZ() + PartyTargetHeightOffset;
    }
    else
    {
        request.targetX = static_cast<float>(toX);
        request.targetY = static_cast<float>(toY);
        request.targetZ = static_cast<float>(toZ);
    }

    if (isSpellId(spellId, SpellId::DeathBlossom))
    {
        // The original event cast aims only Death Blossom's yaw at the target and always launches it at 45 degrees.
        const float deltaX = request.targetX - request.sourceX;
        const float deltaY = request.targetY - request.sourceY;
        const float horizontalDistance = std::sqrt(deltaX * deltaX + deltaY * deltaY);

        if (horizontalDistance > 1.0f)
        {
            request.targetZ = request.sourceZ + horizontalDistance;
        }
    }

    return castSpell(request);
}

bool OutdoorWorldRuntime::mapActorPosition(size_t actorIndex, float &x, float &y, float &z) const
{
    GameplayRuntimeActorState state = {};

    if (!actorRuntimeState(actorIndex, state))
    {
        return false;
    }

    x = state.preciseX;
    y = state.preciseY;
    z = state.preciseZ;
    return true;
}

bool OutdoorWorldRuntime::hasLineOfSight(float fromX, float fromY, float fromZ, float toX, float toY, float toZ) const
{
    return hasClearOutdoorLineOfSight({fromX, fromY, fromZ}, {toX, toY, toZ});
}

bool OutdoorWorldRuntime::wakeMapActors(std::optional<size_t> actorIndex, uint32_t group)
{
    bool wokeAny = false;

    for (size_t index = 0; index < m_mapActors.size(); ++index)
    {
        MapActorState &actor = m_mapActors[index];

        if (actor.dormant && (actorIndex ? index == *actorIndex : actor.group == group))
        {
            actor.dormant = false;
            wokeAny = true;
        }
    }

    return wokeAny;
}

bool OutdoorWorldRuntime::attachMapActorItem(size_t actorIndex, const std::string &model, const std::string &node)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    attachHeldItem(m_mapActors[actorIndex].heldItems, model, node);

    if (m_pOutdoorMapDeltaData != nullptr && actorIndex < m_pOutdoorMapDeltaData->actors.size())
    {
        attachHeldItem(m_pOutdoorMapDeltaData->actors[actorIndex].heldItems, model, node);
    }

    return true;
}

bool OutdoorWorldRuntime::detachMapActorItem(size_t actorIndex, const std::string &node)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    detachHeldItem(m_mapActors[actorIndex].heldItems, node);

    if (m_pOutdoorMapDeltaData != nullptr && actorIndex < m_pOutdoorMapDeltaData->actors.size())
    {
        detachHeldItem(m_pOutdoorMapDeltaData->actors[actorIndex].heldItems, node);
    }

    return true;
}

bool OutdoorWorldRuntime::setMapActorImmobile(size_t actorIndex, bool immobile)
{
    if (actorIndex >= m_mapActors.size())
    {
        return false;
    }

    MapActorState &actor = m_mapActors[actorIndex];

    if (m_pOutdoorMapDeltaData != nullptr && actorIndex < m_pOutdoorMapDeltaData->actors.size())
    {
        m_pOutdoorMapDeltaData->actors[actorIndex].immobile = immobile;
    }

    // The runtime state also holds the row's own stillness (MM8's Immobile kind, a Stationary monster): it stays.
    const MonsterTable::MonsterStatsEntry *pStats =
        m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;
    const bool rowImmobile = pStats != nullptr
        && (pStats->hasKind(MonsterKind::Immobile)
            || pStats->movementType == MonsterTable::MonsterMovementType::Stationary);
    actor.immobile = immobile || rowImmobile;
    return true;
}

bool OutdoorWorldRuntime::setMapActorTarget(size_t actorIndex, std::optional<size_t> targetActorIndex)
{
    if (!m_eventRuntimeState)
    {
        return false;
    }

    const auto living = [this](size_t index)
    {
        return index < m_mapActors.size() && !m_mapActors[index].isDead && m_mapActors[index].currentHp > 0;
    };
    const bool mm9Loop = living(actorIndex)
        && m_actorBehaviors.mm9LoopProfile(m_mapActors[actorIndex].monsterId, m_mapActors[actorIndex].mm9Civilian)
            != nullptr;

    if (!living(actorIndex) || (targetActorIndex && (*targetActorIndex == actorIndex || !living(*targetActorIndex)
        || !mm9Loop)))
    {
        return false;
    }

    wakeMapActors(actorIndex, 0);

    if (!targetActorIndex)
    {
        setMapActorHostileToParty(actorIndex, partyX(), partyY(), partyFootZ(), false);
        MapActorState &actor = m_mapActors[actorIndex];
        actor.hasDetectedParty = true;
        actor.hostilityType = std::max<uint8_t>(actor.hostilityType, 4);
    }

    if (mm9Loop)
    {
        m_eventRuntimeState->scriptedActorTargets[uint32_t(actorIndex)] = {
            targetActorIndex ? std::optional<uint32_t>(uint32_t(*targetActorIndex)) : std::nullopt};
    }

    return true;
}

bool OutdoorWorldRuntime::turnMapActors(std::optional<size_t> actorIndex, uint32_t group, float seconds)
{
    bool turnedAny = false;

    for (size_t index = 0; index < m_mapActors.size(); ++index)
    {
        MapActorState &actor = m_mapActors[index];

        if ((actorIndex ? index != *actorIndex : actor.group != group) || actor.isDead || actor.currentHp <= 0)
        {
            continue;
        }

        actor.controlMode = ActorControlMode::Enslaved;
        actor.controlRemainingSeconds = seconds > 0.0f ? seconds : TurnedForGoodSeconds;
        actor.hostileToParty = false;
        actor.hasDetectedParty = false;
        turnedAny = true;
    }

    return turnedAny;
}

bool OutdoorWorldRuntime::fireEventMissile(const EventMissileRequest &request)
{
    const MonsterProjectileEntry *pMissile =
        m_pMonsterProjectileTable != nullptr ? m_pMonsterProjectileTable->findByToken(request.missile) : nullptr;
    ResolvedProjectileDefinition definition = {};

    if (pMissile == nullptr
        || !resolveObjectProjectileDefinition(pMissile->objectId, pMissile->impactObjectId, definition))
    {
        return false;
    }

    const uint16_t objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    GameplayProjectileService::ProjectileSpawnRequest spawnRequest = {};
    spawnRequest.sourceKind = ProjectileState::SourceKind::Event;
    spawnRequest.sourceId = EventSpellSourceId;
    spawnRequest.definition = buildGameplayProjectileDefinition(definition, objectSpriteFrameIndex);
    spawnRequest.damage = request.damage;
    spawnRequest.damageType = GameMechanics::parseCombatDamageType(request.damageType);
    spawnRequest.shieldTier = pMissile->shieldTier;
    spawnRequest.impactSoundIdOverride = pMissile->impactSoundId;
    spawnRequest.explosionRadius = request.radius;
    spawnRequest.eventMissile = true;
    spawnRequest.eventMissileStrikesParty = request.strikesParty;
    spawnRequest.flightSeconds = request.flightSeconds;
    spawnRequest.sourceX = request.fromX;
    spawnRequest.sourceY = request.fromY;
    spawnRequest.sourceZ = request.fromZ;
    spawnRequest.targetX = request.toX;
    spawnRequest.targetY = request.toY;
    spawnRequest.targetZ = request.toZ;
    const GameplayProjectileService::ProjectileSpawnResult spawnResult =
        projectileService().spawnProjectile(spawnRequest);
    return applyProjectileSpawnEffects(
        spawnResult,
        projectileService().buildProjectileSpawnEffects(spawnResult),
        "event_missile",
        "event_missile_zero_distance");
}

bool OutdoorWorldRuntime::castPartySpell(const SpellCastRequest &request)
{
    if (request.sourceKind != RuntimeSpellSourceKind::Party)
    {
        return false;
    }

    return castSpell(request);
}

bool OutdoorWorldRuntime::castPartySpellProjectile(const GameplayPartySpellProjectileRequest &request)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::spellProjectile(request));
    }

    SpellCastRequest worldRequest = {};
    worldRequest.sourceKind = RuntimeSpellSourceKind::Party;
    worldRequest.sourceId = request.casterMemberIndex + 1;
    worldRequest.sourcePartyMemberIndex = request.casterMemberIndex;
    worldRequest.ability = MonsterAttackAbility::Spell1;
    worldRequest.spellId = request.spellId;
    worldRequest.skillLevel = request.skillLevel;
    worldRequest.skillMastery = static_cast<uint32_t>(request.skillMastery);
    worldRequest.damage = request.damage;
    worldRequest.damageType = request.damageType;
    worldRequest.attackBonus = 0;
    worldRequest.useActorHitChance = false;
    worldRequest.sourceX = request.sourceX;
    worldRequest.sourceY = request.sourceY;
    worldRequest.sourceZ = request.sourceZ;
    worldRequest.targetX = request.targetX;
    worldRequest.targetY = request.targetY;
    worldRequest.targetZ = request.targetZ;
    worldRequest.effectSoundIdOverride = request.effectSoundIdOverride;
    worldRequest.impactSoundIdOverride = request.impactSoundIdOverride;
    worldRequest.turnBasedPendingAction = request.turnBasedPendingAction;
    worldRequest.critical = request.critical;
    worldRequest.chainCount = request.chainCount;
    worldRequest.chainShare = request.chainShare;
    worldRequest.chainRadius = request.chainRadius;
    worldRequest.partyBlast = request.partyBlast;
    const uint32_t firstProjectileId = projectileService().nextProjectileId();
    const bool cast = castPartySpell(worldRequest);

    if (cast)
    {
        attachPartyMissileHoming(firstProjectileId, request.casterMemberIndex, request.targetActorIndex,
            request.targetZ, request.homing, request.retargetHoming);
    }

    return cast;
}

bool OutdoorWorldRuntime::spawnPartyProjectile(const PartyProjectileRequest &request)
{
    ResolvedProjectileDefinition definition = {};

    if (!resolveObjectProjectileDefinition(
            static_cast<int>(request.objectId),
            static_cast<int>(request.impactObjectId),
            definition))
    {
        return false;
    }

    const uint16_t objectSpriteFrameIndex = resolveRuntimeSpriteFrameIndex(
        m_pProjectileSpriteFrameTable,
        definition.objectSpriteId,
        definition.objectSpriteName);
    GameplayProjectileService::ProjectileSpawnRequest spawnRequest = {};
    spawnRequest.sourceKind = ProjectileState::SourceKind::Party;
    spawnRequest.sourceId = request.sourcePartyMemberIndex + 1;
    spawnRequest.sourcePartyMemberIndex = request.sourcePartyMemberIndex;

    // Hesper's Kinetic Coil: the wearer's missiles and spells fly faster.
    spawnRequest.speedMultiplier = implantProjectileSpeedMultiplier(
        m_pParty != nullptr ? m_pParty->member(request.sourcePartyMemberIndex) : nullptr);
    spawnRequest.definition = buildGameplayProjectileDefinition(definition, objectSpriteFrameIndex);

    spawnRequest.damage = request.damage;
    spawnRequest.critical = request.critical;
    spawnRequest.attackBonus = request.attackBonus;
    spawnRequest.useActorHitChance = request.useActorHitChance;
    spawnRequest.damageType = request.damageType;
    spawnRequest.shieldTier = request.shieldTier;
    spawnRequest.shieldModifiers = request.shieldModifiers;
    spawnRequest.weakerOfPhysicalAndFire = request.weakerOfPhysicalAndFire;
    spawnRequest.infusionDamage = request.infusionDamage;
    spawnRequest.infusionType = request.infusionType;
    spawnRequest.explosionRadius = request.explosionRadius;
    spawnRequest.blastMinimumDamage = request.blastMinimumDamage;
    spawnRequest.blastMaximumDamage = request.blastMaximumDamage;
    spawnRequest.chainCount = request.chainCount;
    spawnRequest.chainShare = request.chainShare;
    spawnRequest.chainRadius = request.chainRadius;
    spawnRequest.hitCredit = request.hitCredit;
    spawnRequest.quietBlast = request.quietBlast;
    spawnRequest.impactSoundIdOverride = request.impactSoundId;
    spawnRequest.turnBasedPendingAction = request.turnBasedPendingAction;
    spawnRequest.sourceX = request.sourceX;
    spawnRequest.sourceY = request.sourceY;
    spawnRequest.sourceZ = request.sourceZ;
    spawnRequest.targetX = request.targetX;
    spawnRequest.targetY = request.targetY;
    spawnRequest.targetZ = request.targetZ;
    spawnRequest.spawnForwardOffset = 0.0f;
    const GameplayProjectileService::ProjectileSpawnResult spawnResult =
        projectileService().spawnProjectile(spawnRequest);
    const GameplayProjectileService::ProjectileSpawnEffects spawnEffects =
        projectileService().buildProjectileSpawnEffects(spawnResult, false);

    if (blasterProjectileTraceEnabled() && projectileLooksLikeBlasterTraceTarget(spawnResult.projectile))
    {
        std::ostringstream out;
        out
            << "blaster_projectile_spawn scene=outdoor"
            << " source=party_attack"
            << " member=" << request.sourcePartyMemberIndex
            << " accepted=" << (spawnEffects.accepted ? 1 : 0)
            << " projectileId=" << spawnResult.projectile.projectileId
            << " object_id=" << spawnResult.projectile.objectDescriptionId
            << " object=\"" << definition.objectName << "\""
            << " sprite=\"" << definition.objectSpriteName << "\""
            << " flags=0x" << std::hex << definition.objectFlags << std::dec
            << " radius=" << definition.radius
            << " height=" << definition.height
            << " speed=" << definition.speed
            << " source=(" << spawnRequest.sourceX << "," << spawnRequest.sourceY << ","
            << spawnRequest.sourceZ << ")"
            << " target=(" << spawnRequest.targetX << "," << spawnRequest.targetY << ","
            << spawnRequest.targetZ << ")"
            << " dir=(" << spawnResult.directionX << "," << spawnResult.directionY << ","
            << spawnResult.directionZ << ")";
        writeBlasterProjectileTrace(out.str());
    }

    return applyProjectileSpawnEffects(
        spawnResult,
        spawnEffects,
        "party",
        "party_projectile_zero_distance");
}

void OutdoorWorldRuntime::startGameplayScreenOverlay(uint32_t colorAbgr, float durationSeconds, float peakAlpha)
{
    m_gameplayOverlayColorAbgr = colorAbgr;
    m_gameplayOverlayDurationSeconds = std::max(durationSeconds, 0.0f);
    m_gameplayOverlayRemainingSeconds = m_gameplayOverlayDurationSeconds;
    m_gameplayOverlayPeakAlpha = std::clamp(peakAlpha, 0.0f, 1.0f);
    m_atmosphereState.gameplayOverlayColorAbgr = m_gameplayOverlayColorAbgr;
    m_atmosphereState.gameplayOverlayAlpha = 0.0f;
}

bool OutdoorWorldRuntime::tryStartArmageddon(
    size_t casterMemberIndex,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    std::string &failureText)
{
    // A guest's game trying a cast it then asks the host for: the map is the host's to change, and the try leaves
    // its copy as it is.
    if (m_replicaDryRun)
    {
        return true;
    }

    if (!startArmageddon(
        m_armageddonState, m_pParty, casterMemberIndex, skillLevel, skillMastery, gameMinutes(), failureText))
    {
        return false;
    }

    m_armageddonState.sourcePlayer = actingPlayer();
    return true;
}

bool OutdoorWorldRuntime::tryStartTimeStop(size_t casterMemberIndex, uint32_t skillLevel, std::string &failureText)
{
    // A guest's trial: refused while its replica shows a stop; the host decides the rest.
    if (m_replicaDryRun)
    {
        failureText = m_timeStopState.active() ? Engine::tr("Time already stands still") : std::string();
        return !m_timeStopState.active();
    }

    if (m_replica || !startTimeStop(*this, m_timeStopState, m_pParty, casterMemberIndex, skillLevel, failureText))
    {
        return false;
    }

    m_timeStopState.sourcePlayer = actingPlayer();
    return true;
}

void OutdoorWorldRuntime::spawnFingerOfDeathVisual(
    std::array<float, 3> origin, std::array<float, 3> chest, FingerOfDeathOutcome outcome)
{
    showSpellAreaVisual({.kind = ReplicaWorldLook::Kind::FingerOfDeath, .spellId = spellIdValue(SpellId::FingerOfDeath),
        .x = chest[0], .y = chest[1], .z = chest[2], .origin = origin, .outcome = outcome});
}

void OutdoorWorldRuntime::spawnSpellAreaVisual(
    uint32_t spellId, float x, float y, float z, float yawRadians, float scale, float soundSeconds)
{
    // A guest's try of a class ability (Thunderclap's cone) shows nothing: its host's cast shows it, here too.
    if (m_replicaDryRun && isClassAbilitySpell(spellId))
    {
        return;
    }

    const ReplicaWorldLook look = {.kind = ReplicaWorldLook::Kind::SpellArea, .spellId = spellId, .x = x, .y = y,
        .z = z, .yawRadians = yawRadians, .height = scale, .soundSeconds = soundSeconds};

    // A guest's own class ability look (Whirlwind's swirl: its game strikes its spins itself) shows here at once; the
    // host shows it to the other players (playGuestWorldLook).
    if (m_replica && isClassAbilitySpell(spellId))
    {
        replicaWorldCall(ReplicaWorldCalls::areaLook(look));
    }

    showSpellAreaVisual(look);
}

bool OutdoorWorldRuntime::playGuestWorldLook(const ReplicaWorldLook &look)
{
    // A few seconds' worth at most should the world stand still.
    constexpr size_t MaxWaitingLooks = 64;

    if (m_replica || look.kind != ReplicaWorldLook::Kind::SpellArea || !isClassAbilitySpell(look.spellId))
    {
        return false;
    }

    // Shown at the next world update (m_guestWorldLooks): the guest's command this runs in holds this game's sounds.
    if (m_guestWorldLooks.size() < MaxWaitingLooks)
    {
        ReplicaWorldLook shown = look;
        shown.shownBy = actingPlayer();
        m_guestWorldLooks.push_back(shown);
    }

    return true;
}

void OutdoorWorldRuntime::showSpellAreaVisual(const ReplicaWorldLook &look)
{
    const uint32_t spellId = look.spellId;
    if (isSpellId(spellId, SpellId::RingOfFire) || isSpellId(spellId, SpellId::MoonRay)
        || look.kind == ReplicaWorldLook::Kind::FingerOfDeath)
    {
        if (!m_replicaDryRun)
        {
            shareReplicaWorldLook(look);
            if (m_pWorldFxSystem != nullptr)
            {
                m_pWorldFxSystem->spawnSpellGeometry(look, *this);
            }
        }
        return;
    }

    const float scale = look.height > 0.0f ? look.height : 1.0f;

    // A Summoning spell's burst (Bulwark, Swap, Sacrifice, a Swarm's conjuring) and a class ability's (Thunderclap's
    // cone, Whirlwind's swirl) show in the guests' games too.
    if (isSummoningSpell(spellId) || isClassAbilitySpell(spellId))
    {
        ++m_petLooks.counts().areas[spellId];
        shareReplicaWorldLook(look);
    }

    if (m_pWorldFxSystem != nullptr)
    {
        m_pWorldFxSystem->spawnSpellImpactEffect(
            look.spellId, look.x, look.y, look.z, look.spellId * 2654435761u, look.yawRadians, scale, look.soundSeconds);
    }

    // Spell Reaver's burst is heard where it strikes (the cast's own sound is the caster's); a cage's bars where they
    // break.
    const SpellId areaSpell = spellIdFromValue(spellId);

    if (areaSpell == SpellId::ArcaneSpellReaver || areaSpell == SpellId::ArcaneCage)
    {
        GameplayProjectileService::ProjectileAudioRequest request = {};
        request.soundId =
            areaSpell == SpellId::ArcaneCage ? ArcaneSpell::CageBreakSoundId : ArcaneSpell::ReaverImpactSoundId;
        request.reason = "arcane_area_impact";
        request.x = look.x;
        request.y = look.y;
        request.z = look.z;
        pushProjectileAudioEvent(request);
    }
}

std::pair<float, float> OutdoorWorldRuntime::timeStopSeconds() const
{
    return {m_timeStopState.remainingSeconds, m_timeStopState.totalSeconds};
}

bool OutdoorWorldRuntime::actorTimeStopped(const MapActorState &actor)
{
    return actor.arcane.timeStopRemainingSeconds > 0.0f && !actor.isDead && actor.aiState != ActorAiState::Dying
        && actor.aiState != ActorAiState::Dead;
}

void OutdoorWorldRuntime::showArcaneHolds()
{
    m_arcaneHeldActors.resize(m_mapActors.size(), 0);

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        const MapActorState &actor = m_mapActors[actorIndex];
        const bool alive = !actor.isDead && actor.currentHp > 0;
        const uint8_t held = (alive && actor.arcane.cageRemainingSeconds > 0.0f ? ArcaneSpell::HoldCage : 0)
            | (alive && actor.arcane.rootRemainingSeconds > 0.0f ? ArcaneSpell::HoldRoot : 0)
            | (alive && actor.arcane.markRemainingSeconds > 0.0f ? ArcaneSpell::HoldMark : 0);
        const uint8_t was = std::exchange(m_arcaneHeldActors[actorIndex], held);

        if ((held | was) == 0)
        {
            continue;
        }

        if ((was & ArcaneSpell::HoldCage) != 0 && (held & ArcaneSpell::HoldCage) == 0 && alive)
        {
            spawnSpellAreaVisual(
                spellIdValue(SpellId::ArcaneCage), actor.preciseX, actor.preciseY, actor.preciseZ, 0.0f);
        }

        if (m_pWorldFxSystem != nullptr)
        {
            for (const ArcaneSpell::HoldLook &look : ArcaneSpell::HoldLooks)
            {
                if (((held | was) & look.hold) != 0)
                {
                    m_pWorldFxSystem->setActorHoldFx(look.spellId, actorIndex, (held & look.hold) != 0,
                        actor.preciseX, actor.preciseY, actor.preciseZ, float(actor.height));
                }
            }
        }
    }
}

void OutdoorWorldRuntime::updateTimeStop(float deltaSeconds)
{
    if (!m_timeStopState.active() || deltaSeconds <= 0.0f)
    {
        return;
    }

    const bool ended = advanceTimeStop(m_timeStopState, deltaSeconds);

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];
        const bool held = actorTimeStopped(actor);
        actor.arcane.timeStopRemainingSeconds =
            ended ? 0.0f : std::max(0.0f, actor.arcane.timeStopRemainingSeconds - deltaSeconds);

        // Killed while held: it dies now, as it thaws.
        if (held && !actorTimeStopped(actor) && actor.currentHp <= 0)
        {
            beginOutdoorActorDeath(actorIndex);
            const MonsterTable::MonsterStatsEntry *pStats =
                m_pMonsterTable != nullptr ? m_pMonsterTable->findStatsById(actor.monsterId) : nullptr;

            if (pStats != nullptr)
            {
                pushOutdoorMonsterSound(actorIndex, pStats->deathSoundId, "monster_death");
            }
        }
    }
}

bool OutdoorWorldRuntime::canActivateWorldHit(
    const GameplayWorldHit &hit,
    GameplayInteractionMethod interactionMethod) const
{
    if (m_pInteractionView == nullptr)
    {
        return false;
    }

    const OutdoorInteractionController::InteractionInputMethod outdoorMethod =
        interactionMethod == GameplayInteractionMethod::Keyboard
            ? OutdoorInteractionController::InteractionInputMethod::Keyboard
            : OutdoorInteractionController::InteractionInputMethod::Mouse;

    return OutdoorInteractionController::canDispatchWorldActivation(*m_pInteractionView, hit, outdoorMethod);
}

bool OutdoorWorldRuntime::activateWorldHit(const GameplayWorldHit &hit)
{
    // A replica's host activates things for the player (PlayerCommands).
    if (m_replica)
    {
        return false;
    }

    if (m_pInteractionView == nullptr)
    {
        return false;
    }

    return OutdoorInteractionController::dispatchWorldActivation(*m_pInteractionView, hit);
}

bool OutdoorWorldRuntime::activateWorldHitFromSpell(const GameplayWorldHit &hit, uint32_t spellId)
{
    // On a guest's copy nothing is activated; its try of the cast answers whether there is something to act on.
    if (m_replica)
    {
        return m_replicaDryRun && hit.hasHit;
    }

    EventRuntimeState *pRuntimeState = eventRuntimeState();
    const uint32_t previousSpellId = pRuntimeState != nullptr ? pRuntimeState->activeEventSpellId : 0;

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->activeEventSpellId = spellId;
    }

    const bool activated = activateWorldHit(hit);

    if (pRuntimeState != nullptr)
    {
        pRuntimeState->activeEventSpellId = previousSpellId;
    }

    return activated;
}

bool OutdoorWorldRuntime::canActivateTelekinesisTarget(const GameplayWorldHit &hit) const
{
    if (!hit.hasHit)
    {
        return false;
    }

    if (hit.kind == GameplayWorldHitKind::Chest && hit.container)
    {
        return hit.container->sourceKind == GameplayWorldContainerSourceKind::Chest
            && hit.container->sourceIndex < m_chests.size();
    }

    if (hit.kind == GameplayWorldHitKind::Corpse && hit.container)
    {
        return hit.container->sourceKind == GameplayWorldContainerSourceKind::Corpse;
    }

    if (m_pInteractionView == nullptr)
    {
        return false;
    }

    return OutdoorInteractionController::canActivateTelekinesisTarget(*m_pInteractionView, hit);
}

bool OutdoorWorldRuntime::activateTelekinesisTarget(const GameplayWorldHit &hit)
{
    // A replica's host activates things for the player (PlayerCommands). The try a guest's game makes of its own
    // cast says whether the thing could be reached, so that the cast is asked of the host at all.
    if (m_replica)
    {
        return m_replicaDryRun && canActivateTelekinesisTarget(hit);
    }

    if (!canActivateTelekinesisTarget(hit))
    {
        return false;
    }

    if (hit.kind == GameplayWorldHitKind::Chest && hit.container)
    {
        const uint32_t chestId = static_cast<uint32_t>(hit.container->sourceIndex);

        if (attemptOpenChest(chestId, true))
        {
            if (chestId < m_openedChests.size())
            {
                m_openedChests[chestId] = true;
            }

            if (chestId < m_chests.size())
            {
                m_chests[chestId].flags |= static_cast<uint16_t>(EvtChestFlag::Opened);
            }

            activateChestView(chestId);
            return true;
        }

        return false;
    }

    if (hit.kind == GameplayWorldHitKind::Corpse && hit.container)
    {
        if (m_pParty == nullptr || !openMapActorCorpseView(hit.container->sourceIndex))
        {
            return false;
        }

        const GameplayCorpseAutoLootResult lootResult =
            autoLootActiveCorpseView(*this, *m_pParty, m_pItemTable, nullptr);
        return lootResult.lootedAny || lootResult.blockedByInventory || lootResult.empty;
    }

    if (m_pInteractionView == nullptr)
    {
        return false;
    }

    EventRuntimeState *pEventRuntimeState = eventRuntimeState();
    const bool previousTelekinesisEvent =
        pEventRuntimeState != nullptr && pEventRuntimeState->activeEventOpenedByTelekinesis;

    if (pEventRuntimeState != nullptr)
    {
        pEventRuntimeState->activeEventOpenedByTelekinesis = true;
    }

    const bool activated = OutdoorInteractionController::dispatchTelekinesisActivation(*m_pInteractionView, hit);

    if (pEventRuntimeState != nullptr)
    {
        pEventRuntimeState->activeEventOpenedByTelekinesis = previousTelekinesisEvent;
    }

    return activated;
}

GameplayPendingSpellWorldTargetFacts OutdoorWorldRuntime::pickPendingSpellWorldTarget(
    const GameplayWorldPickRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::pickPendingSpellWorldTarget(
        *m_pInteractionView,
        *m_pOutdoorMapData,
        request);
}

GameplayWorldHit OutdoorWorldRuntime::pickKeyboardInteractionTarget(const GameplayWorldPickRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::pickKeyboardInteractionTarget(
        *m_pInteractionView,
        *m_pOutdoorMapData,
        request);
}

GameplayWorldHit OutdoorWorldRuntime::pickHeldItemWorldTarget(const GameplayWorldPickRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::pickHeldItemWorldTarget(
        *m_pInteractionView,
        *m_pOutdoorMapData,
        request);
}

GameplayWorldHit OutdoorWorldRuntime::pickMouseInteractionTarget(const GameplayWorldPickRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::pickCurrentInteractionTarget(
        *m_pInteractionView,
        *m_pOutdoorMapData,
        request);
}

GameplayWorldHit OutdoorWorldRuntime::pickPartyAttackTarget(const GameplayWorldPickRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::pickPartyAttackTarget(
        *m_pInteractionView,
        *m_pOutdoorMapData,
        request);
}

GameplayWorldHoverCacheState OutdoorWorldRuntime::worldHoverCacheState() const
{
    if (m_pInteractionView == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::worldHoverCacheState(*m_pInteractionView);
}

GameplayHoverStatusPayload OutdoorWorldRuntime::refreshWorldHover(const GameplayWorldHoverRequest &request)
{
    if (m_pInteractionView == nullptr || m_pOutdoorMapData == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::refreshWorldHover(*m_pInteractionView, *m_pOutdoorMapData, request);
}

GameplayHoverStatusPayload OutdoorWorldRuntime::readCachedWorldHover()
{
    if (m_pInteractionView == nullptr)
    {
        return {};
    }

    return OutdoorInteractionController::readCachedWorldHover(*m_pInteractionView);
}

void OutdoorWorldRuntime::clearWorldHover()
{
    if (m_pInteractionView != nullptr)
    {
        OutdoorInteractionController::clearWorldHover(*m_pInteractionView);
    }
}

bool OutdoorWorldRuntime::canUseHeldItemOnWorld(const GameplayWorldHit &hit) const
{
    return canActivateWorldHit(hit, GameplayInteractionMethod::Mouse);
}

bool OutdoorWorldRuntime::useHeldItemOnWorld(const GameplayWorldHit &hit)
{
    return activateWorldHit(hit);
}

void OutdoorWorldRuntime::applyPendingSpellCastWorldEffects(const PartySpellCastResult &castResult)
{
    if (m_pWorldFxSystem == nullptr)
    {
        return;
    }

    m_pWorldFxSystem->triggerPartySpellFx(castResult);
}

bool OutdoorWorldRuntime::dropHeldItemToWorld(const GameplayHeldItemDropRequest &request)
{
    // A replica does not change its map: its host does this for the player (ReplicaWorldCalls.h).
    if (m_replica)
    {
        return replicaWorldCall(ReplicaWorldCalls::dropHeldItem(request));
    }

    return spawnWorldItem(
        request.item,
        request.sourceX,
        request.sourceY,
        request.sourceZ,
        request.yawRadians);
}

bool OutdoorWorldRuntime::tryGetGameplayMinimapState(GameplayMinimapState &state) const
{
    state = {};

    if (m_map.fileName.empty() || m_pPartyRuntime == nullptr)
    {
        return false;
    }

    const Party &runtimeParty = m_pPartyRuntime->party();
    const PartyBuffState *pWizardEyeBuff = runtimeParty.partyBuff(PartyBuffId::WizardEye);
    const SkillMastery wizardEyeMastery =
        pWizardEyeBuff != nullptr ? pWizardEyeBuff->skillMastery : SkillMastery::None;
    const OutdoorMoveState &moveState = m_pPartyRuntime->movementState();

    if ((m_pOutdoorMapData != nullptr && m_pOutdoorMapData->mapPresentation)
        || toLowerCopy(m_map.worldId) == "mm9")
    {
        if (m_pOutdoorMapData == nullptr || !m_pOutdoorMapData->mapPresentation
            || !applyMapPresentationToMinimapState(
                *m_pOutdoorMapData->mapPresentation,
                moveState.footZ,
                state))
        {
            return false;
        }
    }
    else if (isIndoorMap())
    {
        state.textureName.clear();
        state.vectorBackground = true;
        state.backgroundColorAbgr = 0xff780000u;
        state.zoom = 1024.0f;
    }
    else
    {
        state.textureName = toLowerCopy(std::filesystem::path(m_map.fileName).stem().string());
        state.zoom = 512.0f;
    }

    if (m_pOutdoorMapData != nullptr)
    {
        // The reveal mask always spans the terrain frame; without a presentation, so does the map image.
        const float halfExtent = m_pOutdoorMapData->terrainHalfExtent();
        state.revealSide = m_pOutdoorMapData->journalRevealSide();
        state.revealHalfExtent = halfExtent;

        if (!m_pOutdoorMapData->mapPresentation)
        {
            state.worldMinX = -halfExtent;
            state.worldMaxX = halfExtent;
            state.worldMinY = -halfExtent;
            state.worldMaxY = halfExtent;
        }
    }

    const GameplayMinimapPoint partyPoint = gameplayMinimapWorldToUv(state, moveState.x, moveState.y);
    state.partyU = partyPoint.x;
    state.partyV = partyPoint.y;
    state.wizardEyeActive = pWizardEyeBuff != nullptr;
    state.wizardEyeShowsExpertObjects = wizardEyeMastery >= SkillMastery::Expert;
    state.wizardEyeShowsDecorations = state.wizardEyeActive;
    return true;
}

void OutdoorWorldRuntime::collectGameplayMinimapLines(std::vector<GameplayMinimapLineState> &lines)
{
    lines.clear();

    if (!isIndoorMap()
        || m_pOutdoorMapData == nullptr
        || m_pOutdoorMapData->mapPresentation
        || !m_pOutdoorMapData->navigationData
        || m_pPartyRuntime == nullptr)
    {
        return;
    }

    constexpr float MinimapHalfRange = 6144.0f;
    constexpr float MinimapLevelTolerance = 512.0f;
    constexpr float MinimapCacheCellSize = 512.0f;
    constexpr float MinimapCacheLevelSize = 256.0f;
    const float halfExtent = m_pOutdoorMapData->terrainHalfExtent();
    const OutdoorMoveState &moveState = m_pPartyRuntime->movementState();
    const int32_t cacheCellX = static_cast<int32_t>(std::floor(moveState.x / MinimapCacheCellSize));
    const int32_t cacheCellY = static_cast<int32_t>(std::floor(moveState.y / MinimapCacheCellSize));
    const int32_t cacheLevel = static_cast<int32_t>(std::floor(moveState.footZ / MinimapCacheLevelSize));
    uint64_t mechanismSignature = m_eventRuntimeState ? m_eventRuntimeState->outdoorSurfaceRevision : 0;

    if (m_eventRuntimeState)
    {
        for (const std::pair<const uint32_t, RuntimeMechanismState> &entry : m_eventRuntimeState->mechanisms)
        {
            const uint64_t quantizedDistance = static_cast<uint64_t>(std::lround(entry.second.currentDistance * 64.0f));
            const uint64_t component = static_cast<uint64_t>(entry.first) * 0x9e3779b185ebca87ULL
                ^ static_cast<uint64_t>(entry.second.state) * 0xc2b2ae3d27d4eb4fULL
                ^ quantizedDistance * 0x165667b19e3779f9ULL;
            mechanismSignature ^= component;
        }
    }

    if (m_enclosedMinimapLinesValid
        && m_enclosedMinimapCellX == cacheCellX
        && m_enclosedMinimapCellY == cacheCellY
        && m_enclosedMinimapLevel == cacheLevel
        && m_enclosedMinimapMechanismSignature == mechanismSignature)
    {
        lines = m_cachedEnclosedMinimapLines;
        return;
    }

    std::set<std::array<int32_t, 4>> emittedEdges;
    std::vector<std::optional<OutdoorBModelRuntimeTransformState>> runtimeTransforms(
        m_pOutdoorMapData->bmodels.size());
    std::vector<bool> runtimeTransformResolved(m_pOutdoorMapData->bmodels.size(), false);

    for (const OutdoorNavigationFacetReference &reference : m_pOutdoorMapData->navigationData->facets)
    {
        if (reference.kind != OutdoorNavigationFacetKind::Barrier
            || reference.bModelIndex >= m_pOutdoorMapData->bmodels.size())
        {
            continue;
        }

        const OutdoorBModel &bModel = m_pOutdoorMapData->bmodels[reference.bModelIndex];
        if (reference.faceIndex >= bModel.faces.size())
        {
            continue;
        }

        const OutdoorBModelFace &face = bModel.faces[reference.faceIndex];
        for (size_t vertexIndex = 0; vertexIndex < face.vertexIndices.size(); ++vertexIndex)
        {
            const size_t nextVertexIndex = (vertexIndex + 1) % face.vertexIndices.size();
            const uint16_t firstIndex = face.vertexIndices[vertexIndex];
            const uint16_t secondIndex = face.vertexIndices[nextVertexIndex];
            if (firstIndex >= bModel.vertices.size() || secondIndex >= bModel.vertices.size())
            {
                continue;
            }

            const OutdoorBModelVertex &sourceFirst = bModel.vertices[firstIndex];
            const OutdoorBModelVertex &sourceSecond = bModel.vertices[secondIndex];
            bx::Vec3 first = {
                static_cast<float>(sourceFirst.x),
                static_cast<float>(sourceFirst.y),
                static_cast<float>(sourceFirst.z)};
            bx::Vec3 second = {
                static_cast<float>(sourceSecond.x),
                static_cast<float>(sourceSecond.y),
                static_cast<float>(sourceSecond.z)};

            if (reference.dynamic)
            {
                if (!runtimeTransformResolved[reference.bModelIndex])
                {
                    runtimeTransforms[reference.bModelIndex] =
                        outdoorBModelRuntimeTransform(m_eventRuntimeState ? &*m_eventRuntimeState : nullptr,
                            reference.bModelIndex);
                    runtimeTransformResolved[reference.bModelIndex] = true;
                }

                first = applyOutdoorBModelRuntimeTransform(runtimeTransforms[reference.bModelIndex], first);
                second = applyOutdoorBModelRuntimeTransform(runtimeTransforms[reference.bModelIndex], second);
            }

            if ((first.x == second.x && first.y == second.y)
                || std::max(first.z, second.z) < moveState.footZ - MinimapLevelTolerance
                || std::min(first.z, second.z) > moveState.footZ + MinimapLevelTolerance
                || (first.x < moveState.x - MinimapHalfRange && second.x < moveState.x - MinimapHalfRange)
                || (first.x > moveState.x + MinimapHalfRange && second.x > moveState.x + MinimapHalfRange)
                || (first.y < moveState.y - MinimapHalfRange && second.y < moveState.y - MinimapHalfRange)
                || (first.y > moveState.y + MinimapHalfRange && second.y > moveState.y + MinimapHalfRange))
            {
                continue;
            }

            std::array<int32_t, 4> edge = {
                static_cast<int32_t>(std::lround(first.x)),
                static_cast<int32_t>(std::lround(first.y)),
                static_cast<int32_t>(std::lround(second.x)),
                static_cast<int32_t>(std::lround(second.y))};
            if (std::pair(edge[2], edge[3]) < std::pair(edge[0], edge[1]))
            {
                edge = {edge[2], edge[3], edge[0], edge[1]};
            }
            if (!emittedEdges.insert(edge).second)
            {
                continue;
            }

            GameplayMinimapLineState line = {};
            line.u0 = (static_cast<float>(edge[0]) + halfExtent) / (halfExtent * 2.0f);
            line.v0 = (halfExtent - static_cast<float>(edge[1])) / (halfExtent * 2.0f);
            line.u1 = (static_cast<float>(edge[2]) + halfExtent) / (halfExtent * 2.0f);
            line.v1 = (halfExtent - static_cast<float>(edge[3])) / (halfExtent * 2.0f);
            line.colorAbgr = 0xffa0a0a0u;
            lines.push_back(line);
        }
    }

    m_enclosedMinimapCellX = cacheCellX;
    m_enclosedMinimapCellY = cacheCellY;
    m_enclosedMinimapLevel = cacheLevel;
    m_enclosedMinimapMechanismSignature = mechanismSignature;
    m_cachedEnclosedMinimapLines = lines;
    m_enclosedMinimapLinesValid = true;
}

void OutdoorWorldRuntime::collectGameplayMinimapMarkers(std::vector<GameplayMinimapMarkerState> &markers) const
{
    markers.clear();

    GameplayMinimapState minimapState = {};

    if (!tryGetGameplayMinimapState(minimapState))
    {
        return;
    }

    // Markers are cached for a moment while the party moves, so actors a little outside the window are kept; the
    // renderer clips them to the circle. Actors farther out are skipped before anything is built for them.
    const float marginU = minimapState.uSpan * 0.25f;
    const float marginV = minimapState.vSpan * 0.25f;

    for (size_t actorIndex = 0; actorIndex < mapActorCount(); ++actorIndex)
    {
        const MapActorState *pActor = mapActorState(actorIndex);

        if (pActor == nullptr || pActor->isInvisible)
        {
            continue;
        }

        // A living Summoner's pet always shows (the party knows its own), every other actor only to Wizard Eye.
        const bool pet = pActor->petKind != SummonedPetKind::None && !pActor->isDead && pActor->currentHp > 0;

        if (!pet && !minimapState.wizardEyeActive)
        {
            continue;
        }

        const GameplayMinimapPoint markerPoint = gameplayMinimapWorldToUv(
            minimapState,
            static_cast<float>(pActor->x),
            static_cast<float>(pActor->y));

        if (markerPoint.x < minimapState.u0 - marginU || markerPoint.x > minimapState.u0 + minimapState.uSpan + marginU
            || markerPoint.y < minimapState.v0 - marginV
            || markerPoint.y > minimapState.v0 + minimapState.vSpan + marginV)
        {
            continue;
        }

        const bool hostileToParty =
            pActor->hostileToParty && !outdoorActorIsPartyControlled(pActor->controlMode);

        // Outdoors every living actor in the window is known, whether or not it was ever near the party.
        if (!wizardEyeShowsActorMarker(
                pActor->isDead,
                outdoorMapActorCorpseWasConsumed(m_mapActorCorpseViews, actorIndex),
                true))
        {
            continue;
        }

        GameplayMinimapMarkerState marker = {};
        marker.type = pet ? GameplayMinimapMarkerType::PetActor
            : pActor->isDead ? GameplayMinimapMarkerType::CorpseActor
            : hostileToParty ? GameplayMinimapMarkerType::HostileActor : GameplayMinimapMarkerType::FriendlyActor;
        marker.u = markerPoint.x;
        marker.v = markerPoint.y;
        markers.push_back(marker);
    }

    if (!minimapState.wizardEyeActive)
    {
        return;
    }

    if (minimapState.wizardEyeShowsExpertObjects)
    {
        for (size_t worldItemIndex = 0; worldItemIndex < worldItemCount(); ++worldItemIndex)
        {
            const WorldItemState *pWorldItem = worldItemState(worldItemIndex);

            if (pWorldItem == nullptr)
            {
                continue;
            }

            GameplayMinimapMarkerState marker = {};
            marker.type = (pWorldItem->attributes & SpriteAttrSpotted) != 0
                ? GameplayMinimapMarkerType::SpottedWorldItem
                : GameplayMinimapMarkerType::WorldItem;
            const GameplayMinimapPoint markerPoint = gameplayMinimapWorldToUv(
                minimapState,
                pWorldItem->x,
                pWorldItem->y);
            marker.u = markerPoint.x;
            marker.v = markerPoint.y;
            markers.push_back(marker);
        }

        for (size_t projectileIndex = 0; projectileIndex < projectileCount(); ++projectileIndex)
        {
            const ProjectileState *pProjectile = projectileState(projectileIndex);

            if (pProjectile == nullptr)
            {
                continue;
            }

            GameplayMinimapMarkerState marker = {};
            marker.type = GameplayMinimapMarkerType::Projectile;
            const GameplayMinimapPoint markerPoint = gameplayMinimapWorldToUv(
                minimapState,
                pProjectile->x,
                pProjectile->y);
            marker.u = markerPoint.x;
            marker.v = markerPoint.y;
            markers.push_back(marker);
        }
    }

    if (minimapState.wizardEyeShowsDecorations
        && m_pOutdoorMapDeltaData != nullptr
        && m_pOutdoorMapData != nullptr)
    {
        const std::vector<bool> hiddenDecorations = hiddenDecorationEntities();

        for (size_t entityIndex = 0; entityIndex < m_pOutdoorMapData->entities.size(); ++entityIndex)
        {
            if (entityIndex >= m_pOutdoorMapDeltaData->decorationFlags.size())
            {
                continue;
            }

            if ((m_pOutdoorMapDeltaData->decorationFlags[entityIndex] & LevelDecorationVisibleOnMap) == 0
                || (entityIndex < hiddenDecorations.size() && hiddenDecorations[entityIndex]))
            {
                continue;
            }

            const OutdoorEntity &entity = m_pOutdoorMapData->entities[entityIndex];

            GameplayMinimapMarkerState marker = {};
            marker.type = GameplayMinimapMarkerType::Decoration;
            const GameplayMinimapPoint markerPoint = gameplayMinimapWorldToUv(
                minimapState,
                static_cast<float>(entity.x),
                static_cast<float>(entity.y));
            marker.u = markerPoint.x;
            marker.v = markerPoint.y;
            markers.push_back(marker);
        }
    }
}

bool OutdoorWorldRuntime::isArmageddonActive() const
{
    return m_armageddonState.active();
}

float OutdoorWorldRuntime::armageddonCameraShakeYawRadians() const
{
    return m_armageddonState.cameraShakeYawRadians;
}

float OutdoorWorldRuntime::armageddonCameraShakePitchRadians() const
{
    return m_armageddonState.cameraShakePitchRadians;
}

void OutdoorWorldRuntime::updateArmageddon(float deltaSeconds, float partyX, float partyY, float partyZ)
{
    if (!m_armageddonState.active())
    {
        m_armageddonState.cameraShakeYawRadians = 0.0f;
        m_armageddonState.cameraShakePitchRadians = 0.0f;
        return;
    }

    const ArmageddonStep step = advanceArmageddon(m_armageddonState, deltaSeconds, static_cast<uint32_t>(m_mapId));
    spawnArmageddonStrikes(step, partyX, partyY, partyZ);

    if (!step.detonate)
    {
        return;
    }

    resolveArmageddonDetonation(partyX, partyY, partyZ);
    m_armageddonState = {};
}

// Spawns the meteors and actor strikes whose time falls in the step. They are presentation only (the enhanced spell
// effects; nothing in the classic style) and derive from the cast, so they need no saved state.
void OutdoorWorldRuntime::spawnArmageddonStrikes(const ArmageddonStep &step, float partyX, float partyY, float partyZ)
{
    if (m_pWorldFxSystem == nullptr || m_pOutdoorMapData == nullptr)
    {
        return;
    }

    const uint32_t spellId = spellIdValue(SpellId::Armageddon);

    for (const ArmageddonMeteor &meteor :
        armageddonMeteors(m_armageddonState, step, static_cast<uint32_t>(m_mapId), partyX, partyY))
    {
        const float z = worldItemFloorHeight(*m_pOutdoorMapData, meteor.x, meteor.y, partyZ + 1000.0f);
        m_pWorldFxSystem->spawnSpellImpactEffect(spellId, meteor.x, meteor.y, z, meteor.seed);
    }

    if (!armageddonStrikesDue(step))
    {
        return;
    }

    size_t strikes = 0;

    for (const MapActorState &actor : m_mapActors)
    {
        if (strikes >= ArmageddonMaxActorStrikes)
        {
            break;
        }

        const float deltaX = actor.preciseX - partyX;
        const float deltaY = actor.preciseY - partyY;

        if (isActorUnavailableForCombat(actor)
            || deltaX * deltaX + deltaY * deltaY > ArmageddonStrikeRange * ArmageddonStrikeRange)
        {
            continue;
        }

        m_pWorldFxSystem->spawnSpellImpactEffect(
            spellId,
            actor.preciseX,
            actor.preciseY,
            actor.preciseZ,
            armageddonStrikeSeed(m_armageddonState, actor.actorId));
        ++strikes;
    }
}

void OutdoorWorldRuntime::resolveArmageddonDetonation(float partyX, float partyY, float partyZ)
{
    if (m_pParty == nullptr)
    {
        return;
    }

    const uint32_t sourceMemberIndex = m_armageddonState.casterMemberIndex;
    const Party *pCasterParty = playerParty(m_armageddonState.sourcePlayer);

    for (size_t actorIndex = 0; actorIndex < m_mapActors.size(); ++actorIndex)
    {
        MapActorState &actor = m_mapActors[actorIndex];

        if (isActorUnavailableForCombat(actor))
        {
            continue;
        }

        const int beforeHp = actor.currentHp;
        const int monsterDamage =
            armageddonMonsterDamage(m_armageddonState, pCasterParty, m_pSpellTable, spellDamagePercent());
        const bool applied = applyPartyAttackToMapActor(
            actorIndex, monsterDamage, partyX, partyY, partyZ, ShieldAttackTier::Spell);

        if (!applied)
        {
            continue;
        }

        if (m_pGameplayCombatController != nullptr)
        {
            m_pGameplayCombatController->setRecordingPlayer(m_armageddonState.sourcePlayer);
            m_pGameplayCombatController->recordPartyProjectileActorImpact(
                0,
                sourceMemberIndex,
                actor.actorId,
                monsterDamage,
                GameMechanics::spellCombatDamageType(spellIdValue(SpellId::Armageddon), m_pSpellTable),
                spellIdValue(SpellId::Armageddon),
                true,
                beforeHp > 0 && actor.currentHp <= 0);
            m_pGameplayCombatController->setRecordingPlayer(LocalPlayer);
        }

        if (actor.currentHp > 0)
        {
            actor.stunRemainingSeconds = std::max(actor.stunRemainingSeconds, 1.0f);
            actor.aiState = ActorAiState::Stunned;
            actor.animation = ActorAnimation::GotHit;
            actor.actionSeconds = std::max(actor.actionSeconds, actor.stunRemainingSeconds);
        }
    }

    // It strikes everyone on the map: every player's party, whoever cast it. With several players a party that is
    // down is out of the fight (GameplayCombatController::handleAndClearPendingCombatEvents).
    if (m_guestBodies.empty() || m_pParty->hasActableMember())
    {
        applyArmageddonToParty(m_armageddonState, *m_pParty, spellDamagePercent());
    }

    for (const GameplayGuestBody &guest : m_guestBodies)
    {
        if (guest.pParty != nullptr && guest.pParty->hasActableMember())
        {
            applyArmageddonToParty(m_armageddonState, *guest.pParty, spellDamagePercent());
        }
    }

    startGameplayScreenOverlay(makeAbgr(255, 56, 24), 0.6f, 0.72f);
}

const EventRuntimeState *OutdoorWorldRuntime::eventRuntimeState() const
{
    if (!m_eventRuntimeState)
    {
        return nullptr;
    }

    return &*m_eventRuntimeState;
}

bool OutdoorWorldRuntime::scriptedChestOpens(uint32_t chestId) const
{
    if (chestId >= m_chests.size() || m_pParty == nullptr)
    {
        return true;
    }

    const uint16_t flags = chestFlagsWithEventBits(m_chests[chestId].flags, eventRuntimeState(), chestId);
    return chestOpensForParty(*m_pParty, m_map, flags);
}
}
