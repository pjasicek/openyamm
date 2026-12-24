#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/ModFileRules.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModSelection.h"
#include "game/content/NamedMods.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/data/GameDataRepository.h"
#include "game/rules/maw/MawRules.h"
#include "game/items/ItemGenerator.h"
#include "game/maps/SaveGame.h"
#include "game/SpriteObjectDefs.h"
#include "game/items/ItemRuntime.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/tables/ItemTable.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <optional>
#include <random>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

// The loader's wiring of content mods (docs/plans/modding_finish/REVIEW_ENGINE.md, WP3): mod items placed only and
// of their mod's package, item_effects, kill credits on a mod's own map, the house rule check, additions to a required
// mod's map (B3) and event clashes found at preflight (B15).
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

ContentModManifest loaderMod(
    const std::string &id,
    const std::string &extra,
    const std::vector<std::pair<std::string, std::string>> &files = {})
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);

    for (ContentModTableEntry &table : manifest->tables)
    {
        for (const auto &[path, text] : files)
        {
            table.text = path == table.path ? text : table.text;
        }
    }

    for (ContentModMapEntry &map : manifest->maps)
    {
        for (const auto &[path, text] : files)
        {
            map.operationsText = path == map.operationsPath ? text : map.operationsText;
        }
    }

    return *manifest;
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

// The problems of a preflight under Standard that is expected to fail.
std::string refusal(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const ContentModManifest &mod)
{
    GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    CHECK_FALSE(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    return joined(problems);
}

const std::string ItemManifest =
    "idRanges:\n"
    "  items: {begin: 14001, end: 14099}\n"
    "tables:\n"
    "  - {table: items, append: tables/items.yml}\n";

const std::string ItemRows =
    "- {number: 14001, picture: item001, name: Blood Moon Relic, value: 5000, equip_stat: Ring, material: relic}\n"
    "- {number: 14002, picture: item001, name: Blood Seal, value: 50, equip_stat: Misc, content_flags: QuestItem}\n";
}

TEST_CASE("content mod relic never rolls, and a mod item is its mod's package")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));

    GameDataLoader loader;
    loader.setContentMods({loaderMod("isle", ItemManifest, {{"tables/items.yml", ItemRows}})});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const ItemTable &items = loader.getItemTable();
    const ItemDefinition *pRelic = items.get(14001);
    const ItemDefinition *pSeal = items.get(14002);
    REQUIRE(pRelic != nullptr);
    REQUIRE(pSeal != nullptr);

    // Placed only: NoRandom is added, the mod's own flags are kept; the package is the mod's.
    CHECK(pRelic->hasContentFlag("NoRandom"));
    CHECK(ItemRuntime::isUniquelyGeneratedRareItem(*pRelic));
    CHECK(pSeal->hasContentFlag("QuestItem"));
    CHECK(pSeal->hasContentFlag("NoRandom"));
    CHECK(pRelic->packageId == "isle");
    CHECK(pSeal->packageId == "isle");
    CHECK(items.get(1)->packageId == "engine");
    // A save that holds one needs the mod at its save schema (collectRequiredContentPackages).
    REQUIRE(loader.getLoadedContentPackageSchemas().contains("isle"));
    CHECK(loader.getLoadedContentPackageSchemas().at("isle") == 1);

    GameSaveData save;
    const auto &schemas = loader.getLoadedContentPackageSchemas();
    std::string validation;
    save.party.waitingGivenItems.emplace_back().objectDescriptionId = 14002;
    CHECK(collectRequiredContentPackages(save, items, loader.getHouseTable(), schemas).contains("isle"));
    CHECK_FALSE(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));
    save.sourceSaveVersion = 237;
    CHECK(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));
    save.party.waitingGivenItems.front().objectDescriptionId = 15000;
    CHECK_FALSE(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));
    save.party.waitingGivenItems.clear();
    auto &drop = save.indoorSceneStates["castle.blv"].mapDeltaData.emplace().spriteObjects.emplace_back();
    drop.heldItem.emplace().objectDescriptionId = 14001;
    CHECK(collectRequiredContentPackages(save, items, loader.getHouseTable(), schemas).contains("isle"));
    drop.heldItem->objectDescriptionId = 15000;
    CHECK_FALSE(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));

    drop.heldItem.reset();
    writeSpriteObjectContainedItemPayload(drop.rawContainingItem, 14001);
    CHECK(collectRequiredContentPackages(save, items, loader.getHouseTable(), schemas).contains("isle"));
    drop.attributes = SpriteAttrRemoved;
    CHECK_FALSE(collectRequiredContentPackages(save, items, loader.getHouseTable(), schemas).contains("isle"));

    const auto checkLoot = [&](uint32_t &itemId)
    {
        itemId = 15000;
        CHECK_FALSE(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));
        itemId = 14001;
        CHECK(validateRequiredContentPackages(save, items, loader.getHouseTable(), schemas, validation));
        CHECK(collectRequiredContentPackages(save, items, loader.getHouseTable(), schemas).contains("isle"));
        itemId = 0;
    };
    auto &scene = save.indoorSceneStates.at("castle.blv");
    checkLoot(scene.mapDeltaData->actors.emplace_back().carriedItemId);
    checkLoot(scene.eventRuntimeState.emplace().actorExtraItemOverrides[1].emplace_back());
    checkLoot(scene.worldRuntime.mapActorRevealedLoot.emplace_back().emplace().items.emplace_back()
        .item.objectDescriptionId);
    auto &outside = save.outdoorWorldStates["out09.odm"];
    checkLoot(outside.mapActors.emplace_back().specialItemId);
    checkLoot(outside.eventRuntimeState.emplace().actorExtraItemOverrides[0].emplace_back());
    checkLoot(outside.mapActorRevealedLoot.emplace_back().emplace().items.emplace_back().item.objectDescriptionId);

    // A shipped artifact that random rare loot can give, as the control.
    uint32_t shippedRelic = 0;

    for (const ItemDefinition &entry : items.entries())
    {
        if (entry.itemId != 0 && entry.itemId < 14001 && ItemRuntime::isUniquelyGeneratedRareItem(entry)
            && !entry.hasContentFlag("NoRandom") && entry.equipStat != "Implant" && entry.availableInWorld("mm7"))
        {
            shippedRelic = entry.itemId;
            break;
        }
    }

    REQUIRE(shippedRelic != 0);
    ItemGenerationRequest request;
    request.treasureLevel = 6;
    request.mode = ItemGenerationMode::ChestLoot;
    request.rareItemsOnly = true;
    request.worldId = "mm7";
    const auto rolls = [&](uint32_t itemId)
    {
        for (uint32_t seed = 0; seed < 200; ++seed)
        {
            std::mt19937 rng(seed);
            const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(items,
                loader.getStandardItemEnchantTable(), loader.getSpecialItemEnchantTable(), request, nullptr, rng,
                [itemId](const ItemDefinition &entry) { return entry.itemId == itemId; });

            if (item && item->objectDescriptionId == itemId)
            {
                return true;
            }
        }

        return false;
    };

    CHECK(rolls(shippedRelic));
    CHECK_FALSE(rolls(14001));
}

