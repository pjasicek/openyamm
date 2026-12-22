#include "doctest/doctest.h"

#include "game/content/ContentModBehaviors.h"
#include "game/content/ContentModManifest.h"
#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/ActorBehaviorCatalog.h"
#include "game/gameplay/ActorBehaviorRuntime.h"

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string sourceFile(const std::string &path)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / path);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

const std::string &library()
{
    static const std::string Text = sourceFile("assets_dev/engine/behaviors/behavior.lua");
    return Text;
}

ContentModManifest isle()
{
    std::string error;
    const std::optional<ContentModManifest> mod = parseContentModManifest("format: 2\nid: isle\nname: Isle\n"
        "version: \"1.0.0\"\napi: \"1.1\"\nsave_schema: 1\nworlds: [mm7]\nidRanges:\n"
        "  monsters: {begin: 20101, end: 20103}\nbindings:\n  - {kind: behaviors, file: models/behaviors.yml}\n",
        "isle", error);
    REQUIRE_MESSAGE(mod.has_value(), error);
    return *mod;
}

const std::string Header = "schema: openyamm.actorBehaviors.v1\n";

// The mod's one behaviour on its one actor: the catalogue, the runtime and the frame.
struct Bench
{
    explicit Bench(const std::string &source)
    {
        catalog.setLibrary("engine/behaviors/behavior.lua", library());
        catalog.addBehavior("isle/warden", "assets/behaviors/warden.lua", source, "isle");
        catalog.setMonsterDefault(20101, "isle/warden");
        runtime.bind(&catalog, nullptr);
        ActorBehaviorActorFacts actor = {};
        actor.actorIndex = 0;
        actor.actorId = 41;
        actor.monsterId = 20101;
        actor.currentHp = 100;
        actor.maxHp = 100;
        actor.height = 200.0f;
        frame.deltaSeconds = 1.0f / 128.0f;
        frame.actorCount = 1;
        frame.actors.push_back(actor);
    }

    ActorBehaviorFrameResult step()
    {
        return runtime.update(frame);
    }

    const ActorBehaviorInstanceState &state() const
    {
        return *runtime.instance(0);
    }

    ActorBehaviorCatalog catalog;
    ActorBehaviorRuntime runtime;
    ActorBehaviorFrameFacts frame;
};

std::string handler(const std::string &body)
{
    return "return Behavior.define{onStart = function(self, s)\n" + body + "\nend}";
}

// The handler's own error, as its script sees it.
std::string errorOf(const std::string &call)
{
    Bench bench(handler("local ok, message = pcall(function() " + call + " end)\nself:say(ok and 'fine' or message)"));
    const std::vector<std::string> messages = bench.step().statusMessages;
    return messages.size() == 1 ? messages.front() : "stopped";
}
}

TEST_CASE("content mod behaviours: the file names the mod's own scripts and monsters")
{
    const ContentModManifest mod = isle();
    std::string error;
    const std::optional<ContentModBehaviors> behaviors = parseContentModBehaviors(Header
        + "behaviors: {isle/warden: assets/behaviors/warden.lua}\nmonsters: {20101: isle/warden}\n", mod, error);
    REQUIRE_MESSAGE(behaviors.has_value(), error);
    CHECK(behaviors->scripts.front().id == "isle/warden");
    CHECK(behaviors->monsters == std::vector<std::pair<int16_t, std::string>>{{int16_t(20101), "isle/warden"}});

    const std::map<std::string, std::string> refused = {
        {"behaviors: {warden: assets/behaviors/warden.lua}\n", "isle/<"},
        {"behaviors: {rival/warden: assets/behaviors/warden.lua}\n", "isle/<"},
        {"behaviors: {isle/warden: engine/behaviors/behavior.lua}\n", "a Lua file of the mod"},
        {"behaviors: {isle/warden: assets/../mod.lua}\n", "a Lua file of the mod"},
        {"behaviors: {isle/warden: assets/warden.lua}\nmonsters: {307: isle/warden}\n", "own monsters"},
        {"behaviors: {isle/warden: assets/warden.lua}\nmonsters: {20102: isle/other}\n", "lacks"},
        {"library: assets/behaviors/mine.lua\n", "'library'"},
        {"tactics: {20101: {}}\n", "'tactics'"},
    };

    for (const auto &[text, reason] : refused)
    {
        CAPTURE(text);
        CHECK_FALSE(parseContentModBehaviors(Header + text, mod, error).has_value());
        CHECK_MESSAGE(error.find(reason) != std::string::npos, error);
    }
}

