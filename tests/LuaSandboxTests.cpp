#include "doctest/doctest.h"
#include "engine/scripting/LuaStateOwner.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"

#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <optional>
#include <sstream>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
std::string eventSupportText()
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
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

int appendDumpedChunk(lua_State *, const void *pData, size_t size, void *pUserData)
{
    static_cast<std::string *>(pUserData)->append(static_cast<const char *>(pData), size);
    return 0;
}

std::optional<ScriptedEventProgram> loadGlobalProgram(const std::string &handlers, const char *pName)
{
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportText() + "\n" + handlers, pName, ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error.c_str());
    return program;
}
}

TEST_CASE("event lua has no load or dofile")
{
    const char *const pCheck =
        "load == nil and loadfile == nil and dofile == nil and require == nil and string.dump == nil"
        " and (\"\").dump == nil";

    // The metadata pass runs the chunk in its own state.
    std::string error;
    CHECK(ScriptedEventProgram::loadFromLuaText(
        std::string("assert(") + pCheck + ", \"code loading is open\")\n",
        "@sandbox_load_check.lua",
        ScriptedEventScope::Map,
        error));
    CHECK_MESSAGE(error.empty(), error.c_str());

    // Handlers run in the event runtime's session.
    const std::optional<ScriptedEventProgram> program = loadGlobalProgram(
        std::string("RegisterGlobalEvent(9001, \"Sandbox\", function()\n"
                    "    if ") + pCheck + " then evt.SetMapVar(\"sandboxed\", 1) end\n"
        "end)\n",
        "@sandbox_handler_check.lua");
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "sandbox_test.odm";
    REQUIRE(eventRuntime.executeEventById(std::nullopt, program, 9001, runtimeState, nullptr));
    CHECK(runtimeState.namedMapVars.contains("sandboxed"));
}

TEST_CASE("event lua binary chunk refused")
{
    // The only loader left is the engine's own, which runs a map script's text: a precompiled chunk in its place
    // is refused.
    std::string bytecode;
    {
        OpenYAMM::Engine::LuaStateOwner compiler;
        REQUIRE(compiler.isValid());
        REQUIRE(luaL_loadstring(compiler.state(), "evt = evt or {}") == LUA_OK);
        REQUIRE(lua_dump(compiler.state(), appendDumpedChunk, &bytecode, 0) == 0);
    }
    REQUIRE_FALSE(bytecode.empty());

    std::string error;
    CHECK_FALSE(ScriptedEventProgram::loadFromLuaText(
        bytecode, "@sandbox_bytecode.lua", ScriptedEventScope::Map, error));
    CHECK(error.find("binary chunk") != std::string::npos);
}

TEST_CASE("event lua instruction cap aborts handler")
{
    // A chunk that never ends fails the load.
    std::string error;
    CHECK_FALSE(ScriptedEventProgram::loadFromLuaText(
        "while true do end\n", "@sandbox_endless_chunk.lua", ScriptedEventScope::Map, error));
    CHECK(error.find("instructions") != std::string::npos);

    const std::optional<ScriptedEventProgram> program = loadGlobalProgram(
        "RegisterGlobalEvent(9002, \"Endless\", function()\n"
        "    while true do end\n"
        "end)\n"
        // The script's own pcall cannot catch the error and keep going.
        "RegisterGlobalEvent(9003, \"Endless behind pcall\", function()\n"
        "    while true do pcall(function() while true do end end) end\n"
        "end)\n"
        // Nor can coroutines, each with a thread of its own.
        "RegisterGlobalEvent(9004, \"Endless coroutines\", function()\n"
        "    while true do coroutine.resume(coroutine.create(function() while true do end end)) end\n"
        "end)\n"
        "RegisterGlobalEvent(9005, \"Fine\", function()\n"
        "    evt.SetMapVar(\"fine\", 1)\n"
        "end)\n",
        "@sandbox_endless.lua");
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "sandbox_test.odm";

    CerrCapture capture;
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9002, runtimeState, nullptr));
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9003, runtimeState, nullptr));
    CHECK_FALSE(eventRuntime.executeEventById(std::nullopt, program, 9004, runtimeState, nullptr));
    const std::string logged = capture.text.str();

    for (const char *pEvent : {"event 9002: ", "event 9003: ", "event 9004: "})
    {
        const size_t line = logged.find(std::string("Lua event error: map sandbox_test.odm ") + pEvent);
        CHECK_MESSAGE(line != std::string::npos, pEvent);
        CHECK(logged.find("instructions", line) != std::string::npos);
    }

    // The session stays usable.
    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9005, runtimeState, nullptr));
    CHECK(runtimeState.namedMapVars.contains("fine"));
}

TEST_CASE("event lua cap does not affect a normal handler")
{
    // A handler far heavier than any shipped one (a quarter of a million loop turns with table and string work),
    // run twice: the budget starts again for each call.
    const std::optional<ScriptedEventProgram> program = loadGlobalProgram(
        "RegisterGlobalEvent(9006, \"Heavy\", function()\n"
        "    local parts = {}\n"
        "    for index = 1, 250000 do\n"
        "        parts[index % 64 + 1] = tostring(index)\n"
        "    end\n"
        "    evt.SetMapVar(\"heavy\", #parts)\n"
        "end)\n",
        "@sandbox_heavy.lua");
    EventRuntime eventRuntime = {};
    EventRuntimeState runtimeState = {};
    runtimeState.mapFileName = "sandbox_test.odm";

    CerrCapture capture;
    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9006, runtimeState, nullptr));
    CHECK(eventRuntime.executeEventById(std::nullopt, program, 9006, runtimeState, nullptr));
    CHECK(runtimeState.namedMapVars.contains("heavy"));
    CHECK(capture.text.str().find("Lua event error") == std::string::npos);
}
