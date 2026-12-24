#pragma once

#include "engine/AssetFileSystem.h"
#include "game/app/KeyboardBindings.h"
#include "game/gameplay/GameplayWorldInteraction.h"
#include "game/party/CharacterState.h"
#include "game/events/EventDialogContent.h"
#include "game/items/AlchemyBenchRuntime.h"
#include "game/items/CraftingRuntime.h"
#include "game/items/InventoryBags.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/tables/WebOfWorldsTable.h"
#include "game/ui/HouseShopLedgerCategory.h"
#include "game/ui/HudReading.h"
#include "game/ui/InventoryPouchViewState.h"

#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <functional>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct QuestJournal;
struct RulesetProgressSummary;
struct TrainerEntry;

// The least time a status line stays up so that it can be read: its length at 12 characters a second (at most 12 s).
float statusTextReadingSeconds(const std::string &text);

class GameplayUiController
{
public:
    enum class CharacterPage
    {
        Stats,
        Skills,
        Inventory,
        Awards
    };

    enum class CharacterScreenSource
    {
        Party,
        AdventurersInn
    };

    enum class SpellbookSchool
    {
        Fire,
        Air,
        Water,
        Earth,
        Spirit,
        Mind,
        Body,
        Light,
        Dark,
        DarkElf,
        Vampire,
        Dragon,
        // Appended: a save stores the open page as this enum's index (Character::spellbookSchool).
        Arcane,
        // The Summoner layer's school (spells 144-154).
        Summoning,
        // The advanced_classes layer's class ability pages (spells 155-157 and 158-160): the Barbarian's and the
        // Jarl's.
        Fury,
        Runes,
        // The Kreegan schools of the Mandate of the Hive scenario layer (spells 171-214).
        Hellfire,
        Void,
        Brood,
        Dominion
    };

    enum class ItemInspectSourceType
    {
        None,
        Inventory,
        Equipment,
        WorldItem,
        Chest,
        Corpse
    };

    enum class HouseShopMode
    {
        None,
        BuyStandard,
        BuySpecial,
        BuySpellbooks
    };

    static bool houseShopModeSupportsItemInspection(HouseShopMode mode);

    enum class InventoryNestedOverlayMode
    {
        None,
        ChestTransfer,
        ShopDisplay,
        ShopSell,
        ShopIdentify,
        ShopRepair
    };

    enum class RestMode
    {
        None,
        Wait,
        Heal
    };

    enum class JournalView : uint8_t
    {
        Map = 0,
        Quests,
        Story,
        Notes,
        // MAW games only: the game's progress (the Journal's fifth tab).
        Progress,
        // MAW games only: the aura panel in the Journal's frame, opened from the buff panels, not a tab.
        Auras
    };

    enum class JournalNotesCategory : uint8_t
    {
        Potion = 0,
        Fountain,
        Obelisk,
        Seer,
        Misc,
        Trainer,
        // Every Arcomage tavern and whether the party has beaten it (not autonotes).
        Arcomage
    };

    enum class HouseBankInputMode : uint8_t
    {
        None = 0,
        Deposit,
        Withdraw,
    };

    enum class UtilitySpellOverlayMode : uint8_t
    {
        None = 0,
        InventoryTarget,
        TownPortal,
        DimensionDoor,
        LloydsBeacon,
    };

    enum class StatusBarEventPriority : uint8_t
    {
        Normal = 0,
        High,
    };

    struct HeldInventoryItemState
    {
        bool active = false;
        InventoryItem item = {};
        uint8_t grabCellOffsetX = 0;
        uint8_t grabCellOffsetY = 0;
        float grabOffsetX = 0.0f;
        float grabOffsetY = 0.0f;
    };

    struct ItemInspectOverlayState
    {
        bool active = false;
        uint32_t objectDescriptionId = 0;
        bool hasItemState = false;
        InventoryItem itemState = {};
        ItemInspectSourceType sourceType = ItemInspectSourceType::None;
        size_t sourceMemberIndex = 0;
        uint8_t sourceGridX = 0;
        uint8_t sourceGridY = 0;
        // The bag an inventory item lies in (MAW's multibag): its operations run with that bag open.
        uint8_t sourceBag = 0;
        EquipmentSlot sourceEquipmentSlot = EquipmentSlot::MainHand;
        size_t sourceWorldItemIndex = 0;
        size_t sourceLootItemIndex = 0;
        bool hasValueOverride = false;
        int valueOverride = 0;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
    };

    struct CharacterInspectMasteryLine
    {
        std::string text;
        int availability = 0;
        bool visible = false;
    };

    struct CharacterInspectOverlayState
    {
        bool active = false;
        // The class view of the character instead of a popup (the right button on the page's name and class;
        // GameplayClassInfoView.h).
        bool classInfo = false;
        std::string title;
        std::optional<uint32_t> titleColorAbgr;
        std::string body;
        CharacterInspectMasteryLine normal = {};
        CharacterInspectMasteryLine expert = {};
        CharacterInspectMasteryLine master = {};
        CharacterInspectMasteryLine grandmaster = {};
        int skillBonus = 0;
        // A paragraph after the skill bonus (the rules' trainer hint), with colour codes.
        std::string footer;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
    };

