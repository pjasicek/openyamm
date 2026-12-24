#pragma once

#include "game/app/GameSettings.h"
#include "game/render/CombatActorHealthBarPolicy.h"
#include "game/tables/ChestTable.h"
#include "game/events/EventDialogContent.h"
#include "game/coop/CoopBodies.h"
#include "game/gameplay/CombatLog.h"
#include "game/gameplay/GameplayDialogUiFlow.h"
#include "game/ui/GameplayCombatLogPanel.h"
#include "game/ui/GameplayMapEntrances.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/GameplayTouchControl.h"
#include "game/gameplay/QuestHandInMarkers.h"
#include "game/gameplay/VoiceLineQueue.h"
#include "game/ui/GameplayOverlayAdapters.h"
#include "game/ui/GameplayOverlayTypes.h"
#include "game/tables/HouseTable.h"
#include "game/tables/NpcDialogTable.h"
#include "game/party/Party.h"
#include "game/ui/GameplayUiController.h"
#include "game/ui/GameplayUiRuntime.h"
#include "game/ui/UiLayoutManager.h"
#include "game/ui/PetHudLayout.h"

#include <bgfx/bgfx.h>

#include <array>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
class GameDataRepository;
class GameSession;
class PlayerCommands;
class PlaythroughStatistics;
class GameAudioSystem;
class GameplayFxService;
class TurnBasedCombatRuntime;
struct GameplayInputFrame;
class GameplayItemService;
class GameplaySpellService;
class AwardTable;
class ItemTable;
class MergedComplexItemPictureTable;
class MonsterProjectileTable;
class MapStats;
class QuestJournalTable;
struct QuestJournal;
class MonsterTable;
class Mm9HirelingTable;
class Mm9TransportRouteTable;
class MergedPotionSettingTable;
class PotionMixingTable;
class PotionNoteTable;
class MergedReagentSettingTable;
class MergedNpcProfessionTable;
class StandardItemEnchantTable;
class SpecialItemEnchantTable;
struct HouseEntry;
struct ItemDefinition;

class GameplayScreenRuntime
{
public:
    using HudLayoutElement = UiLayoutManager::LayoutElement;
    using ResolvedHudLayoutElement = GameplayResolvedHudLayoutElement;
    using HudTextureHandle = GameplayHudTextureHandle;
    using HudFontHandle = GameplayHudFontHandle;
    using DialogueCloseCallback = std::function<void()>;
    using DialogContextBuilder =
        std::function<GameplayDialogController::Context(EventRuntimeState &eventRuntimeState)>;
    using ActiveDialogContextBuilder = DialogContextBuilder;
    using ActiveDialogActionCallback = std::function<void(const GameplayDialogController::Result &result)>;
    using PendingEventDialogPresenter = std::function<void(size_t previousMessageCount, bool allowNpcFallbackContent)>;
    using PendingEventDialogOpenedCallback =
        std::function<void(const GameplayDialogController::PresentPendingDialogResult &result)>;
    struct PreparedSaveGameRequest
    {
        std::filesystem::path path;
        std::string saveName;
    };
    struct SharedUiBootstrapConfig
    {
        const Engine::AssetFileSystem *pAssetFileSystem = nullptr;
        size_t portraitMemberCount = 0;
        bool initializeHouseVideoPlayer = false;
        // Keeps the loading screen moving.
        std::function<void()> loadingPump;
    };
    struct SharedUiBootstrapResult
    {
        bool layoutsLoaded = false;
        bool portraitRuntimeLoaded = false;
        bool houseVideoPlayerInitialized = false;
    };
    using SaveGameExecutor = std::function<bool(const PreparedSaveGameRequest &request)>;

    explicit GameplayScreenRuntime(GameSession &session);
    ~GameplayScreenRuntime();

    void bindAudioSystem(GameAudioSystem *pAudioSystem);
    void bindSettings(GameSettings *pSettings);
    void bindSceneAdapter(IGameplayOverlaySceneAdapter *pSceneAdapter);
    void clearSceneAdapter(IGameplayOverlaySceneAdapter *pSceneAdapter);
    void clearTransientBindings();

