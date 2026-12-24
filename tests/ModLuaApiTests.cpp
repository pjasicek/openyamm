#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/Localization.h"
#include "engine/ModTextCatalogs.h"
#include "engine/scripting/LuaStateOwner.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModSelection.h"
#include "game/data/MapScriptSources.h"
#include "game/events/EventRuntime.h"
#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/PartySpellTestHarness.h"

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
            "        and not mod.supports('observers', 5) and not mod.supports('teleporters') then\n"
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

TEST_CASE("mod lua topic predicate gives the topic its title")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle", 140001, 140099));
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61099);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Global, "",
        {chunkOf(owner, "events/topics.lua",
            "assert(mod.supports('npc_dialogue', 2) and mod.supports('party', 3))\n"
            "RegisterCanShowTopic(61001, function() return true, tr('Pay {gold}g', {gold = evt.QuestGold(400)}) end)\n"
            "RegisterCanShowTopic(61002, function() return true end)\n"
            "RegisterCanShowTopic(61003, function() return true, ' \\n ' end)\n"
            "RegisterCanShowTopic(61004, function() return true, 'Zapla\\u{165}\\nhned' end)\n"
            "RegisterCanShowTopic(61005, function() return false, 'Hidden' end)\n"
            "RegisterCanShowTopic(61006, function() return true, 7 end)\n")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), (modErrors.empty() ? "" : modErrors.front()));
    const auto title = [&](uint16_t topicId)
    {
        std::string text = "unset";
        const bool shown = fixture.eventRuntime.canShowTopic(
            program, topicId, fixture.runtimeState, &fixture.party, nullptr, &text);
        return (shown ? "shown:" : "hidden:") + text;
    };
    // Standard pays the quest's gold as it is.
    CHECK(title(61001) == "shown:Pay 400g");
    CHECK(title(61002) == "shown:");
    CHECK(title(61003) == "shown:");
    CHECK(title(61004) == "shown:Zapla\u0165 hned");
    CHECK(title(61005) == "hidden:Hidden");
    CHECK(title(61006) == "shown:");
}

TEST_CASE("mod lua maps go by their file name, and a filter on another kind of name never runs")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/watch.lua",
            "assert(mod.supports('observers', 4))\n"
            "mod.on('map_enter', {map = 'ModLua.ODM'}, function(e)\n"
            "    evt.StatusText(e.map .. '|' .. evt.GetCurrentMapName())\n"
            "end)\n"
            "mod.on('map_enter', {map = 'other.blv'}, function() evt.StatusText('elsewhere') end)\n"),
            chunkOf(ownerOf("cove"), "events/shown.lua",
                "mod.on('map_leave', {map = 'Amber Island'}, function() end)\n"),
            chunkOf(ownerOf("reef"), "events/hit.lua",
                "mod.modify('damage', {map = 'Amber Island'}, function() end)\n")},
        modErrors);
    // Said in the log and by mod check; the mod is not turned off for it.
    CHECK(modErrors.empty());
    REQUIRE(fixture.eventRuntime.executeOnLoadEvents(program, std::nullopt, fixture.runtimeState, &fixture.party));
    REQUIRE(fixture.runtimeState.statusMessages.size() == 1);
    CHECK(fixture.runtimeState.statusMessages.front() == "modlua.odm|modlua.odm");
}

TEST_CASE("mod lua damage modifier sees the target's hit points")
{
    PartyFixture fixture;
    std::vector<std::string> errors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/yield.lua",
            "assert(mod.supports('combat', 2))\n"
            "mod.modify('damage', {targetMonster = 42}, function(hit)\n"
            "    local least = hit.maxHp // 10\n"
            "    if hit.hpBefore - hit.amount < least then return hit.hpBefore - least end\n"
            "end)\n"
            "mod.on('damage_applied', {targetMonster = 42}, function(hit)\n"
            "    mod.set('left', hit.hpAfter * 1000 + hit.maxHp)\n"
            "end)\n")}, errors);
    REQUIRE_MESSAGE(errors.empty(), (errors.empty() ? "" : errors.front()));
    EventRuntimeState::ActiveHookContext &context = fixture.runtimeState.activeHookContext.emplace();
    context.kind = EventRuntimeHookKind::ModGameplay;
    ModGameplayEvent &hit = context.gameplay;
    hit.byParty = true;
    hit.monster = 42;
    hit.hpBefore = 50;
    hit.maxHp = 200;
    hit.amount = hit.originalAmount = 80;
    REQUIRE(fixture.eventRuntime.executeHooks(
        program, std::nullopt, context.kind, fixture.runtimeState, &fixture.party));
    CHECK(context.damageOverride == 30);
    context.damageOverride.reset();
    hit.hook = ModHook::DamageApplied;
    hit.hpAfter = 20;
    REQUIRE(fixture.eventRuntime.executeHooks(
        program, std::nullopt, context.kind, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.namedGlobalVars["mod:isle:left"] == 20200);
}

