#include "game/scenario/ScenarioRuntimeDriver.h"
#include "engine/update/Sha256.h"

#include "game/content/ContentManifest.h"
#include "game/gameplay/HouseInteraction.h"

#include "engine/Localization.h"
#include "engine/net/LoopbackTransport.h"
#include "game/coop/CoopSession.h"

#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayActionController.h"
#include "game/gameplay/GameplayHeldItemController.h"

#include "game/gameplay/GameplayInteractionController.h"
#include "game/gameplay/GameplayItemService.h"
#include "game/items/CraftingRuntime.h"
#include "game/items/ItemGenerator.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellSchool.h"
#include "game/ui/GameplayCraftingBenchView.h"
#include "game/ui/GameplayPetHud.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayInputController.h"
#include "game/gameplay/GameplayOverlayInputController.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/GameplayScreenState.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/gameplay/TravelRuntime.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/indoor/IndoorPartyRuntime.h"
#include "game/indoor/IndoorWorldRuntime.h"
#include "game/pathfinding/PathPlanner.h"
#include "game/scene/IndoorSceneRuntime.h"
#include "game/scene/OutdoorSceneRuntime.h"
#include "game/data/GameDataRepository.h"
#include "game/data/MapScriptSources.h"
#include "game/events/EventDialogContent.h"
#include "game/gameplay/QuestHandInMarkers.h"
#include "game/tables/HouseTable.h"
#include "game/tables/MapStats.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <bitset>
#include <cctype>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <limits>
#include <sstream>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
float normalizedAngleDelta(float fromRadians, float toRadians)
{
    constexpr float Pi = 3.14159265358979323846f;
    float delta = toRadians - fromRadians;

    while (delta > Pi)
    {
        delta -= Pi * 2.0f;
    }

    while (delta < -Pi)
    {
        delta += Pi * 2.0f;
    }

    return delta;
}

float interpolatedAngle(float fromRadians, float toRadians, float ratio)
{
    return fromRadians + normalizedAngleDelta(fromRadians, toRadians) * ratio;
}

const char *scenarioDialogActionKindName(EventDialogActionKind kind)
{
    switch (kind)
    {
        case EventDialogActionKind::None:
            return "none";
        case EventDialogActionKind::HouseService:
            return "house_service";
        case EventDialogActionKind::HouseProprietor:
            return "house_proprietor";
        case EventDialogActionKind::HouseExtraExit:
            return "house_extra_exit";
        case EventDialogActionKind::HouseResident:
            return "house_resident";
        case EventDialogActionKind::NpcTopic:
            return "npc_topic";
        case EventDialogActionKind::ArenaChallenge:
            return "arena_challenge";
        case EventDialogActionKind::NpcProfessionNews:
            return "npc_profession_news";
        case EventDialogActionKind::NpcProfessionAction:
            return "npc_profession_action";
        case EventDialogActionKind::NpcProfessionDescription:
            return "npc_profession_description";
        case EventDialogActionKind::NpcHireOffer:
            return "npc_hire_offer";
        case EventDialogActionKind::NpcHireAccept:
            return "npc_hire_accept";
        case EventDialogActionKind::NpcHireDecline:
            return "npc_hire_decline";
        case EventDialogActionKind::NpcDismiss:
            return "npc_dismiss";
        case EventDialogActionKind::NpcBtb:
            return "npc_btb";
        case EventDialogActionKind::MapTransitionConfirm:
            return "map_transition_confirm";
        case EventDialogActionKind::MapTransitionReset:
            return "map_transition_reset";
        case EventDialogActionKind::MapTransitionCancel:
            return "map_transition_cancel";
        case EventDialogActionKind::RosterJoinOffer:
            return "roster_join_offer";
        case EventDialogActionKind::RosterJoinAccept:
            return "roster_join_accept";
        case EventDialogActionKind::RosterJoinDecline:
            return "roster_join_decline";
        case EventDialogActionKind::MasteryTeacherOffer:
            return "mastery_teacher_offer";
        case EventDialogActionKind::MasteryTeacherLearn:
            return "mastery_teacher_learn";
        case EventDialogActionKind::GuildMembershipOffer:
            return "guild_membership_offer";
        case EventDialogActionKind::GuildMembershipJoin:
            return "guild_membership_join";
        case EventDialogActionKind::GeneratedMercenaryJoinOffer:
            return "generated_mercenary_join_offer";
        case EventDialogActionKind::Mm9RudeTopic:
            return "mm9_rude_topic";
        case EventDialogActionKind::Mm9RudeSkillTrainerOffer:
            return "mm9_rude_skill_trainer_offer";
        case EventDialogActionKind::Mm9RudeSkillTrainerSkill:
            return "mm9_rude_skill_trainer_skill";
        case EventDialogActionKind::Mm9RudeSkillTrainerLearn:
            return "mm9_rude_skill_trainer_learn";
        case EventDialogActionKind::Mm9RudeSkillTrainerBack:
            return "mm9_rude_skill_trainer_back";
        case EventDialogActionKind::Mm9RudeRacialTrainerOffer:
            return "mm9_rude_racial_trainer_offer";
        case EventDialogActionKind::Mm9RudeRacialTrainerLearn:
            return "mm9_rude_racial_trainer_learn";
        case EventDialogActionKind::EventChoice:
            return "event_choice";
        default:
            break;
    }

    return "unknown";
}

std::string normalizeScenarioPromptAnswer(const std::string &value)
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

    std::string normalized;
    normalized.reserve(last - first);

    for (size_t index = first; index < last; ++index)
    {
        normalized.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(value[index]))));
    }

    return normalized;
}

uint64_t fnv1aUpdate(uint64_t hash, const std::string &text)
{
    for (char character : text)
    {
        hash ^= static_cast<unsigned char>(character);
        hash *= 1099511628211ull;
    }

    return hash;
}

uint64_t dialogLinesHash(const EventDialogContent &dialog)
{
    uint64_t hash = 1469598103934665603ull;

    for (const std::string &line : dialog.lines)
    {
        hash = fnv1aUpdate(hash, line);
        hash = fnv1aUpdate(hash, "\n");
    }

    return hash;
}
}

struct ScenarioGameApplicationAccess
{
    // As the game's frame does after the gameplay update: a Dimension Door or Town Portal window an event asked for
    // (a pedestal, a gate stone) opens.
    static void openPendingTravelWindows(GameApplication &application)
    {
        application.processPendingDimensionDoorOverlay();
        application.processPendingTownPortalOverlay();
    }

    static bool loadGameData(GameApplication &application, Engine::AssetFileSystem &assetFileSystem)
    {
        // Headless scenarios do not render the menu frames that trigger deferred common-data loading.
        if (!application.loadGameData(assetFileSystem) || !application.ensureCommonGameDataLoaded())
        {
            return false;
        }

        // The local settings.ini's Immortal cheat would make every party damage check pass or fail by machine.
        application.m_settings.immortal = false;
        // Scenarios press actions without the mouse button, which the local Smart Click setting would ignore for
        // an Attack bound to the left button.
        application.m_settings.smartClick = false;
        // Picking, spells on the creatures in sight and the view cones see the originals' 60 degrees, whatever the
        // local Field of view.
        application.m_settings.fieldOfViewDegrees = DefaultFieldOfViewDegrees;
        // Held keys repeat as the originals do (combat/realtime_tap_one_attack.yml), whatever the local setting.
        application.m_settings.fastAttackRepeat = false;
        // Monsters pick their victims as each world does (world.yml formations), whatever the local setting.
        application.m_settings.formationsEverywhere = false;
        // Standard keeps potions and quest items in the members' bags, as its scenarios expect, whatever the local
        // Party pouches setting (unit tests cover the pouches: *party pouches*).
        application.m_settings.partyPouches = false;
        // Looted items go to the bags in every ruleset, as the MAW scenarios expect, whatever the local New loot pouch
        // setting (unit tests cover the loot pouch: *loot pouch*).
        application.m_settings.lootPouch = false;
        // The Potions key opens the basebar's potion popup, as the default does, whatever the local Quick item rings
        // setting (`new_game_flow: {quick_item_rings: true}` turns them on).
        application.m_settings.quickItemRings = false;
        // Scenarios check the combat log (the combat_log step) in every ruleset and world.
        application.m_settings.combatLog = CombatLogMode::On;
        // The quest hand-in markers are drawn (assert quest_marker reads them), whatever the local Quest markers
        // setting.
        application.m_settings.questMarkers = true;
        // A scenario's `pin` never lands in the player's pin inbox, which the Map Studio imports.
        application.m_settings.pinInboxPath = (std::filesystem::temp_directory_path() / "openyamm-scenario-pins").string();
        return true;
    }

    static GameSettings &settings(GameApplication &application)
    {
        return application.m_settings;
    }

    static bool activateWorldForMapFileName(GameApplication &application, const std::string &mapFileName)
    {
        return application.activateWorldForMapFileName(mapFileName);
    }

    // A new game's first map, as the New Game screen loads it: its load events and the mods' map_enter observers see
    // the cause "new_game" (review S5#7).
    static bool loadNewGameSessionMap(GameApplication &application)
    {
        return application.loadNewGameSessionMap(true);
    }

    static GameDataLoader &gameDataLoader(GameApplication &application)
    {
        return application.m_gameDataLoader;
    }

    static GameSession &gameSession(GameApplication &application)
    {
        return application.m_gameSession;
    }

    static bool applyRulesetOptions(GameApplication &application, const RulesetOptions &options, std::string &error)
    {
        return application.applyRulesetOptions(options, error);
    }

    static const GameSession &gameSession(const GameApplication &application)
    {
        return application.m_gameSession;
    }

    static IMapSceneRuntime *mapSceneRuntime(GameApplication &application)
    {
        return application.m_pMapSceneRuntime.get();
    }

    // The game time a completed turn-based turn takes, applied after the gameplay update as the game's frame does.
    static void applyTurnBasedGameTime(GameApplication &application)
    {
        const float minutes =
            application.m_gameSession.turnBasedCombatRuntime().consumePendingGameTimeAdvanceMinutes();

        if (minutes > 0.0f)
        {
            application.m_gameplayController.advanceTurnBasedGameMinutes(minutes);
        }
    }

    static const IMapSceneRuntime *mapSceneRuntime(const GameApplication &application)
    {
        return application.m_pMapSceneRuntime.get();
    }

    static int musicTrackAt(const GameApplication &application, float x, float y)
    {
        return application.musicTrackAt(x, y);
    }

    static std::string musicTrackPath(const GameApplication &application, int track)
    {
        return application.m_gameAudioSystem.musicTrackPath(track);
    }

    static GameAudioSystem &gameAudioSystem(GameApplication &application)
    {
        return application.m_gameAudioSystem;
    }

    static std::vector<std::string> loadingPagesForMap(GameApplication &application, const std::string &mapFileName)
    {
        std::unordered_map<std::string, std::vector<WorldLoadingLayer>> animations;
        return application.loadingPagesForMap(mapFileName, true, animations);
    }

    static uint32_t playedSoundCount(const GameApplication &application, uint32_t soundId)
    {
        return application.m_gameAudioSystem.playedSoundCount(soundId);
    }

    static bool runConsoleLine(GameApplication &application, const std::string &line, std::string &output)
    {
        application.registerDebugConsoleCommands();
        const size_t before = application.m_debugConsole.totalMessageCount();
        application.m_debugConsole.executeLine(line);
        const std::vector<DebugConsole::Message> &messages = application.m_debugConsole.messages();
        const size_t added = std::min(application.m_debugConsole.totalMessageCount() - before, messages.size());
        bool success = true;

        for (size_t index = messages.size() - added; index < messages.size(); ++index)
        {
            output += (output.empty() ? "" : "\n") + messages[index].text;
            success = success && messages[index].kind != DebugConsole::MessageKind::Error;
        }

        return success;
    }

    static bool runStartupConsoleFile(GameApplication &application, const std::filesystem::path &path,
        std::string &message)
    {
        return application.runStartupConsoleFile(path, message);
    }

    static bool writeExitPoseFile(GameApplication &application, const std::filesystem::path &path,
        std::string &message)
    {
        return application.writeExitPoseFile(path, message);
    }

    static OutdoorPartyRuntime *outdoorPartyRuntime(GameApplication &application)
    {
        return application.m_pOutdoorPartyRuntime.get();
    }

    static OutdoorWorldRuntime *outdoorWorldRuntime(GameApplication &application)
    {
        return application.m_pOutdoorWorldRuntime.get();
    }

    static OutdoorGameView &outdoorGameView(GameApplication &application)
    {
        return application.m_outdoorGameView;
    }

    static IndoorRenderer &indoorRenderer(GameApplication &application)
    {
        return application.m_indoorRenderer;
    }

    static IndoorGameView &indoorGameView(GameApplication &application)
    {
        return application.m_indoorGameView;
    }

    static void shutdownRenderer(GameApplication &application)
    {
        application.shutdownRenderer();
    }

    static bool initializeSelectedMapRuntime(GameApplication &application, bool initializeView)
    {
        return application.initializeSelectedMapRuntime(initializeView);
    }

    static bool processPendingMapMove(GameApplication &application)
    {
        return application.processPendingMapMove();
    }

    // The game's defeat (processPendingPartyDefeat, then handleCompletedPartyDefeatScreen) without its movie: the
    // wipe recorded, the world's death destination (world.yml partyDeath), its consequences and the respawn. A lost
    // defeat (world.yml partyDeath `when`: MM9's game over) loads nothing here, never the player's own autosave:
    // destination says "game over" and the party stays where it fell.
    static bool runPartyDefeat(GameApplication &application, std::string &destination, std::string &movie)
    {
        if (!application.shouldTriggerPartyDefeat())
        {
            return false;
        }

        application.m_gameSession.playthroughStatistics().recordPartyWipe();

        if (application.partyDefeatIsLost())
        {
            destination = "game over";
            return true;
        }

        const GameApplication::MapStartDestination respawn = application.resolvePartyDefeatRespawnDestination();
        const GameApplication::PartyDefeatCutscene cutscene = application.resolvePartyDefeatCutscene();
        movie = cutscene.stem.empty() ? std::string() : cutscene.directory + "/" + cutscene.stem;
        destination = respawn.mapFileName;
        application.m_pendingPartyDefeatRespawnMapFileName = respawn.mapFileName;
        application.m_pendingPartyDefeatRespawnStart = respawn.start;
        application.applyPartyDefeatConsequences();
        // As handleCompletedPartyDefeatScreen does: the view is set up for the new map (without it the woken party
        // cannot move).
        const bool respawned = application.respawnPartyAfterDefeat(true);
        application.m_pendingPartyDefeatRespawnMapFileName.reset();
        application.m_pendingPartyDefeatRespawnStart.reset();
        return respawned;
    }

    static bool quickSaveToPath(
        GameApplication &application,
        const std::filesystem::path &path,
        const std::string &saveName)
    {
        return application.quickSaveToPath(path, saveName);
    }

    static bool quickLoadFromPath(GameApplication &application, const std::filesystem::path &path, bool approve)
    {
        return application.quickLoadFromPath(path, true, approve ? Engine::sha256File(path).value_or("") : "");
    }

    static bool pressQuickLoad(GameApplication &application)
    {
        application.m_pendingQuickLoad = true;
        return application.processPendingQuickSaveInput();
    }

    static bool activateRuleset(GameApplication &application, const RulesetSelection &ruleset, std::string &error)
    {
        return application.activateRuleset(ruleset.id, error, ruleset.options.scenario);
    }

    static void captureCurrentSceneState(GameApplication &application)
    {
        application.captureCurrentSceneState();
    }

    static void applyRulesMapLeave(GameApplication &application)
    {
        application.applyRulesMapLeave();
    }

    static bool applyAiArena(
        GameApplication &application, const AiArena &arena, const std::filesystem::path &logPath, std::string &error)
    {
        return application.applyAiArena(arena, logPath, error);
    }

    static const ActorAiTrace &aiTrace(const GameApplication &application)
    {
        return application.m_aiArenaTrace;
    }

    // A co-op session between games (game/coop/CoopSession.h), and its frame's part as the game's frame takes it.
    static CoopSession &coopSession(GameApplication &application)
    {
        return *application.m_pCoopSession;
    }

    static void updateCoopSession(GameApplication &application, float deltaSeconds)
    {
        application.updateCoopSession(deltaSeconds);
    }

    // Poses the actors' 3D models as a frame of the game does (headless: the animation trace's presentation).
    static bool syncActorModels(GameApplication &application, IGameplayWorldRuntime &world, float deltaSeconds)
    {
        return application.syncActorModels(world, deltaSeconds, deltaSeconds);
    }

    static const std::vector<size_t> &aiArenaActorIndices(const GameApplication &application)
    {
        return application.m_aiArenaActorIndices;
    }

    static void bindPartyDependencies(GameApplication &application, Party &party)
    {
        application.bindPartyDependencies(party);
    }

    static void submitPendingInputPrompt(GameApplication &application, const std::string &text)
    {
        application.m_pendingInputText = text;
        application.finishPendingInputPrompt(true);
    }
};

namespace
{
constexpr int ScenarioViewWidth = 640;
constexpr int ScenarioViewHeight = 480;
constexpr float RuntimeStepSeconds = 1.0f / 30.0f;
constexpr size_t ScenarioMaxWorldItemsToScan = 4096;
constexpr int ScenarioCombatLootDamage = 1000000;
constexpr float ScenarioCombatDeathAdvanceSeconds = 6.0f;

bool setDummyAudioDriver(std::string &failure)
{
    SDL_Environment *pEnvironment = SDL_GetEnvironment();

    if (pEnvironment == nullptr || !SDL_SetEnvironmentVariable(pEnvironment, "SDL_AUDIODRIVER", "dummy", true))
    {
        failure = "could not force dummy audio driver for scenario runtime";
        return false;
    }

    return true;
}

void setScenarioActionHeld(
    GameplayInputFrame &input,
    KeyboardAction action,
    SDL_Scancode scancode,
    bool held)
{
    input.actions[keyboardActionIndex(action)].held = held;
    input.keyboardHeld[scancode] = held;
}

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    return text;
}

// A move that keeps the party on its map: no map named ("0" is the current map), or the current map itself.
bool pendingMapMoveStaysOnMap(const EventRuntimeState::PendingMapMove &move, const std::string &currentMapFileName)
{
    if (!move.mapName || move.mapName->empty() || *move.mapName == "0" || *move.mapName == "0.")
    {
        return true;
    }

    return !move.useMapStartPosition && !move.instanceId && lowerAscii(*move.mapName) == lowerAscii(currentMapFileName);
}

GameplayInputFrame buildMovementInputFrame(const ScenarioMovementCommand &command)
{
    GameplayInputFrame input = {};
    input.refreshWorldHover = false;
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;

    setScenarioActionHeld(input, KeyboardAction::Forward, SDL_SCANCODE_W, command.forward);
    setScenarioActionHeld(input, KeyboardAction::Backward, SDL_SCANCODE_S, command.backward);
    setScenarioActionHeld(input, KeyboardAction::Left, SDL_SCANCODE_A, command.strafeLeft);
    setScenarioActionHeld(input, KeyboardAction::Right, SDL_SCANCODE_D, command.strafeRight);
    setScenarioActionHeld(input, KeyboardAction::Jump, SDL_SCANCODE_X, command.jump);
    setScenarioActionHeld(input, KeyboardAction::FlyUp, SDL_SCANCODE_PAGEUP, command.flyUp);
    setScenarioActionHeld(input, KeyboardAction::FlyDown, SDL_SCANCODE_PAGEDOWN, command.flyDown);

    input.keyboardHeld[SDL_SCANCODE_LSHIFT] = command.shift;
    input.keyboardHeld[SDL_SCANCODE_LCTRL] = command.ctrl;
    return input;
}

bool scenarioPartyHasItem(const Party *pParty, uint32_t itemId)
{
    if (pParty == nullptr || itemId == 0)
    {
        return false;
    }

    return pParty->inventoryItemCount(itemId) > 0 || pParty->heldItemIdForQueries() == itemId;
}

GameplayWorldHit buildScenarioActorHit(size_t actorIndex, const GameplayActorInspectState &inspectState)
{
    GameplayWorldHit hit = {};
    hit.hasHit = true;
    hit.kind = GameplayWorldHitKind::Actor;
    GameplayActorTargetHit actorHit = {};
    actorHit.actorIndex = actorIndex;
    actorHit.displayName = inspectState.displayName;
    hit.actor = actorHit;
    return hit;
}

GameplayWorldHit buildScenarioWorldItemHit(size_t worldItemIndex, const GameplayWorldItemInspectState &state)
{
    GameplayWorldHit hit = {};
    hit.hasHit = true;
    hit.kind = GameplayWorldHitKind::WorldItem;
    GameplayWorldItemTargetHit itemHit = {};
    itemHit.worldItemIndex = worldItemIndex;
    itemHit.objectDescriptionId = static_cast<uint16_t>(state.item.objectDescriptionId);
    hit.worldItem = itemHit;
    return hit;
}
}

ScenarioRuntimeDriver::ScenarioRuntimeDriver(
    const std::filesystem::path &basePath,
    const Engine::ApplicationConfig &config,
    Engine::AssetFileSystem &assetFileSystem)
    : m_basePath(basePath)
    , m_config(config)
    , m_pAssetFileSystem(&assetFileSystem)
    , m_application(config)
{
}

ScenarioRuntimeDriver::~ScenarioRuntimeDriver()
{
    ScenarioGameApplicationAccess::gameSession(m_application).gameplayUiController().setStatusBarEventLog(nullptr);
    ScenarioGameApplicationAccess::shutdownRenderer(m_application);
}

bool ScenarioRuntimeDriver::initialize(std::string &failure)
{
    if (m_initialized)
    {
        return true;
    }

    if (!setDummyAudioDriver(failure))
    {
        return false;
    }

    if (m_pAssetFileSystem == nullptr)
    {
        failure = "scenario asset file system is not available";
        return false;
    }

    if (!ScenarioGameApplicationAccess::loadGameData(m_application, *m_pAssetFileSystem))
    {
        failure = "could not load scenario gameplay data";
        return false;
    }

    ScenarioGameApplicationAccess::gameSession(m_application).gameplayUiController().setStatusBarEventLog(
        &m_statusLines);
    // With the fixed root seed below (startNewGame), every map visit rolls the same chests, encounters and actors.
    ScenarioGameApplicationAccess::gameSession(m_application).setMapVisitSeedsFromRootSeed(true);
    m_initialized = true;
    return true;
}

void ScenarioRuntimeDriver::setMadnessLedgerFile(const std::filesystem::path &file)
{
    ScenarioGameApplicationAccess::gameSession(m_application).setMadnessLedgerFile(file);
}

void ScenarioRuntimeDriver::setPlaythroughStatisticsDirectory(const std::filesystem::path &directory)
{
    ScenarioGameApplicationAccess::gameSession(m_application).playthroughStatistics().setDirectory(directory);
}

