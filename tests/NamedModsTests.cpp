#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/NamedMods.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/MapRegistry.h"
#include "game/tables/MapStats.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

namespace
{
using namespace OpenYAMM::Game;

std::filesystem::path makeTemporaryRoot()
{
    const uint64_t tickCount = static_cast<uint64_t>(
        std::chrono::steady_clock::now().time_since_epoch().count());
    return std::filesystem::temp_directory_path() / ("openyamm_named_mods_" + std::to_string(tickCount));
}

void writeTextFile(const std::filesystem::path &path, const std::string &contents)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << contents;
}

std::string readTextFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

// A manifest as `oymap mod pack` writes it.
std::string manifestText(const std::string &id, const std::string &extra = "")
{
    return "format: 1\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"1.0\"\nauthor: Map Studio\n" + extra;
}

NamedModManifest manifest(
    const std::string &id,
    std::vector<uint32_t> mapNumbers = {},
    std::vector<ContentIdRangeDefinition> idRanges = {})
{
    NamedModManifest result;
    result.id = id;
    result.name = id;
    result.version = "1";
    result.mapNumbers = std::move(mapNumbers);
    result.idRanges = std::move(idRanges);
    return result;
}

NamedModCatalog catalogOf(const std::vector<NamedModManifest> &mods, const std::vector<std::string> &enabled)
{
    NamedModCatalog catalog;
    catalog.enabledIds = enabled;

    for (const NamedModManifest &mod : mods)
    {
        NamedModEntry entry;
        entry.id = mod.id;
        entry.manifest = mod;
        catalog.mods.push_back(entry);
    }

    return catalog;
}

using Rows = std::vector<std::vector<std::string>>;

// The shape of map_stats.txt: two title rows, a header row, data rows keyed by the first cell.
Rows mapStatsRows()
{
    return {
        {"", "Map Stats", ""},
        {"", "", "Reset"},
        {"#", "Name", "File name"},
        {"1", "Dagger Wound Island", "out01.odm"},
        {"2", "Ravenshore", "out02.odm"},
    };
}
}

TEST_CASE("named mods: a manifest as the Map Studio packs it parses")
{
    const std::string text = manifestText("s6_demo",
        "description: Two maps\n"
        "worlds: [mm6, mm9]\n"
        "maps:\n"
        "  - file: Studio06.blv\n    world: mm6\n    kind: new\n    project: studio06\n"
        "    source_revision: ed570eb6\n    files: [worlds/mm6/maps/studio06.blv]\n"
        "  - file: isleofashes.blv\n    world: mm9\n    kind: overlay\n"
        "tables:\n"
        "  - table: map_stats.txt\n    append: tables/map_stats.txt.append.txt\n"
        "map_numbers: [9306]\n"
        "idRanges:\n  maps: {begin: 9300, end: 9349}\n");
    std::string error;
    const std::optional<NamedModManifest> parsed = parseNamedModManifest(text, "s6_demo", error);
    REQUIRE_MESSAGE(parsed, error);
    CHECK(parsed->id == "s6_demo");
    CHECK(parsed->name == "Mod s6_demo");
    CHECK(parsed->version == "1.0");
    CHECK(parsed->author == "Map Studio");
    CHECK(parsed->worlds == std::vector<std::string>{"mm6", "mm9"});
    REQUIRE(parsed->maps.size() == 2);
    CHECK(parsed->maps[0].file == "studio06.blv");
    CHECK(parsed->maps[0].kind == "new");
    CHECK(parsed->maps[1].kind == "overlay");
    REQUIRE(parsed->tables.size() == 1);
    CHECK(parsed->tables[0].table == "map_stats.txt");
    CHECK(parsed->tables[0].appendPath == "tables/map_stats.txt.append.txt");
    CHECK(parsed->tables[0].overridePath.empty());
    CHECK(parsed->mapNumbers == std::vector<uint32_t>{9306});
    REQUIRE(parsed->idRanges.size() == 1);
    CHECK(parsed->idRanges[0].domain == "maps");
    CHECK(parsed->idRanges[0].begin == 9300);
    CHECK(parsed->idRanges[0].end == 9349);
}