TEST_CASE("mod lua map_enter payload carries its cause")
{
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "events/watch.lua",
            "mod.on('map_enter', {}, function(payload) evt.StatusText(payload.map .. '|' .. payload.cause) end)\n"
            "mod.on('map_enter', {cause = 'load'}, function(payload) evt.StatusText('loaded') end)\n")},
        modErrors);
    REQUIRE(modErrors.empty());

    for (const char *pCause : {"new_game", "travel", "load"})
    {
        PartyFixture fixture;
        fixture.runtimeState.mapEnterCause = pCause;
        REQUIRE(fixture.eventRuntime.executeOnLoadEvents(program, std::nullopt, fixture.runtimeState, &fixture.party));
        std::vector<std::string> expected = {std::string("modlua.odm|") + pCause};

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
    assert(mod.supports("npc_dialogue", 1) and not mod.supports("npc_dialogue", 3))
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
    assert(mod.supports("map_objects", 2))
    assert(not pcall(evt.DamageMonstersInBox, -1, 0, 0, 0, 1, 1, 1, 10))
    assert(not pcall(evt.DamageMonstersInBox, 1, 0, 0, 2, 1, 1, 1, 10))
    assert(not pcall(evt.DamageMonstersInBox, 1, 0, 0, 0, 1, 1, 1, 0))
    assert(not pcall(evt.DamageMonstersInBox, 1, 0, 0, 0, 1, 1, 1, 65536))
    assert(evt.DamageMonstersInBox(1, 0, 0, 0, 1, 1, 1, 10) == 0)
    assert(not pcall(evt.SetMonsterBit, 1, 0xffffffff, true))
    evt.SetMonsterBit(2, MonsterBits.Invisible, true)
    evt.SetChestBit(0, ChestFlag.Trapped, 0)
end)
)lua", true),
            chunkOf(ownerOf("cove"), "events/other.lua", R"lua(
RegisterEvent(2, nil, function()
    assert(mod.supports("map_objects", 4))
    assert(evt.GetMapActorHp(0) == nil)
    assert(not pcall(evt.GetMapActorHp, -1))
    assert(not pcall(evt.SetMapActorHp, 0, 5))
    assert(not pcall(evt.ReviveMapActor, 0))
    assert(evt.QuestGold(0) == 0 and evt.QuestGold(10000000) == 10000000)
    assert(not pcall(evt.QuestGold, -1) and not pcall(evt.QuestGold, 10000001))
    assert(not pcall(evt.SetMonsterBit, 2, MonsterBits.Hostile, true))
    assert(not pcall(evt.DamageMonstersInBox, 1, 0, 0, 0, 1, 1, 1, 10))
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

TEST_CASE("mod lua unsubscribed combat never creates a runtime Lua session")
{
    PartyFixture fixture;
    std::vector<std::string> errors;
    const auto unrelated = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("isle"), "watch.lua", "mod.on('map_enter', {}, function() end)")}, errors);
    REQUIRE(errors.empty());
    auto &context = fixture.runtimeState.activeHookContext.emplace();
    context.kind = EventRuntimeHookKind::ModGameplay;
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    CHECK_FALSE(unrelated->observes(ModHook::Damage));
    for (const auto &program : {std::optional<ScriptedEventProgram>(), unrelated})
    {
        world.configureModHooks(program, std::nullopt, fixture.party, fixture.eventRuntime);
        CHECK_FALSE(world.observesDamage());
        CHECK_FALSE(fixture.eventRuntime.executeHooks(program, std::nullopt, context.kind,
            fixture.runtimeState, &fixture.party));
        CHECK_FALSE(bool(fixture.eventRuntime.m_luaSessionCache));
        CHECK(fixture.runtimeState.pendingModEvents.empty());
    }
}

