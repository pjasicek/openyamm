#pragma once

#include "game/events/EventDialogContent.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/mm9/Mm9Formation.h"
#include "game/party/Party.h"
#include "game/party/QuickItemSlot.h"
#include "game/rules/ItemRules.h"
#include "game/rules/MonsterRules.h"
#include "game/ui/GameplayUiController.h"
#include "game/ui/HudReading.h"
#include "game/ui/SoloBarSelectorModel.h"

#include <bgfx/bgfx.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
enum class GameplayHudScreenState
{
    Gameplay,
    Dialogue,
    Character,
    TownPortal,
    LloydsBeacon,
    Chest,
    Spellbook,
    Rest,
    Menu,
    Controls,
    Keyboard,
    VideoOptions,
    SaveGame,
    LoadGame,
    Journal,
    QuickReference
};

inline bool activeEventDialogPreservesGameplayHud(const EventDialogContent &activeEventDialog)
{
    return activeEventDialog.isActive
        && activeEventDialog.presentation == EventDialogPresentation::Mm9Rude;
}

// An MM9 talk keeps the gameplay HUD but hides the party frame (basebar, portraits, hireling rail): its conversation
// bar stands where the basebar was and lists a trainer's lessons per member (user, 2026-11-06).
inline bool activeEventDialogHidesPartyFrame(const EventDialogContent &activeEventDialog)
{
    return activeEventDialog.isActive
        && activeEventDialog.presentation == EventDialogPresentation::Mm9Rude;
}

inline bool gameplayHudScreenFullyOccludesWorld(
    GameplayHudScreenState state,
    const EventDialogContent &activeEventDialog)
{
    // The native pause panel leaves the game visible, including its first capture frame.
    if (state == GameplayHudScreenState::Gameplay || state == GameplayHudScreenState::Menu)
    {
        return false;
    }

    if (state == GameplayHudScreenState::Dialogue)
    {
        return activeEventDialog.isActive
            && activeEventDialog.isHouseDialog
            && activeEventDialog.scenePolicy != DialogueScenePolicy::LiveGameplay;
    }

    return true;
}

inline bool activeEventDialogShowsVideoArea(
    const EventDialogContent &activeEventDialog,
    bool hasHostHouseEntry)
{
    return activeEventDialog.scenePolicy != DialogueScenePolicy::LiveGameplay
        && (hasHostHouseEntry || !activeEventDialog.videoName.empty());
}

inline bool activeEventDialogAllowsHouseVideoPlayback(const EventDialogContent &activeEventDialog)
{
    return activeEventDialog.scenePolicy != DialogueScenePolicy::LiveGameplay;
}

inline GameplayHudScreenState resolveGameplayHudScreenState(
    const GameplayUiController &uiController,
    const EventDialogContent &activeEventDialog,
    const IGameplayWorldRuntime *pWorldRuntime)
{
    if (activeEventDialog.isActive)
    {
        return GameplayHudScreenState::Dialogue;
    }

    if (uiController.journalScreen().active)
    {
        return GameplayHudScreenState::Journal;
    }

    if (uiController.quickReferenceScreen().active)
    {
        return GameplayHudScreenState::QuickReference;
    }

    if (uiController.restScreen().active)
    {
        return GameplayHudScreenState::Rest;
    }

    if (uiController.videoOptionsScreen().active)
    {
        return GameplayHudScreenState::VideoOptions;
    }

    if (uiController.keyboardScreen().active)
    {
        return GameplayHudScreenState::Keyboard;
    }

    if (uiController.controlsScreen().active)
    {
        return GameplayHudScreenState::Controls;
    }

    if (uiController.menuScreen().active)
    {
        return GameplayHudScreenState::Menu;
    }

    if (uiController.saveGameScreen().active)
    {
        return GameplayHudScreenState::SaveGame;
    }

    if (uiController.loadGameScreen().active)
    {
        return GameplayHudScreenState::LoadGame;
    }

    if (uiController.utilitySpellOverlay().active)
    {
        switch (uiController.utilitySpellOverlay().mode)
        {
            case GameplayUiController::UtilitySpellOverlayMode::TownPortal:
            case GameplayUiController::UtilitySpellOverlayMode::DimensionDoor:
                return GameplayHudScreenState::TownPortal;
            case GameplayUiController::UtilitySpellOverlayMode::LloydsBeacon:
                return GameplayHudScreenState::LloydsBeacon;
            default:
                break;
        }
    }

    if (uiController.characterScreen().open)
    {
        return GameplayHudScreenState::Character;
    }

    if (uiController.spellbook().active)
    {
        return GameplayHudScreenState::Spellbook;
    }

    if (pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr))
    {
        return GameplayHudScreenState::Chest;
    }

    return GameplayHudScreenState::Gameplay;
}

struct GameplayResolvedHudLayoutElement
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
    float scale = 1.0f;
};

struct GameplayHudTextureHandle
{
    std::string textureName;
    int width = 0;
    int height = 0;
    bgfx::TextureHandle textureHandle = BGFX_INVALID_HANDLE;
};

struct GameplayHudFontLayer;