bool ScenarioRuntimeDriver::startNewGame(
    uint32_t continentId,
    const std::string &startMapFileName,
    std::string &failure,
    const PartySeed *pSeed,
    const RulesetSelection &ruleset,
    bool loneHero)
{
    if (!initialize(failure))
    {
        return false;
    }

    // The same ruleset activation and option check as a new game from party creation.
    if (!ScenarioGameApplicationAccess::activateRuleset(m_application, ruleset, failure))
    {
        return false;
    }

    const RulesetDefinition &activeRuleset =
        ScenarioGameApplicationAccess::gameDataLoader(m_application).activeRuleset();

    if (!activeRuleset.offers(ruleset.options))
    {
        failure = "the " + activeRuleset.name + " ruleset does not offer the scenario's options";
        return false;
    }

    // Match the live new-session teardown before installing a fresh party. Loading a map otherwise captures
    // the previous runtime party and map state over the newly supplied seed.
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    session.gameplayScreenRuntime().clearSharedUiRuntime();
    ScenarioGameApplicationAccess::shutdownRenderer(m_application);
    session.clear();
    session.setRuleset(ruleset);
    // A fixed root seed, so a scenario rolls the same bosses, affixes and loot on every run (audit ROB-2-8).
    constexpr uint64_t ScenarioRandomRootSeed = 0x5eed20261024ull;
    session.setRandomRootSeed(ScenarioRandomRootSeed);
    Party party;
    if (pSeed != nullptr)
    {
        ScenarioGameApplicationAccess::bindPartyDependencies(m_application, party);
        party.seed(*pSeed);
        party.restoreAll();
    }
    else
    {
        party.seed(Party::createDefaultSeed());
    }
    session.setPartyState(party);
    // As a new game from party creation: the ruleset's own start.
    Party &sessionParty = *session.partyState();
    sessionParty.rules().experience.prepareNewParty(sessionParty);
    // A solo run (RulesetOptions::soloRun), as from party creation: one member, its action bar filled, its travel
    // scrolls.
    if (ruleset.options.soloRun)
    {
        makeSoloRunParty(sessionParty);
        giveSoloRunStartScrolls(sessionParty);
    }
    else if (loneHero)
    {
        makeLoneHeroParty(sessionParty);
    }
    session.setGameMinutes(9.0f * 60.0f);
    static_cast<void>(continentId);
    // The first map through the game's own new-game load (GameApplication::loadNewGameSessionMap), not a scenario map
    // change: no scene of the game left behind is captured, and the map's load events run with the cause new_game.
    session.setMapInstanceId({});
    session.setCurrentMapFileName(startMapFileName);

    if (!ScenarioGameApplicationAccess::loadNewGameSessionMap(m_application)
        || ScenarioGameApplicationAccess::mapSceneRuntime(m_application) == nullptr)
    {
        failure = "could not load the new game's first map '" + startMapFileName + "'";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::holdGameplayAction(KeyboardAction action, float seconds, std::string &failure,
    const std::optional<std::array<float, 2>> &pointer)
{
    if (!std::isfinite(seconds) || seconds <= 0.0f || worldRuntime() == nullptr)
    {
        failure = "gameplay action requires an active world and a positive finite duration";
        return false;
    }

    // A pointer of its own: the Classic scheme, whose cursor is free over play (no mouse look), held for the step. The
    // views keep their own copy of the settings, which the gameplay reads.
    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    const GameSettings savedSettings = settings;
    const auto applySettings = [this](const GameSettings &applied)
    {
        ScenarioGameApplicationAccess::settings(m_application) = applied;
        ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(applied);
        ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(applied);
    };

    if (pointer)
    {
        GameSettings classicSettings = savedSettings;
        classicSettings.controlScheme = ControlScheme::Classic;
        applySettings(classicSettings);
    }

    const auto finish = [&](bool success)
    {
        if (pointer)
        {
            applySettings(savedSettings);
        }

        return success;
    };

    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = pointer ? (*pointer)[0] : ScenarioViewWidth * 0.5f;
    input.pointerY = pointer ? (*pointer)[1] : ScenarioViewHeight * 0.5f;
    GameplayButtonInputState &button = input.actions[keyboardActionIndex(action)];
    button.held = true;
    button.pressed = true;
    float remaining = seconds;
    while (remaining > 0.0f)
    {
        const float deltaSeconds = std::min(RuntimeStepSeconds, remaining);
        // A co-op session between games runs on while the key is held, as in advanceRuntime: this game's part of the
        // session's frame, then the other game's whole frame. (Without it a held key ran one game alone: the line
        // stood still, and a guest holding Attack struck once, its recovery never counted down by the host.)
        if (Engine::LoopbackTransport *pEnd = coopLoopbackEnd())
        {
            pEnd->advanceClock(deltaSeconds);
        }

        ScenarioGameApplicationAccess::updateCoopSession(m_application, deltaSeconds);

        if (m_pPeer != nullptr)
        {
            m_pPeer->advancePeerFrame(deltaSeconds);
        }

        // Use the same input, selection, recovery, targeting and combat path as the live game.
        session.updateGameplay(input, deltaSeconds, false);
        ScenarioGameApplicationAccess::applyTurnBasedGameTime(m_application);
        IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
        if (pWorldRuntime == nullptr)
        {
            session.bindCurrentGameplayInputFrame(nullptr);
            failure = "gameplay action lost its active world";
            return finish(false);
        }
        if (!session.sharedInputFrameResult().worldInputBlocked
            && !session.sharedWorldInteractionBlockedThisFrame()
            && !session.gameplayScreenState().pendingSpellTarget().active)
        {
            pWorldRuntime->updateWorld(deltaSeconds);
            advanceIndoorScene(deltaSeconds);
        }
        button.pressed = false;
        remaining -= deltaSeconds;

        // A move within the map that a step asked for (a plate's ride) happens in the frame, as the game's loop does
        // it after every world step, and the held key walks on from there. A move to another map waits for a step
        // that follows map moves.
        const EventRuntimeState *pEventRuntimeState = eventRuntimeState();
        if (pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove
            && pendingMapMoveStaysOnMap(*pEventRuntimeState->pendingMapMove, currentMapFileName())
            && !processPendingMapMove(failure))
        {
            session.bindCurrentGameplayInputFrame(nullptr);
            return finish(false);
        }
    }
    button.held = false;
    button.released = true;
    session.updateGameplay(input, 0.0f, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    return finish(true);
}

bool ScenarioRuntimeDriver::clickPointer(float x, float y, std::string &failure)
{
    if (worldRuntime() == nullptr)
    {
        failure = "a click requires an active world";
        return false;
    }

    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    const GameSettings savedSettings = settings;
    const auto applySettings = [this](const GameSettings &applied)
    {
        ScenarioGameApplicationAccess::settings(m_application) = applied;
        ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(applied);
        ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(applied);
    };
    GameSettings classicSettings = savedSettings;
    classicSettings.controlScheme = ControlScheme::Classic;
    applySettings(classicSettings);

    // A window an event opened (the gate stone's Town Portal) is up before the player clicks in it.
    ScenarioGameApplicationAccess::openPendingTravelWindows(m_application);
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = x;
    input.pointerY = y;
    input.leftMouseButton = {true, true, false};
    session.updateGameplay(input, 0.0f, false);
    input.leftMouseButton = {false, false, true};
    session.updateGameplay(input, 0.0f, false);
    input.leftMouseButton = {};
    session.updateGameplay(input, 0.0f, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    applySettings(savedSettings);
    return true;
}

bool ScenarioRuntimeDriver::holdGamepad(const GamepadState &state, float seconds, std::string &failure)
{
    if (!std::isfinite(seconds) || seconds <= 0.0f || worldRuntime() == nullptr)
    {
        failure = "gamepad requires an active world and a positive finite duration";
        return false;
    }

    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    const GamepadBindings &bindings = ScenarioGameApplicationAccess::settings(m_application).gamepad.bindings;
    const auto buttonState = [](bool held, bool wasHeld)
    {
        return GameplayButtonInputState{held, held && !wasHeld, !held && wasHeld};
    };
    float remaining = seconds;

    while (remaining > 0.0f)
    {
        const float deltaSeconds = std::min(RuntimeStepSeconds, remaining);
        GameplayInputFrame input = {};
        input.screenWidth = ScenarioViewWidth;
        input.screenHeight = ScenarioViewHeight;
        input.pointerX = ScenarioViewWidth * 0.5f;
        input.pointerY = ScenarioViewHeight * 0.5f;
        input.gamepadConnected = true;
        GamepadMapperInput mapperInput;
        mapperInput.pState = &state;
        mapperInput.pBindings = &bindings;
        mapperInput.inPlay =
            session.gameplayScreenRuntime().currentHudScreenState() == GameplayHudScreenState::Gameplay;
        mapperInput.targeting = session.gameplayScreenState().pendingSpellTarget().active;
        mapperInput.screenWidth = ScenarioViewWidth;
        mapperInput.screenHeight = ScenarioViewHeight;
        mapperInput.mousePointerX = input.pointerX;
        mapperInput.mousePointerY = input.pointerY;
        mapperInput.deltaSeconds = deltaSeconds;
        GamepadFrameOutput output = m_gamepadMapper.update(mapperInput, GamepadMapperSettings{});

        // The D-pad moves among what the screen listed last frame, as GameInputSystem does.
        for (const uint8_t direction :
            {GamepadNavigateUp, GamepadNavigateDown, GamepadNavigateLeft, GamepadNavigateRight})
        {
            if (output.pointer && (output.navigation & direction) != 0)
            {
                if (const std::optional<std::array<float, 2>> step = gamepadNavigationStep(
                        m_gamepadTargets.targets(), (*output.pointer)[0], (*output.pointer)[1], direction))
                {
                    m_gamepadMapper.setPointer((*step)[0], (*step)[1]);
                    output.pointer = step;
                }
            }
        }

        m_gamepadTargets.clear();
        input.pGamepadTargets = &m_gamepadTargets;

        if (output.pointer)
        {
            input.pointerX = (*output.pointer)[0];
            input.pointerY = (*output.pointer)[1];
            input.gamepadPointerActive = true;
        }

        // The pad's actions are the frame's actions and, as GameInputSystem keeps them, the pad's own.
        for (size_t index = 0; index < KeyboardActionCount; ++index)
        {
            input.actions[index] = buttonState(output.actionHeld[index], m_gamepadActionHeld[index]);
            input.gamepadActions[index] = input.actions[index];
            m_gamepadActionHeld[index] = output.actionHeld[index];
        }

        input.leftMouseButton = buttonState(output.leftClickHeld, m_gamepadLeftClickHeld);
        input.rightMouseButton = buttonState(output.rightClickHeld, m_gamepadRightClickHeld);
        m_gamepadLeftClickHeld = output.leftClickHeld;
        m_gamepadRightClickHeld = output.rightClickHeld;
        input.keyboardHeld[SDL_SCANCODE_ESCAPE] = output.escapeHeld;
        input.keyboardPressCounts[SDL_SCANCODE_ESCAPE] = output.escapePressed ? 1 : 0;
        input.mouseWheelDelta = output.wheelDelta;
        input.movementSpeedScale = output.movementSpeedScale.value_or(1.0f);
        input.gamepadLookX = output.lookX;
        input.gamepadLookY = output.lookY;

        if (!advanceMovementFrame(input, deltaSeconds, true, failure))
        {
            return false;
        }

        remaining -= deltaSeconds;
    }


    return true;
}

bool ScenarioRuntimeDriver::selectPartyMember(size_t memberIndex, std::string &failure)
{
    if (party() == nullptr || memberIndex >= Party::MaxMembers || party()->member(memberIndex) == nullptr)
    {
        failure = "select_member requires an existing party member index from zero to five";
        return false;
    }
    if (party()->activeMemberIndex() == memberIndex)
    {
        return true;
    }
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    const SDL_Scancode scancode = SDL_Scancode(int(SDL_SCANCODE_1) + int(memberIndex));
    for (int attempt = 0; attempt < 3 && party()->activeMemberIndex() != memberIndex; ++attempt)
    {
        // Steps run faster than real time, so two selections of one member could fall within the portrait's
        // double-click window (real milliseconds) and open the character sheet: a scenario's selection is a single
        // click.
        session.gameplayScreenRuntime().interactionState().lastPartyPortraitClickedIndex = std::nullopt;
        input.keyboardHeld[scancode] = true;
        input.keyboardPressCounts[scancode] = 1;
        session.updateGameplay(input, 0.0f, false);
        input.keyboardHeld[scancode] = false;
        input.keyboardPressCounts[scancode] = 0;
        session.updateGameplay(input, 0.0f, false);
    }
    session.bindCurrentGameplayInputFrame(nullptr);
    if (party()->activeMemberIndex() != memberIndex)
    {
        // What the live selection refuses on: the state a flaky refusal needs to be read from (A8, DD-21).
        const GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
        failure = "shared character-selection input did not select the requested member (active "
            + std::to_string(party()->activeMemberIndex()) + "; held item "
            + (runtime.heldInventoryItem().active ? "yes" : "no") + ", event dialog "
            + (runtime.activeEventDialog().isActive ? "open" : "closed") + ", character screen "
            + (runtime.characterScreenReadOnly().open ? "open" : "closed") + ", turn-based "
            + (runtime.turnBasedCombatRuntime().active() ? "on" : "off") + ", member can act "
            + (party()->canSelectMemberInGameplay(memberIndex) ? "yes" : "no") + ", health "
            + std::to_string(party()->member(memberIndex)->health) + ")";
        return false;
    }
    return true;
}

bool ScenarioRuntimeDriver::loadMap(const std::string &mapFileName, std::string &failure)
{
    if (!initialize(failure))
    {
        return false;
    }

    return loadSelectedMapRuntime(mapFileName, failure);
}

bool ScenarioRuntimeDriver::loadSelectedMapRuntime(const std::string &mapFileName, std::string &failure)
{
    // A scenario's map change (load_map, travel) keeps the item on the cursor, as the game's map moves do
    // (GameApplication::loadCurrentSessionMapKeepingHeldItem); closing the map's views clears the UI state.
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    const GameplayUiController::HeldInventoryItemState heldItem = screenRuntime.heldInventoryItem();

    if (ScenarioGameApplicationAccess::mapSceneRuntime(m_application) != nullptr)
    {
        ScenarioGameApplicationAccess::applyRulesMapLeave(m_application);
        ScenarioGameApplicationAccess::captureCurrentSceneState(m_application);
    }

    // A scenario's load leads to the map itself, out of any map instance.
    ScenarioGameApplicationAccess::gameSession(m_application).setMapInstanceId({});

    if (!ScenarioGameApplicationAccess::activateWorldForMapFileName(m_application, mapFileName))
    {
        failure = "could not activate scenario map '" + mapFileName + "'";
        return false;
    }

    if (!ScenarioGameApplicationAccess::gameDataLoader(m_application).loadMapByFileNameForGameplay(
            *m_pAssetFileSystem,
            mapFileName,
            {},
            ScenarioGameApplicationAccess::gameSession(m_application).savedMapDoomfall(mapFileName).density))
    {
        failure = "could not load scenario map '" + mapFileName + "'";
        return false;
    }

    ScenarioGameApplicationAccess::shutdownRenderer(m_application);

    if (!ScenarioGameApplicationAccess::initializeSelectedMapRuntime(m_application, true))
    {
        failure = "could not initialize scenario runtime for map '" + mapFileName + "'";
        return false;
    }

    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr)
    {
        failure = "scenario runtime was not initialized for map '" + mapFileName + "'";
        return false;
    }

    if (heldItem.active)
    {
        screenRuntime.heldInventoryItem() = heldItem;
        pSceneRuntime->party().setHeldItemForQueries(heldItem.item);
    }

    return true;
}

bool ScenarioRuntimeDriver::processPendingMapMove(std::string &failure)
{
    std::optional<EventRuntimeState::MapTransitionTrace> lastRequested;
    std::optional<EventRuntimeState::MapTransitionTrace> lastConfirmed;
    std::optional<EventRuntimeState::MapTransitionTrace> lastCanceled;

    if (const EventRuntimeState *pState = eventRuntimeState())
    {
        lastRequested = pState->lastMapTransitionRequested;
        lastConfirmed = pState->lastMapTransitionConfirmed;
        lastCanceled = pState->lastMapTransitionCanceled;
    }

    if (!ScenarioGameApplicationAccess::processPendingMapMove(m_application))
    {
        // A co-op session's move to another map waits for the other players' answers.
        if (ScenarioGameApplicationAccess::gameSession(m_application).travelProposal())
        {
            return true;
        }

        failure = "no pending scenario map move could be processed";
        return false;
    }

    if (EventRuntimeState *pState = eventRuntimeState())
    {
        if (lastRequested)
        {
            pState->lastMapTransitionRequested = lastRequested;
        }

        if (lastConfirmed)
        {
            pState->lastMapTransitionConfirmed = lastConfirmed;
        }

        if (lastCanceled)
        {
            pState->lastMapTransitionCanceled = lastCanceled;
        }
    }

    // The live loop refreshes modal state and the transferred camera before the next input.
    // A neutral shared frame also clears the departing transition dialog's input-block flags.
    if (worldRuntime() != nullptr)
    {
        GameplayInputFrame input = {};
        input.screenWidth = ScenarioViewWidth;
        input.screenHeight = ScenarioViewHeight;
        input.pointerX = ScenarioViewWidth * 0.5f;
        input.pointerY = ScenarioViewHeight * 0.5f;
        GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
        session.updateGameplay(input, 0.0f, false);
        session.bindCurrentGameplayInputFrame(nullptr);
    }

    return true;
}

bool ScenarioRuntimeDriver::openMapTransitionPrompt(uint32_t sourceId, std::string &failure)
{
    if (!initialize(failure))
    {
        return false;
    }

    if (worldRuntime() == nullptr)
    {
        failure = "cannot open map transition prompt without an active world runtime";
        return false;
    }

    EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    if (pEventRuntimeState == nullptr)
    {
        failure = "cannot open map transition prompt without event runtime state";
        return false;
    }

    const MapStatsEntry *pCurrentMap =
        ScenarioGameApplicationAccess::gameDataLoader(m_application)
            .getMapStats()
            .findByFileName(currentMapFileName());
    // An edge (0-3) leads where the party stands along it (a span of edge_spans, else the edge's own way); a span's
    // source id names that span.
    const MapBoundaryEdge edge = mapTransitionSourceEdge(sourceId);
    const IGameplayWorldRuntime *pPartyWorld = worldRuntime();
    const std::optional<MapEdgeTransition> *pTransition = pCurrentMap == nullptr ? nullptr
        : sourceId < 4 ? pCurrentMap->edgeTransitionAt(edge, pPartyWorld->partyX(), pPartyWorld->partyY(), sourceId)
        : pCurrentMap->mapTransitionAtSource(sourceId);

    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::MapTransition;
    context.sourceId = sourceId;
    context.boundaryTravel = true;
    std::optional<EventRuntimeState::PendingMapMove> move;

    if (pTransition != nullptr && pTransition->has_value())
    {
        const IGameplayWorldRuntime *pWorld = worldRuntime();
        move = buildBoundaryTravelMapMove(
            **pTransition,
            edge,
            pWorld->partyX(),
            pWorld->partyY(),
            pWorld->partyFootZ(),
            pWorld->gameplayCameraYawRadians());
        context.transitionMapMove = move;
    }

    pEventRuntimeState->pendingDialogueContext = context;
    pEventRuntimeState->pendingMapMove.reset();
    pEventRuntimeState->messages.clear();

    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    screenRuntime.ensurePendingEventDialogPresented(true);

    if (!screenRuntime.activeEventDialog().isActive)
    {
        failure = "map transition prompt did not open an active dialog";
        return false;
    }

    if (pTransition != nullptr && pTransition->has_value())
    {
        EventRuntimeState::MapTransitionTrace trace = {};
        trace.sourceKind = "map_boundary";
        trace.sourceId = sourceId;
        trace.confirmationRequired = true;
        trace.destinationMap = (*pTransition)->destinationMapFileName;
        trace.destinationName = (*pTransition)->destinationMapFileName;
        trace.travelDays = static_cast<uint32_t>(std::max(0, (*pTransition)->travelDays));
        trace.useStartPosition = move->useMapStartPosition;
        trace.x = move->x;
        trace.y = move->y;
        trace.z = move->z;
        trace.directionDegrees = move->directionDegrees;
        pEventRuntimeState->lastMapTransitionRequested = std::move(trace);
    }

    return true;
}

bool ScenarioRuntimeDriver::speakNpc(uint32_t npcId, std::string &failure)
{
    if (!initialize(failure))
    {
        return false;
    }

    if (worldRuntime() == nullptr)
    {
        failure = "cannot open NPC dialogue without an active world runtime";
        return false;
    }

    EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    if (pEventRuntimeState == nullptr)
    {
        failure = "cannot open NPC dialogue without event runtime state";
        return false;
    }

    pEventRuntimeState->messages.clear();

    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::NpcTalk;
    context.sourceId = npcId;
    context.hostHouseId = pEventRuntimeState->dialogueState.hostHouseId;
    pEventRuntimeState->pendingDialogueContext = std::move(context);

    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    screenRuntime.ensurePendingEventDialogPresented(true);

    if (!screenRuntime.activeEventDialog().isActive)
    {
        failure = "NPC dialogue " + std::to_string(npcId) + " did not open an active dialog";
        return false;
    }

    if (screenRuntime.activeEventDialog().sourceId != npcId)
    {
        failure = "NPC dialogue opened source " + std::to_string(screenRuntime.activeEventDialog().sourceId)
            + " instead of " + std::to_string(npcId);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::saveGameToPath(
    const std::filesystem::path &path,
    const std::string &saveName,
    std::string &failure)
{
    if (!initialize(failure))
    {
        return false;
    }

    if (!ScenarioGameApplicationAccess::quickSaveToPath(m_application, path, saveName))
    {
        failure = "could not save scenario game to '" + path.string() + "'";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::loadGameFromPath(const std::filesystem::path &path, std::string &failure,
    bool approveUpgrade)
{
    if (!initialize(failure))
    {
        return false;
    }

    // A refused load names its reason on the status line (the player's sentence); cleared first, so an older line is
    // never taken for this load's reason.
    if (EventRuntimeState *pState = eventRuntimeState())
    {
        pState->lastActivationResult.reset();
    }

    if (!ScenarioGameApplicationAccess::quickLoadFromPath(m_application, path, approveUpgrade))
    {
        const EventRuntimeState *pState = eventRuntimeState();
        const std::string reason =
            pState != nullptr && pState->lastActivationResult ? *pState->lastActivationResult : std::string();
        failure = "could not load scenario game from '" + path.string() + "': "
            + (reason.empty() ? std::string("no reason given") : reason);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::pressQuickLoad(
    const std::filesystem::path &savePath,
    const std::filesystem::path &workDirectory,
    bool &loaded,
    std::string &status,
    std::string &failure)
{
    if (!initialize(failure))
    {
        return false;
    }

    std::error_code error;
    // The playthrough's own quicksave, as the key loads it.
    const std::filesystem::path stagedPath = workDirectory / quickSavePath(
        ScenarioGameApplicationAccess::gameSession(m_application).playthroughStatistics().playthroughId());
    std::filesystem::create_directories(stagedPath.parent_path(), error);

    if (!error)
    {
        std::filesystem::copy_file(savePath, stagedPath, std::filesystem::copy_options::overwrite_existing, error);
    }

    const std::filesystem::path previousDirectory = std::filesystem::current_path(error);

    if (error || !std::filesystem::exists(stagedPath))
    {
        failure = "quick_load could not prepare '" + stagedPath.string() + "' from '" + savePath.string() + "'";
        return false;
    }

    std::filesystem::current_path(workDirectory, error);

    if (error)
    {
        failure = "quick_load could not enter '" + workDirectory.string() + "': " + error.message();
        return false;
    }

    loaded = ScenarioGameApplicationAccess::pressQuickLoad(m_application);
    std::filesystem::current_path(previousDirectory, error);
    status = ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().statusBarEventText();
    return true;
}

bool ScenarioRuntimeDriver::setPose(const ScenarioPose &pose, std::string &failure)
{
    if (!pose.mapFileName.empty()
        && (ScenarioGameApplicationAccess::mapSceneRuntime(m_application) == nullptr
            || currentMapFileName() != pose.mapFileName))
    {
        if (!loadMap(pose.mapFileName, failure))
        {
            return false;
        }
    }

    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr)
    {
        failure = "cannot set scenario pose without an active map";
        return false;
    }

    if (pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        OutdoorPartyRuntime *pPartyRuntime = ScenarioGameApplicationAccess::outdoorPartyRuntime(m_application);

        if (pPartyRuntime == nullptr)
        {
            failure = "cannot set outdoor scenario pose without outdoor party runtime";
            return false;
        }

        pPartyRuntime->teleportTo(pose.x, pose.y, pose.z);
        ScenarioGameApplicationAccess::outdoorGameView(m_application).setCameraAngles(
            pose.yawRadians,
            pose.pitchRadians);
        GameplayInputFrame input = {};
        input.screenWidth = ScenarioViewWidth;
        input.screenHeight = ScenarioViewHeight;
        if (OutdoorWorldRuntime *pOutdoorWorldRuntime =
            ScenarioGameApplicationAccess::outdoorWorldRuntime(m_application))
        {
            pOutdoorWorldRuntime->updateWorldMovement(input, 0.0f, true);
        }
        return true;
    }

    if (pSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(pSceneRuntime);
        pIndoorRuntime->partyRuntime().teleportPartyPosition(pose.x, pose.y, pose.z);
        const IndoorMoveState &moveState = pIndoorRuntime->partyRuntime().movementState();
        ScenarioGameApplicationAccess::indoorRenderer(m_application).setCameraPosition(
            moveState.x,
            moveState.y,
            moveState.eyeZ());
        ScenarioGameApplicationAccess::indoorRenderer(m_application).setCameraAngles(
            pose.yawRadians,
            pose.pitchRadians);
        return true;
    }

    failure = "unsupported scenario scene kind";
    return false;
}

bool setScenarioCameraAngles(GameApplication &application, float yawRadians, float pitchRadians)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(application);

    if (pSceneRuntime == nullptr)
    {
        return false;
    }

    if (pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        ScenarioGameApplicationAccess::outdoorGameView(application).setCameraAngles(yawRadians, pitchRadians);
        return true;
    }

    if (pSceneRuntime->kind() == SceneKind::Indoor)
    {
        ScenarioGameApplicationAccess::indoorRenderer(application).setCameraAngles(yawRadians, pitchRadians);
        return true;
    }

    return false;
}

const RulesetSelection &ScenarioRuntimeDriver::ruleset() const
{
    return ScenarioGameApplicationAccess::gameSession(m_application).ruleset();
}

const MawRules *ScenarioRuntimeDriver::mawRules() const
{
    return ScenarioGameApplicationAccess::gameSession(m_application).mawRules();
}

const CombatLog &ScenarioRuntimeDriver::combatLog() const
{
    return ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().combatLog();
}

ScenarioPose ScenarioRuntimeDriver::currentPose() const
{
    ScenarioPose pose = {};
    pose.mapFileName = currentMapFileName();

    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return pose;
    }

    pose.x = pWorldRuntime->partyX();
    pose.y = pWorldRuntime->partyY();
    pose.z = pWorldRuntime->partyFootZ();
    pose.yawRadians = pWorldRuntime->gameplayCameraYawRadians();
    pose.pitchRadians = pWorldRuntime->gameplayCameraPitchRadians();
    return pose;
}

std::optional<bool> ScenarioRuntimeDriver::partyEyeSectorCurrent() const
{
    const IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr || pSceneRuntime->kind() != SceneKind::Indoor)
    {
        return std::nullopt;
    }

    const IndoorPartyRuntime &partyRuntime = static_cast<const IndoorSceneRuntime *>(pSceneRuntime)->partyRuntime();
    const std::optional<int16_t> eyeSector = partyRuntime.eyeSectorHere();
    return eyeSector ? std::optional<bool>(*eyeSector == partyRuntime.movementState().eyeSectorId) : std::nullopt;
}

bool ScenarioRuntimeDriver::simulateMovementSegment(
    const ScenarioMovementCommand &command,
    ScenarioMovementResult &result,
    std::string &failure)
{
    if (!setPose(command.startPose, failure))
    {
        return false;
    }

    if (command.startFlying)
    {
        OutdoorPartyRuntime *pPartyRuntime = ScenarioGameApplicationAccess::outdoorPartyRuntime(m_application);

        if (pPartyRuntime == nullptr)
        {
            failure = "a flying movement start needs an outdoor map";
            return false;
        }

        pPartyRuntime->teleportFlying(command.startPose.x, command.startPose.y, command.startPose.z);
    }

    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot simulate movement without an active world runtime";
        return false;
    }

    result.startPose = currentPose();

    if (command.durationSeconds < 0.0f)
    {
        failure = "cannot simulate movement for a negative duration";
        return false;
    }

    GameplayInputFrame input = buildMovementInputFrame(command);
    input.turboMovementEnabled = ScenarioGameApplicationAccess::gameSession(m_application)
        .gameplayScreenRuntime().settingsSnapshot().turboMovementEnabled;
    float remainingSeconds = command.durationSeconds;
    float elapsedSeconds = 0.0f;
    pWorldRuntime->setScenarioPartyActorCollisionEnabled(command.actorCollision);
    // Once an event has moved the party (a plate's ride), the facing is the event's: the replay stops steering.
    bool eventMovedParty = false;

    while (remainingSeconds > 0.0f)
    {
        const float deltaSeconds = std::min(RuntimeStepSeconds, remainingSeconds);

        if ((command.endYawRadians || command.endPitchRadians) && !eventMovedParty)
        {
            const float ratio = command.durationSeconds > 0.0f
                ? std::clamp(elapsedSeconds / command.durationSeconds, 0.0f, 1.0f)
                : 1.0f;
            const float yawRadians = command.endYawRadians
                ? interpolatedAngle(command.startPose.yawRadians, *command.endYawRadians, ratio)
                : command.startPose.yawRadians;
            const float pitchRadians = command.endPitchRadians
                ? command.startPose.pitchRadians + (*command.endPitchRadians - command.startPose.pitchRadians) * ratio
                : command.startPose.pitchRadians;

            setScenarioCameraAngles(m_application, yawRadians, pitchRadians);
        }

        if (!advanceMovementFrame(input, deltaSeconds, command.actorAi, failure))
        {
            pWorldRuntime->setScenarioPartyActorCollisionEnabled(true);
            return false;
        }

        elapsedSeconds += deltaSeconds;
        remainingSeconds -= deltaSeconds;

        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
        {
            if (pEventRuntimeState->pendingMapMove.has_value())
            {
                if (!processPendingMapMove(failure))
                {
                    pWorldRuntime->setScenarioPartyActorCollisionEnabled(true);
                    return false;
                }

                eventMovedParty = true;
                pWorldRuntime = worldRuntime();
                if (pWorldRuntime == nullptr)
                {
                    failure = "movement segment map transition left no active world runtime";
                    return false;
                }
                pWorldRuntime->setScenarioPartyActorCollisionEnabled(command.actorCollision);
            }
        }
    }

    if ((command.endYawRadians || command.endPitchRadians) && !eventMovedParty)
    {
        const float yawRadians = command.endYawRadians ? *command.endYawRadians : command.startPose.yawRadians;
        const float pitchRadians = command.endPitchRadians ? *command.endPitchRadians : command.startPose.pitchRadians;
        setScenarioCameraAngles(m_application, yawRadians, pitchRadians);
    }

    pWorldRuntime->setScenarioPartyActorCollisionEnabled(true);
    result.finalPose = currentPose();
    return true;
}

void ScenarioRuntimeDriver::advanceIndoorScene(float deltaSeconds)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime != nullptr && pSceneRuntime->kind() == SceneKind::Indoor)
    {
        // Through the renderer, as a drawn frame runs it: a door or lift that moved takes its geometry along, so the
        // crosshair (hover, use) finds it where it now stands rather than where it started.
        ScenarioGameApplicationAccess::indoorRenderer(m_application).advanceWorldSimulation(
            ScenarioGameApplicationAccess::gameSession(m_application), deltaSeconds);
    }
}

void ScenarioRuntimeDriver::presentGrantedEventItems()
{
    // As the game views do every frame (IndoorGameView::presentPendingEventFeedback): the items events gave
    // (evt.GiveItem from a click, a timer, a dialogue's close) come to the hand.
    if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
    {
        GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
        GameplayHeldItemController::applyGrantedEventItemsToHeldInventory(
            session.gameplayScreenRuntime(), *pEventRuntimeState, session.data().itemTable());
    }
}

bool ScenarioRuntimeDriver::advanceMovementFrame(
    const GameplayInputFrame &input,
    float deltaSeconds,
    bool actorAi,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot move the party without an active world runtime";
        return false;
    }

    if (actorAi)
    {
        GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
        session.updateGameplay(input, deltaSeconds, false);
        ScenarioGameApplicationAccess::applyTurnBasedGameTime(m_application);
        session.bindCurrentGameplayInputFrame(nullptr);
    }
    else
    {
        // Explicit geometry-only diagnostics omit AI and the shared gameplay update.
        pWorldRuntime->updateWorldMovement(input, deltaSeconds, true);
    }
    pWorldRuntime->updateWorld(deltaSeconds);

    advanceIndoorScene(deltaSeconds);

    presentGrantedEventItems();

    // An arena poses its monsters' models as the window does, so it plays as the window plays: a model's
    // missile leaves from its release socket (WorldFxSystem::actorLaunchPoint). trace_animation only adds the
    // `anim` lines.
    if (pWorldRuntime->actorAiTrace() != nullptr
        && !ScenarioGameApplicationAccess::syncActorModels(m_application, *pWorldRuntime, deltaSeconds))
    {
        failure = "actor models failed to load";
        return false;
    }

    return true;
}

namespace
{
// The party's body (IndoorWorldRuntime's PartyCollisionRadius/Height) on the walker's routes: it steps up stairs as a
// walker does and may drop from any ledge.
PathObject scenarioPartyPathObject()
{
    PathObject object = {};
    object.radius = 37.0f;
    object.height = 192.0f;
    object.stepLength = 32.0f;
    object.stepHeight = 40.0f;
    object.dropHeight = 2048.0f;
    object.riserHeight = 80.0f;
    return object;
}

// The indoor path map the walker plans and steers on; none outdoors or before it is built.
std::shared_ptr<const PathMap> scenarioIndoorPathMap(GameApplication &application)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(application);

    if (pSceneRuntime == nullptr || pSceneRuntime->kind() != SceneKind::Indoor)
    {
        return nullptr;
    }

    return static_cast<IndoorSceneRuntime *>(pSceneRuntime)->worldRuntime().currentIndoorPathMap();
}
}