    IGameplayWorldRuntime *worldRuntime() const;
    Party *party() const;
    const Party *partyReadOnly() const;
    bool mobileFlightControlsAvailable() const;
    std::vector<GameplayTouchControl> mobileTouchControls(int width, int height) const;
    // A window over play that holds the world and takes the pointer (a scroll being read, the loot summary, the
    // formation builder, the solo bar's slot selector, the menu ring). The one list: shared input stops the world
    // under it, and on a touch screen it takes every touch.
    bool modalOverlayOpen() const;
    const char *mobileInspectLayoutId() const;
    bool mobileInspectControlAvailable() const;
    bool contextActionButtonVisible() const;
    bool passTurnBasedTurn();
    // Android turn-based Pass strip: the context action slot, or directly above a visible context action.
    std::optional<ResolvedHudLayoutElement> resolvePassTurnButton(int width, int height) const;
    float partyX() const;
    float partyY() const;
    float partyFootZ() const;
    GameAudioSystem *audioSystem() const;
    const ItemTable *itemTable() const;
    // The active ruleset's player's guide address, empty for none.
    const std::string &rulesetGuideUrl() const;
    // The augmented solo run (RulesetOptions::soloRun, chosen at new game). It changes no rule.
    bool soloRun() const;
    // One hero played in first person: a solo run or MAW's Lone hero (Party::loneHero). The solo HUD, the arms, the
    // bow swap and the other first-person controls go by it.
    bool firstPersonHero() const;
    // Whether the solo HUD replaces the party frame: a first-person hero, or the [debug] solo_hud preview on any game.
    bool soloHud() const;
    // Whether the party basebar carries the pet orders' compartment (PetHudLayout.h): while the party has a pet, off a
    // solo HUD; and the style chosen in Settings, Interface, Pet orders.
    bool petCompartmentShown() const;
    PetHud::BarStyle petBarStyle() const;
    // Whether the first-person arms and what they hold are drawn: with the solo HUD, and never while a cinematic
    // draws the frame from its own camera (an ambient one keeps the party's view and the arms).
    bool firstPersonArmsShown() const;
    // The talents' gate: a solo run under MAW (docs/solo_action/TALENTS.md).
    bool soloTalents() const;
    const StandardItemEnchantTable *standardItemEnchantTable() const;
    const SpecialItemEnchantTable *specialItemEnchantTable() const;
    const ClassSkillTable *classSkillTable() const;
    // The session's tables (the class view builds a race card from several).
    const GameDataRepository &gameData() const;
    const CharacterDollTable *characterDollTable() const;
    const CharacterInspectTable *characterInspectTable() const;
    const RosterTable *rosterTable() const;
    const ReadableScrollTable *readableScrollTable() const;
    const PotionMixingTable *potionMixingTable() const;
    const PotionNoteTable *potionNoteTable() const;
    const MergedPotionSettingTable *mergedPotionSettingTable() const;
    const MergedReagentSettingTable *mergedReagentSettingTable() const;
    const MergedNpcProfessionTable *mergedNpcProfessionTable() const;
    const MergedComplexItemPictureTable *mergedComplexItemPictureTable() const;
    const SpellTable *spellTable() const;
    const HouseTable *houseTable() const;
    const Mm9TransportRouteTable *mm9TransportRouteTable() const;
    const MapStats &mapStats() const;
    const ChestTable *chestTable() const;
    const NpcDialogTable *npcDialogTable() const;
    const MonsterTable *monsterTable() const;
    const MonsterProjectileTable *monsterProjectileTable() const;
    // The MM9 world's hirelings (empty elsewhere).
    const Mm9HirelingTable *mm9HirelingTable() const;

    GameplayUiController::CharacterScreenState &characterScreen() const;
    GameplayUiController::HeldInventoryItemState &heldInventoryItem() const;
    GameplayUiController::ItemInspectOverlayState &itemInspectOverlay() const;
    GameplayUiController::CharacterInspectOverlayState &characterInspectOverlay() const;
    GameplayUiController::BuffInspectOverlayState &buffInspectOverlay() const;
    GameplayUiController::CharacterDetailOverlayState &characterDetailOverlay() const;
    GameplayUiController::ActorInspectOverlayState &actorInspectOverlay() const;
    GameplayUiController::SpellInspectOverlayState &spellInspectOverlay() const;
    GameplayUiController::ReadableScrollOverlayState &readableScrollOverlay() const;
    GameplayUiController::LootSummaryOverlayState &lootSummaryOverlay() const;
    GameplayUiController::SpellbookState &spellbook() const;
    GameplayUiController::UtilitySpellOverlayState &utilitySpellOverlay() const;
    GameplayUiController::InventoryNestedOverlayState &inventoryNestedOverlay() const;
    GameplayUiController::HouseShopOverlayState &houseShopOverlay() const;
    GameplayUiController::TransportScheduleState &transportSchedule() const;
    GameplayUiController::HouseShopVisitState &houseShopVisit() const;
    GameplayUiController::HouseBankState &houseBankState() const;
    GameplayUiController::JournalScreenState &journalScreenState() const;
    GameplayUiController::RestScreenState &restScreenState() const;
    GameplayUiController::MenuScreenState &menuScreenState() const;
    GameplayUiController::ControlsScreenState &controlsScreenState() const;
    GameplayUiController::KeyboardScreenState &keyboardScreenState() const;
    GameplayUiController::VideoOptionsScreenState &videoOptionsScreenState() const;
    GameplayUiController::SaveGameScreenState &saveGameScreenState() const;
    GameplayUiController::LoadGameScreenState &loadGameScreenState() const;
    GameplayUiController::QuickReferenceScreenState &quickReferenceScreenState() const;
    const GameplayUiController::CharacterScreenState &characterScreenReadOnly() const;
    const GameplayUiController::ItemInspectOverlayState &itemInspectOverlayReadOnly() const;
    const GameplayUiController::CharacterInspectOverlayState &characterInspectOverlayReadOnly() const;
    const GameplayUiController::BuffInspectOverlayState &buffInspectOverlayReadOnly() const;
    const GameplayUiController::CharacterDetailOverlayState &characterDetailOverlayReadOnly() const;
    const GameplayUiController::ActorInspectOverlayState &actorInspectOverlayReadOnly() const;
    const GameplayUiController::SpellInspectOverlayState &spellInspectOverlayReadOnly() const;
    const GameplayUiController::ReadableScrollOverlayState &readableScrollOverlayReadOnly() const;
    const GameplayUiController::LootSummaryOverlayState &lootSummaryOverlayReadOnly() const;
    const GameplayUiController::SpellbookState &spellbookReadOnly() const;
    const GameplayUiController::UtilitySpellOverlayState &utilitySpellOverlayReadOnly() const;
    const GameplayUiController::JournalScreenState &journalScreenStateReadOnly() const;
    const GameplayUiController::QuickReferenceScreenState &quickReferenceScreenStateReadOnly() const;
    const AwardTable *awardTable() const;
    bool isAutonoteUnlocked(uint32_t autonoteId) const;
    const JournalQuestTable *journalQuestTable() const;
    const JournalHistoryTable *journalHistoryTable() const;
    uint32_t activeHistoryContinentId() const;
    // The map's display name, or its file name when the map has no stats entry.
    std::string mapDisplayName(const std::string &mapFileName) const;
    const JournalAutonoteTable *journalAutonoteTable() const;
    const std::string &currentMapFileName() const;
    float gameplayCameraYawRadians() const;
    const std::vector<uint8_t> *journalMapFullyRevealedCells() const;
    const std::vector<uint8_t> *journalMapPartiallyRevealedCells() const;
    EventDialogContent &activeEventDialog() const;
    bool pendingSpellTargetActive() const;
    PartySpellCastTargetKind pendingSpellTargetKind() const;
    std::string &statusBarEventText() const;
    float &statusBarEventRemainingSeconds() const;
    const std::string &statusBarHoverText() const;
    void updateStatusBarEvent(float deltaSeconds) const;
    void setStatusBarHoverText(const std::string &text) const;
    void clearStatusBarHoverText() const;
    // The world's hover text, which the world clears again without touching an overlay's.
    void setWorldStatusBarHoverText(const std::string &text) const;
    void clearWorldStatusBarHoverText() const;
    // The hovered ground item's name above the pointer (cleared with the hover text); an empty text clears it.
    void setWorldItemHoverLabel(const std::string &text, uint32_t colorAbgr, float screenX, float screenY) const;
    const GameplayUiController::StatusBarState &statusBarState() const;
    GameplayContextActionState &contextActionState() const;
    const GameplayContextActionState &contextActionStateReadOnly() const;
    void clearContextActionState() const;
    size_t &eventDialogSelectionIndex() const;
    GameplayOverlayInteractionState &interactionState() const;
    const GameplayInputFrame *currentGameplayInputFrame() const;