struct GameplayHudFontHandle
{
    std::string fontName;
    // An independent outline face rasterized at this display height (drawn at scale 1, so it stays sharp); 0 for the
    // face's own size.
    int pixelHeight = 0;
    int fontHeight = 0;
    bgfx::TextureHandle mainTextureHandle = BGFX_INVALID_HANDLE;
    bgfx::TextureHandle shadowTextureHandle = BGFX_INVALID_HANDLE;

    // The face's shadow, drawn black (GameplayHudFontLayer::shadowOf).
    GameplayHudFontLayer shadowLayer() const;
};

struct GameplayHudBatchQuad
{
    bgfx::TextureHandle textureHandle = BGFX_INVALID_HANDLE;
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
    float x2 = 0.0f;
    float y2 = 0.0f;
    bool line = false;
    float u0 = 0.0f;
    float v0 = 0.0f;
    float u1 = 1.0f;
    float v1 = 1.0f;
    bool clipped = false;
    uint16_t scissorX = 0;
    uint16_t scissorY = 0;
    uint16_t scissorWidth = 0;
    uint16_t scissorHeight = 0;
    // Multiplies the texture; runs of quads with a tint draw with the HUD tint program.
    uint32_t tintAbgr = 0xffffffffu;
};

// A text line and where its top left goes, for lines drawn together (GameplayUiRuntime::renderHudFontLayerRuns).
struct GameplayHudTextRun
{
    std::string text;
    float x = 0.0f;
    float y = 0.0f;
};

// One layer of HUD text: a font atlas and the colour its glyphs are multiplied by at draw time.
struct GameplayHudFontLayer
{
    bgfx::TextureHandle textureHandle = BGFX_INVALID_HANDLE;
    uint32_t tintAbgr = 0xffffffffu;
    // A shadow or outline layer: colour codes in the text leave it as it is.
    bool shadow = false;

    GameplayHudFontLayer() = default;

    // An atlas drawn in its own colours.
    GameplayHudFontLayer(bgfx::TextureHandle handle, uint32_t tint = 0xffffffffu)
        : textureHandle(handle)
        , tintAbgr(tint)
    {
    }

    // A font's shadow atlas drawn black at the alpha of alphaBits. A Unicode face's shadow is its white glyph atlas,
    // so the black has to come from the tint; the other faces' shadow atlases are black already.
    static GameplayHudFontLayer shadowOf(bgfx::TextureHandle handle, uint32_t alphaBits = 0xff000000u)
    {
        GameplayHudFontLayer layer(handle, alphaBits & 0xff000000u);
        layer.shadow = true;
        return layer;
    }
};

inline GameplayHudFontLayer GameplayHudFontHandle::shadowLayer() const
{
    return GameplayHudFontLayer::shadowOf(shadowTextureHandle);
}

enum class GameplayMinimapMarkerType
{
    FriendlyActor,
    HostileActor,
    // A living Summoner's pet of any party (co-op guests' too): orange, shown with or without Wizard Eye.
    PetActor,
    CorpseActor,
    WorldItem,
    // A ground item the party has spotted (WorldItemSpotter): the gather key on a completed map takes it.
    SpottedWorldItem,
    Projectile,
    Decoration
};

struct GameplayMinimapState
{
    std::string textureName;
    bool vectorBackground = false;
    uint32_t backgroundColorAbgr = 0xff780000u;
    float zoom = 512.0f;
    float zoomWidth = 0.0f;
    float zoomHeight = 0.0f;
    float u0 = 0.0f;
    float v0 = 0.0f;
    float uSpan = 1.0f;
    float vSpan = 1.0f;
    float partyU = 0.5f;
    float partyV = 0.5f;
    float worldMinX = -32768.0f;
    float worldMaxX = 32768.0f;
    float worldMinY = -32768.0f;
    float worldMaxY = 32768.0f;
    // The outdoor journal reveal mask: cells per side over the terrain frame's half extent (88 over 32768 on a
    // classic map; an ODM v2 map keeps the cell size).
    int revealSide = 88;
    float revealHalfExtent = 32768.0f;
    bool flipU = false;
    bool flipV = true;
    bool revealEntireMap = false;
    bool wizardEyeActive = false;
    bool wizardEyeShowsExpertObjects = false;
    bool wizardEyeShowsDecorations = false;
};

struct GameplayMinimapLineState
{
    float u0 = 0.0f;
    float v0 = 0.0f;
    float u1 = 0.0f;
    float v1 = 0.0f;
    uint32_t colorAbgr = 0xffffffffu;
};

struct GameplayMinimapMarkerState
{
    GameplayMinimapMarkerType type = GameplayMinimapMarkerType::FriendlyActor;
    float u = 0.0f;
    float v = 0.0f;
};

enum class GameplayDialoguePointerTargetType
{
    None,
    Action,
    CloseButton,
    // Cancel of the popup that offers to reset a cleared dungeon (transitionResetPopupOpen).
    ResetPopupCancel,
    // A scroll button of the MM9 conversation bar: index 0 up, 1 down.
    Mm9TalkScroll,
    // The "Next" row of a topic list longer than the panel: index is the action it selects, whose page then shows.
    NextTopicPage
};