TEST_CASE("a save drops undefined items from its maps and still refuses one the party holds")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    GameDataLoader loader;
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const ItemTable &items = loader.getItemTable();
    REQUIRE(items.get(4004) == nullptr);
    GameSaveData save;
    std::string error;
    const auto loads = [&]()
    {
        return validateRequiredContentPackages(
            save, items, loader.getHouseTable(), loader.getLoadedContentPackageSchemas(), error);
    };

    // Indoors: a carrier, a corpse, an event's gifts and the floor, each beside an item that exists.
    IndoorSceneRuntime::Snapshot &scene = save.indoorSceneStates["castle.blv"];
    MapDeltaData &map = scene.mapDeltaData.emplace();
    map.actors.resize(2);
    map.actors[0].carriedItemId = 4004;
    map.actors[1].carriedItemId = 1;
    map.spriteObjects.resize(3);
    writeSpriteObjectContainedItemPayload(map.spriteObjects[0].rawContainingItem, 4004);
    writeSpriteObjectContainedItemPayload(map.spriteObjects[1].rawContainingItem, 1);
    map.spriteObjects[2].heldItem.emplace().objectDescriptionId = 4004;
    auto &corpse = scene.worldRuntime.mapActorCorpseViews.emplace_back().emplace();
    corpse.items.resize(3);
    corpse.items[0].item.objectDescriptionId = 4004;
    corpse.items[1].item.objectDescriptionId = 1;
    corpse.items[2].isGold = true;
    EventRuntimeState &events = scene.eventRuntimeState.emplace();
    events.actorItemOverrides = {{0, 4004}, {1, 1}};
    events.actorExtraItemOverrides[0] = {4004, 1};

    // Outdoors: a carrier and the ground.
    OutdoorWorldRuntime::Snapshot &outside = save.outdoorWorldStates["out09.odm"];
    outside.mapActors.emplace_back().specialItemId = 4004;
    outside.worldItems.resize(2);
    outside.worldItems[0].item.objectDescriptionId = 4004;
    outside.worldItems[1].item.objectDescriptionId = 1;
    save.party.campaign.npcItemOverrides[7] = 4004;

    CHECK_FALSE(loads());
    CHECK(error == "save references missing item definition 4004");
    const std::vector<std::string> lines = dropUndefinedWorldItems(save, items);
    CHECK(lines.size() == 8);
    CHECK(std::find(lines.begin(), lines.end(), "castle.blv: monster 0 carries item 4004, which no items table "
        "defines; it was removed") != lines.end());
    CHECK_MESSAGE(loads(), error);

    // The items that exist stay where they were.
    CHECK(map.actors[0].carriedItemId == 0);
    CHECK(map.actors[1].carriedItemId == 1);
    CHECK((map.spriteObjects[0].attributes & SpriteAttrRemoved) != 0);
    CHECK((map.spriteObjects[1].attributes & SpriteAttrRemoved) == 0);
    CHECK((map.spriteObjects[2].attributes & SpriteAttrRemoved) != 0);
    REQUIRE(corpse.items.size() == 2);
    CHECK(corpse.items[0].item.objectDescriptionId == 1);
    CHECK(corpse.items[1].isGold);
    CHECK(events.actorItemOverrides == std::unordered_map<uint32_t, uint32_t>{{1, 1}});
    CHECK(events.actorExtraItemOverrides[0] == std::vector<uint32_t>{1});
    CHECK(outside.mapActors[0].specialItemId == 0);
    REQUIRE(outside.worldItems.size() == 1);
    CHECK(outside.worldItems[0].item.objectDescriptionId == 1);
    CHECK(save.party.campaign.npcItemOverrides[7] == 0);
    CHECK(dropUndefinedWorldItems(save, items).empty());

    // What the party dropped or holds is its own: never taken, and the load is refused as before.
    outside.worldItems[0].item.objectDescriptionId = 4004;
    outside.worldItems[0].attributes = SpriteAttrDroppedByPlayer;
    map.spriteObjects[1].attributes = SpriteAttrDroppedByPlayer;
    writeSpriteObjectContainedItemPayload(map.spriteObjects[1].rawContainingItem, 4004);
    CHECK(dropUndefinedWorldItems(save, items).empty());
    CHECK_FALSE(loads());
    outside.worldItems.clear();
    map.spriteObjects.clear();
    CHECK_MESSAGE(loads(), error);
    save.party.waitingGivenItems.emplace_back().objectDescriptionId = 4004;
    CHECK(dropUndefinedWorldItems(save, items).empty());
    CHECK_FALSE(loads());
}