    bool trySelectPartyMember(size_t memberIndex, bool requireGameplayReady);
    size_t selectedCharacterScreenSourceIndex() const;
    bool autoWalkActive() const;
    const Character *selectedCharacterScreenCharacter() const;
    bool isAdventurersInnCharacterSourceActive() const;
    bool isAdventurersInnScreenActive() const;
    bool isReadOnlyAdventurersInnCharacterViewActive() const;
    bool activeMemberKnowsSpell(uint32_t spellId) const;
    bool activeMemberHasSpellbookSchool(GameplayUiController::SpellbookSchool school) const;
    // Turns the open spellbook to the school's page and remembers it as the active member's page.
    void setSpellbookSchool(GameplayUiController::SpellbookSchool school);
    void setStatusBarEvent(
        const std::string &text,
        float durationSeconds = 2.0f,
        GameplayUiController::StatusBarEventPriority priority =
            GameplayUiController::StatusBarEventPriority::Normal);
    void openRestOverlay(bool enforceWorldRestrictions = true);
    void beginRestAction(GameplayUiController::RestMode mode, float minutes, bool consumeFood, bool innRest);
    void startRestAction(GameplayUiController::RestMode mode, float minutes);
    void startInnRest(uint32_t houseId);
    void openSpellbookOverlay();
    void openChestTransferInventoryOverlay();
    void toggleCharacterInventoryScreen();
    void closeCharacterScreen();
    uint32_t closeActiveEventDialog();
    // keepEventDialog: a move inside the map keeps an event's message window (and the messages it has yet to show);
    // a dialogue whose choice asked for the move (a house exit, a boat to the same map) is still closed.
    void closeActiveDialogForMapMove(bool keepEventDialog = false);
    void handleDialogueCloseRequest();
    void closeRestOverlay();
    void completeRestAction(bool closeRestScreenAfterCompletion);
    // A script's rest alarm (evt.SetRestAlarm) within the next `minutes` of game time: the minutes up to it.
    std::optional<float> minutesToRestAlarm(float minutes) const;
    // Ends the rest or wait at the alarm: no healing, the rest screen closes.
    void interruptRestAction();
    void openMenuOverlay();
    void closeMenuOverlay();
    void openControlsOverlay();
    void closeControlsOverlay();
    void openKeyboardOverlay();
    void closeKeyboardOverlayToControls();
    void closeKeyboardOverlayToMenu();
    void openVideoOptionsOverlay();
    void closeVideoOptionsOverlay();
    void openSaveGameOverlay();
    void refreshSaveGameOverlaySlots();
    void closeSaveGameOverlay();
    void requestOpenNewGameScreen();
    void requestOpenLoadGameScreen();
    void openJournalOverlay();
    void closeJournalOverlay();
    void openQuickReferenceOverlay(
        GameplayUiController::QuickReferencePage page = GameplayUiController::QuickReferencePage::Party);
    void closeQuickReferenceOverlay();
    // The playthrough statistics the Statistics page shows (GameSession owns them).
    const PlaythroughStatistics &playthroughStatistics() const;
    void closeHouseShopOverlay();
    void closeTransportSchedule();
    void markHouseShopTransactionPerformed(uint32_t houseId);
    void openFollowerNpcDialogue(size_t followerSlotIndex);
    void openFollowerNpcDialogueByIndex(size_t followerIndex);
    // The MM9 hireling's own RUDE dialogue at its root (its -15 service and dismissal behind the hire key).
    void openHirelingDialogue(uint32_t rudeId);
    void presentActiveEventDialog();
    void ensurePendingEventDialogPresented(bool allowNpcFallbackContent = true);
    bool hasPendingEventDialog() const;
    void ensurePendingEventDialogPresented(
        bool allowNpcFallbackContent,
        const DialogContextBuilder &contextBuilder,
        const PendingEventDialogOpenedCallback &onOpened = {});
    void presentPendingEventDialog(
        size_t previousMessageCount,
        bool allowNpcFallbackContent,
        const DialogContextBuilder &contextBuilder = {},
        const PendingEventDialogOpenedCallback &onOpened = {});
    void closeActiveDialogActionResult(
        const GameplayDialogController::Result &result,
        const DialogueCloseCallback &closeActiveDialog = {});
    void presentPendingDialogActionResult(
        const GameplayDialogController::Result &result,
        const PendingEventDialogPresenter &presentPendingEventDialogCallback = {});
    void executeActiveDialogAction();
    void executeActiveDialogAction(
        const ActiveDialogContextBuilder &contextBuilder,
        const ActiveDialogActionCallback &beforeCloseContinuation = {},
        const DialogueCloseCallback &closeActiveDialog = {},
        const ActiveDialogActionCallback &afterCloseContinuation = {},
        const PendingEventDialogPresenter &presentPendingEventDialogCallback = {});
    // Executes an action offered by a popup over the active dialogue (a trip chosen in a stable's schedule) the way
    // a clicked topic is executed.
    void executeDialogAction(const EventDialogAction &action);
    // Answers the prompt this game shows for another player's travel proposal (GameSession::travelPromptSerial) and
    // closes it.
    // `choiceCode`: a GameSession::TravelChoice (the session's header is not this one's to include).
    void answerTravelPrompt(uint8_t choiceCode);
    // Why the party cannot rest where it stands (the rest screen's reasons); none when it can.
    std::optional<std::string> restRestrictionStatus() const;
    // The host's game: the rest every player agreed to. Each player's place and food are checked first; then the
    // host's rest screen runs it, and every player's character is rested when it ends.
    void startAgreedRest(bool heal, float minutes);
    // With other players in the game: asks them and closes the rest screen. False when the party plays alone.
    bool proposeRestToOthers(bool heal, float minutes);
    void refreshHouseBankInputDialog();
    void confirmHouseBankInput();
    // Back from the bank's question for an amount to the bank's own choices (also a co-op guest's game, when the
    // host has handled the amount it sent).
    void returnToHouseBankMainDialogShared();
    void closeInventoryNestedOverlay();
    void closeSpellbookOverlay(const std::string &statusText = "");
    void openUtilitySpellOverlay(
        GameplayUiController::UtilitySpellOverlayMode mode,
        uint32_t spellId,
        size_t casterMemberIndex,
        bool lloydRecallMode = false);
    void closeUtilitySpellOverlayAfterSpellResolution(uint32_t spellId);
    // A message in the open dialog of the house (an Arcomage match's result in its tavern).
    void showHouseServiceMessage(uint32_t houseId, const std::string &message);
    bool tryAutoPlaceHeldInventoryItemOnPartyMember(size_t memberIndex, bool showFailureStatus);
    // The held item into the active member's pack, else the next member's with room (as a pickup goes).
    bool tryStowHeldInventoryItemInParty();
    GameplayItemService &itemService() const;
    // The session's entry for what the player does to the world (attack, cast, activate, use a held item).
    PlayerCommands &playerCommands() const;
    GameplayFxService &fxService() const;
    GameplaySpellService &spellService() const;
    TurnBasedCombatRuntime &turnBasedCombatRuntime() const;
    bool toggleTurnBasedMode();
    void resetDialogueOverlayInteractionState();
    void resetSpellbookOverlayInteractionState();
    void resetCharacterOverlayInteractionState();
    void syncPartyConditionPortraits();
    void updatePartyPortraitAnimations(float deltaSeconds);
    uint32_t animationTicks() const;
    void triggerPortraitEventFxWithoutSpeech(size_t memberIndex, PortraitFxEventKind eventKind);
    void triggerPortraitFaceAnimation(size_t memberIndex, FaceAnimationId animationId);
    void triggerPortraitFaceAnimationForAllLivingMembers(FaceAnimationId animationId);
    bool canPlaySpeechReaction(size_t memberIndex, SpeechId speechId, uint32_t nowTicks);
    void playSpeechReaction(size_t memberIndex, SpeechId speechId, bool triggerFaceAnimation);
    bool isMemberSpeechPlaying(size_t memberIndex, SpeechId speechId) const;
    void playCantRestHereReaction();
    void queueDelayedSpeechReaction(size_t memberIndex, SpeechId speechId, float delaySeconds);
    void updateDelayedSpeechReactions(float deltaSeconds);
    void playHouseSound(uint32_t soundId);
    void playCommonUiSound(SoundId soundId);
    void stopAllAudioPlayback();
    void consumePendingPartyAudioRequests();
    void consumePendingEventRuntimeAudioRequests();
    // The voice lines events queued (evt.PlayVoiceLine): starts each in turn, its clip on the voice volume and its
    // subtitle on the status bar; none starts while hold (a cinematic over the view) or a dialog is open.
    void updateVoiceLines(float deltaSeconds, bool hold);
    bool tryCastSpellFromMember(
        size_t casterMemberIndex,
        uint32_t spellId,
        const std::string &spellName);
    bool tryCastSpellRequest(
        const PartySpellCastRequest &request,
        const std::string &spellName);
    void triggerSpellFailureFeedback(size_t casterMemberIndex, const std::string &statusText);
    // The critical hit sound (the critical_hit_sound setting) of a weapon's or non-spell missile's critical, at most
    // once per hit: criticals within 0.15 s of the last one sounded stay silent.
    void playCriticalHitSound();
    void resetUtilitySpellOverlayInteractionState();
    void resetInventoryNestedOverlayInteractionState();
    void resetLootOverlayInteractionState();
    GameSettings &mutableSettings() const;
    const std::array<uint8_t, SDL_SCANCODE_COUNT> &previousKeyboardState() const;
    void updatePreviousKeyboardStateSnapshot(const bool *pKeyboardState);
    void commitSettingsChange();
    std::optional<PreparedSaveGameRequest> prepareSelectedSaveGameRequest() const;
    bool trySaveToSelectedGameSlot(const SaveGameExecutor &executor);
    bool trySaveToSelectedGameSlot();
    int restFoodRequired() const;
    CombatActorHealthBarRuntime &enemyHealthBars() const;
    void updateEnemyHealthBars(float seconds, std::span<const GameplayCombatFeedbackEvent> events) const;
    const GameSettings &settingsSnapshot() const;
    bool itemRarityGlowShown() const;
    // Whether the combat log's button and panel show and the log records: the combat_log setting On, or Auto in a
    // ruleset other than Standard in a world that shows it (world.yml combatLog; MM9 does not).
    bool combatLogShown() const;
    // Whether the log's button and docked panel are there: while the log is shown, and in a co-op session, where
    // the panel is the players' chat (alone, when the log itself is not shown: GameplayCombatLogPanel).
    bool combatLogPanelShown() const;
    // Whether the map progress bar may show: always in a ruleset other than Standard (MAW's rewards hang on it), in
    // Standard while the map_progress_bar setting is on.
    bool mapProgressBarShown() const;
    GameplayUiRuntime &gameplayUiRuntime() const;
    SharedUiBootstrapResult initializeSharedUiRuntime(const SharedUiBootstrapConfig &config);
    void bindAssetFileSystem(const Engine::AssetFileSystem *pAssetFileSystem);
    void clearUiControllerRuntimeState();
    bool ensureGameplayLayoutsLoaded();
    void preloadReferencedAssets();
    bool ensurePortraitRuntimeLoaded();
    void resetPortraitFxStates(size_t memberCount);
    // Opens the follower panel on a map load when the party has followers and the player left it open.
    void resetOverlayInteractionState(bool hasFollowers = false);
    // The panel button and key: the choice is remembered in the settings.
    void toggleFollowerPanel();
    bool initializeHouseVideoPlayer();
    void shutdownHouseVideoPlayer();
    void stopHouseVideoPlayback();
    bool playHouseVideo(const std::string &videoStem);
    bool playHouseVideo(const std::string &videoStem, const std::string &videoDirectory);
    void updateHouseVideoPlayback(float deltaSeconds);
    void updateHouseDialoguePresentation(float deltaSeconds);
    void resetHouseEntryAudio();
    bool isControlsRenderButtonPressed(GameplayControlsRenderButton button) const;
    bool isVideoOptionsRenderButtonPressed(GameplayVideoOptionsRenderButton button) const;
    void clearHudLayoutRuntimeHeightOverrides();
    void setHudLayoutRuntimeWidthOverride(const std::string &layoutId, float width);
    void setHudLayoutRuntimeHeightOverride(const std::string &layoutId, float height);

