#pragma once

#include <array>
#include <cstdint>
#include <limits>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
enum class LootContainerKind
{
    Chest,
    TreasureBag,
};

struct MapItemSourcePosition
{
    int x = 0;
    int y = 0;
    int z = 0;
};

struct MapFixedContainerItem
{
    uint8_t slot = 0;
    uint32_t rawMm9ItemId = 0;
    uint32_t itemId = 0;
};

struct MapWorldItemGrant
{
    uint32_t rawMm9ItemId = 0;
    uint32_t itemId = 0;
    uint32_t quantity = 1;
};

// A world item placed in a map by its scene (`world_items`, MM9's pickable props; devdocs/mm9_rework/PLACED_ITEMS_PLAN.md):
// picked up as any world item, then recorded as taken in the map state (MapDeltaData::takenWorldItems), its setQBits
// set and its pickupEvent run. Shown only while the party has every requiredQBits and none of forbiddenQBits; taken
// only while it has every pickupQBits (shown but refused before: no sparkle, a click does nothing).
struct MapWorldItemSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    uint32_t itemId = 0;
    // With itemId 0: one of these, drawn per session from the source id.
    std::vector<uint32_t> randomItemPool;
    std::vector<uint32_t> requiredQBits;
    std::vector<uint32_t> forbiddenQBits;
    std::vector<uint32_t> pickupQBits;
    std::vector<uint32_t> setQBits;
    // The map event run after the pickup (0: none).
    uint16_t pickupEvent = 0;
    // Optional `pose: {yaw, pitch, roll}` (degrees): drawn turned so (yaw about up, then pitch about its across axis,
    // then roll about its long axis), its lowest point on its position, instead of lying flat on what is under it.
    std::optional<std::array<float, 3>> poseDegrees;
};

struct MapLootContainerSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    uint32_t containerId = 0;
    LootContainerKind kind = LootContainerKind::Chest;
    std::string presentation;
    int randomTreasureLevel = 0;
    int treasureType = 0;
    int gold = 0;
    bool goldOnly = false;
    bool random = false;
    bool aiDrop = false;
    int trapLevel = 0;
    bool shouldRepopulate = false;
    // `refill: false` (Kore's seed canisters): the chest keeps what the party left in it through a map refill (its
    // record, its opened flag and the items it holds once opened). Default true: a refill fills it again, as before.
    // (`should_repopulate` is MM9's flag, which the game does not read.)
    bool refill = true;
    std::vector<MapFixedContainerItem> fixedItems;
    std::vector<uint32_t> randomItemPool;
    uint32_t randomItemCount = 0;
    // random_records (optional): the random_treasure_level records the container holds; each rolls 1-5 times when
    // opened, like an MM6-MM8 chest slot (MM9 chests at MM7's average, BALANCE_PLAN.md 3.7).
    uint32_t randomRecords = 1;
    bool removeWhenEmpty = false;
    bool rollEquipment = false;
};

// A chest that says `refill: false` keeps its entry through a map refill: saved[id] over fresh[id] for each of ids
// (fresh grows where it must). Used for the chest records, the opened flags and the opened chests' items.
template <typename Entry>
void keepChestEntriesThroughRefill(
    const std::vector<uint32_t> &ids,
    const std::vector<Entry> &saved,
    std::vector<Entry> &fresh)
{
    for (const uint32_t id : ids)
    {
        if (id >= saved.size())
        {
            continue;
        }

        if (id >= fresh.size())
        {
            fresh.resize(size_t(id) + 1);
        }

        fresh[id] = saved[id];
    }
}

struct MapSearchableLootPropSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    std::string kind;
    int randomTreasureLevel = 0;
    int lootRolls = 0;
    std::string hazardCondition;
    int hazardChance = 0;
    std::string hazardComparison;
    int sourceDiseasePower = 0;
    bool keepVisualAfterSearch = false;
};

struct MapActorLootOverride
{
    uint32_t sourceObjectIndex = 0;
    bool proceduralDeathLoot = false;
};

struct MapSpawnedLootContainerSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    LootContainerKind kind = LootContainerKind::TreasureBag;
    std::string presentation;
    int randomTreasureLevel = 0;
    int treasureType = 0;
    int gold = 0;
    bool goldOnly = false;
    bool random = false;
    bool aiDrop = false;
    std::vector<MapFixedContainerItem> fixedItems;
    bool removeWhenEmpty = false;
};

struct MapPersistentItemMechanismSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    std::string kind;
    std::string handler;
    std::vector<uint32_t> requiredItems;
    std::vector<MapWorldItemGrant> grantItems;
    std::vector<uint32_t> randomItemPool;
    std::vector<std::string> modelVariants;
    std::vector<std::string> modelVariantSkins;
};

struct MapMm9BarrelSource
{
    std::string sourceId;
    uint32_t sourceObjectIndex = 0;
    std::string sourceName;
    MapItemSourcePosition position = {};
    uint16_t interactionEventId = 0;
    uint16_t liquidTextureCog = 0;
    uint32_t bmodelIndex = std::numeric_limits<uint32_t>::max();
    std::vector<uint32_t> liquidFaces;
    std::vector<std::string> liquidTextureAliases;
};

struct MapItemSourceData
{
    bool rollPlacedWeaponLoot = false;
    std::vector<uint32_t> placedEquipmentLootIndices;
    std::vector<MapWorldItemSource> worldItems;
    std::vector<MapLootContainerSource> lootContainers;

    // The container ids of the chests that say `refill: false`.
    std::vector<uint32_t> containersKeptThroughRefill() const
    {
        std::vector<uint32_t> ids;

        for (const MapLootContainerSource &container : lootContainers)
        {
            if (!container.refill)
            {
                ids.push_back(container.containerId);
            }
        }

        return ids;
    }
    std::vector<MapSearchableLootPropSource> searchableLootProps;
    std::vector<MapActorLootOverride> actorLootOverrides;
    std::vector<MapSpawnedLootContainerSource> spawnedLootContainers;
    std::vector<MapPersistentItemMechanismSource> persistentItemMechanisms;
    std::vector<MapMm9BarrelSource> mm9Barrels;
};
}
