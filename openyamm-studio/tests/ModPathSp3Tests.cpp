#include "cli/Commands.h"
#include "core/EventFlow.h"
#include "core/IndoorBuild.h"
#include "core/MapLoad.h"
#include "core/Mods.h"
#include "core/OutdoorDecorationCollision.h"
#include "core/OutdoorModelCopies.h"
#include "core/Project.h"
#include "core/StagedMods.h"
#include "game/indoor/IndoorMapData.h"

#include "doctest/doctest.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// The modder's path, third round (package SP3 of the content mod finish, 2026-12-20): a Map Studio project places the
// mod's own decorations through the mount `oymap mod stage` wrote, and the audit runs a mod's map with the mod's
// scripts as the game runs it.
namespace
{
using namespace OpenYAMM::Studio;

const std::filesystem::path Sp3Repository = std::filesystem::path(OPENYAMM_DEV_ASSETS_DIR).parent_path();
const std::filesystem::path Sp3ExampleRoot = Sp3Repository / "examples" / "mods" / "bloodmoon_isle";
const std::filesystem::path Sp3Example = Sp3ExampleRoot / "mods" / "bloodmoon_isle";

std::filesystem::path sp3Scratch(const std::string &name)
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_sp3_" + name + "_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    return root;
}

void sp3Write(const std::filesystem::path &path, const std::string &bytes)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << bytes;
}

std::string sp3Read(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    std::ostringstream bytes;
    bytes << file.rdbuf();
    return bytes.str();
}

std::vector<uint8_t> sp3Bytes(const std::filesystem::path &path)
{
    const std::string text = sp3Read(path);
    return std::vector<uint8_t>(text.begin(), text.end());
}

std::string sp3Joined(const std::vector<std::string> &lines)
{
    std::string text;

    for (const std::string &line : lines)
    {
        text += line + "\n";
    }

    return text;
}

bool sp3Any(const std::vector<std::string> &lines, const std::string &part)
{
    return std::any_of(lines.begin(), lines.end(),
        [&part](const std::string &line) { return line.find(part) != std::string::npos; });
}

std::string sp3IssueText(const std::vector<ProjectIssue> &issues)
{
    std::string text;

    for (const ProjectIssue &issue : issues)
    {
        text += issue.file + ": " + issue.path + ": " + issue.message + "\n";
    }

    return text;
}

void sp3Stage(const std::filesystem::path &mod, const std::filesystem::path &mount)
{
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
    std::string error;
    REQUIRE_MESSAGE(stageContentMod(mod, OPENYAMM_DEV_ASSETS_DIR, mount, tables, warnings, error), error);
}

// A copy of an example project with `text` inserted before the line `before` of its file `file`.
std::filesystem::path sp3Project(const std::filesystem::path &root, const std::string &name, const std::string &file,
    const std::string &before, const std::string &text)
{
    const std::filesystem::path project = root / name;
    std::filesystem::copy(Sp3ExampleRoot / "studio" / name, project, std::filesystem::copy_options::recursive);
    std::filesystem::remove_all(project / "bake");
    std::string document = sp3Read(project / file);
    const size_t at = document.find(before);
    const std::string missing = file + " no longer has " + before;
    REQUIRE_MESSAGE(at != std::string::npos, missing);
    document.insert(at, text);
    sp3Write(project / file, document);
    return project;
}

BuildResult sp3Build(const std::filesystem::path &project, const std::filesystem::path &mount,
    const std::filesystem::path &out)
{
    Project loaded;
    BuildResult result;
    REQUIRE(loadProject(project, loaded, result.issues));
    REQUIRE_MESSAGE(result.issues.empty(), sp3IssueText(result.issues));
    BuildOptions options;
    options.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
    options.mountRoot = mount;
    options.outputDirectory = out;
    buildProject(loaded, options, result);
    return result;
}