TEST_CASE("mod lua damage filters, isolated modifiers, observers and instruction limit")
{
    PartyFixture fixture;
    std::vector<std::string> errors;
    const auto global = programOf(ScriptedEventScope::Global, "",
        {chunkOf(ownerOf("isle"), "events/modify.lua", R"(
mod.modify("damage", {spellId=6, sourceMember=0, targetMonster=42, critical=false}, function(hit)
    hit.targetMonster = 0
    return hit.amount + hit.amount // 4
end)
mod.modify("damage", {spellId=6}, function() mod.set("unsafe", 1) end)
local draw, seed = math.random, math.randomseed
mod.modify("damage", {spellId=6}, function() return draw(1, 3) end)
mod.modify("damage", {spellId=6}, function() seed(1) end)
mod.modify("damage", {spellId=6}, function() return -1 end)
mod.modify("damage", {spellId=6}, function() while true do end end)
)")}, errors);
    REQUIRE_MESSAGE(errors.empty(), (errors.empty() ? "" : errors.front()));
    const auto local = programOf(ScriptedEventScope::Map, "",
        {chunkOf(ownerOf("cove"), "events/observe.lua", R"(
mod.modify("damage", {spellId=6, map="modlua.odm"}, function(hit)
    if hit.originalAmount == 80 and hit.targetMonster == 42 then return hit.amount - 10 end
end)
mod.modify("damage", {spellId=9}, function() return 0 end)
mod.modify("damage", {spellId=9}, function() return 55 end)
mod.on("damage_applied", {attack="spell"}, function(hit)
    mod.set("lost", hit.hpLost)
end)
)")}, errors);
    REQUIRE_MESSAGE(errors.empty(), (errors.empty() ? "" : errors.front()));
    REQUIRE(global->observes(ModHook::Damage));
    REQUIRE(local->observes(ModHook::DamageApplied));
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.configureModHooks(local, global, fixture.party, fixture.eventRuntime);
    REQUIRE(world.observesDamage());
    REQUIRE(bool(fixture.eventRuntime.m_luaSessionCache));
    auto &context = fixture.runtimeState.activeHookContext.emplace();
    context.kind = EventRuntimeHookKind::ModGameplay;
    ModGameplayEvent &hit = context.gameplay;
    hit.amount = hit.originalAmount = 80;
    hit.byParty = true;
    hit.critical = false;
    hit.monster = 42;
    const auto dispatch = [&]()
    {
        return fixture.eventRuntime.executeHooks(local, global, context.kind, fixture.runtimeState, &fixture.party);
    };
    CerrCapture logged;
    hit.spellId = 3;
    CHECK_FALSE(dispatch());
    CHECK_FALSE(context.damageOverride);
    hit.spellId = 6;
    REQUIRE(dispatch());
    CHECK(context.damageOverride == 90);
    CHECK_FALSE(fixture.runtimeState.namedGlobalVars.contains("mod:isle:unsafe"));
    CHECK(logged.text.str().find("damage modifier") != std::string::npos);
    CHECK(logged.text.str().find("random draws") != std::string::npos);
    CHECK(logged.text.str().find("20000") != std::string::npos);
    const auto firstErrors = logged.text.str();
    context.damageOverride.reset();
    REQUIRE(dispatch());
    CHECK(context.damageOverride == 90);
    CHECK(logged.text.str() == firstErrors);
    hit.spellId = 9;
    REQUIRE(dispatch());
    CHECK(context.damageOverride == 0);
    context.damageOverride.reset();
    hit.hook = ModHook::DamageApplied;
    hit.hpBefore = 17;
    hit.hpAfter = 0;
    REQUIRE(dispatch());
    CHECK(fixture.runtimeState.namedGlobalVars["mod:cove:lost"] == 17);
}

TEST_CASE("mod lua event completion preserves the event, reads settings and requests an owned ending once")
{
    PartyFixture fixture;
    auto owner = std::make_shared<ModLuaOwner>();
    owner->modId = "isle";
    owner->settings["difficulty"] = {1, 2};
    owner->endings = {"victory"};
    std::vector<std::string> errors;
    const auto program = programOf(ScriptedEventScope::Map,
        "RegisterEvent(41, 'Game', function() evt.SetMapVar('done', 1) end)\n",
        {chunkOf(owner, "events/extend.lua", R"(
mod.on("event_completed", {event=41, scope="map"}, function(e)
    mod.set("observed", mod.get("observed") + mod.setting("difficulty"))
    mod.set("gold", evt.GetGold())
    mod.set("might", evt.GetPlayerStat(0, "might", "base"))
end)
RegisterEvent(42, "End", function() mod.ending("victory") end)
)", true)}, errors);
    REQUIRE_MESSAGE(errors.empty(), (errors.empty() ? "" : errors.front()));
    auto &vars = fixture.runtimeState.namedGlobalVars;
    for (int setting : {9, 2})
    {
        vars["mod_setting:isle:difficulty"] = setting;
        REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 41, fixture.runtimeState, &fixture.party));
    }
    CHECK(fixture.runtimeState.namedMapVars["done"] == 1);
    CHECK(vars["mod:isle:observed"] == 3);
    CHECK(vars.contains("mod:isle:might"));
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 42, fixture.runtimeState, &fixture.party));
    CHECK(vars["mod_ending:isle:victory"] == 1);
    vars["mod_ending:isle:victory"] = 3;
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 42, fixture.runtimeState, &fixture.party));
    CHECK(vars["mod_ending:isle:victory"] == 3);
    CHECK(vars["mod:isle:observed"] == 3);
}

