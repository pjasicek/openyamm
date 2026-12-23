#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModMaw.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/ContentModTables.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/events/ModLuaApi.h"
#include "game/maps/MapAssetLoader.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <filesystem>
#include <map>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// The engine review of the content mods (docs/plans/modding_finish/reviews_astra/review_1.md and review_4.md,
// package EF-B): one regression case or more per finding.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

ContentModManifest reviewMod(
    const std::string &id,
    const std::string &extra = "",
    const std::vector<std::pair<std::string, std::string>> &texts = {},
    const std::string &version = "1.0.0")
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"" + version + "\"\napi: \"1.0\"\nsave_schema: 1\n" + extra, id, error);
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

std::string joined(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

ContentModRefusal refusalOf(const ContentModSelection &selection, const std::string &id)
{
    const ContentModRefusal *pRefusal = selection.findRefusal(id);
    const std::string missing = id + " is not refused";
    REQUIRE_MESSAGE(pRefusal != nullptr, missing);
    return *pRefusal;
}

// The problems of a preflight under Standard; empty when it passes.
std::string preflight(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, std::vector<ContentModManifest> mods)
{
    GameDataLoader loader;
    loader.setContentMods(std::move(mods));
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems);
    CHECK(passed == problems.empty());
    return passed ? std::string() : joined(problems) + (problems.empty() ? "refused without a problem" : "");
}

void mountShippedAssets(OpenYAMM::Engine::AssetFileSystem &assetFileSystem)
{
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1,
        "mm7"));
}

// A mods folder of its own in a temporary folder, removed with it; its mods are mounted with the files written.
class ModsFolder
{
public:
    ModsFolder()
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_root = std::filesystem::temp_directory_path() / ("openyamm_content_review_" + std::to_string(tickCount));
    }

    ~ModsFolder()
    {
        std::filesystem::remove_all(m_root);
    }

    void write(const std::string &mod, const std::string &path, const std::string &text)
    {
        writeContentModTestFile(m_root / mod / path, text);
        m_files[mod].push_back(path);
    }

    std::filesystem::path root() const
    {
        return m_root;
    }

    void mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::vector<std::string> &mods,
        const std::map<std::string, std::vector<std::string>> &directories = {})
    {
        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_root;
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        std::vector<OpenYAMM::Engine::PrivateModRoot> roots;

        for (const std::string &mod : mods)
        {
            std::filesystem::create_directories(m_root / mod);
            const auto folders = directories.find(mod);
            roots.push_back({mod, m_files[mod], folders != directories.end() ? folders->second
                                                                               : std::vector<std::string>()});
        }

        REQUIRE(assetFileSystem.setPrivateMods(roots));
    }

private:
    std::filesystem::path m_root;
    std::map<std::string, std::vector<std::string>> m_files;
};

std::optional<std::string> readAssetsDev(const std::string &path)
{
    const std::filesystem::path file = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / path;

    if (!std::filesystem::exists(file))
    {
        return std::nullopt;
    }

    return readContentModTestFile(file);
}

const ContentModTableDescriptor &descriptorOf(const std::string &table)
{
    const ContentModTableDescriptor *pDescriptor = findContentModTable(table);
    REQUIRE(pDescriptor != nullptr);
    return *pDescriptor;
}

std::string fieldNameAt(const std::string &table, size_t column)
{
    for (const ContentModField &field : descriptorOf(table).fields)
    {
        if (field.column == column)
        {
            return field.name;
        }
    }

    return {};
}
}

// R1#2: a save records at most 256 gameplay mods; the selection puts no more on.
TEST_CASE("content mod review: at most 256 gameplay mods are on, the 257th is refused")
{
    std::vector<ContentModManifest> mods;

    for (size_t index = 0; index < SavedContentModLimit + 1; ++index)
    {
        mods.push_back(reviewMod("many" + std::to_string(index)));
    }

    ContentModSelectionContext context;
    context.worldsKnown = false;
    const std::vector<ContentModManifest> limit(mods.begin(), mods.begin() + std::ptrdiff_t(SavedContentModLimit));
    ContentModSelection selection = resolveContentModSelection(limit, context);
    CHECK(selection.gameplay.size() == SavedContentModLimit);
    CHECK(selection.refused.empty());

    selection = resolveContentModSelection(mods, context);
    CHECK(selection.gameplay.size() == SavedContentModLimit);
    REQUIRE(selection.refused.size() == 1);
    const ContentModRefusal refusal = refusalOf(selection, "many256");
    CHECK(refusal.code == ContentModProblemCode::TooMany);
    CHECK(refusal.args == ContentModProblemArgs{{"limit", "256"}});
    CHECK(textContains(refusal.reason, "256 gameplay mods are on already"));

    // A translation add-on is no gameplay mod: it does not count.
    std::string error;
    std::optional<ContentModManifest> translation = parseContentModManifest(
        "format: 2\nid: many0_cs\nname: cs\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: many0\n", "many0_cs",
        error);
    REQUIRE_MESSAGE(translation, error);
    std::vector<ContentModManifest> withTranslation = limit;
    withTranslation.push_back(*translation);
    selection = resolveContentModSelection(withTranslation, context);
    CHECK(selection.refused.empty());
    CHECK(selection.translations == std::vector<std::string>{"many0_cs"});
}

