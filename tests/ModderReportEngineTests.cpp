// The engine part (M1) of the modder's report of 2026-12-21 (docs/plans/modding_finish/MODDER_REPORT_20261221.md):
// the mod Lua API's signatures (item L), evt.MoveToMap's call forms (6), the map-addition hint's translation (3), the
// entrance dialog's map name (2) and the default outdoor edge (1a).
#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/Localization.h"
#include "engine/ModTextCatalogs.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/data/GameDataLoader.h"
#include "game/events/EventDialogContent.h"
#include "game/events/EventRuntime.h"
#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/maps/MapAssetLoader.h"
#include "game/outdoor/OutdoorMapData.h"
#include "game/party/Party.h"
#include "game/tables/MapStats.h"

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <memory>
#include <optional>
#include <regex>
#include <sstream>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string readFile(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    REQUIRE_MESSAGE(stream.good(), path.string());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

std::filesystem::path sourcePath(const char *pRelativePath)
{
    return std::filesystem::path(OPENYAMM_SOURCE_DIR) / pRelativePath;
}

const std::string &eventSupportText()
{
    static const std::string Text = readFile(sourcePath("assets_dev/engine/scripts/common/event_support.lua"));
    return Text;
}

struct CerrCapture
{
    std::ostringstream text;
    std::streambuf *pPrevious = std::cerr.rdbuf(text.rdbuf());

    ~CerrCapture()
    {
        std::cerr.rdbuf(pPrevious);
    }
};

std::shared_ptr<const ModLuaOwner> ownerOf(const std::string &modId)
{
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>();
    owner->modId = modId;
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61099);
    return owner;
}

std::optional<ScriptedEventProgram> programOf(ScriptedEventScope scope, const std::string &gameText,
    const std::vector<ModLuaChunk> &chunks, std::vector<std::string> &modErrors)
{
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\n" + gameText, scope == ScriptedEventScope::Map ? "@maps/out09.lua" : "@Global.lua",
        scope, chunks, error, modErrors);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    return program;
}

ModLuaChunk chunkOf(const std::string &modId, const std::string &path, const std::string &text)
{
    ModLuaChunk chunk;
    chunk.owner = ownerOf(modId);
    chunk.path = path;
    chunk.text = text;
    return chunk;
}

struct PartyFixture
{
    PartyFixture()
    {
        PartySeed seed;
        Character member;
        member.name = "Member";
        seed.members.push_back(member);
        party.seed(seed);
        runtimeState.mapFileName = "out09.odm";
    }

    Party party;
    EventRuntimeState runtimeState = {};
    EventRuntime eventRuntime = {};
};

// The text with Lua comments blanked (strings kept), so a commented-out call is not read.
std::string withoutComments(const std::string &text)
{
    std::string code;
    size_t at = 0;

    while (at < text.size())
    {
        const char character = text[at];

        if (character == '"' || character == '\'')
        {
            size_t end = at + 1;

            while (end < text.size() && text[end] != character && text[end] != '\n')
            {
                end += text[end] == '\\' ? 2 : 1;
            }

            code += text.substr(at, end + 1 - at);
            at = end + 1;
            continue;
        }

        if (text.compare(at, 4, "--[[") == 0)
        {
            const size_t end = text.find("]]", at);
            at = end == std::string::npos ? text.size() : end + 2;
            continue;
        }

        if (text.compare(at, 2, "--") == 0)
        {
            at = text.find('\n', at);
            at = at == std::string::npos ? text.size() : at;
            continue;
        }

        code += character;
        ++at;
    }

    return code;
}

