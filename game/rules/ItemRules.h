#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <random>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class Party;
class ItemTable;
class StandardItemEnchantTable;
class SpecialItemEnchantTable;
struct Character;
struct HouseEntry;
struct EquippedItemRuntimeState;
struct InventoryItem;
struct ItemDefinition;
struct ItemGenerationRequest;
struct ItemRulesetFields;
enum class ItemPouch : uint8_t;
class RecentLootDrops;
struct LootFilterFacts;
struct RulesetLootFilter;

// The tables an item roll reads.
struct ItemRollTables
{
    const ItemTable &items;
    const StandardItemEnchantTable &standardEnchants;
    const SpecialItemEnchantTable &specialEnchants;
};

// How a character holds a weapon: in both hands, and whether it may go in the off hand.
struct ItemWield
{
    bool twoHanded = false;
    bool offHand = false;
};

// An equipped item's base numbers where a ruleset replaces the table's dice and armour (MAW: by item power).
struct ItemBaseStats
{
    int attackBonus = 0;
    int minimumDamage = 0;
    int maximumDamage = 0;
    int armorClass = 0;
};

// One extra line of an item's inspect popup, in its colour (0xRRGGBB). A part of it, such as a stat's name, may have a
// colour of its own.
struct ItemInspectLine
{
    std::string text;
    uint32_t color = 0xffffff;
    // The bytes [accentBegin, accentBegin + accentLength) of the text, in accentColor; none when accentLength is 0.
    size_t accentBegin = 0;
    size_t accentLength = 0;
    uint32_t accentColor = 0xffffff;

    static ItemInspectLine statLine(std::string text, const std::string &stat, int type, uint32_t color = 0xffffff);

    static ItemInspectLine enchantment(
        const InventoryItem &item,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable);

    // The colour where the line is drawn in one colour: the accent's when it has one.
    uint32_t singleColor() const
    {
        return accentLength > 0 ? accentColor : color;
    }
};

// What the gather key brings to the party: at most this many corpses and ground items.
struct LootGathering
{
    size_t corpses = 0;
    size_t items = 0;
};

// How near the party must pass a ground item, with nothing of the map in between, to spot it: the gather key on a
// completed map collects the spotted items, and the minimap shows them in their own colour (WorldItemSpotter).
struct WorldItemSpotting
{
    float outdoorRadius = 0.0f;
    float indoorRadius = 0.0f;
};

// Where on the current map the party stands when it uses a travel item (ItemRules::useTravelItem).
struct TravelItemOrigin
{
    int32_t x = 0;
    int32_t y = 0;
    int32_t z = 0;
};

// What using a travel item does (ItemRules::useTravelItem).
struct TravelItemUse
{
    // The rules refuse and say why: the party stays and keeps the item.
    std::string refusal;
    // The map to go to and the instance of it (GameSession::mapInstanceId; empty: the map itself), at the map's start
    // point or at the given place.
    std::string mapFileName;
    std::string instanceId;
    bool useMapStartPosition = true;
    int32_t x = 0;
    int32_t y = 0;
    int32_t z = 0;
    // The item is used up.
    bool consumed = true;
};

// How random items are rolled, what they give and what they are worth (docs/maw/HANDOFF.md §3.5). This class is the
// Standard MMMerge rules; a ruleset that handles items differently derives from it.
class ItemRules
{
public:
    virtual ~ItemRules() = default;

    // Whether a random drop is a rare item (artifact or relic) instead of a base item: Standard 5 % at treasure
    // level 6 outside shops.
    virtual bool rollsRareItem(const ItemGenerationRequest &request, Party *pParty, std::mt19937 &rng) const;
    // Whether a treasure-level-7 chest or ground slot gives a rare item: Standard yes; MAW reads level 7 as 6, so its
    // artifacts come only from its own roll (IT:26-28).
    virtual bool levelSevenGivesRareItem() const;
    // Rolls the enchantments of a freshly generated enchantable base item: Standard one standard or one special
    // enchantment, by treasure level. A ruleset may also turn the item into another one here (MAW: artifacts).
    virtual void rollEnchantments(
        InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const ItemRollTables &tables,
        const ItemGenerationRequest &request,
        Party *pParty,
        std::mt19937 &rng) const;
    // Finishes a freshly generated item that takes no enchantments: Standard leaves it as the table has it; MAW
    // gives reagents an item level from where they dropped.
    virtual void rollPlainItem(
        InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const ItemGenerationRequest &request) const;

