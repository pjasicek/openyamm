#pragma once

#include "game/indoor/IndoorPartyRuntime.h"
#include "game/indoor/IndoorWorldRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/events/EventRuntime.h"
#include "game/maps/MapDeltaData.h"
#include "game/maps/MapStateCarryOver.h"
#include "game/mm9/Mm9PositionedTransitionRuntime.h"
#include "game/mm9/Mm9TeacherSchedule.h"
#include "game/scene/IMapSceneRuntime.h"
#include "game/tables/ChestTable.h"

#include <cstddef>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
struct DecorationBillboardSet;
class DecorationTable;
class GameplayActorService;
class GameplayCombatController;
class GameplayProjectileService;
class MergedBolsterMapTable;
class MergedBolsterMonsterTable;
class MergedNpcProfessionTable;
class MonsterProjectileTable;
class NpcDialogTable;
class Mm9MapTransitionTable;
class Mm9TeacherScheduleTable;
class SpriteFrameTable;
class SpellTable;

class IndoorSceneRuntime : public IMapSceneRuntime
{
public:
    using TimerState = ScriptedEventTimerState;

    struct Snapshot
    {
        std::optional<MapDeltaData> mapDeltaData;
        std::optional<EventRuntimeState> eventRuntimeState;
        IndoorWorldRuntime::Snapshot worldRuntime;
        IndoorPartyRuntime::Snapshot partyRuntime;
        std::vector<TimerState> timers;
        std::optional<IndoorMoveState> lastProcessedPartyMoveStateForFaceTriggers;
        std::optional<size_t> lastPartyFloorFaceForPressurePlateTriggers;
        float mechanismAccumulatorMilliseconds = 0.0f;
        // The map's layout this state belongs to (MapAssetInfo::layoutIdentity), stamped by GameSession when it is
        // captured; 0 in saves before version 160. Entering a map of another layout resets its state.
        uint64_t mapLayoutIdentity = 0;
        uint64_t modRevision = 0;
        uint64_t modPlacements = 0;
        // For a save that goes on with other mods (game/maps/ModSaveChange.h). The identity and the number of
        // decorations the map has without the entrances and decorations mods added (0: they added nothing, and
        // mapLayoutIdentity is that identity), and what else they added (contentMapBindings, 0: nothing).
        uint64_t modBaseIdentity = 0;
        uint32_t modBaseEntities = 0;
        uint64_t modBindings = 0;
        // The number of the first chest mods added (MapAssetInfo::contentModFirstChest).
        uint32_t modFirstChest = 0;
        // The mods changed since the state was saved: mapLayoutIdentity is the map's without their entrances and
        // decorations, and is compared with that when the map is entered. Never set in ordinary play.
        bool modSetChanged = false;
        DoomfallOptions doomfall;
        // What a reset hands to the rebuilt map (docs/SAVED_MAP_STATE_IDENTITY.md), from version 214: the automap
        // lines it revealed, by their end points (revealedIndoorOutlineKeys), and how many of its actors the map
        // placed itself (the spawn points' follow), stamped by GameSession with the identity; unknown in older saves.
        static constexpr uint32_t UnknownPlacedActorCount = 0xffffffffu;
        std::vector<uint64_t> revealedOutlineKeys;
        uint32_t placedActorCount = UnknownPlacedActorCount;
    };