// The read of a map as the audit reads it (the mount in front of the development assets), with its handlers explored;
// the problems eventFlowProblems names. `modFile`: the map given by its path in a mod's folder.
std::vector<std::string> sp3ScriptProblems(const std::filesystem::path &mount, const std::string &mapFile,
    const std::filesystem::path &modFile, LoadedMap &map)
{
    AssetSession::setExtraMount(mount);
    AssetSession session;
    std::string error;
    const bool opened = session.open(OPENYAMM_DEV_ASSETS_DIR, "mm7", error);
    AssetSession::setExtraMount({});
    REQUIRE_MESSAGE(opened, error);

    if (!modFile.empty())
    {
        std::vector<std::string> warnings;
        const std::vector<StagedContentMod> mods = contentModsOfMapFile(modFile, warnings);
        session.addContentMods(mods, warnings);
    }

    REQUIRE_MESSAGE(loadMap(session, mapFile, map, error), error);
    std::string json;
    REQUIRE_MESSAGE(exploreEventHandlers(map, json, error), error);
    return eventFlowProblems(json, {});
}
}

TEST_CASE("mod path sp3: an outdoor project places the mod's own decoration through the staged mount")
{
    const std::filesystem::path root = sp3Scratch("outdoor");
    const std::filesystem::path project = sp3Project(root, "isle", "sketch.yml", "  - id: thing:fire_west\n",
        "  - id: thing:arch\n    kind: decoration\n    at: [60, 60]\n    turn: 90\n"
        "    decoration: bloodmoon_isle_ruined_arch\n");
    const std::filesystem::path mount = root / "mount";
    sp3Stage(Sp3Example, mount);

    // A mount without the mod's rows (the game's tables): the name is unknown, and the message says where it comes
    // from.
    const std::filesystem::path bare = root / "bare_mount";
    std::filesystem::create_directories(bare);
    std::filesystem::copy(mount / "engine", bare / "engine", std::filesystem::copy_options::recursive);
    std::filesystem::copy_file(Sp3Repository / "assets_dev" / "engine" / "data_tables" / "decoration_data.txt",
        bare / "engine" / "data_tables" / "decoration_data.txt", std::filesystem::copy_options::overwrite_existing);
    const BuildResult refused = sp3Build(project, bare, root / "build_bare");
    CHECK(sp3IssueText(refused.issues).find("there is no decoration named bloodmoon_isle_ruined_arch")
        != std::string::npos);

    // The staged mount: the mod's row 5002, among the map's entities as an ODM numbers them (its row less 1), in the
    // scene file the outdoor build writes them to.
    const BuildResult built = sp3Build(project, mount, root / "build");
    REQUIRE_MESSAGE(built.issues.empty(), sp3IssueText(built.issues));
    const YAML::Node scene = YAML::LoadFile((root / "build" / "bloodmoonisle.scene.yml").string());
    const YAML::Node entities = scene["entities"];
    CHECK(std::any_of(entities.begin(), entities.end(),
        [](const YAML::Node &entity) { return entity["decoration_list_id"].as<int>(-1) == 5001; }));

    // Its model binding comes from the mod's folder too: the scatter keeps clear of it by how far the arch reaches.
    const std::map<std::string, double> reach = decorationDrawnReach(OPENYAMM_DEV_ASSETS_DIR, "mm7", "bloodmoonisle",
        {"bloodmoon_isle_ruined_arch"}, mount);
    REQUIRE(reach.contains("bloodmoon_isle_ruined_arch"));
    CHECK(reach.at("bloodmoon_isle_ruined_arch") > 100.0);
    CHECK(decorationDrawnReach(OPENYAMM_DEV_ASSETS_DIR, "mm7", "bloodmoonisle", {"bloodmoon_isle_ruined_arch"})
        .empty());
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp3: a dungeon project places the mod's own decoration with its dungeon binding")
{
    const std::filesystem::path root = sp3Scratch("indoor");
    const std::filesystem::path project = sp3Project(root, "house", "objects.yml", "  - id: deco:body\n",
        "  - id: deco:altar\n    room: room:vestry\n    decoration: bloodmoon_isle_moon_altar\n    at: [2272, -2200]\n");
    const std::filesystem::path mount = root / "mount";
    sp3Stage(Sp3Example, mount);
    // The isle's arrival the dungeon's exit names, as the isle's install leaves it in the mount.
    sp3Write(mount / "worlds" / "mm7" / "maps" / "bloodmoonisle.studio.yml",
        "arrivals:\n  - {name: \"entrance:house_door\", at: [0, -1024, 416], facing: 512}\n");
    const BuildResult built = sp3Build(project, mount, root / "build");
    REQUIRE_MESSAGE(built.issues.empty(), sp3IssueText(built.issues));
    const std::optional<OpenYAMM::Game::IndoorMapData> blv =
        OpenYAMM::Game::IndoorMapDataLoader().loadFromBytes(sp3Bytes(root / "build" / built.mapFile));
    REQUIRE(blv);
    CHECK(std::any_of(blv->entities.begin(), blv->entities.end(),
        [](const OpenYAMM::Game::IndoorEntity &entity) { return entity.decorationListId == 5000; }));

    // The dungeon binding (models/indoor_decorations.yml) from the mod's folder, its model by its path on disk.
    std::vector<std::string> warnings;
    const std::vector<YAML::Node> bindings =
        contentModDecorationBindings(stagedContentMods(mount, warnings), true, warnings);
    CHECK_MESSAGE(warnings.empty(), sp3Joined(warnings));
    REQUIRE(bindings.size() == 1);
    CHECK(bindings[0]["name"].as<std::string>() == "bloodmoon_isle_moon_altar");
    CHECK(bindings[0]["height"].as<int>() == 201);
    CHECK(std::filesystem::is_regular_file(bindings[0]["model"].as<std::string>()));
    CHECK(contentModDecorationBindings(stagedContentMods(mount, warnings), false, warnings).size() == 2);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp3: the audit runs a mod's map with the mod's global and map-bound scripts")
{
    // A copy of the example whose isle altar calls a function of the isle's bound script and one of a global script.
    const std::filesystem::path root = sp3Scratch("scripts");
    const std::filesystem::path mod = root / "mods" / "bloodmoon_isle";
    std::filesystem::create_directories(mod);
    std::filesystem::copy(Sp3Example, mod, std::filesystem::copy_options::recursive);
    std::string manifest = sp3Read(mod / "mod.yml");
    const size_t scripts = manifest.find("scripts:\n");
    REQUIRE(scripts != std::string::npos);
    manifest.insert(scripts + 9, "  - scripts/sp3_global.lua\n");
    sp3Write(mod / "mod.yml", manifest);
    sp3Write(mod / "scripts" / "sp3_global.lua",
        "function BloodmoonOmen()\n    evt.StatusText(\"The moon reddens.\", 2)\nend\n");
    sp3Write(mod / "scripts" / "isle.lua", sp3Read(mod / "scripts" / "isle.lua")
        + "\nfunction BloodmoonAltar(continueStep)\n    evt.StatusText(\"The altar answers.\", 2)\nend\n");

    // The mount the review stages: the mod's records, the isle installed with a script whose altar calls them.
    const std::filesystem::path mount = root / "mount";
    sp3Stage(mod, mount);
    const std::filesystem::path maps = mount / "worlds" / "mm7" / "maps";
    std::filesystem::create_directories(maps);

    // With its model copy list, so that the strict audit compares the boat with Evenmorn's shipped one.
    for (const std::string &suffix : {std::string(".odm"), std::string(".scene.yml"),
             std::string(ModelCopiesFileSuffix)})
    {
        std::filesystem::copy_file(mod / "maps" / ("bloodmoonisle" + suffix), maps / ("bloodmoonisle" + suffix));
    }

    std::string script = sp3Read(mod / "maps" / "bloodmoonisle.lua");
    const std::string altar = "RegisterEvent(6, \"Blood-stained altar\", function(continueStep)\n";
    const size_t handler = script.find(altar);
    REQUIRE(handler != std::string::npos);
    script.insert(handler + altar.size(), "    BloodmoonOmen()\n    BloodmoonAltar(continueStep)\n");
    sp3Write(mount / "worlds" / "mm7" / "events" / "maps" / "bloodmoonisle.lua", script);

    // With the record of the staged mod: the mod's own map runs as the mod's, after its global script, with the isle's
    // script after it; the altar's calls reach both.
    LoadedMap map;
    std::vector<std::string> problems = sp3ScriptProblems(mount, "bloodmoonisle.odm", {}, map);
    CHECK_MESSAGE(!sp3Any(problems, "attempt to call"), sp3Joined(problems));
    // (The example's own global scripts, Wren's topic and the hunters' gear, after it.)
    REQUIRE(map.modGlobalChunks.size() == 3);
    CHECK(map.modGlobalChunks[0].path == "scripts/sp3_global.lua");
    CHECK(map.modGlobalChunks[1].path == "scripts/wren.lua");
    CHECK(map.modGlobalChunks[2].path == "scripts/hunters.lua");
    REQUIRE(map.modMapChunks.size() == 2);
    CHECK(map.modMapChunks[0].path == "maps/bloodmoonisle.lua");
    CHECK(map.modMapChunks[0].ownMap);
    // The map's own script is the one installed in the mount, not the mod's packed copy.
    CHECK(map.modMapChunks[0].text.find("BloodmoonAltar(continueStep)") != std::string::npos);
    CHECK(map.modMapChunks[1].path == "scripts/isle.lua");
    CHECK(map.fullScriptSource.find("Blood-stained altar") == std::string::npos);
    // The handler ran into the functions: their texts are among its effects.
    std::string json;
    std::string error;
    REQUIRE(exploreEventHandlers(map, json, error));
    CHECK(json.find("The altar answers.") != std::string::npos);
    CHECK(json.find("The moon reddens.") != std::string::npos);

    // The strict audit of the installed map, as the review runs it.
    const std::string assets = OPENYAMM_DEV_ASSETS_DIR;
    CHECK(runAudit({"bloodmoonisle.odm", "--world", "mm7", "--assets", assets, "--mount", mount.string(), "--strict"})
        == 0);

    // Without the record (a mount staged before it existed): the map's script alone, which calls what is not there.
    std::filesystem::remove(mount / StagedModsFileName);
    LoadedMap alone;
    problems = sp3ScriptProblems(mount, "bloodmoonisle.odm", {}, alone);
    CHECK(sp3Any(problems, "attempt to call a nil value (global 'BloodmoonOmen')"));
    CHECK(alone.modMapChunks.empty());
    CHECK(runAudit({"bloodmoonisle.odm", "--world", "mm7", "--assets", assets, "--mount", mount.string(), "--strict"})
        != 0);

    // The map given by its path in the mod's folder brings that mod with it.
    LoadedMap byPath;
    problems = sp3ScriptProblems(mount, "bloodmoonisle.odm", mod / "maps" / "bloodmoonisle.odm", byPath);
    CHECK_MESSAGE(!sp3Any(problems, "attempt to call"), sp3Joined(problems));
    CHECK(byPath.modMapChunks.size() == 2);
    std::filesystem::remove_all(root);
}

TEST_CASE("mod path sp3: the stage's record names the mod after the mods it requires")
{
    const std::filesystem::path root = sp3Scratch("record");
    const std::filesystem::path mods = root / "mods";
    sp3Write(mods / "sp3_base" / "mod.yml",
        "format: 2\nid: sp3_base\nname: Base\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n");
    sp3Write(mods / "sp3_child" / "mod.yml",
        "format: 2\nid: sp3_child\nname: Child\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "requires:\n  - {mod: sp3_base, version: \"1.0.0\"}\n");
    sp3Stage(mods / "sp3_child", root / "mount");
    std::vector<std::string> warnings;
    const std::vector<StagedContentMod> staged = stagedContentMods(root / "mount", warnings);
    CHECK_MESSAGE(warnings.empty(), sp3Joined(warnings));
    REQUIRE(staged.size() == 2);
    CHECK(staged[0].manifest.id == "sp3_base");
    CHECK(staged[1].manifest.id == "sp3_child");
    CHECK(staged[1].folder.is_absolute());

    // A mod gone from its folder is left out with a warning.
    std::filesystem::remove_all(mods / "sp3_base");
    warnings.clear();
    CHECK(stagedContentMods(root / "mount", warnings).size() == 1);
    CHECK(sp3Any(warnings, "sp3_base"));
    std::filesystem::remove_all(root);
}
