#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/Localization.h"
#include "engine/ModTextCatalogs.h"
#include "engine/scripting/LuaStateOwner.h"
#include "game/content/ContentModManifest.h"
#include "game/data/MapScriptSources.h"
#include "game/events/EventRuntime.h"
#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/party/Party.h"

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <memory>
#include <optional>
#include <regex>
#include <set>
#include <sstream>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string readSourceFile(const char *pRelativePath)
{
    std::ifstream stream(std::filesystem::path(OPENYAMM_SOURCE_DIR) / pRelativePath, std::ios::binary);
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

const std::string &eventSupportText()
{
    static const std::string Text = readSourceFile("assets_dev/engine/scripts/common/event_support.lua");
    return Text;
}

// Captures std::cerr for its lifetime.
struct CerrCapture
{
    std::ostringstream text;
    std::streambuf *pPrevious = std::cerr.rdbuf(text.rdbuf());

    ~CerrCapture()
    {
        std::cerr.rdbuf(pPrevious);
    }
};

std::shared_ptr<const ModLuaOwner> ownerOf(const std::string &modId, uint32_t qbitsBegin = 0, uint32_t qbitsEnd = 0)
{
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>();
    owner->modId = modId;

    if (qbitsBegin != 0)
    {
        owner->ownedRanges["qbits"].emplace_back(qbitsBegin, qbitsEnd);
    }

    return owner;
}

ModLuaChunk chunkOf(const std::shared_ptr<const ModLuaOwner> &owner, const std::string &path, const std::string &text,
    bool ownMap = false)
{
    ModLuaChunk chunk;
    chunk.owner = owner;
    chunk.path = path;
    chunk.text = text;
    chunk.ownMap = ownMap;
    return chunk;
}

// The support library and `gameText`, then the mods' chunks, as the game reads a map's or the global program.
std::optional<ScriptedEventProgram> programOf(ScriptedEventScope scope, const std::string &gameText,
    const std::vector<ModLuaChunk> &chunks, std::vector<std::string> &modErrors)
{
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\n" + gameText, scope == ScriptedEventScope::Map ? "@maps/modlua.lua" : "@Global.lua",
        scope, chunks, error, modErrors);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    return program;
}

bool contains(const std::vector<std::string> &lines, const std::string &text)
{
    return std::any_of(lines.begin(), lines.end(),
        [&text](const std::string &line) { return line.find(text) != std::string::npos; });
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
        runtimeState.mapFileName = "modlua.odm";
    }

    Party party;
    EventRuntimeState runtimeState = {};
    EventRuntime eventRuntime = {};
};

int appendDumpedChunk(lua_State *, const void *pData, size_t size, void *pUserData)
{
    static_cast<std::string *>(pUserData)->append(static_cast<const char *>(pData), size);
    return 0;
}
}

TEST_CASE("mod lua api contract reads and names the game's functions")
{
    const ModLuaApi &api = modLuaApi();
    REQUIRE_FALSE(api.entries.empty());
    CHECK(api.version == std::to_string(ContentModApiMajor) + "." + std::to_string(ContentModApiMinor));
    CHECK(api.find("evt.StatusText") != nullptr);
    CHECK(api.find("evt.Cmp") == nullptr);
    CHECK(api.find("load") == nullptr);

    // Every evt function of the contract is one the game registers, and every other name one the support library
    // defines (or the mod API's own, __modapi).
    const std::string runtime = readSourceFile("game/events/EventRuntime.cpp");
    std::set<std::string> registered;
    const std::regex registration("registerLuaFunction\\(pLuaState, \"([A-Za-z_0-9]+)\"");

    for (std::sregex_iterator match(runtime.begin(), runtime.end(), registration), end; match != end; ++match)
    {
        registered.insert((*match)[1].str());
    }

    for (const ModLuaApiEntry &entry : api.entries)
    {
        if (entry.implementation.starts_with("evt."))
        {
            CHECK_MESSAGE(registered.contains(entry.implementation.substr(4)), entry.name);
        }
        else if (!entry.implementation.starts_with("__modapi.") && entry.implementation != "tr")
        {
            CHECK_MESSAGE(eventSupportText().find("\n" + entry.implementation + " = ") != std::string::npos,
                entry.name);
        }
    }

    const std::string reference = modLuaApiReference();
    CHECK(reference.find("evt.SetQuestBit(qbit: integer)") != std::string::npos);
    CHECK(reference.find("mod.on(event: string, filter: table, handler: function)") != std::string::npos);
}

