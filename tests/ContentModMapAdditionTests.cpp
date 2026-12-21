#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/MapAssetLoader.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

// The operations a content mod's additions file holds beyond decorations, entrances and actors
// (docs/plans/modding_finish/REVIEW_CONTENT.md, P9): chests, ground items and spawns, the ground's height, indoor
// maps found by sector, destinations that exist, entrance hints through the mod's catalogue; and a mod item's own icon
// and ground model (P7).
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

ContentModManifest additionMod(
    const std::string &id, const std::string &extra, const std::vector<std::pair<std::string, std::string>> &texts)
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);

    for (ContentModTableEntry &table : manifest->tables)
    {
        for (const auto &[path, text] : texts)
        {
            table.text = path == table.path ? text : table.text;
        }
    }

    for (ContentModMapEntry &map : manifest->maps)
    {
        for (const auto &[path, text] : texts)
        {
            map.operationsText = path == map.operationsPath ? text : map.operationsText;
        }
    }

    return *manifest;
}

std::string overlayOn(const std::string &map)
{
    const std::string stem = map.substr(0, map.find('.'));
    return "maps:\n  - {world: mm7, file: " + map + ", kind: overlay, operations: maps/" + stem + ".yml}\n";
}

std::string joined(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

// The problems the preflight finds in a mod that adds `operations` to `map`; empty when it passes.
std::string preflightProblems(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::string &map,
    const std::string &operations, const std::string &extra = "")
{
    const std::string stem = map.substr(0, map.find('.'));
    GameDataLoader loader;
    loader.setContentMods({additionMod("crimson", overlayOn(map) + extra, {{"maps/" + stem + ".yml", operations}})});
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(
        assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original, problems);
    CHECK(passed == problems.empty());
    return joined(problems);
}

// The game's assets (one asset file system at a time: PhysFS is the process's).
void mountShippedAssets(OpenYAMM::Engine::AssetFileSystem &assetFileSystem)
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assetFileSystem.initialize(
        sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm7"));
}

// A point on a floor of The Temple of the Moon (7d06.blv): its first spawn point.
const std::string TempleFloor = "[4224, -1536, 768]";
}

