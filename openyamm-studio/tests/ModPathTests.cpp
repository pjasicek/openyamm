#include "core/Coplanar.h"
#include "core/Mods.h"
#include "core/Ops.h"
#include "core/OutdoorModelCopies.h"
#include "game/outdoor/OutdoorMapData.h"

#include "doctest/doctest.h"
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// The modder's path through Studio's mod commands (package SP of the content mod finish, 2026-12-20): overlays on a
// required mod's map, the review scenario with its dependencies and a save, number blocks only for the domains in
// use and the registry's allocation list, map numbers of packed content mods, the pack's ownership of copied files,
// calls outside the mod Lua API, the release ZIP's size cap, and the overlaps a copied shipped model brings along.
namespace
{
using namespace OpenYAMM::Studio;
namespace Game = OpenYAMM::Game;

const std::filesystem::path PathRepository = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path();
// The example mod's own mods folder (read only here) and the second mod of the two-mod fixture, which requires it.
const std::filesystem::path ExampleMods = PathRepository / "examples" / "mods" / "bloodmoon_isle" / "mods";
const std::filesystem::path TraderMod =
    PathRepository / "tests" / "scenarios" / "mods" / "fixtures" / "content_two_mods" / "fc_trader";

std::filesystem::path pathScratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_modpath_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void writePathFile(const std::filesystem::path &path, const std::string &text)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << text;
}

std::string readPathFile(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

bool anyLine(const std::vector<std::string> &lines, const std::string &part)
{
    return std::any_of(lines.begin(), lines.end(),
        [&part](const std::string &line) { return line.find(part) != std::string::npos; });
}

std::string joined(const std::vector<std::string> &lines)
{
    std::string all;

    for (const std::string &line : lines)
    {
        all += line + "\n";
    }

    return all;
}

ModCheckReport checkTrader(const std::filesystem::path &allocations = {})
{
    ModCheckRequest request;
    request.modFolder = TraderMod;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = ExampleMods;
    request.allocations = allocations;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    return report;
}
}