TEST_CASE("mod lua cannot reach load or _G")
{
    const std::shared_ptr<const ModLuaOwner> owner = ownerOf("isle");
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(owner, "events/probe.lua",
             "assert(load == nil and loadfile == nil and dofile == nil and require == nil and _G == nil)\n"
             "assert(rawset == nil and rawget == nil and setmetatable == nil and getmetatable == nil)\n"
             "assert(os == nil and io == nil and debug == nil and coroutine == nil and collectgarbage == nil)\n"
             "assert(eventSupport == nil and support == nil and __modapi == nil and evt.Cmp == nil)\n"
             "assert(evt.map == nil and evt.meta == nil and string.dump == nil and (''):len() == 0)\n"
             "assert(type(evt.StatusText) == 'function' and DoorAction.Open ~= nil and Gold ~= nil)\n"
             "assert(QBits == nil and Awards == nil and Inventory == nil)\n"),
            chunkOf(owner, "events/write.lua", "evt.StatusText = nil\n"),
            chunkOf(owner, "events/constant.lua", "DoorAction.Open = 7\n")},
        modErrors);
    CHECK_FALSE(contains(modErrors, "probe.lua"));
    CHECK(contains(modErrors, "Mod isle: mods/isle/events/write.lua:1: the mod API's tables are read-only"));
    CHECK(contains(modErrors, "Mod isle: mods/isle/events/constant.lua:1: the mod API's tables are read-only"));
    CHECK(program->modChunks().size() == 1);

    // A precompiled chunk is refused.
    std::string bytecode;
    {
        OpenYAMM::Engine::LuaStateOwner compiler;
        REQUIRE(luaL_loadstring(compiler.state(), "x = 1") == LUA_OK);
        REQUIRE(lua_dump(compiler.state(), appendDumpedChunk, &bytecode, 0) == 0);
    }

    modErrors.clear();
    programOf(ScriptedEventScope::Map, "", {chunkOf(owner, "events/binary.lua", bytecode)}, modErrors);
    CHECK(contains(modErrors, "binary"));
}

TEST_CASE("mod lua isolation between two mods")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map,
        // The game's own handler sees none of the mods' globals.
        "RegisterEvent(100, 'Game', function() if secret ~= nil then evt.SetMapVar('leak', 1) end end)\n",
        {chunkOf(ownerOf("isle"), "events/a.lua",
             "secret = 'isle'\n"
             "function helper() return 1 end\n"
             "RegisterEvent(1, 'Isle', function() if secret == 'isle' then mod.mapSet('saw_own', helper()) end end)\n"),
            chunkOf(ownerOf("cove"), "events/b.lua",
                "RegisterEvent(2, 'Cove', function()\n"
                "    if secret == nil and helper == nil then mod.mapSet('alone', 1) end\n"
                "end)\n"
                // Taking the isle's event number is refused.
                "RegisterEvent(1, 'Steal', function() end)\n")},
        modErrors);
    CHECK(contains(modErrors, "Mod cove: mods/cove/events/b.lua:4: RegisterEvent: event 1 is already registered"));
    // The failing chunk is left out whole: its event 2 too.
    CHECK_FALSE(program->hasEvent(2));
    CHECK(program->hasEvent(1));
    CHECK(program->eventOwner(1) == "isle");
    CHECK(program->eventOwner(100).empty());

    const std::optional<ScriptedEventProgram> second = programOf(ScriptedEventScope::Map,
        "RegisterEvent(100, 'Game', function() if secret ~= nil then evt.SetMapVar('leak', 1) end end)\n",
        {chunkOf(ownerOf("isle"), "events/a.lua",
             "secret = 'isle'\n"
             "function helper() return 1 end\n"
             "RegisterEvent(1, 'Isle', function() if secret == 'isle' then mod.mapSet('saw_own', helper()) end end)\n"),
            chunkOf(ownerOf("cove"), "events/b.lua",
                "RegisterEvent(2, 'Cove', function()\n"
                "    if secret == nil and helper == nil then mod.mapSet('alone', 1) end\n"
                "end)\n")},
        modErrors);
    REQUIRE(fixture.eventRuntime.executeEventById(second, std::nullopt, 1, fixture.runtimeState, &fixture.party));
    REQUIRE(fixture.eventRuntime.executeEventById(second, std::nullopt, 2, fixture.runtimeState, &fixture.party));
    REQUIRE(fixture.eventRuntime.executeEventById(second, std::nullopt, 100, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:saw_own"));
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:cove:alone"));
    CHECK_FALSE(fixture.runtimeState.namedMapVars.contains("leak"));
}

TEST_CASE("mod lua allowlist enforced")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    // At the top level: an action, and a query.
    programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/top.lua", "evt.StatusText('now')\n"),
            chunkOf(ownerOf("cove"), "events/query.lua", "local seen = evt.HasQuestBit(1)\n"),
            chunkOf(ownerOf("bay"), "events/global_only.lua", "RegisterGlobalEvent(61001, 'Topic', function() end)\n"),
            chunkOf(ownerOf("reef"), "events/metadata.lua", "SetMapMetadata({onLoad = {1}})\n")},
        modErrors);
    CHECK(contains(modErrors, "mods/isle/events/top.lua:1: evt.StatusText changes the game, in a handler only"));
    CHECK(contains(modErrors, "mods/cove/events/query.lua:1: evt.HasQuestBit reads the game, in a handler or a "
                              "predicate only"));
    CHECK(contains(modErrors, "mods/bay/events/global_only.lua:1: RegisterGlobalEvent is for a global script"));
    CHECK(contains(modErrors, "mods/reef/events/metadata.lua:1: SetMapMetadata is for the script of a map the mod "
                              "adds"));

    // In a handler: a function outside the contract, and registering.
    modErrors.clear();
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/handler.lua",
            "RegisterEvent(1, 'Cmp', function()\n"
            "    evt.Cmp(16, 1)\n"
            "end)\n"
            "RegisterEvent(2, 'Late', function()\n"
            "    RegisterEvent(3, 'Late', function() end)\n"
            "end)\n"
            "RegisterEvent(4, 'Fine', function() mod.mapSet('fine', 1) end)\n")},
        modErrors);
    CHECK(modErrors.empty());

    CerrCapture capture;
    fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 2, fixture.runtimeState, &fixture.party);
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 4, fixture.runtimeState, &fixture.party));
    const std::string logged = capture.text.str();
    // Logged once with the mod and the line; the handler is off after.
    const size_t first = logged.find("Mod isle: mods/isle/events/handler.lua:2: ");
    REQUIRE(first != std::string::npos);
    CHECK(logged.find("Mod isle: mods/isle/events/handler.lua:2: ", first + 1) == std::string::npos);
    CHECK(logged.find("Mod isle: mods/isle/events/handler.lua:5: RegisterEvent registers, at a script's top level "
                      "only") != std::string::npos);
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:fine"));
}