    // An equipped item's damage and armour, or nothing for the table's dice and armour class (Standard). Items that
    // grow with their wearer read `wearerLevel`.
    virtual std::optional<ItemBaseStats> baseStats(
        const ItemDefinition &itemDefinition,
        const ItemRulesetFields &fields,
        int wearerLevel) const;
    // Adds what an equipped item gives its wearer (stats, skills, resistances) to `bonuses`.
    virtual void applyEquippedEnchantEffects(
        const ItemDefinition &itemDefinition,
        const EquippedItemRuntimeState &runtimeState,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable,
        const Character &wearer,
        Character &bonuses) const;
    // How the character holds the weapon. Standard: two-handed weapons take both hands; one-handed daggers at Expert
    // and swords at Master may go in the off hand.
    virtual ItemWield wield(const Character &character, const ItemDefinition &itemDefinition) const;
    // The skill the character wields the weapon with, which equipping it needs. Standard: the item's own skill.
    virtual std::string weaponSkill(const Character &character, const ItemDefinition &itemDefinition) const;
    // Why a shop will not buy this item, or nothing; Standard refuses only items without a price (the house's own
    // checks come first).
    virtual std::optional<std::string> sellRefusal(const Party &party, const InventoryItem &item) const;
    // A shop bought the item (MAW remembers its unique items).
    virtual void itemSold(Party &party, const InventoryItem &item) const;
    // The character level needed to wear the item; 0 for none (Standard).
    virtual int levelRequirement(const ItemDefinition &itemDefinition, const ItemRulesetFields &fields) const;

    // What the item is worth wherever its value counts (selling, chests, the inspect popup); at least
    // `minimumValue`.
    virtual int itemValue(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable,
        int minimumValue) const;
    // The value a shop's buy screen starts its price from. Standard: the item value.
    virtual int shopBuyValue(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable) const;

    // The name the item shows (Standard: the enchantment's suffix or prefix).
    virtual std::string displayName(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable) const;
    // The item's description in its inspect popup when the rules write their own (MAW: potions with their numbers at
    // the potion's power); nothing for the item table's notes.
    virtual std::optional<std::string> itemDescription(const InventoryItem &item, const Character *pViewer) const;
    static constexpr uint32_t SingleEnchantColor = 0x1eff00;
    static constexpr uint32_t DoubleEnchantColor = 0x0096ff;
    // The colour of the item's name in its inspect popup (0xRRGGBB); nothing for the popup's own colour.
    virtual std::optional<uint32_t> nameColor(const InventoryItem &item) const;
    // Whether the inventory has the item search field (MAW, for its many bags; user 2026-11-04).
    virtual bool inventorySearch() const;
    // Lines the rules add to the inspect popup below the item's type and stats (MAW: enchantments, level required).
    // craftPreview: also, in grey, what crafting would add to the item next (the Craftable stats setting; MAW: the
    // Hourglass's enchantment, the Eye of Void's special, the bonus power and its cap).
    virtual std::vector<ItemInspectLine> inspectLines(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable,
        const Character *pViewer,
        bool craftPreview) const;
    // Whether the rules have such a preview (the Craftable stats setting and its key); Standard has no crafting.
    virtual bool previewsCrafting() const;