TEST_CASE("named mods: invalid manifests are refused with a reason")
{
    std::string error;
    // The folder must be its id, and the id a plain name.
    CHECK_FALSE(parseNamedModManifest(manifestText("other"), "s6_demo", error));
    CHECK(error.find("folder") != std::string::npos);
    CHECK_FALSE(parseNamedModManifest(manifestText("Bad-Id"), "Bad-Id", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("engine"), "engine", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("worlds"), "worlds", error));
    // The format, a name and a version are required; keys the schema does not know are refused.
    CHECK_FALSE(parseNamedModManifest("format: 2\nid: a\nname: A\nversion: 1\n", "a", error));
    CHECK_FALSE(parseNamedModManifest("format: 1\nid: a\nversion: 1\n", "a", error));
    CHECK_FALSE(parseNamedModManifest("format: 1\nid: a\nname: A\n", "a", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("a", "requires: [b]\n"), "a", error));
    CHECK(error.find("requires") != std::string::npos);
    CHECK_FALSE(parseNamedModManifest("- not a map\n", "a", error));
    CHECK_FALSE(parseNamedModManifest("format: [1\n", "a", error));
    // Map kinds, table files inside the mod, map numbers.
    CHECK_FALSE(parseNamedModManifest(
        manifestText("a", "maps:\n  - {file: x.blv, world: mm6, kind: copy}\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(
        manifestText("a", "tables:\n  - {table: map_stats.txt, append: ../outside.txt}\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(
        manifestText("a", "tables:\n  - {table: ../map_stats.txt, append: tables/a.txt}\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("a", "tables:\n  - {table: map_stats.txt}\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("a", "map_numbers: [0]\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("a", "map_numbers: [5, 5]\n"), "a", error));
    CHECK_FALSE(parseNamedModManifest(manifestText("a", "idRanges:\n  maps: {begin: 10, end: 5}\n"), "a", error));
    CHECK(parseNamedModManifest(manifestText("a"), "a", error));
}

TEST_CASE("named mods: the enabled list reads in order, writes back and refuses a malformed file")
{
    std::string error;
    const std::optional<std::vector<std::string>> ids =
        parseEnabledModList("format: 1\nenabled: [b_mod, a_mod, b_mod]\n", error);
    REQUIRE(ids);
    CHECK(*ids == std::vector<std::string>{"b_mod", "a_mod"});
    // What the studio's named install writes (block style), and an empty file.
    CHECK(parseEnabledModList("format: 1\nenabled:\n  - s6_demo\n", error) == std::vector<std::string>{"s6_demo"});
    CHECK(parseEnabledModList("", error) == std::vector<std::string>{});
    CHECK(parseEnabledModList("format: 1\nenabled: []\n", error) == std::vector<std::string>{});
    CHECK(parseEnabledModList("format: 1\n", error) == std::vector<std::string>{});
    CHECK_FALSE(parseEnabledModList("enabled: [a]\n", error));
    CHECK_FALSE(parseEnabledModList("format: 1\nenabled: a\n", error));
    CHECK_FALSE(parseEnabledModList("format: 1\nenabled: [Bad-Id]\n", error));
    CHECK_FALSE(parseEnabledModList("format: 1\nenabled: [a\n", error));

    const std::string written = formatEnabledModList({"z_mod", "a_mod"});
    CHECK(parseEnabledModList(written, error) == std::vector<std::string>{"z_mod", "a_mod"});
    CHECK(parseEnabledModList(formatEnabledModList({}), error) == std::vector<std::string>{});
}

TEST_CASE("named mods: the enabled list decides which mods are on and their mount order")
{
    NamedModCatalog catalog = catalogOf({manifest("alpha"), manifest("beta"), manifest("gamma")}, {"gamma", "alpha",
        "missing"});
    NamedModEntry broken;
    broken.id = "broken";
    broken.reason = "mod.yml needs a name and a version";
    catalog.mods.push_back(broken);
    catalog.enabledIds.push_back("broken");
    resolveNamedMods(catalog, {});

    CHECK(catalog.mountOrder == std::vector<std::string>{"gamma", "alpha"});
    CHECK(catalog.find("alpha")->state == NamedModState::On);
    CHECK(catalog.find("gamma")->state == NamedModState::On);
    // Not listed: off. Listed but not installed: named, nothing mounted.
    CHECK(catalog.find("beta")->state == NamedModState::Off);
    CHECK(catalog.missingIds == std::vector<std::string>{"missing"});
    CHECK(catalog.find("broken")->state == NamedModState::Refused);
    CHECK(catalog.find("broken")->reason == "mod.yml needs a name and a version");

    const std::vector<NamedModManifest> mounted = catalog.mountedManifests();
    REQUIRE(mounted.size() == 2);
    CHECK(mounted[0].id == "gamma");
    CHECK(mounted[1].id == "alpha");

    refuseNamedMod(catalog, "gamma", "its rows of map_stats.txt");
    CHECK(catalog.mountOrder == std::vector<std::string>{"alpha"});
    CHECK(catalog.find("gamma")->state == NamedModState::Refused);

    // Nothing listed: nothing on.
    NamedModCatalog none = catalogOf({manifest("alpha")}, {});
    resolveNamedMods(none, {});
    CHECK(none.mountOrder.empty());
    CHECK(none.find("alpha")->state == NamedModState::Off);
}

TEST_CASE("named mods: id ranges and map numbers that clash refuse the later mod")
{
    const std::vector<NamedModRangeOwner> owners = {
        {"world mm9", {{"monsters", 9000, 9999}, {"maps", 9001, 9080}}},
        {"ruleset maw", {{"qbits", 10001, 10099}}},
    };

    // A world's or a ruleset's range.
    NamedModCatalog catalog = catalogOf({
        manifest("world_clash", {}, {{"monsters", 9500, 9510}}),
        manifest("ruleset_clash", {}, {{"qbits", 10050, 10060}}),
        manifest("map_in_world", {9050}),
        manifest("fine", {9306}, {{"maps", 9300, 9349}, {"qbits", 20000, 20010}}),
    }, {"world_clash", "ruleset_clash", "map_in_world", "fine"});
    resolveNamedMods(catalog, owners);
    CHECK(catalog.mountOrder == std::vector<std::string>{"fine"});
    CHECK(catalog.find("world_clash")->reason.find("world mm9") != std::string::npos);
    CHECK(catalog.find("ruleset_clash")->reason.find("ruleset maw") != std::string::npos);
    CHECK(catalog.find("map_in_world")->reason.find("9050") != std::string::npos);

    // Another mod's range or numbers: the earlier one in the list stays, whichever it is.
    NamedModCatalog mods = catalogOf({
        manifest("first", {9306}, {{"maps", 9300, 9349}}),
        manifest("overlapping_range", {9345}, {{"maps", 9340, 9360}}),
        manifest("same_number", {9306}),
        manifest("number_in_range", {9310}),
        manifest("range_holds_number", {}, {{"maps", 9200, 9400}}),
        manifest("outside_own_range", {9500}, {{"maps", 9400, 9449}}),
        manifest("second", {9450}, {{"maps", 9450, 9499}}),
    }, {"first", "overlapping_range", "same_number", "number_in_range", "range_holds_number", "outside_own_range",
        "second"});
    resolveNamedMods(mods, {});
    CHECK(mods.mountOrder == std::vector<std::string>{"first", "second"});
    CHECK(mods.find("overlapping_range")->reason.find("mod first") != std::string::npos);
    CHECK(mods.find("same_number")->reason.find("9306") != std::string::npos);
    CHECK(mods.find("number_in_range")->reason.find("mod first") != std::string::npos);
    CHECK(mods.find("range_holds_number")->reason.find("mod first") != std::string::npos);
    CHECK(mods.find("outside_own_range")->reason.find("its own maps range") != std::string::npos);

    // Listed the other way round, the other mod stays.
    NamedModCatalog reversed = catalogOf({manifest("first", {9306}), manifest("same_number", {9306})},
        {"same_number", "first"});
    resolveNamedMods(reversed, {});
    CHECK(reversed.mountOrder == std::vector<std::string>{"same_number"});
    CHECK(reversed.find("first")->state == NamedModState::Refused);

    // Two mods that bring the same new map.
    NamedModManifest left = manifest("left");
    left.maps.push_back({"studio06.blv", "mm6", "new"});
    NamedModManifest right = manifest("right");
    right.maps.push_back({"studio06.blv", "mm6", "new"});
    NamedModManifest overlay = manifest("overlay");
    overlay.maps.push_back({"studio06.blv", "mm6", "overlay"});
    NamedModCatalog sameMap = catalogOf({left, right, overlay}, {"left", "right", "overlay"});
    resolveNamedMods(sameMap, {});
    CHECK(sameMap.mountOrder == std::vector<std::string>{"left", "overlay"});
}

TEST_CASE("named mods: two mods' table rows compose in order, and a clash leaves the later mod's rows out")
{
    NamedModManifest first = manifest("first");
    first.tables.push_back({"map_stats.txt", "tables/map_stats.txt.override.txt", "tables/map_stats.txt.append.txt",
        "key\tcolumn\tvalue\n2\t#1\tRavenshore (first)\n", "9306\tThe Breakwater Store\tstudio06.blv\n\n"});
    NamedModManifest second = manifest("second");
    second.tables.push_back({"map_stats.txt", "tables/o.txt", "tables/a.txt",
        "key\tcolumn\tvalue\n2\t#1\tRavenshore (second)\n9306\t#2\tstudio06b.blv\n",
        "9307\tThe Loft\tstudio07.blv\r\n"});

    Rows rows = mapStatsRows();
    std::vector<std::string> errors;
    applyNamedModTables(rows, {first, second}, "engine/data_tables/map_stats.txt", errors);
    CHECK(errors.empty());
    REQUIRE(rows.size() == 7);
    // The later mod's cell wins; its override reaches the earlier mod's added row.
    CHECK(rows[4][1] == "Ravenshore (second)");
    CHECK(rows[5] == std::vector<std::string>{"9306", "The Breakwater Store", "studio06b.blv"});
    CHECK(rows[6][0] == "9307");
    CHECK(rows[6][2] == "studio07.blv");

    // Another table, or a path outside engine/data_tables: untouched.
    Rows other = mapStatsRows();
    applyNamedModTables(other, {first, second}, "engine/data_tables/house_data.txt", errors);
    applyNamedModTables(other, {first, second}, "worlds/mm9/data_tables/map_stats.txt", errors);
    CHECK(other == mapStatsRows());
    CHECK(errors.empty());

    // A second mod adding a row with a key the first added, or changing a row that is not there: its rows are left
    // out, the first mod's stay.
    NamedModManifest clash = manifest("clash");
    clash.tables.push_back({"map_stats.txt", "", "tables/a.txt", "", "9306\tAnother map\tother.blv\n"});
    NamedModManifest unknownKey = manifest("unknown_key");
    unknownKey.tables.push_back({"map_stats.txt", "tables/o.txt", "", "key\tcolumn\tvalue\n77\t#1\tNowhere\n", ""});
    Rows clashed = mapStatsRows();
    applyNamedModTables(clashed, {first, clash, unknownKey}, "engine/data_tables/map_stats.txt", errors);
    REQUIRE(errors.size() == 2);
    CHECK(errors[0].starts_with("clash: tables/a.txt"));
    CHECK(errors[0].find("9306") != std::string::npos);
    CHECK(errors[1].starts_with("unknown_key: tables/o.txt"));
    REQUIRE(clashed.size() == 6);
    CHECK(clashed[5][1] == "The Breakwater Store");

    // An added row whose key the shipped table has.
    NamedModTable shipped{"map_stats.txt", "", "a.txt", "", "1\tAnother island\tout99.odm\n"};
    Rows unchanged = mapStatsRows();
    std::string error;
    CHECK_FALSE(applyNamedModTable(unchanged, shipped, error));
    CHECK(unchanged == mapStatsRows());
}

TEST_CASE("named mods: a mods folder is read with its manifests, table files and enabled list")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";

    // No folder: an empty catalog.
    const NamedModCatalog missing = readNamedModCatalog(mods);
    CHECK(missing.mods.empty());
    CHECK(missing.enabledIds.empty());
    CHECK(missing.enabledListError.empty());

    writeTextFile(mods / "b_mod" / "mod.yml", manifestText("b_mod",
        "tables:\n  - {table: map_stats.txt, append: tables/map_stats.txt.append.txt}\n"));
    writeTextFile(mods / "b_mod" / "tables" / "map_stats.txt.append.txt", "9306\tStore\tstudio06.blv\n");
    writeTextFile(mods / "a_mod" / "mod.yml", manifestText("a_mod"));
    writeTextFile(mods / "no_table" / "mod.yml", manifestText("no_table",
        "tables:\n  - {table: map_stats.txt, override: tables/missing.txt}\n"));
    writeTextFile(mods / "wrong_folder" / "mod.yml", manifestText("another_id"));
    // The loose layout and the studio's merged records are no named mods.
    writeTextFile(mods / "engine" / "data_tables" / "house_data.txt", "loose");
    writeTextFile(mods / "worlds" / "mm6" / "maps" / "x.blv", "loose");
    writeTextFile(mods / "studio_mods" / "s6_demo" / "mod.yml", manifestText("s6_demo"));
    writeTextFile(mods / "studio_mods.yml", "format: 1\n");
    writeTextFile(mods / "enabled.yml", "format: 1\nenabled: [b_mod, no_table, wrong_folder, a_mod]\n");

    NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.mods.size() == 4);
    CHECK(catalog.mods[0].id == "a_mod");
    CHECK(catalog.mods[1].id == "b_mod");
    REQUIRE(catalog.mods[1].manifest);
    CHECK(catalog.mods[1].manifest->tables[0].appendText == "9306\tStore\tstudio06.blv\n");
    CHECK_FALSE(catalog.find("no_table")->manifest);
    CHECK(catalog.find("no_table")->reason.find("tables/missing.txt") != std::string::npos);
    CHECK_FALSE(catalog.find("wrong_folder")->manifest);
    CHECK(catalog.find("studio_mods") == nullptr);
    CHECK(catalog.enabledIds == std::vector<std::string>{"b_mod", "no_table", "wrong_folder", "a_mod"});

    resolveNamedMods(catalog, {});
    CHECK(catalog.mountOrder == std::vector<std::string>{"b_mod", "a_mod"});
    CHECK(catalog.find("no_table")->state == NamedModState::Refused);
    CHECK(catalog.find("wrong_folder")->state == NamedModState::Refused);

    // A malformed list enables nothing.
    writeTextFile(mods / "enabled.yml", "enabled: [b_mod]\n");
    NamedModCatalog malformed = readNamedModCatalog(mods);
    CHECK_FALSE(malformed.enabledListError.empty());
    resolveNamedMods(malformed, {});
    CHECK(malformed.mountOrder.empty());

    std::filesystem::remove_all(root);
}

TEST_CASE("named mods: switching a mod on and off edits enabled.yml and nothing else")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    writeTextFile(mods / "a_mod" / "mod.yml", manifestText("a_mod"));
    writeTextFile(mods / "b_mod" / "mod.yml", manifestText("b_mod"));
    std::string error;

    // No list yet: switching on writes one; the order is the order switched on.
    REQUIRE(setNamedModEnabled(mods, "b_mod", true, error));
    REQUIRE(setNamedModEnabled(mods, "a_mod", true, error));
    REQUIRE(setNamedModEnabled(mods, "a_mod", true, error));
    CHECK(readNamedModCatalog(mods).enabledIds == std::vector<std::string>{"b_mod", "a_mod"});

    REQUIRE(setNamedModEnabled(mods, "b_mod", false, error));
    REQUIRE(setNamedModEnabled(mods, "b_mod", false, error));
    CHECK(readNamedModCatalog(mods).enabledIds == std::vector<std::string>{"a_mod"});
    CHECK(std::filesystem::exists(mods / "b_mod" / "mod.yml"));

    // A mod that is not installed cannot be switched on; a malformed list is not overwritten.
    CHECK_FALSE(setNamedModEnabled(mods, "c_mod", true, error));
    CHECK(error.find("c_mod") != std::string::npos);
    writeTextFile(mods / "enabled.yml", "enabled: [a_mod\n");
    CHECK_FALSE(setNamedModEnabled(mods, "b_mod", true, error));
    CHECK(readTextFile(mods / "enabled.yml") == "enabled: [a_mod\n");

    std::filesystem::remove_all(root);
}

TEST_CASE("named mods: a development root mounts the mods that are on, checked against the worlds and the tables")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path assetRoot = root / "assets_dev";
    const std::filesystem::path mods = root / "mods";
    writeTextFile(assetRoot / "engine" / "data_tables" / "map_stats.txt",
        "\tMap Stats\n\t\tReset\n#\tName\tFile name\n1\tDagger Wound Island\tout01.odm\n");
    writeTextFile(assetRoot / "engine" / "data_tables" / "spells.txt", "game-spells");
    writeTextFile(assetRoot / "worlds" / "mm6" / "world.yml",
        "id: mm6\nname: MM6\nidRanges:\n  monsters: {begin: 500, end: 599}\n");
    writeTextFile(assetRoot / "worlds" / "mm6" / "maps" / "d01.blv", "game-map");

    // On: a new map with its row, and its own copy of a game file. Its table row clashes with nothing.
    writeTextFile(mods / "store" / "mod.yml", manifestText("store",
        "maps:\n  - {file: studio06.blv, world: mm6, kind: new}\n"
        "tables:\n  - {table: map_stats.txt, append: tables/map_stats.txt.append.txt}\n"
        "map_numbers: [9306]\n"));
    writeTextFile(mods / "store" / "tables" / "map_stats.txt.append.txt", "9306\tThe Store\tstudio06.blv\n");
    writeTextFile(mods / "store" / "worlds" / "mm6" / "maps" / "studio06.blv", "store-map");
    writeTextFile(mods / "store" / "engine" / "data_tables" / "spells.txt", "store-spells");
    // Later in the list, so in front: its copy of the same file wins.
    writeTextFile(mods / "later" / "mod.yml", manifestText("later"));
    writeTextFile(mods / "later" / "engine" / "data_tables" / "spells.txt", "later-spells");
    writeTextFile(mods / "later" / "worlds" / "mm6" / "events" / "maps" / "d01_later.lua", "overlay-script");
    // Refused: its monsters overlap the world's, and its row has a key the table has.
    writeTextFile(mods / "monsters" / "mod.yml", manifestText("monsters", "idRanges:\n  monsters: {begin: 550, end: "
        "560}\n"));
    writeTextFile(mods / "monsters" / "engine" / "data_tables" / "spells.txt", "monster-spells");
    writeTextFile(mods / "same_row" / "mod.yml", manifestText("same_row",
        "tables:\n  - {table: map_stats.txt, append: tables/rows.txt}\n"));
    writeTextFile(mods / "same_row" / "tables" / "rows.txt", "1\tAnother island\tout99.odm\n");
    writeTextFile(mods / "same_row" / "worlds" / "mm6" / "maps" / "d01.blv", "same-row-map");
    writeTextFile(mods / "enabled.yml", "format: 1\nenabled: [store, monsters, same_row, later]\n");

    const AssetScaleProfile profile = createUniformAssetScaleProfile(AssetScaleTier::X1);
    InstalledContentOptions options;
    options.modsRoot = mods;
    AssetFileSystem fs;
    REQUIRE(fs.initialize(root, assetRoot, AssetScaleTier::X1, profile, "mm6", options));
    const std::vector<std::string> gameOnly = fs.getSearchPaths();
    CHECK(fs.readTextFile("engine/data_tables/spells.txt") == std::optional<std::string>("game-spells"));

    NamedModCatalog catalog;
    REQUIRE(mountNamedMods(fs, catalog));
    CHECK(catalog.mountOrder == std::vector<std::string>{"store", "later"});
    CHECK(catalog.find("monsters")->state == NamedModState::Refused);
    CHECK(catalog.find("monsters")->reason.find("world mm6") != std::string::npos);
    CHECK(catalog.find("same_row")->state == NamedModState::Refused);
    CHECK(catalog.find("same_row")->reason.find("map_stats.txt") != std::string::npos);
    CHECK(fs.installedContentOptions().namedMods == std::vector<std::string>{"store", "later"});
    CHECK(fs.readTextFile("engine/data_tables/spells.txt") == std::optional<std::string>("later-spells"));
    CHECK(fs.readTextFile("worlds/mm6/maps/studio06.blv") == std::optional<std::string>("store-map"));
    CHECK(fs.readTextFile("Data/games/studio06.blv") == std::optional<std::string>("store-map"));
    CHECK(fs.readTextFile("Data/games/d01.blv") == std::optional<std::string>("game-map"));
    const std::vector<std::string> scripts = fs.enumerate("events/maps");
    CHECK(std::find(scripts.begin(), scripts.end(), "d01_later.lua") != scripts.end());

    // A world switch mounts the same mods again.
    REQUIRE(fs.switchActiveWorld("mm8"));
    CHECK(fs.readTextFile("engine/data_tables/spells.txt") == std::optional<std::string>("later-spells"));
    REQUIRE(fs.switchActiveWorld("mm6"));

    // None on: the mounts are the game's alone again.
    REQUIRE(fs.setNamedMods({}));
    CHECK(fs.getSearchPaths() == gameOnly);
    CHECK(fs.readTextFile("engine/data_tables/spells.txt") == std::optional<std::string>("game-spells"));
    CHECK_FALSE(fs.exists("worlds/mm6/maps/studio06.blv"));

    // No mods folder, and a folder whose mods are all off: nothing is mounted again.
    writeTextFile(mods / "enabled.yml", "format: 1\nenabled: []\n");
    NamedModCatalog off;
    REQUIRE(mountNamedMods(fs, off));
    CHECK(off.mountOrder.empty());
    CHECK(fs.getSearchPaths() == gameOnly);

    std::filesystem::remove_all(root);
}

// Content mods: mod.yml format 2 (docs/plans/MODDING_IMPLEMENTATION.md, step 1).
namespace
{
using namespace OpenYAMM::Tests;

const char *NewSorpigalKey = "world.mm6.map.oute3";

// A format 2 manifest with the keys every gameplay mod needs.
std::string contentManifestText(const std::string &id, const std::string &extra = "")
{
    return "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n"
        + extra;
}

ContentModManifest contentManifestOf(const std::string &mods, const std::string &id)
{
    std::string error;
    const std::optional<ContentModManifest> manifest = parseContentModManifest(
        readContentModTestFile(contentModFixtureRoot() / mods / id / "mod.yml"), id, error);
    REQUIRE_MESSAGE(manifest, error);
    ContentModManifest result = *manifest;

    for (ContentModTableEntry &table : result.tables)
    {
        table.text = readContentModTestFile(contentModFixtureRoot() / mods / id / table.path);
    }

    return result;
}

// The typed map stats of composed rows, as GameDataLoader::loadMapStats reads them.
std::vector<MapStatsEntry> typedMaps(const ContentModRows &rows)
{
    MapStats mapStats;
    REQUIRE(mapStats.loadFromRows(rows));
    return mapStats.getEntries();
}

const MapStatsEntry *mapByFile(const std::vector<MapStatsEntry> &maps, const std::string &fileName)
{
    const MapStatsEntry *pFound = nullptr;

    for (const MapStatsEntry &entry : maps)
    {
        if (entry.fileName == fileName)
        {
            // The same file twice would make the lookup ambiguous: every test below needs exactly one.
            REQUIRE(pFound == nullptr);
            pFound = &entry;
        }
    }

    return pFound;
}

bool composeMapStats(
    const std::vector<ContentModTableContribution> &contributions,
    ContentModRows &rows,
    ContentModTableProvenance &provenance,
    std::string &problems)
{
    std::vector<ContentModDiagnostic> diagnostics;
    const bool composed = composeContentModTable(mapStatsModTable(), contributions, rows, provenance, diagnostics);
    problems = contentModDiagnosticText(diagnostics);
    return composed;
}

const std::string TownName = "- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n"
    "  set: {name: New Sorpigal and Saltwatch}\n";
}

TEST_CASE("content mods: the design's example manifests parse as format 2")
{
    std::string error;
    const std::string saltwatchText = readContentModTestFile(contentModFixtureRoot() / "design/saltwatch/mod.yml");
    CHECK(readModManifestFormat(saltwatchText, error) == std::optional<uint32_t>(2));
    const std::optional<ContentModManifest> saltwatch = parseContentModManifest(saltwatchText, "saltwatch", error);
    REQUIRE_MESSAGE(saltwatch, error);
    CHECK(saltwatch->id == "saltwatch");
    CHECK(saltwatch->name == "Saltwatch");
    CHECK(saltwatch->version == ContentModVersion{1, 0, 0});
    CHECK(saltwatch->apiMajor == 1);
    CHECK(saltwatch->apiMinor == 0);
    CHECK(saltwatch->saveSchema == 1);
    CHECK(saltwatch->worlds == std::vector<std::string>{"mm6"});
    REQUIRE(saltwatch->tables.size() == 4);
    CHECK(saltwatch->tables[0].table == "items");
    CHECK(saltwatch->tables[0].operation == ContentModOperation::Append);
    CHECK(saltwatch->tables[0].path == "tables/items.yml");
    CHECK(saltwatch->tables[2].table == "npc_topics");
    CHECK(saltwatch->tables[2].operation == ContentModOperation::Attach);
    CHECK(saltwatch->tables[3].table == "map_stats");
    CHECK(saltwatch->tables[3].operation == ContentModOperation::Patch);
    REQUIRE(saltwatch->maps.size() == 2);
    CHECK(saltwatch->maps[0].file == "saltwatch_cellar.blv");
    CHECK(saltwatch->maps[0].kind == "new");
    CHECK(saltwatch->maps[1].kind == "overlay");
    CHECK(saltwatch->maps[1].operationsPath == "maps/entrance.yml");
    CHECK(saltwatch->scripts == std::vector<std::string>{"events/cellar.lua"});
    CHECK_FALSE(saltwatch->isTranslationAddOn());
    CHECK(declaredContentModFiles(*saltwatch) == std::vector<std::string>{"tables/items.yml", "tables/quests.yml",
        "tables/topics.yml", "tables/maps.yml", "maps/entrance.yml", "events/cellar.lua"});
    CHECK(contentModApiProblem(*saltwatch).empty());

    // The design's map patch is one this build applies: its record parses and reaches New Sorpigal.
    std::vector<ContentModRecord> records;
    REQUIRE_MESSAGE(parseContentModRecords(
        readContentModTestFile(contentModFixtureRoot() / "design/saltwatch/tables/maps.yml"),
        ContentModOperation::Patch, "saltwatch", "tables/maps.yml", records, error), error);
    REQUIRE(records.size() == 1);
    CHECK(records[0].target == NewSorpigalKey);
    CHECK(records[0].source.line == 1);
    REQUIRE(records[0].values.size() == 1);
    CHECK(records[0].values[0].field == "name");
    CHECK(records[0].values[0].value == "New Sorpigal and Saltwatch");
    CHECK(records[0].values[0].line == 3);
    REQUIRE(records[0].expect.size() == 1);
    CHECK(records[0].expect[0].value == "New Sorpigal");

    const std::string addOnText = readContentModTestFile(contentModFixtureRoot() / "design/saltwatch_cs/mod.yml");
    const std::optional<ContentModManifest> addOn = parseContentModManifest(addOnText, "saltwatch_cs", error);
    REQUIRE_MESSAGE(addOn, error);
    CHECK(addOn->name == "Saltwatch Čeština");
    CHECK(addOn->isTranslationAddOn());
    CHECK(addOn->translationFor == "saltwatch");
    CHECK(addOn->saveSchema == 0);
    CHECK(addOn->tables.empty());
}

TEST_CASE("content mods: an envelope this build does not read is refused with its reason")
{
    std::string error;
    const auto refused = [&error](const std::string &id, const std::string &text, const std::string &reason)
    {
        const bool parsed = parseContentModManifest(text, id, error).has_value();
        CAPTURE(text);
        CAPTURE(error);
        CHECK_FALSE(parsed);
        CHECK(textContains(error, reason));
    };

    REQUIRE_MESSAGE(parseContentModManifest(contentManifestText("a_mod"), "a_mod", error), error);

    // The format decides the reader: each reader refuses the other's manifest, and an unknown one is named.
    CHECK(readModManifestFormat("format: 1\nid: a\n", error) == std::optional<uint32_t>(1));
    CHECK(readModManifestFormat("format: 3\nid: a\n", error) == std::optional<uint32_t>(3));
    CHECK_FALSE(readModManifestFormat("id: a\n", error));
    CHECK_FALSE(readModManifestFormat("format: two\n", error));
    CHECK_FALSE(readModManifestFormat("- a list\n", error));
    CHECK_FALSE(readModManifestFormat("format: [2\n", error));
    refused("a_mod", "format: 1\nid: a_mod\nname: A\nversion: \"1.0\"\n", "format: 2");
    CHECK_FALSE(parseNamedModManifest(contentManifestText("a_mod"), "a_mod", error));

    // Identity and versions.
    refused("a_mod", contentManifestText("other"), "folder");
    refused("engine", contentManifestText("engine"), "keeps");
    refused("mm6", contentManifestText("mm6"), "keeps");
    refused("maw", contentManifestText("maw"), "keeps");
    refused("9lives", contentManifestText("9lives"), "starting with a letter");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\nsave_schema: 1\n", "api");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\napi: \"1\"\nsave_schema: 1\n", "api");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\napi: \"1.0.1\"\nsave_schema: 1\n", "api");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: beta\napi: \"1.0\"\nsave_schema: 1\n", "version");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\napi: \"1.0\"\n", "save_schema");
    refused("a_mod", "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\napi: \"1.0\"\nsave_schema: 0\n", "save_schema");
    refused("a_mod", contentManifestText("a_mod", "name: Again\n"), "twice");
    refused("a_mod", contentManifestText("a_mod", "map_numbers: [9306]\n"), "map_numbers");

    // Operations: format 1's and whole files have no format 2 form, and an entry has exactly one.
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, override: tables/a.yml}\n"),
        "no 'override' operation");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, replace: tables/a.yml}\n"),
        "no 'replace' operation");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats}\n"), "exactly one");
    refused("a_mod", contentManifestText("a_mod",
        "tables:\n  - {table: map_stats, append: tables/a.yml, patch: tables/b.yml}\n"), "exactly one");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, upsert: tables/a.yml}\n"),
        "unknown key 'upsert'");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats.txt, append: tables/a.yml}\n"),
        "not a file name");
    refused("a_mod", contentManifestText("a_mod",
        "tables:\n  - {table: map_stats, append: tables/a.yml}\n  - {table: map_stats, append: tables/b.yml}\n"),
        "two append files");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, append: tables/a.txt}\n"),
        ".yml");

    // Paths: inside the mod, not where format 1 keeps replacements, each declared once whatever its case.
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, append: ../a.yml}\n"),
        "inside the mod");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, append: /etc/a.yml}\n"),
        "inside the mod");
    refused("a_mod", contentManifestText("a_mod", "tables:\n  - {table: map_stats, append: tables\\\\a.yml}\n"),
        "inside the mod");
    refused("a_mod", contentManifestText("a_mod",
        "tables:\n  - {table: map_stats, append: engine/data_tables/a.yml}\n"), "replaces no game file");
    refused("a_mod", contentManifestText("a_mod",
        "tables:\n  - {table: map_stats, append: Worlds/mm6/a.yml}\n"), "replaces no game file");
    refused("a_mod", contentManifestText("a_mod",
        "tables:\n  - {table: map_stats, append: tables/a.yml}\n  - {table: map_stats, patch: Tables/A.yml}\n"),
        "declared twice");
    refused("a_mod", contentManifestText("a_mod", "scripts: [events/a.txt]\n"), ".lua");
    refused("a_mod", contentManifestText("a_mod", "scripts: [events/a.lua, events/a.lua]\n"), "declared twice");

    // Maps, requirements and id ranges.
    refused("a_mod", contentManifestText("a_mod", "maps:\n  - {world: mm6, file: a.blv, kind: copy}\n"), "kind");
    refused("a_mod", contentManifestText("a_mod", "maps:\n  - {world: mm6, file: a.blv, kind: overlay}\n"),
        "operations");
    refused("a_mod", contentManifestText("a_mod",
        "maps:\n  - {world: mm6, file: a.blv, kind: new}\n  - {world: mm6, file: A.blv, kind: new}\n"),
        "declared twice");
    refused("a_mod", contentManifestText("a_mod", "requires:\n  - {mod: a_mod, version: \"1.0\"}\n"), "requires");
    refused("a_mod", contentManifestText("a_mod", "requires:\n  - {mod: b_mod}\n"), "requires");
    refused("a_mod", contentManifestText("a_mod", "requires: [b_mod]\n"), "requires");
    refused("a_mod", contentManifestText("a_mod", "idRanges:\n  spells: {begin: 1, end: 2}\n"), "does not know");
    refused("a_mod", contentManifestText("a_mod", "idRanges:\n  maps: {begin: 10, end: 5}\n"), "begin");
    refused("a_mod", contentManifestText("a_mod",
        "idRanges:\n  monster_names: {begin: 1, end: 2}\n  placed_monster_names: {begin: 5, end: 6}\n"), "twice");

    // A translation add-on is a manifest and PO files.
    refused("a_cs", "format: 2\nid: a_cs\nname: A\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: a_mod\n"
        "tables:\n  - {table: map_stats, append: tables/a.yml}\n", "translation add-on");
    refused("a_cs", "format: 2\nid: a_cs\nname: A\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: a_mod\n"
        "save_schema: 1\n", "translation add-on");
    refused("a_cs", "format: 2\nid: a_cs\nname: A\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: a_cs\n",
        "itself");

    // What parses but this build cannot play is the selection's to say, so that the mod can still be listed.
    std::optional<ContentModManifest> newer = parseContentModManifest(
        "format: 2\nid: a_mod\nname: A\nversion: \"1.0\"\napi: \"1.7\"\nsave_schema: 1\n", "a_mod", error);
    REQUIRE_MESSAGE(newer, error);
    CHECK(textContains(contentModApiProblem(*newer), "1.7"));
    CHECK(textContains(contentModApiProblem(*newer), "update the game"));
    newer->apiMajor = 2;
    CHECK(textContains(contentModApiProblem(*newer), "2.7"));
    const std::optional<ContentModManifest> unknownTable = parseContentModManifest(
        contentManifestText("a_mod", "tables:\n  - {table: spells, append: tables/a.yml}\n"), "a_mod", error);
    REQUIRE_MESSAGE(unknownTable, error);
    CHECK(textContains(contentModTableProblem(*unknownTable), "spells"));
    const std::optional<ContentModManifest> noAttach = parseContentModManifest(
        contentManifestText("a_mod", "tables:\n  - {table: map_stats, attach: tables/a.yml}\n"), "a_mod", error);
    REQUIRE_MESSAGE(noAttach, error);
    CHECK(textContains(contentModTableProblem(*noAttach), "attach"));

    // A field that came with a later API asks for that API; the table's older fields do not.
    std::optional<ContentModManifest> quests = parseContentModManifest(
        contentManifestText("a_mod", "tables:\n  - {table: quests, append: tables/a.yml}\n"), "a_mod", error);
    REQUIRE_MESSAGE(quests, error);
    REQUIRE(quests->tables.size() == 1);
    quests->apiMinor = 1;
    quests->tables[0].text = "- number: 150001\n  text: Find the seal.\n";
    CHECK(contentModTableProblem(*quests).empty());
    quests->tables[0].text += "  title: The Seal\n";
    CHECK(textContains(contentModTableProblem(*quests), "tables/a.yml:3: title needs content API 1.2"));
    quests->apiMinor = 2;
    CHECK(contentModTableProblem(*quests).empty());

    // Both spellings of the placed-name domain are one lookup.
    CHECK(canonicalContentIdDomain("monster_names") == canonicalContentIdDomain("placed_monster_names"));
    CHECK_FALSE(canonicalContentIdDomain("spells"));
}