    struct BuffInspectOverlayState
    {
        bool active = false;
        std::string title;
        std::string body;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
        // Above the source, right-aligned with it (the map progress bar), instead of beside it.
        bool above = false;
    };

    struct CharacterDetailOverlayState
    {
        struct ActiveSpellLine
        {
            std::string name;
            std::string duration;
        };

        bool active = false;
        std::string title;
        std::string body;
        std::string portraitTextureName;
        std::string hitPointsText;
        std::string spellPointsText;
        // The name on the spell points' row for a class whose bar replaces them (ClassResources.h); empty for SP.
        std::string spellPointsLabel;
        std::string conditionText;
        std::string quickSpellText;
        // An MM9 hireling's rows (level, HP, AC, condition, attacks, spells, resistances) in place of the member's
        // hit points, spell points, condition and quick spell.
        std::vector<std::string> statLines;
        std::vector<ActiveSpellLine> activeSpells;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
    };

    struct ActorInspectOverlayState
    {
        bool active = false;
        size_t runtimeActorIndex = static_cast<size_t>(-1);
        std::string displayNameOverride;
        // Alt held: the rules' numbers before the selected member's defences (MAW).
        bool rawNumbers = false;
        // A map object under the right-click instead of an actor (a Ward Heart: IGameplayWorldRuntime::
        // worldObjectInspectState): a titled popup with its text and a hit point bar.
        bool worldObject = false;
        std::string objectTitle;
        std::string objectDescription;
        int objectHp = 0;
        int objectMaxHp = 0;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
    };

    struct SpellInspectOverlayState
    {
        bool active = false;
        uint32_t spellId = 0;
        std::string school;
        int manaCost = 0;
        bool hasManaCost = false;
        // A class ability (ClassAbilities.h): its bar's name in the cost's label and the cost as costText says;
        // both empty for a spell.
        std::string costLabel;
        std::string costText;
        std::string title;
        std::string body;
        std::string normal;
        std::string expert;
        std::string master;
        std::string grandmaster;
        // The caster's damage with the spell (PartySpellSystem::damagePreview), with colour codes; empty for a spell
        // without rolled damage.
        std::string damage;
        float sourceX = 0.0f;
        float sourceY = 0.0f;
        float sourceWidth = 0.0f;
        float sourceHeight = 0.0f;
    };

    struct ReadableScrollOverlayState
    {
        bool active = false;
        // Read with a right click on a portrait: open while that button is held, as in the original.
        bool heldByRightButton = false;
        // Read on releasing the right button over a portrait (Modern controls): open until the next click, which only
        // closes it.
        bool staysUntilClick = false;
        // The click that opened it is still held: letting go of that one does not close it.
        bool openingClickHeld = false;
        bool closeClickStarted = false;
        std::string title;
        std::string body;
    };

    // Where a looted item went in the bags, so the summary inspects (identifies, repairs) the item itself.
    struct LootedItemPlace
    {
        size_t memberIndex = 0;
        uint8_t bag = 0;
        uint8_t gridX = 0;
        uint8_t gridY = 0;
    };

    // An item the gather key took: into the bags, or sold by MAW's loot filter for its gold.
    struct LootedItem
    {
        InventoryItem item;
        // Where it went in the bags; unused for a sold item.
        LootedItemPlace place;
        bool sold = false;
        // The gold the loot filter sold it for (part of the summary's goldAmount).
        int soldGold = 0;
    };

    // What MAW's gather key looted on a completed map (lootAllCorpses), until dismissed.
    struct LootSummaryOverlayState
    {
        bool active = false;
        size_t satchelCount = 0;
        int goldAmount = 0;
        // Part of goldAmount the party's followers took.
        int followerGoldShare = 0;
        // Every item taken, in the order taken (the satchels', then the spotted ground items), the sold ones included.
        std::vector<LootedItem> items;
        // Of items, the ones the loot filter sold (spotted ground items only: drops are filtered when rolled).
        size_t soldItemCount = 0;
        // Items the bags had no room for: left in their satchels, which are gathered in front of the party.
        std::vector<InventoryItem> leftItems;
        // Spotted ground items and gold piles taken (WorldItemSpotter), the ones the loot filter sold included.
        size_t groundItemCount = 0;
        // Spotted ground items the bags had no room for: left where they lie.
        std::vector<InventoryItem> leftGroundItems;
        float scrollOffset = 0.0f;
    };