// The kind of an argument as written: a literal's own, Unknown for any other expression (as Map Studio reads it).
ModLuaValueKind literalKind(const std::string &argument)
{
    static const std::regex Integer(R"(-?(0[xX][0-9a-fA-F]+|\d+))");
    static const std::regex Number(R"(-?\d*\.\d+)");
    const bool quoted = argument.size() >= 2 && (argument.front() == '"' || argument.front() == '\'')
        && argument.back() == argument.front()
        && argument.find(argument.front(), 1) == argument.size() - 1;

    if (argument == "nil")
    {
        return ModLuaValueKind::Nil;
    }

    if (argument == "true" || argument == "false")
    {
        return ModLuaValueKind::Boolean;
    }

    if (std::regex_match(argument, Integer))
    {
        return ModLuaValueKind::Integer;
    }

    if (std::regex_match(argument, Number))
    {
        return ModLuaValueKind::Number;
    }

    if (quoted)
    {
        return ModLuaValueKind::String;
    }

    if (argument.starts_with("function"))
    {
        return ModLuaValueKind::Function;
    }

    if (argument.starts_with("{"))
    {
        int depth = 0;

        for (size_t index = 0; index < argument.size(); ++index)
        {
            depth += argument[index] == '{' ? 1 : argument[index] == '}' ? -1 : 0;

            if (depth == 0)
            {
                return index + 1 == argument.size() ? ModLuaValueKind::Table : ModLuaValueKind::Unknown;
            }
        }
    }

    return ModLuaValueKind::Unknown;
}

// Every call of a contract function in a script, with its arguments' kinds as written: "path:line: problem" for each
// that fits no form.
std::vector<std::string> staticCallProblems(const std::string &path, const std::string &source)
{
    const std::string text = withoutComments(source);
    std::vector<std::string> problems;
    size_t calls = 0;

    for (size_t at = 0; at < text.size(); ++at)
    {
        const bool starts = std::isalpha(static_cast<unsigned char>(text[at])) != 0 || text[at] == '_';
        const bool afterName = at > 0
            && (std::isalnum(static_cast<unsigned char>(text[at - 1])) != 0 || text[at - 1] == '_'
                || text[at - 1] == '.' || text[at - 1] == ':');

        if (!starts || afterName)
        {
            continue;
        }

        size_t end = at;

        while (end < text.size()
            && (std::isalnum(static_cast<unsigned char>(text[end])) != 0 || text[end] == '_' || text[end] == '.'))
        {
            ++end;
        }

        const std::string name = text.substr(at, end - at);
        const ModLuaApiEntry *pEntry = modLuaApi().find(name);
        const bool defined = at >= 9 && text.compare(at - 9, 9, "function ") == 0;

        if (pEntry == nullptr || pEntry->kind == ModLuaApiKind::Value || defined || end >= text.size()
            || text[end] != '(')
        {
            at = end;
            continue;
        }

        // The arguments up to the call's own closing parenthesis.
        std::vector<std::string> arguments(1);
        int depth = 0;
        size_t index = end + 1;

        for (; index < text.size(); ++index)
        {
            const char character = text[index];

            if (character == '"' || character == '\'')
            {
                size_t close = index + 1;

                while (close < text.size() && text[close] != character)
                {
                    close += text[close] == '\\' ? 2 : 1;
                }

                arguments.back() += text.substr(index, close + 1 - index);
                index = close;
                continue;
            }

            // Inline handlers can contain commas in local declarations or return lists.
            if (std::isalpha(static_cast<unsigned char>(character)) != 0 || character == '_')
            {
                const size_t begin = index;

                while (index + 1 < text.size()
                    && (std::isalnum(static_cast<unsigned char>(text[index + 1])) != 0 || text[index + 1] == '_'))
                {
                    ++index;
                }

                const std::string word = text.substr(begin, index - begin + 1);
                depth += word == "function" || word == "if" || word == "do" || word == "repeat";
                depth -= word == "end" || word == "until";
                arguments.back() += word;
                continue;
            }

            if (character == '(' || character == '{' || character == '[')
            {
                ++depth;
            }
            else if (character == ')' || character == '}' || character == ']')
            {
                if (depth-- == 0)
                {
                    break;
                }
            }
            else if (character == ',' && depth == 0)
            {
                arguments.emplace_back();
                continue;
            }

            arguments.back() += character;
        }

        std::vector<ModLuaValueKind> kinds;

        for (std::string argument : arguments)
        {
            argument.erase(0, argument.find_first_not_of(" \t\r\n"));
            argument.erase(argument.find_last_not_of(" \t\r\n") + 1);

            if (!argument.empty() || arguments.size() > 1)
            {
                kinds.push_back(literalKind(argument));
            }
        }

        ++calls;
        const std::string problem = modLuaApiCallProblem(*pEntry, kinds);

        if (!problem.empty())
        {
            const size_t line = size_t(std::count(text.begin(), text.begin() + static_cast<long>(at), '\n')) + 1;
            problems.push_back(path + ":" + std::to_string(line) + ": " + problem);
        }

        at = end;
    }

    CHECK_MESSAGE(calls > 0, path);
    return problems;
}