TEST_CASE("content mod behaviours: every contract function is on self, and nothing of the game is in reach")
{
    std::string body;

    for (const ModLuaApiEntry &entry : modLuaApi().behavior)
    {
        body += "assert(type(self." + entry.name.substr(5) + ") == 'function', '" + entry.name + "')\n";
    }

    for (const char *pName : {"setMm9", "target", "targets", "attack", "push", "trace", "summonPoints"})
    {
        body += std::string("assert(self.") + pName + " == nil, '" + pName + "')\n";
    }

    for (const char *pName : {"evt", "mod", "load", "require", "setmetatable", "getmetatable", "rawset", "rawget", "_G",
             "coroutine", "collectgarbage", "print", "io", "os", "debug", "math.random", "string.dump"})
    {
        body += std::string("assert(") + pName + " == nil, '" + pName + "')\n";
    }

    Bench bench(handler(body + "self:say('done')"));
    CHECK(bench.step().statusMessages == std::vector<std::string>{"done"});
}

TEST_CASE("content mod behaviours: a call is checked against its form before the game sees it")
{
    CHECK(errorOf("self:say()").find("no call form takes") != std::string::npos);
    CHECK(errorOf("self:setSpeed('fast')").find("no call form takes") != std::string::npos);
    CHECK(errorOf("self:effect('spark', 0/0)").find("out of range") != std::string::npos);
    CHECK(errorOf("self:moveTo(math.huge, 0, 0)").find("out of range") != std::string::npos);
    CHECK(errorOf("self:perform{second = 2}").find("no field 'second'") != std::string::npos);
    CHECK(errorOf("self:addWard{id = 'w'}").find("needs radius") != std::string::npos);
    CHECK(errorOf("self:addWard{id = 'w', radius = 5, visual = {rim = 'x'}}").find("rim needs") != std::string::npos);
    CHECK(errorOf("self:say(string.rep('x', 2000))").find("too long") != std::string::npos);
    CHECK(errorOf("self:random(5, 1)").find("empty random interval") != std::string::npos);
    CHECK(errorOf("self.hp()") != "fine");
    CHECK(errorOf("for i = 1, 9 do self:addWard{id = 'w' .. i, radius = 5} end")
        .find("at most 8") != std::string::npos);
    CHECK(errorOf("for i = 1, 33 do self:startTimer('t' .. i, 5) end").find("at most 32") != std::string::npos);
    CHECK(errorOf("self:addWard{id = 'w', radius = 5, visual = {color = {1, 2, 3}}}; self:setAiType(nil)") == "fine");
}