namespace
{
// A mod whose mod.yml replaces event 7 of modlua.odm.
ModLuaChunk replacementChunk(const std::string &modId, const std::string &text, const std::string &supersedes = "")
{
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf(modId));
    owner->replacedEvents.emplace("modlua.odm/7", supersedes);
    owner->replacedEvents.emplace("modlua.odm/8", supersedes);
    ModLuaChunk chunk = chunkOf(owner, "events/" + modId + ".lua", text);
    chunk.map = "modlua.odm";
    return chunk;
}

// The game's own events: a chest whose handler asks before it gives its map variable, a load event and a timer.
const char *const ShippedEvents =
    "RegisterEvent(7, 'Old Chest', function(step)\n"
    "    if step == 2 then evt.SetMapVar('opened', evt.GetMapVar('opened', 0) + 1) return end\n"
    "    evt.SetMapVar('clicked', evt.GetMapVar('clicked', 0) + 1)\n"
    "    evt.AskQuestion(7, 1, 0, 2, 'Open it?', {'yes'})\n"
    "end, 'Old Chest')\n"
    "RegisterEvent(8, 'Lever', function() evt.SetMapVar('pulled', evt.GetMapVar('pulled', 0) + 1) end, 'Lever')\n"
    "RegisterEvent(9, 'Load', function() end)\n"
    "SetMapMetadata({onLoad = {9}, openedChestIds = {[7] = {3}}})\n";
}