TEST_CASE("content mod item_effects give signed bonuses to a mod's own item and refuse a foreign item")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string manifest = ItemManifest + "  - {table: item_effects, append: tables/effects.yml}\n";
    const auto withEffects = [&](const std::string &effects)
    {
        return loaderMod("isle", manifest, {{"tables/items.yml", ItemRows}, {"tables/effects.yml", effects}});
    };

    GameDataLoader loader;
    loader.setContentMods({withEffects(
        "- {item_id: 14001, might: 5, luck: -3, armor_class: 2, fire_resistance: -10, skill_bonuses: \"Sword:2\"}\n")});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    const ItemDefinition *pRelic = loader.getItemTable().get(14001);
    REQUIRE(pRelic != nullptr);
    CHECK(pRelic->effectProfile == "isle:item_effect/14001");
    CHECK(pRelic->contentEffect.might == 5);
    CHECK(pRelic->contentEffect.luck == -3);
    CHECK(pRelic->contentEffect.armorClass == 2);
    CHECK(pRelic->contentEffect.fireResistance == -10);
    CHECK(pRelic->contentEffect.skillBonuses.size() == 1);
    // The item without a row has no profile.
    CHECK(loader.getItemTable().get(14002)->effectProfile.empty());

    // A shipped item, and a number of the mod's range that it adds no item under.
    CHECK(textContains(refusal(assetFileSystem, withEffects("- {item_id: 1, might: 5}\n")),
        "item_effects 1: the item is not one the mod adds"));
    CHECK(textContains(refusal(assetFileSystem, withEffects("- {item_id: 14050, might: 5}\n")),
        "item_effects 14050: the item is not one the mod adds"));
    // A skill bonus the game cannot read refuses the mod instead of failing the load silently.
    CHECK(textContains(refusal(assetFileSystem, withEffects("- {item_id: 14001, skill_bonuses: \"Sword\"}\n")),
        "item_effects: item 14001: invalid skill bonus token 'Sword'"));
}

TEST_CASE("content mod saves: validation leaves the running MAW map and script flags alone")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem files;
    REQUIRE(files.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string a = "idRanges: {qbits: {begin: 142101, end: 142109}, player_bits: {begin: 20000, end: 20009}}";
    const std::string b = "idRanges: {qbits: {begin: 142201, end: 142209}, player_bits: {begin: 21000, end: 21009}}";
    GameDataLoader loader;
    loader.setContentMods({loaderMod("isle", a), loaderMod("lamp", b)});
    REQUIRE(loader.loadCommonForGameplay(files));
    GameDataRepository tables;
    tables.bindTables(loader);
    GameSaveData save;
    save.mapFileName = "out09.odm";
    save.party.campaign.questBits.insert(142101);
    save.party.members.emplace_back().playerBits.insert(21001);
    save.party.adventurersInnMembers.emplace_back().character.playerBits.insert(20001);
    save.contentMods = tables.contentModSaveRecord(save);
    CHECK(save.contentMods.owners.size() == 3);
    CHECK(contentModSaveRecordProblem(save.contentMods).empty());

    MawRules live(RulesetOptions{}, MawMapLevels{});
    live.setCurrentMap("out01.odm");
    std::vector<std::string> problems;
    const GameRules &previous = boundGameRules();
    bindGameRules(&live.gameRules());
    const bool ready = loader.preflightContentMods(files, standardRulesetDefinition(), AdventureScenario::Original,
        problems, &save);
    bindGameRules(&previous);
    CHECK_MESSAGE(ready, joined(problems));
    CHECK(live.currentMap() == "out01.odm");
    CHECK(live.lastOutdoorMap() == "out01.odm");

    ContentModManifest first = loaderMod("isle", b);
    ContentModManifest second = loaderMod("lamp", a);
    for (auto *pMod : {&first, &second})
    {
        pMod->compatibleFrom = pMod->version;
        pMod->versionText = "1.1";
        pMod->version = *parseContentModVersion("1.1");
        pMod->apiMinor = 1;
    }
    loader.setContentMods({first, second});
    const auto now = tables.contentModSaveRecord(save);
    REQUIRE(contentModUpgradeAvailable(save.contentMods.mods, now.mods, loader.contentMods()));
    for (const auto &owner : save.contentMods.owners)
    {
        ContentModSaveRecord one = save.contentMods;
        one.owners = {owner};
        CHECK_FALSE(contentModSaveMismatch(one, now, loader.contentMods()).empty());
    }
}