std::vector<ScenarioPose> ScenarioRuntimeDriver::planWalkRoute(
    const ScenarioPose &from,
    const ScenarioPose &to,
    size_t nodeLimit,
    std::string &status)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr || pSceneRuntime->kind() != SceneKind::Indoor)
    {
        status = "straight (no indoor path map)";
        return {to};
    }

    const std::shared_ptr<const PathMap> pathMap = scenarioIndoorPathMap(m_application);

    if (pathMap == nullptr)
    {
        status = "straight (path map not built)";
        return {to};
    }

    PathPlanRequest request = {};
    request.source = {from.x, from.y, from.z};
    request.target = {to.x, to.y, to.z};
    request.object = scenarioPartyPathObject();
    request.nodeLimit = nodeLimit;
    request.sourceSnapDistance = 96.0f;
    request.allowPartialPath = true;
    request.mapRevision = uint32_t(pathMap->revision());
    PathPlanner planner;
    const PathPlanResult plan = planner.plan(*pathMap, request);

    switch (plan.status)
    {
        case PathPlanStatus::Success: status = "planned"; break;
        case PathPlanStatus::Partial: status = "partial"; break;
        case PathPlanStatus::NoRoute: status = "no route"; break;
        case PathPlanStatus::NodeLimitExceeded: status = "node limit"; break;
        default: status = "not planned"; break;
    }

    status += " (" + std::to_string(plan.waypoints.size()) + " waypoints, "
        + std::to_string(plan.analyzedNodeCount) + " nodes)";

    if (plan.waypoints.empty())
    {
        return {to};
    }

    std::vector<ScenarioPose> route;
    route.reserve(plan.waypoints.size() + 1);

    for (const PathPoint &point : plan.waypoints)
    {
        ScenarioPose pose = to;
        pose.x = point.x;
        pose.y = point.y;
        pose.z = point.z;
        route.push_back(pose);
    }

    // A partial plan ends where the planner got closest: the target stays last, so the walk tries the rest straight.
    if (std::hypot(route.back().x - to.x, route.back().y - to.y) > 8.0f)
    {
        route.push_back(to);
    }

    return route;
}

namespace
{
// killHostilesNear's reach: a living, visible enemy of the party within `radius` across the ground and `heightBand`
// above or below the party's feet; `state` gets the actor's state.
bool hostileNear(
    IGameplayWorldRuntime &world, size_t actorIndex, float radius, float heightBand, GameplayRuntimeActorState &state)
{
    return world.actorRuntimeState(actorIndex, state) && !state.isDead && !state.isInvisible && state.hostileToParty
        && std::hypot(state.preciseX - world.partyX(), state.preciseY - world.partyY()) <= radius
        && std::abs(state.preciseZ - world.partyFootZ()) <= heightBand;
}

float hostilesHeightBand(const IGameplayWorldRuntime &world, float radius, std::optional<float> height)
{
    const bool storeyBand = world.isIndoorMap() && radius < ScenarioRuntimeDriver::MapClearHostilesRadius;
    return height.value_or(storeyBand ? std::min(radius, ScenarioRuntimeDriver::DefaultClearHostilesHeight) : radius);
}
}

bool ScenarioRuntimeDriver::countHostilesNear(
    float radius,
    std::optional<float> height,
    size_t &count,
    std::string &failure)
{
    count = 0;
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot count hostiles without an active world runtime";
        return false;
    }

    const float heightBand = hostilesHeightBand(*pWorldRuntime, radius, height);

    for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState state = {};
        count += hostileNear(*pWorldRuntime, actorIndex, radius, heightBand, state) ? 1 : 0;
    }

    return true;
}

bool ScenarioRuntimeDriver::killHostilesNear(
    float radius,
    std::optional<float> height,
    size_t &killed,
    std::string &failure)
{
    killed = 0;
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot clear hostiles without an active world runtime";
        return false;
    }

    const float heightBand = hostilesHeightBand(*pWorldRuntime, radius, height);

    for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState state = {};

        if (!hostileNear(*pWorldRuntime, actorIndex, radius, heightBand, state))
        {
            continue;
        }

        // A raised energy shield would take the blow.
        GameplayActorShields *pShields = pWorldRuntime->actorShields();

        if (pShields != nullptr && state.shield.present)
        {
            pShields->setShieldPoints(actorIndex, 0.0f);
        }

        killed += pWorldRuntime->applyReflectedDamageToActor(state.actorId, 1000000, CombatDamageType::Physical, 0)
            ? 1 : 0;
    }

    return true;
}

bool ScenarioRuntimeDriver::defeatParty(float waitSeconds, bool knockOut, std::string &destination, std::string &movie,
    std::string &failure)
{
    // knockOut: every member falls unconscious at once (a playthrough that does not test combat); else the fight goes
    // on until nobody in the party can act, as in play.
    if (knockOut && party() != nullptr)
    {
        for (size_t memberIndex = 0; memberIndex < party()->memberCount(); ++memberIndex)
        {
            Character *pMember = party()->member(memberIndex);
            pMember->conditions.set(size_t(CharacterCondition::Unconscious));
            pMember->health = 0;
        }
    }

    GameplayInputFrame input = buildMovementInputFrame(ScenarioMovementCommand{.forward = false});
    float waited = 0.0f;

    while (party() != nullptr && party()->hasActableMember() && waited < waitSeconds)
    {
        if (!advanceMovementFrame(input, RuntimeStepSeconds, true, failure))
        {
            return false;
        }

        waited += RuntimeStepSeconds;
    }

    if (party() == nullptr || party()->hasActableMember())
    {
        failure = "the party could still act after " + std::to_string(int(waitSeconds)) + " s";
        return false;
    }

    if (!ScenarioGameApplicationAccess::runPartyDefeat(m_application, destination, movie))
    {
        failure = "the party's defeat did not respawn it";
        return false;
    }

    return true;
}

std::string ScenarioRuntimeDriver::saveBlockedReason()
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    const EventRuntimeState *pState = eventRuntimeState();

    if (pWorldRuntime == nullptr)
    {
        return "no map";
    }

    // A map that forbids saving (the arenas), as the game's own save refuses it (GameApplication::quickSaveToPath).
    const std::optional<MapAssetInfo> &selectedMap =
        ScenarioGameApplicationAccess::gameDataLoader(m_application).getSelectedMap();

    if (selectedMap && !selectedMap->map.runtimeRestrictions.allowSaveGame)
    {
        return "this map forbids saving";
    }

    if (screen.activeEventDialog().isActive || screen.hasPendingEventDialog())
    {
        return "a dialogue is open";
    }

    if (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr)
    {
        return "a chest is open";
    }

    if (session.cinematicRuntime().active() || (pState != nullptr && pState->pendingCinematic.has_value()))
    {
        return "a cinematic is playing or about to";
    }

    if ((pState != nullptr && (pState->pendingMapMove.has_value() || pState->pendingDialogueContext.has_value()))
        || session.pendingMapMove().has_value())
    {
        return "a map move or a dialogue is pending";
    }

    return {};
}

bool ScenarioRuntimeDriver::climbLadder(
    const std::string &ladderId,
    bool down,
    float timeoutSeconds,
    std::vector<std::string> &trail,
    std::string &failure)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr || pSceneRuntime->kind() != SceneKind::Indoor)
    {
        failure = "climb needs an indoor map";
        return false;
    }

    IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(pSceneRuntime);
    const IndoorMapData *pMapData = pIndoorRuntime->indoorMapData();
    const IndoorLadder *pLadder = nullptr;
    std::string ladderIds;

    if (pMapData != nullptr)
    {
        for (const IndoorLadder &ladder : pMapData->ladders)
        {
            ladderIds += " " + ladder.id;

            if (pLadder == nullptr && ladder.id == ladderId)
            {
                pLadder = &ladder;
            }
        }
    }

    if (pLadder == nullptr)
    {
        failure = "no ladder '" + ladderId + "' on this map (ladders:" + ladderIds + ")";
        return false;
    }

    if (down && !pLadder->grabAtTop)
    {
        failure = "ladder '" + ladderId + "' cannot be taken from its top (no grab_at_top)";
        return false;
    }

    constexpr float PartyRadius = 37.0f;
    const float facing = pLadder->facingDegrees * 3.14159265f / 180.0f;
    const std::string mapFileName = currentMapFileName();
    ScenarioWalkRequest approach = {};
    ScenarioPose start = {};
    start.mapFileName = mapFileName;

    if (down)
    {
        start.x = pLadder->topExit[0];
        start.y = pLadder->topExit[1];
        start.z = pLadder->topExit[2];
    }
    else
    {
        // In front of the strip, within its reach: the strip's foot moved back against the facing.
        const float back = pLadder->reach * 0.5f + PartyRadius;
        start.x = pLadder->bottom[0] - std::cos(facing) * back;
        start.y = pLadder->bottom[1] - std::sin(facing) * back;
        start.z = pLadder->bottom[2];
    }

    approach.points.push_back(start);
    approach.arriveRadius = 24.0f;
    approach.timeoutSeconds = std::max(10.0f, timeoutSeconds * 0.5f);
    ScenarioWalkResult walked = {};

    if (!walkTo(approach, walked, failure))
    {
        trail.insert(trail.end(), walked.trail.begin(), walked.trail.end());
        failure = "could not walk to ladder '" + ladderId + "': " + failure;
        return false;
    }

    trail.insert(trail.end(), walked.trail.begin(), walked.trail.end());

    // Up: face the ladder. Down: from the top exit walk toward the strip's top, which the ladder takes as climbing down.
    const float yaw = down ? std::atan2(pLadder->top[1] - start.y, pLadder->top[0] - start.x) : facing;
    const float targetZ = down ? pLadder->bottom[2] : pLadder->topExit[2];
    ScenarioMovementCommand command = {};
    command.forward = true;
    command.flyUp = !down;
    GameplayInputFrame input = buildMovementInputFrame(command);
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    input.turboMovementEnabled = session.gameplayScreenRuntime().settingsSnapshot().turboMovementEnabled;
    bool grabbed = false;
    float seconds = 0.0f;

    while (seconds < timeoutSeconds)
    {
        setScenarioCameraAngles(m_application, yaw, 0.0f);

        if (!advanceMovementFrame(input, RuntimeStepSeconds, true, failure))
        {
            return false;
        }

        seconds += RuntimeStepSeconds;
        IMapSceneRuntime *pCurrent = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

        if (pCurrent != pSceneRuntime)
        {
            failure = "the map changed during the climb";
            return false;
        }

        const bool climbing = pIndoorRuntime->partyRuntime().climbingLadder();

        if (climbing && !grabbed)
        {
            grabbed = true;
            trail.push_back("grabbed " + ladderId + " after " + std::to_string(int(seconds * 1000.0f)) + " ms");
        }

        const ScenarioPose pose = currentPose();

        if (grabbed && !climbing)
        {
            std::ostringstream line;
            line << "let go of " << ladderId << " at (" << std::lround(pose.x) << ", " << std::lround(pose.y) << ", "
                 << std::lround(pose.z) << ") after " << std::fixed << std::setprecision(1) << seconds << " s";
            trail.push_back(line.str());

            if (std::abs(pose.z - targetZ) > 96.0f)
            {
                failure = "let go of ladder '" + ladderId + "' at height " + std::to_string(std::lround(pose.z))
                    + ", not at its " + (down ? "foot (" : "top exit (") + std::to_string(std::lround(targetZ)) + ")";
                return false;
            }

            return true;
        }

        if (!grabbed && seconds > 3.0f)
        {
            failure = "could not take hold of ladder '" + ladderId + "' from (" + std::to_string(std::lround(pose.x))
                + ", " + std::to_string(std::lround(pose.y)) + ", " + std::to_string(std::lround(pose.z)) + ")";
            return false;
        }
    }

    failure = "the climb of ladder '" + ladderId + "' did not end within " + std::to_string(int(timeoutSeconds)) + " s";
    return false;
}

bool ScenarioRuntimeDriver::pickUpWorldItem(
    uint32_t itemId,
    float reach,
    bool touchButton,
    std::string &log,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "pick_up needs a map";
        return false;
    }

    std::vector<GameplayWorldItemPresentationState> items;
    pWorldRuntime->collectWorldItemPresentationStates(items);
    const float eyeX = pWorldRuntime->partyX();
    const float eyeY = pWorldRuntime->partyY();
    const float eyeZ = pWorldRuntime->partyFootZ() + 160.0f;
    const GameplayWorldItemPresentationState *pNearest = nullptr;
    float nearest = 0.0f;
    std::string lying;

    for (const GameplayWorldItemPresentationState &item : items)
    {
        const float distance = std::sqrt((item.x - eyeX) * (item.x - eyeX) + (item.y - eyeY) * (item.y - eyeY)
            + (item.z - eyeZ) * (item.z - eyeZ));
        lying += " " + std::to_string(item.itemId) + "@" + std::to_string(std::lround(distance));

        if (item.itemId == itemId && (pNearest == nullptr || distance < nearest))
        {
            pNearest = &item;
            nearest = distance;
        }
    }

    if (pNearest == nullptr)
    {
        failure = "no item " + std::to_string(itemId) + " lies in the map (items and their distances:" + lying + ")";
        return false;
    }

    if (nearest > reach)
    {
        failure = "item " + std::to_string(itemId) + " lies " + std::to_string(std::lround(nearest))
            + " away, beyond reach (" + std::to_string(std::lround(reach)) + "): walk closer";
        return false;
    }

    const float yaw = std::atan2(pNearest->y - eyeY, pNearest->x - eyeX);
    const float pitch = std::atan2(pNearest->z - eyeZ, std::hypot(pNearest->x - eyeX, pNearest->y - eyeY));
    setScenarioCameraAngles(m_application, yaw, pitch);
    ScenarioInteractionResult result = {};

    if (touchButton)
    {
        // The touch screens' context action button (GameplayHudInputController, ContextActionButton): the centre's
        // keyboard pick, handed to the player commands.
        result = pickCenterInteractionTarget(false, failure);
        result.activated = failure.empty() && result.hit.hasHit
            && pWorldRuntime->canActivateWorldHit(result.hit, GameplayInteractionMethod::Keyboard)
            && playerCommands().activateWorldHit(LocalPlayer, result.hit);
    }
    else
    {
        result = pressKeyboardInteract(failure);
    }

    if (!failure.empty())
    {
        return false;
    }

    log = "item " + std::to_string(itemId) + " at " + std::to_string(std::lround(nearest)) + ": "
        + gameplayDebugTraceWorldHitSummary(result.hit) + (result.activated ? " (taken)" : " (nothing happened)");

    if (result.hit.kind != GameplayWorldHitKind::WorldItem || !result.activated)
    {
        failure = std::string(touchButton ? "the touch button" : "the use key") + " did not take item "
            + std::to_string(itemId) + ": " + log;
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::houseBankInputActive()
{
    return ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().houseBankState()
        .inputActive();
}

bool ScenarioRuntimeDriver::answerHouseBankInput(const std::string &text, std::string &failure)
{
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

    if (!screenRuntime.houseBankState().inputActive())
    {
        failure = "no bank amount box is open";
        return false;
    }

    // Typed as a phone's on-screen keyboard does (issue 129): the digits come as text, and Enter's press and release
    // both land between two frames, so the key is never seen held.
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.textInput = text;
    session.updateGameplay(input, 0.0f, false);

    if (screenRuntime.houseBankState().inputActive() && screenRuntime.houseBankState().inputText != text)
    {
        session.bindCurrentGameplayInputFrame(nullptr);
        failure = "the bank's box took \"" + screenRuntime.houseBankState().inputText + "\" from typed \"" + text
            + "\"";
        return false;
    }

    input.textInput.clear();
    input.keyboardPressCounts[SDL_SCANCODE_RETURN] = 1;
    session.updateGameplay(input, 0.0f, false);
    session.bindCurrentGameplayInputFrame(nullptr);

    // A co-op guest's box stays open until the host answers, but the amount has left it.
    if (screenRuntime.houseBankState().inputActive() && !screenRuntime.houseBankState().inputText.empty())
    {
        failure = "Enter, pressed and released between two frames, did not confirm the bank's amount";
        return false;
    }

    return true;
}

uint32_t ScenarioRuntimeDriver::heldCursorItemId()
{
    const GameplayUiController::HeldInventoryItemState &held =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().heldInventoryItem();
    return held.active ? held.item.objectDescriptionId : 0;
}

std::optional<InventoryItem> ScenarioRuntimeDriver::heldCursorItem()
{
    const GameplayUiController::HeldInventoryItemState &held =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().heldInventoryItem();
    return held.active ? std::optional<InventoryItem>(held.item) : std::nullopt;
}

std::string ScenarioRuntimeDriver::centerHoverStatusText()
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return {};
    }

    const GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    const GameSettings &settings = screenRuntime.settingsSnapshot();
    GameplayInteractionController::HoverStateInput input = {};
    input.allowHover = true;
    input.currentTickNanoseconds = 1;
    input.refreshIntervalNanoseconds = 0;
    input.pScreenRuntime = &screenRuntime;
    input.interactionDepth = static_cast<float>(std::clamp(settings.keyboardInteractionDepth, 32, 4096));
    input.hoverRequest = GameplayWorldHoverRequest{
        .probeKind = GameplayWorldHoverProbeKind::Standard,
        .primaryPickRequest = buildCenterPickRequest(),
        .updateTickNanoseconds = 1,
    };
    return GameplayInteractionController::updateHoverState(input, pWorldRuntime).statusText;
}

bool ScenarioRuntimeDriver::takeAllFromOpenChest(std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || pWorldRuntime->activeChestView() == nullptr)
    {
        failure = "no chest is open";
        return false;
    }

    GameplayOverlayInputController::takeAllActiveChestItems(
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime(), false);
    return true;
}

