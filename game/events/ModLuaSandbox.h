#pragma once

#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventTimer.h"

#include <lua.hpp>

#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <string>
#include <string_view>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Engine
{
class LuaStateOwner;
}

namespace OpenYAMM::Game
{
// The environments content mods' scripts run in, inside one event Lua state (the event runtime's session, or the
// metadata pass of ScriptedEventProgram). Each mod has a global table of its own whose names fall back to a
// read-only table of the mod Lua API (ModLuaApi.yml), never to the game's globals: a mod sees the API and its own
// globals, nothing of the game's or another mod's. Every API function is a checked call: where it may be called
// (top level, handler, predicate), the script's scope, the QBits it writes, the handler's queue cap. A handler a mod
// registers runs as that mod: its allocations are capped (ModLuaAllocationCap) beside the state's instruction budget,
// its texts translate through the mod's own catalogue, and an error in it is logged once with the mod and file:line
// and turns that handler off for the session, without touching the game's handlers.
class ModLuaSandbox
{
public:
    explicit ModLuaSandbox(Engine::LuaStateOwner &lua);
    ~ModLuaSandbox();

    ModLuaSandbox(const ModLuaSandbox &) = delete;
    ModLuaSandbox &operator=(const ModLuaSandbox &) = delete;

    // Runs a mod's chunk in its owner's environment (text only), building the API on the first call: the game's
    // program, its support library among them, must have run in the state before. False with the error, which starts
    // with mods/<mod>/<path>:<line> where Lua knows it.
    bool runChunk(const ModLuaChunk &chunk, ScriptedEventScope scope, std::string &errorMessage);

    // The mod whose code runs now, empty while the game's does.
    std::string_view currentOwner() const;
    // The game's own handler, run from inside a mod's (a kill hook a mod's evt call set off), is the game's: its texts
    // translate as the game's. Pair each enter with a leave.
    void enterGameCode();
    // False when a sandboxed handler failed or had already been disabled.
    bool leaveGameCode();
    // Asked when a mod's handler fails: true when the game ended the handler on purpose (evt.OpenChest of a chest that
    // stays shut), which is no error and passes on to the game.
    void setHandlerEndedCheck(std::function<bool(std::string_view message)> check);
    // The mod errors logged so far, each "Mod <mod>: <file>:<line>: <message>" (also written to std::cerr).
    const std::vector<std::string> &loggedErrors() const;

    // The sandbox of a state, or null.
    static ModLuaSandbox *fromState(lua_State *pLuaState);

private:
    enum class FrameKind
    {
        TopLevel,
        Handler,
        Predicate,
        Game,
    };

    struct OwnerRecord
    {
        std::shared_ptr<const ModLuaOwner> owner;
        int environmentReference = LUA_NOREF;
    };

    // A function of a mod the game runs: a chunk's top level or a handler it registered.
    struct CallRecord
    {
        size_t owner = 0;
        FrameKind kind = FrameKind::Handler;
        ScriptedEventScope scope = ScriptedEventScope::Map;
        bool ownMap = false;
        // The map a map script runs on ("7d05.blv").
        std::string map;
        // The shipped event a handler of mod.replaceEvent took the place of, for mod.original; 0 for any other.
        uint16_t replacedEvent = 0;
        // Where the function is defined (mods/<mod>/<path>:<line>), for an error Lua gives no place for.
        std::string where;
        bool damageModifier = false;
        bool gameplayObserver = false;
        bool disabled = false;
    };

    struct Frame
    {
        FrameKind kind = FrameKind::Game;
        size_t record = 0;
        size_t queued = 0;
        // Whether mod.original() ran the event already: once each time the handler runs.
        bool ranOriginal = false;
        bool failed = false;
        int64_t allocationLimit = 0;
    };

    bool install(std::string &errorMessage);
    size_t ownerIndex(const std::shared_ptr<const ModLuaOwner> &owner);
    // Pushes a C closure that runs the function at `functionIndex` as a call record.
    void pushOwnedCall(lua_State *pLuaState, int functionIndex, size_t record);
    // Whether a mod may ask a question whose answer runs the event: one it registered or replaced, or its topic's.
    bool asksOwnEvent(lua_State *pLuaState, const CallRecord &caller, lua_Integer eventId) const;
    // Checks a call of the entry from the running mod and prepares its arguments; the problem, or empty.
    std::string checkCall(lua_State *pLuaState, const ModLuaApiEntry &entry);
    void pushFrame(FrameKind kind, size_t record);
    void popFrame();
    void logError(size_t record, const std::string &message);

    static int trampoline(lua_State *pLuaState);
    static int ownedCall(lua_State *pLuaState);
    static int messageHandler(lua_State *pLuaState);
    static int currentScope(lua_State *pLuaState);
    static int currentMap(lua_State *pLuaState);
    static int logMessage(lua_State *pLuaState);
    static int handlerIsOff(lua_State *pLuaState);
    static void *allocate(void *pUserData, void *pBlock, size_t oldSize, size_t newSize);

    Engine::LuaStateOwner &m_lua;
    lua_Alloc m_baseAllocator = nullptr;
    void *m_pBaseAllocatorData = nullptr;
    int64_t m_liveBytes = 0;
    // The most the state may hold while the running frame lasts; 0 for no cap.
    int64_t m_allocationLimit = 0;
    bool m_installed = false;
    int m_apiReference = LUA_NOREF;
    std::vector<OwnerRecord> m_owners;
    std::vector<CallRecord> m_records;
    std::vector<Frame> m_frames;
    // The variable selectors' tags a mod's SetValue, AddValue and SubtractValue may change (__modapi.variables).
    std::unordered_set<uint32_t> m_variableTags;
    std::function<bool(std::string_view message)> m_handlerEndedCheck;
    std::vector<std::string> m_loggedErrors;
};
}