TEST_CASE("content mod map additions: chests, items and spawns are read, and what they lack is refused")
{
    const std::string text =
        "- {id: sea_chest, add: chest, decoration: bag01, at: [9100, -3300], facing: 45, items: [1, 1, 220],\n"
        "   level: 3, random_slots: 2, trapped: true}\n"
        "- {id: plain_chest, add: chest, decoration: bag01, at: [9200, -3300, 40], hint: Captain's Locker,\n"
        "   items: [2]}\n"
        "- {id: dropped_blade, add: item, item: 1, at: [9300, -3300]}\n"
        "- {id: goblin_camp, add: spawn, monster: Goblin, at: [9400, -3300], count: 3, radius: 128,\n"
        "   on_killed: {set_qbits: [140010]}}\n";
    std::string error;
    const std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(text, error);
    REQUIRE_MESSAGE(additions, error);
    REQUIRE(additions->size() == 4);

    const ContentModMapAddition &chest = additions->at(0);
    CHECK(chest.kind == ContentModMapAdditionChest);
    CHECK_FALSE(chest.hasZ);
    CHECK(chest.items == std::vector<uint32_t>{1, 1, 220});
    CHECK(chest.treasureLevel == 3);
    CHECK(chest.randomSlots == 2);
    CHECK(chest.trapped);
    CHECK(chest.hint == "Chest");
    CHECK(contentModMapAdditionNeedsEvent(chest));

    const ContentModMapAddition &locker = additions->at(1);
    CHECK(locker.hasZ);
    CHECK(locker.z == 40);
    CHECK(locker.hint == "Captain's Locker");
    CHECK(locker.treasureLevel == 0);
    CHECK(locker.randomSlots == 0);
    CHECK_FALSE(locker.trapped);

    const ContentModMapAddition &item = additions->at(2);
    CHECK(item.kind == ContentModMapAdditionItem);
    CHECK(item.items == std::vector<uint32_t>{1});
    CHECK_FALSE(contentModMapAdditionNeedsEvent(item));

    const ContentModMapAddition &spawn = additions->at(3);
    CHECK(spawn.kind == ContentModMapAdditionSpawn);
    CHECK(spawn.monster == "Goblin");
    CHECK(spawn.count == 3);
    CHECK(spawn.radius == 128);
    CHECK(spawn.onKilled.has_value());
    CHECK(contentModMapAdditionNeedsEvent(spawn));

    // A spawn alone takes the default radius and one monster.
    REQUIRE(parseContentModMapAdditions("- {id: s, add: spawn, monster: Goblin A, at: [0, 0, 0]}\n", error));
    CHECK(parseContentModMapAdditions("- {id: s, add: spawn, monster: Goblin A, at: [0, 0, 0]}\n", error)
              ->front().radius == ContentModSpawnDefaultRadius);

    const std::vector<std::pair<std::string, std::string>> refused = {
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0]}\n",
            "a chest holds items, random items of a level, or both"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], items: [1], random_slots: 2}\n",
            "random_slots needs a level"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], level: 7}\n", "level is a whole number from 1 to 6"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], items: [0]}\n", "items is a list of up to 30"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], items: [1], trapped: maybe}\n",
            "trapped is true or false"},
        {"- {id: a, add: chest, at: [0, 0, 0], items: [1]}\n", "decoration names a decoration"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], items: [1], to: {house: 2}}\n",
            "a chest has no to"},
        {"- {id: a, add: item, at: [0, 0, 0]}\n", "item is a whole number from 1 to 65535"},
        {"- {id: a, add: item, item: 1, at: [0, 0, 0], facing: 90}\n", "an item names its item"},
        {"- {id: a, add: item, item: 1, decoration: bag01, at: [0, 0, 0]}\n", "an item names its item"},
        {"- {id: a, add: spawn, at: [0, 0, 0]}\n", "a spawn names its monster"},
        {"- {id: a, add: spawn, monster: Goblin, at: [0, 0, 0], count: 0}\n", "count is a whole number from 1 to 16"},
        {"- {id: a, add: spawn, monster: Goblin, at: [0, 0, 0], count: 17}\n", "count is a whole number from 1 to 16"},
        {"- {id: a, add: spawn, monster: Goblin, at: [0, 0, 0], radius: 5000}\n",
            "radius is a whole number from 0 to 2048"},
        {"- {id: a, add: actor, monster: Goblin A, at: [0, 0, 0], count: 2}\n", "count belongs to a spawn"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0, 0, 0], items: [1]}\n", "items belongs to a chest"},
        {"- {id: a, add: chest, decoration: bag01, at: [0, 0, 0], items: [1], on_killed: {set_qbits: [1]}}\n",
            "on_killed belongs to an actor or a spawn"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0]}\n", "at is [x, y, z], or [x, y] for the ground's"},
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0], hint: Go, to: {map: out09.odm, at: [0, 0]}}\n",
            "to: to.at is [x, y, z]"},
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0], hint: Go, to: {map: out09.odm, "
            "at: [30000, 0, 0]}}\n", "to.at lies outside the terrain"},
        {"- {id: a, add: well, decoration: SHP, at: [0, 0, 0]}\n",
            "add is decoration, entrance, actor, chest, item, spawn or ambient_sound"},
    };

    for (const auto &[operations, expected] : refused)
    {
        error.clear();
        CAPTURE(operations);
        CHECK_FALSE(parseContentModMapAdditions(operations, error));
        CHECK_MESSAGE(textContains(error, expected), error);
    }
}

TEST_CASE("content mod map additions: a spawn's monsters stand round its point, of tiers fixed by its key")
{
    ContentModMapAddition spawn;
    spawn.kind = ContentModMapAdditionSpawn;
    spawn.x = 1000;
    spawn.y = 2000;
    spawn.count = 3;
    spawn.radius = 100;
    const std::vector<std::array<int, 2>> points = contentModAdditionPoints(spawn);
    REQUIRE(points.size() == 3);
    CHECK(points[0] == std::array<int, 2>{1000, 2000});
    CHECK(points[1] == std::array<int, 2>{1100, 2000});
    CHECK(points[2] == std::array<int, 2>{900, 2000});

    // An actor and the others stand at their point.
    ContentModMapAddition actor = spawn;
    actor.kind = ContentModMapAdditionActor;
    CHECK(contentModAdditionPoints(actor) == std::vector<std::array<int, 2>>{{1000, 2000}});

    // The same key gives the same tiers at every load; over many they are mostly A, some B, few C.
    std::vector<int> counts(3, 0);

    for (size_t index = 0; index < 200; ++index)
    {
        const char tier = contentModSpawnTier("crimson", "camp", index);
        CHECK(tier == contentModSpawnTier("crimson", "camp", index));
        REQUIRE((tier >= 'A' && tier <= 'C'));
        ++counts[size_t(tier - 'A')];
    }

    CHECK(counts[0] > counts[1]);
    CHECK(counts[1] > counts[2]);
    CHECK(counts[2] > 0);
}

