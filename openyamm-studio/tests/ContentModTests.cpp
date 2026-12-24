#include "core/Mods.h"
#include "core/RgbaPng.h"
#include "core/Schema.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModTableCatalog.h"

#include "doctest/doctest.h"
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <filesystem>
#include <fstream>
#include <optional>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// Content mods (mod.yml format 2): the studio reads the game's own envelope reader and table catalogue from the
// shared core, and its schema describes the same manifest.
namespace
{
using namespace OpenYAMM::Studio;

std::filesystem::path contentModFixtures()
{
    return std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path() / "tests" / "fixtures" / "content_mods";
}

std::string readFixture(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    REQUIRE_MESSAGE(file.is_open(), path.string());
    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

std::vector<SchemaIssue> manifestIssues(const std::string &text)
{
    return SchemaSet::builtIn().validate(YAML::Load(text), "mod2.schema.json");
}
}

TEST_CASE("content mods: the manifest schema lists every table the game publishes")
{
    const YAML::Node schema = SchemaSet::builtIn().root("mod2.schema.json");
    const std::vector<std::string> examples = schema["$defs"]["tableName"]["examples"].as<std::vector<std::string>>();
    CHECK(examples == OpenYAMM::Game::contentModTableNames());
}

TEST_CASE("content mods: the format 2 schema and the game's reader accept the design's examples")
{
    for (const char *pMod : {"design/saltwatch", "design/saltwatch_cs", "first_change/fc_cellar",
             "first_change/fc_lantern"})
    {
        CAPTURE(pMod);
        const std::filesystem::path folder = contentModFixtures() / pMod;
        const std::string text = readFixture(folder / "mod.yml");
        const std::vector<SchemaIssue> issues = manifestIssues(text);

        for (const SchemaIssue &issue : issues)
        {
            CAPTURE(issue.path);
            CAPTURE(issue.message);
            CHECK(false);
        }

        std::string error;
        const std::optional<OpenYAMM::Game::ContentModManifest> manifest =
            OpenYAMM::Game::parseContentModManifest(text, folder.filename().string(), error);
        CHECK_MESSAGE(manifest.has_value(), error);
    }

    // The table catalogue is the game's: the first change is playable, the design's other tables are not yet.
    REQUIRE(OpenYAMM::Game::findContentModTable("map_stats") != nullptr);
    CHECK(OpenYAMM::Game::findContentModTable("map_stats")->allows(OpenYAMM::Game::ContentModOperation::Patch));
    const auto *pSpells = OpenYAMM::Game::findContentModTable("spells");
    REQUIRE(pSpells != nullptr);
    CHECK(pSpells->allows(OpenYAMM::Game::ContentModOperation::Patch));
    CHECK_FALSE(pSpells->allows(OpenYAMM::Game::ContentModOperation::Append));
    REQUIRE(OpenYAMM::Game::findContentModTable("item_sets") != nullptr);
}

TEST_CASE("content mods: the format 2 schema refuses format 1's operations and layout")
{
    const std::string head = "format: 2\nid: a_mod\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n";
    CHECK(manifestIssues(head).empty());
    CHECK(manifestIssues(head + "tables:\n  - {table: map_stats, patch: tables/a.yml}\n").empty());

    CHECK_FALSE(manifestIssues("format: 1\nid: a_mod\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\n").empty());
    CHECK_FALSE(manifestIssues("format: 2\nid: a_mod\nname: A\nversion: \"1.0.0\"\n").empty());
    CHECK_FALSE(manifestIssues("format: 2\nid: A Mod\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\n").empty());
    CHECK_FALSE(manifestIssues(head + "map_numbers: [9306]\n").empty());
    CHECK_FALSE(manifestIssues(head + "tables:\n  - {table: map_stats, override: tables/a.yml}\n").empty());
    CHECK_FALSE(manifestIssues(head + "tables:\n  - {table: map_stats, replace: tables/a.yml}\n").empty());
    CHECK_FALSE(manifestIssues(head + "tables:\n  - {table: map_stats}\n").empty());
    CHECK_FALSE(manifestIssues(
        head + "tables:\n  - {table: map_stats, append: tables/a.yml, patch: tables/b.yml}\n").empty());
    CHECK_FALSE(manifestIssues(head + "tables:\n  - {table: map_stats.txt, append: tables/a.yml}\n").empty());
    CHECK_FALSE(manifestIssues(head + "maps:\n  - {world: mm6, file: a.blv, kind: copy}\n").empty());
    CHECK_FALSE(manifestIssues(head + "scripts: [events/a.txt]\n").empty());
    CHECK_FALSE(manifestIssues(head + "requires:\n  - {mod: b_mod}\n").empty());

    // The format 1 schema keeps reading only format 1.
    CHECK_FALSE(SchemaSet::builtIn().validate(YAML::Load(head), "mod.schema.json").empty());
}

TEST_CASE("content mods: the format 2 schema and the game's reader agree on bindings, id limits and the id length")
{
    using namespace OpenYAMM::Game;
    const std::string head = "format: 2\nid: a_mod\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n";
    std::string error;

    // Bindings: a known kind and a .yml file inside the mod, once per kind.
    const std::string bindings = "bindings:\n  - {kind: actor_models, file: models/actors.yml}\n"
        "  - {kind: sky, file: rendering/sky.yml}\n";
    CHECK(manifestIssues(head + bindings).empty());
    const std::optional<ContentModManifest> bound = parseContentModManifest(head + bindings, "a_mod", error);
    REQUIRE_MESSAGE(bound, error);
    REQUIRE(bound->bindings.size() == 2);
    CHECK(bound->findBinding("sky")->path == "rendering/sky.yml");

    for (const std::string &bad : {std::string("bindings:\n  - {kind: textures, file: a.yml}\n"),
             std::string("bindings:\n  - {kind: sky}\n"),
             std::string("bindings:\n  - {kind: sky, file: rendering/sky.yml, colour: red}\n")})
    {
        CAPTURE(bad);
        CHECK_FALSE(manifestIssues(head + bad).empty());
        CHECK_FALSE(parseContentModManifest(head + bad, "a_mod", error));
    }

    // Id ranges: the lookups the game knows, within what each can hold.
    CHECK(manifestIssues(head + "idRanges:\n  qbits: {begin: 10000, end: 10099}\n  sprites: {begin: 5001, end: 5002}\n"
        "  npc_topics: {begin: 61001, end: 61099}\n  items: {begin: 14001, end: 14099}\n").empty());
    CHECK_FALSE(manifestIssues(head + "idRanges:\n  qbits: {begin: 500, end: 600}\n").empty());
    CHECK_FALSE(manifestIssues(head + "idRanges:\n  items: {begin: 70000, end: 70010}\n").empty());
    CHECK_FALSE(manifestIssues(head + "idRanges:\n  maps: {begin: 40000, end: 40001}\n").empty());
    CHECK_FALSE(manifestIssues(head + "idRanges:\n  spells: {begin: 1, end: 2}\n").empty());

    // One id length for the game, the schema and Studio: 48 characters.
    const std::string longest(ContentModIdMaxLength, 'a');
    const std::string longer(ContentModIdMaxLength + 1, 'a');
    CHECK(isValidContentModId(longest));
    CHECK_FALSE(isValidContentModId(longer));
    CHECK(manifestIssues("format: 2\nid: " + longest + "\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\n").empty());
    CHECK_FALSE(manifestIssues("format: 2\nid: " + longer + "\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\n").empty());

    // Scripts (global or bound to a map), the QBits they may write and the names they give the mod's numbers.
    const std::string scripted = head + "idRanges:\n  qbits: {begin: 10000, end: 10099}\n"
        "  items: {begin: 14001, end: 14099}\nscripts:\n  - events/global.lua\n"
        "  - {file: events/cellar.lua, map: d01.blv}\nwrites_qbits:\n  - {qbit: 230, reason: The cellar opens}\n"
        "aliases:\n  qbits: {cellar_open: 10001}\n  items: {seal: 14002}\n";
    CHECK(manifestIssues(scripted).empty());
    CHECK_MESSAGE(parseContentModManifest(scripted, "a_mod", error), error);

    for (const std::string &bad : {std::string("scripts:\n  - {file: events/a.lua}\n"),
             std::string("scripts:\n  - {file: events/a.lua, map: d01}\n"),
             std::string("scripts:\n  - {file: events/a.txt, map: d01.blv}\n"),
             std::string("scripts:\n  - {file: events/a.lua, map: d01.blv, when: night}\n"),
             std::string("writes_qbits:\n  - {qbit: 230}\n"),
             std::string("writes_qbits:\n  - {qbit: 230, reason: \"\"}\n"),
             std::string("idRanges:\n  items: {begin: 14001, end: 14099}\naliases:\n  items: {Seal: 14002}\n"),
             std::string("idRanges:\n  items: {begin: 14001, end: 14099}\naliases:\n  spells: {seal: 14002}\n"),
             std::string("idRanges:\n  items: {begin: 14001, end: 14099}\naliases:\n  items: {seal: many}\n")})
    {
        CAPTURE(bad);
        CHECK_FALSE(manifestIssues(head + bad).empty());
        CHECK_FALSE(parseContentModManifest(head + bad, "a_mod", error));
    }

    // The new tables are the game's.
    REQUIRE(findContentModTable("item_effects") != nullptr);
    CHECK(findContentModTable("item_effects")->allows(ContentModOperation::Append));
    CHECK_FALSE(findContentModTable("item_effects")->allows(ContentModOperation::Patch));
    REQUIRE(findContentModTable("kill_credits") != nullptr);
    CHECK(findContentModTable("kill_credits")->findField("set_qbits") != nullptr);

    // The example mod's manifest passes the schema and the reader.
    const std::filesystem::path example = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path() / "examples"
        / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle" / "mod.yml";
    const std::string exampleText = readFixture(example);

    for (const SchemaIssue &issue : manifestIssues(exampleText))
    {
        CAPTURE(issue.path);
        CAPTURE(issue.message);
        CHECK(false);
    }

    CHECK_MESSAGE(parseContentModManifest(exampleText, "bloodmoon_isle", error), error);
}

// Studio's mod tools (core/Mods.h): the checks, the pack that keeps what it did not write, and the installs.
namespace
{
const std::filesystem::path StudioRepository = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path();

std::filesystem::path modScratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_mods_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void writeModFile(const std::filesystem::path &path, const std::string &text)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << text;
}

// The example mod's folder copied into `mods`.
std::filesystem::path exampleModCopy(const std::filesystem::path &mods)
{
    const std::filesystem::path folder = mods / "bloodmoon_isle";
    std::filesystem::create_directories(mods);
    std::filesystem::copy(StudioRepository / "examples" / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle",
        folder, std::filesystem::copy_options::recursive);
    return folder;
}

bool anyContains(const std::vector<std::string> &lines, const std::string &part)
{
    return std::any_of(lines.begin(), lines.end(),
        [&part](const std::string &line) { return line.find(part) != std::string::npos; });
}

std::string allLines(const std::vector<std::string> &lines)
{
    std::string all;

    for (const std::string &line : lines)
    {
        all += line + "\n";
    }

    return all;
}
}