    const HouseEntry *findHouseEntry(uint32_t houseId) const;
    const HudLayoutElement *findHudLayoutElement(const std::string &layoutId) const;

    template <size_t Size>
    const HudLayoutElement *findHudLayoutElement(const char (&layoutId)[Size]) const
    {
        return gameplayUiRuntime().findHudLayoutElement(layoutId);
    }

    int defaultHudLayoutZIndexForScreen(const std::string &screen) const;
    GameplayHudScreenState currentHudScreenState() const;
    const std::vector<std::string> &sortedHudLayoutIdsForScreen(const std::string &screen) const;

    std::optional<ResolvedHudLayoutElement> resolveHudLayoutElement(
        const std::string &layoutId,
        int screenWidth,
        int screenHeight,
        float fallbackWidth,
        float fallbackHeight) const;
    // The party bar of `count` members at full size, with the pets' compartment, and how it fits the screen.
    std::optional<ResolvedHudLayoutElement> fullSizePartyBar(int screenWidth, int screenHeight, size_t count) const;
    GameplayHudCommon::PartyBarFit partyBarFit(int screenWidth, int screenHeight, size_t count) const;
    std::optional<ResolvedHudLayoutElement> resolvePartyPortraitRect(int width, int height, size_t memberIndex) const;
    // Apply the same translation to a lower minimap button and its children.
    bool placeMinimapTab(const std::string &layoutId, int screenWidth, int screenHeight,
        ResolvedHudLayoutElement &rect) const;
    // Where the status cluster round the minimap (game/ui/MinimapClusterLayout.h) puts a top bar element or the clock
    // plate, and off a solo run a buff panel or a movement indicator; none for any other element.
    std::optional<ResolvedHudLayoutElement> minimapClusterRect(const std::string &layoutId, int screenWidth,
        int screenHeight) const;
    std::optional<size_t> resolvePartyPortraitIndexAtPoint(int width, int height, float x, float y) const;
    // The MM9 hireling rail's slot (Mm9Hireling1-3 in gameplay.yml) of the hireling at its index in
    // Party::hirelings(); none past the hirelings or on the screens over the HUD (inventory, dialogues...).
    std::optional<ResolvedHudLayoutElement> resolveHirelingSlotRect(int width, int height, size_t hirelingIndex) const;
    // The combatant (Party::combatant) whose face is under the point: a party portrait, else a hireling's slot.
    std::optional<size_t> resolveCombatantPortraitIndexAtPoint(int width, int height, float x, float y) const;
    float characterSkillRowHeight() const;
    float characterSkillsContentHeight(int width, int height) const;
    std::optional<ResolvedHudLayoutElement> resolveChestGridArea(int width, int height) const;
    std::optional<ResolvedHudLayoutElement> resolveInventoryNestedOverlayGridArea(int width, int height) const;
    std::optional<ResolvedHudLayoutElement> resolveHouseShopOverlayFrame(int width, int height) const;
    bool isPointerInsideResolvedElement(
        const ResolvedHudLayoutElement &resolved,
        float pointerX,
        float pointerY) const;
    const std::string *resolveInteractiveAssetName(
        const HudLayoutElement &layout,
        const ResolvedHudLayoutElement &resolved,
        float pointerX,
        float pointerY,
        bool isLeftMousePressed) const;
    void submitHudTexturedQuad(
        const HudTextureHandle &texture,
        float x,
        float y,
        float quadWidth,
        float quadHeight) const;
    void renderLayoutLabel(
        const HudLayoutElement &layout,
        const ResolvedHudLayoutElement &resolved,
        const std::string &label,
        bool applyButtonState = true,
        const ResolvedHudLayoutElement *pClip = nullptr) const;
    std::optional<HudFontHandle> findHudFont(const std::string &fontName) const;
    // An independent outline face rasterized at pixelHeight (GameplayUiRuntime::findHudFont).
    std::optional<HudFontHandle> findHudFont(const std::string &fontName, int pixelHeight) const;
    float measureHudTextWidth(const HudFontHandle &font, const std::string &text) const;
    std::vector<std::string> wrapHudTextToWidth(
        const HudFontHandle &font,
        const std::string &text,
        float maxWidth) const;
    GameplayHudFontLayer hudFontMainLayer(const HudFontHandle &font, uint32_t colorAbgr) const;
    void renderHudFontLayer(
        const HudFontHandle &font,
        const GameplayHudFontLayer &layer,
        const std::string &text,
        float textX,
        float textY,
        float fontScale,
        const GameplayResolvedHudLayoutElement *pClip = nullptr) const;
    void bindHudRenderBackend(const GameplayHudRenderBackend &backend);
    void clearHudRenderBackend();
    void releaseHudGpuResources(bool destroyBgfxResources);
    void clearSharedUiRuntime();
    // The combat log the damage rules and the hit wording feed while the combat_log setting is on; cleared with the
    // shared UI (a new game or a load).
    CombatLog &combatLog();
    const CombatLog &combatLog() const;
    // The docked log's view: open, scrolled, the line opened, and its laid-out text.
    GameplayCombatLogPanel &combatLogPanel();
    bool hasHudRenderResources() const;
    void prepareHudView(int width, int height) const;
    void submitHudQuadBatch(const std::vector<GameplayHudBatchQuad> &quads) const;
    void renderViewportSidePanels(
        int screenWidth,
        int screenHeight,
        const std::string &textureName);
    std::string resolvePortraitTextureName(const Character &character) const;
    void renderPortraitFx(
        size_t memberIndex,
        float portraitX,
        float portraitY,
        float portraitWidth,
        float portraitHeight) const;
    bool tryGetGameplayMinimapState(GameplayMinimapState &state) const;
    float gameplayMinimapZoomScale() const;
    void zoomGameplayMinimapIn();
    void zoomGameplayMinimapOut();
    void collectGameplayMinimapLines(std::vector<GameplayMinimapLineState> &lines);
    void collectGameplayMinimapMarkers(std::vector<GameplayMinimapMarkerState> &markers) const;
    // The map entrances the party knows on the current outdoor map (gameplayKnownMapEntrances); none indoors or where
    // the world marks none.
    std::vector<GameplayKnownMapEntrance> knownMapEntrances() const;
    // The current map's house doors with a quest hand-in marker (GameSession::questMarkerDoors).
    const std::vector<QuestMarkerDoor> &questMarkerDoors() const;
    // Every quest with its state for the party now (GameSession::buildQuestJournal), and the tables behind it.
    std::shared_ptr<const QuestJournal> buildQuestJournal();
    const QuestJournalTable *questJournalTable() const;
    bool ensureTownPortalDestinationsLoaded();
    bool ensureDimensionDoorDestinationsLoaded();
    // Makes the request the door it names, as this game's list has it for the party. False: no such door here.
    bool chooseDimensionDoor(PartySpellCastRequest &request, const Party &party) const;
    const std::string &townPortalBackgroundTextureName() const;
    const std::vector<GameplayTownPortalDestination> &townPortalDestinations() const;
    const std::vector<GameplayTownPortalContinent> &townPortalContinents() const;
    size_t townPortalContinentIndex() const;
    void selectTownPortalContinent(size_t continentIndex);
    std::string resolveMapLocationName(const std::string &mapFileName) const;
    float measureHudTextWidth(const std::string &fontName, const std::string &text) const;
    int hudFontHeight(const std::string &fontName) const;
    std::vector<std::string> wrapHudTextToWidth(
        const std::string &fontName,
        const std::string &text,
        float maxWidth) const;
    void renderHudTextLine(
        const std::string &fontName,
        uint32_t colorAbgr,
        const std::string &text,
        float textX,
        float textY,
        float fontScale) const;
    // Lines of one font, colour and scale drawn together: their shadows in one draw, then the lines in one.
    void renderHudTextRuns(
        const std::string &fontName,
        uint32_t colorAbgr,
        std::span<const GameplayHudTextRun> runs,
        float fontScale) const;
    // The same with a face found by findHudFont (one rasterized at its drawn size draws at scale 1, crisp).
    void renderHudTextRuns(
        const HudFontHandle &font,
        uint32_t colorAbgr,
        std::span<const GameplayHudTextRun> runs,
        float fontScale) const;

