#pragma once

#include "game/app/AppMode.h"
#include "game/render/ActorModelPreview.h"
#include "game/render/FirstPersonViewModel.h"
#include "game/render/CinematicGrading.h"
#include "game/app/GameInputSystem.h"
#include "game/app/GameSettings.h"
#include "game/app/GameUpdater.h"
#include "game/app/NewGameOptions.h"
#include "game/app/GameSession.h"
#include "engine/ApplicationConfig.h"
#include "engine/EngineApplication.h"
#include "game/gameplay/ActorBehaviorCatalog.h"
#include "game/gameplay/GameplayController.h"
#include "game/data/GameDataRepository.h"
#include "game/data/GameDataLoader.h"
#include "game/audio/GameAudioSystem.h"
#include "game/audio/WorldAmbientSounds.h"
#include "game/events/EventRuntime.h"
#include "game/indoor/IndoorRenderer.h"
#include "game/indoor/IndoorGameView.h"
#include "game/outdoor/OutdoorGameView.h"
#include "game/outdoor/OutdoorPartyRuntime.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/app/ScreenManager.h"
#include "game/content/CompletionCertificates.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ModsFolderState.h"
#include "game/content/NamedMods.h"
#include "game/debug/AiArena.h"
#include "game/debug/DebugConsole.h"
#include "game/debug/GameImGuiBgfxRenderer.h"
#include "game/debug/ScreenshotCaptureService.h"
#include "game/debug/VideoCapture.h"
#include "game/debug/ScreenshotTour.h"
#include "game/debug/MenuInputTour.h"
#include "game/maps/ModSaveChange.h"
#include "game/maps/SaveGame.h"
#include "game/scene/IMapSceneRuntime.h"
#include "game/ui/screens/LoadGameScreen.h"
#include "game/ui/LoadingProgress.h"
#include "game/ui/screens/LoadingOverlayScreen.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
class HeadlessGameplayDiagnostics;
struct MawTestPartyCatalog;
class CoopSession;
struct ScenarioGameApplicationAccess;
struct GameApplicationTestAccess;

class GameApplication
{
public:
    explicit GameApplication(const Engine::ApplicationConfig &config);
    ~GameApplication();

    int run();

private:
  MenuInputTour m_menuInputTour;
  // The menu tour's clock: the frames' summed time steps (unscaled), so its waits follow a video capture's fixed step.
  uint64_t m_menuInputTourClockNanoseconds = 0;
  std::vector<uint8_t> m_menuSavePreviewBmp;
  struct DebugMapJumpStart
  {
      int32_t x = 0;
      int32_t y = 0;
      int32_t z = 0;
      int32_t directionYawUnits = 0;
  };

    struct MapStartDestination
    {
        std::string mapFileName;
        std::optional<DebugMapJumpStart> start;
    };

    struct PendingDebugMapJump
    {
        int mapId = 0;
        std::optional<DebugMapJumpStart> start;
    };

    struct GameplayTraceMovementSnapshot
    {
        std::string mapName;
        bool indoor = false;
        float partyX = 0.0f;
        float partyY = 0.0f;
        float partyZ = 0.0f;
        float yawRadians = 0.0f;
        float pitchRadians = 0.0f;
        float gameMinutes = 0.0f;
        uint64_t tickMilliseconds = 0;
        bool forwardHeld = false;
        bool runWalkModifierHeld = false;
        bool turboHeld = false;
        bool shiftHeld = false;
        bool ctrlHeld = false;
        bool altHeld = false;
        bool heldItemActive = false;
        uint32_t heldItemId = 0;
        bool outdoorRunning = false;
        bool outdoorFlying = false;
        bool outdoorWaterWalk = false;
        bool outdoorFeatherFall = false;
        bool outdoorAirborne = false;
        uint32_t outdoorSupportKind = 0;
        size_t outdoorSupportBModelIndex = 0;
        size_t outdoorSupportFaceIndex = 0;
        bool indoorGrounded = false;
        int16_t indoorSectorId = -1;
        int16_t indoorEyeSectorId = -1;
        size_t indoorSupportFaceIndex = static_cast<size_t>(-1);
    };

    struct GameplayTraceMovementCapture
    {
        bool armed = false;
        bool hasStart = false;
        bool hasStop = false;
        bool committed = false;
        bool previousForwardHeld = false;
        uint32_t sequence = 0;
        GameplayTraceMovementSnapshot start;
        GameplayTraceMovementSnapshot stop;
    };

    enum class ScreenshotTourStage
    {
        NotStarted,
        Settling,
        WaitingForCapture,
        Finished,
    };