    // The Battle Orders window over the spellbook (game/ui/GameplayBattleOrders.h).
    struct BattleOrdersWindowState
    {
        bool open = false;
        // Opened by the Battle Orders key: closing the window closes the book too.
        bool closesBook = false;
        size_t memberIndex = 0;
        // The list shown: the member's upkeep spells (Character::upkeepOrders), else the attack orders.
        bool upkeep = false;
        std::optional<size_t> selectedOrder;
        // The list's first shown row, and whether its scrollbar is being dragged.
        size_t listScroll = 0;
        bool draggingScroll = false;
        // The Upkeep key's box waits for the key to bind: keys are its, not hotkeys.
        bool capturingUpkeepKey = false;
        // Why the last key was refused, shown beside the box until the next click.
        std::string upkeepKeyRefusal;
        // The quick key a palette click fills: 0 Quick Cast, 1-4 Quick Spell 1-4.
        std::optional<size_t> armedQuickSlot;
        // The slider being dragged (GameplayBattleOrders' Slider) and, for the distance, which end.
        int draggedSlider = -1;
        bool draggingMaximum = false;
        bool copyMenuOpen = false;
        // The palette's first shown row of icons.
        size_t paletteRow = 0;
        // The palette's search: typed text filters the spells by name; while it has focus, keys are text.
        std::string paletteSearch;
        bool paletteSearchActive = false;
        // Escape acts once per press: it clears the search, then closes the window.
        bool escapeLatch = false;
        // The potions the upkeep palette offers (carried, or with a known recipe), by name; read twice a second.
        HudReading<std::vector<uint32_t>, const Party *> upkeepPotions;
    };

    // The short menu a right click on a spell in the spellbook opens: Quick Cast, the quick spells, the orders.
    struct SpellbookSpellMenuState
    {
        bool open = false;
        uint32_t spellId = 0;
        float x = 0.0f;
        float y = 0.0f;
        // The spell under the right button when it went down, and when: a quick click opens the menu, a held one only
        // inspects the spell.
        uint32_t rightPressSpellId = 0;
        uint64_t rightPressTicks = 0;
        bool rightHeld = false;
    };

    struct SpellbookState
    {
        bool active = false;
        SpellbookSchool school = SpellbookSchool::Fire;
        uint32_t selectedSpellId = 0;
        BattleOrdersWindowState battleOrders;
        SpellbookSpellMenuState spellMenu;
    };

    struct RestScreenState
    {
        bool active = false;
        RestMode mode = RestMode::None;
        bool innRest = false;
        float totalMinutes = 0.0f;
        float remainingMinutes = 0.0f;
        float hourglassElapsedSeconds = 0.0f;
    };

    struct MenuScreenState
    {
        bool active = false;
        bool newGameConfirmationArmed = false;
        bool quitConfirmationArmed = false;
        bool bottomBarTextUseWhite = false;
        std::string bottomBarText;
    };

    struct ControlsScreenState
    {
        bool active = false;
    };

    struct KeyboardScreenState
    {
        bool active = false;
        KeyboardBindingPage page = KeyboardBindingPage::Page1;
        bool waitingForBinding = false;
        KeyboardAction pendingAction = KeyboardAction::Forward;
    };

    struct VideoOptionsScreenState
    {
        bool active = false;
    };

    struct SaveSlotSummary
    {
        std::filesystem::path path;
        std::string fileLabel;
        std::string locationName;
        std::string weekdayClockText;
        std::string dateText;
        bool populated = false;
        int previewWidth = 0;
        int previewHeight = 0;
        std::vector<uint8_t> previewPixelsBgra;
    };

    struct SaveGameScreenState
    {
        bool active = false;
        size_t selectedIndex = 0;
        size_t scrollOffset = 0;
        bool editActive = false;
        size_t editSlotIndex = 0;
        std::string editBuffer;
        std::string errorText;
        std::vector<SaveSlotSummary> slots;
    };

    struct LoadGameScreenState
    {
        bool active = false;
        size_t selectedIndex = 0;
        size_t scrollOffset = 0;
        std::vector<SaveSlotSummary> slots;
    };

    // The journal's Quests page (GameplayJournalQuests.h): what it shows and where it is scrolled.
    struct JournalQuestPageState
    {
        enum class Selection : uint8_t
        {
            None,
            Quest,
            // A place of the log, and the unmet quests of a place shown as one line.
            Place,
            Unmet,
        };

        enum class Drag : uint8_t
        {
            None,
            ListBar,
            EntryBar,
            Map,
        };