TEST_CASE("content mods: an unpublished table cannot silently disappear from a mount or ship in a ZIP")
{
    const std::filesystem::path root = modScratch("unknown");
    const std::filesystem::path folder = root / "probe";
    writeModFile(folder / "mod.yml", "format: 2\nid: probe\nname: Probe\nversion: \"1.0.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nworlds: [mm7]\ntables:\n  - {table: spells, append: rows.yml}\n");
    writeModFile(folder / "rows.yml", "- {number: 1}\n");
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
    std::string error;
    CHECK_FALSE(stageContentMod(folder, OPENYAMM_DEV_ASSETS_DIR, root / "mount", tables, warnings, error));
    CHECK(error.find("table 'spells'") != std::string::npos);
    CHECK_FALSE(std::filesystem::exists(root / "mount"));
    ModZipResult result;
    error.clear();
    CHECK_FALSE(zipMod(folder, root / "dist", result, error));
    CHECK(error.find("table 'spells'") != std::string::npos);
    CHECK_FALSE(std::filesystem::exists(root / "dist"));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check of the example is clean, with its contributions, numbers and maps")
{
    ModCheckRequest request;
    request.modFolder = StudioRepository / "examples" / "mods" / "bloodmoon_isle" / "mods" / "bloodmoon_isle";
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = request.modFolder.parent_path();
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.clean(), (allLines(report.problems) + allLines(report.conflicts)));
    CHECK(report.id == "bloodmoon_isle");
    CHECK(anyContains(report.owns, "qbits 140001-140099"));
    CHECK(anyContains(report.owns, "items records 14001, 14002"));

    // The example grows: every table entry of its manifest (as the game reads it) is reported, in its order, and each
    // adds or changes something.
    const std::optional<OpenYAMM::Game::ContentModManifest> manifest = OpenYAMM::Game::parseContentModManifest(
        readFixture(request.modFolder / "mod.yml"), "bloodmoon_isle", error);
    REQUIRE_MESSAGE(manifest, error);
    REQUIRE(report.contributions.size() == manifest->tables.size());

    for (size_t index = 0; index < manifest->tables.size(); ++index)
    {
        const ModCheckContribution &contribution = report.contributions[index];
        CAPTURE(contribution.table);
        CAPTURE(contribution.file);
        CHECK(contribution.table == manifest->tables[index].table);
        CHECK(contribution.file == manifest->tables[index].path);
        CHECK(contribution.records + contribution.fields > 0);
    }

    // The contributions this test relies on, by name.
    const auto findContribution = [&report](const std::string &table, const std::string &operation)
    {
        const auto found = std::find_if(report.contributions.begin(), report.contributions.end(),
            [&](const ModCheckContribution &contribution)
            { return contribution.table == table && contribution.operation == operation; });
        return found == report.contributions.end() ? nullptr : &*found;
    };

    for (const auto &[pTable, pOperation] : {std::pair{"map_stats", "append"}, std::pair{"quests", "append"},
             std::pair{"items", "append"}, std::pair{"npcs", "attach"}, std::pair{"hand_ins", "append"},
             std::pair{"boat_routes", "attach"}})
    {
        CAPTURE(pTable);
        CHECK(findContribution(pTable, pOperation) != nullptr);
    }

    REQUIRE(findContribution("items", "append") != nullptr);
    CHECK(findContribution("items", "append")->records >= 2);

    // Its two new maps and its overlay of Evenmorn Island, with one addition per entry of its operations file.
    const auto findMap = [&report](const std::string &file)
    {
        const auto found = std::find_if(report.maps.begin(), report.maps.end(),
            [&file](const ModCheckMap &map) { return map.file == file; });
        return found == report.maps.end() ? nullptr : &*found;
    };

    REQUIRE(findMap("bloodmoonisle.odm") != nullptr);
    CHECK(findMap("bloodmoonisle.odm")->kind == "new");
    REQUIRE(findMap("bloodmoon.blv") != nullptr);
    CHECK(findMap("bloodmoon.blv")->kind == "new");
    const ModCheckMap *pOverlay = findMap("out09.odm");
    REQUIRE(pOverlay != nullptr);
    CHECK(pOverlay->kind == "overlay");
    const YAML::Node operations = YAML::Load(readFixture(request.modFolder / "maps" / "out09.yml"));
    REQUIRE(operations.IsSequence());
    CHECK(pOverlay->additions == operations.size());
    CHECK(pOverlay->additions >= 2);

    // Its game check: the mod on, a new game on the map it changes, and each of its maps loaded.
    const std::string scenario = modCheckScenario(report, request.modFolder, {}, "check_mods");
    CHECK(scenario.find("bloodmoon_isle\"\nsteps:") != std::string::npos);
    CHECK(scenario.find("new_game_flow: {start_map: out09.odm}") != std::string::npos);
    CHECK(scenario.find("load_map: {map: bloodmoon.blv}") != std::string::npos);

    // Its translation template has the game's contexts.
    std::string pot;
    std::vector<std::string> warnings;
    REQUIRE_MESSAGE(contentModPot(request.modFolder, request.assetRoot, pot, warnings, error), error);
    CHECK(pot.find("msgctxt \"item:14002.name\"\nmsgid \"Blood Moon Seal\"") != std::string::npos);
    CHECK(pot.find("msgctxt \"hand_in:61003.not_ready_text\"") != std::string::npos);
    CHECK(pot.find("msgctxt \"map_addition:out09/signal_brazier.hint\"") != std::string::npos);
}