TEST_CASE("mod lua caps: memory, queue and instructions")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/caps.lua",
            "RegisterEvent(1, 'Hoard', function()\n"
            "    local hoard = {}\n"
            "    for index = 1, 10000000 do hoard[index] = string.rep('x', 1000) .. index end\n"
            "end)\n"
            "RegisterEvent(2, 'Chatter', function()\n"
            "    for index = 1, 100 do evt.StatusText('Line') end\n"
            "end)\n"
            "RegisterEvent(3, 'Endless', function()\n"
            "    while true do end\n"
            "end)\n"
            "RegisterEvent(4, 'Fine', function() mod.mapSet('fine', 1) end)\n")},
        modErrors);
    REQUIRE(modErrors.empty());

    CerrCapture capture;
    fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 2, fixture.runtimeState, &fixture.party);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 3, fixture.runtimeState, &fixture.party);
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 4, fixture.runtimeState, &fixture.party));
    const std::string logged = capture.text.str();
    CHECK(logged.find("Mod isle: mods/isle/events/caps.lua:1: ran past its memory cap") != std::string::npos);
    CHECK(logged.find("Mod isle: mods/isle/events/caps.lua:6: evt.StatusText: one handler queued more than 64")
        != std::string::npos);
    CHECK(logged.find("Mod isle: mods/isle/events/caps.lua:9: the script ran past its limit") != std::string::npos);
    CHECK(fixture.runtimeState.statusMessages.size() == ModLuaQueueCap);
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:fine"));
}

