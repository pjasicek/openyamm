#include "engine/AssetFileSystem.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentTableComposer.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/items/ItemEnchantTables.h"
#include "game/items/ItemGenerator.h"
#include "game/party/Party.h"
#include "game/rules/ItemRules.h"
#include "game/tables/ItemTable.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <filesystem>
#include <random>
#include <set>
#include <string>
#include <vector>

using namespace OpenYAMM;
using namespace OpenYAMM::Game;

namespace
{
// An item row: id, picture, name, value, equip stat, skill, mod1, mod2, material; package id in column 17.
std::vector<std::string> itemRow(
    const std::string &id,
    const std::string &name,
    const std::string &equipStat,
    const std::string &material,
    const std::string &packageId,
    const std::string &contentFlags = "")
{
    std::vector<std::string> row(21);
    row[0] = id;
    row[1] = "item" + id;
    row[2] = name;
    row[3] = "100";
    row[4] = equipStat;
    row[5] = equipStat == "Weapon" ? "Sword" : "Misc";
    row[6] = equipStat == "Weapon" ? "2d4" : "0";
    row[7] = "0";
    row[8] = material;
    row[17] = packageId;
    row[20] = contentFlags;
    return row;
}

std::vector<std::string> weightRow(const std::string &id, int level3Weight)
{
    return {id, "item" + id, "0", "0", std::to_string(level3Weight), "0", "0", "0"};
}

// Engine (merged MM6-MM8) items 1-2 and 5-6, MM9 items 3-4, a Xeen quest item 7 and sword 8. Artifacts carry their
// world (World:<id>).
const std::vector<std::vector<std::string>> ItemRows = {
    itemRow("1", "Engine Sword", "Weapon", "0", ""),
    itemRow("2", "Engine Potion", "Bottle", "0", ""),
    itemRow("3", "MM9 Sword", "Weapon", "0", "mm9"),
    itemRow("4", "MM9 Artifact", "Weapon", "Artifact", "mm9", "World:mm9"),
    itemRow("5", "MM7 Artifact", "Weapon", "Artifact", "", "World:mm7"),
    itemRow("6", "MM6 Relic", "Weapon", "Relic", "", "World:mm6"),
    itemRow("7", "Xeen Key", "N / A", "0", "xeen", "Quest|NoRandom"),
    itemRow("8", "Xeen Sword", "Weapon", "0", "xeen"),
    itemRow("9", "Other Engine Sword", "Weapon", "0", ""),
};

ItemTable loadTable(const std::vector<std::vector<std::string>> &randomRows)
{
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1));
    ItemTable table;
    REQUIRE(table.load(fs, ItemRows, randomRows));
    return table;
}
}

TEST_CASE("a world's random_items contribution weights its own items inside its item id range")
{
    const std::vector<std::vector<std::string>> engineRows = {
        {"Random Item Generation By Treasure Level 1 - 6"}, {"Item #", "Pic File", "1", "2", "3", "4", "5", "6"},
        weightRow("1", 5)};
    KeyedTableContributionRows world = {};
    world.packageId = "mm9";
    world.idRange = {.begin = 3, .end = 4};
    world.rows = {{"Item #", "Pic File", "1", "2", "3", "4", "5", "6"}, weightRow("3", 7)};
    std::vector<std::vector<std::string>> composed;
    std::string error;
    REQUIRE_MESSAGE(composeKeyedAppendTableRows(engineRows, {world}, composed, error), error);

    const ItemTable table = loadTable(composed);
    CHECK(table.get(1)->randomTreasureWeights[2] == 5);
    CHECK(table.get(3)->randomTreasureWeights[2] == 7);

    // A world may weight only items in its own range, and only once.
    world.rows = {weightRow("1", 9)};
    CHECK_FALSE(composeKeyedAppendTableRows(engineRows, {world}, composed, error));
    CHECK(error.find("outside") != std::string::npos);
}