TEST_CASE("mod lua replaces a declared event: before, after, instead and the shipped event's question")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle",
            "mod.replaceEvent(7, 'Sealed Chest', function(step)\n"
            "    mod.mapSet('ran', mod.mapGet('ran') + 1)\n"
            "    if mod.mapGet('key') == 0 then return end\n"
            "    evt.PlaySound(1, 0, 0)\n"
            "    if not mod.original() then mod.mapSet('waits', 1) end\n"
            "end, 'A sealed chest')\n"
            "mod.replaceEvent(8, nil, function(step)\n"
            "    if step == 5 then mod.original() return end\n"
            "    evt.AskQuestion(8, 4, 0, 5, 'Pull it?', {'yes'})\n"
            "end)\n"
            "RegisterEvent(50, 'Key', function() mod.mapSet('key', 1) end)\n")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());
    CHECK(program->replacedEvents().at(7) == "isle");
    // The new texts are the mod's; the chest stays one. Without a title the shipped texts stay the game's.
    CHECK(program->getHint(7) == std::optional<std::string>("A sealed chest"));
    CHECK(program->eventOwner(7) == "isle");
    CHECK(program->getOpenedChestIds(7) == std::vector<uint32_t>{3});
    CHECK(program->getHint(8) == std::optional<std::string>("Lever"));
    CHECK(program->eventOwner(8).empty());

    const auto run = [&](uint16_t eventId, std::optional<uint8_t> step = std::nullopt)
    {
        fixture.runtimeState.pendingInputPrompt.reset();
        REQUIRE(fixture.eventRuntime.executeEventById(
            program, std::nullopt, eventId, fixture.runtimeState, &fixture.party, nullptr, step));
    };
    const auto value = [&fixture](const std::string &name)
    {
        const auto found = fixture.runtimeState.namedMapVars.find(name);
        return found != fixture.runtimeState.namedMapVars.end() ? found->second : 0;
    };

    // Instead: without the key the shipped event does not run.
    run(7);
    CHECK(value("mod:isle:ran") == 1);
    CHECK(value("clicked") == 0);

    // Before: what the mod queued stays. The shipped event's question is its own to answer.
    run(50);
    run(7);
    CHECK(value("mod:isle:ran") == 2);
    CHECK(value("clicked") == 1);
    CHECK(value("mod:isle:waits") == 1);
    CHECK(fixture.runtimeState.pendingSounds.size() == 1);
    REQUIRE(fixture.runtimeState.pendingInputPrompt.has_value());
    run(7, 2);
    CHECK(value("opened") == 1);
    CHECK(value("mod:isle:ran") == 2);

    // The mod's own question first, then the shipped event from its beginning.
    run(8);
    REQUIRE(fixture.runtimeState.pendingInputPrompt.has_value());
    CHECK(value("pulled") == 0);
    run(8, 5);
    CHECK(value("pulled") == 1);
    run(8, 4);
    CHECK(value("pulled") == 1);
}

TEST_CASE("mod lua replacement that fails gives the shipped event back")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle", "mod.replaceEvent(8, nil, function() local x = nil; x.y = 1 end)\n")}, modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());
    CerrCapture capture;
    fixture.eventRuntime.executeEventById(program, std::nullopt, 8, fixture.runtimeState, &fixture.party);
    CHECK_FALSE(fixture.runtimeState.namedMapVars.contains("pulled"));
    fixture.eventRuntime.executeEventById(program, std::nullopt, 8, fixture.runtimeState, &fixture.party);
    CHECK(fixture.runtimeState.namedMapVars.contains("pulled"));
    CHECK(capture.text.str().find("mods/isle/events/isle.lua:1: ") != std::string::npos);
}

TEST_CASE("mod lua replacement around the shipped event: its question keeps its text, the mod its message, once")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle",
            "mod.replaceEvent(7, nil, function()\n"
            "    evt.SimpleMessage('A cold wind blows.')\n"
            "    mod.original()\n"
            "end)\n"
            "mod.replaceEvent(8, nil, function()\n"
            "    evt.SetMessage('Later')\n"
            "    mod.original()\n"
            "    evt.SimpleMessage()\n"
            "    local again, problem = pcall(mod.original)\n"
            "    mod.mapSet('refused', not again and string.find(problem, 'once', 1, true) and 1 or 0)\n"
            "end)\n")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());
    REQUIRE(fixture.eventRuntime.executeEventById(
        program, std::nullopt, 7, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.messages == std::vector<std::string>{"A cold wind blows.", "Open it?"});
    fixture.runtimeState.pendingInputPrompt.reset();
    fixture.runtimeState.messages.clear();
    REQUIRE(fixture.eventRuntime.executeEventById(
        program, std::nullopt, 8, fixture.runtimeState, &fixture.party));
    CHECK(fixture.runtimeState.messages == std::vector<std::string>{"Later"});
    CHECK(fixture.runtimeState.namedMapVars["pulled"] == 1);
    CHECK(fixture.runtimeState.namedMapVars["mod:isle:refused"] == 1);
}