bool ScenarioRuntimeDriver::setPartyImmortal(bool immortal, std::string &failure)
{
    ScenarioGameApplicationAccess::settings(m_application).immortal = immortal;
    Party *pParty = party();

    if (pParty == nullptr)
    {
        failure = "cannot make the party immortal without a party";
        return false;
    }

    pParty->setDebugDamageImmune(immortal);
    return true;
}

void ScenarioRuntimeDriver::setPartyPouches(bool enabled)
{
    ScenarioGameApplicationAccess::settings(m_application).partyPouches = enabled;
}

void ScenarioRuntimeDriver::setQuickItemRings(bool enabled)
{
    // The views keep their own copy of the settings, which the gameplay reads.
    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    settings.quickItemRings = enabled;
    ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(settings);
    ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(settings);
}

void ScenarioRuntimeDriver::setSmartClickLeftAction(KeyboardAction action)
{
    // The views keep their own copy of the settings, which the gameplay reads.
    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    settings.smartClick = true;
    settings.keyboard.setBinding(action, mouseButtonInputBinding(SDL_BUTTON_LEFT));
    ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(settings);
    ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(settings);
}

bool ScenarioRuntimeDriver::walkTo(const ScenarioWalkRequest &request, ScenarioWalkResult &result, std::string &failure)
{
    constexpr float TrailSeconds = 2.0f;
    constexpr float HostileSweepSeconds = 0.5f;
    constexpr float StuckWindowSeconds = 1.5f;
    constexpr float StuckProgress = 24.0f;
    constexpr float JumpSeconds = 0.6f;
    constexpr float SidestepSeconds = 0.8f;
    constexpr float SteerLookahead = 96.0f;
    constexpr float StuckLookahead = 400.0f;
    // A waypoint this close is passed whether or not the next one is in a straight line.
    constexpr float WaypointReach = 24.0f;
    constexpr float LookaheadBoostSeconds = 3.0f;
    constexpr size_t MaxStuckInOnePlace = 12;
    // A move further than this in one frame on the same map is a teleport, not a step.
    constexpr float TeleportDistance = 512.0f;
    // A friendly actor this close beyond the two bodies' radii, when the party stops, is what holds it up.
    constexpr float FriendlyBlockMargin = 96.0f;
    constexpr float FriendlyWaitSeconds = 2.0f;

    if (request.points.empty())
    {
        failure = "walk_to needs a target";
        return false;
    }

    if (worldRuntime() == nullptr)
    {
        failure = "cannot walk without an active world runtime";
        return false;
    }

    const auto formatPose = [](const ScenarioPose &pose)
    {
        std::ostringstream out;
        out << pose.mapFileName << " (" << std::lround(pose.x) << ", " << std::lround(pose.y) << ", "
            << std::lround(pose.z) << ")";
        return out.str();
    };
    const auto log = [&result](const std::string &line)
    {
        std::ostringstream out;
        out << "t=" << std::fixed << std::setprecision(1) << result.seconds << "s " << line;
        result.trail.push_back(out.str());
    };

    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    const std::string startMap = lowerAscii(currentMapFileName());
    size_t pointIndex = 0;
    std::vector<ScenarioPose> route;
    size_t routeIndex = 0;
    const auto replan = [&]()
    {
        std::string status;
        route = request.plan
            ? planWalkRoute(currentPose(), request.points[pointIndex], request.nodeLimit, status)
            : std::vector<ScenarioPose>{request.points[pointIndex]};
        routeIndex = 0;
        log("route to " + formatPose(request.points[pointIndex]) + ": " + (request.plan ? status : "straight"));
    };

    log("start at " + formatPose(currentPose()));
    replan();
    float sinceTrail = 0.0f;
    float sinceSweep = HostileSweepSeconds;
    float sinceStuckCheck = 0.0f;
    float jumpLeft = 0.0f;
    float sidestepLeft = 0.0f;
    float sidestepRight = 0.0f;
    float lookaheadBoostLeft = 0.0f;
    float waitLeft = 0.0f;
    bool sidestepForward = false;
    float backLeft = 0.0f;
    size_t friendlyBlocks = 0;
    ScenarioPose stuckCheckPose = currentPose();
    ScenarioPose stuckSpot = stuckCheckPose;
    ScenarioPose lastPose = stuckCheckPose;
    size_t stuckInOnePlace = 0;

    // A teleporter on the same map (a pad, a closet, a crystal's portal) puts the party somewhere along the route: it
    // goes on from the route point nearest to where it landed, as a player who stepped in would.
    const auto goOnAfterTeleport = [&](const ScenarioPose &landed)
    {
        size_t nearestPoint = pointIndex;
        float nearestDistance = std::numeric_limits<float>::max();

        for (size_t index = pointIndex; index < request.points.size(); ++index)
        {
            const float distance = std::hypot(request.points[index].x - landed.x, request.points[index].y - landed.y);

            if (distance < nearestDistance)
            {
                nearestDistance = distance;
                nearestPoint = index;
            }
        }

        log("teleported to " + formatPose(landed) + "; going on to point " + std::to_string(nearestPoint + 1));
        pointIndex = nearestPoint;
        stuckCheckPose = landed;
        stuckInOnePlace = 0;
        replan();
    };

    while (result.seconds < request.timeoutSeconds)
    {
        const ScenarioPose pose = currentPose();

        if (lowerAscii(pose.mapFileName) == lowerAscii(lastPose.mapFileName)
            && std::hypot(pose.x - lastPose.x, pose.y - lastPose.y) > TeleportDistance)
        {
            lastPose = pose;
            goOnAfterTeleport(pose);
            continue;
        }

        lastPose = pose;

        if (!request.expectMap.empty() && lowerAscii(pose.mapFileName) == lowerAscii(request.expectMap)
            && lowerAscii(pose.mapFileName) != startMap)
        {
            log("arrived on " + formatPose(pose));
            result.arrived = true;
            break;
        }

        if (lowerAscii(pose.mapFileName) != startMap && request.expectMap.empty())
        {
            failure = "walk_to left the map: now on " + formatPose(pose);
            log(failure);
            result.finalPose = pose;
            return false;
        }

        const ScenarioPose &goal = request.points[pointIndex];

        if (std::hypot(goal.x - pose.x, goal.y - pose.y) <= request.arriveRadius
            && (!request.zTolerance || pointIndex + 1 < request.points.size()
                || std::abs(goal.z - pose.z) <= *request.zTolerance))
        {
            if (pointIndex + 1 < request.points.size())
            {
                log("reached waypoint " + std::to_string(pointIndex + 1) + " at " + formatPose(pose));
                ++pointIndex;
                replan();
                continue;
            }

            if (request.expectMap.empty())
            {
                log("arrived at " + formatPose(pose));
                result.arrived = true;
                break;
            }
        }

        // A dialogue an event opened on the way (a greeting, a found-player talk, an exit's prompt) stops the world,
        // as in the game, whose frame presents what the events queued.
        session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);

        if (session.gameplayScreenRuntime().activeEventDialog().isActive)
        {
            if (!request.closeDialogs)
            {
                result.dialogOpened = true;
                log("a dialogue opened at " + formatPose(pose) + ": " + activeDialogSummary());
                break;
            }

            std::string closeFailure;
            closeDialog(closeFailure);
            ++result.closedDialogs;
            log("closed a dialogue at " + formatPose(pose));
        }

        // Steers at a point a little ahead on the route (further when stuck): a slide along a round decoration the
        // path map does not hold carries the party round it, where aiming at its middle stops it dead.
        // On a planned indoor route it looks past a waypoint only at one it can walk to straight (the path map's body
        // test): a route rounds the end of a thin obstacle (an open door leaf, XD-26's fence door, 2026-11-24) with
        // no room to spare, and aiming past the corner slid the party along the obstacle into the wrong corner. Stuck,
        // it aims further regardless, round what the path map does not hold.
        const float lookahead = lookaheadBoostLeft > 0.0f ? StuckLookahead : SteerLookahead;
        const std::shared_ptr<const PathMap> steerMap = request.plan && route.size() > 1 && lookaheadBoostLeft <= 0.0f
            ? scenarioIndoorPathMap(m_application)
            : nullptr;
        while (routeIndex + 1 < route.size()
            && std::hypot(route[routeIndex].x - pose.x, route[routeIndex].y - pose.y) <= lookahead
            && (steerMap == nullptr
                || std::hypot(route[routeIndex].x - pose.x, route[routeIndex].y - pose.y) <= WaypointReach
                || steerMap->canReachDirectly({pose.x, pose.y, pose.z},
                    {route[routeIndex + 1].x, route[routeIndex + 1].y, route[routeIndex + 1].z},
                    scenarioPartyPathObject())))
        {
            ++routeIndex;
        }

        const ScenarioPose &waypoint = route[routeIndex];
        const float yaw = std::atan2(waypoint.y - pose.y, waypoint.x - pose.x);
        setScenarioCameraAngles(m_application, yaw, 0.0f);

        ScenarioMovementCommand command = {};
        command.strafeLeft = sidestepLeft > 0.0f;
        command.strafeRight = !command.strafeLeft && sidestepRight > 0.0f;
        command.backward = backLeft > 0.0f;
        command.forward = (sidestepForward || (!command.strafeLeft && !command.strafeRight)) && waitLeft <= 0.0f
            && !command.backward;
        command.jump = jumpLeft > 0.0f;
        GameplayInputFrame input = buildMovementInputFrame(command);
        input.turboMovementEnabled = session.gameplayScreenRuntime().settingsSnapshot().turboMovementEnabled;

        if (!advanceMovementFrame(input, RuntimeStepSeconds, true, failure))
        {
            return false;
        }

        result.seconds += RuntimeStepSeconds;
        sinceTrail += RuntimeStepSeconds;
        sinceSweep += RuntimeStepSeconds;
        sinceStuckCheck += RuntimeStepSeconds;
        jumpLeft = std::max(0.0f, jumpLeft - RuntimeStepSeconds);
        waitLeft = std::max(0.0f, waitLeft - RuntimeStepSeconds);
        backLeft = std::max(0.0f, backLeft - RuntimeStepSeconds);
        lookaheadBoostLeft = std::max(0.0f, lookaheadBoostLeft - RuntimeStepSeconds);
        if (sidestepLeft > 0.0f)
        {
            sidestepLeft = std::max(0.0f, sidestepLeft - RuntimeStepSeconds);
        }
        else
        {
            sidestepRight = std::max(0.0f, sidestepRight - RuntimeStepSeconds);
        }

        sidestepForward = sidestepForward && (sidestepLeft > 0.0f || sidestepRight > 0.0f);

        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState();
            (pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove.has_value())
            || session.pendingMapMove().has_value())
        {
            log("map move from " + formatPose(currentPose()));

            if (!processPendingMapMove(failure))
            {
                return false;
            }

            log("now on " + formatPose(currentPose()));
            lastPose = currentPose();

            if (lowerAscii(lastPose.mapFileName) == startMap)
            {
                goOnAfterTeleport(lastPose);
            }

            continue;
        }

        if (request.clearHostilesRadius > 0.0f && sinceSweep >= HostileSweepSeconds)
        {
            sinceSweep = 0.0f;
            size_t killed = 0;

            if (killHostilesNear(request.clearHostilesRadius, request.clearHostilesHeight, killed, failure)
                && killed > 0)
            {
                result.hostilesKilled += killed;
                log("killed " + std::to_string(killed) + " hostile(s) near " + formatPose(currentPose()));
            }
        }

        if (sinceTrail >= TrailSeconds)
        {
            sinceTrail = 0.0f;
            log("at " + formatPose(currentPose()));
        }

        if (waitLeft > 0.0f)
        {
            // Standing still on purpose (a friendly actor in the way): not stuck.
            sinceStuckCheck = 0.0f;
            stuckCheckPose = currentPose();
        }

        if (sinceStuckCheck >= StuckWindowSeconds)
        {
            const ScenarioPose now = currentPose();
            const float moved = std::hypot(now.x - stuckCheckPose.x, now.y - stuckCheckPose.y);
            sinceStuckCheck = 0.0f;
            stuckCheckPose = now;

            if (moved < StuckProgress)
            {
                const IGameplayWorldRuntime *pWorld = worldRuntime();
                float nearest = 1.0e9f;
                size_t nearestIndex = 0;
                GameplayRuntimeActorState nearestState = {};

                for (size_t actorIndex = 0; pWorld != nullptr && actorIndex < pWorld->mapActorCount(); ++actorIndex)
                {
                    GameplayRuntimeActorState state = {};

                    if (pWorld->actorRuntimeState(actorIndex, state) && !state.isDead && !state.isInvisible)
                    {
                        const float distance = std::hypot(state.preciseX - now.x, state.preciseY - now.y);

                        if (distance < nearest)
                        {
                            nearest = distance;
                            nearestIndex = actorIndex;
                            nearestState = state;
                        }
                    }
                }

                // A friendly actor against the party (a wandering guard, a townsman): a player steps round it away
                // from its side, or waits for it to move on, and is not stuck. The walk's timeout still bounds this.
                if (nearest < 1.0e9f && !nearestState.hostileToParty
                    && nearest <= float(nearestState.radius) + FriendlyBlockMargin)
                {
                    const ScenarioPose &goal = request.points[pointIndex];

                    // It stands on an intermediate point of the route: go on to the next one.
                    if (pointIndex + 1 < request.points.size()
                        && std::hypot(goal.x - nearestState.preciseX, goal.y - nearestState.preciseY)
                            <= float(nearestState.radius) + FriendlyBlockMargin)
                    {
                        log("friendly actor " + std::to_string(nearestIndex) + " stands on point "
                            + std::to_string(pointIndex + 1) + ": going on to the next at " + formatPose(now));
                        ++pointIndex;
                        replan();
                        continue;
                    }

                    const ScenarioPose &ahead = route[routeIndex];
                    const float cross = (ahead.x - now.x) * (nearestState.preciseY - now.y)
                        - (ahead.y - now.y) * (nearestState.preciseX - now.x);
                    const std::string heldUp = "held up by friendly actor " + std::to_string(nearestIndex) + " at "
                        + std::to_string(std::lround(nearest)) + ": ";
                    ++friendlyBlocks;

                    // In turn: round it on the side away from it, wait for it, back off, round it on its own side.
                    switch (friendlyBlocks % 4)
                    {
                        case 1:
                        case 3:
                        {
                            const bool left = (cross < 0.0f) == (friendlyBlocks % 4 == 1);
                            sidestepLeft = left ? SidestepSeconds * 2.0f : 0.0f;
                            sidestepRight = left ? 0.0f : SidestepSeconds * 2.0f;
                            sidestepForward = true;
                            log(heldUp + "going round it on the " + (left ? "left" : "right") + " at " + formatPose(now));
                            break;
                        }
                        case 2:
                            waitLeft = FriendlyWaitSeconds;
                            log(heldUp + "waiting for it at " + formatPose(now));
                            break;
                        default:
                            backLeft = SidestepSeconds;
                            log(heldUp + "backing off at " + formatPose(now));
                            break;
                    }

                    continue;
                }

                stuckInOnePlace = std::hypot(now.x - stuckSpot.x, now.y - stuckSpot.y) < 128.0f
                    ? stuckInOnePlace + 1 : 1;
                stuckSpot = now;

                if (stuckInOnePlace >= MaxStuckInOnePlace)
                {
                    failure = "walk_to is stuck at " + formatPose(now) + " on the way to "
                        + formatPose(request.points[pointIndex]);
                    log(failure);
                    result.finalPose = now;
                    return false;
                }

                {
                    const ScenarioPose &next = route[routeIndex];
                    std::ostringstream why;
                    why << "stuck: waypoint " << routeIndex << "/" << route.size() << " at (" << std::lround(next.x)
                        << ", " << std::lround(next.y) << ", " << std::lround(next.z) << ")"
                        << (session.sharedInputFrameResult().worldInputBlocked ? " world input blocked" : "")
                        << (session.sharedWorldInteractionBlockedThisFrame() ? " interaction blocked" : "")
                        << (session.gameplayScreenRuntime().hasPendingEventDialog() ? " dialogue pending" : "");
                    if (nearest < 512.0f)
                    {
                        why << "; nearest actor " << nearestIndex << " at " << std::lround(nearest);

                        // Within its radius and the friendly margin: the actor itself may stop the party (a big
                        // monster's radius reaches far), not the geometry.
                        if (nearest <= float(nearestState.radius) + FriendlyBlockMargin)
                        {
                            why << ", in the party's way (its radius " << nearestState.radius
                                << (nearestState.hostileToParty ? ", hostile: clear_hostiles" : "") << ")";
                        }
                    }

                    log(why.str());
                }

                // As a player would: jump, step aside to the left, then to the right (a barrel, a post or a cart the
                // monsters' path map does not hold), then plan again from there.
                switch (stuckInOnePlace % 6)
                {
                    case 1:
                        lookaheadBoostLeft = LookaheadBoostSeconds;
                        log("stuck, aiming further along the route at " + formatPose(now));
                        break;
                    case 5:
                    {
                        // A door, a lever or a rock fall in the way: the player clicks what is straight ahead (not
                        // a person: that would only open a talk).
                        std::string pickFailure;
                        ScenarioInteractionResult ahead = pickCenterInteractionTarget(false, pickFailure);

                        if (ahead.picked && ahead.hit.kind != GameplayWorldHitKind::Actor)
                        {
                            activateInteractionResult(ahead, pickFailure);
                            ++result.clicks;
                            log("stuck, clicked ahead at " + formatPose(now) + ": "
                                + gameplayDebugTraceWorldHitSummary(ahead.hit)
                                + (ahead.activated ? " (it reacted)" : " (nothing happened)"));
                        }
                        else
                        {
                            log("stuck, nothing to click ahead at " + formatPose(now));
                        }

                        break;
                    }
                    case 2:
                        jumpLeft = JumpSeconds;
                        ++result.jumps;
                        log("stuck, jumping at " + formatPose(now));
                        break;
                    case 3:
                        sidestepLeft = SidestepSeconds;
                        log("stuck, stepping left at " + formatPose(now));
                        break;
                    case 4:
                        sidestepRight = SidestepSeconds * 2.0f;
                        log("stuck, stepping right at " + formatPose(now));
                        break;
                    default:
                        ++result.replans;
                        log("stuck, planning again at " + formatPose(now));
                        replan();
                        break;
                }
            }
        }
    }

    result.finalPose = currentPose();

    if (!result.arrived && !result.dialogOpened)
    {
        failure = "walk_to timed out after " + std::to_string(int(request.timeoutSeconds)) + " s at "
            + formatPose(result.finalPose) + " on the way to " + formatPose(request.points[pointIndex]);
        log(failure);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::waterStatus(ScenarioWaterStatus &status, std::string &failure)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr || pSceneRuntime->kind() != SceneKind::Indoor)
    {
        failure = "the water assertion needs an indoor map";
        return false;
    }

    const IndoorPartyRuntime &partyRuntime = static_cast<IndoorSceneRuntime *>(pSceneRuntime)->partyRuntime();
    status.state = indoorSwimStateName(partyRuntime.swimState());
    status.eyeUnder = partyRuntime.eyeUnderWater();
    status.breath = partyRuntime.breathFraction().value_or(1.0f);
    status.drowningTicks = partyRuntime.drowningTicks();
    status.footZ = partyRuntime.movementState().footZ;
    return true;
}

bool ScenarioRuntimeDriver::actorInspectState(
    size_t actorIndex,
    GameplayActorInspectState &inspectState,
    GameplayRuntimeActorState &runtimeState,
    bool &hasRuntimeState,
    std::string &failure) const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot inspect actor without an active world runtime";
        return false;
    }

    if (actorIndex >= pWorldRuntime->mapActorCount())
    {
        failure = "actor index " + std::to_string(actorIndex) + " is out of range";
        return false;
    }

    if (!pWorldRuntime->actorInspectState(actorIndex, 0, inspectState))
    {
        failure = "actor index " + std::to_string(actorIndex) + " has no inspect state";
        return false;
    }

    hasRuntimeState = pWorldRuntime->actorRuntimeState(actorIndex, runtimeState);
    return true;
}

size_t ScenarioRuntimeDriver::mapActorCount() const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    return pWorldRuntime != nullptr ? pWorldRuntime->mapActorCount() : 0;
}