TEST_CASE("content mods: two mods add a map and patch different fields of New Sorpigal, in either order")
{
    const ContentModManifest cellar = contentManifestOf("first_change", "fc_cellar");
    const ContentModManifest lantern = contentManifestOf("first_change", "fc_lantern");
    const ContentModRows shipped = shippedMapStatsRows();
    const std::vector<MapStatsEntry> shippedMaps = typedMaps(shipped);
    const MapStatsEntry *pShippedTown = mapByFile(shippedMaps, "oute3.odm");
    REQUIRE(pShippedTown != nullptr);
    REQUIRE(pShippedTown->name == "New Sorpigal");
    REQUIRE(pShippedTown->encounterChance == 10);
    ContentModRows firstOrder;

    for (const std::vector<ContentModManifest> &mods : {std::vector<ContentModManifest>{cellar, lantern},
             std::vector<ContentModManifest>{lantern, cellar}})
    {
        CAPTURE(mods.front().id);
        ContentModRows rows = shipped;
        ContentModTableProvenance provenance;
        std::string problems;
        REQUIRE_MESSAGE(composeMapStats(contentModTableContributions(mods, "map_stats"), rows, provenance, problems),
            problems);

        // The typed table holds the new map once, by number, file and key, and the town with both mods' fields.
        const std::vector<MapStatsEntry> maps = typedMaps(rows);
        CHECK(maps.size() == shippedMaps.size() + 1);
        CHECK(std::count_if(maps.begin(), maps.end(), [](const MapStatsEntry &entry) { return entry.id == 9601; })
            == 1);
        const MapStatsEntry *pCellar = mapByFile(maps, "fc_cellar.blv");
        REQUIRE(pCellar != nullptr);
        CHECK(pCellar->id == 9601);
        CHECK(pCellar->name == "Saltwatch Cellar");
        CHECK(pCellar->worldId == "mm6");
        CHECK(pCellar->explicitWorldId);
        CHECK(pCellar->canonicalId == "world.mm6.map.fc_cellar");
        CHECK(pCellar->respawnIntervalDays == 168);
        CHECK(pCellar->disarmDifficulty == 3);
        CHECK(pCellar->treasureLevel == 2);
        CHECK(pCellar->encounter1.monsterName == "BGoblin");
        CHECK(pCellar->encounter1.minCount == 2);
        CHECK(pCellar->encounter1.maxCount == 4);
        CHECK(pCellar->redbookTrack == 37);
        CHECK(pCellar->environmentName == "CAVE");
        // Fields the record left out take the table's defaults.
        CHECK(pCellar->encounterChance == 0);
        CHECK(pCellar->perceptionDifficulty == 0);

        const MapStatsEntry *pTown = mapByFile(maps, "oute3.odm");
        REQUIRE(pTown != nullptr);
        CHECK(pTown->name == "New Sorpigal and Saltwatch");
        CHECK(pTown->encounterChance == 25);
        CHECK(pTown->id == pShippedTown->id);
        CHECK(pTown->respawnIntervalDays == pShippedTown->respawnIntervalDays);
        CHECK(pTown->encounter1.monsterName == pShippedTown->encounter1.monsterName);

        // Every other map is as the game ships it.
        for (const MapStatsEntry &entry : shippedMaps)
        {
            if (entry.fileName == "oute3.odm")
            {
                continue;
            }

            const MapStatsEntry *pSame = mapByFile(maps, entry.fileName);
            REQUIRE(pSame != nullptr);
            CHECK(pSame->id == entry.id);
            CHECK(pSame->name == entry.name);
            CHECK(pSame->encounterChance == entry.encounterChance);
        }

        // The registry resolves it by each lookup, to the one entry.
        MapRegistry registry;
        registry.initialize(maps);
        REQUIRE(registry.findByCanonicalId("world.mm6.map.fc_cellar"));
        CHECK(registry.findByCanonicalId("world.mm6.map.fc_cellar")->id == 9601);
        REQUIRE(registry.findById(9601));
        CHECK(registry.findById(9601)->fileName == "fc_cellar.blv");
        REQUIRE(registry.findByWorldAndFileName("mm6", "fc_cellar.blv"));
        REQUIRE(registry.findByCanonicalId(NewSorpigalKey));
        CHECK(registry.findByCanonicalId(NewSorpigalKey)->name == "New Sorpigal and Saltwatch");

        // Who supplied what: the record and each written field keep their mod, file and line; a displayed name
        // belongs to the mod that wrote it, and the untouched fields stay the game's.
        const ContentModRecordOrigin *pAdded = provenance.findRecord("world.mm6.map.fc_cellar");
        REQUIRE(pAdded != nullptr);
        CHECK(pAdded->source.mod == "fc_cellar");
        CHECK(pAdded->source.file == "tables/new_maps.yml");
        CHECK(pAdded->source.line == 1);
        CHECK(provenance.records.size() == 1);
        const ContentModFieldOrigin *pTownName = provenance.findField(NewSorpigalKey, "name");
        REQUIRE(pTownName != nullptr);
        CHECK(pTownName->source.mod == "fc_cellar");
        CHECK(pTownName->source.file == "tables/town.yml");
        CHECK(pTownName->source.line == 3);
        CHECK(pTownName->display);
        CHECK(pTownName->textContext == "map:oute3.name");
        CHECK(provenance.textOwner(NewSorpigalKey, "name") == "fc_cellar");
        CHECK(provenance.textOwner("world.mm6.map.fc_cellar", "name") == "fc_cellar");
        CHECK(provenance.findField("world.mm6.map.fc_cellar", "name")->textContext == "map:fc_cellar.name");
        const ContentModFieldOrigin *pChance = provenance.findField(NewSorpigalKey, "encounter_chance");
        REQUIRE(pChance != nullptr);
        CHECK(pChance->source.mod == "fc_lantern");
        CHECK_FALSE(pChance->display);
        CHECK(provenance.textOwner(NewSorpigalKey, "encounter_chance").empty());
        CHECK(provenance.textOwner("world.mm8.map.out01", "name").empty());
        CHECK(provenance.findField(NewSorpigalKey, "refill_days") == nullptr);

        // The enabled order changes nothing here.
        if (firstOrder.empty())
        {
            firstOrder = rows;
        }
        else
        {
            CHECK(typedMaps(firstOrder).size() == maps.size());
            CHECK(mapByFile(typedMaps(firstOrder), "oute3.odm")->name == pTown->name);
            CHECK(mapByFile(typedMaps(firstOrder), "oute3.odm")->encounterChance == pTown->encounterChance);
        }
    }

    // No mod, and mods that do not touch the table: the rows are the game's, cell for cell.
    ContentModRows untouched = shipped;
    ContentModTableProvenance none;
    std::string problems;
    REQUIRE(composeMapStats({}, untouched, none, problems));
    CHECK(untouched == shipped);
    CHECK(none.empty());
    CHECK(contentModTableContributions({cellar, lantern}, "house_data").empty());
}