        // Every quest with its state, rebuilt when the party's quests change (modelStamp).
        std::shared_ptr<const QuestJournal> pModel;
        uint64_t modelStamp = 0;
        bool log = false;
        // The log's filter: 0 all, else 1 + a QuestState (done takes the closed ones along).
        uint8_t filter = 0;
        Selection selection = Selection::None;
        uint32_t selectedQuest = 0;
        // Map file names; "" is the place of the quests without one.
        std::string selectedPlace;
        std::set<std::string> openPlaces;
        // The land the open places are of: another one opens at the party's place.
        std::string openPlacesLand;
        // While a filter is on every place stands open but these.
        std::set<std::string> foldedPlaces;
        std::string search;
        bool searchActive = false;
        // The first item shown of the left page, and the right page's scroll in page units.
        size_t listFirst = 0;
        float entryScroll = 0.0f;
        // Bring the selected item into view when the list is next laid out.
        bool revealSelection = false;
        bool speechOpen = false;
        // Which of the quest's people the map shows: the giver instead of who takes it.
        bool showGiver = false;
        bool noteEditing = false;
        std::string noteText;
        // The unfolded map (a map file name, empty while folded), its zoom and its picture's offset in page units.
        std::string openMap;
        float mapZoom = 1.0f;
        float mapX = 0.0f;
        float mapY = 0.0f;
        Drag drag = Drag::None;
        float dragPointerX = 0.0f;
        float dragPointerY = 0.0f;
        float dragMapX = 0.0f;
        float dragMapY = 0.0f;
    };

    struct JournalScreenState
    {
        bool active = false;
        JournalView view = JournalView::Map;
        JournalNotesCategory notesCategory = JournalNotesCategory::Potion;
        size_t storyPage = 0;
        size_t notesPage = 0;
        // 0 opens on the current continent (Shared for recipes); 4 is Shared.
        uint32_t questContinent = 0;
        JournalQuestPageState quests;
        uint32_t notesContinent = 0;
        // Case-insensitive filter over the notes of the selected category; typing goes to it while active.
        std::string notesSearch;
        bool notesSearchActive = false;
        float mapCenterX = 0.0f;
        float mapCenterY = 0.0f;
        int mapZoomStep = 0;
        bool mapDragActive = false;
        float mapDragStartMouseX = 0.0f;
        float mapDragStartMouseY = 0.0f;
        float mapDragStartCenterX = 0.0f;
        float mapDragStartCenterY = 0.0f;
        uint32_t selectedMapNoteId = 0;
        // Typing a personal map note (a right click on the map): the note, its text so far, and whether the right
        // click created it (cancelling removes it then).
        bool mapNoteEditing = false;
        uint32_t mapNoteEditId = 0;
        std::string mapNoteEditText;
        bool mapNoteEditNew = false;
        uint32_t hoveredMapNoteId = 0;
        float mapCursorWorldX = 0.0f;
        float mapCursorWorldY = 0.0f;
        bool mapCursorWorldValid = false;
        float hoverAnimationElapsedSeconds = 0.0f;
        bool cachedMapValid = false;
        int cachedMapWidth = 0;
        int cachedMapHeight = 0;
        std::string cachedMapTextureName;
        int cachedMapZoomStep = 0;
        float cachedMapCenterX = 0.0f;
        float cachedMapCenterY = 0.0f;
        // The Progress tab: the summary built as the tab opened (rebuilt on the next opening), the continent and the
        // map filter shown, whether the list holds every continent's maps instead (kept between openings), the map
        // selected and the one under the pointer (file names), and the map list's scroll.
        std::shared_ptr<const RulesetProgressSummary> progress;
        size_t progressContinent = 0;
        bool progressAllContinents = false;
        uint8_t progressFilter = 0;
        std::string progressSelectedMap;
        std::string progressHoveredMap;
        size_t progressScroll = 0;
        // The map list's scroll bar thumb is held by the mouse.
        bool progressScrollDragging = false;
        // The aura panel: the chosen aura (spell id), the list's scroll and whether its Move-to menu is open.
        uint32_t auraSelected = 0;
        size_t auraScroll = 0;
        bool auraMoveMenuOpen = false;
        // The Trainers notes' finder (GameplayJournalTrainers.h): the continent shown (0 until the category opens on
        // the party's), the mastery filter (a SkillMastery, 0 for all), the list's page, and the trainer whose map is
        // shown with that map's zoom step and centre (world units).
        uint32_t trainerContinent = 0;
        uint8_t trainerMastery = 0;
        size_t trainerPage = 0;
        std::shared_ptr<const TrainerEntry> trainerShown;
        int trainerMapZoomStep = 0;
        float trainerMapCenterX = 0.0f;
        float trainerMapCenterY = 0.0f;
    };

    enum class QuickReferencePage : uint8_t
    {
        Party,
        // The playthrough statistics (game/ui/GameplayStatisticsScreen.h).
        Statistics,
        // The Kreegan scenario's hive mind (game/ui/GameplayHiveMind.h).
        HiveMind,
    };

    struct QuickReferenceScreenState
    {
        bool active = false;
        QuickReferencePage page = QuickReferencePage::Party;
        // The Statistics page shows the Party tab instead of the Overview.
        bool statisticsPartyTab = false;
        // The hive mind: its Directives page instead of Links, the clicked mind (an index into the table's minds),
        // the selected directive, the rail's scroll, the target a press started on, and the last answer.
        bool hiveMindDirectives = false;
        size_t hiveMindMind = 0;
        size_t hiveMindDirective = 0;
        size_t hiveMindScroll = 0;
        int hiveMindPressed = -1;
        // The stud's count of directives to report, kept until the party's state, its quest bits or the hour change.
        uint64_t hiveMindReportKey = UINT64_MAX;
        size_t hiveMindReportCount = 0;
    };