TEST_CASE("content mods: mod check notes a new map on its world's continent and refuses an unknown continent")
{
    const std::filesystem::path root = modScratch("continent");
    const std::filesystem::path example = exampleModCopy(root / "mods");
    const std::string rows = readFixture(example / "tables" / "bolster_maps.yml");
    const size_t dungeon = rows.find("- number: 9673\n");
    REQUIRE(dungeon != std::string::npos);
    const size_t next = rows.find("- number:", dungeon + 1);
    ModCheckRequest request;
    request.modFolder = example;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;

    // The dungeon's row gone, as in the releases packed before 2026-12-20: it is on its world's continent, MM7's
    // Antagarich (2, that of the start map 7out01.odm), noted; the game loads it so.
    writeModFile(example / "tables" / "bolster_maps.yml",
        rows.substr(0, dungeon) + (next == std::string::npos ? std::string() : rows.substr(next)));
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.clean(), allLines(report.problems));
    CHECK_MESSAGE(anyContains(report.warnings, "bloodmoon_isle: its new map bloodmoon.blv has no bolster_maps row with "
        "a continent: it is on its world's, 2 (that of 7out01.odm)"), allLines(report.warnings));

    // On a continent the game has no row for.
    writeModFile(example / "tables" / "bolster_maps.yml",
        rows.substr(0, dungeon) + "- number: 9673\n  continent: 77\n"
            + (next == std::string::npos ? std::string() : rows.substr(next)));
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    REQUIRE_MESSAGE(report.problems.size() == 1, allLines(report.problems));
    CHECK(report.problems[0] == "bloodmoon_isle: its new map bloodmoon.blv is on continent 77, which "
        "continent_settings has no row for");
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check names the undefined items of a new map's scene and of map additions")
{
    // The scenario's fixture: a goblin that carries item 4004 and another on the floor, beside a ruby.
    ModCheckRequest request;
    request.modFolder = StudioRepository / "tests" / "scenarios" / "mods" / "fixtures" / "content_undefined_items"
        / "fc_gap";
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_FALSE(report.clean());
    REQUIRE_MESSAGE(report.problems.size() == 2, allLines(report.problems));
    CHECK(report.problems[0] == "maps/fc_gap.scene.yml: monster 0 carries item 4004, which neither the game nor the "
        "mod has (items.txt)");
    CHECK(report.problems[1] == "maps/fc_gap.scene.yml: ground item 0 is item 4004, which neither the game nor the "
        "mod has (items.txt)");

    // An addition to a shipped map: the chest holds an item of the game, one of a world's and one of nobody's.
    const std::filesystem::path root = modScratch("undefined_items");
    writeModFile(root / "chest" / "mod.yml", "format: 2\nid: chest\nname: Chest\nversion: \"1.0.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nworlds: [mm7]\nmaps:\n"
        "  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n");
    writeModFile(root / "chest" / "maps" / "out09.yml", "- id: gap\n  add: chest\n  decoration: bag01\n"
        "  at: [9000, -3400]\n  items: [101, 10002, 4004]\n");
    request.modFolder = root / "chest";
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    REQUIRE_MESSAGE(report.problems.size() == 1, allLines(report.problems));
    CHECK(report.problems[0] == "maps/out09.yml:1: gap names item 4004, which neither the game nor the mod has "
        "(items.txt)");
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check reports collision")
{
    const std::filesystem::path root = modScratch("collision");
    const std::filesystem::path mods = root / "mods";
    const std::filesystem::path example = exampleModCopy(mods);
    // A rival that takes the example's QBits and adds the same journal line, and one that patches a field the example
    // does not touch.
    writeModFile(mods / "rival" / "mod.yml", "format: 2\nid: rival\nname: Rival\nversion: \"1.0.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nworlds: [mm7]\nidRanges:\n  qbits: {begin: 140050, end: 140150}\ntables:\n"
        "  - {table: quests, append: tables/quests.yml}\n");
    writeModFile(mods / "rival" / "tables" / "quests.yml", "- number: 140060\n  text: A rival quest\n");
    writeModFile(mods / "neighbour" / "mod.yml", "format: 2\nid: neighbour\nname: Neighbour\nversion: \"1.0.0\"\n"
        "api: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\nidRanges:\n  qbits: {begin: 150001, end: 150099}\ntables:\n"
        "  - {table: quests, append: tables/quests.yml}\n");
    writeModFile(mods / "neighbour" / "tables" / "quests.yml", "- number: 150001\n  text: A neighbour's quest\n");

    ModCheckRequest request;
    request.modFolder = example;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = mods;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(report.problems.empty());
    CHECK_FALSE(report.clean());
    REQUIRE_MESSAGE(report.conflicts.size() == 1, allLines(report.conflicts));
    CHECK(report.conflicts[0].starts_with("rival: "));
    CHECK(report.conflicts[0].find("qbits") != std::string::npos);

    // Without the other mods the example is clean again.
    request.modsRoot.clear();
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(report.clean());
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check refuses the monster models the game refuses")
{
    const std::filesystem::path root = modScratch("models");
    const std::filesystem::path mod = root / "fc_pit";
    std::filesystem::copy(std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path() / "tests" / "scenarios" / "mods"
            / "fixtures" / "content_monster" / "fc_pit", mod, std::filesystem::copy_options::recursive);
    const std::string models = readFixture(mod / "models/actors.yml");
    const std::string stats = readFixture(mod / "tables/monster_stats.yml");
    const auto problems = [&mod](const std::string &file, std::string text, const std::string &from,
                              const std::string &to)
    {
        const std::string before = text;
        const size_t at = text.find(from);
        REQUIRE_MESSAGE(at != std::string::npos, from);
        writeModFile(mod / file, text.replace(at, from.size(), to));
        ModCheckRequest request;
        request.modFolder = mod;
        request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
        ModCheckReport report;
        std::string error;
        REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
        writeModFile(mod / file, before);
        return allLines(report.problems);
    };
    const auto modelProblems = [&](const std::string &from, const std::string &to)
    {
        return problems("models/actors.yml", models, from, to);
    };
    const auto names = [](const std::string &text, const std::string &part)
    {
        CHECK_MESSAGE(text.find(part) != std::string::npos, text);
    };

    // The fixture itself: nothing of its models.
    const std::string clean = modelProblems("scale: 100", "scale: 101");
    CHECK_MESSAGE(clean.find("models/actors.yml") == std::string::npos, clean);

    names(modelProblems("scale: 100", "scale: 100\n  scale_reference: Goblin A"),
        "models/actors.yml: Pit Wisp A: scale_reference sizes a model by the game's sprites");
    names(modelProblems("    cast: Attack\n", "    cast: Chant\n"), "animation cast: the model has no clip Chant");
    names(modelProblems("    events:\n", "    events:\n      roar: {effect: {id: x}}\n"), "unknown role roar");
    names(modelProblems("descriptor: Pit Wisp B", "descriptor: Pit Wisp A"), "Pit Wisp A: it is bound twice");
    names(modelProblems("scale: 100", "scale: 100\n  attack_timing: sprites"), "attack_timing must be sprite or clip");
    // The game finds a file in any letter case.
    const std::string otherCase = modelProblems("assets/models/pit_wisp.glb", "assets/models/Pit_Wisp.glb");
    CHECK_MESSAGE(otherCase.find("cannot be read") == std::string::npos, otherCase);
    names(modelProblems("    attack_ranged: Attack\n    hit", "    hit"), "clips needs attack_ranged");
    names(modelProblems("descriptor: Pit Wisp B", "descriptor: Goblin A"), "Goblin A: it is not a monster the mod adds");
    names(modelProblems("model: assets/models/pit_wisp.glb", "model: assets/models/gone.glb"),
        "assets/models/gone.glb: cannot be read");
    names(modelProblems("model: assets/models/pit_wisp.glb", "model: models/pit_wisp.glb"), "lies outside the mod's");

    // A spellcaster: fine with its cast clip, refused without it; so is an event of a cast it does not have.
    const std::string caster = "spell1_chance: 20, spell1: \"Fire Bolt,N,3\", attack1_type: Fire";
    const std::string casts = problems("tables/monster_stats.yml", stats, "attack1_type: Fire", caster);
    CHECK_MESSAGE(casts.find("models/actors.yml") == std::string::npos, casts);
    std::string castless = models;
    castless.erase(castless.find("    cast: Attack\n"), std::string("    cast: Attack\n").size());
    writeModFile(mod / "models/actors.yml", castless);
    names(problems("tables/monster_stats.yml", stats, "attack1_type: Fire", caster),
        "Pit Wisp A: the monster casts a spell, so animation needs a cast clip");
    names(problems("models/actors.yml", castless, "    events:\n", "    events:\n      cast: {impact: 0.5}\n"),
        "cast has an event but no clip");
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check loads actor behaviours, reads their calls and extracts their lines")
{
    const std::filesystem::path root = modScratch("behaviors");
    const std::filesystem::path mod = root / "mods" / "warded";
    writeModFile(mod / "mod.yml", "format: 2\nid: warded\nname: Warded\nversion: \"1.0.0\"\napi: \"1.1\"\n"
        "save_schema: 1\nworlds: [mm7]\nbindings:\n  - {kind: behaviors, file: models/behaviors.yml}\n");
    writeModFile(mod / "models/behaviors.yml", "schema: openyamm.actorBehaviors.v1\n"
        "behaviors: {warded/warden: assets/behaviors/warden.lua}\n");
    const std::string good = "local function shout(self) self:say(\"The ward holds!\") end\n"
        "return Behavior.define{onStart = function(self, s) shout(self) s.n = math.floor(self:hp()) end}\n";
    writeModFile(mod / "assets/behaviors/warden.lua", good);

    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));
    CHECK_FALSE(anyContains(report.warnings, "warden.lua"));

    std::string pot;
    std::vector<std::string> warnings;
    REQUIRE_MESSAGE(contentModPot(mod, OPENYAMM_DEV_ASSETS_DIR, pot, warnings, error), error);
    CHECK(pot.find("The ward holds!") != std::string::npos);

    writeModFile(mod / "assets/behaviors/warden.lua", "return Behavior.define{onStart = function(self, s)\n"
        "self:sing()\nself:setSpeed(\"fast\")\nevt.StatusText(\"x\")\nend}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(anyContains(report.problems, "warden.lua:2: self:sing is no function"), allLines(report.problems));
    CHECK_MESSAGE(anyContains(report.problems, "warden.lua:3: self:setSpeed: no call form"), allLines(report.problems));
    CHECK_MESSAGE(anyContains(report.problems, "warden.lua:4: evt is not there"), allLines(report.problems));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check refuses an event number the shipped map or another script has")
{
    const std::filesystem::path root = modScratch("event_clash");
    const std::filesystem::path mod = root / "mods" / "clash";
    writeModFile(mod / "mod.yml", "format: 2\nid: clash\nname: Clash\nversion: \"1.0.0\"\napi: \"1.0\"\n"
        "save_schema: 1\nworlds: [mm7]\nscripts:\n  - {file: events/arena.lua, map: 7d05.blv}\n"
        "  - {file: events/second.lua, map: 7d05.blv}\n");
    const auto registers = [&mod](const std::string &file, int eventId)
    {
        writeModFile(mod / "events" / file, "local text = \"Leave\"\nRegisterEvent(" + std::to_string(eventId)
            + ", text, function()\n    evt.StatusText(\"clash\")\nend)\n");
    };
    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;

    // 501 is the Arena's own way out.
    registers("arena.lua", 501);
    registers("second.lua", 41001);
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    REQUIRE_MESSAGE(report.problems.size() == 1, allLines(report.problems));
    CHECK_MESSAGE(report.problems.front().starts_with("events/arena.lua:2: "), report.problems.front());
    CHECK(anyContains(report.problems, "event 501 is already registered on this map"));
    CHECK(anyContains(report.problems, "7d05.blv"));

    // Two scripts of the mod itself on one number.
    registers("arena.lua", 41001);
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    REQUIRE_MESSAGE(report.problems.size() == 1, allLines(report.problems));
    CHECK(anyContains(report.problems, "events/second.lua:2: "));

    registers("arena.lua", 41002);
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check says what a replaced event of the game did")
{
    const std::filesystem::path root = modScratch("event_replacement");
    const std::filesystem::path mod = root / "mods" / "gatekeeper";
    const auto writeManifest = [&mod](const std::string &entries)
    {
        writeModFile(mod / "mod.yml", "format: 2\nid: gatekeeper\nname: Gatekeeper\nversion: \"1.0.0\"\napi: \"1.1\"\n"
            "save_schema: 1\nworlds: [mm7]\nscripts:\n  - {file: events/arena.lua, map: 7d05.blv}\n"
            "replaces_events:\n" + entries);
    };
    writeModFile(mod / "events" / "arena.lua", "mod.replaceEvent(501, \"Locked Gate\", function()\n"
        "    mod.original()\nend)\n");
    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;

    writeManifest("  - {map: 7d05.blv, event: 501, reason: The exit is locked}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));
    CHECK(anyContains(report.warnings, "event 501 of 7d05.blv (\"Leave the Arena\") does this in the game: leave to "
        "7out02.odm;"));
    const auto note = std::ranges::find_if(report.notes,
        [](const std::string &line) { return line.find("add expect: \"") != std::string::npos; });
    REQUIRE(note != report.notes.end());
    const std::string fingerprint = note->substr(note->find("expect: \"") + 9, 8);
    CHECK(manifestIssues(readFixture(mod / "mod.yml")).empty());

    // The recorded fingerprint says nothing until the event differs from it.
    writeManifest("  - {map: 7d05.blv, event: 501, reason: The exit is locked, expect: \"" + fingerprint + "\"}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_FALSE(anyContains(report.warnings, "is not the event the mod was written for"));
    CHECK_FALSE(anyContains(report.notes, "add expect"));
    CHECK(manifestIssues(readFixture(mod / "mod.yml")).empty());
    writeManifest("  - {map: 7d05.blv, event: 501, reason: The exit is locked, expect: \"00000000\"}\n"
        "  - {map: 7d05.blv, event: 41000, reason: Nothing there}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(anyContains(report.warnings, "is not the event the mod was written for"));
    CHECK(anyContains(report.warnings, "event 41000 of 7d05.blv is replaced by no script"));
    CHECK(anyContains(report.warnings, "event 41000 of 7d05.blv is no event the map has"));
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));

    // Undeclared: the game leaves the script out, so the check refuses it.
    writeManifest("  - {map: 7d05.blv, event: 41000, reason: Nothing there}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(anyContains(report.problems, "event 501 of 7d05.blv is not in mod.yml replaces_events"));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check runs the scripts beside the events the game generates and each ruleset's")
{
    const std::filesystem::path root = modScratch("generated_events");
    const std::filesystem::path mod = root / "mods" / "clasher";
    const std::string head = "format: 2\nid: clasher\nname: Clasher\nversion: \"1.0.0\"\napi: \"1.1\"\n"
        "save_schema: 1\nworlds: [mm7]\n";
    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;

    // A topic that answers from its table, and the same topic in a script.
    writeModFile(mod / "mod.yml", head + "idRanges:\n  npc_topics: {begin: 61101, end: 61101}\n"
        "  npc_texts: {begin: 61101, end: 61101}\ntables:\n  - {table: npc_topics, append: tables/topics.yml}\n"
        "  - {table: npc_texts, append: tables/texts.yml}\nscripts: [events/topics.lua]\n");
    writeModFile(mod / "tables" / "topics.yml", "- {number: 61101, title: The tide, text: 61101}\n");
    writeModFile(mod / "tables" / "texts.yml", "- {number: 61101, text: It turns.}\n");
    writeModFile(mod / "events" / "topics.lua", "RegisterGlobalEvent(61101, 'The tide', function() end)\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(anyContains(report.problems, "event 61101 is already registered"), allLines(report.problems));

    // A chest added to a shipped map takes the first number of the band.
    writeModFile(mod / "mod.yml", head + "maps:\n  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n"
        "scripts:\n  - {file: events/isle.lua, map: out09.odm}\n");
    writeModFile(mod / "maps" / "out09.yml", "- add: chest\n  id: cache\n  at: [8650, -3400]\n"
        "  decoration: bag01\n  items: [1]\n");
    writeModFile(mod / "events" / "isle.lua", "RegisterEvent(62000, 'Mine', function() end)\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(anyContains(report.problems, "event 62000 is already registered"), allLines(report.problems));

    // A number only MAW's script of the map has; a map there is none of.
    writeModFile(mod / "mod.yml", head + "scripts:\n  - {file: events/isle.lua, map: 7d06.blv}\n"
        "  - {file: events/gone.lua, map: nosuch.blv}\n");
    writeModFile(mod / "events" / "isle.lua", "RegisterEvent(60001, 'Mine', function() end)\n");
    writeModFile(mod / "events" / "gone.lua", "RegisterEvent(60001, 'Mine', function() end)\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(anyContains(report.problems, "under the ruleset maw"), allLines(report.problems));
    CHECK(anyContains(report.problems, "a script runs on nosuch.blv, which is no map"));

    // Declared, and no script on that map at all.
    writeModFile(mod / "mod.yml", head + "replaces_events:\n  - {map: 7d05.blv, event: 501, reason: Nothing}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(anyContains(report.warnings, "event 501 of 7d05.blv is replaced by no script"));
    CHECK_FALSE(anyContains(report.warnings, "does this in the game"));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check names what a script asks of mod.yml that is not there")
{
    const std::filesystem::path root = modScratch("script_names");
    const std::filesystem::path mod = root / "mods" / "namer";
    const auto writeManifest = [&mod](const std::string &api, const std::string &more)
    {
        writeModFile(mod / "mod.yml", "format: 2\nid: namer\nname: Namer\nversion: \"1.0.0\"\napi: \"" + api
            + "\"\nsave_schema: 1\nworlds: [mm7]\nidRanges:\n  qbits: {begin: 140900, end: 140901}\n"
            "scripts: [events/names.lua]\naliases: {qbits: {seal: 140900}}\n" + more);
    };
    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    writeModFile(mod / "events" / "names.lua", "mod.on(\"map_enter\", {cause = \"travel\"}, function(e)\n"
        "    if mod.setting(\"hint\") == 1 then evt.SetQuestBit(mod.qbit(\"seal\")) end\nend)\n");
    writeManifest("1.1", "settings:\n  - {id: hint, name: Hint, type: toggle, default: 1}\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));

    writeModFile(mod / "events" / "names.lua", "mod.on(\"map_enter\", {caus = \"travel\"}, function(e)\n"
        "    if mod.setting(\"hynt\") == 1 then evt.SetQuestBit(mod.qbit(\"seel\")) end\n"
        "    mod.ending(\"dawn\")\nend)\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(anyContains(report.problems, "events/names.lua:1: mod.on: map_enter has no field 'caus'"));
    CHECK(anyContains(report.problems, "events/names.lua:2: mod.yml settings has no 'hynt'"));
    CHECK(anyContains(report.problems, "events/names.lua:2: mod.yml aliases has no qbits named 'seel'"));
    CHECK(anyContains(report.problems, "events/names.lua:3: mod.yml endings has no 'dawn'"));

    // v3.28 has api 1.0 and neither of these.
    writeModFile(mod / "events" / "names.lua", "mod.modify(\"damage\", {}, function(hit) return hit.amount end)\n"
        "mod.on(\"spell_cast\", {}, function(e) end)\n");
    writeManifest("1.0", "");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK(anyContains(report.problems, "mod.modify needs api: \"1.1\""));
    CHECK(anyContains(report.problems, "mod.on(\"spell_cast\") needs api: \"1.1\""));

    // Behind mod.supports it is a reminder: such a mod runs in both games.
    writeModFile(mod / "events" / "names.lua", "if mod.supports(\"map_objects\", 4) then evt.GetMapActorHp(0) end\n"
        "mod.on(\"map_leave\", {map = \"Amber Island\"}, function(e) end)\n"
        "mod.on(\"map_leave\", {map = \"OUT09.odm\"}, function(e) end)\n");
    writeManifest("1.1", "");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_FALSE(anyContains(report.problems, "needs api"));
    CHECK(anyContains(report.warnings, "evt.GetMapActorHp needs api: \"1.2\""));
    CHECK(anyContains(report.problems, "events/names.lua:2: mod.on: map_leave: map is the map's file name"));
    CHECK_FALSE(anyContains(report.problems, "events/names.lua:3"));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check names the calls a gameplay observer or a predicate may not make")
{
    const std::filesystem::path root = modScratch("observer_calls");
    const std::filesystem::path mod = root / "mods" / "watcher";
    writeModFile(mod / "mod.yml", "format: 2\nid: watcher\nname: Watcher\nversion: \"1.0.0\"\napi: \"1.2\"\n"
        "save_schema: 1\nworlds: [mm7]\nidRanges:\n  npc_topics: {begin: 61001, end: 61009}\n"
        "scripts: [events/watch.lua]\n");
    writeModFile(mod / "events" / "watch.lua",
        "local function onCast(e)\n"                                                       // 1
        "    for i = 1, 2 do if e.member == i then evt.GiveItem(1, 0, 5) end end\n"        // 2
        "end\n"                                                                            // 3
        "mod.on(\"spell_cast\", {}, onCast)\n"                                             // 4
        "mod.on(\"damage_applied\", {map = \"out09.odm\"}, function(hit)\n"                // 5
        "    mod.set(\"hits\", mod.get(\"hits\", 0) + 1)\n"                                // 6
        "    evt.SetMonGroupBit(5, MonsterBits.Hostile, true)\n"                           // 7
        "    if math.random(2) == 1 then evt.StatusText(\"Hit!\") end\n"                   // 8
        "end)\n"                                                                           // 9
        "mod.on(\"monster_killed\", {}, function(e) evt.GiveItem(1, 0, 5) end)\n"          // 10
        "RegisterCanShowTopic(61001, function() mod.set(\"asked\", 1) return true end)\n"  // 11
        "mod.modify(\"damage\", {}, function(hit) return hit.amount + evt.RandomBetween(1, 2) end)\n"); // 12
    ModCheckRequest request;
    request.modFolder = mod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    const std::string all = allLines(report.problems);
    CHECK_MESSAGE(anyContains(report.problems, "events/watch.lua:2: evt.GiveItem is unavailable in a gameplay "
        "observer (mod.on \"spell_cast\")"), all);
    CHECK_MESSAGE(anyContains(report.problems, "events/watch.lua:7: evt.SetMonGroupBit is unavailable in a gameplay "
        "observer (mod.on \"damage_applied\")"), all);
    CHECK_MESSAGE(anyContains(report.problems, "events/watch.lua:8: math.random is unavailable"), all);
    CHECK_MESSAGE(anyContains(report.problems, "events/watch.lua:11: mod.set is unavailable in the handler of "
        "RegisterCanShowTopic, which only reads"), all);
    CHECK_MESSAGE(anyContains(report.problems, "events/watch.lua:12: evt.RandomBetween is unavailable"), all);
    CHECK_MESSAGE(std::ranges::count_if(report.problems,
        [](const std::string &problem) { return problem.find(" is unavailable in ") != std::string::npos; }) == 5, all);

    // Correct scripts: work kept for a later event, and names that may mean something else at the call.
    writeModFile(mod / "events" / "watch.lua",
        "Pending = {}\n"
        "mod.on(\"damage_applied\", {}, function(hit)\n"
        "    Pending[#Pending + 1] = function() evt.SetMonGroupBit(5, MonsterBits.Hostile, true) end\n"
        "end)\n"
        "mod.on(\"monster_killed\", {}, function(e)\n"
        "    for _, run in ipairs(Pending) do run() end\n"
        "    Pending = {}\n"
        "end)\n"
        "local function counter(key) return function(e) mod.set(key, mod.get(key, 0) + 1) end end\n"
        "local onHit = counter(\"hits\")\n"
        "Later = {onHit = function() evt.GiveItem(1, 0, 5) end}\n"
        "mod.on(\"damage_applied\", {}, onHit)\n"
        "local function handler() evt.GiveItem(1, 0, 5) end\n"
        "local function watch(handler) mod.on(\"spell_cast\", {}, handler) end\n"
        "watch(counter(\"casts\"))\n"
        "local function each() evt.GiveItem(1, 0, 5) end\n"
        "for _, each in ipairs({counter(\"a\"), counter(\"b\")}) do mod.on(\"equipment_changed\", {}, each) end\n"
        "mod.on(\"monster_killed\", {}, function(e) handler() each() Later.onHit() end)\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.problems.empty(), allLines(report.problems));

    // A price and a text that v3.29 refuses ask for the API that takes them.
    writeModFile(mod / "events" / "watch.lua", "");
    writeModFile(mod / "tables" / "items.yml", "- {number: 14001, picture: item001, name: Ring, value: 5, "
        "equip_stat: Ring, description: " + std::string(201, 'a') + "}\n");
    writeModFile(mod / "mod.yml", "format: 2\nid: watcher\nname: Watcher\nversion: \"1.0.0\"\napi: \"1.1\"\n"
        "save_schema: 1\nworlds: [mm7]\nidRanges:\n  items: {begin: 14001, end: 14009}\n"
        "tables:\n  - {table: items, append: tables/items.yml}\n");
    const bool read = checkContentMod(request, report, error);
    CHECK_MESSAGE((anyContains(report.problems, "description with this value needs content API 1.2")
        || error.find("description with this value needs content API 1.2") != std::string::npos),
        (read ? allLines(report.problems) : error));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check refuses corrupt ending artwork")
{
    const std::filesystem::path root = modScratch("ending");
    const std::filesystem::path example = exampleModCopy(root / "mods");
    // One more ending, beside the example's own.
    std::string manifest = readFixture(example / "mod.yml");
    const std::string endings = "\nendings:\n";
    const size_t list = manifest.find(endings);
    REQUIRE(list != std::string::npos);
    manifest.insert(list + endings.size(), "  - {id: dawn, headline: Dawn, text: Victory}\n");
    writeModFile(example / "mod.yml", manifest);
    const std::vector<uint8_t> bytes = encodeRgbaPng(1, 1, {0, 0, 0, 255});
    const std::string png(bytes.begin(), bytes.end());
    writeModFile(example / "assets/endings/dawn.png", png.substr(0, 33));
    ModCheckRequest request;
    request.modFolder = example;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(anyContains(report.problems, "assets/endings/dawn.png needs"), allLines(report.problems));
    writeModFile(example / "assets/endings/dawn.png", png);
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.clean(), allLines(report.problems));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: mod check reports bad PO line")
{
    const std::filesystem::path root = modScratch("po");
    const std::filesystem::path example = exampleModCopy(root / "mods");
    ModCheckRequest request;
    request.modFolder = example;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModCheckReport report;
    std::string error;

    // A catalogue line that does not parse: refused, with the file and line.
    writeModFile(example / "languages" / "de" / "text" / "mod.po",
        "msgid \"\"\nmsgstr \"\"\n\"Content-Type: text/plain; charset=UTF-8\\n\"\n\nmsgctxt \"item:14002.name\"\n"
        "msgid \"Blood Moon Seal\"\nmsgstr Blutmondsiegel\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_FALSE(report.clean());
    CHECK_MESSAGE(anyContains(report.problems, "languages/de/text/mod.po"), allLines(report.problems));

    // One that parses, with a translation that loses its English's placeholder and one of a text the mod lacks.
    writeModFile(example / "languages" / "de" / "text" / "mod.po",
        "msgid \"\"\nmsgstr \"\"\n\"Content-Type: text/plain; charset=UTF-8\\n\"\n\nmsgctxt \"item:14002.name\"\n"
        "msgid \"Blood Moon Seal\"\nmsgstr \"Blutmondsiegel\"\n\nmsgctxt \"npc_text:61001.text\"\n"
        "msgid \"Pay {gold} gold\"\nmsgstr \"Zahle Gold\"\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    // The example's own translations come with the one written here.
    CHECK(std::find(report.languages.begin(), report.languages.end(), "de") != report.languages.end());
    REQUIRE_MESSAGE(report.problems.size() == 1, allLines(report.problems));
    CHECK(report.problems[0] == "languages/de/text/mod.po:10: placeholders {gold} became none");
    CHECK(anyContains(report.warnings, "languages/de/text/mod.po:10: translates a text the mod does not have"));

    // The good one alone is clean.
    writeModFile(example / "languages" / "de" / "text" / "mod.po",
        "msgid \"\"\nmsgstr \"\"\n\"Content-Type: text/plain; charset=UTF-8\\n\"\n\nmsgctxt \"item:14002.name\"\n"
        "msgid \"Blood Moon Seal\"\nmsgstr \"Blutmondsiegel\"\n");
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    CHECK_MESSAGE(report.clean(), allLines(report.problems));
    std::filesystem::remove_all(root);
}

TEST_CASE("content mods: pack keeps hand-written tables")
{
    const std::filesystem::path root = modScratch("pack");
    const std::filesystem::path project = root / "breakwater";
    const std::filesystem::path example = StudioRepository / "openyamm-studio" / "examples" / "s6_breakwater";

    if (!std::filesystem::is_regular_file(std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR) / "worlds" / "mm6"
            / "world.yml"))
    {
        MESSAGE("no MM6 world in the development assets: skipped");
        return;
    }

    std::filesystem::create_directories(project);

    for (const char *pFile : {"project.yml", "plan.yml", "rooms.yml", "objects.yml", "wiring.yml"})
    {
        std::filesystem::copy_file(example / pFile, project / pFile);
    }

    ModPackRequest request;
    request.projects = {project};
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.out = root / "mods";
    request.builds = root / "builds";
    request.id = "pack_test";
    request.version = "1.0.0";
    request.format = 2;
    request.build = true;
    request.mapRange = std::array<int, 2>{9306, 9306};
    ModPackResult packed;
    std::string error;
    REQUIRE_MESSAGE(packMod(request, packed, error), error);
    const std::filesystem::path mod = root / "mods" / "pack_test";
    // The build is in <builds>/<project id>, nothing is left in the project or the stage.
    CHECK(std::filesystem::is_regular_file(root / "builds" / "studio06" / "studio06.blv"));
    CHECK_FALSE(std::filesystem::exists(project / "build"));
    CHECK_FALSE(std::filesystem::exists(root / "builds" / ".stage_pack_test"));
    CHECK(std::filesystem::is_regular_file(mod / "maps" / "studio06.blv"));
    CHECK(std::filesystem::is_regular_file(mod / "mod.yml"));
    const std::string generated = readFixture(mod / "tables" / "maps.yml");
    CHECK(generated.find("(oymap mod pack") != std::string::npos);
    // An indoor map without map_stats.bolster still belongs to a continent: its world's (MM6's Enroth, 3), its monsters
    // not bolstered (kind 0), as without a row.
    const std::string bolsterRows = readFixture(mod / "tables" / "bolster_maps.yml");
    CHECK_MESSAGE(bolsterRows.find("- number: 9306\n  note: The Breakwater Store\n  continent: 3\n  bolster_kind: 0\n"
        "  spells: \"-\"\n") != std::string::npos, bolsterRows);
    CHECK(readFixture(mod / "mod.yml").find("table: bolster_maps") != std::string::npos);

    // Files the pack does not own are kept: a table and the manifest edited by hand.
    writeModFile(mod / "tables" / "quests.yml", "- number: 150001\n  text: Mine\n");
    const std::string manifest = readFixture(mod / "mod.yml") + "# edited by hand\n";
    writeModFile(mod / "mod.yml", manifest);
    request.build = false;
    REQUIRE_MESSAGE(packMod(request, packed, error), error);
    CHECK(readFixture(mod / "tables" / "quests.yml") == "- number: 150001\n  text: Mine\n");
    CHECK(readFixture(mod / "mod.yml") == manifest);
    CHECK(readFixture(mod / "tables" / "maps.yml") == generated);

    // A table it would write, edited by hand: the pack is refused and writes nothing, unless asked to replace it.
    writeModFile(mod / "tables" / "maps.yml", "# My rows\n- number: 9306\n  name: Mine\n");
    std::filesystem::remove(mod / "maps" / "studio06.blv");
    CHECK_FALSE(packMod(request, packed, error));
    CHECK(error.find("tables/maps.yml was not written by oymap mod pack") != std::string::npos);
    CHECK(readFixture(mod / "tables" / "maps.yml") == "# My rows\n- number: 9306\n  name: Mine\n");
    CHECK_FALSE(std::filesystem::exists(mod / "maps" / "studio06.blv"));
    request.replace = true;
    REQUIRE_MESSAGE(packMod(request, packed, error), error);
    CHECK(readFixture(mod / "tables" / "maps.yml") == generated);
    CHECK(std::filesystem::is_regular_file(mod / "maps" / "studio06.blv"));
    CHECK(readFixture(mod / "tables" / "quests.yml") == "- number: 150001\n  text: Mine\n");

    // The merged layout replaces game files, which a content mod never does: refused before anything is copied.
    ModInstallResult installed;
    const std::filesystem::path merged = root / "merged";
    std::filesystem::create_directories(merged);
    CHECK_FALSE(installMod(mod, merged, OPENYAMM_DEV_ASSETS_DIR, "merged", installed, error));
    CHECK(error.find("--layout named") != std::string::npos);
    CHECK(std::filesystem::is_empty(merged));

    // The named layout takes it, left off.
    REQUIRE_MESSAGE(installMod(mod, root / "named", {}, "named", installed, error), error);
    CHECK(std::filesystem::is_regular_file(root / "named" / "pack_test" / "maps" / "studio06.blv"));
    CHECK_FALSE(std::filesystem::exists(root / "named" / "enabled.yml"));
    REQUIRE_MESSAGE(setModEnabled("pack_test", true, root / "named", {}, "named", installed, error), error);
    CHECK(readFixture(root / "named" / "enabled.yml").find("pack_test") != std::string::npos);
    std::filesystem::remove_all(root);
}