TEST_CASE("a shop stocks its world's own equipment and artifacts, everything else from anywhere")
{
    const ItemTable table = loadTable({});
    CHECK(table.lootPoolForWorld("mm9") == "mm9");
    CHECK(table.lootPoolForWorld("mm7") == "engine");
    CHECK(table.lootPoolForWorld("").empty());

    const auto allowed = [&table](const std::string &world)
    {
        std::set<uint32_t> ids;
        for (uint32_t id = 1; id <= 6; ++id)
        {
            if (ItemGenerator::shopPoolAllows(*table.get(id), table.lootPoolsForWorld(world)))
            {
                ids.insert(id);
            }
        }
        return ids;
    };

    // MM9: its own sword and artifact, consumables from the merged base. MM7: the merged base.
    CHECK(allowed("mm9") == std::set<uint32_t>{2, 3, 4});
    CHECK(allowed("mm7") == std::set<uint32_t>{1, 2, 5, 6});
    // A request without a world is not filtered.
    CHECK(allowed("") == std::set<uint32_t>{1, 2, 3, 4, 5, 6});
}

TEST_CASE("Doomfall upgrades a successful monster drop once without creating new drops")
{
    const ItemTable table = loadTable({weightRow("1", 10), {"9", "item9", "0", "0", "0", "10", "0", "0"}});
    const StandardItemEnchantTable standard;
    const SpecialItemEnchantTable special;
    Party party;
    party.setItemTable(&table);
    party.setItemEnchantTables(&standard, &special);
    CorpseLoot corpse;
    corpse.loot.itemKind = MonsterTable::LootItemKind::Weapon;
    corpse.loot.itemLevel = 3;
    corpse.loot.itemChance = 100;
    corpse.seed = 123;
    const auto drop = [&]() { return rollMonsterCarriedLoot("", corpse, &table, &party, "mm6").items; };
    REQUIRE(drop().size() == 1);
    CHECK(drop().front().itemId == 1);
    party.setDoomfall({6, 4});
    REQUIRE(drop().size() == 1);
    CHECK(drop().front().itemId == 9);
    corpse.boss = true;
    REQUIRE(drop().size() == 1);
    CHECK(drop().front().itemId == 9);
    corpse.loot.itemChance = 0;
    CHECK(drop().empty());
}

TEST_CASE("Doomfall loot upgrades respect the treasure cap and leave unrelated rolls alone")
{
    const ItemRules rules;
    std::mt19937 rng(92);
    ItemGenerationRequest request{.treasureLevel = 6, .mode = ItemGenerationMode::ChestLoot};
    request.rollMonsterLootUpgrade({6}, rng);
    CHECK_FALSE(request.upgradedAtCap);
    request.mode = ItemGenerationMode::MonsterLoot;
    request.rollMonsterLootUpgrade({}, rng);
    CHECK_FALSE(request.upgradedAtCap);
    CHECK(rng == std::mt19937(92));
    request.rollMonsterLootUpgrade({6}, rng);
    CHECK(request.upgradedAtCap);
    CHECK(request.treasureLevel == 6);
    std::mt19937 reference = rng;
    for (int i = 0; i < 100; ++i)
    {
        const bool rare = std::uniform_int_distribution<int>(0, 99)(reference) < 10;
        CHECK(rules.rollsRareItem(request, nullptr, rng) == rare);
    }
    request.allowRareItems = false;
    CHECK_FALSE(rules.rollsRareItem(request, nullptr, rng));
}

TEST_CASE("random loot rolls from every world's items and shops keep their world's pool")
{
    const ItemTable table = loadTable({weightRow("1", 10), weightRow("3", 10)});
    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;
    std::mt19937 rng(7);

    const auto rolled = [&](ItemGenerationMode mode, const std::string &world)
    {
        std::set<uint32_t> ids;
        for (int roll = 0; roll < 200; ++roll)
        {
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                table, standardEnchants, specialEnchants,
                ItemGenerationRequest{.treasureLevel = 3, .mode = mode, .allowRareItems = false, .worldId = world},
                nullptr, rng);
            if (item)
            {
                ids.insert(item->objectDescriptionId);
            }
        }
        return ids;
    };

    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm9") == std::set<uint32_t>{1, 3});
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm7") == std::set<uint32_t>{1, 3});
    CHECK(rolled(ItemGenerationMode::Shop, "mm9") == std::set<uint32_t>{3});
    CHECK(rolled(ItemGenerationMode::Shop, "mm7") == std::set<uint32_t>{1});
}