TEST_CASE("content mod map additions: chests open their chests and every hint reads from the mod's catalogue")
{
    std::string error;
    const std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(
        "- {id: ferry, add: entrance, decoration: dec04, at: [0, 0, 0], hint: Ferry, to: {house: 2}}\n"
        "- {id: sea_chest, add: chest, decoration: bag01, at: [0, 0], items: [1]}\n"
        "- {id: locker, add: chest, decoration: bag01, at: [0, 0], hint: Locker, level: 2}\n"
        "- {id: camp, add: spawn, monster: Goblin, at: [0, 0], count: 2, on_killed: {set_qbits: [140010]}}\n",
        error);
    REQUIRE_MESSAGE(additions, error);
    ContentModMapAdditionSet set;
    set.mod = "crimson";
    set.additions = *additions;
    set.map = "out09.odm";
    std::vector<ContentModMapAdditionSet> sets = {set};
    REQUIRE(numberContentModMapAdditions(sets).empty());
    CHECK(sets[0].eventIds == std::vector<uint16_t>{62000, 62001, 62002, 62003});
    CHECK(sets[0].groupIds == std::vector<uint32_t>{0, 0, 0, ContentModMapGroupFirst});

    const std::string lua = contentModMapAdditionsLua(sets, 20);
    CAPTURE(lua);
    CHECK(textContains(lua, "RegisterEvent(62000, _ModText(\"crimson\", \"map_addition:out09/ferry.hint\", \"Ferry\"), "
        "function()\n    evt.EnterHouse(2)\nend, _ModText(\"crimson\", \"map_addition:out09/ferry.hint\", "
        "\"Ferry\"))"));
    // The map's own chests run to 19: the additions' are 20 and 21, in order.
    CHECK(textContains(lua, "RegisterEvent(62001, _ModText(\"crimson\", \"map_addition:out09/sea_chest.hint\", "
        "\"Chest\"), function()\n    evt.OpenChest(20)\nend"));
    CHECK(textContains(lua, "map_addition:out09/locker.hint\", \"Locker\"), function()\n    evt.OpenChest(21)\nend"));
    // A spawn's QBits wait for the last of its monsters.
    CHECK(textContains(lua, "if not evt.CheckMonstersKilled(ActorKillCheck.Group, "
        + std::to_string(ContentModMapGroupFirst) + ", 0, false) then"));
    CHECK(textContains(lua, "SetQBit(QBit(140010))"));
    CHECK(contentModMapAdditionHintContext("7D06.blv", "x") == "map_addition:7D06/x.hint");
}

TEST_CASE("content mod map additions: the loader checks the items, monsters, terrain and sectors they name")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    mountShippedAssets(assetFileSystem);

    // On the outdoor map: a chest, an item and a family spawn of the game pass.
    CHECK(preflightProblems(assetFileSystem, "out09.odm",
              "- {id: sea_chest, add: chest, decoration: bag01, at: [9100, -3300], items: [1], level: 2}\n"
              "- {id: blade, add: item, item: 1, at: [9300, -3300]}\n"
              "- {id: camp, add: spawn, monster: Goblin, at: [9400, -3300], count: 3}\n")
              .empty());

    // An item no table has, a family no table has, a point beyond the terrain (each check stops the load).
    const std::string item = preflightProblems(assetFileSystem, "out09.odm",
        "- {id: sea_chest, add: chest, decoration: bag01, at: [9100, -3300], items: [64999]}\n");
    CHECK_MESSAGE(textContains(item, "addition sea_chest (line 1): no item has the number 64999"), item);
    const std::string monster = preflightProblems(assetFileSystem, "out09.odm",
        "- {id: camp, add: spawn, monster: Moon Wraith, at: [9400, -3300]}\n");
    CHECK_MESSAGE(textContains(monster, "no monster or family has the picture or name 'Moon Wraith'"), monster);
    const std::string far = preflightProblems(assetFileSystem, "out09.odm",
        "- {id: far, add: decoration, decoration: bag01, at: [23000, 0]}\n");
    CHECK_MESSAGE(textContains(far, "crimson maps/out09.yml:1: [23000, 0] lies outside the terrain"), far);

    // On a shipped indoor map: a point on its floor passes, with its z; one in no sector and one without z do not.
    CHECK(preflightProblems(assetFileSystem, "7d06.blv",
              "- {id: altar_chest, add: chest, decoration: bag01, at: " + TempleFloor + ", items: [1]}\n"
              "- {id: acolytes, add: spawn, monster: Goblin A, at: " + TempleFloor + ", count: 2, radius: 64}\n")
              .empty());
    const std::string indoor = preflightProblems(assetFileSystem, "7d06.blv",
        "- {id: lost, add: decoration, decoration: bag01, at: [30000, 30000, 0]}\n"
        "- {id: flat, add: decoration, decoration: bag01, at: [4224, -1536]}\n");
    CHECK_MESSAGE(textContains(indoor, "crimson maps/7d06.yml:1: [30000, 30000, 0] lies in no sector of 7d06.blv"),
        indoor);
    CHECK_MESSAGE(textContains(indoor, "crimson maps/7d06.yml:2: an addition to an indoor map gives its height"),
        indoor);

    // An entrance into an indoor map arrives on its floor.
    CHECK(preflightProblems(assetFileSystem, "out09.odm",
              "- {id: door, add: entrance, decoration: bag01, at: [9100, -3300], hint: Temple, to: {map: 7d06.blv, "
              "at: " + TempleFloor + "}}\n")
              .empty());
    const std::string destination = preflightProblems(assetFileSystem, "out09.odm",
        "- {id: door, add: entrance, decoration: bag01, at: [9100, -3300], hint: Temple, to: {map: 7d06.blv, "
        "at: [30000, 30000, 0]}}\n");
    CHECK_MESSAGE(textContains(destination, "the entrance leads to [30000, 30000, 0], which lies in no sector of "
        "7d06.blv"), destination);
}