TEST_CASE("mod path: compare two releases, including ordered placements and reserved ids")
{
    const auto root = pathScratch("upgrade");
    ModCheckRequest check;
    check.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    check.against = root / "old/mods/fq_ops";
    check.modFolder = root / "new/mods/fq_ops";
    std::filesystem::create_directories(check.against.parent_path());
    std::filesystem::create_directories(check.modFolder.parent_path());
    std::filesystem::copy(PathRepository / "tests/scenarios/mods/fixtures/content_map_operations/fq_ops",
        check.against, std::filesystem::copy_options::recursive);
    std::filesystem::copy(check.against, check.modFolder, std::filesystem::copy_options::recursive);
    const auto manifest = check.modFolder / "mod.yml";
    std::string text = readPathFile(manifest);
    text.replace(text.find("1.0.0"), 5, "1.0.1");
    text.replace(text.find("api: "), 10, "api: \"1.1\"");
    text += "\ncompatible_from: '1.0.0'\n";
    writePathFile(manifest, text);
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK_MESSAGE(report.clean(), joined(report.problems));
    const auto map = check.modFolder / "maps/out09.yml";
    std::string operations = readPathFile(map);
    std::string moved = operations;
    moved.replace(moved.find("8900"), 4, "9000");
    moved.replace(moved.find("142101"), 6, "142102");
    writePathFile(map, moved);
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.warnings, "out09.odm can reset"));
    CHECK(anyLine(report.warnings, "changed quest credit for goblin_raiders"));
    const auto oldManifest = check.against / "mod.yml";
    const std::string previous = readPathFile(oldManifest);
    writePathFile(oldManifest, previous.substr(0, previous.find("  - {world: mm7, file: 7d06.blv")));
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.warnings, "7d06.blv can reset"));
    writePathFile(oldManifest, previous);
    operations.replace(operations.find("sea_chest"), 9, "new_chest");
    writePathFile(map, operations);
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.problems, "placements changed"));
    text += "map_state_revisions: {out09.odm: 2}\n";
    text.replace(text.find("142109"), 6, "142108");
    writePathFile(manifest, text);
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK_FALSE(anyLine(report.problems, "placements changed"));
    CHECK(anyLine(report.problems, "reserved qbits"));
    writePathFile(root / "old/studio/temple/ids.lock.yml", "events: {bell: 123}");
    writePathFile(root / "new/studio/temple/ids.lock.yml", "events: {bell: 125}");
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.problems, "bell 123 -> 125"));
    check.against /= "";
    check.modFolder /= "";
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.problems, "bell 123 -> 125"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: a release that renumbered its topics is compared by their new numbers")
{
    const auto root = pathScratch("renumbered");
    ModCheckRequest check;
    check.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    check.against = root / "old/mods/mr_ferry";
    check.modFolder = root / "new/mods/mr_ferry";
    std::filesystem::create_directories(check.against.parent_path());
    std::filesystem::create_directories(check.modFolder.parent_path());
    std::filesystem::copy(PathRepository / "tests/scenarios/mods/fixtures/mr_topic_travel/mr_ferry",
        check.against, std::filesystem::copy_options::recursive);
    std::filesystem::copy(check.against, check.modFolder, std::filesystem::copy_options::recursive);
    const auto replaceAll = [](const std::filesystem::path &path, const std::string &from, const std::string &to)
    {
        std::string text = readPathFile(path);

        for (size_t at = text.find(from); at != std::string::npos; at = text.find(from, at + to.size()))
        {
            text.replace(at, from.size(), to);
        }

        writePathFile(path, text);
    };

    // Every topic number moves down by 1000 (61111-61119 is the fixture's block).
    for (const auto &file : std::filesystem::recursive_directory_iterator(check.modFolder))
    {
        if (file.is_regular_file())
        {
            replaceAll(file.path(), "6111", "6011");
        }
    }

    const auto manifest = check.modFolder / "mod.yml";
    replaceAll(manifest, "1.0.0", "1.0.1");
    ModCheckReport report;
    std::string error;
    replaceAll(manifest, "api: \"1.0\"", "api: \"1.3\"");
    const std::string text = readPathFile(manifest) + "\ncompatible_from: '1.0.0'\n";
    writePathFile(manifest, text);
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.problems, "restore npc_topics"));
    CHECK(anyLine(report.problems, "reserved npc_topics"));
    writePathFile(manifest, text + "renumbered: {npc_topics: [{begin: 61111, end: 61119, to: 60111}]}\n");
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK_FALSE_MESSAGE(anyLine(report.problems, "npc_topics"), joined(report.problems));
    // One number off: the old topic has no record any more.
    writePathFile(manifest, text + "renumbered: {npc_topics: [{begin: 61111, end: 61111, to: 60119}]}\n");
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(anyLine(report.problems, "which is no record"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: a mod adds to a map of the mod it requires, resolved from the whole dependency set")
{
    const ModCheckReport report = checkTrader();
    INFO(joined(report.problems));
    CHECK(report.clean());
    CHECK(report.requiredMods == std::vector<std::string>{"bloodmoon_isle"});
    const auto isle = std::find_if(report.maps.begin(), report.maps.end(),
        [](const ModCheckMap &map) { return map.file == "bloodmoonisle.odm"; });
    REQUIRE(isle != report.maps.end());
    CHECK(isle->kind == "overlay");
    CHECK(isle->ofMod == "bloodmoon_isle");
    CHECK(isle->additions == 1);
    const auto evenmorn = std::find_if(report.maps.begin(), report.maps.end(),
        [](const ModCheckMap &map) { return map.file == "out09.odm"; });
    REQUIRE(evenmorn != report.maps.end());
    CHECK(evenmorn->ofMod.empty());

    // Without the required mod the overlay has no map, and the mod is refused for the missing requirement.
    ModCheckRequest alone;
    alone.modFolder = TraderMod;
    alone.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    alone.modsRoot = pathScratch("alone");
    ModCheckReport refused;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(alone, refused, error), error);
    CHECK(anyLine(refused.problems, "it requires bloodmoon_isle"));
    CHECK(anyLine(refused.problems, "world mm7 has no map bloodmoonisle.odm"));
    std::filesystem::remove_all(alone.modsRoot);
}

TEST_CASE("mod path: the review scenario holds the candidate and its dependencies from elsewhere, and a save")
{
    const std::filesystem::path root = pathScratch("scenario");
    const ModCheckReport report = checkTrader();
    std::string error;
    const std::filesystem::path scenarioFile = root / "review" / "fc_trader_check.yml";
    REQUIRE_MESSAGE(writeModCheckScenario(report, TraderMod, ExampleMods, scenarioFile, error), error);
    const std::string scenario = readPathFile(scenarioFile);
    const std::filesystem::path fixture = root / "review" / "fc_trader_check_mods";
    // The candidate and the mod it requires, each by its own absolute folder, and nothing else.
    CHECK(scenario.find("\"" + std::filesystem::absolute(ExampleMods / "bloodmoon_isle").lexically_normal()
        .generic_string() + "\"") != std::string::npos);
    CHECK(scenario.find("\"" + std::filesystem::absolute(TraderMod).lexically_normal().generic_string() + "\"")
        != std::string::npos);
    CHECK(scenario.find("fixture: \"" + fixture.lexically_normal().generic_string() + "\"") != std::string::npos);
    CHECK(readPathFile(fixture / "enabled.yml") == "format: 1\nenabled: [bloodmoon_isle, fc_trader]\n");
    // Each map it touches loads, then a save, its load, and the mod and a map checked again.
    for (const char *pStep : {"load_map: {map: fc_den.blv}", "load_map: {map: bloodmoonisle.odm}",
             "new_game_flow: {start_map: out09.odm}"})
    {
        CAPTURE(pStep);
        CHECK(scenario.find(pStep) != std::string::npos);
    }

    const size_t save = scenario.find("save_game: {name: mod_check}");
    const size_t load = scenario.find("load_game: {name: mod_check}");
    REQUIRE(save != std::string::npos);
    REQUIRE(load != std::string::npos);
    CHECK(save < load);
    CHECK(scenario.find("fc_trader 1.0.0: on, content mod", load) != std::string::npos);
    CHECK(scenario.find("assert: {map: ", load) != std::string::npos);

    // A folder beside it that holds a mod already is refused: the run would copy it in.
    writePathFile(fixture / "stray" / "mod.yml", "format: 2\n");
    CHECK_FALSE(writeModCheckScenario(report, TraderMod, ExampleMods, scenarioFile, error));
    CHECK(error.find("holds stray") != std::string::npos);

    // A translation add-on brings the mod it translates into the run, before it, and plays in its world.
    const std::filesystem::path addOn = root / "addons" / "bloodmoon_isle_de";
    writePathFile(addOn / "mod.yml", "format: 2\nid: bloodmoon_isle_de\nname: Bloodmoon Isle (Deutsch)\n"
        "version: \"1.0.0\"\napi: \"1.0\"\ntranslation_for: bloodmoon_isle\n");
    writePathFile(addOn / "languages" / "de" / "text" / "mod.po",
        "msgid \"\"\nmsgstr \"\"\n\"Content-Type: text/plain; charset=UTF-8\\n\"\n");
    ModCheckRequest request;
    request.modFolder = addOn;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = ExampleMods;
    ModCheckReport translation;
    REQUIRE_MESSAGE(checkContentMod(request, translation, error), error);
    CHECK(translation.requiredMods == std::vector<std::string>{"bloodmoon_isle"});
    CHECK(translation.worlds == std::vector<std::string>{"mm7"});
    REQUIRE_MESSAGE(writeModCheckScenario(translation, addOn, ExampleMods, root / "de.yml", error), error);
    CHECK(readPathFile(root / "de_mods" / "enabled.yml")
        == "format: 1\nenabled: [bloodmoon_isle, bloodmoon_isle_de]\n");
    CHECK(readPathFile(root / "de.yml").find("world: mm7\n") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: mod new reserves only the domains asked for; mod ids adds a block when one is needed")
{
    const std::filesystem::path root = pathScratch("ids");
    ModScaffoldRequest request;
    request.id = "lantern_bay";
    request.world = "mm7";
    request.folder = root / "lantern-bay";
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ModScaffoldResult result;
    std::string error;
    REQUIRE_MESSAGE(scaffoldMod(request, result, error), error);
    CHECK(result.blocks.empty());
    const std::filesystem::path mod = request.folder / "mods" / "lantern_bay";
    CHECK(readPathFile(mod / "mod.yml").find("idRanges: {}\n") != std::string::npos);
    // Git keeps the mod's bytes as they are on every platform: a save's fingerprint is over them.
    const std::string attributes = readPathFile(request.folder / ".gitattributes");
    CHECK(attributes.find("/mods/** -text") != std::string::npos);
    CHECK(attributes.find("*.sh text eol=lf") != std::string::npos);

    ModCheckRequest check;
    check.modFolder = mod;
    check.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    check.modsRoot = request.folder / "mods";
    ModCheckReport report;
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    INFO(joined(report.problems));
    CHECK(report.clean());
    CHECK_FALSE(anyLine(report.warnings, "is declared, but the mod has no record"));

    // Two blocks added under idRanges; the rest of the file is kept, and the mod still reads.
    ModIdsRequest ids;
    ids.modFolder = mod;
    ids.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    ids.domains = {"items", "maps"};
    ids.dryRun = true;
    ModIdsResult added;
    const std::string before = readPathFile(mod / "mod.yml");
    REQUIRE_MESSAGE(addModIdRanges(ids, added, error), error);
    CHECK(added.blocks.size() == 2);
    CHECK(readPathFile(mod / "mod.yml") == before);
    ids.dryRun = false;
    REQUIRE_MESSAGE(addModIdRanges(ids, added, error), error);
    const std::string after = readPathFile(mod / "mod.yml");
    CHECK(after.find("idRanges:\n  items: {begin: " + std::to_string(added.blocks[0].begin)) != std::string::npos);
    CHECK(after.find("  maps: {begin: " + std::to_string(added.blocks[1].begin)) != std::string::npos);
    CHECK(after.find("description: ") != std::string::npos);
    REQUIRE_MESSAGE(checkContentMod(check, report, error), error);
    CHECK(report.clean());
    CHECK(anyLine(report.owns, "items " + std::to_string(added.blocks[0].begin) + "-"));
    // Asked again, a declared domain is kept and named.
    REQUIRE_MESSAGE(addModIdRanges(ids, added, error), error);
    CHECK(added.blocks.empty());
    CHECK(anyLine(added.notes, "declares items already"));
    CHECK(readPathFile(mod / "mod.yml") == after);
    // A domain without a band for mods is refused with the ones that have one.
    ids.domains = {"spells"};
    CHECK_FALSE(addModIdRanges(ids, added, error));
    CHECK(error.find("the domains with a band for mods are maps") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: the registry's allocation list moves new blocks and warns of overlaps; unread, it is a note")
{
    const std::filesystem::path root = pathScratch("allocations");
    std::vector<ModAllocation> allocations;
    std::string error;
    CHECK_FALSE(readModAllocations("{\"format\": 2, \"mods\": {}}", allocations, error));
    CHECK_FALSE(readModAllocations("not json [", allocations, error));
    REQUIRE_MESSAGE(readModAllocations("{\"format\": 1, \"generated\": \"2026-12-20\", \"mods\": {\"other\": "
        "{\"ranges\": {\"items\": [[14101, 14105], [30000, 30099]], \"placed_monster_names\": [[1, 2]]}, "
        "\"maps\": [9680], \"releases\": [\"1.0.0\"]}}}", allocations, error), error);
    REQUIRE(allocations.size() == 1);
    CHECK(allocations[0].mod == "other");
    CHECK(allocations[0].ranges.size() == 3);
    CHECK(allocations[0].maps == std::vector<uint32_t>{9680});

    // A new block steps past another mod's published range.
    ModIdRequest proposal;
    proposal.id = "harbour_tales";
    proposal.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    proposal.domains = {"items"};
    std::vector<ModIdBlock> alone;
    std::vector<std::string> notes;
    REQUIRE_MESSAGE(proposeModIdRanges(proposal, alone, notes, error), error);
    REQUIRE(alone.size() == 1);
    const std::filesystem::path list = root / "allocations.json";
    writePathFile(list, "{\"format\": 1, \"mods\": {\"other\": {\"ranges\": {\"items\": [["
        + std::to_string(alone[0].begin) + ", " + std::to_string(alone[0].end) + "]]}, \"maps\": []}}}");
    proposal.allocations = list;
    std::vector<ModIdBlock> moved;
    REQUIRE_MESSAGE(proposeModIdRanges(proposal, moved, notes, error), error);
    REQUIRE(moved.size() == 1);
    CHECK(moved[0].begin == alone[0].begin + 100);
    CHECK(notes.empty());
    // A list that is not there: the block is chosen without it, and a note says so.
    proposal.allocations = root / "missing.json";
    REQUIRE_MESSAGE(proposeModIdRanges(proposal, moved, notes, error), error);
    CHECK(moved[0].begin == alone[0].begin);
    CHECK(anyLine(notes, "could not be read"));

    // mod check: another published mod's items and map number overlap the trader's; warnings, never problems.
    writePathFile(list, "{\"format\": 1, \"mods\": {\"other\": {\"ranges\": {\"items\": [[14101, 14105]]}, "
        "\"maps\": [9680]}, \"fc_trader\": {\"ranges\": {\"items\": [[14101, 14109]]}, \"maps\": [9680]}}}");
    ModCheckReport report = checkTrader(list);
    CHECK(report.clean());
    CHECK(anyLine(report.warnings, "idRanges.items 14101-14109 overlaps other's published 14101-14105"));
    CHECK(anyLine(report.warnings, "map number 9680 is other's published map number"));
    // Its own entry (an earlier release) is no clash.
    CHECK_FALSE(anyLine(report.warnings, "fc_trader's published"));
    // Unreadable or missing: a note, and the report stays clean.
    writePathFile(list, "<html>404</html>");
    report = checkTrader(list);
    CHECK(report.clean());
    CHECK(anyLine(report.notes, "allocation list could not be read"));
    report = checkTrader(root / "missing.json");
    CHECK(anyLine(report.notes, "allocation list could not be read"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: map numbers skip the map_stats records of packed content mods and the unpacked projects")
{
    const std::filesystem::path root = pathScratch("mapnumbers");
    const std::filesystem::path mods = root / "mods";
    writePathFile(mods / "harbour" / "mod.yml", "format: 2\nid: harbour\nname: Harbour\nversion: \"1.0.0\"\n"
        "api: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\nidRanges:\n  maps: {begin: 20000, end: 20009}\ntables:\n"
        "  - {table: map_stats, append: tables/maps.yml}\n");
    writePathFile(mods / "harbour" / "tables" / "maps.yml",
        "- number: 20000\n  world: mm7\n  file: harbour.odm\n  name: Harbour\n");
    MapNumberRequest request;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.world = "mm7";
    request.modsRoot = mods;
    request.mod = "harbour";
    MapNumberProposal proposal;
    std::string error;
    REQUIRE_MESSAGE(proposeMapNumber(request, proposal, error), error);
    CHECK(proposal.from == "mod:harbour");
    CHECK(proposal.number == 20001);
    CHECK(proposal.taken == std::vector<int>{20000});

    // A project of the mod not packed yet takes the next.
    writePathFile(root / "studio" / "cove" / "project.yml", "id: cove\nworld: mm7\nkind: outdoor\n"
        "map_stats: {id: 20001}\n");
    request.projects = {root / "studio" / "cove"};
    REQUIRE_MESSAGE(proposeMapNumber(request, proposal, error), error);
    CHECK(proposal.number == 20002);

    // The example's two maps fill its whole range.
    MapNumberRequest example;
    example.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    example.world = "mm7";
    example.modsRoot = ExampleMods;
    example.mod = "bloodmoon_isle";
    CHECK_FALSE(proposeMapNumber(example, proposal, error));
    CHECK(error.find("every map number from 9673 to 9674") != std::string::npos);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: pack keeps hand-written map files and refuses wiring outside the mod Lua API")
{
    const std::filesystem::path example = PathRepository / "openyamm-studio" / "examples" / "s6_breakwater";

    if (!std::filesystem::is_regular_file(std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR) / "worlds" / "mm6"
            / "world.yml"))
    {
        MESSAGE("no MM6 world in the development assets: skipped");
        return;
    }

    const std::filesystem::path root = pathScratch("pack");
    const std::filesystem::path project = root / "breakwater";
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
    request.id = "pack_path";
    request.version = "1.0.0";
    request.format = 2;
    request.build = true;
    request.mapRange = std::array<int, 2>{9306, 9306};
    const std::filesystem::path mod = root / "mods" / "pack_path";
    const std::filesystem::path script = mod / "maps" / "studio06.lua";
    ModPackResult packed;
    std::string error;

    // A map script written by hand before the first pack: kept, and nothing is written.
    writePathFile(script, "-- mine\n");
    CHECK_FALSE(packMod(request, packed, error));
    CHECK(error.find("maps/studio06.lua was not written by oymap mod pack") != std::string::npos);
    CHECK(readPathFile(script) == "-- mine\n");
    CHECK_FALSE(std::filesystem::exists(mod / "maps" / "studio06.blv"));
    std::filesystem::remove(script);

    REQUIRE_MESSAGE(packMod(request, packed, error), error);
    const std::string generated = readPathFile(script);
    REQUIRE_FALSE(generated.empty());

    // Changed by hand since the pack wrote it: the next pack is refused before anything is written.
    writePathFile(script, generated + "-- a handler of mine\n");
    std::filesystem::remove(mod / "maps" / "studio06.blv");
    request.build = false;
    CHECK_FALSE(packMod(request, packed, error));
    CHECK(error.find("maps/studio06.lua was not written by oymap mod pack, or changed since") != std::string::npos);
    CHECK(error.find("`scripts:`") != std::string::npos);
    CHECK(readPathFile(script) == generated + "-- a handler of mine\n");
    CHECK_FALSE(std::filesystem::exists(mod / "maps" / "studio06.blv"));
    request.replace = true;
    REQUIRE_MESSAGE(packMod(request, packed, error), error);
    CHECK(readPathFile(script) == generated);
    CHECK(std::filesystem::is_regular_file(mod / "maps" / "studio06.blv"));

    // A damage hook is outside the mod Lua API: the pack names the call and the project word that writes it.
    std::string wiring = readPathFile(project / "wiring.yml");
    REQUIRE(wiring.find("events:\n") != std::string::npos);
    wiring.insert(wiring.find("events:\n") + 8, "  - {id: evt:shield, preset: script, trigger: monster_damage, "
        "monsters: [1], effects: [{set_damage: 0}]}\n");
    writePathFile(project / "wiring.yml", wiring);
    request.build = true;
    CHECK_FALSE(packMod(request, packed, error));
    INFO(error);
    CHECK(error.find("RegisterMonsterDamageHook") != std::string::npos);
    CHECK(error.find("trigger: monster_damage") != std::string::npos);
    CHECK(readPathFile(script) == generated);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: mod zip refuses an archive over the registry's cap and writes nothing")
{
    const std::filesystem::path root = pathScratch("zipcap");
    const std::filesystem::path folder = root / "big_mod";
    writePathFile(folder / "mod.yml",
        "format: 2\nid: big_mod\nname: Big Mod\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n");
    std::mt19937 random(11);
    std::string noise(200000, '\0');

    for (char &byte : noise)
    {
        byte = static_cast<char>(random() & 0xFFu);
    }

    writePathFile(folder / "assets" / "noise.txt", noise);
    CHECK(ModZipMaxBytes == uintmax_t(2) * 1024 * 1024 * 1024);
    ModZipResult result;
    std::string error;
    CHECK_FALSE(zipMod(folder, root / "dist", result, error, 100000));
    CHECK(error.find("the mod registry takes: nothing was written") != std::string::npos);
    CHECK_FALSE(std::filesystem::exists(root / "dist" / "big_mod-1.0.0.zip"));
    REQUIRE_MESSAGE(zipMod(folder, root / "dist", result, error, 400000), error);
    CHECK(std::filesystem::is_regular_file(root / "dist" / "big_mod-1.0.0.zip"));
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path: overlaps a copied shipped model brings along are known; a changed copy's are not")
{
    const std::filesystem::path out09 =
        std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR) / "worlds" / "mm7" / "maps" / "out09.odm";
    const std::string bytes = readPathFile(out09);
    REQUIRE_FALSE(bytes.empty());
    const std::optional<Game::OutdoorMapData> shipped =
        Game::OutdoorMapDataLoader().loadFromBytes(std::vector<uint8_t>(bytes.begin(), bytes.end()));
    REQUIRE(shipped.has_value());

    // A structure's copy of shipped models: their faces in one model, in order (the build leaves out faces without
    // corners).
    const auto copyOf = [&shipped](const std::vector<std::string> &sources)
    {
        OutdoorModelCopy copy;
        copy.model = "thing:boat";
        copy.world = "mm7";
        copy.map = "out09.odm";
        copy.sources = sources;
        Game::OutdoorBModel model;
        model.name = copy.model;

        // Every shipped model of a name (Evenmorn has five "Boat 201_S").
        for (const std::string &source : sources)
        {
            for (const Game::OutdoorBModel &found : shipped->bmodels)
            {
                if (found.name != source)
                {
                    continue;
                }

                const size_t offset = model.vertices.size();
                model.vertices.insert(model.vertices.end(), found.vertices.begin(), found.vertices.end());

                for (Game::OutdoorBModelFace face : found.faces)
                {
                    if (face.vertexIndices.empty())
                    {
                        continue;
                    }

                    for (uint16_t &index : face.vertexIndices)
                    {
                        index = static_cast<uint16_t>(index + offset);
                    }

                    model.faces.push_back(face);
                }
            }
        }

        return std::pair<OutdoorModelCopy, std::vector<Game::OutdoorBModel>>{copy, {model}};
    };
    const std::vector<OutdoorCoplanarPair> shippedCoplanar = findOutdoorCoplanarFaces(shipped->bmodels);
    const std::vector<OutdoorCoplanarPair> shippedBackToBack = findOutdoorBackToBackFaces(shipped->bmodels);

    // The example's boat: Evenmorn's hull and three masts, whose trims lie in one plane.
    const auto [boat, models] = copyOf({"Boat 201_S", "Boat 2f01 Mastprt1_SBoat 2f01 M",
        "Boat 2g01 Mastprt2_SBoat 2g01 M", "Boat 2h01 FrntMast_SBoat 2h01 F"});
    std::vector<OutdoorCoplanarPair> coplanar = findOutdoorCoplanarFaces(models);
    REQUIRE_FALSE(coplanar.empty());
    CHECK(markOutdoorPairsAsShipped(models, coplanar, boat, shipped->bmodels, shippedCoplanar) == coplanar.size());
    CHECK(coplanar.front().asShipped.find("of out09.odm") != std::string::npos);
    CHECK(describeOutdoorCoplanarPair(models, coplanar.front(), {}).find("as the shipped model") != std::string::npos);

    // The hull's parts alone.
    const auto [hull, hullModels] = copyOf({"Boat 201_S"});
    std::vector<OutdoorCoplanarPair> backToBack = findOutdoorBackToBackFaces(hullModels);
    REQUIRE_FALSE(backToBack.empty());
    CHECK(markOutdoorPairsAsShipped(hullModels, backToBack, hull, shipped->bmodels, shippedBackToBack)
        == backToBack.size());

    // A copy whose faces changed is no longer the shipped model: its pairs stay faults.
    std::vector<Game::OutdoorBModel> changed = models;
    changed[0].faces[coplanar.front().firstFace].textureName = "other";
    std::vector<OutdoorCoplanarPair> changedPairs = findOutdoorCoplanarFaces(changed);
    CHECK(markOutdoorPairsAsShipped(changed, changedPairs, boat, shipped->bmodels, shippedCoplanar) == 0);

    // Copies named in an installed map's <stem>.studio.yml read back as written.
    const std::vector<OutdoorModelCopy> listed = studioFileModelCopies(YAML::Load(modelCopiesStudioText({boat})));
    REQUIRE(listed.size() == 1);
    CHECK(listed[0].model == boat.model);
    CHECK(listed[0].map == boat.map);
    CHECK(listed[0].sources == boat.sources);
}

namespace
{
// A mods folder of scratch copies of the example and of the trader, for cases that change them.
std::filesystem::path copiedMods(const std::string &name)
{
    const std::filesystem::path root = pathScratch(name);
    std::filesystem::copy(ExampleMods / "bloodmoon_isle", root / "bloodmoon_isle",
        std::filesystem::copy_options::recursive);
    std::filesystem::copy(TraderMod, root / "fc_trader", std::filesystem::copy_options::recursive);
    return root;
}

ModCheckReport checkIn(const std::filesystem::path &modsRoot, const std::string &id)
{
    ModCheckRequest request;
    request.modFolder = modsRoot / id;
    request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    request.modsRoot = modsRoot;
    ModCheckReport report;
    std::string error;
    REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
    return report;
}

void replaceInFile(const std::filesystem::path &path, const std::string &from, const std::string &to)
{
    std::string text = readPathFile(path);
    const size_t at = text.find(from);
    REQUIRE_MESSAGE(at != std::string::npos, from);
    text.replace(at, from.size(), to);
    writePathFile(path, text);
}
}

TEST_CASE("mod path: the check reads lua_api, version ranges, the game's own numbers and a map's scene file")
{
    const std::filesystem::path mods = copiedMods("efb");
    const std::filesystem::path manifest = mods / "fc_trader" / "mod.yml";

    // mod.yml's `lua_api` and a requirement with `below`: read as the game reads them.
    replaceInFile(manifest, "save_schema: 1\n", "save_schema: 1\nlua_api: {version: \"1.0\"}\n");
    replaceInFile(manifest, "{mod: bloodmoon_isle, version: \"1.0.1\"}",
        "{mod: bloodmoon_isle, version: \"1.0.1\", below: \"2.0.0\"}");
    ModCheckReport report = checkIn(mods, "fc_trader");
    INFO(joined(report.problems));
    CHECK(report.clean());

    // The installed example (1.1.1) is not below 1.1.0.
    replaceInFile(manifest, "below: \"2.0.0\"", "below: \"1.1.0\"");
    report = checkIn(mods, "fc_trader");
    CHECK_FALSE(report.clean());
    CHECK(anyLine(report.problems, "1.1.0"));
    replaceInFile(manifest, "below: \"1.1.0\"", "below: \"2.0.0\"");

    // A block that holds a number of the game's own records, as the game refuses it (monster 1 is the game's).
    replaceInFile(manifest, "idRanges:\n", "idRanges:\n  monsters: {begin: 1, end: 3}\n");
    report = checkIn(mods, "fc_trader");
    INFO(joined(report.problems));
    CHECK_FALSE(report.clean());
    CHECK(anyLine(report.problems, "of game monster_data.txt"));
    CHECK_FALSE(anyLine(report.warnings, "is declared, but the mod has no record"));
    replaceInFile(manifest, "  monsters: {begin: 1, end: 3}\n", "");

    // The required mod's map without its scene file: the game takes no additions to it.
    std::filesystem::remove(mods / "bloodmoon_isle" / "maps" / "bloodmoonisle.scene.yml");
    report = checkIn(mods, "fc_trader");
    CHECK(anyLine(report.problems, "bloodmoon_isle's bloodmoonisle.odm comes without its scene file"));
    const ModCheckReport isle = checkIn(mods, "bloodmoon_isle");
    CHECK(anyLine(isle.warnings, "maps/bloodmoonisle.odm has no bloodmoonisle.scene.yml beside it"));

    // A required mod whose folder is there but does not read is told apart from one that is absent.
    std::filesystem::remove(mods / "bloodmoon_isle" / "maps" / "bloodmoonisle.odm");
    report = checkIn(mods, "fc_trader");
    CHECK(anyLine(report.problems, "whose folder in the mods folder does not read as a content mod"));
    CHECK(anyLine(report.warnings, "the mod bloodmoon_isle in the mods folder does not read"));
    std::filesystem::remove_all(mods);
}

TEST_CASE("mod path: oymap edit checks a project against the mount, where the mod's records are staged")
{
    const std::filesystem::path root = pathScratch("edit_mount");
    const std::filesystem::path project = root / "house";
    std::filesystem::copy(PathRepository / "examples" / "mods" / "bloodmoon_isle" / "studio" / "house", project,
        std::filesystem::copy_options::recursive);
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
    std::string error;
    REQUIRE_MESSAGE(stageContentMod(ExampleMods / "bloodmoon_isle", OPENYAMM_DEV_ASSETS_DIR, root / "mount", tables,
        warnings, error), error);

    const YAML::Node operations =
        YAML::Load("[{op: set, id: \"monster:ossuary_ghoul\", fields: {monster: Bloodmoon Ghoul B}}]");
    TransactionOptions options;
    options.dryRun = true;
    options.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    TransactionResult result;
    CHECK_FALSE(applyTransaction(project, operations, options, result));
    CHECK_FALSE(result.newIssues.empty());

    // With the mount the mod's monster is known.
    options.mountRoot = root / "mount";
    result = {};
    CHECK(applyTransaction(project, operations, options, result));
    CHECK(result.newIssues.empty());
    std::filesystem::remove_all(root);
}