bool contains(const std::string &text, const std::string &part)
{
    return text.find(part) != std::string::npos;
}

// A language "ts" with mod catalogues, mounted for the scope of the object (as ModLuaApiTests' tr test does).
struct ModCatalogFixture
{
    explicit ModCatalogFixture(const std::vector<std::pair<std::string, std::string>> &modCatalogues,
        const std::unordered_map<std::string, std::string> &recordOwners = {})
        : root(std::filesystem::temp_directory_path()
              / ("openyamm_modder_report_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count())))
    {
        using namespace OpenYAMM::Engine;
        const auto write = [](const std::filesystem::path &path, const std::string &contents)
        {
            std::filesystem::create_directories(path.parent_path());
            std::ofstream file(path, std::ios::binary);
            file << contents;
        };
        const std::filesystem::path assets = root / "assets_dev";
        write(assets / "engine" / "data_tables" / "items.txt", "game-items");
        write(assets / "languages" / "ts" / "language.yml", "name: Test\n");
        write(assets / "languages" / "ts" / "text" / "engine.po", "msgid \"Seal\"\nmsgstr \"Pecet hry\"\n");
        std::vector<PrivateModRoot> mods;
        std::vector<ModTextPackage> packages;

        for (const auto &[mod, po] : modCatalogues)
        {
            write(root / "mods" / mod / "languages" / "ts" / "text" / "mod.po", po);
            mods.push_back({mod, {modTextCatalogPath("ts")}, {}});
            packages.push_back({mod, ""});
        }

        InstalledContentOptions options;
        options.languageId = "ts";
        options.modsRoot = root / "mods";
        REQUIRE(fs.initialize(root, assets, AssetScaleTier::X1, createUniformAssetScaleProfile(AssetScaleTier::X1),
            "mm7", options));
        REQUIRE(fs.setPrivateMods(mods));
        REQUIRE(activateLanguage(fs, "ts"));
        setModTexts(packages, recordOwners);
    }

    ~ModCatalogFixture()
    {
        OpenYAMM::Engine::setModTexts({}, {});
        OpenYAMM::Engine::activateLanguage(fs, OpenYAMM::Engine::EnglishLanguageId);
        std::error_code error;
        std::filesystem::remove_all(root, error);
    }

    std::filesystem::path root;
    OpenYAMM::Engine::AssetFileSystem fs;
};
}

TEST_CASE("modder report: every mod lua api entry has explicit signatures that read and print")
{
    const ModLuaApi &api = modLuaApi();
    REQUIRE(api.entries.size() > 80);

    for (const ModLuaApiEntry &entry : api.entries)
    {
        CAPTURE(entry.name);
        CHECK(entry.signatures.empty() == (entry.kind == ModLuaApiKind::Value));

        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            const std::string declaration = modLuaApiDeclaration(entry, signature);
            CHECK(declaration.starts_with(entry.name + "("));
            CHECK_FALSE(contains(declaration, "..."));

            for (const ModLuaApiParameter &parameter : signature.parameters)
            {
                // Every parameter named and typed; the printed type reads back to itself.
                CHECK_FALSE(parameter.name.empty());
                ModLuaApiType reread;
                std::string error;
                REQUIRE_MESSAGE(readModLuaApiType(modLuaApiTypeText(parameter.type), reread, error), error);
                CHECK(modLuaApiTypeText(reread) == modLuaApiTypeText(parameter.type));
            }
        }

        // A handler argument is a function in every form that has it; an event argument an integer.
        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            if (entry.handlerArgument != 0 && size_t(entry.handlerArgument) <= signature.parameters.size())
            {
                CHECK(modLuaApiTypeAccepts(signature.parameters[size_t(entry.handlerArgument) - 1].type,
                    ModLuaValueKind::Function));
            }

            if (entry.eventArgument != 0 && size_t(entry.eventArgument) <= signature.parameters.size())
            {
                CHECK(modLuaApiTypeAccepts(signature.parameters[size_t(entry.eventArgument) - 1].type,
                    ModLuaValueKind::Integer));
            }
        }
    }

    // MoveToMap spells out its forms, every position named.
    const ModLuaApiEntry *pMove = api.find("evt.MoveToMap");
    REQUIRE(pMove != nullptr);
    REQUIRE(pMove->signatures.size() == 3);
    CHECK(modLuaApiDeclaration(*pMove, pMove->signatures[1])
        == "evt.MoveToMap(x: integer, y: integer, z: integer, yaw: integer?, mapFile: string)");
    CHECK(contains(modLuaApiDeclaration(*pMove, pMove->signatures[2]),
        "houseText: integer?, icon: integer?, mapFile: string?, options?: {direct?: boolean, keepHeight?: boolean})"));
    CHECK(modLuaApiDeclaration(*api.find("evt.StatusText"), api.find("evt.StatusText")->signatures[0])
        == "evt.StatusText(text: string, seconds?: number = 2)");
    CHECK(modLuaApiDeclaration(*api.find("evt.GetPlayerSkill"), api.find("evt.GetPlayerSkill")->signatures[0])
        == "evt.GetPlayerSkill(slot: integer?, skill: string) -> level: integer, mastery: integer");
    CHECK(contains(modLuaApiReference(), "evt.HasQuestBit(qbit: integer) -> boolean"));

    // The type language: what reads and what does not.
    ModLuaApiType type;
    std::string error;
    CHECK(readModLuaApiType("{{text: string, step?: integer}}|string", type, error));
    CHECK(modLuaApiTypeText(type) == "{{text: string, step?: integer}}|string");
    CHECK_FALSE(readModLuaApiType("{integer", type, error));
    CHECK_FALSE(readModLuaApiType("integer string", type, error));

    // A contract with the old free-text args, or a type no one knows, does not read.
    ModLuaApi bad;
    CHECK_FALSE(readModLuaApi("api: \"1.0\"\nentries:\n  - {name: evt.X, kind: action, since: \"1.0\", args: \"a\"}\n",
        bad, error));
    CHECK_FALSE(readModLuaApi("api: \"1.0\"\nentries:\n  - {name: evt.X, kind: action, since: \"1.0\", signatures: "
                              "[{params: [{name: a, type: Weekdays}]}]}\n",
        bad, error));
    CHECK(contains(error, "Weekdays"));
    CHECK_FALSE(readModLuaApi("api: \"1.0\"\nentries:\n  - {name: evt.X, kind: action, since: \"1.0\", signatures: "
                              "[{params: [{name: a, type: integer, optional: true}, {name: b, type: integer}]}]}\n",
        bad, error));
}