// R1#3: a range never takes a record the game ships, so no binding or script write reaches one through it.
TEST_CASE("content mod review: a range that holds a record of the game is refused")
{
    // Consecutive numbers are one block; the numbers between blocks stay free.
    std::vector<ContentIdReservation> reservations;
    reserveContentShippedIds({"awards", "engine/data_tables/english/awards.txt", 0},
        {{"#", "Award"}, {"1", "First"}, {"2", "Second"}, {"3", "Third"}, {"7", "Seventh"}, {"x", "note"}},
        reservations);
    REQUIRE(reservations.size() == 2);
    CHECK(reservations[0].owner == "game awards.txt");
    CHECK(reservations[0].begin == 1);
    CHECK(reservations[0].end == 3);
    CHECK(reservations[1].begin == 7);
    CHECK(reservations[1].end == 7);

    // The game's own tables: award 1 (english/awards.txt) can no longer be claimed by declaring awards 1-10.
    ContentModSelectionContext context;
    context.worldsKnown = false;
    std::string error;
    REQUIRE_MESSAGE(collectContentShippedIds(readAssetsDev, context.reservations, error), error);
    const ContentModManifest awards = reviewMod("laurel", "idRanges:\n  awards: {begin: 1, end: 10}\n");
    ContentModSelection selection = resolveContentModSelection({awards}, context);
    const ContentModRefusal refusal = refusalOf(selection, "laurel");
    CHECK(refusal.code == ContentModProblemCode::IdReserved);
    CHECK_MESSAGE(textContains(refusal.reason, "overlaps 1-"), refusal.reason);
    CHECK_MESSAGE(textContains(refusal.reason, "of game awards.txt"), refusal.reason);

    // Free numbers after the game's records are a mod's to declare.
    const ContentModManifest free = reviewMod("laurel", "idRanges:\n  awards: {begin: 3001, end: 3010}\n");
    CHECK(resolveContentModSelection({free}, context).gameplay == std::vector<std::string>{"laurel"});

    // An item range over the game's items, and a monster range over its monsters.
    const ContentModManifest items = reviewMod("forge", "idRanges:\n  items: {begin: 1, end: 5}\n");
    CHECK(textContains(refusalOf(resolveContentModSelection({items}, context), "forge").reason, "game items.txt"));
    const ContentModManifest monsters = reviewMod("lair", "idRanges:\n  monsters: {begin: 1, end: 3}\n");
    CHECK(textContains(refusalOf(resolveContentModSelection({monsters}, context), "lair").reason,
        "game monster_data.txt"));

    // MAW balance names the mod's own monsters: the ones it adds, not every number of its range.
    ContentModManifest maw = reviewMod("lair", "idRanges:\n  monsters: {begin: 20002, end: 20099}\n");
    std::vector<std::string> maps;
    const std::vector<std::string> problems =
        contentModMawBalanceProblems(maw, "balance.yml", "bosses:\n  20004: 2\n  20050: 3\n", {20002, 20003, 20004},
            maps);
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "names monster 20050, which is not one the mod adds"));
}

