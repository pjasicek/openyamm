#include "game/app/GameApplication.h"

#include "game/coop/CoopBodies.h"
#include "game/coop/CoopLobbyBrowser.h"
#include "game/coop/CoopSession.h"
#include "game/coop/ReplicaWorldCalls.h"
#include "game/rules/SoloTalents.h"

#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/BountyHuntRuntime.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/ActorBehaviorRuntime.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/SavePreviewImage.h"
#include "game/gameplay/GameplaySaveLoadUiSupport.h"

#include "game/StringUtils.h"
#include "game/app/GameRestart.h"
#include "game/app/ProfilingControl.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/debug/ExitPose.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/debug/MawTestParties.h"
#include "game/debug/PinInbox.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayHeldItemController.h"
#include "game/gameplay/GameplayOverlayInputController.h"
#include "game/gameplay/GameplaySpellService.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/gameplay/InteractiveDecorationRules.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/scene/IndoorSceneRuntime.h"
#include "game/scene/OutdoorSceneRuntime.h"
#include "game/items/InventoryBags.h"
#include "game/items/ItemGenerator.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/mm9/Mm9Formation.h"
#include "game/mm9/Mm9HirelingServices.h"
#include "game/mm9/Mm9HirelingTable.h"
#include "game/mods/ModRegistryConsole.h"
#include "game/party/SpellSchool.h"
#include "game/render/SkyClock.h"
#include "game/render/TextureFiltering.h"
#include "game/render/WaterMath.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/RandomStreams.h"
#include "game/events/EventDialogContent.h"
#include "game/events/EventRuntime.h"
#include "game/events/EvtEnums.h"
#include "game/events/ISceneEventContext.h"
#include "game/maps/MapIdentity.h"
#include "game/maps/MapLayoutIdentity.h"
#include "game/outdoor/OutdoorOldGround.h"
#include "game/maps/SceneOverlayPaths.h"
#include "game/gameplay/QuestJournal.h"
#include "game/tables/CharacterDollTable.h"
#include "game/tables/ClassMultiplierTable.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MapEntranceTable.h"
#include "game/tables/NpcDialogTable.h"
#include "game/ui/GameplayFormationBuilder.h"
#include "game/ui/GameplayMapProgressBar.h"
#include "game/ui/GameplayMenuRing.h"
#include "game/ui/GameplayMapEntrances.h"
#include "game/ui/GameplayQuickItems.h"
#include "game/ui/GameplayWebOfWorlds.h"
#include "game/ui/GameplaySoloBarSelector.h"
#include "game/ui/screens/ArcomageScreen.h"
#include "game/ui/screens/CutsceneVideoScreen.h"
#include "game/ui/screens/CoopMenuScreen.h"
#include "game/ui/screens/LoadGameScreen.h"
#include "game/ui/screens/LoadingOverlayScreen.h"
#include "game/ui/screens/MainMenuScreen.h"
#include "game/ui/screens/ModsScreen.h"
#include "game/ui/ModsPageText.h"
#include "game/ui/screens/NewGameScreen.h"
#include "game/ui/screens/WinGameScreen.h"
#include "engine/BgfxContext.h"
#include "engine/Localization.h"
#include "engine/Utf8Text.h"
#include "engine/TextTable.h"

#include <imgui.h>
#include <backends/imgui_impl_sdl3.h>
#include <SDL3/SDL.h>
#include <bgfx/bgfx.h>

#include <fstream>
#include <algorithm>
#include <span>
#include <array>
#include <cctype>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <functional>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <limits>
#include <random>
#include <set>
#include <sstream>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

#if defined(__GLIBC__)
#include <malloc.h>
#endif

namespace OpenYAMM::Game
{
namespace
{
// world.yml actorAwareness mm9Sight and mm9Provoke as the actor service takes them (MM9's rules when undeclared).
Mm9PartyAwareness worldMm9PartyAwareness(const WorldActorAwarenessDefinition &awareness)
{
    return Mm9PartyAwareness{
        .sightAllRound = awareness.mm9SightAllRound,
        .sightScale = awareness.mm9SightScale,
        .sightMax = awareness.mm9SightMax,
        .provokeRange = awareness.mm9ProvokeRange,
        .provokeRadius = awareness.mm9ProvokeRadius,
    };
}

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
constexpr bool IncludeGodLichCharacterCreationCandidate = true;
#else
constexpr bool IncludeGodLichCharacterCreationCandidate = false;
#endif

constexpr float DefaultOutdoorPartyEyeHeight = 176.0f;
constexpr float DefaultOutdoorPartyCollisionRadius = 37.0f;
constexpr float DefaultOutdoorPartyCollisionHeight = 192.0f;
constexpr float DefaultOutdoorPartyMaxStepHeight = 128.0f;

struct PendingMapLeaveOutputs
{
    std::optional<EventRuntimeState::PendingMovie> pendingMovie;
    bool pendingReturnToMainMenu = false;
    std::vector<EventRuntimeState::PendingSound> pendingSounds;
    // Voice lines the leaving map's events queued (a companion's goodbye): they play on the arriving map.
    std::vector<EventRuntimeState::PendingVoiceLine> pendingVoiceLines;
    // Status lines the leaving map's events set and the game has not shown yet (a fall's line before its move): the
    // arriving map shows them.
    std::vector<std::string> statusMessages;
    std::vector<float> statusMessageSeconds;
};

double millisecondsFromNanoseconds(uint64_t nanoseconds)
{
    return static_cast<double>(nanoseconds) / 1000000.0;
}

uint64_t averageNanoseconds(uint64_t totalNanoseconds, uint64_t count)
{
    return count != 0 ? totalNanoseconds / count : 0;
}

uint64_t nanosecondsToMicroseconds(uint64_t nanoseconds)
{
    return nanoseconds / 1000ULL;
}

void releaseUnusedHeapPages()
{
#if defined(__GLIBC__)
    static_cast<void>(malloc_trim(0));
#endif
}

const char *gameplayUiAssetLoadKindName(GameplayUiAssetLoadKind kind)
{
    switch (kind)
    {
        case GameplayUiAssetLoadKind::HudTexture:
            return "hud_texture";
        case GameplayUiAssetLoadKind::ItemIcon:
            return "item_icon";
        case GameplayUiAssetLoadKind::HudFont:
            return "hud_font";
        case GameplayUiAssetLoadKind::SolidTexture:
            return "solid_texture";
        case GameplayUiAssetLoadKind::DynamicTexture:
            return "dynamic_texture";
        case GameplayUiAssetLoadKind::HudTextureColor:
            return "hud_texture_color";
        case GameplayUiAssetLoadKind::HudTextureColorModulated:
            return "hud_texture_color_modulated";
    }

    return "unknown";
}

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
bool isAndroidFingerEvent(const SDL_Event &event)
{
    return event.type == SDL_EVENT_FINGER_DOWN
        || event.type == SDL_EVENT_FINGER_MOTION
        || event.type == SDL_EVENT_FINGER_UP
        || event.type == SDL_EVENT_FINGER_CANCELED;
}

SDL_Window *focusedSdlWindow()
{
    SDL_Window *pWindow = SDL_GetKeyboardFocus();

    if (pWindow != nullptr)
    {
        return pWindow;
    }

    pWindow = SDL_GetMouseFocus();

    if (pWindow != nullptr)
    {
        return pWindow;
    }

    int windowCount = 0;
    SDL_Window **ppWindows = SDL_GetWindows(&windowCount);

    if (ppWindows == nullptr || windowCount <= 0)
    {
        return nullptr;
    }

    pWindow = ppWindows[0];
    SDL_free(ppWindows);
    return pWindow;
}

bool submitAndroidFingerEventToImGui(const SDL_Event &event)
{
    if (!isAndroidFingerEvent(event))
    {
        return false;
    }

    SDL_Window *pWindow = focusedSdlWindow();

    if (pWindow == nullptr)
    {
        return false;
    }

    int windowWidth = 0;
    int windowHeight = 0;
    SDL_GetWindowSize(pWindow, &windowWidth, &windowHeight);

    if (windowWidth <= 0 || windowHeight <= 0)
    {
        return false;
    }

    ImGuiIO &io = ImGui::GetIO();
    const float mouseX = std::clamp(event.tfinger.x, 0.0f, 1.0f) * static_cast<float>(windowWidth);
    const float mouseY = std::clamp(event.tfinger.y, 0.0f, 1.0f) * static_cast<float>(windowHeight);
    io.AddMouseSourceEvent(ImGuiMouseSource_TouchScreen);
    io.AddMousePosEvent(mouseX, mouseY);

    if (event.type == SDL_EVENT_FINGER_DOWN)
    {
        io.AddMouseButtonEvent(0, true);
    }
    else if (event.type == SDL_EVENT_FINGER_UP || event.type == SDL_EVENT_FINGER_CANCELED)
    {
        io.AddMouseButtonEvent(0, false);
    }

    return true;
}
#endif

uint64_t soundPreloadKey(SoundRef sound)
{
    return (static_cast<uint64_t>(sound.scope == SoundScope::World ? 1u : 0u) << 32u) | sound.id;
}

void preloadSoundOnce(GameAudioSystem &audioSystem, std::unordered_set<uint64_t> &preloadedSounds, SoundRef sound)
{
    if (sound.id == 0 || !preloadedSounds.insert(soundPreloadKey(sound)).second)
    {
        return;
    }

    audioSystem.preloadSound(sound);
}

void preloadMonsterSpellSound(
    GameAudioSystem &audioSystem,
    std::unordered_set<uint64_t> &preloadedSounds,
    const SpellTable &spellTable,
    const std::string &spellName)
{
    if (spellName.empty())
    {
        return;
    }

    const SpellEntry *pSpellEntry = spellTable.findByName(spellName);

    if (pSpellEntry == nullptr || pSpellEntry->effectSoundId <= 0)
    {
        return;
    }

    preloadSoundOnce(audioSystem, preloadedSounds, engineSound(static_cast<uint32_t>(pSpellEntry->effectSoundId)));
}

void preloadMonsterStatsSounds(
    GameAudioSystem &audioSystem,
    std::unordered_set<uint64_t> &preloadedSounds,
    const SpellTable &spellTable,
    const MonsterTable::MonsterStatsEntry &stats)
{
    preloadSoundOnce(audioSystem, preloadedSounds, worldSound(stats.boredSoundId));
    preloadSoundOnce(audioSystem, preloadedSounds, worldSound(stats.attackSoundId));
    preloadSoundOnce(audioSystem, preloadedSounds, worldSound(stats.winceSoundId));
    preloadSoundOnce(audioSystem, preloadedSounds, worldSound(stats.deathSoundId));

    preloadMonsterSpellSound(audioSystem, preloadedSounds, spellTable, stats.spell1Name);
    preloadMonsterSpellSound(audioSystem, preloadedSounds, spellTable, stats.spell2Name);
}

void preloadMapGameplaySounds(
    GameAudioSystem &audioSystem,
    const MonsterTable &monsterTable,
    const SpellTable &spellTable,
    const MapAssetInfo &map)
{
    audioSystem.beginMapSoundPreload();
    constexpr std::array<int16_t, 3> SummonWispMonsterIds = {97, 98, 99};
    constexpr std::array<SoundId, 12> OutdoorFootstepSoundIds = {
        SoundId::RunCarpet,
        SoundId::RunDirt,
        SoundId::RunGrass,
        SoundId::RunRoad,
        SoundId::RunStone,
        SoundId::RunWood,
        SoundId::WalkCarpet,
        SoundId::WalkDirt,
        SoundId::WalkGrass,
        SoundId::WalkRoad,
        SoundId::WalkStone,
        SoundId::WalkWood,
    };
    const MapDeltaData *pMapDeltaData = nullptr;

    if (map.indoorMapDeltaData)
    {
        pMapDeltaData = &*map.indoorMapDeltaData;
    }
    else if (map.outdoorMapDeltaData)
    {
        pMapDeltaData = &*map.outdoorMapDeltaData;
    }

    std::unordered_set<uint64_t> preloadedSounds;
    std::unordered_set<int16_t> preloadedMonsterIds;

    if (map.outdoorMapData)
    {
        for (SoundId soundId : OutdoorFootstepSoundIds)
        {
            preloadSoundOnce(audioSystem, preloadedSounds, engineSound(static_cast<uint32_t>(soundId)));
        }

        for (const OutdoorTerrainFootstepSoundOverride &overrideEntry :
             map.outdoorMapData->terrainFootstepSoundOverrides)
        {
            preloadSoundOnce(audioSystem, preloadedSounds, engineSound(overrideEntry.walkSoundId));
            preloadSoundOnce(audioSystem, preloadedSounds, engineSound(overrideEntry.runSoundId));
        }
    }
    else if (map.indoorMapData)
    {
        preloadSoundOnce(
            audioSystem,
            preloadedSounds,
            engineSound(static_cast<uint32_t>(SoundId::WalkStoneHall)));
    }

    const auto preloadMonsterId = [&](int16_t monsterId)
    {
        if (monsterId <= 0 || !preloadedMonsterIds.insert(monsterId).second)
        {
            return;
        }

        const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(monsterId);

        if (pStats != nullptr)
        {
            preloadMonsterStatsSounds(audioSystem, preloadedSounds, spellTable, *pStats);
        }
    };

    if (pMapDeltaData != nullptr)
    {
        for (const MapDeltaActor &actor : pMapDeltaData->actors)
        {
            const std::array<int16_t, 2> candidateMonsterIds = {
                actor.monsterInfoId > 0 ? actor.monsterInfoId : actor.monsterId,
                actor.monsterId
            };

            for (int16_t monsterId : candidateMonsterIds)
            {
                preloadMonsterId(monsterId);
            }
        }

        for (const MapDeltaSpriteObject &spriteObject : pMapDeltaData->spriteObjects)
        {
            preloadSoundOnce(audioSystem, preloadedSounds, worldSound(spriteObject.soundId));
        }
    }

    const ActorPreviewBillboardSet *pActorBillboardSet =
        map.indoorActorPreviewBillboardSet
            ? &*map.indoorActorPreviewBillboardSet
            : (map.outdoorActorPreviewBillboardSet ? &*map.outdoorActorPreviewBillboardSet : nullptr);

    if (pActorBillboardSet != nullptr)
    {
        for (const ActorPreviewBillboard &billboard : pActorBillboardSet->billboards)
        {
            preloadMonsterId(billboard.monsterId);
        }
    }

    for (int16_t summonMonsterId : SummonWispMonsterIds)
    {
        preloadMonsterId(summonMonsterId);
    }

    audioSystem.endMapSoundPreload();
}

size_t findMapDeltaActorFilterIndex(const MapDeltaData &mapDeltaData, size_t uniqueActorIndex)
{
    for (size_t actorIndex = 0; actorIndex < mapDeltaData.actors.size(); ++actorIndex)
    {
        if (mapDeltaData.actors[actorIndex].diagnosticSourceActorIndex == uniqueActorIndex)
        {
            return actorIndex;
        }
    }

    if (uniqueActorIndex < mapDeltaData.actors.size())
    {
        return uniqueActorIndex;
    }

    return static_cast<size_t>(-1);
}

bool filterMapDeltaDataToActorIndex(
    MapDeltaData &mapDeltaData,
    size_t selectedActorIndex,
    size_t uniqueActorIndex,
    const std::string &mapFileName,
    const char *pSceneKind)
{
    if (selectedActorIndex >= mapDeltaData.actors.size())
    {
        std::cerr
            << "GameApplication: --load-unique-actor " << uniqueActorIndex
            << " is out of range for " << pSceneKind << " map " << mapFileName
            << " actor_count=" << mapDeltaData.actors.size() << '\n';
        return false;
    }

    MapDeltaActor selectedActor = mapDeltaData.actors[selectedActorIndex];
    selectedActor.diagnosticSourceActorIndex = uniqueActorIndex;
    mapDeltaData.actors.clear();
    mapDeltaData.actors.push_back(selectedActor);

    std::cout
        << "[ActorLoadFilter] map=\"" << mapFileName << "\" scene=" << pSceneKind
        << " unique_actor=" << uniqueActorIndex
        << " loaded_actor_count=1\n";
    GAMEPLAY_DEBUG_TRACE(
        "actor_load_filter map=\"" + mapFileName + "\""
        + " scene=" + std::string(pSceneKind)
        + " unique_actor=" + std::to_string(uniqueActorIndex)
        + " loaded_actor_count=1");
    return true;
}

size_t findIndoorRuntimeActorFilterIndex(
    const IndoorWorldRuntime::Snapshot &snapshot,
    size_t uniqueActorIndex)
{
    for (size_t actorIndex = 0; actorIndex < snapshot.mapActorAiStates.size(); ++actorIndex)
    {
        if (snapshot.mapActorAiStates[actorIndex].actorId == uniqueActorIndex)
        {
            return actorIndex;
        }
    }

    return static_cast<size_t>(-1);
}

template <typename T>
void filterVectorToActorIndex(std::vector<T> &values, size_t selectedActorIndex)
{
    if (selectedActorIndex >= values.size())
    {
        values.clear();
        return;
    }

    T selectedValue = values[selectedActorIndex];
    values.clear();
    values.push_back(std::move(selectedValue));
}

template <typename T>
void filterCorpseViewsToActorIndex(
    std::vector<std::optional<T>> &corpseViews,
    std::optional<T> &activeCorpseView,
    size_t selectedActorIndex)
{
    std::optional<T> selectedCorpseView;

    if (selectedActorIndex < corpseViews.size())
    {
        selectedCorpseView = corpseViews[selectedActorIndex];

        if (selectedCorpseView)
        {
            selectedCorpseView->sourceIndex = 0;
        }
    }

    corpseViews.clear();
    corpseViews.push_back(selectedCorpseView);

    if (activeCorpseView && activeCorpseView->sourceIndex == selectedActorIndex)
    {
        activeCorpseView->sourceIndex = 0;
    }
    else
    {
        activeCorpseView.reset();
    }
}

size_t findOutdoorRuntimeActorFilterIndex(
    const OutdoorWorldRuntime::Snapshot &snapshot,
    size_t uniqueActorIndex)
{
    for (size_t actorIndex = 0; actorIndex < snapshot.mapActors.size(); ++actorIndex)
    {
        if (snapshot.mapActors[actorIndex].actorId == uniqueActorIndex)
        {
            return actorIndex;
        }
    }

    return static_cast<size_t>(-1);
}

bool filterOutdoorRuntimeToUniqueActor(
    OutdoorWorldRuntime &worldRuntime,
    size_t uniqueActorIndex,
    const std::string &mapFileName)
{
    MapDeltaData *pMapDeltaData = worldRuntime.mapDeltaData();

    if (pMapDeltaData == nullptr)
    {
        std::cerr
            << "GameApplication: --load-unique-actor cannot filter outdoor map "
            << mapFileName << " without map delta actors\n";
        return false;
    }

    OutdoorWorldRuntime::Snapshot snapshot = worldRuntime.snapshot();
    size_t selectedRuntimeActorIndex = findOutdoorRuntimeActorFilterIndex(snapshot, uniqueActorIndex);

    if (selectedRuntimeActorIndex == static_cast<size_t>(-1))
    {
        selectedRuntimeActorIndex = findMapDeltaActorFilterIndex(*pMapDeltaData, uniqueActorIndex);
    }

    if (selectedRuntimeActorIndex == static_cast<size_t>(-1))
    {
        std::cerr
            << "GameApplication: --load-unique-actor " << uniqueActorIndex
            << " is out of range for outdoor runtime map " << mapFileName
            << " actor_count=" << snapshot.mapActors.size() << '\n';
        return false;
    }

    if (!filterMapDeltaDataToActorIndex(
            *pMapDeltaData,
            selectedRuntimeActorIndex,
            uniqueActorIndex,
            mapFileName,
            "outdoor"))
    {
        return false;
    }

    filterVectorToActorIndex(snapshot.mapActors, selectedRuntimeActorIndex);
    filterCorpseViewsToActorIndex(
        snapshot.mapActorCorpseViews,
        snapshot.activeCorpseView,
        selectedRuntimeActorIndex);
    worldRuntime.restoreSnapshot(snapshot);
    return true;
}

bool filterIndoorRuntimeToUniqueActor(
    IndoorWorldRuntime &worldRuntime,
    size_t uniqueActorIndex,
    const std::string &mapFileName)
{
    MapDeltaData *pMapDeltaData = worldRuntime.mapDeltaData();

    if (pMapDeltaData == nullptr)
    {
        std::cerr
            << "GameApplication: --load-unique-actor cannot filter indoor map "
            << mapFileName << " without map delta actors\n";
        return false;
    }

    IndoorWorldRuntime::Snapshot snapshot = worldRuntime.snapshot();
    size_t selectedRuntimeActorIndex = findIndoorRuntimeActorFilterIndex(snapshot, uniqueActorIndex);

    if (selectedRuntimeActorIndex == static_cast<size_t>(-1))
    {
        selectedRuntimeActorIndex = findMapDeltaActorFilterIndex(*pMapDeltaData, uniqueActorIndex);
    }

    if (selectedRuntimeActorIndex == static_cast<size_t>(-1))
    {
        std::cerr
            << "GameApplication: --load-unique-actor " << uniqueActorIndex
            << " is out of range for indoor runtime map " << mapFileName
            << " actor_count=" << snapshot.mapActorAiStates.size() << '\n';
        return false;
    }

    if (!filterMapDeltaDataToActorIndex(
            *pMapDeltaData,
            selectedRuntimeActorIndex,
            uniqueActorIndex,
            mapFileName,
            "indoor"))
    {
        return false;
    }

    filterVectorToActorIndex(snapshot.mapActorAiStates, selectedRuntimeActorIndex);
    filterVectorToActorIndex(snapshot.mapActorSpellEffectStates, selectedRuntimeActorIndex);
    filterCorpseViewsToActorIndex(
        snapshot.mapActorCorpseViews,
        snapshot.activeCorpseView,
        selectedRuntimeActorIndex);
    worldRuntime.restoreSnapshot(snapshot);
    return true;
}

double loadingClockSeconds()
{
    return double(SDL_GetTicksNS()) / 1000000000.0;
}

bool mapLoadTimingEnabled()
{
    const char *pValue = std::getenv("OPENYAMM_MAP_LOAD_TIMING");
    return pValue != nullptr && std::string_view(pValue) != "0" && std::string_view(pValue) != "false";
}

std::string traceEnvironmentValue(const char *pName)
{
    const char *pValue = std::getenv(pName);
    return pValue != nullptr ? std::string(pValue) : std::string();
}

void logMapArrived(
    const std::string &previousMapFileName,
    const std::string &targetMapFileName,
    const EventRuntimeState::PendingMapMove &pendingMapMove,
    bool sameMap,
    float gameMinutes)
{
    GAMEPLAY_DEBUG_TRACE(
        "map_arrived previous_map=\"" + previousMapFileName + "\""
        + " map=\"" + targetMapFileName + "\""
        + " game_minutes=" + std::to_string(gameMinutes)
        + " same_map=" + (sameMap ? "true" : "false")
        + " use_start_position=" + (pendingMapMove.useMapStartPosition ? "true" : "false")
        + (!pendingMapMove.traceSourceKind.empty()
            ? " source_kind=\"" + pendingMapMove.traceSourceKind + "\""
                + " source_id=" + std::to_string(pendingMapMove.traceSourceId)
                + " action_id=" + std::to_string(pendingMapMove.traceActionId)
                + " event_id=" + std::to_string(pendingMapMove.traceEventId)
                + " destination_name=\"" + pendingMapMove.traceDestinationName + "\""
            : "")
        + " pos=(" + std::to_string(pendingMapMove.x)
        + "," + std::to_string(pendingMapMove.y)
        + "," + std::to_string(pendingMapMove.z) + ")"
        + " direction_degrees="
        + (pendingMapMove.directionDegrees.has_value()
            ? std::to_string(*pendingMapMove.directionDegrees)
            : std::string("none")));
}

PendingMapLeaveOutputs consumePendingMapLeaveOutputs(EventRuntimeState &runtimeState)
{
    PendingMapLeaveOutputs outputs = {};
    outputs.pendingMovie = std::move(runtimeState.pendingMovie);
    runtimeState.pendingMovie.reset();
    outputs.pendingReturnToMainMenu = runtimeState.pendingReturnToMainMenu;
    runtimeState.pendingReturnToMainMenu = false;
    outputs.pendingSounds = std::move(runtimeState.pendingSounds);
    runtimeState.pendingSounds.clear();
    outputs.pendingVoiceLines = std::move(runtimeState.pendingVoiceLines);
    runtimeState.pendingVoiceLines.clear();

    for (size_t index = 0; index < runtimeState.statusMessages.size(); ++index)
    {
        outputs.statusMessages.push_back(runtimeState.statusMessages[index]);
        outputs.statusMessageSeconds.push_back(statusMessageSeconds(runtimeState, index));
    }

    runtimeState.statusMessages.clear();
    runtimeState.statusMessageSeconds.clear();
    return outputs;
}

void appendPendingMapLeaveOutputs(EventRuntimeState &runtimeState, PendingMapLeaveOutputs &&outputs)
{
    if (outputs.pendingMovie.has_value())
    {
        runtimeState.pendingMovie = std::move(outputs.pendingMovie);
    }

    runtimeState.pendingReturnToMainMenu = runtimeState.pendingReturnToMainMenu || outputs.pendingReturnToMainMenu;
    runtimeState.pendingSounds.insert(
        runtimeState.pendingSounds.end(),
        std::make_move_iterator(outputs.pendingSounds.begin()),
        std::make_move_iterator(outputs.pendingSounds.end()));
    runtimeState.pendingVoiceLines.insert(
        runtimeState.pendingVoiceLines.begin(),
        std::make_move_iterator(outputs.pendingVoiceLines.begin()),
        std::make_move_iterator(outputs.pendingVoiceLines.end()));

    // Before the arriving map's own lines, each with its seconds (statusMessageSeconds is by index).
    if (!outputs.statusMessages.empty())
    {
        runtimeState.statusMessageSeconds.resize(runtimeState.statusMessages.size(), 0.0f);
        runtimeState.statusMessages.insert(
            runtimeState.statusMessages.begin(), outputs.statusMessages.begin(), outputs.statusMessages.end());
        runtimeState.statusMessageSeconds.insert(
            runtimeState.statusMessageSeconds.begin(),
            outputs.statusMessageSeconds.begin(),
            outputs.statusMessageSeconds.end());
    }
}

const char *sceneKindName(SceneKind kind)
{
    switch (kind)
    {
        case SceneKind::Outdoor:
            return "outdoor";
        case SceneKind::Indoor:
            return "indoor";
    }

    return "unknown";
}

std::vector<uint32_t> sortedIds(const std::unordered_set<uint32_t> &ids)
{
    std::vector<uint32_t> sorted(ids.begin(), ids.end());
    std::sort(sorted.begin(), sorted.end());
    return sorted;
}

template<typename Key, typename Value>
std::vector<std::pair<Key, Value>> sortedMap(const std::unordered_map<Key, Value> &values)
{
    std::vector<std::pair<Key, Value>> sorted(values.begin(), values.end());
    std::sort(
        sorted.begin(),
        sorted.end(),
        [](const std::pair<Key, Value> &left, const std::pair<Key, Value> &right)
        {
            return left.first < right.first;
        });
    return sorted;
}

std::vector<std::pair<std::string, int32_t>> sortedStringIntMap(const std::unordered_map<std::string, int32_t> &values)
{
    std::vector<std::pair<std::string, int32_t>> sorted(values.begin(), values.end());
    std::sort(
        sorted.begin(),
        sorted.end(),
        [](const std::pair<std::string, int32_t> &left, const std::pair<std::string, int32_t> &right)
        {
            return left.first < right.first;
        });
    return sorted;
}

const char *traceEquipmentSlotName(EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
            return "OffHand";
        case EquipmentSlot::MainHand:
            return "MainHand";
        case EquipmentSlot::Bow:
            return "Bow";
        case EquipmentSlot::Armor:
            return "Armor";
        case EquipmentSlot::Helm:
            return "Helm";
        case EquipmentSlot::Belt:
            return "Belt";
        case EquipmentSlot::Cloak:
            return "Cloak";
        case EquipmentSlot::Gauntlets:
            return "Gauntlets";
        case EquipmentSlot::Boots:
            return "Boots";
        case EquipmentSlot::Amulet:
            return "Amulet";
        case EquipmentSlot::Ring1:
            return "Ring1";
        case EquipmentSlot::Ring2:
            return "Ring2";
        case EquipmentSlot::Ring3:
            return "Ring3";
        case EquipmentSlot::Ring4:
            return "Ring4";
        case EquipmentSlot::Ring5:
            return "Ring5";
        case EquipmentSlot::Ring6:
            return "Ring6";
    }

    return "Unknown";
}

std::array<EquipmentSlot, 16> traceEquipmentSlots()
{
    return {
        EquipmentSlot::OffHand,
        EquipmentSlot::MainHand,
        EquipmentSlot::Bow,
        EquipmentSlot::Armor,
        EquipmentSlot::Helm,
        EquipmentSlot::Belt,
        EquipmentSlot::Cloak,
        EquipmentSlot::Gauntlets,
        EquipmentSlot::Boots,
        EquipmentSlot::Amulet,
        EquipmentSlot::Ring1,
        EquipmentSlot::Ring2,
        EquipmentSlot::Ring3,
        EquipmentSlot::Ring4,
        EquipmentSlot::Ring5,
        EquipmentSlot::Ring6,
    };
}

uint32_t equipmentItemId(const CharacterEquipment &equipment, EquipmentSlot slot)
{
    switch (slot)
    {
        case EquipmentSlot::OffHand:
            return equipment.offHand;
        case EquipmentSlot::MainHand:
            return equipment.mainHand;
        case EquipmentSlot::Bow:
            return equipment.bow;
        case EquipmentSlot::Armor:
            return equipment.armor;
        case EquipmentSlot::Helm:
            return equipment.helm;
        case EquipmentSlot::Belt:
            return equipment.belt;
        case EquipmentSlot::Cloak:
            return equipment.cloak;
        case EquipmentSlot::Gauntlets:
            return equipment.gauntlets;
        case EquipmentSlot::Boots:
            return equipment.boots;
        case EquipmentSlot::Amulet:
            return equipment.amulet;
        case EquipmentSlot::Ring1:
            return equipment.ring1;
        case EquipmentSlot::Ring2:
            return equipment.ring2;
        case EquipmentSlot::Ring3:
            return equipment.ring3;
        case EquipmentSlot::Ring4:
            return equipment.ring4;
        case EquipmentSlot::Ring5:
            return equipment.ring5;
        case EquipmentSlot::Ring6:
            return equipment.ring6;
    }

    return 0;
}

std::string traceItemInstanceSummary(const InventoryItem &item, const ItemTable *pItemTable)
{
    return "item_id=" + std::to_string(item.objectDescriptionId)
        + gameplayDebugTraceItemSummary(item.objectDescriptionId, pItemTable)
        + " quantity=" + std::to_string(item.quantity)
        + " identified=" + (item.identified ? "true" : "false")
        + " broken=" + (item.broken ? "true" : "false")
        + " stolen=" + (item.stolen ? "true" : "false")
        + " hardened=" + (item.hardened ? "true" : "false")
        + " standard_enchant_id=" + std::to_string(item.standardEnchantId)
        + " special_enchant_id=" + std::to_string(item.specialEnchantId)
        + " artifact_id=" + std::to_string(item.artifactId)
        + " charges=" + std::to_string(item.currentCharges)
        + "/" + std::to_string(item.maxCharges);
}

uint64_t traceFingerprintUpdate(uint64_t hash, uint64_t value)
{
    constexpr uint64_t FnvaPrime = 1099511628211ull;
    hash ^= value;
    hash *= FnvaPrime;
    return hash;
}

std::string traceCompactSkillSnapshot(const std::vector<std::pair<std::string, CharacterSkill>> &skills)
{
    std::ostringstream out;

    for (size_t index = 0; index < skills.size(); ++index)
    {
        if (index > 0)
        {
            out << ',';
        }

        out << skills[index].first << ':'
            << skills[index].second.level << ':'
            << static_cast<uint32_t>(skills[index].second.mastery);
    }

    return out.str();
}

std::string traceCompactMapVarSnapshot(const std::array<uint8_t, 75> &mapVars, size_t &nonZeroCount)
{
    std::ostringstream out;
    bool first = true;
    nonZeroCount = 0;

    for (size_t index = 0; index < mapVars.size(); ++index)
    {
        if (mapVars[index] == 0)
        {
            continue;
        }

        if (!first)
        {
            out << ',';
        }

        out << index << ':' << static_cast<uint32_t>(mapVars[index]);
        first = false;
        ++nonZeroCount;
    }

    return out.str();
}

uint64_t traceMapVarFingerprint(const std::array<uint8_t, 75> &mapVars)
{
    uint64_t hash = 1469598103934665603ull;

    for (size_t index = 0; index < mapVars.size(); ++index)
    {
        hash = traceFingerprintUpdate(hash, index);
        hash = traceFingerprintUpdate(hash, mapVars[index]);
    }

    return hash;
}

void tracePartySnapshot(
    const std::string &eventPrefix,
    const Party::Snapshot &snapshot,
    const ItemTable *pItemTable)
{
    GAMEPLAY_DEBUG_TRACE(
        eventPrefix
        + "_party gold=" + std::to_string(snapshot.gold)
        + " bank_gold=" + std::to_string(snapshot.bankGold)
        + " food=" + std::to_string(snapshot.food)
        + " active_member_index=" + std::to_string(snapshot.activeMemberIndex)
        + " member_count=" + std::to_string(snapshot.members.size())
        + " hireling_count=" + std::to_string(snapshot.hiredNpcFollowers.size()));

    for (size_t memberIndex = 0; memberIndex < snapshot.members.size(); ++memberIndex)
    {
        const Character &member = snapshot.members[memberIndex];
        GAMEPLAY_DEBUG_TRACE(
            eventPrefix
            + "_party_member member_index=" + std::to_string(memberIndex)
            + " name=\"" + member.name + "\""
            + " class=\"" + member.className + "\""
            + " role=\"" + member.role + "\""
            + " race_id=" + std::to_string(member.raceId)
            + " sex_id=" + std::to_string(member.sexId)
            + " portrait_id=" + std::to_string(member.portraitPictureId)
            + " voice_id=" + std::to_string(member.voiceId)
            + " level=" + std::to_string(member.level)
            + " hp=" + std::to_string(member.health)
            + "/" + std::to_string(member.maxHealth)
            + " sp=" + std::to_string(member.spellPoints)
            + "/" + std::to_string(member.maxSpellPoints)
            + " inventory_count=" + std::to_string(member.inventory.size())
            + " award_count=" + std::to_string(member.awards.size()));

        std::vector<std::pair<std::string, CharacterSkill>> skills(member.skills.begin(), member.skills.end());
        std::sort(
            skills.begin(),
            skills.end(),
            [](const std::pair<std::string, CharacterSkill> &left,
                const std::pair<std::string, CharacterSkill> &right)
            {
                return left.first < right.first;
            });

        if (!skills.empty())
        {
            GAMEPLAY_DEBUG_TRACE(
                eventPrefix
                + "_party_skills member_index=" + std::to_string(memberIndex)
                + " count=" + std::to_string(skills.size())
                + " skills=\"" + traceCompactSkillSnapshot(skills) + "\"");
        }

        for (uint32_t awardId : sortedIds(member.awards))
        {
            GAMEPLAY_DEBUG_TRACE(
                eventPrefix
                + "_party_award member_index=" + std::to_string(memberIndex)
                + " award_id=" + std::to_string(awardId));
        }

        for (const InventoryItem &item : member.inventory)
        {
            GAMEPLAY_DEBUG_TRACE(
                eventPrefix
                + "_party_inventory member_index=" + std::to_string(memberIndex)
                + " grid=(" + std::to_string(item.gridX)
                + "," + std::to_string(item.gridY) + ") "
                + traceItemInstanceSummary(item, pItemTable));
        }

        for (EquipmentSlot slot : traceEquipmentSlots())
        {
            const uint32_t itemId = equipmentItemId(member.equipment, slot);
            if (itemId == 0)
            {
                continue;
            }

            GAMEPLAY_DEBUG_TRACE(
                eventPrefix
                + "_party_equipped member_index=" + std::to_string(memberIndex)
                + " slot=" + traceEquipmentSlotName(slot)
                + " item_id=" + std::to_string(itemId)
                + gameplayDebugTraceItemSummary(itemId, pItemTable));
        }
    }

    for (uint32_t qbitId : sortedIds(snapshot.campaign.questBits))
    {
        GAMEPLAY_DEBUG_TRACE(eventPrefix + "_qbit id=" + std::to_string(qbitId));
    }

    for (const auto &[variableId, value] : sortedMap(snapshot.campaign.eventVariables))
    {
        GAMEPLAY_DEBUG_TRACE(
            eventPrefix
            + "_party_event_var id=" + std::to_string(variableId)
            + " value=" + std::to_string(value));
    }

    std::vector<HiredNpcFollower> hirelings = snapshot.hiredNpcFollowers;
    std::sort(
        hirelings.begin(),
        hirelings.end(),
        [](const HiredNpcFollower &left, const HiredNpcFollower &right)
        {
            return left.npcId < right.npcId;
        });

    for (const HiredNpcFollower &hireling : hirelings)
    {
        GAMEPLAY_DEBUG_TRACE(
            eventPrefix
            + "_hireling npc_id=" + std::to_string(hireling.npcId)
            + " profession_id=" + std::to_string(hireling.professionId)
            + " weekly_cost=" + std::to_string(hireling.weeklyCost));
    }
}

void traceEventRuntimeStateMapVars(
    const std::string &eventPrefix,
    const std::string &fallbackMapName,
    const char *pSceneKind,
    const EventRuntimeState &runtimeState)
{
    const std::string mapName = runtimeState.mapFileName.empty() ? fallbackMapName : runtimeState.mapFileName;

    size_t nonZeroCount = 0;
    const std::string nonZeroValues = traceCompactMapVarSnapshot(runtimeState.mapVars, nonZeroCount);
    GAMEPLAY_DEBUG_TRACE(
        eventPrefix
        + "_map_vars map=\"" + mapName + "\""
        + " scene_kind=" + pSceneKind
        + " count=" + std::to_string(runtimeState.mapVars.size())
        + " nonzero_count=" + std::to_string(nonZeroCount)
        + " fingerprint=" + std::to_string(traceMapVarFingerprint(runtimeState.mapVars))
        + " values=\"" + nonZeroValues + "\"");

    for (const auto &[name, value] : sortedStringIntMap(runtimeState.namedMapVars))
    {
        GAMEPLAY_DEBUG_TRACE(
            eventPrefix
            + "_named_map_var map=\"" + mapName + "\""
            + " scene_kind=" + pSceneKind
            + " name=\"" + name + "\""
            + " value=" + std::to_string(value));
    }
}

void traceSaveDataStateDump(
    const std::string &phase,
    const std::filesystem::path &path,
    const GameSaveData &saveData,
    const ItemTable *pItemTable)
{
    const std::string eventPrefix = "state_dump_" + phase;
    GAMEPLAY_DEBUG_TRACE(
        eventPrefix
        + "_begin path=\"" + path.string() + "\""
        + " map=\"" + saveData.mapFileName + "\""
        + " scene_kind=" + sceneKindName(saveData.currentSceneKind)
        + " game_minutes=" + std::to_string(saveData.savedGameMinutes));

    tracePartySnapshot(eventPrefix, saveData.party, pItemTable);

    for (const auto &[name, value] : sortedStringIntMap(saveData.namedGlobalVars))
    {
        GAMEPLAY_DEBUG_TRACE(
            eventPrefix
            + "_named_global_var name=\"" + name + "\""
            + " value=" + std::to_string(value));
    }

    if (saveData.hasOutdoorRuntimeState && saveData.outdoorWorld.eventRuntimeState)
    {
        traceEventRuntimeStateMapVars(
            eventPrefix,
            saveData.mapFileName,
            "outdoor",
            *saveData.outdoorWorld.eventRuntimeState);
    }

    std::vector<std::pair<std::string, OutdoorWorldRuntime::Snapshot>> outdoorStates(
        saveData.outdoorWorldStates.begin(),
        saveData.outdoorWorldStates.end());
    std::sort(
        outdoorStates.begin(),
        outdoorStates.end(),
        [](const auto &left, const auto &right)
        {
            return left.first < right.first;
        });

    for (const auto &[mapName, worldState] : outdoorStates)
    {
        if (worldState.eventRuntimeState)
        {
            traceEventRuntimeStateMapVars(eventPrefix, mapName, "outdoor", *worldState.eventRuntimeState);
        }
    }

    if (saveData.hasIndoorSceneState && saveData.indoorScene.eventRuntimeState)
    {
        traceEventRuntimeStateMapVars(
            eventPrefix,
            saveData.mapFileName,
            "indoor",
            *saveData.indoorScene.eventRuntimeState);
    }

    std::vector<std::pair<std::string, IndoorSceneRuntime::Snapshot>> indoorStates(
        saveData.indoorSceneStates.begin(),
        saveData.indoorSceneStates.end());
    std::sort(
        indoorStates.begin(),
        indoorStates.end(),
        [](const auto &left, const auto &right)
        {
            return left.first < right.first;
        });

    for (const auto &[mapName, sceneState] : indoorStates)
    {
        if (sceneState.eventRuntimeState)
        {
            traceEventRuntimeStateMapVars(eventPrefix, mapName, "indoor", *sceneState.eventRuntimeState);
        }
    }

    GAMEPLAY_DEBUG_TRACE(eventPrefix + "_end path=\"" + path.string() + "\"");
}

TextureFilterMode textureFilterModeFromSetting(const std::string &value, TextureFilterMode fallback)
{
    const std::string normalized = toLowerCopy(value);

    if (normalized == "nearest" || normalized == "point")
    {
        return TextureFilterMode::Nearest;
    }

    if (normalized == "linear" || normalized == "bilinear")
    {
        return TextureFilterMode::Linear;
    }

    if (normalized == "anisotropic" || normalized == "aniso")
    {
        return TextureFilterMode::Anisotropic;
    }

    return fallback;
}

TextureFilteringConfig textureFilteringConfigFromSettings(const GameSettings &settings)
{
    TextureFilteringConfig config = {};
    config.enabled = settings.textureFiltering;
    config.terrain = textureFilterModeFromSetting(settings.terrainFiltering, TextureFilterMode::Anisotropic);
    config.bmodel = textureFilterModeFromSetting(settings.bmodelFiltering, TextureFilterMode::Anisotropic);
    config.sky = config.terrain;
    config.billboard = textureFilterModeFromSetting(settings.billboardFiltering, TextureFilterMode::Linear);
    config.ui = textureFilterModeFromSetting(settings.uiFiltering, TextureFilterMode::Linear);
    config.text = textureFilterModeFromSetting(settings.textFiltering, TextureFilterMode::Nearest);
    return config;
}

class MapLoadTimingLogger
{
public:
    MapLoadTimingLogger(const std::string &mapFileName, const std::string &scope)
        : m_enabled(mapLoadTimingEnabled())
        , m_mapFileName(mapFileName)
        , m_scope(scope)
        , m_startTickNanoseconds(SDL_GetTicksNS())
        , m_lastTickNanoseconds(m_startTickNanoseconds)
    {
        if (m_enabled)
        {
            std::cerr
                << "[MapLoadTiming] map=" << m_mapFileName
                << " begin=" << m_scope
                << '\n';
        }
    }

    void beginStage(const std::string &stageName) const
    {
        if (!m_enabled)
        {
            return;
        }

        const uint64_t totalNanoseconds = SDL_GetTicksNS() - m_startTickNanoseconds;
        std::cerr
            << "[MapLoadTiming] map=" << m_mapFileName
            << " scope=" << m_scope
            << " stage=\"" << stageName << "\""
            << " event=begin"
            << " total_ms=" << millisecondsFromNanoseconds(totalNanoseconds)
            << '\n';
    }

    void stage(const std::string &stageName)
    {
        if (!m_enabled)
        {
            return;
        }

        const uint64_t nowNanoseconds = SDL_GetTicksNS();
        const uint64_t stageNanoseconds = nowNanoseconds - m_lastTickNanoseconds;
        const uint64_t totalNanoseconds = nowNanoseconds - m_startTickNanoseconds;
        m_lastTickNanoseconds = nowNanoseconds;

        std::cerr
            << "[MapLoadTiming] map=" << m_mapFileName
            << " scope=" << m_scope
            << " stage=\"" << stageName << "\""
            << " delta_ms=" << millisecondsFromNanoseconds(stageNanoseconds)
            << " total_ms=" << millisecondsFromNanoseconds(totalNanoseconds)
            << '\n';
    }

private:
    bool m_enabled = false;
    std::string m_mapFileName;
    std::string m_scope;
    uint64_t m_startTickNanoseconds = 0;
    uint64_t m_lastTickNanoseconds = 0;
};

constexpr float Pi = 3.14159265358979323846f;

// The party's pose as the console's `loc` prints it and a `pin` records it.
struct ConsolePartyPose
{
    float x = 0.0f;
    float y = 0.0f;
    float footZ = 0.0f;
    float yawRadians = 0.0f;
    float headingDegrees = 0.0f;
    int headingYawUnits = 0;
    float pitchDegrees = 0.0f;
};

ConsolePartyPose consolePartyPose(IGameplayWorldRuntime &worldRuntime)
{
    constexpr float FullCircleRadians = Pi * 2.0f;
    ConsolePartyPose pose;
    pose.x = worldRuntime.partyX();
    pose.y = worldRuntime.partyY();
    pose.footZ = worldRuntime.partyFootZ();
    pose.yawRadians = std::fmod(worldRuntime.gameplayCameraYawRadians(), FullCircleRadians);

    if (pose.yawRadians < 0.0f)
    {
        pose.yawRadians += FullCircleRadians;
    }

    pose.headingDegrees = pose.yawRadians * 180.0f / Pi;
    pose.headingYawUnits = static_cast<int>(std::lround(pose.yawRadians * 2048.0f / FullCircleRadians)) % 2048;
    pose.pitchDegrees = worldRuntime.gameplayCameraPitchRadians() * 180.0f / Pi;
    return pose;
}

constexpr uint32_t DefaultRosterPartyMemberCount = 3;
constexpr const char *DefaultStartupMapFile = "out01.odm";
constexpr int MainMenuMusicTrack = 14;
constexpr int LoadingOverlayBackgroundCount = 5;
constexpr uint32_t DungeonTransitionOverlayFrameMilliseconds = 16;
// Two display frames at 60 Hz: the previous frame has been shown by then, so a frame of the bar never waits for VSync.
constexpr uint32_t LoadingBarFrameMilliseconds = 33;
constexpr uint32_t BronzeRingItemId = 137;
constexpr uint32_t GoldRingItemId = 138;
constexpr uint32_t PotionBottleItemId = 220;
constexpr uint32_t FirstDebugWandItemId = 152;
constexpr uint32_t LastDebugWandItemId = 176;
constexpr const char *DwiRespawnMapFile = "out01.odm";
constexpr const char *RavenshoreRespawnMapFile = "out02.odm";
constexpr uint32_t RavenshoreVisitedQBit = 93;
constexpr uint32_t EmeraldIslandFinishedQBit = 519;
constexpr const char *PartyDefeatCutsceneDirectory = "Videos/Cutscenes";
constexpr const char *PartyDefeatCutsceneStem = "LoseGame";
constexpr const char *EventMovieCutsceneDirectory = "Videos/Cutscenes";
constexpr const char *CompletionCertificateDirectory = "certificates";
constexpr size_t MaxPendingInputLength = 64;
constexpr std::array<uint32_t, 3> Level1ReagentItemIds = {{200, 205, 210}};
constexpr std::array<uint32_t, 18> DebugUnlockedTownPortalQBits = {{
    301, 302, 303, 304, 305, 306,
    310, 311, 312, 313, 314, 315,
    718, 719, 720, 721, 722, 723}};
constexpr float EnterDungeonSpeechDelaySeconds = 2.0f;
constexpr float GameMinutesPerLocationDay = 24.0f * 60.0f;

bool sameMapFileName(const std::string &left, const std::string &right)
{
    return toLowerCopy(left) == toLowerCopy(right);
}

// A console command's forms that only read or show things: no arguments (when bare is set) or a first argument
// naming one of the actions. Running them does not mark the playthrough as assisted.
std::function<bool(const std::vector<std::string> &)> readOnlyConsoleActions(
    bool bare,
    std::vector<std::string> actions)
{
    return [bare, actions = std::move(actions)](const std::vector<std::string> &args)
    {
        if (args.empty())
        {
            return bare;
        }

        const std::string action = toLowerCopy(args.front());
        return std::find(actions.begin(), actions.end(), action) != actions.end();
    };
}

int32_t currentLocationDay(float gameMinutes)
{
    return static_cast<int32_t>(std::floor(std::max(0.0f, gameMinutes) / GameMinutesPerLocationDay)) + 1;
}

bool timedMapRespawnDue(
    const MapStatsEntry &map,
    const MapDeltaLocationInfo &locationInfo,
    int32_t currentLocationDay)
{
    const int respawnDays = boundGameRules().monsters.mapRespawnDays(map);
    return respawnDays > 0
        && locationInfo.lastRespawnDay > 0
        && currentLocationDay - locationInfo.lastRespawnDay >= respawnDays;
}

// The map being loaded is the session's current map and the party is in an instance of it
// (GameSession::mapInstanceId).
bool loadsMapInstance(const GameSession &session, const MapAssetInfo &mapAssetInfo)
{
    return !session.mapInstanceId().empty()
        && sameMapFileName(session.currentMapFileName(), mapAssetInfo.map.fileName);
}

template <typename States>
auto findSavedMapState(States &states, const GameSession &session, const MapAssetInfo &mapAssetInfo)
    -> decltype(&states.begin()->second)
{
    // In a map instance the current map's state is the instance's, never the map's own.
    if (loadsMapInstance(session, mapAssetInfo))
    {
        const auto stateIt = states.find(session.mapStateKey(mapAssetInfo.map.fileName, session.mapInstanceId()));
        return stateIt != states.end() ? &stateIt->second : nullptr;
    }

    auto stateIt = states.end();

    if (!mapAssetInfo.map.canonicalId.empty())
    {
        stateIt = states.find(mapAssetInfo.map.canonicalId);
    }

    if (stateIt == states.end())
    {
        stateIt = states.find(mapAssetInfo.map.fileName);
    }

    return stateIt != states.end() ? &stateIt->second : nullptr;
}

const OutdoorWorldRuntime::Snapshot *findSavedOutdoorWorldState(
    const GameSession &session,
    const MapAssetInfo &mapAssetInfo)
{
    return findSavedMapState(session.outdoorWorldStates(), session, mapAssetInfo);
}

const IndoorSceneRuntime::Snapshot *findSavedIndoorSceneState(
    const GameSession &session,
    const MapAssetInfo &mapAssetInfo)
{
    return findSavedMapState(session.indoorSceneStates(), session, mapAssetInfo);
}

// The map's own actors of an indoor map (its scene's); a fill puts the spawn points' after them.
size_t indoorPlacedActorCount(const MapAssetInfo &mapAssetInfo)
{
    return mapAssetInfo.indoorMapDeltaData ? mapAssetInfo.indoorMapDeltaData->actors.size() : 0;
}

// What the party keeps of a map whose saved state is reset because the map was rebuilt since
// (docs/SAVED_MAP_STATE_IDENTITY.md): the explored map and the monsters it killed, found on the new map by what a
// rebuild does not move. Killed monsters stay dead only while the map's refill is not due.
struct MapProgressCarry
{
    // A monster of the reset state (summons left out); a killed one's look and corpse go to its match.
    struct Actor
    {
        MapActorHome home;
        bool killed = false;
        bool invisible = false;
        uint16_t actionAnimation = 0;
        std::optional<GameplayCorpseViewState> corpseView;
        std::optional<GameplayCorpseViewState> revealedLoot;
    };

    std::vector<uint8_t> fullyRevealedCells;
    std::vector<uint8_t> partiallyRevealedCells;
    std::vector<uint64_t> revealedOutlineKeys;
    std::vector<Actor> actors;

    size_t killCount() const
    {
        return size_t(std::count_if(actors.begin(), actors.end(), [](const Actor &actor) { return actor.killed; }));
    }
};

// How far a killed monster's home may lie from the rebuilt map's: a placed monster's is where it was, a spawn point's
// monsters land around it.
constexpr float CarriedKillHomeTolerance = 512.0f;

template <typename T>
std::optional<T> optionalAt(const std::vector<std::optional<T>> &values, size_t index)
{
    return index < values.size() ? values[index] : std::nullopt;
}

// A monster whose kill may carry: no summon, no NPC and no unique monster (one a story may name stays as the map has
// it).
bool carriesKill(const OutdoorWorldRuntime::MapActorState &actor)
{
    return (!actor.spawnedAtRuntime || actor.fromSpawnPoint) && actor.npcId == 0 && actor.uniqueNameId == 0;
}

bool carriesKill(const MapDeltaActor &actor)
{
    return !actor.spawnedAfterFill && actor.npcId == 0 && actor.uniqueNameIndex == 0;
}

void collectCarriedActors(const OutdoorWorldRuntime::Snapshot &snapshot, MapProgressCarry &carry)
{
    for (size_t actorIndex = 0; actorIndex < snapshot.mapActors.size(); ++actorIndex)
    {
        const OutdoorWorldRuntime::MapActorState &actor = snapshot.mapActors[actorIndex];

        if (!carriesKill(actor))
        {
            continue;
        }

        MapProgressCarry::Actor carried;
        carried.home = {
            actor.monsterId, actor.homePreciseX, actor.homePreciseY, actor.homePreciseZ, actor.fromSpawnPoint};
        carried.killed = actor.isDead || actor.currentHp <= 0;
        carried.invisible = actor.isInvisible;
        carried.corpseView = optionalAt(snapshot.mapActorCorpseViews, actorIndex);
        carried.revealedLoot = optionalAt(snapshot.mapActorRevealedLoot, actorIndex);
        carry.actors.push_back(std::move(carried));
    }
}

// Indoors the map's own actors come first (the state's placedActorCount, the scene's), the spawn points' after them.
// A state from before version 214 does not tell: the rebuilt map's count (mapPlacedActorCount) stands in.
void collectCarriedActors(
    const IndoorSceneRuntime::Snapshot &snapshot,
    size_t mapPlacedActorCount,
    MapProgressCarry &carry)
{
    const std::vector<IndoorWorldRuntime::MapActorAiState> &aiStates = snapshot.worldRuntime.mapActorAiStates;
    const size_t placedActorCount =
        snapshot.placedActorCount != IndoorSceneRuntime::Snapshot::UnknownPlacedActorCount
        ? snapshot.placedActorCount
        : mapPlacedActorCount;

    for (size_t actorIndex = 0; snapshot.mapDeltaData && actorIndex < snapshot.mapDeltaData->actors.size()
        && actorIndex < aiStates.size(); ++actorIndex)
    {
        const MapDeltaActor &actor = snapshot.mapDeltaData->actors[actorIndex];
        const IndoorWorldRuntime::MapActorAiState &aiState = aiStates[actorIndex];

        if (!carriesKill(actor))
        {
            continue;
        }

        MapProgressCarry::Actor carried;
        carried.home = {aiState.monsterId, aiState.homePreciseX, aiState.homePreciseY, aiState.homePreciseZ,
            actorIndex >= placedActorCount};
        carried.killed = actor.hp <= 0;
        carried.invisible = (actor.attributes & static_cast<uint32_t>(EvtActorAttribute::Invisible)) != 0;
        carried.actionAnimation = actor.currentActionAnimation;
        carried.corpseView = optionalAt(snapshot.worldRuntime.mapActorCorpseViews, actorIndex);
        carried.revealedLoot = optionalAt(snapshot.worldRuntime.mapActorRevealedLoot, actorIndex);
        carry.actors.push_back(std::move(carried));
    }
}

// The fresh state's living monsters the party killed (matchKilledMapActors): each one's index in the state, with the
// killed monster it is, or none for another monster of a spawn point the party cleared.
std::vector<std::pair<size_t, const MapProgressCarry::Actor *>> matchCarriedKills(
    const MapProgressCarry &carry,
    const std::vector<std::pair<size_t, MapActorHome>> &living)
{
    std::vector<MapActorHome> previousHomes;
    std::vector<bool> killed;
    std::vector<MapActorHome> livingHomes;

    for (const MapProgressCarry::Actor &actor : carry.actors)
    {
        previousHomes.push_back(actor.home);
        killed.push_back(actor.killed);
    }

    for (const std::pair<size_t, MapActorHome> &entry : living)
    {
        livingHomes.push_back(entry.second);
    }

    std::vector<std::pair<size_t, const MapProgressCarry::Actor *>> matches;

    for (const MapKillMatch &match :
        matchKilledMapActors(previousHomes, killed, livingHomes, CarriedKillHomeTolerance))
    {
        matches.emplace_back(
            living[match.livingIndex].first,
            match.previousIndex ? &carry.actors[*match.previousIndex] : nullptr);
    }

    return matches;
}

template <typename T>
void assignAt(std::vector<std::optional<T>> &values, size_t index, const std::optional<T> &value, size_t count)
{
    if (values.size() < count)
    {
        values.resize(count);
    }

    values[index] = value;

    if (values[index])
    {
        values[index]->sourceIndex = uint32_t(index);
    }
}

void logCarriedKills(const MapProgressCarry &carry, size_t matchCount)
{
    if (carry.killCount() > 0)
    {
        std::cout << "Saved map state: " << matchCount << " monsters of the fresh map are dead for the "
                  << carry.killCount() << " the party killed\n";
    }
}

// A matched monster lies dead at its home, as the killed one did (its corpse and loot, or gone); one of a cleared
// spawn point that the reset state did not have is gone, so it brings no loot of its own.
void applyMapProgressCarry(const MapProgressCarry &carry, OutdoorWorldRuntime::Snapshot &snapshot)
{
    if (!carry.fullyRevealedCells.empty() || !carry.partiallyRevealedCells.empty())
    {
        snapshot.fullyRevealedCells = carry.fullyRevealedCells;
        snapshot.partiallyRevealedCells = carry.partiallyRevealedCells;
    }

    std::vector<std::pair<size_t, MapActorHome>> living;

    for (size_t actorIndex = 0; actorIndex < snapshot.mapActors.size(); ++actorIndex)
    {
        const OutdoorWorldRuntime::MapActorState &actor = snapshot.mapActors[actorIndex];

        if (!actor.isDead && actor.currentHp > 0 && carriesKill(actor))
        {
            living.emplace_back(actorIndex, MapActorHome{actor.monsterId, actor.homePreciseX, actor.homePreciseY,
                actor.homePreciseZ, actor.fromSpawnPoint});
        }
    }

    const size_t actorCount = snapshot.mapActors.size();

    const std::vector<std::pair<size_t, const MapProgressCarry::Actor *>> matches = matchCarriedKills(carry, living);
    logCarriedKills(carry, matches.size());

    for (const auto &[actorIndex, pKilled] : matches)
    {
        OutdoorWorldRuntime::MapActorState &actor = snapshot.mapActors[actorIndex];
        actor.isDead = true;
        actor.currentHp = 0;
        actor.aiState = OutdoorWorldRuntime::ActorAiState::Dead;
        actor.animation = OutdoorWorldRuntime::ActorAnimation::Dead;
        actor.animationTimeTicks = 0.0f;
        actor.actionSeconds = 0.0f;
        actor.isInvisible = pKilled == nullptr || pKilled->invisible;

        if (pKilled != nullptr)
        {
            assignAt(snapshot.mapActorCorpseViews, actorIndex, pKilled->corpseView, actorCount);
            assignAt(snapshot.mapActorRevealedLoot, actorIndex, pKilled->revealedLoot, actorCount);
        }
    }
}

void applyMapProgressCarry(
    const MapProgressCarry &carry,
    const IndoorMapData &map,
    size_t placedActorCount,
    IndoorSceneRuntime::Snapshot &snapshot)
{
    if (!snapshot.mapDeltaData)
    {
        return;
    }

    revealIndoorOutlinesByKeys(map, carry.revealedOutlineKeys, snapshot.mapDeltaData->visibleOutlines);
    std::vector<MapDeltaActor> &actors = snapshot.mapDeltaData->actors;
    std::vector<IndoorWorldRuntime::MapActorAiState> &aiStates = snapshot.worldRuntime.mapActorAiStates;
    std::vector<std::pair<size_t, MapActorHome>> living;

    for (size_t actorIndex = 0; actorIndex < actors.size() && actorIndex < aiStates.size(); ++actorIndex)
    {
        const IndoorWorldRuntime::MapActorAiState &aiState = aiStates[actorIndex];

        if (actors[actorIndex].hp > 0 && carriesKill(actors[actorIndex]))
        {
            living.emplace_back(actorIndex, MapActorHome{aiState.monsterId, aiState.homePreciseX,
                aiState.homePreciseY, aiState.homePreciseZ, actorIndex >= placedActorCount});
        }
    }

    const std::vector<std::pair<size_t, const MapProgressCarry::Actor *>> matches = matchCarriedKills(carry, living);
    logCarriedKills(carry, matches.size());

    for (const auto &[actorIndex, pKilled] : matches)
    {
        MapDeltaActor &actor = actors[actorIndex];
        IndoorWorldRuntime::MapActorAiState &aiState = aiStates[actorIndex];
        actor.hp = 0;

        if (pKilled == nullptr || pKilled->invisible)
        {
            actor.attributes |= static_cast<uint32_t>(EvtActorAttribute::Invisible);
        }

        if (pKilled != nullptr)
        {
            actor.currentActionAnimation = pKilled->actionAnimation;
            assignAt(snapshot.worldRuntime.mapActorCorpseViews, actorIndex, pKilled->corpseView, actors.size());
            assignAt(snapshot.worldRuntime.mapActorRevealedLoot, actorIndex, pKilled->revealedLoot, actors.size());
        }

        aiState.motionState = ActorAiMotionState::Dead;
        aiState.animationState = ActorAiAnimationState::Dead;
        aiState.animationTimeTicks = 0.0f;
        aiState.actionSeconds = 0.0f;
        aiState.velocityX = 0.0f;
        aiState.velocityY = 0.0f;
        aiState.velocityZ = 0.0f;
    }
}

// Whether a map's scripts react to a monster's death (monster killed hooks): a kill carried to a reset state would
// skip what they do there, so such a map carries none.
bool mapReactsToMonsterDeaths(const MapAssetInfo &mapAssetInfo)
{
    return (mapAssetInfo.localEventProgram && !mapAssetInfo.localEventProgram->monsterKilledHookEventIds().empty())
        || (mapAssetInfo.globalEventProgram && !mapAssetInfo.globalEventProgram->monsterKilledHookEventIds().empty());
}

// A map's saved state from another layout of the map (rebuilt since the save, game/maps/MapLayoutIdentity.h) is
// judged before the map is built (docs/SAVED_MAP_STATE_IDENTITY.md): kept when the map only gained BModels after
// its last one (outdoorMapOnlyGainedBModels), else reset, as its doors, mechanisms, actors and the rest are laid out
// for the old geometry. A reset hands the party's progress there to carry. It logs one line for each such map.
// Returns the status notice for a reset map, empty when its state is kept.
std::string judgeSavedMapStateOnEntry(
    GameSession &session,
    const MapAssetInfo &mapAssetInfo,
    bool loadingSave,
    MapProgressCarry &carry, uint64_t revision, uint64_t placements, uint64_t bindings, bool &layoutReset)
{
    layoutReset = false;
    carry = {};
    OutdoorWorldRuntime::Snapshot *pOutdoorSnapshot = nullptr;
    IndoorSceneRuntime::Snapshot *pIndoorSnapshot = nullptr;
    uint64_t savedIdentity = 0;
    const MapDeltaLocationInfo *pLocationInfo = nullptr;

    if (mapAssetInfo.outdoorMapData)
    {
        pOutdoorSnapshot = findSavedMapState(session.outdoorWorldStates(), session, mapAssetInfo);

        if (pOutdoorSnapshot == nullptr)
        {
            return {};
        }

        savedIdentity = pOutdoorSnapshot->mapLayoutIdentity;
        pLocationInfo = &pOutdoorSnapshot->locationInfo;
    }
    else if (mapAssetInfo.indoorMapData)
    {
        pIndoorSnapshot = findSavedMapState(session.indoorSceneStates(), session, mapAssetInfo);

        if (pIndoorSnapshot == nullptr)
        {
            return {};
        }

        savedIdentity = pIndoorSnapshot->mapLayoutIdentity;
        pLocationInfo = pIndoorSnapshot->mapDeltaData ? &pIndoorSnapshot->mapDeltaData->locationInfo : nullptr;
    }
    else
    {
        return {};
    }

    // A state from before the mods changed is numbered by the map without their entrances and decorations
    // (ModSaveChange.h).
    const bool modSetChanged =
        pOutdoorSnapshot != nullptr ? pOutdoorSnapshot->modSetChanged : pIndoorSnapshot->modSetChanged;
    const uint64_t layoutIdentity = modSetChanged && mapAssetInfo.contentModBaseIdentity != 0
        ? mapAssetInfo.contentModBaseIdentity
        : mapAssetInfo.layoutIdentity;
    const SavedMapStateVerdict verdict =
        judgeSavedMapState(savedIdentity, layoutIdentity, mapAssetInfo.map.worldId);
    const std::string &fileName = mapAssetInfo.map.fileName;

    const auto compatible = [&](const auto &state)
    {
        return state.modRevision == revision && (!state.modPlacements || state.modPlacements == placements)
            && (!state.modSetChanged || state.modBindings == bindings)
            && (!state.modSetChanged || bindings == 0 || state.modFirstChest == mapAssetInfo.contentModFirstChest);
    };
    const bool localFits = pOutdoorSnapshot ? compatible(*pOutdoorSnapshot) : compatible(*pIndoorSnapshot);
    if (localFits && verdict == SavedMapStateVerdict::Keep)
    {
        return {};
    }

    const bool extension = pOutdoorSnapshot && verdict != SavedMapStateVerdict::Keep
        && outdoorMapOnlyGainedBModels(
            savedIdentity,
            pOutdoorSnapshot->faceAttributes.size(),
            *mapAssetInfo.outdoorMapData,
            mapAssetInfo.outdoorMapDeltaData,
            mapAssetInfo.outdoorLayoutFaceAttributes);
    if (localFits && extension)
    {
        // The new BModels' faces take the map's attributes.
        std::vector<uint32_t> &faceAttributes = pOutdoorSnapshot->faceAttributes;
        size_t faceIndex = 0;

        for (const OutdoorBModel &bmodel : mapAssetInfo.outdoorMapData->bmodels)
        {
            for (const OutdoorBModelFace &face : bmodel.faces)
            {
                if (faceIndex++ >= faceAttributes.size())
                {
                    faceAttributes.push_back(face.attributes);
                }
            }
        }

        std::cout << "Saved map state: map " << fileName << " only gained buildings since the save; its state was "
                  << "kept\n";
        return {};
    }

    layoutReset = verdict != SavedMapStateVerdict::Keep && !extension;
    bool cleared = false;
    if (layoutReset && session.partyState() && !loadsMapInstance(session, mapAssetInfo))
    {
        Party &party = *session.partyState();
        const auto clear = [&](Character &member)
        {
            for (std::optional<LloydBeacon> &beacon : member.lloydsBeacons)
            {
                if (beacon && sameMapFileName(beacon->mapName, fileName))
                {
                    beacon.reset();
                    cleared = true;
                }
            }
        };
        for (size_t i = 0; i < party.memberCount(); ++i)
        {
            clear(*party.member(i));
        }
        for (size_t i = 0; i < party.adventurersInnMembers().size(); ++i)
        {
            clear(*party.adventurersInnCharacter(i));
        }
    }

    const bool carriesKills = !mapReactsToMonsterDeaths(mapAssetInfo);
    const bool refillDue = pLocationInfo == nullptr
        || boundGameRules().monsters.mapRefillForced(fileName)
        || (!loadsMapInstance(session, mapAssetInfo)
            && timedMapRespawnDue(mapAssetInfo.map, *pLocationInfo, currentLocationDay(session.gameMinutes())));

    if (pOutdoorSnapshot != nullptr)
    {
        carry.fullyRevealedCells = pOutdoorSnapshot->fullyRevealedCells;
        carry.partiallyRevealedCells = pOutdoorSnapshot->partiallyRevealedCells;

        if (carriesKills && !refillDue)
        {
            collectCarriedActors(*pOutdoorSnapshot, carry);
        }
    }
    else
    {
        carry.revealedOutlineKeys = pIndoorSnapshot->revealedOutlineKeys;

        if (carriesKills && !refillDue)
        {
            collectCarriedActors(*pIndoorSnapshot, indoorPlacedActorCount(mapAssetInfo), carry);
        }
    }

    const bool partyInside = loadingSave && sameMapFileName(session.currentMapFileName(), fileName);
    session.discardMapState(fileName, partyInside);
    std::cout << "Saved map state: map " << fileName
              << (!localFits || verdict == SavedMapStateVerdict::ResetChanged
                      ? " changed since the save; its state was reset"
                      : " has no layout identity in this older save; its state was reset")
              << (partyInside ? " and the party starts at its start point" : "")
              << "; kept " << carry.killCount() << " killed monsters and the explored map\n";
    const std::string mapName = mapAssetInfo.map.name.empty()
        ? fileName
        : Engine::localizeMapName(mapAssetInfo.map.name, mapAssetInfo.map.fileName);
    if (cleared)
    {
        return Engine::tr("{map} was rebuilt. Its old beacons were removed.", {{"map", mapName}});
    }
    return Engine::tr("{map} has changed since this save: it starts afresh", {{"map", mapName}});
}

// A map whose ground was smoothed since the save: what its saved state, and a party saved there, held on the old ground
// stands on the new one (OutdoorOldGround.h). A co-op guest's state comes from its host, which has done it.
void putSavedStateOnNewGround(GameSession &session, const MapAssetInfo &mapAssetInfo, bool loadingSave)
{
    if (!mapAssetInfo.outdoorMapData || mapAssetInfo.outdoorMapData->oldHeightMap.empty() || session.coopReplica())
    {
        return;
    }

    if (OutdoorWorldRuntime::Snapshot *pSnapshot =
            findSavedMapState(session.outdoorWorldStates(), session, mapAssetInfo))
    {
        moveToNewGround(*mapAssetInfo.outdoorMapData, *pSnapshot);
    }

    if (loadingSave && session.outdoorPartyState()
        && sameMapFileName(session.currentMapFileName(), mapAssetInfo.map.fileName))
    {
        OutdoorPartyRuntime::Snapshot party = *session.outdoorPartyState();
        moveToNewGround(*mapAssetInfo.outdoorMapData, party);
        session.setOutdoorPartyState(std::move(party));
    }
}

// A saved map state from before MMerge's campfire list or its small stat barrels: renumbers and refills its decoration
// states now that the map's decorations are loaded (EventRuntimeState::legacyCampFireDecorVars and
// legacySmallBarrelDecorVars).
void renumberSavedLegacyCampFireDecorVars(GameSession &session, const MapAssetInfo &mapAssetInfo, const Party &party)
{
    const auto renumber = [&](auto &states, const auto &entities, const DecorationBillboardSet &billboards)
    {
        auto stateIt = states.end();

        if (!mapAssetInfo.map.canonicalId.empty())
        {
            stateIt = states.find(mapAssetInfo.map.canonicalId);
        }

        if (stateIt == states.end())
        {
            stateIt = states.find(mapAssetInfo.map.fileName);
        }

        if (stateIt != states.end() && stateIt->second.eventRuntimeState)
        {
            renumberLegacyCampFireDecorVars(
                *stateIt->second.eventRuntimeState,
                mapAssetInfo.map.fileName,
                std::span(entities),
                billboards.decorationTable,
                party);
            refillLegacySmallBarrels(
                *stateIt->second.eventRuntimeState, std::span(entities), billboards.decorationTable);
        }
    };

    if (mapAssetInfo.outdoorMapData && mapAssetInfo.outdoorDecorationBillboardSet)
    {
        renumber(
            session.outdoorWorldStates(),
            mapAssetInfo.outdoorMapData->entities,
            *mapAssetInfo.outdoorDecorationBillboardSet);
    }
    else if (mapAssetInfo.indoorMapData && mapAssetInfo.indoorDecorationBillboardSet)
    {
        renumber(
            session.indoorSceneStates(),
            mapAssetInfo.indoorMapData->entities,
            *mapAssetInfo.indoorDecorationBillboardSet);
    }
}

// A saved indoor map state from before the MM9 placement profiles (save version 149), idle clips (173) or routines
// (174): each placed actor marked fromScene takes its profile, idle clip and routines from the map's scene actor of
// the same index, when that one is
// the same placement (source object and script); otherwise it keeps what it has (a save before 149 has no profile).
void refreshSavedLegacyMm9PlacementProfiles(GameSession &session, const MapAssetInfo &mapAssetInfo)
{
    if (!mapAssetInfo.indoorMapDeltaData)
    {
        return;
    }

    auto &states = session.indoorSceneStates();
    auto stateIt = states.end();

    if (!mapAssetInfo.map.canonicalId.empty())
    {
        stateIt = states.find(mapAssetInfo.map.canonicalId);
    }

    if (stateIt == states.end())
    {
        stateIt = states.find(mapAssetInfo.map.fileName);
    }

    if (stateIt == states.end() || !stateIt->second.mapDeltaData)
    {
        return;
    }

    const std::vector<MapDeltaActor> &sceneActors = mapAssetInfo.indoorMapDeltaData->actors;
    std::vector<MapDeltaActor> &savedActors = stateIt->second.mapDeltaData->actors;

    for (size_t index = 0; index < savedActors.size(); ++index)
    {
        MapDeltaActor &saved = savedActors[index];

        if (!saved.mm9Ai || !saved.mm9Ai->settings.profile.fromScene)
        {
            continue;
        }

        // Past the scene's actors stand the pack reserve's (MapDeltaData::packReserve), in its order.
        const std::vector<MapDeltaPackReserveActor> &reserve = mapAssetInfo.indoorMapDeltaData->packReserve;
        const MapDeltaActor *pScene = index < sceneActors.size() ? &sceneActors[index]
            : index - sceneActors.size() < reserve.size()    ? &reserve[index - sceneActors.size()].actor
                                                             : nullptr;

        if (pScene != nullptr && pScene->mm9Ai && pScene->mm9SourceObjectIndex == saved.mm9SourceObjectIndex
            && pScene->mm9Ai->script == saved.mm9Ai->script)
        {
            saved.mm9Ai->settings.profile = pScene->mm9Ai->settings.profile;
            saved.mm9Ai->settings.idleClip = pScene->mm9Ai->settings.idleClip;
            saved.mm9Ai->routines = pScene->mm9Ai->routines;
        }
    }
}

bool savedSelectedMapStateNeedsFreshAssets(
    const GameSession &session,
    const MapAssetInfo &mapAssetInfo,
    int32_t currentLocationDay)
{
    if (mapAssetInfo.outdoorMapData)
    {
        const OutdoorWorldRuntime::Snapshot *pSnapshot = findSavedOutdoorWorldState(session, mapAssetInfo);
        return pSnapshot != nullptr
            && (boundGameRules().monsters.mapRefillForced(mapAssetInfo.map.fileName)
                || (!loadsMapInstance(session, mapAssetInfo)
                    && timedMapRespawnDue(mapAssetInfo.map, pSnapshot->locationInfo, currentLocationDay)));
    }

    if (mapAssetInfo.indoorMapData)
    {
        const IndoorSceneRuntime::Snapshot *pSnapshot = findSavedIndoorSceneState(session, mapAssetInfo);
        return pSnapshot != nullptr
            && pSnapshot->mapDeltaData
            && (boundGameRules().monsters.mapRefillForced(mapAssetInfo.map.fileName)
                || (!loadsMapInstance(session, mapAssetInfo)
                    && timedMapRespawnDue(
                        mapAssetInfo.map,
                        pSnapshot->mapDeltaData->locationInfo,
                        currentLocationDay)));
    }

    return false;
}

int effectiveRespawnAreaIdForMap(const MapStatsEntry &mapEntry, const std::string &mapFileName)
{
    const bool indoorMap = toLowerCopy(mapFileName).ends_with(".blv");

    if (indoorMap && mapEntry.areaId != 0)
    {
        return mapEntry.areaId;
    }

    return mapEntry.isTopLevelArea ? mapEntry.id : mapEntry.areaId;
}

const MergedContinentSettingEntry *mergedContinentSettingForMap(
    const MapStatsEntry &map,
    const MergedContinentSettingTable &continentSettingTable)
{
    if (map.mergedContinentId == 0)
    {
        return nullptr;
    }

    return continentSettingTable.findById(map.mergedContinentId);
}

void applyPartyReputationToWorld(
    const Party &party,
    IGameplayWorldRuntime &worldRuntime,
    const MapStatsEntry &map,
    const MergedContinentSettingTable &continentSettingTable)
{
    const MergedContinentSettingEntry *pContinentSetting =
        mergedContinentSettingForMap(map, continentSettingTable);

    if (!continentUsesMergedReputation(pContinentSetting))
    {
        return;
    }

    worldRuntime.setCurrentLocationReputation(party.campaign().continentReputation(map.mergedContinentId));
    applyReputationGuardHostility(worldRuntime, 25);
}

void storeWorldReputationInParty(
    Party &party,
    const IGameplayWorldRuntime &worldRuntime,
    const MapStatsEntry &map,
    const MergedContinentSettingTable &continentSettingTable)
{
    const MergedContinentSettingEntry *pContinentSetting =
        mergedContinentSettingForMap(map, continentSettingTable);

    if (!continentUsesMergedReputation(pContinentSetting))
    {
        return;
    }

    party.campaign().setContinentReputation(map.mergedContinentId, worldRuntime.currentLocationReputation());
}

bool mapMatchesDeathDestination(
    const MapStatsEntry &currentMap,
    const std::string &currentMapFileName,
    const MapStatsEntry *pDeathMap)
{
    if (pDeathMap == nullptr)
    {
        return false;
    }

    if (sameMapFileName(currentMapFileName, pDeathMap->fileName))
    {
        return true;
    }

    const int currentAreaId = effectiveRespawnAreaIdForMap(currentMap, currentMapFileName);
    const int deathMapAreaId = effectiveRespawnAreaIdForMap(*pDeathMap, pDeathMap->fileName);
    return currentAreaId != 0 && deathMapAreaId != 0 && currentAreaId == deathMapAreaId;
}

std::string trimCopy(std::string_view value);

std::string normalizedDeathMapName(const std::string &mapFileName)
{
    return toLowerCopy(trimCopy(mapFileName));
}

bool isDungeonMapFileName(const std::string &mapFileName)
{
    return toLowerCopy(mapFileName).ends_with(".blv");
}

std::string trimCopy(std::string_view value)
{
    size_t first = 0;

    while (first < value.size() && std::isspace(static_cast<unsigned char>(value[first])) != 0)
    {
        ++first;
    }

    size_t last = value.size();

    while (last > first && std::isspace(static_cast<unsigned char>(value[last - 1])) != 0)
    {
        --last;
    }

    return std::string(value.substr(first, last - first));
}

std::optional<int32_t> parseInt32Argument(const std::string &value)
{
    if (value.empty())
    {
        return std::nullopt;
    }

    char *pEnd = nullptr;
    const long parsed = std::strtol(value.c_str(), &pEnd, 10);

    if (pEnd == nullptr || *pEnd != '\0')
    {
        return std::nullopt;
    }

    return static_cast<int32_t>(parsed);
}

// A console mastery: a letter (B, N, E, M, G) or a word (basic, normal, novice, expert, master, grandmaster, gm), any
// case; None for anything else.
SkillMastery parseConsoleSkillMastery(const std::string &value)
{
    const std::string token = toLowerCopy(value);

    if (token == "b" || token == "n" || token == "basic" || token == "normal" || token == "novice")
    {
        return SkillMastery::Normal;
    }

    if (token == "e" || token == "expert")
    {
        return SkillMastery::Expert;
    }

    if (token == "m" || token == "master")
    {
        return SkillMastery::Master;
    }

    if (token == "g" || token == "gm" || token == "grandmaster")
    {
        return SkillMastery::Grandmaster;
    }

    return SkillMastery::None;
}

std::optional<float> parseFloatArgument(const std::string &value)
{
    if (value.empty())
    {
        return std::nullopt;
    }

    char *pEnd = nullptr;
    const float parsed = std::strtof(value.c_str(), &pEnd);

    if (pEnd == nullptr || *pEnd != '\0')
    {
        return std::nullopt;
    }

    return parsed;
}

// The folder of a table a console command writes, made if it is missing (a fresh user-data folder has no output/).
void createOutputFolder(const std::string &filePath)
{
    const std::filesystem::path folder = std::filesystem::path(filePath).parent_path();

    if (!folder.empty())
    {
        std::error_code error;
        std::filesystem::create_directories(folder, error);
    }
}

std::string boolString(bool value)
{
    return value ? "true" : "false";
}

std::optional<std::string> debugResolveClassName(const std::string &argument, const ClassSkillTable &classSkillTable)
{
    const std::optional<int32_t> parsedClassId = parseInt32Argument(argument);

    if (parsedClassId)
    {
        if (*parsedClassId < 0)
        {
            return std::nullopt;
        }

        return classSkillTable.classNameForId(static_cast<uint32_t>(*parsedClassId));
    }

    const std::optional<uint32_t> classId = classSkillTable.classIdForName(argument);

    if (!classId)
    {
        return std::nullopt;
    }

    return classSkillTable.classNameForId(*classId);
}

const CharacterDollEntry *debugCharacterDollForClass(
    const CharacterDollTable &characterDollTable,
    uint32_t classId,
    size_t memberCount)
{
    std::vector<const CharacterDollEntry *> matches;
    std::vector<const CharacterDollEntry *> fallbacks;

    for (const auto &[characterId, entry] : characterDollTable.characters())
    {
        (void)characterId;

        if (!entry.availableAtStart)
        {
            continue;
        }

        if (entry.defaultClassId == classId)
        {
            matches.push_back(&entry);
        }

        fallbacks.push_back(&entry);
    }

    std::vector<const CharacterDollEntry *> &choices = !matches.empty() ? matches : fallbacks;

    if (choices.empty())
    {
        return nullptr;
    }

    std::sort(
        choices.begin(),
        choices.end(),
        [](const CharacterDollEntry *pLeft, const CharacterDollEntry *pRight)
        {
            return pLeft->id < pRight->id;
        });

    return choices[memberCount % choices.size()];
}

Character debugCreatePlayerCharacter(
    const std::string &className,
    uint32_t classId,
    const std::string &name,
    const CharacterDollTable &characterDollTable,
    size_t memberCount)
{
    Character character = {};
    character.name = name.empty() ? "Debug " + displayClassName(className) : name;
    character.className = className;
    character.role = displayClassName(className);
    character.level = 1;
    character.experience = 0;
    character.skillPoints = 0;
    character.might = 10;
    character.intellect = 10;
    character.personality = 10;
    character.endurance = 10;
    character.speed = 10;
    character.accuracy = 10;
    character.luck = 10;

    const CharacterDollEntry *pDollEntry = debugCharacterDollForClass(characterDollTable, classId, memberCount);

    if (pDollEntry != nullptr)
    {
        character.characterDataId = pDollEntry->id;
        character.portraitPictureId = pDollEntry->id - 1;

        if (!pDollEntry->facePicturesPrefix.empty())
        {
            character.portraitTextureName = pDollEntry->facePicturesPrefix + "01";
        }
    }

    return character;
}

// [debug] allow_changed_mods, outside a co-op session (whose players must hold the same mods).
bool allowsChangedContentMods(const GameSettings &settings, const CoopSession *pCoopSession)
{
    return settings.allowChangedMods
        && (pCoopSession == nullptr
            || !(pCoopSession->hosting() || pCoopSession->joined() || pCoopSession->joining()));
}

constexpr size_t DebugMaxNpcFollowerCount = 4;
constexpr uint32_t DebugMaxNpcFollowerFeePercent = 100;

bool debugHasHiredNpcFollower(const EventRuntimeState &runtimeState, uint32_t npcId)
{
    return std::find_if(
        runtimeState.hiredNpcFollowers.begin(),
        runtimeState.hiredNpcFollowers.end(),
        [npcId](const HiredNpcFollower &follower)
        {
            return follower.npcId == npcId;
        }) != runtimeState.hiredNpcFollowers.end();
}

uint32_t debugHiredNpcFollowerFeePercent(const EventRuntimeState &runtimeState)
{
    uint32_t total = 0;

    for (const HiredNpcFollower &follower : runtimeState.hiredNpcFollowers)
    {
        total += follower.weeklyCost / 100u;
    }

    return total;
}

NpcEntry debugNpcEntryWithRuntimeOverrides(NpcEntry entry, const EventRuntimeState &runtimeState)
{
    const std::unordered_map<uint32_t, std::string>::const_iterator nameIt =
        runtimeState.npcNameOverrides.find(entry.id);
    if (nameIt != runtimeState.npcNameOverrides.end())
    {
        entry.name = nameIt->second;
    }

    const std::unordered_map<uint32_t, uint32_t>::const_iterator pictureIt =
        runtimeState.npcPictureOverrides.find(entry.id);
    if (pictureIt != runtimeState.npcPictureOverrides.end())
    {
        entry.pictureId = pictureIt->second;
    }

    const std::unordered_map<uint32_t, uint32_t>::const_iterator professionIt =
        runtimeState.npcProfessionOverrides.find(entry.id);
    if (professionIt != runtimeState.npcProfessionOverrides.end())
    {
        entry.professionId = professionIt->second;
    }

    return entry;
}

std::vector<NpcEntry> debugNpcEntriesForProfession(
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &runtimeState,
    uint32_t professionId)
{
    std::vector<NpcEntry> entries;
    std::unordered_set<uint32_t> baseNpcIds;

    for (const NpcEntry &baseEntry : npcDialogTable.entries())
    {
        baseNpcIds.insert(baseEntry.id);
        NpcEntry entry = debugNpcEntryWithRuntimeOverrides(baseEntry, runtimeState);

        if (entry.professionId == professionId)
        {
            entries.push_back(std::move(entry));
        }
    }

    for (const auto &[npcId, runtimeProfessionId] : runtimeState.npcProfessionOverrides)
    {
        if (baseNpcIds.contains(npcId) || runtimeProfessionId != professionId)
        {
            continue;
        }

        NpcEntry entry = {};
        entry.id = npcId;
        entry.name = "NPC " + std::to_string(npcId);
        entry.professionId = runtimeProfessionId;
        entries.push_back(debugNpcEntryWithRuntimeOverrides(std::move(entry), runtimeState));
    }

    std::sort(
        entries.begin(),
        entries.end(),
        [](const NpcEntry &left, const NpcEntry &right)
        {
            return left.id < right.id;
        });

    return entries;
}

bool debugNpcCanOfferProfessionHire(const NpcEntry &npc, const MergedNpcProfessionEntry &profession)
{
    return npc.joins || profession.joins;
}

bool debugContinentAllowsNpcFollowers(
    const std::optional<MapAssetInfo> &selectedMap,
    const MergedContinentSettingTable &continentSettingTable)
{
    if (!selectedMap || selectedMap->map.mergedContinentId == 0)
    {
        return true;
    }

    const MergedContinentSettingEntry *pContinentSetting =
        continentSettingTable.findById(selectedMap->map.mergedContinentId);
    return pContinentSetting == nullptr || pContinentSetting->npcFollowers;
}

struct DebugCivilTime
{
    int year = 1168;
    int month = 1;
    int day = 1;
    int dayOfWeek = 1;
    int hour24 = 0;
    int minute = 0;
};

DebugCivilTime debugCivilTimeFromGameMinutes(float gameMinutes)
{
    constexpr int MinutesPerDay = 24 * 60;
    constexpr int DaysPerMonth = 28;
    constexpr int MonthsPerYear = 12;

    const int totalMinutes = std::max(0, static_cast<int>(std::floor(gameMinutes)));
    const int totalDays = totalMinutes / MinutesPerDay;
    DebugCivilTime time = {};
    time.year = 1168 + totalDays / (DaysPerMonth * MonthsPerYear);
    time.month = 1 + (totalDays / DaysPerMonth) % MonthsPerYear;
    time.day = 1 + totalDays % DaysPerMonth;
    time.dayOfWeek = 1 + totalDays % 7;
    time.hour24 = (totalMinutes / 60) % 24;
    time.minute = totalMinutes % 60;
    return time;
}

std::string debugWeekdayName(int dayOfWeek)
{
    static constexpr std::array<const char *, 7> Names = {
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    };

    return Names[std::clamp(dayOfWeek, 1, 7) - 1];
}

std::string debugMonthName(int month)
{
    static constexpr std::array<const char *, 12> Names = {
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    };

    return Names[std::clamp(month, 1, 12) - 1];
}

std::string formatDebugGameDate(float gameMinutes)
{
    const DebugCivilTime time = debugCivilTimeFromGameMinutes(gameMinutes);
    const int hour12 = time.hour24 % 12 == 0 ? 12 : time.hour24 % 12;
    const char *pMeridiem = time.hour24 >= 12 ? "PM" : "AM";

    std::ostringstream out;
    out << debugWeekdayName(time.dayOfWeek)
        << ", " << time.day << " " << debugMonthName(time.month) << " " << time.year
        << " " << hour12 << ":";

    if (time.minute < 10)
    {
        out << '0';
    }

    out << time.minute << " " << pMeridiem
        << " (game_minutes=" << static_cast<int>(std::floor(std::max(0.0f, gameMinutes))) << ")";
    return out.str();
}

std::string debugEngineEnglishDataTablePath(std::string_view fileName)
{
    return "engine/data_tables/english/" + std::string(fileName);
}

std::vector<std::vector<std::string>> rowsFromTextTable(const Engine::TextTable &table)
{
    std::vector<std::vector<std::string>> rows;
    rows.reserve(table.getRowCount());

    for (size_t rowIndex = 0; rowIndex < table.getRowCount(); ++rowIndex)
    {
        rows.push_back(table.getRow(rowIndex));
    }

    return rows;
}

std::string lowerSearchText(const std::string &value)
{
    std::string result;
    result.reserve(value.size());

    for (char character : value)
    {
        if (std::isalnum(static_cast<unsigned char>(character)) != 0)
        {
            result.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(character))));
        }
        else if (!result.empty() && result.back() != ' ')
        {
            result.push_back(' ');
        }
    }

    while (!result.empty() && result.back() == ' ')
    {
        result.pop_back();
    }

    return result;
}

std::string compactSearchText(const std::string &value)
{
    std::string result;

    for (char character : lowerSearchText(value))
    {
        if (character != ' ')
        {
            result.push_back(character);
        }
    }

    return result;
}

const JournalQuestEntry *findJournalQuestEntry(
    const std::vector<JournalQuestEntry> &entries,
    uint32_t qbitId)
{
    const std::vector<JournalQuestEntry>::const_iterator iterator = std::lower_bound(
        entries.begin(),
        entries.end(),
        qbitId,
        [](const JournalQuestEntry &entry, uint32_t value)
        {
            return entry.qbitId < value;
        });

    return iterator != entries.end() && iterator->qbitId == qbitId ? &*iterator : nullptr;
}

std::string journalQuestEntryDetails(const JournalQuestEntry *pEntry)
{
    if (pEntry == nullptr)
    {
        return "<undocumented>";
    }

    std::vector<std::string> parts;

    if (!pEntry->text.empty())
    {
        parts.push_back(pEntry->text);
    }

    if (!pEntry->notes.empty())
    {
        parts.push_back("notes: " + pEntry->notes);
    }

    if (!pEntry->owner.empty())
    {
        parts.push_back("owner: " + pEntry->owner);
    }

    if (parts.empty())
    {
        return "<no description>";
    }

    std::ostringstream out;

    for (size_t partIndex = 0; partIndex < parts.size(); ++partIndex)
    {
        if (partIndex > 0)
        {
            out << " | ";
        }

        out << parts[partIndex];
    }

    return out.str();
}

std::string journalQuestEntrySearchText(uint32_t qbitId, const JournalQuestEntry *pEntry)
{
    if (pEntry == nullptr)
    {
        return std::to_string(qbitId);
    }

    return lowerSearchText(
        std::to_string(qbitId)
        + " "
        + pEntry->text
        + " "
        + pEntry->notes
        + " "
        + pEntry->owner);
}

std::vector<std::string> searchTokens(const std::string &query)
{
    std::vector<std::string> tokens;
    std::istringstream stream(lowerSearchText(query));
    std::string token;

    while (stream >> token)
    {
        tokens.push_back(token);
    }

    return tokens;
}

std::string upperSearchText(std::string value)
{
    for (char &character : value)
    {
        character = static_cast<char>(std::toupper(static_cast<unsigned char>(character)));
    }

    return value;
}

int itemSearchScore(const ItemDefinition &item, const std::string &query)
{
    const std::string normalizedQuery = lowerSearchText(query);
    const std::string compactQuery = compactSearchText(query);

    if (normalizedQuery.empty())
    {
        return 0;
    }

    const std::string idText = std::to_string(item.itemId);

    if (idText == normalizedQuery)
    {
        return 20000;
    }

    const std::string haystack =
        item.name + " " + item.unidentifiedName + " " + item.iconName + " " + item.skillGroup + " " + item.notes;
    const std::string normalizedHaystack = lowerSearchText(haystack);
    const std::string compactHaystack = compactSearchText(haystack);
    int score = 0;

    if (lowerSearchText(item.name) == normalizedQuery)
    {
        score = std::max(score, 12000);
    }

    if (!compactQuery.empty() && compactSearchText(item.name).find(compactQuery) != std::string::npos)
    {
        score = std::max(score, 9000 - static_cast<int>(item.name.size()));
    }

    if (!compactQuery.empty() && compactHaystack.find(compactQuery) != std::string::npos)
    {
        score = std::max(score, 7000 - static_cast<int>(compactHaystack.find(compactQuery)));
    }

    const std::vector<std::string> tokens = searchTokens(query);
    int tokenScore = 0;

    for (const std::string &token : tokens)
    {
        if (normalizedHaystack.find(token) == std::string::npos)
        {
            tokenScore = 0;
            break;
        }

        tokenScore += 500;
    }

    return std::max(score, tokenScore);
}

std::vector<const ItemDefinition *> findItemMatches(const ItemTable &itemTable, const std::string &query, size_t limit)
{
    struct ScoredItem
    {
        const ItemDefinition *pItem = nullptr;
        int score = 0;
    };

    std::vector<ScoredItem> scoredItems;

    for (const ItemDefinition &item : itemTable.entries())
    {
        const int score = itemSearchScore(item, query);

        if (score > 0)
        {
            scoredItems.push_back({.pItem = &item, .score = score});
        }
    }

    std::sort(
        scoredItems.begin(),
        scoredItems.end(),
        [](const ScoredItem &left, const ScoredItem &right)
        {
            if (left.score != right.score)
            {
                return left.score > right.score;
            }

            return left.pItem->itemId < right.pItem->itemId;
        });

    std::vector<const ItemDefinition *> result;
    result.reserve(std::min(limit, scoredItems.size()));

    for (const ScoredItem &scoredItem : scoredItems)
    {
        if (result.size() >= limit)
        {
            break;
        }

        result.push_back(scoredItem.pItem);
    }

    return result;
}

struct DebugAwardEntry
{
    uint32_t id = 0;
    std::string text;
    std::string notes;
};

std::vector<DebugAwardEntry> loadDebugAwardEntries(const Engine::AssetFileSystem *pAssetFileSystem)
{
    std::vector<DebugAwardEntry> entries;

    if (pAssetFileSystem == nullptr)
    {
        return entries;
    }

    const std::optional<std::string> contents =
        pAssetFileSystem->readTextFile(debugEngineEnglishDataTablePath("awards.txt"));

    if (!contents)
    {
        return entries;
    }

    const std::optional<Engine::TextTable> table = Engine::TextTable::parseTabSeparated(*contents);

    if (!table)
    {
        return entries;
    }

    for (const std::vector<std::string> &row : rowsFromTextTable(*table))
    {
        if (row.size() < 2 || row[0] == "A Bit")
        {
            continue;
        }

        const std::optional<int32_t> id = parseInt32Argument(row[0]);

        if (!id || *id <= 0)
        {
            continue;
        }

        DebugAwardEntry entry = {};
        entry.id = static_cast<uint32_t>(*id);
        entry.text = row[1];
        entry.notes = row.size() > 3 ? row[3] : std::string();
        entries.push_back(std::move(entry));
    }

    return entries;
}

// Lower-case in every alphabet the fonts write, so a translated answer matches whatever case was typed.
std::string normalizePromptAnswer(const std::string &value)
{
    return Engine::Utf8::lower(trimCopy(value));
}

std::string traceInputPromptQuoted(const std::string &value)
{
    std::string quoted = "\"";

    for (char character : value)
    {
        if (character == '\\' || character == '"')
        {
            quoted.push_back('\\');
        }

        quoted.push_back(character);
    }

    quoted.push_back('"');
    return quoted;
}

std::string traceInputPromptFields(
    const EventRuntimeState::PendingInputPrompt &prompt,
    const std::string &mapName,
    float gameMinutes)
{
    return " map=" + traceInputPromptQuoted(mapName)
        + " game_minutes=" + std::to_string(gameMinutes)
        + " event_id=" + std::to_string(prompt.eventId)
        + " continue_step=" + std::to_string(prompt.continueStep)
        + " correct_step=" + std::to_string(prompt.correctStep)
        + " text_id=" + std::to_string(prompt.textId)
        + " prompt=" + traceInputPromptQuoted(prompt.text.value_or(std::string()))
        + " answer_count=" + std::to_string(prompt.answers.size());
}

std::string trimEventMovieName(const std::string &movieName)
{
    size_t first = 0;
    while (first < movieName.size() && std::isspace(static_cast<unsigned char>(movieName[first])) != 0)
    {
        ++first;
    }

    size_t last = movieName.size();
    while (last > first && std::isspace(static_cast<unsigned char>(movieName[last - 1])) != 0)
    {
        --last;
    }

    std::string trimmed = movieName.substr(first, last - first);
    while (trimmed.size() >= 2 && trimmed.front() == '"' && trimmed.back() == '"')
    {
        trimmed = trimmed.substr(1, trimmed.size() - 2);
    }

    return trimmed;
}

std::string eventMovieStemFromName(const std::string &movieName)
{
    std::string stem = trimEventMovieName(movieName);
    std::replace(stem.begin(), stem.end(), '\\', '/');

    const size_t slashPosition = stem.find_last_of('/');
    if (slashPosition != std::string::npos)
    {
        stem = stem.substr(slashPosition + 1);
    }

    if (toLowerCopy(stem).ends_with(".ogv"))
    {
        stem.resize(stem.size() - 4);
    }

    return trimEventMovieName(stem);
}

std::string resolveEventMovieStem(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &movieName)
{
    const std::string requestedStem = eventMovieStemFromName(movieName);

    if (requestedStem.empty())
    {
        return {};
    }

    const std::string requestedFileName = toLowerCopy(requestedStem + ".ogv");
    const std::vector<std::string> entries = assetFileSystem.enumerate(EventMovieCutsceneDirectory);

    for (const std::string &entry : entries)
    {
        if (toLowerCopy(entry) == requestedFileName)
        {
            return std::filesystem::path(entry).stem().string();
        }
    }

    return requestedStem;
}

std::optional<size_t> chooseRandomActablePartyMember(const Party &party)
{
    std::vector<size_t> actableMemberIndices;

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        const Character *pMember = party.member(memberIndex);

        if (pMember != nullptr && GameMechanics::canAct(*pMember))
        {
            actableMemberIndices.push_back(memberIndex);
        }
    }

    if (actableMemberIndices.empty())
    {
        return std::nullopt;
    }

    static thread_local std::mt19937 rng(std::random_device{}());
    std::uniform_int_distribution<size_t> distribution(0, actableMemberIndices.size() - 1);
    return actableMemberIndices[distribution(rng)];
}

float mapMoveHeadingDegreesToYawRadians(int32_t directionDegrees)
{
    return static_cast<float>(directionDegrees) * Pi / 180.0f;
}

std::optional<uint32_t> starterItemIdForSkill(const std::string &skillName)
{
    const std::string canonicalName = canonicalSkillName(skillName);

    if (canonicalName == "Staff")
    {
        return 79;
    }

    if (canonicalName == "Sword")
    {
        return 1;
    }

    if (canonicalName == "Dagger")
    {
        return 21;
    }

    if (canonicalName == "Axe")
    {
        return 31;
    }

    if (canonicalName == "Spear")
    {
        return 41;
    }

    if (canonicalName == "Bow")
    {
        return 56;
    }

    if (canonicalName == "Mace")
    {
        return 66;
    }

    if (canonicalName == "Shield")
    {
        return 99;
    }

    if (canonicalName == "LeatherArmor")
    {
        return 84;
    }

    if (canonicalName == "ChainArmor")
    {
        return 89;
    }

    if (canonicalName == "PlateArmor")
    {
        return 94;
    }

    return std::nullopt;
}

bool isStarterMagicSkill(const std::string &skillName)
{
    const std::string canonicalName = canonicalSkillName(skillName);

    return canonicalName == "FireMagic"
        || canonicalName == "AirMagic"
        || canonicalName == "WaterMagic"
        || canonicalName == "EarthMagic"
        || canonicalName == "SpiritMagic"
        || canonicalName == "MindMagic"
        || canonicalName == "BodyMagic"
        || canonicalName == "LightMagic"
        || canonicalName == "DarkMagic"
        || canonicalName == "ArcaneMagic"
        || canonicalName == "Summoning"
        || canonicalName == "Hellfire"
        || canonicalName == "Void"
        || canonicalName == "Brood"
        || canonicalName == "Dominion";
}

void addStarterInventoryItem(Character &character, InventoryItem item)
{
    item.identified = true;
    character.addInventoryItem(item);
}

InventoryItem makeStarterInventoryItem(
    uint32_t itemId,
    const ItemTable &itemTable)
{
    InventoryItem item = ItemGenerator::makeInventoryItem(itemId, itemTable, ItemGenerationMode::Generic);
    item.identified = true;
    return item;
}

InventoryItem generateStarterRing(
    const ItemTable &itemTable,
    const StandardItemEnchantTable &standardItemEnchantTable,
    const SpecialItemEnchantTable &specialItemEnchantTable)
{
    std::random_device randomDevice;
    std::mt19937 rng(randomDevice());
    const ItemGenerationRequest request = {
        .treasureLevel = 2,
        .mode = ItemGenerationMode::Generic,
        .allowRareItems = false
    };

    const std::optional<InventoryItem> generatedRing = ItemGenerator::generateRandomInventoryItem(
        itemTable,
        standardItemEnchantTable,
        specialItemEnchantTable,
        request,
        nullptr,
        rng,
        [](const ItemDefinition &entry)
        {
            return entry.equipStat == "Ring"
                && (entry.itemId == BronzeRingItemId || entry.itemId == GoldRingItemId);
        });

    if (generatedRing)
    {
        InventoryItem ring = *generatedRing;
        ring.identified = true;
        return ring;
    }

    return makeStarterInventoryItem(BronzeRingItemId, itemTable);
}

void grantCreatedCharacterStarterItems(
    Character &character,
    const ItemTable &itemTable,
    const StandardItemEnchantTable &standardItemEnchantTable,
    const SpecialItemEnchantTable &specialItemEnchantTable,
    const std::string &worldId)
{
    addStarterInventoryItem(character, makeStarterInventoryItem(PotionBottleItemId, itemTable));

    std::random_device randomDevice;
    std::mt19937 rng(randomDevice());
    const size_t reagentIndex = std::uniform_int_distribution<size_t>(0, Level1ReagentItemIds.size() - 1)(rng);
    addStarterInventoryItem(character, makeStarterInventoryItem(Level1ReagentItemIds[reagentIndex], itemTable));

    for (const auto &[skillName, skill] : character.skills)
    {
        if (skill.level == 0)
        {
            continue;
        }

        // A class line's own starting weapon for the skill first (class_weapons.yml starter_weapons: the
        // Barbarian's two-handers).
        std::optional<uint32_t> starterItemId = ClassWeapons::starterWeapon(character, skillName);

        if (!starterItemId)
        {
            starterItemId = starterItemIdForSkill(skillName);
        }

        if (starterItemId)
        {
            addStarterInventoryItem(character, makeStarterInventoryItem(*starterItemId, itemTable));
            continue;
        }

        // Every other skill (misc skills, racial abilities) brings a ring (MMerge's MenuChooseCharacter.lua
        // PrepareChar: a random ring of strength 2 per skill without a weapon, armour or spellbook).
        if (!isStarterMagicSkill(skillName))
        {
            addStarterInventoryItem(
                character,
                generateStarterRing(itemTable, standardItemEnchantTable, specialItemEnchantTable));
            continue;
        }

        const std::optional<std::pair<uint32_t, uint32_t>> spellRange = spellIdRangeForMagicSkill(skillName);

        if (!spellRange)
        {
            continue;
        }

        for (uint32_t spellId = spellRange->first;
             spellId <= spellRange->second && spellId < spellRange->first + 2;
             ++spellId)
        {
            const std::optional<uint32_t> spellbookItemId = itemTable.spellbookItemIdForSpell(spellId, worldId);

            if (!spellbookItemId)
            {
                continue;
            }

            addStarterInventoryItem(character, makeStarterInventoryItem(*spellbookItemId, itemTable));
        }
    }
}

void seedSimulatedPartyFromRoster(
    Party &party,
    const RosterTable &rosterTable,
    std::optional<uint32_t> selectedRosterId)
{
    static constexpr std::array<uint32_t, DefaultRosterPartyMemberCount> DefaultPartyRosterIds = {{11, 5, 4}};

    std::vector<uint32_t> rosterIds;
    rosterIds.reserve(DefaultRosterPartyMemberCount);

    if (selectedRosterId.has_value())
    {
        rosterIds.push_back(*selectedRosterId);
    }

    for (uint32_t rosterId : DefaultPartyRosterIds)
    {
        if (selectedRosterId.has_value() && rosterId == *selectedRosterId)
        {
            continue;
        }

        rosterIds.push_back(rosterId);

        if (rosterIds.size() >= DefaultRosterPartyMemberCount)
        {
            break;
        }
    }

    if (rosterIds.size() < DefaultRosterPartyMemberCount)
    {
        for (const RosterEntry *pEntry : rosterTable.getEntriesSortedById())
        {
            if (pEntry == nullptr)
            {
                continue;
            }

            if (std::find(rosterIds.begin(), rosterIds.end(), pEntry->id) != rosterIds.end())
            {
                continue;
            }

            rosterIds.push_back(pEntry->id);

            if (rosterIds.size() >= DefaultRosterPartyMemberCount)
            {
                break;
            }
        }
    }

    if (party.members().size() <= 1)
    {
        return;
    }

    const size_t replaceCount = std::min(party.members().size() - 1, rosterIds.size());

    for (size_t memberIndex = 0; memberIndex < replaceCount; ++memberIndex)
    {
        const RosterEntry *pRosterEntry = rosterTable.get(rosterIds[memberIndex]);

        if (pRosterEntry != nullptr)
        {
            party.replaceMemberWithRosterEntry(memberIndex + 1, *pRosterEntry);
        }
    }
}

bool partyMemberHasInventoryItem(const Character &character, uint32_t itemId)
{
    return std::any_of(
        character.inventory.begin(),
        character.inventory.end(),
        [itemId](const InventoryItem &item)
        {
            return item.objectDescriptionId == itemId;
        });
}

void seedDebugWandsIntoParty(Party &party, const ItemTable &itemTable)
{
    Character *pPrimaryMember = party.member(1);
    Character *pOverflowMember = party.member(2);

    if (pPrimaryMember == nullptr)
    {
        return;
    }

    for (uint32_t itemId = FirstDebugWandItemId; itemId <= LastDebugWandItemId; ++itemId)
    {
        if (partyMemberHasInventoryItem(*pPrimaryMember, itemId)
            || (pOverflowMember != nullptr && partyMemberHasInventoryItem(*pOverflowMember, itemId)))
        {
            continue;
        }

        InventoryItem item = ItemGenerator::makeInventoryItem(itemId, itemTable, ItemGenerationMode::Generic);
        item.identified = true;

        if (pPrimaryMember->addInventoryItem(item))
        {
            continue;
        }

        if (pOverflowMember != nullptr)
        {
            pOverflowMember->addInventoryItem(item);
        }
    }
}

float normalizedVolumeLevel(int level)
{
    return std::clamp(static_cast<float>(level) / 9.0f, 0.0f, 1.0f);
}

// The HUD size settings as the layouts' group factors: a group without its own size follows the HUD size.
HudScaleFactors hudScaleFactorsFromSettings(const GameSettings &settings)
{
    const auto factor = [](int percent) { return float(std::clamp(percent, MinHudSize, MaxHudSize)) / 100.0f; };
    HudScaleFactors factors;
    factors.factors[size_t(HudScaleGroup::Hud)] = factor(settings.hudSize);
    factors.factors[size_t(HudScaleGroup::PartyBar)] = factor(settings.partyBarSize.value_or(settings.hudSize));
    factors.factors[size_t(HudScaleGroup::TopBar)] = factor(settings.topBarSize.value_or(settings.hudSize));
    factors.factors[size_t(HudScaleGroup::Minimap)] = factor(settings.minimapSize.value_or(settings.hudSize));
    return factors;
}

Engine::WindowMode engineWindowModeForSettings(WindowMode mode)
{
    switch (mode)
    {
    case WindowMode::Windowed:
        return Engine::WindowMode::Windowed;

    case WindowMode::WindowedFullscreen:
        return Engine::WindowMode::WindowedFullscreen;

    case WindowMode::Fullscreen:
        return Engine::WindowMode::Fullscreen;
    }

    return Engine::WindowMode::Windowed;
}

float mouseRotateSpeedForTurnRate(TurnRateMode turnRate)
{
    switch (turnRate)
    {
    case TurnRateMode::X16:
        return 0.0024f;

    case TurnRateMode::X32:
        return 0.0034f;

    case TurnRateMode::Smooth:
        return 0.0045f;
    }

    return 0.0034f;
}

Character buildFreshCreatedCharacter(
    const Character &sourceCharacter,
    const ClassMultiplierTable &classMultiplierTable,
    const ItemTable &itemTable,
    const StandardItemEnchantTable &standardItemEnchantTable,
    const SpecialItemEnchantTable &specialItemEnchantTable,
    const std::string &worldId,
    bool preserveDebugLoadout)
{
    Character character = sourceCharacter;
    character.rosterId = 0;
    character.birthYear = character.birthYear != 0 ? character.birthYear : 1150;

    if (!preserveDebugLoadout)
    {
        character.experience = 0;
        character.level = 1;
        character.skillPoints = 0;
        character.knownSpellIds.clear();
        character.equipment = {};
        character.equipmentRuntime = {};
    }

    character.quickSpellName.clear();
    character.battleOrders.clear();
    character.battleOrderFallback = BattleOrderFallback::Weapon;
    character.upkeepOrders.clear();
    character.baseResistances = {};
    character.permanentBonuses = {};
    character.magicalBonuses = {};
    character.permanentImmunities = {};
    character.magicalImmunities = {};
    character.permanentConditionImmunities = {};
    character.magicalConditionImmunities = {};
    character.conditions = {};
    character.awards.clear();
    character.eventVariables.clear();
    character.recoverySecondsRemaining = 0.0f;
    character.armorClassModifier = 0;
    character.levelModifier = 0;
    character.ageModifier = 0;
    character.playerBits.clear();
    character.npcs2 = 0;
    character.merchantBonus = 0;
    character.glamourPower = 0;
    character.glamourMastery = SkillMastery::None;
    character.meleeWeaponDamageBonus = 0;
    character.rangedWeaponDamageBonus = 0;
    character.vampiricHealFraction = 0.0f;
    character.physicalAttackDisabled = false;
    character.physicalDamageImmune = false;
    character.halfMissileDamage = false;
    character.waterWalking = false;
    character.featherFalling = false;
    character.healthRegenPerSecond = 0.0f;
    character.spellRegenPerSecond = 0.0f;
    character.healthRegenAccumulator = 0.0f;
    character.spellRegenAccumulator = 0.0f;
    character.attackRecoveryReductionTicks = 0;
    character.recoveryProgressMultiplier = 1.0f;
    character.itemSkillBonuses.clear();
    character.hiredNpcSkillBonuses.clear();
    character.inventory.clear();

    character.maxHealth = GameMechanics::calculateBaseCharacterMaxHealth(character, &classMultiplierTable);
    character.health = character.maxHealth;
    character.maxSpellPoints = GameMechanics::calculateBaseCharacterMaxSpellPoints(character, &classMultiplierTable);
    character.spellPoints = character.maxSpellPoints;

    if (!preserveDebugLoadout)
    {
        grantCreatedCharacterStarterItems(
            character,
            itemTable,
            standardItemEnchantTable,
            specialItemEnchantTable,
            worldId);
    }

    return character;
}

void setDebugTownPortalUnlocks(Party &party, bool unlocked)
{
    for (uint32_t qbitId : DebugUnlockedTownPortalQBits)
    {
        party.campaign().setQuestBit(qbitId, unlocked);
    }
}
}

GameApplication::~GameApplication() = default;

GameApplication::GameApplication(const Engine::ApplicationConfig &config)
    : m_config(config)
    , m_engineApplication(
          config,
          std::bind(&GameApplication::loadGameData, this, std::placeholders::_1),
          std::bind(&GameApplication::initializeRenderer, this),
          std::bind(&GameApplication::handleSdlEvent, this, std::placeholders::_1),
          [this](int width, int height, float mouseWheelDelta, float deltaSeconds)
          {
              renderFrame(width, height, mouseWheelDelta, deltaSeconds);
              // The frame's HUD is drawn here, once, in the order it was submitted (docs/HUD_RENDERING.md).
              m_gameSession.gameplayUiRuntime().flushHudDrawList();
              drawLoadingOverlay();
              updateScreenshotCaptureFrame();
          },
          std::bind(&GameApplication::shutdownApplication, this),
          std::bind(&GameApplication::applicationTextInputActive, this)
      )
    , m_gameSession()
    , m_pCoopSession(std::make_unique<CoopSession>(*this))
    , m_indoorRenderer(m_spriteAtlasCache, m_nativeSpriteCache)
    , m_indoorGameView(m_gameSession)
    , m_outdoorGameView(m_gameSession, m_spriteAtlasCache, m_nativeSpriteCache)
    , m_pAssetFileSystem(nullptr)
    , m_lastFrameWidth(config.windowWidth)
    , m_lastFrameHeight(config.windowHeight)
{
    m_engineApplication.setUndrawnFrameCallback([this](float deltaSeconds) { advanceUndrawnFrame(deltaSeconds); });
    m_gameSession.setCinematicStartedCallback(
        [this](const std::string &id) { m_pCoopSession->hostPresentation(Coop::PresentationCinematic, id); });
    m_outdoorGameView.setWorldPostProcessing(&m_cinematicGrading);
    m_indoorRenderer.setWorldPostProcessing(&m_cinematicGrading);
    // One effect texture cache for both scene renderers: each texture loads once, wherever it is first used.
    m_indoorRenderer.effectRenderer().shareTextureCache(m_outdoorGameView.effectRenderer());
    m_gameSession.setSaveGameToPathCallback(
        [this](
            const std::filesystem::path &path,
            const std::string &saveName,
            const std::vector<uint8_t> &previewBmp,
            std::string &error) -> bool
        {
            static_cast<void>(error);
            return quickSaveToPath(path, saveName, previewBmp);
        });
    m_gameSession.setSettingsChangedCallback(
        [this](const GameSettings &settings)
        {
            m_settings = settings;
            std::string error;

            if (!saveSettings(m_settings, error))
            {
                std::cerr << "GameApplication: failed to write settings.ini: " << error << '\n';
            }

            applyCurrentSettingsToActiveRuntime();
        });
}

int GameApplication::run()
{
    return m_engineApplication.run();
}

void GameApplication::configureDebugConsoleStyle()
{
    ImGuiStyle &style = ImGui::GetStyle();
    style.WindowRounding = 4.0f;
    style.FrameRounding = 3.0f;
    style.PopupRounding = 4.0f;
    style.ScrollbarRounding = 4.0f;
    style.WindowBorderSize = 1.0f;
    style.FrameBorderSize = 1.0f;
    style.WindowPadding = ImVec2(8.0f, 8.0f);
    style.FramePadding = ImVec2(7.0f, 4.0f);
    style.ItemSpacing = ImVec2(8.0f, 6.0f);

    ImVec4 *pColors = style.Colors;
    pColors[ImGuiCol_Text] = ImVec4(0.91f, 0.92f, 0.93f, 1.0f);
    pColors[ImGuiCol_WindowBg] = ImVec4(0.08f, 0.09f, 0.10f, 0.94f);
    pColors[ImGuiCol_ChildBg] = ImVec4(0.11f, 0.12f, 0.14f, 0.96f);
    pColors[ImGuiCol_PopupBg] = ImVec4(0.10f, 0.11f, 0.13f, 0.98f);
    pColors[ImGuiCol_Border] = ImVec4(0.20f, 0.23f, 0.27f, 1.0f);
    pColors[ImGuiCol_FrameBg] = ImVec4(0.15f, 0.17f, 0.19f, 1.0f);
    pColors[ImGuiCol_FrameBgHovered] = ImVec4(0.18f, 0.20f, 0.23f, 1.0f);
    pColors[ImGuiCol_FrameBgActive] = ImVec4(0.22f, 0.25f, 0.29f, 1.0f);
    pColors[ImGuiCol_Button] = ImVec4(0.14f, 0.16f, 0.18f, 1.0f);
    pColors[ImGuiCol_ButtonHovered] = ImVec4(0.18f, 0.20f, 0.23f, 1.0f);
    pColors[ImGuiCol_ButtonActive] = ImVec4(0.22f, 0.25f, 0.29f, 1.0f);
    pColors[ImGuiCol_Header] = ImVec4(0.16f, 0.18f, 0.20f, 1.0f);
    pColors[ImGuiCol_HeaderHovered] = ImVec4(0.20f, 0.23f, 0.26f, 1.0f);
    pColors[ImGuiCol_HeaderActive] = ImVec4(0.34f, 0.25f, 0.14f, 1.0f);
    pColors[ImGuiCol_CheckMark] = ImVec4(0.82f, 0.67f, 0.34f, 1.0f);
}

void GameApplication::registerDebugConsoleCommands()
{
    if (m_debugConsoleCommandsRegistered)
    {
        return;
    }

    // A console command that changes the game makes the playthrough an assisted one (help, loc, qbit dump and the
    // like do not).
    m_debugConsole.setCommandObserver([this](const DebugConsole::CommandDefinition &command)
        {
            m_gameSession.playthroughStatistics().markAssisted(
                std::string(Engine::trNoop("debug console")), command.name);
        });

    // A co-op guest's game is a copy of the host's world: a command that would change the world, the quests, the
    // clock or the map changes only the copy, which then no longer is the host's (or takes this game to another map
    // alone). Those are the host's console's. What changes the guest's own character (gold, items, skills, hit
    // points) reaches the host with the character and stays allowed, as do the commands that only show something.
    m_debugConsole.setCommandGate(
        [this](const DebugConsole::CommandDefinition &command, const std::vector<std::string> &args)
            -> std::optional<std::string>
        {
            if (m_pCoopSession == nullptr || !(m_pCoopSession->joined() || m_pCoopSession->joining())
                || command.readOnly || (command.readOnlyWith && command.readOnlyWith(args)))
            {
                return std::nullopt;
            }

            static const std::array<std::string_view, 18> WorldCommands = {"goto", "reload", "event", "lua", "qbit",
                "autonote", "ledger", "npc", "arcomage", "mapvar", "global", "destructible", "arena", "projectile",
                "testparty", "hire", "tp", "ruleset"};
            const std::string first = args.empty() ? std::string() : toLowerCopy(args.front());
            const bool world =
                std::find(WorldCommands.begin(), WorldCommands.end(), command.name) != WorldCommands.end();
            // The same commands' forms that only show something have no argument or a showing one.
            const bool shows = args.empty() || first == "list" || first == "show" || first == "get" || first == "dump"
                || first == "count" || first == "sheet" || first == "search" || first == "trace";
            // `actor pets` sends the player's Attack or Move To order through the same path as the keys.
            const bool refused = (world && !shows)
                || (command.name == "actor" && !shows && first != "pets")
                || (command.name == "time" && !args.empty())
                || (command.name == "cinematic" && (first == "play" || first == "load" || first == "skip"))
                || (command.name == "hireling" && (first == "add" || first == "remove"))
                || (command.name == "player" && first == "add");
            return refused
                ? std::optional<std::string>("Only the host's console does that in a co-op game: this game's world"
                                             " is a copy of the host's.")
                : std::nullopt;
        });

    const auto commandResult = [](bool success, const std::string &message)
    {
        return DebugConsole::CommandResult{.success = success, .message = message};
    };

    const auto activeParty = [this]() -> Party *
    {
        if (m_pMapSceneRuntime != nullptr)
        {
            return &m_pMapSceneRuntime->party();
        }

        return m_gameSession.partyState() ? &*m_gameSession.partyState() : nullptr;
    };

    const auto activeEventRuntimeState = [this]() -> EventRuntimeState *
    {
        return m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;
    };

    const auto activeGameplayWorld = [this]() -> IGameplayWorldRuntime *
    {
        if (m_pMapSceneRuntime == nullptr)
        {
            return nullptr;
        }

        if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
        {
            return m_pOutdoorWorldRuntime.get();
        }

        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        return &pIndoorRuntime->worldRuntime();
    };

    const auto activeWorldFx = [this]() -> WorldFxSystem *
    {
        if (m_pMapSceneRuntime == nullptr)
        {
            return nullptr;
        }
        return m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? &m_outdoorGameView.worldFxSystem() : &m_indoorRenderer.worldFxSystem();
    };

    m_debugConsole.registerCommand({
        .name = "help",
        .description = "Show available commands.",
        .usage = "help",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            std::ostringstream out;
            out << "Commands: help, cls, map, loc, event <id>, "
                << "actor count <monster-id> [monster-id...], "
                << "time [advance [days]] | time set HH:MM, sky [...], "
                << "qbit get|set|clear <id> [id...], qbit dump [active|all|filter], "
                << "npc greeting get|reset|set <npc-id> [greeting-id], "
                << "global get|set|clear <name> [value], global dump [filter], "
                << "mapvar get|set|clear <index> [value], mapvar dump, "
                << "award get|set|clear <id>, award dump [active|all|filter], "
                << "arcomage win <house-id|mm8>, "
                << "player add <class-id|class-name> [name], hire <profession-id>, gold get|add|set <amount>, "
                << "food get|add|set <amount>, hp full, item search <text>, item give <id|text> [qty] [potion power], "
                << "tp <x> <y> <z>, config get|set|toggle immortal|unlimited_mana|invisible, "
                << "config get|set|toggle terrain_decorations, "
                << "effect list|stats|rate|spawn|impact-rebind|pause|scrub|replay|stop, "
                << "model list|spawn|play|pause|scrub|visible|markers|nodes|orbit|stop, "
                << "memory, reload map, menu, ruleset [difficulty <id> | banks <mm8> <mm7> <mm6> <mm9>]";
            return commandResult(true, out.str());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "menu",
        .description = "Open the pause menu, as Escape does in play.",
        .usage = "menu",
        .callback = [this, commandResult, activeGameplayWorld](const DebugConsole::CommandContext &)
        {
            if (activeGameplayWorld() == nullptr)
            {
                return commandResult(false, "No game in progress.");
            }
            m_gameSession.gameplayScreenRuntime().openMenuOverlay();
            return commandResult(true, "Pause menu opened.");
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "commands",
        .description = "Show how many player commands of each kind the session has taken.",
        .usage = "commands",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            const PlayerCommands &commands = m_gameSession.playerCommands();
            return commandResult(
                true,
                "player commands: attack " + std::to_string(commands.count(PlayerCommandKind::Attack))
                    + ", cast " + std::to_string(commands.count(PlayerCommandKind::CastSpell))
                    + ", activate " + std::to_string(commands.count(PlayerCommandKind::ActivateWorldHit))
                    + ", use item " + std::to_string(commands.count(PlayerCommandKind::UseHeldItem)));
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "coop",
        .description = "Show or switch the co-op session; add, place, show and check its other players.",
        .usage = "coop [on | off | show | host [port] | join <address> | leave | net | add [dx dy]"
                 " | remove <player> | pose <player> <x> <y> <z>"
                 " | check <player> <hp|max_hp|hurt|xp|skill_points|gold|down|members> <op> <value>"
                 " | damage <player> <amount>"
                 " | chest <player> [show|take|close] | dialog <player> [<choice>|close] | shop [buy <slot>]"
                 " | pouch show|hold|put|loot|take|look|sell|find [item id]"
                 " | rest [<player> yes|no]"
                 " | return <player>"
                 " | vote <player> yes|no | vote force | stepout | stepback | away | sync [player] | refuse_map"
                 " | propose <map file>"
                 " | avatar [member] | rule [skills|cover|pouch on|off] | targets [radius] [most switches]]",
        .callback = [this, activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            IGameplayWorldRuntime *pWorldRuntime = activeGameplayWorld();
            const auto describePlayer = [this, pWorldRuntime](PlayerId player)
            {
                const Party *pParty = m_gameSession.partyOfPlayer(player);
                std::ostringstream out;
                out << "player " << int(player);

                if (pParty == nullptr)
                {
                    out << ": none";
                    return out.str();
                }

                GameplayPlayerBody body = {};

                if (const GameSession::GuestPlayer *pGuest = m_gameSession.guestPlayer(player))
                {
                    body = pGuest->body;
                }
                else if (pWorldRuntime != nullptr)
                {
                    body = {pWorldRuntime->partyX(), pWorldRuntime->partyY(), pWorldRuntime->partyFootZ(), 0.0f};
                }

                out << (player == LocalPlayer ? " (local)" : "") << " at " << int(std::lround(body.x)) << ' '
                    << int(std::lround(body.y)) << ' ' << int(std::lround(body.footZ)) << " hp "
                    << pParty->totalHealth() << '/' << pParty->totalMaxHealth() << " gold " << pParty->gold()
                    << (pParty->hasActableMember() ? "" : " down") << (body.flying ? " flying" : "");
                return out.str();
            };

            if (action.empty() || action == "show")
            {
                std::string text = m_gameSession.coopSession() ? "co-op session: on" : "co-op session: off";

                if (action == "show")
                {
                    if (const std::optional<GameSession::TravelProposal> &proposal = m_gameSession.travelProposal())
                    {
                        text += "\ntravel to " + proposal->move.mapName.value_or(std::string()) + " proposed by player "
                            + std::to_string(int(proposal->proposer)) + ", "
                            + std::to_string(proposal->accepted.size()) + " accepted";
                    }

                    text += "\n" + describePlayer(LocalPlayer);

                    for (const std::unique_ptr<GameSession::GuestPlayer> &pGuest : m_gameSession.guestPlayers())
                    {
                        text += "\n" + describePlayer(pGuest->id);
                    }
                }

                return commandResult(true, text);
            }

            // Sessions between games (game/coop/CoopSession.h): host this game, join another, leave, and what the
            // connection carries.
            // coop host [port] [lobby <address> [name ...]]: hosts the game in progress. With a lobby the session is
            // registered there, listed, and gets a code to join by.
            if (action == "host")
            {
                size_t next = 1;
                int port = int(Coop::DefaultPort);

                if (next < context.args.size() && toLowerCopy(context.args[next]) != "lobby")
                {
                    const std::optional<float> portArgument = parseFloatArgument(context.args[next]);

                    if (!portArgument || *portArgument <= 0.0f || *portArgument > 65535.0f)
                    {
                        return commandResult(false, "Usage: coop host [port] [lobby <address> [name ...]]");
                    }

                    port = int(*portArgument);
                    ++next;
                }

                std::string lobbyAddress;
                std::string name;

                if (next < context.args.size())
                {
                    if (toLowerCopy(context.args[next]) != "lobby" || next + 1 >= context.args.size())
                    {
                        return commandResult(false, "Usage: coop host [port] [lobby <address> [name ...]]");
                    }

                    lobbyAddress = context.args[next + 1];

                    for (size_t index = next + 2; index < context.args.size(); ++index)
                    {
                        name += (name.empty() ? "" : " ") + context.args[index];
                    }
                }

                std::string error;

                if (!m_pCoopSession->host(uint16_t(port), error, name, lobbyAddress))
                {
                    return commandResult(false, error);
                }

                return commandResult(true, "hosting on UDP port " + std::to_string(port)
                    + (lobbyAddress.empty() ? std::string() : ", asking the lobby at " + lobbyAddress));
            }

            // coop find [lobby address]: the games on the local network, and a lobby's sessions. It waits a
            // second for the answers.
            if (action == "find")
            {
                if (context.args.size() > 2)
                {
                    return commandResult(false, "Usage: coop find [lobby address]");
                }

                CoopLobbyBrowser browser;
                std::string error;
                browser.refresh(Coop::DefaultPort, context.args.size() == 2 ? context.args[1] : std::string(), error);

                for (int wait = 0; wait < 20; ++wait)
                {
                    SDL_Delay(50);
                    browser.update();
                }

                std::string text = error.empty() ? std::string() : error + '\n';

                for (const CoopLobbyBrowser::Entry &entry : browser.entries())
                {
                    text += (entry.code.empty() ? "local " + entry.address : "code " + entry.code) + ": " + entry.name
                        + " (" + entry.world + ", " + entry.ruleset + ", " + std::to_string(entry.players) + "/"
                        + std::to_string(entry.maxPlayers) + ")\n";
                }

                if (!browser.lobbyAnswered())
                {
                    text += "the lobby did not answer\n";
                }

                return commandResult(true, text.empty() ? "no games found" : text);
            }

            // coop join code <code> <lobby address> [character]: through a lobby, by a session's code.
            // coop join relay <code> <lobby address>: the same through the lobby's relay only.
            if (action == "join" && context.args.size() == 4 && toLowerCopy(context.args[1]) == "relay")
            {
                std::string error;

                if (!m_pCoopSession->joinByCode(context.args[3], context.args[2], error, true))
                {
                    return commandResult(false, error);
                }

                return commandResult(true, "asking the lobby at " + context.args[3] + " to relay to "
                    + context.args[2]);
            }

            if (action == "join" && context.args.size() >= 4 && toLowerCopy(context.args[1]) == "code")
            {
                std::string error;
                std::optional<CharacterFile> character;
                std::filesystem::path characterPath;

                if (context.args.size() == 5)
                {
                    character = m_pCoopSession->readJoinCharacter(context.args[4], characterPath, error);

                    if (!character)
                    {
                        return commandResult(false, error);
                    }
                }

                if (context.args.size() > 5 || !m_pCoopSession->joinByCode(context.args[3], context.args[2], error))
                {
                    return commandResult(false, error.empty() ? "Usage: coop join code <code> <lobby> [character]"
                                                              : error);
                }

                if (character)
                {
                    m_pCoopSession->setJoinCharacter(std::move(*character), std::move(characterPath));
                }

                return commandResult(true, "asking the lobby at " + context.args[3] + " for " + context.args[2]);
            }

            if (action == "join")
            {
                if (context.args.size() != 2 && context.args.size() != 3)
                {
                    return commandResult(false,
                        "coop join takes the host's address, as host or host:port, and optionally a character file's "
                        "name (coop character)");
                }

                std::string error;
                std::optional<CharacterFile> character;
                std::filesystem::path characterPath;

                if (context.args.size() == 3)
                {
                    character = m_pCoopSession->readJoinCharacter(context.args[2], characterPath, error);

                    if (!character)
                    {
                        return commandResult(false, error);
                    }
                }

                if (!m_pCoopSession->join(context.args[1], error))
                {
                    return commandResult(false, error);
                }

                if (character)
                {
                    const std::string who = character->describe();
                    m_pCoopSession->setJoinCharacter(std::move(*character), std::move(characterPath));
                    return commandResult(true, "joining " + context.args[1] + " as " + who);
                }

                return commandResult(true, "joining " + context.args[1]);
            }

            // coop say <words>: a line of chat. coop ping [x y z]: points the players at a place (where the party
            // stands when none is given). coop chat: the lines said so far, and the places pointed at.
            // coop asksave: a guest's player asks the host to save, as the guest's save key does.
            if (action == "asksave")
            {
                return m_pCoopSession->askHostToSave()
                    ? commandResult(true, "asked the host to save")
                    : commandResult(false, "only a joined guest asks, and not oftener than every ten seconds");
            }

            // coop password host|join [text]: what the next hosting asks of who joins, or the next joining gives.
            if (action == "password" && context.args.size() >= 2)
            {
                const std::string side = toLowerCopy(context.args[1]);
                const std::string password = context.args.size() >= 3 ? context.args[2] : std::string();

                if (side == "host")
                {
                    m_pCoopSession->setHostPassword(password);
                }
                else if (side == "join")
                {
                    m_pCoopSession->setJoinPassword(password);
                }
                else
                {
                    return commandResult(false, "Usage: coop password host|join [text]");
                }

                return commandResult(true, password.empty() ? side + " password: none" : side + " password set");
            }

            // coop avatar [member]: which member of the party stands for this player in the others' games, its body
            // and its face (1 the first); without a number, who does now.
            if (action == "avatar" && context.args.size() <= 2)
            {
                const Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
                const size_t memberCount = pParty != nullptr ? pParty->members().size() : 0;

                if (context.args.size() == 2)
                {
                    const int number = std::atoi(context.args[1].c_str());

                    if (number < 1 || size_t(number) > std::max<size_t>(memberCount, 1))
                    {
                        return commandResult(false, "the party has members 1 to " + std::to_string(memberCount));
                    }

                    setCoopAvatarMember(size_t(number - 1));
                }

                const size_t avatar = m_pCoopSession->ownAvatarMember() < memberCount
                    ? m_pCoopSession->ownAvatarMember() : 0;
                const Character *pMember = pParty != nullptr ? pParty->member(avatar) : nullptr;
                return commandResult(true, "the others see member " + std::to_string(avatar + 1)
                    + (pMember != nullptr ? ": " + pMember->name + " (" + pMember->className + ")" : std::string()));
            }

            // coop rule: what the players share, as this game has it. coop rule <name> on|off, for tests: the host's game
            // turns one off or on for this session.
            if (action == "rule")
            {
                if (context.args.size() != 1)
                {
                    const std::string name = context.args.size() == 3 ? toLowerCopy(context.args[1]) : std::string();
                    const std::string value = context.args.size() == 3 ? toLowerCopy(context.args[2]) : std::string();
                    CoopRules rules = m_gameSession.coopRules();
                    bool *pRule = name == "skills" ? &rules.sharedSkills
                        : name == "cover" ? &rules.coverOthers
                        : name == "pouch" ? &rules.sharedPouch : nullptr;

                    if (pRule == nullptr || (value != "on" && value != "off"))
                    {
                        return commandResult(false, "Usage: coop rule [skills|cover|pouch on|off]");
                    }

                    if (m_gameSession.coopReplica())
                    {
                        return commandResult(false, "the session's rules are the host's to change");
                    }

                    if (!m_gameSession.coopSession())
                    {
                        return commandResult(false, "no session is on");
                    }

                    *pRule = value == "on";
                    m_gameSession.setCoopRules(rules);
                }

                const auto shown = [](const CoopRules &rules)
                {
                    const auto state = [](bool on) { return std::string(on ? "on" : "off"); };
                    return "skills " + state(rules.sharedSkills) + ", cover " + state(rules.coverOthers) + ", pouch "
                        + state(rules.sharedPouch);
                };
                return commandResult(true, "session rules: " + shown(m_gameSession.coopRules()));
            }

            if (action == "say")
            {
                std::string text;

                for (size_t index = 1; index < context.args.size(); ++index)
                {
                    text += (index > 1 ? " " : "") + context.args[index];
                }

                return commandResult(m_pCoopSession->sayChat(text), "said: " + text);
            }

            if (action == "ping")
            {
                const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

                if (pWorldRuntime == nullptr || (context.args.size() != 1 && context.args.size() != 4))
                {
                    return commandResult(false, "Usage: coop ping [x y z]");
                }

                const bool placed = context.args.size() == 4;
                const float x = placed ? std::strtof(context.args[1].c_str(), nullptr) : pWorldRuntime->partyX();
                const float y = placed ? std::strtof(context.args[2].c_str(), nullptr) : pWorldRuntime->partyY();
                const float z = placed ? std::strtof(context.args[3].c_str(), nullptr) : pWorldRuntime->partyFootZ();
                return commandResult(m_pCoopSession->sendPing(x, y, z), "pointed at " + std::to_string(std::lround(x))
                    + " " + std::to_string(std::lround(y)));
            }

            if (action == "chat")
            {
                std::string text;

                for (const CoopSession::ChatLine &line : m_pCoopSession->chatLines())
                {
                    text += line.name + ": " + line.text + '\n';
                }

                for (const CoopSession::Ping &ping : m_pCoopSession->pings())
                {
                    text += ping.name + " points at " + std::to_string(std::lround(ping.x)) + " "
                        + std::to_string(std::lround(ping.y)) + '\n';
                }

                return commandResult(true, text.empty() ? "nothing was said" : text);
            }

            // coop keep <name>: a guest keeps a copy of the host's whole world as a save of its own.
            if (action == "keep")
            {
                std::string error;

                const bool replace = context.args.size() == 3 && toLowerCopy(context.args[2]) == "replace";

                if (context.args.size() != 2 && !replace)
                {
                    return commandResult(false, "Usage: coop keep <name> [replace]");
                }

                if (!m_pCoopSession->keepWorldCopy(context.args[1], replace, error))
                {
                    return commandResult(false, error);
                }

                return commandResult(true, "asked the host for a copy of its world");
            }

            // coop character: lists the character files; `save <name>` copies the game's character into one, which
            // lives on by itself; `write` writes the file of a guest that joined with one, now.
            if (action == "character")
            {
                std::string error;

                if (context.args.size() == 1)
                {
                    std::string text;

                    for (const std::filesystem::path &path : listCharacterFiles())
                    {
                        const std::optional<CharacterFile> file = readCharacterFile(path, error);
                        text += path.stem().string() + ": "
                            + (file ? file->describe() + ", written " + std::to_string(file->revision) + " times"
                                    : error)
                            + '\n';
                    }

                    return commandResult(true, text.empty() ? "no character files in saves/characters" : text);
                }

                if (context.args.size() == 3 && toLowerCopy(context.args[1]) == "save")
                {
                    const Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
                    const std::optional<std::filesystem::path> path = characterFilePath(context.args[2]);

                    if (pParty == nullptr || !path)
                    {
                        return commandResult(false, "coop character save needs a game in progress and a name");
                    }

                    if (m_gameSession.coopReplica())
                    {
                        return commandResult(false, "a guest's character is written with coop character write");
                    }

                    CharacterFile file = makeCharacterFile(pParty->snapshot(), m_gameSession.ruleset(),
                        m_gameDataLoader.contentMods());

                    if (!writeCharacterFile(*path, file, error))
                    {
                        return commandResult(false, error);
                    }

                    return commandResult(true, "wrote " + path->string() + ": " + file.describe());
                }

                if (context.args.size() == 2 && toLowerCopy(context.args[1]) == "write")
                {
                    if (!m_pCoopSession->writeJoinCharacter(error))
                    {
                        return commandResult(false, error);
                    }

                    return commandResult(true, "wrote " + m_pCoopSession->joinCharacterPath()->string());
                }

                return commandResult(false,
                    "Usage: coop character | coop character save <name> | coop character write");
            }

            // coop stepout: a guest leaves for its own game for now, its seat kept by the host. coop stepback: it
            // joins that session again. coop away: who is away (a host's game), or what this game is away from.
            if (action == "stepout" || action == "stepback")
            {
                std::string error;
                const bool done = action == "stepout" ? m_pCoopSession->stepOut(std::nullopt, error)
                    : m_pCoopSession->stepBack(error);
                return done ? commandResult(true, action == "stepout" ? "asked the host to keep the seat"
                                                                       : "joining the session again")
                    : commandResult(false, error);
            }

            // coop propose <map file>: for testing. This game's player proposes the trip to the others, as an exit
            // taken would (the map's own arrival point).
            if (action == "propose" && context.args.size() == 2)
            {
                EventRuntimeState::PendingMapMove move = {};
                move.mapName = context.args[1];

                if (m_pCoopSession->joined())
                {
                    m_pCoopSession->proposeTravel(move);
                    return commandResult(true, "asked the host to propose the trip");
                }

                if (!m_pCoopSession->hosting() || m_gameSession.guestPlayers().empty())
                {
                    return commandResult(false, "a trip is proposed in a session with other players");
                }

                m_gameSession.proposeTravel(std::move(move), LocalPlayer);
                return commandResult(true, "proposed the trip");
            }

            // coop sync [player]: for testing. In a host's game every player is put beside the host, or beside
            // the player named. In a guest's game this guest is put beside the host, where the host's test commands
            // are on ([coop] test_commands, set by tools/coop_local).
            if (action == "sync")
            {
                if (m_pCoopSession->joined())
                {
                    m_pCoopSession->askTestSync();
                    return commandResult(true, "asked the host to bring this player to it");
                }

                std::string message;
                const PlayerId around =
                    context.args.size() >= 2 ? PlayerId(std::atoi(context.args[1].c_str())) : LocalPlayer;
                const bool done = coopSyncPlayers(around, std::nullopt, message);
                return commandResult(done, message);
            }

            // coop refuse_map: for testing. The next map the host sends does not load in this guest's game.
            if (action == "refuse_map")
            {
                if (!m_pCoopSession->joined())
                {
                    return commandResult(false, "only a guest can refuse the host's next map");
                }

                m_pCoopSession->refuseNextMap();
                return commandResult(true, "the host's next map will not load here");
            }

            if (action == "away")
            {
                if (const std::optional<CoopSession::AwayFrom> &away = m_pCoopSession->awayFrom())
                {
                    return commandResult(true, "away from " + away->hostName + "'s game");
                }

                return commandResult(true, std::to_string(m_pCoopSession->awaySeatCount()) + " seat(s) kept");
            }

            if (action == "leave")
            {
                if (!m_pCoopSession->hosting() && !m_pCoopSession->joined() && !m_pCoopSession->joining())
                {
                    return commandResult(false, "no network session to leave");
                }

                m_pCoopSession->leave();
                return commandResult(true, m_pCoopSession->joined()
                    ? "leaving the network session once the host has answered about the shared pouch"
                    : "left the network session");
            }

            if (action == "net")
            {
                return commandResult(true, m_pCoopSession->describe());
            }

            if (action == "on" || action == "off")
            {
                if (context.args.size() != 1)
                {
                    return commandResult(false, "coop takes on or off");
                }

                if (m_gameSession.coopReplica())
                {
                    return commandResult(false, "the session is the host's: coop leave leaves it");
                }

                if (action == "on" && m_gameSession.turnBasedCombatRuntime().active())
                {
                    return commandResult(false, "leave turn-based mode first: a co-op session has none");
                }

                m_gameSession.setCoopSession(action == "on");

                if (m_gameSession.coopSession())
                {
                    m_fastMode = false;
                }

                return commandResult(true, m_gameSession.coopSession() ? "co-op session: on" : "co-op session: off");
            }

            if (action == "add")
            {
                // A second player with a copy of the local party, placed beside it: for scenarios and for looking
                // at a co-op world before anything connects two games.
                Party *pLocalParty = m_gameSession.partyOfPlayer(LocalPlayer);

                if (!m_gameSession.coopSession() || pLocalParty == nullptr || pWorldRuntime == nullptr)
                {
                    return commandResult(false, "coop add needs a co-op session (coop on) and a loaded map");
                }

                if (context.args.size() != 1 && context.args.size() != 3)
                {
                    return commandResult(false, "Usage: coop add [dx dy]");
                }

                const float offsetX = context.args.size() == 3 ? std::strtof(context.args[1].c_str(), nullptr) : 128.0f;
                const float offsetY = context.args.size() == 3 ? std::strtof(context.args[2].c_str(), nullptr) : 0.0f;
                const GameplayPlayerBody body = {
                    pWorldRuntime->partyX() + offsetX, pWorldRuntime->partyY() + offsetY, pWorldRuntime->partyFootZ(),
                    0.0f};
                const PlayerId player = m_gameSession.addGuestPlayer(*pLocalParty, body);
                return commandResult(true, describePlayer(player));
            }

            if (action == "targets" && context.args.size() <= 3)
            {
                // Every living monster hostile to the party, within the radius of the local party when one is given:
                // the player whose party it fights and how often it has turned from one player's party to another's.
                // With a third word the line fails when a monster turned more often than that.
                if (pWorldRuntime == nullptr)
                {
                    return commandResult(false, "no map is loaded");
                }

                const float radius = context.args.size() >= 2 ? std::strtof(context.args[1].c_str(), nullptr) : 0.0f;
                const std::optional<uint32_t> mostSwitches = context.args.size() == 3
                    ? std::optional<uint32_t>(uint32_t(std::max(0, std::atoi(context.args[2].c_str())))) : std::nullopt;
                const MonsterTable *pMonsterTable = pWorldRuntime->monsterTable();
                std::ostringstream out;
                size_t listed = 0;
                bool withinMost = true;

                for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
                {
                    GameplayRuntimeActorState state = {};

                    if (!pWorldRuntime->actorRuntimeState(actorIndex, state) || state.isDead || !state.hostileToParty
                        || (radius > 0.0f && std::hypot(state.preciseX - pWorldRuntime->partyX(),
                            state.preciseY - pWorldRuntime->partyY()) > radius))
                    {
                        continue;
                    }

                    const MonsterTable::MonsterStatsEntry *pStats =
                        pMonsterTable != nullptr ? pMonsterTable->findStatsById(state.monsterId) : nullptr;
                    const GameplayActorPartyTarget target = pWorldRuntime->actorPartyTarget(actorIndex);
                    out << (listed > 0 ? "\n" : "") << "actor " << actorIndex << ' '
                        << (pStats != nullptr ? pStats->name : "?") << " fights player " << int(target.player) << ", "
                        << target.switches << (target.switches == 1 ? " switch" : " switches");
                    withinMost = withinMost && (!mostSwitches || target.switches <= *mostSwitches);
                    ++listed;
                }

                if (listed == 0)
                {
                    return commandResult(false, "no living hostile monster");
                }

                return commandResult(withinMost, out.str());
            }

            const PlayerId player =
                context.args.size() >= 2 ? PlayerId(std::atoi(context.args[1].c_str())) : LocalPlayer;

            if (action == "remove" && context.args.size() == 2)
            {
                return m_gameSession.removeGuestPlayer(player)
                    ? commandResult(true, "player " + context.args[1] + " removed")
                    : commandResult(false, "no such guest player");
            }

            if (action == "pose" && context.args.size() == 5)
            {
                GameSession::GuestPlayer *pGuest = m_gameSession.guestPlayer(player);

                if (pGuest == nullptr)
                {
                    return commandResult(false, "no such guest player");
                }

                pGuest->body.x = std::strtof(context.args[2].c_str(), nullptr);
                pGuest->body.y = std::strtof(context.args[3].c_str(), nullptr);
                pGuest->body.footZ = std::strtof(context.args[4].c_str(), nullptr);
                // Its own game puts it there (without the order, the place it next reports could win).
                ++pGuest->bodyOrderSerial;
                return commandResult(true, describePlayer(player));
            }

            if (action == "check" && context.args.size() == 5)
            {
                const Party *pParty = m_gameSession.partyOfPlayer(player);

                if (pParty == nullptr)
                {
                    return commandResult(false, "no such player");
                }

                const std::string field = toLowerCopy(context.args[2]);
                const std::string &op = context.args[3];
                const long long expected = std::atoll(context.args[4].c_str());
                long long actual = 0;

                if (field == "hp")
                {
                    actual = pParty->totalHealth();
                }
                else if (field == "max_hp")
                {
                    actual = pParty->totalMaxHealth();
                }
                else if (field == "hp_lost")
                {
                    // Since the player's last `coop mark`.
                    const auto mark = std::find_if(m_coopHealthMarks.begin(), m_coopHealthMarks.end(),
                        [player](const std::pair<PlayerId, long long> &known) { return known.first == player; });

                    if (mark == m_coopHealthMarks.end())
                    {
                        return commandResult(false, "no coop mark for that player yet");
                    }

                    actual = mark->second - static_cast<long long>(pParty->totalHealth());
                }
                else if (field == "hurt")
                {
                    actual = pParty->totalHealth() < pParty->totalMaxHealth() ? 1 : 0;
                }
                else if (field == "xp")
                {
                    for (const Character &member : pParty->members())
                    {
                        actual += static_cast<long long>(member.experience);
                    }
                }
                else if (field == "gold")
                {
                    actual = pParty->gold();
                }
                else if (field == "food")
                {
                    actual = pParty->food();
                }
                else if (field == "down")
                {
                    actual = pParty->hasActableMember() ? 0 : 1;
                }
                else if (field == "members")
                {
                    actual = static_cast<long long>(pParty->members().size());
                }
                else if (field == "actions")
                {
                    // What this game's own character has begun in a network session (a swing, a shot, a cast, a
                    // talent), as the other games' bodies of it show; the count starts again after 255.
                    if (player != LocalPlayer || m_pCoopSession == nullptr)
                    {
                        return commandResult(false, "coop check counts actions for player 0, the game's own, only");
                    }

                    actual = static_cast<long long>(m_pCoopSession->ownAction().serial);
                }
                else if (field == "skill_points")
                {
                    for (const Character &member : pParty->members())
                    {
                        actual += static_cast<long long>(member.skillPoints);
                    }
                }
                else if (field == "day")
                {
                    // The calendar is everyone's: the day the game is on, counted from its start.
                    const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
                    actual = pWorldRuntime != nullptr
                        ? static_cast<long long>(pWorldRuntime->gameMinutes() / (24.0f * 60.0f))
                        : 0;
                }
                else if (field == "quest_items")
                {
                    // The world's quest pouch, which every party of the game shares.
                    actual = static_cast<long long>(pParty->campaign().questPouch().size());
                }
                else if (field == "shared_items")
                {
                    // The players' shared pouch, as this game has it.
                    actual = static_cast<long long>(pParty->campaign().sharedPouch().size());
                }
                else if (field == "bag_items")
                {
                    for (const Character &member : pParty->members())
                    {
                        actual += static_cast<long long>(member.inventory.size());
                    }
                }
                else if (field == "pouch_items")
                {
                    // The party's own pouches (the quest pouch is the world's: quest_items).
                    for (const ItemPouch pouch : {ItemPouch::Crafting, ItemPouch::Alchemy, ItemPouch::Loot})
                    {
                        actual += static_cast<long long>(pParty->pouchItems(pouch).size());
                    }
                }
                else if (field == "auras")
                {
                    // The auras the ruleset keeps for the party (MAW).
                    actual = static_cast<long long>(pParty->rulesetState().auraHolders.size());
                }
                else if (field == "followers")
                {
                    // The NPCs following the party (rescued dwarves, Loren Steel, hirelings).
                    actual = static_cast<long long>(pParty->hiredNpcFollowerCount());
                }
                else
                {
                    return commandResult(false,
                        "coop check knows hp, max_hp, hp_lost, hurt, xp, skill_points, actions, gold, food, down, day, "
                        "auras, followers, quest_items, shared_items, bag_items and pouch_items");
                }

                const bool holds = op == "<" ? actual < expected
                    : op == "<=" ? actual <= expected
                    : op == "=" ? actual == expected
                    : op == ">=" ? actual >= expected
                    : op == ">" ? actual > expected
                    : false;
                const std::string text = "player " + context.args[1] + ' ' + field + " is " + std::to_string(actual)
                    + ", checked " + op + ' ' + context.args[4];
                return commandResult(holds, text);
            }

            // Another player's answer to the asking to rest, or what is asked.
            if (action == "rest" && (context.args.size() == 1 || context.args.size() == 3))
            {
                if (context.args.size() == 3)
                {
                    const std::optional<int32_t> playerArgument = parseInt32Argument(context.args[1]);
                    const std::string answer = toLowerCopy(context.args[2]);

                    if (!playerArgument || (answer != "yes" && answer != "no")
                        || !m_gameSession.answerRestProposal(PlayerId(*playerArgument), answer == "yes"))
                    {
                        return commandResult(false, "Usage: coop rest <player> yes|no, while a rest is asked");
                    }
                }

                const std::optional<GameSession::RestProposal> &rest = m_gameSession.restProposal();
                return commandResult(true, rest
                    ? std::string(rest->heal ? "rest" : "wait") + " of " + std::to_string(int(rest->minutes))
                        + " minutes asked by player " + std::to_string(int(rest->proposer)) + ", "
                        + std::to_string(rest->accepted.size()) + " agreed"
                    : "no rest is asked");
            }

            // The stock screen this game's player has open: what it shows, or a slot bought as a click on it buys it
            // (in a guest's game the host does the buying).
            if (action == "shop" && (context.args.size() == 1 || context.args.size() == 3))
            {
                GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
                const GameplayUiController::HouseShopOverlayState &overlay = screenRuntime.houseShopOverlay();
                const HouseEntry *pHouseEntry =
                    overlay.active ? m_gameDataLoader.getHouseTable().get(overlay.houseId) : nullptr;
                const std::optional<HouseStockMode> stockMode =
                    overlay.mode == GameplayUiController::HouseShopMode::BuyStandard
                        ? std::optional(HouseStockMode::ShopStandard)
                    : overlay.mode == GameplayUiController::HouseShopMode::BuySpecial
                        ? std::optional(HouseStockMode::ShopSpecial)
                    : overlay.mode == GameplayUiController::HouseShopMode::BuySpellbooks
                        ? std::optional(HouseStockMode::GuildSpellbooks)
                    : std::nullopt;

                if (pHouseEntry == nullptr || !stockMode)
                {
                    return commandResult(context.args.size() == 1, "no stock screen is open");
                }

                if (context.args.size() == 3)
                {
                    const std::optional<int32_t> slot = parseInt32Argument(context.args[2]);

                    if (toLowerCopy(context.args[1]) != "buy" || !slot || *slot < 0)
                    {
                        return commandResult(false, "Usage: coop shop [buy <slot>]");
                    }

                    if (IPlayerCommandRemote *pRemote = m_gameSession.playerCommands().remote(); pRemote != nullptr)
                    {
                        pRemote->houseStockAction(HouseStockAction::Buy, *stockMode, size_t(*slot));
                    }
                    else
                    {
                        GameplayOverlayInputController::performHouseStockAction(
                            screenRuntime, *pHouseEntry, *stockMode, size_t(*slot), HouseStockAction::Buy);
                    }
                }

                Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
                IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
                size_t filled = 0;
                // The kinds on the shelves (the items' equip stats, in name order): what the shop sells.
                std::set<std::string> kinds;

                for (const InventoryItem &item : HouseServiceRuntime::ensureStock(
                         *pParty, m_gameDataLoader.getItemTable(), m_gameDataLoader.getStandardItemEnchantTable(),
                         m_gameDataLoader.getSpecialItemEnchantTable(), *pHouseEntry,
                         pWorldRuntime != nullptr ? pWorldRuntime->gameMinutes() : 0.0f, *stockMode))
                {
                    filled += item.objectDescriptionId != 0 ? 1 : 0;

                    if (const ItemDefinition *pItem = m_gameDataLoader.getItemTable().get(item.objectDescriptionId))
                    {
                        kinds.insert(pItem->equipStat);
                    }
                }

                std::string kindList;

                for (const std::string &kind : kinds)
                {
                    kindList += (kindList.empty() ? "" : ", ") + kind;
                }

                return commandResult(true, "stock of " + pHouseEntry->name + ": " + std::to_string(filled)
                    + " things, the party has " + std::to_string(pParty->gold()) + " gold, kinds: " + kindList + ".");
            }

            // The dialogue the host keeps open for another player: what it shows, a choice by its place, or closing it.
            if (action == "dialog" && (context.args.size() == 2 || context.args.size() == 3))
            {
                GameSession::GuestPlayer *pGuest = m_gameSession.guestPlayer(player);

                if (pGuest == nullptr)
                {
                    return commandResult(false, "coop dialog takes another player of the session");
                }

                PlayerCommands &commands = m_gameSession.playerCommands();

                if (context.args.size() == 3 && toLowerCopy(context.args[2]) == "close")
                {
                    commands.dialogueClose(player);
                }
                else if (context.args.size() == 3)
                {
                    const std::optional<int32_t> choice = parseInt32Argument(context.args[2]);
                    const EventDialogContent &dialog = pGuest->ui.eventDialog().content;

                    if (!choice || *choice < 0 || size_t(*choice) >= dialog.actions.size())
                    {
                        return commandResult(false, "the dialogue has no such choice");
                    }

                    // A copy: the choice may change the dialogue it is read from.
                    const EventDialogAction chosen = dialog.actions[size_t(*choice)];

                    if (!commands.dialogueAction(player, size_t(*choice), chosen, false))
                    {
                        return commandResult(false, "the choice was refused");
                    }
                }

                const EventDialogContent &dialog = pGuest->ui.eventDialog().content;
                std::string text = "player " + std::to_string(int(player))
                    + (dialog.isActive ? " has a dialogue open: " + dialog.title : " has no dialogue open");

                for (size_t index = 0; dialog.isActive && index < dialog.actions.size(); ++index)
                {
                    text += "\n" + std::to_string(index) + ": " + dialog.actions[index].label;
                }

                return commandResult(true, text);
            }

            // This game's player and the players' shared pouch, as clicks on its tab do: an item of the bags goes into
            // the hand and from there into the pouch, all new loot goes in, an item comes out, things are sold.
            if (action == "pouch" && context.args.size() >= 2)
            {
                static constexpr const char *Usage =
                    "Usage: coop pouch show | hold <item id> | put [item id] | loot | take <item id> | "
                    "look <item id> | sell <item id>|all | find <item id> [unidentified]";
                const std::string pouchAction = toLowerCopy(context.args[1]);
                const uint32_t itemId =
                    context.args.size() >= 3 ? uint32_t(std::atoi(context.args[2].c_str())) : 0;
                Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);

                if (pParty == nullptr || pWorldRuntime == nullptr)
                {
                    return commandResult(false, "no active map");
                }

                // For testing: a thing as if found just now, in this player's new loot pouch.
                if (pouchAction == "find")
                {
                    InventoryItem found;
                    found.objectDescriptionId = itemId;
                    found.identified = context.args.size() != 4;
                    const bool stored = pParty->addToPouch(ItemPouch::Loot, found);
                    return commandResult(stored, stored ? "in the new loot pouch" : "no such item, or no room");
                }

                GameplayUiController::HeldInventoryItemState &held =
                    m_gameSession.gameplayScreenRuntime().heldInventoryItem();

                if ((pouchAction == "hold" || pouchAction == "put") && itemId != 0 && !held.active)
                {
                    InventoryItem lifted;

                    for (size_t index = 0; index < pParty->members().size() && !held.active; ++index)
                    {
                        const std::vector<InventoryItem> &items = pParty->members()[index].inventory;
                        const auto found = std::find_if(items.begin(), items.end(),
                            [itemId](const InventoryItem &item) { return item.objectDescriptionId == itemId; });

                        if (found != items.end()
                            && pParty->takeItemFromMemberInventoryCell(index, found->gridX, found->gridY, lifted))
                        {
                            GameplayHeldItemController::setHeldInventoryItem(held, lifted);
                            pParty->setHeldItemForQueries(lifted);
                        }
                    }

                    if (!held.active)
                    {
                        return commandResult(false, "no such item in the bags");
                    }
                }

                SharedPouch::Request request;

                for (const InventoryItem &item : pParty->campaign().sharedPouch())
                {
                    const bool wanted = item.objectDescriptionId == itemId
                        || (pouchAction == "sell" && context.args.size() == 3 && context.args[2] == "all");

                    const bool wantsOne = pouchAction == "take" || pouchAction == "look";

                    if (wanted && (pouchAction == "sell" || (wantsOne && request.items.empty())))
                    {
                        request.items.push_back(item);
                    }
                }

                if (pouchAction == "put" && held.active)
                {
                    request.items = {held.item};
                }

                request.operation = pouchAction == "take" ? SharedPouch::Operation::Take
                    : pouchAction == "sell"               ? SharedPouch::Operation::Sell
                    : pouchAction == "loot"               ? SharedPouch::Operation::PutNewLoot
                    : pouchAction == "look"               ? SharedPouch::Operation::LookOver
                                                          : SharedPouch::Operation::Put;

                if (pouchAction == "loot" || (!request.items.empty() && pouchAction != "hold"))
                {
                    m_gameSession.playerCommands().sharedPouch(LocalPlayer, request);
                }
                else if (pouchAction != "show" && pouchAction != "hold")
                {
                    return commandResult(false, std::string("nothing to do it with. ") + Usage);
                }

                std::ostringstream out;
                out << "shared pouch " << (pParty->campaign().sharedPouchOpen() ? "open" : "closed") << ", "
                    << pParty->campaign().sharedPouch().size() << " item(s):";

                for (const InventoryItem &item : pParty->campaign().sharedPouch())
                {
                    out << ' ' << item.objectDescriptionId << (item.identified ? "" : "?") << (item.broken ? "!" : "");
                }

                out << "; hand " << (held.active ? int(held.item.objectDescriptionId) : 0);
                return commandResult(true, out.str());
            }

            if (action == "chest" && (context.args.size() == 2 || context.args.size() == 3))
            {
                if (m_gameSession.partyOfPlayer(player) == nullptr)
                {
                    return commandResult(false, "no such player");
                }

                PlayerCommands &commands = m_gameSession.playerCommands();
                const std::string chestAction = context.args.size() == 3 ? toLowerCopy(context.args[2]) : "show";
                std::string taken;

                if (chestAction == "take")
                {
                    taken = ", took " + std::to_string(
                        commands.takeAllFromOpenChest(player, m_gameDataLoader.getItemTable()));
                }
                else if (chestAction == "close")
                {
                    commands.closeOpenChestAndCorpse(player);
                }
                else if (chestAction != "show")
                {
                    return commandResult(false, "Usage: coop chest <player> [show|take|close]");
                }

                const std::optional<GameplayChestViewState> chest = commands.openChest(player);
                return commandResult(
                    true,
                    "player " + std::to_string(player)
                        + (chest ? " has chest " + std::to_string(chest->chestId) + " open, "
                                + std::to_string(chest->items.size()) + " things in it"
                                 : " has no chest open")
                        + taken);
            }

            // Another player's Attack order on an actor as the host takes it from that player's game
            // (ReplicaWorldCalls::petOrder), whatever that game would have refused: whether its pets now attack it.
            if (action == "petattack" && context.args.size() == 3)
            {
                Party *pParty = player != LocalPlayer ? m_gameSession.partyOfPlayer(player) : nullptr;
                const std::optional<int32_t> actorIndex = toLowerCopy(context.args[2]) == "last" && pWorldRuntime
                    ? std::optional<int32_t>(int32_t(pWorldRuntime->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[2]);
                GameplayRuntimeActorState actor = {};

                if (pParty == nullptr || pWorldRuntime == nullptr || !actorIndex || *actorIndex < 0
                    || !pWorldRuntime->actorRuntimeState(size_t(*actorIndex), actor))
                {
                    return commandResult(false, "Usage: coop petattack <another player> <actor index|last>");
                }

                m_gameSession.playerCommands().runReplicaWorldCall(
                    player, ReplicaWorldCalls::petOrder(uint8_t(PetCommand::Attack), actor.actorId, 0.0f));
                const bool sent = pParty->petAttackActorId() == actor.actorId;
                return commandResult(sent, "the host " + std::string(sent ? "sent" : "refused to send") + " player "
                    + context.args[1] + "'s pets at actor " + std::to_string(*actorIndex));
            }

            if (action == "mark" && context.args.size() == 2)
            {
                const Party *pParty = m_gameSession.partyOfPlayer(player);

                if (pParty == nullptr)
                {
                    return commandResult(false, "no such player");
                }

                std::erase_if(m_coopHealthMarks,
                    [player](const std::pair<PlayerId, long long> &known) { return known.first == player; });
                m_coopHealthMarks.emplace_back(player, static_cast<long long>(pParty->totalHealth()));
                return commandResult(true, "player " + context.args[1] + " marked at "
                    + std::to_string(pParty->totalHealth()) + " hit points");
            }

            if (action == "damage" && context.args.size() == 3)
            {
                Party *pParty = m_gameSession.partyOfPlayer(player);

                if (pParty == nullptr)
                {
                    return commandResult(false, "no such player");
                }

                pParty->applyDamageToAllLivingMembers(std::atoi(context.args[2].c_str()), std::string());
                return commandResult(true, describePlayer(player));
            }

            if (action == "return" && context.args.size() == 2)
            {
                // In a guest's game the host returns the player, as its Use key asks.
                if (IPlayerCommandRemote *pRemote = m_gameSession.playerCommands().remote();
                    pRemote != nullptr && player == LocalPlayer)
                {
                    pRemote->returnDowned();
                    return commandResult(true, "asked the host to return this player");
                }

                std::string message;
                const bool returned = returnDownedPlayer(player, message);
                return commandResult(returned, message);
            }

            if (action == "vote" && context.args.size() == 2 && toLowerCopy(context.args[1]) == "force")
            {
                return m_gameSession.forceTravelProposal()
                    ? commandResult(true, "travel forced")
                    : commandResult(false, "no travel proposal is old enough to force");
            }

            if (action == "vote" && context.args.size() == 3)
            {
                const std::string answer = toLowerCopy(context.args[2]);

                if (answer != "yes" && answer != "no")
                {
                    return commandResult(false, "coop vote takes yes or no");
                }

                return m_gameSession.answerTravelProposal(player, answer == "yes")
                    ? commandResult(true, "player " + context.args[1] + " voted " + answer)
                    : commandResult(false, "no travel proposal waits for that player");
            }

            return commandResult(false, "Usage: coop [on | off | show | add [dx dy] | remove <player>"
                                        " | pose <player> <x> <y> <z> | check <player> <field> <op> <value>"
                                        " | damage <player> <amount> | chest <player> [show|take|close]"
                                        " | petattack <player> <actor> | return <player> | vote <player> yes|no"
                                        " | vote force]");
        }});

    m_debugConsole.registerCommand({
        .name = "ruleset",
        .description = "Show the game's ruleset; change its difficulty or MAW's level banks; make it a solo run.",
        .usage = "ruleset [difficulty <id> | doomfall <ids|reset> | solo | banks <mm8> <mm7> <mm6> <mm9>"
                 " | maplevels <file.tsv> [banked]"
                 " | aura <member 1-6> <spell id> | counter <member 1-6> <amount>]",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            const RulesetSelection &selection = m_gameSession.ruleset();
            const RulesetDefinition &definition = m_gameDataLoader.activeRuleset();
            MawRules *pMawRules = m_gameSession.mawRules();
            const auto describe = [&]()
            {
                std::string text = describeRulesetSelection(selection, definition.name);
                if (selection.isStandard())
                {
                    text = text.empty() ? definition.name : definition.name + " · " + text;
                }
                if (pMawRules != nullptr)
                {
                    const MawGameState &state = pMawRules->state();
                    text += ", banked levels " + std::to_string(int(state.continentLevels[0])) + "/"
                        + std::to_string(int(state.continentLevels[1])) + "/"
                        + std::to_string(int(state.continentLevels[2])) + "/"
                        + std::to_string(int(state.continentLevels[3])) + "/"
                        + std::to_string(int(state.continentLevels[4]));
                }
                return text;
            };
            if (context.args.empty())
            {
                return commandResult(true, describe());
            }
            if (toLowerCopy(context.args[0]) == "doomfall")
            {
                if (context.args.size() == 1)
                {
                    const auto ids = [](const DoomfallOptions &options)
                    {
                        return options.active() ? options.optionIds() : std::string(" default");
                    };
                    return commandResult(true, "This map:" + ids(m_gameSession.mapDoomfall())
                        + " | New and refilled maps:" + ids(selection.options.doomfall));
                }
                RulesetOptions options = selection.options;
                const std::string ids = toLowerCopy(context.args[1]);
                if (context.args.size() != 2 || ids.empty() || ids.back() == ':')
                {
                    return commandResult(false, "Usage: ruleset doomfall df_hard:density_light:bosses_rare | reset");
                }
                std::istringstream input(ids);
                for (std::string id; std::getline(input, id, ':');)
                {
                    if (id == "reset")
                    {
                        options.doomfall = {};
                    }
                    else if (id == "scaled_rewards")
                    {
                        options.doomfall.densityRewards = true;
                    }
                    else if ((!id.starts_with("df_") && !id.starts_with("density_")
                                 && !id.starts_with("bosses_") && id != "full_rewards")
                        || !applyRulesetOptionIds(id, options))
                    {
                        return commandResult(false, "Unknown Doomfall option: " + id);
                    }
                }
                std::string error;
                if (!applyRulesetOptions(options, error))
                {
                    return commandResult(false, error);
                }
                return commandResult(true, describe() + " (new and refilled maps)");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "difficulty")
            {
                RulesetOptions options = selection.options;
                const std::optional<RulesetDifficulty> difficulty =
                    parseRulesetDifficulty(toLowerCopy(context.args[1]));
                if (selection.isStandard() || !difficulty)
                {
                    return commandResult(false, "Usage: ruleset difficulty <id> (in a game with a ruleset)");
                }
                if (options.difficultyLocked() && *difficulty != options.difficulty)
                {
                    return commandResult(false, "This game's difficulty is locked.");
                }
                options.difficulty = *difficulty;
                if (!definition.offers(options))
                {
                    return commandResult(false, "The ruleset does not offer that difficulty.");
                }
                m_gameSession.setRulesetOptions(options);
                return commandResult(true, describe());
            }
            // As the Settings' Solo run row: a party of one becomes a solo run for good.
            if (context.args.size() == 1 && toLowerCopy(context.args[0]) == "solo")
            {
                RulesetOptions options = selection.options;
                options.soloRun = true;
                std::string error;
                if (selection.isStandard() || !applyRulesetOptions(options, error))
                {
                    return commandResult(false,
                        error.empty() ? "Usage: ruleset solo (in a game with a ruleset)" : error);
                }
                return commandResult(true, describe());
            }
            // Xeen's bank is optional (0 when left out).
            if ((context.args.size() == 5 || context.args.size() == 6) && toLowerCopy(context.args[0]) == "banks"
                && pMawRules != nullptr)
            {
                MawGameState state = pMawRules->state();
                state.continentLevels[4] = 0;
                for (size_t continent = 0; continent + 1 < context.args.size(); ++continent)
                {
                    const std::optional<float> level = parseFloatArgument(context.args[continent + 1]);
                    if (!level || *level < 0)
                    {
                        return commandResult(false, "Usage: ruleset banks <mm8> <mm7> <mm6> <mm9> [xeen]");
                    }
                    state.continentLevels[continent] = *level;
                }
                pMawRules->setState(state);
                return commandResult(true, describe() + " (monsters spawned from now on and on map load)");
            }
            if ((context.args.size() == 2 || context.args.size() == 3) && toLowerCopy(context.args[0]) == "maplevels"
                && pMawRules != nullptr)
            {
                // MAW's map table with every installed world's maps and their levels under each progression, for
                // the balance review (tools/maw/mm9_balance.py --levels).
                const std::optional<float> banked =
                    context.args.size() == 3 ? parseFloatArgument(context.args[2]) : std::optional<float>(50.0f);
                createOutputFolder(context.args[1]);
                std::ofstream output(context.args[1]);
                if (!banked || !output)
                {
                    return commandResult(false, "Usage: ruleset maplevels <file.tsv> [levels banked elsewhere, 50]");
                }
                const std::vector<MawRules::MapLevelRow> rows =
                    pMawRules->mapLevelTable(m_gameDataLoader.getMonsterTable(), *banked);
                output << "continent\tmap\tname\tlow\tmid\thigh\thorizontal_starter\tmadness_level\tfree\tfree_banked"
                          "\thorizontal\tmadness\n";
                for (const MawRules::MapLevelRow &row : rows)
                {
                    output << row.continentId << '\t' << row.fileName << '\t' << row.name << '\t' << row.band[0] << '\t'
                           << row.band[1] << '\t' << row.band[2] << '\t' << (row.horizontalStarter ? 1 : 0) << '\t'
                           << row.madnessLevel << '\t' << row.freeLevel << '\t' << row.freeBankedLevel << '\t'
                           << row.horizontalLevel << '\t' << row.madnessMapLevel << '\n';
                }
                return commandResult(true, std::to_string(rows.size()) + " maps written to " + context.args[1]);
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "mapmonsters" && pMawRules != nullptr)
            {
                // Every listed map's native families as this game makes them (its options and banks), for the
                // balance review's comparisons (tools/maw/mm9_balance.py --levels).
                createOutputFolder(context.args[1]);
                std::ofstream output(context.args[1]);
                if (!output)
                {
                    return commandResult(false, "Usage: ruleset mapmonsters <file.tsv>");
                }
                const std::vector<MawRules::MapMonsterRow> rows =
                    pMawRules->mapMonsterTable(m_gameDataLoader.getMonsterTable(), activeParty());
                output << "continent\tmap\tfamily\ttier\tmonster_id\tname\tlevel\thp\tarmor_class\tattack_damage\n";
                for (const MawRules::MapMonsterRow &row : rows)
                {
                    output << row.continentId << '\t' << row.fileName << '\t' << row.family << '\t' << int(row.tier)
                           << '\t' << row.monsterId << '\t' << row.name << '\t' << row.level << '\t' << row.maxHp
                           << '\t' << row.armorClass << '\t' << row.attackDamage << '\n';
                }
                return commandResult(true, std::to_string(rows.size()) + " monsters written to " + context.args[1]);
            }
            if ((context.args.size() == 2 || context.args.size() == 3) && toLowerCopy(context.args[0]) == "mod"
                && pMawRules != nullptr)
            {
                // A content mod's item or new map under MAW: where its MAW data comes from (explicit or derived,
                // GameDataLoader::contentModMawReport) and what it makes, an item at an item power (level / 5).
                const std::string key = toLowerCopy(context.args[1]);
                const std::optional<int32_t> itemId = parseInt32Argument(key);
                const std::map<std::string, std::string> &report = m_gameDataLoader.contentModMawReport();
                const auto origin = report.find(itemId ? "item:" + std::to_string(*itemId) : "map:" + key);
                const std::string originText = origin != report.end() ? origin->second : "MAW: not a mod's";
                if (!itemId)
                {
                    const std::array<double, 3> band = pMawRules->mapLevels().band(key);
                    std::ostringstream text;
                    text << originText << "; band " << band[0] << '/' << band[1] << '/' << band[2];
                    return commandResult(true, text.str());
                }
                const ItemDefinition *pItem = m_gameDataLoader.getItemTable().get(uint32_t(std::max(0, *itemId)));
                const std::optional<int32_t> power =
                    context.args.size() == 3 ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(0);
                if (pItem == nullptr || !power || *power < 0)
                {
                    return commandResult(false, "Usage: ruleset mod <item id> [item power] | <map file>");
                }
                ItemRulesetFields fields;
                fields.itemPower = uint16_t(std::min(*power, 2000));
                std::string stats;
                const int level = *power * 5;
                if (const std::optional<MawWeaponDamage> damage =
                        pMawRules->itemRules().weaponDamage(*pItem, fields, level))
                {
                    stats = "; damage " + std::to_string(damage->minimum) + "-" + std::to_string(damage->maximum);
                }
                if (const std::optional<int> armour = pMawRules->itemRules().armorClass(*pItem, fields, level))
                {
                    stats += "; armour " + std::to_string(*armour);
                }
                return commandResult(true, originText + stats);
            }
            if (context.args.size() == 3 && toLowerCopy(context.args[0]) == "aura")
            {
                // Toggles a buff aura as casting it would (no mana), so a MAW tester can hold one at once.
                Party *pParty = activeParty();
                const std::optional<int32_t> member = parseInt32Argument(context.args[1]);
                const std::optional<int32_t> spellId = parseInt32Argument(context.args[2]);
                if (pParty == nullptr || !member || *member < 1 || size_t(*member) > pParty->members().size()
                    || !spellId || *spellId <= 0)
                {
                    return commandResult(false, "Usage: ruleset aura <member 1-6> <spell id>");
                }
                const std::optional<AuraCastResult> result =
                    pParty->rules().spells.castAura(*pParty, size_t(*member - 1), uint32_t(*spellId));
                if (!result)
                {
                    return commandResult(false, "That spell is not an aura in this ruleset.");
                }
                return commandResult(*result != AuraCastResult::NotEnoughMana,
                    *result == AuraCastResult::Held ? "Aura held."
                        : *result == AuraCastResult::Released ? "Aura released." : "Not enough mana for the aura.");
            }
            if (context.args.size() == 3 && toLowerCopy(context.args[0]) == "counter" && pMawRules != nullptr)
            {
                // Sets an Assassin's combo points (0-5, halves allowed) or an Elementalist's stacks, as for the
                // portrait gems; the stacks then wait 30 seconds before they fade (the next cast sets its own window).
                Party *pParty = activeParty();
                const std::optional<int32_t> member = parseInt32Argument(context.args[1]);
                const std::optional<float> amount = parseFloatArgument(context.args[2]);
                if (pParty == nullptr || !member || *member < 1 || size_t(*member) > pParty->members().size()
                    || !amount || *amount < 0)
                {
                    return commandResult(false, "Usage: ruleset counter <member 1-6> <amount>");
                }
                MawClassRuntime &runtime = pMawRules->classRuntime(pParty->members()[size_t(*member - 1)]);
                runtime.comboPoints = std::min(5.0, std::floor(double(*amount) * 2) / 2);
                runtime.elementalStacks = int(*amount);
                runtime.elementalIdleSeconds = 0;
                runtime.elementalDecaySeconds = 0;
                runtime.elementalLastDelayTicks = std::max(runtime.elementalLastDelayTicks, 30 * 128 / 4);
                return commandResult(true, "Counter set.");
            }
            return commandResult(false,
                "Usage: ruleset [difficulty <id> | banks <mm8> <mm7> <mm6> <mm9> | maplevels <file.tsv> [banked]"
                " | aura <member 1-6> <spell id>"
                " | counter <member 1-6> <amount>]");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {})});

    m_debugConsole.registerCommand({
        .name = "savegame",
        .description = "Writes a named save (saves/<name>.oysav) at once, without the save screen or its preview.",
        .usage = "savegame <name>",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() != 1)
            {
                return commandResult(false, "Usage: savegame <name>");
            }
            const std::filesystem::path path = std::filesystem::path("saves") / (context.args[0] + ".oysav");
            const bool saved = quickSaveToPath(path, context.args[0]);
            return commandResult(saved, saved ? "Saved " + path.string() : "Not saved (see the status bar)");
        }});

    // The mod registry for `mods registry ...` (ModRegistryConsole.h), made at its first use.
    const std::shared_ptr<std::unique_ptr<ModRegistryConsole>> pRegistryConsole =
        std::make_shared<std::unique_ptr<ModRegistryConsole>>();
    m_debugConsole.registerCommand({
        .name = "mods",
        .description = "List the named mods (mods/<id>/mod.yml) or switch one on or off in mods/enabled.yml; a switch "
            "takes effect at the next start. mods registry ... reads the mod registry.",
        .usage = "mods [list] | mods enable <id> | mods disable <id> | mods install <folder or zip> | mods archive | "
            "mods restore <save> [download] | mods registry check | list | install <id> [version] | fixture <folder> "
            "<key>",
        .callback = [this, commandResult, pRegistryConsole](const DebugConsole::CommandContext &context)
        {
            const std::filesystem::path modsRoot = m_pAssetFileSystem != nullptr
                ? m_pAssetFileSystem->installedContentOptions().modsRoot
                : std::filesystem::path();

            if (modsRoot.empty())
            {
                return commandResult(false, "This run has no mods folder (a tool run without one).");
            }

            if (*pRegistryConsole == nullptr)
            {
                *pRegistryConsole = std::make_unique<ModRegistryConsole>(modsRoot, "saves",
                    [this](const std::string &worldId)
                    { return isWorldPackageMounted(*m_pAssetFileSystem, worldId); });
            }

            // While a game is played, no folder of a mod this start mounted is replaced from here: its maps, scripts
            // and tables are read again as the party travels, and its saves record what this start mounted. The title
            // menu's Mods page and Load screen replace it, and the menu asks for the restart before the next game.
            const auto onInPlay = [this](const std::string &id)
            {
                const NamedModEntry *pEntry = m_namedModCatalog.find(id);
                return m_gameSession.playthroughStatistics().active() && pEntry != nullptr
                    && pEntry->state == NamedModState::On;
            };
            const auto inPlayRefusal = [](const std::string &what, const std::string &id)
            {
                return what + ": " + id + " is on in the game being played. Save, go to the main menu and do it "
                    "there; the change loads at the next start.";
            };

            if (context.args.size() >= 3 && context.args[0] == "registry" && context.args[1] == "install"
                && onInPlay(context.args[2]))
            {
                return commandResult(false, inPlayRefusal("Not installed", context.args[2]));
            }

            if (!context.args.empty() && context.args[0] == "registry")
            {
                std::string output;
                const bool done = (*pRegistryConsole)->run(
                    std::vector<std::string>(context.args.begin() + 1, context.args.end()), output);
                return commandResult(done, output);
            }

            // The releases kept for older saves (ContentModArchive.h), installs that keep them, and a save's restore.
            if (context.args.size() == 2 && context.args[0] == "install")
            {
                ContentModInstallResult result;
                std::string id;
                std::string version;
                std::string error;

                if (!readContentModPackageIdentity(context.args[1], id, version, error))
                {
                    return commandResult(false, "Not installed: " + error);
                }

                if (onInPlay(id))
                {
                    return commandResult(false, inPlayRefusal("Not installed", id));
                }

                // The question the Mods page asks before an install, said here: what it replaces, the saves made with
                // the installed version (kept for them in the archive) and the state the mod is in afterwards.
                const ContentModReplacement replacement = contentModReplacement(modsRoot, "saves", id);
                const ModInstallQuestion question = modInstallQuestion(contentModName(id), replacement.installedVersion,
                    version, replacement.listed, replacement.affectedSaves, {});

                if (!installContentMod(context.args[1], modsRoot, result, error, ContentModPublishStop::None,
                        contentModArchiveHooks("saves")))
                {
                    return commandResult(false, "Not installed: " + error);
                }

                return commandResult(true,
                    (question.ask ? question.body + "\n" : std::string()) + modRegistryInstalledLine(result));
            }

            if (context.args.size() == 1 && context.args[0] == "archive")
            {
                std::string text =
                    "Releases kept for older saves in " + (modsRoot / ContentModArchiveFolder).generic_string() + ":";

                for (const ContentModArchivedRelease &release : listContentModArchive(modsRoot))
                {
                    text += "\n  " + release.id + " " + release.version + " (" + release.fingerprintPrefix + ")";
                }

                return commandResult(true, text);
            }

            if ((context.args.size() == 2 || context.args.size() == 3) && context.args[0] == "restore")
            {
                const std::filesystem::path path = std::filesystem::path("saves") / (context.args[1] + ".oysav");
                std::string error;
                const auto save = loadGameSaveSummaryFromPath(path, error);
                ContentModRestorePlan plan;

                if (!save || !planContentModRestore(modsRoot, save->contentMods, plan, error))
                {
                    return commandResult(false, "Not restored: " + error);
                }

                if (save->playthrough)
                {
                    plan.playthroughId = save->playthrough->id;
                }
                for (const ContentModRestoreStep &step : plan.steps)
                {
                    if (step.source != ContentModRestoreSource::Installed && onInPlay(step.mod.id))
                    {
                        return commandResult(false, inPlayRefusal("Not restored", step.mod.id));
                    }
                }

                std::string text = "Restored the mods of " + path.generic_string() + ":";

                for (const ContentModRestoreStep &step : plan.steps)
                {
                    const char *pSource = step.source == ContentModRestoreSource::Installed ? "installed"
                        : step.source == ContentModRestoreSource::Previous                  ? "previous"
                        : step.source == ContentModRestoreSource::Archive                   ? "archive"
                                                                                            : "registry";
                    text += "\n  " + step.mod.id + " " + step.mod.version + " from " + pSource;
                }

                for (const std::string &id : plan.turnedOff)
                {
                    text += "\n  " + id + " turned off";
                }

                // The registry only when asked: `mods restore <save> download` (the fixture's after `mods registry
                // fixture`).
                const bool download = context.args.size() == 3 && context.args[2] == "download";

                if (plan.needsRegistry() && !download)
                {
                    return commandResult(false, "Not restored: a release is kept nowhere here; add download to fetch "
                        "it from the mod registry");
                }

                if (!restoreContentMods(modsRoot, "saves", plan,
                        plan.needsRegistry() ? &(*pRegistryConsole)->client() : nullptr, error))
                {
                    return commandResult(false, "Not restored: " + error);
                }

                return commandResult(true, text + "\nThey load at the next start.");
            }

            if (context.args.size() == 2 && (context.args[0] == "enable" || context.args[0] == "disable"))
            {
                const bool enable = context.args[0] == "enable";
                std::string error;

                if (!setNamedModEnabled(modsRoot, context.args[1], enable, error))
                {
                    return commandResult(false, error);
                }

                // Mounts and tables are made once, at the start: a new game or a load keeps this start's mods.
                return commandResult(true, context.args[1] + (enable ? " is on" : " is off") + " in "
                    + (modsRoot / EnabledModListFileName).generic_string() + " from the next start of the game; "
                    "until then the mods of this start stay mounted, also for a new game or a load.");
            }

            if (!context.args.empty() && !(context.args.size() == 1 && context.args[0] == "list"))
            {
                return commandResult(false, "Usage: mods [list] | mods enable <id> | mods disable <id>");
            }

            // The list as the next start will read it, beside this start's states.
            const NamedModCatalog next = readNamedModCatalog(modsRoot);
            const auto listedNext = [&next](const std::string &id)
            {
                return std::find(next.enabledIds.begin(), next.enabledIds.end(), id) != next.enabledIds.end();
            };
            std::string text = "Named mods in " + modsRoot.generic_string() + " (on: mounted at this start, in "
                "this order):";

            for (const std::string &id : m_namedModCatalog.mountOrder)
            {
                const NamedModEntry *pEntry = m_namedModCatalog.find(id);
                text += "\n  " + id + " " + pEntry->manifest->version + ": on (" + pEntry->manifest->name + ")";
                text += listedNext(id) ? "" : "; off from the next start";
            }

            // Content mods (mod.yml format 2): added to the game's records, never mounted over its files.
            for (const std::vector<std::string> *pOrder :
                {&m_namedModCatalog.contentOrder, &m_namedModCatalog.translationOrder})
            {
                for (const std::string &id : *pOrder)
                {
                    const ContentModManifest &manifest = *m_namedModCatalog.find(id)->contentManifest;
                    text += "\n  " + id + " " + manifest.versionText + ": on, content mod (" + manifest.name;
                    text += manifest.isTranslationAddOn() ? ", translation of " + manifest.translationFor : "";

                    for (const ContentModRequirement &requirement : manifest.requirements)
                    {
                        text += ", requires " + requirement.id + " " + requirement.minimumVersion.text();
                    }

                    text += ")";
                    text += listedNext(id) ? "" : "; off from the next start";
                }
            }

            for (const NamedModEntry &entry : next.mods)
            {
                const NamedModEntry *pNow = m_namedModCatalog.find(entry.id);
                const NamedModState state = pNow != nullptr ? pNow->state : NamedModState::Off;

                if (state == NamedModState::On)
                {
                    continue;
                }

                text += "\n  " + entry.id + ": ";
                text += state == NamedModState::Refused ? "refused, " + pNow->reason
                    : state == NamedModState::Waiting ? "waiting, " + pNow->reason
                    : std::string("off");
                text += listedNext(entry.id) ? "; listed for the next start" : "";
            }

            if (!m_namedModCatalog.contentSelectionProblem.empty())
            {
                text += "\n  No content mod is on: " + m_namedModCatalog.contentSelectionProblem;
            }

            for (const std::string &id : m_namedModCatalog.missingIds)
            {
                text += "\n  " + id + ": listed in " + EnabledModListFileName + " but not installed";
            }

            if (!next.enabledListError.empty())
            {
                text += "\n  " + std::string(EnabledModListFileName) + " is ignored: " + next.enabledListError;
            }

            if (m_namedModCatalog.mountOrder.empty() && next.mods.empty())
            {
                text += "\n  none installed";
            }

            return commandResult(true, text);
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "testparty",
        .description = "MAW test parties: a new MAW game, or this one's party, at a stage of the game.",
        .usage = "testparty [list] | testparty <stage> [party] [+kit ...] [difficulty progression mode ...]"
                 " | testparty apply <stage> [party] [+kit ...] | testparty kit <kit ...>",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            MawTestPartyCatalog catalog;
            std::string error;

            if (!loadMawTestPartyCatalog(catalog, error))
            {
                return commandResult(false, error);
            }

            const std::string action = context.args.empty() ? std::string("list") : toLowerCopy(context.args[0]);

            if (action == "list")
            {
                return commandResult(true, catalog.listing());
            }

            if (action == "kit" || action == "apply")
            {
                Party *pParty = activeParty();
                MawRules *pMawRules = m_gameSession.mawRules();

                if (pParty == nullptr || pMawRules == nullptr)
                {
                    return commandResult(false, "testparty " + action + " needs a MAW game in progress.");
                }

                const std::vector<std::string> args(context.args.begin() + 1, context.args.end());
                const uint32_t seed = uint32_t(m_gameSession.randomRootSeed() ^ SDL_GetTicks());
                std::string result;

                if (action == "kit")
                {
                    for (const std::string &kitId : args)
                    {
                        const MawTestPartyKit *pKit = catalog.kit(kitId);

                        if (pKit == nullptr)
                        {
                            return commandResult(false, "Unknown kit: " + kitId);
                        }

                        result += (result.empty() ? "" : "; ")
                            + addMawTestPartyKit(*pParty, *pMawRules, m_gameDataLoader, *pKit, seed);
                    }
                }
                else
                {
                    MawTestPartyRequest request;

                    if (!parseMawTestPartyRequest(args, catalog, request, error))
                    {
                        return commandResult(false, error);
                    }

                    result = applyMawTestParty(*pParty, *pMawRules, m_gameDataLoader, catalog, request, seed);
                }

                synchronizeSessionFromRuntime();
                return commandResult(true, result);
            }

            MawTestPartyRequest request;

            if (!parseMawTestPartyRequest(context.args, catalog, request, error))
            {
                return commandResult(false, error);
            }

            m_pendingTestParty = context.args;
            return commandResult(true, "Starting a MAW game: " + request.pParty->title + " at " + request.pStage->title);
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"list"})});

    m_debugConsole.registerCommand({
        .name = "model",
        .description = "Inspect and control shared glTF model instances.",
        .usage = "model list|spawn <path> <x> <y> <z> [scale] [yaw-radians]|play|pause|scrub|visible|"
            "markers|nodes|orbit|stop",
        .callback = [this, activeWorldFx, commandResult](const DebugConsole::CommandContext &context)
        {
            WorldFxSystem *pWorldFx = activeWorldFx();
            if (pWorldFx == nullptr || m_pAssetFileSystem == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }
            Engine::ModelInstanceSystem &models = pWorldFx->models();
            m_debugModelHandles.erase(
                std::remove_if(
                    m_debugModelHandles.begin(),
                    m_debugModelHandles.end(),
                    [&](Engine::ModelInstanceHandle handle)
                    {
                        return !models.contains(handle);
                    }),
                m_debugModelHandles.end());

            if (context.args.empty() || toLowerCopy(context.args[0]) == "list")
            {
                std::ostringstream out;
                out << "Debug model instances: " << m_debugModelHandles.size();
                for (size_t index = 0; index < m_debugModelHandles.size(); ++index)
                {
                    const Engine::ModelInstanceHandle handle = m_debugModelHandles[index];
                    const Engine::ModelAsset *pAsset = models.asset(handle);
                    out << "\n  " << index << " " << (pAsset != nullptr ? pAsset->sourcePath : "<missing>")
                        << " time=" << models.playbackTime(handle)
                        << " visible=" << (models.isVisible(handle) ? "yes" : "no")
                        << " playing=" << (models.isPlaying(handle) ? "yes" : "no");
                    if (pAsset != nullptr)
                    {
                        out << " clips=";
                        for (const Engine::ModelAnimationClip &clip : pAsset->clips)
                        {
                            out << clip.name << '(' << clip.durationSeconds << "s) ";
                        }
                    }
                }
                return commandResult(true, out.str());
            }

            const std::string action = toLowerCopy(context.args[0]);
            if (action == "spawn")
            {
                if (context.args.size() < 5 || context.args.size() > 7)
                {
                    return commandResult(
                        false,
                        "Usage: model spawn <path> <x> <y> <z> [scale] [yaw-radians]");
                }
                const std::optional<float> x = parseFloatArgument(context.args[2]);
                const std::optional<float> y = parseFloatArgument(context.args[3]);
                const std::optional<float> z = parseFloatArgument(context.args[4]);
                const std::optional<float> scale = context.args.size() >= 6
                    ? parseFloatArgument(context.args[5]) : std::optional<float>(1.0f);
                const std::optional<float> yaw = context.args.size() >= 7
                    ? parseFloatArgument(context.args[6]) : std::optional<float>(0.0f);
                if (!x || !y || !z || !scale || !yaw || *scale <= 0.0f)
                {
                    return commandResult(false, "Invalid model transform.");
                }
                const Engine::ModelLoadResult loaded =
                    pWorldFx->modelAssets().load(*m_pAssetFileSystem, context.args[1]);
                if (!loaded)
                {
                    return commandResult(false, "Model load failed: " + loaded.error);
                }
                const Engine::ModelTransform transform =
                    Engine::gltfModelPlacement({*x, *y, *z}, *yaw, *scale);
                const Engine::ModelInstanceHandle handle = models.create(loaded.asset, transform);
                if (!models.contains(handle))
                {
                    return commandResult(false, "Model instance creation failed.");
                }
                m_debugModelHandles.push_back(handle);
                std::ostringstream out;
                out << "Spawned debug model " << m_debugModelHandles.size() - 1;
                for (const std::string &warning : loaded.warnings)
                {
                    out << "\nWarning: " << warning;
                }
                return commandResult(true, out.str());
            }
            if (action == "stop" && context.args.size() == 2 && toLowerCopy(context.args[1]) == "all")
            {
                for (const Engine::ModelInstanceHandle handle : m_debugModelHandles)
                {
                    models.destroy(handle);
                }
                m_debugModelHandles.clear();
                return commandResult(true, "Removed all debug models.");
            }
            if (context.args.size() < 2)
            {
                return commandResult(false, "Model instance index is required.");
            }
            const std::optional<int32_t> parsedIndex = parseInt32Argument(context.args[1]);
            if (!parsedIndex || *parsedIndex < 0 || static_cast<size_t>(*parsedIndex) >= m_debugModelHandles.size())
            {
                return commandResult(false, "Invalid model instance index.");
            }
            const Engine::ModelInstanceHandle handle = m_debugModelHandles[static_cast<size_t>(*parsedIndex)];
            if (action == "play" && context.args.size() >= 3 && context.args.size() <= 4)
            {
                const Engine::ModelPlaybackMode mode = context.args.size() == 4 &&
                    toLowerCopy(context.args[3]) == "once"
                    ? Engine::ModelPlaybackMode::Once : Engine::ModelPlaybackMode::Loop;
                const bool success = models.play(handle, context.args[2], mode);
                return commandResult(success, success ? "Model clip playing." : "Unknown model clip.");
            }
            if (action == "pause")
            {
                const bool paused = context.args.size() < 3 || toLowerCopy(context.args[2]) != "off";
                return commandResult(models.pause(handle, paused), paused ? "Model paused." : "Model resumed.");
            }
            if (action == "scrub" && context.args.size() == 3)
            {
                const std::optional<float> time = parseFloatArgument(context.args[2]);
                const bool success = time && models.setTime(handle, *time);
                return commandResult(success, success ? "Model scrubbed." : "Invalid model time.");
            }
            if (action == "visible")
            {
                const bool visible = context.args.size() < 3 || toLowerCopy(context.args[2]) != "off";
                return commandResult(
                    models.setVisible(handle, visible),
                    visible ? "Model visible." : "Model hidden.");
            }
            if (action == "markers")
            {
                const bool visible = context.args.size() < 3 || toLowerCopy(context.args[2]) != "off";
                return commandResult(
                    models.setNodeMarkersVisible(handle, visible),
                    visible ? "Model node markers visible." : "Model node markers hidden.");
            }
            if (action == "nodes")
            {
                const Engine::ModelAsset *pAsset = models.asset(handle);
                if (pAsset == nullptr)
                {
                    return commandResult(false, "Model asset is unavailable.");
                }
                const std::string filter = context.args.size() >= 3 ? toLowerCopy(context.args[2]) : "";
                std::ostringstream out;
                out << "Nodes: " << pAsset->nodes.size();
                for (size_t nodeIndex = 0; nodeIndex < pAsset->nodes.size(); ++nodeIndex)
                {
                    const Engine::ModelNode &node = pAsset->nodes[nodeIndex];
                    if (!filter.empty() && toLowerCopy(node.name).find(filter) == std::string::npos)
                    {
                        continue;
                    }
                    const Engine::ModelMatrix *pMatrix = models.nodeMatrix(handle, static_cast<uint32_t>(nodeIndex));
                    out << "\n  " << nodeIndex << " " << node.name << " parent=" << node.parentIndex;
                    if (pMatrix != nullptr)
                    {
                        out << " position=" << (*pMatrix)[12] << ',' << (*pMatrix)[13] << ',' << (*pMatrix)[14];
                    }
                }
                return commandResult(true, out.str());
            }
            if (action == "orbit")
            {
                if (context.args.size() != 5)
                {
                    return commandResult(
                        false,
                        "Usage: model orbit <index> <azimuth-radians> <elevation-radians> <distance>");
                }
                const std::optional<float> azimuth = parseFloatArgument(context.args[2]);
                const std::optional<float> elevation = parseFloatArgument(context.args[3]);
                const std::optional<float> distance = parseFloatArgument(context.args[4]);
                const Engine::ModelBounds *pBounds = models.bounds(handle);
                if (!azimuth || !elevation || !distance || *distance <= 0.0f || pBounds == nullptr || !pBounds->valid)
                {
                    return commandResult(false, "Invalid orbit or model bounds.");
                }

                const std::array<float, 3> target = {
                    (pBounds->min[0] + pBounds->max[0]) * 0.5f,
                    (pBounds->min[1] + pBounds->max[1]) * 0.5f,
                    (pBounds->min[2] + pBounds->max[2]) * 0.5f,
                };
                const float horizontalDistance = std::cos(*elevation) * *distance;
                const std::array<float, 3> eye = {
                    target[0] + std::cos(*azimuth) * horizontalDistance,
                    target[1] + std::sin(*azimuth) * horizontalDistance,
                    target[2] + std::sin(*elevation) * *distance,
                };
                const float targetDeltaX = target[0] - eye[0];
                const float targetDeltaY = target[1] - eye[1];
                const float targetDeltaZ = target[2] - eye[2];
                const float yaw = std::atan2(targetDeltaY, targetDeltaX);
                const float pitch = std::atan2(
                    targetDeltaZ,
                    std::sqrt(targetDeltaX * targetDeltaX + targetDeltaY * targetDeltaY));

                if (m_pMapSceneRuntime == nullptr)
                {
                    return commandResult(false, "No active map runtime.");
                }
                if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
                {
                    const WorldPartyMovementDefinition &partyMovement = m_activeWorldManifest.partyMovement;
                    const float eyeHeight = partyMovement.declared
                        ? partyMovement.eyeHeight : DefaultOutdoorPartyEyeHeight;
                    OutdoorPartyRuntime::Snapshot snapshot = m_pOutdoorPartyRuntime->snapshot();
                    snapshot.movementState = {};
                    snapshot.movementState.x = eye[0];
                    snapshot.movementState.y = eye[1];
                    snapshot.movementState.footZ = eye[2] - eyeHeight;
                    snapshot.movementState.fallStartZ = snapshot.movementState.footZ;
                    snapshot.movementState.airborne = true;
                    m_pOutdoorPartyRuntime->restoreSnapshot(snapshot);
                    m_outdoorGameView.syncCameraToParty();
                    m_outdoorGameView.setCameraAngles(yaw, pitch);
                }
                else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
                {
                    IndoorSceneRuntime *pIndoorRuntime =
                        static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
                    pIndoorRuntime->partyRuntime().teleportEyePosition(eye[0], eye[1], eye[2]);
                    m_indoorRenderer.setCameraPosition(eye[0], eye[1], eye[2]);
                    m_indoorRenderer.setCameraAngles(yaw, pitch);
                }
                synchronizeSessionFromRuntime();
                return commandResult(true, "Camera orbit pose applied.");
            }
            if (action == "stop")
            {
                const bool success = models.destroy(handle);
                m_debugModelHandles.erase(m_debugModelHandles.begin() + *parsedIndex);
                return commandResult(success, "Model removed.");
            }
            return commandResult(false, "Unknown model action.");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"list"})});

    m_debugConsole.registerCommand({
        .name = "effect",
        .description = "Inspect and control shared named effects.",
        .usage = "effect list|stats|rate [30|60|120]|spawn <id> <x> <y> <z> [scale] [yaw-radians]|"
            "impact-rebind [recipe [effect-id|off]]|pause|scrub|replay|stop",
        .callback = [this, activeWorldFx, commandResult](const DebugConsole::CommandContext &context)
        {
            WorldFxSystem *pWorldFx = activeWorldFx();
            if (pWorldFx == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }
            m_debugEffectHandles.erase(
                std::remove_if(
                    m_debugEffectHandles.begin(),
                    m_debugEffectHandles.end(),
                    [&](EffectHandle handle)
                    {
                        return !pWorldFx->namedEffects().contains(handle);
                    }),
                m_debugEffectHandles.end());
            if (context.args.empty() || toLowerCopy(context.args[0]) == "list")
            {
                std::ostringstream out;
                out << "Definitions:";
                for (const std::string &id : pWorldFx->namedEffectLibrary().ids())
                {
                    out << ' ' << id;
                }
                out << "\nDebug instances: " << m_debugEffectHandles.size();
                for (size_t index = 0; index < m_debugEffectHandles.size(); ++index)
                {
                    out << "\n  " << index << " time="
                        << pWorldFx->namedEffects().elapsedSeconds(m_debugEffectHandles[index]);
                }
                return commandResult(true, out.str());
            }

            const std::string action = toLowerCopy(context.args[0]);
            if (action == "stats")
            {
                const EffectRenderer::Diagnostics &diagnostics =
                    m_pMapSceneRuntime->kind() == SceneKind::Outdoor
                    ? m_outdoorGameView.effectRenderDiagnostics()
                    : m_indoorRenderer.effectRenderDiagnostics();
                std::ostringstream out;
                out << "effects=" << pWorldFx->namedEffects().size()
                    << " particles=" << diagnostics.sourceParticles
                    << " fixed_sprites=" << diagnostics.sourceFixedSprites
                    << " models=" << pWorldFx->models().size()
                    << " visible_quads=" << diagnostics.visibleQuads
                    << " draw_calls=" << diagnostics.drawCalls
                    << " texture_switches=" << diagnostics.textureSwitches
                    << " textures=" << diagnostics.loadedTextures
                    << " texture_bytes_est=" << diagnostics.estimatedTextureBytes
                    << " transient_bytes_est=" << pWorldFx->namedEffects().estimatedTransientBytes()
                    << " world_quad_area=" << diagnostics.worldQuadArea;
                return commandResult(true, out.str());
            }
            if (action == "rate")
            {
                if (context.args.size() == 1)
                {
                    return commandResult(
                        true,
                        "Effect reference update rate: "
                            + std::to_string(pWorldFx->namedEffects().referenceUpdateRate()) + " Hz");
                }
                const std::optional<int32_t> rate = parseInt32Argument(context.args[1]);
                const bool success = rate && *rate > 0
                    && pWorldFx->namedEffects().setReferenceUpdateRate(static_cast<uint32_t>(*rate));
                return commandResult(success, success ? "Effect reference update rate changed."
                    : "Effect rate must be 30, 60, or 120 Hz.");
            }
            if (action == "spawn")
            {
                if (context.args.size() < 5 || context.args.size() > 7)
                {
                    return commandResult(false, "Usage: effect spawn <id> <x> <y> <z> [scale] [yaw-radians]");
                }
                const std::optional<float> x = parseFloatArgument(context.args[2]);
                const std::optional<float> y = parseFloatArgument(context.args[3]);
                const std::optional<float> z = parseFloatArgument(context.args[4]);
                const std::optional<float> scale = context.args.size() >= 6
                    ? parseFloatArgument(context.args[5]) : std::optional<float>(1.0f);
                const std::optional<float> yaw = context.args.size() >= 7
                    ? parseFloatArgument(context.args[6]) : std::optional<float>(0.0f);
                if (!x || !y || !z || !scale || !yaw || *scale <= 0.0f)
                {
                    return commandResult(false, "Invalid effect transform.");
                }
                EffectSpawnParams params;
                params.position = {*x, *y, *z};
                params.rotation = {0.0f, 0.0f, std::sin(*yaw * 0.5f), std::cos(*yaw * 0.5f)};
                params.scale = *scale;
                const EffectHandle handle = pWorldFx->namedEffects().spawn(context.args[1], params);
                if (!pWorldFx->namedEffects().contains(handle))
                {
                    return commandResult(false, "Unknown effect id or invalid spawn parameters.");
                }
                m_debugEffectHandles.push_back(handle);
                return commandResult(
                    true,
                    "Spawned debug effect " + std::to_string(m_debugEffectHandles.size() - 1));
            }
            if (action == "impact-rebind")
            {
                if (context.args.size() == 1)
                {
                    std::ostringstream out;
                    out << "Impact effect rebinds:";
                    bool foundRebind = false;
                    const int32_t lastRecipe = static_cast<int32_t>(FxRecipes::ProjectileRecipe::GenericLineTrail);
                    for (int32_t recipeValue = 1; recipeValue <= lastRecipe; ++recipeValue)
                    {
                        const FxRecipes::ProjectileRecipe recipe =
                            static_cast<FxRecipes::ProjectileRecipe>(recipeValue);
                        const std::string *pEffectId = pWorldFx->projectileImpactEffectRebind(recipe);
                        if (pEffectId != nullptr)
                        {
                            out << '\n' << "  " << FxRecipes::projectileRecipeName(recipe) << " -> " << *pEffectId;
                            foundRebind = true;
                        }
                    }
                    if (!foundRebind)
                    {
                        out << " none";
                    }
                    return commandResult(true, out.str());
                }
                if (context.args.size() < 2 || context.args.size() > 3)
                {
                    return commandResult(
                        false,
                        "Usage: effect impact-rebind [recipe [effect-id|off]]");
                }

                const std::optional<FxRecipes::ProjectileRecipe> recipe =
                    FxRecipes::projectileRecipeFromName(context.args[1]);
                if (!recipe || *recipe == FxRecipes::ProjectileRecipe::None)
                {
                    return commandResult(false, "Unknown projectile recipe.");
                }

                const std::string recipeName(FxRecipes::projectileRecipeName(*recipe));
                if (context.args.size() == 2)
                {
                    const std::string *pEffectId = pWorldFx->projectileImpactEffectRebind(*recipe);
                    return commandResult(
                        true,
                        pEffectId != nullptr
                            ? recipeName + " impact is rebound to " + *pEffectId + "."
                            : recipeName + " impact uses its default presentation.");
                }

                const std::string requestedEffect = context.args[2];
                const std::string normalizedEffect = toLowerCopy(requestedEffect);
                if (normalizedEffect == "off" || normalizedEffect == "clear" || normalizedEffect == "default")
                {
                    pWorldFx->clearProjectileImpactEffectRebind(*recipe);
                    return commandResult(true, "Restored the default " + recipeName + " impact presentation.");
                }
                if (!pWorldFx->setProjectileImpactEffectRebind(*recipe, requestedEffect))
                {
                    return commandResult(false, "Unknown named effect id: " + requestedEffect);
                }
                return commandResult(
                    true,
                    "Rebound " + recipeName + " impact to " + requestedEffect + " for this map runtime.");
            }
            if (action == "stop" && context.args.size() == 2 && toLowerCopy(context.args[1]) == "all")
            {
                for (EffectHandle handle : m_debugEffectHandles)
                {
                    pWorldFx->namedEffects().stop(handle, EffectStopMode::Immediate);
                }
                m_debugEffectHandles.clear();
                return commandResult(true, "Stopped all debug effects.");
            }
            if (context.args.size() < 2)
            {
                return commandResult(false, "Effect instance index is required.");
            }
            const std::optional<int32_t> parsedIndex = parseInt32Argument(context.args[1]);
            if (!parsedIndex || *parsedIndex < 0 || static_cast<size_t>(*parsedIndex) >= m_debugEffectHandles.size())
            {
                return commandResult(false, "Invalid effect instance index.");
            }
            const EffectHandle handle = m_debugEffectHandles[static_cast<size_t>(*parsedIndex)];
            if (action == "pause")
            {
                const bool paused = context.args.size() < 3 || toLowerCopy(context.args[2]) != "off";
                return commandResult(
                    pWorldFx->namedEffects().pause(handle, paused),
                    paused ? "Effect paused." : "Effect resumed.");
            }
            if (action == "scrub" && context.args.size() == 3)
            {
                const std::optional<float> time = parseFloatArgument(context.args[2]);
                const bool success = time && pWorldFx->namedEffects().seek(handle, *time);
                return commandResult(success, success ? "Effect scrubbed." : "Invalid effect time.");
            }
            if (action == "replay")
            {
                return commandResult(
                    pWorldFx->namedEffects().restart(handle),
                    "Effect replayed.");
            }
            if (action == "stop")
            {
                const bool success = pWorldFx->namedEffects().stop(handle, EffectStopMode::Immediate);
                m_debugEffectHandles.erase(m_debugEffectHandles.begin() + *parsedIndex);
                return commandResult(success, "Effect stopped.");
            }
            return commandResult(false, "Unknown effect action.");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"list", "stats"})});

    m_debugConsole.registerCommand({
        .name = "projectile",
        .description = "Fire a spell or an actor's attack at a point, or cast a party spell, for reviewing spell "
            "visuals.",
        .usage = "projectile spell <spell-id> <from> <to> [skill] [mastery 1-4]"
            " | projectile actor <index|last> <attack1|attack2|spell1|spell2> <to|at_party>"
            " | projectile cast <spell-id> [actor-index|nearest] [skill] [mastery 1-4]"
            " | projectile aim <spell-id> [skill] [mastery 1-4]"
            " (points: <x y z> | party | ahead <distance>)",
        .callback = [this, activeGameplayWorld, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            IGameplayWorldRuntime *pWorld = activeGameplayWorld();
            if (pWorld == nullptr)
            {
                return commandResult(false, "No active map.");
            }
            // A point is "x y z", "party" (just in front of the party's eyes) or "ahead <distance>" (in front of the
            // party, aimed a little below its feet so a shot lands on the ground there). pointWidth gives the number of
            // arguments each form takes.
            const auto pointWidth = [&](size_t first) -> size_t
            {
                const std::string word = first < context.args.size() ? toLowerCopy(context.args[first]) : "";
                return word == "party" || word == "at_party" ? 1 : word == "ahead" ? 2 : 3;
            };
            const auto parsePoint = [&](size_t first) -> std::optional<GameplayWorldPoint>
            {
                const std::string word = first < context.args.size() ? toLowerCopy(context.args[first]) : "";
                const float yaw = pWorld->gameplayCameraYawRadians();
                if (word == "party")
                {
                    // Far enough out that a wide projectile does not strike the party itself.
                    constexpr float EyeHeight = 110.0f;
                    constexpr float StepOut = 200.0f;
                    return GameplayWorldPoint{pWorld->partyX() + std::cos(yaw) * StepOut,
                        pWorld->partyY() + std::sin(yaw) * StepOut, pWorld->partyFootZ() + EyeHeight};
                }
                if (word == "ahead")
                {
                    const std::optional<float> distance =
                        first + 1 < context.args.size() ? parseFloatArgument(context.args[first + 1]) : std::nullopt;
                    if (!distance || !std::isfinite(*distance) || *distance <= 0.0f)
                    {
                        return std::nullopt;
                    }
                    return GameplayWorldPoint{pWorld->partyX() + std::cos(yaw) * *distance,
                        pWorld->partyY() + std::sin(yaw) * *distance, pWorld->partyFootZ() - *distance * 0.15f};
                }
                if (first + 2 >= context.args.size())
                {
                    return std::nullopt;
                }
                const std::optional<float> x = parseFloatArgument(context.args[first]);
                const std::optional<float> y = parseFloatArgument(context.args[first + 1]);
                const std::optional<float> z = parseFloatArgument(context.args[first + 2]);
                if (!x || !y || !z || !std::isfinite(*x) || !std::isfinite(*y) || !std::isfinite(*z))
                {
                    return std::nullopt;
                }
                return GameplayWorldPoint{*x, *y, *z};
            };
            const std::string mode = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            if (mode == "spell" && context.args.size() >= 4)
            {
                // An event-sourced cast (as traps cast), so it strikes whatever lies in its path, party included.
                const std::optional<int32_t> spellId = parseInt32Argument(context.args[1]);
                const size_t targetIndex = 2 + pointWidth(2);
                const size_t skillIndex = targetIndex + pointWidth(targetIndex);
                const std::optional<GameplayWorldPoint> source = parsePoint(2);
                const std::optional<GameplayWorldPoint> target = parsePoint(targetIndex);
                const std::optional<int32_t> skill = context.args.size() > skillIndex
                    ? parseInt32Argument(context.args[skillIndex]) : std::optional<int32_t>(10);
                const std::optional<int32_t> mastery = context.args.size() > skillIndex + 1
                    ? parseInt32Argument(context.args[skillIndex + 1]) : std::optional<int32_t>(3);
                if (context.args.size() > skillIndex + 2)
                {
                    return commandResult(false, "Too many arguments.");
                }
                if (!spellId || *spellId <= 0 || !source || !target || !skill || *skill < 1 || !mastery
                    || *mastery < 1 || *mastery > 4)
                {
                    return commandResult(false, "Invalid spell id, points, skill or mastery.");
                }
                const bool cast = pWorld->castEventSpell(
                    uint32_t(*spellId),
                    uint32_t(*skill),
                    uint32_t(*mastery),
                    int32_t(std::lround(source->x)),
                    int32_t(std::lround(source->y)),
                    int32_t(std::lround(source->z)),
                    int32_t(std::lround(target->x)),
                    int32_t(std::lround(target->y)),
                    int32_t(std::lround(target->z)));
                return commandResult(cast, cast ? "Spell cast." : "Spell cast failed.");
            }
            if (mode == "actor" && context.args.size() >= 4 && context.args.size() == 3 + pointWidth(3))
            {
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> index = last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const std::string abilityName = toLowerCopy(context.args[2]);
                // at_party: the shot an AI would fire at the party (a true_aim monster's homes onto it).
                const bool atParty = toLowerCopy(context.args[3]) == "at_party";
                const std::optional<GameplayWorldPoint> target =
                    atParty ? std::optional<GameplayWorldPoint>(GameplayWorldPoint{}) : parsePoint(3);
                std::optional<GameplayActorAttackAbility> ability;
                if (abilityName == "attack1")
                {
                    ability = GameplayActorAttackAbility::Attack1;
                }
                else if (abilityName == "attack2")
                {
                    ability = GameplayActorAttackAbility::Attack2;
                }
                else if (abilityName == "spell1")
                {
                    ability = GameplayActorAttackAbility::Spell1;
                }
                else if (abilityName == "spell2")
                {
                    ability = GameplayActorAttackAbility::Spell2;
                }
                if (!index || *index < 0 || size_t(*index) >= pWorld->mapActorCount() || !ability || !target)
                {
                    return commandResult(false, "Invalid actor index, ability or target.");
                }
                const bool fired = atParty
                    ? pWorld->debugFireActorProjectileAtParty(size_t(*index), *ability, 1)
                    : pWorld->debugFireActorProjectile(size_t(*index), *ability, *target);
                return commandResult(fired, fired ? "Projectile fired." : "The actor has no such projectile.");
            }
            if (mode == "cast" && context.args.size() >= 2 && context.args.size() <= 5)
            {
                // The first party member casts as a wand would: fixed power, no mana, recovery or mastery gate.
                Party *pParty = activeParty();
                const std::optional<int32_t> spellId = parseInt32Argument(context.args[1]);
                const std::string targetWord = context.args.size() > 2 ? toLowerCopy(context.args[2]) : "nearest";
                const std::optional<int32_t> skill = context.args.size() > 3
                    ? parseInt32Argument(context.args[3]) : std::optional<int32_t>(10);
                const std::optional<int32_t> mastery = context.args.size() > 4
                    ? parseInt32Argument(context.args[4]) : std::optional<int32_t>(4);
                if (pParty == nullptr || pParty->members().empty())
                {
                    return commandResult(false, "No active party.");
                }
                if (!spellId || *spellId <= 0 || !skill || *skill < 1 || !mastery || *mastery < 1 || *mastery > 4)
                {
                    return commandResult(false, "Invalid spell id, skill or mastery.");
                }
                std::optional<size_t> actorIndex;
                GameplayRuntimeActorState actorState = {};
                if (targetWord == "nearest")
                {
                    float nearestDistance = std::numeric_limits<float>::max();
                    for (size_t index = 0; index < pWorld->mapActorCount(); ++index)
                    {
                        GameplayRuntimeActorState candidate = {};
                        if (!pWorld->actorRuntimeState(index, candidate) || candidate.isDead || candidate.currentHp <= 0)
                        {
                            continue;
                        }
                        const float distance = std::hypot(
                            candidate.preciseX - pWorld->partyX(),
                            candidate.preciseY - pWorld->partyY());
                        if (distance < nearestDistance)
                        {
                            nearestDistance = distance;
                            actorIndex = index;
                        }
                    }
                }
                else
                {
                    const std::optional<int32_t> index = parseInt32Argument(context.args[2]);
                    if (!index || *index < 0 || size_t(*index) >= pWorld->mapActorCount())
                    {
                        return commandResult(false, "Invalid actor index.");
                    }
                    actorIndex = size_t(*index);
                }
                PartySpellCastRequest request = {};
                request.casterMemberIndex = 0;
                request.spellId = uint32_t(*spellId);
                request.quickCast = true;
                request.skillLevelOverride = uint32_t(*skill);
                request.skillMasteryOverride = static_cast<SkillMastery>(*mastery);
                request.bypassRequiredMastery = true;
                request.bypassGameplayCasterValidation = true;
                request.spendMana = false;
                request.applyRecovery = false;
                // Spells on a party member (Heal) target the caster.
                request.targetCharacterIndex = 0;
                // Spells on the creatures in sight (Souldrinker, Prismatic Light) select them from this view.
                request.hasViewTransform = true;
                request.viewX = pWorld->partyX();
                request.viewY = pWorld->partyY();
                request.viewZ = pWorld->partyEyeZ();
                request.viewYawRadians = pWorld->gameplayCameraYawRadians();
                request.viewPitchRadians = pWorld->gameplayCameraPitchRadians();
                request.viewAspectRatio = 16.0f / 9.0f;
                request.viewVerticalFovDegrees = pWorld->gameplayViewVerticalFovDegrees();
                // Only ground-targeted spells take a point; with one, area spells would centre on it instead of the
                // party.
                const std::optional<PartySpellDescriptor> descriptor = PartySpellSystem::describeSpell(request.spellId);
                const bool groundPoint =
                    descriptor && descriptor->targetKind == PartySpellCastTargetKind::GroundPoint;
                if (actorIndex && pWorld->actorRuntimeState(*actorIndex, actorState))
                {
                    request.targetActorIndex = actorIndex;
                    request.hasTargetPoint = groundPoint;
                    request.targetX = actorState.preciseX;
                    request.targetY = actorState.preciseY;
                    request.targetZ = actorState.preciseZ + static_cast<float>(actorState.height) * 0.5f;
                }
                const PartySpellCastResult result = PartySpellSystem::castSpell(
                    *pParty,
                    *pWorld,
                    m_gameDataLoader.getSpellTable(),
                    request);
                if (!result.succeeded())
                {
                    return commandResult(false, "Spell cast failed: " + result.statusText);
                }
                pWorld->applyPendingSpellCastWorldEffects(result);
                return commandResult(true, "Spell cast.");
            }
            if (mode == "aim" && context.args.size() >= 2 && context.args.size() <= 4)
            {
                // The first member readies a spell laid on the ground as the spellbook does (Meteor Shower, Starburst,
                // Arcane Cage, Warding Rune) with a wand's power: its marker waits on the floor under the pointer.
                const std::optional<int32_t> spellId = parseInt32Argument(context.args[1]);
                const std::optional<int32_t> skill = context.args.size() > 2
                    ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(10);
                const std::optional<int32_t> mastery = context.args.size() > 3
                    ? parseInt32Argument(context.args[3]) : std::optional<int32_t>(4);
                const SpellEntry *pSpell = spellId && *spellId > 0
                    ? m_gameDataLoader.getSpellTable().findById(*spellId) : nullptr;
                if (pSpell == nullptr || !GameplaySpellService::usesGroundTargetMarker(uint32_t(*spellId)) || !skill
                    || *skill < 1 || !mastery || *mastery < 1 || *mastery > 4)
                {
                    return commandResult(false, "Not a ground-aimed spell, or an invalid skill or mastery.");
                }
                PartySpellCastRequest request = {};
                request.casterMemberIndex = 0;
                request.spellId = uint32_t(*spellId);
                request.skillLevelOverride = uint32_t(*skill);
                request.skillMasteryOverride = static_cast<SkillMastery>(*mastery);
                request.bypassRequiredMastery = true;
                request.spendMana = false;
                request.applyRecovery = false;
                m_gameSession.gameplaySpellService().armPendingTargetSelection(m_gameSession.gameplayScreenRuntime(),
                    request, PartySpellCastTargetKind::GroundPoint, pSpell->name);
                return commandResult(true, "Aiming " + pSpell->name + ".");
            }
            return commandResult(
                false,
                "Usage: projectile spell <spell-id> <from> <to> [skill] [mastery 1-4]"
                " | projectile actor <index|last> <attack1|attack2|spell1|spell2> <to>"
                " | projectile cast <spell-id> [actor-index|nearest] [skill] [mastery 1-4]"
                " | projectile aim <spell-id> [skill] [mastery 1-4]"
                " (points: <x y z> | party | ahead <distance>)");
        },
    });

    m_debugConsole.registerCommand({
        .name = "combatlog",
        .description = "Open or close the docked combat log (while it is shown: the combat_log setting).",
        .usage = "combatlog [expand]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            GameplayScreenRuntime &runtime = m_gameSession.gameplayScreenRuntime();
            GameplayCombatLogPanel &panel = runtime.combatLogPanel();

            // expand: opens (or closes) the newest line's damage stages, as a click on it does.
            if (!context.args.empty() && toLowerCopy(context.args[0]) == "expand")
            {
                if (runtime.combatLog().entries().empty())
                {
                    return commandResult(false, "The combat log is empty.");
                }

                panel.toggleEntry(runtime.combatLog().entries().back().id);
                return commandResult(true, "Toggled the newest line's stages.");
            }

            panel.toggle();
            return commandResult(true, panel.open() ? "Combat log open." : "Combat log closed.");
        },
        .readOnly = true});
    m_debugConsole.registerCommand({
        .name = "menuring",
        .description = "Open or close the touch screen's menu ring (its button shows on touch screens only).",
        .usage = "menuring [open|close]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            GameplayScreenRuntime &runtime = m_gameSession.gameplayScreenRuntime();

            if (!context.args.empty() && toLowerCopy(context.args[0]) == "close")
            {
                GameplayMenuRing::close(runtime);
                return commandResult(true, "Menu ring closed.");
            }

            GameplayMenuRing::open(runtime);
            return commandResult(true, "Menu ring open.");
        },
        .readOnly = true});
    m_debugConsole.registerCommand({
        .name = "pethud",
        .description = "The Summoner's pet HUD: its orders' style for this run (not saved), or its orders' ring.",
        .usage = "pethud style compass|grid|hidden | pethud ring [close]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            GameplayScreenRuntime &runtime = m_gameSession.gameplayScreenRuntime();
            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);

            const std::optional<PetHud::BarStyle> style = action == "style" && context.args.size() == 2
                ? PetHud::parseBarStyle(toLowerCopy(context.args[1]))
                : std::nullopt;

            if (style)
            {
                m_settings.petBarStyle = *style;
                m_outdoorGameView.setSettingsSnapshot(m_settings);
                m_indoorGameView.setSettingsSnapshot(m_settings);
                return commandResult(true, "pet_bar_style=" + std::string(PetHud::barStyleName(*style)));
            }

            if (action == "ring")
            {
                if (context.args.size() == 2 && toLowerCopy(context.args[1]) == "close")
                {
                    GameplayMenuRing::close(runtime);
                    return commandResult(true, "Pet ring closed.");
                }

                GameplayMenuRing::openPetOrders(runtime);
                return commandResult(true, "Pet ring open.");
            }

            return commandResult(false, "Usage: pethud style compass|grid|hidden | pethud ring [close]");
        },
        .readOnly = true});
    m_debugConsole.registerCommand({
        .name = "hireling",
        .description = "Add, remove, talk to or set up an MM9 hireling by its RUDE id (the MM9 world's hirelings.txt).",
        .usage = "hireling list | hireling add|remove|active|talk <rude-id> | hireling hp <rude-id> <percent>"
            " | hireling recovery <rude-id> <seconds> | hireling buff <rude-id> [minutes]"
            " | hireling condition <rude-id> <name|clear>"
            " | hireling formation [open|cancel|accept|show|move <combatant> <cell>]",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();
            const Mm9HirelingTable &table = m_gameSession.data().mm9HirelingTable();

            if (pParty == nullptr)
            {
                return commandResult(false, "No party.");
            }

            const std::string action = context.args.empty() ? "list" : toLowerCopy(context.args[0]);

            if (action == "list")
            {
                std::string text = table.entries().empty() ? "No hireling table (MM9 world only)." : "With the party:";

                for (const Mm9PartyHireling &hireling : pParty->hirelings())
                {
                    text += " " + std::to_string(hireling.rudeId) + " " + hireling.character.name + " ("
                        + std::to_string(hireling.character.health) + " HP);";
                }

                text += " Table:";

                for (const Mm9Hireling &row : table.entries())
                {
                    text += " " + std::to_string(row.rudeId) + " " + row.name + ";";
                }

                return commandResult(true, text);
            }

            // The formation builder (phase 10): open it, cancel or accept it, list the cells, or move a combatant (a
            // member, then the hirelings, from 0) to an empty cell of the open builder (else of the party).
            if (action == "formation")
            {
                GameplayScreenRuntime &runtime = m_gameSession.gameplayScreenRuntime();
                const std::string step = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : "open";

                if (step == "open")
                {
                    GameplayFormationBuilder::open(runtime);
                    return commandResult(GameplayFormationBuilder::isOpen(runtime),
                        GameplayFormationBuilder::isOpen(runtime) ? "Formation builder open."
                                                                  : "No formations in this world.");
                }

                if (step == "cancel")
                {
                    GameplayFormationBuilder::close(runtime);
                    return commandResult(true, "Formation builder closed.");
                }

                if (step == "accept")
                {
                    const bool applied = GameplayFormationBuilder::accept(runtime);
                    return commandResult(applied,
                        applied ? "Formation applied." : "Refused: the front line must be covered.");
                }

                const Mm9FormationBuilderState &builder = runtime.interactionState().formationBuilder;
                const std::vector<int32_t> cells = builder.open ? builder.cells : pParty->formationCells();

                if (step == "move" && context.args.size() >= 4)
                {
                    const std::optional<int32_t> combatant = parseInt32Argument(context.args[2]);
                    const std::optional<int32_t> cell = parseInt32Argument(context.args[3]);

                    if (!combatant || !cell || *combatant < 0)
                    {
                        return commandResult(false, "Usage: hireling formation move <combatant> <cell>");
                    }

                    const bool moved = builder.open
                        ? mm9FormationMove(runtime.interactionState().formationBuilder.cells, size_t(*combatant), *cell)
                        : pParty->setFormationCell(size_t(*combatant), *cell);
                    return commandResult(moved, moved ? "Moved." : "That cell is taken or invalid.");
                }

                std::string text = builder.open ? "Builder:" : "Party:";

                for (size_t combatant = 0; combatant < cells.size(); ++combatant)
                {
                    const Character *pCombatant = pParty->combatant(combatant);
                    text += " " + std::to_string(combatant) + " " + (pCombatant != nullptr ? pCombatant->name : "")
                        + " @" + std::to_string(cells[combatant]) + ";";
                }

                return commandResult(true, text);
            }

            const std::optional<int32_t> parsedRudeId =
                context.args.size() >= 2 ? parseInt32Argument(context.args[1]) : std::nullopt;

            if (!parsedRudeId || *parsedRudeId <= 0)
            {
                return commandResult(false, "Usage: hireling add|remove|active|talk|hp|recovery|buff|condition <rude-id>");
            }

            const uint32_t rudeId = uint32_t(*parsedRudeId);

            if (action == "add")
            {
                const Mm9Hireling *pRow = table.find(rudeId);

                if (pRow == nullptr || !pParty->addHireling(*pRow))
                {
                    return commandResult(false, pRow == nullptr ? "No such hireling." : "The party cannot take it.");
                }

                // As a hire does, without the fee: its key unlocks the dismissal and service rows of its dialogue.
                if (pRow->hireQBit != 0)
                {
                    pParty->campaign().setQuestBit(pRow->hireQBit, true);
                }

                return commandResult(true, pRow->name + " joins the party.");
            }

            // Any hireling's dialogue, along or not (a hire can be tested without walking to the retainer).
            if (action == "talk")
            {
                if (table.find(rudeId) == nullptr)
                {
                    return commandResult(false, "No such hireling.");
                }

                m_gameSession.gameplayScreenRuntime().openHirelingDialogue(rudeId);
                return commandResult(true, "Dialogue opened.");
            }

            const auto &hirelings = pParty->hirelings();
            const auto found = std::find_if(hirelings.begin(), hirelings.end(),
                [rudeId](const Mm9PartyHireling &hireling)
                {
                    return hireling.rudeId == rudeId;
                });

            if (found == hirelings.end())
            {
                return commandResult(false, "That hireling is not with the party.");
            }

            const size_t combatantIndex = pParty->members().size() + size_t(found - hirelings.begin());
            Character &hireling = *pParty->combatant(combatantIndex);

            if (action == "remove")
            {
                // As a dismissal (RUDE -11): the hire key goes with it.
                const Mm9Hireling *pRow = table.find(rudeId);

                if (pRow == nullptr || !dismissMm9Hireling(*pParty, *pRow))
                {
                    pParty->removeHireling(rudeId);
                }

                return commandResult(true, "Hireling removed.");
            }

            if (action == "active")
            {
                return commandResult(pParty->setActiveCombatantIndex(combatantIndex), "Active combatant set.");
            }

            const std::optional<int32_t> parsedAmount =
                context.args.size() >= 3 ? parseInt32Argument(context.args[2]) : std::nullopt;
            const bool hasAmount = parsedAmount && *parsedAmount >= 0;
            const uint32_t amount = hasAmount ? uint32_t(*parsedAmount) : 0;

            if (action == "hp" && hasAmount)
            {
                const int maximum = GameMechanics::calculateEffectiveCharacterMaxHealth(hireling);
                pParty->adjustMemberHealth(combatantIndex,
                    std::max(0, maximum * int(std::min(amount, 100u)) / 100) - hireling.health);
                return commandResult(true, std::to_string(hireling.health) + " HP.");
            }

            if (action == "recovery" && hasAmount)
            {
                hireling.recoverySecondsRemaining = float(amount);
                return commandResult(true, "Recovering.");
            }

            if (action == "buff")
            {
                const float minutes = hasAmount ? float(amount) : 60.0f;
                pParty->applyCharacterBuff(combatantIndex, CharacterBuffId::Bless, minutes * 60.0f, 5,
                    spellIdValue(SpellId::Bless), 5, SkillMastery::Expert, 0);
                return commandResult(true, "Blessed.");
            }

            if (action == "condition" && context.args.size() >= 3)
            {
                if (toLowerCopy(context.args[2]) == "clear")
                {
                    hireling.conditions.reset();
                    return commandResult(true, "Conditions cleared.");
                }

                for (const auto &[name, condition] : CharacterConditionNames)
                {
                    if (toLowerCopy(std::string(name)) == toLowerCopy(context.args[2]))
                    {
                        pParty->applyMemberCondition(combatantIndex, condition);
                        return commandResult(true, std::string(name) + " set.");
                    }
                }

                return commandResult(false, "No such condition.");
            }

            return commandResult(false, "Unknown hireling action.");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"list"})});
    m_debugConsole.registerCommand({
        .name = "arena",
        .description = "Set up an AI arena (tests/scenarios/mm9/ai/README.md) and control its decision trace.",
        .usage = "arena load <file> | arena reload | arena trace on|off | arena anim on|off | arena overlay on|off"
            " | arena dump [lines]",
        .callback = [this, activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? "" : toLowerCopy(context.args[0]);

            if (action == "load" && context.args.size() == 2)
            {
                std::string message;
                const bool applied = loadAndApplyAiArena(context.args[1], message);
                return commandResult(applied, message);
            }

            if (action == "reload" && context.args.size() == 1)
            {
                if (!m_aiArena)
                {
                    return commandResult(false, "No arena loaded: arena load <file>.");
                }

                std::string message;
                const bool applied = loadAndApplyAiArena(m_aiArena->sourcePath, message);
                return commandResult(applied, message);
            }

            const bool on = context.args.size() == 2 && toLowerCopy(context.args[1]) == "on";
            const bool off = context.args.size() == 2 && toLowerCopy(context.args[1]) == "off";

            if (action == "trace" && (on || off))
            {
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();

                if (pWorld == nullptr)
                {
                    return commandResult(false, "No active map runtime.");
                }

                // Without an arena the trace records every visible actor of the map.
                if (on && pWorld->actorAiTrace() == nullptr)
                {
                    m_aiArenaTrace.reset();
                    pWorld->bindActorAiTrace(&m_aiArenaTrace);
                }

                m_aiArenaTrace.setRecording(on);
                return commandResult(true, on ? "AI trace on." : "AI trace off.");
            }

            if (action == "anim" && (on || off))
            {
                m_aiArenaTrace.setAnimationRecording(on);
                return commandResult(true, on ? "Animation trace on." : "Animation trace off.");
            }

            if (action == "overlay" && (on || off))
            {
                m_aiArenaTrace.setOverlayVisible(on);
                return commandResult(true, on ? "AI overlay on." : "AI overlay off.");
            }

            if (action == "dump" && context.args.size() <= 2)
            {
                const std::optional<int32_t> lines = context.args.size() == 2
                    ? parseInt32Argument(context.args[1]) : std::optional<int32_t>(20);

                if (!lines || *lines < 1)
                {
                    return commandResult(false, "Usage: arena dump [lines]");
                }

                const std::vector<ActorAiTraceEntry> &entries = m_aiArenaTrace.entries();
                const size_t first = entries.size() > size_t(*lines) ? entries.size() - size_t(*lines) : 0;

                for (size_t index = first; index < entries.size(); ++index)
                {
                    m_debugConsole.addMessage(DebugConsole::MessageKind::Info,
                        formatActorAiTraceLine(entries[index]));
                }

                return commandResult(true, std::to_string(entries.size() - first) + " of "
                    + std::to_string(entries.size()) + " trace lines.");
            }

            return commandResult(false, "Usage: arena load <file> | arena reload | arena trace on|off"
                " | arena anim on|off | arena overlay on|off | arena dump [lines]");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"dump"})});
    m_debugConsole.registerCommand({
        .name = "actor",
        .description = "Count or spawn ordinary table-driven monsters on the current map.",
        .usage = "actor count <id> [ids...] | actor spawn <id> [count] [x y z] [group|friendly|boss]"
            " | actor kill <radius> | actor remaining"
            " | actor behavior [<index> <behavior-id>] | actor damage <index|last|last-N> <amount> [tier] [crit]"
            " | actor immobile <index|last> on|off | actor pets <index|last|last-N>"
            " | actor pets move <x> <y> <z>"
            " | actor shield <index|last> [points] | actor blink <index|last> | actor charge <index|last>"
            " | actor cast <index|last> <spell-id> [skill] [mastery]"
            " | actor frenzy <index|last> | actor detonate <index|last>",
        .callback = [this, activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            // actor remaining: the living monsters the map's progress still counts, nearest first, with where they
            // stand ("hidden" for the invisible ones the progress keeps apart).
            if (context.args.size() == 1 && toLowerCopy(context.args[0]) == "remaining")
            {
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                MapKillProgress progress;
                if (pWorld == nullptr || !pWorld->mapKillProgress(progress))
                {
                    return commandResult(false, "No map progress here.");
                }
                struct Remaining
                {
                    float distance = 0;
                    std::string line;
                };
                std::vector<Remaining> remaining;
                for (const size_t actorIndex : progress.remainingActors)
                {
                    GameplayActorRulesView view;
                    if (!pWorld->actorRulesView(actorIndex, view))
                    {
                        continue;
                    }
                    const MonsterTable::MonsterStatsEntry *pStats =
                        pWorld->monsterTable() != nullptr ? pWorld->monsterTable()->findStatsById(view.monsterId) : nullptr;
                    const float distance = std::hypot(view.preciseX - pWorld->partyX(), view.preciseY - pWorld->partyY());
                    std::ostringstream line;
                    line << "#" << actorIndex << " " << (pStats != nullptr ? pStats->name : "?") << " (" << view.monsterId
                         << ") at " << int(view.preciseX) << " " << int(view.preciseY) << " " << int(view.preciseZ)
                         << ", " << int(distance) << " away, hp " << view.currentHp << (view.isInvisible ? ", hidden" : "");
                    remaining.push_back({distance, line.str()});
                }
                std::sort(remaining.begin(), remaining.end(),
                          [](const Remaining &left, const Remaining &right) { return left.distance < right.distance; });
                std::ostringstream out;
                out << progress.mapFileName << ": " << progress.slainMonsters << " / " << progress.countedMonsters
                    << " slain, " << remaining.size() << " left";
                for (const Remaining &entry : remaining)
                {
                    out << "\n  " << entry.line;
                }
                return commandResult(true, out.str());
            }

            if (!context.args.empty() && toLowerCopy(context.args[0]) == "spawn")
            {
                // actor spawn <id> <count> <x> <y> <z> [group|friendly], or without a position:
                // actor spawn <id> [count] [group|friendly] places them in front of the party.
                const bool positioned = context.args.size() == 6 || context.args.size() == 7;
                if (context.args.size() < 2 || context.args.size() > 7 || (!positioned && context.args.size() > 4))
                {
                    return commandResult(false, "Usage: actor spawn <id> [count] [x y z] [group|friendly]");
                }
                const size_t modeIndex = positioned ? 6 : 3;
                const bool hasMode = context.args.size() > modeIndex;
                // "friendly" summons party-allied monsters (no combat), e.g. for repeatable rendering benchmarks;
                // "boss" makes them the rules' bosses (MAW), e.g. for boss badge captures.
                const bool friendly = hasMode && toLowerCopy(context.args[modeIndex]) == "friendly";
                const bool boss = hasMode && toLowerCopy(context.args[modeIndex]) == "boss";
                const std::optional<int32_t> id = parseInt32Argument(context.args[1]);
                const std::optional<int32_t> count = context.args.size() > 2
                    ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(1);
                const std::optional<int32_t> group = hasMode && !friendly && !boss
                    ? parseInt32Argument(context.args[modeIndex]) : std::optional<int32_t>(0);
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                std::optional<float> x;
                std::optional<float> y;
                std::optional<float> z;
                if (positioned)
                {
                    x = parseFloatArgument(context.args[3]);
                    y = parseFloatArgument(context.args[4]);
                    z = parseFloatArgument(context.args[5]);
                }
                else if (pWorld != nullptr)
                {
                    constexpr float SpawnDistance = 300.0f;
                    const float yaw = pWorld->gameplayCameraYawRadians();
                    x = pWorld->partyX() + std::cos(yaw) * SpawnDistance;
                    y = pWorld->partyY() + std::sin(yaw) * SpawnDistance;
                    z = pWorld->partyFootZ();
                }
                if (!id || *id < 1 || *id > 32767 || !count || *count < 1 || *count > 128 || !group || *group < 0
                    || !x || !y || !z || !std::isfinite(*x) || !std::isfinite(*y) || !std::isfinite(*z))
                {
                    return commandResult(false, "Invalid monster id, count, position or group.");
                }
                GameplayMonsterSpawnRequest bossRequest;
                bossRequest.monsterId = int16_t(*id);
                bossRequest.count = uint32_t(*count);
                bossRequest.x = *x;
                bossRequest.y = *y;
                bossRequest.z = *z;
                bossRequest.boss = true;
                const bool spawned = pWorld != nullptr
                    && (boss ? !pWorld->spawnMonsters(bossRequest).empty()
                        : friendly
                        ? pWorld->summonFriendlyMonsterById(int16_t(*id), uint32_t(*count), 3600.0f, *x, *y, *z, -1)
                        : pWorld->summonHostileMonsterById(
                            int16_t(*id), uint32_t(*count), *x, *y, *z, uint32_t(*group)));
                return commandResult(spawned, spawned ? "Monsters spawned." : "Monster spawn failed.");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "blink")
            {
                // A blink now, as the actor's blink modifier would (MonsterModifiers), for captures and checks.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt : last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const bool blinked = parsedIndex && *parsedIndex >= 0 && pWorld->blinkActor(size_t(*parsedIndex));
                return commandResult(blinked, blinked ? "Blinked." : "No blink (no blink modifier or no free spot).");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "charge")
            {
                // A charge now, as the actor's charge modifier would (MonsterModifiers), for captures and checks.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt : last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const bool charged = parsedIndex && *parsedIndex >= 0 && pWorld->chargeActor(size_t(*parsedIndex));
                return commandResult(charged, charged ? "Charging." : "No charge (no charge modifier, or charging).");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "frenzy")
            {
                // A frenzy now, as the actor's frenzy modifier would (MonsterModifiers), for captures and checks.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt : last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const bool frenzied = parsedIndex && *parsedIndex >= 0 && pWorld->frenzyActor(size_t(*parsedIndex));
                return commandResult(frenzied,
                    frenzied ? "Frenzy." : "No frenzy (no frenzy modifier, in a frenzy, or charging).");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "detonate")
            {
                // A detonation's charge now, as the actor's detonate modifier would, for captures and checks.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt : last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const bool detonating =
                    parsedIndex && *parsedIndex >= 0 && pWorld->detonateActor(size_t(*parsedIndex));
                return commandResult(detonating, detonating ? "Detonating."
                    : "No detonation (no detonate modifier, detonating, charging or in a frenzy).");
            }
            if (context.args.size() >= 3 && context.args.size() <= 5 && toLowerCopy(context.args[0]) == "cast")
            {
                // The first member's spell lands on the actor as an impact would, through the ruleset's crowd
                // control (no projectile, mana or recovery), for captures and checks of effects on monsters.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt
                    : toLowerCopy(context.args[1]) == "last"
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                const std::optional<int32_t> spellId = parseInt32Argument(context.args[2]);
                const std::optional<int32_t> skill =
                    context.args.size() >= 4 ? parseInt32Argument(context.args[3]) : std::optional<int32_t>(10);
                const std::optional<int32_t> mastery =
                    context.args.size() >= 5 ? parseInt32Argument(context.args[4]) : std::optional<int32_t>(4);
                if (!parsedIndex || *parsedIndex < 0 || !spellId || *spellId <= 0 || !skill || *skill < 0
                    || !mastery || *mastery < 1 || *mastery > 4)
                {
                    return commandResult(false, "Usage: actor cast <index|last> <spell-id> [skill] [mastery 1-4]");
                }
                const bool applied = pWorld->applyPartySpellToActor(size_t(*parsedIndex), uint32_t(*spellId),
                    uint32_t(*skill), SkillMastery(*mastery), 0, pWorld->partyX(), pWorld->partyY(),
                    pWorld->partyFootZ(), 0, false);
                return commandResult(applied, applied ? "Applied." : "Not applied (resisted, immune or no target).");
            }
            if ((context.args.size() == 2 || context.args.size() == 3) && toLowerCopy(context.args[0]) == "shield")
            {
                // Energy shield of an actor (GameplayActorShields): show it, or set its points quietly (no break or
                // raise effect), for captures and checks.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                GameplayActorShields *pShields = pWorld != nullptr ? pWorld->actorShields() : nullptr;
                const bool last = toLowerCopy(context.args[1]) == "last";
                const std::optional<int32_t> parsedIndex = pWorld == nullptr ? std::nullopt : last
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1)
                    : parseInt32Argument(context.args[1]);
                GameplayRuntimeActorState state = {};
                if (pShields == nullptr || !parsedIndex || *parsedIndex < 0
                    || !pWorld->actorRuntimeState(size_t(*parsedIndex), state) || !state.shield.present)
                {
                    return commandResult(
                        false, "Usage: actor shield <index|last> [points] (an actor with a shield)");
                }
                if (context.args.size() == 3)
                {
                    const std::optional<float> points = parseFloatArgument(context.args[2]);
                    if (!points || !pShields->setShieldPoints(size_t(*parsedIndex), *points))
                    {
                        return commandResult(false, "Invalid shield points.");
                    }
                }
                return commandResult(true, "Shield "
                    + std::to_string(int(pShields->shieldPoints(size_t(*parsedIndex)))) + " (was "
                    + std::to_string(int(std::lround(state.shield.fraction * 100.0f))) + "%)");
            }
            if (context.args.size() == 5 && toLowerCopy(context.args[0]) == "pets"
                && toLowerCopy(context.args[1]) == "move")
            {
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const std::optional<float> x = parseFloatArgument(context.args[2]);
                const std::optional<float> y = parseFloatArgument(context.args[3]);
                const std::optional<float> z = parseFloatArgument(context.args[4]);
                if (!pWorld || !x || !y || !z || !movePetsTo(*pWorld, {*x, *y, *z}))
                {
                    return commandResult(false, "Usage: actor pets move <x> <y> <z> (visible ground in range)");
                }
                return commandResult(true, "Pets moving.");
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "pets")
            {
                // The party's pets go for the actor, as pet_attack does for the crosshair's monster (scenarios: a
                // headless game has no crosshair).
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                if (pWorld == nullptr || pWorld->party() == nullptr || pWorld->mapActorCount() == 0)
                {
                    return commandResult(false, "No actors on the current map.");
                }
                const std::string indexText = toLowerCopy(context.args[1]);
                const std::optional<int32_t> back = indexText == "last" ? std::optional<int32_t>(0)
                    : indexText.rfind("last-", 0) == 0 ? parseInt32Argument(indexText.substr(5)) : std::nullopt;
                const std::optional<int32_t> parsedIndex = back
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1 - *back)
                    : parseInt32Argument(context.args[1]);
                GameplayRuntimeActorState state = {};
                if (!parsedIndex || *parsedIndex < 0 || !pWorld->actorRuntimeState(size_t(*parsedIndex), state)
                    || state.isDead || state.petKind != SummonedPetKind::None)
                {
                    return commandResult(false, "Usage: actor pets <index|last|last-N> (a living actor, not a pet)");
                }
                const PetAttackTarget target{state.actorId,
                    std::hypot(state.preciseX - pWorld->partyX(), state.preciseY - pWorld->partyY()),
                    petsReachActor(*pWorld, *pWorld->party(), state.actorId), state.hostileToParty};
                const std::string status =
                    applyPetCommand(*pWorld->party(), PetCommand::Attack, target, pWorld->isIndoorMap());
                // A peaceful actor is refused as the key refuses it (the host hears no order).
                if (!state.hostileToParty)
                {
                    return commandResult(false, status);
                }
                pWorld->replicaPetOrder(uint8_t(PetCommand::Attack), target.actorId, target.distanceToParty);
                return commandResult(true, status);
            }
            if (context.args.size() == 3 && toLowerCopy(context.args[0]) == "immobile")
            {
                // The placement's immobile flag (evt.SetActorImmobile): the actor keeps its spot, e.g. a creature
                // posed for a camera.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                ISceneEventContext *pScene = pWorld != nullptr ? pWorld->sceneEventContext() : nullptr;
                if (pScene == nullptr || pWorld->mapActorCount() == 0)
                {
                    return commandResult(false, "No actors on the current map.");
                }
                const std::optional<int32_t> parsedIndex = toLowerCopy(context.args[1]) == "last"
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount() - 1))
                    : parseInt32Argument(context.args[1]);
                const std::string state = toLowerCopy(context.args[2]);
                if (!parsedIndex || *parsedIndex < 0 || (state != "on" && state != "off")
                    || !pScene->setMapActorImmobile(size_t(*parsedIndex), state == "on"))
                {
                    return commandResult(false, "Usage: actor immobile <index|last> on|off");
                }
                return commandResult(true, "Actor " + std::to_string(*parsedIndex) + " immobile " + state + ".");
            }
            if (context.args.size() >= 3 && context.args.size() <= 5 && toLowerCopy(context.args[0]) == "damage")
            {
                // Party damage through the normal attack path, e.g. to walk a scripted boss through its phases.
                // The optional tier is what the hit is to an energy shield (default physical); "crit" makes it a
                // critical hit (its damage number pops).
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                if (pWorld == nullptr || pWorld->mapActorCount() == 0)
                {
                    return commandResult(false, "No actors on the current map.");
                }
                // last, or last-N: the N-th actor before the last (spawned in a row, as the scenario runner reads it).
                const std::string indexText = toLowerCopy(context.args[1]);
                const std::optional<int32_t> back = indexText == "last" ? std::optional<int32_t>(0)
                    : indexText.rfind("last-", 0) == 0 ? parseInt32Argument(indexText.substr(5)) : std::nullopt;
                const std::optional<int32_t> parsedIndex = back
                    ? std::optional<int32_t>(int32_t(pWorld->mapActorCount()) - 1 - *back)
                    : parseInt32Argument(context.args[1]);
                const std::optional<int32_t> amount = parseInt32Argument(context.args[2]);
                const bool critical = context.args.size() > 3 && toLowerCopy(context.args.back()) == "crit";
                const size_t tierArgs = context.args.size() - (critical ? 1 : 0);
                const std::optional<ShieldAttackTier> shieldTier = tierArgs == 4
                    ? parseShieldAttackTier(toLowerCopy(context.args[3]))
                    : tierArgs == 3 ? std::optional<ShieldAttackTier>(ShieldAttackTier::Physical) : std::nullopt;
                GameplayRuntimeActorState state = {};
                if (!parsedIndex || *parsedIndex < 0 || !amount || *amount <= 0 || !shieldTier
                    || !pWorld->actorRuntimeState(size_t(*parsedIndex), state) || state.isDead)
                {
                    return commandResult(false, "Usage: actor damage <index|last> <amount> "
                        "[physical|classic_blaster|kreegan_energy|spell] [crit] (living actor)");
                }
                const bool damaged = pWorld->applyPartyAttackMeleeDamage(size_t(*parsedIndex), *amount,
                    {pWorld->partyX(), pWorld->partyY(), pWorld->partyFootZ()}, *shieldTier, {}, critical);
                return commandResult(damaged, damaged ? "Actor damaged." : "Actor damage failed.");
            }
            if (!context.args.empty() && toLowerCopy(context.args[0]) == "behavior")
            {
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                ActorBehaviorRuntime *pBehaviors = pWorld != nullptr ? pWorld->actorBehaviorRuntime() : nullptr;
                if (pBehaviors == nullptr)
                {
                    return commandResult(false, "No active map.");
                }
                if (context.args.size() == 3)
                {
                    const std::optional<int32_t> actorIndex = parseInt32Argument(context.args[1]);
                    if (!actorIndex || *actorIndex < 0)
                    {
                        return commandResult(false, "Invalid actor index.");
                    }
                    std::string error;
                    const bool attached =
                        pBehaviors->attachToWorldActor(*pWorld, size_t(*actorIndex), context.args[2], error);
                    return commandResult(attached, attached ? "Behaviour attached." : error);
                }
                if (context.args.size() != 1)
                {
                    return commandResult(false, "Usage: actor behavior [<index> <behavior-id>]");
                }
                std::ostringstream out;
                out << "Scripted actors:";
                for (const ActorBehaviorInstanceState *pInstance : pBehaviors->instances())
                {
                    GameplayRuntimeActorState state = {};
                    pWorld->actorRuntimeState(pInstance->actorIndex, state);
                    out << "\n  " << pInstance->actorIndex << ' ' << pInstance->behaviorId << " hp=" << state.currentHp
                        << '/' << state.maxHp << " wards=" << pInstance->wards.size()
                        << " timers=" << pInstance->timers.size()
                        << (pInstance->perform ? " performing=" + pInstance->perform->clip : std::string())
                        << (pInstance->deathHandled ? " dead" : "");
                }
                return commandResult(true, out.str());
            }
            if (context.args.size() == 2 && toLowerCopy(context.args[0]) == "kill")
            {
                // Kills every living actor within <radius> of the party through the normal damage path, so the
                // death, corpse and loot rules run as in combat (corpse rendering cost checks).
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const std::optional<float> radius = parseFloatArgument(context.args[1]);
                if (pWorld == nullptr || !radius || *radius <= 0.0f)
                {
                    return commandResult(false, "Usage: actor kill <radius>");
                }
                size_t killed = 0;
                for (size_t actorIndex = 0; actorIndex < pWorld->mapActorCount(); ++actorIndex)
                {
                    GameplayRuntimeActorState state = {};
                    if (!pWorld->actorRuntimeState(actorIndex, state) || state.isDead
                        || std::hypot(state.preciseX - pWorld->partyX(), state.preciseY - pWorld->partyY()) > *radius)
                    {
                        continue;
                    }
                    // A raised energy shield would take the blow.
                    GameplayActorShields *pShields = pWorld->actorShields();
                    if (pShields != nullptr && state.shield.present)
                    {
                        pShields->setShieldPoints(actorIndex, 0.0f);
                    }
                    killed += pWorld->applyReflectedDamageToActor(state.actorId, 1000000, CombatDamageType::Physical, 0)
                        ? 1 : 0;
                }
                return commandResult(true, "Actors killed: " + std::to_string(killed));
            }
            if (context.args.size() < 2 || toLowerCopy(context.args[0]) != "count")
            {
                return commandResult(false, "Usage: actor count <id> [ids...] | actor spawn <id> [count] [x y z] "
                    "[group|friendly] | actor kill <radius>");
            }

            IGameplayWorldRuntime *pWorldRuntime = activeGameplayWorld();

            if (pWorldRuntime == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            const MonsterTable &monsterTable = m_gameDataLoader.getMonsterTable();
            std::vector<int16_t> monsterIds;
            std::unordered_set<int16_t> seenMonsterIds;

            for (size_t argumentIndex = 1; argumentIndex < context.args.size(); ++argumentIndex)
            {
                const std::optional<int32_t> parsedId = parseInt32Argument(context.args[argumentIndex]);

                if (!parsedId || *parsedId <= 0 || *parsedId > std::numeric_limits<int16_t>::max())
                {
                    return commandResult(false, "Invalid monster id: " + context.args[argumentIndex]);
                }

                const int16_t monsterId = static_cast<int16_t>(*parsedId);

                if (monsterTable.findStatsById(monsterId) == nullptr)
                {
                    return commandResult(false, "Unknown monster id: " + std::to_string(monsterId));
                }

                if (seenMonsterIds.insert(monsterId).second)
                {
                    monsterIds.push_back(monsterId);
                }
            }

            struct ActorCounts
            {
                size_t total = 0;
                size_t remaining = 0;
            };

            std::unordered_map<int16_t, ActorCounts> countsByMonsterId;

            for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
            {
                GameplayRuntimeActorState runtimeState = {};

                if (!pWorldRuntime->actorRuntimeState(actorIndex, runtimeState)
                    || !seenMonsterIds.contains(runtimeState.monsterId))
                {
                    continue;
                }

                GameplayActorInspectState inspectState = {};
                const bool hasInspectState = pWorldRuntime->actorInspectState(actorIndex, 0, inspectState);
                const bool defeated = runtimeState.isDead
                    || runtimeState.isInvisible
                    || (hasInspectState && inspectState.currentHp <= 0);
                ActorCounts &counts = countsByMonsterId[runtimeState.monsterId];
                ++counts.total;

                if (!defeated)
                {
                    ++counts.remaining;
                }
            }

            std::ostringstream out;
            size_t combinedRemaining = 0;

            for (size_t idIndex = 0; idIndex < monsterIds.size(); ++idIndex)
            {
                const int16_t monsterId = monsterIds[idIndex];
                const MonsterTable::MonsterStatsEntry *pStats = monsterTable.findStatsById(monsterId);
                const ActorCounts &counts = countsByMonsterId[monsterId];
                combinedRemaining += counts.remaining;

                if (idIndex > 0)
                {
                    out << '\n';
                }

                out << monsterId << ' ' << pStats->name
                    << ": remaining=" << counts.remaining
                    << " defeated=" << (counts.total - counts.remaining)
                    << " total=" << counts.total;
            }

            if (monsterIds.size() > 1)
            {
                out << "\nCombined remaining=" << combinedRemaining;
            }

            return commandResult(true, out.str());
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"count"})});

    m_debugConsole.registerCommand({
        .name = "memory",
        .description = "Show retained decoded map and audio cache bytes.",
        .usage = "memory",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();
            const size_t mapPixelBytes = selectedMap ? mapRenderSourcePixelBytes(*selectedMap) : 0;
            const Engine::AudioSystem::CacheStats audioStats = m_gameAudioSystem.cacheStats();
            std::ostringstream out;
            out << "map_render_source_bytes=" << mapPixelBytes
                << " map_last_released_bytes=" << m_gameDataLoader.lastReleasedMapRenderSourcePixelBytes()
                << " map_sources_released="
                << (m_gameDataLoader.selectedMapRenderSourcePixelsReleased() ? "true" : "false")
                << " audio_clip_count=" << audioStats.clipCount
                << " audio_sample_bytes=" << audioStats.sampleBytes;
            return commandResult(true, out.str());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "time",
        .description = "Show, advance or set the current game time.",
        .usage = "time [advance [days]] | time set HH:MM",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            constexpr float MinutesPerDay = 24.0f * 60.0f;

            if (context.args.empty() || toLowerCopy(context.args[0]) == "get")
            {
                return commandResult(true, "Current date: " + formatDebugGameDate(m_gameSession.liveGameMinutes()));
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "set")
            {
                const std::optional<int> targetMinute =
                    context.args.size() >= 2 ? parseClockMinutes(context.args[1]) : std::nullopt;

                if (!targetMinute)
                {
                    return commandResult(false, "Usage: time set HH:MM");
                }

                return setDebugClockMinute(*targetMinute)
                    ? commandResult(true, "Current date: " + formatDebugGameDate(m_gameSession.gameMinutes()))
                    : commandResult(false, "Time set unavailable.");
            }

            if (action != "advance" && action != "add" && action != "day")
            {
                return commandResult(false, "Usage: time [advance [days]] | time set HH:MM");
            }

            std::optional<int32_t> days = 1;

            if (action != "day" && context.args.size() >= 2)
            {
                days = parseInt32Argument(context.args[1]);
            }

            if (!days || *days <= 0)
            {
                return commandResult(false, "Invalid day count.");
            }

            if (!advanceDebugGameMinutes(static_cast<float>(*days) * MinutesPerDay))
            {
                return commandResult(false, "Time advance unavailable.");
            }

            return commandResult(true, "Current date: " + formatDebugGameDate(m_gameSession.gameMinutes()));
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"get"})});

    m_debugConsole.registerCommand({
        .name = "rest",
        .description = "Rest (heal) or wait through the rest screen, as its buttons do: its world checks, its food, a "
            "script's rest alarm (evt.SetRestAlarm).",
        .usage = "rest wait|heal <minutes> | rest close",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string mode = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
            if (mode == "close")
            {
                // The rest screen's Exit: a finished wait leaves it open, the world paused under it.
                screenRuntime.closeRestOverlay();
                return commandResult(true, "Rest screen closed at " + formatDebugGameDate(m_gameSession.gameMinutes()));
            }
            const std::optional<int32_t> minutes =
                context.args.size() >= 2 ? parseInt32Argument(context.args[1]) : std::nullopt;
            if ((mode != "wait" && mode != "heal") || !minutes || *minutes <= 0)
            {
                return commandResult(false, "Usage: rest wait|heal <minutes> | rest close");
            }

            screenRuntime.openRestOverlay();
            if (!screenRuntime.restScreenState().active)
            {
                // The game's reason, as its status bar shows it ("There are hostile enemies near!").
                return commandResult(false, "The party cannot rest here now: " + screenRuntime.statusBarEventText());
            }
            screenRuntime.startRestAction(
                mode == "heal" ? GameplayUiController::RestMode::Heal : GameplayUiController::RestMode::Wait,
                float(*minutes));
            return commandResult(true, "Resting from " + formatDebugGameDate(m_gameSession.gameMinutes()));
        }});

    m_debugConsole.registerCommand({
        .name = "townportal",
        .description = "Open Town Portal, show the Web of Worlds or cast the selected character's spell.",
        .usage = "townportal [web|cast]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
            const Party *pParty = screenRuntime.partyReadOnly();
            if (context.args.size() == 1 && toLowerCopy(context.args[0]) == "cast")
            {
                if (pParty == nullptr || !screenRuntime.tryCastSpellFromMember(
                        pParty->activeMemberIndex(), spellIdValue(SpellId::TownPortal), "Town Portal"))
                {
                    return commandResult(false, screenRuntime.statusBarEventText());
                }
                return commandResult(true, screenRuntime.statusBarEventText());
            }
            if (!context.args.empty() && (context.args.size() != 1 || toLowerCopy(context.args[0]) != "web"))
            {
                return commandResult(false, "Usage: townportal [web|cast]");
            }
            screenRuntime.openUtilitySpellOverlay(GameplayUiController::UtilitySpellOverlayMode::TownPortal,
                spellIdValue(SpellId::TownPortal),
                pParty == nullptr || pParty->members().empty() ? 0u : pParty->activeMemberIndex());
            GameplayUiController::UtilitySpellOverlayState &overlay = screenRuntime.utilitySpellOverlay();
            overlay.skillLevelOverride = 10;
            overlay.skillMasteryOverride = SkillMastery::Grandmaster;
            overlay.spendMana = false;
            overlay.applyRecovery = false;
            overlay.bypassGameplayCasterValidation = true;

            if (!screenRuntime.ensureTownPortalDestinationsLoaded())
            {
                screenRuntime.utilitySpellOverlay() = {};
                return commandResult(false, "Town Portal has no page for this map.");
            }

            const std::vector<GameplayTownPortalContinent> &pages = screenRuntime.townPortalContinents();

            if (!context.args.empty() && toLowerCopy(context.args[0]) == "web")
            {
                if (pages.empty() || !pages.back().webOfWorlds)
                {
                    screenRuntime.utilitySpellOverlay() = {};
                    return commandResult(false, "No Web of Worlds page: no planet world is mounted.");
                }

                if (!GameplayWebOfWorlds::unlocked(screenRuntime))
                {
                    screenRuntime.utilitySpellOverlay() = {};
                    return commandResult(false,
                        "The Web of Worlds is locked: " + GameplayWebOfWorlds::tabHint(screenRuntime));
                }

                screenRuntime.selectTownPortalContinent(pages.size() - 1);
            }

            const size_t shown = screenRuntime.townPortalContinentIndex();
            std::string result = "Town Portal open on " + (shown < pages.size() ? pages[shown].label : "?");

            if (GameplayWebOfWorlds::hasPage(screenRuntime))
            {
                result += GameplayWebOfWorlds::unlocked(screenRuntime)
                    ? "; Web of Worlds open" : "; Web of Worlds locked";
            }

            return commandResult(true, result);
        }});

    m_debugConsole.registerCommand({
        .name = "weather",
        .description = "Show, force or forecast outdoor rain, snow, ash, wind and storms (not saved).",
        .usage = "weather [status | rain|snow|ash <0-1|light|medium|heavy|very_heavy> | clear | auto"
            " | wind <degrees> <speed>|auto | storm <on|off|auto> | strike [near|middle|far] | forecast [hours]"
            " | fog none|small|average|dense|auto (open-sky indoor maps)]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            // An indoor map's weather over its open sky (scene `sky: {weather}`): rain, snow, clear, auto and status.
            if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor
                && m_indoorRenderer.openSkyWeather().active())
            {
                IndoorOpenSkyWeather &weather = m_indoorRenderer.openSkyWeather();
                const std::string action = context.args.empty() ? "status" : toLowerCopy(context.args[0]);
                const std::string value = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : "";
                if ((action == "rain" || action == "snow") && !value.empty())
                {
                    const std::optional<float> intensity = parseFloatArgument(value);
                    if (!intensity || *intensity < 0.0f || *intensity > 1.0f)
                    {
                        return commandResult(false, "Usage on this map: weather rain|snow <0-1> | clear | auto");
                    }
                    weather.setDebugPrecipitation(
                        action == "rain" ? PrecipitationKind::Rain : PrecipitationKind::Snow, *intensity);
                }
                else if (action == "clear")
                {
                    weather.setDebugPrecipitation(PrecipitationKind::None, 0.0f);
                }
                else if (action == "auto")
                {
                    weather.setDebugPrecipitation(std::nullopt, 0.0f);
                }
                else if (action == "strike")
                {
                    weather.forceStrike(value == "near" ? LightningDistance::Near
                        : value == "far" ? LightningDistance::Far : LightningDistance::Middle);
                }
                else if (action == "fog" && (value == "none" || value == "small" || value == "average"
                    || value == "dense" || value == "auto"))
                {
                    weather.setDebugFog(value == "auto" ? std::nullopt
                        : value == "small" ? std::optional(WeatherFogLevel::Small)
                        : value == "average" ? std::optional(WeatherFogLevel::Average)
                        : value == "dense" ? std::optional(WeatherFogLevel::Dense)
                        : std::optional(WeatherFogLevel::None));
                }
                else if (action != "status")
                {
                    return commandResult(false, "Usage on this map: weather rain|snow <0-1> | clear | auto"
                        " | strike [near|middle|far] | fog none|small|average|dense|auto");
                }
                const WeatherSample sample = weather.targetSample();
                const WeatherPresentation &shown = weather.presentation();
                const char *kind = sample.precipitation == PrecipitationKind::Rain ? "rain"
                    : sample.precipitation == PrecipitationKind::Snow ? "snow" : "none";
                const std::array<float, 3> camera = m_indoorRenderer.cameraPosition();
                const bool covered = weather.covers(camera[0], camera[1], camera[2]);
                return commandResult(true, std::string("Open-sky weather: ") + kind + " "
                    + std::to_string(sample.intensity) + ", clouds " + std::to_string(sample.cloudCover)
                    + (sample.storm ? ", storm" : "") + "; shown rain " + std::to_string(shown.rainLevel())
                    + " snow " + std::to_string(shown.snowLevel()) + (shown.storm() ? " storm" : "")
                    + "; camera " + (covered ? "under cover" : "in the open") + ", sound "
                    + std::to_string(weather.audibility()) + (weather.hasRoofMap() ? "" : "; no roof map")
                    + (weather.fog().foggy ? "; fog " + std::to_string(weather.fog().nearDistance) + "-"
                        + std::to_string(weather.fog().farDistance) : "; no fog"));
            }
            if (m_pMapSceneRuntime == nullptr || m_pMapSceneRuntime->kind() != SceneKind::Outdoor
                || m_pOutdoorWorldRuntime == nullptr)
            {
                return commandResult(false, "No active outdoor map.");
            }

            OutdoorWorldRuntime::DebugSkyOverrides overrides = m_pOutdoorWorldRuntime->debugSkyOverrides();
            const WeatherRules &rules = m_pOutdoorWorldRuntime->weatherRules();
            const std::string action = context.args.empty() ? "status" : toLowerCopy(context.args[0]);
            const std::string value = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : "";
            bool changed = true;

            if ((action == "rain" || action == "snow" || action == "ash") && !value.empty())
            {
                std::optional<float> intensity = rules.namedIntensity(value);
                intensity = intensity ? intensity : parseFloatArgument(value);

                if (!intensity || *intensity < 0.0f || *intensity > 1.0f)
                {
                    return commandResult(false, "Usage: weather " + action + " <0-1|light|medium|heavy|very_heavy>");
                }

                overrides.precipitation = action == "rain" ? PrecipitationKind::Rain
                    : action == "ash" ? PrecipitationKind::Ash : PrecipitationKind::Snow;
                overrides.precipitationIntensity = *intensity;
            }
            else if (action == "clear")
            {
                overrides.precipitation = PrecipitationKind::None;
            }
            else if (action == "auto")
            {
                overrides.precipitation.reset();
                overrides.wind.reset();
                overrides.storm.reset();
            }
            else if (action == "wind" && value == "auto")
            {
                overrides.wind.reset();
            }
            else if (action == "wind" && context.args.size() >= 3)
            {
                const std::optional<float> degrees = parseFloatArgument(context.args[1]);
                const std::optional<float> speed = parseFloatArgument(context.args[2]);

                if (!degrees || !speed || *speed < 0.0f)
                {
                    return commandResult(false, "Usage: weather wind <degrees> <speed in units per second>");
                }

                const float radians = *degrees * 3.14159265f / 180.0f;
                overrides.wind = std::pair<float, float>(std::cos(radians) * *speed, std::sin(radians) * *speed);
            }
            else if (action == "storm" && (value == "on" || value == "off" || value == "auto"))
            {
                overrides.storm = value == "auto" ? std::nullopt : std::optional<bool>(value == "on");
            }
            else if (action == "strike")
            {
                const LightningDistance distance = value == "near" ? LightningDistance::Near
                    : value == "far" ? LightningDistance::Far : LightningDistance::Middle;
                m_outdoorGameView.forceLightningStrike(distance);
                return commandResult(true, "Lightning strike.");
            }
            else if (action == "forecast")
            {
                const std::optional<int32_t> hours = value.empty() ? std::optional<int32_t>(24)
                    : parseInt32Argument(value);

                if (!hours || *hours <= 0 || *hours > 24 * 28)
                {
                    return commandResult(false, "Usage: weather forecast [hours, 1-672]");
                }

                // The rolled weather only: event and debug overrides are not forecast.
                std::ostringstream out;
                const double start = std::floor(m_pOutdoorWorldRuntime->gameMinutes() / 60.0) * 60.0;

                for (int32_t hour = 0; hour < *hours; ++hour)
                {
                    const double minutes = start + hour * 60.0;
                    const WeatherSample sample = m_pOutdoorWorldRuntime->rolledWeatherAt(minutes);
                    const int hourOfDay = static_cast<int>(std::fmod(minutes, 1440.0) / 60.0);
                    out << (hour > 0 ? "\n" : "") << "day " << static_cast<int>(minutes / 1440.0) << ' '
                        << (hourOfDay < 10 ? "0" : "") << hourOfDay << ":00 "
                        << (sample.precipitation == PrecipitationKind::Rain ? "rain"
                            : sample.precipitation == PrecipitationKind::Snow ? "snow"
                            : sample.precipitation == PrecipitationKind::Ash ? "ash" : "dry")
                        << ' ' << sample.intensity << " cloud=" << sample.cloudCover
                        << (sample.storm ? " storm" : "");
                }

                return commandResult(true, out.str());
            }
            else if (action == "status")
            {
                changed = false;
            }
            else
            {
                return commandResult(false, "Unknown weather command. Type 'help weather'.");
            }

            if (changed)
            {
                m_pOutdoorWorldRuntime->setDebugSkyOverrides(overrides);
                // Visual checks want the requested weather at once, not a fade.
                m_outdoorGameView.snapWeather();
                m_outdoorGameView.snapSky();
            }

            const OutdoorWorldRuntime::AtmosphereState &atmosphere = m_pOutdoorWorldRuntime->atmosphereState();
            const WeatherPresentation &shown = m_outdoorGameView.weatherPresentation();
            const float windSpeed = std::hypot(atmosphere.windX, atmosphere.windY);
            const float windDegrees = std::atan2(atmosphere.windY, atmosphere.windX) * 180.0f / 3.14159265f;
            std::ostringstream out;
            out << "precipitation="
                << (atmosphere.precipitation == PrecipitationKind::Rain ? "rain"
                    : atmosphere.precipitation == PrecipitationKind::Snow ? "snow"
                    : atmosphere.precipitation == PrecipitationKind::Ash ? "ash" : "none")
                << " intensity=" << atmosphere.precipitationIntensity
                << " shown_rain=" << shown.rainLevel() << " shown_snow=" << shown.snowLevel()
                << " shown_ash=" << shown.ashLevel()
                << " cloud_cover=" << atmosphere.cloudCover << " storm=" << (atmosphere.storm ? 1 : 0)
                << " wetness=" << atmosphere.wetness << " wind=" << windSpeed << "@" << windDegrees << "deg"
                << " dry_lightning=" << (atmosphere.dryLightning ? 1 : 0)
                << " event_lightning=" << m_gameSession.lightningFlashCount()
                << " quality=" << weatherQualityValue(m_settings.weatherQuality)
                << (overrides.precipitation || overrides.wind || overrides.storm ? " (debug override)" : "");
            return commandResult(true, out.str());
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"status", "forecast"})});

    m_debugConsole.registerCommand({
        .name = "terrain",
        .description = "Show the terrain status, set its subdivision (saved) or reload the map's materials.",
        .usage = "terrain [subdivision <1|2|4> | reload]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            const std::string value = context.args.size() > 1 ? toLowerCopy(context.args[1]) : std::string();
            if (action == "subdivision")
            {
                if (value != "1" && value != "2" && value != "4")
                {
                    return commandResult(false, "Usage: terrain subdivision <1|2|4>");
                }
                m_settings.terrainSubdivision = std::stoi(value);
            }
            else if (!action.empty() && action != "reload")
            {
                return commandResult(false, "Unknown terrain command. Type 'help terrain'.");
            }
            if (!action.empty())
            {
                applyCurrentSettingsToActiveRuntime();
                m_outdoorGameView.reloadTerrainMaterials();
                std::string error;
                if (action != "reload" && !saveSettings(m_settings, error))
                {
                    return commandResult(false, "Applied, but could not save settings.ini: " + error);
                }
            }
            return commandResult(true, m_outdoorGameView.terrainMaterialsStatus());
        },
        .readOnlyWith = readOnlyConsoleActions(true, {})});

    m_debugConsole.registerCommand({
        .name = "sky",
        .description = "Show or override outdoor sky and weather visuals (not saved).",
        .usage = "sky [weather <n|auto> | name <texture|auto> | fog <weak> <strong> | fog auto"
            " | preset <name|auto> | theme <name|none|auto> | clear]"
            " (rain and snow: see 'weather')",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (m_pMapSceneRuntime == nullptr || m_pMapSceneRuntime->kind() != SceneKind::Outdoor
                || m_pOutdoorWorldRuntime == nullptr)
            {
                return commandResult(false, "No active outdoor map.");
            }

            OutdoorWorldRuntime::DebugSkyOverrides overrides = m_pOutdoorWorldRuntime->debugSkyOverrides();
            const std::string action = context.args.empty() ? "" : toLowerCopy(context.args[0]);
            const std::string value = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : "";

            if (action == "weather" && !value.empty())
            {
                const std::optional<int32_t> state = parseInt32Argument(value);

                if (value != "auto" && !state)
                {
                    return commandResult(false, "Usage: sky weather <n|auto>");
                }

                overrides.mergedWeatherState = value == "auto" ? std::nullopt : std::optional<int>(*state);
            }
            else if (action == "name" && !value.empty())
            {
                overrides.skyTextureName = value == "auto" ? std::nullopt : std::optional<std::string>(value);
            }
            else if (action == "fog" && value == "auto")
            {
                overrides.fogDistances.reset();
            }
            else if (action == "fog" && context.args.size() >= 3)
            {
                const std::optional<int32_t> weak = parseInt32Argument(context.args[1]);
                const std::optional<int32_t> strong = parseInt32Argument(context.args[2]);

                if (!weak || !strong || *weak < 0 || *strong <= *weak)
                {
                    return commandResult(false, "Usage: sky fog <weak> <strong> (0 <= weak < strong)");
                }

                overrides.fogDistances = std::pair<int32_t, int32_t>(*weak, *strong);
            }
            else if (action == "preset" && !value.empty())
            {
                const SkyPresetLibrary *pLibrary = m_outdoorGameView.skyPresetLibrary();

                if (value != "auto" && (pLibrary == nullptr || pLibrary->find(value) == nullptr))
                {
                    return commandResult(false, "Unknown sky preset.");
                }

                m_outdoorGameView.setDebugSkyPreset(value == "auto" ? std::string() : value);
            }
            else if (action == "theme" && !value.empty())
            {
                const SkyPresetLibrary *pLibrary = m_outdoorGameView.skyPresetLibrary();

                if (value != "auto" && value != "none" && (pLibrary == nullptr || pLibrary->findTheme(value) == nullptr))
                {
                    return commandResult(false, "Unknown sky theme.");
                }

                m_outdoorGameView.setDebugSkyTheme(value == "auto" ? std::nullopt
                    : std::optional<std::string>(value == "none" ? std::string() : value));
            }
            else if (action == "clear")
            {
                overrides.mergedWeatherState.reset();
                overrides.skyTextureName.reset();
                overrides.fogDistances.reset();
                m_outdoorGameView.setDebugSkyPreset({});
                m_outdoorGameView.setDebugSkyTheme(std::nullopt);
            }
            else if (!action.empty())
            {
                return commandResult(false, "Unknown sky command. Type 'help sky'.");
            }

            if (!action.empty())
            {
                m_pOutdoorWorldRuntime->setDebugSkyOverrides(overrides);
                // Visual checks want the requested sky at once, not a weather cross-fade.
                m_outdoorGameView.snapSky();
            }

            using AtmosphereState = OutdoorWorldRuntime::AtmosphereState;
            const AtmosphereState &atmosphere = m_pOutdoorWorldRuntime->atmosphereState();
            std::ostringstream out;
            out << "weather_sky=" << atmosphere.weatherSkyTextureName
                << " sky_name=" << atmosphere.skyTextureName
                << " merged_weather=" << atmosphere.mergedWeatherState << "/" << atmosphere.mergedWeatherStateCount
                << " foggy=" << ((atmosphere.weatherFlags & AtmosphereState::WeatherFoggy) != 0 ? 1 : 0)
                << " fog=" << atmosphere.fogWeakDistance << ".." << atmosphere.fogStrongDistance
                << " cloud_cover=" << atmosphere.cloudCover
                << " night=" << (atmosphere.isNight ? 1 : 0);

            if (const SkyFrameState *pSky = m_outdoorGameView.enhancedSkyFrame(); pSky != nullptr)
            {
                out << " preset=" << pSky->presetName
                    << " theme=" << (pSky->themeName.empty() ? "none" : pSky->themeName)
                    << " haze=" << pSky->fogAmount << " sky_mix=" << pSky->skyMix;
            }

            return commandResult(true, out.str());
        },
        .readOnlyWith = readOnlyConsoleActions(true, {})});

    m_debugConsole.registerCommand({
        .name = "render",
        .description = "Profiling: show or switch outdoor render layers and renderer settings (not saved).",
        .usage = "render [<layer> on|off|toggle] | render lod <-1..3> | render original_sprites off|x1|x2",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            OutdoorGameView::RenderLayers layers = m_outdoorGameView.renderLayers();
            // Layers of the outdoor view, then renderer settings applied like a settings change (not saved).
            const std::vector<std::pair<std::string, bool *>> switches = {
                {"terrain", &layers.terrain}, {"bmodels", &layers.bmodels}, {"sky", &layers.sky},
                {"water", &layers.water}, {"grass", &layers.grass}, {"deco_models", &layers.decorationModels},
                {"deco_sprites", &layers.decorationSprites}, {"actors", &layers.actors},
                {"creature_models", &layers.creatureModels}, {"effects", &layers.effects},
                {"foliage", &m_renderFoliage}, {"instancing", &m_renderInstancing}, {"shadows", &m_settings.shadows},
                {"ao", &m_settings.ambientOcclusion}, {"soft_particles", &m_settings.softParticles},
                {"grading", &m_settings.cinematicGrading},
                {"model_lods", &m_settings.modelLods}, {"lightmaps", &m_settings.lightmaps},
                {"creature_outlines", &m_settings.creatureOutlines},
                {"light_grid", &m_settings.lightGridEnabled},
                {"baked_lamps", &m_settings.bakedLampsEnabled},
                {"surface_materials", &m_settings.surfaceMaterials}, {"surface_parallax", &m_settings.surfaceParallax},
                {"surface_reflections", &m_settings.surfaceReflections},
                {"freeze", &m_renderFreezeWorld}, {"hud", &m_renderHud}, {"undrawn", &m_renderUndrawnFrames}};
            const auto describe = [&]()
            {
                std::ostringstream out;
                for (const auto &[name, pValue] : switches)
                {
                    out << name << '=' << (*pValue ? "on" : "off") << ' ';
                }
                out << "lod=" << m_settings.modelLodOverride
                    << " original_sprites=" << originalSpriteSetId(m_settings.originalMonsterSprites);
                return out.str();
            };
            if (context.args.empty())
            {
                return commandResult(true, describe());
            }
            const std::string layer = toLowerCopy(context.args[0]);
            if (layer == "lod" && context.args.size() == 2)
            {
                const std::optional<int32_t> level = parseInt32Argument(context.args[1]);
                if (!level || *level < -1 || *level > 3)
                {
                    return commandResult(false, "Usage: render lod <-1..3>");
                }
                m_settings.modelLodOverride = *level;
            }
            else if (layer == "original_sprites" && context.args.size() == 2)
            {
                const std::optional<OriginalSpriteSet> set = parseOriginalSpriteSet(toLowerCopy(context.args[1]));
                if (!set)
                {
                    return commandResult(false, "Usage: render original_sprites off|x1|x2");
                }
                m_settings.originalMonsterSprites = *set;
            }
            else
            {
                const auto found = std::find_if(switches.begin(), switches.end(),
                    [&layer](const auto &entry) { return entry.first == layer; });
                const std::string action = context.args.size() == 2 ? toLowerCopy(context.args[1]) : "toggle";
                if (found == switches.end() || context.args.size() > 2
                    || (action != "on" && action != "off" && action != "toggle"))
                {
                    return commandResult(false, "Usage: render [<layer> on|off|toggle] | render lod <-1..3>; " + describe());
                }
                *found->second = action == "toggle" ? !*found->second : action == "on";
            }
            m_outdoorGameView.setRenderLayers(layers);
            m_outdoorGameView.setStaticFoliageVisible(m_renderFoliage);
            m_outdoorGameView.setSkinnedInstancing(m_renderInstancing);
            applyCurrentSettingsToActiveRuntime();
            // Logged so a profiling run can split its per-second frame statistics by configuration.
            std::cout << "[RenderLayers] " << describe() << std::endl;
            return commandResult(true, describe());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "portals",
        .description = "Indoor portal and visibility view: portal faces, drawn sectors, counts, timings (not saved).",
        .usage = "portals [on|off] | portals faces all|traversed|off | portals sectors|readout|gpu|rebuild|log|"
                 "culling on|off|toggle | portals tile <units> | portals stats | portals map",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            IndoorPortalDebugSettings settings = m_indoorRenderer.portalDebugSettings();
            const auto describe = [&]()
            {
                const char *faces = settings.faces == IndoorPortalDebugFaces::All ? "all"
                    : settings.faces == IndoorPortalDebugFaces::Traversed ? "traversed" : "off";
                std::ostringstream out;
                out << "faces=" << faces << " sectors=" << (settings.sectors ? "on" : "off")
                    << " readout=" << (settings.readout ? "on" : "off")
                    << " gpu=" << (settings.gpuPasses ? "on" : "off")
                    << " rebuild=" << (settings.rebuildEveryFrame ? "on" : "off")
                    << " log=" << (settings.log ? "on" : "off") << " tile=" << settings.tileSize
                    << " culling=" << (settings.cullingOff ? "off" : "on");
                return out.str();
            };
            const std::string usage = "Usage: portals [on|off] | portals faces all|traversed|off | "
                "portals sectors|readout|gpu|rebuild|log|culling on|off|toggle | portals tile <units> | "
                "portals stats | portals map";
            if (context.args.empty())
            {
                return commandResult(true, describe());
            }
            const std::string first = toLowerCopy(context.args[0]);
            const std::string second = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : std::string();
            if (context.args.size() == 1 && (first == "on" || first == "off"))
            {
                const bool on = first == "on";
                const float tileSize = settings.tileSize;
                settings = {};
                settings.tileSize = tileSize;
                if (on)
                {
                    settings.faces = IndoorPortalDebugFaces::All;
                    settings.sectors = true;
                    settings.readout = true;
                }
            }
            else if (first == "map" && context.args.size() == 1)
            {
                const std::vector<std::string> lines = m_indoorRenderer.portalDebugSectorSummary();
                for (const std::string &line : lines)
                {
                    std::cout << "[PortalViewSector] " << line << '\n';
                }
                std::cout.flush();
                return commandResult(!lines.empty(), std::to_string(lines.size()) + " sectors written to the log.");
            }
            else if (first == "stats" && context.args.size() == 1)
            {
                const IndoorPortalDebugStats &stats = m_indoorRenderer.portalDebugStats();
                return stats.valid ? commandResult(true, describeIndoorPortalDebugStats(stats))
                                   : commandResult(false, "No indoor frame measured: turn the view on indoors first.");
            }
            else if (first == "faces" && context.args.size() == 2
                && (second == "all" || second == "traversed" || second == "off"))
            {
                settings.faces = second == "all" ? IndoorPortalDebugFaces::All
                    : second == "traversed" ? IndoorPortalDebugFaces::Traversed : IndoorPortalDebugFaces::Off;
            }
            else if (first == "tile" && context.args.size() == 2)
            {
                const std::optional<float> size = parseFloatArgument(context.args[1]);
                if (!size || *size < 64.0f || *size > 65536.0f)
                {
                    return commandResult(false, "Usage: portals tile <64..65536>");
                }
                settings.tileSize = *size;
            }
            else
            {
                bool culling = !settings.cullingOff;
                bool *pSwitch = first == "sectors" ? &settings.sectors : first == "readout" ? &settings.readout
                    : first == "gpu" ? &settings.gpuPasses : first == "rebuild" ? &settings.rebuildEveryFrame
                    : first == "log" ? &settings.log : first == "culling" ? &culling : nullptr;
                const std::string action = context.args.size() == 2 ? second : "toggle";
                if (pSwitch == nullptr || context.args.size() > 2
                    || (action != "on" && action != "off" && action != "toggle"))
                {
                    return commandResult(false, usage + "; " + describe());
                }
                *pSwitch = action == "toggle" ? !*pSwitch : action == "on";
                settings.cullingOff = !culling;
            }
            applyIndoorPortalDebugSettings(settings);
            std::cout << "[PortalViewSettings] " << describe() << std::endl;
            return commandResult(true, describe());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "cls",
        .description = "Clear console output.",
        .usage = "cls",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            m_debugConsole.clearMessages();
            m_debugConsole.addMessage(DebugConsole::MessageKind::Info, "Console cleared.");
            return commandResult(true, "");
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "map",
        .description = "Show current map information.",
        .usage = "map",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();
            std::ostringstream out;
            out << "world=" << m_activeWorldManifest.id
                << " session_map=" << m_gameSession.currentMapFileName();

            if (selectedMap)
            {
                out << " selected=" << selectedMap->map.fileName
                    << " name=\"" << selectedMap->map.name << "\""
                    << " canonical=" << selectedMap->map.canonicalId
                    << " scene=" << (selectedMap->outdoorMapData ? "outdoor" : "indoor")
                    << " local_events=" << (selectedMap->localEventProgram
                        ? selectedMap->localEventProgram->eventIds().size() : 0)
                    << " global_events=" << (selectedMap->globalEventProgram
                        ? selectedMap->globalEventProgram->eventIds().size() : 0);
            }

            return commandResult(true, out.str());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "entrances",
        .description = "The map entrances of this outdoor map (the world's map_entrances) and which the party knows.",
        .usage = "entrances",
        .callback = [this, commandResult](const DebugConsole::CommandContext &)
        {
            const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
            GameplayMinimapState minimapState = {};

            if (pWorldRuntime == nullptr || pWorldRuntime->isIndoorMap()
                || !pWorldRuntime->tryGetGameplayMinimapState(minimapState))
            {
                return commandResult(false, "Entrances are marked on outdoor maps only.");
            }

            const MapEntranceTable &table = m_gameSession.data().mapEntranceTable();
            const std::string mapFileName = toLowerCopy(m_gameSession.currentMapFileName());
            const std::vector<GameplayKnownMapEntrance> known = gameplayKnownMapEntrances(
                table, mapFileName, minimapState, pWorldRuntime->journalMapFullyRevealedCells());
            std::ostringstream out;
            out << mapFileName << ":";

            for (const size_t index : table.entranceIndicesOn(mapFileName))
            {
                const MapEntrance &entrance = table.entries()[index];
                const bool isKnown = std::any_of(known.begin(), known.end(),
                    [index](const GameplayKnownMapEntrance &entry) { return entry.index == index; });
                out << " " << entrance.targetMapFileName << "=" << (isKnown ? "known" : "hidden") << " (\""
                    << entrance.name << "\" at " << int(entrance.x) << " " << int(entrance.y) << ")";
            }

            return commandResult(true, out.str());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "talent",
        .description = "A MAW solo run's talents (docs/solo_action/TALENTS.md): set a rank, forget them, list them.",
        .usage = "talent <id> <rank> | talent learn <id> | talent reset | talent list | talent page | talent use <id>"
                 " | talent clearbar | talent stacks <onslaught stacks> | talent rage <amount> | talent bond <amount>",
        .callback = [this, commandResult, activeParty](const DebugConsole::CommandContext &context)
        {
            const std::vector<std::string> &args = context.args;
            Party *pParty = activeParty();
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
            if (pMember == nullptr)
            {
                return commandResult(false, "no active member");
            }
            if (args.size() == 1 && args[0] == "page")
            {
                GameplayUiController::CharacterScreenState &screen =
                    m_gameSession.gameplayScreenRuntime().characterScreen();
                screen.open = true;
                screen.source = GameplayUiController::CharacterScreenSource::Party;
                screen.sourceIndex = pParty->activeMemberIndex();
                screen.page = GameplayUiController::CharacterPage::Skills;
                screen.talentsView = true;
                screen.talentTab.reset();
                return commandResult(true, "talents page");
            }
            if (!m_gameSession.gameplayScreenRuntime().soloTalents())
            {
                return commandResult(false, "talents exist only in a MAW solo run");
            }
            if (args.size() == 2 && args[0] == "stacks")
            {
                // Onslaught's stacks for review, lasting its 30 s.
                pMember->talentState.onslaughtStacks = std::max(0, std::atoi(args[1].c_str()));
                const TalentDefinition *pOnslaught = soloTalentTable().find("onslaught");
                pMember->talentState.onslaughtSeconds = pMember->talentState.onslaughtStacks > 0 && pOnslaught != nullptr
                    ? pOnslaught->duration
                    : 0.0f;
                return commandResult(true, "onslaught stacks " + std::to_string(pMember->talentState.onslaughtStacks));
            }
            if (args.size() == 2 && args[0] == "rage")
            {
                // The Arms path's rage, set for review and tests (only a character on that path has the bar).
                if (!hasRageBar(soloTalentTable(), *pMember))
                {
                    // An answer, not a console error.
                    return commandResult(true, "no rage bar: the character is not on the Arms path");
                }
                armsRage(*pMember) = std::clamp(
                    float(std::atof(args[1].c_str())), 0.0f, armsRageMaximum(soloTalentTable(), *pMember));
                return commandResult(true, "rage " + std::to_string(int(armsRage(*pMember))));
            }
            if (args.size() == 2 && args[0] == "bond")
            {
                // The Command path's bond meter, set for review and tests (only a hero on that path has it).
                if (!hasBondMeter(soloTalentTable(), *pMember))
                {
                    return commandResult(true, "no bond meter: the character is not on the Command path");
                }
                pMember->talentState.bond =
                    std::clamp(float(std::atof(args[1].c_str())), 0.0f, soloTalentTable().bond().maximum);
                return commandResult(true, "bond " + std::to_string(int(pMember->talentState.bond)));
            }
            if (args.size() == 2 && args[0] == "learn")
            {
                // Learned as the Talents page learns it: points, masteries, the path lock.
                const TalentDefinition *pLearn = soloTalentTable().find(args[1]);
                if (pLearn == nullptr)
                {
                    return commandResult(false, "no talent " + args[1]);
                }
                const std::string refusal = talentLearnRefusal(soloTalentTable(), *pMember, *pLearn);
                if (!learnTalent(soloTalentTable(), *pMember, pLearn->id))
                {
                    // A refusal is an answer, not a console error.
                    return commandResult(true, "refused: " + refusal);
                }
                pParty->refreshDerivedState();
                return commandResult(true,
                    "learned " + pLearn->id + " rank " + std::to_string(talentRank(*pMember, pLearn->id)));
            }
            if (args.size() == 1 && args[0] == "reset")
            {
                resetTalents(*pMember);
                pParty->refreshDerivedState();
                return commandResult(true, "talents forgotten");
            }
            if (args.size() == 1 && args[0] == "clearbar")
            {
                for (size_t slot = 1; slot < ActionBarSlotCount / 2; ++slot)
                {
                    pMember->actionBar[slot] = {};
                }
                return commandResult(true, "bar keys 2-0 cleared");
            }
            if (args.size() == 2 && args[0] == "use")
            {
                const TalentDefinition *pUse = soloTalentTable().find(args[1]);
                if (pUse == nullptr)
                {
                    return commandResult(false, "no talent " + args[1]);
                }
                m_gameSession.gameplayScreenRuntime().interactionState().soloTalentRequested =
                    uint32_t(pUse - soloTalentTable().talents().data());
                return commandResult(true, "using " + args[1]);
            }
            if (args.size() == 1 && args[0] == "list")
            {
                std::ostringstream out;
                const SoloTalentState &state = pMember->talentState;
                for (const TalentDefinition &talent : soloTalentTable().talents())
                {
                    out << talent.id << '=' << talentRank(*pMember, talent.id);
                    const auto cooldown = state.cooldownSeconds.find(talent.id);
                    if (cooldown != state.cooldownSeconds.end() && cooldown->second > 0.0f)
                    {
                        out << " (cooldown " << cooldown->second << " s)";
                    }
                    out << ' ';
                }
                const bool rageFull = armsRage(*pMember) >= armsRageMaximum(soloTalentTable(), *pMember);
                out << "| rage " << int(armsRage(*pMember)) << (rageFull ? " (full)" : " (not full)") << ", phase "
                    << state.phaseSeconds << " s, onslaught " << state.onslaughtStacks
                    << " for " << state.onslaughtSeconds << " s, cheat death " << state.cheatDeathSeconds
                    << " s (cooldown " << state.cheatDeathCooldown << " s)";
                // The Command path: the bond meter, Feeding Frenzy, Mark Prey's monster, Last Stand's cooldown.
                if (hasBondMeter(soloTalentTable(), *pMember))
                {
                    const bool bondFull = state.bond >= soloTalentTable().bond().maximum;
                    out << ", bond " << int(state.bond) << (bondFull ? " (full)" : " (not full)") << ", frenzy "
                        << state.frenzySeconds << " s, mark " << state.markActorId << " for " << state.markSeconds
                        << " s, last stand cooldown " << talentCooldownRemaining(*pMember, "last_stand") << " s";
                }
                // What the two pack talents count now, each within its own reach.
                if (const MawRules *pMawRules = m_gameSession.mawRules())
                {
                    out << ", outnumbered counts " << pMawRules->outnumberedMonsters() << ", battle frenzy counts "
                        << pMawRules->battleFrenzyMonsters();
                }
                return commandResult(true, out.str());
            }
            // A keystone is bound (1) or unbound (0) directly, whatever the level's slots.
            if (const TalentDefinition *pKeystone = args.size() == 2 ? soloTalentTable().findKeystone(args[0]) : nullptr)
            {
                pMember->talentRanks.erase(pKeystone->id);
                if (std::stoi(args[1]) > 0)
                {
                    pMember->talentRanks[pKeystone->id] = 1;
                }
                return commandResult(true, pKeystone->id + (hasKeystone(*pMember, pKeystone->id) ? " bound" : " unbound"));
            }
            const TalentDefinition *pTalent = args.size() == 2 ? soloTalentTable().find(args[0]) : nullptr;
            if (pTalent == nullptr)
            {
                return commandResult(false, "usage: talent <id or keystone> <rank> | talent reset | talent list");
            }
            const int rank = std::clamp(std::stoi(args[1]), 0, pTalent->maxRank);
            // Set directly (no points, no locks); an active goes on the first free key as learning puts it.
            pMember->talentRanks.erase(pTalent->id);
            if (rank > 0)
            {
                pMember->talentRanks[pTalent->id] = uint16_t(rank);
                const uint32_t index = uint32_t(pTalent - soloTalentTable().talents().data());
                const bool placed = std::any_of(pMember->actionBar.begin(), pMember->actionBar.end(),
                    [index](const ActionBarSlot &slot)
                    { return slot.kind == ActionBarSlotKind::Talent && slot.id == index; });
                for (size_t slot = 0; pTalent->kind == TalentKind::Active && !placed && slot < ActionBarSlotCount / 2;
                     ++slot)
                {
                    if (pMember->actionBar[slot].kind == ActionBarSlotKind::Empty)
                    {
                        pMember->actionBar[slot] = {ActionBarSlotKind::Talent, index, {}};
                        break;
                    }
                }
            }
            pParty->refreshDerivedState();
            return commandResult(true, pTalent->id + " rank " + std::to_string(talentRank(*pMember, pTalent->id)));
        }});

    m_debugConsole.registerCommand({
        .name = "viewmodel",
        .description = "Prototype first-person view model: hold a clip, override the kit, list clips.",
        .usage = "viewmodel pose <clip> <seconds> | viewmodel pose off | viewmodel kit <set> <weapon|none> "
            "| viewmodel kit dual <weapon> <off-hand weapon> | viewmodel kit auto | viewmodel clips | "
            "viewmodel trace on|off | "
            "viewmodel path <clip> <file.json> [samples] | viewmodel held <icon> | viewmodel weapons oblivion|ours | "
            "viewmodel tier <n|auto> | viewmodel equip <main item id|0> <off-hand item id|0> [bow item id|0]",
        .callback = [this, commandResult, activeParty](const DebugConsole::CommandContext &context)
        {
            const std::vector<std::string> &args = context.args;
            // viewmodel equip <main> <off> [bow]: put items straight into the active member's hands (and bow slot),
            // skipping the equip rules (captures of dual wielding and crossbows, docs/solo_action/WEAPONS.md); 0
            // empties a hand. With nothing in the main hand the member draws the bow.
            if ((args.size() == 3 || args.size() == 4) && args[0] == "equip")
            {
                Party *pParty = activeParty();
                Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
                const ItemTable *pItems = m_gameSession.gameplayScreenRuntime().itemTable();
                const std::optional<int32_t> mainId = parseInt32Argument(args[1]);
                const std::optional<int32_t> offId = parseInt32Argument(args[2]);
                const std::optional<int32_t> bowId = args.size() == 4 ? parseInt32Argument(args[3]) : std::nullopt;
                const auto known = [pItems](const std::optional<int32_t> &id)
                {
                    return id && *id >= 0 && (*id == 0 || pItems->get(uint32_t(*id)) != nullptr);
                };
                if (pMember == nullptr || pItems == nullptr || !known(mainId) || !known(offId)
                    || (args.size() == 4 && !known(bowId)))
                {
                    return commandResult(false,
                        "Usage: viewmodel equip <main item id|0> <off-hand item id|0> [bow item id|0]");
                }
                pMember->equipment.mainHand = uint32_t(*mainId);
                pMember->equipment.offHand = uint32_t(*offId);
                pMember->equipmentRuntime.mainHand = {};
                pMember->equipmentRuntime.offHand = {};
                if (bowId)
                {
                    pMember->equipment.bow = uint32_t(*bowId);
                    pMember->equipmentRuntime.bow = {};
                }
                pParty->refreshDerivedState();
                return commandResult(true, "main hand " + args[1] + ", off hand " + args[2]
                    + (bowId ? ", bow " + args[3] : std::string()));
            }
            if (args.size() == 3 && args[0] == "pose")
            {
                return activeViewModel().holdPose(args[1], std::stof(args[2]))
                    ? commandResult(true, "holding " + args[1] + " at " + args[2])
                    : commandResult(false, "no clip " + args[1]);
            }
            if (args.size() == 2 && args[0] == "pose" && args[1] == "off")
            {
                activeViewModel().releasePose();
                return commandResult(true, "pose released");
            }
            if (args.size() == 2 && args[0] == "kit" && args[1] == "auto")
            {
                activeViewModel().overrideKit(std::nullopt);
                return commandResult(true, "kit follows the active member");
            }
            // A fourth word after a non-dual kit (older tours' shield flag) is ignored: no shield is shown.
            if ((args.size() == 3 || args.size() == 4) && args[0] == "kit" && (args[1] != "dual" || args.size() == 4))
            {
                FirstPersonViewModel::Kit kit;
                const std::string &set = args[1];
                kit.set = set == "onehand" ? FirstPersonViewModel::WeaponSet::OneHand
                    : set == "twohand" ? FirstPersonViewModel::WeaponSet::TwoHand
                    : set == "staff" ? FirstPersonViewModel::WeaponSet::Staff
                    : set == "bow" ? FirstPersonViewModel::WeaponSet::Bow
                    : set == "crossbow" ? FirstPersonViewModel::WeaponSet::Crossbow
                    : set == "blaster" ? FirstPersonViewModel::WeaponSet::Blaster
                    : set == "rifle" ? FirstPersonViewModel::WeaponSet::BlasterRifle
                    : set == "pole" ? FirstPersonViewModel::WeaponSet::Pole
                    : FirstPersonViewModel::WeaponSet::HandToHand;
                kit.weapon = args[2] == "none" ? std::string() : args[2];
                // viewmodel kit dual <main weapon> <off-hand weapon>: dual wielding the two templates, heavy when
                // either is a two-handed one (a MAW Minotaur's axes).
                if (set == "dual")
                {
                    kit.set = FirstPersonViewModel::WeaponSet::Dual;
                    kit.offWeapon = args[3];
                    kit.heavy = kit.weapon == "w_battleaxe.glb" || kit.weapon == "w_claymore.glb"
                        || kit.weapon == "w_warhammer.glb" || kit.offWeapon == "w_battleaxe.glb"
                        || kit.offWeapon == "w_claymore.glb" || kit.offWeapon == "w_warhammer.glb";
                }
                m_firstPersonViewModel.overrideKit(kit);
                return commandResult(true, "kit " + set + " " + args[2] + (set == "dual" ? " " + args[3] : ""));
            }
            if (args.size() == 1 && args[0] == "clips")
            {
                return commandResult(true, activeViewModel().clipList());
            }
            // Hold one icon's ground model as the active member's weapon (or shield, or bow): the contact sheets.
            if (args.size() == 2 && args[0] == "held")
            {
                const ItemTable *pItems = m_gameSession.gameplayScreenRuntime().itemTable();
                if (pItems == nullptr)
                {
                    return commandResult(false, "no item table");
                }
                const std::string icon = toLowerCopy(args[1]);
                const ItemDefinition *pFound = nullptr;
                for (const ItemDefinition &item : pItems->entries())
                {
                    if (toLowerCopy(item.iconName) == icon && pItems->hasGroundModel(item.itemId))
                    {
                        pFound = &item;
                        break;
                    }
                }
                if (pFound == nullptr)
                {
                    return commandResult(false, "no item with a ground model has icon " + args[1]);
                }
                const std::string &model = pItems->groundModel(pFound->itemId).model;
                if (pFound->skillGroup == "Shield")
                {
                    return commandResult(false, "shields are not shown in first person");
                }
                FirstPersonViewModel::Kit kit = pFound->skillGroup == "Bow"
                    ? FirstPersonViewModel::kitForBow(m_firstPersonViewModel.heldKind(icon))
                    : FirstPersonViewModel::kitForHeldKind(
                        FirstPersonViewModel::kitFor(pFound->skillGroup, pFound->equipStat == "Weapon2"),
                        m_firstPersonViewModel.heldKind(icon));
                kit.heldModel = model;
                kit.heldIcon = icon;
                m_firstPersonViewModel.overrideKit(kit);
                return commandResult(true, "holding " + pFound->name + " (" + icon + ")");
            }
            if (args.size() == 2 && args[0] == "weapons" && (args[1] == "oblivion" || args[1] == "ours"))
            {
                m_firstPersonViewModel.useTemplateWeapons(args[1] == "oblivion");
                return commandResult(true, "held weapons " + args[1]);
            }
            // viewmodel tier <n|auto>: every weapon template drawn in skin tier n (0: the plain template), or each
            // item's own tier.
            if (args.size() == 2 && args[0] == "tier")
            {
                if (args[1] == "auto")
                {
                    m_firstPersonViewModel.forceSkinTier(std::nullopt);
                    return commandResult(true, "skin tier follows the item");
                }
                if (args[1].size() != 1 || args[1][0] < '0' || args[1][0] > '9')
                {
                    return commandResult(false, "Usage: viewmodel tier <0-9|auto>");
                }
                m_firstPersonViewModel.forceSkinTier(uint8_t(args[1][0] - '0'));
                return commandResult(true, "skin tier " + args[1]);
            }
            if (args.size() == 2 && args[0] == "trace")
            {
                activeViewModel().setTrace(args[1] == "on");
                return commandResult(true, "trace " + args[1]);
            }
            if (args.size() == 2 && args[0] == "fx")
            {
                // viewmodel fx <school|off>: a held pose shows the casting glow in the school's colour.
                if (args[1] == "off")
                {
                    activeViewModel().setFxPreview(std::nullopt);
                }
                else
                {
                    activeViewModel().setFxPreview(FirstPersonViewModel::schoolColor(args[1]));
                }
                return commandResult(true, "fx " + args[1]);
            }
            if ((args.size() == 3 || args.size() == 4) && args[0] == "path")
            {
                // viewmodel path <clip> <absolute file.json> [samples]: the clip's blade, hilt and hand screen paths.
                const std::string json = activeViewModel().pathJson(args[1], args.size() == 4 ? std::stoi(args[3]) : 61);
                if (json.empty())
                {
                    return commandResult(false, "no clip " + args[1]);
                }
                std::ofstream file(args[2]);
                file << json << '\n';
                return commandResult(bool(file), (file ? "wrote " : "could not write ") + args[2]);
            }
            return commandResult(false, "Usage: viewmodel pose <clip> <seconds> | pose off | kit <set> <weapon|none> "
                "| kit dual <weapon> <off-hand weapon> | kit auto | clips");
        },
        // Equipping items changes the game; the rest only shows the arms.
        .readOnlyWith = [](const std::vector<std::string> &args) { return args.empty() || args[0] != "equip"; }});

    m_debugConsole.registerCommand({
        .name = "loc",
        .description = "Show current party position and heading.",
        .usage = "loc",
        .callback = [activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            if (!context.args.empty())
            {
                return commandResult(false, "Usage: loc");
            }

            IGameplayWorldRuntime *pWorldRuntime = activeGameplayWorld();

            if (pWorldRuntime == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            const ConsolePartyPose pose = consolePartyPose(*pWorldRuntime);
            std::ostringstream out;
            out << std::fixed << std::setprecision(3)
                << "map=\"" << pWorldRuntime->mapName() << '"'
                << " position=(" << pose.x
                << ", " << pose.y
                << ", " << pose.footZ << ')'
                << " heading_yaw_units=" << pose.headingYawUnits
                << " heading_degrees=" << pose.headingDegrees
                << " yaw_radians=" << pose.yawRadians
                << " pitch_degrees=" << pose.pitchDegrees;
            return commandResult(true, out.str());
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "pin",
        .description = "Pin a note for the Map Studio: the pose, the text and a screenshot into the pin inbox.",
        .usage = "pin <text>",
        .callback = [this, activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: pin <text>");
            }

            IGameplayWorldRuntime *pWorldRuntime = activeGameplayWorld();

            if (pWorldRuntime == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            std::string text;

            for (const std::string &word : context.args)
            {
                text += (text.empty() ? "" : " ") + word;
            }

            const ConsolePartyPose pose = consolePartyPose(*pWorldRuntime);
            GamePin pin;
            pin.text = text;
            pin.mapFileName = m_gameSession.currentMapFileName();
            pin.worldId = worldIdOfMap(pin.mapFileName);
            pin.x = pose.x;
            pin.y = pose.y;
            pin.z = pose.footZ;
            pin.yawRadians = pose.yawRadians;
            pin.pitchDegrees = pose.pitchDegrees;
            pin.headingYawUnits = pose.headingYawUnits;
            const std::time_t now = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
            const std::tm *pLocalTime = std::localtime(&now);

            if (pLocalTime == nullptr)
            {
                return commandResult(false, "No local time.");
            }

            const std::tm localTime = *pLocalTime;
            pin.created = pinTimestamp(localTime);

            // A map the Map Studio installed has <stem>.studio.yml beside it: its project goes into the pin.
            const std::string studioPath = "worlds/" + pin.worldId + "/maps/"
                + std::filesystem::path(pin.mapFileName).stem().string() + ".studio.yml";

            if (const std::optional<std::string> studioText = m_pAssetFileSystem->readTextFile(studioPath))
            {
                std::string studioError;
                pin.studio = parseStudioMapFile(*studioText, studioError);

                if (!pin.studio)
                {
                    m_debugConsole.addMessage(
                        DebugConsole::MessageKind::Error, studioPath + " ignored: " + studioError);
                }
            }

            std::string error;
            const std::optional<std::filesystem::path> pinPath = writeGamePin(
                m_settings.pinInboxPath, pinFileStem(localTime, pin.mapFileName), pin, error);

            if (!pinPath)
            {
                return commandResult(false, "Pin not written: " + error);
            }

            // The picture is the view without the console, from the next frame (as `screenshot`).
            m_debugConsole.setEnabled(false);
            std::filesystem::path picturePath = *pinPath;
            picturePath.replace_extension(".png");
            m_screenshotCaptureService.requestCapture(
                picturePath,
                [this](bool success, const std::string &message)
                {
                    if (!success)
                    {
                        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Pin picture: " + message);
                    }
                });
            return commandResult(true, "Pinned: " + text + " (" + pinPath->string() + ")");
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "goto",
        .description = "Jump directly to a map by merged map id.",
        .usage = "goto <map-id> [x y z direction-yaw-units]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: goto <map-id> [x y z direction-yaw-units]");
            }

            const std::optional<int32_t> mapId = parseInt32Argument(context.args[0]);

            if (!mapId || *mapId <= 0)
            {
                return commandResult(false, "Invalid map id.");
            }

            if (m_gameDataLoader.getMapStats().findById(static_cast<uint32_t>(*mapId)) == nullptr)
            {
                return commandResult(false, "Unknown map id.");
            }

            PendingDebugMapJump pendingJump = {};
            pendingJump.mapId = *mapId;

            if (context.args.size() != 1 && context.args.size() != 5)
            {
                return commandResult(false, "Usage: goto <map-id> [x y z direction-yaw-units]");
            }

            if (context.args.size() == 5)
            {
                std::optional<int32_t> x = parseInt32Argument(context.args[1]);
                std::optional<int32_t> y = parseInt32Argument(context.args[2]);
                std::optional<int32_t> z = parseInt32Argument(context.args[3]);
                std::optional<int32_t> direction = parseInt32Argument(context.args[4]);

                if (!x || !y || !z || !direction)
                {
                    return commandResult(false, "Invalid map start coordinates.");
                }

                pendingJump.start = DebugMapJumpStart{
                    .x = *x,
                    .y = *y,
                    .z = *z,
                    .directionYawUnits = *direction,
                };
            }

            m_pendingDebugMapJump = pendingJump;
            return commandResult(true, "Queued map jump " + std::to_string(*mapId));
        }});

    m_debugConsole.registerCommand({
        .name = "cinematic",
        .description = "Play, skip or list the map's cinematics, or shake the camera.",
        .usage = "cinematic list | play <id> [doneEventId] | load <file> | skip | shake <intensity> <seconds>",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? "list" : context.args[0];
            CinematicRuntime &cinematic = m_gameSession.cinematicRuntime();

            if (action == "list")
            {
                const std::optional<CinematicLibrary> &library = m_gameSession.mapCinematics();
                std::string text = library ? "Cinematics:" : "This map has no cinematics.";

                for (size_t index = 0; library && index < library->cinematics.size(); ++index)
                {
                    const CinematicDefinition &definition = library->cinematics[index];
                    text += " " + definition.id + " (" + std::to_string(int(std::lround(definition.durationSeconds)))
                        + " s)";
                }

                if (cinematic.active())
                {
                    text += "; playing " + cinematic.activeId() + " at " + std::to_string(cinematic.elapsedSeconds())
                        + " s";
                }

                return commandResult(true, text);
            }

            if (action == "play" && context.args.size() >= 2)
            {
                std::optional<int32_t> doneEventId = 0;

                if (context.args.size() >= 3)
                {
                    doneEventId = parseInt32Argument(context.args[2]);
                }

                if (!doneEventId || *doneEventId < 0 || *doneEventId > 65535)
                {
                    return commandResult(false, "Invalid done event id.");
                }

                const bool started = m_gameSession.playCinematic(context.args[1], uint16_t(*doneEventId));
                return commandResult(started, started ? "Playing " + context.args[1] : "No such cinematic.");
            }

            // A cinematics file from anywhere (trailer cameras, tests): its cinematics join the map's, replacing those
            // of the same id, until the map is left.
            if (action == "load" && context.args.size() >= 2)
            {
                std::ifstream file(context.args[1], std::ios::binary);
                std::stringstream text;
                text << file.rdbuf();

                if (!file)
                {
                    return commandResult(false, "Cannot read " + context.args[1]);
                }

                std::string error;
                std::optional<CinematicLibrary> loaded = parseCinematicLibrary(text.str(), error);

                if (!loaded)
                {
                    return commandResult(false, context.args[1] + ": " + error);
                }

                CinematicLibrary library = m_gameSession.mapCinematics().value_or(CinematicLibrary{});

                for (CinematicDefinition &definition : loaded->cinematics)
                {
                    std::erase_if(library.cinematics, [&definition](const CinematicDefinition &existing)
                        { return existing.id == definition.id; });
                    library.cinematics.push_back(std::move(definition));
                }

                const size_t count = loaded->cinematics.size();
                m_gameSession.setMapCinematics(std::move(library));
                return commandResult(true, "Loaded " + std::to_string(count) + " cinematics from " + context.args[1]);
            }

            if (action == "skip")
            {
                IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
                EventRuntimeState *pEvents = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

                if (!cinematic.active() || pEvents == nullptr)
                {
                    return commandResult(false, "No cinematic is playing.");
                }

                pEvents->pendingCinematicSkip = true;
                return commandResult(true, "Skipping " + cinematic.activeId());
            }

            if (action == "shake" && context.args.size() >= 3)
            {
                const std::optional<float> intensity = parseFloatArgument(context.args[1]);
                const std::optional<float> seconds = parseFloatArgument(context.args[2]);

                if (!intensity || !seconds || *intensity <= 0.0f || *seconds <= 0.0f)
                {
                    return commandResult(false, "Usage: cinematic shake <intensity> <seconds>");
                }

                cinematic.shake().start(*intensity, *seconds);
                return commandResult(true, "Shaking.");
            }

            return commandResult(false,
                "Usage: cinematic list | play <id> [doneEventId] | load <file> | skip | shake <intensity> <seconds>");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"list"})});

    m_debugConsole.registerCommand({
        .name = "video",
        .description = "Record the frames into a video file through ffmpeg, on a fixed frame step (no sound).",
        .usage = "video start <path.mp4> [fps] | stop | status",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? "status" : toLowerCopy(context.args[0]);

            if (action == "start" && context.args.size() >= 2)
            {
                const std::optional<int32_t> fps =
                    context.args.size() >= 3 ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(60);
                std::string error;

                if (!fps || *fps < 1 || !m_videoCapture.start(context.args[1], uint32_t(*fps), error))
                {
                    return commandResult(false, fps ? error : "Invalid frames per second.");
                }

                m_engineApplication.setFixedFrameSeconds(1.0f / float(*fps));
                return commandResult(true, m_videoCapture.status());
            }

            if (action == "stop")
            {
                m_videoCapture.stop();
                m_engineApplication.setFixedFrameSeconds(0.0f);
                return commandResult(true, m_videoCapture.status());
            }

            if (action == "status")
            {
                return commandResult(true, m_videoCapture.status());
            }

            return commandResult(false, "Usage: video start <path.mp4> [fps] | stop | status");
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"start", "stop", "status"})});

    m_debugConsole.registerCommand({
        .name = "event",
        .description = "Execute a map event by id.",
        .usage = "event <id>",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: event <id>");
            }

            const std::optional<int32_t> eventId = parseInt32Argument(context.args[0]);

            if (!eventId || *eventId < 0 || *eventId > 65535)
            {
                return commandResult(false, "Invalid event id.");
            }

            if (m_pMapSceneRuntime == nullptr || m_pMapSceneRuntime->eventRuntimeState() == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();

            if (!selectedMap)
            {
                return commandResult(false, "No selected map.");
            }

            EventRuntime eventRuntime(&m_gameDataLoader.getHouseTable(), &m_gameDataLoader.getNpcDialogTable());
            const bool executed = eventRuntime.executeEventById(
                selectedMap->localEventProgram,
                selectedMap->globalEventProgram,
                static_cast<uint16_t>(*eventId),
                *m_pMapSceneRuntime->eventRuntimeState(),
                &m_pMapSceneRuntime->party(),
                m_pMapSceneRuntime->sceneEventContext());
            return commandResult(executed, executed ? "Executed event " + std::to_string(*eventId) : "Event failed.");
        }});

    m_debugConsole.registerCommand({
        .name = "lua",
        .description = "Run a line of Lua as an event of the current map (event support loaded).",
        .usage = "lua <code>",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: lua <code>");
            }
            if (m_pMapSceneRuntime == nullptr || m_pMapSceneRuntime->eventRuntimeState() == nullptr
                || m_pAssetFileSystem == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }
            std::string source;
            for (const std::string &arg : context.args)
            {
                source += (source.empty() ? "" : " ") + arg;
            }
            // The code as one global event after the event support every map script has (as a scenario's lua_event).
            constexpr uint16_t ConsoleLuaEventId = 65535;
            const std::string text = m_pAssetFileSystem->readTextFile("scripts/common/event_support.lua").value_or("")
                + "\n\nRegisterGlobalEvent(" + std::to_string(ConsoleLuaEventId) + ", \"console\", function()\n"
                + source + "\nend)\n";
            std::string error;
            const std::optional<ScriptedEventProgram> program =
                ScriptedEventProgram::loadFromLuaText(text, "@console_lua", ScriptedEventScope::Global, error);
            if (!program)
            {
                return commandResult(false, "Lua does not load: " + error);
            }
            EventRuntime eventRuntime(&m_gameDataLoader.getHouseTable(), &m_gameDataLoader.getNpcDialogTable());
            const bool executed = eventRuntime.executeEventById(std::nullopt, program, ConsoleLuaEventId,
                *m_pMapSceneRuntime->eventRuntimeState(), &m_pMapSceneRuntime->party(),
                m_pMapSceneRuntime->sceneEventContext());
            return commandResult(executed, executed ? "Lua ran." : "Lua failed (see the log).");
        }});

    m_debugConsole.registerCommand({
        .name = "destructible",
        .description = "Damage or destroy a scene destructible (docs/INDOOR_DESTRUCTIBLES.md) by its id.",
        .usage = "destructible <id> destroy | destructible <id> damage <amount> | destructible <id> state",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::optional<int32_t> id = !context.args.empty() ? parseInt32Argument(context.args[0]) : std::nullopt;
            const std::string action = context.args.size() >= 2 ? toLowerCopy(context.args[1]) : "";
            const std::optional<int32_t> amount =
                context.args.size() >= 3 ? parseInt32Argument(context.args[2]) : std::nullopt;

            if (!id || *id < 0 || (action != "destroy" && action != "state" && (action != "damage" || !amount)))
            {
                return commandResult(false,
                    "Usage: destructible <id> destroy | destructible <id> damage <amount> | destructible <id> state");
            }

            // Its saved state: hp and standing or broken; "untouched" before anything has hit it.
            if (action == "state")
            {
                const EventRuntimeState *pState =
                    m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;

                if (pState == nullptr)
                {
                    return commandResult(false, "No active map runtime.");
                }

                const auto stateIt = pState->destructibles.find(static_cast<uint32_t>(*id));

                if (stateIt == pState->destructibles.end())
                {
                    return commandResult(true, "Destructible " + std::to_string(*id) + ": untouched");
                }

                return commandResult(true, "Destructible " + std::to_string(*id) + ": hp "
                    + std::to_string(stateIt->second.hp) + (stateIt->second.destroyed ? ", broken" : ", standing"));
            }

            ISceneEventContext *pContext =
                m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->sceneEventContext() : nullptr;

            if (pContext == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            const bool changed = action == "destroy"
                ? pContext->destroyDestructible(static_cast<uint32_t>(*id))
                : pContext->damageDestructible(static_cast<uint32_t>(*id), *amount);
            return commandResult(changed, changed ? "Destructible " + std::to_string(*id) + ": " + action
                                                  : "Nothing changed (no such destructible, or already broken).");
        },
        .readOnlyWith = [](const std::vector<std::string> &args)
            {
                return args.size() == 2 && toLowerCopy(args[1]) == "state";
            }});

    m_debugConsole.registerCommand({
        .name = "qbit",
        .description = "Inspect or mutate party quest bits.",
        .usage = "qbit get|set|clear <id> [id...] | qbit dump [active|all|filter]",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: qbit get|set|clear <id> [id...] | qbit dump [active|all|filter]");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "dump")
            {
                const std::string filter = context.args.size() >= 2 ? lowerSearchText(context.args[1]) : "active";
                const bool activeOnly = filter.empty() || filter == "active";
                const bool allRows = filter == "all";
                const Party::Snapshot snapshot = pParty->snapshot();
                const std::vector<JournalQuestEntry> &questEntries =
                    m_gameSession.data().journalQuestTable().entries();
                std::set<uint32_t> qbitIds;
                std::ostringstream out;
                size_t emitted = 0;

                out << "QBits";

                if (activeOnly)
                {
                    out << " active";
                }
                else if (!allRows)
                {
                    out << " matching '" << context.args[1] << "'";
                }

                out << ":\n";

                if (activeOnly)
                {
                    qbitIds.insert(snapshot.campaign.questBits.begin(), snapshot.campaign.questBits.end());
                }
                else
                {
                    for (const JournalQuestEntry &entry : questEntries)
                    {
                        if (!allRows)
                        {
                            const std::string haystack = journalQuestEntrySearchText(entry.qbitId, &entry);

                            if (haystack.find(filter) == std::string::npos)
                            {
                                continue;
                            }
                        }

                        qbitIds.insert(entry.qbitId);
                    }

                    for (uint32_t qbitId : snapshot.campaign.questBits)
                    {
                        if (allRows)
                        {
                            qbitIds.insert(qbitId);
                            continue;
                        }

                        const JournalQuestEntry *pEntry = findJournalQuestEntry(questEntries, qbitId);
                        const std::string haystack = journalQuestEntrySearchText(qbitId, pEntry);

                        if (haystack.find(filter) != std::string::npos)
                        {
                            qbitIds.insert(qbitId);
                        }
                    }
                }

                for (uint32_t qbitId : qbitIds)
                {
                    if (qbitId == 0)
                    {
                        continue;
                    }

                    const bool isActive = snapshot.campaign.questBits.contains(qbitId);

                    if (activeOnly && !isActive)
                    {
                        continue;
                    }

                    const JournalQuestEntry *pEntry = findJournalQuestEntry(questEntries, qbitId);
                    out << qbitId << " [" << (isActive ? "set" : "clear") << "] "
                        << journalQuestEntryDetails(pEntry) << '\n';
                    ++emitted;

                    if (emitted >= 120)
                    {
                        out << "... truncated\n";
                        break;
                    }
                }

                if (emitted == 0)
                {
                    out << "<none>";
                }

                return commandResult(true, out.str());
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: qbit get|set|clear <id> [id...] | qbit dump [active|all|filter]");
            }

            std::vector<uint32_t> qbitIds;
            qbitIds.reserve(context.args.size() - 1);

            for (size_t argumentIndex = 1; argumentIndex < context.args.size(); ++argumentIndex)
            {
                const std::optional<int32_t> qbitId = parseInt32Argument(context.args[argumentIndex]);

                if (!qbitId || *qbitId < 0)
                {
                    return commandResult(false, "Invalid qbit id: " + context.args[argumentIndex]);
                }

                qbitIds.push_back(static_cast<uint32_t>(*qbitId));
            }

            const auto formatQBitResults =
                [pParty](const std::vector<uint32_t> &ids) -> std::string
                {
                    std::ostringstream out;

                    for (size_t index = 0; index < ids.size(); ++index)
                    {
                        const uint32_t id = ids[index];

                        if (index != 0)
                        {
                            out << ", ";
                        }

                        out << "qbit " << id << "=" << boolString(pParty->campaign().hasQuestBit(id));
                    }

                    return out.str();
                };

            if (action == "get")
            {
                return commandResult(true, formatQBitResults(qbitIds));
            }

            if (action == "set")
            {
                for (uint32_t id : qbitIds)
                {
                    pParty->campaign().setQuestBit(id, true);
                }

                return commandResult(true, formatQBitResults(qbitIds));
            }

            if (action == "clear")
            {
                for (uint32_t id : qbitIds)
                {
                    pParty->campaign().setQuestBit(id, false);
                }

                return commandResult(true, formatQBitResults(qbitIds));
            }

            return commandResult(false, "Usage: qbit get|set|clear <id> [id...] | qbit dump [active|all|filter]");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get", "dump"})});

    m_debugConsole.registerCommand({
        .name = "ledger",
        .description = "Inspect or give the party's Ledgers of Teachers (a continent id: 1 Jadame, 2 Antagarich, 3 Enroth, "
            "5 Chedian, 6 Xeen).",
        .usage = "ledger get | ledger set <continent|all>",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            const std::string action = context.args.empty() ? "get" : toLowerCopy(context.args[0]);
            const TrainerDirectory &directory = m_gameSession.data().trainerDirectory();
            std::vector<uint32_t> continents;

            if (action != "get")
            {
                if (action != "set" || context.args.size() != 2)
                {
                    return commandResult(false, "Usage: ledger get | ledger set <continent|all>");
                }

                if (toLowerCopy(context.args[1]) == "all")
                {
                    for (const TrainerContinent &continent : directory.continents())
                    {
                        continents.push_back(continent.id);
                    }
                }
                else if (const std::optional<int32_t> continent = parseInt32Argument(context.args[1]);
                         continent && directory.cardContinent(uint32_t(*continent)))
                {
                    continents.push_back(*directory.cardContinent(uint32_t(*continent)));
                }
                else
                {
                    return commandResult(false, "Unknown continent: " + context.args[1]);
                }
            }

            // Setting one as a purchase would: the ledger and the continent's teacher notes (no gold taken).
            for (uint32_t continent : continents)
            {
                pParty->addTeacherLedger(continent);

                for (uint32_t autonoteId :
                    m_gameSession.data().trainerDirectory().forParty(*pParty).continentAutonotes(continent))
                {
                    pParty->campaign().setAutonote(autonoteId, true);
                }
            }

            std::ostringstream out;

            for (const TrainerContinent &continent : directory.continents())
            {
                out << continent.name << "=" << (pParty->hasTeacherLedger(continent.id) ? "bought" : "-") << ' ';
            }

            return commandResult(true, out.str());
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"get"})});

    m_debugConsole.registerCommand({
        .name = "autonote",
        .description = "Inspect or mutate the party's journal autonotes.",
        .usage = "autonote get|set|clear <id> [id...] | autonote all",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string usage = "Usage: autonote get|set|clear <id> [id...] | autonote all";
            Party *pParty = activeParty();

            if (context.args.empty() || pParty == nullptr)
            {
                return commandResult(false, pParty == nullptr ? "No active party." : usage);
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "all")
            {
                const std::vector<JournalAutonoteEntry> &entries = m_gameSession.data().journalAutonoteTable().entries();

                for (const JournalAutonoteEntry &entry : entries)
                {
                    pParty->campaign().setAutonote(entry.id, true);
                }

                return commandResult(true, "Unlocked " + std::to_string(entries.size()) + " autonotes.");
            }

            if ((action != "get" && action != "set" && action != "clear") || context.args.size() < 2)
            {
                return commandResult(false, usage);
            }

            std::ostringstream out;

            for (size_t argumentIndex = 1; argumentIndex < context.args.size(); ++argumentIndex)
            {
                const std::optional<int32_t> autonoteId = parseInt32Argument(context.args[argumentIndex]);

                if (!autonoteId || *autonoteId <= 0)
                {
                    return commandResult(false, "Invalid autonote id: " + context.args[argumentIndex]);
                }

                if (action != "get")
                {
                    pParty->campaign().setAutonote(uint32_t(*autonoteId), action == "set");
                }

                const bool noted = pParty->campaign().hasAutonote(uint32_t(*autonoteId));
                out << *autonoteId << " [" << (noted ? "set" : "clear") << "]\n";
            }

            return commandResult(true, out.str());
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get"})});

    m_debugConsole.registerCommand({
        .name = "npc",
        .description = "Inspect or mutate NPC debug state.",
        .usage = "npc greeting get|reset|set <npc-id> [greeting-id]",
        .callback = [this, activeParty, activeEventRuntimeState, commandResult](
            const DebugConsole::CommandContext &context)
        {
            if (context.args.size() < 3 || toLowerCopy(context.args[0]) != "greeting")
            {
                return commandResult(false, "Usage: npc greeting get|reset|set <npc-id> [greeting-id]");
            }

            const std::string action = toLowerCopy(context.args[1]);
            const std::optional<int32_t> parsedNpcId = parseInt32Argument(context.args[2]);

            if (!parsedNpcId || *parsedNpcId < 0)
            {
                return commandResult(false, "Invalid npc id.");
            }

            const uint32_t npcId = static_cast<uint32_t>(*parsedNpcId);
            const NpcEntry *pNpc = m_gameDataLoader.getNpcDialogTable().getNpc(npcId);

            if (pNpc == nullptr)
            {
                return commandResult(false, "Unknown npc id.");
            }

            Party *pParty = activeParty();
            EventRuntimeState *pRuntimeState = activeEventRuntimeState();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            const Party::Snapshot partySnapshot = pParty->snapshot();
            uint32_t greetingId = pNpc->greetId;
            uint32_t displayCount = 0;
            const char *pSource = "base";

            const std::unordered_map<uint32_t, uint32_t>::const_iterator runtimeGreetingIt =
                pRuntimeState != nullptr ? pRuntimeState->npcGreetingOverrides.find(npcId)
                                         : std::unordered_map<uint32_t, uint32_t>::const_iterator();

            if (pRuntimeState != nullptr && runtimeGreetingIt != pRuntimeState->npcGreetingOverrides.end())
            {
                greetingId = runtimeGreetingIt->second;
                pSource = "runtime override";
            }
            else
            {
                const std::unordered_map<uint32_t, uint32_t>::const_iterator partyGreetingIt =
                    partySnapshot.campaign.npcGreetingOverrides.find(npcId);

                if (partyGreetingIt != partySnapshot.campaign.npcGreetingOverrides.end())
                {
                    greetingId = partyGreetingIt->second;
                    pSource = "party override";
                }
            }

            const std::unordered_map<uint32_t, uint32_t> *pDisplayCounts =
                pRuntimeState != nullptr ? &pRuntimeState->npcGreetingDisplayCounts
                                         : &partySnapshot.campaign.npcGreetingDisplayCounts;
            const std::unordered_map<uint32_t, uint32_t>::const_iterator displayIt = pDisplayCounts->find(npcId);

            if (displayIt != pDisplayCounts->end())
            {
                displayCount = displayIt->second;
            }

            if (action == "get")
            {
                std::ostringstream out;
                out << "npc " << npcId << " greeting=" << greetingId << " (" << pSource << ")"
                    << " display_count=" << displayCount << " name=\"" << pNpc->name << "\"";
                return commandResult(true, out.str());
            }

            if (action != "reset" && action != "set")
            {
                return commandResult(false, "Usage: npc greeting get|reset|set <npc-id> [greeting-id]");
            }

            if (action == "set")
            {
                if (context.args.size() < 4)
                {
                    return commandResult(false, "Usage: npc greeting set <npc-id> <greeting-id>");
                }

                const std::optional<int32_t> parsedGreetingId = parseInt32Argument(context.args[3]);

                if (!parsedGreetingId || *parsedGreetingId < 0)
                {
                    return commandResult(false, "Invalid greeting id.");
                }

                greetingId = static_cast<uint32_t>(*parsedGreetingId);
            }
            else if (context.args.size() >= 4)
            {
                const std::optional<int32_t> parsedGreetingId = parseInt32Argument(context.args[3]);

                if (!parsedGreetingId || *parsedGreetingId < 0)
                {
                    return commandResult(false, "Invalid greeting id.");
                }

                greetingId = static_cast<uint32_t>(*parsedGreetingId);
            }

            if (m_gameDataLoader.getNpcDialogTable().getGreeting(greetingId) == nullptr)
            {
                return commandResult(false, "Unknown greeting id.");
            }

            pParty->campaign().setNpcGreetingOverride(npcId, greetingId);

            if (pRuntimeState != nullptr)
            {
                pRuntimeState->npcGreetingOverrides[npcId] = greetingId;
                pRuntimeState->npcGreetingDisplayCounts[npcId] = 0;
            }

            return commandResult(
                true,
                "npc " + std::to_string(npcId) + " greeting=" + std::to_string(greetingId)
                    + " display_count=0 name=\"" + pNpc->name + "\"");
        },
        .readOnlyWith = [](const std::vector<std::string> &args)
            {
                return args.size() >= 2 && toLowerCopy(args[0]) == "greeting" && toLowerCopy(args[1]) == "get";
            }});

    m_debugConsole.registerCommand({
        .name = "mapvar",
        .description = "Inspect or mutate current map variables.",
        .usage = "mapvar get|set|clear <index> [value] | mapvar dump",
        .callback = [activeEventRuntimeState, commandResult](const DebugConsole::CommandContext &context)
        {
            EventRuntimeState *pRuntimeState = activeEventRuntimeState();

            if (pRuntimeState == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            if (context.args.empty())
            {
                return commandResult(false, "Usage: mapvar get|set|clear <index> [value] | mapvar dump");
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "dump")
            {
                std::ostringstream out;
                out << "Map vars:\n";
                size_t emitted = 0;

                for (size_t index = 0; index < pRuntimeState->mapVars.size(); ++index)
                {
                    const uint32_t value = static_cast<uint32_t>(pRuntimeState->mapVars[index]);

                    if (value == 0)
                    {
                        continue;
                    }

                    out << index << "=" << value << '\n';
                    ++emitted;
                }

                if (emitted == 0)
                {
                    out << "<none>";
                }

                return commandResult(true, out.str());
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: mapvar get|set|clear <index> [value] | mapvar dump");
            }

            const std::optional<int32_t> parsedIndex = parseInt32Argument(context.args[1]);

            if (!parsedIndex || *parsedIndex < 0
                || static_cast<size_t>(*parsedIndex) >= pRuntimeState->mapVars.size())
            {
                return commandResult(false, "Invalid map var index.");
            }

            const size_t index = static_cast<size_t>(*parsedIndex);

            if (action == "get")
            {
                return commandResult(
                    true,
                    "mapvar " + std::to_string(index) + "="
                        + std::to_string(static_cast<uint32_t>(pRuntimeState->mapVars[index])));
            }

            if (action == "set")
            {
                if (context.args.size() < 3)
                {
                    return commandResult(false, "Usage: mapvar set <index> <value>");
                }

                const std::optional<int32_t> parsedValue = parseInt32Argument(context.args[2]);

                if (!parsedValue || *parsedValue < 0 || *parsedValue > 255)
                {
                    return commandResult(false, "Invalid map var value.");
                }

                pRuntimeState->mapVars[index] = static_cast<uint8_t>(*parsedValue);
                return commandResult(
                    true,
                    "mapvar " + std::to_string(index) + "=" + std::to_string(*parsedValue));
            }

            if (action == "clear")
            {
                pRuntimeState->mapVars[index] = 0;
                return commandResult(true, "mapvar " + std::to_string(index) + "=0");
            }

            return commandResult(false, "Usage: mapvar get|set|clear <index> [value] | mapvar dump");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get", "dump"})});

    m_debugConsole.registerCommand({
        .name = "global",
        .description = "Inspect or mutate named Lua runtime globals.",
        .usage = "global get|set|clear <name> [value] | global dump [filter]",
        .callback = [this, activeEventRuntimeState, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: global get|set|clear <name> [value] | global dump [filter]");
            }

            if (EventRuntimeState *pRuntimeState = activeEventRuntimeState())
            {
                m_gameSession.mergeNamedGlobalVarsFromRuntime(*pRuntimeState);
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "dump")
            {
                const std::string filter = context.args.size() >= 2 ? lowerSearchText(context.args[1]) : "";
                std::vector<std::pair<std::string, int32_t>> entries;

                for (const auto &[name, value] : m_gameSession.namedGlobalVars())
                {
                    if (!filter.empty() && lowerSearchText(name).find(filter) == std::string::npos)
                    {
                        continue;
                    }

                    entries.emplace_back(name, value);
                }

                std::sort(
                    entries.begin(),
                    entries.end(),
                    [](const auto &left, const auto &right)
                    {
                        return left.first < right.first;
                    });

                std::ostringstream out;
                out << "Named globals";

                if (!filter.empty())
                {
                    out << " matching '" << context.args[1] << "'";
                }

                out << ":\n";

                size_t emitted = 0;

                for (const auto &[name, value] : entries)
                {
                    out << name << "=" << value << '\n';
                    ++emitted;

                    if (emitted >= 120)
                    {
                        out << "... truncated\n";
                        break;
                    }
                }

                if (emitted == 0)
                {
                    out << "<none>";
                }

                return commandResult(true, out.str());
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: global get|set|clear <name> [value] | global dump [filter]");
            }

            const std::string &name = context.args[1];

            if (name.empty())
            {
                return commandResult(false, "Invalid global name.");
            }

            if (action == "get")
            {
                const std::unordered_map<std::string, int32_t> &globals = m_gameSession.namedGlobalVars();
                const std::unordered_map<std::string, int32_t>::const_iterator it = globals.find(name);

                if (it == globals.end())
                {
                    return commandResult(true, "global " + name + "=0 (default)");
                }

                return commandResult(true, "global " + name + "=" + std::to_string(it->second));
            }

            if (action == "set")
            {
                if (context.args.size() < 3)
                {
                    return commandResult(false, "Usage: global set <name> <value>");
                }

                const std::optional<int32_t> value = parseInt32Argument(context.args[2]);

                if (!value)
                {
                    return commandResult(false, "Invalid global value.");
                }

                m_gameSession.setNamedGlobalVar(name, *value);

                if (EventRuntimeState *pRuntimeState = activeEventRuntimeState())
                {
                    pRuntimeState->namedGlobalVars[name] = *value;
                }

                return commandResult(true, "global " + name + "=" + std::to_string(*value));
            }

            if (action == "clear")
            {
                m_gameSession.clearNamedGlobalVar(name);

                if (EventRuntimeState *pRuntimeState = activeEventRuntimeState())
                {
                    pRuntimeState->namedGlobalVars.erase(name);
                }

                return commandResult(true, "global " + name + " cleared");
            }

            return commandResult(false, "Usage: global get|set|clear <name> [value] | global dump [filter]");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get", "dump"})});

    m_debugConsole.registerCommand({
        .name = "award",
        .description = "Inspect or mutate party awards.",
        .usage = "award get|set|clear <id> | award dump [active|all|filter]",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty())
            {
                return commandResult(false, "Usage: award get|set|clear <id> | award dump [active|all|filter]");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            const std::string action = toLowerCopy(context.args[0]);

            if (action == "dump")
            {
                const std::string filter = context.args.size() >= 2 ? lowerSearchText(context.args[1]) : "active";
                const bool activeOnly = filter.empty() || filter == "active";
                const bool allRows = filter == "all";
                const std::vector<DebugAwardEntry> awards = loadDebugAwardEntries(m_pAssetFileSystem);
                std::ostringstream out;
                size_t emitted = 0;

                out << "Awards";

                if (activeOnly)
                {
                    out << " active";
                }
                else if (!allRows)
                {
                    out << " matching '" << context.args[1] << "'";
                }

                out << ":\n";

                for (const DebugAwardEntry &entry : awards)
                {
                    const bool isActive = pParty->hasAward(entry.id);
                    const std::string haystack = lowerSearchText(entry.text + " " + entry.notes);

                    if ((activeOnly && !isActive)
                        || (!activeOnly && !allRows && haystack.find(filter) == std::string::npos))
                    {
                        continue;
                    }

                    out << entry.id << " [" << (isActive ? "set" : "clear") << "] " << entry.text << '\n';
                    ++emitted;

                    if (emitted >= 120)
                    {
                        out << "... truncated\n";
                        break;
                    }
                }

                if (emitted == 0)
                {
                    out << "<none>";
                }

                return commandResult(true, out.str());
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: award get|set|clear <id> | award dump [active|all|filter]");
            }

            const std::optional<int32_t> awardId = parseInt32Argument(context.args[1]);

            if (!awardId || *awardId < 0)
            {
                return commandResult(false, "Invalid award id.");
            }

            const uint32_t id = static_cast<uint32_t>(*awardId);

            if (action == "get")
            {
                return commandResult(true, "award " + std::to_string(id) + "=" + boolString(pParty->hasAward(id)));
            }

            if (action == "set")
            {
                pParty->addAward(id);
                return commandResult(true, "award " + std::to_string(id) + "=true");
            }

            if (action == "clear")
            {
                pParty->removeAward(id);
                return commandResult(true, "award " + std::to_string(id) + "=false");
            }

            return commandResult(false, "Usage: award get|set|clear <id> | award dump [active|all|filter]");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get", "dump"})});

    m_debugConsole.registerCommand({
        .name = "arcomage",
        .description = "Simulate Arcomage results using the same party bookkeeping as a finished match.",
        .usage = "arcomage win <house-id|mm8>",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() < 2 || toLowerCopy(context.args[0]) != "win")
            {
                return commandResult(false, "Usage: arcomage win <house-id|mm8>");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            std::vector<uint32_t> houseIds;
            const std::string target = toLowerCopy(context.args[1]);

            if (target == "mm8" || target == "jadame")
            {
                for (uint32_t houseId = 228; houseId <= 238; ++houseId)
                {
                    houseIds.push_back(houseId);
                }
            }
            else
            {
                const std::optional<int32_t> parsedHouseId = parseInt32Argument(context.args[1]);

                if (!parsedHouseId || *parsedHouseId <= 0)
                {
                    return commandResult(false, "Invalid Arcomage house id.");
                }

                houseIds.push_back(static_cast<uint32_t>(*parsedHouseId));
            }

            int totalGoldReward = 0;
            size_t firstWinCount = 0;
            std::ostringstream out;
            out << "Arcomage wins:";

            for (uint32_t houseId : houseIds)
            {
                const HouseEntry *pHouseEntry = m_gameDataLoader.getHouseTable().get(houseId);
                const ArcomageTavernRule *pRule = m_gameDataLoader.getArcomageLibrary().ruleForHouse(houseId);

                if (pHouseEntry == nullptr || pRule == nullptr)
                {
                    return commandResult(false, "Unknown Arcomage tavern house id: " + std::to_string(houseId));
                }

                const bool firstWin = !pParty->campaign().hasArcomageWinAt(houseId);
                const int goldReward = firstWin ? static_cast<int>(pHouseEntry->priceMultiplier * 100.0f) : 0;
                const uint32_t firstWinAwardId = pRule->firstWinAwardId;
                pParty->recordArcomageWin(houseId, goldReward, firstWinAwardId);

                totalGoldReward += goldReward;
                firstWinCount += firstWin ? 1u : 0u;
                out << ' ' << houseId << (firstWin ? "(first)" : "(repeat)");
            }

            if (m_pMapSceneRuntime != nullptr)
            {
                synchronizeSessionFromRuntime();
            }
            else
            {
                m_gameSession.setPartyState(*pParty);
            }

            out << "; first_wins=" << firstWinCount
                << "; gold=" << totalGoldReward
                << "; qbit174=" << boolString(pParty->campaign().hasQuestBit(174))
                << "; award41=" << boolString(pParty->hasAward(41));
            return commandResult(true, out.str());
        }});

    m_debugConsole.registerCommand({
        .name = "gold",
        .description = "Inspect or mutate party gold.",
        .usage = "gold get|add|set <amount>",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (context.args.empty() || toLowerCopy(context.args[0]) == "get")
            {
                return commandResult(true, "gold=" + std::to_string(pParty->gold()));
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: gold get|add|set <amount>");
            }

            const std::optional<int32_t> amount = parseInt32Argument(context.args[1]);

            if (!amount)
            {
                return commandResult(false, "Invalid amount.");
            }

            if (toLowerCopy(context.args[0]) == "add")
            {
                pParty->addGold(*amount);
            }
            else if (toLowerCopy(context.args[0]) == "set")
            {
                pParty->addGold(*amount - pParty->gold());
            }
            else
            {
                return commandResult(false, "Usage: gold get|add|set <amount>");
            }

            return commandResult(true, "gold=" + std::to_string(pParty->gold()));
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"get"})});

    m_debugConsole.registerCommand({
        .name = "skill",
        .description = "Read or grant a skill, or grant skill points or tech points, of the active character.",
        .usage = "skill get <skill-name> | skill [set] <skill-name> <level> [B|E|M|G|expert|master|grandmaster]"
            " | skill points <amount> | skill techpoints <amount> | skill raise <skill-name>",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;

            if (pMember == nullptr)
            {
                return commandResult(false, "No active character.");
            }

            std::vector<std::string> args = context.args;
            std::string action = args.empty() ? std::string() : toLowerCopy(args[0]);

            // skill raise <skill-name>: one level for its skill points, as the character screen's click raises it (the
            // ruleset's masteries by level with it).
            if (action == "raise" && args.size() == 2)
            {
                const std::optional<uint32_t> raiseId = skillIdForSkillName(args[1]);

                if (!raiseId || !pParty->increaseActiveMemberSkillLevel(*skillNameForSkillId(*raiseId)))
                {
                    return commandResult(false, "Cannot raise " + args[1] + ": " + pParty->lastStatus());
                }

                return commandResult(true, pMember->name + " raised " + args[1] + ": " + pParty->lastStatus());
            }

            // skill <skill-name> <level> [mastery]: the short form of skill set (skill dodging 20 expert).
            if (args.size() >= 2 && action != "get" && action != "set" && action != "points" && action != "techpoints"
                && action != "raise")
            {
                args.insert(args.begin(), "set");
                action = "set";
            }

            if ((action == "techpoints" || action == "points") && args.size() == 2)
            {
                const std::optional<int32_t> amount = parseInt32Argument(args[1]);

                if (!amount || *amount < 0)
                {
                    return commandResult(false, "Invalid amount.");
                }

                uint32_t &points = action == "points" ? pMember->skillPoints : pMember->techPoints;
                points = static_cast<uint32_t>(*amount);
                return commandResult(true, pMember->name + " " + action + "=" + std::to_string(points));
            }

            if (action == "get" && args.size() == 2)
            {
                const std::optional<uint32_t> readId = skillIdForSkillName(args[1]);

                // Implants exist only with a world that provides them (skillAvailable).
                if (!readId || !skillAvailable(*skillNameForSkillId(*readId)))
                {
                    return commandResult(false, "Unknown skill.");
                }

                const std::string readName = *skillNameForSkillId(*readId);
                const auto known = pMember->skills.find(readName);
                return commandResult(true, known == pMember->skills.end()
                    ? pMember->name + " has no " + displaySkillName(readName)
                    : pMember->name + " " + displaySkillName(readName) + " " + std::to_string(known->second.level)
                        + " " + masteryDisplayName(known->second.mastery));
            }

            if (action != "set" || args.size() < 3)
            {
                return commandResult(false, "Usage: skill get <skill-name> | skill [set] <skill-name> <level> [B|E|M|G]"
                    " | skill points <n> | skill techpoints <n>");
            }

            const std::optional<uint32_t> skillId = skillIdForSkillName(args[1]);
            const std::optional<int32_t> level = parseInt32Argument(args[2]);

            if (!skillId || !level || *level < 0 || !skillAvailable(*skillNameForSkillId(*skillId)))
            {
                return commandResult(false, "Unknown skill or invalid level.");
            }

            const std::string skillName = *skillNameForSkillId(*skillId);

            if (*level == 0)
            {
                pMember->skills.erase(skillName);
                return commandResult(true, pMember->name + " forgot " + displaySkillName(skillName));
            }

            SkillMastery mastery = SkillMastery::Normal;

            if (args.size() >= 4)
            {
                mastery = parseConsoleSkillMastery(args[3]);

                if (mastery == SkillMastery::None)
                {
                    return commandResult(false, "Mastery must be B, E, M, G or basic, expert, master, grandmaster.");
                }
            }

            pMember->skills[skillName] = {skillName, static_cast<uint32_t>(*level), mastery};
            pMember->synchronizeInnateAbilitySpells();
            return commandResult(
                true,
                pMember->name + " " + displaySkillName(skillName) + " " + std::to_string(*level) + " "
                    + masteryDisplayName(mastery));
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get"})});

    m_debugConsole.registerCommand({
        .name = "level",
        .description = "Train the active character up by levels as a training hall does (skill points, hit and spell "
            "points), giving it the experience each level needs; no gold, time or level cap.",
        .usage = "level [add] [count] | level get",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;

            if (pMember == nullptr)
            {
                return commandResult(false, "No active character.");
            }

            std::vector<std::string> args = context.args;

            if (!args.empty() && toLowerCopy(args[0]) == "get")
            {
                return commandResult(true, pMember->name + " level " + std::to_string(pMember->level)
                    + ", experience " + std::to_string(pMember->experience) + ", skill points "
                    + std::to_string(pMember->skillPoints));
            }

            if (!args.empty() && toLowerCopy(args[0]) == "add")
            {
                args.erase(args.begin());
            }

            const std::optional<int32_t> count = args.empty() ? std::optional<int32_t>(1)
                : args.size() == 1 ? parseInt32Argument(args[0]) : std::nullopt;

            if (!count || *count < 1)
            {
                return commandResult(false, "Usage: level [add] [count] | level get");
            }

            uint32_t levelsGained = 0;
            uint32_t skillPointsEarned = 0;

            for (int32_t step = 0; step < *count; ++step)
            {
                const uint64_t needed = pParty->rules().experience.experienceForNextLevel(pMember->level);

                if (pMember->experience < needed)
                {
                    pParty->setMemberExperience(pParty->activeMemberIndex(), needed);
                }

                uint32_t newLevel = 0;
                uint32_t levelSkillPoints = 0;

                if (!pParty->trainActiveMember(0, newLevel, levelSkillPoints))
                {
                    break;
                }

                ++levelsGained;
                skillPointsEarned += levelSkillPoints;
            }

            if (levelsGained == 0)
            {
                return commandResult(false, pMember->name + " cannot train past level "
                    + std::to_string(pMember->level) + " (the ruleset's experience limit).");
            }

            return commandResult(true, pMember->name + " is now level " + std::to_string(pMember->level) + " (+"
                + std::to_string(levelsGained) + "), earned " + std::to_string(skillPointsEarned)
                + " skill points, has " + std::to_string(pMember->skillPoints));
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get"})});

    m_debugConsole.registerCommand({
        .name = "skillpoints",
        .description = "Add skill points to the active character (skill points set <n> sets them).",
        .usage = "skillpoints <amount> | skillpoints set <amount> | skillpoints get",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;

            if (pMember == nullptr)
            {
                return commandResult(false, "No active character.");
            }

            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);

            if (action.empty() || action == "get")
            {
                return commandResult(true, pMember->name + " skill points=" + std::to_string(pMember->skillPoints));
            }

            const bool namedAction = action == "set" || action == "add";
            const std::optional<int32_t> amount = namedAction
                ? (context.args.size() == 2 ? parseInt32Argument(context.args[1]) : std::nullopt)
                : (context.args.size() == 1 ? parseInt32Argument(context.args[0]) : std::nullopt);

            if (!amount)
            {
                return commandResult(false, "Usage: skillpoints <amount> | skillpoints set <amount> | skillpoints get");
            }

            const int64_t current = pMember->skillPoints;
            const int64_t wanted = action == "set" ? *amount : current + *amount;
            pMember->skillPoints =
                static_cast<uint32_t>(std::clamp<int64_t>(wanted, 0, std::numeric_limits<uint32_t>::max()));
            return commandResult(true, pMember->name + " skill points=" + std::to_string(pMember->skillPoints));
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"get"})});

    m_debugConsole.registerCommand({
        .name = "learn",
        .description = "Teach the active character every spell of the named schools or of all ten spellbook schools "
            "(only the spells: grant the school's skill with skill <school> <level> <mastery>).",
        .usage = "learn all | learn <school>... (fire air water earth spirit mind body light dark arcane darkelf "
            "vampire dragon)",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            static constexpr std::array<const char *, 10> BookSchoolSkillNames = {
                "FireMagic", "AirMagic", "WaterMagic", "EarthMagic", "SpiritMagic",
                "MindMagic", "BodyMagic", "LightMagic", "DarkMagic", "ArcaneMagic",
            };
            const std::string usage = "Usage: learn all | learn <school>... (fire air water earth spirit mind body "
                "light dark arcane darkelf vampire dragon)";

            Party *pParty = activeParty();
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;

            if (pMember == nullptr)
            {
                return commandResult(false, "No active character.");
            }

            if (context.args.empty())
            {
                return commandResult(false, usage);
            }

            std::vector<std::string> schoolSkillNames;

            for (const std::string &argument : context.args)
            {
                if (toLowerCopy(argument) == "all")
                {
                    schoolSkillNames.insert(
                        schoolSkillNames.end(), BookSchoolSkillNames.begin(), BookSchoolSkillNames.end());
                    continue;
                }

                const std::string skillName = canonicalSkillName(argument);

                if (skillName == "Summoning")
                {
                    return commandResult(false, "Summoning spells come with its mastery: skill summoning <level> "
                        "<mastery>.");
                }

                if (!spellIdRangeForMagicSkill(skillName))
                {
                    return commandResult(false, "Unknown school: " + argument + ". " + usage);
                }

                schoolSkillNames.push_back(skillName);
            }

            size_t learnedCount = 0;

            for (const std::string &skillName : schoolSkillNames)
            {
                const std::pair<uint32_t, uint32_t> range = *spellIdRangeForMagicSkill(skillName);

                for (const uint32_t spellId : schoolSpellIds(range.first, range.second))
                {
                    learnedCount += pMember->learnSpell(spellId) ? 1 : 0;
                }
            }

            return commandResult(true, pMember->name + " learned " + std::to_string(learnedCount)
                + " new spells, knows " + std::to_string(pMember->sortedKnownSpellIds().size()));
        }});

    m_debugConsole.registerCommand({
        .name = "food",
        .description = "Inspect or mutate party food.",
        .usage = "food get|add|set <amount>",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (context.args.empty() || toLowerCopy(context.args[0]) == "get")
            {
                return commandResult(true, "food=" + std::to_string(pParty->food()));
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: food get|add|set <amount>");
            }

            const std::optional<int32_t> amount = parseInt32Argument(context.args[1]);

            if (!amount)
            {
                return commandResult(false, "Invalid amount.");
            }

            if (toLowerCopy(context.args[0]) == "add")
            {
                pParty->addFood(*amount);
            }
            else if (toLowerCopy(context.args[0]) == "set")
            {
                pParty->addFood(*amount - pParty->food());
            }
            else
            {
                return commandResult(false, "Usage: food get|add|set <amount>");
            }

            return commandResult(true, "food=" + std::to_string(pParty->food()));
        },
        .readOnlyWith = readOnlyConsoleActions(true, {"get"})});

    m_debugConsole.registerCommand({
        .name = "hp",
        .description = "Heal the party, list each member's hit and spell points, or check the active member's.",
        .usage = "hp full | hp show | hp atleast <percent> | hp atmost <percent>",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            const bool check = (action == "atleast" || action == "atmost") && context.args.size() == 2;

            if (action != "full" && action != "show" && !check)
            {
                return commandResult(false, "Usage: hp full | hp show | hp atleast <percent> | hp atmost <percent>");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (check)
            {
                // For scenarios: an error when the active member's HP is not within the bound.
                const Character *pMember = pParty->activeMember();

                if (pMember == nullptr)
                {
                    return commandResult(false, "No active member.");
                }

                const double percent = 100.0 * pMember->health / std::max(1, Party::effectiveMaximumHealth(*pMember));
                const double bound = std::atof(context.args[1].c_str());
                const bool holds = action == "atleast" ? percent >= bound : percent <= bound;
                std::ostringstream text;
                text << pMember->name << " HP " << pMember->health << " (" << percent << " %), " << action << ' '
                     << bound;
                return commandResult(holds, text.str());
            }

            if (action == "show")
            {
                std::string text;

                for (const Character &member : pParty->members())
                {
                    text += (text.empty() ? "" : "; ") + member.name + " HP " + std::to_string(member.health) + "/"
                        + std::to_string(Party::effectiveMaximumHealth(member)) + " SP "
                        + std::to_string(member.spellPoints) + "/"
                        + std::to_string(Party::effectiveMaximumSpellPoints(member));
                }

                return commandResult(true, text);
            }

            pParty->reviveAndRestoreAll();
            return commandResult(true, "Party restored.");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"show", "atleast", "atmost"})});

    m_debugConsole.registerCommand({
        .name = "classbar",
        .description = "Show, set or check the class bars that replace spell points (rage, Runic Power), the class "
            "abilities' running effects and cooldowns, and a member's battle orders.",
        .usage = "classbar show | classbar set <member 1-8> <value> | classbar atleast|atmost <member 1-8> <value> | "
            "classbar ability <member 1-8> <cleave|thunder_rune|frenzy|whirlwind|whirlwind_spins|enrage|enrage_percent|"
            "cooldown:<spell id>> atleast|atmost <value> | classbar orders <member 1-8>",
        .callback = [activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string action = context.args.empty() ? std::string() : toLowerCopy(context.args[0]);
            const bool withMember = ((action == "set" || action == "atleast" || action == "atmost")
                    && context.args.size() == 3)
                || (action == "ability" && context.args.size() == 5)
                || (action == "orders" && context.args.size() == 2);

            if (action != "show" && !withMember)
            {
                return commandResult(false,
                    "Usage: classbar show | classbar set|atleast|atmost <member 1-8> <value> | classbar ability "
                    "<member 1-8> <effect> atleast|atmost <value> | classbar orders <member 1-8>");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (action == "show")
            {
                std::string text;

                for (const Character &member : pParty->members())
                {
                    const ClassResourceDefinition *pBar = classResourceOf(member);
                    const ClassAbilityState &abilities = member.classAbilities;
                    text += (text.empty() ? "" : "; ") + member.name + " "
                        + (pBar != nullptr ? pBar->id + " " + std::to_string(member.classResource) : "none");

                    if (pBar != nullptr)
                    {
                        text += " (cleave " + std::to_string(abilities.cleaveBlows) + ", thunder_rune "
                            + std::to_string(abilities.thunderRuneSeconds) + ", frenzy "
                            + std::to_string(abilities.frenzySeconds) + ", whirlwind "
                            + std::to_string(abilities.whirlwindSeconds) + " spins "
                            + std::to_string(abilities.whirlwindSpinsLeft) + ", enrage "
                            + std::to_string(abilities.enrageSeconds) + " s "
                            + std::to_string(abilities.enragePercent) + " %)";
                    }
                }

                return commandResult(true, text);
            }

            if (action == "orders" || action == "ability")
            {
                const int number = std::atoi(context.args[1].c_str());
                const Character *pMember = number >= 1 ? pParty->member(size_t(number - 1)) : nullptr;

                if (pMember == nullptr)
                {
                    return commandResult(false, "No member " + context.args[1] + ".");
                }

                if (action == "orders")
                {
                    std::string text = pMember->name + " orders:";

                    for (const BattleOrder &order : pMember->battleOrders)
                    {
                        text += " " + (order.kind == BattleOrderKind::Spell ? order.spellName
                                : order.kind == BattleOrderKind::Melee      ? std::string("melee")
                                : order.kind == BattleOrderKind::Shoot      ? std::string("shoot")
                                                                            : std::string("other")) + ";";
                    }

                    return commandResult(true, text);
                }

                // For scenarios: an error when the effect's count or seconds are not within the bound.
                const std::string effect = toLowerCopy(context.args[2]);
                const ClassAbilityState &abilities = pMember->classAbilities;
                std::optional<float> value;

                if (effect == "cleave")
                {
                    value = float(abilities.cleaveBlows);
                }
                else if (effect == "thunder_rune")
                {
                    value = abilities.thunderRuneSeconds;
                }
                else if (effect == "frenzy")
                {
                    value = abilities.frenzySeconds;
                }
                else if (effect == "whirlwind")
                {
                    value = abilities.whirlwindSeconds;
                }
                else if (effect == "enrage")
                {
                    value = abilities.enrageSeconds;
                }
                else if (effect == "enrage_percent")
                {
                    value = abilities.enragePercent;
                }
                else if (effect == "whirlwind_spins")
                {
                    value = float(abilities.whirlwindSpinsLeft);
                }
                else if (effect.rfind("cooldown:", 0) == 0)
                {
                    value = spellCooldownRemaining(*pMember, uint32_t(std::atoi(effect.c_str() + 9)));
                }

                const std::string check = toLowerCopy(context.args[3]);

                if (!value || (check != "atleast" && check != "atmost"))
                {
                    return commandResult(false, "Usage: classbar ability <member 1-8> "
                        "<cleave|thunder_rune|frenzy|whirlwind|whirlwind_spins|enrage|enrage_percent|"
                        "cooldown:<spell id>> atleast|atmost <value>");
                }

                const float bound = float(std::atof(context.args[4].c_str()));
                const bool holds = check == "atleast" ? *value >= bound : *value <= bound;
                return commandResult(holds, pMember->name + " " + effect + " " + std::to_string(*value) + ", "
                    + check + " " + context.args[4]);
            }

            const int memberNumber = std::atoi(context.args[1].c_str());
            Character *pMember = memberNumber >= 1 ? pParty->member(size_t(memberNumber - 1)) : nullptr;
            const ClassResourceDefinition *pBar = pMember != nullptr ? classResourceOf(*pMember) : nullptr;

            if (pBar == nullptr)
            {
                return commandResult(false, "Member " + context.args[1] + " has no class bar.");
            }

            const float value = float(std::atof(context.args[2].c_str()));

            if (action == "set")
            {
                // Set as after a fight: it holds a moment before it drains (for reviews and captures).
                ClassResources::set(*pMember, value);
                pMember->classResourceIdleSeconds = 0.0f;
                return commandResult(true, pMember->name + " " + pBar->id + " " + std::to_string(pMember->classResource));
            }

            // For scenarios: an error when the member's bar is not within the bound.
            const bool holds = action == "atleast" ? pMember->classResource >= value : pMember->classResource <= value;
            return commandResult(holds, pMember->name + " " + pBar->id + " " + std::to_string(pMember->classResource)
                + ", " + action + " " + context.args[2]);
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"show", "atleast", "atmost", "ability", "orders"})});

    m_debugConsole.registerCommand({
        .name = "player",
        .description = "Create a level-1 player character and add it to the party.",
        .usage = "player add <class-id|class-name> [name] | player sheet",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            // player sheet: each member's level, Might and combat rows as the character sheet shows them.
            if (context.args.size() == 1 && toLowerCopy(context.args[0]) == "sheet")
            {
                Party *pSheetParty = activeParty();
                if (pSheetParty == nullptr)
                {
                    return commandResult(false, "No active party.");
                }
                std::ostringstream out;
                for (const Character &member : pSheetParty->members())
                {
                    const CharacterSheetSummary sheet = GameMechanics::buildCharacterSheetSummary(member,
                        pSheetParty->itemTable(), pSheetParty->standardItemEnchantTable(),
                        pSheetParty->specialItemEnchantTable());
                    const auto skill = [&member](const char *pName)
                    {
                        const CharacterSkill *pSkill = member.findSkill(pName);
                        return pSkill != nullptr ? std::to_string(pSkill->level) + "/" + std::to_string(int(pSkill->mastery))
                                                 : std::string("-");
                    };
                    out << member.name << " (" << member.className << ") level " << member.level << ", might "
                        << sheet.might.actual << ", unarmed " << skill("Unarmed") << ", dragon " << skill("DragonAbility")
                        << ": attack " << sheet.combat.attack << " damage " << sheet.combat.meleeDamageText << ", shoot "
                        << sheet.combat.shoot.value_or(0) << " damage " << sheet.combat.rangedDamageText << "\n";
                }
                return commandResult(true, out.str());
            }

            if (context.args.size() < 2 || toLowerCopy(context.args[0]) != "add")
            {
                return commandResult(false, "Usage: player add <class-id|class-name> [name]");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (pParty->isFull())
            {
                return commandResult(false, "Party is full.");
            }

            const ClassSkillTable &classSkillTable = m_gameDataLoader.getClassSkillTable();
            const std::optional<std::string> className = debugResolveClassName(context.args[1], classSkillTable);

            if (!className)
            {
                return commandResult(false, "Unknown class: " + context.args[1]);
            }

            const std::optional<uint32_t> classId = classSkillTable.classIdForName(*className);

            if (!classId)
            {
                return commandResult(false, "Unknown class: " + context.args[1]);
            }

            std::string name;

            if (context.args.size() >= 3)
            {
                std::ostringstream nameStream;

                for (size_t index = 2; index < context.args.size(); ++index)
                {
                    if (index != 2)
                    {
                        nameStream << ' ';
                    }

                    nameStream << context.args[index];
                }

                name = trimCopy(nameStream.str());
            }

            Character character = debugCreatePlayerCharacter(
                *className,
                *classId,
                name,
                m_gameDataLoader.getCharacterDollTable(),
                pParty->memberCount());

            if (!pParty->recruitCharacter(character))
            {
                return commandResult(false, "Could not add player character.");
            }

            synchronizeSessionFromRuntime();

            const Character *pMember = pParty->member(pParty->memberCount() - 1);
            const std::string addedName = pMember != nullptr ? pMember->name : character.name;
            return commandResult(
                true,
                "Added " + addedName + " as " + displayClassName(*className) + " (class "
                    + std::to_string(*classId) + ").");
        }});

    m_debugConsole.registerCommand({
        .name = "hire",
        .description = "Hire an available NPC by profession id.",
        .usage = "hire <profession-id>",
        .callback = [this, activeParty, activeEventRuntimeState, commandResult](
            const DebugConsole::CommandContext &context)
        {
            if (context.args.size() != 1)
            {
                return commandResult(false, "Usage: hire <profession-id>");
            }

            const std::optional<int32_t> parsedProfessionId = parseInt32Argument(context.args[0]);

            if (!parsedProfessionId || *parsedProfessionId <= 0)
            {
                return commandResult(false, "Invalid profession id.");
            }

            Party *pParty = activeParty();
            EventRuntimeState *pRuntimeState = activeEventRuntimeState();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (pRuntimeState == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            if (!debugContinentAllowsNpcFollowers(
                    m_gameDataLoader.getSelectedMap(),
                    m_gameDataLoader.getMergedContinentSettingTable()))
            {
                return commandResult(false, "This continent does not allow NPC followers.");
            }

            const uint32_t professionId = static_cast<uint32_t>(*parsedProfessionId);
            const MergedNpcProfessionEntry *pProfession =
                m_gameDataLoader.getMergedNpcProfessionTable().get(professionId);

            if (pProfession == nullptr)
            {
                return commandResult(false, "Unknown NPC profession id.");
            }

            std::optional<NpcEntry> selectedNpc;
            std::optional<NpcEntry> alreadyHiredNpc;
            bool sawHireableNpc = false;

            for (const NpcEntry &npc : debugNpcEntriesForProfession(
                    m_gameDataLoader.getNpcDialogTable(),
                    *pRuntimeState,
                    professionId))
            {
                if (!debugNpcCanOfferProfessionHire(npc, *pProfession))
                {
                    continue;
                }

                sawHireableNpc = true;

                if (debugHasHiredNpcFollower(*pRuntimeState, npc.id))
                {
                    if (!alreadyHiredNpc)
                    {
                        alreadyHiredNpc = npc;
                    }

                    continue;
                }

                if (pRuntimeState->unavailableNpcIds.contains(npc.id))
                {
                    continue;
                }

                selectedNpc = npc;
                break;
            }

            if (!selectedNpc)
            {
                if (alreadyHiredNpc)
                {
                    return commandResult(
                        false,
                        alreadyHiredNpc->name + " is already following you.");
                }

                if (sawHireableNpc)
                {
                    return commandResult(false, "All matching NPCs are unavailable.");
                }

                return commandResult(
                    false,
                    "No hireable NPC found for profession " + std::to_string(professionId) + " ("
                        + pProfession->profession + ").");
            }

            if (pRuntimeState->hiredNpcFollowers.size() >= DebugMaxNpcFollowerCount
                || debugHiredNpcFollowerFeePercent(*pRuntimeState) >= DebugMaxNpcFollowerFeePercent)
            {
                return commandResult(false, "You already have enough followers.");
            }

            if (pParty->gold() < static_cast<int>(pProfession->weeklyCost))
            {
                return commandResult(false, "You do not have enough gold.");
            }

            pParty->addGold(-static_cast<int>(pProfession->weeklyCost), GoldReason::Other);

            HiredNpcFollower follower = {};
            follower.npcId = selectedNpc->id;
            follower.professionId = selectedNpc->professionId;
            follower.weeklyCost = pProfession->weeklyCost;
            pRuntimeState->hiredNpcFollowers.push_back(follower);
            pRuntimeState->unavailableNpcIds.insert(selectedNpc->id);
            pRuntimeState->npcHouseOverrides.erase(selectedNpc->id);
            pParty->addHiredNpcFollower(follower);
            pParty->campaign().setNpcUnavailable(selectedNpc->id, true);
            pParty->campaign().clearNpcHouseOverride(selectedNpc->id);

            if (m_pMapSceneRuntime != nullptr)
            {
                if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorWorldRuntime != nullptr)
                {
                    m_pOutdoorWorldRuntime->applyEventRuntimeState();
                    if (m_pOutdoorPartyRuntime != nullptr)
                    {
                        m_pOutdoorPartyRuntime->applyEventRuntimeState(*pRuntimeState, false);
                    }
                }
                else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
                {
                    IndoorSceneRuntime *pIndoorRuntime =
                        static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
                    pIndoorRuntime->worldRuntime().applyEventRuntimeState();
                    pIndoorRuntime->party().applyEventRuntimeState(*pRuntimeState, false);
                }
            }

            synchronizeSessionFromRuntime();

            return commandResult(
                true,
                "Hired " + selectedNpc->name + " (npc " + std::to_string(selectedNpc->id)
                    + ", profession " + std::to_string(professionId) + " " + pProfession->profession + ").");
        }});

    m_debugConsole.registerCommand({
        .name = "doll",
        .description = "Paperdoll review: change a member's portrait, wear any item without the wearing rules, "
                       "empty every slot or open the character screen on the member.",
        .usage = "doll <member 1-6> portrait <character id> | doll <member> equip <slot> <item id, 0 empties>"
                 " | doll <member> clear | doll <member> show",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            const std::string usage = "Usage: doll <member 1-6> portrait <character id> | doll <member> equip "
                                      "<slot> <item id> | doll <member> clear | doll <member> show";
            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            if (context.args.size() < 2)
            {
                return commandResult(false, usage);
            }

            const int memberNumber = std::atoi(context.args[0].c_str());

            if (memberNumber < 1 || size_t(memberNumber) > pParty->memberCount())
            {
                return commandResult(false, "No party member " + context.args[0] + ".");
            }

            const size_t memberIndex = size_t(memberNumber - 1);
            Character *pMember = pParty->member(memberIndex);
            const std::string action = toLowerCopy(context.args[1]);

            if (action == "portrait" && context.args.size() == 3)
            {
                const uint32_t characterId = uint32_t(std::strtoul(context.args[2].c_str(), nullptr, 10));
                const CharacterDollEntry *pEntry = m_gameDataLoader.getCharacterDollTable().getCharacter(characterId);

                if (pEntry == nullptr)
                {
                    return commandResult(false, "No character portrait " + context.args[2] + ".");
                }

                pMember->characterDataId = pEntry->id;
                pMember->portraitPictureId = pEntry->id - 1;
                pMember->portraitTextureName =
                    pEntry->facePicturesPrefix.empty() ? std::string() : pEntry->facePicturesPrefix + "01";
                synchronizeSessionFromRuntime();
                return commandResult(true, "Member " + context.args[0] + " uses portrait " + context.args[2]
                    + " (doll type " + std::to_string(pEntry->dollTypeId) + ").");
            }

            if (action == "equip" && context.args.size() == 4)
            {
                static const std::array<std::pair<const char *, EquipmentSlot>, 16> SlotNames = {{
                    {"offhand", EquipmentSlot::OffHand}, {"mainhand", EquipmentSlot::MainHand},
                    {"bow", EquipmentSlot::Bow}, {"armor", EquipmentSlot::Armor}, {"helm", EquipmentSlot::Helm},
                    {"belt", EquipmentSlot::Belt}, {"cloak", EquipmentSlot::Cloak},
                    {"gauntlets", EquipmentSlot::Gauntlets}, {"boots", EquipmentSlot::Boots},
                    {"amulet", EquipmentSlot::Amulet}, {"ring1", EquipmentSlot::Ring1},
                    {"ring2", EquipmentSlot::Ring2}, {"ring3", EquipmentSlot::Ring3},
                    {"ring4", EquipmentSlot::Ring4}, {"ring5", EquipmentSlot::Ring5},
                    {"ring6", EquipmentSlot::Ring6}}};
                const std::string slotName = toLowerCopy(context.args[2]);
                const auto slotIt = std::find_if(SlotNames.begin(), SlotNames.end(),
                    [&slotName](const auto &entry)
                    {
                        return slotName == entry.first;
                    });

                if (slotIt == SlotNames.end())
                {
                    return commandResult(false, "Unknown slot " + context.args[2] + ".");
                }

                const uint32_t itemId = uint32_t(std::strtoul(context.args[3].c_str(), nullptr, 10));
                InventoryItem item = {};

                if (itemId != 0)
                {
                    const ItemTable &itemTable = m_gameDataLoader.getItemTable();

                    if (itemTable.get(itemId) == nullptr)
                    {
                        return commandResult(false, "No item " + context.args[3] + ".");
                    }

                    item = ItemGenerator::makeInventoryItem(itemId, itemTable, ItemGenerationMode::Generic);
                    item.identified = true;
                }

                pParty->forceEquippedItem(memberIndex, slotIt->second, item);
                synchronizeSessionFromRuntime();
                return commandResult(true, "Member " + context.args[0] + " " + slotName + ": item "
                    + std::to_string(itemId) + ".");
            }

            if (action == "clear" && context.args.size() == 2)
            {
                for (uint8_t slot = 0; slot <= uint8_t(EquipmentSlot::Ring6); ++slot)
                {
                    pParty->forceEquippedItem(memberIndex, EquipmentSlot(slot), InventoryItem {});
                }

                synchronizeSessionFromRuntime();
                return commandResult(true, "Member " + context.args[0] + " wears nothing.");
            }

            if (action == "show" && context.args.size() == 2)
            {
                GameplayScreenRuntime &runtime = m_gameSession.gameplayScreenRuntime();
                runtime.closeQuickReferenceOverlay();
                runtime.closeSpellbookOverlay();
                GameplayUiController::CharacterScreenState &characterScreen = runtime.characterScreen();
                characterScreen = {};
                characterScreen.open = true;
                characterScreen.page = GameplayUiController::CharacterPage::Inventory;
                characterScreen.source = GameplayUiController::CharacterScreenSource::Party;
                characterScreen.sourceIndex = memberIndex;
                return commandResult(true, "Character screen of member " + context.args[0] + ".");
            }

            return commandResult(false, usage);
        }});

    m_debugConsole.registerCommand({
        .name = "item",
        .description = "Search for or grant an item to the party, or drop one on the ground (reviewing item models).",
        .usage = "item search <text> | item give <id|text> [qty] [potion power] | item add <id> [qty] | item drop <id> [x y z]"
            " | item read <id> | item roll <treasure level 1-6> [count] [drop level] [ground]"
            " | item sort <quest|alchemy|crafting|loot>",
        .callback = [this, activeParty, activeGameplayWorld, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() < 2)
            {
                return commandResult(false, "Usage: item search <text> | item give <id|text> [qty] [potion power]");
            }

            const std::string action = toLowerCopy(context.args[0]);
            const ItemTable &itemTable = m_gameDataLoader.getItemTable();

            if (action == "sort")
            {
                // A pouch's Sort button (InventoryBags::sortPouch), for tests: a pouch this game only shows refuses.
                static constexpr std::array<std::pair<std::string_view, ItemPouch>, 4> Pouches = {{
                    {"crafting", ItemPouch::Crafting}, {"alchemy", ItemPouch::Alchemy}, {"quest", ItemPouch::Quest},
                    {"loot", ItemPouch::Loot}}};
                Party *pParty = activeParty();
                const std::string name = toLowerCopy(context.args[1]);
                const auto pouch = std::find_if(Pouches.begin(), Pouches.end(),
                    [&name](const std::pair<std::string_view, ItemPouch> &entry) { return entry.first == name; });

                if (pParty == nullptr || pouch == Pouches.end())
                {
                    return commandResult(false, "Usage: item sort <quest|alchemy|crafting|loot>");
                }

                if (!InventoryBags::sortPouch(*pParty, pouch->second))
                {
                    return commandResult(false,
                        InventoryBags::lookOnlyText(*pParty, InventoryBags::pouchBag(pouch->second))
                            .value_or("The pouch was not sorted."));
                }

                return commandResult(true, "Sorted the " + name + " pouch: "
                    + std::to_string(pParty->pouchItems(pouch->second).size()) + " item(s).");
            }

            if (action == "drop")
            {
                // Dropped as the party drops a held item: from a point (default: in front of the party), falling to
                // the ground there.
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const std::optional<int32_t> itemId = parseInt32Argument(context.args[1]);
                if (pWorld == nullptr || !itemId || *itemId <= 0 || itemTable.get(uint32_t(*itemId)) == nullptr)
                {
                    return commandResult(false, "Usage: item drop <id> [x y z] (no active map or unknown item)");
                }
                GameplayHeldItemDropRequest request = {};
                request.item =
                    ItemGenerator::makeInventoryItem(uint32_t(*itemId), itemTable, ItemGenerationMode::Generic);
                request.yawRadians = pWorld->gameplayCameraYawRadians();
                request.sourceX = pWorld->partyX() + std::cos(request.yawRadians) * 160.0f;
                request.sourceY = pWorld->partyY() + std::sin(request.yawRadians) * 160.0f;
                request.sourceZ = pWorld->partyFootZ() + 40.0f;
                if (context.args.size() == 5)
                {
                    const std::optional<float> x = parseFloatArgument(context.args[2]);
                    const std::optional<float> y = parseFloatArgument(context.args[3]);
                    const std::optional<float> z = parseFloatArgument(context.args[4]);
                    if (!x || !y || !z)
                    {
                        return commandResult(false, "Usage: item drop <id> [x y z]");
                    }
                    request.sourceX = *x;
                    request.sourceY = *y;
                    request.sourceZ = *z;
                }
                return commandResult(pWorld->dropHeldItemToWorld(request), "Dropped item " + std::to_string(*itemId));
            }

            if (action == "roll")
            {
                // Random monster loot rolled by the active rules (reviewing a ruleset's items), identified; "ground"
                // drops it in front of the party instead (reviewing ground loot).
                Party *pParty = activeParty();
                IGameplayWorldRuntime *pWorld = activeGameplayWorld();
                const bool ground = context.args.size() >= 5 && toLowerCopy(context.args[4]) == "ground";
                const std::optional<int32_t> treasureLevel = parseInt32Argument(context.args[1]);
                const std::optional<int32_t> count =
                    context.args.size() >= 3 ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(1);
                const std::optional<int32_t> dropLevel =
                    context.args.size() >= 4 ? parseInt32Argument(context.args[3]) : std::nullopt;

                if (pParty == nullptr || !treasureLevel || !count || *count <= 0 || *count > 100
                    || (ground && pWorld == nullptr))
                {
                    return commandResult(false, "Usage: item roll <treasure level 1-6> [count] [drop level] [ground]");
                }

                static std::mt19937 rng(std::random_device{}());
                int granted = 0;

                for (int roll = 0; roll < *count; ++roll)
                {
                    std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                        itemTable,
                        m_gameDataLoader.getStandardItemEnchantTable(),
                        m_gameDataLoader.getSpecialItemEnchantTable(),
                        ItemGenerationRequest{
                            .treasureLevel = *treasureLevel,
                            .mode = ItemGenerationMode::MonsterLoot,
                            .worldId = m_activeWorldManifest.id,
                            .dropLevel = dropLevel,
                        },
                        pParty,
                        rng);

                    if (item && ground)
                    {
                        item->identified = true;
                        GameplayHeldItemDropRequest request = {};
                        request.item = *item;
                        request.yawRadians = pWorld->gameplayCameraYawRadians() + 0.3f * float(roll);
                        request.sourceX = pWorld->partyX() + std::cos(request.yawRadians) * 320.0f;
                        request.sourceY = pWorld->partyY() + std::sin(request.yawRadians) * 320.0f;
                        request.sourceZ = pWorld->partyFootZ() + 40.0f;
                        granted += pWorld->dropHeldItemToWorld(request) ? 1 : 0;
                    }
                    else if (item)
                    {
                        item->identified = true;
                        granted += pParty->tryGrantInventoryItem(*item) ? 1 : 0;
                    }
                }

                return commandResult(true, "Rolled " + std::to_string(granted) + " items");
            }

            if (action == "read")
            {
                // Opens a letter or message scroll as reading it from the inventory would (reviewing scroll text).
                const std::optional<int32_t> itemId = parseInt32Argument(context.args[1]);
                const ReadableScrollEntry *pEntry =
                    itemId && *itemId > 0 ? m_gameDataLoader.getReadableScrollTable().get(uint32_t(*itemId)) : nullptr;
                if (pEntry == nullptr || pEntry->text.empty())
                {
                    return commandResult(false, "Usage: item read <id> (the item must be a readable scroll)");
                }
                const ItemDefinition *pItem = itemTable.get(uint32_t(*itemId));
                GameplayUiController::ReadableScrollOverlayState &overlay =
                    m_gameSession.gameplayUiController().readableScrollOverlay();
                overlay.active = true;
                overlay.title = pItem != nullptr && !pItem->name.empty() ? pItem->name : pEntry->itemName;
                overlay.body = pEntry->text;
                return commandResult(true, "Reading " + overlay.title);
            }

            if (action == "search")
            {
                const std::vector<const ItemDefinition *> matches = findItemMatches(itemTable, context.args[1], 24);
                std::ostringstream out;
                out << "Item matches for '" << context.args[1] << "':\n";

                for (const ItemDefinition *pItem : matches)
                {
                    out << pItem->itemId << " " << pItem->name;

                    if (!pItem->unidentifiedName.empty() && pItem->unidentifiedName != pItem->name)
                    {
                        out << " (" << pItem->unidentifiedName << ")";
                    }

                    if (!pItem->skillGroup.empty())
                    {
                        out << " [" << pItem->skillGroup << "]";
                    }

                    out << '\n';
                }

                if (matches.empty())
                {
                    out << "<none>";
                }

                return commandResult(true, out.str());
            }

            if (action != "add" && action != "give")
            {
                return commandResult(false, "Usage: item search <text> | item give <id|text> [qty] [potion power]");
            }

            Party *pParty = activeParty();

            if (pParty == nullptr)
            {
                return commandResult(false, "No active party.");
            }

            const std::optional<int32_t> quantity =
                context.args.size() >= 3 ? parseInt32Argument(context.args[2]) : std::optional<int32_t>(1);

            if (!quantity || *quantity <= 0)
            {
                return commandResult(false, "Invalid quantity.");
            }

            const std::optional<int32_t> parsedItemId = parseInt32Argument(context.args[1]);
            const ItemDefinition *pItem = nullptr;

            if (parsedItemId && *parsedItemId > 0)
            {
                pItem = itemTable.get(static_cast<uint32_t>(*parsedItemId));
            }
            else
            {
                const std::vector<const ItemDefinition *> matches = findItemMatches(itemTable, context.args[1], 1);
                pItem = !matches.empty() ? matches.front() : nullptr;
            }

            if (pItem == nullptr)
            {
                return commandResult(false, "No matching item.");
            }

            // Potions come at a power (30 unless given), as found or brewed ones do.
            if (pItem->hasPotionPower)
            {
                const std::optional<int32_t> power =
                    context.args.size() >= 4 ? parseInt32Argument(context.args[3]) : std::optional<int32_t>(30);

                if (!power || *power < 0 || *power > 65535)
                {
                    return commandResult(false, "Invalid potion power.");
                }

                for (int32_t index = 0; index < *quantity; ++index)
                {
                    InventoryItem potion = ItemGenerator::makeInventoryItem(pItem->itemId, itemTable,
                        ItemGenerationMode::Generic);
                    potion.standardEnchantPower = uint16_t(*power);
                    pParty->tryGrantInventoryItem(potion);
                }
            }
            else
            {
                pParty->grantItem(pItem->itemId, static_cast<uint32_t>(*quantity));
            }

            return commandResult(
                true,
                "Granted " + std::to_string(*quantity) + "x " + pItem->name
                    + " (" + std::to_string(pItem->itemId) + ")");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"search"})});

    m_debugConsole.registerCommand({
        .name = "tp",
        .description = "Teleport the party on the current map; optionally facing as `loc` prints it.",
        .usage = "tp <x> <y> <z> [yaw-radians [pitch-degrees]]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() < 3 || context.args.size() > 5)
            {
                return commandResult(false, "Usage: tp <x> <y> <z> [yaw-radians [pitch-degrees]]");
            }

            const std::optional<float> x = parseFloatArgument(context.args[0]);
            const std::optional<float> y = parseFloatArgument(context.args[1]);
            const std::optional<float> z = parseFloatArgument(context.args[2]);

            if (!x || !y || !z)
            {
                return commandResult(false, "Invalid coordinates.");
            }

            // The facing in the units `loc` prints (the Map Studio's Play here passes its camera's).
            const std::optional<float> yaw =
                context.args.size() >= 4 ? parseFloatArgument(context.args[3]) : std::optional<float>(0.0f);
            const std::optional<float> pitchDegrees =
                context.args.size() >= 5 ? parseFloatArgument(context.args[4]) : std::optional<float>(0.0f);

            if (!yaw || !pitchDegrees || !std::isfinite(*yaw) || !std::isfinite(*pitchDegrees))
            {
                return commandResult(false, "Invalid facing.");
            }

            if (m_pMapSceneRuntime == nullptr)
            {
                return commandResult(false, "No active map runtime.");
            }

            const bool facing = context.args.size() >= 4;
            const float pitchRadians = std::clamp(*pitchDegrees, -89.0f, 89.0f) * Pi / 180.0f;

            if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
            {
                m_pOutdoorPartyRuntime->teleportTo(*x, *y, *z);

                if (facing)
                {
                    m_outdoorGameView.setCameraAngles(*yaw, pitchRadians);
                }
            }
            else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
            {
                IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
                pIndoorRuntime->partyRuntime().teleportPartyPosition(*x, *y, *z);

                if (facing)
                {
                    const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
                    m_indoorRenderer.setCameraPosition(moveState.x, moveState.y, moveState.eyeZ());
                    m_indoorRenderer.setCameraAngles(*yaw, pitchRadians);
                }
            }

            synchronizeSessionFromRuntime();
            return commandResult(true, "Teleported.");
        }});

    m_debugConsole.registerCommand({
        .name = "config",
        .description = "Inspect or mutate debug settings and baked sun/sky strength/color.",
        .usage = "config get|set|toggle <name> [value]",
        .callback = [this, activeParty, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() < 2)
            {
                return commandResult(
                    false,
                    "Usage: config get|set|toggle "
                    "immortal|unlimited_mana|invisible|start_flying|terrain_decorations|allow_changed_mods|"
                    "baked_sun_strength|baked_sky_strength|baked_sun_color|baked_sky_color [value]");
            }

            const std::string action = toLowerCopy(context.args[0]);
            const std::string name = toLowerCopy(context.args[1]);

            if (const std::optional<std::string> value = getBakedLightingSetting(m_settings, name))
            {
                if (action == "get")
                {
                    return commandResult(true, name + "=" + *value);
                }
                if (action != "set" || context.args.size() != 3)
                {
                    return commandResult(false, "Usage: config set " + name + " <strength or R,G,B>");
                }
                std::string error;
                if (!setBakedLightingSetting(m_settings, name, context.args[2], error))
                {
                    return commandResult(false, error);
                }
                applyCurrentSettingsToActiveRuntime();
                if (!saveSettings(m_settings, error))
                {
                    return commandResult(false, "Applied, but could not save settings.ini: " + error);
                }
                return commandResult(true, name + "=" + *getBakedLightingSetting(m_settings, name));
            }

            const auto getSetting = [this, activeParty, &name]() -> std::optional<bool>
            {
                if (name == "terrain_decorations")
                {
                    return m_settings.terrainDecorations;
                }

                if (name == "immortal")
                {
                    return m_settings.immortal;
                }

                if (name == "unlimited_mana")
                {
                    return m_settings.unlimitedMana;
                }

                if (name == "start_flying" || name == "flying")
                {
                    return m_settings.startFlying;
                }

                if (name == "allow_changed_mods")
                {
                    return m_settings.allowChangedMods;
                }

                if (name == "invisible" || name == "invisibility")
                {
                    Party *pParty = activeParty();
                    return pParty != nullptr
                        ? std::optional<bool>(pParty->hasPartyBuff(PartyBuffId::Invisibility))
                        : std::nullopt;
                }

                return std::nullopt;
            };

            const auto setSetting = [this, &name](bool value) -> bool
            {
                if (name == "terrain_decorations")
                {
                    m_settings.terrainDecorations = value;
                }
                else if (name == "immortal")
                {
                    m_settings.immortal = value;
                }
                else if (name == "unlimited_mana")
                {
                    m_settings.unlimitedMana = value;
                }
                else if (name == "start_flying" || name == "flying")
                {
                    m_settings.startFlying = value;
                }
                else if (name == "allow_changed_mods")
                {
                    m_settings.allowChangedMods = value;
                }
                else
                {
                    return false;
                }

                applyCurrentSettingsToActiveRuntime();

                if (Party *pParty = m_pMapSceneRuntime != nullptr ? &m_pMapSceneRuntime->party() : nullptr)
                {
                    pParty->setDebugDamageImmune(m_settings.immortal);
                    pParty->setDebugUnlimitedMana(m_settings.unlimitedMana);
                }

                std::string error;

                if (!saveSettings(m_settings, error))
                {
                    std::cerr << "GameApplication: failed to write settings.ini: " << error << '\n';
                }

                return true;
            };

            const auto setRuntimeSetting = [activeParty, &name](bool value) -> bool
            {
                if (name != "invisible" && name != "invisibility")
                {
                    return false;
                }

                Party *pParty = activeParty();

                if (pParty == nullptr)
                {
                    return false;
                }

                if (value)
                {
                    pParty->applyPartyBuff(
                        PartyBuffId::Invisibility,
                        365.0f * 24.0f * 60.0f * 60.0f,
                        0,
                        static_cast<uint32_t>(SpellId::Invisibility),
                        10,
                        SkillMastery::Grandmaster,
                        0);
                }
                else
                {
                    pParty->clearPartyBuff(PartyBuffId::Invisibility);
                }

                return true;
            };

            if (action == "get")
            {
                const std::optional<bool> value = getSetting();
                return value
                    ? commandResult(true, name + "=" + boolString(*value))
                    : commandResult(false, "Unknown setting.");
            }

            if (action == "toggle")
            {
                const std::optional<bool> value = getSetting();

                if (!value || (!setSetting(!*value) && !setRuntimeSetting(!*value)))
                {
                    return commandResult(false, "Unknown setting.");
                }

                return commandResult(true, name + "=" + boolString(!*value));
            }

            if (action == "set")
            {
                if (context.args.size() < 3)
                {
                    return commandResult(false, "Usage: config set <name> true|false");
                }

                const std::string raw = toLowerCopy(context.args[2]);
                const bool value = raw == "1" || raw == "true" || raw == "yes" || raw == "on";

                if (!setSetting(value) && !setRuntimeSetting(value))
                {
                    return commandResult(false, "Unknown setting.");
                }

                return commandResult(true, name + "=" + boolString(value));
            }

            return commandResult(false, "Usage: config get|set|toggle <name> [value]");
        },
        .readOnlyWith = readOnlyConsoleActions(false, {"get"})});

    m_debugConsole.registerCommand({
        .name = "reload",
        .description = "Reload current map.",
        .usage = "reload map",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.empty() || toLowerCopy(context.args[0]) != "map")
            {
                return commandResult(false, "Usage: reload map");
            }

            if (m_pAssetFileSystem == nullptr || m_gameSession.currentMapFileName().empty())
            {
                return commandResult(false, "No map to reload.");
            }

            synchronizeSessionFromRuntime();

            m_pAssetFileSystem->refreshLookupCache();
            if (!loadCurrentSessionMapKeepingHeldItem(true))
            {
                return commandResult(false, "Reload failed.");
            }

            return commandResult(true, "Reloaded " + m_gameSession.currentMapFileName());
        }});

    m_debugConsole.registerCommand({
        .name = "exec",
        .description = "Run a file of console commands at once (one per line, '#' comments).",
        .usage = "exec <path>",
        .callback = [this](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() != 1)
            {
                return DebugConsole::CommandResult{false, "Usage: exec <path>"};
            }

            return m_debugConsole.executeFile(context.args[0]);
        },
        .readOnly = true});

    m_debugConsole.registerCommand({
        .name = "screenshot",
        .description = "Save a PNG screenshot of the current frame.",
        .usage = "screenshot [name]",
        .callback = [this, commandResult](const DebugConsole::CommandContext &context)
        {
            if (context.args.size() > 1)
            {
                return commandResult(false, "Usage: screenshot [name]");
            }
            std::string name = "screenshot";

            if (!context.args.empty())
            {
                name = context.args[0];
            }

            if (name.empty() || name.size() > 64)
            {
                return commandResult(false, "Screenshot name must contain 1 to 64 characters.");
            }

            for (const char character : name)
            {
                const bool allowed = (character >= 'a' && character <= 'z')
                    || (character >= 'A' && character <= 'Z')
                    || (character >= '0' && character <= '9')
                    || character == '_'
                    || character == '-';

                if (!allowed)
                {
                    return commandResult(
                        false,
                        "Name may only contain letters, digits, '_' and '-'.");
                }
            }

            const std::filesystem::path outputPath =
                std::filesystem::path("output") / "screenshots" / (name + ".png");
            const std::string outputPathText = outputPath.string();
            // A screenshot requested from the console should capture the screen beneath it.
            m_debugConsole.setEnabled(false);
            m_screenshotCaptureService.requestCapture(
                outputPath,
                [this](bool success, const std::string &message)
                {
                    m_debugConsole.addMessage(
                        success ? DebugConsole::MessageKind::Success : DebugConsole::MessageKind::Error,
                        message);
                });
            return commandResult(true, "Capture requested: " + outputPathText);
        },
        .readOnly = true});

    updateDebugConsoleDataOptions();
    m_debugConsole.addMessage(DebugConsole::MessageKind::Info, "OpenYAMM debug console ready. Type help.");
    m_debugConsoleCommandsRegistered = true;
}

void GameApplication::updateDebugConsoleDataOptions()
{
    std::vector<DebugConsole::ItemOption> itemOptions;

    if (m_commonGameDataLoaded)
    {
        for (const ItemDefinition &item : m_gameDataLoader.getItemTable().entries())
        {
            if (item.itemId == 0 || item.name.empty())
            {
                continue;
            }

            itemOptions.push_back({
                .itemId = item.itemId,
                .name = item.name,
                .unidentifiedName = item.unidentifiedName,
                .iconName = item.iconName,
                .skillGroup = item.skillGroup,
                .notes = item.notes,
            });
        }
    }

    m_debugConsole.setItemOptions(std::move(itemOptions));

    if (m_commonGameDataLoaded)
    {
        m_debugConsole.setMapOptionsFromMapStats(m_gameDataLoader.getMapStats());
    }
    else
    {
        m_debugConsole.setMapOptions({});
    }
}

bool GameApplication::initializeDebugConsoleRenderer()
{
    // The overlay also draws a gamepad's pointer (drawGamepadPointer): without the console it starts with the pointer.
    if (!m_settings.debugConsole && !m_gameInputSystem.gamepadPointer())
    {
        return true;
    }

    if (m_debugConsoleRendererInitialized)
    {
        return true;
    }

    IMGUI_CHECKVERSION();
    ImGui::CreateContext();
    ImGuiIO &io = ImGui::GetIO();
    io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
    io.IniFilename = nullptr;
    configureDebugConsoleStyle();

    SDL_Window *pWindow = SDL_GetKeyboardFocus();

    if (pWindow == nullptr)
    {
        pWindow = SDL_GetMouseFocus();
    }

    if (pWindow == nullptr)
    {
        int windowCount = 0;
        SDL_Window **ppWindows = SDL_GetWindows(&windowCount);

        if (ppWindows != nullptr && windowCount > 0)
        {
            pWindow = ppWindows[0];
        }

        SDL_free(ppWindows);
    }

    if (pWindow == nullptr || !ImGui_ImplSDL3_InitForOther(pWindow))
    {
        return false;
    }

    if (!m_debugConsoleRenderer.initialize())
    {
        ImGui_ImplSDL3_Shutdown();
        ImGui::DestroyContext();
        return false;
    }

    registerDebugConsoleCommands();
    m_debugConsoleRendererInitialized = true;
    return true;
}

void GameApplication::shutdownDebugConsoleRenderer()
{
    if (!m_debugConsoleRendererInitialized)
    {
        return;
    }

    m_debugConsoleRenderer.shutdown();
    ImGui_ImplSDL3_Shutdown();
    ImGui::DestroyContext();
    m_debugConsoleRendererInitialized = false;
    m_debugConsoleFrameBegun = false;
}

void GameApplication::beginDebugConsoleFrame()
{
    // A gamepad pointer without the console: the overlay starts with it.
    if (!m_debugConsoleRendererInitialized && m_gameInputSystem.gamepadPointer())
    {
        initializeDebugConsoleRenderer();
    }

    if (!m_debugConsoleRendererInitialized || m_debugConsoleFrameBegun)
    {
        return;
    }

    if (m_debugConsole.enabled())
    {
        SDL_Window *pWindow = SDL_GetMouseFocus();

        if (pWindow == nullptr)
        {
            pWindow = SDL_GetKeyboardFocus();
        }

        if (pWindow != nullptr)
        {
            SDL_SetWindowRelativeMouseMode(pWindow, false);
        }

        SDL_ShowCursor();
    }

    // With the console closed the game owns the cursor (the pad pointer hides it): ImGui must not show it.
    ImGuiIO &io = ImGui::GetIO();

    if (m_debugConsole.enabled())
    {
        io.ConfigFlags &= ~ImGuiConfigFlags_NoMouseCursorChange;
    }
    else
    {
        io.ConfigFlags |= ImGuiConfigFlags_NoMouseCursorChange;
    }

    ImGui_ImplSDL3_NewFrame();
    m_debugConsoleRenderer.newFrame();
    ImGui::NewFrame();
    m_debugConsoleFrameBegun = true;
}

bool GameApplication::drawGamepadPointer()
{
    const std::optional<std::array<float, 2>> pointer = m_gameInputSystem.gamepadPointer();

    if (!pointer)
    {
        if (m_gamepadCursorHidden)
        {
            SDL_ShowCursor();
            m_gamepadCursorHidden = false;
        }

        return false;
    }

    // The pad's pointer is the game's own: the system cursor would stand still where the mouse left it.
    SDL_HideCursor();
    m_gamepadCursorHidden = true;
    const float scale = std::max(1.0f, ImGui::GetIO().DisplaySize.y / 900.0f);
    const ImVec2 tip((*pointer)[0], (*pointer)[1]);
    const ImVec2 bottom(tip.x, tip.y + 19.0f * scale);
    const ImVec2 side(tip.x + 13.0f * scale, tip.y + 13.0f * scale);
    ImDrawList *pDrawList = ImGui::GetForegroundDrawList();
    pDrawList->AddTriangleFilled(tip, bottom, side, IM_COL32(245, 236, 210, 255));
    pDrawList->AddTriangle(tip, bottom, side, IM_COL32(20, 16, 10, 255), 1.5f * scale);
    return true;
}

void GameApplication::renderDebugConsoleFrame(int width, int height)
{
    if (!m_debugConsoleRendererInitialized || !m_debugConsoleFrameBegun)
    {
        return;
    }

    const Party *pActiveParty = nullptr;

    if (m_pMapSceneRuntime != nullptr)
    {
        pActiveParty = &m_pMapSceneRuntime->party();
    }
    else if (m_gameSession.partyState())
    {
        pActiveParty = &*m_gameSession.partyState();
    }

    m_debugConsole.setDebugToggleStates(
        m_settings.immortal,
        m_settings.unlimitedMana,
        pActiveParty != nullptr && pActiveParty->hasPartyBuff(PartyBuffId::Invisibility));
    const bool portalDebugDrawn = renderIndoorPortalDebugReadout(width, height);
    m_debugConsole.render(width, height);
    const bool gamepadPointerDrawn = drawGamepadPointer();
    ImGui::Render();
    // A command can close the console after ImGui has already built this frame's window.
    if (m_debugConsole.enabled() || portalDebugDrawn || gamepadPointerDrawn)
    {
        m_debugConsoleRenderer.renderDrawData(ImGui::GetDrawData());
    }
    m_debugConsoleFrameBegun = false;
}

void GameApplication::applyIndoorPortalDebugSettings(const IndoorPortalDebugSettings &settings)
{
    const bool profilerWas = m_indoorRenderer.portalDebugSettings().gpuPasses;
    m_indoorRenderer.setPortalDebugSettings(settings);
    if (profilerWas != settings.gpuPasses)
    {
        // Per-view GPU timer queries only while measuring (or for the launch's effect statistics).
        bgfx::setDebug(settings.gpuPasses || m_settings.effectStatsDelaySeconds >= 0.0f
            ? BGFX_DEBUG_PROFILER : BGFX_DEBUG_NONE);
    }
    m_portalDebugSums = {};
    m_portalDebugShown = {};
    m_portalDebugGpuSums.clear();
    m_portalDebugGpuNames.clear();
    m_portalDebugWindowStartTicks = 0;
}

bool GameApplication::renderIndoorPortalDebugReadout(int width, int height)
{
    const IndoorPortalDebugSettings &settings = m_indoorRenderer.portalDebugSettings();
    if (!settings.active() || m_pMapSceneRuntime == nullptr || m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        return false;
    }
    const IndoorPortalDebugStats &stats = m_indoorRenderer.portalDebugStats();
    if (!stats.valid)
    {
        return false;
    }

    // This frame's timings into the running second; bgfx reports the previous frame's GPU and draw counts.
    const bgfx::Stats *pBgfxStats = bgfx::getStats();
    m_portalDebugSums.frames += 1;
    const std::array<uint64_t, 8> cpu = {stats.cpuVisibilityNanoseconds, stats.cpuLightingNanoseconds,
        stats.cpuFacesNanoseconds, stats.cpuDecorationsNanoseconds, stats.cpuActorsNanoseconds,
        stats.cpuOpenSkyNanoseconds, stats.cpuTranslucentNanoseconds, stats.cpuTotalNanoseconds};
    for (size_t index = 0; index < cpu.size(); ++index)
    {
        m_portalDebugSums.cpuNanoseconds[index] += cpu[index];
    }
    if (pBgfxStats != nullptr)
    {
        m_portalDebugSums.drawCalls += pBgfxStats->numDraw;
        m_portalDebugSums.triangles += pBgfxStats->numPrims[bgfx::Topology::TriList]
            + pBgfxStats->numPrims[bgfx::Topology::TriStrip];
        if (pBgfxStats->gpuTimerFreq > 0)
        {
            if (pBgfxStats->gpuTimeEnd > pBgfxStats->gpuTimeBegin)
            {
                m_portalDebugSums.gpuFrameMicroseconds += uint64_t(pBgfxStats->gpuTimeEnd - pBgfxStats->gpuTimeBegin)
                    * 1000000 / uint64_t(pBgfxStats->gpuTimerFreq);
            }
            for (uint16_t index = 0; index < pBgfxStats->numViews; ++index)
            {
                const bgfx::ViewStats &view = pBgfxStats->viewStats[index];
                if (view.gpuTimeEnd <= view.gpuTimeBegin)
                {
                    continue;
                }
                if (m_portalDebugGpuSums.size() <= view.view)
                {
                    m_portalDebugGpuSums.resize(size_t(view.view) + 1, 0);
                    m_portalDebugGpuNames.resize(size_t(view.view) + 1);
                }
                m_portalDebugGpuSums[view.view] += uint64_t(view.gpuTimeEnd - view.gpuTimeBegin) * 1000000
                    / uint64_t(pBgfxStats->gpuTimerFreq);
                m_portalDebugGpuNames[view.view] = view.name;
            }
        }
    }
    const uint64_t now = SDL_GetTicks();
    if (m_portalDebugWindowStartTicks == 0)
    {
        m_portalDebugWindowStartTicks = now;
    }
    if (now - m_portalDebugWindowStartTicks >= 1000 && m_portalDebugSums.frames > 0)
    {
        const uint32_t frames = m_portalDebugSums.frames;
        PortalDebugAverages shown = {};
        shown.frames = uint32_t(uint64_t(frames) * 1000 / std::max<uint64_t>(now - m_portalDebugWindowStartTicks, 1));
        for (size_t index = 0; index < shown.cpuNanoseconds.size(); ++index)
        {
            shown.cpuNanoseconds[index] = m_portalDebugSums.cpuNanoseconds[index] / frames;
        }
        shown.gpuFrameMicroseconds = m_portalDebugSums.gpuFrameMicroseconds / frames;
        shown.drawCalls = m_portalDebugSums.drawCalls / frames;
        shown.triangles = m_portalDebugSums.triangles / frames;
        for (size_t view = 0; view < m_portalDebugGpuSums.size(); ++view)
        {
            if (m_portalDebugGpuSums[view] > 0)
            {
                shown.gpuViews.emplace_back(std::to_string(view) + " " + m_portalDebugGpuNames[view],
                    m_portalDebugGpuSums[view] / frames);
            }
        }
        m_portalDebugShown = std::move(shown);
        m_portalDebugSums = {};
        m_portalDebugGpuSums.assign(m_portalDebugGpuSums.size(), 0);
        m_portalDebugWindowStartTicks = now;
        if (settings.log)
        {
            std::ostringstream line;
            line << "[PortalView] map=" << m_gameSession.currentMapFileName() << " fps=" << m_portalDebugShown.frames
                 << " draw_calls=" << m_portalDebugShown.drawCalls
                 << " frame_triangles=" << m_portalDebugShown.triangles
                 << " gpu_frame_us=" << m_portalDebugShown.gpuFrameMicroseconds << ' '
                 << describeIndoorPortalDebugStats(stats);
            for (const auto &[name, microseconds] : m_portalDebugShown.gpuViews)
            {
                std::string key = name;
                std::replace(key.begin(), key.end(), ' ', '_');
                line << " gpu_view[" << key << "]=" << microseconds;
            }
            std::cout << line.str() << std::endl;
        }
    }

    bool drawn = false;
    if (settings.sectors)
    {
        // The sector ids at the traversed portals, in each sector's colour.
        // One label per sector within a few characters: a sector entered through a row of portals shows a few ids.
        constexpr float LabelSpacing = 48.0f;
        ImDrawList *pDrawList = ImGui::GetForegroundDrawList();
        std::vector<std::pair<int16_t, ImVec2>> placed;
        for (const IndoorPortalDebugLabel &label : stats.labels)
        {
            float x = 0.0f;
            float y = 0.0f;
            if (!m_indoorRenderer.projectGameplayWorldPointToScreen(label.position, width, height, x, y)
                || std::any_of(placed.begin(), placed.end(), [&](const std::pair<int16_t, ImVec2> &other)
                    {
                        return other.first == label.sectorId && std::fabs(other.second.x - x) < LabelSpacing
                            && std::fabs(other.second.y - y) < LabelSpacing;
                    }))
            {
                continue;
            }
            placed.emplace_back(label.sectorId, ImVec2(x, y));
            const uint32_t abgr = indoorPortalDebugSectorColor(label.sectorId);
            const std::string text = std::to_string(label.sectorId);
            pDrawList->AddText(ImVec2(x + 1.0f, y + 1.0f), IM_COL32(0, 0, 0, 220), text.c_str());
            pDrawList->AddText(ImVec2(x, y), IM_COL32(abgr & 0xff, (abgr >> 8) & 0xff, (abgr >> 16) & 0xff, 255),
                text.c_str());
            drawn = true;
        }
    }
    if (!settings.readout)
    {
        return drawn;
    }

    const auto us = [](uint64_t nanoseconds) { return double(nanoseconds) / 1000.0; };
    ImGui::SetNextWindowPos(ImVec2(8.0f, 8.0f), ImGuiCond_Always);
    ImGui::SetNextWindowBgAlpha(0.72f);
    const ImGuiWindowFlags flags = ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_AlwaysAutoResize
        | ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoFocusOnAppearing | ImGuiWindowFlags_NoNav
        | ImGuiWindowFlags_NoInputs;
    if (ImGui::Begin("Indoor portal view", nullptr, flags))
    {
        const PortalDebugAverages &shown = m_portalDebugShown;
        ImGui::Text("%s  eye sector %d  (%.0f, %.0f, %.0f)  %u fps", m_gameSession.currentMapFileName().c_str(),
            int(stats.eyeSectorId), stats.eye[0], stats.eye[1], stats.eye[2], shown.frames);
        ImGui::Text("sectors drawn %u   nodes %u   portals tested %u, traversed %u (rejected: facing %u, clipped %u, "
            "other %u)", stats.sectorsDrawn, stats.visibilityNodes, stats.portalsTested, stats.portalsTraversed,
            stats.portalsRejectedFacing, stats.portalsRejectedClipped, stats.portalsRejectedOther);
        ImGui::Text("visibility build %.0f us%s", us(stats.visibilityBuildNanoseconds),
            stats.visibilityRebuilt ? " (this frame)" : " (cached: still camera)");
        ImGui::Text("world faces: %u draws of %u batches, %u faces, %u triangles; in view %u faces; in portal "
            "frustums %u faces, %u triangles", stats.faceDraws, stats.batchesSubmitted, stats.facesSubmitted,
            stats.trianglesSubmitted, stats.facesInView, stats.facesInPortals, stats.trianglesInPortals);
        ImGui::Text("distinct textures %u;  tiles of %.0f in portal frustums: %u draws, %u triangles",
            stats.batchTextures, settings.tileSize, stats.tileDraws, stats.tileTriangles);
        ImGui::Text("frame: %llu draw calls, %llu triangles", static_cast<unsigned long long>(shown.drawCalls),
            static_cast<unsigned long long>(shown.triangles));
        ImGui::Separator();
        ImGui::Text("CPU us (1 s mean): visibility %.0f  lighting %.0f  faces %.0f  decorations %.0f  actors %.0f  "
            "sky %.0f  translucent %.0f  render %.0f", us(shown.cpuNanoseconds[0]), us(shown.cpuNanoseconds[1]),
            us(shown.cpuNanoseconds[2]), us(shown.cpuNanoseconds[3]), us(shown.cpuNanoseconds[4]),
            us(shown.cpuNanoseconds[5]), us(shown.cpuNanoseconds[6]), us(shown.cpuNanoseconds[7]));
        if (settings.gpuPasses)
        {
            ImGui::Text("GPU us (1 s mean): frame %llu", static_cast<unsigned long long>(shown.gpuFrameMicroseconds));
            for (const auto &[name, microseconds] : shown.gpuViews)
            {
                ImGui::Text("  %6llu  %s", static_cast<unsigned long long>(microseconds), name.c_str());
            }
        }
        else
        {
            ImGui::TextUnformatted("GPU per pass: portals gpu on");
        }
        ImGui::Separator();
        ImGui::TextUnformatted("sector  faces  in portals  triangles  batches  tiles  portals tested  of faces");
        const size_t rows = std::min<size_t>(stats.sectors.size(), 12);
        for (size_t index = 0; index < rows; ++index)
        {
            const IndoorPortalDebugSector &sector = stats.sectors[index];
            const uint32_t abgr = indoorPortalDebugSectorColor(sector.sectorId);
            ImGui::TextColored(ImVec4(float(abgr & 0xff) / 255.0f, float((abgr >> 8) & 0xff) / 255.0f,
                float((abgr >> 16) & 0xff) / 255.0f, 1.0f), "%6d %6u %11u %10u %8u %6u %15u %9u",
                int(sector.sectorId), sector.faces, sector.facesInPortals, sector.triangles, sector.batches,
                sector.tileDraws, sector.portalsTested, sector.totalFaces);
        }
        if (stats.sectors.size() > rows)
        {
            ImGui::Text("... %zu more sectors", stats.sectors.size() - rows);
        }
    }
    ImGui::End();
    return true;
}

bool GameApplication::loadMawTestPartyCatalog(MawTestPartyCatalog &catalog, std::string &error) const
{
    const std::optional<std::string> text =
        m_pAssetFileSystem != nullptr ? m_pAssetFileSystem->readTextFile(MawTestPartyCatalogPath) : std::nullopt;

    if (!text)
    {
        error = std::string("No test party catalog at ") + MawTestPartyCatalogPath;
        return false;
    }

    if (!catalog.loadFromYaml(*text, error))
    {
        error = std::string(MawTestPartyCatalogPath) + ": " + error;
        return false;
    }

    return true;
}

bool GameApplication::processPendingTestParty()
{
    if (!m_pendingTestParty)
    {
        return false;
    }

    const std::vector<std::string> args = *m_pendingTestParty;
    m_pendingTestParty.reset();
    const auto fail = [this](const std::string &message)
    {
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, message);
        return true;
    };
    MawTestPartyCatalog catalog;
    MawTestPartyRequest request;
    std::string error;

    if (!loadMawTestPartyCatalog(catalog, error) || !activateRuleset(MawTestPartyRulesetId, error)
        || !parseMawTestPartyRequest(args, catalog, request, error))
    {
        return fail(error);
    }

    NewGameOptions options;
    options.ruleset.id = MawTestPartyRulesetId;
    options.ruleset.options = m_gameDataLoader.activeRuleset().defaultOptions();

    if (!applyRulesetOptionIds(request.rulesetOptions, options.ruleset.options)
        || !m_gameDataLoader.activeRuleset().offers(options.ruleset.options))
    {
        return fail("MAW does not offer the options " + request.rulesetOptions);
    }

    // The shells only carry the classes and portraits; the stage's party replaces them once the game has begun.
    if (!startNewSessionFromCharacterCreation(mawTestPartyShells(request, m_gameDataLoader), options, true))
    {
        return fail("The new MAW game did not start.");
    }

    // The console marked the playthrough it ran in; the new game starts at the stage's party and level.
    m_gameSession.playthroughStatistics().markAssisted(std::string(Engine::trNoop("test party")));

    Party *pParty = m_pMapSceneRuntime != nullptr ? &m_pMapSceneRuntime->party() : nullptr;
    MawRules *pMawRules = m_gameSession.mawRules();

    if (pParty == nullptr || pMawRules == nullptr)
    {
        return fail("The new game has no MAW party.");
    }

    const std::string result = applyMawTestParty(
        *pParty, *pMawRules, m_gameDataLoader, catalog, request, uint32_t(m_gameSession.randomRootSeed()));
    synchronizeSessionFromRuntime();
    m_debugConsole.addMessage(DebugConsole::MessageKind::Success, result);

    if (!request.pStage->map.empty())
    {
        if (const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(request.pStage->map))
        {
            m_pendingDebugMapJump = PendingDebugMapJump{.mapId = int(pMap->id)};
        }
    }

    return true;
}

bool GameApplication::processPendingDebugMapJump()
{
    if (!m_pendingDebugMapJump.has_value())
    {
        return false;
    }

    const PendingDebugMapJump pendingJump = *m_pendingDebugMapJump;
    const int mapId = pendingJump.mapId;
    m_pendingDebugMapJump.reset();

    if (m_pAssetFileSystem == nullptr)
    {
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump unavailable: no asset filesystem.");
        return false;
    }

    const MapStatsEntry *pTargetMap = m_gameDataLoader.getMapStats().findById(static_cast<uint32_t>(mapId));

    if (pTargetMap == nullptr)
    {
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump failed: unknown map id.");
        return false;
    }

    const std::string previousMapFileName = m_gameSession.currentMapFileName();
    const bool isSameMapJump = sameMapFileName(pTargetMap->fileName, previousMapFileName);
    EventRuntimeState *pLeavingRuntimeState =
        m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;
    PendingMapLeaveOutputs onLeaveOutputs = {};

    if (!isSameMapJump)
    {
        executeCurrentMapOnLeaveEvents(pTargetMap->fileName);
        onLeaveOutputs = pLeavingRuntimeState != nullptr
            ? consumePendingMapLeaveOutputs(*pLeavingRuntimeState)
            : PendingMapLeaveOutputs{};
    }

    captureCurrentSceneState();
    // A jump leads to the map itself, out of any instance.
    m_gameSession.setMapInstanceId({});

    if (!activateWorldForMap(*pTargetMap))
    {
        if (pLeavingRuntimeState != nullptr
            && m_pMapSceneRuntime != nullptr
            && m_pMapSceneRuntime->eventRuntimeState() == pLeavingRuntimeState)
        {
            appendPendingMapLeaveOutputs(*pLeavingRuntimeState, std::move(onLeaveOutputs));
        }

        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump failed: world switch failed.");
        return false;
    }
    const std::string targetWorldId = normalizeWorldId(pTargetMap->worldId);
    MapLoadTimingLogger timingLogger(pTargetMap->fileName, "debug_map_jump");
    timingLogger.stage("world activated");

    beginLoadingOverlay(LoadingOverlayScreen::Presentation::Fullscreen, pTargetMap->fileName);
    pumpLoadingOverlayAnimation();
    timingLogger.stage("loading overlay begun");

    if (!m_gameDataLoader.loadMapByIdForGameplay(*m_pAssetFileSystem, mapId,
            m_gameSession.savedMapDoomfall(pTargetMap->fileName).density))
    {
        if (pLeavingRuntimeState != nullptr
            && m_pMapSceneRuntime != nullptr
            && m_pMapSceneRuntime->eventRuntimeState() == pLeavingRuntimeState)
        {
            appendPendingMapLeaveOutputs(*pLeavingRuntimeState, std::move(onLeaveOutputs));
        }

        cancelLoadingOverlay();
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump failed: map load failed.");
        return false;
    }
    timingLogger.stage("game data loader map load");

    reachLoadingProgress(LoadingMapDataFraction);
    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();

    if (!selectedMap)
    {
        if (pLeavingRuntimeState != nullptr
            && m_pMapSceneRuntime != nullptr
            && m_pMapSceneRuntime->eventRuntimeState() == pLeavingRuntimeState)
        {
            appendPendingMapLeaveOutputs(*pLeavingRuntimeState, std::move(onLeaveOutputs));
        }

        cancelLoadingOverlay();
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump failed: selected map missing.");
        return false;
    }

    m_gameSession.setCurrentMapFileName(selectedMap->map.fileName);
    shutdownRenderer();
    timingLogger.stage("renderer shutdown");

    if (!initializeSelectedMapRuntime(true))
    {
        cancelLoadingOverlay();
        m_debugConsole.addMessage(DebugConsole::MessageKind::Error, "Map jump failed: runtime init failed.");
        return false;
    }
    timingLogger.stage("runtime and view initialized");

    if (!isSameMapJump)
    {
        EventRuntimeState *pArrivingRuntimeState =
            m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;

        if (pArrivingRuntimeState != nullptr)
        {
            appendPendingMapLeaveOutputs(*pArrivingRuntimeState, std::move(onLeaveOutputs));
        }
    }

    std::optional<int32_t> debugStartDirectionDegrees;

    if (pendingJump.start.has_value())
    {
        const DebugMapJumpStart &start = *pendingJump.start;

        if (m_pMapSceneRuntime != nullptr
            && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            && m_pOutdoorPartyRuntime != nullptr)
        {
            m_pOutdoorPartyRuntime->teleportTo(
                static_cast<float>(start.x),
                static_cast<float>(start.y),
                static_cast<float>(start.z));
        }
        else if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
            pIndoorRuntime->partyRuntime().teleportPartyPosition(
                static_cast<float>(start.x),
                static_cast<float>(start.y),
                static_cast<float>(start.z));
        }

        const int32_t normalizedYawUnits = ((start.directionYawUnits % 2048) + 2048) % 2048;
        const int32_t directionDegrees = normalizedYawUnits * 360 / 2048;
        debugStartDirectionDegrees = directionDegrees;
        const float yawRadians = mapMoveHeadingDegreesToYawRadians(directionDegrees);

        if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
        {
            m_outdoorGameView.setCameraAngles(yawRadians, m_outdoorGameView.cameraPitchRadians());
        }
        else if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            m_indoorRenderer.setCameraAngles(yawRadians, m_indoorRenderer.cameraPitchRadians());
        }
    }
    else if (selectedMap->indoorMapData.has_value()
        && selectedMap->indoorMapData->partyStartPoint.has_value()
        && m_pMapSceneRuntime != nullptr
        && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        int32_t directionDegrees = selectedMap->indoorMapData->partyStartPoint->facingDegrees % 360;

        if (directionDegrees < 0)
        {
            directionDegrees += 360;
        }

        debugStartDirectionDegrees = directionDegrees;
        const float yawRadians = mapMoveHeadingDegreesToYawRadians(directionDegrees);
        m_indoorRenderer.setCameraAngles(yawRadians, m_indoorRenderer.cameraPitchRadians());
    }
    timingLogger.stage("debug start applied");
    const std::string sceneKind =
        m_pMapSceneRuntime != nullptr ? sceneKindName(m_pMapSceneRuntime->kind()) : "none";
    GAMEPLAY_DEBUG_TRACE(
        "map_loaded source=debug_console map=\"" + selectedMap->map.fileName + "\""
        + " scene_kind=" + sceneKind
        + " game_minutes=" + std::to_string(m_gameSession.gameMinutes())
        + " initialize_view=true"
        + " start_override=" + (pendingJump.start.has_value() ? "true" : "false"));
    GAMEPLAY_DEBUG_TRACE(
        "console_debug_map_load_travel map=\"" + selectedMap->map.fileName + "\""
        + " target=\"" + selectedMap->map.name + "\""
        + " map_id=" + std::to_string(selectedMap->map.id)
        + " scene_kind=" + sceneKind
        + " game_minutes=" + std::to_string(m_gameSession.gameMinutes())
        + " source=debug_console"
        + " start_override=" + (pendingJump.start.has_value() ? "true" : "false")
        + " pos="
        + (pendingJump.start.has_value()
            ? "(" + std::to_string(pendingJump.start->x)
                + "," + std::to_string(pendingJump.start->y)
                + "," + std::to_string(pendingJump.start->z) + ")"
            : std::string("none"))
        + " direction_degrees="
        + (debugStartDirectionDegrees.has_value()
            ? std::to_string(*debugStartDirectionDegrees)
            : std::string("none")));

    reachLoadingProgress(LoadingSessionFraction);
    completeLoadingOverlay();
    synchronizeSessionFromRuntime();
    timingLogger.stage("debug map jump complete");
    m_debugConsole.addMessage(
        DebugConsole::MessageKind::Success,
        "Jumped to [" + upperSearchText(targetWorldId) + "] "
            + selectedMap->map.fileName + " - " + selectedMap->map.name);

    if (selectedMap->indoorMapData.has_value()
        && !selectedMap->indoorMapData->partyStartPoint.has_value()
        && !pendingJump.start.has_value())
    {
        m_debugConsole.addMessage(
            DebugConsole::MessageKind::Warning,
            "Indoor debug jump used the fallback start because this BLV has no Party Start marker.");
    }

    m_debugConsole.setEnabled(false);
    m_gameSession.requestRelativeMouseMotionReset();
    return true;
}

void GameApplication::handleSdlEvent(const SDL_Event &event)
{
    if (event.type == SDL_EVENT_KEY_DOWN || event.type == SDL_EVENT_MOUSE_BUTTON_DOWN
        || event.type == SDL_EVENT_MOUSE_MOTION || event.type == SDL_EVENT_MOUSE_WHEEL
        || event.type == SDL_EVENT_FINGER_DOWN || event.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN
        || event.type == SDL_EVENT_GAMEPAD_AXIS_MOTION)
    {
        m_lastPlayerInputTicks = SDL_GetTicks();
    }

#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    // PrintScreen saves the frame on every screen, the debug console included.
    if (event.type == SDL_EVENT_KEY_DOWN && !event.key.repeat && event.key.scancode == SDL_SCANCODE_PRINTSCREEN)
    {
        requestScreenshotFile();
        return;
    }
#endif

    if (m_debugConsoleRendererInitialized)
    {
        ImGui_ImplSDL3_ProcessEvent(&event);
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        const bool debugConsoleConsumedAndroidTouch =
            m_debugConsole.enabled() && submitAndroidFingerEventToImGui(event);
#else
        const bool debugConsoleConsumedAndroidTouch = false;
#endif

        if (m_settings.debugConsole
            && event.type == SDL_EVENT_KEY_DOWN
            && !event.key.repeat
            && (event.key.key == SDLK_GRAVE || event.key.scancode == SDL_SCANCODE_GRAVE))
        {
            m_debugConsole.toggleEnabled();
            m_gameSession.requestRelativeMouseMotionReset();
            return;
        }

        // A pad plugged in or out while the console has the keyboard still reaches the game's pad list.
        if (m_debugConsole.wantsGameplayInputBlocked() && event.type != SDL_EVENT_GAMEPAD_ADDED
            && event.type != SDL_EVENT_GAMEPAD_REMOVED)
        {
            const ImGuiIO &io = ImGui::GetIO();

            if (event.type == SDL_EVENT_TEXT_INPUT
                || event.type == SDL_EVENT_KEY_DOWN
                || event.type == SDL_EVENT_KEY_UP
                || event.type == SDL_EVENT_MOUSE_BUTTON_DOWN
                || event.type == SDL_EVENT_MOUSE_BUTTON_UP
                || event.type == SDL_EVENT_MOUSE_WHEEL
                || debugConsoleConsumedAndroidTouch
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
                || isAndroidFingerEvent(event)
#endif
                || io.WantCaptureKeyboard
                || io.WantCaptureMouse)
            {
                return;
            }
        }
    }

    if (handleCoopChatSdlEvent(event) || handlePendingInputPromptSdlEvent(event))
    {
        return;
    }

    IScreen *pActiveScreen = m_screenManager.activeScreen();

    m_gameInputSystem.handleSdlEvent(event);

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    const bool activeScreenHandlesTouchDirectly =
        pActiveScreen != nullptr
        && (dynamic_cast<CutsceneVideoScreen *>(pActiveScreen) != nullptr
            || dynamic_cast<WinGameScreen *>(pActiveScreen) != nullptr);

    if (activeScreenHandlesTouchDirectly && isAndroidFingerEvent(event))
    {
        pActiveScreen->handleSdlEvent(event);
        return;
    }

    if (m_gameInputSystem.consumeMobileDebugConsoleToggleRequested())
    {
        if (m_settings.debugConsole && m_debugConsoleRendererInitialized)
        {
            m_debugConsole.toggleEnabled();
            m_gameSession.requestRelativeMouseMotionReset();
        }

        return;
    }
#endif

    if (pActiveScreen != nullptr)
    {
        pActiveScreen->handleSdlEvent(event);
    }
}

bool GameApplication::pendingInputPromptActive() const
{
    if (m_screenManager.activeScreen() != nullptr)
    {
        return false;
    }

    const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    const EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;
    const EventDialogContent &activeDialog = m_gameSession.gameplayScreenRuntime().activeEventDialog();

    return activeDialog.isActive
        && pRuntimeState != nullptr
        && pRuntimeState->pendingInputPrompt
        && pRuntimeState->pendingInputPrompt->kind == EventRuntimeState::PendingInputPrompt::Kind::InputString;
}

bool GameApplication::applicationTextInputActive() const
{
    if (m_debugConsoleRendererInitialized && m_debugConsole.enabled() && ImGui::GetIO().WantTextInput)
    {
        return true;
    }

    const IScreen *pActiveScreen = m_screenManager.activeScreen();

    if (pActiveScreen != nullptr)
    {
        return pActiveScreen->textInputActive();
    }

    if (pendingInputPromptActive() || m_coopChatEntry)
    {
        return true;
    }

    const GameplayScreenRuntime &gameplayScreenRuntime = m_gameSession.gameplayScreenRuntime();
    const GameplayUiController::SaveGameScreenState &saveGameScreen = gameplayScreenRuntime.saveGameScreenState();

    return (saveGameScreen.active && saveGameScreen.editActive)
        || gameplayScreenRuntime.houseBankState().inputActive()
        || GameplayUiController::characterScreenSearchActive(gameplayScreenRuntime.characterScreenReadOnly())
        || GameplayUiController::journalSearchActive(gameplayScreenRuntime.journalScreenStateReadOnly())
        || GameplayUiController::spellbookSearchActive(gameplayScreenRuntime.spellbookReadOnly())
        || GameplaySoloBarSelector::wantsTextInput(gameplayScreenRuntime);
}

bool GameApplication::handleCoopChatSdlEvent(const SDL_Event &event)
{
    if (!m_coopChatEntry)
    {
        return false;
    }

    if (event.type == SDL_EVENT_TEXT_INPUT)
    {
        if (event.text.text != nullptr)
        {
            Engine::Utf8::appendPrintable(*m_coopChatEntry, event.text.text, Coop::MaxChatLength / 2);
        }

        return true;
    }

    // While the line is open every key is the line's: none reaches the game.
    if (event.type != SDL_EVENT_KEY_DOWN)
    {
        return event.type == SDL_EVENT_KEY_UP;
    }

    switch (event.key.key)
    {
        case SDLK_RETURN:
        case SDLK_KP_ENTER:
            m_pCoopSession->sayChat(*m_coopChatEntry);
            m_coopChatEntry.reset();
            break;

        case SDLK_ESCAPE:
            m_coopChatEntry.reset();
            break;

        case SDLK_BACKSPACE:
            Engine::Utf8::popBack(*m_coopChatEntry);
            break;

        default:
            break;
    }

    return true;
}

void GameApplication::updateCoopChat(int width, int height)
{
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    const bool inSession = m_pCoopSession->hosting() || m_pCoopSession->joined();

    if (!inSession)
    {
        m_coopChatEntry.reset();
        m_coopChatShownSerial = m_pCoopSession->chatSerial();
        m_coopChatOpenedPanel = false;
        return;
    }

    // What was said since the last frame goes into the log, where the players read it, and onto the status bar,
    // so that a line is seen while the log is closed.
    const std::deque<CoopSession::ChatLine> &lines = m_pCoopSession->chatLines();
    const uint32_t serial = m_pCoopSession->chatSerial();
    const size_t unseen = std::min<size_t>(serial - m_coopChatShownSerial, lines.size());

    for (size_t index = lines.size() - unseen; index < lines.size(); ++index)
    {
        CombatLogEntry entry;
        entry.kind = CombatLogKind::Chat;
        entry.attacker = lines[index].name;
        entry.target = lines[index].text;
        screenRuntime.combatLog().add(std::move(entry), false);

        if (lines[index].player != m_pCoopSession->ownPlayer())
        {
            screenRuntime.setStatusBarEvent(lines[index].name + ": " + lines[index].text, 5.0f);
        }

        // The first thing said in a session opens the panel it is read in; after that the player's own toggle
        // holds.
        if (!m_coopChatOpenedPanel)
        {
            m_coopChatOpenedPanel = true;
            screenRuntime.combatLogPanel().setOpen(true);
        }
    }

    m_coopChatShownSerial = serial;

    if (m_coopChatEntry)
    {
        // The line being typed, with its caret.
        screenRuntime.setStatusBarEvent(Engine::tr("Say: {text}", {{"text", *m_coopChatEntry + "_"}}), 0.2f);
        return;
    }

    if (screenRuntime.currentHudScreenState() != GameplayHudScreenState::Gameplay
        || m_debugConsole.wantsGameplayInputBlocked())
    {
        return;
    }

    const GameplayInputFrame &inputFrame = m_gameInputSystem.frame();

    if (inputFrame.action(KeyboardAction::CoopChat).pressed)
    {
        m_coopChatEntry.emplace();
        return;
    }

    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    if (!inputFrame.action(KeyboardAction::CoopPing).pressed || pWorldRuntime == nullptr)
    {
        return;
    }

    // The place under the middle of the view: what the player looks at.
    const GameplayWorldPickRequest request = pWorldRuntime->buildWorldPickRequest(
        GameplayWorldPickRequestInput{float(width) * 0.5f, float(height) * 0.5f, width, height, true});
    const GameplayWorldHit hit = pWorldRuntime->pickMouseInteractionTarget(request);
    bx::Vec3 point = {pWorldRuntime->partyX(), pWorldRuntime->partyY(), pWorldRuntime->partyFootZ()};

    if (hit.ground && hit.ground->isValid)
    {
        point = hit.ground->worldPoint;
    }
    else if (hit.actor)
    {
        point = hit.actor->hitPoint;
    }
    else
    {
        // Nothing under it within reach: a stretch ahead of the player, at the height it stands.
        const float yaw = pWorldRuntime->gameplayCameraYawRadians();
        point.x += std::cos(yaw) * 1024.0f;
        point.y += std::sin(yaw) * 1024.0f;
    }

    m_pCoopSession->sendPing(point.x, point.y, point.z);
}

bool GameApplication::handlePendingInputPromptSdlEvent(const SDL_Event &event)
{
    if (!pendingInputPromptActive())
    {
        return false;
    }

    if (event.type == SDL_EVENT_TEXT_INPUT)
    {
        if (event.text.text != nullptr && m_pendingInputText.size() < MaxPendingInputLength)
        {
            const size_t remaining = MaxPendingInputLength - m_pendingInputText.size();
            m_pendingInputText.append(event.text.text, std::min(remaining, std::strlen(event.text.text)));
            GAMEPLAY_DEBUG_TRACE(
                "input_prompt_text_input text=" + traceInputPromptQuoted(event.text.text)
                + " current=" + traceInputPromptQuoted(m_pendingInputText));
        }

        return true;
    }

    if (event.type == SDL_EVENT_FINGER_UP)
    {
        m_pendingInputTapped = true;
    }

    if (event.type != SDL_EVENT_KEY_DOWN)
    {
        return false;
    }

    if (event.key.repeat)
    {
        return true;
    }

    GAMEPLAY_DEBUG_TRACE(
        "input_prompt_key_down key=" + std::to_string(static_cast<int>(event.key.key))
        + " scancode=" + std::to_string(static_cast<int>(event.key.scancode)));

    switch (event.key.key)
    {
        case SDLK_RETURN:
        case SDLK_KP_ENTER:
            finishPendingInputPrompt(true);
            return true;

        case SDLK_ESCAPE:
            finishPendingInputPrompt(false);
            return true;

        case SDLK_BACKSPACE:
            if (!m_pendingInputText.empty())
            {
                m_pendingInputText.pop_back();
            }
            return true;

        default:
            return true;
    }
}

void GameApplication::clearPendingInputPromptUi(bool clearStatusBar)
{
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    if (m_pendingInputTextActive)
    {
        SDL_Window *pWindow = SDL_GetKeyboardFocus();

        if (pWindow != nullptr)
        {
            SDL_StopTextInput(pWindow);
        }
    }
#endif

    m_pendingInputTextActive = false;
    m_pendingInputTapped = false;
    m_pendingInputText.clear();
    m_pendingInputStatusText.clear();

    if (clearStatusBar)
    {
        m_gameSession.gameplayScreenRuntime().setStatusBarEvent(" ", 0.01f);
    }
}

void GameApplication::updatePendingInputPrompt()
{
    {
        IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
        EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

        if (pRuntimeState != nullptr
            && pRuntimeState->pendingInputPrompt
            && pRuntimeState->pendingDialogueContext
            && !m_gameSession.gameplayScreenRuntime().activeEventDialog().isActive)
        {
            m_gameSession.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
        }
    }

    if (!pendingInputPromptActive())
    {
        IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
        EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;
        const EventDialogContent &activeDialog = m_gameSession.gameplayScreenRuntime().activeEventDialog();

        if (pRuntimeState != nullptr && pRuntimeState->pendingInputPrompt)
        {
            GAMEPLAY_DEBUG_TRACE(
                "input_prompt_not_active"
                + traceInputPromptFields(
                    *pRuntimeState->pendingInputPrompt,
                    pWorldRuntime != nullptr ? pWorldRuntime->mapName() : std::string(),
                    pWorldRuntime != nullptr ? pWorldRuntime->gameMinutes() : -1.0f)
                + " active_screen=" + (m_screenManager.activeScreen() != nullptr ? std::string("true") : std::string("false"))
                + " active_dialog=" + (activeDialog.isActive ? std::string("true") : std::string("false"))
                + " will_reset=" + (!activeDialog.isActive ? std::string("true") : std::string("false")));
        }

        if (pRuntimeState != nullptr && pRuntimeState->pendingInputPrompt
            && !activeDialog.isActive
            && !pRuntimeState->pendingDialogueContext)
        {
            pRuntimeState->pendingInputPrompt.reset();
        }

        clearPendingInputPromptUi(m_pendingInputTextActive || !m_pendingInputStatusText.empty());
        return;
    }

    if (!m_pendingInputTextActive)
    {
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
        SDL_Window *pWindow = SDL_GetKeyboardFocus();

        if (pWindow != nullptr)
        {
            SDL_StartTextInput(pWindow);
        }
#endif

        m_pendingInputTextActive = true;

        IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
        EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

        if (pWorldRuntime != nullptr && pRuntimeState != nullptr && pRuntimeState->pendingInputPrompt)
        {
            GAMEPLAY_DEBUG_TRACE(
                "input_prompt_opened"
                + traceInputPromptFields(
                    *pRuntimeState->pendingInputPrompt,
                    pWorldRuntime->mapName(),
                    pWorldRuntime->gameMinutes()));
        }
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    // The tap did not close the question. SDL still counts the text input as active after the player hides the
    // keyboard, so it is stopped here and EngineApplication starts it again, which shows the keyboard.
    if (m_pendingInputTapped)
    {
        SDL_Window *pWindow = SDL_GetKeyboardFocus();

        if (pWindow != nullptr && !SDL_ScreenKeyboardShown(pWindow))
        {
            SDL_StopTextInput(pWindow);
        }
    }
#endif
    m_pendingInputTapped = false;

    const std::string statusText = Engine::tr("Answer: {answer}_", {{"answer", m_pendingInputText}});

    if (statusText != m_pendingInputStatusText)
    {
        m_pendingInputStatusText = statusText;
        m_gameSession.gameplayScreenRuntime().setStatusBarEvent(statusText, 3600.0f);
    }
}

void GameApplication::finishPendingInputPrompt(bool accepted)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    if (pWorldRuntime == nullptr || pRuntimeState == nullptr || !pRuntimeState->pendingInputPrompt)
    {
        clearPendingInputPromptUi(false);
        return;
    }

    const EventRuntimeState::PendingInputPrompt prompt = *pRuntimeState->pendingInputPrompt;
    pRuntimeState->pendingInputPrompt.reset();
    const std::string submittedInput = m_pendingInputText;
    const std::string promptMapName = pWorldRuntime->mapName();
    const float promptGameMinutes = pWorldRuntime->gameMinutes();

    clearPendingInputPromptUi(true);

    if (!accepted)
    {
        GAMEPLAY_DEBUG_TRACE(
            "input_prompt_canceled"
            + traceInputPromptFields(prompt, promptMapName, promptGameMinutes));
        m_skipGameplayUpdateUntilPromptSubmitKeysReleased = true;
        return;
    }

    const std::string normalizedInput = normalizePromptAnswer(submittedInput);

    bool matchedAnswer = false;
    size_t matchedAnswerIndex = 0;
    const std::vector<std::string> answers = resolvePendingInputAnswers(prompt);

    // An answer counts in English and in the interface language (docs/LOCALIZATION.md).
    const std::string answerContext = Engine::mapTextContext(pRuntimeState->mapFileName);

    for (size_t answerIndex = 0; answerIndex < answers.size(); ++answerIndex)
    {
        const std::string &answer = answers[answerIndex];
        const std::string normalizedAnswer = normalizePromptAnswer(answer);

        if (!answer.empty()
            && (normalizedAnswer == normalizedInput
                || normalizePromptAnswer(Engine::localize(answer, answerContext)) == normalizedInput))
        {
            matchedAnswer = true;
            matchedAnswerIndex = answerIndex;
            break;
        }
    }

    uint8_t continueStep = prompt.continueStep;
    if (matchedAnswer)
    {
        if (matchedAnswerIndex < prompt.answerContinueSteps.size()
            && prompt.answerContinueSteps[matchedAnswerIndex] != 0)
        {
            continueStep = prompt.answerContinueSteps[matchedAnswerIndex];
        }
        else if (prompt.correctStep != 0)
        {
            continueStep = prompt.correctStep;
        }
    }
    const EventDialogContent previousDialog = m_gameSession.gameplayScreenRuntime().activeEventDialog();
    const bool promptStartedFromMapEvent =
        pRuntimeState->pendingDialogueContext
        && pRuntimeState->pendingDialogueContext->kind == DialogueContextKind::MapEvent;
    size_t previousMessageCount = 0;
    const bool executed = promptStartedFromMapEvent
        ? pWorldRuntime->executeMapEvent(prompt.eventId, previousMessageCount, continueStep)
        : pWorldRuntime->executeNpcTopicEvent(prompt.eventId, previousMessageCount, continueStep);

    GAMEPLAY_DEBUG_TRACE(
        "input_prompt_answered"
        + traceInputPromptFields(prompt, promptMapName, promptGameMinutes)
        + " answer=" + traceInputPromptQuoted(submittedInput)
        + " matched=" + (matchedAnswer ? "true" : "false")
        + " matched_index=" + (matchedAnswer ? std::to_string(matchedAnswerIndex) : std::string("none"))
        + " selected_continue_step=" + std::to_string(continueStep)
        + " executed=" + (executed ? "true" : "false")
        + " source_kind=" + (promptStartedFromMapEvent ? std::string("map_event") : std::string("npc_topic")));

    if (executed && promptStartedFromMapEvent)
    {
        previousMessageCount = 0;
    }

    if (executed && !pRuntimeState->pendingDialogueContext && previousDialog.isActive && previousDialog.sourceId != 0)
    {
        EventRuntimeState::PendingDialogueContext context = {};
        context.kind = previousDialog.isHouseDialog ? DialogueContextKind::HouseService : DialogueContextKind::NpcTalk;
        context.sourceId = previousDialog.sourceId;
        context.hostHouseId = pRuntimeState->dialogueState.hostHouseId;

        if (context.kind == DialogueContextKind::HouseService && context.hostHouseId == 0)
        {
            context.hostHouseId = context.sourceId;
        }

        pRuntimeState->pendingDialogueContext = std::move(context);
    }

    if (executed)
    {
        GameplayHeldItemController::applyGrantedEventItemsToHeldInventory(
            m_gameSession.gameplayScreenRuntime(),
            *pRuntimeState,
            m_gameSession.data().itemTable());
    }

    if (executed
        && pRuntimeState->pendingDialogueContext
        && pRuntimeState->pendingDialogueContext->kind == DialogueContextKind::MapEvent
        && pRuntimeState->messages.size() <= previousMessageCount
        && !pRuntimeState->pendingInputPrompt)
    {
        pRuntimeState->pendingDialogueContext.reset();
    }

    if (executed && !pRuntimeState->pendingDialogueContext)
    {
        m_gameSession.gameplayScreenRuntime().activeEventDialog() = {};
    }

    m_skipGameplayUpdateUntilPromptSubmitKeysReleased = true;

    if (executed)
    {
        presentPendingInputPromptDialogResult(previousMessageCount);
    }
}

void GameApplication::presentPendingInputPromptDialogResult(size_t previousMessageCount)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    if (pWorldRuntime == nullptr || pRuntimeState == nullptr || !pRuntimeState->pendingDialogueContext)
    {
        return;
    }

    const MapStatsEntry *pCurrentMap =
        m_gameDataLoader.getMapStats().findByFileName(m_gameSession.currentMapFileName());

    m_gameSession.gameplayScreenRuntime().activeEventDialog() = buildEventDialogContent(
        *pRuntimeState,
        previousMessageCount,
        true,
        pWorldRuntime->globalEventProgram(),
        &m_gameDataLoader.getHouseTable(),
        &m_gameDataLoader.getClassSkillTable(),
        &m_gameDataLoader.getNpcDialogTable(),
        &m_gameDataLoader.getTransitionTable(),
        pCurrentMap,
        &m_gameDataLoader.getMapStats().getEntries(),
        pWorldRuntime->party(),
        pWorldRuntime,
        pWorldRuntime->gameMinutes(),
        &m_gameDataLoader.getMergedNpcProfessionTable(),
        &m_gameDataLoader.getMergedNewsProfessionTopicTable(),
        &m_gameDataLoader.getMergedNpcBtbTable(),
        nullptr,
        &m_gameDataLoader.getMergedContinentSettingTable());

}

std::vector<std::string> GameApplication::resolvePendingInputAnswers(
    const EventRuntimeState::PendingInputPrompt &prompt) const
{
    return prompt.answers;
}

std::filesystem::path GameApplication::settingsFilePath() const
{
    return std::filesystem::path("settings.ini");
}

bool GameApplication::saveSettings(const GameSettings &settings, std::string &error) const
{
    return !m_config.saveSettings || saveGameSettings(settingsFilePath(), settings, error);
}

void GameApplication::loadOrCreateSettings()
{
    m_settings = GameSettings::createDefault();
    const std::filesystem::path path = settingsFilePath();
    std::string error;
    bool loadFailed = false;

    if (std::filesystem::exists(path))
    {
        const std::optional<GameSettings> loadedSettings = loadGameSettings(path, error);

        if (loadedSettings.has_value())
        {
            m_settings = *loadedSettings;
        }
        else
        {
            // Run on defaults, but keep the player's file for them to fix.
            loadFailed = true;
            std::cerr << "GameApplication: failed to load " << path.string() << ": " << error << '\n';
        }
    }

    if (migrateGameSettings(m_settings))
    {
#if defined(__ANDROID__)
        m_config.activeWorldId = m_settings.startWorldId;
#endif
        std::cout << "GameApplication: migrated settings to " << m_settings.settingsProfileName
                  << " profile version " << m_settings.settingsProfileVersion << '\n';
    }

    m_settings.startWorldId = normalizeWorldId(m_config.activeWorldId);

    if (!loadFailed && !saveSettings(m_settings, error))
    {
        std::cerr << "GameApplication: failed to write " << path.string() << ": " << error << '\n';
    }

    if (m_config.loadUniqueActorIndex.has_value())
    {
        m_settings.indoorPathfinding = true;
        m_settings.logIndoorPathfinding = true;
    }

    m_config.windowWidth = m_settings.resolutionWidth;
    m_config.windowHeight = m_settings.resolutionHeight;
    m_config.windowMode = engineWindowModeForSettings(m_settings.windowMode);
    m_config.verticalSync = m_settings.verticalSync;
    m_config.maxAnisotropy = textureAnisotropyLevel(m_settings);
    m_config.fpsTrace = m_settings.fpsTrace;
    m_config.performanceTrace = m_settings.performanceTrace;
    m_engineApplication.setConfiguration(m_config);
    configureGameplayDebugTrace(m_settings.gameplayTrace, m_settings.gameplayTraceFile, m_settings.gameplayTraceAppend);
    configureGameplayCombatTrace(m_settings.combatTrace, m_settings.combatTraceFile, m_settings.combatTraceAppend);
}

FirstPersonViewModel &GameApplication::activeViewModel()
{
    return m_dragonViewModelShown.value_or(false) ? m_dragonViewModel : m_firstPersonViewModel;
}

void GameApplication::renderFirstPersonViewModel(IGameplayWorldRuntime &world, int width, int height,
    float deltaSeconds)
{
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    GameplayScreenRuntime::ViewModelLink &link = screenRuntime.viewModelLink();
    // Only a solo run (or the [debug] solo_hud preview) shows arms, and only with arms to show; otherwise attacks land
    // at once as in every party game.
    // Without [debug] view_model_path, the engine's arms (engine/view_model; docs/solo_action/README.md). A dragon
    // shows its own clawed forelegs, always the engine's (docs/solo_action/DRAGON.md).
    Party *pParty = world.party();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    const bool dragon = pMember != nullptr && boundGameRules().classes.isDragon(*pMember);
    FirstPersonViewModel &viewModel = dragon ? m_dragonViewModel : m_firstPersonViewModel;
    const bool packagedArms = dragon || m_settings.viewModelPath.empty();
    const std::string viewModelPath = packagedArms
        ? FirstPersonViewModel::packagedModelPath(dragon ? FirstPersonViewModel::dragonKit() : FirstPersonViewModel::Kit{})
        : m_settings.viewModelPath;
    // A cinematic that takes the view draws the frame from its own camera: no arms in its picture
    // (GameplayScreenRuntime::firstPersonArmsShown).
    const bool armsShown = screenRuntime.firstPersonArmsShown();

    if (!armsShown || m_pMapSceneRuntime == nullptr || width <= 0 || height <= 0
        || (packagedArms && m_pAssetFileSystem == nullptr)
        || !viewModel.ensureLoaded(viewModelPath, packagedArms ? m_pAssetFileSystem : nullptr))
    {
        link.meleeSwings = false;
        link.castHandScreen.reset();
        m_gameSession.gameplayFxService().setBlasterMuzzle(std::nullopt);
        // A swing still waiting when the arms go away lands now rather than holding the attack key.
        link.blowReleased = link.blowReleased || link.swingWaiting;
        m_viewModelHeldBack = screenRuntime.soloHud() && !armsShown;
        return;
    }
    // The arms and the forelegs change places (another member, a loaded game), or the arms come back after a
    // cinematic (the party may stand elsewhere now): a swing still waiting on the other lands now, and this one
    // starts afresh.
    if ((m_dragonViewModelShown && *m_dragonViewModelShown != dragon) || m_viewModelHeldBack)
    {
        link.blowReleased = link.blowReleased || link.swingWaiting;
        link.castHandScreen.reset();
        viewModel.resume();
    }
    m_dragonViewModelShown = dragon;
    m_viewModelHeldBack = false;
    const ItemTable *pItemTable = screenRuntime.itemTable();

    // The active member's main-hand weapon and shield decide the arms' kit; a dragon holds nothing.
    viewModel.setHeldAssets(m_pAssetFileSystem);
    FirstPersonViewModel::Kit kit;
    if (dragon)
    {
        kit = FirstPersonViewModel::dragonKit();
    }
    else if (pMember != nullptr && pItemTable != nullptr)
    {
        const ItemDefinition *pMainHand = pMember->equipment.mainHand != 0 && !pMember->equipmentRuntime.mainHand.broken
            ? pItemTable->get(pMember->equipment.mainHand) : nullptr;
        const ItemDefinition *pOffHand = pMember->equipment.offHand != 0 && !pMember->equipmentRuntime.offHand.broken
            ? pItemTable->get(pMember->equipment.offHand) : nullptr;
        const ItemDefinition *pBow = pMember->equipment.bow != 0 && !pMember->equipmentRuntime.bow.broken
            ? pItemTable->get(pMember->equipment.bow) : nullptr;
        const bool twoHanded = pMainHand != nullptr && boundGameRules().items.wield(*pMember, *pMainHand).twoHanded;
        // A weapon in each hand is the dual kit (docs/solo_action/WEAPONS.md "Dual wielding"); a two-handed item
        // held in one hand (a MAW Minotaur's axe) keeps its larger template.
        kit = FirstPersonViewModel::kitForHands(pMainHand != nullptr ? pMainHand->skillGroup : std::string(), twoHanded,
            pMainHand != nullptr && pMainHand->equipStat == "Weapon2",
            pOffHand != nullptr ? pOffHand->skillGroup : std::string(),
            pOffHand != nullptr && pOffHand->equipStat == "Weapon2");
        // Spears, tridents, polearms and poleaxes have their own two-handed set (WEAPONS.md "Pole set").
        kit = FirstPersonViewModel::kitForHeldKind(kit,
            pMainHand != nullptr ? viewModel.heldKind(toLowerCopy(pMainHand->iconName)) : std::string());
        // Our own ground models in the hands where held.yml grips them (docs/solo_action/WEAPONS.md).
        const auto holdOurs = [pItemTable](uint32_t itemId, const ItemDefinition *pItem, std::string &model,
                                  std::string &icon)
        {
            if (pItem != nullptr && pItemTable->hasGroundModel(itemId))
            {
                model = pItemTable->groundModel(itemId).model;
                icon = toLowerCopy(pItem->iconName);
            }
        };
        holdOurs(pMember->equipment.mainHand, pMainHand, kit.heldModel, kit.heldIcon);
        if (kit.set == FirstPersonViewModel::WeaponSet::Dual)
        {
            holdOurs(pMember->equipment.offHand, pOffHand, kit.offHeldModel, kit.offHeldIcon);
        }
        // The templates' skin tier by the item's value, rarity and enchantment (engine/world_items/held_tiers.yml).
        const auto skinTier = [&viewModel](const ItemDefinition *pItem, const EquippedItemRuntimeState &state)
            -> uint8_t
        {
            if (pItem == nullptr)
            {
                return 0;
            }
            return viewModel.skinTier({.value = pItem->value,
                .equipStat = pItem->equipStat,
                .unique = pItem->rarity != ItemRarity::Common || state.rarity != ItemRarity::Common,
                .enchanted = state.standardEnchantId != 0 || state.specialEnchantId != 0,
                .lootRarity = state.rulesetFields.lootRarity});
        };
        kit.weaponTier = skinTier(pMainHand, pMember->equipmentRuntime.mainHand);
        kit.offTier = kit.set == FirstPersonViewModel::WeaponSet::Dual
            ? skinTier(pOffHand, pMember->equipmentRuntime.offHand) : 0;
        // An archer (nothing in the main hand), or a solo run's swap to the bow, draws the bow; the swap needs one.
        link.bowSelected = link.bowSelected && pBow != nullptr;
        if (pBow != nullptr && (pMainHand == nullptr || link.bowSelected))
        {
            // A crossbow has its own two-handed set (docs/solo_action/WEAPONS.md "Crossbow set").
            kit = FirstPersonViewModel::kitForBow(viewModel.heldKind(toLowerCopy(pBow->iconName)));
            holdOurs(pMember->equipment.bow, pBow, kit.heldModel, kit.heldIcon);
            kit.weaponTier = skinTier(pBow, pMember->equipmentRuntime.bow);
        }
    }
    const FirstPersonViewModel::Action action =
        link.action == GameplayScreenRuntime::ViewModelAction::Cast ? FirstPersonViewModel::Action::Cast
        : link.action == GameplayScreenRuntime::ViewModelAction::Shot ? FirstPersonViewModel::Action::Shot
        : FirstPersonViewModel::Action::Melee;
    // A running rune or Frenzy glows on the weapons and colours their trail where the weapon has no element of its
    // own (ClassAbilityLooks.h).
    const ClassAbilityLooks::WeaponGlow weaponGlow =
        pMember != nullptr ? ClassAbilityLooks::weaponGlow(*pMember) : ClassAbilityLooks::WeaponGlow();
    const bool glowTrail = link.weaponElement == 0 && weaponGlow.count > 0;
    // Follow the visible paperdoll, including a portrait preview that leaves gameplay race unchanged.
    uint32_t armRaceId = 0;
    if (packagedArms && !dragon && pMember != nullptr)
    {
        const CharacterDollEntry *pDoll =
            m_gameDataLoader.getCharacterDollTable().getCharacter(pMember->characterDataId);
        armRaceId = pDoll != nullptr && pDoll->raceId >= 0 ? uint32_t(pDoll->raceId) : pMember->raceId;
    }
    const FirstPersonViewModel::Output output = viewModel.update({
        .deltaSeconds = deltaSeconds,
        .partyX = world.partyX(),
        .partyY = world.partyY(),
        .yawRadians = world.gameplayCameraYawRadians(),
        .kit = kit,
        .armRaceId = armRaceId,
        .swingSerial = link.swingSerial,
        .swingRecoverySeconds = link.swingRecoverySeconds,
        .actionSerial = link.actionSerial,
        .action = action,
        .memberRecoverySeconds = pMember != nullptr ? pMember->recoverySecondsRemaining : 0.0f,
        .talentSerial = link.talentSerial,
        .talentClip = link.talentClip,
        .talentRepeats = link.talentRepeats,
        .talentRate = link.talentRate,
        .swingIsCast = link.waitIsCast,
        .castSelf = link.castSelf,
        .castColor = FirstPersonViewModel::schoolColor(link.castSchool),
        .channelling = pMember != nullptr && pMember->channelledSpellId != 0,
        .trailEnabled = m_settings.weaponTrails,
        .trailColor = glowTrail ? weaponGlow.colors[0] : FirstPersonViewModel::elementColor(link.weaponElement),
        .trailIntensity = link.weaponElement != 0 || glowTrail ? 0.7f : 0.5f,
        .weaponGlowColors = weaponGlow.colors,
        .weaponGlowCount = weaponGlow.count,
    });
    link.meleeSwings = output.meleeSwings;
    m_gameSession.gameplayFxService().setBlasterMuzzle(output.blasterMuzzleScreen);
    // The last casting palm seen: a cast made after its clip's release still leaves from about there.
    if (output.castHandScreen)
    {
        link.castHandScreen = output.castHandScreen;
    }
    if (link.swingWaiting)
    {
        link.swingWaitSeconds += deltaSeconds;
    }
    if (output.blowReleased && link.swingWaiting)
    {
        link.blowReleased = true;
        link.blowDirection = output.blowDirection;
    }
    const bool outdoor = m_pMapSceneRuntime->kind() == SceneKind::Outdoor;
    Engine::ModelRenderer &renderer = outdoor ? m_outdoorGameView.modelRenderer() : m_indoorRenderer.modelRenderer();
    m_cinematicGrading.compositeBloomBeforeViewModel();
    viewModel.render(renderer, m_cinematicGrading.worldFrameBuffer(), uint16_t(width),
        uint16_t(height), outdoor ? m_outdoorGameView.eyeModelLighting() : m_indoorRenderer.eyeModelLighting(),
        world.gameplayCameraYawRadians(), world.gameplayCameraPitchRadians(), m_settings.soloWeaponScale / 100.0f);
}

WorldFxSystem &GameApplication::activeWorldFxSystem()
{
    return m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        ? m_outdoorGameView.worldFxSystem() : m_indoorRenderer.worldFxSystem();
}

bool GameApplication::syncActorModels(IGameplayWorldRuntime &world, float deltaSeconds, float liveDeltaSeconds)
{
    if (m_gameDataLoader.actorModelManifest() == nullptr)
    {
        return true;
    }
    WorldFxSystem &worldFx = activeWorldFxSystem();
    std::string error;
    const std::optional<MapAssetInfo> &map = m_gameDataLoader.getSelectedMap();
    const std::optional<ActorPreviewBillboardSet> *pActors = map
        ? (m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? &map->outdoorActorPreviewBillboardSet : &map->indoorActorPreviewBillboardSet) : nullptr;
    const ActorPreviewBillboardSet *pActorSet = pActors != nullptr && *pActors ? &**pActors : nullptr;
    // The view's actor frames, not the loaded map's: a summoned monster the map did not preload gets its frames there,
    // and a model sized from a standing sprite (scale_reference) reads them when its binding is built.
    // Headless runs have no view: the loaded map's frames then.
    const SpriteFrameTable *pActorFrames = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        ? m_outdoorGameView.actorSpriteFrameTable() : m_indoorRenderer.actorSpriteFrameTable();
    if (pActorFrames == nullptr && pActorSet != nullptr)
    {
        pActorFrames = &pActorSet->spriteFrameTable;
    }
    if (!worldFx.configureActorModels(*m_pAssetFileSystem,
            m_gameDataLoader.actorModelManifest(),
            m_gameDataLoader.getMonsterTable(),
            pActorFrames,
            pActorSet != nullptr ? std::span<const std::string>(pActorSet->modelDescriptors)
                : std::span<const std::string>(),
            error))
    {
        std::cerr << "Actor model load failed: " << error << '\n';
        requestApplicationQuit();
        return false;
    }
    worldFx.setActorAnimationLod(m_settings.modelLods);
    worldFx.setAnimationTrace(world.actorAiTrace() == &m_aiArenaTrace && m_aiArenaTrace.recordsAnimation()
        ? &m_aiArenaTrace : nullptr);
    const EventDialogContent &dialog = m_gameSession.gameplayScreenRuntime().activeEventDialog();
    const std::optional<size_t> dialogueActorIndex = dialog.isActive && dialog.sourceActorIndex
        ? std::optional<size_t>(*dialog.sourceActorIndex) : std::nullopt;
    worldFx.syncActorModels(world, deltaSeconds, dialogueActorIndex, liveDeltaSeconds);
    for (const auto &[intensity, seconds] : worldFx.takeActorCameraShakes())
    {
        m_gameSession.cinematicRuntime().shake().start(intensity, seconds);
    }
    return true;
}

static void applyModLootFilter(Party &party, const GameSession &session, const GameDataLoader &loader)
{
    RulesetLootFilter &loot = party.modLootFilter;
    loot.rules.clear();
    loot.preset = RulesetLootFilterPreset::Custom;
    for (const ContentModManifest &mod : loader.contentMods())
    {
        for (const ContentModSetting &setting : mod.settings)
        {
            if (setting.lootTypes != 0)
            {
                const std::string key = "mod_setting:" + mod.id + ":" + setting.id;
                const int value = setting.checked(session.namedGlobalVar(key, 0));
                if (value != 0)
                {
                    loot.rules.push_back({setting.lootTypes, 1, 0, LootFilterAction(value)});
                }
            }
        }
    }
}

void GameApplication::applyCurrentSettingsToActiveRuntime()
{
    m_gameDataLoader.setActorModels(m_settings.actorModels, m_settings.actorModelsManifest);
    applyOriginalMonsterSprites();
    m_gameDataLoader.setSurfaceMaterials(m_settings.surfaceMaterials);
    m_gameDataLoader.setBackFaceCullingOverride(m_settings.debugBackFaceCulling);
    m_gameSession.gameplayUiRuntime().bindSpriteAtlasCache(m_spriteAtlasCache);
    m_gameSession.gameplayUiRuntime().bindActorModelPreview(m_actorModelPreview);
    m_gameSession.gameplayUiRuntime().bindActorTalkPortrait(m_actorTalkPortrait);
    m_gameSession.gameplayUiRuntime().setHudScaleFactors(hudScaleFactorsFromSettings(m_settings));
    configureGameplayDebugTrace(m_settings.gameplayTrace, m_settings.gameplayTraceFile, m_settings.gameplayTraceAppend);
    configureGameplayCombatTrace(m_settings.combatTrace, m_settings.combatTraceFile, m_settings.combatTraceAppend);
    setTextureFilteringConfig(textureFilteringConfigFromSettings(m_settings));
    m_engineApplication.setMaxAnisotropy(textureAnisotropyLevel(m_settings));
    m_gameAudioSystem.setSoundVolume(normalizedVolumeLevel(m_settings.soundVolume));
    m_gameAudioSystem.setMusicVolume(normalizedVolumeLevel(m_settings.musicVolume));
    m_gameAudioSystem.setVoiceVolume(normalizedVolumeLevel(m_settings.voiceVolume));
    m_outdoorGameView.setMouseRotateSpeed(mouseRotateSpeedForTurnRate(m_settings.turnRate));
    m_outdoorGameView.setWalkSoundEnabled(m_settings.walksound);
    m_outdoorGameView.setShowHitStatusMessages(m_settings.showHits);
    m_outdoorGameView.setFlipOnExitEnabled(m_settings.flipOnExit);
    m_outdoorGameView.setSettingsSnapshot(m_settings);
    m_indoorGameView.setSettingsSnapshot(m_settings);

    if (m_pOutdoorWorldRuntime != nullptr)
    {
        m_pOutdoorWorldRuntime->setBolsterMonstersEnabled(m_settings.bolsterMonsters);
        m_pOutdoorWorldRuntime->setOutdoorPathfindingSettings(
            m_settings.outdoorPathfinding,
            m_settings.logOutdoorPathfinding);
    }

    if (m_pOutdoorPartyRuntime != nullptr)
    {
        m_pOutdoorPartyRuntime->setRunning(m_settings.alwaysRun);
        m_pOutdoorPartyRuntime->setDebugFlyingOverride(m_settings.startFlying);
        m_pOutdoorPartyRuntime->setUnderwater(m_pOutdoorWorldRuntime != nullptr
            && m_pOutdoorWorldRuntime->isUnderwaterMap());
        m_pOutdoorPartyRuntime->setMovementSpeedMultiplier(m_settings.movementSpeedMultiplier);
        m_pOutdoorPartyRuntime->setCollisionTraceEnabled(
            m_settings.collisionTrace,
            m_gameSession.currentMapFileName());
    }

    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->worldRuntime().setBolsterMonstersEnabled(m_settings.bolsterMonsters);
        pIndoorRuntime->partyRuntime().setAlwaysRunEnabled(m_settings.alwaysRun);
        pIndoorRuntime->partyRuntime().setMovementSpeedMultiplier(m_settings.movementSpeedMultiplier);
        pIndoorRuntime->partyRuntime().setCollisionTraceEnabled(
            m_settings.collisionTrace,
            pIndoorRuntime->currentMapFileName());
    }

    // The formation setting applies at once (OY-538).
    m_gameSession.setFormations(formationsActive());

    if (m_gameSession.partyState())
    {
        m_gameSession.partyState()->setMm9LootInOlderWorlds(m_settings.mm9LootInOlderWorlds);
        m_gameSession.partyState()->setOwnGameLoot(m_settings.ownGameLoot);
    }

    // After a load and on entering a map too: a save from another setting gets the pouches of this one.
    m_gameSession.setPartyPouches(m_settings.partyPouches);
    m_gameSession.setLootPouch(m_settings.lootPouch);

    if (m_pMapSceneRuntime != nullptr)
    {
        applyModLootFilter(m_pMapSceneRuntime->party(), m_gameSession, m_gameDataLoader);
        m_pMapSceneRuntime->party().setMm9LootInOlderWorlds(m_settings.mm9LootInOlderWorlds);
        m_pMapSceneRuntime->party().setOwnGameLoot(m_settings.ownGameLoot);
        m_pMapSceneRuntime->party().setLootPouch(m_settings.lootPouch);
        m_pMapSceneRuntime->party().setDebugDamageImmune(m_settings.immortal);
        m_pMapSceneRuntime->party().setDebugUnlimitedMana(m_settings.unlimitedMana);
        m_pMapSceneRuntime->party().setFormationTargetingActive(formationsActive());
    }
}

bool GameApplication::formationsActive() const
{
    return m_activeWorldManifest.formations || m_settings.formationsEverywhere;
}

void GameApplication::applyStartupDebugSettingsToActiveRuntime()
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return;
    }

    if (m_settings.overrideStartPosition)
    {
        if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
        {
            m_pOutdoorPartyRuntime->teleportTo(m_settings.startX, m_settings.startY, m_settings.startZ);
        }
        else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
            pIndoorRuntime->partyRuntime().teleportPartyPosition(m_settings.startX, m_settings.startY, m_settings.startZ);
        }
    }

}

void GameApplication::shutdownApplication()
{
    if (!m_settings.exitPosePath.empty())
    {
        std::string message;
        writeExitPoseFile(m_settings.exitPosePath, message);
        std::cout << "Exit pose: " << message << std::endl;
    }

    m_gameSession.playthroughStatistics().endPlaythrough();
    setGameplayProfilingEnabled(false);
    m_screenManager.setActiveScreen(nullptr);
    LoadGameScreen::stopSaveScan();
    m_pLoadingOverlayScreen.reset();
    m_gameSession.gameplayScreenRuntime().clearSharedUiRuntime();
    shutdownRenderer();
    // Menu art and the fonts shared with the HUD live for the whole run.
    MenuScreenBase::shutdownSharedResources();
    m_spriteAtlasCache.clear(Engine::BgfxContext::isBgfxInitialized());
    m_nativeSpriteCache.clear(Engine::BgfxContext::isBgfxInitialized());
    shutdownDebugConsoleRenderer();
    m_gameAudioSystem.shutdown();

    // The Mods screen's Restart now: the new game reads the mods folder at its start.
    if (m_restartRequested)
    {
        std::string error;

        if (!startGameAgain(error))
        {
            std::cerr << "Mods: the game could not start again: " << error << '\n';
        }
    }
}

bool GameApplication::loadGameData(Engine::AssetFileSystem &assetFileSystem)
{
    m_pAssetFileSystem = &assetFileSystem;
    // Before the first quick load or save list: each playthrough has its own Quicksave and Autosave now.
    migrateSharedSaveSlots("saves");
    m_gameSession.clear();
    m_gameDataRepository.clear();
    m_gameSession.bindDataRepository(&m_gameDataRepository);
    m_gameplayController.bindSession(m_gameSession);
    m_gameplayController.clearRuntime();
    m_screenManager.setActiveScreen(nullptr);

    // An install, rollback or removal that an ended process left half done is finished or undone before the folder
    // is read (ContentModInstaller.h), so that no mod that is on is missing.
    const std::filesystem::path &modsRoot = assetFileSystem.installedContentOptions().modsRoot;

    if (!modsRoot.empty())
    {
        m_modRecoveries = recoverContentModPublications(modsRoot);
    }

    for (const ContentModRecovery &recovery : m_modRecoveries)
    {
        (recovery.recovered ? std::cout : std::cerr)
            << "Mods: an interrupted " << recovery.operation << " of " << recovery.id
            << (recovery.recovered ? " was recovered: " : " could not be recovered: ") << recovery.message
            << (recovery.version.empty() ? std::string() : " (installed now: " + recovery.version + ")") << '\n';
    }

    // A restore of a save's mods (ContentModArchive.h) that an ended process left: the save's set or the one before.
    if (!modsRoot.empty())
    {
        if (const ContentModRestoreRecovery restore = recoverContentModRestore(modsRoot); restore.found)
        {
            (restore.recovered ? std::cout : std::cerr) << "Mods: an interrupted restore of a save's mods "
                << (restore.recovered ? "was recovered: " : "could not be recovered: ") << restore.message << '\n';
        }
    }

    // Releases kept for older saves (ContentModArchive.h) go once no save names them; the saves' summaries are read
    // only when the archive holds something.
    if (!modsRoot.empty() && !listContentModArchive(modsRoot).empty())
    {
        const SaveContentModsScan saves = scanSaveContentMods("saves");
        const size_t pruned = pruneContentModArchiveForSaves(modsRoot, saves);
        std::cout << "Mods: the archive of releases for older saves: " << saves.fileCount << " saves read, " << pruned
                  << " releases no save names removed"
                  << (saves.complete() ? std::string() : " (none: " + saves.incompleteReason() + ")") << '\n';
    }

    // The named mods, chosen once per start (docs/NAMED_MODS.md): mounted before anything is read from the assets.
    if (!mountNamedMods(assetFileSystem, m_namedModCatalog))
    {
        return false;
    }

    m_modsAtStart = modsFolderState(m_namedModCatalog);

    // The content mods must compose under the ruleset the tables first load with. A selection that does not is put
    // aside whole with its reason (the log and the `mods` command), so that the menu opens and no game is played
    // with part of a mod; activateRuleset checks the same before every change of ruleset.
    // Their sky files are checked here too, and handed to the outdoor sky, which reads no mod itself.
    std::vector<SkyLibraryModText> contentModSkyTexts;
    std::string contentModRefusal;

    if (!m_gameDataLoader.activateContentMods(assetFileSystem, m_namedModCatalog, contentModSkyTexts,
            contentModRefusal))
    {
        return false;
    }

    m_outdoorGameView.setContentModSkyTexts(contentModSkyTexts);

    // The content mods' sounds (checked by the preflight) join the sound catalog when the menu audio starts.
    std::vector<ContentModSound> contentModSounds;
    m_gameDataLoader.loadContentModSounds(assetFileSystem, contentModSounds);

    // Translation add-ons only translate: they never reach the loader, so they compose nothing and stay out of the
    // save's record and fingerprint. A refused selection has cleared them with its mods.
    m_gameDataRepository.setContentModTranslations(m_namedModCatalog.translationManifests());

    std::string manifestError;
    m_activeWorldManifest = loadActiveWorldManifestOrDefault(
        assetFileSystem,
        m_config.activeWorldId,
        manifestError);

    if (!manifestError.empty())
    {
        std::cerr << manifestError << '\n';
        return false;
    }

    if (m_activeWorldManifest.id != normalizeWorldId(m_config.activeWorldId))
    {
        std::cerr
            << "world.yml id '" << m_activeWorldManifest.id
            << "' does not match active world '" << normalizeWorldId(m_config.activeWorldId) << "'\n";
        return false;
    }

    m_gameDataLoader.setActiveWorldId(m_activeWorldManifest.id);
    m_gameDataLoader.setInitialMapFileName(m_activeWorldManifest.start.mapFileName);

    loadOrCreateSettings();
    // The language whose fonts the assets mounted with; a change in Settings takes effect at the next start.
    Engine::setLocalizationWorld(m_activeWorldManifest.id);
    // A language whose fonts, voices and videos were not downloaded (a release) plays in English until they are.
    Engine::activateLanguage(assetFileSystem, assetFileSystem.languagePacksMissing()
                                                  ? std::string(Engine::EnglishLanguageId)
                                                  : m_config.installedContent.languageId);
    m_pUpdater = GameUpdater::create(m_settings.updateUrl, m_settings.keepModifiedPacks,
                                     m_config.installedContent.languageId);

    if (!m_gameAudioSystem.initializeMenuAudio(assetFileSystem, contentModSounds))
    {
        return false;
    }

    applyCurrentSettingsToActiveRuntime();
    m_screenManager.setCurrentMode(AppMode::MainMenu);
    m_bootSeededDwiOnNextRendererInit = !m_settings.startInMainMenu;
    m_commonGameDataLoaded = false;
    m_commonGameDataLoadFailed = false;
    m_deferredCommonGameDataLoadPending = m_settings.startInMainMenu;
    m_mainMenuRenderedFrameCount = 0;
    m_deferredMainMenuChildWarmupStage = 0;

    return true;
}

bool GameApplication::ensureCommonGameDataLoaded()
{
    if (m_commonGameDataLoaded)
    {
        return true;
    }

    if (m_commonGameDataLoadFailed || m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    m_gameDataLoader.setActiveWorldId(m_activeWorldManifest.id);
    m_gameDataLoader.setInitialMapFileName(m_activeWorldManifest.start.mapFileName);

    if (!m_gameDataLoader.loadCommonForGameplay(*m_pAssetFileSystem))
    {
        m_commonGameDataLoadFailed = true;
        std::cerr << "GameApplication: failed to load common gameplay data\n";
        return false;
    }

    m_gameDataRepository.bind(m_gameDataLoader);
    m_gameSession.bindDataRepository(&m_gameDataRepository);
    m_gameAudioSystem.bindGameplayTables(
        m_gameDataLoader.getCharacterDollTable(),
        m_gameDataLoader.getMergedCharacterVoiceTable());
    // The content mods' tracks, which their own maps' music_track may name: known before any map sets its track.
    m_gameAudioSystem.setContentModMusicTracks(m_gameDataLoader.contentModMusicPaths());

    if (gameplayDebugTraceEnabled() && !m_traceSessionHeaderLogged)
    {
        m_traceSessionHeaderLogged = true;
        GAMEPLAY_DEBUG_TRACE(
            "trace_session_begin"
            " world_id=\"" + m_activeWorldManifest.id + "\""
            + " configured_world_id=\"" + m_config.activeWorldId + "\""
            + " startup_map=\"" + resolveStartupMapFile() + "\""
            + " trace_file=\"" + traceEnvironmentValue("OPENYAMM_GAMEPLAY_TRACE_FILE") + "\""
            + " unix_time=" + std::to_string(static_cast<int64_t>(std::time(nullptr)))
            + " map_load_timing=" + (mapLoadTimingEnabled() ? "true" : "false")
            + " route_trace=" + (traceEnvironmentValue("OPENYAMM_ROUTE_TRACE").empty() ? "false" : "true")
            + " gameplay_trace="
            + (traceEnvironmentValue("OPENYAMM_GAMEPLAY_TRACE").empty() ? "false" : "true"));
    }

    applyCurrentSettingsToActiveRuntime();
    m_commonGameDataLoaded = true;
    m_deferredCommonGameDataLoadPending = false;
    updateDebugConsoleDataOptions();
    return true;
}

bool GameApplication::activateRuleset(
    const std::string &rulesetId, std::string &error, AdventureScenario scenario)
{
    error.clear();

    if (m_commonGameDataLoaded && m_gameDataLoader.activeRuleset().id == rulesetId
        && m_gameDataLoader.activeScenario() == scenario)
    {
        return true;
    }

    if (m_pAssetFileSystem == nullptr)
    {
        error = "game data unavailable";
        return false;
    }

    const std::optional<RulesetDefinition> ruleset = loadRulesetDefinition(*m_pAssetFileSystem, rulesetId, error);

    if (!ruleset)
    {
        return false;
    }

    // Before anything of the running game is cleared: the content mods must compose under the new ruleset too. When
    // they do not, the session, the tables and the mounts stay as they are and the caller reports why.
    std::vector<std::string> contentModProblems;

    if (!m_gameDataLoader.preflightContentMods(*m_pAssetFileSystem, *ruleset, scenario, contentModProblems))
    {
        error = Engine::tr("The mods that are on cannot be played with {ruleset}: {reason}",
            {{"ruleset", ruleset->name}, {"reason", contentModProblems.front()}});
        return false;
    }

    GAMEPLAY_DEBUG_TRACE(
        "ruleset_activated ruleset=\"" + ruleset->id + "\""
        + " previous=\"" + m_gameDataLoader.activeRuleset().id + "\""
        + " reload=" + (m_commonGameDataLoaded ? "true" : "false"));

    if (m_commonGameDataLoaded)
    {
        // Runtimes and the session point into the tables the reload replaces.
        m_gameSession.gameplayScreenRuntime().clearSharedUiRuntime();
        shutdownRenderer();
        m_gameSession.clear();
        m_commonGameDataLoaded = false;
    }

    m_gameDataLoader.setActiveRuleset(*ruleset, scenario);
    applyOriginalMonsterSprites();

    if (ensureCommonGameDataLoaded())
    {
        return true;
    }

    // A broken ruleset package must not leave the game without data: report it and return to the Standard tables.
    error = "the " + ruleset->name + " ruleset tables could not be loaded";
    m_gameDataLoader.setActiveRuleset(standardRulesetDefinition());
    m_commonGameDataLoadFailed = false;
    ensureCommonGameDataLoaded();
    return false;
}

void GameApplication::updateDeferredStartupLoads()
{
    if (!m_deferredCommonGameDataLoadPending || m_commonGameDataLoaded || m_commonGameDataLoadFailed)
    {
        updateDeferredMainMenuChildWarmup();
        return;
    }

    if (m_screenManager.currentMode() == AppMode::MainMenu && m_mainMenuRenderedFrameCount == 0)
    {
        return;
    }

    (void)ensureCommonGameDataLoaded();
}

void GameApplication::updateDeferredMainMenuChildWarmup()
{
    if (m_mainMenuChildScreensPrepared
        || m_deferredMainMenuChildWarmupStage == 0
        || m_screenManager.currentMode() != AppMode::MainMenu
        || m_mainMenuRenderedFrameCount == 0
        || !m_commonGameDataLoaded
        || m_pAssetFileSystem == nullptr)
    {
        return;
    }

    if (m_deferredMainMenuChildWarmupStage == 1)
    {
        NewGameScreen warmupScreen(
            *m_pAssetFileSystem,
            &m_gameAudioSystem,
            m_gameSession.data(),
            m_settings.newGameGodLich,
            IncludeGodLichCharacterCreationCandidate,
            m_settings.allowIncompleteCharacterCreation,
            [](const std::vector<Character> &, const NewGameOptions &)
            {
            },
            [](const RulesetSelection &, std::string &)
            {
                return true;
            },
            []()
            {
            });
        warmupScreen.prepareForFirstFrame();
        m_deferredMainMenuChildWarmupStage = 2;
        return;
    }

    if (m_deferredMainMenuChildWarmupStage == 2)
    {
        LoadGameScreen warmupScreen(
            *m_pAssetFileSystem,
            m_gameSession.data(),
            LoadGameScreen::LoadAction{},
            []()
            {
            });
        warmupScreen.prepareForFirstFrame();
        m_mainMenuChildScreensPrepared = true;
        m_deferredMainMenuChildWarmupStage = 0;
    }
}

void GameApplication::applyOriginalMonsterSprites()
{
    // A scenario (Rise of Baa) puts its own monsters on every map, and those exist as models only.
    const bool offered = m_activeWorldManifest.originalMonsterSprites
        && m_gameDataLoader.activeScenario() == AdventureScenario::Original;
    const OriginalSpriteSet shown = offered ? m_settings.originalMonsterSprites : OriginalSpriteSet::Off;
    m_gameDataLoader.setOriginalMonsterSprites(shown != OriginalSpriteSet::Off);
    if (m_spriteAtlasCache.showOriginalSprites(shown))
    {
        m_outdoorGameView.forgetAtlasTextures();
        m_indoorRenderer.forgetAtlasTextures();
    }
}

bool GameApplication::activateWorldForMap(const MapStatsEntry &map)
{
    if (m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    const std::string targetWorldId = normalizeWorldId(map.worldId);
    const std::string currentWorldId = normalizeWorldId(m_pAssetFileSystem->getActiveWorldId());

    if (currentWorldId != targetWorldId)
    {
        // Mounting the other world closes every open file: a movie or house video reads its own on its own thread.
        m_gameSession.gameplayScreenRuntime().stopHouseVideoPlayback();
        if (CutsceneVideoScreen *pCutscene = dynamic_cast<CutsceneVideoScreen *>(m_screenManager.activeScreen()))
        {
            pCutscene->stopPlayback();
        }
        if (!m_pAssetFileSystem->switchActiveWorld(targetWorldId))
        {
            std::cerr
                << "GameApplication: failed to switch active world from "
                << currentWorldId
                << " to "
                << targetWorldId
                << " for map "
                << map.fileName
                << '\n';
            return false;
        }

        m_gameSession.gameplayScreenRuntime().clearSharedUiRuntime();
    }

    std::string manifestError;
    WorldManifest targetManifest = loadActiveWorldManifestOrDefault(*m_pAssetFileSystem, targetWorldId, manifestError);

    if (!manifestError.empty())
    {
        std::cerr << manifestError << '\n';
        return false;
    }

    if (targetManifest.id != targetWorldId)
    {
        std::cerr
            << "world.yml id '" << targetManifest.id
            << "' does not match active world '" << targetWorldId << "'\n";
        return false;
    }

    m_config.activeWorldId = targetWorldId;
    m_activeWorldManifest = std::move(targetManifest);
    Engine::setLocalizationWorld(targetWorldId);
    m_mapMusicAreas = nullptr;
    m_gameDataLoader.setActiveWorldId(targetWorldId);
    applyOriginalMonsterSprites();
    m_gameDataLoader.setInitialMapFileName(m_activeWorldManifest.start.mapFileName);

    // The tables only one world has (MM9's RUDE dialogue, hirelings, trainers, routes) follow the world, as a load
    // started there has them: a party that travels from MM6 into MM9 talks to its people. The repository and the
    // party then point at the new tables.
    if (currentWorldId != targetWorldId && m_commonGameDataLoaded)
    {
        // The party still points at the hireling table this replaces, and binding its dependencies again rebuilds
        // its bonuses (hireling passives among them) before the new table is set: a party with a hireling read the
        // freed table on leaving MM9.
        if (m_gameSession.partyState())
        {
            m_gameSession.partyState()->setMm9HirelingTable(nullptr);
        }

        if (!m_gameDataLoader.loadWorldScopedTables(*m_pAssetFileSystem))
        {
            std::cerr << "GameApplication: failed to load the world tables of " << targetWorldId << '\n';
            return false;
        }

        m_gameDataRepository.bind(m_gameDataLoader);
        m_gameAudioSystem.setContentModMusicTracks(m_gameDataLoader.contentModMusicPaths());

        if (m_gameSession.partyState())
        {
            bindPartyDependencies(*m_gameSession.partyState());
        }
    }

    return true;
}

bool GameApplication::activateWorldForMapFileName(const std::string &mapFileName)
{
    const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(mapFileName);

    if (pMap == nullptr)
    {
        std::cerr
            << "GameApplication: cannot resolve map world for "
            << mapFileName
            << '\n';
        return false;
    }

    return activateWorldForMap(*pMap);
}

bool GameApplication::initializeRenderer()
{
    shutdownRenderer();
    if (m_settings.effectStatsDelaySeconds >= 0.0f)
    {
        // Per-view GPU queries are opt-in diagnostics, never ordinary rendering overhead.
        bgfx::setDebug(BGFX_DEBUG_PROFILER);
    }

    if (!initializeDebugConsoleRenderer())
    {
        std::cerr << "GameApplication: debug console renderer initialization failed\n";
        return false;
    }

    if (m_bootSeededDwiOnNextRendererInit)
    {
        const bool initialized = initializeStartupSession(true);

        if (!initialized)
        {
            std::cerr << "GameApplication: initializeRenderer failed during startup session initialization\n";
        }

        return initialized;
    }

    if (m_screenManager.currentMode() == AppMode::MainMenu
        || m_screenManager.currentMode() == AppMode::LoadMenu
        || m_screenManager.currentMode() == AppMode::NewGame)
    {
        std::string restored;
        if (std::getline(std::ifstream("saves/.restored"), restored) && !restored.empty())
        {
            std::error_code error;
            std::filesystem::remove("saves/.restored", error);
            m_pendingUpgradeSave = std::filesystem::path("saves") / std::filesystem::path(restored).filename();
            openLoadGameScreen(false, "mod_restore");
        }
        else
        {
            openMainMenuScreen();
        }
        return true;
    }

    const bool initialized = initializeSelectedMapRuntime(true);

    if (!initialized)
    {
        std::cerr << "GameApplication: initializeRenderer failed to initialize selected map runtime\n";
    }

    return initialized;
}

bool GameApplication::initializeStartupSession(bool initializeView)
{
    if (!m_bootSeededDwiOnNextRendererInit)
    {
        std::cerr << "GameApplication: initializeStartupSession called without boot flag\n";
        return false;
    }

    m_bootSeededDwiOnNextRendererInit = false;

    if (!ensureCommonGameDataLoaded())
    {
        std::cerr << "GameApplication: initializeStartupSession failed to load common gameplay data\n";
        return false;
    }

    if (!m_settings.startupSaveFile.empty())
    {
        if (!quickLoadFromPath(m_settings.startupSaveFile, initializeView))
        {
            if (m_screenManager.currentMode() == AppMode::LoadMenu)
            {
                return true;
            }
            std::cerr << "GameApplication: startup save failed: " << m_settings.startupSaveFile << '\n';
            return false;
        }

        // Flushed readiness marker for isolated desktop runs; do not include loading in their timed interval.
        if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
        {
            std::cout << "Startup camera: x=" << pWorldRuntime->partyX()
                      << " y=" << pWorldRuntime->partyY() << " z=" << pWorldRuntime->partyFootZ()
                      << " yaw_radians=" << pWorldRuntime->gameplayCameraYawRadians()
                      << " pitch_radians=" << pWorldRuntime->gameplayCameraPitchRadians() << '\n';
        }
        std::cout << "Startup save ready: map=" << m_gameSession.currentMapFileName() << std::endl;
        return true;
    }

    const bool initialized = startNewSession(std::nullopt, initializeView);

    if (!initialized)
    {
        std::cerr << "GameApplication: initializeStartupSession failed to start a new session\n";
    }

    return initialized;
}

// Re-read on every map load (a few small files), so edited behaviour scripts apply on the next map load.
const ActorBehaviorCatalog *GameApplication::reloadActorBehaviorCatalog()
{
    if (m_pAssetFileSystem == nullptr)
    {
        return nullptr;
    }

    std::string error;

    if (!m_actorBehaviorCatalog.load(
            *m_pAssetFileSystem, m_activeWorldManifest.id, error, m_gameDataLoader.activeScenarioRoot())
        || !m_actorBehaviorCatalog.applyMonsterModifiers(m_gameDataLoader.getMonsterTable().modifiers(), error))
    {
        std::cerr << "Actor behaviour catalogue load failed: " << error << '\n';
        m_actorBehaviorCatalog.clear();
        return nullptr;
    }

    std::vector<std::string> modProblems;
    m_actorBehaviorCatalog.addContentMods(*m_pAssetFileSystem, m_gameDataLoader.contentMods(), modProblems);

    for (const std::string &problem : modProblems)
    {
        std::cerr << "Mod " << problem << '\n';
    }

    return &m_actorBehaviorCatalog;
}

std::optional<CinematicLibrary> GameApplication::loadMapCinematics(const MapAssetInfo &map) const
{
    // Beside the map's geometry: worlds/<world>/maps/<stem>.cinematics.yml for worlds/<world>/maps/<stem>.blv.
    const size_t dot = map.geometryPath.rfind('.');
    const size_t slash = map.geometryPath.find_last_of('/');

    if (m_pAssetFileSystem == nullptr || dot == std::string::npos || (slash != std::string::npos && dot < slash))
    {
        return std::nullopt;
    }

    const std::string directory = slash == std::string::npos ? "" : map.geometryPath.substr(0, slash + 1);
    const std::string stem = map.geometryPath.substr(directory.size(), dot - directory.size());
    const std::string fileName = toLowerCopy(stem) + ".cinematics.yml";
    const std::optional<std::string> path = directory + fileName;
    const std::optional<std::string> text =
        m_pAssetFileSystem->exists(*path) ? m_pAssetFileSystem->readTextFile(*path) : std::nullopt;
    std::optional<CinematicLibrary> library;
    std::string source;

    if (text)
    {
        std::string error;
        library = parseCinematicLibrary(*text, error);

        if (!library)
        {
            std::cerr << "GameApplication: " << *path << " is not a valid cinematics file: " << error << '\n';
            return std::nullopt;
        }

        source = *path;
    }

    // Its overlays (`<stem>_<name>.cinematics.yml`): merged by cinematic id, in the scene overlays' order. One that
    // does not parse is left out.
    for (const std::string &overlayPath : buildCinematicsOverlayPathCandidates(*m_pAssetFileSystem, fileName,
             m_gameDataLoader.activeRulesetRoot(), m_gameDataLoader.activeScenarioRoot()))
    {
        const std::optional<std::string> overlayText = m_pAssetFileSystem->readTextFile(overlayPath);

        if (!overlayText)
        {
            continue;
        }

        std::string error;
        std::optional<CinematicLibrary> overlay = parseCinematicLibrary(*overlayText, error);

        if (!overlay)
        {
            std::cerr << "GameApplication: " << overlayPath << " is not a valid cinematics file: " << error << '\n';
            continue;
        }

        if (!library)
        {
            library = CinematicLibrary{};
        }

        mergeCinematicLibrary(*library, std::move(*overlay));
        source += source.empty() ? overlayPath : " + " + overlayPath;
    }

    if (!library)
    {
        return std::nullopt;
    }

    std::cout << "GameApplication: " << library->cinematics.size() << " cinematics from " << source << '\n';
    return library;
}

bool GameApplication::initializeSelectedMapRuntime(bool initializeView)
{
    m_mapStateResetNotice.clear();
    const bool built = buildSelectedMapRuntime(initializeView);

    if (built && !m_mapStateResetNotice.empty())
    {
        m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
            m_mapStateResetNotice, 6.0f, GameplayUiController::StatusBarEventPriority::High);
    }

    m_mapStateResetNotice.clear();
    return built;
}

bool GameApplication::buildSelectedMapRuntime(bool initializeView)
{
    if (m_pAssetFileSystem != nullptr)
    {
        const std::function<void()> loadingPump = [this]() { pumpLoadingOverlayAnimation(); };
        m_outdoorGameView.setLoadingPump(loadingPump);
        m_indoorRenderer.setLoadingPump(loadingPump);
        m_spriteAtlasCache.beginLevel(*m_pAssetFileSystem, loadingPump);
        m_nativeSpriteCache.beginLevel(*m_pAssetFileSystem);
    }

    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();

    if (!selectedMap)
    {
        std::cerr << "GameApplication: initializeSelectedMapRuntime has no selected map\n";
        return false;
    }

    MapLoadTimingLogger timingLogger(selectedMap->map.fileName, "selected_map_runtime");
    MapProgressCarry mapProgressCarry;
    const uint64_t revision =
        contentMapRevision(m_gameDataLoader.contentMods(), toLowerCopy(selectedMap->map.fileName));
    const uint64_t placements = contentMapPlacements(m_gameDataLoader.contentMapAdditions(selectedMap->map.fileName),
        selectedMap->contentModFirstChest);
    const uint64_t bindings = contentMapBindings(m_gameDataLoader.contentMapAdditions(selectedMap->map.fileName));
    m_mapStateResetNotice = judgeSavedMapStateOnEntry(m_gameSession, *selectedMap, m_loadingSavedGameRuntime,
        mapProgressCarry, revision, placements, bindings, m_lastMapLayoutReset);
    m_lastMapLoadResetState = !m_mapStateResetNotice.empty();
    putSavedStateOnNewGround(m_gameSession, *selectedMap, m_loadingSavedGameRuntime);
    // Check the old layout with the density it was built with. Only a fresh population uses the new sliders.
    const bool refill = !m_gameSession.coopReplica()
        && (savedSelectedMapStateNeedsFreshAssets(
                m_gameSession, *selectedMap, currentLocationDay(m_gameSession.gameMinutes()))
            || (selectedMap->map.runtimeRestrictions.isArena && !m_loadingSavedGameRuntime));
    const DoomfallOptions mutators = refill ? m_gameSession.ruleset().options.doomfall
                                            : m_gameSession.savedMapDoomfall(selectedMap->map.fileName);
    if ((selectedMap->indoorMapDeltaData && selectedMap->indoorMapDeltaData->doomfallDensity != mutators.density)
        || (selectedMap->outdoorMapDeltaData && selectedMap->outdoorMapDeltaData->doomfallDensity != mutators.density))
    {
        const std::string fileName = selectedMap->map.fileName;
        if (!m_gameDataLoader.loadMapByFileNameForGameplay(*m_pAssetFileSystem, fileName,
                [this]() { pumpLoadingOverlayAnimation(); }, mutators.density))
        {
            return false;
        }
    }
    m_gameSession.setMapDoomfall(mutators);
    m_gameSession.setCurrentMapLayoutIdentity(
        selectedMap->layoutIdentity, uint32_t(indoorPlacedActorCount(*selectedMap)), revision, placements);
    m_gameSession.setCurrentMapModAdditions(
        selectedMap->contentModBaseIdentity, selectedMap->contentModBaseEntities, bindings,
        selectedMap->contentModFirstChest);
    // The map's cinematics (<stem>.cinematics.yml beside it), before its load events run: they may start one.
    m_gameSession.stopCinematics();
    m_gameSession.setMapCinematics(loadMapCinematics(*selectedMap));
    const WorldActorAwarenessDefinition &actorAwareness = m_activeWorldManifest.actorAwareness;
    m_gameSession.gameplayActorService().setPartyEngagementRange(
        actorAwareness.declared
            ? actorAwareness.partyEngagementRange
            : GameplayActorService::MaximumPartyEngagementRange);
    m_gameSession.gameplayActorService().setWorldPartyHitReach(
        actorAwareness.declared ? std::optional<float>(actorAwareness.partyEngagementRange) : std::nullopt);
    m_gameSession.gameplayActorService().setMm9PartyAwareness(worldMm9PartyAwareness(actorAwareness));
    m_gameSession.gameplayActorService().setMeleeVerticalReach(m_activeWorldManifest.actorCombat.meleeVerticalReach);
    m_gameSession.gameplayActorService().setLevelRadiusLimit(m_activeWorldManifest.actorMovement.levelRadiusLimit);
    m_gameSession.gameplayActorService().setFriendlyActorsBlockParty(m_activeWorldManifest.friendlyActorsBlockParty);
    m_gameSession.setTavernHirelings(m_activeWorldManifest.tavernHirelings);
    m_gameSession.setStreetNpcs(m_activeWorldManifest.streetNpcs);
    m_gameSession.setNearActorInspect(m_activeWorldManifest.nearActorInspect);
    m_gameSession.setNpcFollowers(m_activeWorldManifest.npcFollowers);
    m_gameSession.setFormations(formationsActive());
    m_gameSession.setFleetFoot(m_activeWorldManifest.fleetFoot);
    m_gameSession.setWorldCombatLog(m_activeWorldManifest.combatLog);
    m_gameSession.setWorldHum(m_activeWorldManifest.hum);
    m_gameSession.setWorldFloorBurn(m_activeWorldManifest.floorBurn);
    // The world's objectives and the loaded layers' (a scenario's own, such as the Kreegans' purged cities).
    std::vector<uint32_t> objectiveQBits = m_activeWorldManifest.objectiveQBits;
    const std::vector<uint32_t> layerObjectiveQBits = m_gameDataLoader.layerObjectiveQBits();
    objectiveQBits.insert(objectiveQBits.end(), layerObjectiveQBits.begin(), layerObjectiveQBits.end());
    m_gameSession.setWorldObjectiveQBits(objectiveQBits);

    if (selectedMap->outdoorMapData)
    {
        const WorldPartyMovementDefinition &partyMovement = m_activeWorldManifest.partyMovement;
        const float partyEyeHeight = partyMovement.declared
            ? partyMovement.eyeHeight
            : DefaultOutdoorPartyEyeHeight;
        const float partyCollisionRadius = partyMovement.declared
            ? partyMovement.collisionRadius
            : DefaultOutdoorPartyCollisionRadius;
        const float partyCollisionHeight = partyMovement.declared
            ? partyMovement.collisionHeight
            : DefaultOutdoorPartyCollisionHeight;
        const float partyMaxStepHeight = partyMovement.declared
            ? partyMovement.maxStepHeight
            : DefaultOutdoorPartyMaxStepHeight;

        m_gameSession.setCurrentSceneKind(SceneKind::Outdoor);
        m_gameSession.setCurrentMapFileName(selectedMap->map.fileName);
        m_outdoorGameView.setCameraEyeHeight(partyEyeHeight);
        m_pOutdoorPartyRuntime = std::make_unique<OutdoorPartyRuntime>(
            OutdoorMovementDriver(
                *selectedMap->outdoorMapData,
                selectedMap->map.outdoorBounds.enabled
                    ? std::optional<MapBounds>(selectedMap->map.outdoorBounds)
                    : std::nullopt,
                selectedMap->outdoorLandMask,
                selectedMap->outdoorDecorationCollisionSet,
                selectedMap->outdoorActorCollisionSet,
                selectedMap->outdoorSpriteObjectCollisionSet
            ),
            m_gameDataLoader.getItemTable()
        );
        m_pOutdoorPartyRuntime->setBodyDimensions(
            partyCollisionRadius,
            partyCollisionHeight,
            partyMaxStepHeight);
        m_pOutdoorPartyRuntime->setEyeHeight(partyEyeHeight);
        bindPartyDependencies(m_pOutdoorPartyRuntime->party());

        if (m_gameSession.partyState())
        {
            bindPartyDependencies(*m_gameSession.partyState());
            m_pOutdoorPartyRuntime->setParty(*m_gameSession.partyState());
        }
        else
        {
            m_pOutdoorPartyRuntime->party().reset();
            m_gameSession.setPartyState(m_pOutdoorPartyRuntime->party());
        }

        renumberSavedLegacyCampFireDecorVars(m_gameSession, *selectedMap, m_pOutdoorPartyRuntime->party());
        const int32_t currentMapDay = currentLocationDay(m_gameSession.gameMinutes());
        const OutdoorWorldRuntime::Snapshot *pSavedOutdoorState =
            findSavedOutdoorWorldState(m_gameSession, *selectedMap);
        // A dimension map refills the map it opens (MAW).
        // A replica's map is as its host sent it: the host has refilled it already when that was due.
        const bool outdoorTimedRespawn =
            pSavedOutdoorState != nullptr && !m_gameSession.coopReplica()
                && (boundGameRules().monsters.mapRefillForced(selectedMap->map.fileName)
                    || (!loadsMapInstance(m_gameSession, *selectedMap)
                        && timedMapRespawnDue(selectedMap->map, pSavedOutdoorState->locationInfo, currentMapDay)));
        boundGameRules().monsters.mapLoaded(selectedMap->map.fileName, outdoorTimedRespawn);
        // Leaving a map ends Onslaught; a loaded save resumes the talent state it saved.
        for (size_t index = 0;
             !m_loadingSavedGameRuntime && index < m_pOutdoorPartyRuntime->party().members().size();
             ++index)
        {
            endMapTalentEffects(*m_pOutdoorPartyRuntime->party().member(index));
        }
        const bool restoreSavedOutdoorState = pSavedOutdoorState != nullptr && !outdoorTimedRespawn;
        const int32_t previousOutdoorProcessedRespawnCount =
            pSavedOutdoorState != nullptr ? pSavedOutdoorState->locationInfo.respawnCount : 0;
        MapDeltaLocationInfo outdoorLocationInfo =
            pSavedOutdoorState != nullptr
                ? pSavedOutdoorState->locationInfo
                : (selectedMap->outdoorMapDeltaData
                    ? selectedMap->outdoorMapDeltaData->locationInfo
                    : MapDeltaLocationInfo{});

        if (outdoorTimedRespawn)
        {
            outdoorLocationInfo.respawnCount++;
        }
        outdoorLocationInfo.lastRespawnDay = currentMapDay;

        std::optional<MapDeltaData> *pOutdoorMapDeltaData =
            const_cast<std::optional<MapDeltaData> *>(&selectedMap->outdoorMapDeltaData);
        if (pOutdoorMapDeltaData != nullptr && pOutdoorMapDeltaData->has_value() && !restoreSavedOutdoorState)
        {
            (*pOutdoorMapDeltaData)->locationInfo = outdoorLocationInfo;
            (*pOutdoorMapDeltaData)->locationInfo.lastRespawnDay = 0;
        }

        m_pOutdoorWorldRuntime = std::make_unique<OutdoorWorldRuntime>();
        m_pOutdoorWorldRuntime->setReplica(m_gameSession.coopReplica());
        m_pOutdoorWorldRuntime->setPartyCollisionDimensions(partyCollisionRadius, partyCollisionHeight);
        m_pOutdoorWorldRuntime->setBolsterMonstersEnabled(m_settings.bolsterMonsters);
        m_pOutdoorWorldRuntime->setVisitSeed(m_gameSession.takeMapVisitSeed(selectedMap->map.fileName));
        m_pOutdoorWorldRuntime->setActorNpcNames(
            {&m_gameDataLoader.getNpcDialogTable(), &m_gameDataLoader.getMergedNpcProfessionTable()});
        // Initial placement must already know which monsters have scripted encounters.
        m_pOutdoorWorldRuntime->actorBehaviorRuntime()->bind(
            reloadActorBehaviorCatalog(), &m_gameDataLoader.getSpellTable());
        m_pOutdoorWorldRuntime->initialize(
            selectedMap->map,
            m_gameDataLoader.getMonsterTable(),
            m_gameDataLoader.getMonsterProjectileTable(),
            m_gameDataLoader.getObjectTable(),
            m_gameDataLoader.getSpellTable(),
            m_gameDataLoader.getItemTable(),
            &m_pOutdoorPartyRuntime->party(),
            m_pOutdoorPartyRuntime.get(),
            m_gameDataLoader.getStandardItemEnchantTable(),
            m_gameDataLoader.getSpecialItemEnchantTable(),
            &m_gameDataLoader.getChestTable(),
            selectedMap->outdoorMapData,
            selectedMap->outdoorMapDeltaData,
            selectedMap->outdoorWeatherProfile,
            selectedMap->eventRuntimeState,
            selectedMap->outdoorActorPreviewBillboardSet,
            selectedMap->outdoorLandMask,
            selectedMap->outdoorDecorationCollisionSet,
            selectedMap->outdoorActorCollisionSet,
            selectedMap->outdoorSpriteObjectCollisionSet,
            selectedMap->outdoorSpriteObjectBillboardSet,
            &m_gameSession.gameplayActorService(),
            &m_gameSession.gameplayProjectileService(),
            &m_gameSession.gameplayCombatController(),
            &m_gameSession.gameplayFxService(),
            &m_gameDataLoader.getMergedBolsterMapTable(),
            &m_gameDataLoader.getMergedBolsterMonsterTable(),
            selectedMap->itemSourceData ? &*selectedMap->itemSourceData : nullptr
        );
        timingLogger.stage("outdoor runtime initialized");
        pumpLoadingOverlayAnimation();

        if (restoreSavedOutdoorState)
        {
            m_pOutdoorWorldRuntime->restoreSnapshot(*pSavedOutdoorState);
        }
        OutdoorWorldRuntime::Snapshot outdoorTimeSnapshot = m_pOutdoorWorldRuntime->snapshot();
        outdoorTimeSnapshot.gameMinutes = m_gameSession.gameMinutes();
        applyMapProgressCarry(mapProgressCarry, outdoorTimeSnapshot);
        if (!restoreSavedOutdoorState || outdoorTimeSnapshot.locationInfo.lastRespawnDay <= 0)
        {
            outdoorTimeSnapshot.locationInfo = outdoorLocationInfo;
        }
        if (outdoorTimedRespawn && pSavedOutdoorState != nullptr)
        {
            // MM9's ShouldRepopulate 0 (scene respawns_on_refill false): those placements stay as the party left them.
            const std::vector<MapDeltaActor> *pSceneActors =
                selectedMap->outdoorMapDeltaData ? &selectedMap->outdoorMapDeltaData->actors : nullptr;

            for (size_t index = 0; pSceneActors != nullptr && index < pSceneActors->size()
                && index < outdoorTimeSnapshot.mapActors.size() && index < pSavedOutdoorState->mapActors.size(); ++index)
            {
                const OutdoorWorldRuntime::MapActorState &left = pSavedOutdoorState->mapActors[index];

                if (!(*pSceneActors)[index].respawnsOnRefill && !left.spawnedAtRuntime
                    && left.monsterId == outdoorTimeSnapshot.mapActors[index].monsterId)
                {
                    outdoorTimeSnapshot.mapActors[index] = left;
                }
            }

            outdoorTimeSnapshot.locationTime = pSavedOutdoorState->locationTime;
            outdoorTimeSnapshot.hasLocationTime = pSavedOutdoorState->hasLocationTime;
            outdoorTimeSnapshot.fullyRevealedCells = pSavedOutdoorState->fullyRevealedCells;
            outdoorTimeSnapshot.partiallyRevealedCells = pSavedOutdoorState->partiallyRevealedCells;
            if (outdoorTimeSnapshot.eventRuntimeState)
            {
                outdoorTimeSnapshot.eventRuntimeState->processedMapRespawnCount =
                    previousOutdoorProcessedRespawnCount;

                // An outdoor destructible stays as the party left it (Kore W-9): a broken panel stays broken.
                if (pSavedOutdoorState->eventRuntimeState)
                {
                    outdoorTimeSnapshot.eventRuntimeState->destructibles =
                        pSavedOutdoorState->eventRuntimeState->destructibles;
                }
            }

            // A chest that says `refill: false` keeps what the party left in it.
            if (selectedMap->itemSourceData)
            {
                const std::vector<uint32_t> kept = selectedMap->itemSourceData->containersKeptThroughRefill();
                keepChestEntriesThroughRefill(kept, pSavedOutdoorState->chests, outdoorTimeSnapshot.chests);
                keepChestEntriesThroughRefill(
                    kept, pSavedOutdoorState->openedChestFlags, outdoorTimeSnapshot.openedChestFlags);
                keepChestEntriesThroughRefill(
                    kept, pSavedOutdoorState->materializedChestViews, outdoorTimeSnapshot.materializedChestViews);
            }
        }
        m_pOutdoorWorldRuntime->restoreSnapshot(outdoorTimeSnapshot);
        if (!m_loadingSavedGameRuntime)
        {
            m_pOutdoorWorldRuntime->applyMapReentryReset();
        }
        applyPartyReputationToWorld(
            m_pOutdoorPartyRuntime->party(),
            *m_pOutdoorWorldRuntime,
            selectedMap->map,
            m_gameDataLoader.getMergedContinentSettingTable());
        m_pOutdoorWorldRuntime->prepareTimers(
            selectedMap->localEventProgram,
            selectedMap->globalEventProgram);

        if (EventRuntimeState *pEventRuntimeState = m_pOutdoorWorldRuntime->eventRuntimeState())
        {
            m_gameSession.applyNamedGlobalVarsToRuntime(*pEventRuntimeState);

            EventRuntime eventRuntime(&m_gameDataLoader.getHouseTable(), &m_gameDataLoader.getNpcDialogTable());

            // A replica's host has run the map's load events; their results are in the state it sent.
            if (!m_gameSession.coopReplica())
            {
                m_pOutdoorWorldRuntime->keepPacksOfHostileAsFilled();
                pEventRuntimeState->mapEnterCause = mapEnterCause();
                eventRuntime.executeOnLoadEvents(
                    selectedMap->localEventProgram,
                    selectedMap->globalEventProgram,
                    *pEventRuntimeState,
                    &m_pOutdoorPartyRuntime->party(),
                    m_pOutdoorWorldRuntime.get());
                eventRuntime.executeMapRefillHooks(
                    selectedMap->localEventProgram,
                    selectedMap->globalEventProgram,
                    selectedMap->outdoorMapDeltaData,
                    *pEventRuntimeState,
                    &m_pOutdoorPartyRuntime->party(),
                    m_pOutdoorWorldRuntime.get());
            }

            m_pOutdoorWorldRuntime->applyEventRuntimeState(true);
            m_pOutdoorPartyRuntime->applyEventRuntimeState(*pEventRuntimeState, false);

            // A saved map keeps its monsters; a replica takes the host's.
            if (!restoreSavedOutdoorState && !m_gameSession.coopReplica())
            {
                m_pOutdoorWorldRuntime->growPacksMadeHostile();
            }

            // A bounty another map's office posted here (an MM9 Jarl's) gets its target now.
            if (!m_gameSession.coopReplica())
            {
                spawnPendingBountyHunt(*m_pOutdoorWorldRuntime, &m_pOutdoorPartyRuntime->party());
                // A loaded game may show an old hunt's target: only a map entered anew loses it whatever is in sight.
                removeExpiredBountyTargets(*m_pOutdoorWorldRuntime, m_loadingSavedGameRuntime);
            }
        }

        if (m_config.loadUniqueActorIndex.has_value()
            && !filterOutdoorRuntimeToUniqueActor(
                *m_pOutdoorWorldRuntime,
                *m_config.loadUniqueActorIndex,
                selectedMap->map.fileName))
        {
            return false;
        }
        timingLogger.stage("outdoor on-load events applied");
        pumpLoadingOverlayAnimation();

        preloadMapGameplaySounds(
            m_gameAudioSystem,
            m_gameDataLoader.getMonsterTable(),
            m_gameDataLoader.getSpellTable(),
            *selectedMap);
        timingLogger.stage("outdoor gameplay sounds preloaded");
        pumpLoadingOverlayAnimation();

        m_pMapSceneRuntime = std::make_unique<OutdoorSceneRuntime>(
            selectedMap->map.fileName,
            selectedMap->map,
            *m_pOutdoorPartyRuntime,
            *m_pOutdoorWorldRuntime,
            selectedMap->localEventProgram,
            selectedMap->globalEventProgram,
            &m_gameDataLoader.getHouseTable(),
            &m_gameDataLoader.getNpcDialogTable(),
            &m_gameDataLoader.getMm9MapTransitionTable(),
            &m_gameDataLoader.getMm9TeacherScheduleTable());
        timingLogger.stage("outdoor scene runtime created");
        m_gameplayController.bindRuntime(m_pMapSceneRuntime.get());
        timingLogger.stage("outdoor gameplay runtime bound");
        m_screenManager.setCurrentMode(AppMode::GameplayOutdoor);
        timingLogger.stage("outdoor app mode set");

        m_gameAudioSystem.setBackgroundMusicTrack(
            selectedMap->map.redbookTrack, mapMusicPlayback());
        startMapAmbienceAndMusic(selectedMap->map.fileName, selectedMap->map.redbookTrack);
        timingLogger.stage("outdoor background music set");
        applyCurrentSettingsToActiveRuntime();
        timingLogger.stage("outdoor settings applied");

        if (!initializeView)
        {
            releaseUnusedHeapPages();
            return true;
        }

        const bool initialized = m_outdoorGameView.initialize(
            *m_pAssetFileSystem,
            selectedMap->map,
            *selectedMap->outdoorMapData,
            selectedMap->outdoorLandMask,
            selectedMap->outdoorTileColors,
            selectedMap->outdoorTerrainTiles,
            selectedMap->outdoorBModelTextureSet,
            selectedMap->outdoorDecorationCollisionSet,
            selectedMap->outdoorActorCollisionSet,
            selectedMap->outdoorSpriteObjectCollisionSet,
            selectedMap->outdoorDecorationBillboardSet,
            selectedMap->outdoorActorPreviewBillboardSet,
            selectedMap->outdoorSpriteObjectBillboardSet,
            selectedMap->outdoorMapDeltaData,
            &m_gameAudioSystem,
            *static_cast<OutdoorSceneRuntime *>(m_pMapSceneRuntime.get()),
                m_settings);
        timingLogger.stage("outdoor view initialized");

        if (!initialized)
        {
            std::cerr
                << "GameApplication: outdoor view initialization failed for map "
                << selectedMap->map.fileName
                << '\n';
        }

        if (initialized && bgfx::getRendererType() != bgfx::RendererType::Noop)
        {
            m_gameDataLoader.releaseSelectedMapRenderSourcePixels();
        }

        if (initialized)
        {
            releaseUnusedHeapPages();
        }

        return initialized;
    }

    if (selectedMap->indoorMapData)
    {
        m_gameSession.setCurrentSceneKind(SceneKind::Indoor);
        m_gameSession.setCurrentMapFileName(selectedMap->map.fileName);
        m_screenManager.setCurrentMode(AppMode::GameplayIndoor);
        m_gameAudioSystem.setBackgroundMusicTrack(
            selectedMap->map.redbookTrack, mapMusicPlayback());
        startMapAmbienceAndMusic(selectedMap->map.fileName, selectedMap->map.redbookTrack);
        applyCurrentSettingsToActiveRuntime();
        Party &party = ensureSessionPartyState();
        const SpriteFrameTable *pIndoorActorSpriteFrameTable =
            selectedMap->indoorActorPreviewBillboardSet
                ? &selectedMap->indoorActorPreviewBillboardSet->spriteFrameTable
                : nullptr;
        const SpriteFrameTable *pIndoorProjectileSpriteFrameTable =
            selectedMap->indoorSpriteObjectBillboardSet
                ? &selectedMap->indoorSpriteObjectBillboardSet->spriteFrameTable
                : pIndoorActorSpriteFrameTable;
        renumberSavedLegacyCampFireDecorVars(m_gameSession, *selectedMap, party);
        refreshSavedLegacyMm9PlacementProfiles(m_gameSession, *selectedMap);
        const int32_t currentMapDay = currentLocationDay(m_gameSession.gameMinutes());
        const IndoorSceneRuntime::Snapshot *pSavedIndoorState =
            findSavedIndoorSceneState(m_gameSession, *selectedMap);
        // A reset at the entrance refills the dungeon like a respawn (MAW).
        const bool forcedIndoorRefill = boundGameRules().monsters.mapRefillForced(selectedMap->map.fileName);
        const bool indoorTimedRespawn =
            pSavedIndoorState != nullptr
            && pSavedIndoorState->mapDeltaData
            && !m_gameSession.coopReplica()
            && (forcedIndoorRefill
                || (!loadsMapInstance(m_gameSession, *selectedMap)
                    && timedMapRespawnDue(
                        selectedMap->map,
                        pSavedIndoorState->mapDeltaData->locationInfo,
                        currentMapDay)));
        boundGameRules().monsters.mapLoaded(selectedMap->map.fileName, indoorTimedRespawn);
        // Leaving a map ends Onslaught; a loaded save resumes the talent state it saved.
        for (size_t index = 0; !m_loadingSavedGameRuntime && index < party.members().size(); ++index)
        {
            endMapTalentEffects(*party.member(index));
        }
        // Arena encounters last for one visit. Loading a save resumes that visit; returning refills it.
        const bool restoreSavedIndoorState = pSavedIndoorState != nullptr && !indoorTimedRespawn
            && (!selectedMap->map.runtimeRestrictions.isArena || m_loadingSavedGameRuntime);
        const int32_t previousIndoorProcessedRespawnCount =
            pSavedIndoorState != nullptr
                && pSavedIndoorState->mapDeltaData
                    ? pSavedIndoorState->mapDeltaData->locationInfo.respawnCount
                    : 0;
        MapDeltaLocationInfo indoorLocationInfo =
            pSavedIndoorState != nullptr && pSavedIndoorState->mapDeltaData
                ? pSavedIndoorState->mapDeltaData->locationInfo
                : (selectedMap->indoorMapDeltaData
                    ? selectedMap->indoorMapDeltaData->locationInfo
                    : MapDeltaLocationInfo{});

        if (indoorTimedRespawn)
        {
            indoorLocationInfo.respawnCount++;
        }
        indoorLocationInfo.lastRespawnDay = currentMapDay;

        std::optional<MapDeltaData> indoorMapDeltaDataForRuntime = selectedMap->indoorMapDeltaData;
        if (indoorMapDeltaDataForRuntime && !restoreSavedIndoorState)
        {
            indoorMapDeltaDataForRuntime->locationInfo = indoorLocationInfo;
            indoorMapDeltaDataForRuntime->locationInfo.lastRespawnDay = 0;
            if (pSavedIndoorState != nullptr && pSavedIndoorState->mapDeltaData)
            {
                indoorMapDeltaDataForRuntime->locationTime = pSavedIndoorState->mapDeltaData->locationTime;
                // MM9's ShouldRepopulate 0: those placements stay as the party left them.
                keepActorsThroughRefill(*pSavedIndoorState->mapDeltaData, *indoorMapDeltaDataForRuntime);
                indoorMapDeltaDataForRuntime->takenWorldItems = pSavedIndoorState->mapDeltaData->takenWorldItems;

                // MAW's used barrels: an MM9 barrel drunk from stays empty through the refill.
                if (boundGameRules().monsters.keepsUsedBarrelsThroughRefill())
                {
                    std::vector<MapDeltaMm9BarrelState> &barrels = indoorMapDeltaDataForRuntime->mm9Barrels;

                    for (const MapDeltaMm9BarrelState &barrel : pSavedIndoorState->mapDeltaData->mm9Barrels)
                    {
                        const auto refilled = std::find_if(barrels.begin(), barrels.end(),
                            [&barrel](const MapDeltaMm9BarrelState &state)
                            {
                                return state.sourceObjectIndex == barrel.sourceObjectIndex;
                            });

                        if (!barrel.used)
                        {
                            continue;
                        }

                        if (refilled != barrels.end())
                        {
                            *refilled = barrel;
                        }
                        else
                        {
                            barrels.push_back(barrel);
                        }
                    }
                }
            }
        }

        std::unique_ptr<IndoorSceneRuntime> pIndoorSceneRuntime = std::make_unique<IndoorSceneRuntime>(
            selectedMap->map.fileName,
            selectedMap->map,
            *selectedMap->indoorMapData,
            m_gameDataLoader.getMonsterTable(),
            m_gameDataLoader.getMonsterProjectileTable(),
            m_gameDataLoader.getObjectTable(),
            m_gameDataLoader.getSpellTable(),
            m_gameDataLoader.getItemTable(),
            m_gameDataLoader.getChestTable(),
            party,
            indoorMapDeltaDataForRuntime,
            selectedMap->eventRuntimeState,
            selectedMap->localEventProgram,
            selectedMap->globalEventProgram,
            &m_gameSession.gameplayActorService(),
            &m_gameSession.gameplayProjectileService(),
            &m_gameSession.gameplayCombatController(),
            pIndoorActorSpriteFrameTable,
            pIndoorProjectileSpriteFrameTable,
            selectedMap->indoorDecorationBillboardSet ? &*selectedMap->indoorDecorationBillboardSet : nullptr,
            &m_gameDataLoader.getMergedBolsterMapTable(),
            &m_gameDataLoader.getMergedBolsterMonsterTable(),
            m_settings.bolsterMonsters,
            &m_gameDataLoader.getNpcDialogTable(),
            selectedMap->itemSourceData ? &*selectedMap->itemSourceData : nullptr,
            &m_gameDataLoader.getMm9MapTransitionTable(),
            &m_gameDataLoader.getMm9TeacherScheduleTable(),
            &m_gameDataLoader.getMergedNpcProfessionTable(),
            m_gameSession.takeMapVisitSeed(selectedMap->map.fileName),
            reloadActorBehaviorCatalog()
        );
        pIndoorSceneRuntime->worldRuntime().setReplica(m_gameSession.coopReplica());
        timingLogger.stage("indoor runtime initialized");
        pumpLoadingOverlayAnimation();

        if (restoreSavedIndoorState && pSavedIndoorState != nullptr)
        {
            pIndoorSceneRuntime->restoreSnapshot(*pSavedIndoorState);
        }

        IndoorSceneRuntime::Snapshot indoorTimeSnapshot = pIndoorSceneRuntime->snapshot();
        indoorTimeSnapshot.worldRuntime.gameMinutes = m_gameSession.gameMinutes();
        applyMapProgressCarry(
            mapProgressCarry, *selectedMap->indoorMapData, indoorPlacedActorCount(*selectedMap), indoorTimeSnapshot);
        if (indoorTimeSnapshot.mapDeltaData
            && (!restoreSavedIndoorState || indoorTimeSnapshot.mapDeltaData->locationInfo.lastRespawnDay <= 0))
        {
            indoorTimeSnapshot.mapDeltaData->locationInfo = indoorLocationInfo;
        }
        if (indoorTimedRespawn && pSavedIndoorState != nullptr && pSavedIndoorState->mapDeltaData)
        {
            if (indoorTimeSnapshot.mapDeltaData)
            {
                indoorTimeSnapshot.mapDeltaData->visibleOutlines = pSavedIndoorState->mapDeltaData->visibleOutlines;
            }
            if (indoorTimeSnapshot.eventRuntimeState)
            {
                indoorTimeSnapshot.eventRuntimeState->processedMapRespawnCount =
                    previousIndoorProcessedRespawnCount;
            }

            // A chest that says `refill: false` keeps what the party left in it (the Rind's seed canisters).
            if (selectedMap->itemSourceData && indoorTimeSnapshot.mapDeltaData)
            {
                const std::vector<uint32_t> kept = selectedMap->itemSourceData->containersKeptThroughRefill();
                keepChestEntriesThroughRefill(
                    kept, pSavedIndoorState->mapDeltaData->chests, indoorTimeSnapshot.mapDeltaData->chests);
                keepChestEntriesThroughRefill(kept, pSavedIndoorState->worldRuntime.materializedChestViews,
                    indoorTimeSnapshot.worldRuntime.materializedChestViews);
            }
        }
        pIndoorSceneRuntime->restoreSnapshot(indoorTimeSnapshot);
        if (!m_loadingSavedGameRuntime)
        {
            pIndoorSceneRuntime->applyMapReentryReset();
        }
        applyPartyReputationToWorld(
            pIndoorSceneRuntime->party(),
            pIndoorSceneRuntime->worldRuntime(),
            selectedMap->map,
            m_gameDataLoader.getMergedContinentSettingTable());
        pIndoorSceneRuntime->prepareTimers();

        timingLogger.stage("indoor saved state restored");
        pumpLoadingOverlayAnimation();

        if (EventRuntimeState *pEventRuntimeState = pIndoorSceneRuntime->eventRuntimeState())
        {
            m_gameSession.applyNamedGlobalVarsToRuntime(*pEventRuntimeState);

            // Shared Arena gates use CurrentContinent() to return to the party's point of departure.
            if (selectedMap->map.arena && !party.lastOutdoorMapFileName().empty())
            {
                if (const MapStatsEntry *pOrigin =
                        m_gameDataLoader.getMapStats().findByFileName(party.lastOutdoorMapFileName()))
                {
                    setActiveHistoryContinent(*pEventRuntimeState, pOrigin->mergedContinentId);
                }
            }

            EventRuntime eventRuntime(&m_gameDataLoader.getHouseTable(), &m_gameDataLoader.getNpcDialogTable());

            // A replica's host has run the map's load events; their results are in the state it sent.
            if (!m_gameSession.coopReplica())
            {
                pIndoorSceneRuntime->worldRuntime().keepPacksOfHostileAsFilled();
                pEventRuntimeState->mapEnterCause = mapEnterCause();
                eventRuntime.executeOnLoadEvents(
                    selectedMap->localEventProgram,
                    selectedMap->globalEventProgram,
                    *pEventRuntimeState,
                    &pIndoorSceneRuntime->party(),
                    pIndoorSceneRuntime->sceneEventContext());
                eventRuntime.executeMapRefillHooks(
                    selectedMap->localEventProgram,
                    selectedMap->globalEventProgram,
                    pIndoorSceneRuntime->mapDeltaData(),
                    *pEventRuntimeState,
                    &pIndoorSceneRuntime->party(),
                    pIndoorSceneRuntime->sceneEventContext());
            }

            pIndoorSceneRuntime->worldRuntime().applyEventRuntimeState(true);
            pIndoorSceneRuntime->party().applyEventRuntimeState(*pEventRuntimeState, false);

            // A saved map keeps its monsters; a replica takes the host's.
            if (!restoreSavedIndoorState && !m_gameSession.coopReplica())
            {
                pIndoorSceneRuntime->worldRuntime().growPacksMadeHostile();
            }

            // A bounty another map's office posted here (an MM9 Jarl's) gets its target now.
            if (!m_gameSession.coopReplica())
            {
                spawnPendingBountyHunt(pIndoorSceneRuntime->worldRuntime(), &pIndoorSceneRuntime->party());
                removeExpiredBountyTargets(pIndoorSceneRuntime->worldRuntime(), m_loadingSavedGameRuntime);
            }
        }

        if (m_config.loadUniqueActorIndex.has_value()
            && !filterIndoorRuntimeToUniqueActor(
                pIndoorSceneRuntime->worldRuntime(),
                *m_config.loadUniqueActorIndex,
                selectedMap->map.fileName))
        {
            return false;
        }

        preloadMapGameplaySounds(
            m_gameAudioSystem,
            m_gameDataLoader.getMonsterTable(),
            m_gameDataLoader.getSpellTable(),
            *selectedMap);
        timingLogger.stage("indoor gameplay sounds preloaded");
        pumpLoadingOverlayAnimation();

        pIndoorSceneRuntime->partyRuntime().setMovementSpeedMultiplier(m_settings.movementSpeedMultiplier);
        pIndoorSceneRuntime->partyRuntime().setFaceWadeSpeeds(selectedMap->indoorFaceWadeSpeeds);
        pIndoorSceneRuntime->partyRuntime().setOpenAir(selectedMap->map.openAir);
        pIndoorSceneRuntime->partyRuntime().setAlwaysRunEnabled(m_settings.alwaysRun);
        pIndoorSceneRuntime->partyRuntime().setCollisionTraceEnabled(
            m_settings.collisionTrace,
            selectedMap->map.fileName);

        if (initializeView
            && !m_indoorRenderer.initialize(
                m_pAssetFileSystem,
                m_pAssetFileSystem != nullptr ? m_pAssetFileSystem->getAssetScaleTier() : Engine::AssetScaleTier::X1,
                selectedMap->map,
                m_gameDataLoader.getMonsterTable(),
                *selectedMap->indoorMapData,
                selectedMap->indoorTextureSet,
                selectedMap->indoorDecorationBillboardSet,
                selectedMap->indoorActorPreviewBillboardSet,
                selectedMap->indoorSpriteObjectBillboardSet,
                *pIndoorSceneRuntime,
                m_gameDataLoader.getObjectTable(),
                m_gameDataLoader.getItemTable(),
                m_gameDataLoader.getChestTable(),
                m_gameDataLoader.getHouseTable()))
        {
            std::cerr
                << "GameApplication: indoor renderer initialization failed for map "
                << selectedMap->map.fileName
                << '\n';
            return false;
        }
        // MM9's outdoor regions as BLVs: the weather over the open sky (none for every other indoor map).
        m_indoorRenderer.setOpenSkyWeather(selectedMap->outdoorWeatherProfile, &m_gameAudioSystem);

        // A held hour (weather.yml hold_time, W-1): kept only by a map whose entry holds one.
        if (m_pAssetFileSystem != nullptr)
        {
            pIndoorSceneRuntime->worldRuntime().setHeldClock(
                m_gameDataLoader.heldClockEntry(*m_pAssetFileSystem, selectedMap->map.fileName));
        }

        timingLogger.stage("indoor renderer initialized");
        pumpLoadingOverlayAnimation();

        if (initializeView)
        {
            pIndoorSceneRuntime->worldRuntime().bindRenderer(&m_indoorRenderer);
        }

        if (initializeView
            && !m_indoorGameView.initialize(
                *m_pAssetFileSystem,
                selectedMap->map,
                m_indoorRenderer,
                *pIndoorSceneRuntime,
                &m_gameAudioSystem))
        {
            std::cerr
                << "GameApplication: indoor gameplay view initialization failed for map "
                << selectedMap->map.fileName
                << '\n';
            return false;
        }
        if (initializeView && m_settings.terrainDecorations && bgfx::getRendererType() != bgfx::RendererType::Noop)
        {
            m_indoorRenderer.ensureTerrainGrass();
        }
        timingLogger.stage("indoor view initialized");

        if (initializeView && bgfx::getRendererType() != bgfx::RendererType::Noop)
        {
            m_gameDataLoader.releaseSelectedMapRenderSourcePixels();
        }

        m_indoorGameView.setSettingsSnapshot(m_settings);

        m_pMapSceneRuntime = std::move(pIndoorSceneRuntime);
        m_gameplayController.bindRuntime(m_pMapSceneRuntime.get());
        applyModLootFilter(m_pMapSceneRuntime->party(), m_gameSession, m_gameDataLoader);
        timingLogger.stage("indoor scene runtime bound");
        releaseUnusedHeapPages();
        return true;
    }

    std::cerr
        << "GameApplication: selected map "
        << selectedMap->map.fileName
        << " has neither outdoor nor indoor runtime data\n";
    return false;
}

Party &GameApplication::ensureSessionPartyState()
{
    if (!m_gameSession.partyState())
    {
        Party party = {};
        bindPartyDependencies(party);
        party.reset();
        m_gameSession.setPartyState(std::move(party));
    }
    else
    {
        bindPartyDependencies(*m_gameSession.partyState());
    }

    return *m_gameSession.partyState();
}

void GameApplication::bindPartyDependencies(Party &party)
{
    const GameDataRepository &data = m_gameSession.data();
    party.setRules(m_gameSession.rulesetGameRules());
    party.setSoloRun(m_gameSession.ruleset().options.soloRun);
    party.setDoomfall(m_gameSession.mapDoomfall());
    party.setMm9LootInOlderWorlds(m_settings.mm9LootInOlderWorlds);
    party.setOwnGameLoot(m_settings.ownGameLoot);
    party.setPartyPouches(m_settings.partyPouches);
    party.setLootPouch(m_settings.lootPouch);
    party.setItemTable(&data.itemTable());
    party.setJournalQuestTable(&data.journalQuestTable());
    party.setCharacterDollTable(&data.characterDollTable());
    party.setItemEnchantTables(&data.standardItemEnchantTable(), &data.specialItemEnchantTable());
    party.setClassMultiplierTable(&data.classMultiplierTable());
    party.setClassSkillTable(&data.classSkillTable());
    party.setTrainerDirectory(&data.trainerDirectory());
    party.setSummonerPetTable(data.summonerPetTable());
    party.setHiveMindTable(data.hiveMindTable());
    party.setMm9HirelingTable(&data.mm9HirelingTable());
    // MM9's hirelings wait behind in a world without their table (every world but MM9).
    party.setMm9HirelingsAlong(!data.mm9HirelingTable().entries().empty());
    party.setNpcFollowersActive(m_activeWorldManifest.npcFollowers);
    party.setFormationTargetingActive(formationsActive());
    party.setFleetFootWorld(m_activeWorldManifest.fleetFoot);
    party.setStatistics(&m_gameSession.playthroughStatistics());
}

std::string GameApplication::worldIdOfMap(const std::string &mapFileName)
{
    const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(mapFileName);
    return pMap != nullptr && !pMap->worldId.empty() ? pMap->worldId : m_activeWorldManifest.id;
}

std::string GameApplication::statisticsDifficulty(const RulesetSelection &ruleset)
{
    return ruleset.isStandard() ? std::string() : std::string(rulesetDifficultyId(ruleset.options.difficulty));
}

namespace
{
std::string statisticsChallengeMode(const RulesetSelection &ruleset)
{
    const RulesetChallengeMode mode = ruleset.options.challengeMode;
    return ruleset.isStandard() || mode == RulesetChallengeMode::None ? std::string()
                                                                      : std::string(rulesetChallengeModeId(mode));
}
} // namespace

void GameApplication::updatePlaythroughStatistics(float realDeltaSeconds, bool gameplayLoaded)
{
    PlaythroughStatistics &statistics = m_gameSession.playthroughStatistics();
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    if (!statistics.active() || !gameplayLoaded || pWorldRuntime == nullptr)
    {
        return;
    }

    // Development options in use make the playthrough an assisted one.
    const bool outdoors = m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Outdoor;
    const std::array<std::pair<bool, const char *>, 6> developmentOptions = {{
        {m_settings.immortal, Engine::trNoop("immortal").data()},
        {m_settings.unlimitedMana, Engine::trNoop("unlimited mana").data()},
        {m_settings.startFlying && outdoors, Engine::trNoop("start flying").data()},
        {m_gameInputSystem.frame().turboMovementHeld(), Engine::trNoop("turbo movement").data()},
        {m_settings.movementSpeedMultiplier != 1.0f, Engine::trNoop("movement speed").data()},
        {m_settings.timeScale != 1.0f, Engine::trNoop("time scale").data()},
    }};

    for (const auto &[active, reason] : developmentOptions)
    {
        if (active)
        {
            statistics.markAssisted(reason);
        }
    }

    const std::string &mapFileName = m_gameSession.currentMapFileName();
    statistics.setContext(m_gameSession.gameMinutes(), mapFileName, m_activeWorldManifest.id,
        m_gameSession.turnBasedCombatRuntime().active());

    if (mapFileName != m_playthroughStatisticsMap)
    {
        m_playthroughStatisticsMap = mapFileName;
        statistics.recordMapEntered(mapFileName);
        statistics.requestWrite();
    }

    // Members get their statistics identity when they join; the roster is checked by its ids.
    if (Party *pParty = pWorldRuntime->party(); pParty != nullptr)
    {
        pParty->assignStatsMemberIds();
        uint64_t rosterSignature = pParty->members().size();

        for (const Character &member : pParty->members())
        {
            rosterSignature = rosterSignature * 1099511628211ull ^ member.statsMemberId;
        }

        if (rosterSignature != m_playthroughStatisticsRoster)
        {
            m_playthroughStatisticsRoster = rosterSignature;

            std::vector<std::string> memberKeys;

            for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
            {
                statistics.syncMember(pParty->statsMember(memberIndex));
                memberKeys.push_back(PlaythroughStatistics::memberKey(pParty->members()[memberIndex].statsMemberId));
            }

            statistics.setParty(std::move(memberKeys));
        }
    }

    // Real time counts while the window is in front and someone is playing: five minutes without input stop it.
    constexpr uint64_t IdleMilliseconds = 5 * 60 * 1000;
    constexpr float MaximumFrameSeconds = 0.25f;
    SDL_Window *pWindow = SDL_GetKeyboardFocus();
    const bool focused = pWindow != nullptr && (SDL_GetWindowFlags(pWindow) & SDL_WINDOW_MINIMIZED) == 0;
    const bool idle = SDL_GetTicks() - m_lastPlayerInputTicks > IdleMilliseconds;

    if (focused && !idle)
    {
        statistics.addPlayTime(
            std::clamp(realDeltaSeconds, 0.0f, MaximumFrameSeconds), m_gameSession.turnBasedCombatRuntime().active());
    }
}

void GameApplication::synchronizeActiveReputationToParty()
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return;
    }

    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    if (!selectedMap || pWorldRuntime == nullptr)
    {
        return;
    }

    storeWorldReputationInParty(
        m_pMapSceneRuntime->party(),
        *pWorldRuntime,
        selectedMap->map,
        m_gameDataLoader.getMergedContinentSettingTable());
}

void GameApplication::synchronizeSessionFromRuntime()
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return;
    }

    m_gameplayController.synchronizeSessionFromRuntime();
    synchronizeActiveReputationToParty();
    m_gameSession.setCurrentSceneKind(m_pMapSceneRuntime->kind());
    m_gameSession.setCurrentMapFileName(m_pMapSceneRuntime->currentMapFileName());

    if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        m_pMapSceneRuntime->party().setLastOutdoorMapFileName(toLowerCopy(m_pMapSceneRuntime->currentMapFileName()));
    }

    if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        && m_pOutdoorPartyRuntime != nullptr
        && m_pOutdoorWorldRuntime != nullptr)
    {
        const OutdoorWorldRuntime::Snapshot worldSnapshot = m_pOutdoorWorldRuntime->snapshot();
        m_gameSession.captureOutdoorRuntimeState(
            m_pMapSceneRuntime->currentMapFileName(),
            m_pMapSceneRuntime->party(),
            m_pOutdoorPartyRuntime->snapshot(),
            worldSnapshot,
            m_outdoorGameView.cameraYawRadians(),
            m_outdoorGameView.cameraPitchRadians());

        return;
    }

    if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        const IndoorSceneRuntime *pIndoorRuntime = static_cast<const IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        const IndoorSceneRuntime::Snapshot snapshot = pIndoorRuntime->snapshot();
        m_gameSession.captureIndoorRuntimeState(
            m_pMapSceneRuntime->currentMapFileName(),
            m_pMapSceneRuntime->party(),
            snapshot);
        m_gameSession.setCameraAngles(m_indoorRenderer.cameraYawRadians(), m_indoorRenderer.cameraPitchRadians());
    }
}

bool GameApplication::loadCurrentSessionMapKeepingHeldItem(bool initializeView)
{
    const GameplayUiController::HeldInventoryItemState heldItem =
        m_gameSession.gameplayScreenRuntime().heldInventoryItem();
    const bool loaded = loadCurrentSessionMap(initializeView);

    if (heldItem.active)
    {
        m_gameSession.gameplayScreenRuntime().heldInventoryItem() = heldItem;

        if (m_pMapSceneRuntime != nullptr)
        {
            m_pMapSceneRuntime->party().setHeldItemForQueries(heldItem.item);
        }
    }

    return loaded;
}

bool GameApplication::loadNewGameSessionMap(bool initializeView)
{
    m_loadingNewGameMap = true;
    const bool loaded = loadCurrentSessionMap(initializeView);
    m_loadingNewGameMap = false;
    return loaded;
}

std::string GameApplication::mapEnterCause() const
{
    if (m_loadingSavedGameRuntime)
    {
        return "load";
    }

    return m_loadingNewGameMap ? "new_game" : "travel";
}

bool GameApplication::loadCurrentSessionMap(bool initializeView)
{
    setGameplayProfilingEnabled(false);
    m_mapMoveAwaitingAutosave.reset();

    if (m_pAssetFileSystem == nullptr || !m_gameSession.hasCurrentMapFileName())
    {
        std::cerr
            << "GameApplication: loadCurrentSessionMap missing prerequisites"
            << " asset_fs=" << (m_pAssetFileSystem != nullptr ? "yes" : "no")
            << " has_map=" << (m_gameSession.hasCurrentMapFileName() ? "yes" : "no")
            << '\n';
        return false;
    }

    if (!ensureCommonGameDataLoaded())
    {
        std::cerr << "GameApplication: loadCurrentSessionMap failed to load common gameplay data\n";
        return false;
    }

    MapLoadTimingLogger timingLogger(m_gameSession.currentMapFileName(), "current_session_map");

    timingLogger.beginStage("world activation");
    if (!activateWorldForMapFileName(m_gameSession.currentMapFileName()))
    {
        return false;
    }
    timingLogger.stage("world activated");

    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();
    // The same file set up another way by the rules (MAW: the map itself against its rift) is another map to load.
    const uint8_t density = m_gameSession.savedMapDoomfall(m_gameSession.currentMapFileName()).density;
    const bool selectedMapMatchesSession =
        selectedMap.has_value() && sameMapFileName(selectedMap->map.fileName, m_gameSession.currentMapFileName())
        && (!selectedMap->indoorMapDeltaData || selectedMap->indoorMapDeltaData->doomfallDensity == density)
        && (!selectedMap->outdoorMapDeltaData || selectedMap->outdoorMapDeltaData->doomfallDensity == density)
        && m_gameDataLoader.selectedMapRulesVariant()
            == boundGameRules().monsters.mapAssetVariant(m_gameSession.currentMapFileName());
    const bool forceReloadSelectedMapForRespawn =
        selectedMapMatchesSession
        && savedSelectedMapStateNeedsFreshAssets(
            m_gameSession,
            *selectedMap,
            currentLocationDay(m_gameSession.gameMinutes()));
    const bool forceReloadSelectedMapForRenderer =
        selectedMapMatchesSession
        && initializeView
        && m_gameDataLoader.selectedMapRenderSourcePixelsReleased();
    const bool forceReloadSelectedMap =
        forceReloadSelectedMapForRespawn || forceReloadSelectedMapForRenderer;

    timingLogger.beginStage("renderer shutdown");
    shutdownRenderer();
    timingLogger.stage("renderer shutdown");

    if (!selectedMapMatchesSession || forceReloadSelectedMap)
    {
        timingLogger.beginStage("game data loader map load");
    }

    if ((!selectedMapMatchesSession || forceReloadSelectedMap)
        && !m_gameDataLoader.loadMapByFileNameForGameplay(
                *m_pAssetFileSystem,
                m_gameSession.currentMapFileName(),
                [this]()
                {
                    pumpLoadingOverlayAnimation();
                },
                density))
    {
        std::cerr
            << "GameApplication: loadCurrentSessionMap failed to load map assets for "
            << m_gameSession.currentMapFileName()
            << '\n';
        return false;
    }

    timingLogger.stage(
        selectedMapMatchesSession && !forceReloadSelectedMap
            ? "game data loader map load reused selected map"
            : "game data loader map load");

    reachLoadingProgress(LoadingMapDataFraction);

    timingLogger.beginStage(initializeView ? "runtime and view initialization" : "runtime initialization");
    if (!initializeSelectedMapRuntime(initializeView))
    {
        std::cerr
            << "GameApplication: loadCurrentSessionMap failed to initialize runtime for "
            << m_gameSession.currentMapFileName()
            << '\n';
        return false;
    }

    timingLogger.stage(initializeView ? "runtime and view initialized" : "runtime initialized");
    const std::string sceneKind =
        m_pMapSceneRuntime != nullptr ? sceneKindName(m_pMapSceneRuntime->kind()) : "none";
    std::string poseDetails;
    float traceGameMinutes = m_gameSession.gameMinutes();
    if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
    {
        traceGameMinutes = pWorldRuntime->gameMinutes();
        poseDetails =
            " party=(" + std::to_string(pWorldRuntime->partyX())
            + "," + std::to_string(pWorldRuntime->partyY())
            + "," + std::to_string(pWorldRuntime->partyFootZ()) + ")"
            + " yaw=" + std::to_string(pWorldRuntime->gameplayCameraYawRadians())
            + " pitch=" + std::to_string(pWorldRuntime->gameplayCameraPitchRadians());
    }
    GAMEPLAY_DEBUG_TRACE(
        "map_loaded map=\"" + m_gameSession.currentMapFileName() + "\""
        + " scene_kind=" + sceneKind
        + " game_minutes=" + std::to_string(traceGameMinutes)
        + " initialize_view=" + (initializeView ? "true" : "false")
        + poseDetails);

    reachLoadingProgress(LoadingViewFraction);

    timingLogger.stage("current session map load complete");
    ++m_mapLoadSerial;
    return true;
}

void GameApplication::syncActorSounds(IGameplayWorldRuntime &world)
{
    const MonsterTable &monsterTable = m_gameSession.data().monsterTable();

    // A new map (a new runtime): its actors' ids start over.
    if (m_pActorSoundWorld != &world)
    {
        for (const auto &[actorId, instanceId] : m_actorLoopSounds)
        {
            m_gameAudioSystem.stopSoundInstance(instanceId);
        }

        m_actorLoopSounds.clear();
        m_actorAwareStates.clear();
        m_pActorSoundWorld = &world;
    }

    if (!monsterTable.modifiers().hasSounds())
    {
        return;
    }

    std::unordered_set<uint32_t> looping;

    for (size_t actorIndex = 0; actorIndex < world.mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState actor = {};
        const MonsterModifierSet *pModifiers = world.actorRuntimeState(actorIndex, actor)
            ? monsterTable.findModifiers(actor.monsterId) : nullptr;

        if (pModifiers == nullptr || !pModifiers->sounds || actor.isDead || actor.isInvisible)
        {
            continue;
        }

        const ActorSoundsModifier &sounds = *pModifiers->sounds;
        const GameAudioSystem::WorldPosition position = {actor.preciseX, actor.preciseY, actor.preciseZ + 64.0f};
        const bool aware = actor.hasDetectedParty && actor.hostileToParty;
        bool &wasAware = m_actorAwareStates[actor.actorId];

        if (aware && !wasAware && !sounds.aware.empty())
        {
            m_gameAudioSystem.playSoundInstanceByName(sounds.aware, GameAudioSystem::PlaybackGroup::World,
                SoundScope::World, position, false);
        }

        wasAware = aware;
        const bool moving = actor.animationState == ActorAiAnimationState::Walking;

        if (sounds.loop.empty() || !(moving || sounds.loopAlways))
        {
            continue;
        }

        looping.insert(actor.actorId);
        const auto playing = m_actorLoopSounds.find(actor.actorId);

        if (playing != m_actorLoopSounds.end())
        {
            m_gameAudioSystem.setSoundInstancePosition(playing->second, position);
            continue;
        }

        const uint64_t instanceId = m_gameAudioSystem.playSoundInstanceByName(sounds.loop,
            GameAudioSystem::PlaybackGroup::World, SoundScope::World, position, true);

        if (instanceId != 0)
        {
            m_gameAudioSystem.setSoundInstanceVolume(instanceId, GameAudioSystem::PlaybackGroup::World,
                sounds.loopVolume);
            m_actorLoopSounds[actor.actorId] = instanceId;
        }
    }

    for (auto playing = m_actorLoopSounds.begin(); playing != m_actorLoopSounds.end();)
    {
        if (looping.contains(playing->first))
        {
            ++playing;
            continue;
        }

        m_gameAudioSystem.stopSoundInstance(playing->second);
        playing = m_actorLoopSounds.erase(playing);
    }
}

void GameApplication::startMapAmbienceAndMusic(const std::string &mapFileName, int mapMusicTrack)
{
    const std::string map = toLowerCopy(mapFileName);
    m_pActorSoundWorld = nullptr;
    std::string ambienceSound;

    const auto ambience = m_activeWorldManifest.ambience.find(map);

    if (ambience != m_activeWorldManifest.ambience.end())
    {
        // Story choices are resolved once, here: the session's party carries the QBits into the new map.
        const std::optional<Party> &party = m_gameSession.partyState();

        for (const WorldManifest::AmbienceChoice &choice : ambience->second)
        {
            const bool qbitHolds = choice.qbit == 0 || (party && party->campaign().hasQuestBit(choice.qbit));
            const bool untilHolds = choice.untilQBit == 0 || !party || !party->campaign().hasQuestBit(choice.untilQBit);

            if (qbitHolds && untilHolds)
            {
                ambienceSound = choice.sound;
                break;
            }
        }
    }

    m_gameAudioSystem.setAmbience(ambienceSound, m_activeWorldManifest.ambienceVolume);
    const auto areas = m_activeWorldManifest.musicAreas.find(map);
    m_mapMusicAreas = areas != m_activeWorldManifest.musicAreas.end() ? &areas->second : nullptr;
    m_mapMusicTrack = mapMusicTrack;
    m_areaMusicTrack = mapMusicTrack;
}

int GameApplication::musicTrackAt(float partyX, float partyY) const
{
    if (m_mapMusicAreas == nullptr)
    {
        return m_mapMusicTrack;
    }

    const IMapSceneRuntime *pScene = m_pMapSceneRuntime.get();
    return musicAreaTrack(*m_mapMusicAreas, m_mapMusicTrack, partyX, partyY, [pScene](uint32_t questBitId)
    {
        return pScene != nullptr && pScene->party().campaign().hasQuestBit(questBitId);
    });
}

MusicPlayback GameApplication::mapMusicPlayback() const
{
    MusicPlayback playback = {m_activeWorldManifest.music.repeat, m_activeWorldManifest.music.repeatGapSeconds};

    if (m_settings.mapMusic != MapMusicMode::World)
    {
        playback.repeat = m_settings.mapMusic == MapMusicMode::Repeat;
    }

    return playback;
}

void GameApplication::updateMusicArea(float partyX, float partyY)
{
    if (m_mapMusicAreas == nullptr)
    {
        return;
    }

    const int track = musicTrackAt(partyX, partyY);

    if (track != m_areaMusicTrack)
    {
        m_areaMusicTrack = track;
        m_gameAudioSystem.setBackgroundMusicTrack(track, mapMusicPlayback());
    }
}

std::vector<std::string> GameApplication::loadingPagesForMap(const std::string &mapFileName, bool includeFallbackPages,
    std::unordered_map<std::string, std::vector<WorldLoadingLayer>> &animations)
{
    const MapStatsEntry *pMap =
        mapFileName.empty() ? nullptr : m_gameDataLoader.getMapStats().findByFileName(mapFileName);
    // A content mod's own map with loading pictures of its own (its loading_pictures rows) shows those; the others
    // keep their world's and continent's.
    std::vector<std::string> modPictures =
        pMap != nullptr ? m_gameDataLoader.contentModLoadingPictures(pMap->fileName) : std::vector<std::string>();
    if (!modPictures.empty())
    {
        animations.clear();
        return modPictures;
    }
    std::optional<uint32_t> continentId;
    if (pMap != nullptr)
    {
        const MergedContinentSettingEntry *pContinent = m_gameDataLoader.findMergedContinentSettingsForMap(*pMap);
        continentId = pContinent != nullptr ? pContinent->id : 0;
    }
    const MergedContinentSettingTable &continents = m_gameDataLoader.getMergedContinentSettingTable();
    const std::string mapWorldId = pMap != nullptr ? normalizeWorldId(pMap->worldId) : std::string();
    const std::string &destination = pMap != nullptr ? pMap->fileName : mapFileName;
    if (mapWorldId.empty() || mapWorldId == m_activeWorldManifest.id)
    {
        animations = m_activeWorldManifest.loadingAnimations;
        return worldLoadingPages(m_activeWorldManifest, continents, continentId, destination, includeFallbackPages);
    }
    // A move into another world, or a save of one: its pages, read from its own package before it is activated.
    std::string error;
    const std::optional<WorldManifest> mapWorld =
        loadWorldManifest(*m_pAssetFileSystem, "worlds/" + mapWorldId + "/world.yml", mapWorldId, error);
    const WorldManifest &pageWorld = mapWorld ? *mapWorld : m_activeWorldManifest;
    animations = pageWorld.loadingAnimations;
    return worldLoadingPages(pageWorld, continents, continentId, destination, includeFallbackPages);
}

void GameApplication::beginLoadingOverlay(
    LoadingOverlayScreen::Presentation presentation,
    const std::string &mapFileName)
{
    setGameplayProfilingEnabled(false);

    if (m_pAssetFileSystem == nullptr)
    {
        return;
    }

    const char *pDisableOverlay = std::getenv("OPENYAMM_DISABLE_LOADING_OVERLAY");

    if (pDisableOverlay != nullptr && std::string(pDisableOverlay) == "1")
    {
        cancelLoadingOverlay();
        return;
    }

    const char *pVideoDriver = SDL_GetCurrentVideoDriver();

    if (pVideoDriver != nullptr && std::string(pVideoDriver) == "dummy")
    {
        cancelLoadingOverlay();
        return;
    }

    if (m_pLoadingOverlayScreen == nullptr)
    {
        m_pLoadingOverlayScreen = std::make_unique<LoadingOverlayScreen>(*m_pAssetFileSystem);
    }

    std::unordered_map<std::string, std::vector<WorldLoadingLayer>> animations;
    const std::vector<std::string> worldPages = loadingPagesForMap(
        mapFileName, presentation == LoadingOverlayScreen::Presentation::Fullscreen, animations);
    if (!worldPages.empty())
    {
        presentation = LoadingOverlayScreen::Presentation::Fullscreen;
    }
    m_pLoadingOverlayScreen->setPresentation(presentation);
    m_loadingOverlayPresentation = presentation;
    m_loadingProgress.begin(loadingClockSeconds(), m_expectedLoadSeconds);
    m_loadingOverlayLastFrameNanoseconds = 0;
    m_loadingOverlayNextAnimationFrameTick = 0;

    if (presentation == LoadingOverlayScreen::Presentation::Fullscreen)
    {
        std::random_device randomDevice;
        std::mt19937 rng(randomDevice());
        const int backgroundIndex = std::uniform_int_distribution<int>(
            1, worldPages.empty() ? LoadingOverlayBackgroundCount : int(worldPages.size()))(rng);
        m_loadingOverlayBackgroundTextureName = worldPages.empty()
            ? "loading" + std::to_string(backgroundIndex) : worldPages[size_t(backgroundIndex - 1)];
        const auto animation = animations.find(m_loadingOverlayBackgroundTextureName);
        m_pLoadingOverlayScreen->setProgressLayers(
            animation != animations.end() ? animation->second : std::vector<WorldLoadingLayer>{});
    }
    else
    {
        m_loadingOverlayBackgroundTextureName.clear();
        // Retain the already submitted outgoing world and dialogue before unloading
        // their resources. Only this frame targets the frozen loading background.
        const bgfx::FrameBufferHandle background = m_pLoadingOverlayScreen->createTransitionBackground(
            std::max(1, m_lastFrameWidth), std::max(1, m_lastFrameHeight));
        m_cinematicGrading.setOutputFrameBuffer(background);
        bgfx::setViewFrameBuffer(2, background);
    }

    m_loadingOverlayActive = true;
    m_loadingOverlayReadyToDismiss = false;
    renderLoadingOverlayFrame();
    if (presentation == LoadingOverlayScreen::Presentation::DungeonTransition)
    {
        m_cinematicGrading.setOutputFrameBuffer(BGFX_INVALID_HANDLE);
        bgfx::setViewFrameBuffer(2, BGFX_INVALID_HANDLE);
    }
}

void GameApplication::drawLoadingOverlay()
{
    if (!m_loadingOverlayActive || m_pLoadingOverlayScreen == nullptr)
    {
        return;
    }

    m_pLoadingOverlayScreen->setBackgroundTextureName(m_loadingOverlayBackgroundTextureName);
    m_pLoadingOverlayScreen->setProgress(m_loadingProgress.advance(loadingClockSeconds()));
    m_pLoadingOverlayScreen->renderFrame(
        std::max(1, m_lastFrameWidth),
        std::max(1, m_lastFrameHeight),
        m_gameInputSystem.frame(),
        1.0f / 60.0f);
}

void GameApplication::reachLoadingProgress(float fraction)
{
    m_loadingProgress.reach(loadingClockSeconds(), fraction);
    pumpLoadingOverlayAnimation();
}

uint32_t GameApplication::renderLoadingOverlayFrame()
{
    if (!m_loadingOverlayActive || m_pLoadingOverlayScreen == nullptr)
    {
        return 0;
    }

    SDL_PumpEvents();
    m_gameSession.gameplayUiRuntime().flushHudDrawList();
    drawLoadingOverlay();
    const uint32_t frame = bgfx::frame();
    const uint64_t now = SDL_GetTicksNS();

    if (mapLoadTimingEnabled() && m_loadingOverlayLastFrameNanoseconds != 0)
    {
        std::cout << "[LoadingOverlay] gap_ms=" << double(now - m_loadingOverlayLastFrameNanoseconds) / 1000000.0
                  << " progress=" << m_loadingProgress.fraction()
                  << " steady_seconds=" << std::fixed
                  << std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count()
                  << std::defaultfloat << '\n';
    }

    m_loadingOverlayLastFrameNanoseconds = now;
    return frame;
}

bool GameApplication::logFramePerformanceDiagnostics(uint32_t currentTick)
{
    constexpr uint32_t LogIntervalMs = 1000;

    if (!m_framePerformanceDiagnostics.hasActivity()
        || currentTick - m_lastFramePerformanceLogTick < LogIntervalMs)
    {
        return false;
    }

    m_lastFramePerformanceLogTick = currentTick;

    const FramePerformanceDiagnostics diagnostics = m_framePerformanceDiagnostics;
    const uint64_t measuredNanoseconds =
        diagnostics.pendingDebugMapJumpNanoseconds
        + diagnostics.debugConsoleBeginNanoseconds
        + diagnostics.inputNanoseconds
        + diagnostics.activeScreenNanoseconds
        + diagnostics.pendingStateNanoseconds
        + diagnostics.gameplayUpdateNanoseconds
        + diagnostics.worldUpdateNanoseconds
        + diagnostics.renderWorldNanoseconds
        + diagnostics.renderGameplayUiNanoseconds
        + diagnostics.audioNanoseconds
        + diagnostics.postWorldNanoseconds
        + diagnostics.debugConsoleRenderNanoseconds
        + diagnostics.performanceTraceLogNanoseconds;
    const uint64_t untrackedNanoseconds =
        diagnostics.totalNanoseconds > measuredNanoseconds
            ? diagnostics.totalNanoseconds - measuredNanoseconds
            : 0;

    // What the HUD drew per frame (docs/HUD_RENDERING.md): a HUD change that adds draws shows here.
    const GameplayUiRuntime::HudDrawListStats hudStats = m_gameSession.gameplayUiRuntime().hudDrawListStats();
    const uint64_t frames = std::max<uint64_t>(diagnostics.frames, 1);
    std::cout << "[GameFramePerf]"
              << " frames=" << diagnostics.frames
              << " active_screen_frames=" << diagnostics.activeScreenFrames
              << " gameplay_world_frames=" << diagnostics.gameplayWorldFrames
              << " avg_total_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.totalNanoseconds,
                  diagnostics.frames))
              << " avg_untracked_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  untrackedNanoseconds,
                  diagnostics.frames))
              << " avg_pending_debug_jump_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.pendingDebugMapJumpNanoseconds,
                  diagnostics.frames))
              << " avg_debug_console_begin_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.debugConsoleBeginNanoseconds,
                  diagnostics.frames))
              << " avg_input_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.inputNanoseconds,
                  diagnostics.frames))
              << " avg_active_screen_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.activeScreenNanoseconds,
                  diagnostics.frames))
              << " avg_pending_state_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.pendingStateNanoseconds,
                  diagnostics.frames))
              << " avg_gameplay_update_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.gameplayUpdateNanoseconds,
                  diagnostics.frames))
              << " avg_world_update_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.worldUpdateNanoseconds,
                  diagnostics.frames))
              << " avg_render_world_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.renderWorldNanoseconds,
                  diagnostics.frames))
              << " avg_render_gameplay_ui_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.renderGameplayUiNanoseconds,
                  diagnostics.frames))
              << " avg_audio_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.audioNanoseconds,
                  diagnostics.frames))
              << " avg_post_world_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.postWorldNanoseconds,
                  diagnostics.frames))
              << " avg_debug_console_render_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.debugConsoleRenderNanoseconds,
                  diagnostics.frames))
              << " avg_performance_trace_log_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.performanceTraceLogNanoseconds,
                  diagnostics.frames))
              << " avg_hud_draws=" << (hudStats.draws - m_loggedHudDrawListStats.draws) / frames
              << " avg_hud_primitives=" << (hudStats.primitives - m_loggedHudDrawListStats.primitives) / frames
              << '\n';

    m_loggedHudDrawListStats = hudStats;
    m_framePerformanceDiagnostics = {};
    return true;
}

void GameApplication::logFrameHitchDiagnostics(const FramePerformanceDiagnostics &diagnostics) const
{
    const uint64_t measuredNanoseconds =
        diagnostics.pendingDebugMapJumpNanoseconds
        + diagnostics.debugConsoleBeginNanoseconds
        + diagnostics.inputNanoseconds
        + diagnostics.activeScreenNanoseconds
        + diagnostics.pendingStateNanoseconds
        + diagnostics.gameplayUpdateNanoseconds
        + diagnostics.worldUpdateNanoseconds
        + diagnostics.renderWorldNanoseconds
        + diagnostics.renderGameplayUiNanoseconds
        + diagnostics.audioNanoseconds
        + diagnostics.postWorldNanoseconds
        + diagnostics.debugConsoleRenderNanoseconds
        + diagnostics.performanceTraceLogNanoseconds;
    const uint64_t untrackedNanoseconds =
        diagnostics.totalNanoseconds > measuredNanoseconds
            ? diagnostics.totalNanoseconds - measuredNanoseconds
            : 0;
    const char *pSceneKind =
        m_pMapSceneRuntime != nullptr ? sceneKindName(m_pMapSceneRuntime->kind()) : "none";

    std::cout << "[GameFrameHitchDetail]"
              << " map=\"" << m_gameSession.currentMapFileName() << "\""
              << " scene=" << pSceneKind
              << " total_us=" << nanosecondsToMicroseconds(diagnostics.totalNanoseconds)
              << " untracked_us=" << nanosecondsToMicroseconds(untrackedNanoseconds)
              << " pending_debug_jump_us="
              << nanosecondsToMicroseconds(diagnostics.pendingDebugMapJumpNanoseconds)
              << " debug_console_begin_us="
              << nanosecondsToMicroseconds(diagnostics.debugConsoleBeginNanoseconds)
              << " input_us=" << nanosecondsToMicroseconds(diagnostics.inputNanoseconds)
              << " active_screen_us=" << nanosecondsToMicroseconds(diagnostics.activeScreenNanoseconds)
              << " pending_state_us=" << nanosecondsToMicroseconds(diagnostics.pendingStateNanoseconds)
              << " gameplay_update_us=" << nanosecondsToMicroseconds(diagnostics.gameplayUpdateNanoseconds)
              << " world_update_us=" << nanosecondsToMicroseconds(diagnostics.worldUpdateNanoseconds)
              << " render_world_us=" << nanosecondsToMicroseconds(diagnostics.renderWorldNanoseconds)
              << " render_gameplay_ui_us="
              << nanosecondsToMicroseconds(diagnostics.renderGameplayUiNanoseconds)
              << " audio_us=" << nanosecondsToMicroseconds(diagnostics.audioNanoseconds)
              << " post_world_us=" << nanosecondsToMicroseconds(diagnostics.postWorldNanoseconds)
              << " debug_console_render_us="
              << nanosecondsToMicroseconds(diagnostics.debugConsoleRenderNanoseconds)
              << " performance_trace_log_us="
              << nanosecondsToMicroseconds(diagnostics.performanceTraceLogNanoseconds)
              << '\n';

    const GameplayUpdateFramePerformanceDiagnostics &gameplayUpdate =
        m_gameSession.lastGameplayUpdateFramePerformanceDiagnostics();

    if (gameplayUpdate.collected && gameplayUpdate.totalNanoseconds != 0)
    {
        const uint64_t gameplayUpdateMeasuredNanoseconds =
            gameplayUpdate.sharedFrameStateNanoseconds
            + gameplayUpdate.worldInteractionStateNanoseconds
            + gameplayUpdate.activeMemberSyncNanoseconds
            + gameplayUpdate.sharedInputNanoseconds
            + gameplayUpdate.worldMovementNanoseconds
            + gameplayUpdate.actorAiNanoseconds
            + gameplayUpdate.combatEventsNanoseconds
            + gameplayUpdate.interactionFrameNanoseconds
            + gameplayUpdate.projectileAndCooldownNanoseconds
            + gameplayUpdate.performanceTraceLogNanoseconds;
        const uint64_t gameplayUpdateUntrackedNanoseconds =
            gameplayUpdate.totalNanoseconds > gameplayUpdateMeasuredNanoseconds
                ? gameplayUpdate.totalNanoseconds - gameplayUpdateMeasuredNanoseconds
                : 0;

        std::cout << "[GameplayUpdateHitchDetail]"
                  << " total_us=" << nanosecondsToMicroseconds(gameplayUpdate.totalNanoseconds)
                  << " untracked_us=" << nanosecondsToMicroseconds(gameplayUpdateUntrackedNanoseconds)
                  << " shared_frame_state_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.sharedFrameStateNanoseconds)
                  << " world_interaction_state_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.worldInteractionStateNanoseconds)
                  << " active_member_sync_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.activeMemberSyncNanoseconds)
                  << " shared_input_us=" << nanosecondsToMicroseconds(gameplayUpdate.sharedInputNanoseconds)
                  << " world_movement_us=" << nanosecondsToMicroseconds(gameplayUpdate.worldMovementNanoseconds)
                  << " actor_ai_us=" << nanosecondsToMicroseconds(gameplayUpdate.actorAiNanoseconds)
                  << " combat_events_us=" << nanosecondsToMicroseconds(gameplayUpdate.combatEventsNanoseconds)
                  << " interaction_frame_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.interactionFrameNanoseconds)
                  << " projectile_cooldown_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.projectileAndCooldownNanoseconds)
                  << " performance_trace_log_us="
                  << nanosecondsToMicroseconds(gameplayUpdate.performanceTraceLogNanoseconds)
                  << '\n';
    }

    const GameplayWorldMovementFrameDiagnostics &movement = gameplayUpdate.worldMovement;

    if (movement.collected)
    {
        const uint64_t controllerUntrackedNanoseconds =
            movement.controllerNanoseconds > movement.sceneAdvanceNanoseconds
                ? movement.controllerNanoseconds - movement.sceneAdvanceNanoseconds
                : 0;
        const uint64_t sceneMeasuredNanoseconds =
            movement.actorColliderBuildNanoseconds
            + movement.partyUpdateNanoseconds
            + movement.timerNanoseconds
            + movement.partyEventApplyNanoseconds
            + movement.pressurePlateNanoseconds
            + movement.boundaryTransitionNanoseconds
            + movement.actorQueueAndContactsNanoseconds;
        const uint64_t sceneUntrackedNanoseconds =
            movement.sceneAdvanceNanoseconds > sceneMeasuredNanoseconds
                ? movement.sceneAdvanceNanoseconds - sceneMeasuredNanoseconds
                : 0;
        const uint64_t partyMeasuredNanoseconds =
            movement.movementDriverNanoseconds
            + movement.partyRecoveryNanoseconds
            + movement.partyTimedStateNanoseconds
            + movement.partySpellStateNanoseconds
            + movement.partyEffectsNanoseconds;
        const uint64_t partyUntrackedNanoseconds =
            movement.partyUpdateNanoseconds > partyMeasuredNanoseconds
                ? movement.partyUpdateNanoseconds - partyMeasuredNanoseconds
                : 0;
        const uint64_t movementMeasuredNanoseconds =
            movement.movementInputNanoseconds
            + movement.movementCollisionNanoseconds
            + movement.movementTraceNanoseconds
            + movement.movementContactsNanoseconds
            + movement.movementConsequencesNanoseconds;
        const uint64_t movementUntrackedNanoseconds =
            movement.movementDriverNanoseconds > movementMeasuredNanoseconds
                ? movement.movementDriverNanoseconds - movementMeasuredNanoseconds
                : 0;
        const uint64_t timerMeasuredNanoseconds =
            movement.timerEventExecutionNanoseconds + movement.timerEventApplyNanoseconds;
        const uint64_t timerUntrackedNanoseconds =
            movement.timerNanoseconds > timerMeasuredNanoseconds
                ? movement.timerNanoseconds - timerMeasuredNanoseconds
                : 0;

        std::cout << "[OutdoorMovementHitchDetail]"
                  << " total_us=" << nanosecondsToMicroseconds(movement.totalNanoseconds)
                  << " controller_us=" << nanosecondsToMicroseconds(movement.controllerNanoseconds)
                  << " controller_untracked_us="
                  << nanosecondsToMicroseconds(controllerUntrackedNanoseconds)
                  << " scene_advance_us=" << nanosecondsToMicroseconds(movement.sceneAdvanceNanoseconds)
                  << " scene_untracked_us=" << nanosecondsToMicroseconds(sceneUntrackedNanoseconds)
                  << " actor_collider_build_us="
                  << nanosecondsToMicroseconds(movement.actorColliderBuildNanoseconds)
                  << " party_update_us=" << nanosecondsToMicroseconds(movement.partyUpdateNanoseconds)
                  << " party_untracked_us=" << nanosecondsToMicroseconds(partyUntrackedNanoseconds)
                  << " movement_driver_us=" << nanosecondsToMicroseconds(movement.movementDriverNanoseconds)
                  << " movement_untracked_us=" << nanosecondsToMicroseconds(movementUntrackedNanoseconds)
                  << " movement_input_us=" << nanosecondsToMicroseconds(movement.movementInputNanoseconds)
                  << " movement_collision_us="
                  << nanosecondsToMicroseconds(movement.movementCollisionNanoseconds)
                  << " movement_trace_us=" << nanosecondsToMicroseconds(movement.movementTraceNanoseconds)
                  << " movement_contacts_us=" << nanosecondsToMicroseconds(movement.movementContactsNanoseconds)
                  << " movement_consequences_us="
                  << nanosecondsToMicroseconds(movement.movementConsequencesNanoseconds)
                  << " party_recovery_us=" << nanosecondsToMicroseconds(movement.partyRecoveryNanoseconds)
                  << " party_timed_state_us="
                  << nanosecondsToMicroseconds(movement.partyTimedStateNanoseconds)
                  << " party_spell_state_us="
                  << nanosecondsToMicroseconds(movement.partySpellStateNanoseconds)
                  << " party_effects_us=" << nanosecondsToMicroseconds(movement.partyEffectsNanoseconds)
                  << " timer_us=" << nanosecondsToMicroseconds(movement.timerNanoseconds)
                  << " timer_untracked_us=" << nanosecondsToMicroseconds(timerUntrackedNanoseconds)
                  << " timer_event_execution_us="
                  << nanosecondsToMicroseconds(movement.timerEventExecutionNanoseconds)
                  << " timer_event_apply_us="
                  << nanosecondsToMicroseconds(movement.timerEventApplyNanoseconds)
                  << " party_event_apply_us="
                  << nanosecondsToMicroseconds(movement.partyEventApplyNanoseconds)
                  << " pressure_plate_us=" << nanosecondsToMicroseconds(movement.pressurePlateNanoseconds)
                  << " boundary_transition_us="
                  << nanosecondsToMicroseconds(movement.boundaryTransitionNanoseconds)
                  << " actor_queue_contacts_us="
                  << nanosecondsToMicroseconds(movement.actorQueueAndContactsNanoseconds)
                  << " movement_steps=" << movement.movementStepCount
                  << " timer_events_fired=" << movement.timerEventsFired
                  << " timer_event_ids=";

        if (movement.storedTimerEventIdCount == 0)
        {
            std::cout << "none";
        }
        else
        {
            for (size_t eventIndex = 0; eventIndex < movement.storedTimerEventIdCount; ++eventIndex)
            {
                if (eventIndex != 0)
                {
                    std::cout << ',';
                }

                std::cout << movement.timerEventIds[eventIndex];
            }
        }

        std::cout << '\n';
    }

    const GameplayUiFramePerformanceDiagnostics &gameplayUi =
        m_gameSession.lastGameplayUiFramePerformanceDiagnostics();
    const GameplayUiOverlayFramePerformanceDiagnostics &overlays = gameplayUi.overlays;

    if (gameplayUi.collected && gameplayUi.totalNanoseconds != 0)
    {
        const uint64_t gameplayUiMeasuredNanoseconds =
            gameplayUi.worldUiRenderStateNanoseconds
            + gameplayUi.standardUiNanoseconds
            + gameplayUi.pendingSpellOverlayNanoseconds;
        const uint64_t gameplayUiUntrackedNanoseconds =
            gameplayUi.totalNanoseconds > gameplayUiMeasuredNanoseconds
                ? gameplayUi.totalNanoseconds - gameplayUiMeasuredNanoseconds
                : 0;
        const uint64_t overlayMeasuredNanoseconds =
            overlays.beginInspectableFrameNanoseconds
            + overlays.pendingDialogNanoseconds
            + overlays.screenFxNanoseconds
            + overlays.chestBelowNanoseconds
            + overlays.inventoryBelowNanoseconds
            + overlays.dialogueBelowNanoseconds
            + overlays.characterBelowNanoseconds
            + overlays.hudArtNanoseconds
            + overlays.hudNanoseconds
            + overlays.chestAboveNanoseconds
            + overlays.inventoryAboveNanoseconds
            + overlays.characterAboveNanoseconds
            + overlays.dialogueAboveNanoseconds
            + overlays.restNanoseconds
            + overlays.menuNanoseconds
            + overlays.controlsNanoseconds
            + overlays.keyboardNanoseconds
            + overlays.videoOptionsNanoseconds
            + overlays.saveGameNanoseconds
            + overlays.loadGameNanoseconds
            + overlays.journalNanoseconds
            + overlays.quickReferenceNanoseconds
            + overlays.spellbookNanoseconds
            + overlays.heldItemNanoseconds
            + overlays.itemInspectNanoseconds
            + overlays.mouseLookNanoseconds
            + overlays.deferredInventoryNanoseconds
            + overlays.utilitySpellNanoseconds
            + overlays.characterInspectNanoseconds
            + overlays.buffInspectNanoseconds
            + overlays.characterDetailNanoseconds
            + overlays.actorInspectNanoseconds
            + overlays.spellInspectNanoseconds
            + overlays.readableScrollNanoseconds;
        const uint64_t overlayUntrackedNanoseconds =
            overlays.totalNanoseconds > overlayMeasuredNanoseconds
                ? overlays.totalNanoseconds - overlayMeasuredNanoseconds
                : 0;

        std::cout << "[GameplayUiHitchDetail]"
                  << " total_us=" << nanosecondsToMicroseconds(gameplayUi.totalNanoseconds)
                  << " untracked_us=" << nanosecondsToMicroseconds(gameplayUiUntrackedNanoseconds)
                  << " world_ui_state_us="
                  << nanosecondsToMicroseconds(gameplayUi.worldUiRenderStateNanoseconds)
                  << " standard_ui_us=" << nanosecondsToMicroseconds(gameplayUi.standardUiNanoseconds)
                  << " pending_spell_overlay_us="
                  << nanosecondsToMicroseconds(gameplayUi.pendingSpellOverlayNanoseconds)
                  << " overlays_total_us=" << nanosecondsToMicroseconds(overlays.totalNanoseconds)
                  << " overlays_untracked_us=" << nanosecondsToMicroseconds(overlayUntrackedNanoseconds)
                  << " inspect_frame_us="
                  << nanosecondsToMicroseconds(overlays.beginInspectableFrameNanoseconds)
                  << " pending_dialog_us=" << nanosecondsToMicroseconds(overlays.pendingDialogNanoseconds)
                  << " screen_fx_us=" << nanosecondsToMicroseconds(overlays.screenFxNanoseconds)
                  << " chest_below_us=" << nanosecondsToMicroseconds(overlays.chestBelowNanoseconds)
                  << " inventory_below_us=" << nanosecondsToMicroseconds(overlays.inventoryBelowNanoseconds)
                  << " dialogue_below_us=" << nanosecondsToMicroseconds(overlays.dialogueBelowNanoseconds)
                  << " character_below_us=" << nanosecondsToMicroseconds(overlays.characterBelowNanoseconds)
                  << " hud_art_us=" << nanosecondsToMicroseconds(overlays.hudArtNanoseconds)
                  << " hud_us=" << nanosecondsToMicroseconds(overlays.hudNanoseconds)
                  << " chest_above_us=" << nanosecondsToMicroseconds(overlays.chestAboveNanoseconds)
                  << " inventory_above_us=" << nanosecondsToMicroseconds(overlays.inventoryAboveNanoseconds)
                  << " character_above_us=" << nanosecondsToMicroseconds(overlays.characterAboveNanoseconds)
                  << " dialogue_above_us=" << nanosecondsToMicroseconds(overlays.dialogueAboveNanoseconds)
                  << " rest_us=" << nanosecondsToMicroseconds(overlays.restNanoseconds)
                  << " menu_us=" << nanosecondsToMicroseconds(overlays.menuNanoseconds)
                  << " controls_us=" << nanosecondsToMicroseconds(overlays.controlsNanoseconds)
                  << " keyboard_us=" << nanosecondsToMicroseconds(overlays.keyboardNanoseconds)
                  << " video_options_us=" << nanosecondsToMicroseconds(overlays.videoOptionsNanoseconds)
                  << " save_game_us=" << nanosecondsToMicroseconds(overlays.saveGameNanoseconds)
                  << " load_game_us=" << nanosecondsToMicroseconds(overlays.loadGameNanoseconds)
                  << " journal_us=" << nanosecondsToMicroseconds(overlays.journalNanoseconds)
                  << " quick_reference_us=" << nanosecondsToMicroseconds(overlays.quickReferenceNanoseconds)
                  << " spellbook_us=" << nanosecondsToMicroseconds(overlays.spellbookNanoseconds)
                  << " held_item_us=" << nanosecondsToMicroseconds(overlays.heldItemNanoseconds)
                  << " item_inspect_us=" << nanosecondsToMicroseconds(overlays.itemInspectNanoseconds)
                  << " mouse_look_us=" << nanosecondsToMicroseconds(overlays.mouseLookNanoseconds)
                  << " deferred_inventory_us="
                  << nanosecondsToMicroseconds(overlays.deferredInventoryNanoseconds)
                  << " utility_spell_us=" << nanosecondsToMicroseconds(overlays.utilitySpellNanoseconds)
                  << " character_inspect_us="
                  << nanosecondsToMicroseconds(overlays.characterInspectNanoseconds)
                  << " buff_inspect_us=" << nanosecondsToMicroseconds(overlays.buffInspectNanoseconds)
                  << " character_detail_us="
                  << nanosecondsToMicroseconds(overlays.characterDetailNanoseconds)
                  << " actor_inspect_us=" << nanosecondsToMicroseconds(overlays.actorInspectNanoseconds)
                  << " spell_inspect_us=" << nanosecondsToMicroseconds(overlays.spellInspectNanoseconds)
                  << " readable_scroll_us=" << nanosecondsToMicroseconds(overlays.readableScrollNanoseconds)
                  << '\n';
    }

    const GameplayUiRuntime &uiRuntime = m_gameSession.gameplayUiRuntime();

    for (const GameplayUiAssetLoadPerformanceEvent &event : uiRuntime.performanceAssetLoadEvents())
    {
        std::cout << "[UiAssetLoadPerf]"
                  << " kind=" << gameplayUiAssetLoadKindName(event.kind)
                  << " name=\"" << event.name << "\""
                  << " load_us=" << nanosecondsToMicroseconds(event.loadNanoseconds)
                  << " result=" << (event.success ? "loaded" : "failed")
                  << " size=" << event.width << 'x' << event.height;

        if (event.hasColor)
        {
            std::cout << " color_abgr=" << event.colorAbgr;
        }

        std::cout << '\n';
    }

    if (uiRuntime.performanceAssetLoadEventOverflowCount() != 0)
    {
        std::cout << "[UiAssetLoadPerf] overflow="
                  << uiRuntime.performanceAssetLoadEventOverflowCount()
                  << '\n';
    }
}

void GameApplication::pumpLoadingOverlayAnimation()
{
    // A completed load's overlay stays for the frame being drawn now; that frame submits it.
    if (!m_loadingOverlayActive || m_loadingOverlayReadyToDismiss || m_loadingOverlayPumpHeld)
    {
        return;
    }

    const uint64_t now = SDL_GetTicks();

    if (m_loadingOverlayNextAnimationFrameTick != 0 && now < m_loadingOverlayNextAnimationFrameTick)
    {
        return;
    }

    const uint64_t frameMilliseconds =
        m_loadingOverlayPresentation == LoadingOverlayScreen::Presentation::DungeonTransition
            ? DungeonTransitionOverlayFrameMilliseconds
            : LoadingBarFrameMilliseconds;
    renderLoadingOverlayFrame();
    m_loadingOverlayNextAnimationFrameTick = SDL_GetTicks() + frameMilliseconds;
}

void GameApplication::prepareGameplayRendering()
{
    if (m_pMapSceneRuntime == nullptr || !Engine::BgfxContext::isBgfxInitialized()
        || bgfx::getRendererType() == bgfx::RendererType::Noop)
    {
        return;
    }
    const uint64_t beginTick = SDL_GetTicksNS();
    struct Resources
    {
        CinematicGrading &grading;
        GameSession &session;
        const GameplayInputFrame *pPreviousInput;
        bool &pumpHeld;
        bgfx::FrameBufferHandle target = BGFX_INVALID_HANDLE;
        bgfx::TextureHandle readback = BGFX_INVALID_HANDLE;

        ~Resources()
        {
            pumpHeld = false;
            session.bindCurrentGameplayInputFrame(pPreviousInput);
            grading.resetViews();
            for (uint16_t view : {uint16_t(0), uint16_t(1), uint16_t(2)})
            {
                bgfx::setViewFrameBuffer(view, BGFX_INVALID_HANDLE);
            }
            if (bgfx::isValid(readback))
            {
                bgfx::destroy(readback);
            }
            if (bgfx::isValid(target))
            {
                bgfx::destroy(target);
            }
        }
    } resources{m_cinematicGrading, m_gameSession, m_gameSession.currentGameplayInputFrame(),
        m_loadingOverlayPumpHeld};
    const int width = std::max(1, m_lastFrameWidth);
    const int height = std::max(1, m_lastFrameHeight);
    const bgfx::TextureFormat::Enum format = bgraTextureUploadFormat();
    const bgfx::FrameBufferHandle target = bgfx::createFrameBuffer(uint16_t(width), uint16_t(height), format);
    resources.target = target;
    if (!bgfx::isValid(target))
    {
        throw std::runtime_error("Unable to allocate loading render target");
    }
    const GameplayInputFrame idleInput = {};
    m_gameSession.bindCurrentGameplayInputFrame(&idleInput);
    // The map's actor models (MapAssetLoader's model descriptors) load here, under the loading screen, and the passes
    // below upload them; otherwise the first gameplay frame would load and upload them.
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    if (pWorldRuntime != nullptr && !activeWorldFxSystem().actorModelsConfigured()
        && !syncActorModels(*pWorldRuntime, 0.0f, 0.0f))
    {
        return;
    }
    // Run presentation only. Input, game time, events and indoor mechanisms remain stopped.
    // A second submission exercises resources discovered by the first real HUD/world render.
    for (int pass = 0; pass < 2; ++pass)
    {
        m_loadingOverlayPumpHeld = true;
        m_cinematicGrading.resetViews();
        m_cinematicGrading.setTimeStopScreen({});
        const bool grading = m_cinematicGrading.begin(
            width, height, m_settings.cinematicGrading, m_settings.cinematicStrength,
            m_settings.ambientOcclusion, m_settings.ambientOcclusionStrength, m_settings.sharpening,
            m_settings.antialiasing, m_settings.bloom, m_settings.bloomStrength,
            m_settings.surfaceMaterials && m_settings.surfaceReflections, m_settings.softParticles);
        if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
        {
            m_outdoorGameView.render(width, height, idleInput, 0.0f, true);
        }
        else
        {
            m_indoorGameView.render(width, height, idleInput, 0.0f, true);
        }
        if (!grading)
        {
            bgfx::setViewFrameBuffer(0, target);
            bgfx::setViewFrameBuffer(1, target);
        }
        m_cinematicGrading.submit(target);
        m_gameSession.renderGameplayUi(width, height);
        bgfx::setViewFrameBuffer(2, target);
        renderLoadingOverlayFrame();
        m_loadingOverlayPumpHeld = false;
    }
    const uint64_t requiredCaps = BGFX_CAPS_TEXTURE_BLIT | BGFX_CAPS_TEXTURE_READ_BACK;
    if ((bgfx::getCaps()->supported & requiredCaps) == requiredCaps)
    {
        const bgfx::TextureHandle readback = bgfx::createTexture2D(1, 1, false, 1, format,
            BGFX_TEXTURE_BLIT_DST | BGFX_TEXTURE_READ_BACK);
        resources.readback = readback;
        if (!bgfx::isValid(readback))
        {
            throw std::runtime_error("Unable to allocate loading completion readback");
        }
        std::array<uint8_t, 4> pixel = {};
        bgfx::blit(LoadingReadbackView, readback, 0, 0, bgfx::getTexture(target), 0, 0, 1, 1);
        const uint32_t readyFrame = bgfx::readTexture(readback, pixel.data());
        while (int32_t(renderLoadingOverlayFrame() - readyFrame) < 0)
        {
            // Keep presenting the overlay until the warm render's GPU readback has completed.
        }
    }
    if (mapLoadTimingEnabled())
    {
        const SpriteAtlasCache::Statistics atlas = m_spriteAtlasCache.statistics();
        std::cout << "[LoadingReadiness] warm_ms=" << double(SDL_GetTicksNS() - beginTick) / 1000000.0
                  << " gpu_readback=" << ((bgfx::getCaps()->supported & requiredCaps) == requiredCaps)
                  << " atlas_uploaded_pages=" << atlas.uploadedPages
                  << " atlas_resident_pages=" << atlas.residentPages
                  << " atlas_resident_bytes=" << atlas.residentBytes
                  << " atlas_peak_preparation_bytes=" << atlas.peakPreparationBytes
                  << " native_uploaded_textures=" << m_nativeSpriteCache.uploadedTextures()
                  << " native_resident_bytes=" << m_nativeSpriteCache.residentBytes()
                  << " atlas_peak_preparation_jobs=" << atlas.peakPreparationJobs << '\n';
    }
}

void GameApplication::completeLoadingOverlay()
{
    if (!m_loadingOverlayActive)
    {
        return;
    }

    prepareGameplayRendering();
    m_expectedLoadSeconds = m_loadingProgress.elapsedSeconds(loadingClockSeconds());
    m_loadingProgress.complete();
    renderLoadingOverlayFrame();
    // The warm render waited for its GPU readback, so bgfx has consumed and freed the uploads: return the load's
    // freed heap to the system now rather than keeping it for the rest of the session.
    releaseUnusedHeapPages();
    // The caller may still be finishing the old world's or menu's frame. Keep it
    // covered until the next application frame can draw the complete new scene.
    m_loadingOverlayReadyToDismiss = true;
}

void GameApplication::cancelLoadingOverlay()
{
    m_loadingOverlayActive = false;
    m_loadingOverlayReadyToDismiss = false;
    m_loadingOverlayBackgroundTextureName.clear();
    m_loadingOverlayPresentation = LoadingOverlayScreen::Presentation::Fullscreen;
    m_loadingProgress = {};
    m_loadingOverlayNextAnimationFrameTick = 0;
    m_pLoadingOverlayScreen.reset();
}

bool GameApplication::applyCurrentSessionToRuntime(bool initializeView)
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return true;
    }

    if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
    {
        // None when the map's saved state was reset (judgeSavedMapStateOnEntry): the party stays at the
        // map's start point, facing as it says.
        if (m_gameSession.outdoorPartyState())
        {
            m_pOutdoorPartyRuntime->restoreSnapshot(*m_gameSession.outdoorPartyState());

            if (initializeView)
            {
                m_outdoorGameView.setCameraAngles(
                    m_gameSession.cameraYawRadians(), m_gameSession.cameraPitchRadians());
            }
        }

        applyCurrentSettingsToActiveRuntime();
    }
    else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor && initializeView && m_gameSession.cameraAnglesValid())
    {
        m_indoorRenderer.setCameraAngles(m_gameSession.cameraYawRadians(), m_gameSession.cameraPitchRadians());
    }

    synchronizeSessionFromRuntime();
    return true;
}

void GameApplication::captureCurrentSceneState()
{
    if (IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime())
    {
        pWorld->drainModEvents();
    }
    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->stampLastVisitTime();
    }
    else if (m_pOutdoorWorldRuntime != nullptr)
    {
        m_pOutdoorWorldRuntime->stampLastVisitTime();
    }

    synchronizeSessionFromRuntime();
}

void GameApplication::restoreSavedOutdoorWorldStateForSelectedMap()
{
    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();

    if (!selectedMap || m_pOutdoorWorldRuntime == nullptr || !selectedMap->outdoorMapData)
    {
        return;
    }

    std::unordered_map<std::string, OutdoorWorldRuntime::Snapshot>::const_iterator stateIt =
        m_gameSession.outdoorWorldStates().find(selectedMap->map.canonicalId);

    if (stateIt == m_gameSession.outdoorWorldStates().end())
    {
        stateIt = m_gameSession.outdoorWorldStates().find(selectedMap->map.fileName);
    }

    if (stateIt == m_gameSession.outdoorWorldStates().end())
    {
        return;
    }

    m_pOutdoorWorldRuntime->restoreSnapshot(stateIt->second);
}

void GameApplication::shutdownRenderer()
{
    m_cinematicGrading.shutdown();
    m_actorModelPreview.shutdown();
    m_actorTalkPortrait.shutdown();
    m_firstPersonViewModel.shutdown();
    m_dragonViewModel.shutdown();
    m_gameAudioSystem.stopAllPlayback();
    m_mainMenuChildScreensPrepared = false;
    m_outdoorGameView.shutdown();
    m_indoorGameView.shutdown();
    m_indoorRenderer.shutdown();
    m_gameplayController.clearRuntime();
    m_pMapSceneRuntime.reset();
    m_pOutdoorPartyRuntime.reset();
    m_pOutdoorWorldRuntime.reset();

    if (Engine::BgfxContext::isBgfxInitialized())
    {
        // bgfx defers freeing destroyed handles until the next frame. Map transitions reconstruct the renderer
        // immediately, so advance the resource lifecycle before the next map starts allocating handles.
        m_gameSession.gameplayUiRuntime().flushHudDrawList();
        drawLoadingOverlay();
        bgfx::frame();
    }
}

void GameApplication::updateQuickSaveInput()
{
    const GameplayInputFrame &inputFrame = m_gameInputSystem.frame();

    if (inputFrame.action(KeyboardAction::QuickSave).pressed)
    {
        m_pendingQuickSave = true;
    }

    if (inputFrame.action(KeyboardAction::QuickLoad).pressed)
    {
        m_pendingQuickLoad = true;
    }
}

// The pad shakes when the party takes a blow: harder the bigger the share of the party's health it took.
void GameApplication::updateGamepadRumble()
{
    const Party *pParty = m_settings.gamepad.rumble && m_gameInputSystem.gamepadConnected()
        ? m_gameSession.gameplayScreenRuntime().partyReadOnly()
        : nullptr;

    if (pParty == nullptr)
    {
        m_rumbleLastFelt = -1;
        return;
    }

    // The damage the party felt as blows (Party::feltDamageTotal): not the health's fall, which a worn item's reserved
    // health, a poison tick or a regeneration below zero also cause. Only a rise shakes the pad, so a load or a new
    // party (a smaller count) only sets the baseline again.
    const int64_t felt = int64_t(pParty->feltDamageTotal());

    if (m_rumbleLastFelt >= 0 && felt > m_rumbleLastFelt)
    {
        int maxHealth = 0;

        for (const Character &member : pParty->members())
        {
            maxHealth += std::max(0, member.maxHealth);
        }

        const float share =
            maxHealth > 0 ? static_cast<float>(felt - m_rumbleLastFelt) / static_cast<float>(maxHealth) : 0.0f;
        const float strength = std::clamp(0.3f + share * 4.0f, 0.3f, 1.0f);
        m_gameInputSystem.rumbleGamepad(strength, strength * 0.7f, 180);
    }

    m_rumbleLastFelt = felt;
}

void GameApplication::updateDoubleSpeedInput()
{
    if (m_gameSession.gameplayScreenRuntime().currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return;
    }

    const GameplayInputFrame &inputFrame = m_gameInputSystem.frame();
    const bool togglePressed = inputFrame.action(KeyboardAction::DoubleSpeed).pressed;
    const bool cyclePressed = inputFrame.action(KeyboardAction::CycleSpeed).pressed;

    if (!togglePressed && !cyclePressed)
    {
        return;
    }

    // Every player of a co-op session shares one clock.
    if (m_gameSession.coopSession())
    {
        m_fastMode = false;
        m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
            Engine::tr("Fast mode is not available in a co-op game."));
        return;
    }

    if (cyclePressed)
    {
        // Steps up from the speed in use (1x while fast mode is off). The step reached becomes the fast mode speed, so
        // the toggle key and the settings slider go on with it.
        const float speed = nextFastModeSpeed(m_fastMode ? m_settings.fastModeSpeed : 1.0f);
        m_fastMode = speed > 1.0f;

        if (m_fastMode && speed != m_settings.fastModeSpeed)
        {
            m_settings.fastModeSpeed = speed;
            std::string error;

            if (!saveSettings(m_settings, error))
            {
                std::cerr << "GameApplication: failed to write settings.ini: " << error << '\n';
            }
        }
    }
    else
    {
        m_fastMode = !m_fastMode;
    }

    const std::string status = m_fastMode
        ? Engine::tr("Fast mode ({speed}x)", {{"speed", fastModeSpeedValue(m_settings.fastModeSpeed)}})
        : Engine::tr("Normal mode (1x)");
    // The status line counts game time, which now runs faster: the message stays its two seconds of real time.
    constexpr float StatusSeconds = 2.0f;
    m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
        status, StatusSeconds * (m_fastMode ? m_settings.fastModeSpeed : 1.0f));
}

bool GameApplication::presentWorldFrame(
    IGameplayWorldRuntime &worldRuntime,
    float worldDeltaSeconds,
    float frameDeltaSeconds)
{
    WorldFxSystem &worldFx = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        ? m_outdoorGameView.worldFxSystem() : m_indoorRenderer.worldFxSystem();
    std::string satchelError;
    if (!worldFx.configureCorpseSatchels(*m_pAssetFileSystem, satchelError))
    {
        std::cerr << "Loot satchel load failed: " << satchelError << '\n';
        requestApplicationQuit();
        return false;
    }
    worldFx.setCorpseSatchels(!m_settings.keepCorpses);
    // Before the models: a corpse whose body is gone has no actor model to update.
    worldFx.syncCorpseSatchels(worldRuntime, worldDeltaSeconds);
    worldFx.syncShieldDomes(worldRuntime, worldDeltaSeconds);
    worldFx.syncBeams(worldRuntime, worldDeltaSeconds);
    worldFx.syncWardLinks(worldRuntime);
    worldFx.syncScriptedActorEffects(worldRuntime, worldDeltaSeconds);
    if (EventRuntimeState *pEvents = worldRuntime.eventRuntimeState())
    {
        advanceDecorationAims(*pEvents, worldDeltaSeconds);
        advanceDecorationClips(*pEvents, worldDeltaSeconds);
        advanceActorPresentations(*pEvents, worldDeltaSeconds);
    }
    updateMusicArea(worldRuntime.partyX(), worldRuntime.partyY());

    // The world's battle music (world.yml music battleTrack; MM9) under the yellow alert, MM9's "monsters nearby".
    if (const WorldMusicDefinition &music = m_activeWorldManifest.music; music.battleTrack > 0)
    {
        m_gameAudioSystem.setBattleMusic(
            music.battleTrack, partyHasYellowAlert(worldRuntime), music.battleFadeSeconds);
    }

    syncActorSounds(worldRuntime);
    if (!syncActorModels(worldRuntime, worldDeltaSeconds, frameDeltaSeconds))
    {
        return false;
    }
    syncCoopPlayerBodies(worldFx, frameDeltaSeconds);
    m_gameSession.gameplayFxService().consumePendingWorldFxRequests(
        worldRuntime.eventRuntimeState(),
        worldFx,
        *m_pAssetFileSystem);
    // A co-op host notes the frame's sounds for its guests before playing them empties the lists.
    m_pCoopSession->collectFrameSounds();
    m_gameSession.consumePendingGameplayAudioRequests();
    m_worldAmbientSounds.update(
        m_gameAudioSystem,
        worldRuntime.ambientSounds(),
        {worldRuntime.partyX(), worldRuntime.partyY(), worldRuntime.partyFootZ() + AmbientSoundListenerHeight},
        worldRuntime.gameMinutes(),
        worldDeltaSeconds,
        worldRuntime.eventRuntimeState(),
        WorldAmbientSoundRules{m_activeWorldManifest.ambientSounds.dayStartHour,
            m_activeWorldManifest.ambientSounds.dayEndHour, m_activeWorldManifest.ambientSounds.pan});
    return true;
}

void GameApplication::advanceWorldBehindScreens(
    int width,
    int height,
    float deltaSeconds,
    HiddenWorldFrame frame)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    const IScreen *pActiveScreen = m_screenManager.activeScreen();

    if (!m_gameSession.coopSession() || pWorldRuntime == nullptr || m_pMapSceneRuntime == nullptr
        || deltaSeconds <= 0.0f || (pActiveScreen != nullptr && pActiveScreen->holdsCoopWorld()))
    {
        return;
    }

    // A long frame is taken in short steps, as a drawn frame's movement clamps its own; what exceeds a few of them is
    // dropped rather than caught up, so that a stall does not become a burst.
    constexpr float MaxStepSeconds = 0.05f;
    constexpr int MaxSteps = 4;
    float remainingSeconds = std::min(deltaSeconds, MaxStepSeconds * MaxSteps);
    GameplayInputFrame nothingHeld;
    nothingHeld.screenWidth = width;
    nothingHeld.screenHeight = height;
    nothingHeld.localInputHeld = true;
    m_gameSession.setGameSpeed(1.0f);

    while (remainingSeconds > 0.0f)
    {
        const float stepSeconds = std::min(remainingSeconds, MaxStepSeconds);
        m_gameSession.updateGameplay(nothingHeld, stepSeconds, false);
        pWorldRuntime->updateWorld(stepSeconds);

        if (m_pMapSceneRuntime->kind() == SceneKind::Indoor && frame != HiddenWorldFrame::DrawnBehindScreen)
        {
            m_indoorRenderer.advanceWorldSimulation(
                m_gameSession, stepSeconds, frame != HiddenWorldFrame::NotPresented);
        }

        remainingSeconds -= stepSeconds;
    }

    m_gameSession.bindCurrentGameplayInputFrame(&m_gameInputSystem.frame());
}

void GameApplication::advanceUndrawnFrame(float deltaSeconds)
{
    updateCoopSession(deltaSeconds);
    advanceWorldBehindScreens(m_lastFrameWidth, m_lastFrameHeight, deltaSeconds, HiddenWorldFrame::NotPresented);
}

void GameApplication::updateCoopSession(float realDeltaSeconds)
{
    m_pCoopSession->update(realDeltaSeconds);

    // The other players on the map, for the spells cast on them (a handful at most).
    std::vector<CoopAidPlayer> aidPlayers;

    for (const CoopSession::OtherPlayer &player : m_pCoopSession->otherPlayers())
    {
        if (!player.loadingMap && !player.away)
        {
            CoopAidPlayer aid{player.id, player.body.x, player.body.y, player.body.footZ, {}, player.down};
            // In the party's own order, by which a spell names its target: the member that stands for the player
            // is shown first and may be any of them.
            const size_t avatar = std::min<size_t>(player.avatarMember, player.mates.size());

            for (size_t index = 0; index <= player.mates.size(); ++index)
            {
                if (index == avatar)
                {
                    aid.members.push_back({player.health, player.maxHealth, player.condition});
                    continue;
                }

                const CoopSession::OtherPlayer::Mate &mate = player.mates[index < avatar ? index : index - 1];
                aid.members.push_back({mate.health, mate.maxHealth, mate.condition});
            }

            aidPlayers.push_back(std::move(aid));
        }
    }

    m_gameSession.setCoopAidPlayers(std::move(aidPlayers));
    updateCoopPrompts(realDeltaSeconds);
}

void GameApplication::syncCoopPlayerBodies(WorldFxSystem &worldFx, float deltaSeconds)
{
    const std::vector<CoopSession::OtherPlayer> &players = m_pCoopSession->otherPlayers();

    if (players.empty() && m_pCoopSession->pings().empty() && m_gameSession.coopPlayerLabels().empty()
        && m_gameSession.coopHudPlayers().empty() && m_gameSession.coopHudPings().empty())
    {
        return;
    }

    std::vector<WorldFxSystem::PlayerBody> bodies;

    for (const CoopSession::OtherPlayer &player : players)
    {
        if (player.loadingMap)
        {
            continue;
        }

        WorldFxSystem::PlayerBody body;
        body.key = player.id;
        // The body of these looks, found once and kept while the player looks so.
        auto choice = std::find_if(m_coopBodyChoices.begin(), m_coopBodyChoices.end(),
            [&player](const CoopBodyChoice &known) { return known.player == player.id; });

        if (choice == m_coopBodyChoices.end())
        {
            m_coopBodyChoices.push_back(CoopBodyChoice{});
            choice = std::prev(m_coopBodyChoices.end());
            choice->player = player.id;
            choice->raceId = ~uint32_t(player.raceId);
        }

        if (choice->raceId != uint32_t(player.raceId) || choice->sexId != uint32_t(player.sexId)
            || choice->className != player.className)
        {
            choice->raceId = uint32_t(player.raceId);
            choice->sexId = uint32_t(player.sexId);
            choice->className = player.className;
            choice->descriptor = coopBodyDescriptor(player.raceId, player.sexId, player.className,
                [&worldFx](const std::string &descriptor)
                {
                    return worldFx.bindsActorModel(descriptor);
                });
        }

        body.descriptor = choice->descriptor;
        body.actionSerial = player.action.serial;
        body.actionKind = uint8_t(player.action.kind);
        body.actionSeconds = player.action.seconds;
        body.gearTier = player.gearTier;
        body.height = coopBodyHeight(player.raceId, player.sexId);
        body.x = player.body.x;
        body.y = player.body.y;
        body.z = player.body.footZ;
        body.yawRadians = player.body.yawRadians;
        body.down = player.down;

        if (!body.descriptor.empty())
        {
            bodies.push_back(std::move(body));
        }
    }

    worldFx.syncPlayerBodies(bodies, deltaSeconds);
    std::vector<CoopPlayerLabel> labels;

    for (const CoopSession::OtherPlayer &player : players)
    {
        CoopPlayerLabel label;
        label.name = player.name;
        label.down = player.down;

        if (worldFx.playerBodyHead(player.id, label.x, label.y, label.z))
        {
            labels.push_back(std::move(label));
        }
    }

    // The places the players point at: a line in the world over each, and a mark on the minimap.
    std::vector<CoopHudPing> hudPings;

    for (const CoopSession::Ping &ping : m_pCoopSession->pings())
    {
        CoopPlayerLabel label;
        label.name = Engine::tr("{name}: here", {{"name", ping.name}});
        label.x = ping.x;
        label.y = ping.y;
        label.z = ping.z + 96.0f;
        label.ping = true;
        labels.push_back(std::move(label));
        hudPings.push_back(CoopHudPing{ping.x, ping.y, ping.ageSeconds});
    }

    std::vector<CoopHudPlayer> hudPlayers;

    for (const CoopSession::OtherPlayer &player : players)
    {
        CoopHudPlayer hudPlayer;
        hudPlayer.name = player.name;
        hudPlayer.portraitTextureName =
            GameplayUiRuntime::restingPortraitTextureName(player.portraitTextureName, player.portraitPictureId);
        hudPlayer.healthShare = std::clamp(float(player.health) / float(std::max(1, player.maxHealth)), 0.0f, 1.0f);

        if (player.maxSpellPoints > 0)
        {
            hudPlayer.spellPointShare =
                std::clamp(float(player.spellPoints) / float(player.maxSpellPoints), 0.0f, 1.0f);
        }

        // A class bar comes in the spell points' place (CoopSession::fillOtherPlayerFromParty).
        if (const ClassResourceDefinition *pBar = classResourceOfClass(player.className))
        {
            hudPlayer.classBarColors = pBar->colors;
        }

        if (player.condition != 0)
        {
            hudPlayer.condition = Engine::localizeKnown(
                GameMechanics::conditionName(CharacterCondition(player.condition - 1)));
        }

        // Stepped out for now: greyed like one still loading, and said so where its condition would be.
        if (player.away)
        {
            hudPlayer.condition = Engine::tr("away");
        }

        hudPlayer.down = player.down;
        hudPlayer.loadingMap = player.loadingMap;
        hudPlayer.x = player.body.x;
        hudPlayer.y = player.body.y;

        for (const CoopSession::OtherPlayer::Mate &mate : player.mates)
        {
            const bool out = mate.health <= 0 || mate.condition == uint8_t(CharacterCondition::Dead) + 1
                || mate.condition == uint8_t(CharacterCondition::Eradicated) + 1
                || mate.condition == uint8_t(CharacterCondition::Petrified) + 1
                || mate.condition == uint8_t(CharacterCondition::Unconscious) + 1;
            hudPlayer.mates.push_back(CoopHudPlayer::Mate{
                GameplayUiRuntime::restingPortraitTextureName(mate.portraitTextureName, mate.portraitPictureId),
                std::clamp(float(mate.health) / float(std::max(1, mate.maxHealth)), 0.0f, 1.0f), out});
        }

        hudPlayers.push_back(std::move(hudPlayer));
    }

    m_gameSession.setCoopPlayerLabels(std::move(labels));
    m_gameSession.setCoopHud(std::move(hudPlayers), std::move(hudPings));
}

void GameApplication::updateCoopPrompts(float realDeltaSeconds)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    EventRuntimeState *pEventRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    if (!m_gameSession.coopSession() || pEventRuntimeState == nullptr || m_gameSession.actingGuestPlayer() != nullptr)
    {
        return;
    }

    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    const std::optional<GameSession::TravelProposal> &proposal = m_gameSession.travelProposal();
    const PlayerId ownPlayer = m_pCoopSession->ownPlayer();

    // The travel vote's window, one for every player: who proposed the trip, who agreed, who has not answered,
    // and what this player may do about it. The world waits while the vote is open (GameSession). It is drawn anew
    // when what it says changes, and again if its player closed it without an answer.
    using TravelChoice = GameSession::TravelChoice;
    enum class VoteView : uint8_t { None, Asked, Voter, Agreed, Proposer, Departing };
    const bool guest = m_pCoopSession->joined();
    VoteView view = VoteView::None;
    uint32_t viewSerial = 0;

    if (proposal)
    {
        viewSerial = proposal->serial;
        const bool answered = m_gameSession.travelPromptAnswerSerial() == proposal->serial;
        const TravelChoice answer = answered ? m_gameSession.travelPromptAnswer() : TravelChoice::None;
        const bool agreed =
            std::find(proposal->accepted.begin(), proposal->accepted.end(), ownPlayer) != proposal->accepted.end();
        // An answer that ends the vote or takes this player out of it is on its way: nothing more to ask.
        // A trip not yet put to the others is its proposer's question alone: with the party, or alone.
        view = answer == TravelChoice::Stay || answer == TravelChoice::Cancel || answer == TravelChoice::DropOut
                || answer == TravelChoice::GoAlone || answer == TravelChoice::Force
            ? VoteView::None
            : !proposal->open && answer != TravelChoice::WithParty
                ? (proposal->proposer == ownPlayer ? VoteView::Asked : VoteView::None)
            : proposal->proposer == ownPlayer ? VoteView::Proposer
            : agreed || answer == TravelChoice::Travel ? VoteView::Agreed
            : VoteView::Voter;
        m_coopVoteMove = proposal->move;
    }
    else if (m_pCoopSession->guestDeparting()
        && m_gameSession.travelPromptAnswerSerial() != GameSession::TravelDepartingSerial)
    {
        view = VoteView::Departing;
        viewSerial = GameSession::TravelDepartingSerial;
    }

    if (!proposal && !m_pCoopSession->guestDeparting()
        && m_gameSession.travelPromptAnswerSerial() == GameSession::TravelDepartingSerial)
    {
        m_gameSession.noteTravelPromptAnswer(0, TravelChoice::None);
    }

    const bool canForce = proposal && !guest && proposal->ageSeconds >= GameSession::TravelVoteForceSeconds;
    // What the window says, in one number: a change of it draws the window anew.
    uint64_t voteKey = uint64_t(view) | uint64_t(viewSerial) << 8 | uint64_t(canForce) << 40;

    if (proposal)
    {
        for (const PlayerId accepted : proposal->accepted)
        {
            voteKey ^= uint64_t(1) << (41 + accepted % 8);
        }

        voteKey ^= uint64_t(m_pCoopSession->otherPlayers().size()) << 50;
    }

    voteKey = view == VoteView::None ? 0 : voteKey;
    const bool ownWindowUp = m_gameSession.travelPromptSerial() != 0
        && (screenRuntime.activeEventDialog().isActive || pEventRuntimeState->pendingDialogueContext);

    if (voteKey != m_coopVoteKey || (voteKey != 0 && !ownWindowUp))
    {
        if (m_gameSession.travelPromptSerial() != 0)
        {
            m_gameSession.setTravelPromptSerial(0);
            pEventRuntimeState->pendingDialogueContext.reset();

            if (screenRuntime.activeEventDialog().isActive)
            {
                screenRuntime.closeActiveEventDialog();
            }
        }

        m_coopVoteKey = 0;

        // Shown when no other dialogue is in the way (a shop the player is in closes first).
        if (voteKey != 0 && !screenRuntime.activeEventDialog().isActive && !pEventRuntimeState->pendingDialogueContext)
        {
            const std::string mapFile = m_coopVoteMove.mapName.value_or(std::string());
            const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(mapFile);
            const std::string place = pMap != nullptr && !pMap->name.empty()
                ? Engine::localizeMapName(pMap->name, pMap->fileName)
                : mapFile;
            EventRuntimeState::PendingDialogueContext::OwnQuestion question;
            std::vector<TravelChoice> choices;
            const auto offer = [&](TravelChoice choice, std::string label)
            {
                choices.push_back(choice);
                question.choices.push_back(std::move(label));
            };

            question.travelMapFile = mapFile;

            if (view == VoteView::Asked)
            {
                question.lines.push_back(Engine::tr("Travel to {place}?", {{"place", place}}));
                question.lines.push_back(Engine::tr(
                    "With the party: the other players are asked, and everyone goes when all agree."));
                question.lines.push_back(Engine::tr(
                    "Alone: you leave their game for now and travel in your own. The Multiplayer menu brings you"
                    " back."));
                offer(TravelChoice::WithParty, Engine::tr("Travel with the Party"));
                offer(TravelChoice::GoAlone, Engine::tr("Go Alone"));
                offer(TravelChoice::Cancel, Engine::tr("Cancel the Trip"));
            }
            else if (view == VoteView::Departing)
            {
                question.lines.push_back(Engine::tr("Everyone agreed to travel to {place}.", {{"place", place}}));
                question.lines.push_back(Engine::tr("Waiting for the host to arrive there ..."));
                offer(TravelChoice::Ok, Engine::tr("OK"));
            }
            else
            {
                const std::string proposerName = m_pCoopSession->playerName(proposal->proposer);
                question.lines.push_back(view == VoteView::Proposer
                    ? Engine::tr("You want to travel to {place}.", {{"place", place}})
                    : Engine::tr("{name} wants to travel to {place}.", {{"name", proposerName}, {"place", place}}));

                if (const std::optional<TravelCost> &cost = proposal->move.unpaidCost)
                {
                    const int days = cost->waitDays + cost->travelDays;
                    question.lines.push_back(cost->fareGold > 0
                        ? Engine::trn("The trip takes {days} day and costs each player {gold} gold.",
                              "The trip takes {days} days and costs each player {gold} gold.",
                              uint64_t(std::max(days, 0)), {{"days", days}, {"gold", cost->fareGold}})
                        : Engine::trn("The trip takes {days} day and {food} food from each player.",
                              "The trip takes {days} days and {food} food from each player.",
                              uint64_t(std::max(days, 0)), {{"days", days}, {"food", cost->travelFood}}));
                }

                // Every player on the map and where its answer stands.
                std::vector<PlayerId> everyone = {ownPlayer};

                for (const CoopSession::OtherPlayer &other : m_pCoopSession->otherPlayers())
                {
                    if (!other.away)
                    {
                        everyone.push_back(other.id);
                    }
                }

                std::sort(everyone.begin(), everyone.end());

                for (const PlayerId player : everyone)
                {
                    const bool hasAgreed = std::find(proposal->accepted.begin(), proposal->accepted.end(), player)
                            != proposal->accepted.end()
                        || (player == ownPlayer && view == VoteView::Agreed);
                    const std::string name = m_pCoopSession->playerName(player);
                    question.lines.push_back(player == proposal->proposer
                            ? Engine::tr("{name}: proposed it", {{"name", name}})
                        : hasAgreed ? Engine::tr("{name}: agreed", {{"name", name}})
                                    : Engine::tr("{name}: has not answered", {{"name", name}}));
                }

                question.lines.push_back(Engine::tr("The world waits while the players decide."));

                if (view == VoteView::Voter)
                {
                    offer(TravelChoice::Travel, Engine::tr("Travel"));
                    offer(TravelChoice::Stay, Engine::tr("Stay Here"));
                }

                if (view == VoteView::Proposer && guest)
                {
                    offer(TravelChoice::GoAlone, Engine::tr("Go Alone"));
                }

                if (canForce)
                {
                    offer(TravelChoice::Force, Engine::tr("Travel Anyway"));
                }

                if (view == VoteView::Proposer)
                {
                    offer(TravelChoice::Cancel, Engine::tr("Cancel the Trip"));
                }

                if (view == VoteView::Agreed)
                {
                    offer(TravelChoice::Stay, Engine::tr("Stay Here After All"));
                }

                // Out of the session for now, into the player's own game; the others travel on without it.
                if (view != VoteView::Proposer && guest)
                {
                    offer(TravelChoice::DropOut, Engine::tr("Drop Out"));
                }
            }

            EventRuntimeState::PendingDialogueContext context = {};
            context.kind = DialogueContextKind::MapEvent;
            context.titleOverride = place;
            context.ownQuestion = std::move(question);
            pEventRuntimeState->pendingDialogueContext = std::move(context);
            m_gameSession.setTravelPromptSerial(viewSerial, std::move(choices));
            m_coopVoteKey = voteKey;
        }
    }

    // The rest every player agreed to starts in the host's game, which rests them all.
    if (const std::optional<GameSession::RestProposal> passed = m_gameSession.takePassedRestProposal())
    {
        screenRuntime.startAgreedRest(passed->heal, passed->minutes);
    }

    // Another player's asking to rest is told to this player until it agrees (its Rest key) or the asking lapses.
    const std::optional<GameSession::RestProposal> &rest = m_gameSession.restProposal();
    const bool restAnswerWanted = rest && rest->proposer != ownPlayer
        && std::find(rest->accepted.begin(), rest->accepted.end(), ownPlayer) == rest->accepted.end();
    m_coopRestHintSeconds = restAnswerWanted ? m_coopRestHintSeconds - realDeltaSeconds : 0.0f;

    if (restAnswerWanted && m_coopRestHintSeconds <= 0.0f)
    {
        m_coopRestHintSeconds = 4.0f;
        screenRuntime.setStatusBarEvent(
            rest->heal ? Engine::tr("Another player wants to rest. Press the Rest key to agree.")
                : Engine::tr("Another player wants to wait. Press the Rest key to agree."),
            4.0f);
    }

    // A party down long enough may return to where the players arrived, at the defeat's price ("A downed player").
    const Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
    const bool othersPlay =
        m_pCoopSession->hosting() ? !m_gameSession.guestPlayers().empty() : m_pCoopSession->joined();

    if (pParty == nullptr || pParty->hasActableMember() || !othersPlay)
    {
        m_coopReturnHintSeconds = 0.0f;
        m_coopDownSeconds = 0.0f;
        return;
    }

    // Told from the fall on, and kept on the screen: what the others can do, and the key that brings the player
    // back by itself, with the seconds until it may. This game counts the wait for the telling; the host decides.
    m_coopDownSeconds += realDeltaSeconds;
    m_coopReturnHintSeconds -= realDeltaSeconds;
    const float waitSeconds = GameSession::DownedReturnSeconds - m_coopDownSeconds;

    if (m_coopReturnHintSeconds <= 0.0f)
    {
        m_coopReturnHintSeconds = 1.0f;
        const std::string key = inputBindingDisplayName(m_settings.keyboard.binding(KeyboardAction::Use));
        screenRuntime.setStatusBarEvent(
            waitSeconds > 0.0f
                ? Engine::tr("You are down. Another player can heal or raise you. In {seconds} s {key} returns you"
                             " to where you arrived.",
                      {{"seconds", int64_t(std::ceil(waitSeconds))}, {"key", key}})
                : Engine::tr("You are down. Another player can heal or raise you, or press {key} to return to"
                             " where you arrived.",
                      {{"key", key}}),
            1.5f);
    }

    if (waitSeconds > 0.0f)
    {
        return;
    }

    if (!m_gameInputSystem.frame().actions[keyboardActionIndex(KeyboardAction::Use)].pressed)
    {
        return;
    }

    if (IPlayerCommandRemote *pRemote = m_gameSession.playerCommands().remote(); pRemote != nullptr)
    {
        pRemote->returnDowned();
    }
    else
    {
        std::string message;
        returnDownedPlayer(LocalPlayer, message);
    }
}

std::optional<GameSaveData> GameApplication::buildCoopWorldState(PlayerId guest, bool wholeWorld)
{
    GameSession::GuestPlayer *pGuest = m_gameSession.guestPlayer(guest);

    if (pGuest == nullptr || m_pMapSceneRuntime == nullptr)
    {
        return std::nullopt;
    }

    captureCurrentSceneState();
    std::optional<GameSaveData> worldState = m_gameSession.buildSaveData();

    if (!worldState)
    {
        return std::nullopt;
    }

    // The guest's character in the host's campaign (its party is bound to it), and the one map everyone is on.
    worldState->party = pGuest->party.snapshot();

    if (!wholeWorld)
    {
        worldState->outdoorWorldStates.clear();
        worldState->indoorSceneStates.clear();
    }

    // What the host has open and holds is the host's.
    worldState->outdoorWorld.activeChestView.reset();
    worldState->outdoorWorld.activeCorpseView.reset();
    worldState->indoorScene.worldRuntime.activeChestView.reset();
    worldState->indoorScene.worldRuntime.activeCorpseView.reset();
    worldState->heldInventoryItemActive = false;
    worldState->heldInventoryItem = {};
    // What the save keeps of removed mods is the host's; a guest's copy with it would double it.
    worldState->dormantMods.clear();
    // A guest has no save and no playthrough of the host's world.
    worldState->playthroughId.clear();
    worldState->playthroughTimeline.clear();
    worldState->playthroughPlayedSeconds = 0.0;
    worldState->saveName.clear();
    worldState->previewBmp.clear();
    worldState->requiredContentPackages = collectRequiredContentPackages(
        *worldState,
        m_gameDataLoader.getItemTable(),
        m_gameDataLoader.getHouseTable(),
        m_gameDataLoader.getLoadedContentPackageSchemas());
    return worldState;
}

std::vector<std::string> GameApplication::coopContentIdentity() const
{
    std::vector<std::string> lines;

    for (const auto &[packageId, schema] : m_gameDataLoader.getLoadedContentPackageSchemas())
    {
        lines.push_back("package " + packageId + " schema " + std::to_string(schema));
    }

    std::sort(lines.begin(), lines.end());

    // The mods' order matters: each mounts in front of those before it.
    for (const NamedModManifest &mod : m_namedModCatalog.mountedManifests())
    {
        lines.push_back("mod " + mod.id + " " + mod.version);
    }

    // Content mods as a save records them: gameplay mods in order, by their bytes; translation add-ons are no part.
    for (const SavedContentMod &mod : m_gameDataLoader.contentModSaveRecord().mods)
    {
        lines.push_back("content mod " + mod.id + " " + mod.version + " " + mod.fingerprint);
    }

    // What the packages hold where it decides how the game plays: the tables, the rulesets' patches of them and
    // every world's event scripts. Two games of the same packages and versions may still differ here (a tree a
    // table was edited in, a mod a file was changed in), and would play a different game without knowing it.
    if (!m_coopGameplayDigest && m_pAssetFileSystem != nullptr)
    {
        uint64_t digest = 1469598103934665603ull;
        const auto mix = [&digest](std::span<const uint8_t> bytes)
        {
            for (const uint8_t byte : bytes)
            {
                digest = (digest ^ byte) * 1099511628211ull;
            }
        };
        const std::function<void(const std::string &)> walk = [&](const std::string &directory)
        {
            for (const std::string &entry : m_pAssetFileSystem->enumerate(directory))
            {
                const std::string path = directory + "/" + entry;

                // A file is named and read; anything else is a directory, walked in its turn.
                if (const std::optional<std::vector<uint8_t>> bytes = m_pAssetFileSystem->readBinaryFile(path))
                {
                    mix(std::span<const uint8_t>(reinterpret_cast<const uint8_t *>(path.data()), path.size()));
                    mix(*bytes);
                }
                else
                {
                    walk(path);
                }
            }
        };
        walk("engine/data_tables");
        walk("engine/events");
        walk("engine/rulesets");
        walk("engine/layers");

        for (const std::string &world : m_pAssetFileSystem->enumerate("worlds"))
        {
            walk("worlds/" + world + "/events");
        }

        m_coopGameplayDigest = digest;
    }

    if (m_coopGameplayDigest)
    {
        std::ostringstream digestText;
        digestText << std::hex << *m_coopGameplayDigest;
        lines.push_back("gameplay tables and scripts " + digestText.str());
    }

    // The last line: a game that joins with a character file names that character's rules here.
    lines.push_back("ruleset " + coopRulesText(m_gameSession.ruleset()));
    return lines;
}

bool GameApplication::lastMapLoadResetState() const
{
    return m_lastMapLoadResetState;
}

float GameApplication::gameplaySpeed() const
{
    // A cinematic that takes the view plays at its authored pace: its voices and sounds are real-time audio, so fast
    // mode would run its cues, clips and camera ahead of them (the next voice line starting over the last one).
    if (m_gameSession.cinematicRuntime().takesOverView())
    {
        return 1.0f;
    }

    float speed = m_fastMode && !m_gameSession.coopSession() ? m_settings.fastModeSpeed : 1.0f;

    switch (m_gameSession.turnBasedCombatRuntime().speedPhase())
    {
        case TurnBasedSpeedPhase::Monsters:
            speed *= m_settings.turnBasedMonsterSpeed;
            break;

        case TurnBasedSpeedPhase::Party:
            speed *= m_settings.turnBasedPartySpeed;
            break;

        case TurnBasedSpeedPhase::None:
            break;
    }

    return speed;
}

void GameApplication::updateGameplayTraceSnapshotHotkeys()
{
    if (!gameplayDebugTraceEnabled())
    {
        return;
    }

    const GameplayInputFrame &inputFrame = m_gameInputSystem.frame();
    const bool startPressed = inputFrame.isScancodeHeld(SDL_SCANCODE_F3);
    const bool endPressed = inputFrame.isScancodeHeld(SDL_SCANCODE_F4);
    const bool markerPressed = inputFrame.isScancodeHeld(SDL_SCANCODE_F5);
    const bool forwardHeld =
        inputFrame.action(KeyboardAction::Forward).held
        || inputFrame.isScancodeHeld(SDL_SCANCODE_W);
    const bool shiftHeld = inputFrame.isScancodeHeld(SDL_SCANCODE_LSHIFT)
        || inputFrame.isScancodeHeld(SDL_SCANCODE_RSHIFT);
    const bool ctrlHeld = inputFrame.isScancodeHeld(SDL_SCANCODE_LCTRL)
        || inputFrame.isScancodeHeld(SDL_SCANCODE_RCTRL);
    const bool altHeld = inputFrame.isScancodeHeld(SDL_SCANCODE_LALT)
        || inputFrame.isScancodeHeld(SDL_SCANCODE_RALT);

    const auto captureSnapshot =
        [this, &inputFrame, forwardHeld, shiftHeld, ctrlHeld, altHeld]() -> std::optional<GameplayTraceMovementSnapshot>
        {
            IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

            if (pWorldRuntime == nullptr)
            {
                return std::nullopt;
            }

            GameplayTraceMovementSnapshot snapshot = {};
            snapshot.mapName = pWorldRuntime->mapName();
            snapshot.indoor = pWorldRuntime->isIndoorMap();
            snapshot.partyX = pWorldRuntime->partyX();
            snapshot.partyY = pWorldRuntime->partyY();
            snapshot.partyZ = pWorldRuntime->partyFootZ();
            snapshot.yawRadians = pWorldRuntime->gameplayCameraYawRadians();
            snapshot.pitchRadians = pWorldRuntime->gameplayCameraPitchRadians();
            snapshot.gameMinutes = pWorldRuntime->gameMinutes();
            snapshot.tickMilliseconds = SDL_GetTicks();
            snapshot.forwardHeld = forwardHeld;
            snapshot.runWalkModifierHeld = shiftHeld;
            snapshot.turboHeld = inputFrame.turboMovementHeld();
            snapshot.shiftHeld = shiftHeld;
            snapshot.ctrlHeld = ctrlHeld;
            snapshot.altHeld = altHeld;

            const GameplayUiController::HeldInventoryItemState &heldItem =
                m_gameSession.gameplayScreenRuntime().heldInventoryItem();
            snapshot.heldItemActive = heldItem.active;
            snapshot.heldItemId = heldItem.active ? heldItem.item.objectDescriptionId : 0;

            if (m_pMapSceneRuntime != nullptr
                && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
                && m_pOutdoorPartyRuntime != nullptr)
            {
                const OutdoorMoveState &moveState = m_pOutdoorPartyRuntime->movementState();
                const OutdoorPartyMovementState &partyMovementState = m_pOutdoorPartyRuntime->partyMovementState();
                snapshot.outdoorRunning = partyMovementState.running;
                snapshot.outdoorFlying = partyMovementState.flying;
                snapshot.outdoorWaterWalk = partyMovementState.waterWalk;
                snapshot.outdoorFeatherFall = partyMovementState.featherFall;
                snapshot.outdoorAirborne = moveState.airborne;
                snapshot.outdoorSupportKind = static_cast<uint32_t>(moveState.supportKind);
                snapshot.outdoorSupportBModelIndex = moveState.supportBModelIndex;
                snapshot.outdoorSupportFaceIndex = moveState.supportFaceIndex;
            }
            else if (m_pMapSceneRuntime != nullptr
                && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
            {
                const IndoorSceneRuntime *pIndoorRuntime =
                    static_cast<const IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
                const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
                snapshot.indoorGrounded = moveState.grounded;
                snapshot.indoorSectorId = moveState.sectorId;
                snapshot.indoorEyeSectorId = moveState.eyeSectorId;
                snapshot.indoorSupportFaceIndex = moveState.supportFaceIndex;
            }

            return snapshot;
        };

    const auto snapshotDetails =
        [](const GameplayTraceMovementSnapshot &snapshot)
        {
            return " map=\"" + snapshot.mapName + "\""
                + " scene_kind=" + (snapshot.indoor ? std::string("indoor") : std::string("outdoor"))
                + " party=(" + std::to_string(snapshot.partyX)
                + "," + std::to_string(snapshot.partyY)
                + "," + std::to_string(snapshot.partyZ) + ")"
                + " yaw=" + std::to_string(snapshot.yawRadians)
                + " pitch=" + std::to_string(snapshot.pitchRadians)
                + " game_minutes=" + std::to_string(snapshot.gameMinutes)
                + " tick_ms=" + std::to_string(snapshot.tickMilliseconds)
                + " forward_held=" + (snapshot.forwardHeld ? "true" : "false")
                + " run_walk_modifier=" + (snapshot.runWalkModifierHeld ? "true" : "false")
                + " turbo=" + (snapshot.turboHeld ? "true" : "false")
                + " shift=" + (snapshot.shiftHeld ? "true" : "false")
                + " ctrl=" + (snapshot.ctrlHeld ? "true" : "false")
                + " alt=" + (snapshot.altHeld ? "true" : "false")
                + " held_item_active=" + (snapshot.heldItemActive ? "true" : "false")
                + " held_item_id=" + std::to_string(snapshot.heldItemId)
                + " outdoor_running=" + (snapshot.outdoorRunning ? "true" : "false")
                + " outdoor_flying=" + (snapshot.outdoorFlying ? "true" : "false")
                + " outdoor_water_walk=" + (snapshot.outdoorWaterWalk ? "true" : "false")
                + " outdoor_feather_fall=" + (snapshot.outdoorFeatherFall ? "true" : "false")
                + " outdoor_airborne=" + (snapshot.outdoorAirborne ? "true" : "false")
                + " outdoor_support_kind=" + std::to_string(snapshot.outdoorSupportKind)
                + " outdoor_support_bmodel=" + std::to_string(snapshot.outdoorSupportBModelIndex)
                + " outdoor_support_face=" + std::to_string(snapshot.outdoorSupportFaceIndex)
                + " indoor_grounded=" + (snapshot.indoorGrounded ? "true" : "false")
                + " indoor_sector=" + std::to_string(snapshot.indoorSectorId)
                + " indoor_eye_sector=" + std::to_string(snapshot.indoorEyeSectorId)
                + " indoor_support_face=" + std::to_string(snapshot.indoorSupportFaceIndex);
        };

    if (markerPressed)
    {
        if (!m_traceMarkerLatch)
        {
            ++m_traceMarkerSequence;
            const std::optional<GameplayTraceMovementSnapshot> snapshot = captureSnapshot();
            GAMEPLAY_DEBUG_TRACE(
                "trace_marker index=" + std::to_string(m_traceMarkerSequence)
                + (snapshot.has_value() ? snapshotDetails(*snapshot) : std::string()));
            m_traceMarkerLatch = true;
        }
    }
    else
    {
        m_traceMarkerLatch = false;
    }

    if (startPressed)
    {
        if (!m_traceSnapshotStartLatch)
        {
            ++m_traceMovementCapture.sequence;
            m_traceMovementCapture.armed = true;
            m_traceMovementCapture.hasStart = false;
            m_traceMovementCapture.hasStop = false;
            m_traceMovementCapture.committed = false;
            m_traceMovementCapture.previousForwardHeld = forwardHeld;
            m_traceMovementCapture.start = {};
            m_traceMovementCapture.stop = {};
            m_traceSnapshotStartLatch = true;
        }
    }
    else
    {
        m_traceSnapshotStartLatch = false;
    }

    if (m_traceMovementCapture.armed
        && !m_traceMovementCapture.hasStart
        && forwardHeld
        && !m_traceMovementCapture.previousForwardHeld)
    {
        const std::optional<GameplayTraceMovementSnapshot> snapshot = captureSnapshot();

        if (snapshot.has_value())
        {
            m_traceMovementCapture.start = *snapshot;
            m_traceMovementCapture.hasStart = true;
        }
    }

    if (m_traceMovementCapture.armed
        && m_traceMovementCapture.hasStart
        && !m_traceMovementCapture.hasStop
        && !forwardHeld
        && m_traceMovementCapture.previousForwardHeld)
    {
        const std::optional<GameplayTraceMovementSnapshot> snapshot = captureSnapshot();

        if (snapshot.has_value())
        {
            m_traceMovementCapture.stop = *snapshot;
            m_traceMovementCapture.hasStop = true;
        }
    }

    if (endPressed)
    {
        if (!m_traceSnapshotEndLatch)
        {
            if (m_traceMovementCapture.armed
                && m_traceMovementCapture.hasStart
                && m_traceMovementCapture.hasStop
                && !m_traceMovementCapture.committed)
            {
                const uint64_t durationMilliseconds =
                    m_traceMovementCapture.stop.tickMilliseconds >= m_traceMovementCapture.start.tickMilliseconds
                        ? m_traceMovementCapture.stop.tickMilliseconds - m_traceMovementCapture.start.tickMilliseconds
                        : 0;
                const float deltaGameMinutes =
                    m_traceMovementCapture.stop.gameMinutes - m_traceMovementCapture.start.gameMinutes;

                GAMEPLAY_DEBUG_TRACE(
                    "movement_segment sequence=" + std::to_string(m_traceMovementCapture.sequence)
                    + " input=forward"
                    + " duration_ms=" + std::to_string(durationMilliseconds)
                    + " delta_game_minutes=" + std::to_string(deltaGameMinutes)
                    + " accepted=true");
                GAMEPLAY_DEBUG_TRACE(
                    "movement_segment_snapshot sequence=" + std::to_string(m_traceMovementCapture.sequence)
                    + " label=start"
                    + snapshotDetails(m_traceMovementCapture.start));
                GAMEPLAY_DEBUG_TRACE(
                    "movement_segment_snapshot sequence=" + std::to_string(m_traceMovementCapture.sequence)
                    + " label=stop"
                    + snapshotDetails(m_traceMovementCapture.stop));
                m_traceMovementCapture.committed = true;
            }
            else
            {
                std::string reason = "not_armed";

                if (m_traceMovementCapture.committed)
                {
                    reason = "already_committed";
                }
                else if (m_traceMovementCapture.armed && !m_traceMovementCapture.hasStart)
                {
                    reason = "missing_start";
                }
                else if (m_traceMovementCapture.armed && !m_traceMovementCapture.hasStop)
                {
                    reason = "missing_stop";
                }

                GAMEPLAY_DEBUG_TRACE(
                    "movement_segment_status sequence=" + std::to_string(m_traceMovementCapture.sequence)
                    + " accepted=false"
                    + " reason=" + reason
                    + " armed=" + (m_traceMovementCapture.armed ? "true" : "false")
                    + " has_start=" + (m_traceMovementCapture.hasStart ? "true" : "false")
                    + " has_stop=" + (m_traceMovementCapture.hasStop ? "true" : "false"));
            }
            m_traceSnapshotEndLatch = true;
        }
    }
    else
    {
        m_traceSnapshotEndLatch = false;
    }

    m_traceMovementCapture.previousForwardHeld = forwardHeld;
}

bool GameApplication::processPendingQuickSaveInput()
{
    if (m_pendingAdvanceTime)
    {
        m_pendingAdvanceTime = false;

        if (m_gameplayController.advanceGameMinutes(60.0f))
        {
            reportQuickSaveStatus("Advanced time by 1 hour");
            return true;
        }

        reportQuickSaveStatus("Time advance unavailable");
        return false;
    }

    if (m_pendingQuickLoad)
    {
        m_pendingQuickLoad = false;
        m_pendingQuickSave = false;

        // Loading may cost something now (MAW: a pending Beyond Madness death): the first press says so, a second
        // press within ten seconds loads, as the load screen's confirmation.
        constexpr uint64_t WarningWindowTicks = 10000;
        const std::optional<std::string> warning = boundGameRules().experience.loadWarning();
        const uint64_t now = SDL_GetTicks();

        if (warning && (!m_quickLoadWarnedTicks || now - *m_quickLoadWarnedTicks > WarningWindowTicks))
        {
            m_quickLoadWarnedTicks = now;
            m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
                Engine::tr("{warning} Press again to load.", {{"warning", *warning}}));
            return false;
        }

        m_quickLoadWarnedTicks.reset();
        return quickLoad();
    }

    if (m_pendingQuickSave)
    {
        m_pendingQuickSave = false;

        if (!quickSave())
        {
            m_gameSession.gameplayScreenRuntime().setStatusBarEvent(Engine::tr("You can't save here!"));
            return false;
        }

        return true;
    }

    return false;
}

bool GameApplication::quickSave()
{
    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        return m_outdoorGameView.requestQuickSave();
    }

    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        return m_indoorGameView.requestQuickSave();
    }

    return quickSaveToPath(quickSavePath(m_gameSession.playthroughStatistics().playthroughId()));
}

bool GameApplication::quickSaveToPath(
    const std::filesystem::path &path,
    const std::string &saveName,
    const std::vector<uint8_t> &previewBmp)
{
    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();

    if (!selectedMap || m_pMapSceneRuntime == nullptr)
    {
        GAMEPLAY_DEBUG_TRACE("save_game_failed path=\"" + path.string() + "\" reason=unavailable");
        reportQuickSaveStatus("Quick save unavailable");
        return false;
    }

    // A guest's game holds the host's world, which is the host's to save; the guest's character goes home with what
    // it gained when the guest leaves (CoopSession).
    if (m_gameSession.coopReplica())
    {
        // The guest's save key asks the host, whose player saves or does not.
        if (!isAutosavePath(path))
        {
            reportQuickSaveStatus(m_pCoopSession != nullptr && m_pCoopSession->askHostToSave()
                    ? Engine::tr("Asked the host to save the game")
                    : Engine::tr("Only the host can save a co-op game"));
        }

        return false;
    }

    if (!selectedMap->map.runtimeRestrictions.allowSaveGame && !isAutosavePath(path))
    {
        GAMEPLAY_DEBUG_TRACE("save_game_failed path=\"" + path.string() + "\" reason=restricted_map");
        reportQuickSaveStatus("Quick save unavailable here");
        return false;
    }

    // A cinematic is never saved half played: overheard talk finishes now (an autosave waits for it rather than cut it
    // short); a cutscene must end or be skipped first.
    if (!isAutosavePath(path))
    {
        m_gameSession.finishAmbientCinematic();
    }

    if (m_gameSession.cinematicRuntime().active())
    {
        GAMEPLAY_DEBUG_TRACE("save_game_failed path=\"" + path.string() + "\" reason=cinematic");
        reportQuickSaveStatus("Cannot save during a cutscene");
        return false;
    }

    // Some rulesets make saving cost food (MAW from Nightmare); autosaves are free.
    const SaveFoodCost foodCost = isAutosavePath(path) ? SaveFoodCost{} : saveFoodCost();

    if (foodCost.food > foodCost.carried)
    {
        GAMEPLAY_DEBUG_TRACE("save_game_failed path=\"" + path.string() + "\" reason=food");
        reportQuickSaveStatus("Not enough food");

        if (isQuickSavePath(path))
        {
            m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
                Engine::tr("Not enough food: saving here costs {food}", {{"food", int64_t(foodCost.food)}}));
        }

        return false;
    }

    // The save holds the party after paying; a save that is not written gives the food back.
    Party *pPayingParty = m_gameSession.activeWorldRuntime()->party();
    const auto refundFood = [pPayingParty, &foodCost]()
    {
        if (foodCost.food > 0)
        {
            pPayingParty->addFood(foodCost.food);
        }
    };

    if (foodCost.food > 0)
    {
        pPayingParty->addFood(-foodCost.food);
    }

    captureCurrentSceneState();
    std::optional<GameSaveData> saveData = m_gameSession.buildSaveData();

    if (!saveData)
    {
        refundFood();
        GAMEPLAY_DEBUG_TRACE("save_game_failed path=\"" + path.string() + "\" reason=no_save_data");
        reportQuickSaveStatus("Quick save unavailable");
        return false;
    }

    saveData->saveName = saveName;
    saveData->previewBmp = previewBmp;
    saveData->requiredContentPackages = collectRequiredContentPackages(
        *saveData,
        m_gameDataLoader.getItemTable(),
        m_gameDataLoader.getHouseTable(),
        m_gameDataLoader.getLoadedContentPackageSchemas());

    std::string error;

    // The newest quicksave pushes the playthrough's earlier ones down a slot.
    if (!saveQuickSaveToPath(path, *saveData, m_settings.quickSaveSlots, error))
    {
        refundFood();
        GAMEPLAY_DEBUG_TRACE(
            "save_game_failed path=\"" + path.string() + "\""
            + " map=\"" + saveData->mapFileName + "\""
            + " reason=\"" + error + "\"");
        reportQuickSaveStatus("Quick save failed: " + error);

        if (isQuickSavePath(path))
        {
            m_gameSession.gameplayScreenRuntime().setStatusBarEvent(Engine::tr("Quick save failed!"));
        }

        return false;
    }

    m_gameSession.setCurrentSavePath(path);
    m_gameSession.playthroughStatistics().recordSave(
        isAutosavePath(path) ? StatSaveKind::Auto : isQuickSavePath(path) ? StatSaveKind::Quick : StatSaveKind::Named);
    m_gameSession.playthroughStatistics().requestWrite();
    GAMEPLAY_DEBUG_TRACE(
        "save_game_written path=\"" + path.string() + "\""
        + " map=\"" + saveData->mapFileName + "\""
        + " scene_kind=" + sceneKindName(saveData->currentSceneKind)
        + " game_minutes=" + std::to_string(saveData->savedGameMinutes));
    GAMEPLAY_DEBUG_TRACE_BLOCK(
        traceSaveDataStateDump("save", path, *saveData, &m_gameDataLoader.getItemTable());
    );
    reportQuickSaveStatus("Quick save written");

    // The guests of a hosted game keep what their characters have now, as the host's game does.
    if (m_pCoopSession != nullptr)
    {
        m_pCoopSession->hostSaved();
    }


    if (isQuickSavePath(path))
    {
        m_gameSession.gameplayScreenRuntime().setStatusBarEvent(foodCost.food > 0
                ? Engine::tr("Game Saved! {food} food ({left} left)",
                    {{"food", int64_t(foodCost.food)}, {"left", int64_t(foodCost.carried - foodCost.food)}})
                : Engine::tr("Game Saved!"));
    }

    return true;
}

SaveFoodCost GameApplication::saveFoodCost()
{
    SaveFoodCost cost;
    IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime();

    if (pWorld == nullptr || pWorld->party() == nullptr)
    {
        return cost;
    }

    const Party &party = *pWorld->party();
    const std::string &mapFileName = m_gameSession.currentMapFileName();
    // A BLV open to the sky (MM9's regions and cities) costs what an outdoor map does.
    const bool indoor = !pWorld->isOpenAirMap();
    MapKillProgress progress;
    const bool nothingToClear =
        pWorld->mapKillProgress(progress) && progress.countedMonsters == 0 && progress.hiddenMonsters == 0;
    const MonsterRules &monsterRules = party.rules().monsters;
    cost.food = monsterRules.saveFoodCost(mapFileName, indoor, partyHasYellowAlert(*pWorld), nothingToClear);
    cost.foodWithEnemiesNear = monsterRules.saveFoodCost(mapFileName, indoor, true, nothingToClear);
    cost.carried = party.food();
    return cost;
}

bool GameApplication::quickLoad()
{
    // The newest quicksave still there: the load screen can delete any of them.
    const std::string &playthroughId = m_gameSession.playthroughStatistics().playthroughId();

    for (int slot = 1; slot <= MaxQuickSaveSlotCount; ++slot)
    {
        const std::filesystem::path path = quickSavePath(playthroughId, slot);
        std::error_code error;

        if (std::filesystem::exists(path, error))
        {
            return quickLoadFromPath(path, true);
        }
    }

    return quickLoadFromPath(quickSavePath(playthroughId), true);
}

bool GameApplication::quickLoadFromPath(const std::filesystem::path &path, bool initializeView,
    const std::string &approvedDigest)
{
    if (m_pAssetFileSystem == nullptr)
    {
        GAMEPLAY_DEBUG_TRACE("load_game_failed path=\"" + path.string() + "\" reason=unavailable");
        reportQuickSaveStatus("Quick load unavailable");
        return false;
    }

    if (!ensureCommonGameDataLoaded())
    {
        GAMEPLAY_DEBUG_TRACE("load_game_failed path=\"" + path.string() + "\" reason=common_data_unavailable");
        reportQuickSaveStatus("Quick load unavailable");
        return false;
    }

    GAMEPLAY_DEBUG_TRACE(
        "load_game_started path=\"" + path.string() + "\""
        + " initialize_view=" + (initializeView ? "true" : "false"));

    // The loading page is of the save's world, not of the one active now: its map is in the summary, which is quick to
    // read, while a whole save can be large.
    std::string error;
    std::optional<GameSaveData> saveData;
    const std::optional<GameSaveSummary> summary = loadGameSaveSummaryFromPath(path, error, &saveData);

    if (summary)
    {
        beginLoadingOverlay(LoadingOverlayScreen::Presentation::Fullscreen, summary->mapFileName);

        if (!saveData || !approvedDigest.empty())
        {
            saveData = loadGameDataFromPath(path, error, approvedDigest);
        }
    }

    if (!saveData)
    {
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE(
            "load_game_failed path=\"" + path.string() + "\""
            + " reason=\"" + error + "\"");
        reportQuickSaveStatus("Quick load failed: " + error);
        return false;
    }

    // A save is a game of this player's own, not the host's world: a guest leaves the session before one loads
    // (its character goes home first, as on any leaving). The host's load is every guest's next map.
    if (m_pCoopSession != nullptr && (m_pCoopSession->joined() || m_pCoopSession->joining()))
    {
        // A save the content mods refuse keeps the guest in the session; loadSaveData checks it for every other load.
        std::string playerText;

        if (const std::string problem = contentModLoadProblem(*saveData, &playerText); !problem.empty())
        {
            cancelLoadingOverlay();
            GAMEPLAY_DEBUG_TRACE("load_game_failed path=\"" + path.string() + "\" reason=\"" + problem + "\"");
            std::cerr << "Load refused: " << problem << '\n';
            m_lastLoadRefusal = playerText;
            reportQuickSaveStatus(playerText);
            return false;
        }

        m_pCoopSession->leaveAtOnce();
    }

    return loadSaveData(*saveData, initializeView, &path, approvedDigest);
}

ModSaveReturnPlace GameApplication::returnPlaceOfWorld(const std::string &worldId, const GameSaveData &save) const
{
    const std::vector<WorldManifest> *pWorlds = m_gameDataLoader.loadedWorldManifests();
    const WorldManifest *pWorld = &m_activeWorldManifest;

    if (pWorlds != nullptr)
    {
        const auto found = std::ranges::find_if(*pWorlds,
            [&worldId](const WorldManifest &world) { return normalizeWorldId(world.id) == normalizeWorldId(worldId); });
        pWorld = found != pWorlds->end() ? &*found : pWorld;
    }

    const std::unordered_set<uint32_t> &bits = save.party.campaign.questBits;
    const auto holds = [&bits](const WorldPartyDeathCondition &condition)
    {
        const auto isSet = [&bits](uint32_t bit) { return bits.contains(bit); };
        return std::ranges::all_of(condition.qbits, isSet) && std::ranges::none_of(condition.notQbits, isSet);
    };

    // Before its conditions hold, the place would skip the party ahead in the world's story (MM9's Arslegard).
    if (!pWorld->partyDeath.mapFileName.empty()
        && (pWorld->partyDeath.when.empty() || std::ranges::any_of(pWorld->partyDeath.when, holds)))
    {
        return {toLowerCopy(pWorld->partyDeath.mapFileName),
            std::array<int32_t, 3>{pWorld->partyDeath.position[0], pWorld->partyDeath.position[1],
                pWorld->partyDeath.position[2]},
            pWorld->partyDeath.directionYawUnits};
    }

    const std::string start = pWorld->start.mapFileName.empty() ? DefaultStartupMapFile : pWorld->start.mapFileName;
    const MapStatsEntry *pStart = m_gameDataLoader.getMapStats().findByFileName(start);
    const MergedContinentSettingEntry *pContinent =
        pStart != nullptr ? m_gameDataLoader.findMergedContinentSettingsForMap(*pStart) : nullptr;

    if (pContinent != nullptr)
    {
        // As a defeat has it: the second death map once the party has left the world's first region.
        const bool second = (pStart->worldId == "mm7" && bits.contains(EmeraldIslandFinishedQBit))
            || (pStart->worldId == "mm8" && bits.contains(RavenshoreVisitedQBit));
        const std::string first = normalizedDeathMapName(pContinent->deathMap1);
        const std::string other = normalizedDeathMapName(pContinent->deathMap2);

        if (second && m_gameDataLoader.getMapStats().findByFileName(other) != nullptr)
        {
            return {other, std::array<int32_t, 3>{pContinent->deathMap2X, pContinent->deathMap2Y,
                pContinent->deathMap2Z}, pContinent->deathMap2Direction};
        }

        if (m_gameDataLoader.getMapStats().findByFileName(first) != nullptr)
        {
            return {first, std::array<int32_t, 3>{pContinent->deathMap1X, pContinent->deathMap1Y,
                pContinent->deathMap1Z}, pContinent->deathMap1Direction};
        }
    }

    return {toLowerCopy(start), std::nullopt, 0};
}

std::optional<ContentModSetChange> GameApplication::contentModSetChange(const GameSaveData &save) const
{
    const std::vector<SavedContentMod> &current = m_gameDataLoader.contentModSaveRecord().mods;

    // Nearly every load: the save's mods are those that are on.
    if (save.contentMods.mods == current
        || (m_pCoopSession && (m_pCoopSession->hosting() || m_pCoopSession->joining() || m_pCoopSession->joined())))
    {
        return std::nullopt;
    }

    ContentModSetFacts facts;
    facts.pMounted = &m_gameDataLoader.contentMods();
    facts.refused = refusedContentMods();
    facts.pRecord = &save.contentMods;
    facts.pDormant = &save.dormantMods;
    facts.pQuestBits = &save.party.campaign.questBits;
    ContentModSetChange change = judgeContentModSetChange(save.contentMods.mods, current, facts);
    // A mere update is contentModUpgradeAvailable's to judge, but for the numbers the save keeps for a removed mod.
    const bool reserved = change.problem && change.problem->kind == ContentModChangeProblem::Reserved;
    return change.changesSet() || reserved ? std::optional<ContentModSetChange>(std::move(change)) : std::nullopt;
}

std::vector<std::string> GameApplication::refusedContentMods() const
{
    std::vector<std::string> refused;

    for (const NamedModEntry &entry : m_namedModCatalog.mods)
    {
        if (entry.state == NamedModState::Refused
            && std::ranges::find(m_namedModCatalog.enabledIds, entry.id) != m_namedModCatalog.enabledIds.end())
        {
            refused.push_back(entry.id);
        }
    }

    return refused;
}

ModSaveChangeReport GameApplication::changeSaveContentMods(GameSaveData &save, const ContentModSetChange &change) const
{
    const ContentModSaveRecord current = m_gameDataRepository.contentModSaveRecord(save);
    ModSaveChangeContext context;
    context.pCurrent = &current;
    context.pMounted = &m_gameDataLoader.contentMods();
    context.pMaps = &m_gameDataLoader.getMapStats();
    context.pItems = &m_gameDataLoader.getItemTable();
    context.pPortraits = &m_gameDataLoader.getCharacterDollTable();
    context.pPackageSchemas = &m_gameDataLoader.getLoadedContentPackageSchemas();
    context.bindings = [this](const std::string &map)
    { return contentMapBindings(m_gameDataLoader.contentMapAdditions(map)); };
    context.returnPlace = [this](const std::string &worldId, const GameSaveData &party)
    { return returnPlaceOfWorld(worldId, party); };
    return applyModSaveChange(save, change, context);
}

std::string GameApplication::contentModName(const std::string &id) const
{
    const NamedModEntry *pEntry = m_namedModCatalog.find(id);

    if (pEntry != nullptr && pEntry->contentManifest)
    {
        return pEntry->contentManifest->name;
    }

    return pEntry != nullptr && pEntry->manifest ? pEntry->manifest->name : id;
}

std::string GameApplication::savedContentModName(const GameSaveData &save, const std::string &id) const
{
    // A mod that is no longer installed is named by the save.
    const std::string name = contentModName(id);
    const SavedContentModFacts *pFacts = name == id ? save.contentMods.findFacts(id) : nullptr;
    return pFacts != nullptr && !pFacts->name.empty() ? pFacts->name : name;
}

std::string GameApplication::contentModLoadProblem(const GameSaveData &saveData, std::string *pPlayerText,
    bool upgrade, bool otherMods) const
{
    std::string playerText;
    const std::string problem = [&]() -> std::string
    {
        // A mod that is on has other files than this start mounted: the save's fingerprints were taken from those.
        if (std::string changed = changedModsRefusal(); !changed.empty())
        {
            playerText = std::move(changed);
            return "a mod that is on changed since this start";
        }

        const ContentModSaveRecord current = m_gameDataRepository.contentModSaveRecord(saveData);
        // [debug] allow_changed_mods takes a mod whose files changed under its version as the one the save was made
        // with; never in a co-op session, whose players must hold the same mods.
        ContentModSaveRecord saved = saveData.contentMods;

        if (!upgrade && allowsChangedContentMods(m_settings, m_pCoopSession.get()))
        {
            saved.mods = savedContentModsAcceptingChangedFiles(saved.mods, current.mods);
        }

        const std::string mismatch = upgrade
            ? contentModSaveMismatch(saved, current, m_gameDataLoader.contentMods())
            : contentModSaveMismatch(saved, current);
        if (!mismatch.empty())
        {
            playerText = upgrade
                ? Engine::tr("The update changes records used by this save. Restore the original mods.")
                : contentModLoadRefusalText(checkSavedContentMods(saved.mods, current.mods),
                    [this](const std::string &id) { return contentModName(id); });

            if (playerText.empty())
            {
                playerText = Engine::tr("This save's mod records do not fit the mods that are on.");
            }

            return mismatch;
        }

        // A save of another ruleset: the mods must compose under it too, before a world is switched or a table
        // cleared.
        const bool switchesRuleset =
            m_commonGameDataLoaded && (m_gameDataLoader.activeRuleset().id != saveData.ruleset.id
                || m_gameDataLoader.activeScenario() != saveData.ruleset.options.scenario);

        if ((!switchesRuleset && !upgrade && !otherMods)
            || (m_gameDataLoader.contentMods().empty() && !otherMods) || !m_pAssetFileSystem)
        {
            return {};
        }

        std::string error;
        const std::optional<RulesetDefinition> ruleset =
            loadRulesetDefinition(*m_pAssetFileSystem, saveData.ruleset.id, error);

        if (!ruleset)
        {
            playerText = Engine::tr("The rules this save was made with cannot be read.");
            return error;
        }

        std::vector<std::string> problems;

        if (!m_gameDataLoader.preflightContentMods(*m_pAssetFileSystem, *ruleset, saveData.ruleset.options.scenario,
                problems, &saveData))
        {
            playerText = Engine::tr("The mods that are on cannot be played with {ruleset}.",
                {{"ruleset", Engine::localizeKnown(ruleset->name)}});
            return "the mods that are on cannot be played with " + ruleset->name + ": "
                + (problems.empty() ? std::string() : problems.front());
        }

        return {};
    }();

    if (pPlayerText != nullptr)
    {
        *pPlayerText = problem.empty() ? std::string() : playerText;
    }

    return problem;
}

bool GameApplication::loadSaveData(GameSaveData &loadedData, bool initializeView, const std::filesystem::path *pPath,
    const std::string &approvedDigest)
{
    // What a host sent has no file: it is named by what it is in the trace.
    const std::filesystem::path path = pPath != nullptr ? *pPath : std::filesystem::path("<co-op host>");

    if (pPath == nullptr)
    {
        if (m_pAssetFileSystem == nullptr || !ensureCommonGameDataLoaded())
        {
            return false;
        }

        beginLoadingOverlay(LoadingOverlayScreen::Presentation::Fullscreen, loadedData.mapFileName);
    }

    GameSaveData *saveData = &loadedData;
    std::string error;
    const auto fail = [this, &path](const std::string &reason, bool sessionLost)
    {
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE(
            "load_game_failed path=\"" + path.string() + "\""
            + " reason=\"" + reason + "\"");

        // A switch of rulesets already replaced the tables and cleared the game in progress.
        if (sessionLost)
        {
            openMainMenuScreen();
        }

        reportQuickSaveStatus("Quick load failed: " + reason);
        return false;
    };

    // The content mods first, before any item, NPC or map number of the save is read: their records and numbers are
    // only those of the mods it was made with (docs/NAMED_MODS.md).
    m_lastLoadRefusal.clear();
    std::string playerText;

    // A newer release of a mod may number its records otherwise: everything below reads the save by today's numbers.
    if (const size_t renumbered = pPath != nullptr ? renumberSavedMods(*saveData,
            m_gameDataLoader.contentModSaveRecord().mods, m_gameDataLoader.contentMods()) : 0;
        renumbered != 0)
    {
        std::cout << "Load: " << renumbered << " NPC topics of the save's mods have new numbers\n";
    }

    // Other mods than the save was made with: once the player agreed, the save is changed to go on with them, before
    // anything below looks at it (docs/plans/MOD_ADD_REMOVE_SAVES.md).
    const std::optional<ContentModSetChange> modChange =
        pPath != nullptr ? contentModSetChange(*saveData) : std::optional<ContentModSetChange>();
    std::optional<ModSaveReturnPlace> returnPlace;

    if (modChange && !changedModsRefusal().empty())
    {
        m_lastLoadRefusal = changedModsRefusal();
        return fail(m_lastLoadRefusal, false);
    }

    if (modChange && modChange->problem)
    {
        std::cerr << "Load refused: " << modChange->problemText() << '\n';
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE(
            "load_game_failed path=\"" + path.string() + "\" reason=\"" + modChange->problemText() + "\"");
        m_lastLoadRefusal = contentModChangeProblemText(*modChange->problem, [saveData, this](const std::string &id)
            { return savedContentModName(*saveData, id); });
        reportQuickSaveStatus(m_lastLoadRefusal);
        return false;
    }

    if (modChange && !approvedDigest.empty())
    {
        const ModSaveChangeReport report = changeSaveContentMods(*saveData, *modChange);
        returnPlace = report.movedTo;
        std::cout << "Load: the save goes on with other mods: " << modChange->added.size() << " added, "
                  << modChange->removed.size() << " removed\n";
    }

    const bool upgrade = pPath && (!m_pCoopSession || (!m_pCoopSession->hosting() && !m_pCoopSession->joining()
        && !m_pCoopSession->joined())) && contentModUpgradeAvailable(saveData->contentMods.mods,
            m_gameDataLoader.contentModSaveRecord().mods, m_gameDataLoader.contentMods());
    if ((upgrade || modChange) && approvedDigest.empty())
    {
        cancelLoadingOverlay();
        m_lastLoadRefusal = modChange ? Engine::tr("Confirm the change of mods in Load Adventure first.")
                                      : Engine::tr("Confirm the mod update in Load Adventure first.");
        reportQuickSaveStatus(m_lastLoadRefusal);
        if (initializeView && bgfx::getRendererType() != bgfx::RendererType::Noop)
        {
            m_pendingUpgradeSave = path;
            const bool fromPlay = upgradeReturnsToPause(m_gameSession.playthroughStatistics().active(),
                m_pendingPartyDefeatReloadAutosave);
            openLoadGameScreen(fromPlay, "mod_upgrade");
        }
        return false;
    }

    if (const std::string problem = contentModLoadProblem(*saveData, &playerText, upgrade, modChange.has_value());
        !problem.empty())
    {
        // The English detail in the log and the trace, the player's sentence for the status and the menus (B13).
        std::cerr << "Load refused: " << problem << '\n';
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE("load_game_failed path=\"" + path.string() + "\" reason=\"" + problem + "\"");
        m_lastLoadRefusal = playerText;
        reportQuickSaveStatus(playerText);
        return false;
    }

    // A save that [debug] allow_changed_mods let through with a mod whose files changed under its version: said in the
    // log now and on the status line once it is loaded. Records the edit removed may be gone (dangling numbers).
    std::string changedModsWarning;

    if (allowsChangedContentMods(m_settings, m_pCoopSession.get()))
    {
        const std::vector<std::string> changed = savedContentModsWithChangedFiles(
            saveData->contentMods.mods, m_gameDataLoader.contentModSaveRecord().mods);

        if (!changed.empty())
        {
            std::string names;

            for (const std::string &id : changed)
            {
                names += (names.empty() ? "" : ", ") + id;
            }

            std::cerr << "Load: allow_changed_mods: the files of " << names << " changed since the save was made "
                      << "under the same version; records the edit removed may be missing\n";
            changedModsWarning = Engine::tr("Loaded with changed files of the mod {mod}: what the edit removed may be "
                "missing.", {{"mod", contentModName(changed.front())}});
        }
    }

    // The party's map must exist: a map a named mod brought is gone while the mod is off. Refused here, before the
    // game in progress changes (docs/NAMED_MODS.md).
    if (m_gameDataLoader.getMapStats().findByFileName(saveData->mapFileName) == nullptr)
    {
        std::cerr << "Load refused: the save's map " << saveData->mapFileName << " is not installed\n";
        return fail(Engine::tr("this save was made on {map}, a map that is not installed (a mod that brought it may be "
            "off)", {{"map", saveData->mapFileName}}), false);
    }

    // Loading a save of another ruleset reloads the tables and ends the game in progress, so the package checks that
    // need no tables come first: a failed load of that kind keeps the current game (audit STD3-1).
    const bool switchesRuleset =
        m_commonGameDataLoaded && (m_gameDataLoader.activeRuleset().id != saveData->ruleset.id
            || m_gameDataLoader.activeScenario() != saveData->ruleset.options.scenario);

    if (switchesRuleset && m_pAssetFileSystem != nullptr)
    {
        std::unordered_map<std::string, uint32_t> schemas = m_gameDataLoader.getLoadedContentPackageSchemas();
        std::erase_if(schemas, [](const auto &entry) { return entry.first.starts_with(RulesetContentPackagePrefix); });

        if (saveData->ruleset.id != StandardRulesetId)
        {
            const std::optional<RulesetDefinition> ruleset =
                loadRulesetDefinition(*m_pAssetFileSystem, saveData->ruleset.id, error);

            if (!ruleset)
            {
                return fail(error, false);
            }

            schemas[RulesetContentPackagePrefix + ruleset->id] = ruleset->contentSchemaVersion;
        }

        if (!validateRequiredContentPackageSchemas(*saveData, schemas, error))
        {
            return fail(error, false);
        }
    }

    // A save plays in its own world under its own ruleset. A world the ruleset does not play in (MAW's `worlds`) is
    // refused, and a save that switches rulesets activates its world first, so the ruleset's tables load with that
    // world's (an MM8 save of MAW loaded while MM9 is active would otherwise load MAW over MM9's tables).
    if (const MapStatsEntry *pSaveMap = m_gameDataLoader.getMapStats().findByFileName(saveData->mapFileName);
        pSaveMap != nullptr && m_pAssetFileSystem != nullptr)
    {
        const std::optional<RulesetDefinition> saveRuleset =
            loadRulesetDefinition(*m_pAssetFileSystem, saveData->ruleset.id, error);

        if (!saveRuleset)
        {
            return fail(error, false);
        }

        if (!saveRuleset->supportsWorld(pSaveMap->worldId))
        {
            return fail("the " + saveRuleset->name + " ruleset does not play in world " + pSaveMap->worldId, false);
        }

        if ((upgrade || modChange) && !protectSave(path, approvedDigest, error, "saves"))
        {
            m_lastLoadRefusal = Engine::tr("The save changed or its backup failed. Check free space and try again.");
            return fail(m_lastLoadRefusal, false);
        }

        if (switchesRuleset
            && normalizeWorldId(pSaveMap->worldId) != normalizeWorldId(m_pAssetFileSystem->getActiveWorldId())
            && !activateWorldForMap(*pSaveMap))
        {
            return fail("could not switch to world " + pSaveMap->worldId, true);
        }
    }

    if (!activateRuleset(saveData->ruleset.id, error, saveData->ruleset.options.scenario))
    {
        return fail(error, switchesRuleset);
    }

    // With every package of the save loaded, an item without a definition is one that never existed (a mod's map or
    // script names it), not one of a mod that is off.
    if (validateRequiredContentPackageSchemas(*saveData, m_gameDataLoader.getLoadedContentPackageSchemas(), error))
    {
        for (const std::string &line : dropUndefinedWorldItems(*saveData, m_gameDataLoader.getItemTable()))
        {
            std::cerr << "Load: " << line << '\n';
        }
    }

    if (!validateRequiredContentPackages(
            *saveData,
            m_gameDataLoader.getItemTable(),
            m_gameDataLoader.getHouseTable(),
            m_gameDataLoader.getLoadedContentPackageSchemas(),
            error))
    {
        return fail(error, switchesRuleset);
    }

    migrateLegacyMm6FaceTextureKeys(*saveData, [this](const std::string &mapFileName)
        {
            const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(mapFileName);
            return pMap != nullptr && pMap->worldId == "mm6";
        });

    GAMEPLAY_DEBUG_TRACE_BLOCK(
        traceSaveDataStateDump("load_file", path, *saveData, &m_gameDataLoader.getItemTable());
    );
    pumpLoadingOverlayAnimation();

    if (pPath != nullptr)
    {
        rememberFinishedQuests(m_gameDataLoader.getJournalQuestTable(), saveData->party);
    }

    m_gameSession.restoreFromSaveData(*saveData);
    const size_t waitingItems = pPath != nullptr
        ? m_gameSession.returnDormantItems(m_gameDataLoader.contentModSaveRecord()).second
        : 0;

    if (pPath != nullptr)
    {
        m_gameSession.setCurrentSavePath(path);
        // The seed restoreFromSaveData kept (or gave a save older than the seeds) links older saves of the party.
        m_gameSession.playthroughStatistics().attachLoadedSave(
            saveData->playthroughId,
            m_gameSession.randomRootSeed(),
            saveData->playthroughTimeline,
            isQuickSavePath(path) ? StatLoadKind::Quick : StatLoadKind::Menu,
            worldIdOfMap(saveData->mapFileName),
            saveData->ruleset.id,
            statisticsDifficulty(saveData->ruleset),
            statisticsChallengeMode(saveData->ruleset));
    }
    else
    {
        // A host's world is the host's playthrough: a guest has no save of it and keeps no statistics of it.
        m_gameSession.clearCurrentSavePath();
        m_gameSession.playthroughStatistics().endPlaythrough();
    }

    m_playthroughStatisticsMap.clear();

    pumpLoadingOverlayAnimation();

    const bool previousLoadingSavedGameRuntime = m_loadingSavedGameRuntime;
    m_loadingSavedGameRuntime = true;
    const bool mapLoaded = loadCurrentSessionMap(initializeView);
    m_loadingSavedGameRuntime = previousLoadingSavedGameRuntime;

    if (!mapLoaded)
    {
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE(
            "load_game_failed path=\"" + path.string() + "\""
            + " map=\"" + saveData->mapFileName + "\""
            + " reason=runtime_init_failed");
        reportQuickSaveStatus("Quick load failed: runtime init failed");
        return false;
    }

    pumpLoadingOverlayAnimation();

    if (!applyCurrentSessionToRuntime(initializeView))
    {
        cancelLoadingOverlay();
        GAMEPLAY_DEBUG_TRACE(
            "load_game_failed path=\"" + path.string() + "\""
            + " map=\"" + saveData->mapFileName + "\""
            + " reason=runtime_apply_failed");
        reportQuickSaveStatus("Quick load failed: runtime apply failed");
        return false;
    }

    m_gameSession.restoreHeldInventoryItemFromSaveData(*saveData);

    if (returnPlace && returnPlace->position)
    {
        const std::array<int32_t, 3> &position = *returnPlace->position;
        applyMapStartDestination({
            .mapFileName = returnPlace->mapFileName,
            .start = DebugMapJumpStart{position[0], position[1], position[2], returnPlace->directionYawUnits},
        });
    }

    reachLoadingProgress(LoadingSessionFraction);
    completeLoadingOverlay();
    GAMEPLAY_DEBUG_TRACE(
        "load_game_applied path=\"" + path.string() + "\""
        + " map=\"" + m_gameSession.currentMapFileName() + "\""
        + " scene_kind=" + sceneKindName(m_gameSession.currentSceneKind())
        + " game_minutes=" + std::to_string(m_gameSession.gameMinutes()));
    if (const std::optional<GameSaveData> appliedSaveData = m_gameSession.buildSaveData())
    {
        GAMEPLAY_DEBUG_TRACE_BLOCK(
            traceSaveDataStateDump("load_applied", path, *appliedSaveData, &m_gameDataLoader.getItemTable());
        );
    }
    reportQuickSaveStatus(changedModsWarning.empty() ? std::string("Quick load applied") : changedModsWarning);

    if (EventRuntimeState *pEventRuntimeState = m_gameplayController.eventRuntimeState();
        pEventRuntimeState != nullptr && !changedModsWarning.empty())
    {
        pEventRuntimeState->statusMessages.push_back(changedModsWarning);
    }

    if (EventRuntimeState *pEventRuntimeState = m_gameplayController.eventRuntimeState();
        pEventRuntimeState != nullptr && waitingItems > 0)
    {
        pEventRuntimeState->statusMessages.push_back(Engine::trn(
            "{count} item of a returned mod found no room. Make room, save and load to get it.",
            "{count} items of returned mods found no room. Make room, save and load to get them.",
            waitingItems, {{"count", int64_t(waitingItems)}}));
    }

    return true;
}

void GameApplication::openMainMenuScreen()
{
    m_openCoopMenuInGame = false;
    m_gameSession.playthroughStatistics().endPlaythrough();
    openMenuScreen(false);
}

void GameApplication::openPauseMenuScreen()
{
    if (m_screenManager.activeScreen() == nullptr)
    {
        m_menuSavePreviewBmp.clear();
        m_screenshotCaptureService.requestPixels(
            [this](uint32_t width, uint32_t height, const std::vector<uint8_t> &pixels)
            {
                if (width == 0 || height == 0)
                {
                    return;
                }
                const std::vector<uint8_t> preview =
                    SavePreviewImage::cropAndScaleBgraPreview(pixels, int(width), int(height), 480, 360);
                m_menuSavePreviewBmp = SavePreviewImage::encodeBgraToBmp(480, 360, preview);
            });
    }
    m_gameSession.gameplayScreenRuntime().closeMenuOverlay();
    openMenuScreen(true);
}

void GameApplication::resumeMenuGameplay()
{
    // Keep the Escape used to resume from opening the menu again until it is released.
    m_gameSession.gameplayScreenRuntime().interactionState().menuToggleLatch = true;

    if (SDL_Window *pWindow = SDL_GetKeyboardFocus())
    {
        rememberPointerOverScreen(m_gameSession.gameplayScreenState().gameplayMouseLookState().pointer, pWindow);
    }

    m_screenManager.setActiveScreen(nullptr);
    if (m_pMapSceneRuntime)
    {
        m_screenManager.setCurrentMode(m_pMapSceneRuntime->kind() == SceneKind::Indoor ? AppMode::GameplayIndoor
                                                                                       : AppMode::GameplayOutdoor);
    }
    m_gameSession.requestRelativeMouseMotionReset();
}

bool GameApplication::applyMenuSettings(const GameSettings &settings, bool persist, std::string &error)
{
    const GameSettings previous = m_settings;
    const bool displayChanged =
        previous.windowMode != settings.windowMode || previous.resolutionWidth != settings.resolutionWidth ||
        previous.resolutionHeight != settings.resolutionHeight || previous.verticalSync != settings.verticalSync;
    if (displayChanged && !m_engineApplication.applyDisplaySettings(engineWindowModeForSettings(settings.windowMode),
                                                                    settings.resolutionWidth, settings.resolutionHeight,
                                                                    settings.verticalSync, error))
    {
        std::string restoreError;
        m_engineApplication.applyDisplaySettings(engineWindowModeForSettings(previous.windowMode),
                                                 previous.resolutionWidth, previous.resolutionHeight,
                                                 previous.verticalSync, restoreError);
        return false;
    }
    if (persist && !saveSettings(settings, error))
    {
        if (displayChanged)
        {
            std::string restoreError;
            m_engineApplication.applyDisplaySettings(engineWindowModeForSettings(previous.windowMode),
                                                     previous.resolutionWidth, previous.resolutionHeight,
                                                     previous.verticalSync, restoreError);
        }
        return false;
    }
    m_settings = settings;
    applyCurrentSettingsToActiveRuntime();
    if (previous.terrainSubdivision != settings.terrainSubdivision)
    {
        // A graphics quality preset changed the ground mesh; rebuild it (and its plants) on the next frame.
        m_outdoorGameView.reloadTerrainMaterials();
    }
    return true;
}

bool GameApplication::mutatorsLocked() const
{
    const RulesetOptions &options = m_gameSession.ruleset().options;
    return m_gameSession.coopSession() || m_pCoopSession->hosting() || m_pCoopSession->joining()
        || m_pCoopSession->joined() || options.difficultyLocked()
        || options.challengeMode != RulesetChallengeMode::None;
}

bool GameApplication::applyRulesetOptions(const RulesetOptions &options, std::string &error)
{
    const RulesetSelection &current = m_gameSession.ruleset();
    if (options.doomfall != current.options.doomfall && mutatorsLocked())
    {
        error = Engine::tr("Doomfall is locked in co-op, Nightmare and challenge games.");
        return false;
    }
    // Keep the adventure scenario, challenge, randomizer and any locked difficulty for this game.
    if ((current.options.difficultyLocked() && options.difficulty != current.options.difficulty)
        || options.challengeMode != current.options.challengeMode || options.randomizer != current.options.randomizer
        || options.scenario != current.options.scenario
        || !m_gameDataLoader.activeRuleset().offers(options))
    {
        error = Engine::tr("The {ruleset} ruleset does not allow that change.",
            {{"ruleset", m_gameDataLoader.activeRuleset().name}});
        return false;
    }
    // A party of one may become a solo run (docs/solo_action/README.md, "Converting a game"); a solo run stays one.
    const bool becomesSolo = options.soloRun && !current.options.soloRun;
    // The party in play is the scene's own copy while a map is loaded; the session keeps its own.
    std::optional<Party> &sessionParty = m_gameSession.partyState();
    Party *pLiveParty = m_pMapSceneRuntime != nullptr ? &m_pMapSceneRuntime->party()
        : sessionParty ? &*sessionParty : nullptr;
    if ((current.options.soloRun && !options.soloRun)
        || (becomesSolo && (pLiveParty == nullptr || pLiveParty->members().size() != 1)))
    {
        error = Engine::tr("Only a party of one adventurer can become a solo run.");
        return false;
    }

    m_gameSession.setRulesetOptions(options);
    if (becomesSolo)
    {
        // As a new solo run starts: the action bar filled from the member's spells.
        for (Party *pParty : {pLiveParty, sessionParty ? &*sessionParty : nullptr})
        {
            if (pParty != nullptr && pParty->members().size() == 1)
            {
                pParty->setSoloRun(true);
                makeSoloRunParty(*pParty);
            }
        }
    }
    return true;
}

void GameApplication::openMenuScreen(bool paused)
{
    if (m_pAssetFileSystem == nullptr)
    {
        return;
    }
    MainMenuScreen::Actions actions;
    actions.newGame = [this, paused]()
    {
        if (!ensureCommonGameDataLoaded())
        {
            return false;
        }

        openNewGameScreen(paused ? "gameplay_menu" : "main_menu");
        return true;
    };
    actions.quickGodLich = [this]()
    {
        // Development ([debug] quick_god_lich): the debug God Lich in a Standard game (Original scenario, no Doomfall)
        // on Enroth, which starts in New Sorpigal, without the New Game screen.
        constexpr uint32_t EnrothContinentId = 3;

        if (!ensureCommonGameDataLoaded())
        {
            return false;
        }

        NewGameOptions options = {};
        options.continentId = EnrothContinentId;
        options.preserveDebugLoadout = true;
        std::string error;

        // The character is built on the ruleset's tables, as the New Game screen builds it after choosing a continent.
        if (!activateRuleset(options.ruleset.id, error, options.ruleset.options.scenario))
        {
            std::cerr << "GameApplication: quick God Lich: " << error << '\n';
            return false;
        }

        return startNewSessionFromCharacterCreation({buildDebugGodLichCharacter(m_gameSession.data())}, options, true);
    };
    actions.loadGame = [this, paused]() { openLoadGameScreen(paused, paused ? "gameplay_menu" : "main_menu"); };
    actions.saveGame = [this]() { openSaveGameScreen(); };
    actions.multiplayer = [this, paused]()
    {
        if (paused)
        {
            openCoopMenuScreen();
        }
        else
        {
            m_openCoopMenuInGame = true;
        }
    };
    actions.quit = [this]() { requestApplicationQuit(); };
    actions.resume = [this]() { resumeMenuGameplay(); };
    actions.mainMenu = [this]() { openMainMenuScreen(); };
    actions.continueGame = [this](const std::filesystem::path &path)
    {
        const bool loaded = ensureCommonGameDataLoaded() && loadSessionFromPath(path);
        m_openCoopMenuInGame = m_openCoopMenuInGame && loaded;
        return loaded;
    };
    actions.applySettings = [this](const GameSettings &settings, bool persist, std::string &error)
    { return applyMenuSettings(settings, persist, error); };
    if (!paused)
    {
        actions.openMods = [this]() { openModsScreen(); };
        actions.refusedModCount = size_t(std::count_if(m_namedModCatalog.mods.begin(), m_namedModCatalog.mods.end(),
            [](const NamedModEntry &entry) { return entry.state == NamedModState::Refused; }));
        actions.modsRestartPending = modsChangedSinceStart();
        actions.restartForMods = [this]() { restartForMods(); };
        actions.lastLoadRefusal = [this]() { return m_lastLoadRefusal; };
    }
    std::string location = m_gameSession.currentMapFileName();
    if (const std::optional<MapAssetInfo> &map = m_gameDataLoader.getSelectedMap())
    {
        // In the interface language, as the journal's map title (issue #31).
        location = Engine::localizeMapName(map->map.name, map->map.fileName, true);
    }
    // The running clock: the session's copy is as old as the last save or load (issue #198).
    const int days = int(m_gameSession.liveGameMinutes()) / (24 * 60);
    const std::string date =
        Engine::tr("{world} - Day {day}",
                   {{"world", Engine::localizeKnown(m_activeWorldManifest.name)}, {"day", int64_t(days + 1)}});
    std::optional<MainMenuScreen::CurrentGame> currentGame;
    if (paused)
    {
        currentGame = MainMenuScreen::CurrentGame{m_gameSession.ruleset(), m_gameDataLoader.activeRuleset(), {},
            0, 0, mutatorsLocked(), m_gameSession.mapDoomfall()};
        const Party *pParty = m_pMapSceneRuntime != nullptr ? &m_pMapSceneRuntime->party()
            : m_gameSession.partyState() ? &*m_gameSession.partyState() : nullptr;
        if (pParty != nullptr)
        {
            currentGame->partySize = pParty->members().size();
            currentGame->hirelingCount = pParty->combatantCount() - pParty->members().size();
        }

        for (const ContentModManifest &mod : m_gameDataLoader.contentMods())
        {
            for (const ContentModSetting &setting : mod.settings)
            {
                MainMenuScreen::ModOption option = {};
                option.key = "mod_setting:" + mod.id + ":" + setting.id;
                const std::string context = "setting:" + setting.id;
                option.label = Engine::tr("{mod} - {setting}", {{"mod", mod.name},
                    {"setting", Engine::localizeOwned(setting.name, mod.id, context)}});
                option.initial = setting.initial;
                option.applied = setting.checked(m_gameSession.namedGlobalVar(option.key, setting.initial));
                option.draft = option.applied;
                if (setting.lootTypes)
                {
                    option.values = {Engine::tr("Off"), Engine::tr("Gold"), Engine::tr("Ground")};
                }
                else if (!setting.choices.empty())
                {
                    for (const std::string &choice : setting.choices)
                    {
                        option.values.push_back(Engine::localizeOwned(choice, mod.id, context));
                    }
                }
                else if (setting.maximum == 1)
                {
                    option.values = {Engine::tr("Off"), Engine::tr("On")};
                }
                else
                {
                    for (int i = 0; i <= setting.maximum; ++i)
                    {
                        option.values.push_back(std::to_string(i));
                    }
                }
                currentGame->modOptions.push_back(std::move(option));
            }
        }
        actions.applyModSetting = [this](const std::string &key, int value)
        {
            m_gameSession.setNamedGlobalVar(key, value);
            if (EventRuntimeState *pState = m_gameplayController.eventRuntimeState())
            {
                pState->namedGlobalVars[key] = value;
            }
            if (m_pMapSceneRuntime)
            {
                applyModLootFilter(m_pMapSceneRuntime->party(), m_gameSession, m_gameDataLoader);
            }
        };
        if (const RecentLootDrops *pRecentDrops = boundGameRules().items.recentLootDrops())
        {
            currentGame->recentLootDrops = pRecentDrops->drops();
        }
        actions.applyRuleset = [this](const RulesetOptions &options, std::string &error)
        { return applyRulesetOptions(options, error); };
    }
    if (!paused)
    {
        LoadGameScreen::startSaveScan();
    }
    std::unique_ptr<MainMenuScreen> pScreen =
        std::make_unique<MainMenuScreen>(*m_pAssetFileSystem, m_gameDataRepository, &m_gameAudioSystem, m_settings,
                                        std::move(actions), m_settingsMenuSection, paused, location, date,
                                        m_pUpdater.get(), std::move(currentGame));
    pScreen->prepareForFirstFrame();
    if (!paused && m_pUpdater)
    {
        // Reaching the main menu proves an updated version works (packaging/UPDATER_PLAN.md 8.2, health check).
        m_pUpdater->markHealthy(std::cout);
    }
    if (SDL_Window *pWindow = SDL_GetKeyboardFocus())
    {
        if (paused && SDL_GetWindowRelativeMouseMode(pWindow))
        {
            // The pause menu is a screen like the others (OY-677).
            placePointerAfterMouseLook(
                m_gameSession.gameplayScreenState().gameplayMouseLookState().pointer, pWindow, true);
        }

        SDL_SetWindowRelativeMouseMode(pWindow, false);
    }
    SDL_ShowCursor();
    if (!paused)
    {
        m_gameAudioSystem.setBackgroundMusicTrack(MainMenuMusicTrack);
        m_mainMenuRenderedFrameCount = 0;
        m_deferredMainMenuChildWarmupStage = m_mainMenuChildScreensPrepared ? 0 : 1;
    }
    m_screenManager.setActiveScreen(std::move(pScreen));
}

bool GameApplication::modsChangedSinceStart() const
{
    if (m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    const NamedModCatalog now = readNamedModCatalog(m_pAssetFileSystem->installedContentOptions().modsRoot);
    // A hint on every menu: the stamps alone. The check before a game starts (changedModsRefusal) reads the gameplay
    // bytes.
    return !modsFolderChanges(m_modsAtStart, modsFolderState(now)).empty()
        || !changedActiveMods(m_modsAtStart, now.modsRoot, false).empty();
}

std::string GameApplication::changedModsRefusal() const
{
    if (m_pAssetFileSystem == nullptr || m_modsAtStart.fileStamps.empty())
    {
        return {};
    }

    const std::vector<std::string> changed =
        changedActiveMods(m_modsAtStart, m_pAssetFileSystem->installedContentOptions().modsRoot);

    if (changed.empty())
    {
        return {};
    }

    std::cerr << "Mods: the files of " << changed.front() << " changed since this start; a restart reads them\n";
    return Engine::tr("The mod {mod} changed since the game started. Restart the game to play.",
        {{"mod", contentModName(changed.front())}});
}

void GameApplication::restartForMods()
{
    // Where the game cannot start itself, Restart is Quit: the player starts it again.
    m_restartRequested = gameCanRestartItself();
    requestApplicationQuit();
}

void GameApplication::openModsScreen()
{
    if (m_pAssetFileSystem == nullptr)
    {
        return;
    }

    ModsScreen::Setup setup;
    setup.modsRoot = m_pAssetFileSystem->installedContentOptions().modsRoot;
    setup.savesFolder = "saves";
    setup.startCatalog = m_namedModCatalog;
    setup.startState = m_modsAtStart;
    NamedModResolveContext context;
    std::string error;

    if (collectNamedModResolveContext(*m_pAssetFileSystem, context, error))
    {
        setup.resolveContext = std::move(context);
    }
    else
    {
        std::cerr << "Mods: the next start's refusals cannot be foreseen: " << error << '\n';
    }

    setup.back = [this]() { openMainMenuScreen(); };
    setup.restart = [this]() { restartForMods(); };
    // Told once: the interrupted publications this start finished or undid.
    setup.recoveries = std::move(m_modRecoveries);
    m_modRecoveries.clear();
    std::unique_ptr<ModsScreen> pScreen =
        std::make_unique<ModsScreen>(*m_pAssetFileSystem, &m_gameAudioSystem, std::move(setup));
    m_screenManager.setActiveScreen(std::move(pScreen));
}

void GameApplication::openCoopMenuScreen()
{
    if (m_pAssetFileSystem == nullptr || m_pMapSceneRuntime == nullptr)
    {
        return;
    }

    CoopMenuScreen::Actions actions;
    actions.state = [this]()
    {
        CoopMenuScreen::State state;
        state.hosting = m_pCoopSession->hosting();
        state.joined = m_pCoopSession->joined();
        state.joining = m_pCoopSession->joining();
        state.hostName = m_pCoopSession->hostName();
        state.hostPort = m_pCoopSession->hostPort();
        state.hostCode = m_pCoopSession->hostCode();
        state.hostAsksLobby = m_pCoopSession->hostAsksLobby();
        state.notice = m_pCoopSession->lastNotice();
        state.ownCharacter = m_pCoopSession->playerName(m_pCoopSession->ownPlayer());
        state.ownRules = coopRulesText(m_gameSession.ruleset());
        // The address this machine has towards the rest of its network; nothing is sent to find it.
        const uint32_t nowMs = Engine::netNowMilliseconds();

        if (!m_coopLocalAddressKnown || nowMs - m_coopLocalAddressAtMs >= 5000)
        {
            m_coopLocalAddressHost = Engine::localAddressTowards(Engine::NetAddress{0x08080808u, 53}).host;
            m_coopLocalAddressAtMs = nowMs;
            m_coopLocalAddressKnown = true;
        }

        Engine::NetAddress local = {};
        local.host = m_coopLocalAddressHost;
        local.port = uint16_t(state.hostPort);
        state.localAddress = local.host != 0 ? Engine::toString(local) : std::string();

        // The usual port goes without saying.
        if (const std::string usualPort = ":" + std::to_string(Coop::DefaultPort);
            state.localAddress.ends_with(usualPort))
        {
            state.localAddress.resize(state.localAddress.size() - usualPort.size());
        }

        if (state.hosting || state.joined)
        {
            // This player as the others see it: the member that stands for its party.
            const Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
            const size_t memberCount = pParty != nullptr ? pParty->members().size() : 0;
            state.avatarMember =
                m_pCoopSession->ownAvatarMember() < memberCount ? m_pCoopSession->ownAvatarMember() : 0;
            const Character *pMember = pParty != nullptr ? pParty->member(state.avatarMember) : nullptr;

            if (pMember != nullptr)
            {
                state.players.push_back(pMember->name + " ("
                    + Engine::localizeKnown(displayClassName(pMember->className), "class") + " "
                    + std::to_string(pMember->level) + ") - " + Engine::tr("you"));
            }

            for (size_t index = 0; index < memberCount; ++index)
            {
                const Character &member = pParty->members()[index];
                state.ownMembers.push_back(
                    member.name + " (" + Engine::localizeKnown(displayClassName(member.className), "class") + ")");
            }

            for (const CoopSession::OtherPlayer &player : m_pCoopSession->otherPlayers())
            {
                state.players.push_back(player.name + " ("
                    + Engine::localizeKnown(displayClassName(player.className), "class") + " "
                    + std::to_string(player.level) + ")"
                    + (player.id == LocalPlayer ? " - " + Engine::tr("the host") : std::string())
                    + (player.away ? " - " + Engine::tr("away") : player.loadingMap
                            ? " - " + Engine::tr("loading the map") : std::string()));
            }
        }

        if (const std::optional<CoopSession::AwayFrom> &away = m_pCoopSession->awayFrom())
        {
            state.away = true;
            state.awayHostName = away->hostName;
            state.awayCanReturn = away->route.kind != CoopSession::JoinRoute::Kind::Other;
        }

        return state;
    };
    actions.host = [this](const std::string &name, const std::string &lobby, const std::string &password,
        std::string &error)
    {
        m_pCoopSession->setHostPassword(password);
        return m_pCoopSession->host(Coop::DefaultPort, error, name, lobby);
    };
    actions.joinPassword = [this](const std::string &password) { m_pCoopSession->setJoinPassword(password); };
    actions.setAvatar = [this](size_t member) { setCoopAvatarMember(member); };
    // Joins through `join`, with the character file of that name when one is given: read first, so that a character
    // that cannot go along opens no connection.
    const auto joinAs = [this](const std::string &character, std::string &error, const std::function<bool()> &join)
    {
        std::filesystem::path path;
        std::optional<CharacterFile> file;

        if (!character.empty())
        {
            file = m_pCoopSession->readJoinCharacter(character, path, error);

            if (!file)
            {
                return false;
            }
        }

        if (!join())
        {
            return false;
        }

        if (file)
        {
            m_pCoopSession->setJoinCharacter(std::move(*file), std::move(path));
        }

        return true;
    };
    actions.joinAddress = [this, joinAs](const std::string &address, const std::string &character,
        std::string &error)
    {
        return joinAs(character, error, [&]() { return m_pCoopSession->join(address, error); });
    };
    actions.joinCode = [this, joinAs](const std::string &lobby, const std::string &code,
        const std::string &character, std::string &error)
    {
        return joinAs(character, error, [&]() { return m_pCoopSession->joinByCode(lobby, code, error); });
    };
    actions.leave = [this]() { m_pCoopSession->leave(); };
    actions.stepOut = [this](std::string &error) { return m_pCoopSession->stepOut(std::nullopt, error); };
    actions.stepBack = [this](std::string &error) { return m_pCoopSession->stepBack(error); };
    actions.forgetAway = [this]() { m_pCoopSession->forgetAwaySession(); };
    actions.saveCharacter = [this](const std::string &name, std::string &error)
    {
        const Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer);
        const std::optional<std::filesystem::path> path = characterFilePath(name);

        if (pParty == nullptr || !path)
        {
            error = Engine::tr("That is no name for a file");
            return false;
        }

        CharacterFile file = makeCharacterFile(pParty->snapshot(), m_gameSession.ruleset(),
            m_gameDataLoader.contentMods());
        return writeCharacterFile(*path, file, error);
    };
    actions.keepWorld = [this](const std::string &name, std::string &error)
    {
        return m_pCoopSession->keepWorldCopy(name, false, error);
    };
    actions.back = [this]() { openPauseMenuScreen(); };
    actions.resume = [this]() { resumeMenuGameplay(); };
    actions.builtInLobby = std::string(Coop::DefaultLobbyAddress);
    actions.remembered = CoopMenuScreen::Remembered{
        .sessionName = m_settings.coopSessionName,
        .lobbyAddress = m_settings.coopLobbyAddress,
        .localNetworkOnly = m_settings.coopLocalNetworkOnly,
        .hostAddress = m_settings.coopHostAddress,
        .joinTab = m_settings.coopJoinTab,
        .hostPassword = m_settings.coopHostPassword,
    };
    actions.remember = [this](const CoopMenuScreen::Remembered &remembered)
    {
        if (remembered.sessionName == m_settings.coopSessionName
            && remembered.lobbyAddress == m_settings.coopLobbyAddress
            && remembered.localNetworkOnly == m_settings.coopLocalNetworkOnly
            && remembered.hostAddress == m_settings.coopHostAddress && remembered.joinTab == m_settings.coopJoinTab
            && remembered.hostPassword == m_settings.coopHostPassword)
        {
            return;
        }

        m_settings.coopSessionName = remembered.sessionName;
        m_settings.coopLobbyAddress = remembered.lobbyAddress;
        m_settings.coopLocalNetworkOnly = remembered.localNetworkOnly;
        m_settings.coopHostAddress = remembered.hostAddress;
        m_settings.coopJoinTab = remembered.joinTab;
        m_settings.coopHostPassword = remembered.hostPassword;
        std::string error;
        saveSettings(m_settings, error);
    };
    m_screenManager.setActiveScreen(
        std::make_unique<CoopMenuScreen>(*m_pAssetFileSystem, std::move(actions), &m_gameAudioSystem));
}

void GameApplication::openSaveGameScreen()
{
    if (m_pAssetFileSystem == nullptr || m_pMapSceneRuntime == nullptr)
    {
        return;
    }
    std::unique_ptr<LoadGameScreen> pScreen = std::make_unique<LoadGameScreen>(
        *m_pAssetFileSystem, m_gameSession.data(), LoadGameScreen::LoadAction{}, [this]() { openPauseMenuScreen(); },
        true, &m_gameAudioSystem);
    std::string location = m_gameSession.currentMapFileName();
    if (const std::optional<MapAssetInfo> &map = m_gameDataLoader.getSelectedMap())
    {
        location = map->map.name;
    }
    pScreen->configureSave(
        [this](const std::filesystem::path &path, const std::string &name)
        {
            if (!quickSaveToPath(path, name, m_menuSavePreviewBmp))
            {
                return false;
            }
            resumeMenuGameplay();
            return true;
        },
        location, m_gameSession.liveGameMinutes(), m_menuSavePreviewBmp, saveFoodCost());
    pScreen->configureCurrentPlaythrough(
        m_gameSession.playthroughStatistics().playthroughId(),
        m_gameSession.playthroughStatistics().lifetime().playedSeconds,
        m_gameSession.playthroughStatistics().timeline().playedSeconds,
        m_gameSession.playthroughStatistics().party());
    pScreen->configureSortOrder(m_settings.saveListNewestFirst, [this](bool newestFirst)
        {
            m_settings.saveListNewestFirst = newestFirst;
            std::string error;

            if (!saveSettings(m_settings, error))
            {
                std::cerr << "GameApplication: failed to write settings.ini: " << error << '\n';
            }
        });
    m_screenManager.setActiveScreen(std::move(pScreen));
}

void GameApplication::openLoadGameScreen(bool returnToGameplayMenu, const std::string &source)
{
    if (m_pAssetFileSystem == nullptr)
    {
        return;
    }

    if (!ensureCommonGameDataLoaded())
    {
        return;
    }

    GAMEPLAY_DEBUG_TRACE(
        "load_game_screen_opened source=\"" + source + "\""
        + " return_to_gameplay_menu=" + (returnToGameplayMenu ? "true" : "false"));

    std::unique_ptr<LoadGameScreen> pScreen = std::make_unique<LoadGameScreen>(
        *m_pAssetFileSystem, m_gameSession.data(),
        [this](const std::filesystem::path &path, const std::string &digest)
        { return loadSessionFromPath(path, digest); },
        [this, returnToGameplayMenu]()
        {
            if (returnToGameplayMenu)
            {
                openPauseMenuScreen();
            }
            else
            {
                openMainMenuScreen();
            }
        },
        returnToGameplayMenu, &m_gameAudioSystem,
        returnToGameplayMenu ? boundGameRules().experience.loadWarning().value_or("") : std::string());

    if (returnToGameplayMenu)
    {
        pScreen->configureCurrentPlaythrough(
            m_gameSession.playthroughStatistics().playthroughId(),
            m_gameSession.playthroughStatistics().lifetime().playedSeconds,
            m_gameSession.playthroughStatistics().timeline().playedSeconds,
        m_gameSession.playthroughStatistics().party());
    }
    // A save is compared with the mods of this start; the folder as it is now says what is installed and on.
    LoadGameScreen::ContentMods contentMods;
    contentMods.current = m_gameDataLoader.contentModSaveRecord().mods;
    contentMods.selectPath = std::exchange(m_pendingUpgradeSave, {});
    if (!m_pCoopSession || (!m_pCoopSession->hosting() && !m_pCoopSession->joining() && !m_pCoopSession->joined()))
    {
        contentMods.pMounted = &m_gameDataLoader.contentMods();
    }
    contentMods.refused = refusedContentMods();
    contentMods.previewChange = [this](GameSaveData save)
    {
        LoadGameScreen::ModChangePreview preview;
        renumberSavedMods(save, m_gameDataLoader.contentModSaveRecord().mods, m_gameDataLoader.contentMods());

        if (const std::optional<ContentModSetChange> change = contentModSetChange(save))
        {
            const auto name = [this, names = save](const std::string &id) { return savedContentModName(names, id); };

            if (change->problem)
            {
                preview.problem = contentModChangeProblemText(*change->problem, name);
                return preview;
            }

            const ModSaveChangeReport report = changeSaveContentMods(save, *change);
            preview.notes = contentModChangeNotes(*change, report, name, [this](const std::string &file)
                {
                    const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(file);
                    return pMap != nullptr ? Engine::localizeMapName(pMap->name, pMap->fileName) : file;
                });
        }

        return preview;
    };
    const NamedModCatalog folder = readNamedModCatalog(m_pAssetFileSystem->installedContentOptions().modsRoot);

    for (const NamedModEntry &entry : folder.mods)
    {
        contentMods.names[entry.id] = entry.contentManifest ? entry.contentManifest->name
            : entry.manifest                                ? entry.manifest->name
                                                            : entry.id;
        const bool listed =
            std::find(folder.enabledIds.begin(), folder.enabledIds.end(), entry.id) != folder.enabledIds.end();
        const NamedModEntry *pAtStart = m_namedModCatalog.find(entry.id);
        const bool onNow = std::any_of(contentMods.current.begin(), contentMods.current.end(),
            [&entry](const SavedContentMod &mod) { return mod.id == entry.id; });
        contentMods.installed[entry.id] = !listed ? InstalledModState::Off
            : onNow                               ? InstalledModState::On
            : pAtStart != nullptr && pAtStart->state == NamedModState::Refused ? InstalledModState::Refused
                                                                                : InstalledModState::OnNextStart;
    }

    contentMods.lastLoadRefusal = [this]() { return m_lastLoadRefusal; };
    contentMods.allowChangedFiles = allowsChangedContentMods(m_settings, m_pCoopSession.get());

    if (!returnToGameplayMenu)
    {
        contentMods.openMods = [this]() { openModsScreen(); };
        // Restore mods (ContentModArchive.h), then the restart as the Mods screen offers it.
        contentMods.modsRoot = m_pAssetFileSystem->installedContentOptions().modsRoot;
        contentMods.savesFolder = "saves";
        contentMods.restart = [this]() { restartForMods(); };
    }

    pScreen->configureContentMods(std::move(contentMods));
    pScreen->configureSortOrder(m_settings.saveListNewestFirst, [this](bool newestFirst)
        {
            m_settings.saveListNewestFirst = newestFirst;
            std::string error;

            if (!saveSettings(m_settings, error))
            {
                std::cerr << "GameApplication: failed to write settings.ini: " << error << '\n';
            }
        });


    if (!m_mainMenuChildScreensPrepared)
    {
        pScreen->prepareForFirstFrame();
    }

    m_screenManager.setActiveScreen(std::move(pScreen));
}

void GameApplication::openNewGameScreen(const std::string &source)
{
    if (m_pAssetFileSystem == nullptr)
    {
        return;
    }

    if (!ensureCommonGameDataLoaded())
    {
        return;
    }

    // A mod that is on changed since this start: the title menu, which asks for a restart, instead of a new game.
    if (!changedModsRefusal().empty())
    {
        openMainMenuScreen();
        return;
    }

    GAMEPLAY_DEBUG_TRACE("new_game_screen_opened source=\"" + source + "\"");

    std::unique_ptr<NewGameScreen> pScreen = std::make_unique<NewGameScreen>(
        *m_pAssetFileSystem,
        &m_gameAudioSystem,
        m_gameSession.data(),
        m_settings.newGameGodLich,
        IncludeGodLichCharacterCreationCandidate,
        m_settings.allowIncompleteCharacterCreation,
        [this](const std::vector<Character> &characters, const NewGameOptions &options)
        {
            // The mods changed while the party was made: no game starts with files this start did not mount.
            if (!changedModsRefusal().empty())
            {
                openMainMenuScreen();
                return;
            }

            startNewSessionFromCharacterCreation(characters, options, true);
        },
        [this](const RulesetSelection &ruleset, std::string &error)
        {
            return activateRuleset(ruleset.id, error, ruleset.options.scenario);
        },
        [this]()
        {
            openMainMenuScreen();
        });
    pScreen->configureSavedStarts(savedStartFolder(), &m_gameDataLoader.contentMods());

    if (!m_mainMenuChildScreensPrepared)
    {
        pScreen->prepareForFirstFrame();
    }

    // The main menu's track plays on, looping, through the continent choice and party creation; from a game in
    // progress the map's or the battle music gives way to it at once.
    if (m_gameAudioSystem.currentBackgroundMusicTrack() != MainMenuMusicTrack)
    {
        m_gameAudioSystem.stopBackgroundMusicImmediate();
    }

    m_gameAudioSystem.setBackgroundMusicTrack(MainMenuMusicTrack);
    m_screenManager.setActiveScreen(std::move(pScreen));
}

// The active world's continent: its start map's in bolster_maps.txt (MM8 Jadame 1, MM7 Antagarich 2, MM6 Enroth 3,
// MM9 Chedian 5, and a new world's own).
std::optional<uint32_t> GameApplication::activeWorldContinentId() const
{
    const MapStatsEntry *pStartMap =
        m_gameDataLoader.getMapStats().findByFileName(m_activeWorldManifest.start.mapFileName);

    if (pStartMap == nullptr || pStartMap->id < 0)
    {
        return std::nullopt;
    }

    const MergedBolsterMapEntry *pBolsterMap =
        m_gameDataLoader.getMergedBolsterMapTable().findById(uint32_t(pStartMap->id));

    if (pBolsterMap == nullptr || pBolsterMap->continent == 0)
    {
        return std::nullopt;
    }

    return pBolsterMap->continent;
}

std::optional<GameApplication::MapStartDestination> GameApplication::resolveContinentStartDestination(
    uint32_t continentId) const
{
    const MergedContinentSettingEntry *pContinentSetting =
        m_gameDataLoader.getMergedContinentSettingTable().findById(continentId);

    if (pContinentSetting == nullptr || trimCopy(pContinentSetting->deathMap1).empty())
    {
        return std::nullopt;
    }

    return MapStartDestination{
        .mapFileName = normalizedDeathMapName(pContinentSetting->deathMap1),
        .start = DebugMapJumpStart{
            .x = pContinentSetting->deathMap1X,
            .y = pContinentSetting->deathMap1Y,
            .z = pContinentSetting->deathMap1Z,
            .directionYawUnits = pContinentSetting->deathMap1Direction,
        },
    };
}

GameApplication::MapStartDestination GameApplication::resolveStartupDestination() const
{
    if (!m_config.startupMapFileOverride.empty())
    {
        return MapStartDestination{.mapFileName = m_config.startupMapFileOverride};
    }

    if (!m_settings.startMapFile.empty())
    {
        return MapStartDestination{.mapFileName = m_settings.startMapFile};
    }

    const std::string manifestStartMap = m_activeWorldManifest.start.mapFileName.empty()
        ? DefaultStartupMapFile
        : m_activeWorldManifest.start.mapFileName;

    const std::optional<uint32_t> continentId = activeWorldContinentId();

    if (continentId.has_value())
    {
        const std::optional<MapStartDestination> continentStart =
            resolveContinentStartDestination(*continentId);

        if (continentStart.has_value() && sameMapFileName(continentStart->mapFileName, manifestStartMap))
        {
            return *continentStart;
        }
    }

    return MapStartDestination{.mapFileName = manifestStartMap};
}

std::string GameApplication::resolveStartupMapFile() const
{
    return resolveStartupDestination().mapFileName;
}

void GameApplication::applyMapStartDestination(const MapStartDestination &destination)
{
    if (!destination.start.has_value())
    {
        return;
    }

    if (!destination.mapFileName.empty()
        && !sameMapFileName(destination.mapFileName, m_gameSession.currentMapFileName()))
    {
        return;
    }

    const DebugMapJumpStart &start = *destination.start;

    if (m_pMapSceneRuntime != nullptr
        && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        && m_pOutdoorPartyRuntime != nullptr)
    {
        m_pOutdoorPartyRuntime->teleportTo(
            static_cast<float>(start.x),
            static_cast<float>(start.y),
            static_cast<float>(start.z));
    }
    else if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->partyRuntime().teleportPartyPosition(
            static_cast<float>(start.x),
            static_cast<float>(start.y),
            static_cast<float>(start.z));
    }

    const int32_t normalizedYawUnits = ((start.directionYawUnits % 2048) + 2048) % 2048;
    const int32_t directionDegrees = normalizedYawUnits * 360 / 2048;
    const float yawRadians = mapMoveHeadingDegreesToYawRadians(directionDegrees);

    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        m_outdoorGameView.setCameraAngles(yawRadians, m_outdoorGameView.cameraPitchRadians());
    }
    else if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        m_indoorRenderer.setCameraAngles(yawRadians, m_indoorRenderer.cameraPitchRadians());
    }
}

bool GameApplication::startNewSession(std::optional<uint32_t> rosterId, bool initializeView)
{
    if (m_pAssetFileSystem == nullptr)
    {
        std::cerr << "GameApplication: startNewSession has no asset filesystem\n";
        return false;
    }

    std::string rulesetError;
    // Seeded and startup parties play the Standard rules unless --ruleset chose others.
    const std::string &rulesetText = m_config.startupRuleset;
    const size_t rulesetSeparator = rulesetText.find(':');
    RulesetSelection ruleset = {};
    ruleset.id = rulesetText.empty() ? StandardRulesetId : rulesetText.substr(0, rulesetSeparator);
    const std::optional<RulesetDefinition> definition =
        loadRulesetDefinition(*m_pAssetFileSystem, ruleset.id, rulesetError);
    if (!definition)
    {
        std::cerr << "GameApplication: startNewSession failed to load common gameplay data: " << rulesetError << '\n';
        return false;
    }

    ruleset.options = definition->defaultOptions();

    if (rulesetSeparator != std::string::npos
        && (!applyRulesetOptionIds(std::string_view(rulesetText).substr(rulesetSeparator + 1), ruleset.options)
            || !definition->offers(ruleset.options)))
    {
        std::cerr << "GameApplication: the " << definition->name
                  << " ruleset does not offer --ruleset " << rulesetText << '\n';
        return false;
    }

    if (!activateRuleset(ruleset.id, rulesetError, ruleset.options.scenario))
    {
        std::cerr << "GameApplication: " << rulesetError << '\n';
        return false;
    }

    m_gameAudioSystem.stopBackgroundMusicImmediate();
    m_screenManager.setActiveScreen(nullptr);
    m_gameSession.gameplayScreenRuntime().clearSharedUiRuntime();
    shutdownRenderer();
    m_gameSession.clear();
    m_gameSession.clearCurrentSavePath();
    m_gameSession.setRuleset(ruleset);
    m_gameSession.setRandomRootSeed(freshRandomRootSeed());
    m_gameSession.setCurrentSceneKind(SceneKind::Outdoor);
    const MapStartDestination startupDestination = resolveStartupDestination();
    m_gameSession.setCurrentMapFileName(startupDestination.mapFileName);
    m_gameSession.playthroughStatistics().beginNewPlaythrough(
        worldIdOfMap(startupDestination.mapFileName), ruleset.id, statisticsDifficulty(ruleset),
        statisticsChallengeMode(ruleset));
    // The debug quick start (a roster party or the configured start, without character creation).
    m_gameSession.playthroughStatistics().markAssisted(std::string(Engine::trNoop("debug start")));
    m_playthroughStatisticsMap.clear();

    const bool shouldSeedParty = rosterId.has_value() || m_settings.preseedParty;
    std::optional<uint32_t> effectiveRosterId = rosterId;

    if (!effectiveRosterId.has_value() && m_settings.preseedParty && m_settings.partySeedRosterId != 0)
    {
        effectiveRosterId = m_settings.partySeedRosterId;
    }

    if (shouldSeedParty)
    {
        Party &party = ensureSessionPartyState();
        const RosterEntry *pRosterEntry =
            effectiveRosterId.has_value() ? m_gameDataLoader.getRosterTable().get(*effectiveRosterId) : nullptr;

        seedSimulatedPartyFromRoster(
            party,
            m_gameDataLoader.getRosterTable(),
            effectiveRosterId.has_value() && pRosterEntry != nullptr ? effectiveRosterId : std::nullopt);
        seedDebugWandsIntoParty(party, m_gameDataLoader.getItemTable());
        setDebugTownPortalUnlocks(party, true);
        // The ruleset's own start (MAW's challenge modes), as a new game from the menu gets it (audit CHM-5).
        party.setRules(m_gameSession.rulesetGameRules());
        party.rules().experience.prepareNewParty(party);
    }

    // A debug start with the `solo` option keeps the first of its party, with a filled action bar, as a solo run from
    // the New Game screen has.
    if (ruleset.options.soloRun)
    {
        makeSoloRunParty(ensureSessionPartyState());
        giveSoloRunStartScrolls(ensureSessionPartyState());
    }

    if (!loadNewGameSessionMap(initializeView))
    {
        std::cerr
            << "GameApplication: startNewSession failed to load configured startup map "
            << m_gameSession.currentMapFileName()
            << '\n';

        const std::string fallbackStartupMapFile = m_activeWorldManifest.start.mapFileName.empty()
            ? DefaultStartupMapFile
            : m_activeWorldManifest.start.mapFileName;

        if (m_gameSession.currentMapFileName() != fallbackStartupMapFile)
        {
            m_gameSession.setCurrentMapFileName(fallbackStartupMapFile);

            if (loadNewGameSessionMap(initializeView))
            {
                // Use the world manifest startup map when the configured one cannot be loaded.
                std::cerr
                    << "GameApplication: startNewSession fell back to world startup map "
                    << fallbackStartupMapFile
                    << '\n';
            }
            else
            {
                std::cerr
                    << "GameApplication: startNewSession fallback startup map also failed "
                    << fallbackStartupMapFile
                    << '\n';
                openMainMenuScreen();
                return false;
            }
        }
        else
        {
            std::cerr << "GameApplication: startNewSession default startup map failed without fallback\n";
            openMainMenuScreen();
            return false;
        }
    }

    if (m_pMapSceneRuntime == nullptr)
    {
        std::cerr
            << "GameApplication: startNewSession expected active scene runtime after startup map load, but none exists\n";
        openMainMenuScreen();
        return false;
    }

    applyCurrentSettingsToActiveRuntime();
    applyMapStartDestination(startupDestination);
    applyStartupDebugSettingsToActiveRuntime();

    synchronizeSessionFromRuntime();
    return true;
}

bool GameApplication::startNewSessionFromCharacterCreation(
    const std::vector<Character> &characters,
    bool initializeView)
{
    return startNewSessionFromCharacterCreation(characters, NewGameOptions{}, initializeView);
}

bool GameApplication::startNewSessionFromCharacterCreation(
    const std::vector<Character> &characters,
    const NewGameOptions &options,
    bool initializeView)
{
    if (m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    // A new game is this player's own, not the host's world: a guest leaves the session first, as before a load
    // (the new world would otherwise be built as a copy without monsters' minds or scripts, and leaving would write
    // the new party into the old game's save).
    if (m_pCoopSession != nullptr && (m_pCoopSession->joined() || m_pCoopSession->joining()))
    {
        m_pCoopSession->leaveAtOnce();
    }

    std::string rulesetError;

    if (!activateRuleset(options.ruleset.id, rulesetError, options.ruleset.options.scenario))
    {
        std::cerr << "GameApplication: startNewSessionFromCharacterCreation: " << rulesetError << '\n';
        return false;
    }

    if (!m_gameDataLoader.activeRuleset().offers(options.ruleset.options))
    {
        std::cerr << "GameApplication: the " << m_gameDataLoader.activeRuleset().name
                  << " ruleset does not offer the chosen options\n";
        return false;
    }

    const uint32_t continentId = options.continentId;
    const bool preserveDebugLoadout = options.preserveDebugLoadout;

    m_gameAudioSystem.stopBackgroundMusicImmediate();
    m_screenManager.setActiveScreen(nullptr);
    const MergedContinentSettingEntry *pStartContinent =
        continentId != 0 ? m_gameDataLoader.getMergedContinentSettingTable().findById(continentId) : nullptr;
    beginLoadingOverlay(LoadingOverlayScreen::Presentation::Fullscreen,
        pStartContinent != nullptr ? pStartContinent->deathMap1 : std::string());
    m_gameSession.gameplayScreenRuntime().clearSharedUiRuntime();
    shutdownRenderer();
    m_gameSession.clear();
    m_gameSession.clearCurrentSavePath();
    m_gameSession.setRuleset(options.ruleset);
    m_gameSession.setRandomRootSeed(freshRandomRootSeed());
    m_gameSession.setCurrentSceneKind(SceneKind::Outdoor);
    const std::optional<MapStartDestination> continentStartDestination =
        continentId != 0 ? resolveContinentStartDestination(continentId) : std::nullopt;
    const MapStartDestination startupDestination =
        continentStartDestination.value_or(resolveStartupDestination());
    m_gameSession.playthroughStatistics().beginNewPlaythrough(
        worldIdOfMap(startupDestination.mapFileName), options.ruleset.id, statisticsDifficulty(options.ruleset),
        statisticsChallengeMode(options.ruleset));

    if (options.preserveDebugLoadout)
    {
        m_gameSession.playthroughStatistics().markAssisted(std::string(Engine::trNoop("god lich party")));
    }

    m_playthroughStatisticsMap.clear();
    const MergedContinentSettingEntry *pContinentSetting =
        continentId != 0 ? m_gameDataLoader.getMergedContinentSettingTable().findById(continentId) : nullptr;
    GAMEPLAY_DEBUG_TRACE(
        "new_game_starting continent_id=" + std::to_string(continentId)
        + " ruleset=\"" + options.ruleset.id + "\""
        + " continent_note=\"" + (pContinentSetting != nullptr ? pContinentSetting->note : std::string()) + "\""
        + " map=\"" + startupDestination.mapFileName + "\""
        + " start_override=" + (startupDestination.start.has_value() ? "true" : "false")
        + " member_count=" + std::to_string(characters.size()));
    m_gameSession.setCurrentMapFileName(startupDestination.mapFileName);
    PartySeed seed = {};
    seed.gold = 200;
    seed.food = 5;
    // Starting spellbooks use the book design of the continent the party starts on.
    const MapStatsEntry *pStartMap = m_gameDataLoader.getMapStats().findByFileName(startupDestination.mapFileName);
    const std::string startWorldId = pStartMap != nullptr ? pStartMap->worldId : std::string();

    // A solo run is a party of one: the first adventurer (the New Game screen offers it for one; a direct start with
    // the `solo` option keeps the first of its party).
    const size_t memberCount = options.ruleset.options.soloRun ? std::min<size_t>(1, characters.size())
                                                               : characters.size();

    for (const Character &character : std::span(characters).first(memberCount))
    {
        seed.members.push_back(
            buildFreshCreatedCharacter(
                character,
                m_gameDataLoader.getClassMultiplierTable(),
                m_gameDataLoader.getItemTable(),
                m_gameDataLoader.getStandardItemEnchantTable(),
                m_gameDataLoader.getSpecialItemEnchantTable(),
                startWorldId,
                preserveDebugLoadout));
    }

    Party &sessionParty = ensureSessionPartyState();
    sessionParty.seed(seed);
    // Seeding leaves a party on Standard's rules: the ruleset's own start (MAW's challenge modes: 5000 gold, bonus
    // experience) needs the session's rules back first.
    sessionParty.setRules(m_gameSession.rulesetGameRules());
    sessionParty.rules().experience.prepareNewParty(sessionParty);

    // A solo run starts with its action bar filled from what the character can do, and its travel scrolls.
    if (options.ruleset.options.soloRun)
    {
        makeSoloRunParty(sessionParty);
        giveSoloRunStartScrolls(sessionParty);
    }
    else if (options.loneHero && !options.ruleset.isStandard())
    {
        makeLoneHeroParty(sessionParty);
    }

    setDebugTownPortalUnlocks(sessionParty, false);
    pumpLoadingOverlayAnimation();

    if (!loadNewGameSessionMap(initializeView))
    {
        cancelLoadingOverlay();
        openMainMenuScreen();
        return false;
    }

    // A continent may start indoors (Chedian: Ravensford's training camp, a BLV).
    if (m_pMapSceneRuntime == nullptr)
    {
        cancelLoadingOverlay();
        openMainMenuScreen();
        return false;
    }

    pumpLoadingOverlayAnimation();
    applyCurrentSettingsToActiveRuntime();
    applyMapStartDestination(startupDestination);
    synchronizeSessionFromRuntime();
    GAMEPLAY_DEBUG_TRACE(
        "new_game_started continent_id=" + std::to_string(continentId)
        + " continent_note=\"" + (pContinentSetting != nullptr ? pContinentSetting->note : std::string()) + "\""
        + " map=\"" + m_gameSession.currentMapFileName() + "\""
        + " party=("
        + (m_gameSession.activeWorldRuntime() != nullptr
            ? std::to_string(m_gameSession.activeWorldRuntime()->partyX())
                + "," + std::to_string(m_gameSession.activeWorldRuntime()->partyY())
                + "," + std::to_string(m_gameSession.activeWorldRuntime()->partyFootZ())
            : std::string("0,0,0"))
        + ")");
    GAMEPLAY_DEBUG_TRACE_BLOCK(
        tracePartySnapshot(
            "new_game_started",
            sessionParty.snapshot(),
            &m_gameDataLoader.getItemTable());
    );
    reachLoadingProgress(LoadingSessionFraction);
    completeLoadingOverlay();

    // The new game's first autosave, as MM8 and MMerge make one; it is written once a frame has rendered for its
    // preview (OY-345). The Noop renderer (headless runs) never renders one.
    if (bgfx::getRendererType() != bgfx::RendererType::Noop)
    {
        if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
        {
            pWorldRuntime->requestTravelAutosave();
        }
    }

    return true;
}

bool GameApplication::loadSessionFromPath(const std::filesystem::path &path, const std::string &approvedDigest)
{
    if (quickLoadFromPath(path, true, approvedDigest))
    {
        m_screenManager.setActiveScreen(nullptr);
        return true;
    }

    return false;
}

void GameApplication::requestApplicationQuit() const
{
    SDL_Event event = {};
    event.type = SDL_EVENT_QUIT;
    SDL_PushEvent(&event);
}

void GameApplication::reportQuickSaveStatus(const std::string &status)
{
    if (EventRuntimeState *pEventRuntimeState = m_gameplayController.eventRuntimeState())
    {
        pEventRuntimeState->lastActivationResult = status;
    }
}

void GameApplication::requestScreenshotFile()
{
    SDL_Time now = 0;
    SDL_DateTime localTime = {};

    if (!SDL_GetCurrentTime(&now) || !SDL_TimeToDateTime(now, &localTime, true))
    {
        std::cerr << "Screenshot failed: no local time: " << SDL_GetError() << '\n';
        return;
    }

    // Local time to the millisecond, so files sort by date and quick presses do not overwrite each other.
    std::ostringstream name;
    name << std::setfill('0') << std::setw(4) << localTime.year << '-' << std::setw(2) << localTime.month << '-'
         << std::setw(2) << localTime.day << '_' << std::setw(2) << localTime.hour << '-' << std::setw(2)
         << localTime.minute << '-' << std::setw(2) << localTime.second << '_' << std::setw(3)
         << localTime.nanosecond / 1000000 << ".png";
    m_screenshotCaptureService.requestCapture(
        std::filesystem::path("screenshots") / name.str(),
        [this](bool success, const std::string &message)
        {
            (success ? std::cout : std::cerr) << "Screenshot: " << message << '\n';
            reportQuickSaveStatus(success ? "Screenshot saved" : "Screenshot failed");
        });
}

void GameApplication::renderFrame(int width, int height, float mouseWheelDelta, float deltaSeconds)
{
    const float realDeltaSeconds = deltaSeconds;
    deltaSeconds *= m_settings.timeScale;
    if (m_loadingOverlayReadyToDismiss)
    {
        cancelLoadingOverlay();
    }
    updateCoopSession(realDeltaSeconds);

    // The title menu's Multiplayer: its screen, now that the game it asked for is on the screen.
    if (m_openCoopMenuInGame && m_pMapSceneRuntime != nullptr && m_screenManager.activeScreen() == nullptr
        && !m_loadingOverlayActive)
    {
        m_openCoopMenuInGame = false;
        openPauseMenuScreen();
        openCoopMenuScreen();
    }

    m_cinematicGrading.resetViews();
    m_outdoorGameView.modelRenderer().setCreatureContour(m_settings.creatureOutlines);
    m_indoorRenderer.modelRenderer().setCreatureContour(m_settings.creatureOutlines);
    if (m_pMapSceneRuntime == nullptr)
    {
        m_actorModelPreview.bindScene(nullptr, nullptr);
        m_actorTalkPortrait.bindScene(nullptr, nullptr);
    }
    else if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        m_actorModelPreview.bindScene(&m_outdoorGameView.worldFxSystem(), &m_outdoorGameView.modelRenderer());
        m_actorTalkPortrait.bindScene(&m_outdoorGameView.worldFxSystem(), &m_outdoorGameView.modelRenderer(),
            [this](uint32_t decorationKey)
            {
                return m_outdoorGameView.decorationPortraitModel(decorationKey);
            });
    }
    else
    {
        m_actorModelPreview.bindScene(&m_indoorRenderer.worldFxSystem(), &m_indoorRenderer.modelRenderer());
        m_actorTalkPortrait.bindScene(&m_indoorRenderer.worldFxSystem(), &m_indoorRenderer.modelRenderer(),
            [this](uint32_t decorationKey)
            {
                return m_indoorRenderer.decorationPortraitModel(decorationKey);
            });
    }
    const bool gameplayLoaded =
        !m_loadingOverlayActive
        && m_screenManager.activeScreen() == nullptr
        && m_pMapSceneRuntime != nullptr
        && m_gameSession.activeWorldRuntime() != nullptr
        && (m_pMapSceneRuntime->kind() != SceneKind::Outdoor || !m_outdoorGameView.hasPendingSpriteWarmups());
    setGameplayProfilingEnabled(gameplayLoaded);
    updatePlaythroughStatistics(realDeltaSeconds, gameplayLoaded);

    const bool collectFrameDiagnostics = m_config.performanceTrace;
    const uint64_t frameBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
    std::optional<FramePerformanceDiagnostics> frameDiagnosticsAtStart;

    if (collectFrameDiagnostics)
    {
        frameDiagnosticsAtStart = m_framePerformanceDiagnostics;
        m_gameSession.beginFramePerformanceDiagnostics(true);
        ++m_framePerformanceDiagnostics.frames;
    }

    const auto recordFrameDiagnostics =
        [&](uint64_t &field, uint64_t beginTickCount)
    {
        if (collectFrameDiagnostics)
        {
            field += SDL_GetTicksNS() - beginTickCount;
        }
    };
    const auto finishFrameDiagnostics =
        [&]()
    {
        if (collectFrameDiagnostics)
        {
            m_framePerformanceDiagnostics.totalNanoseconds += SDL_GetTicksNS() - frameBeginTickCount;
            FramePerformanceDiagnostics currentFrameDiagnostics = {};
            currentFrameDiagnostics.frames =
                m_framePerformanceDiagnostics.frames - frameDiagnosticsAtStart->frames;
            currentFrameDiagnostics.totalNanoseconds =
                m_framePerformanceDiagnostics.totalNanoseconds - frameDiagnosticsAtStart->totalNanoseconds;
            currentFrameDiagnostics.pendingDebugMapJumpNanoseconds =
                m_framePerformanceDiagnostics.pendingDebugMapJumpNanoseconds
                - frameDiagnosticsAtStart->pendingDebugMapJumpNanoseconds;
            currentFrameDiagnostics.debugConsoleBeginNanoseconds =
                m_framePerformanceDiagnostics.debugConsoleBeginNanoseconds
                - frameDiagnosticsAtStart->debugConsoleBeginNanoseconds;
            currentFrameDiagnostics.inputNanoseconds =
                m_framePerformanceDiagnostics.inputNanoseconds - frameDiagnosticsAtStart->inputNanoseconds;
            currentFrameDiagnostics.activeScreenNanoseconds =
                m_framePerformanceDiagnostics.activeScreenNanoseconds
                - frameDiagnosticsAtStart->activeScreenNanoseconds;
            currentFrameDiagnostics.pendingStateNanoseconds =
                m_framePerformanceDiagnostics.pendingStateNanoseconds
                - frameDiagnosticsAtStart->pendingStateNanoseconds;
            currentFrameDiagnostics.gameplayUpdateNanoseconds =
                m_framePerformanceDiagnostics.gameplayUpdateNanoseconds
                - frameDiagnosticsAtStart->gameplayUpdateNanoseconds;
            currentFrameDiagnostics.worldUpdateNanoseconds =
                m_framePerformanceDiagnostics.worldUpdateNanoseconds
                - frameDiagnosticsAtStart->worldUpdateNanoseconds;
            currentFrameDiagnostics.renderWorldNanoseconds =
                m_framePerformanceDiagnostics.renderWorldNanoseconds
                - frameDiagnosticsAtStart->renderWorldNanoseconds;
            currentFrameDiagnostics.renderGameplayUiNanoseconds =
                m_framePerformanceDiagnostics.renderGameplayUiNanoseconds
                - frameDiagnosticsAtStart->renderGameplayUiNanoseconds;
            currentFrameDiagnostics.audioNanoseconds =
                m_framePerformanceDiagnostics.audioNanoseconds - frameDiagnosticsAtStart->audioNanoseconds;
            currentFrameDiagnostics.postWorldNanoseconds =
                m_framePerformanceDiagnostics.postWorldNanoseconds
                - frameDiagnosticsAtStart->postWorldNanoseconds;
            currentFrameDiagnostics.debugConsoleRenderNanoseconds =
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds
                - frameDiagnosticsAtStart->debugConsoleRenderNanoseconds;
            currentFrameDiagnostics.performanceTraceLogNanoseconds =
                m_framePerformanceDiagnostics.performanceTraceLogNanoseconds
                - frameDiagnosticsAtStart->performanceTraceLogNanoseconds;
            currentFrameDiagnostics.activeScreenFrames =
                m_framePerformanceDiagnostics.activeScreenFrames - frameDiagnosticsAtStart->activeScreenFrames;
            currentFrameDiagnostics.gameplayWorldFrames =
                m_framePerformanceDiagnostics.gameplayWorldFrames - frameDiagnosticsAtStart->gameplayWorldFrames;
            const uint64_t performanceLogBeginTickCount = SDL_GetTicksNS();
            const bool loggedPerformanceDiagnostics = logFramePerformanceDiagnostics(SDL_GetTicks());
            const uint64_t performanceLogNanoseconds = SDL_GetTicksNS() - performanceLogBeginTickCount;
            currentFrameDiagnostics.performanceTraceLogNanoseconds += performanceLogNanoseconds;
            currentFrameDiagnostics.totalNanoseconds += performanceLogNanoseconds;

            if (!loggedPerformanceDiagnostics)
            {
                m_framePerformanceDiagnostics.performanceTraceLogNanoseconds += performanceLogNanoseconds;
                m_framePerformanceDiagnostics.totalNanoseconds += performanceLogNanoseconds;
            }

            const uint64_t hitchThresholdNanoseconds = static_cast<uint64_t>(
                std::max(0.1f, m_settings.hitchThresholdMilliseconds) * 1000000.0f);

            if (currentFrameDiagnostics.totalNanoseconds >= hitchThresholdNanoseconds)
            {
                logFrameHitchDiagnostics(currentFrameDiagnostics);
            }
        }
    };

    m_lastFrameWidth = width;
    m_lastFrameHeight = height;

    const uint64_t pendingDebugMapJumpBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;

    if (processPendingTestParty())
    {
        finishFrameDiagnostics();
        return;
    }

    if (processPendingDebugMapJump())
    {
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.pendingDebugMapJumpNanoseconds,
            pendingDebugMapJumpBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    recordFrameDiagnostics(
        m_framePerformanceDiagnostics.pendingDebugMapJumpNanoseconds,
        pendingDebugMapJumpBeginTickCount);

    const uint64_t debugConsoleBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
    beginDebugConsoleFrame();
    const bool debugConsoleOpen = m_debugConsole.wantsGameplayInputBlocked();
    const bool coopSession = m_gameSession.coopSession();
    // The console freezes this game's world while it is open; a co-op session's world is not this game's to freeze.
    const bool debugConsoleFreezesGameplay = m_debugConsole.freezesGameplay() && !coopSession;
    recordFrameDiagnostics(
        m_framePerformanceDiagnostics.debugConsoleBeginNanoseconds,
        debugConsoleBeginTickCount);

    const uint64_t inputBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
    if (m_gameSession.consumeRelativeMouseMotionResetRequest())
    {
        m_gameInputSystem.resetRelativeMouseMotion();
    }

    const IScreen *pActiveScreenForInput = m_screenManager.activeScreen();
    const GameplayHudScreenState hudScreenStateForInput =
        m_gameSession.gameplayScreenRuntime().currentHudScreenState();

    // A window that opened from play during the last frame (a pedestal, an NPC, a house, a chest) ignores the click
    // that opened it and, briefly, the next one.
    if (pActiveScreenForInput == nullptr && m_previousHudScreenStateForInput == GameplayHudScreenState::Gameplay
        && hudScreenStateForInput != GameplayHudScreenState::Gameplay)
    {
        m_gameInputSystem.guardClicksAfterWindowOpened();
    }

    m_previousHudScreenStateForInput = hudScreenStateForInput;
    const GameplayScreenState::PendingSpellTargetState &pendingSpellTargetForInput =
        m_gameSession.gameplayScreenState().pendingSpellTarget();
    const bool mobileGameplayTouchControlsEnabled =
        pActiveScreenForInput == nullptr
        && !pendingSpellTargetForInput.active
        && m_gameSession.gameplayScreenRuntime().utilitySpellOverlayReadOnly().mode
            == GameplayUiController::UtilitySpellOverlayMode::None
        && hudScreenStateForInput == GameplayHudScreenState::Gameplay;
    const bool mobileJumpGestureEnabled =
        mobileGameplayTouchControlsEnabled
        && !m_gameSession.turnBasedCombatRuntime().active();
    const bool mobileFlightControlsEnabled =
        mobileGameplayTouchControlsEnabled
        && m_gameSession.gameplayScreenRuntime().mobileFlightControlsAvailable();
    const bool mobileInspectControlEnabled =
        pActiveScreenForInput == nullptr
        && m_gameSession.gameplayScreenRuntime().mobileInspectControlAvailable();
    // Off the 3D view, where a held finger steers the camera, a long press inspects like the right button.
    const bool mobileLongPressInspectEnabled =
        mobileInspectControlEnabled
        && m_gameSession.gameplayScreenRuntime().currentHudScreenState() != GameplayHudScreenState::Gameplay;

    std::vector<GameplayTouchControl> touchControls;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    if (pActiveScreenForInput == nullptr)
    {
        GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
        touchControls = screenRuntime.mobileTouchControls(width, height);
        // The map progress tab gathers the loot on a tap (MAW): a finger on it is not the camera's.
        if (GameplayMapProgressBar::gathersOnTap(screenRuntime))
        {
            if (const std::optional<std::array<float, 4>> tab =
                    GameplayMapProgressBar::tabBounds(screenRuntime, width, height))
            {
                touchControls.push_back(
                    {GameplayTouchRole::Hud, (*tab)[0], (*tab)[1], (*tab)[2] - (*tab)[0], (*tab)[3] - (*tab)[1]});
            }
        }
    }
#endif
    // An on-screen command for a key (the menu ring's Quick Save, Quick Load, Game Speed and Unstuck, the map progress
    // tab's Gather Loot) holds its action this frame; the ring's speed entry shows the speed in use.
    GameplayOverlayInteractionState &interaction = m_gameSession.gameplayScreenRuntime().interactionState();
    if (interaction.pulsedAction)
    {
        m_gameInputSystem.pulseAction(*interaction.pulsedAction);
        interaction.pulsedAction.reset();
    }
    interaction.menuRing.gameSpeed = m_fastMode ? m_settings.fastModeSpeed : 1.0f;
    m_gameInputSystem.setGamepadEnabled(m_settings.gamepad.enabled);
    m_gameInputSystem.setGamepadButtonsCaptured(
        pActiveScreenForInput != nullptr && pActiveScreenForInput->capturesGamepadButtons());
    // Play itself, no screen over it: there a right button bound to an action is that action's (issue #85). The quick
    // item popups (potions, scrolls) and the open ring sit over play but take the pointer: there the pad's right stick
    // moves the pointer and A clicks, as on a screen.
    m_gameInputSystem.setRightButtonInPlay(
        pActiveScreenForInput == nullptr && hudScreenStateForInput == GameplayHudScreenState::Gameplay
        && !GameplayQuickItems::needsCursor(m_gameSession.gameplayScreenRuntime())
        && !GameplayMenuRing::isOpen(m_gameSession.gameplayScreenRuntime()));
    m_gameInputSystem.setGamepadTargeting(m_gameSession.gameplayScreenState().pendingSpellTarget().active);
    m_gameInputSystem.updateFromEngineInput(
        width,
        height,
        mouseWheelDelta,
        m_settings,
        // The line a player types to the others takes every key, as the console does.
        debugConsoleOpen || m_coopChatEntry.has_value(),
        mobileGameplayTouchControlsEnabled,
        mobileJumpGestureEnabled,
        mobileFlightControlsEnabled,
        mobileInspectControlEnabled,
        mobileLongPressInspectEnabled,
        touchControls);
    m_menuInputTourClockNanoseconds += uint64_t(double(realDeltaSeconds) * 1.0e9);
    m_menuInputTour.update(m_settings.menuInputTourPath, m_menuInputTourClockNanoseconds, m_gameInputSystem.frame(),
                           m_screenManager.activeScreen(), m_screenshotCaptureService, m_settings.keyboard.bindings,
                           [this](const std::string &line)
                           {
                               runTourConsoleLine(line, "Menu tour console: ");
                           });
    const Party *pPetParty = m_gameSession.gameplayScreenRuntime().partyReadOnly();
    m_gameInputSystem.applyPetMoveShortcut(pPetParty && !pPetParty->summonedPets().empty()
        && !m_gameSession.gameplayScreenState().pendingSpellTarget().active
        && !m_gameSession.gameplayScreenRuntime().heldInventoryItem().active);
    m_gameSession.bindCurrentGameplayInputFrame(&m_gameInputSystem.frame());
    recordFrameDiagnostics(m_framePerformanceDiagnostics.inputNanoseconds, inputBeginTickCount);

    if (debugConsoleFreezesGameplay)
    {
        m_gameSession.clearSharedInputFrameResult();
    }
    else
    {
        processPendingArcomageGame();
    }

    if (m_renderUndrawnFrames)
    {
        advanceUndrawnFrame(deltaSeconds);
        return;
    }

    if (IScreen *pActiveScreen = m_screenManager.activeScreen())
    {
        updateDeferredStartupLoads();
        // A co-op session's world goes on behind this game's own screens; a single-player world is held and drawn as
        // it stood.
        const bool coopWorldGoesOn = coopSession && !pActiveScreen->holdsCoopWorld();
        advanceWorldBehindScreens(
            width,
            height,
            deltaSeconds,
            pActiveScreen->rendersOverGameplay() ? HiddenWorldFrame::DrawnBehindScreen
                                                  : HiddenWorldFrame::CoveredByScreen);

        const uint64_t activeScreenBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        if (pActiveScreen->rendersOverGameplay())
        {
            // Rendering a paused world must not reuse the last gameplay frame's mouse-look policy.
            m_gameSession.clearSharedInputFrameResult(true);
            if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
            {
                GameplayInputFrame backgroundInput;
                backgroundInput.screenWidth = width;
                backgroundInput.screenHeight = height;
                m_gameSession.bindCurrentGameplayInputFrame(&backgroundInput);
                const float worldFrameSeconds = coopWorldGoesOn && m_pMapSceneRuntime != nullptr ? deltaSeconds : 0.0f;

                if (worldFrameSeconds > 0.0f && !presentWorldFrame(*pWorldRuntime, worldFrameSeconds, deltaSeconds))
                {
                    return;
                }
                // A paused world shown before its first gameplay frame (a startup screen) still shows its actor
                // models, never their sprites; later it keeps the poses of its last gameplay frame.
                if (m_pMapSceneRuntime != nullptr && !activeWorldFxSystem().actorModelsConfigured()
                    && !syncActorModels(*pWorldRuntime, 0.0f, 0.0f))
                {
                    return;
                }
                m_cinematicGrading.setTimeStopScreen(m_gameSession.gameplayFxService().timeStopScreen(width, height));
                m_cinematicGrading.begin(width, height, m_settings.cinematicGrading, m_settings.cinematicStrength,
                    m_settings.ambientOcclusion, m_settings.ambientOcclusionStrength, m_settings.sharpening,
                    m_settings.antialiasing, m_settings.bloom, m_settings.bloomStrength,
                    m_settings.surfaceMaterials && m_settings.surfaceReflections, m_settings.softParticles);
                pWorldRuntime->renderWorld(width, height, backgroundInput, worldFrameSeconds);
                m_cinematicGrading.submit();
                m_gameSession.renderGameplayUi(width, height);
                m_gameSession.bindCurrentGameplayInputFrame(&m_gameInputSystem.frame());
            }
        }
        const bool renderedMainMenu = pActiveScreen->mode() == AppMode::MainMenu;
        m_screenManager.beginActiveScreenRender();
        pActiveScreen->renderFrame(width, height, m_gameInputSystem.frame(), deltaSeconds);
        m_screenManager.endActiveScreenRender();
        if (renderedMainMenu && m_mainMenuRenderedFrameCount < std::numeric_limits<uint32_t>::max())
        {
            ++m_mainMenuRenderedFrameCount;
        }
        handleCompletedPartyDefeatScreen();
        handleCompletedEventMovieScreen();
        handleCompletedWinGameScreen();
        handleCompletedArcomageScreen();
        // Play takes no input while a screen is up, so its toggles never see the keys the screen takes. A key still
        // held when the screen hands back to play (Return confirming a save name, issue #33) was the screen's: the
        // toggles stay latched until it is let go, as they do for a gameplay overlay.
        GameplayOverlayInteractionState &interaction = m_gameSession.gameplayScreenRuntime().interactionState();
        interaction.turnBasedToggleLatch = true;
        interaction.alwaysRunToggleLatch = true;
        interaction.yellLatch = true;
        interaction.adventurersInnToggleLatch = true;
        recordFrameDiagnostics(m_framePerformanceDiagnostics.activeScreenNanoseconds, activeScreenBeginTickCount);

        if (collectFrameDiagnostics)
        {
            ++m_framePerformanceDiagnostics.activeScreenFrames;
        }

        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    const uint64_t pendingStateBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
    updateQuickSaveInput();
    updateDoubleSpeedInput();
    updateGamepadRumble();
    updateCoopChat(width, height);
    updateGameplayTraceSnapshotHotkeys();

    if (IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime())
    {
        pWorld->drainModEvents();
    }

    if (processPendingPartyDefeat())
    {
        if (IScreen *pActiveScreen = m_screenManager.activeScreen())
        {
            pActiveScreen->renderFrame(width, height, m_gameInputSystem.frame(), deltaSeconds);
            handleCompletedPartyDefeatScreen();
            handleCompletedEventMovieScreen();
            handleCompletedWinGameScreen();
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingStateBeginTickCount);
        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    if (processPendingCompletionCertificate())
    {
        if (IScreen *pActiveScreen = m_screenManager.activeScreen())
        {
            pActiveScreen->renderFrame(width, height, m_gameInputSystem.frame(), deltaSeconds);
            handleCompletedEventMovieScreen();
            handleCompletedWinGameScreen();
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingStateBeginTickCount);
        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    if (processPendingEventMovie())
    {
        if (IScreen *pActiveScreen = m_screenManager.activeScreen())
        {
            pActiveScreen->renderFrame(width, height, m_gameInputSystem.frame(), deltaSeconds);
            handleCompletedEventMovieScreen();
            handleCompletedWinGameScreen();
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingStateBeginTickCount);
        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    if (processPendingReturnToMainMenu())
    {
        if (IScreen *pActiveScreen = m_screenManager.activeScreen())
        {
            pActiveScreen->renderFrame(width, height, m_gameInputSystem.frame(), deltaSeconds);
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingStateBeginTickCount);
        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    const std::optional<MapAssetInfo> &selectedMap = m_gameDataLoader.getSelectedMap();
    const bool *pKeyboardState = m_gameInputSystem.frame().keyboardState();
    bool skipGameplayUpdateAfterInputPrompt = false;

    if (m_skipGameplayUpdateUntilPromptSubmitKeysReleased)
    {
        skipGameplayUpdateAfterInputPrompt =
            pKeyboardState[SDL_SCANCODE_RETURN]
            || pKeyboardState[SDL_SCANCODE_KP_ENTER]
            || pKeyboardState[SDL_SCANCODE_SPACE];

        if (!skipGameplayUpdateAfterInputPrompt)
        {
            m_skipGameplayUpdateUntilPromptSubmitKeysReleased = false;
        }
    }

    recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingStateBeginTickCount);
    const float gameSpeed = frameLimitedGameSpeed(gameplaySpeed(), deltaSeconds);
    const float scaledGameplayDeltaSeconds = deltaSeconds * gameSpeed;
    m_gameSession.setGameSpeed(gameSpeed);

    const bool screenshotTourActive = m_screenshotTourStage == ScreenshotTourStage::Settling
        || m_screenshotTourStage == ScreenshotTourStage::WaitingForCapture;
    if (!debugConsoleFreezesGameplay && !skipGameplayUpdateAfterInputPrompt && !screenshotTourActive)
    {
        const uint64_t gameplayUpdateBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameSession.updateGameplay(m_gameInputSystem.frame(), scaledGameplayDeltaSeconds, collectFrameDiagnostics);
        const float turnBasedGameMinutes =
            m_gameSession.turnBasedCombatRuntime().consumePendingGameTimeAdvanceMinutes();

        if (turnBasedGameMinutes > 0.0f)
        {
            m_gameplayController.advanceTurnBasedGameMinutes(turnBasedGameMinutes);
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.gameplayUpdateNanoseconds, gameplayUpdateBeginTickCount);
    }

    const uint64_t pendingPromptBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;

    if (!debugConsoleFreezesGameplay)
    {
        updatePendingInputPrompt();
        processPendingDimensionDoorOverlay();
        processPendingTownPortalOverlay();
    }
    recordFrameDiagnostics(m_framePerformanceDiagnostics.pendingStateNanoseconds, pendingPromptBeginTickCount);

    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    // Placed ambient sounds play only while a map runs (docs/AMBIENT_SOUNDS.md).
    if (pWorldRuntime == nullptr || m_pMapSceneRuntime == nullptr || !selectedMap)
    {
        m_worldAmbientSounds.stopAll(m_gameAudioSystem);
        m_gameAudioSystem.setBattleMusic(0, false, m_activeWorldManifest.music.battleFadeSeconds);
    }

    if (pWorldRuntime != nullptr && m_pMapSceneRuntime != nullptr && selectedMap)
    {
        const GameplaySharedInputFrameResult &sharedInput = m_gameSession.sharedInputFrameResult();
        const bool pendingSpellTargetActive = m_gameSession.gameplayScreenState().pendingSpellTarget().active;
        const bool rightMouseInspectPauseActive = m_gameInputSystem.frame().rightMouseButton.held;
        // This game's own screens, a spell waiting for its target and the inspect pause stop the world of a
        // single-player game only (GameSession::coopSession).
        const bool localScreenPausesWorld =
            !coopSession
            && (sharedInput.worldInputBlocked
                || pendingSpellTargetActive
                || m_gameSession.sharedWorldInteractionBlockedThisFrame()
                || rightMouseInspectPauseActive);
        const bool gameplayWorldPaused =
            localScreenPausesWorld
            || debugConsoleFreezesGameplay
            || screenshotTourActive
            || m_renderFreezeWorld;

        if (!gameplayWorldPaused)
        {
            const uint64_t worldUpdateBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            pWorldRuntime->updateWorld(scaledGameplayDeltaSeconds);
            recordFrameDiagnostics(m_framePerformanceDiagnostics.worldUpdateNanoseconds, worldUpdateBeginTickCount);
        }

        const uint64_t postWorldBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        if (!presentWorldFrame(
                *pWorldRuntime, gameplayWorldPaused ? 0.0f : scaledGameplayDeltaSeconds, scaledGameplayDeltaSeconds))
        {
            return;
        }
        recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postWorldBeginTickCount);
        const uint64_t renderWorldBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        const float worldRenderDeltaSeconds = gameplayWorldPaused ? deltaSeconds : scaledGameplayDeltaSeconds;
        // Time Stop's creation, drained world and shatter, as GameplayFxService last advanced them.
        m_cinematicGrading.setTimeStopScreen(m_gameSession.gameplayFxService().timeStopScreen(width, height));
        m_cinematicGrading.begin(width, height, m_settings.cinematicGrading, m_settings.cinematicStrength,
            m_settings.ambientOcclusion, m_settings.ambientOcclusionStrength, m_settings.sharpening,
            m_settings.antialiasing, m_settings.bloom, m_settings.bloomStrength,
            m_settings.surfaceMaterials && m_settings.surfaceReflections, m_settings.softParticles);
        // A screenshot tour holds gameplay; the indoor renderer's own simulation step must not run the clock,
        // timers or face triggers under it either (outdoors the world has no such step).
        m_indoorRenderer.setWorldTimeHeld(screenshotTourActive);
        pWorldRuntime->renderWorld(width, height, m_gameInputSystem.frame(), worldRenderDeltaSeconds);
        renderFirstPersonViewModel(*pWorldRuntime, width, height, worldRenderDeltaSeconds);
        m_cinematicGrading.submit();
        recordFrameDiagnostics(m_framePerformanceDiagnostics.renderWorldNanoseconds, renderWorldBeginTickCount);
        const uint64_t renderGameplayUiBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        if (m_renderHud)
        {
            m_gameSession.renderGameplayUi(width, height);
        }
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.renderGameplayUiNanoseconds,
            renderGameplayUiBeginTickCount);

        if (collectFrameDiagnostics)
        {
            ++m_framePerformanceDiagnostics.gameplayWorldFrames;
        }

        const uint64_t postRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        if (m_gameSession.consumeRelativeMouseMotionResetRequest())
        {
            m_gameInputSystem.resetRelativeMouseMotion();
        }

        if (m_gameSession.gameplayScreenRuntime().menuScreenState().active)
        {
            openPauseMenuScreen();
        }

        if (m_gameSession.consumePendingOpenNewGameScreenRequest())
        {
            GAMEPLAY_DEBUG_TRACE("menu_action action=new_game source=gameplay_menu");
            openNewGameScreen("gameplay_menu");
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postRenderBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        if (m_gameSession.consumePendingOpenLoadGameScreenRequest())
        {
            GAMEPLAY_DEBUG_TRACE("menu_action action=load_game source=gameplay_menu");
            openLoadGameScreen(true, "gameplay_menu");
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postRenderBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postRenderBeginTickCount);
        const uint64_t audioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;

        if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
        {
            const OutdoorMoveState &moveState = m_pOutdoorPartyRuntime->movementState();
            m_gameAudioSystem.update(
                moveState.x, moveState.y, moveState.footZ + 96.0f, deltaSeconds,
                pWorldRuntime->gameplayCameraYawRadians());
        }
        else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            const IndoorSceneRuntime *pIndoorRuntime =
                static_cast<const IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
            const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
            m_gameAudioSystem.update(
                moveState.x, moveState.y, moveState.eyeZ(), deltaSeconds,
                pWorldRuntime->gameplayCameraYawRadians());
        }
        else
        {
            m_gameAudioSystem.update(0.0f, 0.0f, 0.0f, deltaSeconds);
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.audioNanoseconds, audioBeginTickCount);
        const uint64_t postAudioBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;

        if (processPendingCompletionCertificate())
        {
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postAudioBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        if (processPendingEventMovie())
        {
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postAudioBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        if (processPendingReturnToMainMenu())
        {
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postAudioBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        processPendingMapMove();

        if (processPendingQuickSaveInput())
        {
            recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postAudioBeginTickCount);
            const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
            renderDebugConsoleFrame(width, height);
            recordFrameDiagnostics(
                m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
                debugConsoleRenderBeginTickCount);
            finishFrameDiagnostics();
            return;
        }

        recordFrameDiagnostics(m_framePerformanceDiagnostics.postWorldNanoseconds, postAudioBeginTickCount);
        const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
        renderDebugConsoleFrame(width, height);
        recordFrameDiagnostics(
            m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
            debugConsoleRenderBeginTickCount);
        finishFrameDiagnostics();
        return;
    }

    const uint64_t debugConsoleRenderBeginTickCount = collectFrameDiagnostics ? SDL_GetTicksNS() : 0;
    renderDebugConsoleFrame(width, height);
    recordFrameDiagnostics(
        m_framePerformanceDiagnostics.debugConsoleRenderNanoseconds,
        debugConsoleRenderBeginTickCount);
    finishFrameDiagnostics();
}

void GameApplication::updateScreenshotCaptureFrame()
{
    m_screenshotCaptureService.update();
    m_videoCapture.update();

    if (m_pMapSceneRuntime == nullptr || m_loadingOverlayActive)
    {
        return;
    }

    if (!m_screenshotGameplayStartTicksValid)
    {
        m_screenshotGameplayStartTicksValid = true;
        m_screenshotGameplayStartTicks = SDL_GetTicks();
    }

    if (!m_debugLaunchEffectSpawned && !m_settings.effectSpawnId.empty())
    {
        WorldFxSystem &worldFx = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? m_outdoorGameView.worldFxSystem() : m_indoorRenderer.worldFxSystem();
        EffectSpawnParams params;
        params.position = m_settings.effectSpawnPosition;
        params.rotation = {
            0.0f,
            0.0f,
            std::sin(m_settings.effectSpawnYawRadians * 0.5f),
            std::cos(m_settings.effectSpawnYawRadians * 0.5f),
        };
        params.scale = m_settings.effectSpawnScale;
        m_debugLaunchEffectSpawned = true;
        size_t spawned = 0;
        for (uint32_t index = 0; index < m_settings.effectSpawnCount; ++index)
        {
            params.seed = index + 1;
            const EffectHandle handle = worldFx.namedEffects().spawn(m_settings.effectSpawnId, params);
            if (worldFx.namedEffects().contains(handle))
            {
                m_debugEffectHandles.push_back(handle);
                ++spawned;
            }
        }
        if (spawned != m_settings.effectSpawnCount)
        {
            std::cerr << "Launch effect spawn failed: " << m_settings.effectSpawnId
                      << " spawned=" << spawned << " requested=" << m_settings.effectSpawnCount << '\n';
        }
        else
        {
            std::cout << "Launch effect spawned: " << m_settings.effectSpawnId
                      << " count=" << spawned << '\n';
        }
    }

    if (!m_debugLaunchActorsSpawned && m_settings.actorSpawnId > 0)
    {
        m_debugLaunchActorsSpawned = true;
        IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime();
        const bool spawned = pWorld != nullptr && pWorld->summonHostileMonsterById(m_settings.actorSpawnId,
            m_settings.actorSpawnCount, m_settings.actorSpawnPosition[0], m_settings.actorSpawnPosition[1],
            m_settings.actorSpawnPosition[2], 0);
        std::cout << "Launch actor spawn: id=" << m_settings.actorSpawnId << " count=" << m_settings.actorSpawnCount
                  << " success=" << spawned << '\n';
    }

    if (!m_debugLaunchAiArenaApplied && !m_settings.aiArenaPath.empty())
    {
        m_debugLaunchAiArenaApplied = true;
        std::string message;
        const bool applied = loadAndApplyAiArena(m_settings.aiArenaPath, message);
        std::cout << "AI arena: " << message << std::endl;
        m_debugConsole.addMessage(
            applied ? DebugConsole::MessageKind::Success : DebugConsole::MessageKind::Error, message);
    }

    if (!m_debugLaunchStartupConsoleRun && !m_settings.startupConsoleFile.empty())
    {
        m_debugLaunchStartupConsoleRun = true;
        std::string message;
        const bool ran = runStartupConsoleFile(m_settings.startupConsoleFile, message);
        std::cout << "Startup console file: " << message << std::endl;
        m_debugConsole.addMessage(ran ? DebugConsole::MessageKind::Success : DebugConsole::MessageKind::Error, message);
    }

    if (!m_debugLaunchModelSpawned && !m_settings.modelSpawnPath.empty())
    {
        WorldFxSystem &worldFx = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? m_outdoorGameView.worldFxSystem() : m_indoorRenderer.worldFxSystem();
        m_debugLaunchModelSpawned = true;
        const Engine::ModelLoadResult loaded =
            worldFx.modelAssets().load(*m_pAssetFileSystem, m_settings.modelSpawnPath);
        if (!loaded)
        {
            std::cerr << "Launch model load failed: " << loaded.error << '\n';
        }
        else
        {
            const Engine::ModelTransform transform = Engine::gltfModelPlacement(
                m_settings.modelSpawnPosition,
                m_settings.modelSpawnYawRadians,
                m_settings.modelSpawnScale);
            const Engine::ModelInstanceHandle handle = worldFx.models().create(loaded.asset, transform);
            if (!worldFx.models().contains(handle))
            {
                std::cerr << "Launch model spawn failed: " << m_settings.modelSpawnPath << '\n';
            }
            else if (!m_settings.modelSpawnClip.empty() &&
                !worldFx.models().play(handle, m_settings.modelSpawnClip, Engine::ModelPlaybackMode::Loop))
            {
                worldFx.models().destroy(handle);
                std::cerr << "Launch model clip was not found: " << m_settings.modelSpawnClip << '\n';
            }
            else
            {
                worldFx.models().setNodeMarkersVisible(handle, m_settings.modelSpawnMarkers);
                m_debugModelHandles.push_back(handle);
                std::cout << "Launch model spawned: " << m_settings.modelSpawnPath << '\n';
            }
        }
    }

    if (!m_debugLaunchEffectStatsLogged
        && m_settings.effectStatsDelaySeconds >= 0.0f
        && SDL_GetTicks() - m_screenshotGameplayStartTicks
            >= static_cast<uint32_t>(m_settings.effectStatsDelaySeconds * 1000.0f))
    {
        m_debugLaunchEffectStatsLogged = true;
        m_gameSession.gameplayUiRuntime().logNextHudDrawList();
        WorldFxSystem &worldFx = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? m_outdoorGameView.worldFxSystem() : m_indoorRenderer.worldFxSystem();
        const EffectRenderer::Diagnostics &diagnostics = m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            ? m_outdoorGameView.effectRenderDiagnostics() : m_indoorRenderer.effectRenderDiagnostics();
        const bgfx::Stats *pBgfxStats = bgfx::getStats();
        const int64_t gpuMicroseconds = pBgfxStats != nullptr
            && pBgfxStats->gpuTimerFreq > 0
            && pBgfxStats->gpuTimeEnd >= pBgfxStats->gpuTimeBegin
            ? (pBgfxStats->gpuTimeEnd - pBgfxStats->gpuTimeBegin) * 1000000 / pBgfxStats->gpuTimerFreq
            : -1;
        std::cout << "Effect diagnostics: effects=" << worldFx.namedEffects().size()
                  << " particles=" << diagnostics.sourceParticles
                  << " fixed_sprites=" << diagnostics.sourceFixedSprites
                  << " models=" << worldFx.models().size()
                  << " visible_quads=" << diagnostics.visibleQuads
                  << " draw_calls=" << diagnostics.drawCalls
                  << " texture_switches=" << diagnostics.textureSwitches
                  << " textures=" << diagnostics.loadedTextures
                  << " texture_bytes_est=" << diagnostics.estimatedTextureBytes
                  << " transient_bytes_est=" << worldFx.namedEffects().estimatedTransientBytes()
                  << " world_quad_area=" << diagnostics.worldQuadArea
                  << " frame_draw_calls=" << (pBgfxStats != nullptr ? pBgfxStats->numDraw : 0)
                  << " frame_gpu_us=" << gpuMicroseconds
                  << " frame_texture_bytes=" << (pBgfxStats != nullptr ? pBgfxStats->textureMemoryUsed : 0)
                  << " frame_transient_vb_bytes=" << (pBgfxStats != nullptr ? pBgfxStats->transientVbUsed : 0)
                  << std::endl;
        if (pBgfxStats != nullptr && pBgfxStats->gpuTimerFreq > 0)
        {
            for (uint16_t index = 0; index < pBgfxStats->numViews; ++index)
            {
                const bgfx::ViewStats &view = pBgfxStats->viewStats[index];
                if (view.gpuTimeEnd > view.gpuTimeBegin)
                {
                    std::cout << "[GpuViewPerf] view=" << view.view
                              << " gpu_us=" << (view.gpuTimeEnd - view.gpuTimeBegin) * 1000000
                                  / pBgfxStats->gpuTimerFreq
                              << " name=" << view.name << '\n';
                }
            }
        }
    }

    // The delayed capture, or a burst of them (screenshot_burst_count) one interval apart.
    const uint32_t burstCount = std::max(m_settings.screenshotBurstCount, 1u);
    if (!m_settings.screenshotPath.empty()
        && m_screenshotScheduledCaptures < burstCount
        && float(SDL_GetTicks() - m_screenshotGameplayStartTicks) >= m_settings.screenshotDelaySeconds * 1000.0f
            + float(m_screenshotScheduledCaptures) * m_settings.screenshotBurstIntervalMs)
    {
        std::filesystem::path outputPath(m_settings.screenshotPath);
        std::string note;
        if (burstCount > 1)
        {
            char index[16] = {};
            std::snprintf(index, sizeof(index), "_%03u", m_screenshotScheduledCaptures);
            outputPath.replace_filename(outputPath.stem().string() + index + outputPath.extension().string());
            // The arena's trace clock, to match a frame with its trace lines.
            if (m_aiArena)
            {
                note = " (trace t=" + std::to_string(m_aiArenaTrace.timeSeconds()) + ")";
            }
        }
        ++m_screenshotScheduledCaptures;
        m_screenshotCaptureService.requestCapture(
            outputPath,
            [this, note](bool success, const std::string &message)
            {
                std::cout << "Screenshot: " << message << note << std::endl;
                m_debugConsole.addMessage(
                    success ? DebugConsole::MessageKind::Success : DebugConsole::MessageKind::Error,
                    message);
            });
    }

    if (m_settings.screenshotTourPath.empty())
    {
        return;
    }

    if (!m_screenshotTour.has_value())
    {
        if (m_screenshotTourLoadFailed)
        {
            return;
        }

        std::string error;
        std::optional<ScreenshotTour> tour = loadScreenshotTour(m_settings.screenshotTourPath, error);

        if (!tour)
        {
            m_screenshotTourLoadFailed = true;
            std::cerr << "GameApplication: " << error << '\n';
            m_debugConsole.addMessage(DebugConsole::MessageKind::Error, error);
            return;
        }

        m_screenshotTour = std::move(tour);
        m_screenshotTourShotIndex = 0;
        m_screenshotTourSettleStartTicks = SDL_GetTicks();

        if (!applyScreenshotTourShotPose(m_screenshotTour->shots.front()))
        {
            m_screenshotTourStage = ScreenshotTourStage::Finished;
            m_debugConsole.addMessage(
                DebugConsole::MessageKind::Error,
                "screenshot tour could not apply the first shot pose; stopping tour");
            return;
        }

        m_screenshotTourStage = ScreenshotTourStage::Settling;
        m_debugConsole.addMessage(
            DebugConsole::MessageKind::Info,
            "screenshot tour started: " + std::to_string(m_screenshotTour->shots.size()) + " shots");
        return;
    }

    if (m_screenshotTourStage != ScreenshotTourStage::Settling
        || m_screenshotTourShotIndex >= m_screenshotTour->shots.size())
    {
        return;
    }

    const ScreenshotTourShot &shot = m_screenshotTour->shots[m_screenshotTourShotIndex];
    const float settleSeconds = shot.settleSeconds >= 0.0f
        ? shot.settleSeconds
        : m_screenshotTour->defaultSettleSeconds;
    // Keep a small floor so the captured frame reflects the applied pose even with settle_seconds: 0.
    const uint32_t settleMilliseconds = std::max(static_cast<uint32_t>(settleSeconds * 1000.0f), 100u);

    if (SDL_GetTicks() - m_screenshotTourSettleStartTicks < settleMilliseconds)
    {
        return;
    }

    const size_t shotIndex = m_screenshotTourShotIndex;
    const std::string indexText = shotIndex + 1 < 10
        ? "0" + std::to_string(shotIndex + 1)
        : std::to_string(shotIndex + 1);
    const std::filesystem::path outputPath = std::filesystem::path(m_screenshotTour->outputDirectory)
        / (indexText + "-" + shot.name + ".png");
    m_screenshotTourStage = ScreenshotTourStage::WaitingForCapture;
    m_screenshotCaptureService.requestCapture(
        outputPath,
        [this, shotIndex](bool success, const std::string &message)
        {
            std::cout << "Screenshot tour: " << message << std::endl;
            m_debugConsole.addMessage(
                success ? DebugConsole::MessageKind::Success : DebugConsole::MessageKind::Error,
                message);
            advanceScreenshotTourAfterCapture(shotIndex, success);
        });
}

bool GameApplication::advanceDebugGameMinutes(float minutes)
{
    if (m_pMapSceneRuntime != nullptr)
    {
        if (!m_gameplayController.advanceGameMinutes(minutes))
        {
            return false;
        }

        synchronizeSessionFromRuntime();
        return true;
    }

    m_gameSession.setGameMinutes(m_gameSession.gameMinutes() + minutes);
    std::optional<Party> &partyState = m_gameSession.partyState();

    if (partyState)
    {
        partyState->advanceTimedStates(minutes * 60.0f);
    }

    return true;
}

bool GameApplication::setDebugClockMinute(int targetMinute)
{
    // Always move forward so timers and the daily weather rollover see an ordinary time advance.
    const float minuteOfDay = std::fmod(std::max(m_gameSession.gameMinutes(), 0.0f), float(SkyMinutesPerDay));
    float delta = float(targetMinute) - minuteOfDay;

    if (delta < 0.0f)
    {
        delta += float(SkyMinutesPerDay);
    }

    return delta <= 0.0f || advanceDebugGameMinutes(delta);
}

void GameApplication::runTourConsoleLine(const std::string &line, std::string_view logPrefix)
{
    // Echo the command's console output so tour logs record what each step saw (position, sky status, overrides).
    const size_t countBefore = m_debugConsole.totalMessageCount();
    m_debugConsole.executeLine(line);
    const std::vector<DebugConsole::Message> &messages = m_debugConsole.messages();
    const size_t added = std::min(m_debugConsole.totalMessageCount() - countBefore, messages.size());

    for (size_t index = messages.size() - added; index < messages.size(); ++index)
    {
        std::cout << logPrefix << messages[index].text << '\n';
    }
}

bool GameApplication::applyAiArena(const AiArena &arena, const std::filesystem::path &logPath, std::string &error)
{
    IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime();

    if (m_pMapSceneRuntime == nullptr || pWorld == nullptr)
    {
        error = "no map is loaded";
        return false;
    }

    const std::string currentMap = m_pMapSceneRuntime->currentMapFileName();

    if (toLowerCopy(currentMap) != toLowerCopy(arena.map))
    {
        error = "the arena plays on " + arena.map + " but " + currentMap + " is loaded (launch with --map "
            + arena.map + ")";
        return false;
    }

    if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor && m_pOutdoorPartyRuntime != nullptr)
    {
        m_pOutdoorPartyRuntime->teleportTo(arena.party.x, arena.party.y, arena.party.z);
        m_outdoorGameView.syncCameraToParty();
        m_outdoorGameView.setCameraAngles(arena.party.yawRadians, arena.party.pitchRadians);
    }
    else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->partyRuntime().teleportPartyPosition(arena.party.x, arena.party.y, arena.party.z);
        const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
        m_indoorRenderer.setCameraPosition(moveState.x, moveState.y, moveState.eyeZ());
        m_indoorRenderer.setCameraAngles(arena.party.yawRadians, arena.party.pitchRadians);
    }

    synchronizeSessionFromRuntime();
    Party &party = m_pMapSceneRuntime->party();

    while (arena.party.members && party.members().size() > *arena.party.members)
    {
        if (!party.dismissMemberToAdventurersInn(party.members().size() - 1))
        {
            break;
        }
    }

    // The Immortal cheat's immunity; the next settings change sets it from the cheat again.
    party.setDebugDamageImmune(arena.party.invulnerable || m_settings.immortal);

    // The world's awareness of the party, or MM9's own for an arena that asks for it.
    m_gameSession.gameplayActorService().setMm9PartyAwareness(arena.mm9PartyAwareness
        ? Mm9PartyAwareness{}
        : worldMm9PartyAwareness(m_activeWorldManifest.actorAwareness));

    if (!applyAiArenaActors(arena, *pWorld, m_aiArenaTrace, m_aiArenaActorIndices, error))
    {
        return false;
    }

    if (logPath.empty())
    {
        m_aiArenaTrace.closeLog();
    }
    else if (!m_aiArenaTrace.openLog(logPath, error))
    {
        return false;
    }

    m_aiArena = arena;
    return true;
}

bool GameApplication::loadAndApplyAiArena(const std::filesystem::path &arenaPath, std::string &message)
{
    std::optional<AiArena> arena = loadAiArena(arenaPath, message);

    if (!arena)
    {
        return false;
    }

    // Next to the run's log: the working directory (an isolated run's own folder).
    std::error_code errorCode;
    const std::filesystem::path logPath = std::filesystem::absolute("ai_trace.log", errorCode);

    if (!applyAiArena(*arena, logPath, message))
    {
        message = "arena " + arenaPath.string() + ": " + message;
        return false;
    }

    message = "arena '" + arena->name + "' on " + arena->map + ": " + std::to_string(arena->monsters.size())
        + " monsters (actors " + (m_aiArenaActorIndices.empty() ? std::string("none")
            : std::to_string(m_aiArenaActorIndices.front()) + "-" + std::to_string(m_aiArenaActorIndices.back()))
        + "), trace log " + m_aiArenaTrace.logPath().string();
    return true;
}

bool GameApplication::runStartupConsoleFile(const std::filesystem::path &path, std::string &message)
{
    registerDebugConsoleCommands();
    const DebugConsole::CommandResult result = m_debugConsole.executeFile(path.string());
    message = result.message;
    return result.success;
}

bool GameApplication::writeExitPoseFile(const std::filesystem::path &path, std::string &message)
{
    IGameplayWorldRuntime *pWorld = m_pMapSceneRuntime != nullptr ? m_gameSession.activeWorldRuntime() : nullptr;

    if (pWorld == nullptr)
    {
        message = "no map is loaded: no exit pose";
        return false;
    }

    const ConsolePartyPose partyPose = consolePartyPose(*pWorld);
    ExitPose pose;
    pose.mapFileName = m_gameSession.currentMapFileName();
    pose.worldId = worldIdOfMap(pose.mapFileName);
    pose.x = partyPose.x;
    pose.y = partyPose.y;
    pose.footZ = partyPose.footZ;
    pose.yawRadians = partyPose.yawRadians;
    pose.pitchDegrees = partyPose.pitchDegrees;
    pose.headingYawUnits = partyPose.headingYawUnits;

    if (!writeExitPose(path, pose, message))
    {
        return false;
    }

    message = "wrote " + path.string();
    return true;
}

bool GameApplication::applyScreenshotTourShotPose(const ScreenshotTourShot &shot)
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return false;
    }

    if (shot.clockMinutes)
    {
        // A tour's clock is a viewpoint setting: its jumps (a day each time the clock wraps past the next shot's time)
        // must not count as days without rest, which weaken, starve and in the end kill the party.
        m_pMapSceneRuntime->party().clearDaysWithoutRest();

        if (!setDebugClockMinute(*shot.clockMinutes))
        {
            return false;
        }
    }

    for (const std::string &command : shot.commands)
    {
        runTourConsoleLine(command, "Screenshot tour console: ");
    }

    if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        if (m_pOutdoorPartyRuntime == nullptr)
        {
            return false;
        }

        // Tour positions are exact party-foot coordinates, including airborne viewpoints.
        // Ordinary teleportTo intentionally resolves the floor and would discard the requested height.
        OutdoorPartyRuntime::Snapshot snapshot = m_pOutdoorPartyRuntime->snapshot();
        snapshot.movementState = {};
        snapshot.movementState.x = shot.x;
        snapshot.movementState.y = shot.y;
        snapshot.movementState.footZ = shot.z;
        snapshot.movementState.fallStartZ = shot.z;
        snapshot.movementState.airborne = true;
        m_pOutdoorPartyRuntime->restoreSnapshot(snapshot);
        m_pOutdoorPartyRuntime->setMovementSpeedMultiplier(m_settings.movementSpeedMultiplier);
        m_outdoorGameView.syncCameraToParty();
        m_outdoorGameView.setCameraAngles(shot.yawRadians, shot.pitchRadians);
    }
    else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->partyRuntime().teleportPartyPosition(shot.x, shot.y, shot.z);
        const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
        m_indoorRenderer.setCameraPosition(moveState.x, moveState.y, moveState.eyeZ());
        m_indoorRenderer.setCameraAngles(shot.yawRadians, shot.pitchRadians);
    }
    else
    {
        return false;
    }

    synchronizeSessionFromRuntime();
    std::cout << "Screenshot tour pose: name=" << shot.name
              << " x=" << shot.x << " y=" << shot.y << " z=" << shot.z
              << " yaw=" << shot.yawRadians << " pitch=" << shot.pitchRadians << std::endl;
    return true;
}

void GameApplication::advanceScreenshotTourAfterCapture(size_t shotIndex, bool success)
{
    if (!m_screenshotTour.has_value()
        || m_screenshotTourStage != ScreenshotTourStage::WaitingForCapture
        || m_screenshotTourShotIndex != shotIndex)
    {
        return;
    }

    const bool hasMoreShots = success && m_screenshotTourShotIndex + 1 < m_screenshotTour->shots.size();

    if (!hasMoreShots)
    {
        m_screenshotTourStage = ScreenshotTourStage::Finished;

        if (success)
        {
            m_debugConsole.addMessage(DebugConsole::MessageKind::Info, "screenshot tour finished");
        }

        if (m_screenshotTour->exitWhenFinished)
        {
            requestApplicationQuit();
        }

        return;
    }

    ++m_screenshotTourShotIndex;
    m_screenshotTourSettleStartTicks = SDL_GetTicks();

    if (!applyScreenshotTourShotPose(m_screenshotTour->shots[m_screenshotTourShotIndex]))
    {
        m_screenshotTourStage = ScreenshotTourStage::Finished;
        m_debugConsole.addMessage(
            DebugConsole::MessageKind::Error,
            "screenshot tour could not apply the next shot pose; stopping tour");
        return;
    }

    m_screenshotTourStage = ScreenshotTourStage::Settling;
}

bool GameApplication::processPendingMapMove()
{
    if (m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    std::optional<EventRuntimeState::PendingMapMove> pendingMapMove;
    const bool autosaveRequested = m_mapMoveAwaitingAutosave.has_value();

    if (autosaveRequested)
    {
        if (activeViewSavePreviewCapturePending())
        {
            return false;
        }

        pendingMapMove = std::move(m_mapMoveAwaitingAutosave);
        m_mapMoveAwaitingAutosave.reset();
    }
    else
    {
        pendingMapMove = m_gameplayController.consumePendingMapMove();
    }

    // A co-op session with other players: a move to another map is everyone's, so it waits for their answers
    // (GameSession::TravelProposal). A move within the map is the player's own, and one a script forces takes
    // everyone without asking.
    // The player whose command asked for the move: the local one unless another player's did.
    const PlayerId moveProposer = pendingMapMove ? m_gameSession.takePendingMoveProposer() : LocalPlayer;

    // Not the move that comes back from its autosave: that one was already voted on.
    if (pendingMapMove && !autosaveRequested && !pendingMapMove->forced && m_gameSession.coopSession()
        && !m_gameSession.guestPlayers().empty()
        && pendingMapMove->mapName && !pendingMapMove->mapName->empty() && *pendingMapMove->mapName != "0"
        && *pendingMapMove->mapName != "0."
        && !sameMapFileName(*pendingMapMove->mapName, m_gameSession.currentMapFileName()))
    {
        m_gameSession.proposeTravel(std::move(*pendingMapMove), moveProposer);
        pendingMapMove.reset();
        // The exit's dialogue was kept open for the departure; the departure now waits for the others. A guest's
        // was closed with its command, and the host's own conversation or shop is not that one.
        if (moveProposer == LocalPlayer)
        {
            m_gameSession.gameplayScreenRuntime().closeActiveDialogForMapMove();
        }
    }

    bool votedMove = false;

    if (!pendingMapMove)
    {
        pendingMapMove = m_gameSession.takePassedTravelProposal();
        votedMove = pendingMapMove.has_value();
    }

    if (!pendingMapMove)
    {
        return false;
    }

    // A trip chosen with other players in the world is paid as it sets off: every party its own fare and food, the
    // calendar once. From here on it is a paid trip like any other.
    if (pendingMapMove->unpaidCost)
    {
        std::vector<Party *> otherParties;

        for (const std::unique_ptr<GameSession::GuestPlayer> &pGuest : m_gameSession.guestPlayers())
        {
            otherParties.push_back(&pGuest->party);
        }

        if (Party *pParty = m_gameSession.partyOfPlayer(LocalPlayer))
        {
            pendingMapMove->travelTimeApplied = applyTravelCost(
                *pParty,
                otherParties,
                m_gameSession.activeWorldRuntime(),
                *pendingMapMove->unpaidCost);
        }

        pendingMapMove->unpaidCost.reset();
    }

    synchronizeSessionFromRuntime();

    const bool namesNoMap =
        !pendingMapMove->mapName
        || pendingMapMove->mapName->empty()
        || *pendingMapMove->mapName == "0"
        || *pendingMapMove->mapName == "0.";
    const std::string previousMapInstanceId = m_gameSession.mapInstanceId();

    // From inside a map instance, a move that names a map but no instance goes where the rules say (MAW's rifts: back
    // to where the party came from, or nowhere).
    if (!namesNoMap && !previousMapInstanceId.empty() && !pendingMapMove->instanceId)
    {
        const bool sameMap = sameMapFileName(*pendingMapMove->mapName, m_gameSession.currentMapFileName());
        const MapInstanceExit exit = boundGameRules().monsters.mapInstanceExit(
            *pendingMapMove->mapName, sameMap, pendingMapMove->traceSourceKind);

        switch (exit.kind)
        {
            case MapInstanceExit::Kind::Stay:
                pendingMapMove->instanceId = previousMapInstanceId;
                break;

            case MapInstanceExit::Kind::Leave:
                pendingMapMove->instanceId = std::string();
                break;

            case MapInstanceExit::Kind::Redirect:
                pendingMapMove->mapName = exit.mapFileName;
                pendingMapMove->instanceId = std::string();
                pendingMapMove->x = exit.x;
                pendingMapMove->y = exit.y;
                pendingMapMove->z = exit.z;
                pendingMapMove->directionDegrees.reset();
                pendingMapMove->useMapStartPosition = false;
                pendingMapMove->startPointName.clear();
                pendingMapMove->keepHeight = false;
                break;

            case MapInstanceExit::Kind::Refuse:
                m_gameSession.gameplayScreenRuntime().setStatusBarEvent(exit.text, 4.0f);
                return false;
        }
    }

    // The players agreed to a trip into a dungeon that is to be reset, and nothing refused it.
    if (pendingMapMove->resetMapOnDeparture)
    {
        boundGameRules().monsters.resetMap(*pendingMapMove->resetMapOnDeparture);
        pendingMapMove->resetMapOnDeparture.reset();
    }

    // An ordinary move from a map itself leads to maps themselves.
    const std::string targetMapInstanceId = pendingMapMove->instanceId.value_or(std::string());
    const bool isSameMapTeleport =
        namesNoMap
        || (!pendingMapMove->useMapStartPosition
            && targetMapInstanceId == previousMapInstanceId
            && sameMapFileName(*pendingMapMove->mapName, m_gameSession.currentMapFileName()));

    // The guests' games say that the trip begins, before this game's autosave and map load hold it; only now that
    // the rules did not refuse it and it leads to another map.
    if (votedMove && !isSameMapTeleport && m_pCoopSession != nullptr && !m_gameSession.guestPlayers().empty())
    {
        m_pCoopSession->hostTravelDeparting();
    }

    // Like the original, autosave on the map being left, before its leave events run. Travel that already spent
    // its days, food or fare autosaves on arrival instead, so the save never holds a paid trip not yet taken, and so
    // does every move in a world that autosaves on arrival (MM9).
    if (!isSameMapTeleport
        && !autosaveRequested
        && !pendingMapMove->travelTimeApplied
        && !worldAutosavesOnArrival(m_gameSession.currentMapFileName())
        && requestAutosave())
    {
        m_mapMoveAwaitingAutosave = std::move(pendingMapMove);
        return false;
    }

    // The item that leads there is used only now, after the autosave of the map being left, which so holds it unused
    // (a MAW dimension map still a map, its rift not open). The rules may still refuse: the party stays.
    if (pendingMapMove->travelItem)
    {
        if (!m_gameSession.gameplayItemService().useTravelItemForMove(
                m_gameSession.gameplayScreenRuntime(), *pendingMapMove->travelItem))
        {
            return false;
        }

        // What the rules gave or took (the rift's portal) is the session's too.
        synchronizeSessionFromRuntime();
    }

    const auto applyMapMoveDirection = [this, &pendingMapMove]()
    {
        if (!pendingMapMove->directionDegrees.has_value() || m_pMapSceneRuntime == nullptr)
        {
            return;
        }

        const float yawRadians = mapMoveHeadingDegreesToYawRadians(*pendingMapMove->directionDegrees);

        if (m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
        {
            m_outdoorGameView.setCameraAngles(yawRadians, m_outdoorGameView.cameraPitchRadians());
        }
        else if (m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            m_indoorRenderer.setCameraAngles(yawRadians, m_indoorRenderer.cameraPitchRadians());
        }
    };
    // A move inside the map is the player's own: another player's party is put there and its game told
    // (GameSession::GuestPlayer::bodyOrderSerial); the local party stays where it is.
    if (GameSession::GuestPlayer *pMovedGuest = isSameMapTeleport ? m_gameSession.guestPlayer(moveProposer) : nullptr)
    {
        pMovedGuest->body.x = static_cast<float>(pendingMapMove->x);
        pMovedGuest->body.y = static_cast<float>(pendingMapMove->y);
        pMovedGuest->body.footZ = static_cast<float>(pendingMapMove->z);

        if (pendingMapMove->directionDegrees)
        {
            pMovedGuest->body.yawRadians = mapMoveHeadingDegreesToYawRadians(*pendingMapMove->directionDegrees);
        }

        ++pMovedGuest->bodyOrderSerial;
        return true;
    }

    if (isSameMapTeleport)
    {
        // A chest that teleports its opener (The Barrow Downs) stays open, as in the original: the party is moved
        // behind the loot screen and can still take the items.
        closeTransientGameplayUiForMapMove(true);
        const std::string previousMapFileName = m_gameSession.currentMapFileName();
        if (m_pMapSceneRuntime != nullptr
            && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
            && m_pOutdoorPartyRuntime != nullptr)
        {
            // {keepHeight = true} within the map too: the party arrives at z in the air and falls (as across maps).
            m_pOutdoorPartyRuntime->teleportTo(
                static_cast<float>(pendingMapMove->x),
                static_cast<float>(pendingMapMove->y),
                static_cast<float>(pendingMapMove->z),
                pendingMapMove->keepHeight
            );
        }
        else if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
        {
            IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
            pIndoorRuntime->partyRuntime().teleportPartyPosition(
                static_cast<float>(pendingMapMove->x),
                static_cast<float>(pendingMapMove->y),
                static_cast<float>(pendingMapMove->z));
        }

        applyMapMoveDirection();

        m_gameAudioSystem.playCommonSound(SoundId::Teleport, GameAudioSystem::PlaybackGroup::Ui);
        synchronizeSessionFromRuntime();
        GAMEPLAY_DEBUG_TRACE_BLOCK(
            logMapArrived(
                previousMapFileName,
                m_gameSession.currentMapFileName(),
                *pendingMapMove,
                true,
                m_gameSession.gameMinutes());
        );
        return true;
    }

    const LoadingOverlayScreen::Presentation loadingPresentation = pendingMapMove->useFullscreenLoading
        ? LoadingOverlayScreen::Presentation::Fullscreen
        : LoadingOverlayScreen::Presentation::DungeonTransition;
    beginLoadingOverlay(loadingPresentation, pendingMapMove->mapName.value_or(std::string()));
    closeTransientGameplayUiForMapMove(false);

    EventRuntimeState *pLeavingRuntimeState =
        m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;
    executeCurrentMapOnLeaveEvents(pendingMapMove->mapName.value_or(std::string()));
    PendingMapLeaveOutputs onLeaveOutputs = pLeavingRuntimeState != nullptr
        ? consumePendingMapLeaveOutputs(*pLeavingRuntimeState)
        : PendingMapLeaveOutputs{};

    const std::string targetMapName = *pendingMapMove->mapName;
    const std::string previousMapFileName = m_gameSession.currentMapFileName();

    captureCurrentSceneState();

    m_gameSession.setCurrentMapFileName(targetMapName);
    m_gameSession.setMapInstanceId(targetMapInstanceId);
    pumpLoadingOverlayAnimation();

    if (!loadCurrentSessionMapKeepingHeldItem(true))
    {
        m_gameSession.setCurrentMapFileName(previousMapFileName);
        m_gameSession.setMapInstanceId(previousMapInstanceId);
        const bool previousMapRestored = loadCurrentSessionMapKeepingHeldItem(true);

        if (previousMapRestored && m_pMapSceneRuntime != nullptr)
        {
            EventRuntimeState *pRestoredRuntimeState = m_pMapSceneRuntime->eventRuntimeState();

            if (pRestoredRuntimeState != nullptr)
            {
                appendPendingMapLeaveOutputs(*pRestoredRuntimeState, std::move(onLeaveOutputs));
            }
        }

        cancelLoadingOverlay();
        return false;
    }

    if (pendingMapMove->beaconRecall && m_lastMapLayoutReset)
    {
        pendingMapMove->useMapStartPosition = true;
        pendingMapMove->directionDegrees.reset();
    }

    EventRuntimeState *pArrivingRuntimeState =
        m_pMapSceneRuntime != nullptr ? m_pMapSceneRuntime->eventRuntimeState() : nullptr;

    if (pArrivingRuntimeState != nullptr)
    {
        appendPendingMapLeaveOutputs(*pArrivingRuntimeState, std::move(onLeaveOutputs));
    }

    if (m_pMapSceneRuntime != nullptr
        && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
        && m_pOutdoorPartyRuntime != nullptr
        && !pendingMapMove->useMapStartPosition)
    {
        m_pOutdoorPartyRuntime->teleportTo(
            static_cast<float>(pendingMapMove->x),
            static_cast<float>(pendingMapMove->y),
            static_cast<float>(pendingMapMove->z),
            pendingMapMove->keepHeight
        );
    }
    else if (m_pMapSceneRuntime != nullptr
             && m_pMapSceneRuntime->kind() == SceneKind::Outdoor
             && !pendingMapMove->startPointName.empty()
             && !m_outdoorGameView.movePartyToStartPoint(pendingMapMove->startPointName))
    {
        std::cerr << "GameApplication: map " << targetMapName << " has no start point '"
                  << pendingMapMove->startPointName << "'; using its party start\n";
    }
    else if (m_pMapSceneRuntime != nullptr
             && m_pMapSceneRuntime->kind() == SceneKind::Indoor
             && !pendingMapMove->useMapStartPosition)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(m_pMapSceneRuntime.get());
        pIndoorRuntime->partyRuntime().teleportPartyPosition(
            static_cast<float>(pendingMapMove->x),
            static_cast<float>(pendingMapMove->y),
            static_cast<float>(pendingMapMove->z));
    }

    applyMapMoveDirection();
    float arrivedGameMinutes = m_gameSession.gameMinutes();
    if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
    {
        arrivedGameMinutes = pWorldRuntime->gameMinutes();
    }
    GAMEPLAY_DEBUG_TRACE_BLOCK(
        logMapArrived(previousMapFileName, targetMapName, *pendingMapMove, false, arrivedGameMinutes);
    );

    // The states of instances the rules have ended are of no more use.
    m_gameSession.discardEndedMapInstances();

    if (isDungeonMapFileName(targetMapName) && !sameMapFileName(previousMapFileName, targetMapName))
    {
        Party *pParty = m_pMapSceneRuntime != nullptr ? &m_pMapSceneRuntime->party() : nullptr;
        const std::optional<size_t> memberIndex =
            pParty != nullptr ? chooseRandomActablePartyMember(*pParty) : std::nullopt;

        if (memberIndex.has_value())
        {
            m_gameSession.gameplayScreenRuntime().queueDelayedSpeechReaction(
                *memberIndex,
                SpeechId::EnterDungeon,
                EnterDungeonSpeechDelaySeconds);
        }
    }

    synchronizeSessionFromRuntime();
    reachLoadingProgress(LoadingSessionFraction);
    completeLoadingOverlay();

    if (pendingMapMove->travelTimeApplied)
    {
        if (IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime())
        {
            pWorldRuntime->requestTravelAutosave();
        }
    }
    else if (worldAutosavesOnArrival(targetMapName))
    {
        requestAutosave();
    }

    return true;
}

bool GameApplication::worldAutosavesOnArrival(const std::string &mapFileName) const
{
    const MapStatsEntry *pMap = m_gameDataLoader.getMapStats().findByFileName(toLowerCopy(mapFileName));
    return m_activeWorldManifest.autosaveOnArrival && pMap != nullptr && pMap->worldId == m_activeWorldManifest.id;
}

bool GameApplication::requestAutosave()
{
    // The preview needs a rendered frame; the Noop renderer (headless runs) never produces one.
    if (bgfx::getRendererType() == bgfx::RendererType::Noop)
    {
        return false;
    }

    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    return pWorldRuntime != nullptr && pWorldRuntime->requestTravelAutosave();
}

bool GameApplication::activeViewSavePreviewCapturePending() const
{
    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Outdoor)
    {
        return m_outdoorGameView.savePreviewCapturePending();
    }

    if (m_pMapSceneRuntime != nullptr && m_pMapSceneRuntime->kind() == SceneKind::Indoor)
    {
        return m_indoorGameView.savePreviewCapturePending();
    }

    return false;
}

void GameApplication::closeTransientGameplayUiForMapMove(bool keepLootView)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    const bool lootViewKept = keepLootView
        && pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr);

    if (pWorldRuntime != nullptr && !lootViewKept)
    {
        if (pWorldRuntime->activeChestView() != nullptr)
        {
            pWorldRuntime->commitActiveChestView();
            pWorldRuntime->closeActiveChestView();
        }

        if (pWorldRuntime->activeCorpseView() != nullptr)
        {
            pWorldRuntime->commitActiveCorpseView();
            pWorldRuntime->closeActiveCorpseView();
        }
    }

    m_gameAudioSystem.resumeBackgroundMusic();
    screenRuntime.stopHouseVideoPlayback();
    screenRuntime.closeHouseShopOverlay();
    screenRuntime.closeTransportSchedule();
    // An event that shows a message and moves the party within the map (a trapdoor, a sinking disc) keeps its window.
    screenRuntime.closeActiveDialogForMapMove(keepLootView);
    GameplayFormationBuilder::close(screenRuntime);
    GameplaySoloBarSelector::close(screenRuntime);
    GameplayMenuRing::close(screenRuntime);

    if (!lootViewKept)
    {
        screenRuntime.closeInventoryNestedOverlay();
        screenRuntime.resetLootOverlayInteractionState();
        screenRuntime.lootSummaryOverlay() = {};
    }
}

bool GameApplication::processPendingArcomageGame()
{
    if (m_screenManager.activeScreen() != nullptr || m_pAssetFileSystem == nullptr)
    {
        return false;
    }

    const std::optional<EventRuntimeState::PendingArcomageGame> pendingArcomageGame =
        m_gameplayController.consumePendingArcomageGame();

    if (!pendingArcomageGame.has_value())
    {
        return false;
    }

    Party *pParty = nullptr;

    if (m_pMapSceneRuntime != nullptr)
    {
        pParty = &m_pMapSceneRuntime->party();
    }
    else if (m_gameSession.partyState().has_value())
    {
        pParty = &*m_gameSession.partyState();
    }

    if (pParty == nullptr)
    {
        return false;
    }

    const HouseEntry *pHouseEntry = m_gameDataLoader.getHouseTable().get(pendingArcomageGame->houseId);
    const ArcomageTavernRule *pRule = m_gameDataLoader.getArcomageLibrary().ruleForHouse(pendingArcomageGame->houseId);

    if (pHouseEntry == nullptr || pRule == nullptr)
    {
        return false;
    }

    const Character *pActiveMember = pParty->activeMember();
    const std::string playerName =
        (pActiveMember != nullptr && !pActiveMember->name.empty()) ? pActiveMember->displayName() : Engine::tr("Party");
    const std::string opponentName = !pHouseEntry->proprietorName.empty()
        ? Engine::localizeRecord(pHouseEntry->proprietorName, "house", pHouseEntry->id, "proprietor_name")
        : Engine::localizeRecord(pHouseEntry->name, "house", pHouseEntry->id, "name", "house");
    int winGoldReward = 0;

    if (!pParty->campaign().hasArcomageWinAt(pendingArcomageGame->houseId))
    {
        winGoldReward = static_cast<int>(pHouseEntry->priceMultiplier * 100.0f);
    }

    std::unique_ptr<ArcomageScreen> pScreen = std::make_unique<ArcomageScreen>(
        *m_pAssetFileSystem,
        &m_gameAudioSystem,
        m_gameDataLoader.getArcomageLibrary(),
        pendingArcomageGame->houseId,
        playerName,
        opponentName,
        winGoldReward,
        SDL_GetTicks()
    );
    m_screenManager.setActiveScreen(std::move(pScreen));

    return true;
}

bool GameApplication::processPendingPartyDefeat()
{
    if (m_pAssetFileSystem == nullptr
        || m_screenManager.activeScreen() != nullptr
        || m_pendingPartyDefeatRespawnMapFileName.has_value()
        || m_pendingPartyDefeatReloadAutosave
        || !shouldTriggerPartyDefeat())
    {
        return false;
    }

    m_gameSession.playthroughStatistics().recordPartyWipe();
    PartyDefeatCutscene cutscene = {PartyDefeatCutsceneDirectory, {}};

    if (partyDefeatIsLost())
    {
        m_pendingPartyDefeatReloadAutosave = true;
        const std::string &movie = m_activeWorldManifest.partyDeath.otherwiseMovie;
        cutscene.stem = movie.empty() ? std::string() : resolveEventMovieStem(*m_pAssetFileSystem, movie);
    }
    else
    {
        const MapStartDestination respawnDestination = resolvePartyDefeatRespawnDestination();
        m_pendingPartyDefeatRespawnMapFileName = respawnDestination.mapFileName;
        m_pendingPartyDefeatRespawnStart = respawnDestination.start;
        cutscene = resolvePartyDefeatCutscene();
    }

    // No movie (MM9's wake in Arslegard): straight on.
    if (cutscene.stem.empty())
    {
        finishPartyDefeat();
        return true;
    }

    std::unique_ptr<CutsceneVideoScreen> pScreen = std::make_unique<CutsceneVideoScreen>(
        *m_pAssetFileSystem,
        &m_gameAudioSystem,
        cutscene.directory,
        cutscene.stem,
        m_screenManager.currentMode());
    m_screenManager.setActiveScreen(std::move(pScreen));
    return true;
}

void GameApplication::applyRulesMapLeave()
{
    // The scene's event context is its world.
    IGameplayWorldRuntime *pWorld = m_pMapSceneRuntime != nullptr
        ? dynamic_cast<IGameplayWorldRuntime *>(m_pMapSceneRuntime->sceneEventContext())
        : nullptr;

    if (pWorld != nullptr)
    {
        m_pMapSceneRuntime->party().rules().monsters.leaveMap(*pWorld);
    }
}

bool GameApplication::executeCurrentMapOnLeaveEvents(const std::string &destinationMapName)
{
    if (IGameplayWorldRuntime *pWorld = m_gameSession.activeWorldRuntime())
    {
        pWorld->drainModEvents();
    }
    if (m_pMapSceneRuntime == nullptr)
    {
        return false;
    }

    EventRuntimeState *pRuntimeState = m_pMapSceneRuntime->eventRuntimeState();

    if (pRuntimeState == nullptr)
    {
        return false;
    }

    applyRulesMapLeave();
    EventRuntime eventRuntime = {};
    eventRuntime.bindHouseTable(&m_gameDataLoader.getHouseTable());
    eventRuntime.bindNpcDialogTable(&m_gameDataLoader.getNpcDialogTable());
    // The events read where the party goes (a world's companion says goodbye only when it leaves the world).
    EventRuntimeState::ActiveHookContext leaveContext = {};
    leaveContext.kind = EventRuntimeHookKind::MapTransition;
    leaveContext.destinationMapName = destinationMapName;
    const std::optional<EventRuntimeState::ActiveHookContext> previousContext = pRuntimeState->activeHookContext;
    pRuntimeState->activeHookContext = leaveContext;
    const bool executed = eventRuntime.executeOnLeaveEvents(
        m_pMapSceneRuntime->localEventProgram(),
        m_pMapSceneRuntime->globalEventProgram(),
        *pRuntimeState,
        &m_pMapSceneRuntime->party(),
        m_pMapSceneRuntime->sceneEventContext());
    pRuntimeState->activeHookContext = previousContext;
    return executed;
}

bool GameApplication::processPendingCompletionCertificate()
{
    if (m_pAssetFileSystem == nullptr || m_pMapSceneRuntime == nullptr || m_screenManager.activeScreen() != nullptr)
    {
        return false;
    }

    // A story's ending movie, and a cinematic (pending or playing: MM9's epilogue in the Hall of the Gods), play before
    // its certificate.
    const EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState != nullptr && (pRuntimeState->pendingMovie || pRuntimeState->pendingReturnToMainMenu
            || pRuntimeState->pendingCinematic))
    {
        return false;
    }

    if (m_gameSession.cinematicRuntime().takesOverView())
    {
        return false;
    }

    // A window still open (a story's closing text after its cinematic, D-56) is read and closed first.
    if (m_gameSession.gameplayScreenRuntime().activeEventDialog().isActive)
    {
        return false;
    }

    const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return false;
    }

    EventRuntimeState *pState = m_gameplayController.eventRuntimeState();
    if (pState && pState->checkModEndings)
    {
        for (const ContentModManifest &mod : m_gameDataLoader.contentMods())
        {
            for (const ContentModEnding &ending : mod.endings)
            {
                const std::string key = "mod_ending:" + mod.id + ":" + ending.id;
                const auto it = pState->namedGlobalVars.find(key);
                if (it == pState->namedGlobalVars.end() || (it->second != 1 && it->second != 2))
                {
                    continue;
                }
                const bool play = it->second == 1 && ending.video && !m_settings.skipEventCutscenes;
                it->second = play ? 2 : 3;
                m_gameSession.setNamedGlobalVar(key, it->second);
                if (play)
                {
                    m_screenManager.setActiveScreen(std::make_unique<CutsceneVideoScreen>(*m_pAssetFileSystem,
                        &m_gameAudioSystem, Engine::AssetFileSystem::privateModPath(mod.id, "assets/videos"),
                        ending.id, m_screenManager.currentMode()));
                    return true;
                }
                CompletionCertificate certificate;
                certificate.id = "mod_" + mod.id + "_" + ending.id;
                certificate.art = Engine::AssetFileSystem::privateModPath(
                    mod.id, "assets/endings/" + ending.id + ".png");
                certificate.headline = Engine::localizeOwned(ending.headline, mod.id, "ending:" + ending.id);
                certificate.text = Engine::localizeOwned(ending.text, mod.id, "ending:" + ending.id);
                m_gameInputSystem.suppressMouseButtonsUntilReleased();
                m_screenManager.setActiveScreen(std::make_unique<WinGameScreen>(
                    *m_pAssetFileSystem, certificate, m_screenManager.currentMode()));
                return true;
            }
        }
        pState->checkModEndings = false;
    }

    if (!m_completionCertificatesLoaded)
    {
        m_completionCertificatesLoaded = true;
        std::string error;

        if (!loadCompletionCertificates(*m_pAssetFileSystem, m_completionCertificates, error))
        {
            std::cerr << "Completion certificates: " << error << '\n';
        }
    }

    Party &party = m_pMapSceneRuntime->party();
    const int64_t now = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();

    for (const std::string &id : recordNewCompletions(party, m_completionCertificates, pWorldRuntime->gameMinutes(), now))
    {
        m_pendingCompletionCertificateIds.push_back(id);
    }

    if (m_pendingCompletionCertificateIds.empty())
    {
        return false;
    }

    const std::string id = m_pendingCompletionCertificateIds.front();
    m_pendingCompletionCertificateIds.erase(m_pendingCompletionCertificateIds.begin());
    const auto definition = std::find_if(
        m_completionCertificates.begin(),
        m_completionCertificates.end(),
        [&id](const CompletionCertificateDefinition &candidate)
        {
            return candidate.id == id;
        });

    if (definition == m_completionCertificates.end())
    {
        return false;
    }

    const RulesetSelection &ruleset = m_gameSession.ruleset();
    CompletionCertificate certificate =
        buildCompletionCertificate(*definition, m_completionCertificates, party, ruleset.options.scenario);

    if (!ruleset.isStandard())
    {
        std::string error;
        const std::optional<RulesetDefinition> rulesetDefinition =
            loadRulesetDefinition(*m_pAssetFileSystem, ruleset.id, error);
        certificate.rulesetLabel = certificateRulesetLabel(ruleset, rulesetDefinition ? rulesetDefinition->name : "");
    }

    m_gameSession.gameplayScreenRuntime().closeActiveEventDialog();
    m_gameInputSystem.suppressMouseButtonsUntilReleased();
    m_screenManager.setActiveScreen(std::make_unique<WinGameScreen>(
        *m_pAssetFileSystem, certificate, m_screenManager.currentMode()));
    return true;
}

bool GameApplication::processPendingEventMovie()
{
    if (m_pAssetFileSystem == nullptr || m_screenManager.activeScreen() != nullptr)
    {
        return false;
    }

    EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState == nullptr || !pRuntimeState->pendingMovie.has_value())
    {
        return false;
    }

    std::optional<EventRuntimeState::PendingMovie> pendingMovie = std::move(pRuntimeState->pendingMovie);
    pRuntimeState->pendingMovie.reset();

    // A hosted game's guests see the movie too, each by its own settings.
    m_pCoopSession->hostPresentation(Coop::PresentationMovie, pendingMovie->movieName);

    if (m_settings.skipEventCutscenes)
    {
        return true;
    }

    const std::string movieStem = resolveEventMovieStem(*m_pAssetFileSystem, pendingMovie->movieName);

    if (movieStem.empty())
    {
        return false;
    }

    std::unique_ptr<CutsceneVideoScreen> pScreen = std::make_unique<CutsceneVideoScreen>(
        *m_pAssetFileSystem,
        &m_gameAudioSystem,
        EventMovieCutsceneDirectory,
        movieStem,
        m_screenManager.currentMode());
    m_screenManager.setActiveScreen(std::move(pScreen));
    return true;
}

bool GameApplication::processPendingReturnToMainMenu()
{
    if (m_screenManager.activeScreen() != nullptr)
    {
        return false;
    }

    EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState == nullptr
        || !pRuntimeState->pendingReturnToMainMenu
        || pRuntimeState->pendingMovie.has_value())
    {
        return false;
    }

    pRuntimeState->pendingReturnToMainMenu = false;
    m_gameSession.gameplayScreenRuntime().closeActiveEventDialog();
    openMainMenuScreen();
    return true;
}

bool GameApplication::processPendingDimensionDoorOverlay()
{
    EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState == nullptr || !pRuntimeState->pendingDimensionDoorOverlay)
    {
        return false;
    }

    pRuntimeState->pendingDimensionDoorOverlay = false;

    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();

    if (!screenRuntime.ensureDimensionDoorDestinationsLoaded())
    {
        screenRuntime.setStatusBarEvent(Engine::tr("Dimension Door destinations unavailable"));
        return false;
    }

    const Party *pParty = screenRuntime.partyReadOnly();
    const size_t casterMemberIndex = pParty != nullptr ? pParty->activeMemberIndex() : 0;
    screenRuntime.openUtilitySpellOverlay(
        GameplayUiController::UtilitySpellOverlayMode::DimensionDoor,
        spellIdValue(SpellId::TownPortal),
        casterMemberIndex);
    screenRuntime.resetUtilitySpellOverlayInteractionState();
    screenRuntime.setStatusBarEvent(Engine::tr("You feel high magic presence here."), 4.0f);
    return true;
}

bool GameApplication::processPendingTownPortalOverlay()
{
    EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState == nullptr || !pRuntimeState->pendingTownPortalOverlay)
    {
        return false;
    }

    pRuntimeState->pendingTownPortalOverlay = false;

    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();

    if (!screenRuntime.ensureTownPortalDestinationsLoaded())
    {
        screenRuntime.setStatusBarEvent(Engine::tr("Town Portal data missing"));
        return false;
    }

    // As a Gate Master casts it (GameplayDialogController, CastTownPortal): free, at Grandmaster.
    const Party *pParty = screenRuntime.partyReadOnly();
    const size_t casterMemberIndex = pParty != nullptr ? pParty->activeMemberIndex() : 0;
    screenRuntime.openUtilitySpellOverlay(
        GameplayUiController::UtilitySpellOverlayMode::TownPortal,
        spellIdValue(SpellId::TownPortal),
        casterMemberIndex);
    GameplayUiController::UtilitySpellOverlayState &overlay = screenRuntime.utilitySpellOverlay();
    overlay.skillLevelOverride = 10;
    overlay.skillMasteryOverride = SkillMastery::Grandmaster;
    overlay.spendMana = false;
    overlay.applyRecovery = false;
    overlay.bypassGameplayCasterValidation = true;
    screenRuntime.resetUtilitySpellOverlayInteractionState();
    screenRuntime.setStatusBarEvent(Engine::tr("Choose Town Portal destination"), 4.0f);
    return true;
}

void GameApplication::handleCompletedPartyDefeatScreen()
{
    if (!m_pendingPartyDefeatRespawnMapFileName.has_value() && !m_pendingPartyDefeatReloadAutosave)
    {
        return;
    }

    CutsceneVideoScreen *pCutsceneScreen = dynamic_cast<CutsceneVideoScreen *>(m_screenManager.activeScreen());

    if (pCutsceneScreen == nullptr || !pCutsceneScreen->shouldClose())
    {
        return;
    }

    m_gameInputSystem.suppressMouseButtonsUntilReleased();
    m_screenManager.setActiveScreen(nullptr);
    m_gameSession.gameplayScreenRuntime().interactionState().menuToggleLatch = true;
    finishPartyDefeat();
}

void GameApplication::finishPartyDefeat()
{
    if (m_pendingPartyDefeatReloadAutosave)
    {
        // MM9's game over (cshell.dll 0x10034460): the autosave; without one the main menu.
        const auto path = autosavePath(m_gameSession.playthroughStatistics().playthroughId());
        const bool loaded = quickLoadFromPath(path, true);
        m_pendingPartyDefeatReloadAutosave = false;
        if (!loaded && m_screenManager.currentMode() != AppMode::LoadMenu)
        {
            openMainMenuScreen();
        }

        return;
    }

    const bool warded = m_pMapSceneRuntime && m_pMapSceneRuntime->party().hasPartyBuff(PartyBuffId::GuardianAngel);
    applyPartyDefeatConsequences();
    if (respawnPartyAfterDefeat(true) && warded)
    {
        m_gameSession.gameplayFxService().triggerSpellHud(spellIdValue(SpellId::GuardianAngel));
    }
    m_pendingPartyDefeatRespawnMapFileName.reset();
    m_pendingPartyDefeatRespawnStart.reset();
}

void GameApplication::handleCompletedEventMovieScreen()
{
    if (m_pendingPartyDefeatRespawnMapFileName.has_value() || m_pendingPartyDefeatReloadAutosave)
    {
        return;
    }

    CutsceneVideoScreen *pCutsceneScreen = dynamic_cast<CutsceneVideoScreen *>(m_screenManager.activeScreen());

    if (pCutsceneScreen == nullptr || !pCutsceneScreen->shouldClose())
    {
        return;
    }

    EventRuntimeState *pRuntimeState = m_gameplayController.eventRuntimeState();

    if (pRuntimeState != nullptr && pRuntimeState->pendingReturnToMainMenu)
    {
        pRuntimeState->pendingReturnToMainMenu = false;
        m_gameInputSystem.suppressMouseButtonsUntilReleased();
        openMainMenuScreen();
        return;
    }

    m_gameInputSystem.suppressMouseButtonsUntilReleased();
    m_screenManager.setActiveScreen(nullptr);
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    screenRuntime.updatePreviousKeyboardStateSnapshot(m_gameInputSystem.frame().keyboardState());
    screenRuntime.interactionState().menuToggleLatch = true;
}

void GameApplication::handleCompletedWinGameScreen()
{
    WinGameScreen *pWinGameScreen = dynamic_cast<WinGameScreen *>(m_screenManager.activeScreen());

    if (pWinGameScreen == nullptr)
    {
        return;
    }

    if (const std::optional<ScreenshotCaptureService::Region> region = pWinGameScreen->takeCaptureRegion())
    {
        saveCompletionCertificateImage(pWinGameScreen->certificate().id, *region);
    }

    if (!pWinGameScreen->shouldClose())
    {
        return;
    }

    m_gameInputSystem.suppressMouseButtonsUntilReleased();
    m_screenManager.setActiveScreen(nullptr);
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    screenRuntime.updatePreviousKeyboardStateSnapshot(m_gameInputSystem.frame().keyboardState());
    screenRuntime.interactionState().menuToggleLatch = true;
}

void GameApplication::saveCompletionCertificateImage(
    const std::string &certificateId,
    const ScreenshotCaptureService::Region &region)
{
    const std::time_t timestamp = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
    std::string stamp = "undated";

    if (const std::tm *pLocal = std::localtime(&timestamp))
    {
        std::ostringstream formatted;
        formatted << std::put_time(pLocal, "%Y-%m-%d_%H-%M-%S");
        stamp = formatted.str();
    }

    // The user data folder is the working directory (UserDataPaths.h), so certificates sit beside saves.
    const std::filesystem::path path =
        std::filesystem::path(CompletionCertificateDirectory) / ("openyamm_" + certificateId + "_" + stamp + ".png");
    m_screenshotCaptureService.requestCapture(
        path,
        [this](bool success, const std::string &message)
        {
            std::cout << "Completion certificate: " << message << std::endl;

            if (success)
            {
                m_gameSession.gameplayScreenRuntime().setStatusBarEvent(
                    Engine::tr("Certificate saved in the certificates folder"), 6.0f);
            }
        },
        region);
}

bool GameApplication::shouldTriggerPartyDefeat() const
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return false;
    }

    // A guest's game knows no party but its own and decides no defeat: the host's game does, for everyone
    // (applyPartyDefeatConsequences), and a guest down alone waits for help or returns.
    if (m_gameSession.coopReplica())
    {
        return false;
    }

    // A co-op session is lost only when no player's party can act; one party down waits for help or returns
    // (GameSession::anyPlayerCanAct, returnDownedPlayer).
    return !m_pMapSceneRuntime->party().hasActableMember()
        && (m_gameSession.guestPlayers().empty() || !m_gameSession.anyPlayerCanAct());
}

bool GameApplication::coopTestCommandsAllowed() const
{
    return m_settings.coopTestCommands;
}

void GameApplication::setCoopAvatarMember(size_t member)
{
    const int chosen = int(std::min<size_t>(member, 254));

    if (chosen == m_settings.coopAvatarMember)
    {
        return;
    }

    m_settings.coopAvatarMember = chosen;
    std::string error;
    saveSettings(m_settings, error);
    // A host's own players list is made from the setting; a guest's host is told.
    m_pCoopSession->tellOwnAvatar();
}

bool GameApplication::coopSyncPlayers(PlayerId around, std::optional<PlayerId> only, std::string &message)
{
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    const std::optional<GameplayPlayerBody> centre = m_gameSession.bodyOfPlayer(around);

    if (pWorldRuntime == nullptr || !centre || m_gameSession.coopReplica())
    {
        message = "only a host with that player on its map gathers the players";
        return false;
    }

    // Two steps apart along the map's east: nearer, a body fills the other's view.
    constexpr float Spacing = 192.0f;
    float offset = Spacing;
    size_t moved = 0;

    if (around != LocalPlayer && (!only || *only == LocalPlayer))
    {
        pWorldRuntime->teleportParty(centre->x + offset, centre->y, centre->footZ);
        synchronizeSessionFromRuntime();
        offset += Spacing;
        ++moved;
    }

    for (const std::unique_ptr<GameSession::GuestPlayer> &pGuest : m_gameSession.guestPlayers())
    {
        if (pGuest->id == around || (only && *only != pGuest->id))
        {
            continue;
        }

        pGuest->body = GameplayPlayerBody{centre->x + offset, centre->y, centre->footZ, centre->yawRadians};
        // Its own game puts it there.
        ++pGuest->bodyOrderSerial;
        offset += Spacing;
        ++moved;
    }

    message = std::to_string(moved) + " player(s) put beside player " + std::to_string(int(around));
    return true;
}

bool GameApplication::returnDownedPlayer(PlayerId player, std::string &message)
{
    Party *pParty = m_gameSession.partyOfPlayer(player);
    IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();
    const std::optional<GameplayPlayerBody> &arrival = m_gameSession.mapArrivalBody();

    if (pParty == nullptr || pWorldRuntime == nullptr || !arrival)
    {
        message = "no such player in a loaded map";
        return false;
    }

    if (pParty->hasActableMember())
    {
        message = "the player's party is not down";
        return false;
    }

    if (m_gameSession.playerDownSeconds(player) < GameSession::DownedReturnSeconds)
    {
        message = "a downed player may return after "
            + std::to_string(int(GameSession::DownedReturnSeconds)) + " seconds";
        return false;
    }

    // A death counted and everyone on their feet, for this party alone. The place is where the players arrived on
    // this map: the walk back is the cost. The gold stays (the user's decision of 2026-11-21: a player who falls
    // beside the others loses none; a defeat of everyone is still the ruleset's defeat).
    pParty->campaign().addEventVariableValue(static_cast<uint16_t>(EvtVariable::NumDeaths), 1);
    pParty->reviveAndRestoreAll();

    if (player == LocalPlayer)
    {
        pWorldRuntime->teleportParty(arrival->x, arrival->y, arrival->footZ);
        synchronizeSessionFromRuntime();
    }
    else if (GameSession::GuestPlayer *pGuest = m_gameSession.guestPlayer(player))
    {
        pGuest->body = *arrival;
        // Its own game puts it there.
        ++pGuest->bodyOrderSerial;
    }

    message = "player " + std::to_string(int(player)) + " returned";
    return true;
}

std::string GameApplication::resolvePartyDefeatRespawnMapFileName() const
{
    return resolvePartyDefeatRespawnDestination().mapFileName;
}

GameApplication::MapStartDestination GameApplication::resolvePartyDefeatRespawnDestination() const
{
    const std::string currentMapFileName = toLowerCopy(m_gameSession.currentMapFileName());
    const WorldPartyDeathDefinition &worldDeath = m_activeWorldManifest.partyDeath;

    // Everyone travels together. Each party's own ward determines its gold and revival HP.
    if (m_pMapSceneRuntime)
    {
        const Party &party = m_pMapSceneRuntime->party();
        const auto &temple = party.campaign().lastTemple();
        if (temple && m_gameDataLoader.getMapStats().findByFileName(temple->mapFileName)
            && (party.hasPartyBuff(PartyBuffId::GuardianAngel)
                || std::ranges::any_of(m_gameSession.guestPlayers(), [](const auto &guest)
                    { return guest->party.hasPartyBuff(PartyBuffId::GuardianAngel); })))
        {
            return MapStartDestination{
                .mapFileName = temple->mapFileName,
                .start = DebugMapJumpStart{temple->x, temple->y, temple->z, temple->directionYawUnits},
            };
        }
    }

    // A content mod's own rule for its maps (mod.yml `defeats`) comes before the world's and the continent's.
    if (const std::optional<ContentModDefeatMatch> rule = partyDefeatModRule())
    {
        const ContentModDefeat &defeat = *rule->pDefeat;
        return MapStartDestination{
            .mapFileName = defeat.wakeMap,
            .start = DebugMapJumpStart{
                .x = defeat.position[0],
                .y = defeat.position[1],
                .z = defeat.position[2],
                .directionYawUnits = contentModYawUnits(defeat.facingDegrees),
            },
        };
    }

    // A world's own death destination (world.yml partyDeath) for a defeat in one of its maps.
    if (worldPartyDeathApplies())
    {
        return MapStartDestination{
            .mapFileName = toLowerCopy(worldDeath.mapFileName),
            .start = DebugMapJumpStart{
                .x = worldDeath.position[0],
                .y = worldDeath.position[1],
                .z = worldDeath.position[2],
                .directionYawUnits = worldDeath.directionYawUnits,
            },
        };
    }

    // The death point the current map's world gives its death area (world.yml deathPoints, Kore S-10).
    if (const MapStatsEntry *pCurrentMap = m_gameDataLoader.getMapStats().findByFileName(currentMapFileName))
    {
        const std::vector<WorldManifest> *pWorlds = m_gameDataLoader.loadedWorldManifests();
        const WorldManifest::DeathPoint *pPoint = pWorlds != nullptr
            ? findWorldDeathPoint(*pWorlds, pCurrentMap->worldId,
                effectiveRespawnAreaIdForMap(*pCurrentMap, currentMapFileName))
            : nullptr;

        if (pPoint != nullptr)
        {
            return MapStartDestination{
                .mapFileName = toLowerCopy(pPoint->mapFileName),
                .start = DebugMapJumpStart{
                    .x = pPoint->position[0],
                    .y = pPoint->position[1],
                    .z = pPoint->position[2],
                    .directionYawUnits = pPoint->directionYawUnits,
                },
            };
        }
    }

    // The continent's death maps: in an Arena, those of the continent the party came from.
    const std::string continentMapFileName = partyDefeatContinentMapFileName();
    const MapStatsEntry *pContinentMap = m_gameDataLoader.getMapStats().findByFileName(continentMapFileName);

    if (pContinentMap != nullptr)
    {
        const MergedContinentSettingEntry *pContinentSetting =
            m_gameDataLoader.findMergedContinentSettingsForMap(*pContinentMap);

        if (pContinentSetting != nullptr)
        {
            const std::string deathMap1 = normalizedDeathMapName(pContinentSetting->deathMap1);
            const std::string deathMap2 = normalizedDeathMapName(pContinentSetting->deathMap2);

            if (!deathMap1.empty() || !deathMap2.empty())
            {
                const MapStatsEntry *pDeathMap1 = !deathMap1.empty()
                    ? m_gameDataLoader.getMapStats().findByFileName(deathMap1)
                    : nullptr;
                const bool unfinishedMm7Contest = pContinentMap->worldId == "mm7"
                    && m_pMapSceneRuntime != nullptr
                    && !m_pMapSceneRuntime->party().campaign().hasQuestBit(EmeraldIslandFinishedQBit);
                const bool useFirstDeathMap = pContinentMap->worldId == "mm8" && m_pMapSceneRuntime != nullptr
                    ? !m_pMapSceneRuntime->party().campaign().hasQuestBit(RavenshoreVisitedQBit)
                    : unfinishedMm7Contest
                        || sameMapFileName(continentMapFileName, deathMap1)
                        || mapMatchesDeathDestination(*pContinentMap, continentMapFileName, pDeathMap1);

                if (!deathMap1.empty() && useFirstDeathMap)
                {
                    return MapStartDestination{
                        .mapFileName = deathMap1,
                        .start = DebugMapJumpStart{
                            .x = pContinentSetting->deathMap1X,
                            .y = pContinentSetting->deathMap1Y,
                            .z = pContinentSetting->deathMap1Z,
                            .directionYawUnits = pContinentSetting->deathMap1Direction,
                        },
                    };
                }

                if (!deathMap2.empty())
                {
                    return MapStartDestination{
                        .mapFileName = deathMap2,
                        .start = DebugMapJumpStart{
                            .x = pContinentSetting->deathMap2X,
                            .y = pContinentSetting->deathMap2Y,
                            .z = pContinentSetting->deathMap2Z,
                            .directionYawUnits = pContinentSetting->deathMap2Direction,
                        },
                    };
                }

                return MapStartDestination{
                    .mapFileName = deathMap1,
                    .start = DebugMapJumpStart{
                        .x = pContinentSetting->deathMap1X,
                        .y = pContinentSetting->deathMap1Y,
                        .z = pContinentSetting->deathMap1Z,
                        .directionYawUnits = pContinentSetting->deathMap1Direction,
                    },
                };
            }
        }
    }

    if (currentMapFileName == DwiRespawnMapFile)
    {
        return MapStartDestination{.mapFileName = DwiRespawnMapFile};
    }

    return MapStartDestination{.mapFileName = RavenshoreRespawnMapFile};
}

// The map whose continent a defeat wakes the party on: the current one, but in an Arena, which the continents' Arena
// Masters share, the outdoor map the party came from, as MMerge's death map (vars.LastOutdoorMap) does (OY-303).
std::string GameApplication::partyDefeatContinentMapFileName() const
{
    const IGameplayWorldRuntime *pWorldRuntime = m_gameSession.activeWorldRuntime();

    if (pWorldRuntime != nullptr && pWorldRuntime->arenaMap() != nullptr && m_pMapSceneRuntime != nullptr
        && !m_pMapSceneRuntime->party().lastOutdoorMapFileName().empty())
    {
        return m_pMapSceneRuntime->party().lastOutdoorMapFileName();
    }

    return toLowerCopy(m_gameSession.currentMapFileName());
}

std::optional<ContentModDefeatMatch> GameApplication::partyDefeatModRule() const
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return std::nullopt;
    }

    const CampaignState &campaign = m_pMapSceneRuntime->party().campaign();
    return findContentModDefeat(m_gameDataLoader.contentMods(), partyDefeatContinentMapFileName(),
        [&campaign](uint32_t qbit) { return campaign.hasQuestBit(qbit); });
}

GameApplication::PartyDefeatCutscene GameApplication::resolvePartyDefeatCutscene() const
{
    const std::optional<ContentModDefeatMatch> rule = partyDefeatModRule();

    if (!rule || !rule->pDefeat->video || m_pAssetFileSystem == nullptr)
    {
        return {PartyDefeatCutsceneDirectory, resolvePartyDefeatCutsceneStem()};
    }

    const std::string &video = *rule->pDefeat->video;

    if (video == ContentModDefeatNoVideo)
    {
        return {};
    }

    if (rule->pDefeat->hasOwnVideo())
    {
        const std::filesystem::path file = video;
        return {Engine::AssetFileSystem::privateModPath(rule->pMod->id, file.parent_path().generic_string()),
            file.stem().string()};
    }

    return {PartyDefeatCutsceneDirectory, resolveEventMovieStem(*m_pAssetFileSystem, video)};
}

std::string GameApplication::resolvePartyDefeatCutsceneStem() const
{
    if (m_pAssetFileSystem == nullptr)
    {
        return PartyDefeatCutsceneStem;
    }

    const WorldPartyDeathDefinition &worldDeath = m_activeWorldManifest.partyDeath;

    // A world's own destination shows its own movie, or none (MM9's wake in Arslegard).
    if (worldPartyDeathApplies())
    {
        return worldDeath.movie.empty() ? std::string() : resolveEventMovieStem(*m_pAssetFileSystem, worldDeath.movie);
    }

    if (const MapStatsEntry *pContinentMap =
            m_gameDataLoader.getMapStats().findByFileName(partyDefeatContinentMapFileName()))
    {
        const MergedContinentSettingEntry *pContinentSetting =
            m_gameDataLoader.findMergedContinentSettingsForMap(*pContinentMap);

        if (pContinentSetting != nullptr && !trimCopy(pContinentSetting->deathMovie).empty())
        {
            const std::string resolvedMovieStem =
                resolveEventMovieStem(*m_pAssetFileSystem, pContinentSetting->deathMovie);

            if (!resolvedMovieStem.empty())
            {
                return resolvedMovieStem;
            }
        }
    }

    return PartyDefeatCutsceneStem;
}

bool GameApplication::worldPartyDeathApplies() const
{
    const MapStatsEntry *pCurrentMap =
        m_gameDataLoader.getMapStats().findByFileName(toLowerCopy(m_gameSession.currentMapFileName()));
    return !m_activeWorldManifest.partyDeath.mapFileName.empty() && pCurrentMap != nullptr
        && pCurrentMap->worldId == m_activeWorldManifest.id;
}

bool GameApplication::partyDefeatIsLost() const
{
    const WorldPartyDeathDefinition &worldDeath = m_activeWorldManifest.partyDeath;

    if (!worldPartyDeathApplies() || worldDeath.when.empty() || m_pMapSceneRuntime == nullptr
        || partyDefeatModRule())
    {
        return false;
    }

    const Party &party = m_pMapSceneRuntime->party();

    for (const WorldPartyDeathCondition &condition : worldDeath.when)
    {
        const bool setHold = std::all_of(condition.qbits.begin(), condition.qbits.end(),
            [&party](uint32_t qbit) { return party.campaign().hasQuestBit(qbit); });
        const bool clearHold = std::none_of(condition.notQbits.begin(), condition.notQbits.end(),
            [&party](uint32_t qbit) { return party.campaign().hasQuestBit(qbit); });

        if (setHold && clearHold)
        {
            return false;
        }
    }

    return true;
}

void GameApplication::applyPartyDefeatConsequences()
{
    if (m_pMapSceneRuntime == nullptr)
    {
        return;
    }

    Party &party = m_pMapSceneRuntime->party();
    // The lost fight ends turn-based mode, which the respawn's map change would otherwise carry over.
    m_gameSession.turnBasedCombatRuntime().end(&party, m_gameSession.activeWorldRuntime(), false);
    // world.yml partyDeath keepGold: MM9's wake takes no gold (cshell.dll 0x100a4e50 only heals the party); a
    // scenario layer's party_death keep_gold (Mandate of the Hive) keeps it on every map.
    const bool keepGold = (worldPartyDeathApplies() && m_activeWorldManifest.partyDeath.keepGold)
        || m_gameDataLoader.layersKeepGoldOnDefeat();
    const int lostGold = keepGold ? 0 : party.goldLostOnDefeat();

    if (lostGold > 0)
    {
        party.addGold(-lostGold, GoldReason::Defeat);
        m_gameAudioSystem.playCommonSound(SoundId::Gold, GameAudioSystem::PlaybackGroup::Ui);
    }

    const uint16_t numDeathsVariableId = static_cast<uint16_t>(EvtVariable::NumDeaths);
    party.campaign().addEventVariableValue(numDeathsVariableId, 1);
    party.reviveAndRestoreAll(true);

    // A co-op session is defeated when no player can act, and then the defeat is everyone's: each party pays and
    // stands up. The death is one, counted above.
    for (const std::unique_ptr<GameSession::GuestPlayer> &pGuest : m_gameSession.guestPlayers())
    {
        if (const int loss = keepGold ? 0 : pGuest->party.goldLostOnDefeat(); loss > 0)
        {
            pGuest->party.addGold(-loss, GoldReason::Defeat);
        }

        pGuest->party.reviveAndRestoreAll(true);
    }

    synchronizeSessionFromRuntime();
}

bool GameApplication::respawnPartyAfterDefeat(bool initializeView)
{
    if (!m_pendingPartyDefeatRespawnMapFileName.has_value())
    {
        return false;
    }

    const std::string previousMapFileName = m_gameSession.currentMapFileName();

    if (!sameMapFileName(previousMapFileName, *m_pendingPartyDefeatRespawnMapFileName))
    {
        executeCurrentMapOnLeaveEvents(*m_pendingPartyDefeatRespawnMapFileName);
    }

    captureCurrentSceneState();
    const std::string previousMapInstanceId = m_gameSession.mapInstanceId();
    // The party wakes on the map itself, out of any instance.
    m_gameSession.setCurrentMapFileName(*m_pendingPartyDefeatRespawnMapFileName);
    m_gameSession.setMapInstanceId({});
    beginLoadingOverlay(LoadingOverlayScreen::Presentation::Fullscreen, m_gameSession.currentMapFileName());
    pumpLoadingOverlayAnimation();

    if (!loadCurrentSessionMapKeepingHeldItem(initializeView))
    {
        cancelLoadingOverlay();
        m_gameSession.setCurrentMapFileName(previousMapFileName);
        m_gameSession.setMapInstanceId(previousMapInstanceId);
        return false;
    }

    applyMapStartDestination(MapStartDestination{
        .mapFileName = *m_pendingPartyDefeatRespawnMapFileName,
        .start = m_pendingPartyDefeatRespawnStart,
    });
    synchronizeSessionFromRuntime();
    reachLoadingProgress(LoadingSessionFraction);
    completeLoadingOverlay();

    // MM9 autosaves after every load, the wake included (cshell.dll 0x100a4b89).
    if (worldAutosavesOnArrival(*m_pendingPartyDefeatRespawnMapFileName))
    {
        requestAutosave();
    }

    return true;
}

void GameApplication::handleCompletedArcomageScreen()
{
    ArcomageScreen *pArcomageScreen = dynamic_cast<ArcomageScreen *>(m_screenManager.activeScreen());

    if (pArcomageScreen == nullptr || !pArcomageScreen->shouldClose())
    {
        return;
    }

    const ArcomageState &state = pArcomageScreen->state();
    // Kept past the screen, which closing destroys with its state.
    const uint32_t houseId = state.houseId;
    const bool finished = state.result.finished;
    Party *pParty = nullptr;

    // The scene runtime owns the live party indoors and outdoors; the session copy is overwritten from it.
    if (m_pMapSceneRuntime != nullptr)
    {
        pParty = &m_pMapSceneRuntime->party();
    }
    else if (m_gameSession.partyState().has_value())
    {
        pParty = &*m_gameSession.partyState();
    }

    std::optional<std::string> arcomageStatusText;

    if (pParty != nullptr && state.result.finished && state.result.winnerIndex.has_value())
    {
        if (*state.result.winnerIndex == 0)
        {
            int goldReward = 0;
            const HouseEntry *pHouseEntry = m_gameDataLoader.getHouseTable().get(state.houseId);

            if (pHouseEntry != nullptr && !pParty->campaign().hasArcomageWinAt(state.houseId))
            {
                goldReward = static_cast<int>(pHouseEntry->priceMultiplier * 100.0f);
            }

            uint32_t firstWinAwardId = 0;
            const ArcomageTavernRule *pRule = m_gameDataLoader.getArcomageLibrary().ruleForHouse(state.houseId);

            if (pRule != nullptr)
            {
                firstWinAwardId = pRule->firstWinAwardId;
            }

            pParty->recordArcomageWin(state.houseId, goldReward, firstWinAwardId);
            arcomageStatusText = goldReward > 0
                ? Engine::tr("You have won {gold} gold!", {{"gold", int64_t(goldReward)}})
                : Engine::tr("You won!");
        }
        else if (*state.result.winnerIndex == 1)
        {
            pParty->recordArcomageLoss();
            arcomageStatusText = Engine::tr("You lost!");
        }

        if (m_pMapSceneRuntime != nullptr)
        {
            synchronizeSessionFromRuntime();
        }
        else
        {
            m_gameSession.setPartyState(*pParty);
        }
    }

    m_screenManager.setActiveScreen(nullptr);

    if (m_pMapSceneRuntime != nullptr)
    {
        m_screenManager.setCurrentMode(
            m_pMapSceneRuntime->kind() == SceneKind::Outdoor ? AppMode::GameplayOutdoor : AppMode::GameplayIndoor
        );
    }

    // The Escape or click that ended the match may still be held: the tavern's dialog must not take it as its own.
    m_gameInputSystem.suppressMouseButtonsUntilReleased();
    GameplayScreenRuntime &screenRuntime = m_gameSession.gameplayScreenRuntime();
    screenRuntime.updatePreviousKeyboardStateSnapshot(m_gameInputSystem.frame().keyboardState());
    screenRuntime.interactionState().menuToggleLatch = true;
    screenRuntime.interactionState().closeOverlayLatch = true;

    // The result is told in the tavern's dialog, indoors and outdoors alike.
    if (finished)
    {
        if (!arcomageStatusText.has_value())
        {
            arcomageStatusText = Engine::tr("A tie!");
        }

        if (EventRuntimeState *pEventRuntimeState = m_gameplayController.eventRuntimeState())
        {
            pEventRuntimeState->lastActivationResult = *arcomageStatusText;
        }

        screenRuntime.showHouseServiceMessage(houseId, *arcomageStatusText);
    }
}
}
