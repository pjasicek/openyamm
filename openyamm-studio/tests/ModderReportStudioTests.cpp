#include "doctest/doctest.h"

#include "core/Mods.h"
#include "core/RgbaPng.h"
#include "game/events/ModLuaApi.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <regex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

// Map Studio's part of the modder's report after v3.27 (docs/plans/modding_finish/MODDER_REPORT_20261221.md, part M3).
namespace
{
using namespace OpenYAMM::Studio;
namespace Game = OpenYAMM::Game;

const std::filesystem::path StudioSource = std::filesystem::path(__FILE__).parent_path().parent_path();

std::string sourceText(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    std::ostringstream text;
    text << stream.rdbuf();
    return text.str();
}

// The string literals of a C++ source, its comments left out.
std::vector<std::string> stringLiterals(const std::string &source)
{
    std::vector<std::string> literals;
    size_t at = 0;

    while (at < source.size())
    {
        if (source.compare(at, 2, "//") == 0)
        {
            at = source.find('\n', at);
            at = at == std::string::npos ? source.size() : at;
        }
        else if (source.compare(at, 2, "/*") == 0)
        {
            at = source.find("*/", at);
            at = at == std::string::npos ? source.size() : at + 2;
        }
        else if (source[at] == '\'')
        {
            // A character literal ('"' among them).
            at = source.find('\'', at + (source[at + 1] == '\\' ? 3 : 2)) + 1;
        }
        else if (source[at] == '"')
        {
            std::string literal;
            ++at;

            while (at < source.size() && source[at] != '"')
            {
                if (source[at] == '\\' && at + 1 < source.size())
                {
                    literal += source[at + 1];
                    at += 2;
                    continue;
                }

                literal += source[at++];
            }

            ++at;
            literals.push_back(literal);
        }
        else
        {
            ++at;
        }
    }

    return literals;
}
}

TEST_CASE("modder report 4: the Lua that Studio's wiring writes names only what the mod Lua API has")
{
    // The words of wiring.yml and of an outdoor sketch become Lua in these files. Every call they write (a literal
    // `Name(` or `evt.Name(`) and every table they read (`DoorAction.`, `Players.`, `const.`) must be the mod Lua
    // API's, since a content mod's map script runs in its environment alone: the bare GiveItem the indoor wiring wrote
    // and the outdoor `Season.Winter` failed in play. The monster damage hook is no part of the API on purpose: `mod
    // pack` refuses it and names the project word.
    const Game::ModLuaApi &api = Game::modLuaApi();
    const std::set<std::string> notForMods = {"RegisterMonsterDamageHook", "evt.SetHookDamage"};
    const std::regex call(R"((?:^|[^A-Za-z0-9_.])((?:evt\.)?[A-Z][A-Za-z0-9_]*)\()");
    // (A table and its key, or a table whose key the code adds after the literal: "DoorAction." + action.)
    const std::regex table(R"((?:^|[^A-Za-z0-9_.])([A-Z][A-Za-z0-9_]*|const)\.(?:[A-Z][A-Za-z]*(?:[^A-Za-z.]|$)|$))");
    const auto isTable = [&api](const std::string &name)
    {
        return api.find(name) != nullptr || std::any_of(api.entries.begin(), api.entries.end(),
            [&name](const Game::ModLuaApiEntry &entry)
            {
                return entry.name.starts_with(name + ".");
            });
    };
    std::set<std::string> calls;
    std::set<std::string> tables;

    for (const char *pFile : {"IndoorLowering.cpp", "OutdoorEvents.cpp", "OutdoorThings.cpp",
             "OutdoorInteractive.cpp", "OutdoorBuild.cpp", "OutdoorWaysIn.cpp", "OutdoorPlaces.cpp", "IndoorBuild.cpp",
             "OutdoorBuildings.cpp", "OutdoorFalls.cpp", "OutdoorGlb.cpp"})
    {
        const std::filesystem::path path = StudioSource / "core" / pFile;
        REQUIRE(std::filesystem::is_regular_file(path));

        for (const std::string &literal : stringLiterals(sourceText(path)))
        {
            for (std::sregex_iterator match(literal.begin(), literal.end(), call), end; match != end; ++match)
            {
                calls.insert((*match)[1].str());
            }

            for (std::sregex_iterator match(literal.begin(), literal.end(), table), end; match != end; ++match)
            {
                tables.insert((*match)[1].str());
            }
        }
    }

    // What the scan must find, or it reads nothing.
    CHECK(calls.contains("evt.GiveItem"));
    CHECK(calls.contains("RemoveItem"));
    CHECK(tables.contains("DoorAction"));

    for (const std::string &name : calls)
    {
        CAPTURE(name);
        CHECK((api.find(name) != nullptr || notForMods.contains(name)));
    }

    for (const std::string &name : tables)
    {
        CAPTURE(name);
        CHECK(isTable(name));
    }
}