    enum class AlchemyIngredientFilter : uint8_t
    {
        All = 0,
        Potions,
        Reagents
    };

    enum class CraftingTargetFilter : uint8_t
    {
        All = 0,
        Worn,
        Packs
    };

    enum class CraftingMaterialFilter : uint8_t
    {
        All = 0,
        Gems,
        Special,
        Potions
    };

    // The Workbench's Crafting tab (docs/maw/CRAFTING_BENCH_DESIGN.md §4.1): an item, a material and their result.
    struct CraftingBenchState
    {
        std::optional<CraftItemRef> target;
        std::optional<CraftMaterialKey> material;
        CraftingTargetFilter targetFilter = CraftingTargetFilter::All;
        CraftingMaterialFilter materialFilter = CraftingMaterialFilter::All;
        std::string search;
        bool searchActive = false;
        float listScrollOffset = 0;
        size_t materialScrollRow = 0;
        // A gem batch draws on the lowest tier that still raises the item.
        bool cheapestGems = true;
        // The option picked when the step offers several (the Pearl: which enchantment goes); back to the first
        // whenever the item or the material changes.
        size_t choice = 0;
        // Apply was pressed on a step that destroys something; the next press confirms it.
        bool confirmPending = false;
        // Merge was pressed; the next press merges the chosen gem's tier.
        bool mergePending = false;
        // What the last craft did, shown with a short glow until the slots change.
        std::string craftedText;
        uint64_t craftedTicks = 0;

        void clearResult()
        {
            confirmPending = false;
            mergePending = false;
            craftedText.clear();
        }
    };

    struct AlchemyBenchState
    {
        bool active = false;
        // The Workbench shows its Crafting tab (rules with crafting only).
        bool craftingTab = false;
        CraftingBenchState crafting;
        // The held item is poured into the target item, as when dropping one item onto another in a pack.
        uint32_t targetItemId = 0;
        uint32_t heldItemId = 0;
        // The power of the copy each slot mixes, where the player chose one from the slot's power list; the bench
        // picks the copy otherwise. Cleared with the slot.
        std::optional<uint16_t> targetPower;
        std::optional<uint16_t> heldPower;
        // The power the selected recipe's brew chain aims at, chosen from the result slot's power list; the chain
        // brews from the strongest ingredients otherwise.
        std::optional<uint16_t> chainPower;
        // The open power list: 0 none, 1 the target slot's, 2 the held slot's, 3 the result slot's (a chain); and
        // its first shown row.
        uint8_t powerListSlot = 0;
        size_t powerListScroll = 0;
        uint32_t selectedResultItemId = 0;
        bool showAllRecipes = false;
        std::string recipeSearch;
        bool recipeSearchActive = false;
        AlchemyIngredientFilter ingredientFilter = AlchemyIngredientFilter::All;
        float recipeScrollOffset = 0;
        size_t ingredientScrollRow = 0;
        // What the last Mix produced, shown in the result slot until a slot changes.
        uint32_t brewedItemId = 0;
        uint16_t brewedPower = 0;
        uint32_t brewedCount = 0;
        bool brewedDiscovery = false;
        bool brewedExploded = false;
        uint64_t brewedTicks = 0;
        // The ingredient grid scrolls the brewed potion into view on the next input frame.
        bool brewedScrollPending = false;
        // Recipes discovered during this visit, tagged NEW in the book.
        std::vector<uint32_t> newRecipeResultIds;
        // Potions per recipe brewable by chaining, recomputed only when ingredients or known recipes change.
        uint64_t chainCountsKey = 0;
        std::vector<std::pair<uint32_t, uint32_t>> chainCounts;
        // The powers the selected recipe's chain can aim at and, at the chosen one, the potions Brew All makes;
        // planned again only when the ingredients, the known recipes, the selection or the choice change.
        uint64_t chainPowersKey = 0;
        std::vector<AlchemyChainPowerOption> chainPowers;
        uint32_t chainPowerBrewCount = 0;

        void clearBrewResult()
        {
            brewedItemId = 0;
            brewedPower = 0;
            brewedCount = 0;
            brewedDiscovery = false;
            brewedExploded = false;
        }

        void clearPowerChoices()
        {
            targetPower.reset();
            heldPower.reset();
            chainPower.reset();
            powerListSlot = 0;
            powerListScroll = 0;
        }
    };