    IndoorSceneRuntime(
        const std::string &mapFileName,
        const MapStatsEntry &map,
        const IndoorMapData &indoorMapData,
        const MonsterTable &monsterTable,
        const MonsterProjectileTable &monsterProjectileTable,
        const ObjectTable &objectTable,
        const SpellTable &spellTable,
        const ItemTable &itemTable,
        const ChestTable &chestTable,
        Party &party,
        const std::optional<MapDeltaData> &indoorMapDeltaData,
        const std::optional<EventRuntimeState> &eventRuntimeState,
        const std::optional<ScriptedEventProgram> &localEventProgram,
        const std::optional<ScriptedEventProgram> &globalEventProgram,
        GameplayActorService *pGameplayActorService,
        GameplayProjectileService *pGameplayProjectileService,
        GameplayCombatController *pGameplayCombatController = nullptr,
        const SpriteFrameTable *pActorSpriteFrameTable = nullptr,
        const SpriteFrameTable *pProjectileSpriteFrameTable = nullptr,
        const DecorationBillboardSet *pIndoorDecorationBillboardSet = nullptr,
        const MergedBolsterMapTable *pMergedBolsterMapTable = nullptr,
        const MergedBolsterMonsterTable *pMergedBolsterMonsterTable = nullptr,
        bool bolsterMonstersEnabled = false,
        const NpcDialogTable *pNpcDialogTable = nullptr,
        const MapItemSourceData *pItemSourceData = nullptr,
        const Mm9MapTransitionTable *pMm9MapTransitionTable = nullptr,
        const Mm9TeacherScheduleTable *pMm9TeacherScheduleTable = nullptr,
        const MergedNpcProfessionTable *pNpcProfessionTable = nullptr,
        std::optional<uint32_t> visitSeed = std::nullopt,
        const ActorBehaviorCatalog *pBehaviorCatalog = nullptr
    );
    IndoorSceneRuntime(
        const std::string &mapFileName,
        const MapStatsEntry &map,
        const IndoorMapData &indoorMapData,
        const MonsterTable &monsterTable,
        const ObjectTable &objectTable,
        const ItemTable &itemTable,
        const ChestTable &chestTable,
        Party &party,
        const std::optional<MapDeltaData> &indoorMapDeltaData,
        const std::optional<EventRuntimeState> &eventRuntimeState,
        const std::optional<ScriptedEventProgram> &localEventProgram,
        const std::optional<ScriptedEventProgram> &globalEventProgram,
        GameplayActorService *pGameplayActorService,
        const SpriteFrameTable *pActorSpriteFrameTable = nullptr,
        const DecorationBillboardSet *pIndoorDecorationBillboardSet = nullptr,
        const MergedBolsterMapTable *pMergedBolsterMapTable = nullptr,
        const MergedBolsterMonsterTable *pMergedBolsterMonsterTable = nullptr,
        bool bolsterMonstersEnabled = false,
        const NpcDialogTable *pNpcDialogTable = nullptr,
        const MapItemSourceData *pItemSourceData = nullptr,
        const Mm9MapTransitionTable *pMm9MapTransitionTable = nullptr,
        const Mm9TeacherScheduleTable *pMm9TeacherScheduleTable = nullptr,
        const MergedNpcProfessionTable *pNpcProfessionTable = nullptr
    );

    SceneKind kind() const override;
    const std::string &currentMapFileName() const override;
    Party &party() override;
    const Party &party() const override;
    EventRuntimeState *eventRuntimeState() override;
    const EventRuntimeState *eventRuntimeState() const override;
    ISceneEventContext *sceneEventContext() override;
    std::optional<EventRuntimeState::PendingMapMove> consumePendingMapMove() override;
    void advanceGameMinutes(float minutes) override;
    void advanceTurnBasedGameMinutes(float minutes) override;