TEST_CASE("content mods: two mods that write one field are refused, whichever is first")
{
    const ContentModRows shipped = shippedMapStatsRows();
    const ContentModTableContribution first = contentModContribution("fc_cellar", ContentModOperation::Patch, TownName);
    const std::string otherName = "- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n"
        "  set: {name: Lantern Town}\n";
    const ContentModTableContribution second =
        contentModContribution("fc_lantern", ContentModOperation::Patch, otherName);

    for (const std::vector<ContentModTableContribution> &order :
        {std::vector<ContentModTableContribution>{first, second},
            std::vector<ContentModTableContribution>{second, first}})
    {
        ContentModRows rows = shipped;
        ContentModTableProvenance provenance;
        std::vector<ContentModDiagnostic> diagnostics;
        CHECK_FALSE(composeContentModTable(mapStatsModTable(), order, rows, provenance, diagnostics));
        // Nothing of either mod is in the table.
        CHECK(rows == shipped);
        CHECK(provenance.empty());
        REQUIRE(diagnostics.size() == 1);
        const ContentModDiagnostic &conflict = diagnostics.front();
        // The scope, the key and the field, both sources and a way out.
        CHECK(conflict.table == "map_stats");
        CHECK(conflict.key == NewSorpigalKey);
        CHECK(conflict.field == "name");
        CHECK(conflict.source.mod == order[1].mod);
        CHECK(conflict.source.file == "tables/patch.yml");
        CHECK(conflict.source.line == 3);
        REQUIRE(conflict.other);
        CHECK(conflict.other->mod == order[0].mod);
        CHECK(conflict.other->line == 3);
        CHECK(textContains(conflict.text(), "two mods cannot write one field"));
        CHECK(textContains(conflict.text(), "supersedes"));
        CHECK(textContains(conflict.text(), order[0].mod));
        CHECK(textContains(conflict.text(), order[1].mod));
    }

    // A compatibility patch takes the field over: it requires the first writer, names it and expects its value.
    const std::string takeover = "- target: world.mm6.map.oute3\n  supersedes: fc_cellar\n"
        "  expect: {name: New Sorpigal and Saltwatch}\n  set: {name: Saltwatch by Lantern Light}\n";
    ContentModRows rows = shipped;
    ContentModTableProvenance provenance;
    std::string problems;
    REQUIRE_MESSAGE(composeMapStats({first, contentModContribution("fc_lantern", ContentModOperation::Patch, takeover,
        {"fc_cellar"})}, rows, provenance, problems), problems);
    CHECK(mapByFile(typedMaps(rows), "oute3.odm")->name == "Saltwatch by Lantern Light");
    CHECK(provenance.textOwner(NewSorpigalKey, "name") == "fc_lantern");

    // Without the requirement, without the name, or with a value the first writer did not leave: refused.
    rows = shipped;
    CHECK_FALSE(composeMapStats({first, contentModContribution("fc_lantern", ContentModOperation::Patch, takeover)},
        rows, provenance, problems));
    CHECK(textContains(problems, "requires"));
    CHECK_FALSE(composeMapStats({first, contentModContribution("fc_lantern", ContentModOperation::Patch,
        "- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal and Saltwatch}\n  set: {name: X}\n",
        {"fc_cellar"})}, rows, provenance, problems));
    CHECK(textContains(problems, "two mods cannot write one field"));
    CHECK_FALSE(composeMapStats({first, contentModContribution("fc_lantern", ContentModOperation::Patch,
        "- target: world.mm6.map.oute3\n  supersedes: fc_cellar\n  expect: {name: New Sorpigal}\n  set: {name: X}\n",
        {"fc_cellar"})}, rows, provenance, problems));
    CHECK(textContains(problems, "expected 'New Sorpigal' but the field holds 'New Sorpigal and Saltwatch'"));
    CHECK(textContains(problems, "set by mod fc_cellar"));
    // The superseding mod listed first cannot supersede what is not written yet.
    CHECK_FALSE(composeMapStats({contentModContribution("fc_lantern", ContentModOperation::Patch, takeover,
        {"fc_cellar"}), first}, rows, provenance, problems));
    CHECK(rows == shipped);
}