TEST_CASE("modder report: MOD_LUA_API.md shows every signature of the contract")
{
    // The block is generated by tools/mod_lua_api_doc.py; it prints the forms as modLuaApiDeclaration does.
    const std::string doc = readFile(sourcePath("docs/plans/MOD_LUA_API.md"));

    for (const ModLuaApiEntry &entry : modLuaApi().entries)
    {
        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            const std::string declaration = modLuaApiDeclaration(entry, signature);
            const std::string message = declaration + " (run tools/mod_lua_api_doc.py)";
            CHECK_MESSAGE(contains(doc, "\n" + declaration + "\n"), message);
        }
    }
}

TEST_CASE("modder report: the signature check matches a call by its count and kinds")
{
    const ModLuaApiEntry &move = *modLuaApi().find("evt.MoveToMap");
    using K = ModLuaValueKind;
    const auto fits = [&move](const std::vector<K> &kinds) { return modLuaApiMatchSignature(move, kinds); };
    CHECK(fits({K::Integer, K::Integer, K::Integer}) == &move.signatures[0]);
    CHECK(fits({K::Integer, K::Integer, K::Integer, K::Integer, K::String}) == &move.signatures[1]);
    CHECK(fits({K::Integer, K::Integer, K::Integer, K::Integer, K::Integer, K::Integer, K::Integer, K::Integer,
              K::String, K::Table})
        == &move.signatures[2]);
    // A trailing nil is no argument; the name in another place fits no form.
    CHECK(fits({K::Integer, K::Integer, K::Integer, K::Nil}) == &move.signatures[0]);
    CHECK(fits({K::Integer, K::Integer, K::Integer, K::String}) == nullptr);
    CHECK(fits({K::Integer, K::Integer, K::Integer, K::Integer, K::String, K::Integer}) == nullptr);
    // An expression Map Studio cannot type fits anything.
    CHECK(fits({K::Unknown, K::Unknown, K::Unknown, K::Unknown, K::Unknown}) != nullptr);
    const std::string problem = modLuaApiCallProblem(move, {K::Integer, K::Integer, K::Integer, K::String});
    CHECK(contains(problem, "evt.MoveToMap: no call form takes (integer, integer, integer, string); its forms: "));
    CHECK(contains(problem, "yaw: integer?, mapFile: string)"));
}