    struct FramePerformanceDiagnostics
    {
        uint64_t frames = 0;
        uint64_t totalNanoseconds = 0;
        uint64_t pendingDebugMapJumpNanoseconds = 0;
        uint64_t debugConsoleBeginNanoseconds = 0;
        uint64_t inputNanoseconds = 0;
        uint64_t activeScreenNanoseconds = 0;
        uint64_t pendingStateNanoseconds = 0;
        uint64_t gameplayUpdateNanoseconds = 0;
        uint64_t worldUpdateNanoseconds = 0;
        uint64_t renderWorldNanoseconds = 0;
        uint64_t renderGameplayUiNanoseconds = 0;
        uint64_t audioNanoseconds = 0;
        uint64_t postWorldNanoseconds = 0;
        uint64_t debugConsoleRenderNanoseconds = 0;
        uint64_t performanceTraceLogNanoseconds = 0;
        uint64_t activeScreenFrames = 0;
        uint64_t gameplayWorldFrames = 0;

        bool hasActivity() const
        {
            return frames != 0;
        }
    };

    friend class HeadlessGameplayDiagnostics;
    friend struct ScenarioGameApplicationAccess;
    friend class CoopSession;
    friend struct GameApplicationTestAccess;

    bool loadGameData(Engine::AssetFileSystem &assetFileSystem);
    bool ensureCommonGameDataLoaded();
    // Loads the common data under this ruleset's tables when they are not the loaded ones. Tear the session down
    // first: the reload replaces the tables that runtimes and screens point into.
    bool activateRuleset(const std::string &rulesetId, std::string &error,
        AdventureScenario scenario = AdventureScenario::Original);
    // The pause menu's Rules tab: what the ruleset lets change mid-game.
    bool applyRulesetOptions(const RulesetOptions &options, std::string &error);
    bool mutatorsLocked() const;
    void updateDeferredStartupLoads();
    // The active scene's (outdoor or indoor) effects and actor models.
    WorldFxSystem &activeWorldFxSystem();
    // Builds the active map's actor model bindings on first use and poses the actor models for this frame; false
    // (application quitting) when a model the map needs fails to load.
    bool syncActorModels(IGameplayWorldRuntime &world, float deltaSeconds, float liveDeltaSeconds);
    // The prototype first-person view model over the rendered world ([debug] view_model_path); nothing without one.
    void renderFirstPersonViewModel(IGameplayWorldRuntime &world, int width, int height, float deltaSeconds);
    // The view model the active member shows: a dragon's forelegs, else the arms (the debug console's `viewmodel`).
    FirstPersonViewModel &activeViewModel();
    void updateDeferredMainMenuChildWarmup();
    void shutdownApplication();
    bool initializeSelectedMapRuntime(bool initializeView);
    bool buildSelectedMapRuntime(bool initializeView);
    // The map's <stem>.cinematics.yml, parsed (none: no file, or an invalid one, logged).
    std::optional<CinematicLibrary> loadMapCinematics(const MapAssetInfo &map) const;
    const ActorBehaviorCatalog *reloadActorBehaviorCatalog();
    bool initializeRenderer();
    bool initializeDebugConsoleRenderer();
    void shutdownDebugConsoleRenderer();
    void configureDebugConsoleStyle();
    void registerDebugConsoleCommands();
    void updateDebugConsoleDataOptions();
    void beginDebugConsoleFrame();
    void renderDebugConsoleFrame(int width, int height);
    // Draws a gamepad's pointer over everything while it drives one; true when it drew.
    bool drawGamepadPointer();
    // The indoor portal debug view (console `portals`): its per-second averages, the readout and the sector labels in
    // the ImGui pass, and the `[PortalView]` log line. Returns whether it drew anything.
    bool renderIndoorPortalDebugReadout(int width, int height);
    void applyIndoorPortalDebugSettings(const IndoorPortalDebugSettings &settings);
    bool processPendingDebugMapJump();
    // The debug console's `testparty`: a new MAW game with a test party (game/debug/MawTestParties.h).
    bool processPendingTestParty();
    bool loadMawTestPartyCatalog(MawTestPartyCatalog &catalog, std::string &error) const;
    void shutdownRenderer();
    Party &ensureSessionPartyState();
    void bindPartyDependencies(Party &party);
    std::string worldIdOfMap(const std::string &mapFileName);
    static std::string statisticsDifficulty(const RulesetSelection &ruleset);
    // The playthrough statistics' frame: the place, new members, the map entered and the real time played.
    void updatePlaythroughStatistics(float realDeltaSeconds, bool gameplayLoaded);
    void synchronizeSessionFromRuntime();
    void synchronizeActiveReputationToParty();
    bool loadCurrentSessionMap(
        bool initializeView);
    // loadCurrentSessionMap for the same game going on (a map move, the defeat's respawn): the item on the cursor
    // belongs to the party and stays on it, as in the originals; the map's views clear the UI state on the way.
    bool loadCurrentSessionMapKeepingHeldItem(
        bool initializeView);
    // loadCurrentSessionMap for a new game's first map: its load events see the cause "new_game".
    bool loadNewGameSessionMap(bool initializeView);
    // Why the party is on the map whose load events run now (EventRuntimeState::mapEnterCause): "load" from a save,
    // "new_game" at a new game's start, else "travel".
    std::string mapEnterCause() const;
    // Shows the player's choice of monster sprites on the maps of a world that has them (world.yml
    // originalMonsterSprites), and 3D monsters elsewhere.
    void applyOriginalMonsterSprites();
    bool activateWorldForMap(const MapStatsEntry &map);
    bool activateWorldForMapFileName(const std::string &mapFileName);
    bool applyCurrentSessionToRuntime(bool initializeView);
    bool processPendingMapMove();
    // Requests an autosave, written once a frame has rendered its preview; never in headless (Noop renderer) runs.
    bool requestAutosave();
    // The map's world writes its autosave on arrival (world.yml autosave: arrival) rather than on departure.
    bool worldAutosavesOnArrival(const std::string &mapFileName) const;
    bool activeViewSavePreviewCapturePending() const;
    bool processPendingCompletionCertificate();
    bool processPendingEventMovie();
    bool processPendingReturnToMainMenu();
    bool processPendingDimensionDoorOverlay();
    bool processPendingTownPortalOverlay();
    // destinationMapName: where the party goes, for the events (evt.GetHookContext().destinationMapName).
    bool executeCurrentMapOnLeaveEvents(const std::string &destinationMapName);
    // What the party's rules do as it leaves the current map (MonsterRules::leaveMap).
    void applyRulesMapLeave();
    bool processPendingPartyDefeat();
    void handleCompletedPartyDefeatScreen();
    void finishPartyDefeat();
    void handleCompletedEventMovieScreen();
    void handleCompletedWinGameScreen();
    void saveCompletionCertificateImage(
        const std::string &certificateId, const ScreenshotCaptureService::Region &region);
    bool shouldTriggerPartyDefeat() const;
    MapStartDestination resolveStartupDestination() const;
    std::optional<MapStartDestination> resolveContinentStartDestination(uint32_t continentId) const;
    std::optional<uint32_t> activeWorldContinentId() const;
    void applyMapStartDestination(const MapStartDestination &destination);
    // Where a party goes on that stood on a map of a removed mod: where a defeat in the world would leave it.
    ModSaveReturnPlace returnPlaceOfWorld(const std::string &worldId, const GameSaveData &save) const;
    // What it takes for the save to go on with the mods that are on; none when they are the save's, when only their
    // releases differ, or in a co-op session.
    std::optional<ContentModSetChange> contentModSetChange(const GameSaveData &save) const;
    std::vector<std::string> refusedContentMods() const;
    ModSaveChangeReport changeSaveContentMods(GameSaveData &save, const ContentModSetChange &change) const;
    std::string savedContentModName(const GameSaveData &save, const std::string &id) const;
    std::string resolvePartyDefeatRespawnMapFileName() const;
    MapStartDestination resolvePartyDefeatRespawnDestination() const;
    // The defeat's movie: its folder and its name without extension; an empty name plays none.
    struct PartyDefeatCutscene
    {
        std::string directory;
        std::string stem;
    };
    PartyDefeatCutscene resolvePartyDefeatCutscene() const;
    std::string resolvePartyDefeatCutsceneStem() const;
    // The content mod's rule (mod.yml `defeats`) for a defeat here; in an Arena, on the map the party came from.
    std::optional<ContentModDefeatMatch> partyDefeatModRule() const;
    bool worldPartyDeathApplies() const;
    // world.yml partyDeath `when`: no condition holds, so the defeat is lost (MM9: LoseGame, then the autosave).
    bool partyDefeatIsLost() const;
    std::string partyDefeatContinentMapFileName() const;
    void applyPartyDefeatConsequences();
    bool respawnPartyAfterDefeat(bool initializeView);
    void captureCurrentSceneState();
    void restoreSavedOutdoorWorldStateForSelectedMap();
    void updateQuickSaveInput();
    void updateDoubleSpeedInput();
    void updateGamepadRumble();
    // A co-op session's chat and pointing: the keys that open the line to type and point at the place looked at,
    // what the others said into the log, and the line being typed on the status bar.
    void updateCoopChat(int width, int height);
    bool handleCoopChatSdlEvent(const SDL_Event &event);
    float gameplaySpeed() const;
    void updateGameplayTraceSnapshotHotkeys();
    bool processPendingQuickSaveInput();
    bool quickSave();
    bool quickLoad();
    bool quickSaveToPath(
        const std::filesystem::path &path,
        const std::string &saveName = "",
        const std::vector<uint8_t> &previewBmp = {});
    bool quickLoadFromPath(const std::filesystem::path &path, bool initializeView,
        const std::string &approvedDigest = {});
    // Puts the game on the state of a save that was read: its ruleset, world, map and party. pPath names the file it
    // came from; null for a world a co-op host sent, which has no file and no playthrough here.
    bool loadSaveData(GameSaveData &loadedData, bool initializeView, const std::filesystem::path *pPath,
        const std::string &approvedDigest = {});
    // Why the content mods that are on refuse a save, or empty: other mods than it was made with
    // (contentModSaveMismatch), or a save of another ruleset under which they do not compose. The English detail is
    // for the log; pPlayerText receives the player's sentence (ModsPageText.h). Changes nothing.
    std::string contentModLoadProblem(const GameSaveData &saveData, std::string *pPlayerText = nullptr,
        bool upgrade = false, bool otherMods = false) const;
    // A mod's name for the player, by id (its id when it is not installed).
    std::string contentModName(const std::string &id) const;
    // A co-op session between games (game/coop/CoopSession.h): the frame's part of it, and what the host sends a
    // guest's game to load: a save of this game as it stands, cut down to the map being played and holding the
    // guest's character in place of the host's.
    void updateCoopSession(float realDeltaSeconds);
    // What a co-op session asks this game's player: another player's travel proposal (the map transition dialogue,
    // OK or Cancel) and, with the party down long enough, the return to where the players arrived (the Use key).
    void updateCoopPrompts(float realDeltaSeconds);
    // The other players' bodies in the world and the names above them.
    void syncCoopPlayerBodies(WorldFxSystem &worldFx, float deltaSeconds);
    // The host's world as a save with that guest's character in it. The one map everyone is on for a guest's game to
    // load when it joins or the map changes; with `wholeWorld` every map's state, for a copy the guest keeps.
    std::optional<GameSaveData> buildCoopWorldState(PlayerId guest, bool wholeWorld = false);
    // What two games must have alike to play one world, a line each: the content packages with their schemas, the
    // named mods in the order they mount, the ruleset. A co-op host compares a joining game's lines with its own
    // (coopContentDifference) before it lets it in.
    std::vector<std::string> coopContentIdentity() const;
    // Whether the map the last load built had a saved state of another layout, which was reset (a co-op guest's copy
    // of the host's map is not the host's).
    bool lastMapLoadResetState() const;
    // What saving costs in food at the party's place now (MAW from Nightmare), zero without a party.
    SaveFoodCost saveFoodCost();
    void openMainMenuScreen();
    void openMenuScreen(bool paused);
    void openPauseMenuScreen();
    void openSaveGameScreen();
    // The game menu's Multiplayer screen: hosting, joining and the session.
    void openCoopMenuScreen();
    // The main menu's Mods screen (ModsScreen).
    void openModsScreen();
    // Whether the mods folder changed since this start (enabled list, installed versions, the files of a mod that is
    // on): the main menu then asks for a restart before a game starts.
    bool modsChangedSinceStart() const;
    // The player's sentence when a mod that is on at this start has other files now (an update, a rollback, an edit),
    // so that no game is started or loaded with files the start did not mount; empty when none changed.
    std::string changedModsRefusal() const;
    // Quits, and starts the game again where it can (gameCanRestartItself).
    void restartForMods();
    void resumeMenuGameplay();
    bool applyMenuSettings(const GameSettings &settings, bool persist, std::string &error);
    bool m_lastMapLayoutReset = false;
    std::filesystem::path m_pendingUpgradeSave;
    void openLoadGameScreen(bool returnToGameplayMenu = false, const std::string &source = "main_menu");
    void openNewGameScreen(const std::string &source = "main_menu");
    bool processPendingArcomageGame();
    void handleCompletedArcomageScreen();
    bool initializeStartupSession(bool initializeView);
    std::string resolveStartupMapFile() const;
    bool startNewSession(std::optional<uint32_t> rosterId, bool initializeView = true);
    bool startNewSessionFromCharacterCreation(const std::vector<Character> &characters, bool initializeView = true);
    bool startNewSessionFromCharacterCreation(
        const std::vector<Character> &characters,
        const NewGameOptions &options,
        bool initializeView);
    bool loadSessionFromPath(const std::filesystem::path &path, const std::string &approvedDigest = {});
    // mapFileName: the map being loaded, for its continent's loading pages; empty when not known yet.
    void beginLoadingOverlay(
        LoadingOverlayScreen::Presentation presentation = LoadingOverlayScreen::Presentation::Fullscreen,
        const std::string &mapFileName = {});
    // The destination's loading pages, and in animations the layers of the pages that animate their own progress.
    std::vector<std::string> loadingPagesForMap(const std::string &mapFileName, bool includeFallbackPages,
        std::unordered_map<std::string, std::vector<WorldLoadingLayer>> &animations);
    void drawLoadingOverlay();
    // A loading stage ended (LoadingProgress.h): draws a frame of the overlay.
    void reachLoadingProgress(float fraction);
    uint32_t renderLoadingOverlayFrame();
    void prepareGameplayRendering();
    // Called often by the work of a load: draws the overlay's next frame when it is due.
    void pumpLoadingOverlayAnimation();
    void completeLoadingOverlay();
    void cancelLoadingOverlay();
    // keepLootView: a move inside the map leaves an open chest or corpse open, and an event's message window too.
    void closeTransientGameplayUiForMapMove(bool keepLootView);
    std::filesystem::path settingsFilePath() const;
    bool saveSettings(const GameSettings &settings, std::string &error) const;
    void loadOrCreateSettings();
    void applyCurrentSettingsToActiveRuntime();
    // Whether the party stands in MM9's formation: the world turns it on (world.yml formations) or the player does
    // everywhere (GameSettings::formationsEverywhere).
    bool formationsActive() const;
    void applyStartupDebugSettingsToActiveRuntime();
    void requestApplicationQuit() const;
    void reportQuickSaveStatus(const std::string &status);
    // Writes the next rendered frame to screenshots/<local date and time>.png.
    void requestScreenshotFile();
    void handleSdlEvent(const SDL_Event &event);
    bool handlePendingInputPromptSdlEvent(const SDL_Event &event);
    bool pendingInputPromptActive() const;
    bool applicationTextInputActive() const;
    void clearPendingInputPromptUi(bool clearStatusBar);
    void updatePendingInputPrompt();
    void finishPendingInputPrompt(bool accepted);
    void presentPendingInputPromptDialogResult(size_t previousMessageCount);
    std::vector<std::string> resolvePendingInputAnswers(
        const EventRuntimeState::PendingInputPrompt &prompt) const;
    void renderFrame(int width, int height, float mouseWheelDelta, float deltaSeconds);
    // How a frame shows a co-op session's world that this game is not playing in front.
    enum class HiddenWorldFrame
    {
        // Drawn behind a screen that leaves it visible (the game menu): the indoor map's own simulation runs when it
        // is drawn, as in any drawn frame.
        DrawnBehindScreen,
        // Not drawn, behind a screen that covers it (a card game).
        CoveredByScreen,
        // Nothing is presented at all: the window has no drawable.
        NotPresented,
    };
    // A co-op session's world for one frame this game does not play in front: the gameplay update with nothing held,
    // the map's update and, where the frame does not draw it, the indoor map's own simulation. Nothing in a
    // single-player game, and nothing under a screen that holds the session's world (IScreen::holdsCoopWorld).
    void advanceWorldBehindScreens(int width, int height, float deltaSeconds, HiddenWorldFrame frame);
    // The frame of a window without a drawable (EngineApplication::setUndrawnFrameCallback), and of the console's
    // `render undrawn on`.
    void advanceUndrawnFrame(float deltaSeconds);
    // A downed player's return ("A downed player" in the co-op design): after GameSession::DownedReturnSeconds its
    // party stands up where the players arrived on the map and pays the defeat's price alone. False with the reason
    // when it may not.
    bool returnDownedPlayer(PlayerId player, std::string &message);
    // A host's game, for testing: every player is put beside `around` (the host when LocalPlayer), or only `only`
    // is. False with the reason when there is no such player or map.
    bool coopSyncPlayers(PlayerId around, std::optional<PlayerId> only, std::string &message);
    bool coopTestCommandsAllowed() const;
    // Which member of the party stands for this player in the other players' games (GameSettings::coopAvatarMember,
    // 0 the first): kept in the settings, and a host this game has joined is told.
    void setCoopAvatarMember(size_t member);
    // What a frame shows of the world besides its geometry: effects, decoration and actor poses, music, actor sounds
    // and models, ambient sounds. worldDeltaSeconds is 0 for a held world. False when a needed resource failed to
    // load, which ends the frame.
    bool presentWorldFrame(IGameplayWorldRuntime &worldRuntime, float worldDeltaSeconds, float frameDeltaSeconds);
    void updateScreenshotCaptureFrame();
    bool applyScreenshotTourShotPose(const ScreenshotTourShot &shot);
    // Sets up an AI arena on the current map (game/debug/AiArena.h): its map must be loaded. logPath: where the trace
    // log goes (empty: none).
    bool applyAiArena(const AiArena &arena, const std::filesystem::path &logPath, std::string &error);
    bool loadAndApplyAiArena(const std::filesystem::path &arenaPath, std::string &message);
    // The launch directive debug.startup_console_file: its commands run once the first map has loaded.
    bool runStartupConsoleFile(const std::filesystem::path &path, std::string &message);
    // The launch directive debug.exit_pose_path: where the party stands, written when the game closes.
    bool writeExitPoseFile(const std::filesystem::path &path, std::string &message);
    void runTourConsoleLine(const std::string &line, std::string_view logPrefix);
    bool advanceDebugGameMinutes(float minutes);
    bool setDebugClockMinute(int targetMinute);
    void advanceScreenshotTourAfterCapture(size_t shotIndex, bool success);
    bool logFramePerformanceDiagnostics(uint32_t currentTick);
    void logFrameHitchDiagnostics(const FramePerformanceDiagnostics &diagnostics) const;