TEST_CASE("modder report 4: the mod check finds bare names and tables a content mod's environment lacks")
{
    const std::string script =
        "local count = 0\n"
        "function helper(x) return x end\n"
        "RegisterEvent(1, \"A\", function()\n"
        "    GiveItem(5)\n"
        "    evt.GiveItem(5)\n"
        "    evt.CheckSeason(Season.Winter)\n"
        "    evt.SetDoorState(1, DoorAction.Open)\n"
        "    evt.DamagePlayer(Players.All, const.Damage.Fire, 3)\n"
        "    helper(count)\n"
        "    local t = {a = 1}\n"
        "    t.a = string.format(\"%d\", t.a)\n"
        "end)\n";
    const std::vector<std::string> outside = modScriptOutsideApi("maps/x.lua", script);
    CHECK(outside == std::vector<std::string>{"maps/x.lua:4: GiveItem", "maps/x.lua:6: Season"});
}

TEST_CASE("mod Lua translation template includes timer and load titles and hints after an inline handler")
{
    const std::filesystem::path repository = StudioSource.parent_path();
    const std::filesystem::path folder = repository / "tests/scenarios/mods/fixtures/content_lua/fl_watch";
    std::string pot;
    std::string error;
    std::vector<std::string> warnings;
    REQUIRE_MESSAGE(contentModPot(folder, repository / "assets_dev", pot, warnings, error), error);

    for (const char *pText : {"Island watch", "Post the watch", "Watch bell", "Ring the bell"})
    {
        CHECK(pot.find(std::string("msgid \"") + pText + "\"") != std::string::npos);
    }
}

TEST_CASE("modder report L: the mod check refuses calls that fit no call form, with the game's own message")
{
    const Game::ModLuaApi &api = Game::modLuaApi();
    const Game::ModLuaApiEntry *pMove = api.find("evt.MoveToMap");
    const Game::ModLuaApiEntry *pBit = api.find("evt.SetQuestBit");
    REQUIRE(pMove != nullptr);
    REQUIRE(pBit != nullptr);
    const std::string script =
        "local function helper(a, b) return a end\n"
        "RegisterEvent(1, \"A\", function()\n"
        "    evt.MoveToMap(1, 2, \"out01.odm\")\n"
        "    evt.SetQuestBit(\"seal\")\n"
        "    evt.SetQuestBit(mod.qbit(\"seal\"))\n"
        "    evt.SetQuestBit(helper(1, 2))\n"
        "    evt.StatusText(\"a\" .. tostring(3), 2)\n"
        "    evt.SetQuestBit(-5)\n"
        "end, \"hint\")\n"
        "helper(1, 2, 3)\n";
    const std::vector<std::string> problems = modScriptCallProblems("maps/x.lua", script);
    // What the game raises for the same call (Game::modLuaApiCallProblem): the literals' kinds, the rest unknown.
    const std::string move = Game::modLuaApiCallProblem(*pMove, {Game::ModLuaValueKind::Integer,
        Game::ModLuaValueKind::Integer, Game::ModLuaValueKind::String});
    const std::string bit = Game::modLuaApiCallProblem(*pBit, {Game::ModLuaValueKind::String});
    REQUIRE_FALSE(move.empty());
    REQUIRE_FALSE(bit.empty());
    CHECK(problems == std::vector<std::string>{"maps/x.lua:3: " + move, "maps/x.lua:4: " + bit});
}