// R1#4: transport location 0 is a real destination; stable 1 rides to 0, 2, 3 and 15 and has no free place.
TEST_CASE("content mod review: attaching to the full stable 1 keeps its destination 0")
{
    const std::string houseRules = readContentModTestFile(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / "engine" / "data_tables" / "house_rules.txt");
    const std::optional<OpenYAMM::Engine::TextTable> table = OpenYAMM::Engine::TextTable::parseTabSeparated(houseRules);
    REQUIRE(table);
    ContentModRows section;

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        const std::vector<std::string> row = table->getRow(rowIndex);
        const bool title = !row.empty() && !row[0].empty() && !std::isdigit(static_cast<unsigned char>(row[0][0]));

        if (!section.empty() && title)
        {
            break;
        }

        if (!section.empty() || (!row.empty() && row[0] == "Stables"))
        {
            section.push_back(row);
        }
    }

    REQUIRE(section.size() > 2);
    REQUIRE(section[1] == std::vector<std::string>{"1", "0", "2", "3", "15"});

    const ContentModTableDescriptor &stables = descriptorOf("stable_routes");
    ContentModRows rows = section;
    ContentModTableProvenance provenance;
    std::vector<ContentModDiagnostic> diagnostics;
    const auto attach = [](const std::string &stable, const std::string &destination)
    {
        return std::vector<ContentModTableContribution>{contentModContribution("isle", ContentModOperation::Attach,
            "- {target: engine:stable/" + stable + ", destinations: " + destination + "}\n")};
    };
    CHECK_FALSE(composeContentModTable(stables, attach("1", "900"), rows, provenance, diagnostics));
    const std::string full = contentModDiagnosticText(diagnostics);
    CHECK_MESSAGE(textContains(full, "destinations has no free place left (it holds 4)"), full);
    CHECK(rows[1] == std::vector<std::string>{"1", "0", "2", "3", "15"});

    // Destination 0 is held, not free: attaching it again is a repeat.
    diagnostics.clear();
    CHECK_FALSE(composeContentModTable(stables, attach("1", "0"), rows, provenance, diagnostics));
    CHECK(textContains(contentModDiagnosticText(diagnostics), "the transport location 0 is in destinations already"));

    // A stable that repeats a destination has a free place: the repeat.
    rows = {section[0], {"9", "0", "4", "0", "4"}};
    diagnostics.clear();
    REQUIRE_MESSAGE(composeContentModTable(stables, attach("9", "900"), rows, provenance, diagnostics),
        contentModDiagnosticText(diagnostics));
    CHECK(rows[1] == std::vector<std::string>{"9", "0", "4", "900", "4"});

    // An NPC has no topic 0: a 0 there is a free place.
    const ContentModTableDescriptor &npcs = descriptorOf("npcs");
    REQUIRE(npcs.findSlotGroup("topics") != nullptr);
    CHECK(npcs.findSlotGroup("topics")->zeroIsEmpty);
    CHECK_FALSE(stables.findSlotGroup("destinations")->zeroIsEmpty);
}

// R1#5: a number of another mod is named only by a mod that requires it: attachments, hand-in items, entrance
// destinations and encounter families, each with its provider on, off, and on without `requires`.
TEST_CASE("content mod review: attached topics and hand-in items of another mod need it required")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    mountShippedAssets(assetFileSystem);
    const ContentModManifest isle = reviewMod("isle",
        "idRanges:\n  npc_topics: {begin: 61001, end: 61099}\n  items: {begin: 14001, end: 14099}\n"
        "tables:\n  - {table: npc_topics, append: tables/topics.yml}\n  - {table: items, append: tables/items.yml}\n",
        {{"tables/topics.yml", "- {number: 61001, title: The blood moon, text: 0}\n"},
            {"tables/items.yml", "- {number: 14001, picture: item001, name: Moon Shard, equip_stat: Misc}\n"}});
    const auto port = [](bool required, const std::string &tables,
                          const std::vector<std::pair<std::string, std::string>> &texts)
    {
        return reviewMod("port", (required ? "requires:\n  - {mod: isle, version: \"1.0\"}\n" : "")
            + std::string("idRanges:\n  npc_topics: {begin: 61101, end: 61199}\n") + "tables:\n" + tables, texts);
    };

    // Attach another mod's topic to a game NPC.
    const std::string attachTables = "  - {table: npcs, attach: tables/npc_topics.yml}\n";
    const std::vector<std::pair<std::string, std::string>> attach = {
        {"tables/npc_topics.yml", "- {target: engine:npc/6, topics: 61001}\n"}};
    CHECK(preflight(assetFileSystem, {isle, port(true, attachTables, attach)}).empty());
    std::string problems = preflight(assetFileSystem, {isle, port(false, attachTables, attach)});
    CHECK_MESSAGE(textContains(problems, "attaches npc topic 61001 of mod isle: add it to this mod's requires"),
        problems);
    problems = preflight(assetFileSystem, {port(false, attachTables, attach)});
    CHECK_MESSAGE(textContains(problems, "attaches npc topic 61001, which neither the game nor a mod that is on has"),
        problems);

    // A hand-in that gives another mod's item.
    const std::string handInTables = "  - {table: npc_topics, append: tables/topics.yml}\n"
                                     "  - {table: hand_ins, append: tables/hand_ins.yml}\n";
    const std::vector<std::pair<std::string, std::string>> handIn = {
        {"tables/topics.yml", "- {number: 61101, title: The shard, text: 0}\n"},
        {"tables/hand_ins.yml", "- {topic: 61101, reward_item: 14001, text: Take the shard.}\n"}};
    problems = preflight(assetFileSystem, {isle, port(true, handInTables, handIn)});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflight(assetFileSystem, {isle, port(false, handInTables, handIn)});
    CHECK_MESSAGE(textContains(problems, "item 14001 belongs to mod isle: add it to the requires of port"), problems);
    problems = preflight(assetFileSystem, {port(false, handInTables, handIn)});
    CHECK_MESSAGE(textContains(problems, "the game has no item 14001"), problems);
}