TEST_CASE("content mod house type_index names an existing stock rule")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const auto houseMod = [](const std::string &houses)
    {
        return loaderMod("isle", "idRanges:\n  houses: {begin: 2001, end: 2099}\n"
            "tables:\n  - {table: houses, append: tables/houses.yml}\n", {{"tables/houses.yml", houses}});
    };

    // A weapon shop that reuses the first stock row, and a plain house: both pass.
    GameDataLoader loader;
    loader.setContentMods({houseMod("- {number: 2001, type: Weapon Shop, type_index: 1, name: Crimson Blades, "
        "map: 1}\n- {number: 2002, type: House, name: Vela's Hut, map: 1}\n")});
    std::vector<std::string> problems;
    CHECK(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK_MESSAGE(problems.empty(), joined(problems));

    CHECK(textContains(refusal(assetFileSystem,
        houseMod("- {number: 2001, type: Weapon Shop, type_index: 1, price_multiplier: 5.5, name: Blades, map: 1}\n")),
        "price_multiplier must be at most 5"));

    // Up to 5 a fraction passes, and the game's prices use it.
    GameDataLoader fractional;
    fractional.setContentMods({houseMod("- {number: 2001, type: Weapon Shop, type_index: 1, name: Blades, map: 1, "
        "price_multiplier: 4.5, skill_price_multiplier: 1.25}\n")});
    REQUIRE(fractional.loadCommonForGameplay(assetFileSystem));
    CHECK_MESSAGE(fractional.contentModProblems().empty(), joined(fractional.contentModProblems()));
    REQUIRE(fractional.getHouseTable().get(2001) != nullptr);
    CHECK(fractional.getHouseTable().get(2001)->priceMultiplier == doctest::Approx(4.5));
    CHECK(fractional.getHouseTable().get(2001)->skillPriceMultiplier == doctest::Approx(1.25));

    // A row that no section of its type has.
    const std::string refused = refusal(assetFileSystem,
        houseMod("- {number: 2001, type: Weapon Shop, type_index: 999, name: Crimson Blades, map: 1}\n"));
    CHECK_MESSAGE(textContains(refused, "house 2001 (Weapon Shop): type_index 999 names no row of house_rules.txt's "
        "Weapon shops Standart section"), refused);
    CHECK(textContains(refusal(assetFileSystem,
        houseMod("- {number: 2001, type: Training, type_index: 999, name: Crimson Hall, map: 1}\n")),
        "Training halls section"));

    const ContentModManifest patch = loaderMod("isle", "tables:\n  - {table: houses, patch: tables/houses.yml}\n",
        {{"tables/houses.yml", "- target: engine:house/1\n  expect: {type_index: 1}\n  set: {type_index: 999}\n"}});
    CHECK(textContains(refusal(assetFileSystem, patch), "house 1 (Weapon Shop): type_index 999 names no row"));
}

TEST_CASE("content mod kill credit generated hook, and an entrance added to a required mod's new map gets its event")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    // The keep's scene file, which holds what other mods add to it (a map without one takes no additions).
    const uint64_t tickCount = static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path modsRoot =
        std::filesystem::temp_directory_path() / ("openyamm_content_keep_" + std::to_string(tickCount));
    writeContentModTestFile(modsRoot / "isle" / "maps" / "isle_keep.scene.yml", "");
    InstalledContentOptions options;
    options.modsRoot = modsRoot;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1,
        createUniformAssetScaleProfile(AssetScaleTier::X1), "mm7", options));
    REQUIRE(assetFileSystem.setPrivateMods({{"isle", {"maps/isle_keep.scene.yml"}, {}}}));
    const std::string ownerManifest =
        "worlds: [mm7]\n"
        "idRanges:\n"
        "  qbits: {begin: 140001, end: 140099}\n"
        "tables:\n"
        "  - {table: map_stats, append: tables/maps.yml}\n"
        "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
        "  - {table: kill_credits, append: tables/kills.yml}\n"
        "maps:\n"
        "  - {world: mm7, file: isle_keep.odm, kind: new}\n";
    const std::string mapRow = "- number: 9701\n  world: mm7\n  file: isle_keep.odm\n  name: Isle Keep\n";
    // Every new map belongs to a continent (its bolster_maps row).
    const std::pair<std::string, std::string> continent = {"tables/bolster_maps.yml",
        "- {number: 9701, continent: 2}\n"};
    const ContentModManifest owner = loaderMod("isle", ownerManifest, {{"tables/maps.yml", mapRow}, continent,
        {"tables/kills.yml", "- {map: isle_keep.odm, group: 5, set_qbits: [140010], clear_qbits: 140011}\n"}});
    const ContentModManifest adder = loaderMod("port",
        "worlds: [mm7]\nrequires:\n  - {mod: isle, version: \"1.0\"}\n"
        "maps:\n  - {world: mm7, file: isle_keep.odm, kind: overlay, operations: maps/isle_keep.yml}\n",
        {{"maps/isle_keep.yml", "- {id: keep_ship, add: entrance, decoration: SHP, at: [100, 200, 0], hint: Sail home, "
            "to: {map: out09.odm, at: [0, 0, 0]}}\n"}});

    GameDataLoader loader;
    loader.setContentMods({owner, adder});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    CHECK_MESSAGE(loader.contentModProblems().empty(), joined(loader.contentModProblems()));

    // The entrance takes the first event of the band, the owner's credit the next: one band, no clash.
    REQUIRE(loader.contentMapAdditions("isle_keep.odm").size() == 1);
    CHECK(loader.contentMapAdditions("isle_keep.odm")[0].eventIds == std::vector<uint16_t>{62000});
    const std::vector<ContentModKillCredit> &credits = loader.contentKillCredits("isle_keep.odm");
    REQUIRE(credits.size() == 1);
    CHECK(credits[0].mod == "isle");
    CHECK(credits[0].eventId == 62001);
    CHECK(credits[0].group == 5);
    CHECK(credits[0].action.setQBits == std::vector<uint32_t>{140010});
    CHECK(credits[0].action.clearQBits == std::vector<uint32_t>{140011});

    // B3: the required mod's entrance and the owner's kill hook are the game's code for the map; the owner's own
    // script is not in it: it runs after it, in the owner's mod Lua environment (contentModMapScriptChunks).
    const MapStatsEntry *pKeep = loader.getMapStats().findByFileName("isle_keep.odm");
    REQUIRE(pKeep != nullptr);
    CHECK(pKeep->contentOwner == "isle");
    std::string resolvedPath = "maps/isle_keep.lua";
    const std::optional<std::string> script =
        loader.composeMapLuaSource(assetFileSystem, *pKeep, std::string("-- the keep's own script\n"), resolvedPath);
    REQUIRE(script);
    CAPTURE(*script);
    CHECK_FALSE(textContains(*script, "the keep's own script"));
    CHECK(textContains(*script, "RegisterEvent(62000, _ModText(\"port\", \"map_addition:isle_keep/keep_ship.hint"));
    CHECK(textContains(*script, "\"Sail home\"), function()"));
    CHECK(textContains(*script, "RegisterMonsterKilledHook(62001, "));
    CHECK(textContains(*script, "if context.group ~= 5 or not context.byParty then"));
    CHECK(textContains(*script, "SetQBit(QBit(140010))"));
    CHECK(textContains(*script, "ClearQBit(QBit(140011))"));

    // A map without a script of its own still runs what the mods generate for it; a map nobody adds to gets nothing.
    std::string noPath;
    const std::optional<std::string> generatedOnly =
        loader.composeMapLuaSource(assetFileSystem, *pKeep, std::nullopt, noPath);
    REQUIRE(generatedOnly);
    CHECK(textContains(*generatedOnly, "RegisterMonsterKilledHook(62001, "));
    CHECK(noPath == "isle_keep.lua");
    std::string otherPath;
    CHECK_FALSE(loader.composeMapLuaSource(assetFileSystem, *loader.getMapStats().findByFileName("out09.odm"),
        std::nullopt, otherPath));

    // A kill credit for a map of the game is refused.
    const ContentModManifest stranger = loaderMod("isle", ownerManifest, {{"tables/maps.yml", mapRow}, continent,
        {"tables/kills.yml", "- {map: out09.odm, group: 5, set_qbits: [140010]}\n"}});
    CHECK(textContains(refusal(assetFileSystem, stranger),
        "kill_credits out09.odm group 5: the map is not one of the mod's own new maps"));
    std::filesystem::remove_all(modsRoot);
}