TEST_CASE("modder report: the example mod's and the fixtures' scripts call the mod lua api by its forms")
{
    const std::vector<const char *> scripts = {
        "examples/mods/bloodmoon_isle/mods/bloodmoon_isle/scripts/isle.lua",
        "examples/mods/bloodmoon_isle/mods/bloodmoon_isle/scripts/revenant.lua",
        "examples/mods/bloodmoon_isle/mods/bloodmoon_isle/maps/bloodmoon.lua",
        "examples/mods/bloodmoon_isle/mods/bloodmoon_isle/maps/bloodmoonisle.lua",
        "tests/scenarios/mods/fixtures/content_lua/fl_watch/scripts/evenmorn.lua",
        "tests/scenarios/mods/fixtures/content_lua/fl_watch/scripts/global.lua",
        "tests/scenarios/mods/fixtures/content_deco_sound/fc_shrine/maps/fc_shrine.lua",
    };

    for (const char *pScript : scripts)
    {
        const std::vector<std::string> problems = staticCallProblems(pScript, readFile(sourcePath(pScript)));

        for (const std::string &problem : problems)
        {
            FAIL_CHECK(problem);
        }
    }

    // The ferryman's wrong topic is the one call that fits no form.
    const char *pFerry = "tests/scenarios/mods/fixtures/mr_topic_travel/mr_ferry/scripts/ferry.lua";
    const std::vector<std::string> ferry = staticCallProblems(pFerry, readFile(sourcePath(pFerry)));
    REQUIRE(ferry.size() == 1);
    CHECK(contains(ferry[0], "ferry.lua:5: evt.MoveToMap: no call form takes (integer, integer, integer, string)"));
}