bool ScenarioRuntimeDriver::fireActorProjectileAtParty(
    size_t actorIndex, GameplayActorAttackAbility ability, int damage, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || actorIndex >= pWorldRuntime->mapActorCount()
        || !pWorldRuntime->debugFireActorProjectileAtParty(actorIndex, ability, damage))
    {
        failure = "fire_actor_projectile: actor " + std::to_string(actorIndex) + " fired nothing";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::blinkActor(size_t actorIndex, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || actorIndex >= pWorldRuntime->mapActorCount()
        || !pWorldRuntime->blinkActor(actorIndex))
    {
        failure = "blink_actor: actor " + std::to_string(actorIndex) + " did not blink";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::chargeActor(size_t actorIndex, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || actorIndex >= pWorldRuntime->mapActorCount()
        || !pWorldRuntime->chargeActor(actorIndex))
    {
        failure = "charge_actor: actor " + std::to_string(actorIndex) + " did not start a charge";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::detonateActor(size_t actorIndex, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || actorIndex >= pWorldRuntime->mapActorCount()
        || !pWorldRuntime->detonateActor(actorIndex))
    {
        failure = "detonate_actor: actor " + std::to_string(actorIndex) + " did not start a detonation";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::frenzyActor(size_t actorIndex, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || actorIndex >= pWorldRuntime->mapActorCount()
        || !pWorldRuntime->frenzyActor(actorIndex))
    {
        failure = "frenzy_actor: actor " + std::to_string(actorIndex) + " did not start a frenzy";
        return false;
    }

    return true;
}

std::optional<GameplayChargeCounts> ScenarioRuntimeDriver::chargeCounts() const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    return pWorldRuntime != nullptr ? pWorldRuntime->chargeCounts() : std::nullopt;
}

const GameplayProjectileService *ScenarioRuntimeDriver::projectileService() const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    return pWorldRuntime != nullptr ? pWorldRuntime->projectileServiceView() : nullptr;
}

bool ScenarioRuntimeDriver::spawnActor(int16_t monsterId, uint32_t count, float x, float y, float z, uint32_t group,
    uint8_t bossAffix, bool partyAlly, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    // A party ally: summoned as a party spell's summon is, for a day, by no member.
    if (partyAlly)
    {
        constexpr float AllySeconds = 24.0f * 60.0f * 60.0f;

        if (pWorldRuntime == nullptr || bossAffix != 0
            || !pWorldRuntime->summonFriendlyMonsterById(monsterId, count, AllySeconds, x, y, z, -1))
        {
            failure = "spawn_actor could not summon party ally " + std::to_string(monsterId);
            return false;
        }

        return true;
    }

    if (pWorldRuntime != nullptr && bossAffix != 0)
    {
        GameplayMonsterSpawnRequest request;
        request.monsterId = monsterId;
        request.count = count;
        request.x = x;
        request.y = y;
        request.z = z;
        request.radius = 1.0f;
        request.group = group;
        request.boss = true;
        request.bossAffix = bossAffix;

        if (pWorldRuntime->spawnMonsters(request).size() == count)
        {
            return true;
        }
    }

    if (pWorldRuntime == nullptr || bossAffix != 0
        || !pWorldRuntime->summonHostileMonsterById(monsterId, count, x, y, z, group))
    {
        failure = "spawn_actor could not summon monster " + std::to_string(monsterId);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::applyAiArena(
    const AiArena &arena, const std::filesystem::path &logPath, std::string &failure)
{
    if ((ScenarioGameApplicationAccess::mapSceneRuntime(m_application) == nullptr
            || currentMapFileName() != arena.map)
        && !loadMap(arena.map, failure))
    {
        return false;
    }

    return ScenarioGameApplicationAccess::applyAiArena(m_application, arena, logPath, failure);
}

const ActorAiTrace &ScenarioRuntimeDriver::aiTrace() const
{
    return ScenarioGameApplicationAccess::aiTrace(m_application);
}

const std::vector<size_t> &ScenarioRuntimeDriver::aiArenaActorIndices() const
{
    return ScenarioGameApplicationAccess::aiArenaActorIndices(m_application);
}

bool ScenarioRuntimeDriver::setRulesetOptions(const std::string &optionIds, std::string &failure)
{
    RulesetOptions options = ScenarioGameApplicationAccess::gameSession(m_application).ruleset().options;

    if (!applyRulesetOptionIds(optionIds, options))
    {
        failure = "set_ruleset: unknown option in '" + optionIds + "'";
        return false;
    }

    return ScenarioGameApplicationAccess::applyRulesetOptions(m_application, options, failure);
}

bool ScenarioRuntimeDriver::damageActor(
    size_t actorIndex, int amount, ShieldAttackTier shieldTier, std::string &failure, bool byMonster)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    GameplayRuntimeActorState state = {};

    if (pWorldRuntime == nullptr || amount <= 0 || !pWorldRuntime->actorRuntimeState(actorIndex, state)
        || state.isDead)
    {
        failure = "damage_actor needs an active map, a living actor " + std::to_string(actorIndex)
            + " and a positive amount";
        return false;
    }

    const ScenarioPose pose = currentPose();

    if (byMonster ? !pWorldRuntime->applyUnattributedPhysicalDamage(actorIndex, amount)
                  : !pWorldRuntime->applyPartyAttackMeleeDamage(
                        actorIndex, amount, GameplayWorldPoint{pose.x, pose.y, pose.z}, shieldTier))
    {
        failure = "damage_actor could not damage actor " + std::to_string(actorIndex);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::partyAttack(
    const ScenarioPartyAttackRequest &request, ScenarioPartyAttackResult &result, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    Party *pParty = request.player == LocalPlayer
        ? party()
        : ScenarioGameApplicationAccess::gameSession(m_application).partyOfPlayer(request.player);
    GameplayRuntimeActorState state = {};

    if (pWorldRuntime == nullptr || pParty == nullptr || pParty->member(request.memberIndex) == nullptr
        || !pWorldRuntime->actorRuntimeState(request.actorIndex, state) || state.isDead || request.count <= 0)
    {
        failure = "party_attack needs an active map, member " + std::to_string(request.memberIndex)
            + ", a living actor " + std::to_string(request.actorIndex) + " and a positive count";
        return false;
    }

    GameDataLoader &data = ScenarioGameApplicationAccess::gameDataLoader(m_application);
    Character &member = *pParty->member(request.memberIndex);
    const std::bitset<CharacterConditionCount> conditionsBefore = member.conditions;
    // attack_spell: the member's battle orders become that one spell, the weapon otherwise, for the step.
    const std::vector<BattleOrder> ordersBefore = member.battleOrders;
    const BattleOrderFallback fallbackBefore = member.battleOrderFallback;
    const auto restoreOrders = [&member, &ordersBefore, fallbackBefore]()
    {
        member.battleOrders = ordersBefore;
        member.battleOrderFallback = fallbackBefore;
    };
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

    for (CharacterCondition condition : request.conditions)
    {
        member.conditions.set(size_t(condition));
    }

    if (request.attackSpell)
    {
        BattleOrder order;
        order.spellName = *request.attackSpell;
        member.battleOrders = {order};
        member.battleOrderFallback = BattleOrderFallback::Weapon;
    }

    double damage = 0;
    double applied = 0;
    double recovery = 0;
    result = {};

    for (int attack = 0; attack < request.count; ++attack)
    {
        member.recoverySecondsRemaining = 0;
        pParty->setActiveMemberIndex(request.memberIndex);
        pWorldRuntime->actorRuntimeState(request.actorIndex, state);

        if (state.isDead)
        {
            failure = "party_attack: actor " + std::to_string(request.actorIndex) + " died after "
                + std::to_string(attack) + " attacks";
            member.conditions = conditionsBefore;
            restoreOrders();
            return false;
        }
        // Within reach of a blow, one step off the actor.
        const GameplayActionController::PartyAttackExecutionResult outcome =
            screenRuntime.playerCommands().attack(request.player, GameplayActionController::PartyAttackConfig{
                .pRuntime = request.attackSpell ? &screenRuntime : nullptr,
                .pSpellService = request.attackSpell ? &screenRuntime.spellService() : nullptr,
                .pWorldRuntime = pWorldRuntime,
                .pParty = pParty,
                .pItemTable = &data.getItemTable(),
                .pSpellTable = &data.getSpellTable(),
                .pMonsterTable = &data.getMonsterTable(),
                .pSpecialItemEnchantTable = &data.getSpecialItemEnchantTable(),
                .directTargetActorIndex = request.actorIndex,
                .partyPosition = {state.preciseX + 64.0f, state.preciseY, state.preciseZ},
                .randomSeed = uint32_t(attack + 1) * 2654435761u,
            });
        GameplayRuntimeActorState after = {};
        pWorldRuntime->actorRuntimeState(request.actorIndex, after);
        const int lost = std::max(0, state.currentHp - after.currentHp);

        if (request.kill && (after.isDead || after.currentHp <= 0))
        {
            member.conditions = conditionsBefore;
            restoreOrders();
            return true;
        }

        // A blow that kills cannot be healed away: the run needs a sturdier target.
        if (after.isDead || after.currentHp <= 0)
        {
            failure = "party_attack: actor " + std::to_string(request.actorIndex) + " died on attack "
                + std::to_string(attack + 1) + "; use a sturdier target";
            member.conditions = conditionsBefore;
            restoreOrders();
            return false;
        }

        // Each blow is measured against the same health; blows meant to kill are left to add up.
        if (lost > 0 && !request.kill)
        {
            pWorldRuntime->healMapActor(request.actorIndex, lost);
        }

        ++result.attacks;
        result.weaponAttacks += outcome.actionPerformed ? 1 : 0;
        recovery += outcome.attack.recoverySeconds;

        if (outcome.attacked && outcome.attack.hit)
        {
            ++result.hits;
            result.criticals += outcome.attack.criticalDamage ? 1 : 0;
            damage += outcome.attack.damage;
            applied += lost;
        }
    }

    member.conditions = conditionsBefore;
    restoreOrders();
    member.recoverySecondsRemaining = 0;
    result.averageDamage = result.hits > 0 ? damage / result.hits : 0;
    result.averageAppliedDamage = result.hits > 0 ? applied / result.hits : 0;
    result.averageRecoverySeconds = recovery / result.attacks;
    return true;
}

bool ScenarioRuntimeDriver::executeCombatLoot(
    const ScenarioCombatLootRequest &request,
    ScenarioCombatLootResult &result,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot execute combat loot without an active world runtime";
        return false;
    }

    size_t actorIndex = request.actorIndex.value_or(GameplayInvalidWorldIndex);

    if (actorIndex == GameplayInvalidWorldIndex)
    {
        if (request.targetName.empty())
        {
            failure = "combat loot requires either actor_index or target";
            return false;
        }

        for (size_t candidate = 0; candidate < pWorldRuntime->mapActorCount(); ++candidate)
        {
            GameplayActorInspectState candidateInspect = {};

            if (!pWorldRuntime->actorInspectState(candidate, 0, candidateInspect))
            {
                continue;
            }

            if (!candidateInspect.isDead && candidateInspect.displayName == request.targetName)
            {
                actorIndex = candidate;
                break;
            }
        }
    }

    if (actorIndex == GameplayInvalidWorldIndex || actorIndex >= pWorldRuntime->mapActorCount())
    {
        failure = "could not resolve combat loot actor '" + request.targetName + "'";
        return false;
    }

    result.actorIndex = actorIndex;

    GameplayActorInspectState inspectState = {};

    if (!pWorldRuntime->actorInspectState(actorIndex, 0, inspectState))
    {
        failure = "combat loot actor " + std::to_string(actorIndex) + " has no inspect state";
        return false;
    }

    if (!inspectState.isDead)
    {
        const ScenarioPose pose = currentPose();
        GameplayWorldPoint source = {};
        source.x = pose.x;
        source.y = pose.y;
        source.z = pose.z;
        IndoorWorldRuntime *pIndoorWorldRuntime = dynamic_cast<IndoorWorldRuntime *>(pWorldRuntime);
        if (pIndoorWorldRuntime != nullptr)
        {
            result.damageApplied = pIndoorWorldRuntime->applyPartyAttackMeleeDamage(
                actorIndex,
                ScenarioCombatLootDamage,
                CombatDamageType::Irresistible,
                source,
                ShieldAttackTier::Physical);
        }
        else
        {
            result.damageApplied =
                pWorldRuntime->applyPartyAttackMeleeDamage(
                    actorIndex, ScenarioCombatLootDamage, source, ShieldAttackTier::Physical);
        }

        if (!result.damageApplied)
        {
            failure = "combat loot could not apply party damage to actor " + std::to_string(actorIndex);
            return false;
        }

        if (!advanceRuntime(ScenarioCombatDeathAdvanceSeconds, failure))
        {
            return false;
        }

        pWorldRuntime = worldRuntime();

        if (pWorldRuntime == nullptr)
        {
            failure = "combat loot lost active world runtime after death advance";
            return false;
        }

        if (!pWorldRuntime->actorInspectState(actorIndex, 0, inspectState))
        {
            failure = "combat loot actor " + std::to_string(actorIndex) + " lost inspect state after death";
            return false;
        }
    }

    if (request.expectedItemId != 0 && scenarioPartyHasItem(party(), request.expectedItemId))
    {
        result.expectedItemAcquired = true;
        return true;
    }

    if (inspectState.isDead)
    {
        const GameplayWorldHit actorHit = buildScenarioActorHit(actorIndex, inspectState);
        result.corpseActivated = playerCommands().activateWorldHit(LocalPlayer, actorHit);

        if (request.expectedItemId == 0 || scenarioPartyHasItem(party(), request.expectedItemId))
        {
            result.expectedItemAcquired = request.expectedItemId != 0;
            return true;
        }
    }

    if (request.expectedItemId == 0)
    {
        return inspectState.isDead || result.corpseActivated;
    }

    for (size_t worldItemIndex = 0; worldItemIndex < ScenarioMaxWorldItemsToScan; ++worldItemIndex)
    {
        GameplayWorldItemInspectState worldItemState = {};

        if (!pWorldRuntime->worldItemInspectState(worldItemIndex, worldItemState)
            || worldItemState.isGold
            || worldItemState.item.objectDescriptionId != request.expectedItemId)
        {
            continue;
        }

        result.expectedItemExposed = true;
        return true;
    }

    failure = "combat loot did not acquire expected item " + std::to_string(request.expectedItemId)
        + " from actor " + std::to_string(actorIndex);
    return false;
}

ScenarioInteractionResult ScenarioRuntimeDriver::activateActor(size_t actorIndex, std::string &failure)
{
    ScenarioInteractionResult result = {};
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot activate actor without an active world runtime";
        return result;
    }

    if (actorIndex >= pWorldRuntime->mapActorCount())
    {
        failure = "actor index " + std::to_string(actorIndex) + " is out of range";
        return result;
    }

    GameplayActorInspectState inspectState = {};

    if (!pWorldRuntime->actorInspectState(actorIndex, 0, inspectState))
    {
        failure = "actor index " + std::to_string(actorIndex) + " has no inspect state";
        return result;
    }

    result.hit = buildScenarioActorHit(actorIndex, inspectState);
    result.picked = true;
    result.activated = playerCommands().activateWorldHit(LocalPlayer, result.hit);

    if (!result.activated)
    {
        failure = "actor activation failed for actor " + std::to_string(actorIndex);
    }

    return result;
}

ScenarioInteractionResult ScenarioRuntimeDriver::activateWorldItem(
    size_t worldItemIndex,
    std::optional<uint16_t> recordedObjectDescriptionId,
    std::optional<uint16_t> recordedSpriteId,
    std::string &failure)
{
    ScenarioInteractionResult result = {};
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot activate world item without an active world runtime";
        return result;
    }

    GameplayWorldItemInspectState worldItemState = {};

    if (!pWorldRuntime->worldItemInspectState(worldItemIndex, worldItemState))
    {
        failure = "world item index " + std::to_string(worldItemIndex) + " has no inspect state";
        return result;
    }

    result.mapFileName = currentMapFileName();
    result.hit = buildScenarioWorldItemHit(worldItemIndex, worldItemState);

    if (result.hit.worldItem)
    {
        if (recordedObjectDescriptionId)
        {
            result.hit.worldItem->objectDescriptionId = *recordedObjectDescriptionId;
        }

        if (recordedSpriteId)
        {
            result.hit.worldItem->objectSpriteId = *recordedSpriteId;
        }
    }

    result.picked = true;
    result.activated = playerCommands().activateWorldHit(LocalPlayer, result.hit);

    if (!result.activated)
    {
        failure = "world item activation failed for item " + std::to_string(worldItemIndex);
    }

    return result;
}

bool ScenarioRuntimeDriver::worldItemContainsItem(
    std::optional<size_t> worldItemIndex,
    uint32_t itemId,
    bool &containsItem,
    std::string &failure) const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    containsItem = false;

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot inspect world item without an active world runtime";
        return false;
    }

    const size_t startIndex = worldItemIndex.value_or(0);
    const size_t endIndex = worldItemIndex ? *worldItemIndex + 1 : ScenarioMaxWorldItemsToScan;

    for (size_t candidateIndex = startIndex; candidateIndex < endIndex; ++candidateIndex)
    {
        GameplayWorldItemInspectState state = {};

        if (pWorldRuntime->worldItemInspectState(candidateIndex, state)
            && !state.isGold
            && state.item.objectDescriptionId == itemId)
        {
            containsItem = true;
            return true;
        }
    }

    return true;
}

bool ScenarioRuntimeDriver::activeChestContainsItem(
    std::optional<uint32_t> chestId,
    uint32_t itemId,
    bool &containsItem,
    std::string &failure) const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    containsItem = false;

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot inspect active chest without an active world runtime";
        return false;
    }

    const GameplayChestViewState *pChestView = pWorldRuntime->activeChestView();

    if (pChestView == nullptr)
    {
        return true;
    }

    if (chestId && pChestView->chestId != *chestId)
    {
        return true;
    }

    for (const GameplayChestItemState &item : pChestView->items)
    {
        if (!item.isGold && item.item.objectDescriptionId == itemId)
        {
            containsItem = true;
            return true;
        }
    }

    for (const GameplayChestItemState &item : pChestView->hiddenItems)
    {
        if (!item.isGold && item.item.objectDescriptionId == itemId)
        {
            containsItem = true;
            return true;
        }
    }

    return true;
}

bool ScenarioRuntimeDriver::takeActiveChestItemById(
    std::optional<uint32_t> chestId,
    uint32_t itemId,
    GameplayChestItemState &item,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot take active chest item without an active world runtime";
        return false;
    }

    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    if (screenRuntime.heldInventoryItem().active)
    {
        failure = "cannot take a chest item while the cursor already holds an item";
        return false;
    }

    const GameplayChestViewState *pChestView = pWorldRuntime->activeChestView();

    if (pChestView == nullptr)
    {
        failure = "no active chest is open";
        return false;
    }

    if (chestId && pChestView->chestId != *chestId)
    {
        failure = "active chest " + std::to_string(pChestView->chestId)
            + " does not match expected chest " + std::to_string(*chestId);
        return false;
    }

    for (size_t itemIndex = 0; itemIndex < pChestView->items.size(); ++itemIndex)
    {
        const GameplayChestItemState &candidate = pChestView->items[itemIndex];
        const uint32_t candidateItemId =
            candidate.item.objectDescriptionId != 0 ? candidate.item.objectDescriptionId : candidate.itemId;

        if (candidate.isGold || candidateItemId != itemId)
        {
            continue;
        }

        if (!pWorldRuntime->takeActiveChestItem(itemIndex, item))
        {
            failure = "failed to take item " + std::to_string(itemId) + " from active chest";
            return false;
        }

        // Use the same held-item owner as real chest clicks. A Party query-only copy disappears
        // at save/load because the save serializes GameplayScreenRuntime's cursor state.
        InventoryItem heldItem = item.item;
        heldItem.objectDescriptionId = candidateItemId;
        heldItem.quantity = std::max(1u, heldItem.quantity);
        GameplayHeldItemController::setHeldInventoryItem(screenRuntime.heldInventoryItem(), heldItem);
        screenRuntime.party()->setHeldItemForQueries(heldItem);

        return true;
    }

    failure = "active chest does not contain item " + std::to_string(itemId);
    return false;
}

bool ScenarioRuntimeDriver::takeInventoryItemToCursor(
    size_t memberIndex, uint8_t gridX, uint8_t gridY, std::string &failure)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();
    InventoryItem item;
    if (pParty == nullptr || runtime.heldInventoryItem().active
        || !pParty->takeItemFromMemberInventoryCell(memberIndex, gridX, gridY, item))
    {
        failure = "could not take inventory item onto the empty cursor";
        return false;
    }
    GameplayHeldItemController::setHeldInventoryItem(runtime.heldInventoryItem(), item);
    pParty->setHeldItemForQueries(item);
    return true;
}

bool ScenarioRuntimeDriver::placeHeldItemInInventory(std::string &failure)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();
    if (pParty == nullptr || !runtime.heldInventoryItem().active)
    {
        failure = "no actual cursor item is available to place in inventory";
        return false;
    }
    if (!runtime.tryAutoPlaceHeldInventoryItemOnPartyMember(pParty->activeMemberIndex(), false))
    {
        failure = "held item does not fit the active member's inventory";
        return false;
    }
    pParty->clearHeldItemForQueries();
    return true;
}

bool ScenarioRuntimeDriver::placeHeldItemInAnyMemberInventory()
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();

    if (pParty == nullptr || !runtime.heldInventoryItem().active)
    {
        return false;
    }

    const size_t memberCount = pParty->members().size();

    for (size_t offset = 0; offset < memberCount; ++offset)
    {
        const size_t memberIndex = (pParty->activeMemberIndex() + offset) % memberCount;

        if (runtime.tryAutoPlaceHeldInventoryItemOnPartyMember(memberIndex, false))
        {
            pParty->clearHeldItemForQueries();
            return true;
        }
    }

    return false;
}

MawRules *ScenarioRuntimeDriver::mawRules()
{
    return ScenarioGameApplicationAccess::gameSession(m_application).mawRules();
}

bool ScenarioRuntimeDriver::leftClickPortraitOverActor(
    size_t memberIndex,
    size_t actorIndex,
    KeyboardAction action,
    bool doubleClick,
    bool &dialogOpened,
    bool &inventoryOpened,
    std::string &failure)
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    ReplicaActorPose actorPose = {};

    if (pWorldRuntime == nullptr || !pWorldRuntime->captureReplicaActorPose(actorIndex, actorPose))
    {
        failure = "left_click_portrait: no actor " + std::to_string(actorIndex);
        return false;
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> portrait =
        runtime.resolvePartyPortraitRect(ScenarioViewWidth, ScenarioViewHeight, memberIndex);

    if (!portrait)
    {
        failure = "left_click_portrait: no portrait for member " + std::to_string(memberIndex);
        return false;
    }

    const float portraitX = portrait->x + portrait->width * 0.5f;
    const float portraitY = portrait->y + portrait->height * 0.5f;
    const auto actorBehindPortrait = [&]()
    {
        const GameplayWorldHit hit = pWorldRuntime->pickMouseInteractionTarget(
            pWorldRuntime->buildWorldPickRequest(GameplayWorldPickRequestInput{
                .screenX = portraitX,
                .screenY = portraitY,
                .screenWidth = ScenarioViewWidth,
                .screenHeight = ScenarioViewHeight,
                .includeRay = true,
            }));
        return hit.kind == GameplayWorldHitKind::Actor && hit.actor && hit.actor->actorIndex == actorIndex;
    };

    // Close in front of the actor, looking up past it, until its body is what lies behind the portrait.
    bool placed = false;

    for (float distance = 96.0f; distance <= 448.0f && !placed; distance += 32.0f)
    {
        for (float pitch = 0.0f; pitch <= 0.8f && !placed; pitch += 0.1f)
        {
            for (float yawOffset = -0.8f; yawOffset <= 0.8f && !placed; yawOffset += 0.04f)
            {
                const float approachYaw = actorPose.yawRadians;
                ScenarioPose pose = {};
                pose.x = actorPose.x + std::cos(approachYaw) * distance;
                pose.y = actorPose.y + std::sin(approachYaw) * distance;
                pose.z = actorPose.z;
                pose.yawRadians = std::atan2(actorPose.y - pose.y, actorPose.x - pose.x) + yawOffset;
                pose.pitchRadians = pitch;

                if (!setPose(pose, failure))
                {
                    return false;
                }

                placed = actorBehindPortrait();
            }
        }
    }

    if (!placed)
    {
        failure = "left_click_portrait: found no pose with actor " + std::to_string(actorIndex)
            + " behind the portrait of member " + std::to_string(memberIndex);
        return false;
    }

    // The Classic scheme: the cursor is free over play (no mouse look), as for the player who reported it. The views
    // keep their own copy of the settings, which the gameplay reads.
    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    const GameSettings savedSettings = settings;
    const auto applySettings = [this](const GameSettings &applied)
    {
        ScenarioGameApplicationAccess::settings(m_application) = applied;
        ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(applied);
        ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(applied);
    };
    GameSettings clickSettings = savedSettings;
    clickSettings.controlScheme = ControlScheme::Classic;
    clickSettings.keyboard.setBinding(action, mouseButtonInputBinding(SDL_BUTTON_LEFT));
    applySettings(clickSettings);

    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = portraitX;
    input.pointerY = portraitY;
    GameplayButtonInputState &actionButton = input.actions[keyboardActionIndex(action)];
    const auto frame = [&](bool held, bool pressed, bool released)
    {
        // The left button and the action bound to it, as GameInputSystem reports them.
        input.leftMouseButton = {held, pressed, released};
        actionButton = {held, pressed, released};
        session.updateGameplay(input, RuntimeStepSeconds, false);
    };
    const auto click = [&]()
    {
        frame(true, true, false);
        frame(true, false, false);
        frame(true, false, false);
        frame(false, false, true);
        frame(false, false, false);
    };

    click();

    if (doubleClick)
    {
        click();
    }

    frame(false, false, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    applySettings(savedSettings);

    dialogOpened = runtime.activeEventDialog().isActive;
    inventoryOpened = runtime.characterScreenReadOnly().open
        && runtime.characterScreenReadOnly().page == GameplayUiController::CharacterPage::Inventory;
    runtime.characterScreen().open = false;
    return true;
}

void ScenarioRuntimeDriver::clickHud(float x, float y)
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = x;
    input.pointerY = y;
    input.leftMouseButton = {true, true, false};
    session.updateGameplay(input, RuntimeStepSeconds, false);
    input.leftMouseButton = {false, false, true};
    session.updateGameplay(input, RuntimeStepSeconds, false);
    session.bindCurrentGameplayInputFrame(nullptr);
}

void ScenarioRuntimeDriver::pressEscape()
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;
    input.keyboardHeld[SDL_SCANCODE_ESCAPE] = true;
    session.updateGameplay(input, RuntimeStepSeconds, false);
    input.keyboardHeld[SDL_SCANCODE_ESCAPE] = false;
    session.updateGameplay(input, RuntimeStepSeconds, false);
    session.bindCurrentGameplayInputFrame(nullptr);
}

bool ScenarioRuntimeDriver::clickPetOrder(size_t order, std::string &failure)
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayScreenRuntime &screen = session.gameplayScreenRuntime();
    const std::optional<PetHud::Rect> button =
        GameplayPetHud::orderButtonRect(screen, ScenarioViewWidth, ScenarioViewHeight, order);

    if (!button)
    {
        failure = "pet_hud_click: no pet order buttons are shown (the party has no pet)";
        return false;
    }

    // The Classic scheme: the cursor is free over play (no mouse look), so the HUD takes the click.
    GameSettings &settings = ScenarioGameApplicationAccess::settings(m_application);
    const GameSettings savedSettings = settings;
    const auto applySettings = [this](const GameSettings &applied)
    {
        ScenarioGameApplicationAccess::settings(m_application) = applied;
        ScenarioGameApplicationAccess::outdoorGameView(m_application).setSettingsSnapshot(applied);
        ScenarioGameApplicationAccess::indoorGameView(m_application).setSettingsSnapshot(applied);
    };
    GameSettings clickSettings = savedSettings;
    clickSettings.controlScheme = ControlScheme::Classic;
    applySettings(clickSettings);
    clickHud(button->centerX(), button->centerY());
    applySettings(savedSettings);
    // The application holds a pulsed action for the next frame (GameApplication); here the step holds it.
    std::optional<KeyboardAction> &pulsed = screen.interactionState().pulsedAction;

    if (pulsed != GameplayPetHud::orderAction(order))
    {
        const std::optional<GameplayHudPointerTarget> target = GameplayPetHud::targetAt(
            screen, ScenarioViewWidth, ScenarioViewHeight, button->centerX(), button->centerY());
        failure = "pet_hud_click: the click on " + GameplayPetHud::orderName(order) + " at "
            + std::to_string(int(button->centerX())) + "," + std::to_string(int(button->centerY()))
            + " gave no order (the pet HUD's target there: "
            + (target ? std::to_string(int(target->type)) + "/" + std::to_string(target->index) : "none") + ")";
        pulsed.reset();
        return false;
    }

    pulsed.reset();
    return holdGameplayAction(GameplayPetHud::orderAction(order), RuntimeStepSeconds, failure);
}