TEST_CASE("content mod map script event in the mods' band is refused at preflight")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const uint64_t tickCount = static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path modsRoot =
        std::filesystem::temp_directory_path() / ("openyamm_content_loader_" + std::to_string(tickCount));
    const std::string manifest =
        "worlds: [mm7]\n"
        "idRanges:\n"
        "  qbits: {begin: 140001, end: 140099}\n"
        "tables:\n"
        "  - {table: map_stats, append: tables/maps.yml}\n"
        "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
        "  - {table: kill_credits, append: tables/kills.yml}\n"
        "maps:\n"
        "  - {world: mm7, file: isle_keep.odm, kind: new}\n";
    const ContentModManifest mod = loaderMod("isle", manifest,
        {{"tables/maps.yml", "- number: 9701\n  world: mm7\n  file: isle_keep.odm\n  name: Isle Keep\n"},
            {"tables/bolster_maps.yml", "- {number: 9701, continent: 2}\n"},
            {"tables/kills.yml", "- {map: isle_keep.odm, group: 5, set_qbits: [140010]}\n"}});

    const auto preflight = [&](const std::string &ownScript, std::vector<std::string> &problems)
    {
        writeContentModTestFile(modsRoot / "isle" / "maps" / "isle_keep.lua", ownScript);
        InstalledContentOptions options;
        options.modsRoot = modsRoot;
        AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1,
            createUniformAssetScaleProfile(AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods({{"isle", {"maps/isle_keep.lua"}, {}}}));
        GameDataLoader loader;
        loader.setContentMods({mod});
        return loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
            problems);
    };

    // The credit takes event 62000; a script that keeps to its own events passes.
    std::vector<std::string> problems;
    CHECK(preflight("RegisterEvent(1, \"Gate\", function() end)\n", problems));
    CHECK_MESSAGE(problems.empty(), joined(problems));

    // The script's own event 62000 would stop the map's load in play: the selection is refused before it, by the mod
    // and the map.
    problems.clear();
    CHECK_FALSE(preflight("RegisterEvent(62000, \"Gate\", function() end)\n", problems));
    CHECK_MESSAGE(textContains(joined(problems), "isle isle_keep.odm: the map's own script has event 62000, which the "
        "game gives the content mods' entrances and kill credits on this map"), joined(problems));

    std::filesystem::remove_all(modsRoot);
}

TEST_CASE("content mod new map without its own continent is on its world's, and refused on an unknown one")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::string mapRow = "- number: 9701\n  world: mm7\n  file: isle_keep.odm\n  name: Isle Keep\n";
    const std::string head = "worlds: [mm7]\ntables:\n  - {table: map_stats, append: tables/maps.yml}\n";
    const std::string keep = "maps:\n  - {world: mm7, file: isle_keep.odm, kind: new}\n";
    const std::string bolster = "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n";
    struct Loaded
    {
        bool loaded = false;
        std::string problems;
        uint32_t continent = 0;
        std::string deathMap;
    };
    const auto load = [&](const ContentModManifest &mod)
    {
        AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
        GameDataLoader loader;
        loader.setContentMods({mod});
        std::vector<std::string> problems;
        Loaded result;
        result.loaded = loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
            AdventureScenario::Original, problems) && loader.loadCommonForGameplay(assetFileSystem);
        result.problems = joined(problems) + joined(loader.contentModProblems());

        if (const MapStatsEntry *pKeep = loader.getMapStats().findByFileName("isle_keep.odm"))
        {
            result.continent = pKeep->mergedContinentId;
            const MergedContinentSettingEntry *pContinent = loader.findMergedContinentSettingsForMap(*pKeep);
            result.deathMap = pContinent != nullptr ? pContinent->deathMap1 : std::string();
        }

        return result;
    };

    // No row (as the releases packed before 2026-12-20 have none for their dungeons), or one on continent 0: the
    // keep is on MM7's continent, that of the world's start map 7out01.odm, Antagarich (2), whose defeated wake on
    // Emerald Island.
    for (const ContentModManifest &mod : {loaderMod("isle", head + keep, {{"tables/maps.yml", mapRow}}),
             loaderMod("isle", head + bolster + keep,
                 {{"tables/maps.yml", mapRow}, {"tables/bolster_maps.yml", "- {number: 9701, continent: 0}\n"}})})
    {
        const Loaded derived = load(mod);
        CHECK_MESSAGE(derived.loaded, derived.problems);
        CHECK(derived.continent == 2);
        CHECK(derived.deathMap == "7out01.odm");
    }

    // Its own row decides: Enroth (3).
    const Loaded own = load(loaderMod("isle", head + bolster + keep,
        {{"tables/maps.yml", mapRow}, {"tables/bolster_maps.yml", "- {number: 9701, continent: 3}\n"}}));
    CHECK_MESSAGE(own.loaded, own.problems);
    CHECK(own.continent == 3);

    // A continent the game has no row for is refused.
    const Loaded unknown = load(loaderMod("isle", head + bolster + keep,
        {{"tables/maps.yml", mapRow}, {"tables/bolster_maps.yml", "- {number: 9701, continent: 77}\n"}}));
    CHECK_FALSE(unknown.loaded);
    CHECK_MESSAGE(textContains(unknown.problems, "isle: its new map isle_keep.odm is on continent 77, which "
        "continent_settings has no row for"), unknown.problems);
}