TEST_CASE("content mod behaviours: a runaway script stops and leaves nothing it set on its actor")
{
    const std::string directives = "self:setInvulnerable(true) self:setSpeed(4) self:setNoFlee(true)"
        " self:setLeash(50)\n"
        "self:addWard{id = 'w', radius = 50} self:startTimer('t', 1)\n";

    for (const std::string &body : {
             // No pcall of its own keeps any of them going.
             std::string("while true do pcall(function() while true do end end) end"),
             std::string("local t = {} while true do t[#t + 1] = string.rep('x', 100000) .. #t end"),
             std::string("for i = 1, 65 do pcall(self.say, self, 'x') end"),
             std::string("for i = 1, 100 do pcall(self.setSpeed, self, -1) end"),
             std::string("s.self = s"),
             std::string("s.a = {} s.a.a = s.a s.a.b = s.a s.a.c = s.a"),
             std::string("s.text = string.rep('x', 70000)"),
         })
    {
        CAPTURE(body);
        Bench bench(handler(directives + body));
        const std::chrono::steady_clock::time_point begin = std::chrono::steady_clock::now();
        bench.step();
        CHECK(std::chrono::steady_clock::now() - begin < std::chrono::seconds(2));
        CHECK_FALSE(bench.state().invulnerable);
        CHECK(bench.state().speedMultiplier == 1.0f);
        CHECK_FALSE(bench.state().suppressFlee);
        CHECK_FALSE(bench.state().leashRadius.has_value());
        CHECK(bench.state().wards.empty());
        CHECK(bench.state().timers.empty());
    }

    Bench kept(handler(directives));
    kept.step();
    CHECK(kept.state().invulnerable);
    CHECK(kept.state().wards.size() == 1);
}

TEST_CASE("content mod behaviours: a threshold may take the table of thresholds away, and messages have a limit")
{
    Bench bench("local B\nB = Behavior.define{\n    onHealthBelow = {\n"
        "        [0.6] = function(self, s) B.onHealthBelow = nil self:say('first') end,\n"
        "        [0.3] = function(self, s) self:say('second') end,\n    },\n"
        "    onTrigger = function(self, s, message) s.count = (s.count or 0) + 1 self:say('got ' .. s.count) end,\n}\n"
        "return B");
    bench.step();
    bench.frame.actors[0].currentHp = 10;
    CHECK(bench.step().statusMessages == std::vector<std::string>{"first"});
    size_t taken = 0;

    for (int message = 0; message < 1000; ++message)
    {
        taken += bench.runtime.trigger(0, "toll") ? 1 : 0;
    }

    CHECK(taken == 64);
    CHECK(bench.step().statusMessages.back() == "got 64");
    CHECK(bench.runtime.trigger(0, "toll"));
}

TEST_CASE("content mod behaviours: summons stop at a full map")
{
    Bench bench(handler("self:say(tostring(self:summon(20102, 4)))"));
    ActorBehaviorFrameResult result = bench.step();
    CHECK(result.summons.size() == 4);
    CHECK(result.statusMessages == std::vector<std::string>{"true"});

    Bench full(handler("self:say(tostring(self:summon(20102, 4)))"));
    full.frame.actorCount = 998;
    result = full.step();
    CHECK(result.summons.empty());
    CHECK(result.statusMessages == std::vector<std::string>{"false"});
}

TEST_CASE("content mod behaviours: runEvent runs only events the mod's own script registered")
{
    const std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>();
    owner->modId = "isle";
    ModLuaChunk chunk;
    chunk.owner = owner;
    chunk.path = "maps/isle.lua";
    chunk.text = "RegisterEvent(7, 'Gate', function() end)";
    std::string error;
    std::vector<std::string> modErrors;
    const std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        sourceFile("assets_dev/engine/scripts/common/event_support.lua")
            + "\nRegisterEvent(501, 'Door', function() end)",
        "@maps/isle.lua", ScriptedEventScope::Map, {chunk}, error, modErrors);
    REQUIRE_MESSAGE(program.has_value(), error);
    REQUIRE(modErrors.empty());

    Bench bench(handler("self:runEvent(7) self:say(tostring((pcall(self.runEvent, self, 501))))"));
    bench.frame.pMapEvents = &*program;
    const ActorBehaviorFrameResult result = bench.step();
    CHECK(result.mapEvents == std::vector<uint16_t>{7});
    CHECK(result.statusMessages == std::vector<std::string>{"false"});
}