struct GameplayDialoguePointerTarget
{
    GameplayDialoguePointerTargetType type = GameplayDialoguePointerTargetType::None;
    size_t index = 0;

    bool operator==(const GameplayDialoguePointerTarget &other) const = default;
};

enum class GameplayChestPointerTargetType
{
    None,
    TakeAllButton,
    TakeGoldButton,
    InventoryButton,
    CloseButton
};

struct GameplayChestPointerTarget
{
    GameplayChestPointerTargetType type = GameplayChestPointerTargetType::None;

    bool operator==(const GameplayChestPointerTarget &other) const = default;
};

enum class GameplaySpellbookPointerTargetType
{
    None,
    SchoolButton,
    SpellButton,
    CloseButton,
    // The selected spell becomes the active member's Quick Cast; again, or with no spell selected, clears it.
    QuickCastButton,
    // The selected spell becomes the active member's only attack order (GameplayBattleOrders::assignAttackSpell);
    // again, or with no spell selected, clears the orders.
    AttackCastButton,
    // Opens the Battle Orders window (game/ui/GameplayBattleOrders.h).
    BattleOrdersButton
};

struct GameplaySpellbookPointerTarget
{
    GameplaySpellbookPointerTargetType type = GameplaySpellbookPointerTargetType::None;
    GameplayUiController::SpellbookSchool school = GameplayUiController::SpellbookSchool::Fire;
    uint32_t spellId = 0;

    bool operator==(const GameplaySpellbookPointerTarget &other) const = default;
};

// Begins the id of a Dimension Door's destination (its door's key follows).
inline const std::string DimensionDoorActionPrefix = "DimensionDoor:";

struct GameplayTownPortalDestination
{
    std::string id;
    std::string label;
    std::string iconTextureName;
    std::string mapName;
    int32_t x = 0;
    int32_t y = 0;
    int32_t z = 0;
    std::optional<int32_t> directionDegrees;
    bool useMapStartPosition = false;
    uint32_t unlockQBitId = 0;
    int32_t iconX = 0;
    int32_t iconY = 0;
    uint32_t iconWidth = 0;
    uint32_t iconHeight = 0;
    int32_t hitX = 0;
    int32_t hitY = 0;
    uint32_t hitWidth = 0;
    uint32_t hitHeight = 0;
    // A Dimension Door's name under its portal, printed at all times (0 width: none, as on Town Portal's maps).
    int32_t nameX = 0;
    int32_t nameY = 0;
    uint32_t nameWidth = 0;
    uint32_t nameHeight = 0;
    // A Dimension Door's other landings: while the party has one's QBit, the first such replaces the landing above.
    struct QBitLanding
    {
        uint32_t qbit = 0;
        std::string mapName;
        int32_t x = 0;
        int32_t y = 0;
        int32_t z = 0;
        std::optional<int32_t> directionDegrees;
        bool useMapStartPosition = false;
    };
    std::vector<QBitLanding> qbitLandings;
};

// One continent's Town Portal map: a `town_portal_switch.txt` group with the destinations this installation offers.
struct GameplayTownPortalContinent
{
    std::string groupName;
    // English; localized where it is drawn.
    std::string label;
    std::string backgroundTextureName;
    std::vector<GameplayTownPortalDestination> destinations;
    // The Web of Worlds page (the star chart, GameplayWebOfWorlds), always the last; no destinations of its own.
    bool webOfWorlds = false;
};

inline constexpr const char *WebOfWorldsTownPortalGroupName = "WebOfWorlds";

// The Town Portal screen's continent buttons, `TownPortalContinentButton1`, `...2` and on in town_portal.yml, one per
// continent in GameplayUiRuntime's order, as many as the layout has; a continent with no unlocked town shows its map
// with nothing to choose. The Web of Worlds has its own button, TownPortalWebButton, on the page's top-right corner.
inline std::string townPortalContinentButtonId(size_t slot)
{
    return "TownPortalContinentButton" + std::to_string(slot + 1);
}

enum class GameplayUtilitySpellPointerTargetType
{
    None,
    Close,
    TownPortalDestination,
    TownPortalContinent,
    // The Town Portal's Web of Worlds tab, and a target on its chart (GameplayWebOfWorlds::pointerTarget).
    TownPortalWebTab,
    WebOfWorlds,
    LloydSetTab,
    LloydRecallTab,
    LloydSlot,
};

struct GameplayUtilitySpellPointerTarget
{
    GameplayUtilitySpellPointerTargetType type = GameplayUtilitySpellPointerTargetType::None;
    size_t index = 0;

    bool operator==(const GameplayUtilitySpellPointerTarget &other) const = default;
};