TEST_CASE("content mod published Bloodmoon Isle 1.1.0 tables: the dungeon is on the isle's continent")
{
    // Releases 1.0.0 to 1.1.0 carry a bolster_maps row for the isle (9674, continent 2) and none for the dungeon
    // (9673): the example's folder with that row taken out loads, and the dungeon is on Antagarich as the isle is.
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::filesystem::path modsRoot = std::filesystem::temp_directory_path()
        / ("openyamm_content_published_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(modsRoot);
    std::filesystem::copy(sourceRoot / "examples" / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle",
        modsRoot / "bloodmoon_isle", std::filesystem::copy_options::recursive);
    writeContentModTestFile(modsRoot / "bloodmoon_isle" / "tables" / "bolster_maps.yml",
        "- number: 9674\n  note: Bloodmoon Isle\n  continent: 2\n  summons: x\n  weather: x\n"
        "  profs_max_rarity: 10\n");
    writeContentModTestFile(modsRoot / "enabled.yml", "format: 1\nenabled: [bloodmoon_isle]\n");

    const NamedModCatalog catalog = readNamedModCatalog(modsRoot);
    const NamedModEntry *pEntry = catalog.find("bloodmoon_isle");
    REQUIRE(pEntry != nullptr);
    REQUIRE_MESSAGE(pEntry->contentManifest, pEntry->reason);
    InstalledContentOptions options;
    options.modsRoot = modsRoot;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1,
        createUniformAssetScaleProfile(AssetScaleTier::X1), "mm7", options));
    // Its folder served as the game serves it (NamedModCatalog::privateRoots after the selection).
    PrivateModRoot root;
    root.id = "bloodmoon_isle";
    const ContentModServedFiles served = contentModServedFiles(*pEntry->contentManifest);
    root.files = served.files;
    root.directories = served.directories;
    REQUIRE(assetFileSystem.setPrivateMods({root}));
    GameDataLoader loader;
    loader.setContentMods({*pEntry->contentManifest});
    std::vector<std::string> problems;
    CHECK_MESSAGE(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems), joined(problems));
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    CHECK_MESSAGE(loader.contentModProblems().empty(), joined(loader.contentModProblems()));

    const MapStatsEntry *pIsle = loader.getMapStats().findByFileName("bloodmoonisle.odm");
    const MapStatsEntry *pDungeon = loader.getMapStats().findByFileName("bloodmoon.blv");
    REQUIRE(pIsle != nullptr);
    REQUIRE(pDungeon != nullptr);
    CHECK(pDungeon->mergedContinentId == pIsle->mergedContinentId);
    CHECK(pDungeon->mergedContinentId == 2);
    const MergedContinentSettingEntry *pContinent = loader.findMergedContinentSettingsForMap(*pDungeon);
    REQUIRE(pContinent != nullptr);
    CHECK(pContinent->deathMap1 == "7out01.odm");
    // The dungeon has no row of its own: its monsters are not bolstered, as in those releases.
    CHECK(loader.getMergedBolsterMapTable().findById(9673) == nullptr);
    std::filesystem::remove_all(modsRoot);
}