TEST_CASE("modder report: the sandbox refuses a mod's call that fits no form and passes the ones that fit")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf("isle", "events/calls.lua",
            "RegisterEvent(1, 'Fits', function()\n"
            "    evt.StatusText('one')\n"
            "    evt.StatusText('two', 3)\n"
            "    evt.StatusText('three', nil)\n"
            "    mod.mapSet('value', mod.mapGet('missing', nil) + 7)\n"
            "end)\n"
            "RegisterEvent(2, 'Count', function()\n"
            "    evt.StatusText('a', 2, 'b')\n"
            "end)\n"
            "RegisterEvent(3, 'Kind', function()\n"
            "    evt.StatusText(5)\n"
            "end)\n"
            "RegisterEvent(4, 'Shape', function()\n"
            "    evt.AskChoiceWithAnswerSteps(4, 0, 'Which?', {{'Yes', {}}})\n"
            "end)\n"
            "RegisterEvent(5, 'Wrong place', function()\n"
            "    evt.MoveToMap(1, 2, 3, 'out02.odm')\n"
            "end)\n"),
            // At the top level the check comes before the registration.
            chunkOf("cove", "events/top.lua", "RegisterEvent('7', 'Seven', function() end)\n")},
        modErrors);
    REQUIRE(modErrors.size() == 1);
    CHECK(contains(modErrors[0], "Mod cove: mods/cove/events/top.lua:1: RegisterEvent: no call form takes (string, "
                                 "string, function); its form: RegisterEvent(event: integer, title: string?"));

    CerrCapture capture;

    for (uint16_t eventId = 1; eventId <= 5; ++eventId)
    {
        fixture.eventRuntime.executeEventById(program, std::nullopt, eventId, fixture.runtimeState, &fixture.party);
    }

    const std::string logged = capture.text.str();
    CHECK(fixture.runtimeState.statusMessages == std::vector<std::string>{"one", "two", "three"});
    CHECK(fixture.runtimeState.namedMapVars["mod:isle:value"] == 7);
    CHECK(contains(logged, "Mod isle: mods/isle/events/calls.lua:8: evt.StatusText: no call form takes (string, "
                           "integer, string); its form: evt.StatusText(text: string, seconds?: number = 2)"));
    CHECK(contains(logged, "calls.lua:11: evt.StatusText: no call form takes (integer)"));
    CHECK(contains(logged, "calls.lua:14: evt.AskChoiceWithAnswerSteps: choices[1]"));
    CHECK(contains(logged, "calls.lua:17: evt.MoveToMap: no call form takes (integer, integer, integer, string)"));
    CHECK_FALSE(fixture.runtimeState.pendingMapMove.has_value());
}

TEST_CASE("modder report: a mod's follower calls take only its own npcs")
{
    REQUIRE(modLuaApi().find("evt.AddFollower") != nullptr);
    CHECK(modLuaApi().find("evt.AddFollower")->ownedDomain == "npcs");
    CHECK(modLuaApi().find("evt.AddFollower")->implementation == "evt.JoinFollowerNpc");
    CHECK(contains(modLuaApiReference(), "evt.HasFollower(npc: integer) -> boolean"));

    PartyFixture fixture;
    std::vector<std::string> modErrors;
    ModLuaChunk chunk = chunkOf("isle", "events/followers.lua",
        "RegisterEvent(1, 'Own', function() evt.HasFollower(7111) end)\n"
        "RegisterEvent(2, 'Foreign', function() evt.AddFollower(7200) end)\n");
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*chunk.owner);
    owner->ownedRanges["npcs"].emplace_back(7111, 7119);
    chunk.owner = owner;
    const std::optional<ScriptedEventProgram> program =
        programOf(ScriptedEventScope::Map, "", {chunk}, modErrors);
    REQUIRE(modErrors.empty());
    CerrCapture capture;
    fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
    CHECK_FALSE(contains(capture.text.str(), "evt.HasFollower"));
    fixture.eventRuntime.executeEventById(program, std::nullopt, 2, fixture.runtimeState, &fixture.party);
    CHECK(contains(capture.text.str(), "evt.AddFollower(7200): not the mod's npcs (its own range or a required mod's)"));
}