enum class GameplayCharacterPointerTargetType
{
    None,
    PageButton,
    StatsButton,
    SkillsButton,
    InventoryButton,
    AwardsButton,
    ExitButton,
    DismissButton,
    AlchemyButton,
    InventorySortButton,
    InventoryDropButton,
    InventoryBagButton,
    // The bag overview and a pouch's tab: the overview's button, an item in a bag and a free cell under a held item.
    InventoryBagOverviewButton,
    // A pouch's button (bagButton: ItemPouch): its tab in the bags' place.
    InventoryPouchButton,
    // A party of one's tab button (bagButton: the tab, 0-based).
    InventoryTabButton,
    BagOverviewItem,
    BagOverviewCell,
    MagnifyButton,
    // Hesper's implants overlay toggle beside the magnifier (a character with Implants or an implant).
    ImplantsButton,
    AdventurersInnHireButton,
    AdventurersInnScrollUpButton,
    AdventurersInnScrollDownButton,
    AdventurersInnPortrait,
    StatRow,
    SkillRow,
    // A switchable skill's on/off gem (skillName) and the Magic heading's rotation switch (MAW).
    SkillSwitch,
    SkillRotationSwitch,
    InventoryItem,
    InventoryCell,
    EquipmentSlot,
    DollPanel,
    // An implant socket of the implants overlay (implantSocket: an ImplantSocket), and the rest of the open overlay
    // under a held item (it goes to that implant's own socket).
    ImplantSocket,
    ImplantsPanel
};

struct GameplayCharacterPointerTarget
{
    GameplayCharacterPointerTargetType type = GameplayCharacterPointerTargetType::None;
    GameplayUiController::CharacterPage page = GameplayUiController::CharacterPage::Inventory;
    std::string statName;
    std::string skillName;
    // A skill row that a click raises; other skill rows are targets only for their hover text.
    bool skillRaisable = false;
    uint8_t gridX = 0;
    uint8_t gridY = 0;
    EquipmentSlot equipmentSlot = EquipmentSlot::MainHand;
    size_t innIndex = 0;
    // The bag a multibag button zooms (0-3, in the open bag's tab), a pouch button's ItemPouch or a tab button's tab.
    uint8_t bagButton = 0;
    // The bag (0-based, or a pouch's: InventoryBags::pouchBag) of an overview target; gridX and gridY are its cell.
    uint8_t bag = 0;
    uint8_t implantSocket = 0;

    bool operator==(const GameplayCharacterPointerTarget &other) const = default;
};

enum class GameplayAlchemyBenchPointerTargetType
{
    None,
    CloseButton,
    MixButton,
    MixAllButton,
    ClearButton,
    TargetSlot,
    HeldSlot,
    RecipeFilterBrewable,
    RecipeFilterAll,
    IngredientFilterAll,
    IngredientFilterPotions,
    IngredientFilterReagents,
    RecipeRow,
    RecipeSearch,
    Ingredient,
    // The button under a slot that opens its power list (its index: 1 target, 2 held, 3 result), and a row of
    // the open list (its index; 0 is Automatic).
    PowerButton,
    PowerOption,
    // The Workbench's tab strip and its Crafting tab.
    AlchemyTab,
    CraftingTab,
    CraftApplyButton,
    CraftApplyManyButton,
    CraftClearButton,
    CraftItemSlot,
    CraftMaterialSlot,
    CraftItemFilterAll,
    CraftItemFilterWorn,
    CraftItemFilterPacks,
    CraftSearch,
    CraftMaterialFilterAll,
    CraftMaterialFilterGems,
    CraftMaterialFilterSpecial,
    CraftMaterialFilterPotions,
    CraftCheapestGems,
    CraftItemRow,
    CraftMaterial,
    CraftChoice
};

struct GameplayAlchemyBenchPointerTarget
{
    GameplayAlchemyBenchPointerTargetType type = GameplayAlchemyBenchPointerTargetType::None;
    uint32_t itemId = 0;
    // Crafting rows, cells and options: the item's, material's or option's index in the frame's model.
    size_t index = 0;

    bool operator==(const GameplayAlchemyBenchPointerTarget &other) const = default;
};

enum class GameplayJournalPointerTargetType
{
    None,
    MainMapView,
    MainQuestsView,
    MainStoryView,
    MainNotesView,
    // MAW's Progress tab and, on it, a continent card, a map filter and a map row (their index in noteId), the
    // ruleset's player's guide link and the "All continents" chip.
    MainProgressView,
    ProgressContinent,
    ProgressFilter,
    ProgressMap,
    ProgressGuide,
    ProgressAllContinents,
    // The map list's scroll bar (a press drags it).
    ProgressScrollBar,
    // The aura panel's targets (GameplayJournalAuras.h), packed into noteId.
    AuraPanel,
    // The Trainers notes' finder targets (GameplayJournalTrainers.h), packed into noteId.
    TrainerFinder,
    // The Quests page's targets (GameplayJournalQuests.h), packed into noteId.
    QuestPage,
    JournalContinent,
    PrevPageButton,
    NextPageButton,
    NotesPotionButton,
    NotesFountainButton,
    NotesObeliskButton,
    NotesSeerButton,
    NotesMiscButton,
    NotesTrainerButton,
    NotesArcomageButton,
    NotesSearchField,
    MapZoomInButton,
    MapZoomOutButton,
    MapNote,
    CloseButton
};

struct GameplayJournalPointerTarget
{
    GameplayJournalPointerTargetType type = GameplayJournalPointerTargetType::None;
    uint32_t noteId = 0;

    bool operator==(const GameplayJournalPointerTarget &other) const = default;
};