    struct CharacterScreenState
    {
        bool open = false;
        bool dollJewelryOverlayOpen = false;
        // Hesper's implants overlay (opening it closes the jewelry one, and the other way round).
        bool dollImplantsOverlayOpen = false;
        bool adventurersInnRosterOverlayOpen = false;
        // Several bags (MAW): the open bag fills the grid at full size instead of the four-bag overview (the 1-4
        // buttons and keys zoom, the overview button returns). Not saved.
        bool inventoryBagZoomed = false;
        InventoryPouchViewState inventoryPouch;
        // The inventory's item search (ItemSearch): what is typed, kept over every bag and member until Escape or the
        // screen closes, and whether typing goes to it.
        std::string inventorySearch;
        bool inventorySearchActive = false;
        CharacterPage page = CharacterPage::Inventory;
        CharacterScreenSource source = CharacterScreenSource::Party;
        size_t sourceIndex = 0;
        size_t awardScrollOffset = 0;
        size_t awardMaximumScrollOffset = 0;
        float awardVisibleFraction = 1;
        float skillScrollOffset = 0;
        std::optional<float> scrollDragOffset;
        // A MAW solo run's Skills page shows the talents instead (the Skills / Talents switch), and the talent under the
        // pointer (an index in the talent table) for the detail card. Not saved.
        bool talentsView = false;
        std::optional<size_t> talentHover;
        // The path tab shown before the first rank (a TalentTree's number); none: the one that suits the class.
        std::optional<uint8_t> talentTab;
        size_t adventurersInnScrollOffset = 0;
        AlchemyBenchState alchemyBench = {};
    };

    static bool characterScreenSupportsInspection(const CharacterScreenState &screen);
    // Typing goes to the alchemy bench's recipe search or the inventory's item search instead of hotkeys.
    static bool characterScreenSearchActive(const CharacterScreenState &screen);
    // Typing goes to the journal: its notes search, or a personal map note being written.
    static bool journalSearchActive(const JournalScreenState &screen);
    // The Battle Orders window's palette search has focus, or the window waits for the Upkeep key: keys are the
    // window's, not hotkeys.
    static bool spellbookSearchActive(const SpellbookState &spellbook);

    struct InventoryNestedOverlayState
    {
        bool active = false;
        InventoryNestedOverlayMode mode = InventoryNestedOverlayMode::None;
        uint32_t houseId = 0;
        // A shop's party inventory shows one bag at full size rather than the bag overview (several bags, desktop).
        bool bagZoomed = false;
        // The party's pouch a shop's or chest's party inventory shows, and the house it was chosen in (0: a chest):
        // both outlive the overlay, so a shop's next service shows the same tab.
        InventoryPouchViewState pouch;
        uint32_t pouchHouseId = 0;
        // Sell trash (ShopSell, HouseServiceRuntime::findSellTrash): while picking, the picked items of the whole
        // party are highlighted, a click on an item adds or removes it instead of selling it, and the button sells
        // the pick.
        bool sellTrashPicking = false;
        std::vector<BagItemRef> sellTrashItems;
        // The picked items of the players' shared pouch as they were picked: another player may have put something
        // else in the place since.
        std::vector<InventoryItem> sellTrashShared;
    };

    struct HouseShopOverlayState
    {
        bool active = false;
        uint32_t houseId = 0;
        HouseShopMode mode = HouseShopMode::None;
        // Which of a guild's spellbook shelves is open (HouseServiceRuntime::spellbookShelfSchools).
        uint32_t spellbookShelf = 0;
        // A Ledger shop's list (HouseShopLedger): its top row, merchant tab and the order its column headings chose.
        size_t ledgerFirstRow = 0;
        HouseShopLedgerCategory ledgerFilter = HouseShopLedgerCategory::All;
        HouseShopLedgerSort ledgerSort = {};
    };

    // A shop's shelves, stock list or party inventory fill the house picture down to the party bar, as in MM6-MM8, so
    // the dialogue body that was showing when the service opened (a talking proprietor's greeting) is not drawn over
    // them (player pin X1 p13, 2026-11-22: "Back for more steel?" over the lowest shelf).
    static bool houseShopCoversDialogueBody(
        const HouseShopOverlayState &shop, const InventoryNestedOverlayState &nested);

    // A stable's or boat's Schedule popup over the house dialogue, or over an MM9 dock's talk (mm9DockId, its RUDE
    // id); the selected departure is a weekday (0 Monday) and one of its routes.
    struct TransportScheduleState
    {
        bool active = false;
        uint32_t houseId = 0;
        uint32_t mm9DockId = 0;
        std::optional<int> selectedDay;
        uint32_t selectedRouteIndex = 0;
        // The press a release completes, and whether each input was held last frame (all held when the popup opens,
        // so the click or key that opened it does nothing more).
        int pressedTarget = -1;
        bool pointerHeld = true;
        bool upHeld = true;
        bool downHeld = true;
        bool leftHeld = true;
        bool rightHeld = true;
        bool acceptHeld = true;
        bool escapeHeld = true;
    };

    struct HouseShopVisitState
    {
        uint32_t houseId = 0;
        bool transactionPerformed = false;
    };

    struct HouseBankState
    {
        uint32_t houseId = 0;
        HouseBankInputMode inputMode = HouseBankInputMode::None;
        std::string inputText;
        bool transactionPerformed = false;