    const std::optional<MapDeltaData> &mapDeltaData() const;
    const std::optional<EventRuntimeState> &eventRuntimeStateStorage() const;
    const std::optional<ScriptedEventProgram> &localEventProgram() const override;
    const std::optional<ScriptedEventProgram> &globalEventProgram() const override;
    IndoorPartyRuntime &partyRuntime();
    const IndoorPartyRuntime &partyRuntime() const;
    const IndoorMapData *indoorMapData() const
    {
        return m_pIndoorMapData;
    }
    IndoorWorldRuntime &worldRuntime();
    const IndoorWorldRuntime &worldRuntime() const;
    Snapshot snapshot() const;
    void restoreSnapshot(const Snapshot &snapshot);
    void stampLastVisitTime();
    void applyMapReentryReset();
    void prepareTimers();
    // advanceGameTime false (turn-based combat): everything but the clock, its timers and schedules.
    bool advanceSimulation(float deltaMilliseconds, bool advanceGameTime = true);
    // Doors and lifts only, while a held world (a screenshot tour) keeps game time frozen. advanceGameTime false
    // (turn-based combat, a held world) pauses the doors' auto-close countdown, which runs on game time.
    bool advanceMechanisms(float deltaMilliseconds, bool advanceGameTime = false);
    bool activateEvent(
        uint16_t eventId,
        const std::string &sourceKind,
        size_t sourceIndex,
        const std::optional<EventRuntimeState::ActiveDecorationContext> &activeDecorationContext = std::nullopt);

private:
    struct MechanismAudioState
    {
        bool loopStarted = false;
    };
    // What a door with its own sounds was last heard doing. The click that starts it, or turns it round, changes its
    // mechanism before the step's snapshot is taken, so the snapshot cannot show that change.
    struct MechanismSoundState
    {
        uint16_t state = 0;
        bool moving = false;
    };

    bool updateTimers(float deltaGameMinutes);
    void initializeTimers(double registrationGameMinutes);
    bool updatePartyFaceTriggers();
    bool enterPartyFloorFace(size_t floorFaceIndex);
    void updateMechanismAudio(
        const std::unordered_map<uint32_t, RuntimeMechanismState> &previousMechanisms,
        float deltaMilliseconds);
    // Rotating movers and MM9 door behaviours (docs/INDOOR_ROTATING_MOVERS_AND_LADDERS.md), per mechanism step.
    bool hasPendingMoverWork() const;
    void chooseMoverOpenAwayDirections();
    void advanceMoverAutoClose(float stepMilliseconds);
    // The spinning movers' speed and angle (IndoorMoverSpin, evt.SpinMover).
    void advanceMoverSpins(float stepMilliseconds);
    void applyMoverBodyRules(const std::unordered_map<uint32_t, RuntimeMechanismState> &previousMechanisms);
    void carryPartyOnRotatingMovers(const std::unordered_map<uint32_t, RuntimeMechanismState> &previousMechanisms);

    MapStatsEntry m_map;
    std::string m_mapFileName;
    const IndoorMapData *m_pIndoorMapData = nullptr;
    const DecorationTable *m_pIndoorDecorationTable = nullptr;
    Party *m_pSessionParty = nullptr;
    std::optional<MapDeltaData> m_mapDeltaData;
    std::optional<EventRuntimeState> m_eventRuntimeState;
    std::optional<ScriptedEventProgram> m_localEventProgram;
    std::optional<ScriptedEventProgram> m_globalEventProgram;
    EventRuntime m_eventRuntime;
    IndoorPartyRuntime m_partyRuntime;
    IndoorWorldRuntime m_worldRuntime;
    std::vector<TimerState> m_timers;
    bool m_timerDefinitionsInitialized = false;
    bool m_resetLegacyTimersOnInitialize = false;
    std::optional<IndoorMoveState> m_lastProcessedPartyMoveStateForFaceTriggers;
    std::optional<size_t> m_lastPartyFloorFaceForPressurePlateTriggers;
    std::vector<size_t> m_partyFloorFacesForPressurePlateTriggers;
    std::vector<size_t> m_partyTouchFaces;
    std::unordered_map<uint32_t, MechanismAudioState> m_mechanismAudioStates;
    std::unordered_map<uint32_t, MechanismSoundState> m_mechanismSoundStates;
    float m_mechanismAccumulatorMilliseconds = 0.0f;
    // The rotating movers' poses per step (only their own vertices are written); empty on maps without movers.
    std::vector<IndoorVertex> m_moverPoseVertices;
    Mm9PositionedTransitionRuntime m_mm9PositionedTransitionRuntime;
    Mm9TeacherScheduleRuntime m_mm9TeacherScheduleRuntime;
};
}