TEST_CASE("content mods: a record that does not apply leaves the table as it was and says why")
{
    const ContentModRows shipped = shippedMapStatsRows();
    const std::string newMap = "- number: 9601\n  world: mm6\n  file: fc_cellar.blv\n  name: Saltwatch Cellar\n";
    const auto refused = [&shipped](const std::vector<ContentModTableContribution> &contributions,
                             const std::string &reason)
    {
        ContentModRows rows = shipped;
        ContentModTableProvenance provenance;
        std::string problems;
        const bool composed = composeMapStats(contributions, rows, provenance, problems);
        CAPTURE(reason);
        CAPTURE(problems);
        CHECK_FALSE(composed);
        CHECK(textContains(problems, reason));
        // A rejected operation leaves the input unchanged, also when another record of the file would apply.
        CHECK(rows == shipped);
        CHECK(provenance.empty());
        return problems;
    };
    const auto append = [](const std::string &text, const std::string &mod = "fc_cellar")
    {
        return std::vector<ContentModTableContribution>{
            contentModContribution(mod, ContentModOperation::Append, text)};
    };
    const auto patch = [](const std::string &text, const std::string &mod = "fc_cellar")
    {
        return std::vector<ContentModTableContribution>{contentModContribution(mod, ContentModOperation::Patch, text)};
    };

    // A wrong field: unknown, a source header, an identity, or one an appended record must give.
    refused(patch("- target: world.mm6.map.oute3\n  expect: {title: New Sorpigal}\n  set: {title: X}\n"),
        "field title: the table has no such field");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {'#': 151}\n  set: {'#': 152}\n"), "no such field");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {number: 151}\n  set: {number: 152}\n"), "identity");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {file: oute3.odm}\n  set: {file: other.odm}\n"),
        "identity");
    refused(append(newMap + "  title: X\n"), "no such field");
    refused(append("- world: mm6\n  file: fc_cellar.blv\n  name: Cellar\n"), "field number: a new record needs");
    refused(append("- number: 9601\n  world: mm6\n  file: fc_cellar.blv\n"), "field name: a new record needs");

    // A repeated record: the key, the number, the file or its stem is taken, by the game or by another mod.
    const std::string taken = refused(append("- number: 9601\n  world: mm6\n  file: oute3.odm\n  name: Again\n"),
        "world.mm6.map.oute3: a record with this key exists already, from the game");
    refused(append("- number: 151\n  world: mm6\n  file: fc_cellar.blv\n  name: Cellar\n"),
        "map number 151 is taken by world.mm6.map.oute3 of the game");
    refused(append("- number: 9601\n  world: mm7\n  file: oute3.odm\n  name: Elsewhere\n"),
        "map file oute3.odm is taken");
    refused(append("- number: 9601\n  world: mm7\n  file: oute3.blv\n  name: Under the town\n"),
        "map stem oute3 is taken");
    refused(append("- number: 9601\n  world: mm6\n  file: oute3_cellar.blv\n  name: Cellar\n"),
        "names an overlay of a map");
    refused(append(newMap + newMap), "exists already, from mod fc_cellar");
    const std::string twoMods = refused({contentModContribution("fc_cellar", ContentModOperation::Append, newMap),
        contentModContribution("fc_lantern", ContentModOperation::Append,
            "- number: 9602\n  world: mm6\n  file: fc_cellar.blv\n  name: Mine too\n")},
        "exists already, from mod fc_cellar");
    CHECK(textContains(twoMods, "fc_lantern tables/new.yml:1"));
    CHECK(textContains(twoMods, "the other is fc_cellar tables/new.yml:1"));

    // A stale expectation, a missing one, and one for a field the patch does not change.
    const std::string stale = refused(patch("- target: world.mm6.map.oute3\n  expect: {name: Old Sorpigal}\n"
        "  set: {name: X}\n"), "expected 'Old Sorpigal' but the field holds 'New Sorpigal'");
    CHECK(textContains(stale, "fc_cellar tables/patch.yml:2"));
    refused(patch("- target: world.mm6.map.oute3\n  set: {name: X}\n"), "expect must give the value");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal, refill_days: 168}\n"
        "  set: {name: X}\n"), "expect names a field that set does not change");
    // One good field does not carry a bad one in: the record applies whole or not at all.
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal, encounter_chance: 99}\n"
        "  set: {name: X, encounter_chance: 20}\n"), "expected '99' but the field holds '10'");

    // A target that is no record, and another mod's record without requiring that mod.
    refused(patch("- target: world.mm6.map.nowhere\n  expect: {name: A}\n  set: {name: B}\n"),
        "no record with this key");
    refused(patch("- target: 151\n  expect: {name: New Sorpigal}\n  set: {name: B}\n"), "no record with this key");
    refused({contentModContribution("fc_cellar", ContentModOperation::Append, newMap),
        contentModContribution("fc_lantern", ContentModOperation::Patch,
            "- target: world.mm6.map.fc_cellar\n  expect: {name: Saltwatch Cellar}\n  set: {name: Lit Cellar}\n")},
        "belongs to mod fc_cellar");

    // Values: a whole number in range, one line of text, nothing lossy, no clearing where the table has none.
    refused(patch("- target: world.mm6.map.oute3\n  expect: {encounter_chance: 10}\n  set: {encounter_chance: 12.5}\n"),
        "whole number");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {encounter_chance: 10}\n  set: {encounter_chance: 1e1}\n"),
        "whole number");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {encounter_chance: 10}\n  set: {encounter_chance: .inf}\n"),
        "whole number");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {encounter_chance: 10}\n  set: {encounter_chance: 101}\n"),
        "from 0 to 100");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: \"\"}\n"),
        "cannot be empty");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: \"a\\tb\"}\n"),
        "control character");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: [a, b]}\n"),
        "takes one value, not a list");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: ~}\n"),
        "must be one value");
    refused(append("- number: 9601\n  world: mm6\n  file: FC Cellar.blv\n  name: Cellar\n"), "map file name");
    refused(append("- number: 40000\n  world: mm6\n  file: fc_cellar.blv\n  name: Cellar\n"), "from 1 to 32767");
    refused(append(newMap + "  encounter1_count: 5-2\n"), "least count first");

    // Files that are no list of records, a repeated field, and an operation the table does not take.
    refused(append("number: 9601\n"), "list of records");
    refused(append("- number: 9601\n  number: 9602\n  world: mm6\n  file: fc_cellar.blv\n  name: C\n"), "twice");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: X}\n  delete: true\n"),
        "unknown or repeated");
    refused(patch("- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: X}\n"
        "- target: world.mm6.map.oute3\n  expect: {name: X}\n  set: {name: Y}\n"), "sets the field twice");
    refused({contentModContribution("fc_cellar", ContentModOperation::Attach, "- target: world.mm6.map.oute3\n")},
        "takes no attach records");

    // A cleared field where the table allows it, and values normalized as the table writes them.
    ContentModRows rows = shipped;
    ContentModTableProvenance provenance;
    std::string problems;
    REQUIRE_MESSAGE(composeMapStats(patch("- target: World.MM6.Map.OutE3\n"
        "  expect: {encounter1_monster: BGoblin, encounter1_count: \"3 - 5\", refill_days: \" 168 \"}\n"
        "  set: {encounter1_monster: \"\", encounter1_count: 4, refill_days: 0336}\n"), rows, provenance, problems),
        problems);
    const std::vector<MapStatsEntry> maps = typedMaps(rows);
    const MapStatsEntry *pTown = mapByFile(maps, "oute3.odm");
    CHECK(pTown->encounter1.monsterName.empty());
    CHECK(pTown->encounter1.minCount == 4);
    CHECK(pTown->encounter1.maxCount == 4);
    CHECK(pTown->respawnIntervalDays == 336);
}