TEST_CASE("mod lua owned qbits")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> withWrite = std::make_shared<ModLuaOwner>(*ownerOf("cove", 140100, 140199));
    withWrite->ownedRanges["qbits"].emplace_back(5, 5);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle", 140001, 140099), "events/quest.lua",
             "RegisterEvent(1, 'Own', function() evt.SetQuestBit(140001) end)\n"
             "RegisterEvent(2, 'Game', function() evt.SetQuestBit(6) end)\n"
             "RegisterEvent(3, 'Selector', function() SetValue(6 * 65536 + 0x10, 1) end)\n"
             "RegisterEvent(4, 'Read', function() if evt.HasQuestBit(7) then mod.mapSet('read', 1) end end)\n"
             "RegisterEvent(5, 'Award', function() AddValue(Gold, 5) end)\n"),
            chunkOf(withWrite, "events/declared.lua",
                "RegisterEvent(6, 'Declared', function() evt.SetQuestBit(5) end)\n")},
        modErrors);
    REQUIRE(modErrors.empty());
    fixture.party.campaign().setQuestBit(7, true);

    CerrCapture capture;
    for (uint16_t eventId = 1; eventId <= 6; ++eventId)
    {
        fixture.eventRuntime.executeEventById(program, std::nullopt, eventId, fixture.runtimeState, &fixture.party);
    }

    CHECK(fixture.party.campaign().hasQuestBit(140001));
    CHECK_FALSE(fixture.party.campaign().hasQuestBit(6));
    CHECK(fixture.party.campaign().hasQuestBit(5));
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:read"));
    const std::string logged = capture.text.str();
    CHECK(logged.find("mods/isle/events/quest.lua:2: evt.SetQuestBit(6): not the mod's qbits") != std::string::npos);
    CHECK(logged.find("mods/isle/events/quest.lua:3: SetValue: the variable") != std::string::npos);

    // Written by number, refused before the game starts: the game's QBit 6 and not the declared 5.
    const std::vector<std::string> problems = modLuaOwnedWriteProblems(chunkOf(withWrite, "events/scan.lua",
        "-- evt.SetQuestBit(9) in a comment\nevt.SetQuestBit(5)\nevt.ClearQuestBit(6)\nevt.SetQuestBit(140100)\n"));
    REQUIRE(problems.size() == 1);
    CHECK(problems[0].find("mods/cove/events/scan.lua:3: ClearQuestBit(6)") == 0);
}

TEST_CASE("mod lua manifest scripts, writes_qbits and aliases")
{
    const std::string text =
        "format: 2\nid: isle\nname: Isle\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "idRanges:\n  qbits: {begin: 140001, end: 140099}\n  items: {begin: 14001, end: 14099}\n"
        "scripts:\n  - events/global.lua\n  - {file: events/isle.lua, map: Out09.odm}\n"
        "writes_qbits:\n  - {qbit: 230, reason: the shrine's quest of the game}\n"
        "aliases:\n  items: {seal: 14002}\n  qbits: {quest_taken: 140001}\n";
    std::string error;
    const std::optional<ContentModManifest> manifest = parseContentModManifest(text, "isle", error);
    REQUIRE_MESSAGE(manifest.has_value(), error.c_str());
    CHECK(manifest->scripts == std::vector<std::string>{"events/global.lua", "events/isle.lua"});
    CHECK(manifest->scriptMaps == std::vector<std::string>{"", "out09.odm"});
    REQUIRE(manifest->writesQBits.size() == 1);
    CHECK(manifest->writesQBits[0].qbit == 230);

    const std::shared_ptr<const ModLuaOwner> owner = contentModLuaOwner(*manifest, {*manifest});
    CHECK(owner->owns("qbits", 140050));
    CHECK(owner->owns("qbits", 230));
    CHECK_FALSE(owner->owns("qbits", 231));
    CHECK(owner->aliases.at("items/seal") == 14002);

    const ContentModFileReader reader = [](const std::string &, const std::string &path)
    {
        return path.starts_with("events/") ? std::optional<std::string>("") : std::nullopt;
    };
    std::vector<std::string> problems;
    const std::vector<ModLuaChunk> own =
        contentModMapScriptChunks(reader, {*manifest}, "out09.odm", "isle", problems);
    const std::vector<ModLuaChunk> base = contentModMapScriptChunks(reader, {*manifest}, "out09.odm", "", problems);
    REQUIRE(problems.empty());
    REQUIRE(own.size() == 1);
    REQUIRE(base.size() == 1);
    CHECK(own.front().ownMap);
    CHECK_FALSE(base.front().ownMap);

    // A reason is required, and an alias names a number of the mod's own range.
    CHECK_FALSE(parseContentModManifest(text + "  - {qbit: 231}\n", "isle", error));
    const std::string outOfRange = std::regex_replace(text, std::regex("seal: 14002"), "seal: 1");
    CHECK_FALSE(parseContentModManifest(outOfRange, "isle", error));
    CHECK(error.find("aliases.items.seal") != std::string::npos);

    // mod.item, mod.ref and the features.
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(owner, "events/isle.lua",
            "local seal = mod.item('seal')\n"
            "RegisterEvent(1, 'Names', function()\n"
            "    if seal == 14002 and mod.ref('qbits', 'quest_taken') == 140001 and mod.id() == 'isle'\n"
            "        and mod.supports('observers') and mod.supports('observers', 2)\n"
            "        and not mod.supports('observers', 3) and not mod.supports('teleporters') then\n"
            "        mod.mapSet('names', 1)\n"
            "    end\n"
            "end)\n"),
            chunkOf(owner, "events/unknown.lua", "local x = mod.item('crown')\n")},
        modErrors);
    CHECK(contains(modErrors, "mods/isle/events/unknown.lua:1: mod.yml aliases has no items named 'crown'"));
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:names"));
}