        bool inputActive() const
        {
            return inputMode != HouseBankInputMode::None;
        }
    };

    struct UtilitySpellOverlayState
    {
        bool active = false;
        UtilitySpellOverlayMode mode = UtilitySpellOverlayMode::None;
        uint32_t spellId = 0;
        size_t casterMemberIndex = 0;
        uint32_t skillLevelOverride = 0;
        SkillMastery skillMasteryOverride = SkillMastery::None;
        bool spendMana = true;
        bool applyRecovery = true;
        bool bypassRequiredMastery = false;
        bool bypassGameplayCasterValidation = false;
        // PartySpellCastRequest::scrollItemId
        uint32_t scrollItemId = 0;
        bool lloydRecallMode = false;
        // The Town Portal map shown (a `town_portal_switch.txt` group); empty: the current map's continent.
        std::string townPortalContinent;
        // The Web of Worlds chart's selection: a planet (web_of_worlds table index; none: the party's planet, else
        // the last chosen) or one of its signals, and the beacon Travel goes to (none: the planet's first lit one).
        std::optional<size_t> webPlanet;
        WebOfWorldsProgressReading webProgress;
        std::optional<size_t> webSignal;
        std::optional<size_t> webBeacon;
        bool lloydSetPreviewCapturePending = false;
        bool lloydSetPreviewScreenshotRequested = false;
        uint32_t lloydSetPreviewStartedTicks = 0;
        std::string lloydSetPreviewRequestId;
        std::string lloydSetPreviewSpellName;
        PartySpellCastRequest lloydSetPreviewRequest = {};

        // The cast this overlay completes, with the power and costs its opener chose (a Gate Master, a scroll).
        PartySpellCastRequest castRequest() const;
    };

    struct StatusBarState
    {
        std::string hoverText;
        // Whether the world's hover set hoverText; the world clears only its own text while overlays block it.
        bool hoverTextFromWorld = false;
        // The hovered ground item's name, drawn above the pointer in its rarity colour (MAW); empty otherwise.
        std::string worldItemLabel;
        uint32_t worldItemLabelColorAbgr = 0;
        float worldItemLabelX = 0.0f;
        float worldItemLabelY = 0.0f;
        std::string eventText;
        float eventRemainingSeconds = 0.0f;
        StatusBarEventPriority eventPriority = StatusBarEventPriority::Normal;
    };

    struct EventDialogState
    {
        size_t selectionIndex = 0;
        EventDialogContent content = {};
    };

    struct State
    {
        int gameplayMinimapZoomStep = 1;
        CharacterScreenState characterScreen = {};
        HeldInventoryItemState heldInventoryItem = {};
        ItemInspectOverlayState itemInspectOverlay = {};
        CharacterInspectOverlayState characterInspectOverlay = {};
        BuffInspectOverlayState buffInspectOverlay = {};
        CharacterDetailOverlayState characterDetailOverlay = {};
        ActorInspectOverlayState actorInspectOverlay = {};
        SpellInspectOverlayState spellInspectOverlay = {};
        ReadableScrollOverlayState readableScrollOverlay = {};
        LootSummaryOverlayState lootSummaryOverlay = {};
        SpellbookState spellbook = {};
        RestScreenState restScreen = {};
        MenuScreenState menuScreen = {};
        ControlsScreenState controlsScreen = {};
        KeyboardScreenState keyboardScreen = {};
        VideoOptionsScreenState videoOptionsScreen = {};
        SaveGameScreenState saveGameScreen = {};
        LoadGameScreenState loadGameScreen = {};
        JournalScreenState journalScreen = {};
        QuickReferenceScreenState quickReferenceScreen = {};
        InventoryNestedOverlayState inventoryNestedOverlay = {};
        HouseShopOverlayState houseShopOverlay = {};
        HouseShopVisitState houseShopVisit = {};
        TransportScheduleState transportSchedule = {};
        HouseBankState houseBankState = {};
        UtilitySpellOverlayState utilitySpellOverlay = {};
        StatusBarState statusBar = {};
        GameplayContextActionState contextAction = {};
        EventDialogState eventDialog = {};
    };

    using LayoutLoader = std::function<bool(const std::string &)>;

    bool loadGameplayLayouts(const Engine::AssetFileSystem &assetFileSystem, const LayoutLoader &loader) const;
    void bindExternalState(State *pState);
    void clearExternalStateBinding();
    void clearRuntimeState();

    State &state();
    const State &state() const;

    CharacterScreenState &characterScreen();
    const CharacterScreenState &characterScreen() const;

    HeldInventoryItemState &heldInventoryItem();
    const HeldInventoryItemState &heldInventoryItem() const;

    ItemInspectOverlayState &itemInspectOverlay();
    const ItemInspectOverlayState &itemInspectOverlay() const;

    CharacterInspectOverlayState &characterInspectOverlay();
    const CharacterInspectOverlayState &characterInspectOverlay() const;