TEST_CASE("content mod auxiliary tables reach the gameplay readers and a weighted item rolls in its world")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem files;
    REQUIRE(files.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    std::string manifest = "worlds: [mm7]\nidRanges:\n  items: {begin: 14001, end: 14002}\n"
        "  awards: {begin: 42012, end: 42012}\n  autonotes: {begin: 42012, end: 42012}\n"
        "  transitions: {begin: 42012, end: 42012}\n  npc_greetings: {begin: 42012, end: 42012}\n"
        "  objects: {begin: 30561, end: 30561}\n  voices: {begin: 175, end: 175}\n"
        "  houses: {begin: 2001, end: 2001}\n  house_movies: {begin: 42012, end: 42012}\ntables:\n";
    std::vector<std::pair<std::string, std::string>> tables;
    const auto add = [&](const std::string &table, const std::string &text)
    {
        manifest += "  - {table: " + table + ", append: " + table + ".yml}\n";
        tables.emplace_back(table + ".yml", text);
    };
    add("items", "- {number: 14001, name: Compass, picture: item001, equip_stat: Ring, value: 5}\n"
        "- {number: 14002, name: Message, picture: item001, equip_stat: Mscroll, value: 1}\n");
    add("random_items", "- {number: 14001, level_2: 10}\n- {number: 14002, level_1: 0}\n");
    add("item_visuals", "- {item: 14001, cells_x: 2, cells_y: 1, inventory_scale: 0.75}\n");
    add("item_placements", "- {item: 14001, doll: 1, slot: Ring1, x: 2, y: -3}\n");
    add("complex_item_pictures", "- {item: 14001, x_3: 50, y_3: 40}\n");
    add("complex_item_picture_offsets", "- {item: 14001, portrait: 1, x: -3, y: 1}\n");
    add("awards", "- {number: 42012, text: Medal, sort: 7}\n");
    add("autonotes", "- {number: 42012, text: Clue, category: Teacher}\n");
    add("npc_greetings", "- {number: 42012, first: Greetings, again: Welcome}\n");
    add("scrolls", "- {number: 14002, text: Secret}\n");
    add("transitions", "- {number: 42012, text: Enter}\n");
    add("transition_map_texts", "- {map: out09.odm, transition: 42012}\n");
    add("house_exits", "- {map: out09.odm, x_1: 5, y_1: 6, z_1: 7}\n");
    add("houses", "- {number: 2001, name: Test, type: House, map: 1}\n");
    add("house_animations", "- {number: 2001, movie: 42012, name: Hut}\n");
    add("house_movies", "- {number: 42012, video: lmedhs1}\n");
    add("character_voices", "- {number: 175, name: Reader, disarmed: 5000}\n");
    add("object_list", "- {number: 30561, name: Item, sprite: obj001, sprite_id: 2, speed: 500}\n");
    add("monster_projectiles", "- {token: Signal, object: 30561}\n");
    manifest += "  - {table: outdoor_travels, patch: travel.yml}\n";
    tables.emplace_back("travel.yml", "- target: engine:outdoor_travels/7out02.odm\n"
        "  expect: {up_days: 5}\n  set: {up_days: 6}\n");
    GameDataLoader loader;
    loader.setContentMods({loaderMod("isle", manifest, tables)});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(files), joined(loader.contentModProblems()));
    const ItemTable &items = loader.getItemTable();
    const ItemDefinition *pItem = items.get(14001);
    REQUIRE(pItem);
    CHECK(pItem->inventoryWidth == 2);
    CHECK(pItem->inventoryDrawScale == 0.75f);
    REQUIRE(pItem->equipmentPlacements.size() == 1);
    CHECK(pItem->equipmentPlacements.front().y == -3);
    CHECK(pItem->randomTreasureWeights[1] == 10);
    CHECK_FALSE(pItem->hasContentFlag("NoRandom"));
    CHECK_FALSE(pItem->availableInWorld("mm8"));
    REQUIRE(items.get(14002));
    CHECK(items.get(14002)->hasContentFlag("NoRandom"));
    ItemGenerationRequest request;
    request.mode = ItemGenerationMode::ChestLoot;
    request.treasureLevel = 2;
    request.worldId = "mm7";
    Party party;
    std::mt19937 rng(72);
    const auto item = ItemGenerator::generateRandomInventoryItem(items, loader.getStandardItemEnchantTable(),
        loader.getSpecialItemEnchantTable(), request, &party, rng,
        [](const ItemDefinition &candidate) { return candidate.itemId == 14001; });
    REQUIRE(item);
    CHECK(item->objectDescriptionId == 14001);
    REQUIRE(loader.getMergedComplexItemPictureTable().get(14001));
    CHECK(loader.getMergedComplexItemPictureTable().get(14001)->points[3].x == 50);
    CHECK(loader.getMergedComplexItemPictureOffsetTable().entries().back().x == -3);
    const auto &awards = loader.getAwardTable().entries();
    CHECK(std::any_of(awards.begin(), awards.end(), [](const auto &award) { return award.text == "Medal"; }));
    CHECK(loader.getJournalAutonoteTable().entries().back().text == "Clue");
    REQUIRE(loader.getNpcDialogTable().getGreeting(42012));
    CHECK(loader.getNpcDialogTable().getGreeting(42012)->greetingSecondary == "Welcome");
    REQUIRE(loader.getReadableScrollTable().get(14002));
    CHECK(loader.getReadableScrollTable().get(14002)->text == "Secret");
    REQUIRE(loader.getTransitionTable().getForDestinationMap("out09.odm"));
    CHECK(loader.getTransitionTable().getForDestinationMap("out09.odm")->description == "Enter");
    REQUIRE(loader.getHouseTable().get(2001));
    CHECK(loader.getHouseTable().get(2001)->videoName == "lmedhs1");
    CHECK(loader.getMergedCharacterVoiceTable().voiceSetProperty(175, "Name") == "Reader");
    REQUIRE(loader.getObjectTable().findByObjectId(30561));
    CHECK(loader.getObjectTable().findByObjectId(30561)->speed == 500);
    REQUIRE(loader.getMonsterProjectileTable().findByToken("signal"));
    CHECK(loader.getMonsterProjectileTable().findByToken("signal")->objectId == 30561);
}