    void resetHudTransientState() const;
    void addRenderedInspectableHudItem(const GameplayRenderedInspectableHudItem &item) const;
    const std::vector<GameplayRenderedInspectableHudItem> &renderedInspectableHudItems() const;
    void beginRenderedInspectableHudFrame() const;
    GameplayHudScreenState renderedInspectableHudScreenState() const;
    bool isOpaqueHudPixelAtPoint(const GameplayRenderedInspectableHudItem &item, float x, float y) const;
    const PortraitFxEventEntry *findPortraitFxEvent(PortraitFxEventKind kind) const;
    uint32_t defaultPortraitAnimationLengthTicks(PortraitId portraitId) const;
    std::string resolveEquippedItemHudTextureName(
        const ItemDefinition &itemDefinition,
        uint32_t dollTypeId,
        bool hasRightHandWeapon,
        EquipmentSlot slot);
    std::optional<GameplayResolvedHudLayoutElement> resolveCharacterEquipmentRenderRect(
        const UiLayoutManager::LayoutElement &layout,
        const ItemDefinition &itemDefinition,
        const GameplayHudTextureHandle &texture,
        const CharacterDollEntry *pCharacterDollEntry,
        const CharacterDollTypeEntry *pCharacterDollType,
        EquipmentSlot slot,
        int screenWidth,
        int screenHeight) const;
    void submitWorldTextureQuad(
        bgfx::TextureHandle textureHandle,
        float x,
        float y,
        float quadWidth,
        float quadHeight,
        float u0,
        float v0,
        float u1,
        float v1) const;
    void submitHudTexturedQuadRotatedCounterClockwise(
        const HudTextureHandle &texture,
        float x,
        float y,
        float quadWidth,
        float quadHeight) const;
    bool renderHouseVideoFrame(float x, float y, float quadWidth, float quadHeight) const;