TEST_CASE("content mod map additions: an indoor map's additions are its entities, actors, chests and items")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    mountShippedAssets(assetFileSystem);
    GameDataLoader loader;
    loader.setContentMods({additionMod("crimson", overlayOn("7d06.blv"), {{"maps/7d06.yml",
        "- {id: altar_chest, add: chest, decoration: bag01, at: " + TempleFloor + ", items: [1, 2], level: 2}\n"
        "- {id: blade, add: item, item: 1, at: [4300, -1536, 768]}\n"
        "- {id: acolytes, add: spawn, monster: Goblin, at: " + TempleFloor + ", count: 3, radius: 64,\n"
        "   on_killed: {set_qbits: [140010]}}\n"}})});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const std::vector<ContentModMapAdditionSet> &sets = loader.contentMapAdditions("7d06.blv");
    REQUIRE(sets.size() == 1);
    const uint32_t group = sets[0].groupIds[2];
    CHECK(group == ContentModMapGroupFirst);
    REQUIRE(sets[0].actorMonsterIds[2].size() == 3);

    const MapStatsEntry *pTemple = loader.getMapStats().findByFileName("7d06.blv");
    REQUIRE(pTemple != nullptr);
    MapCompanionLoadOptions options;
    options.pContentAdditions = &sets;
    const std::optional<MapAssetInfo> map = MapAssetLoader().load(assetFileSystem, *pTemple,
        loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay, options);
    REQUIRE(map);
    REQUIRE(map->indoorMapData);
    REQUIRE(map->indoorMapDeltaData);
    REQUIRE(map->itemSourceData);

    // The chest: an entity with its event, a container after the map's own chests.
    const IndoorEntity &chestEntity = map->indoorMapData->entities.back();
    CHECK(chestEntity.name == "bag01");
    CHECK(chestEntity.eventIdSecondary == sets[0].eventIds[0]);
    CHECK(map->indoorMapDeltaData->decorationFlags.size() == map->indoorMapData->entities.size());
    const MapLootContainerSource &container = map->itemSourceData->lootContainers.back();
    CHECK(container.sourceId == "mod:crimson/altar_chest");
    CHECK(container.containerId == map->contentModFirstChest);
    CHECK(container.containerId >= map->indoorMapDeltaData->chests.size());
    REQUIRE(container.fixedItems.size() == 2);
    CHECK(container.fixedItems[1].itemId == 2);
    CHECK(container.randomTreasureLevel == 2);

    // The item, taken once by its key.
    const MapWorldItemSource &item = map->itemSourceData->worldItems.back();
    CHECK(item.sourceId == "mod:crimson/blade");
    CHECK(item.itemId == 1);

    // The spawn: three goblins of the family in the kill hook's group, each in a sector of the temple.
    size_t goblins = 0;

    for (const MapDeltaActor &actor : map->indoorMapDeltaData->actors)
    {
        if (actor.group == group)
        {
            ++goblins;
            CHECK((actor.monsterId >= 271 && actor.monsterId <= 273));
            CHECK(actor.sectorId > 0);
        }
    }

    CHECK(goblins == 3);

    // The handler opens the container the map load gave the chest.
    const std::string lua = contentModMapAdditionsLua(sets, map->contentModFirstChest);
    CHECK(textContains(lua, "evt.OpenChest(" + std::to_string(map->contentModFirstChest) + ")"));
}