TEST_CASE("content mods: the mods folder reads both formats, and a format 2 folder is never mounted")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = copyContentModFixture("first_change");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path assetRoot = root / "assets_dev";
    writeTextFile(assetRoot / "engine" / "data_tables" / "map_stats.txt",
        "\tMap Stats\n\t\tReset\n#\tName\tFile name\n1\tDagger Wound Island\tout01.odm\n");
    writeTextFile(assetRoot / "engine" / "data_tables" / "spells.txt", "game-spells");
    writeTextFile(assetRoot / "worlds" / "mm6" / "world.yml", "id: mm6\nname: MM6\n");
    writeTextFile(assetRoot / "worlds" / "mm6" / "maps" / "d01.blv", "game-map");

    // A format 1 mod beside them, as before.
    writeTextFile(mods / "legacy" / "mod.yml", manifestText("legacy"));
    writeTextFile(mods / "legacy" / "engine" / "data_tables" / "spells.txt", "legacy-spells");
    // Format 2 folders this game refuses: a layout that replaces game files, a declared file that is missing, one
    // behind a link, a table and an API this build does not have, and a format from the future.
    writeTextFile(mods / "replacer" / "mod.yml", contentManifestText("replacer",
        "tables:\n  - {table: map_stats, patch: tables/town.yml}\n"));
    writeTextFile(mods / "replacer" / "tables" / "town.yml", TownName);
    writeTextFile(mods / "replacer" / "engine" / "data_tables" / "spells.txt", "replaced-spells");
    writeTextFile(mods / "no_file" / "mod.yml", contentManifestText("no_file",
        "tables:\n  - {table: map_stats, patch: tables/town.yml}\n"));
    writeTextFile(mods / "linked" / "mod.yml", contentManifestText("linked",
        "tables:\n  - {table: map_stats, patch: tables/town.yml}\n"));
    std::filesystem::create_directories(mods / "linked" / "tables");
    std::error_code linkError;
    std::filesystem::create_symlink(mods / "replacer" / "tables" / "town.yml", mods / "linked" / "tables" / "town.yml",
        linkError);
    writeTextFile(mods / "spellbook" / "mod.yml", contentManifestText("spellbook",
        "tables:\n  - {table: spells, append: tables/spells.yml}\n"));
    writeTextFile(mods / "spellbook" / "tables" / "spells.yml", "- {number: 999, name: X}\n");
    writeTextFile(mods / "newer_api" / "mod.yml",
        "format: 2\nid: newer_api\nname: N\nversion: \"1.0\"\napi: \"1.9\"\nsave_schema: 1\n");
    writeTextFile(mods / "future" / "mod.yml", "format: 3\nid: future\nname: F\nversion: \"1.0\"\n");
    writeTextFile(mods / "enabled.yml", "format: 1\nenabled: [fc_cellar, legacy, replacer, no_file, linked, spellbook, "
        "newer_api, future, fc_lantern]\n");

    NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.find("fc_cellar") != nullptr);
    CHECK(catalog.find("fc_cellar")->format == 2);
    REQUIRE(catalog.find("fc_cellar")->contentManifest);
    CHECK_FALSE(catalog.find("fc_cellar")->manifest);
    REQUIRE(catalog.find("fc_cellar")->contentManifest->tables.size() == 3);
    CHECK(textContains(catalog.find("fc_cellar")->contentManifest->tables[0].text, "fc_cellar.blv"));
    CHECK(catalog.find("legacy")->format == 1);
    REQUIRE(catalog.find("legacy")->manifest);
    CHECK_FALSE(catalog.find("legacy")->contentManifest);
    CHECK_FALSE(catalog.find("replacer")->contentManifest);
    CHECK(textContains(catalog.find("replacer")->reason, "holds the folder engine/"));
    CHECK(textContains(catalog.find("no_file")->reason, "tables/town.yml is missing"));
    CHECK(catalog.find("future")->format == 3);
    CHECK(textContains(catalog.find("future")->reason, "format 3"));

    if (!linkError)
    {
        CHECK(textContains(catalog.find("linked")->reason, "link"));
    }

    resolveNamedMods(catalog, {});
    // Each format has its own order; a format 2 mod is never in the list that mounts over the game's files.
    CHECK(catalog.mountOrder == std::vector<std::string>{"legacy"});
    CHECK(catalog.contentOrder == std::vector<std::string>{"fc_cellar", "fc_lantern"});
    CHECK(catalog.find("fc_cellar")->state == NamedModState::On);
    CHECK(catalog.find("replacer")->state == NamedModState::Refused);
    CHECK(catalog.find("spellbook")->state == NamedModState::Refused);
    CHECK(textContains(catalog.find("spellbook")->reason, "spells"));
    CHECK(catalog.find("newer_api")->state == NamedModState::Refused);
    CHECK(textContains(catalog.find("newer_api")->reason, "1.9"));
    CHECK(catalog.find("future")->state == NamedModState::Refused);
    const std::vector<ContentModManifest> content = catalog.contentManifests();
    REQUIRE(content.size() == 2);
    CHECK(content[0].id == "fc_cellar");
    CHECK(content[1].id == "fc_lantern");
    CHECK(catalog.mountedManifests().size() == 1);

    // Switched off again, both formats stay installed and off.
    std::string error;
    REQUIRE(setNamedModEnabled(mods, "fc_lantern", false, error));
    NamedModCatalog without = readNamedModCatalog(mods);
    resolveNamedMods(without, {});
    CHECK(without.contentOrder == std::vector<std::string>{"fc_cellar"});
    CHECK(without.find("fc_lantern")->state == NamedModState::Off);

    // The game's start: the format 1 mod mounts as before; the content mod is on, readable only at its private path,
    // with the fingerprint a save records of it. None of its files is ever found at a game path.
    const AssetScaleProfile profile = createUniformAssetScaleProfile(AssetScaleTier::X1);
    InstalledContentOptions options;
    options.modsRoot = mods;
    AssetFileSystem fs;
    REQUIRE(fs.initialize(root, assetRoot, AssetScaleTier::X1, profile, "mm6", options));
    NamedModCatalog started;
    REQUIRE(mountNamedMods(fs, started));
    CHECK(started.mountOrder == std::vector<std::string>{"legacy"});
    CHECK(started.contentOrder == std::vector<std::string>{"fc_cellar"});
    CHECK(started.find("fc_cellar")->state == NamedModState::On);
    REQUIRE(started.find("fc_cellar")->contentManifest);
    CHECK(started.find("fc_cellar")->contentManifest->gameplayFingerprint.size() == 64);
    CHECK(fs.readTextFile(AssetFileSystem::privateModPath("fc_cellar", "tables/town.yml")).has_value());
    CHECK(fs.installedContentOptions().namedMods == std::vector<std::string>{"legacy"});
    REQUIRE(fs.installedContentOptions().privateMods.size() == 1);
    CHECK(fs.installedContentOptions().privateMods.front().id == "fc_cellar");
    CHECK(fs.readTextFile("engine/data_tables/spells.txt") == std::optional<std::string>("legacy-spells"));
    CHECK_FALSE(fs.exists("tables/new_maps.yml"));
    CHECK_FALSE(fs.exists("tables/town.yml"));

    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: the game's loader composes map_stats once, before the map registry")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const ContentModManifest cellar = contentManifestOf("first_change", "fc_cellar");
    const ContentModManifest lantern = contentManifestOf("first_change", "fc_lantern");

    // One load per selection: the asset file system is mounted once at a time.
    struct Loaded
    {
        bool loaded = false;
        std::vector<MapStatsEntry> maps;
        std::vector<std::string> problems;
        bool hasProvenance = false;
        std::string townNameOwner;
    };
    const auto load = [&sourceRoot](const std::vector<ContentModManifest> &mods)
    {
        Loaded result;
        AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm8"));
        GameDataLoader loader;
        loader.setContentMods(mods);
        result.loaded = loader.loadCommonForGameplay(assetFileSystem);
        result.maps = loader.getMapRegistry().getEntries();
        result.problems = loader.contentModProblems();

        if (const ContentModTableProvenance *pProvenance = loader.contentModProvenance("map_stats"))
        {
            result.hasProvenance = true;
            result.townNameOwner = pProvenance->textOwner(NewSorpigalKey, "name");
        }

        return result;
    };
    const auto entryByKey = [](const std::vector<MapStatsEntry> &maps, const std::string &canonicalId)
    {
        const MapStatsEntry *pFound = nullptr;

        for (const MapStatsEntry &entry : maps)
        {
            if (entry.canonicalId == canonicalId)
            {
                REQUIRE(pFound == nullptr);
                pFound = &entry;
            }
        }

        return pFound;
    };

    // No content mod: the registry as the game ships it, and nothing recorded.
    const Loaded shipped = load({});
    REQUIRE(shipped.loaded);
    CHECK_FALSE(shipped.hasProvenance);
    const MapStatsEntry *pShippedTown = entryByKey(shipped.maps, NewSorpigalKey);
    REQUIRE(pShippedTown != nullptr);
    CHECK(pShippedTown->name == "New Sorpigal");
    CHECK(entryByKey(shipped.maps, "world.mm6.map.fc_cellar") == nullptr);

    // Both mods: the registry holds the cellar exactly once and the town with both fields, every other map as shipped
    // (the worlds' own rows, the edges and the ownership applied after the composition included).
    const Loaded both = load({lantern, cellar});
    REQUIRE(both.loaded);
    CHECK(both.problems.empty());
    CHECK(both.maps.size() == shipped.maps.size() + 1);
    const MapStatsEntry *pCellar = entryByKey(both.maps, "world.mm6.map.fc_cellar");
    REQUIRE(pCellar != nullptr);
    CHECK(pCellar->id == 9601);
    CHECK(pCellar->fileName == "fc_cellar.blv");
    CHECK(pCellar->worldId == "mm6");
    CHECK(pCellar->name == "Saltwatch Cellar");
    CHECK(std::count_if(both.maps.begin(), both.maps.end(),
        [](const MapStatsEntry &entry) { return entry.id == 9601 || entry.fileName == "fc_cellar.blv"; }) == 1);
    const MapStatsEntry *pTown = entryByKey(both.maps, NewSorpigalKey);
    REQUIRE(pTown != nullptr);
    CHECK(pTown->name == "New Sorpigal and Saltwatch");
    CHECK(pTown->encounterChance == 25);
    CHECK(pTown->northTransition.has_value() == pShippedTown->northTransition.has_value());
    CHECK(pTown->mergedContinentId == pShippedTown->mergedContinentId);
    CHECK(both.hasProvenance);
    CHECK(both.townNameOwner == "fc_cellar");

    for (const MapStatsEntry &entry : shipped.maps)
    {
        if (entry.canonicalId == NewSorpigalKey)
        {
            continue;
        }

        const MapStatsEntry *pSame = entryByKey(both.maps, entry.canonicalId);
        REQUIRE(pSame != nullptr);
        CHECK(pSame->id == entry.id);
        CHECK(pSame->name == entry.name);
        CHECK(pSame->fileName == entry.fileName);
        CHECK(pSame->worldId == entry.worldId);
    }

    // The two mods made to write the same field: the load is refused, with both of them named.
    ContentModManifest rival = lantern;
    rival.tables[0].text = "- target: world.mm6.map.oute3\n  expect: {name: New Sorpigal}\n  set: {name: Lantern Town}\n";
    const Loaded conflict = load({cellar, rival});
    CHECK_FALSE(conflict.loaded);
    REQUIRE(conflict.problems.size() == 1);
    CHECK(textContains(conflict.problems[0], "fc_lantern tables/town.yml:3"));
    CHECK(textContains(conflict.problems[0], "fc_cellar tables/town.yml:3"));
    CHECK(textContains(conflict.problems[0], "world.mm6.map.oute3 field name"));
}