TEST_CASE("modder report L: the example mod's and the fixtures' scripts fit their call forms as the game finds them")
{
    // Bloodmoon Isle and the mods the tests play. The one call that fits no form is mr_ferry's "Wrong ferry", the
    // error case tests/scenarios/mods/mr_topic_travel.yml plays: the game refuses it, and so does the check. (The
    // content_mods/design fixtures are design samples of a proposed API, never played.)
    const std::filesystem::path repository = StudioSource.parent_path();
    std::vector<std::string> found;

    for (const std::filesystem::path &root : {repository / "examples" / "mods" / "bloodmoon_isle" / "mods",
             repository / "tests" / "fixtures" / "content_mods", repository / "tests" / "scenarios" / "mods"})
    {
        std::error_code error;

        for (std::filesystem::recursive_directory_iterator entry(root, error), end; !error && entry != end;
             entry.increment(error))
        {
            const std::string path = entry->path().lexically_relative(repository).generic_string();

            if (entry->path().extension() != ".lua" || !entry->is_regular_file()
                || path.starts_with("tests/fixtures/content_mods/design/"))
            {
                continue;
            }

            const std::vector<std::string> problems = modScriptCallProblems(path, sourceText(entry->path()));
            found.insert(found.end(), problems.begin(), problems.end());
        }
    }

    REQUIRE(found.size() == 1);
    CHECK(found.front().starts_with("tests/scenarios/mods/fixtures/mr_topic_travel/mr_ferry/scripts/ferry.lua:5: "
        "evt.MoveToMap: no call form takes (integer, integer, integer, string)"));
}