bool ScenarioRuntimeDriver::runConsoleLine(const std::string &line, std::string &output, std::string &failure)
{
    if (!ScenarioGameApplicationAccess::runConsoleLine(m_application, line, output))
    {
        failure = "console: " + line + ": " + output;
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::runStartupConsoleFile(
    const std::filesystem::path &path,
    std::string &output,
    std::string &failure)
{
    if (!ScenarioGameApplicationAccess::runStartupConsoleFile(m_application, path, output))
    {
        failure = "startup console file: " + output;
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::writeExitPose(const std::filesystem::path &path, std::string &output, std::string &failure)
{
    std::string message;

    if (!ScenarioGameApplicationAccess::writeExitPoseFile(m_application, path, message))
    {
        failure = "exit pose: " + message;
        return false;
    }

    std::ifstream file(path, std::ios::binary);
    std::ostringstream text;
    text << file.rdbuf();
    output = text.str();
    return true;
}

bool ScenarioRuntimeDriver::setRulesetBanks(const std::array<double, 5> &levels, std::string &failure)
{
    MawRules *pMawRules = ScenarioGameApplicationAccess::gameSession(m_application).mawRules();

    if (pMawRules == nullptr)
    {
        failure = "ruleset_banks needs a MAW game";
        return false;
    }

    MawGameState state = pMawRules->state();

    for (size_t continent = 0; continent < levels.size() && continent < MawGameState::ContinentCount; ++continent)
    {
        state.continentLevels[continent] = levels[continent];
    }

    pMawRules->setState(state);
    return true;
}

bool ScenarioRuntimeDriver::grantItem(
    size_t memberIndex,
    const InventoryItem &item,
    uint32_t count,
    std::optional<EquipmentSlot> equipSlot,
    std::string &failure)
{
    Party *pParty = party();

    if (pParty == nullptr || pParty->member(memberIndex) == nullptr)
    {
        failure = "grant_item needs a party member " + std::to_string(memberIndex);
        return false;
    }

    if (equipSlot)
    {
        std::optional<InventoryItem> held;

        if (!pParty->tryEquipItemOnMember(memberIndex, *equipSlot, item, std::nullopt, true, held))
        {
            failure = "grant_item: member " + std::to_string(memberIndex) + " cannot wear item "
                + std::to_string(item.objectDescriptionId);
            return false;
        }

        return true;
    }

    for (uint32_t index = 0; index < count; ++index)
    {
        if (!pParty->tryAutoPlaceItemInMemberInventory(memberIndex, item) && !pParty->tryGrantInventoryItem(item))
        {
            failure = "grant_item: no room for item " + std::to_string(item.objectDescriptionId);
            return false;
        }
    }

    return true;
}

namespace
{
// Where a scenario step finds an item a member carries: the member's open bag, else the party's pouches (rulesets
// with them keep potions, reagents and crafting materials there, for every member).
std::optional<BagItemRef> findCarriedItem(const Party &party, size_t memberIndex, uint32_t itemId)
{
    const Character *pMember = party.member(memberIndex);

    if (pMember == nullptr)
    {
        return std::nullopt;
    }

    std::vector<uint8_t> bags = {pMember->rulesetState.currentBag};

    for (const ItemPouch pouch : {ItemPouch::Alchemy, ItemPouch::Crafting, ItemPouch::Quest, ItemPouch::Loot})
    {
        if (party.hasPouch(pouch))
        {
            bags.push_back(InventoryBags::pouchBag(pouch));
        }
    }

    for (const uint8_t bag : bags)
    {
        for (const InventoryItem &item : InventoryBags::itemsInBag(party, memberIndex, bag))
        {
            if (item.objectDescriptionId == itemId)
            {
                return BagItemRef{memberIndex, bag, item.gridX, item.gridY};
            }
        }
    }

    return std::nullopt;
}

// takeInventoryItemToCursor for an item of any bag findCarriedItem names.
bool takeCarriedItemToCursor(GameplayScreenRuntime &runtime, const BagItemRef &place, std::string &failure)
{
    Party *pParty = runtime.party();
    InventoryItem item;

    if (pParty == nullptr || runtime.heldInventoryItem().active
        || !InventoryBags::takeFromBag(*pParty, place.memberIndex, place.bag, pParty->rules().items.bagCount(*pParty),
            place.gridX, place.gridY, item))
    {
        failure = "could not take inventory item onto the empty cursor";
        return false;
    }

    GameplayHeldItemController::setHeldInventoryItem(runtime.heldInventoryItem(), item);
    pParty->setHeldItemForQueries(item);
    return true;
}
}

bool ScenarioRuntimeDriver::shopSlot(size_t slot, uint32_t &itemId, int &price, std::string &failure)
{
    itemId = 0;
    price = 0;
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameDataLoader &data = ScenarioGameApplicationAccess::gameDataLoader(m_application);
    const GameplayScreenRuntime &screenRuntime = session.gameplayScreenRuntime();
    const GameplayUiController::HouseShopOverlayState &overlay = screenRuntime.houseShopOverlay();
    const HouseEntry *pHouseEntry = overlay.active ? data.getHouseTable().get(overlay.houseId) : nullptr;
    const std::optional<HouseStockMode> stockMode =
        overlay.mode == GameplayUiController::HouseShopMode::BuyStandard ? std::optional(HouseStockMode::ShopStandard)
        : overlay.mode == GameplayUiController::HouseShopMode::BuySpecial ? std::optional(HouseStockMode::ShopSpecial)
        : overlay.mode == GameplayUiController::HouseShopMode::BuySpellbooks
            ? std::optional(HouseStockMode::GuildSpellbooks)
            : std::nullopt;
    Party *pParty = party();

    if (pHouseEntry == nullptr || !stockMode || pParty == nullptr)
    {
        failure = "no stock screen is open";
        return false;
    }

    const IGameplayWorldRuntime *pWorldRuntime = screenRuntime.worldRuntime();
    const std::vector<InventoryItem> &stock = HouseServiceRuntime::ensureStock(*pParty, data.getItemTable(),
        data.getStandardItemEnchantTable(), data.getSpecialItemEnchantTable(), *pHouseEntry,
        pWorldRuntime != nullptr ? pWorldRuntime->gameMinutes() : 0.0f, *stockMode);

    if (slot >= stock.size() || stock[slot].objectDescriptionId == 0)
    {
        return true;
    }

    // One item of the slot at the reputation the stock screen charges with (GameplayOverlayInputController).
    InventoryItem item = stock[slot];
    item.quantity = 1;
    const int reputation = pWorldRuntime != nullptr
        ? effectivePartyReputation(pWorldRuntime->currentLocationReputation(), pWorldRuntime->eventRuntimeState())
        : 0;
    itemId = item.objectDescriptionId;
    price = HouseServiceRuntime::buyPrice(*pParty, data.getItemTable(), data.getStandardItemEnchantTable(),
        data.getSpecialItemEnchantTable(), *pHouseEntry, item, reputation);
    return true;
}

bool ScenarioRuntimeDriver::readLookOnlyLetter(uint32_t itemId)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();

    for (size_t memberIndex = 0; pParty != nullptr && memberIndex < pParty->members().size(); ++memberIndex)
    {
        const std::optional<BagItemRef> found = findCarriedItem(*pParty, memberIndex, itemId);

        if (!found || !InventoryBags::lookOnlyText(*pParty, found->bag))
        {
            continue;
        }

        const InventoryItem *pItem =
            InventoryBags::itemInBagAt(*pParty, memberIndex, found->bag, found->gridX, found->gridY);

        if (pItem == nullptr || !runtime.itemService().readLetterInPlace(runtime, memberIndex, *pItem))
        {
            return false;
        }

        // The click that opened it is let go, and a second one closes it.
        const bool stayed = runtime.itemService().keepScrollUntilClick(true)
            && runtime.itemService().keepScrollUntilClick(false)
            && runtime.readableScrollOverlayReadOnly().active && !runtime.readableScrollOverlayReadOnly().body.empty();
        runtime.itemService().keepScrollUntilClick(true);
        runtime.itemService().keepScrollUntilClick(false);
        return stayed && !runtime.readableScrollOverlayReadOnly().active;
    }

    return false;
}

bool ScenarioRuntimeDriver::liftCarriedItem(uint32_t itemId, std::string &refusal)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();
    refusal.clear();

    if (pParty == nullptr)
    {
        return false;
    }

    for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
    {
        if (const std::optional<BagItemRef> found = findCarriedItem(*pParty, memberIndex, itemId))
        {
            std::string failure;

            if (takeCarriedItemToCursor(runtime, *found, failure))
            {
                return true;
            }

            refusal = InventoryBags::lookOnlyText(*pParty, found->bag).value_or(std::string());
            return false;
        }
    }

    return false;
}

bool ScenarioRuntimeDriver::useInventoryItem(size_t memberIndex, uint32_t itemId, bool &used, std::string &failure)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();
    const std::optional<BagItemRef> found =
        pParty != nullptr ? findCarriedItem(*pParty, memberIndex, itemId) : std::nullopt;

    if (!found)
    {
        failure = "use_item: member " + std::to_string(memberIndex) + " carries no item " + std::to_string(itemId);
        return false;
    }

    if (!takeCarriedItemToCursor(runtime, *found, failure))
    {
        return false;
    }

    const InventoryItem before = runtime.heldInventoryItem().item;
    runtime.playerCommands().useHeldItemOnMember(LocalPlayer, runtime, memberIndex, false);
    used = !runtime.heldInventoryItem().active || !(runtime.heldInventoryItem().item == before);

    // A bottle with drinks left, or a refused item, goes back to the pack; so does an item that travels, as the
    // game's own click puts it back before the party sets off.
    if (runtime.heldInventoryItem().active && !placeHeldItemInInventory(failure))
    {
        return false;
    }

    // An item that travels (a MAW dimension map, or the dimensional portal, which is kept) takes the party along,
    // and a map is used up from the pack as the party sets off.
    const EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    if (pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove.has_value())
    {
        used = true;
        return processPendingMapMove(failure);
    }

    return true;
}

bool ScenarioRuntimeDriver::equipCarriedItem(
    size_t memberIndex,
    uint32_t itemId,
    EquipmentSlot slot,
    std::string &failure)
{
    Party *pParty = party();

    if (pParty == nullptr || pParty->member(memberIndex) == nullptr)
    {
        failure = "equip_item needs a party member " + std::to_string(memberIndex);
        return false;
    }

    std::optional<BagItemRef> found = findCarriedItem(*pParty, memberIndex, itemId);

    for (size_t carrier = 0; !found && carrier < pParty->memberCount(); ++carrier)
    {
        found = findCarriedItem(*pParty, carrier, itemId);
    }

    InventoryItem item;
    const int bagCount = pParty->rules().items.bagCount(*pParty);

    if (!found
        || !InventoryBags::takeFromBag(*pParty, found->memberIndex, found->bag, bagCount, found->gridX, found->gridY,
            item))
    {
        failure = "equip_item: no member carries item " + std::to_string(itemId);
        return false;
    }

    // What the slot held goes to the packs (autoStoreDisplacedItem), as the inventory screen's equip does.
    std::optional<InventoryItem> held;

    if (!pParty->tryEquipItemOnMember(memberIndex, slot, item, std::nullopt, true, held))
    {
        std::optional<InventoryItem> replaced;
        InventoryBags::placeInBag(
            *pParty, found->memberIndex, found->bag, bagCount, item, found->gridX, found->gridY, replaced);
        failure = "equip_item: member " + std::to_string(memberIndex) + " cannot wear item " + std::to_string(itemId);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::equipCarriedItemByPaperdoll(
    size_t memberIndex,
    uint32_t itemId,
    EquipmentSlot slot,
    bool &applied,
    std::string &status,
    std::string &failure)
{
    applied = false;
    status.clear();
    Party *pParty = party();
    const Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;

    if (pMember == nullptr || pParty->itemTable() == nullptr)
    {
        failure = "equip_item needs a party member " + std::to_string(memberIndex);
        return false;
    }

    std::optional<BagItemRef> found = findCarriedItem(*pParty, memberIndex, itemId);

    for (size_t carrier = 0; !found && carrier < pParty->memberCount(); ++carrier)
    {
        found = findCarriedItem(*pParty, carrier, itemId);
    }

    const ItemDefinition *pItemDefinition = pParty->itemTable()->get(itemId);

    if (!found || pItemDefinition == nullptr)
    {
        failure = "equip_item: no member carries item " + std::to_string(itemId);
        return false;
    }

    // As GameplayPartyOverlayInputController's drop on the paperdoll (no doll type: no doll's own restriction): a
    // hand has no slot of its own there, the doll's right half prefers the off hand.
    const bool hand = slot == EquipmentSlot::MainHand || slot == EquipmentSlot::OffHand;
    const std::optional<EquipmentSlot> explicitSlot = hand ? std::nullopt : std::optional<EquipmentSlot>(slot);
    const bool preferOffHand = slot == EquipmentSlot::OffHand;
    const std::optional<CharacterEquipPlan> plan = GameMechanics::resolveCharacterEquipPlan(
        *pMember, *pItemDefinition, pParty->itemTable(), nullptr, explicitSlot, preferOffHand);

    if (!plan)
    {
        status = GameMechanics::equipPlanRefusalReason(
            *pMember, *pItemDefinition, pParty->itemTable(), nullptr, explicitSlot, preferOffHand)
                     .value_or(Engine::tr("Can't equip that item there"));
        return true;
    }

    InventoryItem item;
    const int bagCount = pParty->rules().items.bagCount(*pParty);

    if (!InventoryBags::takeFromBag(*pParty, found->memberIndex, found->bag, bagCount, found->gridX, found->gridY,
            item))
    {
        failure = "equip_item: no member carries item " + std::to_string(itemId);
        return false;
    }

    std::optional<InventoryItem> held;

    if (!pParty->tryEquipItemOnMember(
            memberIndex, plan->targetSlot, item, plan->displacedSlot, plan->autoStoreDisplacedItem, held))
    {
        status = pParty->lastStatus();
        std::optional<InventoryItem> replaced;
        InventoryBags::placeInBag(
            *pParty, found->memberIndex, found->bag, bagCount, item, found->gridX, found->gridY, replaced);
        return true;
    }

    // A swap the plan did not store hands the old item back: the packs take it, as the cursor would drop it there.
    if (held && !pParty->member(memberIndex)->addInventoryItem(*held))
    {
        failure = "equip_item: no room for the swapped item " + std::to_string(held->objectDescriptionId);
        return false;
    }

    applied = true;
    return true;
}

bool ScenarioRuntimeDriver::fitCarriedImplant(
    size_t memberIndex,
    uint32_t itemId,
    ImplantSocket socket,
    Party::ImplantFitResult &result,
    std::string &failure)
{
    Party *pParty = party();

    if (pParty == nullptr || pParty->member(memberIndex) == nullptr)
    {
        failure = "fit_implant needs a party member " + std::to_string(memberIndex);
        return false;
    }

    std::optional<BagItemRef> found = findCarriedItem(*pParty, memberIndex, itemId);

    for (size_t carrier = 0; !found && carrier < pParty->memberCount(); ++carrier)
    {
        found = findCarriedItem(*pParty, carrier, itemId);
    }

    InventoryItem item;
    const int bagCount = pParty->rules().items.bagCount(*pParty);

    if (!found
        || !InventoryBags::takeFromBag(*pParty, found->memberIndex, found->bag, bagCount, found->gridX, found->gridY,
            item))
    {
        failure = "fit_implant: no member carries item " + std::to_string(itemId);
        return false;
    }

    std::optional<InventoryItem> replaced;
    result = pParty->fitImplant(memberIndex, socket, item, replaced);
    std::optional<InventoryItem> displaced;

    if (result != Party::ImplantFitResult::Fitted)
    {
        InventoryBags::placeInBag(
            *pParty, found->memberIndex, found->bag, bagCount, item, found->gridX, found->gridY, displaced);
    }
    else if (replaced && !pParty->tryAutoPlaceItemInMemberInventory(found->memberIndex, *replaced))
    {
        failure = "fit_implant: no room for the replaced implant";
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::rightClickPortraitWithItem(
    size_t carrierIndex,
    size_t targetIndex,
    uint32_t itemId,
    bool inventoryOpen,
    bool releaseOverPortrait,
    bool &used,
    std::string &failure)
{
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayScreenRuntime &runtime = session.gameplayScreenRuntime();
    Party *pParty = runtime.party();
    const std::optional<BagItemRef> found =
        pParty != nullptr ? findCarriedItem(*pParty, carrierIndex, itemId) : std::nullopt;

    if (!found)
    {
        failure = "right_click_portrait: member " + std::to_string(carrierIndex) + " carries no item "
            + std::to_string(itemId);
        return false;
    }

    if (!takeCarriedItemToCursor(runtime, *found, failure))
    {
        return false;
    }

    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;

    // The inventory page lays the portraits out on its own frame: open it and let one frame settle first.
    if (inventoryOpen)
    {
        GameplayUiController::CharacterScreenState &characterScreen = runtime.characterScreen();
        characterScreen = {};
        characterScreen.open = true;
        characterScreen.page = GameplayUiController::CharacterPage::Inventory;
        characterScreen.source = GameplayUiController::CharacterScreenSource::Party;
        characterScreen.sourceIndex = carrierIndex;
        session.updateGameplay(input, RuntimeStepSeconds, false);
    }

    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> portrait =
        runtime.resolvePartyPortraitRect(ScenarioViewWidth, ScenarioViewHeight, targetIndex);

    if (!portrait)
    {
        session.bindCurrentGameplayInputFrame(nullptr);
        runtime.characterScreen().open = false;
        placeHeldItemInInventory(failure);
        failure = "right_click_portrait: no portrait for member " + std::to_string(targetIndex);
        return false;
    }

    const InventoryItem before = runtime.heldInventoryItem().item;
    const float portraitX = portrait->x + portrait->width * 0.5f;
    const float portraitY = portrait->y + portrait->height * 0.5f;
    const auto runFrames =
        [&session, &input](int frames)
        {
            for (int frame = 0; frame < frames; ++frame)
            {
                session.updateGameplay(input, RuntimeStepSeconds, false);
                input.leftMouseButton.pressed = false;
                input.leftMouseButton.released = false;
                input.rightMouseButton.pressed = false;
                input.rightMouseButton.released = false;
            }
        };
    const auto itemUsed =
        [&runtime, &before]()
        {
            return !runtime.heldInventoryItem().active || !(runtime.heldInventoryItem().item == before);
        };
    bool readableAfterRelease = false;

    if (releaseOverPortrait)
    {
        // Modern controls: the press lands on the crosshair (the screen centre), the held button frees the cursor,
        // and the release over the portrait uses the item.
        input.rightMouseButton.held = true;
        input.rightMouseButton.pressed = true;
        runFrames(2);
        input.pointerX = portraitX;
        input.pointerY = portraitY;
        runFrames(2);

        if (runtime.readableScrollOverlayReadOnly().active || itemUsed())
        {
            failure = "right_click_portrait: the item was used before the button was released";
        }

        input.rightMouseButton.held = false;
        input.rightMouseButton.released = true;
        runFrames(3);
        const bool readable = runtime.readableScrollOverlayReadOnly().active;
        used = readable || itemUsed();

        // A scroll stays open until a click, which closes it without dropping the item.
        if (readable && failure.empty())
        {
            input.leftMouseButton.held = true;
            input.leftMouseButton.pressed = true;
            runFrames(2);

            if (!runtime.readableScrollOverlayReadOnly().active)
            {
                failure = "right_click_portrait: the scroll closed on the press of the closing click";
            }

            input.leftMouseButton.held = false;
            input.leftMouseButton.released = true;
            runFrames(2);
            readableAfterRelease = runtime.readableScrollOverlayReadOnly().active;

            if (!runtime.heldInventoryItem().active && failure.empty())
            {
                failure = "right_click_portrait: the click that closed the scroll dropped the item";
            }
        }
    }
    else
    {
        input.pointerX = portraitX;
        input.pointerY = portraitY;
        input.rightMouseButton.held = true;
        input.rightMouseButton.pressed = true;
        // A few frames with the button down, so an overlay that only lasts the press frame would show as closed.
        runFrames(4);
        used = runtime.readableScrollOverlayReadOnly().active || itemUsed();
        input.rightMouseButton.held = false;
        input.rightMouseButton.released = true;
        runFrames(2);
        readableAfterRelease = runtime.readableScrollOverlayReadOnly().active;
    }

    session.bindCurrentGameplayInputFrame(nullptr);
    runtime.characterScreen().open = false;

    if (readableAfterRelease && failure.empty())
    {
        failure = "right_click_portrait: the scroll text stayed open";
    }

    if (readableAfterRelease)
    {
        runtime.itemService().closeReadableScrollOverlay();
    }

    if (runtime.heldInventoryItem().active)
    {
        std::string placeFailure;

        if (!placeHeldItemInInventory(placeFailure) && failure.empty())
        {
            failure = placeFailure;
        }
    }

    return failure.empty();
}

bool ScenarioRuntimeDriver::partyCharge(
    std::optional<size_t> actorIndex,
    std::optional<std::string> &status,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    Party *pParty = party();

    if (pWorldRuntime == nullptr || pParty == nullptr)
    {
        failure = "party_charge needs an active map and party";
        return false;
    }

    status = GameplayActionController::tryPartyCharge(*pParty, *pWorldRuntime, actorIndex);
    return true;
}

bool ScenarioRuntimeDriver::castSpell(
    const ScenarioSpellCastRequest &request,
    PartySpellCastStatus &status,
    std::string &statusText,
    std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    Party *pParty = playerCommands().party(request.player);
    Character *pMember = pParty != nullptr ? pParty->member(request.memberIndex) : nullptr;
    const SpellTable &spellTable = ScenarioGameApplicationAccess::gameDataLoader(m_application).getSpellTable();

    if (pWorldRuntime == nullptr || pMember == nullptr || spellTable.findById(int(request.spellId)) == nullptr)
    {
        failure = "cast_spell needs an active map, member " + std::to_string(request.memberIndex) + " and spell "
            + std::to_string(request.spellId);
        return false;
    }

    const std::optional<std::string> school = resolveMagicSkillName(request.spellId);

    if (request.skill > 0 && school && !request.scroll)
    {
        pMember->skills[*school] = {*school, request.skill, request.mastery};
    }

    pMember->knownSpellIds.insert(request.spellId);
    pMember->spellPoints = Party::effectiveMaximumSpellPoints(*pMember);
    pMember->recoverySecondsRemaining = 0;

    if (!request.keepCooldown)
    {
        pMember->spellCooldowns.clear();
    }

    pParty->setActiveMemberIndex(request.memberIndex);

    PartySpellCastRequest castRequest;
    castRequest.casterMemberIndex = request.memberIndex;
    castRequest.spellId = request.spellId;
    castRequest.targetActorIndex = request.actorIndex;
    castRequest.targetCharacterIndex = request.targetMemberIndex;
    castRequest.quickCast = request.quickCast;

    if (request.targetPoint)
    {
        castRequest.hasTargetPoint = true;
        castRequest.targetX = (*request.targetPoint)[0];
        castRequest.targetY = (*request.targetPoint)[1];
        castRequest.targetZ = (*request.targetPoint)[2];
    }

    if (request.telekinesisChest)
    {
        GameplayWorldHit hit;
        hit.hasHit = true;
        hit.kind = GameplayWorldHitKind::Chest;
        hit.container = GameplayContainerTargetHit{};
        hit.container->sourceKind = GameplayWorldContainerSourceKind::Chest;
        hit.container->sourceIndex = *request.telekinesisChest;
        castRequest.telekinesisTarget = hit;
    }

    if (request.townPortalLabel)
    {
        GameplayScreenRuntime &runtime =
            ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
        const GameplayTownPortalDestination *pDestination = nullptr;

        if (runtime.ensureTownPortalDestinationsLoaded())
        {
            for (const GameplayTownPortalContinent &continent : runtime.townPortalContinents())
            {
                for (const GameplayTownPortalDestination &destination : continent.destinations)
                {
                    const bool unlocked =
                        destination.unlockQBitId == 0 || pParty->campaign().hasQuestBit(destination.unlockQBitId);

                    if (destination.label == *request.townPortalLabel && unlocked)
                    {
                        pDestination = &destination;
                    }
                }
            }
        }

        if (pDestination == nullptr)
        {
            status = PartySpellCastStatus::Failed;
            statusText = "Town Portal offers no " + *request.townPortalLabel;
            return true;
        }

        castRequest.utilityAction = PartySpellUtilityActionKind::TownPortalDestination;
        castRequest.hasUtilityMapMove = true;
        castRequest.utilityActionId = pDestination->id;
        castRequest.utilityMapMoveMapName = pDestination->mapName;
        castRequest.utilityMapMoveX = pDestination->x;
        castRequest.utilityMapMoveY = pDestination->y;
        castRequest.utilityMapMoveZ = pDestination->z;
        castRequest.utilityMapMoveDirectionDegrees = pDestination->directionDegrees;
        castRequest.utilityMapMoveUseMapStartPosition = pDestination->useMapStartPosition;
        castRequest.utilityStatusText = pDestination->label;
    }

    if (request.beaconSet)
    {
        castRequest.utilityAction = *request.beaconSet
            ? PartySpellUtilityActionKind::LloydsBeaconSet : PartySpellUtilityActionKind::LloydsBeaconRecall;
        castRequest.utilitySlotIndex = request.beaconSlot;

        // As the window's set: the map's file and the view's heading.
        if (*request.beaconSet)
        {
            castRequest.utilityMapMoveMapName = currentMapFileName();
            castRequest.utilityMapMoveDirectionDegrees =
                int32_t(std::lround(currentPose().yawRadians * 180.0f / 3.14159265358979323846f));
        }
    }

    if (request.scroll)
    {
        castRequest.skillLevelOverride = std::max(request.skill, 1u);
        castRequest.skillMasteryOverride = request.mastery;
        castRequest.bypassRequiredMastery = true;
        castRequest.fromScroll = true;
        castRequest.spendMana = false;
    }

    if (request.ui)
    {
        GameplayScreenRuntime &runtime =
            ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
        const bool started = runtime.tryCastSpellRequest(castRequest, spellTable.findById(int(request.spellId))->name);
        status = started ? PartySpellCastStatus::Succeeded : PartySpellCastStatus::Failed;
        statusText = runtime.statusBarEventText();
    }
    else
    {
        const PartySpellCastResult result =
            playerCommands().castSpellDirect(request.player, spellTable, castRequest, request.targetPlayer);
        status = result.status;
        statusText = result.statusText;
    }

    if (!request.keepRecovery)
    {
        pMember->recoverySecondsRemaining = 0;
    }

    return true;
}

bool ScenarioRuntimeDriver::craftItem(
    size_t memberIndex,
    uint32_t targetItemId,
    std::optional<EquipmentSlot> wornSlot,
    uint32_t materialItemId,
    bool all,
    size_t choice,
    bool &crafted,
    std::string &reason,
    std::string &failure)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    Party *pParty = runtime.party();
    const Character *pMember = pParty != nullptr ? pParty->member(memberIndex) : nullptr;

    if (pMember == nullptr)
    {
        failure = "craft needs a party member " + std::to_string(memberIndex);
        return false;
    }

    std::optional<CraftItemRef> target;

    if (wornSlot)
    {
        if (pParty->equippedItemId(memberIndex, *wornSlot) == targetItemId)
        {
            target = CraftItemRef{memberIndex, true, 0, 0, *wornSlot};
        }
    }
    else if (const std::optional<BagItemRef> carried = findCarriedItem(*pParty, memberIndex, targetItemId))
    {
        target = CraftItemRef{memberIndex, false, carried->gridX, carried->gridY, EquipmentSlot::MainHand,
            carried->bag};
    }

    const std::vector<CraftMaterialEntry> materials =
        CraftingRuntime::collectMaterials(*pParty, GameplayCraftingBenchView::rules(runtime));
    const auto material = std::find_if(materials.begin(), materials.end(),
        [materialItemId](const CraftMaterialEntry &entry)
        {
            return entry.key.itemId == materialItemId;
        });

    if (!target || material == materials.end())
    {
        failure = "craft: no item " + std::to_string(targetItemId) + " or material " + std::to_string(materialItemId);
        return false;
    }

    GameplayUiController::CraftingBenchState &bench = runtime.characterScreen().alchemyBench.crafting;
    bench.target = target;
    bench.material = material->key;
    bench.choice = choice;
    const std::optional<CraftingTables> tables = GameplayCraftingBenchView::tables(runtime);
    const CraftPlan preview = tables ? CraftingRuntime::plan(*pParty, *target, material->key, 1, false, choice,
                                           GameplayCraftingBenchView::rules(runtime), *tables)
                                     : CraftPlan{};
    reason = preview.result.reason;
    crafted = runtime.itemService().applyCraft(runtime, all);
    return true;
}

bool ScenarioRuntimeDriver::combineGems(uint32_t gemItemId, bool all, bool &combined, std::string &failure)
{
    GameplayScreenRuntime &runtime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

    if (runtime.party() == nullptr)
    {
        failure = "combine_gems needs a party";
        return false;
    }

    runtime.characterScreen().alchemyBench.crafting.material = CraftMaterialKey{gemItemId, 0, 0};
    combined = runtime.itemService().combineGems(runtime, all);
    return true;
}

bool ScenarioRuntimeDriver::triggerIndoorPressurePlate(size_t faceIndex, std::string &failure)
{
    IndoorWorldRuntime *pIndoorWorldRuntime = dynamic_cast<IndoorWorldRuntime *>(worldRuntime());

    if (pIndoorWorldRuntime == nullptr)
    {
        failure = "cannot trigger indoor pressure plate without an active indoor world runtime";
        return false;
    }

    if (!pIndoorWorldRuntime->executeFaceTriggeredEvent(faceIndex, FaceAttribute::PressurePlate, false))
    {
        failure = "failed to trigger indoor pressure plate face " + std::to_string(faceIndex);
        return false;
    }

    return true;
}

bool ScenarioRuntimeDriver::triggerIndoorEventTarget(size_t faceIndex, std::string &failure)
{
    IndoorWorldRuntime *pIndoorWorldRuntime = dynamic_cast<IndoorWorldRuntime *>(worldRuntime());

    if (pIndoorWorldRuntime == nullptr)
    {
        failure = "cannot trigger indoor event target without an active indoor world runtime";
        return false;
    }

    if (!pIndoorWorldRuntime->executeFaceTriggeredEvent(faceIndex, FaceAttribute::Clickable, false))
    {
        failure = "failed to trigger indoor event target face " + std::to_string(faceIndex);
        return false;
    }

    ScenarioGameApplicationAccess::gameSession(m_application)
        .gameplayScreenRuntime()
        .ensurePendingEventDialogPresented(true);
    return true;
}

bool ScenarioRuntimeDriver::activeCorpseContainsItem(
    std::optional<uint32_t> sourceIndex,
    uint32_t itemId,
    bool &containsItem,
    std::string &failure) const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();
    containsItem = false;

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot inspect active corpse without an active world runtime";
        return false;
    }

    const GameplayCorpseViewState *pCorpseView = pWorldRuntime->activeCorpseView();

    if (pCorpseView == nullptr)
    {
        return true;
    }

    if (sourceIndex && pCorpseView->sourceIndex != *sourceIndex)
    {
        return true;
    }

    for (const GameplayChestItemState &item : pCorpseView->items)
    {
        if (!item.isGold && item.item.objectDescriptionId == itemId)
        {
            containsItem = true;
            return true;
        }
    }

    return true;
}

GameplayWorldPickRequest ScenarioRuntimeDriver::buildCenterPickRequest()
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return {};
    }

    return pWorldRuntime->buildWorldPickRequest(GameplayWorldPickRequestInput{
        .screenX = ScenarioViewWidth * 0.5f,
        .screenY = ScenarioViewHeight * 0.5f,
        .screenWidth = ScenarioViewWidth,
        .screenHeight = ScenarioViewHeight,
        .includeRay = true,
    });
}

