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
// The mod Lua API (docs/plans/MOD_LUA_API.md "As built"): what a content mod's script may call, read from its one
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

enum class ModLuaApiTypeKind
{
    Any,
    Nil,
    // An integer; `name` says which: empty, "selector", or a constant set (Players, const.Damage).
    Integer,
    Number,
    String,
    Boolean,
    Function,
    Table,
    // A list: items[0] is the element's type.
    List,
    // A table with the named fields.
    Record,
    // One of items.
    Union,
};

struct ModLuaApiField;

// A type of the contract's signatures, read from its text (the type language in ModLuaApi.yml's header).
struct ModLuaApiType
{
    ModLuaApiTypeKind kind = ModLuaApiTypeKind::Any;
    std::string name;
    // T?: nil too.
    bool nilable = false;
    std::vector<ModLuaApiType> items;
    std::vector<ModLuaApiField> fields;
};

struct ModLuaApiField
{
    std::string name;
    ModLuaApiType type;
    // name?: the field may be absent.
    bool optional = false;
};

struct ModLuaApiParameter
{
    std::string name;
    // The type as the contract writes it: "integer", "{string}", "Players", "function?".
    std::string typeText;
    ModLuaApiType type;
    // May be left out or passed nil; only optional parameters follow an optional one.
    bool optional = false;
    // The value the game takes when it is left out, as Lua text; empty when it has none.
    std::string defaultValue;
    std::string doc;
};

// One call form of a function.
struct ModLuaApiSignature
{
    std::vector<ModLuaApiParameter> parameters;
    // The values it returns, in order (a single result may have no name); empty when it returns nothing.
    std::vector<ModLuaApiParameter> results;
    // What this form does, when the entry has several.
    std::string doc;

    size_t requiredCount() const;
};

// The kind of a value passed to a function: a Lua value's type at run time, a literal's in Map Studio.
enum class ModLuaValueKind
{
    Nil,
    // A number with an integer value (5, or 5.0).
    Integer,
    Number,
    String,
    Boolean,
    Function,
    Table,
    // An expression whose type is not known before it runs (Map Studio): it fits any type.
    Unknown,
};

struct ModLuaApiEntry
{
    // The name a script calls: `evt.StatusText`, `RegisterEvent`, `mod.on`, `DoorAction`.
    std::string name;
    // The game's function or value behind it: `name` unless the contract's `impl` says otherwise.
    std::string implementation;
    ModLuaApiKind kind = ModLuaApiKind::Query;
    ModLuaApiScope scope = ModLuaApiScope::Any;
    // Every call form (none for a value).
    std::vector<ModLuaApiSignature> signatures;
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
    // The functions of `self` in a mod's actor behaviour (`self:summon`), which run in a state of their own
    // (ContentModBehaviorState) and have none of `entries`.
    std::vector<ModLuaApiEntry> behavior;

    // Of `entries`, or of `behavior` for a name that starts with "self:".
    const ModLuaApiEntry *find(std::string_view name) const;
};

// The contract, read once from the embedded game/events/ModLuaApi.yml. A contract that does not read is a build
// error the unit tests catch ("mod lua api contract reads").
const ModLuaApi &modLuaApi();
// Reads a contract's text; false with the reason.
bool readModLuaApi(const std::string &yamlText, ModLuaApi &api, std::string &errorMessage);
const char *modLuaApiKindName(ModLuaApiKind kind);
// Reads a type of the signatures' language ("integer", "{text: string, step: integer}", "function?"); false with the
// reason.
bool readModLuaApiType(const std::string &text, ModLuaApiType &type, std::string &errorMessage);
// A type as the contract writes it.
std::string modLuaApiTypeText(const ModLuaApiType &type);
const char *modLuaValueKindName(ModLuaValueKind kind);
// Whether a value of `kind` may be passed as `type` (only the value's kind: a table's fields are the game's to check).
bool modLuaApiTypeAccepts(const ModLuaApiType &type, ModLuaValueKind kind);
// The first form of `entry` a call fits by its arguments' count and kinds (trailing nils dropped), or null. The game
// checks a mod's calls with it, Map Studio a mod's scripts.
const ModLuaApiSignature *modLuaApiMatchSignature(const ModLuaApiEntry &entry,
    const std::vector<ModLuaValueKind> &arguments);
// Empty when the call fits a form, else the error a mod gets: "evt.MoveToMap: no call form takes (integer, string);
// its forms: evt.MoveToMap(...) | ...".
std::string modLuaApiCallProblem(const ModLuaApiEntry &entry, const std::vector<ModLuaValueKind> &arguments);
// A form as a Lua-style declaration: `evt.StatusText(text: string, seconds?: number = 2)`,
// `evt.GetPlayerSkill(slot: integer, skill: integer) -> level: integer, mastery: integer`.
std::string modLuaApiDeclaration(const ModLuaApiEntry &entry, const ModLuaApiSignature &signature);
// The reference for people and agents: every entry with each of its forms as a declaration, its kind, scope, version
// and description, after the library and features (`oymap event-functions --mod`, `oymap script-reference`).
std::string modLuaApiReference();

// Whether mod.on runs this observer's handler as a gameplay observer, which may do little more than count and report.
bool modLuaGameplayObserver(std::string_view observer);
// Whether a gameplay observer may call the function (docs/modding/COMBAT.md "Other observers and queries").
bool modLuaGameplayObserverMayCall(const ModLuaApiEntry &entry);
// Whether a predicate (RegisterCanShowTopic, mod.modify) may call the function: it only reads.
bool modLuaPredicateMayCall(const ModLuaApiEntry &entry);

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

    // Default and largest allowed index for mod.setting.
    std::unordered_map<std::string, std::pair<int, int>> settings;
    std::vector<std::string> endings;
    // mod.yml `replaces_events`: "7d05.blv/501" to the mod whose replacement it supersedes, or "".
    std::unordered_map<std::string, std::string> replacedEvents;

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
    // The map file a map script runs on, lower case; empty for a global script.
    std::string map;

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