TEST_CASE("MM6-MM8 maps roll only the merged base's equipment unless MM9 loot in MM6-MM8 is on; MM9 rolls every world's")
{
    const ItemTable table = loadTable({weightRow("1", 10), weightRow("2", 10), weightRow("3", 10)});
    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;
    std::mt19937 rng(5);
    Party party;
    party.setItemTable(&table);

    const auto rolled = [&](const std::string &world)
    {
        std::set<uint32_t> ids;
        for (int roll = 0; roll < 300; ++roll)
        {
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                table, standardEnchants, specialEnchants,
                ItemGenerationRequest{
                    .treasureLevel = 3, .mode = ItemGenerationMode::MonsterLoot, .allowRareItems = false,
                    .worldId = world},
                &party, rng);
            if (item)
            {
                ids.insert(item->objectDescriptionId);
            }
        }
        return ids;
    };

    // Off by default: MM7 rolls the base's sword only; the potion is not equipment, from anywhere. MM9 rolls both.
    CHECK_FALSE(party.mm9LootInOlderWorlds());
    CHECK(rolled("mm7") == std::set<uint32_t>{1, 2});
    CHECK(rolled("mm9") == std::set<uint32_t>{1, 2, 3});
    // On: MM7 rolls every world's sword too.
    party.setMm9LootInOlderWorlds(true);
    CHECK(rolled("mm7") == std::set<uint32_t>{1, 2, 3});
    CHECK(rolled("mm9") == std::set<uint32_t>{1, 2, 3});
}

TEST_CASE("MM6-MM8 loot from its own game only keeps each world to its own rows of the merged base's equipment")
{
    // The merged base's sword 1 and potion 2 are MM8's rows, its sword 9 MM6's; MM9's sword 3 is no base row.
    ItemTable table = loadTable({weightRow("1", 10), weightRow("2", 10), weightRow("3", 10), weightRow("9", 10)});
    table.setBaseItemRanges({{"MM8", {1, 2}}, {"mm6", {9, 9}}});
    REQUIRE(table.baseItemRange("mm8") != nullptr);
    CHECK(table.baseItemRange("mm9") == nullptr);
    CHECK(table.baseItemRange("") == nullptr);

    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;
    std::mt19937 rng(9);
    Party party;
    party.setItemTable(&table);

    const auto rolled = [&](ItemGenerationMode mode, const std::string &world)
    {
        std::set<uint32_t> ids;
        for (int roll = 0; roll < 300; ++roll)
        {
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                table, standardEnchants, specialEnchants,
                ItemGenerationRequest{.treasureLevel = 3, .mode = mode, .allowRareItems = false, .worldId = world},
                &party, rng);
            if (item)
            {
                ids.insert(item->objectDescriptionId);
            }
        }
        return ids;
    };

    // Off by default: the three games mix.
    CHECK_FALSE(party.ownGameLoot());
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm6") == std::set<uint32_t>{1, 2, 9});
    CHECK(rolled(ItemGenerationMode::Shop, "mm6") == std::set<uint32_t>{1, 2, 9});

    // On: MM6 keeps to its sword (the potion is no equipment, from anywhere), MM8 to its own, in drops and shops.
    party.setOwnGameLoot(true);
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm6") == std::set<uint32_t>{2, 9});
    CHECK(rolled(ItemGenerationMode::ChestLoot, "mm6") == std::set<uint32_t>{2, 9});
    CHECK(rolled(ItemGenerationMode::Shop, "mm6") == std::set<uint32_t>{2, 9});
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm8") == std::set<uint32_t>{1, 2});
    // A world without base rows is not limited (MM9 rolls every world's); MM9's own equipment follows its own setting.
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm9") == std::set<uint32_t>{1, 2, 3, 9});
    party.setMm9LootInOlderWorlds(true);
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm6") == std::set<uint32_t>{2, 3, 9});
}