TEST_CASE("mod lua questions run only the mod's own events with their answers")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle",
            "RegisterEvent(50, 'Steal', function() evt.AskQuestion(9, 1, 0, 2, 'Mine?', {'yes'}) end)\n"
            "RegisterEvent(51, 'Choose', function()\n"
            "    evt.AskChoiceWithAnswerSteps(9, 1, 'Mine?', {{'Yes', 2}})\nend)\n"
            "RegisterEvent(52, 'Other', function() evt.AskQuestion(50, 1, 0, 2, 'Mine?', {'yes'}) end)\n")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());
    CerrCapture capture;

    for (const uint16_t eventId : {uint16_t(50), uint16_t(51)})
    {
        fixture.eventRuntime.executeEventById(program, std::nullopt, eventId, fixture.runtimeState, &fixture.party);
        CHECK_FALSE(fixture.runtimeState.pendingInputPrompt.has_value());
    }

    CHECK(capture.text.str().find("event 9 is not the mod's") != std::string::npos);
    fixture.eventRuntime.executeEventById(program, std::nullopt, 52, fixture.runtimeState, &fixture.party);
    CHECK(fixture.runtimeState.pendingInputPrompt.has_value());
}

TEST_CASE("mod lua replacements that are refused")
{
    const auto errorOf = [](const std::vector<ModLuaChunk> &chunks)
    {
        std::vector<std::string> modErrors;
        programOf(ScriptedEventScope::Map, ShippedEvents, chunks, modErrors);
        return modErrors;
    };
    const std::string plain = "mod.replaceEvent(7, nil, function() end)\n";

    ModLuaChunk undeclared = chunkOf(ownerOf("isle"), "events/isle.lua", plain);
    undeclared.map = "modlua.odm";
    CHECK(contains(errorOf({undeclared}), "event 7 of modlua.odm is not in mod.yml replaces_events"));

    std::shared_ptr<ModLuaOwner> loads = std::make_shared<ModLuaOwner>(*ownerOf("isle"));
    loads->replacedEvents.emplace("modlua.odm/9", "");
    ModLuaChunk onLoad = chunkOf(loads, "events/isle.lua", "mod.replaceEvent(9, nil, function() end)\n");
    onLoad.map = "modlua.odm";
    CHECK(contains(errorOf({onLoad}), "event 9 runs when the map loads"));

    CHECK(contains(errorOf({replacementChunk("isle", plain + plain)}), "event 7 is replaced already"));
    CHECK(contains(errorOf({replacementChunk("isle", plain), replacementChunk("cove", plain)}),
        "isle replaces event 7"));
    CHECK(contains(errorOf({replacementChunk("isle", "RegisterEvent(7, 'Mine', function() end)\n")}),
        "or mod.replaceEvent for one of the game's"));

    // mod.original outside a replacement.
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle", "RegisterEvent(50, 'Try', function() mod.original() end)\n")}, modErrors);
    REQUIRE(modErrors.empty());
    CerrCapture capture;
    fixture.eventRuntime.executeEventById(program, std::nullopt, 50, fixture.runtimeState, &fixture.party);
    CHECK(capture.text.str().find("mod.original is for a handler mod.replaceEvent registered") != std::string::npos);
}

TEST_CASE("mod lua replacement superseding another mod's runs through it")
{
    PartyFixture fixture;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, ShippedEvents,
        {replacementChunk("isle", "mod.replaceEvent(7, nil, function()\n"
                                  "    mod.mapSet('ran', mod.mapGet('ran') + 1)\n    mod.original()\nend)\n"),
            replacementChunk("cove", "mod.replaceEvent(7, 'Cove', function()\n"
                                     "    mod.mapSet('ran', mod.mapGet('ran') + 1)\n    mod.original()\nend)\n",
                "isle")},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), modErrors.front());
    CHECK(program->replacedEvents().at(7) == "cove");
    REQUIRE(fixture.eventRuntime.executeEventById(program, std::nullopt, 7, fixture.runtimeState, &fixture.party));
    REQUIRE(fixture.eventRuntime.executeEventById(
        program, std::nullopt, 7, fixture.runtimeState, &fixture.party, nullptr, uint8_t(2)));
    CHECK(fixture.runtimeState.namedMapVars.at("mod:isle:ran") == 1);
    CHECK(fixture.runtimeState.namedMapVars.at("mod:cove:ran") == 1);
    CHECK(fixture.runtimeState.namedMapVars.at("opened") == 1);
}