TEST_CASE("mod lua two observers deterministic order")
{
    const auto observers = [](const std::string &first, const std::string &second)
    {
        const auto chunk = [](const std::string &modId)
        {
            return chunkOf(ownerOf(modId, 140001, 140099), "events/watch.lua",
                "mod.on('map_enter', {}, function(payload) evt.StatusText('" + modId + "') end)\n"
                "mod.on('monster_killed', {group = 7}, function(payload)\n"
                "    if payload.monster == 5 and payload.byParty then evt.StatusText('" + modId + " kill') end\n"
                "end)\n"
                "mod.on('monster_killed', {group = 8}, function(payload) evt.StatusText('wrong group') end)\n");
        };
        std::vector<std::string> modErrors;
        std::optional<ScriptedEventProgram> program =
            programOf(ScriptedEventScope::Map, "", {chunk(first), chunk(second)}, modErrors);
        REQUIRE(modErrors.empty());
        return program;
    };

    for (const auto &[first, second] : {std::pair<std::string, std::string>{"isle", "cove"}, {"cove", "isle"}})
    {
        PartyFixture fixture;
        const std::optional<ScriptedEventProgram> program = observers(first, second);
        CHECK_FALSE(program->monsterKilledHookEventIds().empty());
        REQUIRE(fixture.eventRuntime.executeOnLoadEvents(program, std::nullopt, fixture.runtimeState, &fixture.party));
        CHECK(fixture.runtimeState.statusMessages == std::vector<std::string>{first, second});

        fixture.runtimeState.statusMessages.clear();
        EventRuntimeState::ActiveHookContext context = {};
        context.kind = EventRuntimeHookKind::MonsterKilled;
        context.monsterId = 5;
        context.group = 7;
        context.byParty = true;
        fixture.runtimeState.activeHookContext = context;
        fixture.eventRuntime.executeHooks(program, std::nullopt, EventRuntimeHookKind::MonsterKilled,
            fixture.runtimeState, &fixture.party);
        CHECK(fixture.runtimeState.statusMessages == std::vector<std::string>{first + " kill", second + " kill"});
    }
}

TEST_CASE("mod lua map_enter payload carries its cause")
{
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/watch.lua",
            // The map's name comes from the world runtime, which this fixture has not: an empty name.
            "mod.on('map_enter', {}, function(payload) evt.StatusText(payload.map .. '|' .. payload.cause) end)\n"
            "mod.on('map_enter', {cause = 'load'}, function(payload) evt.StatusText('loaded') end)\n")},
        modErrors);
    REQUIRE(modErrors.empty());

    for (const char *pCause : {"new_game", "travel", "load"})
    {
        PartyFixture fixture;
        fixture.runtimeState.mapEnterCause = pCause;
        REQUIRE(fixture.eventRuntime.executeOnLoadEvents(program, std::nullopt, fixture.runtimeState, &fixture.party));
        std::vector<std::string> expected = {std::string("|") + pCause};

        if (std::string(pCause) == "load")
        {
            expected.push_back("loaded");
        }

        std::string shown;

        for (const std::string &message : fixture.runtimeState.statusMessages)
        {
            shown += message + "\n";
        }

        CHECK_MESSAGE(fixture.runtimeState.statusMessages == expected, shown);
    }

    // A state that never set it is one the party travelled to.
    CHECK(EventRuntimeState{}.mapEnterCause == "travel");
}