    // The prototype first-person view model's link with gameplay (FirstPersonViewModel). While the view model shows a
    // melee weapon (meleeSwings, set by it each frame), a melee attack first swings and lands only at the swing's
    // blow: gameplay starts the swing (swingSerial, swingWaiting), the view model sets blowReleased when its blade
    // reaches the clip's Hit key, and the attack then runs against whatever is in reach. Other attack actions and
    // casts are shown when they happen (actionSerial).
    enum class ViewModelAction
    {
        Melee,
        Shot,
        Cast,
    };
    struct ViewModelLink
    {
        bool meleeSwings = false;
        uint32_t swingSerial = 0;
        bool swingWaiting = false;
        bool turnBasedShot = false;
        // A solo run's weapon cycling (KeyboardAction::NextWeapon and PreviousWeapon, the action bar's swap slot): the
        // bow is drawn instead of the melee weapon and Attack shoots, even at melee range. Transient: a loaded game
        // starts with the melee weapon. The tick of the last change keeps one turn of the wheel to one change.
        bool bowSelected = false;
        uint64_t weaponCycleTickNanoseconds = 0;
        // Game time since the swing started (the view model's clock, slow motion included) and the active member's
        // melee recovery when it started: the swing is played to fit that recovery, which counts from the press.
        float swingWaitSeconds = 0.0f;
        float swingRecoverySeconds = 0.0f;
        bool blowReleased = false;
        // The blade's direction across the screen at the blow (right, up), unit length; none without one.
        std::optional<std::array<float, 2>> blowDirection;
        uint32_t actionSerial = 0;
        ViewModelAction action = ViewModelAction::Melee;
        // A solo run's talent the arms show (cleave, whirlwind, charge, blink ...): FirstPersonViewModel plays its clip,
        // talentRepeats times in a row at talentRate (a turn-based Whirlwind's spins; 1 and 1 otherwise).
        uint32_t talentSerial = 0;
        std::string talentClip;
        uint32_t talentRepeats = 1;
        float talentRate = 1.0f;
        // A talent whose strike waits for its clip's blow as a swing does (swingWaiting): Cleave lands mid-swing, at
        // the blow's release (GameplayInteractionController).
        std::optional<uint32_t> talentAtBlow;
        // The waited action is a cast (an Attack whose battle orders hold a spell, or a quick or action-bar spell):
        // the arms play a cast clip fitted to the spell's recovery and the spell leaves at its release key. castSelf
        // picks the self clip (heals, buffs); castSchool colours the hand.
        bool waitIsCast = false;
        bool castSelf = false;
        std::string castSchool;
        // Finger of Death binds at the press. The release may never execute a different monster.
        std::optional<size_t> fingerTarget;
        // A quick or action-bar cast waiting for that release, and which spell it casts then (GameplayInputController).
        bool quickCastWaiting = false;
        std::optional<size_t> quickCastExtraSlot;
        std::string quickCastBarSpell;
        // The swinging weapon's strongest element (MeleeWeaponElement), tinting the weapon trail.
        uint8_t weaponElement = 0;
        // The last casting palm on screen (FirstPersonViewModel::Output::castHandScreen): the active member's spell
        // missiles start there (PartySpellCastRequest::handScreenPoint). None without arms.
        std::optional<std::array<float, 2>> castHandScreen;
        // Counts the spells this game's player cast, whatever asked for them (the spellbook, a quick key, an Attack
        // order, the Upkeep key): the other players' games show the cast on this character's body (CoopSession). The
        // arms do not read it; they have their own counts above.
        uint32_t castSerial = 0;
    };
    // A co-op session's other players and pointed-at places, for the HUD (GameSession::coopHudPlayers).
    const std::vector<CoopHudPlayer> &coopHudPlayers() const;
    const std::vector<CoopHudPing> &coopHudPings() const;
    // Whether a Cover skill also protects the other players of the session (CoopRules::coverOthers).
    bool coversOtherPlayers() const;
    ViewModelLink &viewModelLink()
    {
        return m_viewModelLink;
    }
    void noteViewModelTalent(const std::string &clip, uint32_t repeats = 1, float rate = 1.0f)
    {
        m_viewModelLink.talentClip = clip;
        m_viewModelLink.talentRepeats = repeats;
        m_viewModelLink.talentRate = rate;
        ++m_viewModelLink.talentSerial;
    }
    void noteViewModelAction(ViewModelAction action)
    {
        ++m_viewModelLink.actionSerial;
        m_viewModelLink.action = action;
    }
    void noteSpellCast()
    {
        ++m_viewModelLink.castSerial;
    }

private:
    void rememberGameplayMinimapZoom();
    // The screens that show the party's portraits on the fullscreen frame (ObsidianOverlayPc) and no hireling rail.
    bool portraitsOnLimitedOverlayHud() const;