TEST_CASE("replaces_events in mod.yml: what it takes and which mods go together")
{
    std::string error;
    const auto manifest = [&error](const std::string &id, const std::string &text, const std::string &api = "1.1")
    {
        return parseContentModManifest("format: 2\nid: " + id + "\nname: " + id + "\nversion: \"1.0.0\"\napi: \""
            + api + "\"\nsave_schema: 1\nworlds: [mm7]\n" + text, id, error);
    };
    const std::string entry = "replaces_events:\n  - {map: 7D05.blv, event: 501, reason: The exit asks for a key";
    const std::optional<ContentModManifest> first = manifest("first", entry + "}\n");
    REQUIRE_MESSAGE(first.has_value(), error);
    REQUIRE(first->replacesEvents.size() == 1);
    CHECK(first->replacesEvents.front().map == "7d05.blv");
    CHECK(first->replacesEvents.front().event == 501);

    CHECK_FALSE(manifest("first", entry + "}\n", "1.0"));
    CHECK(error == "replaces_events requires api 1.1");

    for (const std::string &bad : {std::string("replaces_events: 501\n"),
             std::string("replaces_events:\n  - {map: 7d05.blv, event: 501}\n"),
             std::string("replaces_events:\n  - {map: 7d05, event: 501, reason: x}\n"),
             std::string("replaces_events:\n  - {map: 7d05.blv, event: 62000, reason: x}\n"),
             std::string("replaces_events:\n  - {map: 7d05.blv, event: 5, reason: x}\n"
                         "  - {map: 7d05.blv, event: 5, reason: y}\n"),
             entry + ", supersedes: other}\n"})
    {
        CAPTURE(bad);
        CHECK_FALSE(manifest("first", bad));
    }

    const std::optional<ContentModManifest> second = manifest("second", entry + "}\n");
    const std::optional<ContentModManifest> built = manifest("built",
        "requires:\n  - {mod: first, version: \"1.0.0\"}\n" + entry + ", supersedes: first}\n");
    REQUIRE_MESSAGE(built.has_value(), error);
    ContentModSelectionContext context;
    context.worlds = {"mm7"};
    ContentModSelection selection = resolveContentModSelection({*first, *second}, context);
    REQUIRE(selection.findRefusal("second") != nullptr);
    CHECK(std::string(selection.findRefusal("second")->code) == ContentModProblemCode::EventClash);
    CHECK(selection.findRefusal("second")->reason.find("event 501 of 7d05.blv, which first replaces too")
        != std::string::npos);
    selection = resolveContentModSelection({*first, *built}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"first", "built"});
}

TEST_CASE("mod lua: a map's second SetMapMetadata keeps what the first gave")
{
    const std::shared_ptr<const ModLuaOwner> owner = ownerOf("isle");
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Map, "",
        {chunkOf(owner, "maps/isle.lua",
             "SetMapMetadata({onLoad = {1}, openedChestIds = {[7] = {0}, [8] = {1}}, levitateTrapEvents = {5},\n"
             "    contextActions = {[3] = {kind = 'enter_house', source = 'opcode', houseId = 2001},\n"
             "        [4] = {kind = 'open_chest', source = 'opcode'}}})\n", true),
         chunkOf(owner, "scripts/more.lua",
             "local again = {onLoad = {2}, openedChestIds = {[8] = {4}, [9] = {2}}, levitateTrapEvents = {6},\n"
             "    contextActions = {[4] = {kind = 'enter_house', source = 'opcode', houseId = 2002}}}\n"
             "SetMapMetadata(again)\nSetMapMetadata(again)\nSetMapMetadata({onLeave = {3}})\n", true)},
        modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), (modErrors.empty() ? "" : modErrors.front()));
    CHECK(program->getOpenedChestIds(7) == std::vector<uint32_t>{0});
    CHECK(program->getOpenedChestIds(8) == std::vector<uint32_t>{4});
    CHECK(program->getOpenedChestIds(9) == std::vector<uint32_t>{2});
    REQUIRE(program->getContextActionMetadata(3));
    CHECK(program->getContextActionMetadata(3)->houseId == 2001);
    REQUIRE(program->getContextActionMetadata(4));
    CHECK(program->getContextActionMetadata(4)->kind == "enter_house");
    // The later call's come first, as before.
    CHECK((program->onLoadEventIds() == std::vector<uint16_t>{2, 1}));
    CHECK(program->isLevitateSensitivePressurePlate(5, 0));
    CHECK(program->isLevitateSensitivePressurePlate(6, 0));
}