ScenarioInteractionResult ScenarioRuntimeDriver::pickCenterInteractionTarget(bool ignoreActors, std::string &failure)
{
    ScenarioInteractionResult result = {};
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot pick scenario interaction without an active world runtime";
        return result;
    }

    result.mapFileName = currentMapFileName();

    GameplayWorldPickRequest pickRequest = buildCenterPickRequest();
    pickRequest.ignoreActors = ignoreActors;
    result.hit = GameplayInteractionController::pickKeyboardUseTarget(*pWorldRuntime, pickRequest);
    result.picked = result.hit.hasHit;
    return result;
}

bool ScenarioRuntimeDriver::activateInteractionResult(ScenarioInteractionResult &result, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot activate scenario interaction without an active world runtime";
        return false;
    }

    GameplayScreenState::WorldInteractionInputState &interactionState =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenState().worldInteractionInputState();
    GameplayInteractionController::updateKeyboardInteraction(
        interactionState,
        GameplayInteractionController::KeyboardInteractionInput{
            .interactionPressed = false,
            .allowInteraction = true,
            .pickedHit = {},
            .hasPickedHit = false,
            .pRuntime = &ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime(),
            .pWorldRuntime = pWorldRuntime,
            .interactionMethod = GameplayInteractionMethod::Keyboard,
        });

    const GameplayInteractionController::KeyboardInteractionResult activation =
        GameplayInteractionController::updateKeyboardInteraction(
            interactionState,
            GameplayInteractionController::KeyboardInteractionInput{
                .interactionPressed = true,
                .allowInteraction = true,
                .pickedHit = result.hit,
                .hasPickedHit = result.hit.hasHit,
                .pRuntime = &ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime(),
                .pWorldRuntime = pWorldRuntime,
                .interactionMethod = GameplayInteractionMethod::Keyboard,
            });

    result.activated = activation.activated;

    if (!result.activated)
    {
        failure = result.picked
            ? "scenario keyboard interaction picked a target but activation failed: "
                + gameplayDebugTraceWorldHitSummary(result.hit)
            : "scenario keyboard interaction did not pick a target";
        return false;
    }

    if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
    {
        if (pEventRuntimeState->pendingMapMove.has_value())
        {
            std::string mapMoveFailure;
            if (!processPendingMapMove(mapMoveFailure))
            {
                result.activated = false;
                failure = mapMoveFailure;
            }
        }
    }

    if (result.activated)
    {
        GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);

        // As the game views do after a click: the items the event gave (evt.GiveItem) come to the hand.
        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
        {
            GameplayHeldItemController::applyGrantedEventItemsToHeldInventory(
                session.gameplayScreenRuntime(), *pEventRuntimeState, session.data().itemTable());
        }

        session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
    }

    return result.activated;
}

ScenarioInteractionResult ScenarioRuntimeDriver::pressKeyboardInteract(std::string &failure)
{
    ScenarioInteractionResult result = pickCenterInteractionTarget(false, failure);

    if (!failure.empty())
    {
        return result;
    }

    activateInteractionResult(result, failure);
    return result;
}

ScenarioInteractionResult ScenarioRuntimeDriver::pressKeyboardInteractWithEventTargetActorOcclusion(
    uint32_t expectedTargetKind,
    size_t expectedTargetIndex,
    size_t expectedSecondaryIndex,
    uint16_t expectedTriggeredEventId,
    std::optional<uint16_t> expectedTrigger,
    bool &usedActorlessPick,
    std::string &failure)
{
    usedActorlessPick = false;
    ScenarioInteractionResult result = pickCenterInteractionTarget(false, failure);

    if (!failure.empty())
    {
        return result;
    }

    if (result.hit.kind != GameplayWorldHitKind::Actor)
    {
        activateInteractionResult(result, failure);
        return result;
    }

    ScenarioInteractionResult actorlessResult = pickCenterInteractionTarget(true, failure);

    if (!failure.empty())
    {
        return result;
    }

    const bool actorlessMatchesExact =
        actorlessResult.hit.kind == GameplayWorldHitKind::EventTarget
        && actorlessResult.hit.eventTarget
        && static_cast<uint32_t>(actorlessResult.hit.eventTarget->targetKind) == expectedTargetKind
        && actorlessResult.hit.eventTarget->targetIndex == expectedTargetIndex
        && actorlessResult.hit.eventTarget->secondaryIndex == expectedSecondaryIndex
        && actorlessResult.hit.eventTarget->triggeredEventId == expectedTriggeredEventId
        && (!expectedTrigger || actorlessResult.hit.eventTarget->trigger == *expectedTrigger);
    const bool actorlessMatchesEquivalentEvent =
        actorlessResult.hit.kind == GameplayWorldHitKind::EventTarget
        && actorlessResult.hit.eventTarget
        && static_cast<uint32_t>(actorlessResult.hit.eventTarget->targetKind) == expectedTargetKind
        && actorlessResult.hit.eventTarget->triggeredEventId == expectedTriggeredEventId
        && (!expectedTrigger || actorlessResult.hit.eventTarget->trigger == *expectedTrigger);

    if (!actorlessMatchesExact && !actorlessMatchesEquivalentEvent)
    {
        failure = "scenario event target was blocked by an actor, but actorless pick did not hit the recorded target; "
            "actor hit: " + gameplayDebugTraceWorldHitSummary(result.hit)
            + "; actorless hit: " + gameplayDebugTraceWorldHitSummary(actorlessResult.hit);
        return result;
    }

    usedActorlessPick = true;
    activateInteractionResult(actorlessResult, failure);
    return actorlessResult;
}

std::string ScenarioRuntimeDriver::takeStatusLines()
{
    if (EventRuntimeState *pState = eventRuntimeState(); pState != nullptr && !pState->statusMessages.empty())
    {
        GameplayScreenRuntime &screenRuntime =
            ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

        for (size_t index = 0; index < pState->statusMessages.size(); ++index)
        {
            screenRuntime.setStatusBarEvent(pState->statusMessages[index], statusMessageSeconds(*pState, index),
                GameplayUiController::StatusBarEventPriority::High);
        }

        pState->statusMessages.clear();
        pState->statusMessageSeconds.clear();
    }

    std::string text;

    for (size_t index = std::min(m_statusLinesTaken, m_statusLines.size()); index < m_statusLines.size(); ++index)
    {
        text += (text.empty() ? "" : " | ") + m_statusLines[index];
    }

    m_statusLinesTaken = m_statusLines.size();
    return text;
}

bool ScenarioRuntimeDriver::executeMapEvent(uint16_t eventId, std::string &failure)
{
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot execute scenario map event without an active world runtime";
        return false;
    }

    size_t previousMessageCount = 0;

    if (!pWorldRuntime->executeMapEvent(eventId, previousMessageCount))
    {
        failure = "scenario map event " + std::to_string(eventId) + " did not execute";
        return false;
    }

    if (EventRuntimeState *pEventRuntimeState = eventRuntimeState())
    {
        if (pEventRuntimeState->pendingMapMove.has_value())
        {
            return processPendingMapMove(failure);
        }
    }

    presentGrantedEventItems();
    ScenarioGameApplicationAccess::gameSession(m_application)
        .gameplayScreenRuntime()
        .ensurePendingEventDialogPresented(true);
    return true;
}

bool ScenarioRuntimeDriver::healAtTemple(
    uint32_t houseId, size_t &healed, std::vector<std::string> &lines, std::string &failure)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    GameDataLoader &data = ScenarioGameApplicationAccess::gameDataLoader(m_application);
    const HouseEntry *pHouse = data.getHouseTable().get(houseId);
    healed = 0;

    if (pSceneRuntime == nullptr)
    {
        failure = "heal_at_temple needs an active map";
        return false;
    }

    if (pHouse == nullptr || !pHouse->templeCanHeal)
    {
        failure = "house " + std::to_string(houseId) + " is no temple that heals";
        return false;
    }

    Party &party = pSceneRuntime->party();
    const size_t activeMember = party.activeMemberIndex();
    HouseActionOption option = {};
    option.id = HouseActionId::TempleHeal;
    option.enabled = true;

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        party.setActiveMemberIndex(memberIndex);

        if (!party.activeMemberNeedsHealing())
        {
            continue;
        }

        const int goldBefore = party.gold();
        const HouseActionResult result = performHouseAction(
            option, *pHouse, party, &data.getClassSkillTable(), worldRuntime(), &data.getNpcDialogTable());
        const bool treated = party.gold() < goldBefore || !party.activeMemberNeedsHealing();
        healed += treated ? 1 : 0;
        lines.push_back("member " + std::to_string(memberIndex) + " (" + party.members()[memberIndex].name + "): "
            + (result.messages.empty() ? std::string(treated ? "healed" : "not healed") : result.messages.front()));
    }

    party.setActiveMemberIndex(activeMember);
    return true;
}

bool ScenarioRuntimeDriver::runLuaEvent(
    const std::string &source, PlayerId player, bool worldCommon, std::string &failure)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    if (m_pAssetFileSystem == nullptr || pSceneRuntime == nullptr || pEventRuntimeState == nullptr)
    {
        failure = "cannot run a scenario Lua event without an active map";
        return false;
    }

    // The scenario's code as one global event, after the event support every map script has.
    constexpr uint16_t ScenarioLuaEventId = 65535;
    const std::optional<std::string> support =
        m_pAssetFileSystem->readTextFile("scripts/common/event_support.lua");
    std::string common;

    if (worldCommon)
    {
        const MapStatsEntry *pMap =
            ScenarioGameApplicationAccess::gameDataLoader(m_application).getMapStats().findByFileName(
                pEventRuntimeState->mapFileName);

        if (pMap == nullptr || pMap->worldId.empty())
        {
            failure = "lua_event world_common: the current map has no world";
            return false;
        }

        std::string resolvedPath;
        common = readExistingTexts(*m_pAssetFileSystem,
            buildLuaWorldCommonPathCandidates(*m_pAssetFileSystem, pMap->worldId,
                worldSharedScriptPaths(*m_pAssetFileSystem, pMap->worldId)), resolvedPath).value_or("");
    }

    const std::string text = support.value_or("") + "\n\n" + common + "\n\nRegisterGlobalEvent("
        + std::to_string(ScenarioLuaEventId) + ", \"scenario\", function()\n" + source + "\nend)\n";
    std::string error;
    const std::optional<ScriptedEventProgram> program =
        ScriptedEventProgram::loadFromLuaText(text, "@scenario_lua_event", ScriptedEventScope::Global, error);

    if (!program)
    {
        failure = "scenario Lua does not load: " + error;
        return false;
    }

    GameDataLoader &data = ScenarioGameApplicationAccess::gameDataLoader(m_application);
    EventRuntime eventRuntime(&data.getHouseTable(), &data.getNpcDialogTable());

    if (player == LocalPlayer)
    {
        // A choice box waiting for its answer (a map event's) stays open across the scenario's own Lua, unless that
        // Lua asks a question of its own: running it as an event clears the event's pending outputs (lane W).
        const std::optional<EventRuntimeState::PendingInputPrompt> waitingPrompt =
            pEventRuntimeState->pendingInputPrompt;
        const std::optional<EventRuntimeState::PendingDialogueContext> waitingContext =
            pEventRuntimeState->pendingDialogueContext;

        if (!eventRuntime.executeEventById(std::nullopt, program, ScenarioLuaEventId, *pEventRuntimeState,
                &pSceneRuntime->party(), pSceneRuntime->sceneEventContext()))
        {
            failure = "scenario Lua event failed (a Lua error)";
            return false;
        }

        if (waitingPrompt && !pEventRuntimeState->pendingInputPrompt)
        {
            pEventRuntimeState->pendingInputPrompt = waitingPrompt;

            if (!pEventRuntimeState->pendingDialogueContext)
            {
                pEventRuntimeState->pendingDialogueContext = waitingContext;
            }
        }

        // As after a map event: the world takes what the event changed (hostility, relation rows, faces ...).
        if (IGameplayWorldRuntime *pWorldRuntime = worldRuntime())
        {
            pWorldRuntime->applyEventRuntimeState();
        }

        return true;
    }

    // Another player of a co-op session: the event runs for that player's party.
    if (playerCommands().party(player) == nullptr)
    {
        failure = "lua_event: player " + std::to_string(player) + " is not in the session";
        return false;
    }

    const bool executed = playerCommands().runEvent(
        player,
        [&](Party &party)
        {
            return eventRuntime.executeEventById(std::nullopt, program, ScenarioLuaEventId, *pEventRuntimeState,
                &party, pSceneRuntime->sceneEventContext());
        });

    if (!executed)
    {
        failure = "scenario Lua event failed (a Lua error)";
    }

    return executed;
}

bool ScenarioRuntimeDriver::selectDialogAction(size_t actionIndex, std::string &failure)
{
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

    if (!screenRuntime.activeEventDialog().isActive)
    {
        failure = "cannot select scenario dialog action because no dialog is active";
        return false;
    }

    if (actionIndex >= screenRuntime.activeEventDialog().actions.size())
    {
        failure = "scenario dialog action index is out of range";
        return false;
    }

    screenRuntime.eventDialogSelectionIndex() = actionIndex;

    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime != nullptr && pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        OutdoorWorldRuntime *pOutdoorWorldRuntime = ScenarioGameApplicationAccess::outdoorWorldRuntime(m_application);

        if (pOutdoorWorldRuntime != nullptr)
        {
            pOutdoorWorldRuntime->executeActiveDialogAction();
        }
    }
    else if (pSceneRuntime != nullptr && pSceneRuntime->kind() == SceneKind::Indoor)
    {
        ScenarioGameApplicationAccess::indoorGameView(m_application).executeActiveDialogAction();
    }

    const EventRuntimeState *pEventRuntimeState = eventRuntimeState();

    // Closing a transition dialog transfers its move from event state into the session queue.
    if ((pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove.has_value())
        || ScenarioGameApplicationAccess::gameSession(m_application).pendingMapMove().has_value())
    {
        if (!processPendingMapMove(failure))
        {
            return false;
        }
    }

    return true;
}

bool ScenarioRuntimeDriver::selectDialogActionById(uint32_t actionId, std::string &failure)
{
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();

    if (!screenRuntime.activeEventDialog().isActive)
    {
        failure = "cannot select scenario dialog action because no dialog is active";
        return false;
    }

    const std::vector<EventDialogAction> &actions = screenRuntime.activeEventDialog().actions;

    for (size_t actionIndex = 0; actionIndex < actions.size(); ++actionIndex)
    {
        if (actions[actionIndex].id == actionId)
        {
            return selectDialogAction(actionIndex, failure);
        }
    }

    failure = "scenario dialog action id " + std::to_string(actionId) + " is not available";
    return false;
}

bool ScenarioRuntimeDriver::answerPendingInputPrompt(
    const std::string &text,
    ScenarioInputPromptAnswerResult &result,
    std::string &failure)
{
    EventRuntimeState *pRuntimeState = eventRuntimeState();

    if (pRuntimeState == nullptr || !pRuntimeState->pendingInputPrompt)
    {
        failure = "cannot answer scenario input prompt because no input prompt is pending";
        return false;
    }

    const EventRuntimeState::PendingInputPrompt prompt = *pRuntimeState->pendingInputPrompt;
    result.prompt = activeInputPromptSnapshot();
    result.selectedContinueStep = prompt.continueStep;

    const std::string normalizedInput = normalizeScenarioPromptAnswer(text);
    for (size_t answerIndex = 0; answerIndex < prompt.answers.size(); ++answerIndex)
    {
        const std::string normalizedAnswer = normalizeScenarioPromptAnswer(prompt.answers[answerIndex]);
        if (!prompt.answers[answerIndex].empty() && normalizedAnswer == normalizedInput)
        {
            result.matched = true;
            result.matchedIndex = answerIndex;

            if (answerIndex < prompt.answerContinueSteps.size()
                && prompt.answerContinueSteps[answerIndex] != 0)
            {
                result.selectedContinueStep = prompt.answerContinueSteps[answerIndex];
            }
            else if (prompt.correctStep != 0)
            {
                result.selectedContinueStep = prompt.correctStep;
            }
            break;
        }
    }

    ScenarioGameApplicationAccess::submitPendingInputPrompt(m_application, text);

    if (EventRuntimeState *pUpdatedRuntimeState = eventRuntimeState())
    {
        if (pUpdatedRuntimeState->pendingMapMove.has_value())
        {
            std::string mapMoveFailure;
            if (!processPendingMapMove(mapMoveFailure))
            {
                failure = mapMoveFailure;
                return false;
            }
        }
    }

    ScenarioGameApplicationAccess::gameSession(m_application)
        .gameplayScreenRuntime()
        .ensurePendingEventDialogPresented(true);
    return true;
}

ScenarioInputPromptSnapshot ScenarioRuntimeDriver::activeInputPromptSnapshot() const
{
    ScenarioInputPromptSnapshot snapshot = {};
    const EventRuntimeState *pRuntimeState = eventRuntimeState();

    if (pRuntimeState == nullptr || !pRuntimeState->pendingInputPrompt)
    {
        return snapshot;
    }

    const EventRuntimeState::PendingInputPrompt &prompt = *pRuntimeState->pendingInputPrompt;
    snapshot.active = true;
    snapshot.eventId = prompt.eventId;
    snapshot.continueStep = prompt.continueStep;
    snapshot.correctStep = prompt.correctStep;
    snapshot.textId = prompt.textId;
    snapshot.text = prompt.text.value_or(std::string());
    snapshot.answerCount = prompt.answers.size();
    return snapshot;
}

bool ScenarioRuntimeDriver::closeDialog(std::string &failure)
{
    GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    // An event's window over a loot view is on top: it closes first, as Escape closes it in play.
    if (pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr)
        && !screenRuntime.activeEventDialog().isActive)
    {
        // Chests/corpses are loot overlays, not EventDialogContent. Exercise the shared Escape input path.
        std::array<bool, SDL_SCANCODE_COUNT> keyboardState = {};
        GameplayStandardUiHotkeyConfig config = {};
        config.pKeyboardState = keyboardState.data();
        screenRuntime.updatePreviousKeyboardStateSnapshot(nullptr);
        keyboardState[SDL_SCANCODE_ESCAPE] = true;
        GameplayInputController::handleStandardUiHotkeys(screenRuntime, config);
        screenRuntime.updatePreviousKeyboardStateSnapshot(keyboardState.data());
        keyboardState[SDL_SCANCODE_ESCAPE] = false;
        GameplayInputController::handleStandardUiHotkeys(screenRuntime, config);
        screenRuntime.updatePreviousKeyboardStateSnapshot(keyboardState.data());
        return true;
    }

    // The Adventurer's Inn's roster (a house that opens it, or a character viewed from it) is a character screen
    // over the world, not a dialogue: closed as its Exit button closes it. A house dialogue under it stays open.
    if (screenRuntime.isAdventurersInnCharacterSourceActive())
    {
        screenRuntime.closeCharacterScreen();
        return true;
    }

    if (!screenRuntime.activeEventDialog().isActive)
    {
        failure = "cannot close scenario dialog because no dialog is active; current "
            + activeDialogSummary();
        return false;
    }

    const std::vector<EventDialogAction> &actions = screenRuntime.activeEventDialog().actions;
    for (size_t actionIndex = 0; actionIndex < actions.size(); ++actionIndex)
    {
        if (actions[actionIndex].kind == EventDialogActionKind::MapTransitionCancel)
        {
            return selectDialogAction(actionIndex, failure);
        }
    }

    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime != nullptr && pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        OutdoorWorldRuntime *pOutdoorWorldRuntime = ScenarioGameApplicationAccess::outdoorWorldRuntime(m_application);

        if (pOutdoorWorldRuntime != nullptr)
        {
            pOutdoorWorldRuntime->handleDialogueCloseRequest();
        }
    }
    else
    {
        screenRuntime.handleDialogueCloseRequest();
    }
    // A direct scenario close must finish the UI frame, as the live application does. Otherwise a previous
    // character-selection frame can leave worldInputBlocked set and prevent the next pose from reaching the camera.
    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    session.updateGameplay(input, 0.0f, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    static_cast<void>(failure);
    return true;
}