TEST_CASE("the installed MM6-MM8 worlds keep to their own game's equipment with MM6-MM8 loot from its own game only")
{
    // The real tables: each world.yml names its MMMerge rows; drops at every treasure level and the shops' random stock
    // hold only those of the merged base's equipment, and still hold some.
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1, "mm8"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    const ItemTable &table = data.getItemTable();

    const std::vector<std::pair<std::string, std::pair<uint32_t, uint32_t>>> worlds = {
        {"mm6", {1603, 2245}}, {"mm7", {803, 1602}}, {"mm8", {1, 802}}};
    for (const auto &[world, range] : worlds)
    {
        const std::pair<uint32_t, uint32_t> *pRange = table.baseItemRange(world);
        REQUIRE_MESSAGE(pRange != nullptr, world);
        CHECK(*pRange == range);
    }

    Party party;
    party.setItemTable(&table);
    party.setItemEnchantTables(&data.getStandardItemEnchantTable(), &data.getSpecialItemEnchantTable());
    party.setOwnGameLoot(true);
    std::mt19937 rng(17);

    for (const auto &[world, range] : worlds)
    {
        size_t ownEquipment = 0;
        for (int level = 1; level <= 6; ++level)
        {
            for (int roll = 0; roll < 400; ++roll)
            {
                const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                    table, data.getStandardItemEnchantTable(), data.getSpecialItemEnchantTable(),
                    ItemGenerationRequest{.treasureLevel = level, .mode = ItemGenerationMode::MonsterLoot,
                        .worldId = world},
                    &party, rng);
                const ItemDefinition *pDefinition = item ? table.get(item->objectDescriptionId) : nullptr;
                if (pDefinition == nullptr)
                {
                    continue;
                }

                CHECK_MESSAGE(ItemGenerator::ownGameAllows(*pDefinition, table, world),
                    world << " level " << level << " rolled " << pDefinition->itemId << " " << pDefinition->name);
                if (pDefinition->itemId >= range.first && pDefinition->itemId <= range.second
                    && (pDefinition->equipStat == "Weapon" || pDefinition->equipStat == "Armor"))
                {
                    ++ownEquipment;
                }
            }
        }
        CHECK_MESSAGE(ownEquipment > 0, world << " rolled no equipment of its own");
    }

    std::set<std::string> worldsWithStock;
    for (const auto &[houseId, house] : data.getHouseTable().entries())
    {
        const auto found = std::find_if(worlds.begin(), worlds.end(),
            [&house](const auto &world) { return world.first == house.worldId; });
        if (found == worlds.end())
        {
            continue;
        }

        for (const HouseStockMode mode : {HouseStockMode::ShopStandard, HouseStockMode::ShopSpecial})
        {
            if (HouseServiceRuntime::slotCountForStockMode(house, mode) == 0)
            {
                continue;
            }

            const std::vector<InventoryItem> &stock = HouseServiceRuntime::ensureStock(
                party, table, data.getStandardItemEnchantTable(), data.getSpecialItemEnchantTable(), house, 0.0f,
                mode);
            for (const InventoryItem &item : stock)
            {
                const ItemDefinition *pDefinition = item.objectDescriptionId != 0
                    ? table.get(item.objectDescriptionId) : nullptr;
                if (pDefinition == nullptr)
                {
                    continue;
                }

                worldsWithStock.insert(house.worldId);
                CHECK_MESSAGE(ItemGenerator::ownGameAllows(*pDefinition, table, house.worldId),
                    house.worldId << " house " << houseId << " (" << house.type << ") stocks " << pDefinition->itemId
                        << " " << pDefinition->name);
            }
        }
    }
    CHECK(worldsWithStock == std::set<std::string>{"mm6", "mm7", "mm8"});
}

TEST_CASE("a world whose items join the merged base (world.yml lootPool: engine) keeps the merged base's pool")
{
    // A mod adding items to mm7 (package mm7) would otherwise give MM7 a pool of its own: its shops would stock only
    // the mod's equipment, and its random loot would no longer follow "MM9 loot in MM6-MM8".
    std::vector<std::vector<std::string>> rows = ItemRows;
    rows.push_back(itemRow("9", "Mod Sword", "Weapon", "0", "mm7"));
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem fs;
    REQUIRE(fs.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1));
    ItemTable table;
    REQUIRE(table.load(fs, rows, {}));
    CHECK(table.lootPoolsForWorld("mm7") == std::vector<std::string>{"mm7"});

    table.setWorldLootPools({{"MM7", "Engine"}});
    CHECK(table.lootPoolsForWorld("mm7") == std::vector<std::string>{"engine"});
    CHECK(table.lootPoolsForWorld("mm9") == std::vector<std::string>{"mm9"});
    const std::vector<std::string> pools = table.lootPoolsForWorld("mm7");
    // The merged base's sword is stocked again; the mod's own sword, outside that pool, is not.
    CHECK(ItemGenerator::shopPoolAllows(*table.get(1), pools));
    CHECK_FALSE(ItemGenerator::shopPoolAllows(*table.get(9), pools));
}