    Engine::ApplicationConfig m_config;
    Engine::EngineApplication m_engineApplication;
    CinematicGrading m_cinematicGrading;
    ActorModelPreview m_actorModelPreview;
    ActorModelPreview m_actorTalkPortrait{ActorPortraitKind::Talk};
    FirstPersonViewModel m_firstPersonViewModel;
    // A dragon member's clawed forelegs (docs/solo_action/DRAGON.md), and whether they were the last shown (none:
    // nothing shown yet).
    FirstPersonViewModel m_dragonViewModel;
    std::optional<bool> m_dragonViewModelShown;
    // The arms were left out of the last frame for a cinematic: they start afresh when it ends.
    bool m_viewModelHeldBack = false;
    GameDataLoader m_gameDataLoader;
    GameDataRepository m_gameDataRepository;
    WorldManifest m_activeWorldManifest;
    // The mods folder as read at the start and the named mods that are on (the `mods` console command).
    NamedModCatalog m_namedModCatalog;
    // The mods folder as this start read it, which the Mods screen and the main menu compare the folder with.
    ModsFolderState m_modsAtStart;
    // Publications of mods that an ended process left half done, as this start finished or undid them
    // (recoverContentModPublications); the Mods screen tells them once.
    std::vector<ContentModRecovery> m_modRecoveries;
    // Restart now was asked: the game starts itself again when it has shut down.
    bool m_restartRequested = false;
    // The player's sentence for the last load the content mods refused (the main menu's Continue shows it).
    std::string m_lastLoadRefusal;
    std::string m_playthroughStatisticsMap;
    uint64_t m_playthroughStatisticsRoster = 0;
    uint64_t m_lastPlayerInputTicks = 0;
    ActorBehaviorCatalog m_actorBehaviorCatalog;
    GameAudioSystem m_gameAudioSystem;
    WorldAmbientSoundRuntime m_worldAmbientSounds;
    GameSession m_gameSession;
    std::unique_ptr<CoopSession> m_pCoopSession;
    // Counts the maps loaded, so that a co-op host knows when its guests need another map's state.
    uint32_t m_mapLoadSerial = 0;
    // The travel proposal this game's player was last asked about, and when the downed player was last told of the
    // return.
    // The travel vote's window as it was last drawn (what it said, in one number), and the trip it is about.
    uint64_t m_coopVoteKey = 0;
    EventRuntimeState::PendingMapMove m_coopVoteMove;
    float m_coopReturnHintSeconds = 0.0f;
    // How long this game's own party has been down in a co-op session, for the prompt's countdown.
    float m_coopDownSeconds = 0.0f;
    // This machine's address on its network as the Multiplayer screen shows it, asked of the system every few
    // seconds and not on every frame the screen is drawn.
    uint32_t m_coopLocalAddressHost = 0;
    uint32_t m_coopLocalAddressAtMs = 0;
    bool m_coopLocalAddressKnown = false;
    // The body each other player is drawn with, found once per player and looks (CoopBodies.h: a search of the
    // model table by class, race and sex).
    struct CoopBodyChoice
    {
        PlayerId player = LocalPlayer;
        uint32_t raceId = 0;
        uint32_t sexId = 0;
        std::string className;
        std::string descriptor;
    };
    std::vector<CoopBodyChoice> m_coopBodyChoices;
    // A party's hit points at its last `coop mark` (the console's test command), for `coop check <p> hp_lost`.
    std::vector<std::pair<PlayerId, long long>> m_coopHealthMarks;
    // The title menu's Multiplayer was chosen: its screen opens when the game it continues or starts is running.
    bool m_openCoopMenuInGame = false;
    // The gameplay tables and scripts of this installation as one number (coopContentIdentity), worked out once.
    mutable std::optional<uint64_t> m_coopGameplayDigest;
    // The line the player is typing to the others; none while not typing.
    std::optional<std::string> m_coopChatEntry;
    // The session's count of lines said, as of the last one put into the log.
    uint32_t m_coopChatShownSerial = 0;
    // Whether this session's first line of chat has opened the log panel yet.
    bool m_coopChatOpenedPanel = false;
    float m_coopRestHintSeconds = 0.0f;
    GameInputSystem m_gameInputSystem;
    // The gameplay HUD's screen when the last frame's input was read: a window that opened from play since then is
    // given the click guard (GameInputSystem::guardClicksAfterWindowOpened).
    GameplayHudScreenState m_previousHudScreenStateForInput = GameplayHudScreenState::Gameplay;
    SpriteAtlasCache m_spriteAtlasCache;
    NativeSpriteTextureCache m_nativeSpriteCache;
    IndoorRenderer m_indoorRenderer;
    IndoorGameView m_indoorGameView;
    OutdoorGameView m_outdoorGameView;
    ScreenManager m_screenManager;
    GameSettings m_settings = GameSettings::createDefault();
    GameplayController m_gameplayController;
    std::unique_ptr<OutdoorPartyRuntime> m_pOutdoorPartyRuntime;
    std::unique_ptr<OutdoorWorldRuntime> m_pOutdoorWorldRuntime;
    std::unique_ptr<IMapSceneRuntime> m_pMapSceneRuntime;
    Engine::AssetFileSystem *m_pAssetFileSystem;
    // Console `render` profiling switches: decoration-model foliage, and a frozen world (no actor/time updates) so a
    // view stays identical while layers are measured. Without the HUD, gameplay draws only the world (clean captures).
    bool m_renderFoliage = true;
    bool m_renderHud = true;
    bool m_renderInstancing = true;
    bool m_renderFreezeWorld = false;
    // The console's `render undrawn`: frames are taken as a window without a drawable takes them.
    bool m_renderUndrawnFrames = false;
    // The portal debug view's timings averaged over the last second, and the running sums of the current one.
    struct PortalDebugAverages
    {
        uint32_t frames = 0;
        std::array<uint64_t, 8> cpuNanoseconds = {};
        // GPU microseconds per bgfx view id, with the view names.
        std::vector<std::pair<std::string, uint64_t>> gpuViews;
        uint64_t gpuFrameMicroseconds = 0;
        uint64_t drawCalls = 0;
        uint64_t triangles = 0;
    };
    PortalDebugAverages m_portalDebugShown;
    PortalDebugAverages m_portalDebugSums;
    std::vector<uint64_t> m_portalDebugGpuSums;
    std::vector<std::string> m_portalDebugGpuNames;
    uint64_t m_portalDebugWindowStartTicks = 0;
    // Fast mode, which the Fast Mode key turns on and off: the game runs at the settings' fast mode speed.
    bool m_fastMode = false;
    bool m_advanceTimeLatch = false;
    bool m_traceSnapshotStartLatch = false;
    bool m_traceSnapshotEndLatch = false;
    bool m_traceMarkerLatch = false;
    uint32_t m_traceMarkerSequence = 0;
    bool m_traceSessionHeaderLogged = false;
    GameplayTraceMovementCapture m_traceMovementCapture = {};
    bool m_pendingQuickSave = false;
    // Party::feltDamageTotal last frame, for the pad's rumble; -1 while there is no party to watch.
    int64_t m_rumbleLastFelt = -1;
    bool m_pendingQuickLoad = false;
    // When quick load last stopped to warn what loading costs now (MAW's pending Beyond Madness death); a second
    // press soon after loads.
    std::optional<uint64_t> m_quickLoadWarnedTicks;
    bool m_pendingAdvanceTime = false;
    bool m_bootSeededDwiOnNextRendererInit = false;
    bool m_commonGameDataLoaded = false;
    bool m_commonGameDataLoadFailed = false;
    bool m_deferredCommonGameDataLoadPending = false;
    uint32_t m_mainMenuRenderedFrameCount = 0;
    uint8_t m_deferredMainMenuChildWarmupStage = 0;
    std::unique_ptr<LoadingOverlayScreen> m_pLoadingOverlayScreen;
    // Monsters' own sounds (MonsterModifierSet::sounds): the loops while they move and the one-shot when they notice the
    // party, by actor id, for the world runtime they belong to.
    void syncActorSounds(IGameplayWorldRuntime &world);
    const IGameplayWorldRuntime *m_pActorSoundWorld = nullptr;
    std::unordered_map<uint32_t, uint64_t> m_actorLoopSounds;
    std::unordered_map<uint32_t, bool> m_actorAwareStates;
    // The map's ambience bed and music areas (world.yml ambience, musicAreas) and the track playing for its area.
    void startMapAmbienceAndMusic(const std::string &mapFileName, int mapMusicTrack);
    void updateMusicArea(float partyX, float partyY);
    // The track the map plays for the party at (x, y): its area's (musicAreas) or the map's own (assert music_track).
    int musicTrackAt(float partyX, float partyY) const;
    // How the map's track plays: the world's world.yml music, with the map_music setting's choice of repeating.
    MusicPlayback mapMusicPlayback() const;
    const std::vector<WorldManifest::MusicArea> *m_mapMusicAreas = nullptr;
    int m_mapMusicTrack = 0;
    int m_areaMusicTrack = 0;
    std::string m_loadingOverlayBackgroundTextureName;
    LoadingOverlayScreen::Presentation m_loadingOverlayPresentation = LoadingOverlayScreen::Presentation::Fullscreen;
    bool m_loadingOverlayActive = false;
    bool m_loadingOverlayReadyToDismiss = false;
    // True while the warm render's own views are being filled: no frame may be submitted then.
    bool m_loadingOverlayPumpHeld = false;
    LoadingProgress m_loadingProgress;
    // How long this session's last load took, the next one's expectation.
    double m_expectedLoadSeconds = 3.0;
    uint64_t m_loadingOverlayLastFrameNanoseconds = 0;
    uint64_t m_loadingOverlayNextAnimationFrameTick = 0;
    bool m_mainMenuChildScreensPrepared = false;
    // The Settings section the menu last showed; kept for the session only.
    std::string m_settingsMenuSection = "gameplay";
    // Null where the game does not update itself (development runs).
    std::unique_ptr<GameUpdater> m_pUpdater;
    int m_lastFrameWidth = 640;
    int m_lastFrameHeight = 480;
    std::optional<std::string> m_pendingPartyDefeatRespawnMapFileName;
    std::optional<DebugMapJumpStart> m_pendingPartyDefeatRespawnStart;
    // A lost defeat (world.yml partyDeath `otherwise`): its movie, then the autosave.
    bool m_pendingPartyDefeatReloadAutosave = false;
    std::vector<CompletionCertificateDefinition> m_completionCertificates;
    bool m_completionCertificatesLoaded = false;
    // Certificates earned at once (a world and the grand one), shown one after another.
    std::vector<std::string> m_pendingCompletionCertificateIds;
    std::string m_pendingInputText;
    std::string m_pendingInputStatusText;
    bool m_pendingInputTextActive = false;
    // A finger was lifted while the answer line was open: a tap brings back an on-screen keyboard that was put away.
    bool m_pendingInputTapped = false;
    bool m_skipGameplayUpdateUntilPromptSubmitKeysReleased = false;
    bool m_loadingSavedGameRuntime = false;
    bool m_loadingNewGameMap = false;
    // The status notice of a map whose saved state was reset when it was entered (judgeSavedMapStateOnEntry),
    // shown once its view is up: building the view clears the status bar.
    std::string m_mapStateResetNotice;
    bool m_lastMapLoadResetState = false;
    FramePerformanceDiagnostics m_framePerformanceDiagnostics;
    GameplayUiRuntime::HudDrawListStats m_loggedHudDrawListStats;
    uint32_t m_lastFramePerformanceLogTick = 0;
    DebugConsole m_debugConsole;
    GameImGuiBgfxRenderer m_debugConsoleRenderer;
    bool m_debugConsoleRendererInitialized = false;
    bool m_debugConsoleFrameBegun = false;
    // drawGamepadPointer hid the system cursor.
    bool m_gamepadCursorHidden = false;
    bool m_debugConsoleCommandsRegistered = false;
    std::optional<PendingDebugMapJump> m_pendingDebugMapJump;
    // The arguments of a `testparty` that starts a new game, run at the start of the next frame.
    std::optional<std::vector<std::string>> m_pendingTestParty;
    // A map move held for a few frames while the leaving map's autosave captures its preview.
    std::optional<EventRuntimeState::PendingMapMove> m_mapMoveAwaitingAutosave;
    std::vector<EffectHandle> m_debugEffectHandles;
    std::vector<Engine::ModelInstanceHandle> m_debugModelHandles;
    ScreenshotCaptureService m_screenshotCaptureService;
    VideoCapture m_videoCapture;
    std::optional<ScreenshotTour> m_screenshotTour;
    ScreenshotTourStage m_screenshotTourStage = ScreenshotTourStage::NotStarted;
    size_t m_screenshotTourShotIndex = 0;
    uint64_t m_screenshotTourSettleStartTicks = 0;
    bool m_screenshotTourLoadFailed = false;
    bool m_debugLaunchEffectSpawned = false;
    bool m_debugLaunchEffectStatsLogged = false;
    bool m_debugLaunchModelSpawned = false;
    bool m_debugLaunchActorsSpawned = false;
    bool m_debugLaunchAiArenaApplied = false;
    bool m_debugLaunchStartupConsoleRun = false;
    // The AI arena in play (console `arena`, debug.ai_arena_path, scenario ai_arena) and its decision trace, which the
    // active world runtime is bound to.
    std::optional<AiArena> m_aiArena;
    std::vector<size_t> m_aiArenaActorIndices;
    ActorAiTrace m_aiArenaTrace;
    // Delayed captures requested so far (debug.screenshot_path, screenshot_burst_count).
    uint32_t m_screenshotScheduledCaptures = 0;
    bool m_screenshotGameplayStartTicksValid = false;
    uint64_t m_screenshotGameplayStartTicks = 0;
};
}