namespace
{
const std::string ArtModId = "glint";

// A mod folder of its own in a temporary folder, with a copy of a shipped icon and a shipped item model as its own
// art, mounted as a private mod.
class ItemArtFixture
{
public:
    ItemArtFixture()
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot =
            std::filesystem::temp_directory_path() / ("openyamm_content_item_art_" + std::to_string(tickCount));
        const std::filesystem::path icons = m_modsRoot / ArtModId / "assets" / "icons_x2";
        std::filesystem::create_directories(icons);
        std::filesystem::copy_file(m_sourceRoot / "assets_dev" / "engine" / "icons_x2" / "2haxe1.png",
            icons / "glint_axe.png");
        std::filesystem::copy_file(m_sourceRoot / "assets_dev" / "engine" / "icons_x2" / "2haxe2.png",
            icons / "glint_bare.png");
    }

    ~ItemArtFixture()
    {
        std::filesystem::remove_all(m_modsRoot);
    }

    // The mod with these items rows, item_models file (none when empty) and extra icon files, mounted.
    ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::string &rows,
        const std::string &itemModels = "", const std::vector<std::string> &extraIcons = {})
    {
        for (const std::string &icon : extraIcons)
        {
            std::filesystem::copy_file(m_sourceRoot / "assets_dev" / "engine" / "icons_x2" / "2haxe3.png",
                m_modsRoot / ArtModId / "assets" / "icons_x2" / icon,
                std::filesystem::copy_options::overwrite_existing);
        }

        std::vector<std::string> files = {"tables/items.yml"};
        std::string bindings;

        if (!itemModels.empty())
        {
            writeContentModTestFile(m_modsRoot / ArtModId / "world_items" / "items.yml", itemModels);
            files.push_back("world_items/items.yml");
            bindings = "bindings:\n  - {kind: item_models, file: world_items/items.yml}\n";
        }

        writeContentModTestFile(m_modsRoot / ArtModId / "tables" / "items.yml", rows);
        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_modsRoot;
        REQUIRE(assetFileSystem.initialize(m_sourceRoot, m_sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods({{ArtModId, files, {"assets"}}}));
        ContentModManifest manifest = additionMod(ArtModId,
            "idRanges:\n  items: {begin: 14101, end: 14109}\ntables:\n  - {table: items, append: tables/items.yml}\n"
                + bindings,
            {{"tables/items.yml", rows}});
        return manifest;
    }

private:
    std::filesystem::path m_sourceRoot = OPENYAMM_SOURCE_DIR;
    std::filesystem::path m_modsRoot;
};
}

TEST_CASE("content mod item art: a mod item's own icon and ground model, a satchel without one, and what is refused")
{
    ItemArtFixture fixture;
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::string rows = "- {number: 14101, picture: glint_axe, name: Glint Axe, equip_stat: Weapon}\n"
                             "- {number: 14102, picture: glint_bare, name: Bare Glint, equip_stat: Weapon}\n"
                             "- {number: 14103, picture: 2haxe1, name: Plain Axe, equip_stat: Weapon}\n";
    const std::string models = "schema: openyamm.itemModels.v1\nitems:\n"
                               "  - {icon: glint_axe, model: engine/world_items/models/item_2haxe1.glb, length: 120, "
                               "bounds: [-20, -60, 0, 20, 60, 8]}\n";
    const ContentModManifest mod = fixture.mount(assetFileSystem, rows, models);

    // The game's icon names find the game's file; the mod's own name finds the mod's.
    OpenYAMM::Engine::DirectoryAssetPathCache directories;
    OpenYAMM::Engine::AssetPathLookupCache paths;
    const std::optional<std::string> own =
        OpenYAMM::Engine::findImageAssetPath(assetFileSystem, "Data/icons", "glint_axe", directories, paths);
    REQUIRE(own);
    CHECK(textContains(*own, "@mods/glint/assets/icons_x2/glint_axe.png"));
    const std::optional<std::string> shipped =
        OpenYAMM::Engine::findImageAssetPath(assetFileSystem, "Data/icons", "2haxe1", directories, paths);
    REQUIRE(shipped);
    CHECK_FALSE(textContains(*shipped, "@mods"));

    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assetFileSystem), joined(loader.contentModProblems()));
    const ItemTable &items = loader.getItemTable();
    REQUIRE(items.get(14101) != nullptr);
    CHECK(textContains(items.get(14101)->iconVirtualPath, "@mods/glint/"));
    CHECK(items.get(14101)->inventoryWidth >= 1);
    // Its bound model, from the game's files; the bare one lies as the loot satchel; the one with the game's icon
    // takes the game's model of that icon.
    CHECK(items.groundModel(14101).model == "engine/world_items/models/item_2haxe1.glb");
    CHECK(items.groundModel(14101).length == doctest::Approx(120.0f));
    CHECK(items.groundModel(14102).model == lootBagModelBinding().model);
    REQUIRE(items.get(1) != nullptr);
    CHECK(items.hasGroundModel(14103));
    CHECK(items.groundModel(14103).model != missingItemModelBinding().model);
}