enum class GameplayRestPointerTargetType
{
    None,
    OpenButton,
    Rest8HoursButton,
    WaitUntilDawnButton,
    Wait1HourButton,
    Wait5MinutesButton,
    ExitButton
};

struct GameplayRestPointerTarget
{
    GameplayRestPointerTargetType type = GameplayRestPointerTargetType::None;

    bool operator==(const GameplayRestPointerTarget &other) const = default;
};

enum class GameplayHudPointerTargetType
{
    None,
    MenuButton,
    RestButton,
    BooksButton,
    InventoryButton,
    QuickReferenceButton,
    StatisticsButton,
    // The hive mind's stud on the minimap rim (GameplayHiveMind).
    HiveMindButton,
    QuickCastButton,
    AttackButton,
    TriggerButton,
    CastButton,
    TurnBasedToggleButton,
    PassTurnButton,
    ContextActionButton,
    MinimapZoomInButton,
    MinimapZoomOutButton,
    FollowerPanelToggleButton,
    // The MM9 world's formation button under the minimap (GameplayFormationBuilder).
    FormationButton,
    // The combat log's button, one of its lines (index: the entry id) and the rest of its panel.
    CombatLogToggleButton,
    CombatLogEntry,
    CombatLogFilter,
    CombatLogPanel,
    FollowerPanelPortrait,
    FollowerPanelScrollUpButton,
    FollowerPanelScrollDownButton,
    BuffOverflow,
    PersonalBuffs,
    PartyBuff,
    PartyBuffPanel,
    DismissBuffs,
    MinimapOpen,
    // A solo run's weapon socket on the unit frame: swaps the melee weapon and the bow.
    SoloWeaponSocket,
    // The touch screen's Menu button: opens the menu ring (GameplayMenuRing).
    MenuRingButton,
    // The map progress bar's tab under rules that gather loot (MAW): Gather Loot, as its key.
    MapProgressTab,
    // The Summoner's pet HUD (GameplayPetHud): an order's button in the basebar's compartment or the solo row (index:
    // the PetCommand), the touch compartment as one tap target, the touch Pet button, a pet's badge on a portrait or
    // its solo frame (index: the record in Party::summonedPets, or past them a dead pet's cooldown).
    PetOrder,
    PetCompartment,
    PetButton,
    PetBadge,
    PetFrame
};

struct GameplayHudPointerTarget
{
    GameplayHudPointerTargetType type = GameplayHudPointerTargetType::None;
    size_t index = 0;

    bool operator==(const GameplayHudPointerTarget &other) const = default;
};

enum class GameplayControlsPointerTargetType
{
    None,
    ConfigureKeyboardButton,
    VideoOptionsButton,
    TurnRate16Button,
    TurnRate32Button,
    TurnRateSmoothButton,
    WalkSoundButton,
    ShowHitsButton,
    AlwaysRunButton,
    FlipOnExitButton,
    SoundLeftButton,
    SoundTrack,
    SoundRightButton,
    MusicLeftButton,
    MusicTrack,
    MusicRightButton,
    VoiceLeftButton,
    VoiceTrack,
    VoiceRightButton,
    ReturnButton
};

enum class GameplayQuickReferencePointerTargetType
{
    None,
    ExitButton,
    // The Statistics page's tabs (GameplayStatisticsScreen).
    StatisticsOverviewTab,
    StatisticsPartyTab
};

struct GameplayQuickReferencePointerTarget
{
    GameplayQuickReferencePointerTargetType type = GameplayQuickReferencePointerTargetType::None;

    bool operator==(const GameplayQuickReferencePointerTarget &other) const = default;
};

struct GameplayControlsPointerTarget
{
    GameplayControlsPointerTargetType type = GameplayControlsPointerTargetType::None;
    int sliderValue = 0;

    bool operator==(const GameplayControlsPointerTarget &other) const = default;
};

enum class GameplayKeyboardPointerTargetType
{
    None,
    BindingRow,
    Page1Button,
    Page2Button,
    DefaultButton,
    BackButton,
    ReturnButton
};

struct GameplayKeyboardPointerTarget
{
    GameplayKeyboardPointerTargetType type = GameplayKeyboardPointerTargetType::None;
    KeyboardAction action = KeyboardAction::Forward;

    bool operator==(const GameplayKeyboardPointerTarget &other) const = default;
};

enum class GameplayVideoOptionsPointerTargetType
{
    None,
    BloodSplatsButton,
    ColoredLightsButton,
    TintingButton,
    CinematicButton,
    CinematicStrengthTrack,
    ReturnButton
};

struct GameplayVideoOptionsPointerTarget
{
    GameplayVideoOptionsPointerTargetType type = GameplayVideoOptionsPointerTargetType::None;

    bool operator==(const GameplayVideoOptionsPointerTarget &other) const = default;
};

enum class GameplayControlsRenderButton
{
    TurnRate16,
    TurnRate32,
    TurnRateSmooth,
    WalkSound,
    ShowHits,
    AlwaysRun,
    FlipOnExit
};

enum class GameplayVideoOptionsRenderButton
{
    BloodSplats,
    ColoredLights,
    Tinting
};