TEST_CASE("content mod review: an entrance to another mod's map needs that mod required")
{
    ModsFolder folder;
    folder.write("isle", "maps/isle_keep.scene.yml", "");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"isle", "port"});
    const ContentModManifest isle = reviewMod("isle",
        "worlds: [mm7]\ntables:\n  - {table: map_stats, append: tables/maps.yml}\n"
        "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
        "maps:\n  - {world: mm7, file: isle_keep.odm, kind: new}\n",
        {{"tables/maps.yml", "- number: 9701\n  world: mm7\n  file: isle_keep.odm\n  name: Isle Keep\n"},
            {"tables/bolster_maps.yml", "- {number: 9701, continent: 2}\n"}});
    const auto port = [](bool required)
    {
        return reviewMod("port", std::string("worlds: [mm7]\n")
            + (required ? "requires:\n  - {mod: isle, version: \"1.0\"}\n" : "")
            + "maps:\n  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n",
            {{"maps/out09.yml", "- {id: keep_boat, add: entrance, decoration: SHP, at: [8000, -3000, 0], "
                "hint: Sail, to: {map: isle_keep.odm, at: [0, 0, 0]}}\n"}});
    };

    std::string problems = preflight(assetFileSystem, {isle, port(true)});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflight(assetFileSystem, {isle, port(false)});
    CHECK_MESSAGE(textContains(problems, "the entrance leads to isle_keep.odm, a map of mod isle: require that mod"),
        problems);
    problems = preflight(assetFileSystem, {port(false)});
    CHECK_MESSAGE(textContains(problems, "the entrance leads to isle_keep.odm, which is no map the game knows"),
        problems);
}

namespace
{
std::string wispStats(uint32_t number, char tier)
{
    return "- {number: " + std::to_string(number) + ", name: Pit Wisp " + tier + ", picture: Pit Wisp " + tier
        + ", level: 5, hp: 30, ac: 4, experience: 100, fly: Y, move: Free, ai_type: Normal, attack1_type: Fire, "
          "attack1_damage: 2D4, attack1_missile: 0}\n";
}

std::string wispDescriptor(uint32_t number, char tier)
{
    return "- {number: " + std::to_string(number) + ", internal_name: Pit Wisp " + std::string(1, tier)
        + ", height: 160, radius: 60, hit_material: Ethereal, sprite_standing: m529w, sprite_walking: m529w, "
          "sprite_attack_melee: m529a, sprite_attack_ranged: m529a, sprite_hit: m529n, sprite_dying: m529d, "
          "sprite_dead: \"null\", sprite_bored: m529n}\n";
}

std::string wispModels()
{
    std::string text = "actors:\n";

    for (const char tier : {'A', 'B', 'C'})
    {
        text += std::string("- descriptor: Pit Wisp ") + tier + "\n  model: assets/models/pit_wisp.glb\n  scale: 100\n"
            "  z_offset: 64\n  yaw_offset: -1.570796327\n  animation:\n    run: Walking\n"
            "    stride_length: 1\n  clips:\n"
            "    standing: Standing\n    walking: Walking\n    attack_melee: Attack\n    attack_ranged: Attack\n    hit: Hit\n    dying: Death\n    dead: Dead\n    fidget: Hit\n";
    }

    return text;
}
}

TEST_CASE("content mod review: an encounter of another mod's family needs that mod required")
{
    ModsFolder folder;
    const std::filesystem::path models =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / "worlds" / "mm8" / "models";
    const std::filesystem::path assets = folder.root() / "pit" / "assets" / "models";
    std::filesystem::create_directories(assets / "textures");
    std::filesystem::copy_file(models / "mm8_m528.glb", assets / "pit_wisp.glb");

    for (const char *pTexture : {"52d5efa70ef00ab1c6956e038f8467b6.oytex", "67f7b5ff44cc049d1fd3b96bd2c9bb25.oytex"})
    {
        std::filesystem::copy_file(models / "textures" / pTexture, assets / "textures" / pTexture);
    }

    const std::string stats = wispStats(20002, 'A') + wispStats(20003, 'B') + wispStats(20004, 'C');
    const std::string descriptors =
        wispDescriptor(20002, 'A') + wispDescriptor(20003, 'B') + wispDescriptor(20004, 'C');
    folder.write("pit", "models/actors.yml", wispModels());
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"pit", "lair"}, {{"pit", {"assets"}}});
    const ContentModManifest pit = reviewMod("pit",
        "worlds: [mm7]\nidRanges:\n  monsters: {begin: 20002, end: 20099}\ntables:\n"
        "  - {table: monster_stats, append: tables/monster_stats.yml}\n"
        "  - {table: monster_descriptors, append: tables/monster_descriptors.yml}\n"
        "bindings:\n  - {kind: actor_models, file: models/actors.yml}\n",
        {{"tables/monster_stats.yml", stats}, {"tables/monster_descriptors.yml", descriptors}});
    const auto lair = [](bool required)
    {
        return reviewMod("lair", std::string("worlds: [mm7]\n")
            + (required ? "requires:\n  - {mod: pit, version: \"1.0\"}\n" : "")
            + "tables:\n  - {table: map_stats, patch: tables/maps.yml}\n",
            {{"tables/maps.yml", "- target: world.mm7.map.out09\n  expect: {encounter1_picture: Skeleton Warrior}\n"
                "  set: {encounter1_picture: Pit Wisp}\n"}});
    };

    REQUIRE_MESSAGE(preflight(assetFileSystem, {pit}).empty(), preflight(assetFileSystem, {pit}));
    std::string problems = preflight(assetFileSystem, {pit, lair(true)});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflight(assetFileSystem, {pit, lair(false)});
    CHECK_MESSAGE(textContains(problems, "names the family 'Pit Wisp' of mod pit: add it to this mod's requires"),
        problems);
    problems = preflight(assetFileSystem, {lair(false)});
    CHECK_MESSAGE(textContains(problems, "which has no monster 'Pit Wisp A'"), problems);
}