TEST_CASE("mod lua owned player bits and typed questions")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle"));
    owner->ownedRanges["player_bits"].emplace_back(20001, 20020);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(owner, "events/bits.lua",
            "RegisterEvent(1, 'Own', function() evt.ForPlayer(Players.All) SetPlayerBit(PlayerBit(20001)) end)\n"
            "RegisterEvent(2, 'Bare', function() SetPlayerBit(20002) end)\n"
            "RegisterEvent(3, 'Game', function() SetPlayerBit(PlayerBit(59)) end)\n"
            "RegisterEvent(4, 'Crafted', function() SetPlayerBit(20001 * 65536 + 0x10) end)\n"
            "RegisterEvent(5, 'Read', function()\n"
            "    if IsPlayerBitSet(PlayerBit(20001)) and not IsPlayerBitSet(PlayerBit(59)) then\n"
            "        mod.mapSet('read', 1)\n"
            "    end\n"
            "    ClearPlayerBit(PlayerBit(20002))\n"
            "end)\n"
            "RegisterEvent(6, 'Ask', function(step)\n"
            "    if step == 2 then mod.mapSet('right', 1) return end\n"
            "    evt.AskQuestion(6, 1, 0, 2, 'The word?', {'moon'})\n"
            "end)\n")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());

    CerrCapture capture;
    for (uint16_t eventId = 1; eventId <= 5; ++eventId)
    {
        fixture.eventRuntime.executeEventById(program, std::nullopt, eventId, fixture.runtimeState, &fixture.party);
    }

    const Character &member = fixture.party.members().front();
    CHECK(member.playerBits.contains(20001));
    CHECK_FALSE(member.playerBits.contains(20002));
    CHECK_FALSE(member.playerBits.contains(59));
    CHECK_FALSE(fixture.party.campaign().hasQuestBit(20001));
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:isle:read"));
    const std::string logged = capture.text.str();
    CHECK(logged.find("mods/isle/events/bits.lua:3: SetPlayerBit(59): not the mod's player_bits") != std::string::npos);
    CHECK(logged.find("mods/isle/events/bits.lua:4: SetPlayerBit(") != std::string::npos);

    // The question waits for a typed answer.
    fixture.eventRuntime.executeEventById(program, std::nullopt, 6, fixture.runtimeState, &fixture.party);
    CHECK(fixture.runtimeState.pendingInputPrompt.has_value());

    // Written by number, refused before the game starts.
    const std::vector<std::string> problems = modLuaOwnedWriteProblems(chunkOf(owner, "events/scan.lua",
        "SetPlayerBit(PlayerBit(20003))\nClearPlayerBit(PlayerBit(59))\nSetPlayerBit(70)\n"));
    REQUIRE(problems.size() == 2);
    CHECK(problems[0].find("mods/isle/events/scan.lua:2: ClearPlayerBit(59) writes a player bit") == 0);
    CHECK(problems[1].find("mods/isle/events/scan.lua:3: SetPlayerBit(70)") == 0);
}

TEST_CASE("mod lua predicate has no side effects")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle", 140001, 140099));
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61099);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Global, "",
        {chunkOf(owner, "events/topics.lua",
            "RegisterGlobalEvent(61001, 'Ask', function() evt.SetMessage('Answer') end)\n"
            "RegisterCanShowTopic(61001, function() return evt.HasQuestBit(140001) end)\n"
            "RegisterGlobalEvent(61002, 'Loud', function() end)\n"
            "RegisterCanShowTopic(61002, function() evt.StatusText('side effect') return true end)\n"
            "mod.on('dialogue_topic', {topic = 61001}, function(payload) mod.mapSet('asked', payload.topic) end)\n"),
            chunkOf(owner, "events/outside.lua", "RegisterGlobalEvent(5, 'Not mine', function() end)\n")},
        modErrors);
    CHECK(contains(modErrors, "RegisterGlobalEvent: 5 is not in the mod's npc_topics range"));

    CHECK_FALSE(fixture.eventRuntime.canShowTopic(program, 61001, fixture.runtimeState, &fixture.party));
    fixture.party.campaign().setQuestBit(140001, true);
    CHECK(fixture.eventRuntime.canShowTopic(program, 61001, fixture.runtimeState, &fixture.party));

    CerrCapture capture;
    CHECK_FALSE(fixture.eventRuntime.canShowTopic(program, 61002, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.statusMessages.empty());
    CHECK(capture.text.str().find("mods/isle/events/topics.lua:4: evt.StatusText changes the game, in a handler "
                                  "only") != std::string::npos);

    REQUIRE(fixture.eventRuntime.executeNpcTopicEventById(std::nullopt, program, 61001, fixture.runtimeState,
        &fixture.party));
    CHECK(fixture.runtimeState.namedMapVars["mod:isle:asked"] == 61001);
}