TEST_CASE("content mod item art: picture patches check the new icon and use the unbound model fallback")
{
    ItemArtFixture fixture;
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::string patch = "- target: engine:item/1\n  expect: {picture: item001}\n  set: {picture: ";
    ContentModManifest mod = fixture.mount(assets, patch + "glint_bare}\n");
    mod.tables.front().operation = ContentModOperation::Patch;
    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assets), joined(loader.contentModProblems()));
    CHECK(loader.getItemTable().groundModel(1).model == lootBagModelBinding().model);

    mod.tables.front().text = patch + "glint_missing}\n";
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    CHECK_FALSE(loader.preflightContentMods(assets, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK(textContains(joined(problems), "item 1: its picture 'glint_missing'"));
}

TEST_CASE("content mod item art: a mod icon without the mod's name, a picture no icon has and a foreign binding")
{
    // Refused: a mod icon named like the game's or without the mod's prefix, a picture no icon has, a binding of an
    // icon that is not the mod's, a model that is not there.
    ItemArtFixture refusedFixture;
    OpenYAMM::Engine::AssetFileSystem refusedAssets;
    const ContentModManifest refusedMod = refusedFixture.mount(refusedAssets,
        "- {number: 14101, picture: glint_axe, name: Glint Axe, equip_stat: Weapon}\n"
        "- {number: 14104, picture: glint_nothing, name: Nothing, equip_stat: Weapon}\n",
        "schema: openyamm.itemModels.v1\nitems:\n"
        "  - {icon: 2haxe1, model: engine/world_items/models/item_2haxe1.glb, length: 120, "
        "bounds: [-20, -60, 0, 20, 60, 8]}\n"
        "  - {icon: glint_bare, model: assets/models/none.glb, length: 120, bounds: [-20, -60, 0, 20, 60, 8]}\n",
        {"2haxe2.png", "axe.png", "foreign.oytex"});
    GameDataLoader refused;
    refused.setContentMods({refusedMod});
    CHECK_FALSE(refused.loadCommonForGameplay(refusedAssets));
    const std::string problems = joined(refused.contentModProblems());
    CAPTURE(problems);
    CHECK(textContains(problems, "glint assets/icons_x2/2haxe2.png: a mod's icon is named for the mod"));
    CHECK(textContains(problems, "glint assets/icons_x2/axe.png: a mod's icon is named for the mod"));
    CHECK(textContains(problems, "glint assets/icons_x2/foreign.oytex: a mod's icon is named for the mod"));
    CHECK(textContains(problems, "item 14104: its picture 'glint_nothing' is no icon of the game or of the mod: "
        "ship it as assets/icons/glint_nothing.png"));
    CHECK(textContains(problems, "icon 2haxe1: a mod binds models to its own icons only"));
    CHECK(textContains(problems, "icon glint_bare: the model assets/models/none.glb is no .glb file"));

    // The short preflight must also catch bad icons before activation when the mod contributes no items.
    refused.setContentMods({additionMod(ArtModId, "", {})});
    std::vector<std::string> iconProblems;
    CHECK_FALSE(refused.preflightContentMods(refusedAssets, standardRulesetDefinition(), AdventureScenario::Original,
        iconProblems));
    CHECK(textContains(joined(iconProblems), "foreign.oytex: a mod's icon is named for the mod"));
}