enum class GameplayMenuPointerTargetType
{
    None,
    NewGameButton,
    SaveGameButton,
    LoadGameButton,
    ControlsButton,
    QuitButton,
    ReturnButton
};

struct GameplayMenuPointerTarget
{
    GameplayMenuPointerTargetType type = GameplayMenuPointerTargetType::None;

    bool operator==(const GameplayMenuPointerTarget &other) const = default;
};

enum class GameplaySaveLoadPointerTargetType
{
    None,
    Slot,
    ScrollUpButton,
    ScrollDownButton,
    ConfirmButton,
    CancelButton
};

struct GameplaySaveLoadPointerTarget
{
    GameplaySaveLoadPointerTargetType type = GameplaySaveLoadPointerTargetType::None;
    size_t slotIndex = 0;

    bool operator==(const GameplaySaveLoadPointerTarget &other) const = default;
};

enum class GameplayInventoryNestedOverlayPointerTargetType
{
    None,
    CloseButton
};

struct GameplayInventoryNestedOverlayPointerTarget
{
    GameplayInventoryNestedOverlayPointerTargetType type = GameplayInventoryNestedOverlayPointerTargetType::None;

    bool operator==(const GameplayInventoryNestedOverlayPointerTarget &other) const = default;
};

// The basebar popup open over play: the party's potions or its scrolls.
enum class QuickItemPopupKind : uint8_t
{
    None,
    Potions,
    Scrolls,
};

// The touch screen's menu ring (GameplayMenuRing): its commands round the middle of the paused screen.
struct GameplayMenuRingState
{
    bool open = false;
    // The entry under a finger or the held button (its plate shows pressed).
    std::optional<size_t> pressed;
    // The press that opened it is still down: the ring takes no press until it is let go.
    bool pointerLatch = false;
    // A press on the ring: the entry it began on (none: off the entries, which closes on release).
    bool pressActive = false;
    std::optional<size_t> pressEntry;
    // The game speed now (1 while fast mode is off), for the speed entry; the application keeps it up to date.
    float gameSpeed = 1.0f;
    // The ring shows the Summoner's pet orders (Defend, Stay, Follow, Recall: GameplayPetHud) in place of the menu.
    bool petOrders = false;
};

// What the pet HUD (GameplayPetHud) keeps between frames, all presentation: each pet body's HP last seen and when it
// last fell (its badge's aggro mark), and the longest time a timed pet was seen to have (its timer's share); the pad's
// pet buttons, which act on a tap or a hold.
struct GameplayPetHudState
{
    struct Watch
    {
        uint32_t actorId = 0;
        int32_t health = 0;
        uint64_t hitTicks = 0;
        float longestSeconds = 0.0f;
        bool seen = false;
    };

    std::vector<Watch> watches;
    uint64_t padOrderPressTicks = 0;
    bool padOrderHoldDone = false;
    uint64_t padModePressTicks = 0;
    bool padModeHoldDone = false;
    // The active member's bond meter was full last frame (its filling is heard once).
    bool bondFull = false;
};

struct GameplayOverlayInteractionState
{
    struct WeaponInspection
    {
        const Party *pParty;
        size_t memberIndex;
        InventoryItem item;
        bool equipped;

        bool operator==(const WeaponInspection &) const = default;
    };
    HudReading<std::string, WeaponInspection> weaponDamage;