// The shared installer (game/content/ContentModInstaller.h): oymap mod install --layout named and the game's Mods page.
namespace
{
uint32_t zipCrc32(const std::string &data)
{
    uint32_t crc = 0xffffffffu;

    for (const unsigned char byte : data)
    {
        crc ^= byte;

        for (int bit = 0; bit < 8; ++bit)
        {
            crc = (crc >> 1) ^ (0xedb88320u & (0u - (crc & 1u)));
        }
    }

    return ~crc;
}

void putZipNumber(std::string &out, uint32_t value, int bytes)
{
    for (int index = 0; index < bytes; ++index)
    {
        out.push_back(char((value >> (8 * index)) & 0xff));
    }
}

struct ZipEntry
{
    std::string name;
    std::string data;
    // The unix mode in the external attributes (0: none, as a Windows tool writes it).
    uint32_t unixMode = 0;
};

// A ZIP of stored entries, in the given order.
std::string storedModZip(const std::vector<ZipEntry> &entries)
{
    std::string archive;
    std::string directory;

    for (const ZipEntry &entry : entries)
    {
        const uint32_t offset = uint32_t(archive.size());
        const uint32_t checksum = zipCrc32(entry.data);
        putZipNumber(archive, 0x04034b50, 4);
        putZipNumber(archive, 20, 2);
        putZipNumber(archive, 0, 2);
        putZipNumber(archive, 0, 2);
        putZipNumber(archive, 0, 4);
        putZipNumber(archive, checksum, 4);
        putZipNumber(archive, uint32_t(entry.data.size()), 4);
        putZipNumber(archive, uint32_t(entry.data.size()), 4);
        putZipNumber(archive, uint32_t(entry.name.size()), 2);
        putZipNumber(archive, 0, 2);
        archive += entry.name;
        archive += entry.data;
        putZipNumber(directory, 0x02014b50, 4);
        // Made by: unix (3) when a mode is given.
        putZipNumber(directory, entry.unixMode != 0 ? (3u << 8) | 20u : 20u, 2);
        putZipNumber(directory, 20, 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, 0, 4);
        putZipNumber(directory, checksum, 4);
        putZipNumber(directory, uint32_t(entry.data.size()), 4);
        putZipNumber(directory, uint32_t(entry.data.size()), 4);
        putZipNumber(directory, uint32_t(entry.name.size()), 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, 0, 2);
        putZipNumber(directory, entry.unixMode << 16, 4);
        putZipNumber(directory, offset, 4);
        directory += entry.name;
    }

    const uint32_t directoryOffset = uint32_t(archive.size());
    archive += directory;
    putZipNumber(archive, 0x06054b50, 4);
    putZipNumber(archive, 0, 2);
    putZipNumber(archive, 0, 2);
    putZipNumber(archive, uint32_t(entries.size()), 2);
    putZipNumber(archive, uint32_t(entries.size()), 2);
    putZipNumber(archive, uint32_t(directory.size()), 4);
    putZipNumber(archive, directoryOffset, 4);
    putZipNumber(archive, 0, 2);
    return archive;
}

// A content mod with one quest row, at a version.
std::string installableManifest(const std::string &id, const std::string &version)
{
    return "format: 2\nid: " + id + "\nname: \"Mod " + id + "\"\nversion: \"" + version + "\"\napi: \"1.0\"\n"
        "save_schema: 1\nidRanges:\n  qbits: {begin: 150001, end: 150099}\ntables:\n"
        "  - {table: quests, append: tables/quests.yml}\n";
}

const char *InstallableQuests = "- number: 150001\n  text: \"A quest\"\n";

std::filesystem::path writeZip(const std::filesystem::path &path, const std::vector<ZipEntry> &entries)
{
    writeTextFile(path, storedModZip(entries));
    return path;
}

// Everything under a folder, as "<relative path>" lines.
std::vector<std::string> filesUnder(const std::filesystem::path &folder)
{
    std::vector<std::string> files;
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(folder, error), end; !error && entry != end;
         entry.increment(error))
    {
        files.push_back(entry->path().lexically_relative(folder).generic_string());
    }

    std::sort(files.begin(), files.end());
    return files;
}
}