// R1#6: scripts that load alone and not together are refused before the game, not left out of it in play.
TEST_CASE("content mod review: two mods' scripts registering one event are refused at preflight")
{
    ModsFolder folder;
    folder.write("isle", "events/moon.lua", "RegisterGlobalEvent(61001, \"Moon\", function() end)\n");
    folder.write("port", "events/port.lua", "RegisterGlobalEvent(61001, \"Port\", function() end)\n");
    folder.write("port", "events/quiet.lua", "RegisterGlobalEvent(61002, \"Quiet\", function() end)\n");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"isle", "port"});
    const ContentModManifest isle =
        reviewMod("isle", "idRanges:\n  npc_topics: {begin: 61001, end: 61099}\nscripts: [events/moon.lua]\n");
    const auto port = [](const std::string &script)
    {
        return reviewMod("port", "requires:\n  - {mod: isle, version: \"1.0\"}\nscripts: [" + script + "]\n");
    };

    // Each alone, and two that keep to their own events, pass.
    CHECK(preflight(assetFileSystem, {isle}).empty());
    std::string problems = preflight(assetFileSystem, {isle, port("events/quiet.lua")});
    CHECK_MESSAGE(problems.empty(), problems);

    // The second registration of 61001 would be left out of the global program in play.
    problems = preflight(assetFileSystem, {isle, port("events/port.lua")});
    CHECK_MESSAGE(textContains(problems, "port: mods/port/events/port.lua:1: RegisterGlobalEvent: event 61001 is "
        "already registered on this game"), problems);
    CHECK_MESSAGE(textContains(problems, "beside every mod's script of the global program"), problems);

    // A mod's script that registers its own topic again, which the game's generated text answers already.
    const ContentModManifest topical = reviewMod("isle",
        "idRanges:\n  npc_topics: {begin: 61001, end: 61099}\n  npc_texts: {begin: 61001, end: 61099}\n"
        "scripts: [events/moon.lua]\n"
        "tables:\n  - {table: npc_texts, append: tables/texts.yml}\n"
        "  - {table: npc_topics, append: tables/topics.yml}\n",
        {{"tables/texts.yml", "- {number: 61001, text: The moon bleeds.}\n"},
            {"tables/topics.yml", "- {number: 61001, title: The blood moon, text: 61001}\n"}});
    problems = preflight(assetFileSystem, {topical});
    CHECK_MESSAGE(textContains(problems, "event 61001 is already registered on this game"), problems);
}