TEST_CASE("a world that plays as MM7 (world.yml sourceGame: mm7) takes the items MM7's world gate admits")
{
    ItemTable table = loadTable({});
    table.shareWorldGates("Island", "MM7");
    const auto has = [&table](uint32_t id, const std::string &world)
    {
        const std::vector<std::string> &worlds = table.get(id)->worldIds;
        return std::count(worlds.begin(), worlds.end(), world);
    };
    CHECK(has(5, "mm7") == 1);
    CHECK(has(5, "island") == 1);
    CHECK(has(6, "island") == 0);
    CHECK(has(4, "island") == 0);
    // Shared once, however often the loader runs.
    table.shareWorldGates("island", "mm7");
    CHECK(has(5, "island") == 1);
}

TEST_CASE("an artifact or relic rolls only in its own world")
{
    const ItemTable table = loadTable({});
    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;
    std::mt19937 rng(11);

    const auto rolled = [&](const std::string &world)
    {
        std::set<uint32_t> ids;
        for (int roll = 0; roll < 100; ++roll)
        {
            // A level-7 chest slot: artifacts and relics only.
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                table, standardEnchants, specialEnchants,
                ItemGenerationRequest{
                    .treasureLevel = 6, .mode = ItemGenerationMode::ChestLoot, .rareItemsOnly = true, .worldId = world},
                nullptr, rng);
            if (item)
            {
                ids.insert(item->objectDescriptionId);
            }
        }
        return ids;
    };

    CHECK(rolled("mm9") == std::set<uint32_t>{4});
    CHECK(rolled("mm7") == std::set<uint32_t>{5});
    CHECK(rolled("mm6") == std::set<uint32_t>{6});
    CHECK(rolled("mm8").empty());
}

TEST_CASE("a world that depends on MM6-MM8 draws on the merged base's pool and rolls no MM9 equipment")
{
    // Xeen (world.yml dependencies: engine, mm6, mm7, mm8): its own items and the merged base's, never MM9's, whatever
    // "MM9 loot in MM6-MM8" says: the setting is MM6-MM8's (D-80). MM9 (dependencies: engine) keeps every world's.
    ItemTable table = loadTable({weightRow("1", 10), weightRow("3", 10), weightRow("8", 10)});
    table.setWorldDependencies({{"Xeen", {"mm6", "mm7", "mm8"}}});
    CHECK(table.lootPoolsForWorld("xeen") == std::vector<std::string>{"xeen", "engine"});
    CHECK(table.lootPoolsForWorld("mm9") == std::vector<std::string>{"mm9"});
    CHECK(table.lootPoolsForWorld("mm7") == std::vector<std::string>{"engine"});

    const StandardItemEnchantTable standardEnchants;
    const SpecialItemEnchantTable specialEnchants;
    std::mt19937 rng(3);
    Party party;
    party.setItemTable(&table);

    const auto rolled = [&](ItemGenerationMode mode, const std::string &world)
    {
        std::set<uint32_t> ids;
        for (int roll = 0; roll < 300; ++roll)
        {
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
                table, standardEnchants, specialEnchants,
                ItemGenerationRequest{.treasureLevel = 3, .mode = mode, .allowRareItems = false, .worldId = world},
                &party, rng);
            if (item)
            {
                ids.insert(item->objectDescriptionId);
            }
        }
        return ids;
    };

    CHECK(rolled(ItemGenerationMode::MonsterLoot, "xeen") == std::set<uint32_t>{1, 8});
    CHECK(rolled(ItemGenerationMode::ChestLoot, "xeen") == std::set<uint32_t>{1, 8});
    CHECK(rolled(ItemGenerationMode::Shop, "xeen") == std::set<uint32_t>{1, 8});
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm7") == std::set<uint32_t>{1});
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm9") == std::set<uint32_t>{1, 3, 8});
    CHECK(rolled(ItemGenerationMode::Shop, "mm9") == std::set<uint32_t>{3});
    party.setMm9LootInOlderWorlds(true);
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "xeen") == std::set<uint32_t>{1, 8});
    CHECK(rolled(ItemGenerationMode::ChestLoot, "xeen") == std::set<uint32_t>{1, 8});
    CHECK(rolled(ItemGenerationMode::Shop, "xeen") == std::set<uint32_t>{1, 8});
    // MM7 rolls every world's with it on (Xeen's own sword too; the real Xeen has no random equipment, U-1).
    CHECK(rolled(ItemGenerationMode::MonsterLoot, "mm7") == std::set<uint32_t>{1, 3, 8});
    // Without a party (no setting to read) Xeen keeps to its pools all the same.
    std::set<uint32_t> partyless;
    for (int roll = 0; roll < 300; ++roll)
    {
        const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(
            table, standardEnchants, specialEnchants,
            ItemGenerationRequest{
                .treasureLevel = 3, .mode = ItemGenerationMode::MonsterLoot, .allowRareItems = false,
                .worldId = "xeen"},
            nullptr, rng);
        if (item)
        {
            partyless.insert(item->objectDescriptionId);
        }
    }
    CHECK(partyless == std::set<uint32_t>{1, 8});
}