TEST_CASE("content mod behaviours: two mods share nothing, and the game's scripts keep their own state")
{
    Bench bench("shared = 1 string.format = nil\n" + handler("self:say('isle ' .. tostring(shared))"));
    bench.catalog.addBehavior("cove/warden", "assets/behaviors/warden.lua",
        handler("self:say('cove ' .. tostring(shared) .. type(string.format))"), "cove");
    bench.catalog.addBehavior("engine/guard", "engine/behaviors/guard.lua",
        handler("self:say('game ' .. type(string.format) .. type(setmetatable) .. type(self.setMm9))"));
    bench.catalog.setMonsterDefault(20201, "cove/warden");
    bench.catalog.setMonsterDefault(307, "engine/guard");

    for (const int16_t monsterId : {int16_t(20201), int16_t(307)})
    {
        ActorBehaviorActorFacts actor = bench.frame.actors.front();
        actor.actorIndex = bench.frame.actors.size();
        actor.actorId = uint32_t(50 + actor.actorIndex);
        actor.monsterId = monsterId;
        bench.frame.actors.push_back(actor);
    }

    bench.frame.actorCount = 3;
    CHECK(bench.step().statusMessages == std::vector<std::string>{"isle 1", "cove nilfunction",
        "game functionfunctionfunction"});
}

TEST_CASE("content mod behaviours: script state survives a save and unknown behaviours are dropped cleanly")
{
    const std::string source = "return Behavior.define{\n"
        "  onStart = function(self, s) s.phase = 2 self:setInvulnerable(true) end,\n"
        "  onLoad = function(self, s) self:say('phase ' .. s.phase) end}";
    Bench bench(source);
    bench.step();
    const ActorBehaviorRuntime::Snapshot snapshot = bench.runtime.snapshot();

    Bench loaded(source);
    loaded.runtime.restoreSnapshot(snapshot);
    CHECK(loaded.step().statusMessages == std::vector<std::string>{"phase 2"});
    CHECK(loaded.state().invulnerable);

    // The mod gone from the game, or the behaviour from the mod.
    ActorBehaviorCatalog empty;
    ActorBehaviorRuntime without;
    without.bind(&empty, nullptr);
    without.restoreSnapshot(snapshot);
    without.update(bench.frame);
    REQUIRE(without.instance(0) != nullptr);
    CHECK_FALSE(without.instance(0)->invulnerable);
}

TEST_CASE("content mod behaviours: the check loads each script and names what is wrong")
{
    const ContentModManifest mod = isle();
    const auto problems = [&mod](const std::string &script)
    {
        const std::map<std::string, std::string> files = {
            {"models/behaviors.yml", Header + "behaviors: {isle/warden: assets/warden.lua}\n"},
            {"assets/warden.lua", script}};
        const std::vector<std::string> found = contentModBehaviorProblems(mod,
            [&files](const std::string &path) -> std::optional<std::string>
            {
                const auto file = files.find(path);
                return file != files.end() ? std::optional<std::string>(file->second) : std::nullopt;
            },
            library());
        return found.empty() ? std::string() : found.front();
    };

    CHECK(problems("return Behavior.define{think_interval = 1, _helper = 1, onTimer = {a = function() end},\n"
        "onHealthBelow = {[0.5] = function() end}, onTrigger = function() end}").empty());
    CHECK(problems("return {onStart = }").find("mods/isle/assets/warden.lua:1:") != std::string::npos);
    CHECK(problems("return 5").find("must return Behavior.define") != std::string::npos);
    CHECK(problems("return Behavior.define{onStrat = function() end}").find("onStrat") != std::string::npos);
    CHECK(problems("return {onHit = function() end}").find("no field 'onHit'") != std::string::npos);
    CHECK(problems("return {onHealthBelow = {[50] = function() end}}")
        .find("onHealthBelow needs") != std::string::npos);
    CHECK(problems("while true do end").find("limit of") != std::string::npos);
    CHECK(problems("local x = evt.StatusText").find("evt") != std::string::npos);
    CHECK(problems("\x1bLua").find("binary chunk") != std::string::npos);
}