// R1#7 and R1#8: the first hand-in a mod adds is patched like the second, and a patched text is its patcher's.
TEST_CASE("content mod review: a dependent mod patches the first and the second hand-in, and owns the text it wrote")
{
    const ContentModTableDescriptor &handIns = descriptorOf("hand_ins");
    const std::string added = "- {topic: 61001, text: First}\n- {topic: 61002, text: Second}\n";

    for (const char *pTopic : {"61001", "61002"})
    {
        const std::string topic = pTopic;
        const std::string before = topic == "61001" ? "First" : "Second";
        ContentModRows rows;
        ContentModTableProvenance provenance;
        std::vector<ContentModDiagnostic> diagnostics;
        const bool composed = composeContentModTable(handIns,
            {contentModContribution("isle", ContentModOperation::Append, added),
                contentModContribution("port", ContentModOperation::Patch, "- target: engine:hand_in/" + topic
                    + "\n  expect: {text: " + before + "}\n  set: {text: Patched}\n", {"isle"})},
            rows, provenance, diagnostics);
        CAPTURE(topic);
        REQUIRE_MESSAGE(composed, contentModDiagnosticText(diagnostics));
        REQUIRE(rows.size() == 2);

        std::vector<ContentModHandIn> read;
        std::string error;
        REQUIRE_MESSAGE(readContentModHandIns(rows, provenance, read, error), error);
        REQUIRE(read.size() == 2);
        const size_t patched = topic == "61001" ? 0 : 1;
        CHECK(read[patched].text == "Patched");
        CHECK(read[patched].mod == "isle");
        CHECK(read[patched].ownerOf(read[patched].textMod) == "port");
        CHECK(read[1 - patched].ownerOf(read[1 - patched].textMod) == "isle");

        // The message is translated by the catalogue of the mod that wrote it.
        const std::string lua =
            contentModTopicsLua({{"isle", 61001, "One", ""}, {"isle", 61002, "Two", ""}}, read);
        CHECK_MESSAGE(textContains(lua, "_ModText(\"port\", \"hand_in:" + topic + ".text\", \"Patched\")"), lua);
    }
}

TEST_CASE("content mod review: a character keeps its adder's face when another mod renames it")
{
    const std::string facePrefix = fieldNameAt("character_data", ContentModCharacterFacePrefixColumn);
    REQUIRE_FALSE(facePrefix.empty());
    std::string otherField;

    for (const ContentModField &field : descriptorOf("character_data").fields)
    {
        const bool layer = std::find(ContentModCharacterLayerColumns.begin(), ContentModCharacterLayerColumns.end(),
            field.column) != ContentModCharacterLayerColumns.end();

        if (field.column != 0 && field.column != ContentModCharacterFacePrefixColumn && !layer)
        {
            otherField = field.name;
            break;
        }
    }

    REQUIRE_FALSE(otherField.empty());
    const auto row = [](const std::string &number, const std::string &prefix)
    {
        ContentModRow cells(ContentModCharacterColumnCount);
        cells[0] = number;
        cells[ContentModCharacterFacePrefixColumn] = prefix;
        return cells;
    };
    const auto huntIcons = [](const std::string &mod, const std::string &icon)
    {
        return mod == "hunt" && icon.starts_with("hunt_face");
    };

    // hunt adds character 7001 with its own face; rename (which requires hunt) patches another field of it.
    ContentModTableProvenance characters;
    characters.records.push_back({"engine:character/7001", {"hunt", "tables/character_data.yml", 1}});
    characters.fields.push_back({"engine:character/7001", otherField, "x", {"rename", "tables/patch.yml", 3}, false,
        {}, true, "y"});
    std::vector<std::string> warnings;
    std::vector<std::string> problems = contentModCharacterProblems({row("1", "pc01"), row("7001", "hunt_face")},
        characters, {}, {}, {}, huntIcons, warnings);
    CHECK_MESSAGE(problems.empty(), joined(problems));

    // The game's faces are the ones it ships: a face another mod patched onto a game row is not one to reuse.
    ContentModTableProvenance patched;
    patched.fields.push_back({"engine:character/1", facePrefix, "hunt_face", {"hunt", "tables/patch.yml", 2}, false,
        {}, true, "pc01"});
    patched.fields.push_back({"engine:character/2", facePrefix, "hunt_face", {"thief", "tables/patch.yml", 2}, false,
        {}, true, "pc02"});
    problems = contentModCharacterProblems({row("1", "hunt_face"), row("2", "hunt_face")}, patched, {}, {}, {},
        huntIcons, warnings);
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "thief tables/patch.yml:2: character_data 2: the face prefix 'hunt_face' is "
        "neither the mod's own"));
}

// R1#11: what other mods add to a map is a record of its scene file; a map without one is refused at preflight.
TEST_CASE("content mod review: additions to a mod's map without a scene file are refused, indoor and outdoor")
{
    for (const char *pFile : {"isle_keep.blv", "isle_shore.odm"})
    {
        const std::string file = pFile;
        ModsFolder folder;
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        folder.mount(assetFileSystem, {"isle", "port"});
        const ContentModManifest isle = reviewMod("isle",
            "worlds: [mm7]\ntables:\n  - {table: map_stats, append: tables/maps.yml}\n"
            "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
            "maps:\n  - {world: mm7, file: " + file + ", kind: new}\n",
            {{"tables/maps.yml", "- number: 9701\n  world: mm7\n  file: " + file + "\n  name: Isle\n"},
                {"tables/bolster_maps.yml", "- {number: 9701, continent: 2}\n"}});
        const std::string stem = file.substr(0, file.size() - 4);
        const ContentModManifest port = reviewMod("port",
            "worlds: [mm7]\nrequires:\n  - {mod: isle, version: \"1.0\"}\n"
            "maps:\n  - {world: mm7, file: " + file + ", kind: overlay, operations: maps/" + stem + ".yml}\n",
            {{"maps/" + stem + ".yml", "- {id: lamp, add: decoration, decoration: brazir2f, at: [0, 0, 0]}\n"}});
        const std::string problems = preflight(assetFileSystem, {isle, port});
        CAPTURE(file);
        CHECK_MESSAGE(textContains(problems, "port maps/" + stem + ".yml: " + file + " has no scene file (" + stem
            + ".scene.yml)"), problems);
    }
}