TEST_CASE("mod lua tr translates through the mod's own catalogue")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("openyamm_modlua_" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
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
    write(root / "mods" / "isle" / "languages" / "ts" / "text" / "mod.po",
        "msgid \"Seal\"\nmsgstr \"Pecet ostrova\"\n\nmsgid \"{count} seals\"\nmsgstr \"{count} peceti\"\n");
    write(root / "mods" / "cove" / "languages" / "ts" / "text" / "mod.po", "msgid \"Seal\"\nmsgstr \"Znak zatoky\"\n");

    {
        AssetFileSystem fs;
        InstalledContentOptions options;
        options.languageId = "ts";
        options.modsRoot = root / "mods";
        REQUIRE(fs.initialize(root, assets, AssetScaleTier::X1, createUniformAssetScaleProfile(AssetScaleTier::X1),
            "mm7", options));
        const std::vector<std::string> catalogue = {modTextCatalogPath("ts")};
        REQUIRE(fs.setPrivateMods({{"isle", catalogue, {}}, {"cove", catalogue, {}}}));
        REQUIRE(activateLanguage(fs, "ts"));
        setModTexts({{"isle", ""}, {"cove", ""}}, {});

        PartyFixture fixture;
        std::vector<std::string> modErrors;
        const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map,
            "RegisterEvent(100, 'Seal', function() evt.StatusText('Seal') end)\n",
            {chunkOf(ownerOf("isle"), "events/a.lua",
                 "RegisterEvent(1, 'Seal', function()\n"
                 "    evt.StatusText('Seal')\n"
                 "    evt.StatusText(tr('{count} seals', {count = 3}))\n"
                 "end)\n"),
                chunkOf(ownerOf("cove"), "events/b.lua",
                    "RegisterEvent(2, 'Seal', function() evt.StatusText('Seal') end)\n")},
            modErrors);
        REQUIRE(modErrors.empty());

        for (const uint16_t eventId : {1, 2, 100})
        {
            REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, eventId, fixture.runtimeState,
                &fixture.party));
        }

        CHECK(fixture.runtimeState.statusMessages
            == std::vector<std::string>{"Pecet ostrova", "3 peceti", "Znak zatoky", "Pecet hry"});
        // An event's title too.
        CHECK(program->summarizeEvent(1) == std::optional<std::string>("Pecet ostrova"));
        CHECK(program->summarizeEvent(2) == std::optional<std::string>("Znak zatoky"));
        CHECK(program->summarizeEvent(100) == std::optional<std::string>("Pecet hry"));

        setModTexts({}, {});
        activateLanguage(fs, EnglishLanguageId);
    }

    std::error_code error;
    std::filesystem::remove_all(root, error);
}

TEST_CASE("mod lua NPC actions check computed ownership and persist dialogue changes")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle"));
    owner->ownedRanges["npcs"].emplace_back(5100, 5109);
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61009);
    std::vector<std::string> errors;
    const ModLuaChunk script = chunkOf(owner, "events/npc.lua", R"lua(
RegisterEvent(10, nil, function()
    assert(mod.supports("npc_dialogue", 1) and not mod.supports("npc_dialogue", 2))
    local foreign = 1
    assert(not pcall(evt.MoveNPC, foreign, 2))
    assert(not pcall(evt.SpeakNPC, foreign))
    assert(not pcall(evt.SetNPCGreeting, foreign, 3))
    assert(not pcall(evt.SetNPCTopic, foreign, 0, 61001))
    assert(not pcall(evt.SetNPCTopic, 5100, 6, 61001))
    assert(not pcall(evt.SetNPCTopic, 5100, 0, foreign))
    assert(not pcall(evt.MoveNPC, 5100, -1))
    evt.MoveNPC(5100, 2121)
    evt.SetNPCGreeting(5100, 23)
    evt.SetNPCTopic(5100, 5, 61001)
    evt.SetNPCTopic(5100, 0, 0)
    evt.SpeakNPC(5100)
end)
)lua");
    CHECK(modLuaOwnedWriteProblems(script).empty());
    CHECK(modLuaOwnedWriteProblems(chunkOf(owner, "test.lua", "evt.SpeakNPC(1)\nevt.MoveNPC(1, 0)")).size() == 2);
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "", {script}, errors);
    REQUIRE(errors.empty());
    fixture.eventRuntime.executeEventById(program, std::nullopt, 10, fixture.runtimeState, &fixture.party);
    REQUIRE(fixture.runtimeState.pendingDialogueContext.has_value());
    CHECK(fixture.runtimeState.pendingDialogueContext->sourceId == 5100);

    PartyFixture loaded;
    loaded.party.campaign().restoreSnapshot(fixture.party.campaign().snapshot());
    loaded.party.campaign().applyNpcStateTo(loaded.runtimeState);
    CHECK(loaded.runtimeState.npcGreetingOverrides.at(5100) == 23);
    CHECK(loaded.runtimeState.npcHouseOverrides.at(5100) == 2121);
    CHECK(loaded.runtimeState.npcTopicOverrides.at(5100).at(5) == 61001);
    CHECK(loaded.runtimeState.npcTopicOverrides.at(5100).at(0) == 0);
}