    CombatLog m_combatLog;
    GameplayCombatLogPanel m_combatLogPanel;
    struct DelayedSpeechReaction
    {
        size_t memberIndex = 0;
        SpeechId speechId = SpeechId::None;
        float remainingSeconds = 0.0f;
    };

    IGameplayOverlaySceneAdapter &sceneAdapter() const;
    GameplayUiController &uiController() const;
    GameplayUiRuntime &uiRuntime() const;
    GameplayDialogUiFlowState dialogUiFlowState();
    void updatePortraitAnimation(Character &member, size_t memberIndex, uint32_t deltaTicks);
    void playPortraitExpression(size_t memberIndex, PortraitId portraitId, std::optional<uint32_t> durationTicks);
    GameplayDialogController::Context buildDialogContext(EventRuntimeState &eventRuntimeState);
    void leaveHouseEntryAudio(bool playDoorSound);

    mutable CombatActorHealthBarRuntime m_enemyHealthBars;
    GameSession &m_session;
    // Set while startAgreedRest starts the rest the players agreed to, which is not asked again.
    bool m_startingAgreedRest = false;
    GameAudioSystem *m_pAudioSystem = nullptr;
    uint32_t m_activeHouseAudioHostId = 0;
    GameSettings *m_pSettings = nullptr;
    IGameplayOverlaySceneAdapter *m_pSceneAdapter = nullptr;
    DialogueCloseCallback m_pendingMapMoveDialogClose;
    std::optional<EventDialogAction> m_dialogActionOverride;
    std::optional<DelayedSpeechReaction> m_delayedSpeechReaction;
    uint64_t m_lastSpellFailSoundTicks = 0;
    uint64_t m_lastCriticalHitSoundTicks = 0;
    mutable std::optional<std::string> m_resolvedInteractiveAssetName;
    mutable IGameplayWorldRuntime *m_pCachedMinimapWorldRuntime = nullptr;
    mutable uint32_t m_cachedMinimapLineMilliseconds = 0;
    mutable uint32_t m_cachedMinimapMarkerMilliseconds = 0;
    mutable bool m_cachedMinimapLinesValid = false;
    mutable bool m_cachedMinimapMarkersValid = false;
    mutable std::vector<GameplayMinimapLineState> m_cachedMinimapLines;
    mutable std::vector<GameplayMinimapMarkerState> m_cachedMinimapMarkers;
    std::unordered_map<uint64_t, uint64_t> m_keyedAudioInstances;
    VoiceLineQueue m_voiceLines;
    ViewModelLink m_viewModelLink;
};
} // namespace OpenYAMM::Game