    int dialogueBodyScrollLines = 0;
    std::string dialogueBodyText;
    std::string dialogueStatusHint;
    int itemInspectScrollLines = 0;
    uint32_t itemInspectScrollItem = 0;
    bool closeOverlayLatch = false;
    bool restToggleLatch = false;
    bool restClickLatch = false;
    bool alwaysRunToggleLatch = false;
    bool yellLatch = false;
    bool turnBasedToggleLatch = false;
    bool adventurersInnToggleLatch = false;
    GameplayRestPointerTarget restPressedTarget = {};
    bool gameplayHudClickLatch = false;
    GameplayHudPointerTarget gameplayHudPressedTarget = {};
    bool gameplayHudPressedContextActionActive = false;
    GameplayWorldHit gameplayHudPressedContextActionHit = {};
    bool gameplayHudQuickCastRequested = false;
    bool gameplayHudAttackRequested = false;
    // Whether the party carries any scroll and any potion, for the HUD's two item buttons (GameplayQuickItems):
    // listing the party's items walks every bag.
    HudReading<std::array<bool, 2>, const Party *> quickItemButtonCarried;
    // The map progress bar's numbers (GameplayMapProgressBar): the count walks every actor of the map, and the bar,
    // its tab's bounds and the solo HUD's buff rows all ask for it in one frame.
    HudReading<std::optional<RulesetMapProgress>, const IGameplayWorldRuntime *> mapProgress;
    // Where the journal map marks the map's last living monsters (GameplayMapProgressBar::showsRemainingMonsters),
    // empty when it marks none: found by the same walk.
    HudReading<std::vector<GameplayWorldPoint>, const IGameplayWorldRuntime *> remainingMonsterMarks;
    // The item popup's comparison (ItemRules::comparisonLines) of an item for a party member: it copies the party.
    HudReading<std::vector<ItemInspectLine>, std::pair<InventoryItem, size_t>> itemComparison;
    // A solo run's action-bar swap slot (a weapon slot with id 1) was pressed: swap the melee weapon and the bow.
    bool soloWeaponSwapRequested = false;
    // A solo run's action bar asked for a talent (its index in the talent table), used by the world interaction frame.
    std::optional<uint32_t> soloTalentRequested;
    bool gameplayHudTriggerRequested = false;
    bool gameplayHudSpellTargetConfirmRequested = false;
    bool gameplayHudSpellTargetCancelRequested = false;
    bool gameplayHudDropHeldItemRequested = false;
    bool partyBuffPopupOpen = false;
    // The solo HUD's buff tiles: the longest remaining time seen for each shown buff (its sweep's whole), so the sweep
    // needs no saved duration; a buff no longer shown is forgotten.
    std::vector<std::pair<uint32_t, float>> soloBuffLongestSeconds;
    // The solo HUD's self combat text: the lines shown by the crosshair, newest last, with the SDL tick each came at
    // and its colour (GameplaySoloHud). Transient.
    struct SoloSelfTextLine
    {
        std::string text;
        uint32_t colorAbgr = 0xffffffffu;
        uint64_t startTicks = 0;
    };
    std::vector<SoloSelfTextLine> soloSelfText;
    // Regeneration ticks waiting to show as one line: their sum and the SDL tick the first of them came at.
    int soloRegenerationPending = 0;
    uint64_t soloRegenerationStartTicks = 0;
    // The solo action bar's slot selector (GameplaySoloBarSelector), open over the paused game. Transient.
    SoloBarSelectorState soloBarSelector;
    std::optional<size_t> personalBuffPopupMember;
    bool overlayPersonalBuffClickLatch = false;
    std::optional<size_t> overlayPersonalBuffPressedIndex;
    bool followerPanelOpen = false;
    size_t followerPanelScrollOffset = 0;
    // The quick item ring (the potion radial, docs/maw/GAPS.md H.6): open at a member's portrait, the slot under
    // the pointer, the wheel key's press (a tap leaves the ring open, a hold uses the slot it is released over), and
    // the picker beside it filling one slot, with its list's scroll.
    bool quickItemRingOpen = false;
    size_t quickItemRingMember = 0;
    std::optional<size_t> quickItemHoveredSlot;
    uint64_t quickItemWheelPressedTicks = 0;
    bool quickItemWheelHeld = false;
    bool quickItemClickLatch = false;
    std::optional<size_t> quickItemPickerSlot;
    size_t quickItemPickerScroll = 0;
    bool quickItemEscapeHeld = false;
    // The basebar's potion and scroll popups (level_generation/ui/potion_scroll_popups_20261102): which one is open
    // (the game pauses), who drinks or reads, the list's scroll in rows, the entry under the pointer and the entry
    // whose quick-slot chooser is open.
    QuickItemPopupKind quickItemPopup = QuickItemPopupKind::None;
    size_t quickItemPopupMember = 0;
    size_t quickItemPopupScroll = 0;
    std::optional<size_t> quickItemPopupHovered;
    std::optional<size_t> quickItemPopupKeyEntry;
    // The potion popup's Upkeep view: the chosen member's upkeep potions with their stock, in place of what the party
    // carries.
    bool quickItemPopupUpkeep = false;
    // The MM9 formation builder (GameplayFormationBuilder): open over the paused game while it edits.
    Mm9FormationBuilderState formationBuilder;
    GameplayMenuRingState menuRing;
    GameplayPetHudState petHud;
    // An on-screen command that is a key's (the menu ring's Quick Save, Game Speed or Unstuck, the map progress tab's
    // Gather Loot): the application holds that action for the next frame.
    std::optional<KeyboardAction> pulsedAction;
    bool formationToggleLatch = false;
    bool menuToggleLatch = false;
    bool menuClickLatch = false;
    GameplayMenuPointerTarget menuPressedTarget = {};
    bool controlsToggleLatch = false;
    bool controlsClickLatch = false;
    GameplayControlsPointerTarget controlsPressedTarget = {};
    bool controlsSliderDragActive = false;
    GameplayControlsPointerTargetType controlsDraggedSlider = GameplayControlsPointerTargetType::None;
    bool keyboardToggleLatch = false;
    bool keyboardClickLatch = false;
    GameplayKeyboardPointerTarget keyboardPressedTarget = {};
    bool videoOptionsToggleLatch = false;
    bool videoOptionsClickLatch = false;
    GameplayVideoOptionsPointerTarget videoOptionsPressedTarget = {};
    bool saveGameToggleLatch = false;
    bool saveGameClickLatch = false;
    GameplaySaveLoadPointerTarget saveGamePressedTarget = {};
    bool characterClickLatch = false;
    GameplayCharacterPointerTarget characterPressedTarget = {};
    bool characterTouchItemDragActive = false;
    bool characterMemberCycleLatch = false;
    std::optional<size_t> pendingCharacterDismissMemberIndex = std::nullopt;
    bool alchemyBenchClickLatch = false;
    bool alchemyBenchEscapeLatch = false;
    // An ingredient or slot item follows the pointer once a press moves far enough.
    bool alchemyBenchDragging = false;
    float alchemyBenchPressX = 0.0f;
    float alchemyBenchPressY = 0.0f;
    // 0: none, 1: recipe list, 2: ingredient grid. The grab keeps the thumb under the pointer.
    uint8_t alchemyBenchScrollDrag = 0;
    float alchemyBenchScrollGrab = 0.0f;
    GameplayAlchemyBenchPointerTarget alchemyBenchPressedTarget = {};
    uint64_t pendingCharacterDismissExpiresTicks = 0;
    bool spellbookClickLatch = false;
    GameplaySpellbookPointerTarget spellbookPressedTarget = {};
    uint64_t lastSpellbookSpellClickTicks = 0;
    uint32_t lastSpellbookClickedSpellId = 0;
    bool utilitySpellClickLatch = false;
    GameplayUtilitySpellPointerTarget utilitySpellPressedTarget = {};
    std::array<bool, 39> saveGameEditKeyLatches = {};
    bool saveGameEditBackspaceLatch = false;
    bool saveGameEditEraseHeld = false;
    uint64_t saveGameEditEraseNextRepeatTicks = 0;
    uint64_t lastSaveGameSlotClickTicks = 0;
    std::optional<size_t> lastSaveGameClickedSlotIndex = std::nullopt;
    bool journalToggleLatch = false;
    bool journalClickLatch = false;
    GameplayJournalPointerTarget journalPressedTarget = {};
    bool journalMapKeyZoomLatch = false;
    bool quickReferenceToggleLatch = false;
    bool quickReferenceClickLatch = false;
    GameplayQuickReferencePointerTarget quickReferencePressedTarget = {};
    bool dialogueClickLatch = false;
    GameplayDialoguePointerTarget dialoguePressedTarget = {};
    bool houseShopClickLatch = false;
    size_t houseShopPressedSlotIndex = static_cast<size_t>(-1);
    // A Ledger shop's scrollbar thumb follows the pointer; the grab keeps it under the pointer.
    bool houseShopLedgerScrollDrag = false;
    float houseShopLedgerScrollGrab = 0.0f;
    bool chestClickLatch = false;
    bool chestItemClickLatch = false;
    GameplayChestPointerTarget chestPressedTarget = {};
    bool inventoryNestedOverlayClickLatch = false;
    GameplayInventoryNestedOverlayPointerTarget inventoryNestedOverlayPressedTarget = {};
    bool inventoryNestedOverlayItemClickLatch = false;
    bool lootChestItemLatch = false;
    bool chestSelectUpLatch = false;
    bool chestSelectDownLatch = false;
    bool eventDialogSelectUpLatch = false;
    bool eventDialogSelectDownLatch = false;
    bool eventDialogAcceptLatch = false;
    std::array<bool, Party::MaxMembers> eventDialogPartySelectLatches = {};
    // The MM9 conversation bar's number keys, 0-9.
    std::array<bool, 10> eventDialogNumberLatches = {};
    bool activateInspectLatch = false;
    bool itemInspectInteractionLatch = false;
    uint64_t itemInspectInteractionKey = 0;
    bool inventoryOpenHookExecuted = false;
    size_t chestSelectionIndex = 0;
    bool partyPortraitClickLatch = false;
    bool partyPortraitRightClickItemUseLatch = false;
    std::optional<size_t> partyPortraitPressedIndex = std::nullopt;
    uint64_t lastPartyPortraitClickTicks = 0;
    std::optional<size_t> lastPartyPortraitClickedIndex = std::nullopt;
    uint64_t lastAdventurersInnPortraitClickTicks = 0;
    std::optional<size_t> lastAdventurersInnPortraitClickedIndex = std::nullopt;
};