    // A member's merchant value (the percent off house prices, up to 100) when the rules compute it themselves (MAW:
    // skill x mastery plus Glamour, no reputation); nothing for Standard's skill, bonus and reputation.
    virtual std::optional<int> merchantValue(const Character &member) const;
    // How good a member's Merchant is where shopServicePrice and shopSellPrice count it another way than
    // merchantValue, for comparing members; 0 without the skill, and always where they do not (Standard).
    virtual int shopServiceMerchantValue(const Character &member) const;
    // What rerolling a shop's stock costs, or nothing when its stock cannot be rerolled (Standard).
    virtual std::optional<int> shopRerollCost(const Party &party, const HouseEntry &house) const;
    // Whether a vendor's fixed stock (a world's vendor_stock: MM9's shops) is rolled by the rules as shop stock: the
    // vendor keeps its items, the rules give them their power and enchantments, as on the other shops (MAW). Standard:
    // no, the stock is sold as written.
    virtual bool rollsFixedShopStock() const;
    // Changes a shop's freshly rolled stock (MAW: magic shops sell crafting materials; alchemists' reagents and low
    // potions come in stacks, InventoryItem::quantity, sold one at a time). Standard: nothing.
    virtual void adjustShopStock(
        std::vector<InventoryItem> &stock,
        const HouseEntry &house,
        const Party &party,
        const ItemTable &itemTable,
        std::mt19937 &rng) const;

