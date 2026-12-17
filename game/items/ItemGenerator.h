#pragma once

#include "game/party/Party.h"

#include <functional>
#include <optional>
#include <random>
#include <string>

namespace OpenYAMM::Game
{
class ItemTable;
class StandardItemEnchantTable;
class SpecialItemEnchantTable;
struct ItemDefinition;

enum class ItemGenerationMode : uint8_t
{
    Generic = 0,
    Shop,
    MonsterLoot,
    ChestLoot,
};

struct ItemGenerationRequest
{
    int treasureLevel = 1;
    ItemGenerationMode mode = ItemGenerationMode::Generic;
    bool allowRareItems = true;
    bool rareItemsOnly = false;
    // World of the map the item is generated for; world-gated items (ItemDefinition::worldIds) need a match.
    std::string worldId;
    // What a ruleset that sizes items by level reads (MAW): the level of the monster that dropped it, or nothing for
    // the map's own drop level; and whether a boss (or an Omnipotent one) dropped it.
    std::optional<int> dropLevel;
    bool boss = false;
    bool omnipotent = false;
    // The roll leaves a ruleset's bad-luck counters as they are (MAW: gear made for mercenaries on offer).
    bool sparesLuck = false;
    // At grade six the ruleset spends the upgrade on rarity or enchantments instead.
    bool upgradedAtCap = false;

    void rollMonsterLootUpgrade(const DoomfallOptions &options, std::mt19937 &rng);
};

class ItemGenerator
{
public:
    static InventoryItem makeInventoryItem(
        uint32_t itemId,
        const ItemTable &itemTable,
        ItemGenerationMode mode);
    static std::optional<InventoryItem> generateRandomInventoryItem(
        const ItemTable &itemTable,
        const StandardItemEnchantTable &standardItemEnchantTable,
        const SpecialItemEnchantTable &specialItemEnchantTable,
        const ItemGenerationRequest &request,
        Party *pParty,
        std::mt19937 &rng,
        const std::function<bool(const ItemDefinition &)> &filter = {});
    // What random loot of the request's treasure level does to the item once it is chosen: a wand's charges, a
    // potion's power, and the ruleset's enchantment roll (rollEnchantments, or rollPlainItem for an item that takes
    // none) within the world's curated pool. Artifacts and relics stay as they are. evt.GiveItem's {enchant = true}
    // gives a fixed item this roll.
    static void rollLootEnchantments(
        InventoryItem &item,
        const ItemTable &itemTable,
        const StandardItemEnchantTable &standardItemEnchantTable,
        const SpecialItemEnchantTable &specialItemEnchantTable,
        const ItemGenerationRequest &request,
        Party *pParty,
        std::mt19937 &rng);
    // MM8 potion power by where the potion comes from: random treasure 2d4 x treasure level, placed on a map or in
    // a chest 5-19, carried by a monster 2-8. Each leaves anything but a potion without power untouched.
    static void assignTreasurePotionPower(
        InventoryItem &item,
        const ItemTable &itemTable,
        int treasureLevel,
        std::mt19937 &rng);
    static void assignPlacedPotionPower(InventoryItem &item, const ItemTable &itemTable, std::mt19937 &rng);
    static void assignMonsterPotionPower(InventoryItem &item, const ItemTable &itemTable, std::mt19937 &rng);
    // A Special item (ItemRarity::Special) gets the enchantment its row names (ItemDefinition::specialItem...), as MM7
    // gives its special items theirs when they are made; an item that has an enchantment already keeps it.
    static void assignSpecialItemEnchants(InventoryItem &item, const ItemDefinition &itemDefinition);
    // Whether a shop of a world drawing from `worldPools` (ItemTable::lootPoolsForWorld) may stock the item: weapons,
    // armour, jewellery, artifacts and relics only from those pools, everything else from anywhere. Random loot keeps
    // to them on maps that draw on the merged MM6-MM8 base (devdocs/LOOT_POOL.md). No pools allow everything.
    static bool shopPoolAllows(const ItemDefinition &entry, const std::vector<std::string> &worldPools);
    // Whether random loot or a shop of the world may give the item while the Gameplay setting "MM6-MM8 loot from its
    // own game only" is on (Party::ownGameLoot): the merged base's weapons, armour, jewellery and rare items only from
    // the world's own rows (world.yml baseItemIds: MM6's on MM6 maps), everything else from anywhere. A world without
    // those rows (MM9, Xeen) allows everything.
    static bool ownGameAllows(const ItemDefinition &entry, const ItemTable &itemTable, const std::string &worldId);
    static std::optional<uint32_t> chooseRandomBaseItem(
        const ItemTable &itemTable,
        int treasureLevel,
        std::mt19937 &rng,
        const std::function<bool(const ItemDefinition &)> &filter = {});
};
}