TEST_CASE("content mod set formula counts intact pieces and patches the party spell roll")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string manifest = ItemManifest +
        "  - {table: item_sets, append: tables/sets.yml}\n"
        "  - {table: spells, patch: tables/spells.yml}\n";
    const auto mod = loaderMod("isle", manifest, {
        {"tables/items.yml",
            "- {number: 14001, picture: item001, name: Ash, value: 10, equip_stat: Ring, set_id: ember}\n"
            "- {number: 14002, picture: item001, name: Coal, value: 10, equip_stat: Ring, set_id: ember}\n"},
        {"tables/sets.yml",
            "- {set_id: ember, required_piece_count: 2, formula_stat: might, formula_source: level, "
            "formula_scale: 1, formula_divisor: 5, formula_minimum: 10, spell_damage_pct: 20}\n"},
        {"tables/spells.yml",
            "- target: engine:spell/6\n  expect: {party_damage_percent: 100}\n  set: {party_damage_percent: 120}\n"}});
    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE(loader.loadCommonForGameplay(assets));
    REQUIRE(loader.getSpellTable().findById(6));
    CHECK(loader.getSpellTable().findById(6)->partyDamagePercent == 120);
    const ItemTable &items = loader.getItemTable();
    REQUIRE(items.get(14001));
    CHECK(items.get(14001)->setId == "isle:set/ember");
    PartySeed seed;
    seed.members.emplace_back().level = 14;
    Party party;
    party.seed(seed);
    party.setItemTable(&items);
    party.observeEquipment(true);
    party.member(0)->skills["FireMagic"] = {"FireMagic", 10, SkillMastery::Master};
    const auto fireball = [&]()
    {
        return PartySpellSystem::damagePreview(party, *party.member(0), loader.getSpellTable(), 6, 100);
    };
    const auto patched = fireball();
    REQUIRE(patched);
    CHECK(patched->hit.minimum == 12);
    CHECK(patched->hit.maximum == 72);
    InventoryItem ring;
    ring.objectDescriptionId = 14001;
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring1, ring));
    CHECK(party.members()[0].magicalBonuses.might == 0);
    ring.objectDescriptionId = 14002;
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring2, ring));
    CHECK(party.members()[0].magicalBonuses.might == 2);
    CHECK(party.equippedItemSetPieceCount(0, "isle:set/ember") == 2);
    const auto equipped = fireball();
    REQUIRE(equipped);
    CHECK(equipped->hit.maximum == 86);
    CHECK(party.takeEquipmentChanges().size() == 2);
    CHECK(party.takeEquipmentChanges().empty());
    ring.broken = true;
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring2, ring));
    CHECK(party.equippedItemSetPieceCount(0, "isle:set/ember") == 1);
    CHECK(party.members()[0].magicalBonuses.might == 0);
    CHECK(party.takeEquipmentChanges().empty());
    ring.broken = false;
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring1, ring));
    ring.objectDescriptionId = 14001;
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring2, ring));
    CHECK(party.members()[0].magicalBonuses.might == 2);

    party.member(0)->experience = 1000000;
    uint32_t level = 0;
    uint32_t points = 0;
    REQUIRE(party.trainActiveMember(20, level, points));
    CHECK(level == 15);
    CHECK(party.members()[0].magicalBonuses.might == 3);

    ContentModManifest invalid = mod;
    std::string &sets = invalid.tables.at(1).text;
    sets.replace(sets.find("level"), 5, "Swrod");
    CHECK(textContains(joined(contentModOwnedRecordProblems(invalid, {})), "invalid formula_source"));
    sets.replace(sets.find("Swrod"), 5, "Sword");
    sets.replace(sets.find("count: 2"), 8, "count: 6");
    CHECK(contentModOwnedRecordProblems(invalid, {}).empty());
    sets.replace(sets.find("scale: 1"), 8, "scale: -0");
    CHECK(textContains(joined(contentModOwnedRecordProblems(invalid, {})), "nonzero"));
    sets.replace(sets.find("scale: -0"), 9, "scale: 1");
    sets.replace(sets.find("count: 6"), 8, "count: 7");
    CHECK(textContains(joined(contentModOwnedRecordProblems(invalid, {})), "available equipment slots"));

    ContentModManifest stale = mod;
    stale.tables.back().text =
        "- target: engine:spell/6\n  expect: {party_damage_percent: 75}\n  set: {party_damage_percent: 120}\n";
    CHECK(textContains(refusal(assets, stale), "party_damage_percent"));
    stale.tables.back().text = "- target: engine:spell/6\n  expect: {name: Fireball}\n  set: {name: X}\n";
    CHECK(textContains(refusal(assets, stale), "name"));
    stale.tables.back().text =
        "- target: engine:spell/8\n  expect: {party_damage_percent: 100}\n  set: {party_damage_percent: 120}\n";
    CHECK(textContains(refusal(assets, stale), "engine:spell/8"));
}

TEST_CASE("content mod scripts load together, in their order, as play loads them")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const uint64_t tickCount = static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path modsRoot =
        std::filesystem::temp_directory_path() / ("openyamm_content_scripts_" + std::to_string(tickCount));
    writeContentModTestFile(modsRoot / "isle" / "scripts" / "a.lua", "Isle = {price = 5}\n");
    writeContentModTestFile(modsRoot / "isle" / "scripts" / "b.lua", "");
    InstalledContentOptions options;
    options.modsRoot = modsRoot;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1,
        createUniformAssetScaleProfile(AssetScaleTier::X1), "mm7", options));
    REQUIRE(assetFileSystem.setPrivateMods({{"isle", {"scripts/a.lua", "scripts/b.lua"}, {}}}));
    const auto scriptMod = [&modsRoot](const std::string &scripts, const std::string &second)
    {
        writeContentModTestFile(modsRoot / "isle" / "scripts" / "b.lua", second);
        return loaderMod("isle", "worlds: [mm7]\nscripts: [" + scripts + "]\n", {});
    };
    GameDataLoader loader;
    loader.setContentMods({scriptMod("scripts/a.lua, scripts/b.lua", "Isle.price = Isle.price + 1\n")});
    std::vector<std::string> problems;
    CHECK(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK_MESSAGE(problems.empty(), joined(problems));
    // The other way round the name is not there yet, here as in play.
    CHECK(textContains(refusal(assetFileSystem, scriptMod("scripts/b.lua, scripts/a.lua", "Isle.price = 1\n")),
        "scripts/b.lua:1: attempt to index a nil value"));
    // One broken script is named once.
    const std::string broken = refusal(assetFileSystem, scriptMod("scripts/b.lua, scripts/a.lua", "error('no')\n"));
    CHECK(broken.find("scripts/b.lua:1") != std::string::npos);
    CHECK(broken.find("scripts/b.lua:1") == broken.rfind("scripts/b.lua:1"));
    std::filesystem::remove_all(modsRoot);
}
