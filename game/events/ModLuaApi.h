#pragma once

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
// The mod Lua API (devdocs/plans/MOD_LUA_API.md "As built"): what a content mod's script may call, read from its one
// contract file, game/events/ModLuaApi.yml (embedded by cmake/EmbedModLuaApi.cmake). The game builds each mod's Lua
// environment from it (ModLuaSandbox.h); Map Studio prints it and checks mods' scripts against it.
enum class ModLuaApiKind
{
    // Records a handler: only at a script's top level.
    Register,
    // Changes the game: only in a handler, never in a predicate or at the top level.
    Action,
    // Draws the event dice: as an action.
    Draw,
    // Reads the game: in handlers and predicates.
    Query,
    // Computes from its arguments and the mod's own declarations: anywhere.
    Pure,
    // A display text through the mod's own catalogue: anywhere.
    Text,
    // A read-only constant.
    Value,
};

enum class ModLuaApiScope
{
    Any,
    Map,
    Global,
};

struct ModLuaApiEntry
{
    // The name a script calls: `evt.StatusText`, `RegisterEvent`, `mod.on`, `DoorAction`.
    std::string name;
    // The game's function or value behind it: `name` unless the contract's `impl` says otherwise.
    std::string implementation;
    ModLuaApiKind kind = ModLuaApiKind::Query;
    ModLuaApiScope scope = ModLuaApiScope::Any;
    std::string arguments;
    std::string result;
    std::string since;
    std::string stability;
    std::string doc;
    // Counts against the handler's queue cap (ModLuaQueueCap).
    bool queued = false;
    // The implementation takes the calling mod's id first.
    bool passesOwner = false;
    // Only in the script of a map the mod itself adds.
    bool ownMapOnly = false;
    // A value table whose keys are names of their own.
    bool spread = false;
    // The handler argument is a predicate (only queries).
    bool predicate = false;
    // The handler argument may be nil (an event with only a hover text).
    bool handlerMayBeNil = false;
    // The id domain (qbits, awards, autonotes) argument ownedArgument belongs to, which the mod must own.
    std::string ownedDomain;
    // The handler table (map, global, CanShowTopic) in which argument eventArgument must be free.
    std::string eventTable;
    // 1-based arguments with a meaning the environment checks; 0 for none.
    int ownedArgument = 0;
    int selectorArgument = 0;
    int handlerArgument = 0;
    int eventArgument = 0;
    int textArgument = 0;
};

struct ModLuaApiFeature
{
    std::string name;
    uint32_t revision = 0;
};

struct ModLuaApi
{
    // "1.0": the content contract's version (ContentModApiMajor, ContentModApiMinor).
    std::string version;
    // The Lua library names a mod's environment has (`string`, `table` and `math` as read-only tables).
    std::vector<std::string> library;
    std::vector<ModLuaApiFeature> features;
    std::vector<ModLuaApiEntry> entries;

    const ModLuaApiEntry *find(std::string_view name) const;
};

// The contract, read once from the embedded game/events/ModLuaApi.yml. A contract that does not read is a build
// error the unit tests catch ("mod lua api contract reads").
const ModLuaApi &modLuaApi();
// Reads a contract's text; false with the reason.
bool readModLuaApi(const std::string &yamlText, ModLuaApi &api, std::string &errorMessage);
const char *modLuaApiKindName(ModLuaApiKind kind);
// The reference for people and agents: every entry with its arguments, kind, scope, version and description, after
// the library and features (`oymap event-functions --mod`, `oymap script-reference`).
std::string modLuaApiReference();

// The most a mod's handler (or a script's top level) may allocate beyond what the state held when it began.
inline constexpr size_t ModLuaAllocationCap = size_t(32) * 1024 * 1024;
// The most messages, sounds, spells, spawns and items one handler call queues.
inline constexpr size_t ModLuaQueueCap = 64;
// The event numbers mod.on gives its observers in each program (the map's and the global one): above the band of
// the mods' map additions (ContentModMapEventLast) and below the numbers the game's scripts use.
inline constexpr uint16_t ModLuaObserverEventFirst = 64900;
inline constexpr uint16_t ModLuaObserverEventLast = 64999;

// Who a chunk of mod Lua belongs to and what it may touch.
struct ModLuaOwner
{
    std::string modId;
    // The numbers its scripts may write or register, by id domain (qbits, awards, autonotes, npc_topics): its own
    // ranges and its required mods'; qbits also those writes_qbits names.
    std::unordered_map<std::string, std::vector<std::pair<uint32_t, uint32_t>>> ownedRanges;
    // mod.yml `aliases`: "items/seal" to 14002; a required mod's as "items/<mod>:seal".
    std::unordered_map<std::string, uint32_t> aliases;

    bool owns(std::string_view domain, uint32_t id) const;
};

// One script of a mod, for one program (a map's or the global one).
struct ModLuaChunk
{
    std::shared_ptr<const ModLuaOwner> owner;
    // Its path in the mod's folder: maps/bloodmoon.lua, events/cellar.lua.
    std::string path;
    std::string text;
    // The script of a map the mod itself adds (maps/<stem>.lua): SetMapMetadata is its.
    bool ownMap = false;

    // "@mods/<mod>/<path>": errors and tracebacks name the mod and the file.
    std::string chunkName() const;
};

// The QBits and player bits a chunk's text writes by a literal number (evt.SetQuestBit(n), evt.ClearQuestBit(n),
// SetPlayerBit(n), ClearPlayerBit(PlayerBit(n)), ...) that its owner may not write, as "mods/<mod>/<path>:<line>: ..."
// problems: refused when the mod is checked, before any of it runs.
std::vector<std::string> modLuaOwnedWriteProblems(const ModLuaChunk &chunk);

// The names a chunk calls through `evt.` that the contract lacks, as "<path>:<line>: evt.<name>" (oymap mod check).
std::vector<std::string> modLuaUnknownEvtCalls(const std::string &path, const std::string &text);
}