struct GameplayRenderedInspectableHudItem
{
    uint32_t objectDescriptionId = 0;
    bool hasItemState = false;
    InventoryItem itemState = {};
    GameplayUiController::ItemInspectSourceType sourceType = GameplayUiController::ItemInspectSourceType::None;
    size_t sourceMemberIndex = 0;
    uint8_t sourceGridX = 0;
    uint8_t sourceGridY = 0;
    // The bag the inventory item lies in (MAW's bag overview shows every bag, not only the open one).
    uint8_t sourceBag = 0;
    EquipmentSlot equipmentSlot = EquipmentSlot::MainHand;
    size_t sourceLootItemIndex = 0;
    std::string textureName;
    bool textureUsesItemIconTransparency = false;
    bool hasValueOverride = false;
    int valueOverride = 0;
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
    bool rotatedCounterClockwise = false;
    // The whole rectangle answers, not only the texture's opaque pixels (a list row: icon and name).
    bool wholeAreaHits = false;
    // A gamepad's D-pad can step to it: not an item of the gameplay HUD drawn under a screen
    // (GameplayUiRuntime::setGamepadTargetRecordingSuppressed).
    bool gamepadTarget = true;
};

// A button a screen drew this frame, for a gamepad's D-pad (GameplayHudOverlaySupport::addRenderedGamepadTargets).
struct GameplayRenderedGamepadButton
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};
} // namespace OpenYAMM::Game