TEST_CASE("modder report: evt.MoveToMap takes the map name 9th or 5th and last, and refuses it elsewhere")
{
    const auto move = [](const std::string &call)
    {
        PartyFixture fixture;
        std::string error;
        std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
            eventSupportText() + "\nRegisterEvent(1, 'Move', function() " + call + " end)\n", "@maps/out09.lua",
            ScriptedEventScope::Map, error);
        REQUIRE_MESSAGE(program.has_value(), error);
        CerrCapture capture;
        fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
        std::optional<std::string> mapName;

        if (fixture.runtimeState.pendingMapMove)
        {
            mapName = fixture.runtimeState.pendingMapMove->mapName.value_or("(this map)");
        }
        else if (fixture.runtimeState.pendingDialogueContext
            && fixture.runtimeState.pendingDialogueContext->transitionMapMove)
        {
            mapName = fixture.runtimeState.pendingDialogueContext->transitionMapMove->mapName.value_or("(this map)");
        }

        return std::make_pair(mapName, capture.text.str());
    };

    CHECK(move("evt.MoveToMap(1, 2, 3, 0, 0, 0, 0, 0, 'out02.odm')").first == std::optional<std::string>("out02.odm"));
    CHECK(move("evt.MoveToMap(1, 2, 3, 0, 'out02.odm')").first == std::optional<std::string>("out02.odm"));
    CHECK(move("evt.MoveToMap(1, 2, 3, 0, 'out02.odm', nil)").first == std::optional<std::string>("out02.odm"));
    CHECK(move("evt.MoveToMap(1, 2, 3, 0, 0, 0, 0, 0, 'out02.odm', {direct = true})").first
        == std::optional<std::string>("out02.odm"));
    CHECK(move("evt.MoveToMap(1, 2, 3, 512)").first == std::optional<std::string>("(this map)"));

    // A game script's misplaced name is an error too, never a move on this map.
    for (const char *pCall : {"evt.MoveToMap(1, 2, 3, 'out02.odm')", "evt.MoveToMap(1, 2, 3, 0, 'out02.odm', 0)",
             "evt.MoveToMap(1, 2, 3, 0, 0, 'out02.odm', 0, 0)", "evt.MoveToMap(1, 2, 3, 0, 0, 0, 0, 0, 0, 'out02.odm')"})
    {
        CAPTURE(pCall);
        const auto [mapName, logged] = move(pCall);
        CHECK_FALSE(mapName.has_value());
        CHECK(contains(logged, "evt.MoveToMap: argument "));
        CHECK(contains(logged, "the map name goes 9th"));
    }
}

TEST_CASE("modder report: a map addition's hint translates through its mod's catalogue under its context")
{
    std::string error;
    const std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(
        "- {id: ferry, add: entrance, decoration: dec04, at: [0, 0, 0], hint: Ferry, to: {house: 2}}\n"
        "- {id: raft, add: entrance, decoration: dec04, at: [10, 0, 0], hint: Ferry, to: {house: 3}}\n",
        error);
    REQUIRE_MESSAGE(additions, error);
    ContentModMapAdditionSet set;
    set.mod = "crimson";
    set.additions = *additions;
    set.map = "out09.odm";
    std::vector<ContentModMapAdditionSet> sets = {set};
    REQUIRE(numberContentModMapAdditions(sets).empty());
    const std::string lua = contentModMapAdditionsLua(sets, 20);

    // One English text, two contexts: each addition its own translation.
    ModCatalogFixture catalogues({{"crimson",
        "msgctxt \"map_addition:out09/ferry.hint\"\nmsgid \"Ferry\"\nmsgstr \"Prevoz\"\n\n"
        "msgctxt \"map_addition:out09/raft.hint\"\nmsgid \"Ferry\"\nmsgstr \"Vor\"\n"}});
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\n" + lua, "@maps/out09.lua", ScriptedEventScope::Map, error);
    REQUIRE_MESSAGE(program.has_value(), error);
    const uint16_t ferry = sets[0].eventIds[0];
    const uint16_t raft = sets[0].eventIds[1];
    CHECK(program->eventOwner(ferry) == "crimson");
    CHECK(program->getHint(ferry) == std::optional<std::string>("Prevoz"));
    CHECK(program->summarizeEvent(ferry) == std::optional<std::string>("Prevoz"));
    CHECK(program->getHint(raft) == std::optional<std::string>("Vor"));

    // The language switched back: the same program shows the English (translated when shown, not when loaded).
    OpenYAMM::Engine::activateLanguage(catalogues.fs, OpenYAMM::Engine::EnglishLanguageId);
    CHECK(program->getHint(ferry) == std::optional<std::string>("Ferry"));
}