    BuffInspectOverlayState &buffInspectOverlay();
    const BuffInspectOverlayState &buffInspectOverlay() const;

    CharacterDetailOverlayState &characterDetailOverlay();
    const CharacterDetailOverlayState &characterDetailOverlay() const;

    ActorInspectOverlayState &actorInspectOverlay();
    const ActorInspectOverlayState &actorInspectOverlay() const;

    SpellInspectOverlayState &spellInspectOverlay();
    const SpellInspectOverlayState &spellInspectOverlay() const;

    ReadableScrollOverlayState &readableScrollOverlay();
    const ReadableScrollOverlayState &readableScrollOverlay() const;

    LootSummaryOverlayState &lootSummaryOverlay();
    const LootSummaryOverlayState &lootSummaryOverlay() const;

    SpellbookState &spellbook();
    const SpellbookState &spellbook() const;

    RestScreenState &restScreen();
    const RestScreenState &restScreen() const;

    MenuScreenState &menuScreen();
    const MenuScreenState &menuScreen() const;

    ControlsScreenState &controlsScreen();
    const ControlsScreenState &controlsScreen() const;
    KeyboardScreenState &keyboardScreen();
    const KeyboardScreenState &keyboardScreen() const;
    VideoOptionsScreenState &videoOptionsScreen();
    const VideoOptionsScreenState &videoOptionsScreen() const;

    SaveGameScreenState &saveGameScreen();
    const SaveGameScreenState &saveGameScreen() const;

    LoadGameScreenState &loadGameScreen();
    const LoadGameScreenState &loadGameScreen() const;

    JournalScreenState &journalScreen();
    const JournalScreenState &journalScreen() const;

    QuickReferenceScreenState &quickReferenceScreen();
    const QuickReferenceScreenState &quickReferenceScreen() const;

    InventoryNestedOverlayState &inventoryNestedOverlay();
    const InventoryNestedOverlayState &inventoryNestedOverlay() const;

    HouseShopOverlayState &houseShopOverlay();
    const HouseShopOverlayState &houseShopOverlay() const;

    HouseShopVisitState &houseShopVisit();
    const HouseShopVisitState &houseShopVisit() const;

    HouseBankState &houseBankState();
    const HouseBankState &houseBankState() const;

    UtilitySpellOverlayState &utilitySpellOverlay();
    const UtilitySpellOverlayState &utilitySpellOverlay() const;

    StatusBarState &statusBar();
    const StatusBarState &statusBar() const;

    GameplayContextActionState &contextActionState();
    const GameplayContextActionState &contextActionState() const;

    EventDialogState &eventDialog();
    const EventDialogState &eventDialog() const;

    void openSpellbook(SpellbookSchool school = SpellbookSchool::Fire);
    void closeSpellbook();
    void closeReadableScrollOverlay();
    void openInventoryNestedOverlay(InventoryNestedOverlayMode mode, uint32_t houseId = 0);
    void closeInventoryNestedOverlay();
    void openHouseShopOverlay(uint32_t houseId, HouseShopMode mode, uint32_t spellbookShelf = 0);
    void closeHouseShopOverlay();
    TransportScheduleState &transportSchedule();
    const TransportScheduleState &transportSchedule() const;
    void openTransportSchedule(uint32_t houseId);
    void openMm9TransportSchedule(uint32_t dockId);
    void closeTransportSchedule();
    void beginHouseShopVisit(uint32_t houseId);
    void markHouseShopTransactionPerformed(uint32_t houseId);
    bool houseShopTransactionPerformed(uint32_t houseId) const;
    void clearHouseShopVisitState();
    void openUtilitySpellOverlay(
        UtilitySpellOverlayMode mode,
        uint32_t spellId,
        size_t casterMemberIndex,
        bool lloydRecallMode = false);
    void closeUtilitySpellOverlay();
    void beginHouseBankInput(uint32_t houseId, HouseBankInputMode mode);
    void clearHouseBankState();
    void setStatusBarEvent(
        const std::string &text,
        float durationSeconds = 2.0f,
        StatusBarEventPriority priority = StatusBarEventPriority::Normal);
    bool statusBarEventActive() const;
    // Every status bar event shown from now on is also appended to this list (a scenario's status() reads it); null
    // keeps none.
    void setStatusBarEventLog(std::vector<std::string> *pLog);
    void setStatusBarHoverText(const std::string &text, bool fromWorld = false);
    void clearStatusBarHoverText();
    // Clears the hover text when the world's hover set it, and the hovered ground item's label.
    void clearWorldStatusBarHoverText();
    void updateStatusBarEvent(float deltaSeconds);
    void clearEventDialog();
    void setEventDialogContent(const EventDialogContent &content);

private:
    State &resolvedState();
    const State &resolvedState() const;

    State m_state;
    State *m_pExternalState = nullptr;
    std::vector<std::string> *m_pStatusBarEventLog = nullptr;
};
}