std::optional<size_t> ScenarioRuntimeDriver::quickItemRingMember() const
{
    const GameplayOverlayInteractionState &state =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().interactionState();
    return state.quickItemRingOpen ? std::optional<size_t>(state.quickItemRingMember) : std::nullopt;
}

std::pair<std::string, size_t> ScenarioRuntimeDriver::quickItemPopup() const
{
    const GameplayOverlayInteractionState &state =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime().interactionState();
    const std::string kind = state.quickItemPopup == QuickItemPopupKind::Potions ? "potions"
        : state.quickItemPopup == QuickItemPopupKind::Scrolls                   ? "scrolls"
                                                                                : "none";
    return {kind, state.quickItemPopupMember};
}

ScenarioDialogSnapshot ScenarioRuntimeDriver::activeDialogSnapshot() const
{
    const GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    const EventDialogContent &dialog = screenRuntime.activeEventDialog();

    ScenarioDialogSnapshot snapshot = {};
    snapshot.active = dialog.isActive;
    snapshot.houseDialog = dialog.isHouseDialog;
    snapshot.adventurersInn = screenRuntime.isAdventurersInnCharacterSourceActive();
    snapshot.sourceId = dialog.sourceId;
    snapshot.title = dialog.title;
    snapshot.houseTitle = dialog.houseTitle;
    snapshot.lineCount = dialog.lines.size();
    snapshot.textHash = dialogLinesHash(dialog);

    for (const std::string &line : dialog.lines)
    {
        snapshot.text += snapshot.text.empty() ? line : "\n" + line;
    }

    snapshot.actions.reserve(dialog.actions.size());

    for (size_t index = 0; index < dialog.actions.size(); ++index)
    {
        const EventDialogAction &action = dialog.actions[index];
        ScenarioDialogActionSnapshot actionSnapshot = {};
        actionSnapshot.index = index;
        actionSnapshot.kind = scenarioDialogActionKindName(action.kind);
        actionSnapshot.id = action.id;
        actionSnapshot.secondaryId = action.secondaryId;
        actionSnapshot.enabled = action.enabled;
        actionSnapshot.textOnly = action.textOnly;
        actionSnapshot.label = action.label;
        snapshot.actions.push_back(std::move(actionSnapshot));
    }

    return snapshot;
}

std::string ScenarioRuntimeDriver::activeDialogSummary() const
{
    const GameplayScreenRuntime &screenRuntime =
        ScenarioGameApplicationAccess::gameSession(m_application).gameplayScreenRuntime();
    const EventDialogContent &dialog = screenRuntime.activeEventDialog();
    std::ostringstream stream;
    stream << "dialog active=" << (dialog.isActive ? "true" : "false")
           << " house_dialog=" << (dialog.isHouseDialog ? "true" : "false")
           << (screenRuntime.isAdventurersInnCharacterSourceActive() ? " adventurers_inn=true" : "")
           << " source_id=" << dialog.sourceId
           << " action_count=" << dialog.actions.size();

    if (!dialog.title.empty())
    {
        stream << " title=\"" << dialog.title << '"';
    }

    if (!dialog.houseTitle.empty())
    {
        stream << " house_title=\"" << dialog.houseTitle << '"';
    }

    if (!dialog.actions.empty())
    {
        stream << " actions=[";

        for (size_t index = 0; index < dialog.actions.size(); ++index)
        {
            const EventDialogAction &action = dialog.actions[index];

            if (index != 0)
            {
                stream << ", ";
            }

            stream << "{index=" << index
                   << ", kind=" << static_cast<uint32_t>(action.kind)
                   << ", id=" << action.id
                   << ", secondary_id=" << action.secondaryId
                   << ", label=\"" << action.label << "\"}";
        }

        stream << ']';
    }

    return stream.str();
}

bool ScenarioRuntimeDriver::advanceRuntime(float seconds, std::string &failure, bool presentDialogs,
    bool followMapMove)
{
    if (seconds < 0.0f)
    {
        failure = "cannot advance scenario runtime by a negative duration";
        return false;
    }

    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        failure = "cannot advance scenario runtime without an active world runtime";
        return false;
    }

    float remaining = seconds;
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    GameplayInputFrame input = {};
    input.refreshWorldHover = false;
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;

    while (remaining > 0.0f)
    {
        // follow_map_move: a move already pending (asked for before this step, or queued in the session by a closed
        // dialogue, which blocks world input until it happens) is carried out first, as the game's frame does.
        if (const EventRuntimeState *pPendingState = eventRuntimeState();
            followMapMove
            && ((pPendingState != nullptr && pPendingState->pendingMapMove.has_value())
                || session.pendingMapMove().has_value()
                || session.travelProposalPassed()))
        {
            if (!processPendingMapMove(failure))
            {
                return false;
            }

            pWorldRuntime = worldRuntime();

            if (pWorldRuntime == nullptr)
            {
                failure = "advance_runtime map transition left no active world runtime";
                return false;
            }
        }

        const float deltaSeconds = std::min(RuntimeStepSeconds, remaining);
        // A co-op session between games: this game's part of the frame, then the other game's whole frame, so the
        // two run side by side. A guest's game may load the host's map here.
        if (Engine::LoopbackTransport *pEnd = coopLoopbackEnd())
        {
            pEnd->advanceClock(deltaSeconds);
        }

        ScenarioGameApplicationAccess::updateCoopSession(m_application, deltaSeconds);

        if (m_pPeer != nullptr)
        {
            m_pPeer->advancePeerFrame(deltaSeconds);
        }

        pWorldRuntime = worldRuntime();

        if (pWorldRuntime == nullptr)
        {
            failure = "the co-op session left no active world runtime";
            return false;
        }

        session.updateGameplay(input, deltaSeconds, false);
        ScenarioGameApplicationAccess::applyTurnBasedGameTime(m_application);
        session.bindCurrentGameplayInputFrame(nullptr);
        // As the game's frame: a screen over the world stops the world of a single-player game only.
        if (!session.coopSession()
            && (session.sharedInputFrameResult().worldInputBlocked
                || session.sharedWorldInteractionBlockedThisFrame()
                || session.gameplayScreenState().pendingSpellTarget().active))
        {
            remaining -= deltaSeconds;
            continue;
        }
        pWorldRuntime->updateWorld(deltaSeconds);

        // Decorations an event moves (evt.MoveDecoration) glide as the game's frame moves them
        // (GameApplication::presentWorldFrame): a moved prop is picked and struck where it is.
        if (EventRuntimeState *pEvents = pWorldRuntime->eventRuntimeState())
        {
            advanceDecorationAims(*pEvents, deltaSeconds);
        }

        if (presentDialogs)
        {
            session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
        }

        advanceIndoorScene(deltaSeconds);

        presentGrantedEventItems();

        // An arena poses its monsters' models as the window does, so it plays as the window plays: a model's
        // missile leaves from its release socket (WorldFxSystem::actorLaunchPoint). trace_animation only adds the
        // `anim` lines.
        if (pWorldRuntime->actorAiTrace() != nullptr
            && !ScenarioGameApplicationAccess::syncActorModels(m_application, *pWorldRuntime, deltaSeconds))
        {
            failure = "actor models failed to load";
            return false;
        }

        remaining -= deltaSeconds;

        // follow_map_move: a map move an event of this step asked for (a cinematic's last event, a timer's exit)
        // happens as the game's frame does it; without it the move stays pending for the next steps to check.
        if (EventRuntimeState *pEventRuntimeState = eventRuntimeState();
            followMapMove && pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove.has_value())
        {
            if (!processPendingMapMove(failure))
            {
                return false;
            }

            pWorldRuntime = worldRuntime();

            if (pWorldRuntime == nullptr)
            {
                failure = "advance_runtime map transition left no active world runtime";
                return false;
            }
        }
    }

    return true;
}

void ScenarioRuntimeDriver::setPeer(ScenarioRuntimeDriver *pPeer)
{
    m_pPeer = pPeer;
}

CoopSession &ScenarioRuntimeDriver::coopSession()
{
    return ScenarioGameApplicationAccess::coopSession(m_application);
}

bool ScenarioRuntimeDriver::joinCoopHost(ScenarioRuntimeDriver &host, std::string &failure)
{
    if (host.worldRuntime() == nullptr || worldRuntime() == nullptr)
    {
        failure = "a co-op join needs both games in a map";
        return false;
    }

    if (!host.coopSession().hosting())
    {
        std::unique_ptr<Engine::LoopbackTransport> pHostEnd = std::make_unique<Engine::LoopbackTransport>();
        pHostEnd->setFaults(host.m_coopNetworkFaults);
        host.m_pCoopHostTransport = pHostEnd.get();
        host.coopSession().hostOn(std::move(pHostEnd));
    }

    std::unique_ptr<Engine::LoopbackTransport> pGuestEnd = std::make_unique<Engine::LoopbackTransport>();
    pGuestEnd->setFaults(m_coopNetworkFaults);
    m_pCoopGuestTransport = pGuestEnd.get();
    host.m_pCoopHostTransport->accept(*pGuestEnd);
    // The first connection of a new end is its peer 0.
    coopSession().joinOn(std::move(pGuestEnd), 0);
    return true;
}

Engine::LoopbackTransport *ScenarioRuntimeDriver::coopLoopbackEnd()
{
    CoopSession &session = coopSession();

    if (session.hosting())
    {
        return m_pCoopHostTransport;
    }

    return session.joining() || session.joined() ? m_pCoopGuestTransport : nullptr;
}

void ScenarioRuntimeDriver::setCoopNetworkFaults(const Engine::NetFaults &faults)
{
    m_coopNetworkFaults = faults;

    if (Engine::LoopbackTransport *pEnd = coopLoopbackEnd())
    {
        pEnd->setFaults(faults);
    }
}

void ScenarioRuntimeDriver::advancePeerFrame(float deltaSeconds)
{
    if (Engine::LoopbackTransport *pEnd = coopLoopbackEnd())
    {
        pEnd->advanceClock(deltaSeconds);
    }

    ScenarioGameApplicationAccess::updateCoopSession(m_application, deltaSeconds);
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return;
    }

    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);

    // What the game's frame does with a move it owes: a travel the players agreed on happens here.
    if (const EventRuntimeState *pPendingState = eventRuntimeState();
        (pPendingState != nullptr && pPendingState->pendingMapMove.has_value())
        || session.pendingMapMove().has_value()
        || session.travelProposalPassed())
    {
        std::string failure;
        processPendingMapMove(failure);
        pWorldRuntime = worldRuntime();

        if (pWorldRuntime == nullptr)
        {
            return;
        }
    }

    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;
    session.updateGameplay(input, deltaSeconds, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    pWorldRuntime->updateWorld(deltaSeconds);
    session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
    advanceIndoorScene(deltaSeconds);
    // As this game's own frame and the game's views do: what an event gave comes to the hand. Without it a guest's
    // game that ran an event of its own kept the gift waiting, and the scenario did not see it given twice.
    presentGrantedEventItems();
}

const TurnBasedCombatRuntime &ScenarioRuntimeDriver::turnBasedCombat() const
{
    return ScenarioGameApplicationAccess::gameSession(m_application).turnBasedCombatRuntime();
}

Mm9QuestMarkerState ScenarioRuntimeDriver::questMarker(uint32_t npcId, uint32_t houseId, bool &onMapDoor,
    std::vector<QuestMarkerHandIn> &handIns)
{
    const GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    Mm9QuestMarkerState marker = Mm9QuestMarkerState::None;
    onMapDoor = false;
    handIns.clear();

    // The doors' markers as drawn: a house's own door, or the doors an NPC hands in behind (its records there).
    for (const QuestMarkerDoor &door : session.questMarkerDoors())
    {
        if (houseId != 0 && door.door.houseId == houseId)
        {
            onMapDoor = true;
            marker = std::max(marker, door.state);
            handIns.insert(handIns.end(), door.handIns.begin(), door.handIns.end());
            continue;
        }

        if (houseId == 0)
        {
            for (const QuestMarkerHandIn &handIn : door.handIns)
            {
                if (handIn.npcId == npcId)
                {
                    marker = std::max(marker, handIn.state);
                    handIns.push_back(handIn);
                }
            }
        }
    }

    // An NPC placed on the map: the marker over its actor.
    const IGameplayWorldRuntime *pWorld = worldRuntime();

    if (houseId == 0 && pWorld != nullptr)
    {
        for (size_t actorIndex = 0; actorIndex < pWorld->mapActorCount(); ++actorIndex)
        {
            GameplayRuntimeActorState actor = {};

            if (pWorld->actorRuntimeState(actorIndex, actor) && actor.npcId > 0 && uint32_t(actor.npcId) == npcId)
            {
                marker = std::max(marker, session.questMarkerForActor(actorIndex));
            }
        }
    }

    return marker;
}

bool ScenarioRuntimeDriver::playTurnBasedTurns(
    int turns,
    float maxSeconds,
    float gameSpeed,
    int &completed,
    std::string &failure)
{
    completed = 0;
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    const TurnBasedCombatRuntime &turnBased = session.turnBasedCombatRuntime();
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime == nullptr || !turnBased.active())
    {
        failure = "turn_based_turns needs an active world in turn-based mode";
        return false;
    }

    GameplayInputFrame input = {};
    input.screenWidth = ScenarioViewWidth;
    input.screenHeight = ScenarioViewHeight;
    input.pointerX = ScenarioViewWidth * 0.5f;
    input.pointerY = ScenarioViewHeight * 0.5f;
    GameplayButtonInputState &pass = input.actions[keyboardActionIndex(KeyboardAction::Pass)];
    bool inMovement = turnBased.stage() == TurnBasedCombatStage::Movement;
    float elapsedSeconds = 0.0f;
    // The live game hands the gameplay and the world each frame's time times the game speed (GameApplication).
    const float frameSeconds = RuntimeStepSeconds * gameSpeed;
    session.setGameSpeed(gameSpeed);

    while (completed < turns)
    {
        if (elapsedSeconds > maxSeconds)
        {
            session.setGameSpeed(1.0f);
            failure = "turn_based_turns completed " + std::to_string(completed) + " of " + std::to_string(turns)
                + " turns in " + std::to_string(maxSeconds) + " s";
            return false;
        }

        // A fresh press of Pass on every other frame the party may pass: the key must come up between presses.
        const Party *pParty = party();
        const bool press = !pass.held && pParty != nullptr && turnBased.canPassTurn(*pParty);
        pass.released = pass.held && !press;
        pass.held = press;
        pass.pressed = press;

        session.updateGameplay(input, frameSeconds, false);
        ScenarioGameApplicationAccess::applyTurnBasedGameTime(m_application);
        session.bindCurrentGameplayInputFrame(nullptr);

        if (!session.sharedInputFrameResult().worldInputBlocked
            && !session.sharedWorldInteractionBlockedThisFrame()
            && !session.gameplayScreenState().pendingSpellTarget().active)
        {
            pWorldRuntime->updateWorld(frameSeconds);
            advanceIndoorScene(frameSeconds);
        }

        elapsedSeconds += RuntimeStepSeconds;

        if (!turnBased.active())
        {
            session.setGameSpeed(1.0f);
            failure = "turn-based mode ended during turn_based_turns";
            return false;
        }

        const bool movementNow = turnBased.stage() == TurnBasedCombatStage::Movement;
        completed += movementNow && !inMovement ? 1 : 0;
        inMovement = movementNow;
    }

    pass = {};
    session.updateGameplay(input, 0.0f, false);
    session.bindCurrentGameplayInputFrame(nullptr);
    session.setGameSpeed(1.0f);
    return true;
}

bool ScenarioRuntimeDriver::advanceGameMinutes(float minutes, std::string &failure)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr)
    {
        failure = "cannot advance scenario game time without an active map";
        return false;
    }

    // As the game's own time skips (GameplayController::advanceGameMinutes): the party's buffs and timers run too.
    pSceneRuntime->advanceGameMinutes(minutes);
    pSceneRuntime->party().advanceTimedStates(minutes * 60.0f);
    ScenarioGameApplicationAccess::gameSession(m_application).setGameMinutes(
        ScenarioGameApplicationAccess::gameSession(m_application).gameMinutes() + minutes);
    return true;
}

bool ScenarioRuntimeDriver::travelDays(float days, std::string &failure)
{
    Party *pParty = party();
    IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        failure = "cannot travel without an active map and party";
        return false;
    }

    const int wholeDays = int(days);
    const float restMinutes = (days - float(wholeDays)) * 24.0f * 60.0f;
    applyTravelDaysSideEffects(*pParty, pWorldRuntime, wholeDays, 0);
    GameSession &session = ScenarioGameApplicationAccess::gameSession(m_application);
    session.setGameMinutes(session.gameMinutes() + float(wholeDays) * 24.0f * 60.0f);
    return restMinutes <= 0.0f || advanceGameMinutes(restMinutes, failure);
}

bool ScenarioRuntimeDriver::hasActiveRuntime() const
{
    return ScenarioGameApplicationAccess::mapSceneRuntime(m_application) != nullptr;
}

const std::string &ScenarioRuntimeDriver::currentMapFileName() const
{
    const IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime != nullptr)
    {
        return pSceneRuntime->currentMapFileName();
    }

    return ScenarioGameApplicationAccess::gameSession(m_application).currentMapFileName();
}

float ScenarioRuntimeDriver::gameMinutes() const
{
    const IGameplayWorldRuntime *pWorldRuntime = worldRuntime();

    if (pWorldRuntime != nullptr)
    {
        return pWorldRuntime->gameMinutes();
    }

    return ScenarioGameApplicationAccess::gameSession(m_application).gameMinutes();
}

void ScenarioRuntimeDriver::setPartyState(const Party &party)
{
    Party runtimeParty = party;
    ScenarioGameApplicationAccess::bindPartyDependencies(m_application, runtimeParty);
    ScenarioGameApplicationAccess::gameSession(m_application).setPartyState(runtimeParty);

    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime != nullptr)
    {
        pSceneRuntime->party() = runtimeParty;
        ScenarioGameApplicationAccess::bindPartyDependencies(m_application, pSceneRuntime->party());
    }
}

void ScenarioRuntimeDriver::setEventRuntimeState(const EventRuntimeState &eventRuntimeState)
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    EventRuntimeState *pRuntimeState = pSceneRuntime != nullptr ? pSceneRuntime->eventRuntimeState() : nullptr;

    if (pRuntimeState != nullptr)
    {
        *pRuntimeState = eventRuntimeState;
    }
}

void ScenarioRuntimeDriver::setGameMinutes(float gameMinutes)
{
    if (IGameplayWorldRuntime *pWorldRuntime = worldRuntime())
    {
        pWorldRuntime->advanceGameMinutes(gameMinutes - pWorldRuntime->gameMinutes());
    }

    ScenarioGameApplicationAccess::gameSession(m_application).setGameMinutes(gameMinutes);
}

Party *ScenarioRuntimeDriver::party()
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    return pSceneRuntime != nullptr ? &pSceneRuntime->party() : nullptr;
}

const Party *ScenarioRuntimeDriver::party() const
{
    const IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    return pSceneRuntime != nullptr ? &pSceneRuntime->party() : nullptr;
}

EventRuntimeState *ScenarioRuntimeDriver::eventRuntimeState()
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    return pSceneRuntime != nullptr ? pSceneRuntime->eventRuntimeState() : nullptr;
}

const OutdoorLightingData *ScenarioRuntimeDriver::outdoorLightingData()
{
    const OutdoorWorldRuntime *pRuntime = ScenarioGameApplicationAccess::outdoorWorldRuntime(m_application);
    const OutdoorMapData *pMap = pRuntime != nullptr && hasActiveRuntime() ? pRuntime->mapData() : nullptr;
    return pMap != nullptr && pMap->lightingData ? &*pMap->lightingData : nullptr;
}

const EventRuntimeState *ScenarioRuntimeDriver::eventRuntimeState() const
{
    const IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);
    return pSceneRuntime != nullptr ? pSceneRuntime->eventRuntimeState() : nullptr;
}

Party *ScenarioRuntimeDriver::partyOfPlayer(PlayerId player)
{
    return ScenarioGameApplicationAccess::gameSession(m_application).partyOfPlayer(player);
}

std::optional<GameplayPlayerBody> ScenarioRuntimeDriver::guestPlayerBody(PlayerId player)
{
    const GameSession::GuestPlayer *pGuest =
        ScenarioGameApplicationAccess::gameSession(m_application).guestPlayer(player);
    return pGuest != nullptr ? std::optional<GameplayPlayerBody>(pGuest->body) : std::nullopt;
}

PlayerCommands &ScenarioRuntimeDriver::playerCommands()
{
    return ScenarioGameApplicationAccess::gameSession(m_application).playerCommands();
}

IGameplayWorldRuntime *ScenarioRuntimeDriver::worldRuntime()
{
    IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr)
    {
        return nullptr;
    }

    if (pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        OutdoorSceneRuntime *pOutdoorRuntime = static_cast<OutdoorSceneRuntime *>(pSceneRuntime);
        return &pOutdoorRuntime->worldRuntime();
    }

    if (pSceneRuntime->kind() == SceneKind::Indoor)
    {
        IndoorSceneRuntime *pIndoorRuntime = static_cast<IndoorSceneRuntime *>(pSceneRuntime);
        return &pIndoorRuntime->worldRuntime();
    }

    return nullptr;
}

const IGameplayWorldRuntime *ScenarioRuntimeDriver::worldRuntime() const
{
    const IMapSceneRuntime *pSceneRuntime = ScenarioGameApplicationAccess::mapSceneRuntime(m_application);

    if (pSceneRuntime == nullptr)
    {
        return nullptr;
    }

    if (pSceneRuntime->kind() == SceneKind::Outdoor)
    {
        const OutdoorSceneRuntime *pOutdoorRuntime = static_cast<const OutdoorSceneRuntime *>(pSceneRuntime);
        return &pOutdoorRuntime->worldRuntime();
    }

    if (pSceneRuntime->kind() == SceneKind::Indoor)
    {
        const IndoorSceneRuntime *pIndoorRuntime = static_cast<const IndoorSceneRuntime *>(pSceneRuntime);
        return &pIndoorRuntime->worldRuntime();
    }

    return nullptr;
}

uint32_t ScenarioRuntimeDriver::playedSoundCount(uint32_t soundId)
{
    uint32_t count = ScenarioGameApplicationAccess::playedSoundCount(m_application, soundId);

    if (const OutdoorWorldRuntime *pOutdoor = ScenarioGameApplicationAccess::outdoorWorldRuntime(m_application);
        pOutdoor != nullptr && worldRuntime() == pOutdoor)
    {
        count += uint32_t(std::count_if(pOutdoor->pendingAudioEvents().begin(), pOutdoor->pendingAudioEvents().end(),
            [soundId](const OutdoorWorldRuntime::AudioEvent &event)
            {
                return event.soundId == soundId;
            }));
    }

    if (const EventRuntimeState *pEventState = eventRuntimeState())
    {
        count += uint32_t(std::count_if(pEventState->pendingSounds.begin(), pEventState->pendingSounds.end(),
            [soundId](const EventRuntimeState::PendingSound &sound)
            {
                return sound.soundId == soundId;
            }));
    }

    return count;
}

int ScenarioRuntimeDriver::playingMusicTrack(std::string &file)
{
    GameAudioSystem &audio = ScenarioGameApplicationAccess::gameAudioSystem(m_application);

    // Scenario frames do not run the audio system: its fades (out of the last map's track, into this one's) run here,
    // three seconds of them, as the game's frames would have run them since the map was entered. A track whose stream
    // stopped is no longer the playing one after an update.
    for (int step = 0; step < 30; ++step)
    {
        audio.update(0.0f, 0.0f, 0.0f, 0.1f);
    }

    const int track = audio.isBackgroundMusicPaused() ? 0 : audio.currentBackgroundMusicTrack();
    file = track != 0 ? audio.musicTrackPath(track) : std::string();
    return track;
}

int ScenarioRuntimeDriver::musicTrack() const
{
    const IGameplayWorldRuntime *pWorld = worldRuntime();
    return pWorld != nullptr ? ScenarioGameApplicationAccess::musicTrackAt(m_application, pWorld->partyX(), pWorld->partyY())
                             : 0;
}

std::string ScenarioRuntimeDriver::musicFile() const
{
    return ScenarioGameApplicationAccess::musicTrackPath(m_application, musicTrack());
}

std::vector<std::string> ScenarioRuntimeDriver::loadingPictures()
{
    return ScenarioGameApplicationAccess::loadingPagesForMap(m_application, currentMapFileName());
}
}