    // Where using the item takes the party (MAW: a dimension map into the rift it opens, the dimensional portal into
    // the open rift and back out). `from` is where the party stands. Nothing for an item that does not travel
    // (Standard: every item). Two steps, so that the autosave of the map being left holds the item unused:
    // planTravelItem when the player uses the item changes nothing (the item stays in hand, the move is queued);
    // useTravelItem as the party sets off, after that autosave, sets the visit up for good and may still refuse.
    virtual std::optional<TravelItemUse> planTravelItem(
        const Party &party, const InventoryItem &item, const TravelItemOrigin &from) const;
    virtual std::optional<TravelItemUse> useTravelItem(
        Party &party, const InventoryItem &item, const TravelItemOrigin &from) const;
    // The loot filter in force (MAW's, a player preference; it also reads items placed in chests). Standard: none.
    virtual const RulesetLootFilter *lootFilter() const;
    // What the loot filter needs to know of a drop (LootFilter.h); none for an item it never takes.
    virtual std::optional<LootFilterFacts> lootFilterFacts(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition) const;
    // Items no loot filter takes, whatever its rules: quest items (QuestItem in items.txt) and the ordinary scrolls a
    // quest asks for (LootFilterKeep), which stay plain loot in every other way.
    static bool sparedByLootFilter(const ItemDefinition &definition);
    // The drops the filter saw this session, for its window's trial of another preset; none without a filter.
    virtual RecentLootDrops *recentLootDrops() const;
    // The gold a filtered item turns into.
    virtual int filteredLootGold(
        const InventoryItem &item,
        const ItemDefinition &itemDefinition,
        const StandardItemEnchantTable *pStandardTable,
        const SpecialItemEnchantTable *pSpecialTable) const;
    // The gold of a pile in a chest of the current map, by its size (0 small, 1 medium, 2 large), when the rules set
    // it (MAW: from the map's level). Standard: nothing, the pile keeps its amount.
    virtual std::optional<uint32_t> chestGoldAmount(int pileSize, std::mt19937 &rng) const;
    // The item placed where a map's data (its ground and its chests) has `itemId`, each time the map loads (MAW: a
    // removed potion, 264-289, becomes one of 252-263). Standard: the same item.
    virtual uint32_t placedItemId(uint32_t itemId, std::mt19937 &rng) const;
    // Lines comparing the member with the item worn instead of what they wear in its slot (MAW: Power and Vitality).
    // Standard: none.
    virtual std::vector<ItemInspectLine> comparisonLines(
        const Party &party,
        size_t memberIndex,
        const InventoryItem &item,
        const ItemDefinition &itemDefinition) const;
    // A hired mercenary's generated gear (MAW: an item with a special and a second base enchantment loses one of them,
    // even odds). Standard: unchanged, without a draw.
    virtual void trimMercenaryItem(InventoryItem &item, std::mt19937 &rng) const;
    // How many bags each member carries (MAW's multibag: 4); the inventory is the open one.
    // Standard: 1.
    virtual int bagCount(const Party &party) const;
    // Opens an item for the member who inspects it, true when it changed (MAW: a sealed spellbook becomes its book once
    // the reader's mastery in its school is high enough). Standard: nothing is sealed.
    virtual bool openSealedItem(InventoryItem &item, const Character &reader) const;
    // Whether the party may drop the held item on the ground (MAW: Beyond Madness keeps dimension maps in the packs).
    // Standard: every item but the ones the item table forbids.
    virtual bool canDropToWorld(const InventoryItem &item, const ItemDefinition &definition) const;
    // What the gather key brings to the party (MAW: 30 corpses and 30 ground items). Standard: nothing, the key does
    // nothing.
    virtual std::optional<LootGathering> lootGathering() const;
    // Whether and how near the party spots ground items (MAW: 1200 outdoors, 1000 indoors). Standard: never.
    virtual std::optional<WorldItemSpotting> worldItemSpotting() const;
    // Whether the gather key brings this ground item (MAW: crafting items and dimension maps).
    virtual bool gathersItem(const InventoryItem &item) const;
    // The party's shared pouch the item lives in instead of the members' bags (MAW: Workbench materials in the
    // crafting pouch; potions, bottles and reagents in the alchemy pouch; quest items, worth nothing, in the quest
    // pouch): the party keeps such an item nowhere else (Party::pouchFor). Standard: none of its own; the Gameplay
    // setting Party pouches gives it the alchemy and quest pouches (Party::partyPouches).
    virtual std::optional<ItemPouch> pouch(const ItemDefinition &definition) const;
    // Whether the ruleset always has the pouches `pouch` names (the inventory's endless tabs). Standard: no.
    virtual bool hasPouches() const;
    // A quest item: what is worth nothing, or is flagged QuestItem in items.txt, and is no gear (keys, letters, message
    // scrolls, trophies; the user, 2026-11-17), potions' bottles and reagents aside. Where quest items lie in a pouch
    // this decides which they are: under a ruleset with pouches, and in a co-op session under any (Party::pouchFor).
    static bool questItem(const ItemDefinition &definition);
    // The pouch of the party's potions, bottles and reagents (alchemy) or of its quest items (quest), else none: MAW's
    // pouches but the crafting one, which Standard has too while the Gameplay setting Party pouches is on
    // (Party::partyPouches).
    static std::optional<ItemPouch> alchemyOrQuestPouch(const ItemDefinition &definition);
    // Why the party cannot open a chest on a map of this lock rating (MapStatsEntry::disarmDifficulty), or nothing
    // (Standard: chests always open, their traps aside).
    virtual std::optional<std::string> chestOpenRefusal(const Party &party, int mapLock) const;
    // Why a member cannot wear the item, before the class, race and level checks (MAW's Doom: unidentified items);
    // nothing when they can.
    virtual std::optional<std::string> wearRefusal(const InventoryItem &item) const;
    // The shop's price multiplier for identifying or repairing the item (PriceCalculator, its house's multiplier
    // otherwise). Standard: the house's.
    virtual float shopServiceMultiplier(const ItemDefinition &itemDefinition, bool identify, float houseMultiplier) const;
    // The gold a shop charges to identify (identify) or repair one item when the rules set it whatever the item is
    // (MAW's Austerity: by the party's level and best Merchant). Standard: nothing, PriceCalculator prices it.
    virtual std::optional<int> shopServicePrice(const Party &party, const HouseEntry &house, bool identify) const;
    // What a shop pays for one unbroken item worth `itemValue` (more than 0) when the rules set it, before the house's
    // resale cap (MAW's Austerity: the price without Merchant times the party's best Merchant). Standard: nothing,
    // PriceCalculator prices it.
    virtual std::optional<int> shopSellPrice(const Party &party, const HouseEntry &house, int itemValue) const;
    // Whether clicking an item repairs or identifies it with the members' Repair Item and Identify Item skills
    // (Party::canRepairItem, canIdentifyItem; hirelings always can). Standard: yes. MAW's Austerity: no, its
    // regeneration tick rolls for what the party carries, and an item outside the bags gets one identify try.
    virtual bool skillClicksRepairAndIdentify() const;
    // The one identify try on an unidentified item in an open chest, a corpse or on the ground, when the party cannot
    // identify it by click: true when it is identified now, false (with the status text) when not. Nothing when the
    // rules give no such try (Standard): the click failed.
    virtual std::optional<bool> identifyOutsideBags(
        const Party &party,
        InventoryItem &item,
        const ItemDefinition &definition,
        std::string &statusText) const;
};

const ItemRules &standardItemRules();
}