TEST_CASE("modder report 14 and 15: shops' own rules compose on their sections; icons are named as the game wants")
{
    const std::filesystem::path repository = StudioSource.parent_path();
    const std::filesystem::path fixtures = repository / "tests" / "scenarios" / "mods" / "fixtures" / "mr2_house";
    const auto check = [](const std::filesystem::path &folder, const std::filesystem::path &modsRoot)
    {
        ModCheckRequest request;
        request.modFolder = folder;
        request.assetRoot = OPENYAMM_DEV_ASSETS_DIR;
        request.modsRoot = modsRoot;
        ModCheckReport report;
        std::string error;
        REQUIRE_MESSAGE(checkContentMod(request, report, error), error);
        return report;
    };

    // A bowyer's standard and special rows and a tavern's Arcomage row, each numbered as its house (2122), each on
    // its own section of house_rules.txt: one number in two sections is no clash.
    const ModCheckReport hut = check(fixtures / "mr2_hut", fixtures);
    const std::string hutProblem = hut.problems.empty() ? std::string() : hut.problems.front();
    INFO(hutProblem);
    CHECK(hut.clean());

    // Bloodmoon Isle: its house picture, its minimap (<mod>_<stem>) and its map_navigation row.
    const std::filesystem::path example = repository / "examples" / "mods" / "bloodmoon_isle" / "mods";
    const ModCheckReport isle = check(example / "bloodmoon_isle", example);
    const std::string isleProblem = isle.problems.empty() ? std::string() : isle.problems.front();
    INFO(isleProblem);
    CHECK(isle.clean());
    CHECK(std::none_of(isle.warnings.begin(), isle.warnings.end(),
        [](const std::string &warning) { return warning.find("minimap") != std::string::npos; }));

    // A private face texture used by both map formats must survive packing beside the maps.
    const std::filesystem::path maps = std::filesystem::temp_directory_path() / "oymap_private_surfaces";
    std::filesystem::remove_all(maps);
    const std::filesystem::path copy = maps / "bloodmoon_isle";
    std::filesystem::create_directories(maps);
    std::filesystem::copy(example / "bloodmoon_isle", copy, std::filesystem::copy_options::recursive);
    for (const std::string file : {"bloodmoon.blv", "bloodmoonisle.odm"})
    {
        const auto path = copy / "maps" / file;
        std::string bytes = sourceText(path);
        const size_t at = bytes.find("7t1beds2");
        REQUIRE(at != std::string::npos);
        bytes.replace(at, 8, "bloo_fit");
        std::ofstream(path, std::ios::binary) << bytes;
    }
    const ModCheckReport missing = check(copy, maps);
    CHECK(std::count_if(missing.problems.begin(), missing.problems.end(), [](const std::string &problem)
        { return problem.find("missing face texture bloo_fit") != std::string::npos; }) == 2);
    std::filesystem::create_directories(copy / "assets/textures_x4");
    const auto png = encodeRgbaPng(64, 32, std::vector<uint8_t>(64 * 32 * 4));
    std::ofstream(copy / "assets/textures_x4/bloo_fit.png", std::ios::binary)
        .write(reinterpret_cast<const char *>(png.data()), png.size());
    const ModCheckReport uncooked = check(copy, maps);
    REQUIRE(uncooked.problems.size() == 1);
    CHECK(uncooked.problems.front().find("missing surface cook") != std::string::npos);
    std::filesystem::remove_all(maps);

    // A copy of the hut with an icon not named for it and a portrait outside its npcs range (it declares none): the
    // game's own reasons (Game::contentModIconNameProblem).
    const std::filesystem::path scratch = std::filesystem::temp_directory_path() / "oymap_modder_report_14";
    std::filesystem::remove_all(scratch);
    std::filesystem::create_directories(scratch);
    std::filesystem::copy(fixtures / "mr2_hut", scratch / "mr2_hut", std::filesystem::copy_options::recursive);
    std::filesystem::create_directories(scratch / "mr2_hut" / "assets" / "icons_x2");
    std::ofstream(scratch / "mr2_hut" / "assets" / "icons_x2" / "bow_sign.png") << "png";
    std::ofstream(scratch / "mr2_hut" / "assets" / "icons_x2" / "npc0698.png") << "png";
    const std::filesystem::path hutCopy = scratch / "mr2_hut";
    std::filesystem::remove(hutCopy / "assets" / "icons_x2" / "mr2_hut_hall.png");
    std::ofstream(hutCopy / "assets" / "icons_x2" / "mr2_hut_bad.png") << "png";
    std::filesystem::create_directories(hutCopy / "assets" / "textures_x4");
    std::ofstream(hutCopy / "assets" / "textures_x4" / "wall.png") << "png";
    std::filesystem::create_directories(hutCopy / "assets" / "icons" / "items");
    std::ofstream(hutCopy / "assets" / "icons" / "items" / "mr2_hut_axe.png") << "png";
    std::filesystem::create_directories(hutCopy / "assets" / "data_tables");
    std::ofstream(hutCopy / "assets" / "data_tables" / "items.txt") << "ignored";
    std::ofstream(hutCopy / "mod.yml", std::ios::app) << "\n  - {table: items, patch: tables/items.yml}\n";
    std::ofstream(hutCopy / "tables" / "items.yml")
        << "- target: engine:item/1\n  expect: {picture: item001}\n  set: {picture: mr2_hut_axe}\n";
    std::ofstream(hutCopy / "tables/houses.yml", std::ios::app)
        << "- {number: 2125, type_index: 2125, type: Weapon Shop, map: 68, name: Empty Shelves, "
           "price_multiplier: 6}\n";
    const ModCheckReport named = check(scratch / "mr2_hut", scratch);
    const auto reported = [&named](const std::string &text)
    {
        return std::any_of(named.problems.begin(), named.problems.end(),
            [&text](const std::string &problem) { return problem.find(text) != std::string::npos; });
    };
    CHECK(reported("house 2125 (Weapon Shop): type_index 2125 names no row"));
    CHECK(reported("price_multiplier must be at most 5"));
    CHECK(reported("weapon_shop_standard"));
    CHECK(reported("weapon_shop_special"));
    CHECK(reported("assets/icons_x2/bow_sign.png: a mod's icon is named for the mod"));
    CHECK(reported("assets/icons_x2/npc0698.png: a mod's portrait npc0698.png"));
    CHECK(reported("mr2_hut_bad.png: invalid PNG header"));
    CHECK(reported("engine:house/2121: picture mr2_hut_hall"));
    CHECK(reported("engine:item/1: picture mr2_hut_axe"));
    CHECK(reported("textures_x4/wall.png"));
    for (const std::string file : {"icons/items/mr2_hut_axe.png", "data_tables/items.txt"})
    {
        CAPTURE(file);
        CHECK(std::any_of(named.warnings.begin(), named.warnings.end(), [&file](const std::string &warning)
            { return warning.find(file) != std::string::npos; }));
    }
    std::filesystem::remove_all(scratch);
}