TEST_CASE("mod lua party 4: evt.LearnSpell and the reputation of the place")
{
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle"));
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61099);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Global, "",
        {chunkOf(owner, "events/teach.lua",
            "assert(mod.supports('party', 4))\n"
            "RegisterGlobalEvent(61001, 'Teach', function()\n"
            "    assert(evt.LearnSpell(0, 2) == true and evt.PartyMemberKnowsSpell(0, 2))\n"
            "    assert(evt.LearnSpell(0, 2) == false)\n"
            // No spell of a school, spells that come with their mastery (Summoning, Fury, Runes), a Kreegan school's.
            "    for _, spell in ipairs({-1, 0, 99999, 144, 155, 158, 161, 171, 214}) do\n"
            "        assert(evt.LearnSpell(0, spell) == false)\n"
            "    end\n"
            "    assert(evt.LearnSpell(1, 6) == false and evt.LearnSpell(-1, 6) == false)\n"
            "    SubtractValue(ReputationInCurrentLocation, 25)\n"
            "    AddValue(ReputationInCurrentLocation, 5)\n"
            "    assert(IsAtLeast(ReputationInCurrentLocation, -20))\n"
            "    assert(not IsAtLeast(ReputationInCurrentLocation, -19))\n"
            "    AddValue(ReputationInCurrentLocation, 2147483647)\n"
            "    assert(IsAtLeast(ReputationInCurrentLocation, 10000))\n"
            "    evt.StatusText('done')\nend)\n")}, modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), (modErrors.empty() ? "" : modErrors.front()));
    const CerrCapture errors;
    REQUIRE(fixture.eventRuntime.executeEventById(
        std::nullopt, program, 61001, fixture.runtimeState, &fixture.party, nullptr));
    CHECK_MESSAGE(fixture.runtimeState.statusMessages == std::vector<std::string>{"done"}, errors.text.str());
    CHECK(fixture.party.member(0)->knowsSpell(2));
    CHECK_FALSE(fixture.party.member(0)->knowsSpell(6));
}

TEST_CASE("mod lua: evt.LearnSpell teaches nothing to a MAW class that learns from no book")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{}, MawItemData{});
    struct BoundRules
    {
        explicit BoundRules(const GameRules &gameRules)
        {
            bindGameRules(&gameRules);
        }

        ~BoundRules()
        {
            bindGameRules(nullptr);
        }
    };
    const BoundRules bound(rules.gameRules());
    PartyFixture fixture;
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>(*ownerOf("isle"));
    owner->ownedRanges["npc_topics"].emplace_back(61001, 61099);
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = programOf(ScriptedEventScope::Global, "",
        {chunkOf(owner, "events/teach.lua", "RegisterGlobalEvent(61001, 'Teach', function()\n"
            "    evt.StatusText(evt.LearnSpell(0, 2) and 'learned' or 'refused')\nend)\n")}, modErrors);
    REQUIRE_MESSAGE(modErrors.empty(), (modErrors.empty() ? "" : modErrors.front()));

    for (const auto &[className, answer] : std::vector<std::pair<std::string, std::string>>{
             {"DeathKnight", "refused"}, {"Sorcerer", "learned"}})
    {
        CAPTURE(className);
        fixture.runtimeState.statusMessages.clear();
        fixture.party.member(0)->className = className;
        REQUIRE(fixture.eventRuntime.executeEventById(
            std::nullopt, program, 61001, fixture.runtimeState, &fixture.party, nullptr));
        CHECK(fixture.runtimeState.statusMessages == std::vector<std::string>{answer});
    }
}