TEST_CASE("mod lua map timers require a free event and only the owner can control the schedule")
{
    PartyFixture fixture;
    std::vector<std::string> errors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map,
        "RegisterMapTimerEvent(5, 120, function() end)\nRegisterEvent(6, 'Name only', nil)\n"
        "SetMapMetadata({onLeave={11}})\n",
        {chunkOf(ownerOf("isle"), "events/time.lua", R"lua(
assert(not pcall(RegisterMapTimerEvent, 5, 30, function() end))
assert(not pcall(RegisterMapTimerEvent, 6, 30, function() end))
assert(not pcall(RegisterMapTimerEvent, 11, 30, function() end))
assert(not pcall(RegisterMapTimerEvent, 7, 0, function() end))
assert(not pcall(RegisterMapTimerEvent, 7, 60, function() end, nil, nil, -1))
RegisterMapTimerEvent(7, 90, function() evt.StopTimer(7) end, "Bell", "Ring", 15)
RegisterMapTimerEvent(10, 120, function() end)
RegisterMapOnLoadEvent(8, nil, function()
    assert(not pcall(evt.StartTimer, 5))
    assert(not pcall(evt.StopTimer, 10))
    assert(not pcall(evt.StartTimer, 7, -1))
    assert(not pcall(evt.StopTimer, 8))
    evt.StartTimer(7, 60)
end)
)lua"),
            chunkOf(ownerOf("cove"), "events/other.lua", R"lua(
RegisterEvent(9, nil, function()
    assert(not pcall(evt.StopTimer, 7))
    assert(not pcall(evt.StartTimer, 7))
    mod.mapSet("checked", 1)
end)
)lua")}, errors);
    REQUIRE(errors.empty());
    CHECK(program->onLoadEventIds() == std::vector<uint16_t>{8});
    REQUIRE(program->timerTriggers().size() == 3);
    CHECK(program->timerTriggers()[1].intervalGameMinutes == 1.5);
    CHECK(program->timerTriggers()[1].initialDelayGameMinutes == 0.25);

    const std::optional<ScriptedEventProgram> global = programOf(ScriptedEventScope::Global,
        "RegisterGlobalTimerEvent(10, 90, function() end)", {}, errors);
    REQUIRE(errors.empty());

    for (uint16_t event : {8, 7, 9})
    {
        fixture.eventRuntime.executeEventById(program, global, event, fixture.runtimeState, &fixture.party);
    }

    CHECK(fixture.runtimeState.namedMapVars.contains("mod:cove:checked"));
    REQUIRE(fixture.runtimeState.timerControls.size() == 2);
    CHECK(fixture.runtimeState.timerControls.front().start);
    CHECK(fixture.runtimeState.timerControls.front().delayGameMinutes == 1.0);
    CHECK_FALSE(fixture.runtimeState.timerControls.back().start);
}

TEST_CASE("mod lua flag writes require the map owner and explicit summons charge per monster")
{
    PartyFixture fixture;
    std::vector<std::string> errors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "maps/isle.lua", R"lua(
RegisterEvent(1, nil, function()
    assert(not pcall(evt.SetChestBit, -1, ChestFlag.Opened, true))
    assert(not pcall(evt.SetMonsterBit, 1, 0xffffffff, true))
    evt.SetMonsterBit(2, MonsterBits.Invisible, true)
    evt.SetChestBit(0, ChestFlag.Trapped, 0)
end)
)lua", true),
            chunkOf(ownerOf("cove"), "events/other.lua", R"lua(
RegisterEvent(2, nil, function()
    assert(not pcall(evt.SetMonsterBit, 2, MonsterBits.Hostile, true))
    assert(not pcall(evt.SetChestBit, 0, ChestFlag.Opened, true))
    assert(not pcall(evt.SummonMonstersById, {monster=65537}))
    assert(not pcall(evt.SummonMonstersById, {monster=1, count=-1}))
    assert(not pcall(evt.SummonMonstersById, {monster=1, mm9={}}))
    assert(not pcall(evt.SummonMonstersById, {monster=1, x=0/0}))
    local n, actors = evt.SummonMonstersById{monster=1, count=64}
    assert(n == 0 and #actors == 0)
    assert(not pcall(evt.SummonMonstersById, {monster=1}))
    mod.mapSet("checked", 1)
end)
)lua")}, errors);
    REQUIRE(errors.empty());
    fixture.eventRuntime.executeEventById(program, std::nullopt, 1, fixture.runtimeState, &fixture.party);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 2, fixture.runtimeState, &fixture.party);
    CHECK(fixture.runtimeState.actorSetMasks.at(2) == 0x10000);
    CHECK(fixture.runtimeState.chestClearMasks.at(0) == 1);
    CHECK(fixture.runtimeState.namedMapVars.contains("mod:cove:checked"));
}