TEST_CASE("the installed worlds' loot pools follow their world.yml dependencies")
{
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    const ItemTable &table = data.getItemTable();

    CHECK(table.lootPoolsForWorld("mm7") == std::vector<std::string>{"engine"});

    if (isWorldPackageMounted(assets, "mm9"))
    {
        CHECK(table.lootPoolsForWorld("mm9") == std::vector<std::string>{"mm9"});
    }

    if (isWorldPackageMounted(assets, "xeen"))
    {
        CHECK(table.lootPoolsForWorld("xeen") == std::vector<std::string>{"xeen", "engine"});
    }
}

TEST_CASE("the installed worlds' shops stock no equipment from outside their pools")
{
    // MM6-MM8 (engine), Xeen (xeen, engine) and MM9 (mm9; its vendors load with MM9 active) shops on the real tables:
    // a weapon, armour or jewellery slot never holds another package's piece, plain or enchanted (D-80).
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(root, root / "assets_dev", Engine::AssetScaleTier::X1, "mm8"));
    const auto checkShops = [&assets](std::set<std::string> worlds)
    {
        if (worlds.erase("xeen") != 0 && isWorldPackageMounted(assets, "xeen"))
        {
            worlds.insert("xeen");
        }
        GameDataLoader data;
        REQUIRE(data.loadForHeadlessGameplay(assets));
        const ItemTable &table = data.getItemTable();
        Party party;
        party.setItemTable(&table);
        party.setItemEnchantTables(&data.getStandardItemEnchantTable(), &data.getSpecialItemEnchantTable());

        std::set<std::string> worldsWithStock;
        size_t houses = 0;
        size_t stockedModes = 0;
        for (const auto &[houseId, house] : data.getHouseTable().entries())
        {
            // MM9's vendors (house_vendors) are on no map: their package names the world, as their stock rolls do.
            const std::string world = house.worldId.empty() ? house.packageId : house.worldId;
            if (!worlds.contains(world))
            {
                continue;
            }

            ++houses;
            const std::vector<std::string> pools = table.lootPoolsForWorld(world);
            for (const HouseStockMode mode : {HouseStockMode::ShopStandard, HouseStockMode::ShopSpecial})
            {
                if (HouseServiceRuntime::slotCountForStockMode(house, mode) == 0)
                {
                    continue;
                }

                ++stockedModes;
                const std::vector<InventoryItem> &stock = HouseServiceRuntime::ensureStock(
                    party, table, data.getStandardItemEnchantTable(), data.getSpecialItemEnchantTable(), house, 0.0f,
                    mode);
                for (const InventoryItem &item : stock)
                {
                    const ItemDefinition *pDefinition = item.objectDescriptionId != 0
                        ? table.get(item.objectDescriptionId) : nullptr;
                    if (pDefinition == nullptr)
                    {
                        continue;
                    }

                    worldsWithStock.insert(world);
                    CHECK_MESSAGE(ItemGenerator::shopPoolAllows(*pDefinition, pools),
                        world << " house " << houseId << " (" << house.type << ") stocks "
                            << pDefinition->itemId << " " << pDefinition->name << " of " << pDefinition->packageId);
                }
            }
        }

        std::string stocked;
        for (const std::string &world : worldsWithStock)
        {
            stocked += world + " ";
        }
        CHECK_MESSAGE(worldsWithStock == worlds, "worlds with shop stock: " << stocked << "(" << houses << " houses, "
            << stockedModes << " stocks)");
    };

    checkShops({"mm6", "mm7", "mm8", "xeen"});

    if (isWorldPackageMounted(assets, "mm9"))
    {
        REQUIRE(assets.switchActiveWorld("mm9"));
        checkShops({"mm9"});
    }
}