// R1#12: a map no mod adds to is loaded as without mods.
TEST_CASE("content mod review: empty addition sets are no additions")
{
    CHECK_FALSE(contentModHasMapAdditions({}));
    ContentModMapAdditionSet empty;
    empty.mod = "isle";
    empty.map = "out09.odm";
    CHECK_FALSE(contentModHasMapAdditions({empty, empty}));
    ContentModMapAdditionSet one = empty;
    one.additions.emplace_back();
    CHECK(contentModHasMapAdditions({empty, one}));

    // The loader gives a map load no additions when no mod adds to it.
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    mountShippedAssets(assetFileSystem);
    GameDataLoader loader;
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    CHECK(loader.contentMapAdditions("out09.odm").empty());
}

// The facing of an added decoration is in degrees, as the map's own decorations keep it.
TEST_CASE("content mod review: an added decoration faces the degrees its file gives, indoor and outdoor")
{
    CHECK(contentModFacingDegrees(90) == 90);
    CHECK(contentModFacingDegrees(-90) == 270);
    CHECK(contentModFacingDegrees(0) == 0);
    CHECK(contentModFacingDegrees(-359) == 1);
    CHECK(contentModYawUnits(90) == 512);

    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    mountShippedAssets(assetFileSystem);
    const ContentModManifest mod = reviewMod("crimson",
        "worlds: [mm7]\nmaps:\n"
        "  - {world: mm7, file: 7d06.blv, kind: overlay, operations: maps/7d06.yml}\n"
        "  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n",
        {{"maps/7d06.yml", "- {id: lamp, add: decoration, decoration: brazir2f, at: [4224, -1536, 768], facing: 90}\n"},
            {"maps/out09.yml", "- {id: lamp, add: decoration, decoration: brazir2f, at: [9000, -2900, 32], "
                "facing: -90}\n"}});
    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));

    for (const char *pMap : {"7d06.blv", "out09.odm"})
    {
        const std::string file = pMap;
        const MapStatsEntry *pEntry = loader.getMapStats().findByFileName(file);
        REQUIRE(pEntry != nullptr);
        MapCompanionLoadOptions options;
        options.pContentAdditions = &loader.contentMapAdditions(file);
        const std::optional<MapAssetInfo> map = MapAssetLoader().load(assetFileSystem, *pEntry,
            loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay, options);
        REQUIRE(map);
        CAPTURE(file);

        if (map->indoorMapData)
        {
            CHECK(map->indoorMapData->entities.back().name == "brazir2f");
            CHECK(map->indoorMapData->entities.back().facing == 90);
        }
        else
        {
            REQUIRE(map->outdoorMapData);
            CHECK(map->outdoorMapData->entities.back().facing == 270);
        }
    }
}

// R4#5: the mod Lua API revision a mod's scripts need, checked before it goes on.
TEST_CASE("content mod review: a mod needs the mod Lua API version and features its lua_api names")
{
    const ModLuaApi &api = modLuaApi();
    const std::optional<ContentModVersion> game = parseContentModVersion(api.version);
    REQUIRE(game);
    const std::string current = std::to_string(game->major) + "." + std::to_string(game->minor);
    const std::string newer = std::to_string(game->major) + "." + std::to_string(game->minor + 1);
    const std::string nextMajor = std::to_string(game->major + 1) + ".0";
    REQUIRE_FALSE(api.features.empty());
    const ModLuaApiFeature &feature = api.features.front();
    ContentModSelectionContext context;
    context.worldsKnown = false;

    const ContentModManifest fits = reviewMod("lunar", "lua_api: {version: \"" + current + "\", features: {"
        + feature.name + ": " + std::to_string(feature.revision) + "}}\n");
    CHECK(fits.luaApi.declared);
    CHECK_FALSE(contentModLuaApiProblem(fits, api));
    CHECK(resolveContentModSelection({fits}, context).gameplay == std::vector<std::string>{"lunar"});
    CHECK_FALSE(contentModLuaApiProblem(reviewMod("lunar"), api));

    for (const std::string &version : {newer, nextMajor})
    {
        const ContentModManifest mod = reviewMod("lunar", "lua_api: {version: \"" + version + "\"}\n");
        const ContentModRefusal refusal = refusalOf(resolveContentModSelection({mod}, context), "lunar");
        CHECK(refusal.code == ContentModProblemCode::LuaApi);
        CHECK(refusal.args == ContentModProblemArgs{{"api", version}, {"game", api.version}});
    }

    const ContentModManifest later = reviewMod("lunar", "lua_api: {version: \"" + current + "\", features: {"
        + feature.name + ": " + std::to_string(feature.revision + 1) + "}}\n");
    const ContentModRefusal laterRefusal = refusalOf(resolveContentModSelection({later}, context), "lunar");
    CHECK(laterRefusal.code == ContentModProblemCode::LuaFeature);
    const ContentModManifest unknown =
        reviewMod("lunar", "lua_api: {version: \"" + current + "\", features: {no_such_feature: 1}}\n");
    const ContentModRefusal unknownRefusal = refusalOf(resolveContentModSelection({unknown}, context), "lunar");
    CHECK(unknownRefusal.code == ContentModProblemCode::LuaFeature);
    CHECK(textContains(unknownRefusal.reason, "has no such feature"));

    // What the manifest refuses.
    std::string error;
    CHECK_FALSE(parseContentModManifest("format: 2\nid: lunar\nname: L\nversion: \"1.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nlua_api: \"1.0\"\n", "lunar", error));
    CHECK(textContains(error, "lua_api"));
}