TEST_CASE("content mod zip refuses dot-dot path")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    std::filesystem::create_directories(mods);
    ContentModInstallResult result;
    std::string error;

    for (const char *pName : {"pack/../evil.yml", "pack/tables/../../evil.yml", "/abs.yml", "pack/C:/x.yml",
             "pack\\tables\\x.yml"})
    {
        const std::filesystem::path zip = writeZip(root / "in.zip",
            {{"pack/mod.yml", installableManifest("zz", "1.0.0")}, {"pack/tables/quests.yml", InstallableQuests},
                {pName, "x"}});
        CHECK_FALSE(installContentMod(zip, mods, result, error));
        CHECK_MESSAGE(textContains(error, "no path inside the mod"), error);
        CHECK(filesUnder(mods).empty());
    }

    CHECK_FALSE(std::filesystem::exists(root / "evil.yml"));
    // A type outside the allowed list and two names that differ only in case are refused the same way.
    std::filesystem::path zip = writeZip(root / "in.zip", {{"mod.yml", installableManifest("zz", "1.0.0")},
        {"tables/quests.yml", InstallableQuests}, {"tools/run.exe", "MZ"}});
    CHECK_FALSE(installContentMod(zip, mods, result, error));
    CHECK_MESSAGE(textContains(error, "run.exe"), error);
    zip = writeZip(root / "in.zip", {{"mod.yml", installableManifest("zz", "1.0.0")},
        {"tables/quests.yml", InstallableQuests}, {"Tables/Quests.yml", InstallableQuests}});
    CHECK_FALSE(installContentMod(zip, mods, result, error));
    CHECK_MESSAGE(textContains(error, "differ only in case"), error);
    CHECK(filesUnder(mods).empty());
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod zip refuses link")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    std::filesystem::create_directories(mods);
    ContentModInstallResult result;
    std::string error;
    const std::filesystem::path zip = writeZip(root / "in.zip",
        {{"mod.yml", installableManifest("zz", "1.0.0"), 0100644}, {"tables/quests.yml", "/etc/passwd", 0120777}});
    CHECK_FALSE(installContentMod(zip, mods, result, error));
    CHECK_MESSAGE(textContains(error, "tables/quests.yml is a link"), error);
    CHECK(filesUnder(mods).empty());

    // A folder with a link in it is refused as well.
    const std::filesystem::path folder = root / "folder";
    writeTextFile(folder / "mod.yml", installableManifest("zz", "1.0.0"));
    writeTextFile(root / "outside.yml", InstallableQuests);
    std::filesystem::create_directories(folder / "tables");
    std::error_code linkError;
    std::filesystem::create_symlink(root / "outside.yml", folder / "tables" / "quests.yml", linkError);

    if (!linkError)
    {
        CHECK_FALSE(installContentMod(folder, mods, result, error));
        CHECK_MESSAGE(textContains(error, "is a link"), error);
        CHECK(filesUnder(mods).empty());
    }

    std::filesystem::remove_all(root);
}

TEST_CASE("content mod install refuses music over its own cap")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    std::filesystem::create_directories(mods);
    ContentModInstallResult result;
    std::string error;
    const std::filesystem::path folder = root / "zz";
    writeTextFile(folder / "mod.yml", installableManifest("zz", "1.0.0"));
    writeTextFile(folder / "tables" / "quests.yml", InstallableQuests);
    writeTextFile(folder / "assets" / "music" / "zz_theme.mp3", "");
    // Sparse: only its size is read before the refusal.
    std::filesystem::resize_file(folder / "assets" / "music" / "zz_theme.mp3", 25u * 1024u * 1024u);

    // Below the 256 MiB of any other file, above the 24 MiB a music track may have (Engine::modFileSizeLimit).
    CHECK_FALSE(installContentMod(folder, mods, result, error));
    CHECK_MESSAGE(textContains(error, "assets/music/zz_theme.mp3 is larger than 24 MiB"), error);
    CHECK(filesUnder(mods).empty());
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod zip one root manifest")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;

    // Under its one folder (whatever the folder's name): installed under its id, the folder's prefix dropped.
    std::filesystem::path zip = writeZip(root / "in.zip", {{"zz-1.0.0/mod.yml", installableManifest("zz", "1.0.0")},
        {"zz-1.0.0/tables/quests.yml", InstallableQuests}, {"__MACOSX/zz-1.0.0/._mod.yml", "x"}});
    REQUIRE_MESSAGE(installContentMod(zip, mods, result, error), error);
    CHECK(result.id == "zz");
    CHECK(result.format == 2);
    CHECK(result.version == "1.0.0");
    CHECK_FALSE(result.updated);
    CHECK(filesUnder(mods) == std::vector<std::string>{"zz", "zz/mod.yml", "zz/tables", "zz/tables/quests.yml"});
    CHECK(readTextFile(mods / "zz" / "tables" / "quests.yml") == InstallableQuests);

    // Two manifests, none, or one below the top folder's level: refused before anything is written.
    for (const std::vector<ZipEntry> &entries : std::vector<std::vector<ZipEntry>>{
             {{"a/mod.yml", installableManifest("aa", "1.0.0")}, {"b/mod.yml", installableManifest("bb", "1.0.0")}},
             {{"a/tables/quests.yml", InstallableQuests}},
             {{"a/b/mod.yml", installableManifest("aa", "1.0.0")}}})
    {
        zip = writeZip(root / "in.zip", entries);
        CHECK_FALSE(installContentMod(zip, mods, result, error));
        CHECK_MESSAGE(textContains(error, "holds no mod.yml at its top or under its one folder"), error);
    }

    // A folder whose files the game's reader refuses (a declared table that is missing).
    writeTextFile(root / "broken" / "mod.yml", installableManifest("broken", "1.0.0"));
    CHECK_FALSE(installContentMod(root / "broken", mods, result, error));
    CHECK_MESSAGE(textContains(error, "the game does not read it"), error);
    CHECK(filesUnder(mods) == std::vector<std::string>{"zz", "zz/mod.yml", "zz/tables", "zz/tables/quests.yml"});
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod install leaves new mod off")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    writeTextFile(root / "zz" / "mod.yml", installableManifest("zz", "1.0.0"));
    writeTextFile(root / "zz" / "tables" / "quests.yml", InstallableQuests);
    ContentModInstallResult result;
    std::string error;

    // Without an enabled list there is none afterwards; with one, it is left byte for byte.
    REQUIRE_MESSAGE(installContentMod(root / "zz", mods, result, error), error);
    CHECK_FALSE(std::filesystem::exists(mods / EnabledModListFileName));
    CHECK(readNamedModCatalog(mods).find("zz") != nullptr);
    CHECK(readNamedModCatalog(mods).enabledIds.empty());

    const std::string enabled = "format: 1\nenabled: [other]\n";
    writeTextFile(mods / EnabledModListFileName, enabled);
    writeTextFile(root / "yy" / "mod.yml", installableManifest("yy", "1.0.0"));
    writeTextFile(root / "yy" / "tables" / "quests.yml", InstallableQuests);
    REQUIRE_MESSAGE(installContentMod(root / "yy", mods, result, error), error);
    CHECK(readTextFile(mods / EnabledModListFileName) == enabled);
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod update keeps enabled state")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;
    const std::filesystem::path first = writeZip(root / "zz-1.zip", {{"mod.yml", installableManifest("zz", "1.0.0")},
        {"tables/quests.yml", InstallableQuests}});
    const std::filesystem::path second = writeZip(root / "zz-2.zip", {{"mod.yml", installableManifest("zz", "1.1.0")},
        {"tables/quests.yml", InstallableQuests}, {"README.md", "Read me"}});
    REQUIRE_MESSAGE(installContentMod(first, mods, result, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", true, error), error);
    const std::string enabled = readTextFile(mods / EnabledModListFileName);

    // The update: the new version in place, the old one kept, the enabled list untouched.
    REQUIRE_MESSAGE(installContentMod(second, mods, result, error), error);
    CHECK(result.updated);
    CHECK(result.previousVersion == "1.0.0");
    CHECK(textContains(readTextFile(mods / "zz" / "mod.yml"), "1.1.0"));
    CHECK(std::filesystem::exists(mods / "zz" / "README.md"));
    CHECK(textContains(readTextFile(mods / ContentModPreviousFolder / "zz" / "mod.yml"), "1.0.0"));
    CHECK(readTextFile(mods / EnabledModListFileName) == enabled);
    CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));

    // The rollback swaps them back, and again.
    REQUIRE_MESSAGE(rollbackContentMod(mods, "zz", error), error);
    CHECK(textContains(readTextFile(mods / "zz" / "mod.yml"), "1.0.0"));
    CHECK(textContains(readTextFile(mods / ContentModPreviousFolder / "zz" / "mod.yml"), "1.1.0"));
    CHECK(readTextFile(mods / EnabledModListFileName) == enabled);
    REQUIRE_MESSAGE(rollbackContentMod(mods, "zz", error), error);
    CHECK(textContains(readTextFile(mods / "zz" / "mod.yml"), "1.1.0"));
    CHECK_FALSE(rollbackContentMod(mods, "yy", error));
    CHECK(textContains(error, "no earlier version of yy"));
    CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mod install interrupted keeps previous")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    ContentModInstallResult result;
    std::string error;
    writeTextFile(root / "zz" / "mod.yml", installableManifest("zz", "1.0.0"));
    writeTextFile(root / "zz" / "tables" / "quests.yml", InstallableQuests);
    REQUIRE_MESSAGE(installContentMod(root / "zz", mods, result, error), error);
    REQUIRE_MESSAGE(setNamedModEnabled(mods, "zz", true, error), error);
    const std::string enabled = readTextFile(mods / EnabledModListFileName);

    // An install that stopped half way (a crash, a power cut) left its staging folder behind.
    writeTextFile(mods / ContentModStagingFolder / "zz-1" / "mod.yml", installableManifest("zz", "9.0.0"));
    // An update that fails its check is written into a staging folder of its own and removed again.
    const std::filesystem::path broken = writeZip(root / "zz-2.zip", {{"mod.yml", installableManifest("zz", "2.0.0")}});
    CHECK_FALSE(installContentMod(broken, mods, result, error));
    CHECK(textContains(readTextFile(mods / "zz" / "mod.yml"), "1.0.0"));
    CHECK(readTextFile(mods / EnabledModListFileName) == enabled);
    CHECK_FALSE(std::filesystem::exists(mods / ContentModStagingFolder / "zz-2"));
    CHECK_FALSE(std::filesystem::exists(mods / ContentModPreviousFolder));

    // The game sees the installed version only, and the next install goes through.
    const NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.find("zz") != nullptr);
    CHECK(catalog.find("zz")->contentManifest->versionText == "1.0.0");
    writeTextFile(root / "zz" / "mod.yml", installableManifest("zz", "1.0.1"));
    REQUIRE_MESSAGE(installContentMod(root / "zz", mods, result, error), error);
    CHECK(textContains(readTextFile(mods / "zz" / "mod.yml"), "1.0.1"));
    CHECK(readTextFile(mods / EnabledModListFileName) == enabled);
    std::filesystem::remove_all(root);
}

TEST_CASE("catalogue skips staging folders")
{
    const std::filesystem::path root = makeTemporaryRoot();
    const std::filesystem::path mods = root / "mods";
    writeTextFile(mods / "zz" / "mod.yml", installableManifest("zz", "1.0.0"));
    writeTextFile(mods / "zz" / "tables" / "quests.yml", InstallableQuests);
    // Mod folders inside the installer's own folders, and a dot folder at the top with a manifest of its own.
    for (const std::filesystem::path &folder : {mods / ContentModStagingFolder / "zz-1",
             mods / ContentModPreviousFolder / "zz", mods / ".hidden"})
    {
        writeTextFile(folder / "mod.yml", installableManifest("zz", "0.9.0"));
        writeTextFile(folder / "tables" / "quests.yml", InstallableQuests);
    }

    writeTextFile(mods / EnabledModListFileName, "format: 1\nenabled: [zz]\n");
    const NamedModCatalog catalog = readNamedModCatalog(mods);
    REQUIRE(catalog.mods.size() == 1);
    CHECK(catalog.mods[0].id == "zz");
    REQUIRE(catalog.mods[0].contentManifest);
    CHECK(catalog.mods[0].contentManifest->versionText == "1.0.0");
    std::filesystem::remove_all(root);
}