TEST_CASE("modder report: the entrance dialog names a mod's map in the interface language")
{
    ModCatalogFixture catalogues(
        {{"isle", "msgctxt \"map:bloodmoonisle.name\"\nmsgid \"Bloodmoon Isle\"\nmsgstr \"Ostrov krvaveho mesice\"\n"}},
        {{"map:bloodmoonisle.name", "isle"}});
    std::vector<MapStatsEntry> maps(2);
    maps[0].id = 1;
    maps[0].name = "Evenmorn Island";
    maps[0].fileName = "out09.odm";
    maps[1].id = 2;
    maps[1].name = "Bloodmoon Isle";
    maps[1].fileName = "bloodmoonisle.odm";

    EventRuntimeState state;
    EventRuntimeState::PendingDialogueContext context = {};
    context.kind = DialogueContextKind::MapTransition;
    EventRuntimeState::PendingMapMove destination = {};
    destination.mapName = "bloodmoonisle.odm";
    context.transitionMapMove = destination;
    state.pendingDialogueContext = context;

    const EventDialogContent dialog = buildEventDialogContent(state, 0, true, nullptr, nullptr, nullptr, nullptr,
        nullptr, &maps[0], &maps, nullptr, nullptr, 0.0f);
    CHECK(dialog.title == "Ostrov krvaveho mesice");
    REQUIRE_FALSE(dialog.lines.empty());
    CHECK(contains(dialog.lines.front(), "Ostrov krvaveho mesice"));
}

TEST_CASE("modder report: an outdoor map without a navigation row has the classic edge scaled to its grid")
{
    static_assert(OutdoorMapData::partyBoundsForSide(OutdoorMapData::TerrainWidth) == 23143);
    CHECK(OutdoorMapData::partyBoundsForSide(160) == 28928);
    CHECK(OutdoorMapData::partyBoundsForSide(64) == 11571);

    // The loader gives the loaded map its default, which every consumer reads (MapAssetInfo::map); a row's bounds
    // stay as they are.
    {
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(std::filesystem::path(OPENYAMM_SOURCE_DIR),
            std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm7"));
        GameDataLoader loader;
        REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
        const MapStatsEntry *pEvenmorn = loader.getMapStats().findByFileName("out09.odm");
        REQUIRE(pEvenmorn != nullptr);
        REQUIRE(pEvenmorn->outdoorBounds.enabled);
        MapStatsEntry rowless = *pEvenmorn;
        rowless.outdoorBounds = {};
        const std::optional<MapAssetInfo> loaded = MapAssetLoader().load(assetFileSystem, rowless,
            loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay);
        REQUIRE(loaded);
        REQUIRE(loaded->outdoorMapData);
        CHECK(loaded->map.outdoorBounds.enabled);
        CHECK(loaded->map.outdoorBounds.minX == -23143);
        CHECK(loaded->map.outdoorBounds.maxX == 23143);
        CHECK(loaded->map.outdoorBounds.minY == -23143);
        CHECK(loaded->map.outdoorBounds.maxY == 23143);

        MapStatsEntry narrow = *pEvenmorn;
        narrow.outdoorBounds = {true, -1000, 2000, -3000, 4000};
        const std::optional<MapAssetInfo> kept = MapAssetLoader().load(assetFileSystem, narrow,
            loader.getMonsterTable(), loader.getObjectTable(), MapLoadPurpose::HeadlessGameplay);
        REQUIRE(kept);
        CHECK(kept->map.outdoorBounds.maxX == 2000);
        CHECK(kept->map.outdoorBounds.minY == -3000);
    }

    // The rule reproduces the data: every map_navigation row of the shipped worlds bounds its map the same way.
    for (const char *pTable : {"assets_dev/engine/data_tables/map_navigation.txt",
             "assets_dev/worlds/hesper/data_tables/map_navigation.txt"})
    {
        std::istringstream rows(readFile(sourcePath(pTable)));

        for (std::string row; std::getline(rows, row);)
        {
            if (row.empty() || row[0] == '/' || row[0] == '#')
            {
                continue;
            }

            std::istringstream cells(row);
            std::string file;
            int minX = 0;
            int maxX = 0;
            cells >> file >> minX >> maxX;
            CAPTURE(file);
            CHECK(-minX == maxX);
            CHECK((maxX == OutdoorMapData::partyBoundsForSide(128) || maxX == OutdoorMapData::partyBoundsForSide(160)));
        }
    }
}