// R4#6: a requirement's upper bound.
TEST_CASE("content mod review: requires takes a version range, and Browse can check a set of installed versions")
{
    const auto saltwatch = [](const std::string &version)
    {
        return reviewMod("saltwatch", "", {}, version);
    };
    const ContentModManifest lantern =
        reviewMod("lantern", "requires:\n  - {mod: saltwatch, version: \"1.2\", below: \"2.0\"}\n");
    REQUIRE(lantern.requirements.size() == 1);
    CHECK(lantern.requirements[0].belowVersion);
    CHECK(lantern.requirements[0].versionText() == "from 1.2.0 and below 2.0.0");
    ContentModSelectionContext context;
    context.worldsKnown = false;

    CHECK(resolveContentModSelection({saltwatch("1.9.3"), lantern}, context).gameplay.size() == 2);
    const ContentModRefusal tooNew =
        refusalOf(resolveContentModSelection({saltwatch("2.0.0"), lantern}, context), "lantern");
    CHECK(tooNew.code == ContentModProblemCode::RequiresVersionBelow);
    CHECK(tooNew.args == ContentModProblemArgs{{"mod", "saltwatch"}, {"version", "1.2.0"}, {"below", "2.0.0"},
        {"installed", "2.0.0"}});
    const ContentModRefusal tooOld =
        refusalOf(resolveContentModSelection({saltwatch("1.1.0"), lantern}, context), "lantern");
    CHECK(tooOld.code == ContentModProblemCode::RequiresVersion);

    // The preview of a set of installed versions, before anything is installed.
    const auto version = [](const std::string &text)
    {
        const std::optional<ContentModVersion> parsed = parseContentModVersion(text);
        REQUIRE(parsed);
        return *parsed;
    };
    CHECK(contentModRequirementProblems(lantern, {{"saltwatch", version("1.5")}}).empty());
    std::vector<ContentModRefusal> problems = contentModRequirementProblems(lantern, {{"saltwatch", version("2.1")}});
    REQUIRE(problems.size() == 1);
    CHECK(problems[0].id == "lantern");
    CHECK(problems[0].code == ContentModProblemCode::RequiresVersionBelow);
    problems = contentModRequirementProblems(lantern, {});
    REQUIRE(problems.size() == 1);
    CHECK(problems[0].code == ContentModProblemCode::RequiresMissing);

    // A bound at or below the least version is refused by the manifest.
    std::string error;
    CHECK_FALSE(parseContentModManifest("format: 2\nid: lantern\nname: L\nversion: \"1.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nrequires:\n  - {mod: saltwatch, version: \"2.0\", below: \"2.0\"}\n", "lantern", error));
    CHECK(textContains(error, "below '2.0' must be a version"));
}

// Review 1's approach: symbolic numbers are not assigned yet, so a save that binds some is no save of this selection.
TEST_CASE("content mod review: a save with assignments this game does not make is refused")
{
    ContentModSaveRecord current;
    current.mods.push_back({"isle", "1.0.0", 1, 0, 1, "abc"});
    ContentModSaveRecord saved = current;
    CHECK(contentModSaveMismatch(saved, current).empty());
    saved.assignments.push_back({"items", "isle:moon_shard", 14001});
    const std::string mismatch = contentModSaveMismatch(saved, current);
    CHECK(textContains(mismatch, "it binds 1 numbers to the mods' records and this game binds 0"));
}
