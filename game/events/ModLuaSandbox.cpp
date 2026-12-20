#include "game/events/ModLuaSandbox.h"

#include "engine/scripting/LuaStateOwner.h"

#include <algorithm>
#include <iostream>
#include <optional>

namespace OpenYAMM::Game
{
namespace
{
int SandboxRegistryKey = 0;

// The trusted half of the mod API, run once in the state's own globals: what a checked call hands on to. It reaches
// the game's support library (eventSupport) and evt, which a mod's environment never does. Errors use level 0: the
// sandbox's message handler puts the mod's file and line in front.
constexpr char PreludeText[] = R"lua(
local api = {}
__modapi = api
api.aliases = {}

local support = eventSupport

local function metaScope(scopeName)
    evt.meta = evt.meta or {}
    evt.meta[scopeName] = evt.meta[scopeName] or {}
    local meta = evt.meta[scopeName]
    meta.onLoad = meta.onLoad or {}
    meta.onLeave = meta.onLeave or {}
    meta.timers = meta.timers or {}
    meta.owners = meta.owners or {}
    return meta
end

function api.registerEvent(owner, eventId, title, handler, hint)
    support.registerEvent(eventId, title, handler, hint)
    metaScope("map").owners[eventId] = owner
end

function api.registerGlobalEvent(owner, eventId, title, handler, hint)
    support.registerGlobalEvent(eventId, title, handler, hint)
    metaScope("global").owners[eventId] = owner
end

local metadataKeys = {onLoad = true, onLeave = true, openedChestIds = true, timers = true, contextActions = true,
    levitateTrapEvents = true}

function api.setMapMetadata(metadata)
    if type(metadata) ~= "table" then
        error("SetMapMetadata takes a table", 0)
    end

    local copy = {}

    for key, value in pairs(metadata) do
        if not metadataKeys[key] then
            error("SetMapMetadata: '" .. tostring(key) .. "' is no key a mod's map sets", 0)
        end

        copy[key] = value
    end

    support.setMapMetadata(copy)
end

function api.modText(owner, mod, context, text)
    if mod ~= owner then
        error("_ModText: '" .. tostring(mod) .. "' is not this mod (" .. owner .. ")", 0)
    end

    return _ModText(mod, context, text)
end

local function savedKey(owner, key)
    if type(key) ~= "string" or key == "" then
        error("a saved integer's key is a non-empty string", 0)
    end

    return "mod:" .. owner .. ":" .. key
end

function api.get(owner, key, default)
    return evt.GetGlobalVar(savedKey(owner, key), default or 0)
end

function api.set(owner, key, value)
    evt.SetGlobalVar(savedKey(owner, key), value)
end

function api.mapGet(owner, key, default)
    return evt.GetMapVar(savedKey(owner, key), default or 0)
end

function api.mapSet(owner, key, value)
    evt.SetMapVar(savedKey(owner, key), value)
end

function api.ref(owner, domain, name)
    if type(domain) ~= "string" or type(name) ~= "string" then
        error("mod.ref(domain, name) takes two strings", 0)
    end

    local value = api.aliases[owner][domain .. "/" .. name]

    if value == nil then
        error("mod.yml aliases has no " .. domain .. " named '" .. name .. "'", 0)
    end

    return value
end

function api.item(owner, name)
    return api.ref(owner, "items", name)
end

function api.qbit(owner, name)
    return api.ref(owner, "qbits", name)
end

function api.npc(owner, name)
    return api.ref(owner, "npcs", name)
end

function api.id(owner)
    return owner
end

api.features = {}

function api.supports(feature, revision)
    local have = api.features[feature]
    return have ~= nil and have >= (revision or 1)
end

-- The party variables a mod may read and change through a selector; the journal's (QBits, awards, autonotes,
-- inventory, player bits, history, counters) and the map's decoration variables are not among them.
local variableTags = {}

for tag = 0x01, 0x0B do variableTags[tag] = true end
for tag = 0x0D, 0x0E do variableTags[tag] = true end
for tag = 0x12, 0x7A do variableTags[tag] = true end
for tag = 0xE0, 0xE6 do variableTags[tag] = true end
for _, tag in ipairs({0xF0, 0xF3, 0xF4, 0x132, 0x13A, 0x140, 0x141, 0x142, 0x143, 0x144}) do
    variableTags[tag] = true
end

-- AutonotesBits shares 0xE1 with IsIntellectMoreThanBase.
local refusedNames = {AutonotesBits = true}

api.variables = {}

for name, tag in pairs(support.varTag) do
    if variableTags[tag] and not refusedNames[name] then
        api.variables[name] = tag
    end
end

local observerKinds = {map_enter = true, map_leave = true, monster_killed = true, dialogue_topic = true,
    time_of_day = true}

local function freeObserverId(tableName)
    for eventId = api.observerFirst, api.observerLast do
        if evt[tableName][eventId] == nil then
            return eventId
        end
    end

    error("mod.on: more than " .. (api.observerLast - api.observerFirst + 1) .. " observers in one program", 0)
end

local function appendList(meta, field, eventId)
    meta[field] = meta[field] or {}
    table.insert(meta[field], eventId)
end

function api.on(owner, kind, filter, handler)
    if not observerKinds[kind] then
        error("mod.on: no observer '" .. tostring(kind) .. "' (map_enter, map_leave, monster_killed, "
            .. "dialogue_topic, time_of_day)", 0)
    end

    if type(filter) ~= "table" then
        error("mod.on: the filter is a table ({} for every one)", 0)
    end

    local scopeName = api.scope()
    local meta = metaScope(scopeName)
    local wanted = {}

    for key, value in pairs(filter) do
        wanted[key] = value
    end

    local hour
    local minute

    if kind == "time_of_day" then
        hour = wanted.hour
        minute = wanted.minute or 0

        if math.type(hour) ~= "integer" or hour < 0 or hour > 23 or math.type(minute) ~= "integer"
            or minute < 0 or minute > 59 then
            error("mod.on: time_of_day needs {hour = 0-23[, minute = 0-59]}", 0)
        end
    end

    local function run(payload)
        for key, value in pairs(wanted) do
            if payload[key] ~= value then
                return
            end
        end

        handler(payload)
    end

    local eventId = freeObserverId(scopeName)
    local body

    if kind == "monster_killed" then
        body = function()
            local context = evt.GetHookContext()
            run({map = evt.GetCurrentMapName(), monster = context.monsterId, actor = context.actorIndex,
                group = context.group, byParty = context.byParty})
        end
        appendList(meta, "monsterKilledHooks", eventId)
    elseif kind == "dialogue_topic" then
        body = function()
            local context = evt.GetHookContext()
            run({map = evt.GetCurrentMapName(), topic = context.topicId})
        end
        appendList(meta, "dialogueTopicHooks", eventId)
    elseif kind == "time_of_day" then
        body = function()
            run({map = evt.GetCurrentMapName(), hour = hour, minute = minute})
        end
        table.insert(meta.timers, {eventId = eventId, sourceEventId = eventId, origin = "legacy",
            triggerKind = "timer", scheduleKind = "daily", startHour = hour, startMinute = minute})
    elseif kind == "map_enter" then
        body = function()
            run({map = evt.GetCurrentMapName(), cause = evt.GetMapEnterCause()})
        end
        appendList(meta, "onLoad", eventId)
    else
        body = function()
            run({map = evt.GetCurrentMapName()})
        end
        appendList(meta, "onLeave", eventId)
    end

    support.registerScopeEvent(scopeName, scopeName, eventId, "mod:" .. owner .. ":" .. kind, body)
    meta.owners[eventId] = owner
end
)lua";

const ModLuaApiEntry &entryAt(size_t index)
{
    return modLuaApi().entries[index];
}

// Pushes the value at a dotted path of the globals ("evt.StatusText"), nil when any part is missing.
void pushGlobalPath(lua_State *pLuaState, const std::string &path)
{
    lua_pushglobaltable(pLuaState);
    size_t begin = 0;

    while (begin <= path.size())
    {
        const size_t end = std::min(path.find('.', begin), path.size());

        if (!lua_istable(pLuaState, -1))
        {
            lua_pop(pLuaState, 1);
            lua_pushnil(pLuaState);
            return;
        }

        lua_getfield(pLuaState, -1, path.substr(begin, end - begin).c_str());
        lua_remove(pLuaState, -2);
        begin = end + 1;
    }
}

int refuseWrite(lua_State *pLuaState)
{
    return luaL_error(pLuaState, "the mod API's tables are read-only");
}

// Replaces the table on top of the stack with a read-only view of it: reads pass through, writes fail, and the
// metatable stays hidden.
void makeReadOnly(lua_State *pLuaState)
{
    lua_newtable(pLuaState);
    lua_newtable(pLuaState);
    lua_pushvalue(pLuaState, -3);
    lua_setfield(pLuaState, -2, "__index");
    lua_pushcfunction(pLuaState, refuseWrite);
    lua_setfield(pLuaState, -2, "__newindex");
    lua_pushboolean(pLuaState, 0);
    lua_setfield(pLuaState, -2, "__metatable");
    lua_setmetatable(pLuaState, -2);
    lua_remove(pLuaState, -2);
}

// Pushes a read-only deep copy of the value at `index` (a constant table of the game's scripts): a mod gets its own
// copy, so no mod can change what another sees.
void pushReadOnlyCopy(lua_State *pLuaState, int index, int depth)
{
    index = lua_absindex(pLuaState, index);

    if (!lua_istable(pLuaState, index) || depth > 8)
    {
        lua_pushvalue(pLuaState, index);
        return;
    }

    lua_newtable(pLuaState);
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, index) != 0)
    {
        if (lua_type(pLuaState, -1) == LUA_TFUNCTION)
        {
            lua_pop(pLuaState, 1);
            continue;
        }

        lua_pushvalue(pLuaState, -2);
        pushReadOnlyCopy(pLuaState, -2, depth + 1);
        lua_settable(pLuaState, -5);
        lua_pop(pLuaState, 1);
    }

    makeReadOnly(pLuaState);
}

// Sets `value` (top of the stack, popped) at a dotted path of the table at `tableIndex`, making plain tables on the
// way.
void setPath(lua_State *pLuaState, int tableIndex, const std::string &path)
{
    tableIndex = lua_absindex(pLuaState, tableIndex);
    lua_pushvalue(pLuaState, tableIndex);
    size_t begin = 0;

    for (size_t dot = path.find('.'); dot != std::string::npos; dot = path.find('.', begin))
    {
        const std::string part = path.substr(begin, dot - begin);

        if (lua_getfield(pLuaState, -1, part.c_str()) != LUA_TTABLE)
        {
            lua_pop(pLuaState, 1);
            lua_newtable(pLuaState);
            lua_pushvalue(pLuaState, -1);
            lua_setfield(pLuaState, -3, part.c_str());
        }

        lua_remove(pLuaState, -2);
        begin = dot + 1;
    }

    lua_pushvalue(pLuaState, -2);
    lua_setfield(pLuaState, -2, path.substr(begin).c_str());
    lua_pop(pLuaState, 2);
}

std::string firstLine(const std::string &text)
{
    return text.substr(0, text.find('\n'));
}

// "mods/<mod>/<path>:<line>" of a Lua function, from its debug information.
std::string definitionPlace(lua_State *pLuaState, int functionIndex)
{
    lua_Debug debug = {};
    lua_pushvalue(pLuaState, functionIndex);

    if (lua_getinfo(pLuaState, ">S", &debug) == 0 || debug.source == nullptr || debug.source[0] != '@')
    {
        return "?";
    }

    return std::string(debug.source + 1) + ":" + std::to_string(debug.linedefined);
}

const char *kindPhrase(ModLuaApiKind kind)
{
    switch (kind)
    {
        case ModLuaApiKind::Register: return "registers, at a script's top level only";
        case ModLuaApiKind::Action: return "changes the game, in a handler only and never in a predicate";
        case ModLuaApiKind::Draw: return "draws the dice, in a handler only and never in a predicate";
        case ModLuaApiKind::Query: return "reads the game, in a handler or a predicate only";
        default: return "";
    }
}

constexpr uint32_t QBitsTag = 0x10;
constexpr uint32_t AwardsTag = 0x0C;
constexpr uint32_t AutonotesTag = 0xDF;
constexpr uint32_t MapVarFirstTag = 0x7B;
constexpr uint32_t MapVarLastTag = 0xC5;
constexpr uint32_t PlayerBitsTag = 0xE7;

// The number an owned argument names: the value itself, but for player bits also PlayerBit(n), the selector n * 65536 +
// PlayerBitsTag (event_support.lua ensurePackedSelector). A value above 0xFFFF that is no such selector would be taken
// as another variable's selector, so it names nothing.
std::optional<uint32_t> ownedArgumentId(const std::string &domain, lua_Integer value)
{
    if (domain == "player_bits" && value > 0xFFFF)
    {
        const bool playerBit = (value & 0xFFFF) == PlayerBitsTag && (value >> 16) <= 0xFFFFFFFFll;
        return playerBit ? std::optional<uint32_t>(static_cast<uint32_t>(value >> 16)) : std::nullopt;
    }

    if (value <= 0 || value > 0xFFFFFFFFll)
    {
        return std::nullopt;
    }

    return static_cast<uint32_t>(value);
}
}

ModLuaSandbox::ModLuaSandbox(Engine::LuaStateOwner &lua)
    : m_lua(lua)
{
    lua_State *pLuaState = m_lua.state();
    m_baseAllocator = lua_getallocf(pLuaState, &m_pBaseAllocatorData);
    lua_setallocf(pLuaState, allocate, this);
    lua_pushlightuserdata(pLuaState, &SandboxRegistryKey);
    lua_pushlightuserdata(pLuaState, this);
    lua_rawset(pLuaState, LUA_REGISTRYINDEX);
}

ModLuaSandbox::~ModLuaSandbox()
{
    lua_State *pLuaState = m_lua.state();

    if (pLuaState == nullptr)
    {
        return;
    }

    lua_pushlightuserdata(pLuaState, &SandboxRegistryKey);
    lua_pushnil(pLuaState);
    lua_rawset(pLuaState, LUA_REGISTRYINDEX);
    // The state lives on (its owner closes it): its blocks go back through the allocator they came from.
    lua_setallocf(pLuaState, m_baseAllocator, m_pBaseAllocatorData);
}

ModLuaSandbox *ModLuaSandbox::fromState(lua_State *pLuaState)
{
    lua_pushlightuserdata(pLuaState, &SandboxRegistryKey);
    lua_rawget(pLuaState, LUA_REGISTRYINDEX);
    ModLuaSandbox *pSandbox = static_cast<ModLuaSandbox *>(lua_touserdata(pLuaState, -1));
    lua_pop(pLuaState, 1);
    return pSandbox;
}

void *ModLuaSandbox::allocate(void *pUserData, void *pBlock, size_t oldSize, size_t newSize)
{
    ModLuaSandbox &sandbox = *static_cast<ModLuaSandbox *>(pUserData);
    // Without a block, oldSize is the kind of object Lua makes.
    const int64_t previous = pBlock != nullptr ? static_cast<int64_t>(oldSize) : 0;
    const int64_t next = static_cast<int64_t>(newSize);

    // Only growth can be refused: Lua counts on shrinking and freeing to work.
    if (next > previous && sandbox.m_allocationLimit != 0
        && sandbox.m_liveBytes - previous + next > sandbox.m_allocationLimit)
    {
        return nullptr;
    }

    void *pResult = sandbox.m_baseAllocator(sandbox.m_pBaseAllocatorData, pBlock, oldSize, newSize);

    if (newSize == 0)
    {
        sandbox.m_liveBytes -= previous;
    }
    else if (pResult != nullptr)
    {
        sandbox.m_liveBytes += next - previous;
    }

    return pResult;
}

bool ModLuaSandbox::install(std::string &errorMessage)
{
    if (m_installed)
    {
        return true;
    }

    lua_State *pLuaState = m_lua.state();
    lua_getglobal(pLuaState, "eventSupport");
    const bool hasSupport = lua_istable(pLuaState, -1);
    lua_pop(pLuaState, 1);

    if (!hasSupport)
    {
        errorMessage = "the mod API needs the event support library in the state";
        return false;
    }

    std::optional<std::string> preludeError;

    if (!m_lua.runChunk(PreludeText, "=modapi", preludeError))
    {
        errorMessage = "the mod API prelude failed: " + preludeError.value_or("?");
        return false;
    }

    const ModLuaApi &api = modLuaApi();
    lua_getglobal(pLuaState, "__modapi");
    lua_pushinteger(pLuaState, ModLuaObserverEventFirst);
    lua_setfield(pLuaState, -2, "observerFirst");
    lua_pushinteger(pLuaState, ModLuaObserverEventLast);
    lua_setfield(pLuaState, -2, "observerLast");
    lua_pushlightuserdata(pLuaState, this);
    lua_pushcclosure(pLuaState, currentScope, 1);
    lua_setfield(pLuaState, -2, "scope");
    lua_getfield(pLuaState, -1, "features");

    for (const ModLuaApiFeature &feature : api.features)
    {
        lua_pushinteger(pLuaState, feature.revision);
        lua_setfield(pLuaState, -2, feature.name.c_str());
    }

    lua_pop(pLuaState, 1);
    lua_getfield(pLuaState, -1, "variables");
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, -2) != 0)
    {
        m_variableTags.insert(static_cast<uint32_t>(lua_tointeger(pLuaState, -1)));
        lua_pop(pLuaState, 1);
    }

    lua_pop(pLuaState, 2);

    // The table every mod's environment reads through.
    lua_newtable(pLuaState);
    const int apiIndex = lua_gettop(pLuaState);

    for (const std::string &name : api.library)
    {
        lua_getglobal(pLuaState, name.c_str());

        if (lua_istable(pLuaState, -1))
        {
            makeReadOnly(pLuaState);
        }

        lua_setfield(pLuaState, apiIndex, name.c_str());
    }

    for (size_t index = 0; index < api.entries.size(); ++index)
    {
        const ModLuaApiEntry &entry = api.entries[index];
        pushGlobalPath(pLuaState, entry.implementation);

        if (entry.kind == ModLuaApiKind::Value)
        {
            if (entry.spread && lua_istable(pLuaState, -1))
            {
                lua_pushnil(pLuaState);

                while (lua_next(pLuaState, -2) != 0)
                {
                    // A name the contract lists keeps its entry.
                    lua_pushvalue(pLuaState, -2);
                    const bool free = lua_type(pLuaState, -3) == LUA_TSTRING
                        && lua_rawget(pLuaState, apiIndex) == LUA_TNIL;

                    if (!free)
                    {
                        lua_pop(pLuaState, 2);
                        continue;
                    }

                    lua_pop(pLuaState, 1);
                    lua_pushvalue(pLuaState, -2);
                    lua_insert(pLuaState, -2);
                    lua_rawset(pLuaState, apiIndex);
                }

                lua_pop(pLuaState, 1);
                continue;
            }

            pushReadOnlyCopy(pLuaState, -1, 0);
            lua_remove(pLuaState, -2);
            setPath(pLuaState, apiIndex, entry.name);
            continue;
        }

        // The function goes in as the closure's third upvalue; a missing one (evt's actions while a program's
        // metadata is read) fails only when called.
        lua_pushlightuserdata(pLuaState, this);
        lua_insert(pLuaState, -2);
        lua_pushinteger(pLuaState, static_cast<lua_Integer>(index));
        lua_insert(pLuaState, -2);
        lua_pushcclosure(pLuaState, trampoline, 3);
        setPath(pLuaState, apiIndex, entry.name);
    }

    // The API's own sub-tables (evt, mod) become read-only too.
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, apiIndex) != 0)
    {
        if (lua_istable(pLuaState, -1) && lua_getmetatable(pLuaState, -1) == 0)
        {
            makeReadOnly(pLuaState);
            lua_pushvalue(pLuaState, -2);
            lua_insert(pLuaState, -2);
            lua_rawset(pLuaState, apiIndex);
        }
        else
        {
            if (lua_istable(pLuaState, -1))
            {
                lua_pop(pLuaState, 1);
            }

            lua_pop(pLuaState, 1);
        }
    }

    m_apiReference = luaL_ref(pLuaState, LUA_REGISTRYINDEX);
    m_installed = true;
    return true;
}

size_t ModLuaSandbox::ownerIndex(const std::shared_ptr<const ModLuaOwner> &owner)
{
    for (size_t index = 0; index < m_owners.size(); ++index)
    {
        if (m_owners[index].owner->modId == owner->modId)
        {
            return index;
        }
    }

    lua_State *pLuaState = m_lua.state();
    // The mod's globals: its own table, reading through to the API, never to the game's globals.
    lua_newtable(pLuaState);
    lua_newtable(pLuaState);
    lua_rawgeti(pLuaState, LUA_REGISTRYINDEX, m_apiReference);
    lua_setfield(pLuaState, -2, "__index");
    lua_pushboolean(pLuaState, 0);
    lua_setfield(pLuaState, -2, "__metatable");
    lua_setmetatable(pLuaState, -2);
    OwnerRecord record;
    record.owner = owner;
    record.environmentReference = luaL_ref(pLuaState, LUA_REGISTRYINDEX);

    // Its aliases, for mod.ref.
    lua_getglobal(pLuaState, "__modapi");
    lua_getfield(pLuaState, -1, "aliases");
    lua_newtable(pLuaState);

    for (const auto &[key, value] : owner->aliases)
    {
        lua_pushinteger(pLuaState, value);
        lua_setfield(pLuaState, -2, key.c_str());
    }

    lua_setfield(pLuaState, -2, owner->modId.c_str());
    lua_pop(pLuaState, 2);
    m_owners.push_back(std::move(record));
    return m_owners.size() - 1;
}

bool ModLuaSandbox::runChunk(const ModLuaChunk &chunk, ScriptedEventScope scope, std::string &errorMessage)
{
    errorMessage.clear();

    if (chunk.owner == nullptr)
    {
        errorMessage = chunk.path + ": a mod's chunk needs its owner";
        return false;
    }

    if (!install(errorMessage))
    {
        return false;
    }

    lua_State *pLuaState = m_lua.state();
    const size_t owner = ownerIndex(chunk.owner);
    const std::string chunkName = chunk.chunkName();

    if (luaL_loadbufferx(pLuaState, chunk.text.data(), chunk.text.size(), chunkName.c_str(), "t") != LUA_OK)
    {
        errorMessage = lua_tostring(pLuaState, -1);
        lua_pop(pLuaState, 1);
        return false;
    }

    // A main chunk's one upvalue is its _ENV.
    lua_rawgeti(pLuaState, LUA_REGISTRYINDEX, m_owners[owner].environmentReference);

    if (lua_setupvalue(pLuaState, -2, 1) == nullptr)
    {
        lua_pop(pLuaState, 2);
    }

    CallRecord record;
    record.owner = owner;
    record.kind = FrameKind::TopLevel;
    record.scope = scope;
    record.ownMap = chunk.ownMap;
    record.where = chunkName.substr(1);
    m_records.push_back(std::move(record));
    pushOwnedCall(pLuaState, -1, m_records.size() - 1);
    lua_remove(pLuaState, -2);

    std::optional<std::string> callError;

    if (!m_lua.call(0, 0, callError))
    {
        errorMessage = firstLine(callError.value_or("?"));
        return false;
    }

    return true;
}

void ModLuaSandbox::pushOwnedCall(lua_State *pLuaState, int functionIndex, size_t record)
{
    functionIndex = lua_absindex(pLuaState, functionIndex);
    lua_pushlightuserdata(pLuaState, this);
    lua_pushinteger(pLuaState, static_cast<lua_Integer>(record));
    lua_pushvalue(pLuaState, functionIndex);
    lua_pushcclosure(pLuaState, ownedCall, 3);
}

std::string_view ModLuaSandbox::currentOwner() const
{
    if (m_frames.empty() || m_frames.back().kind == FrameKind::Game)
    {
        return {};
    }

    return m_owners[m_records[m_frames.back().record].owner].owner->modId;
}

void ModLuaSandbox::enterGameCode()
{
    pushFrame(FrameKind::Game, 0);
}

void ModLuaSandbox::leaveGameCode()
{
    popFrame();
}

void ModLuaSandbox::setHandlerEndedCheck(std::function<bool()> check)
{
    m_handlerEndedCheck = std::move(check);
}

const std::vector<std::string> &ModLuaSandbox::loggedErrors() const
{
    return m_loggedErrors;
}

void ModLuaSandbox::pushFrame(FrameKind kind, size_t record)
{
    Frame frame;
    frame.kind = kind;
    frame.record = record;
    // The game's code inside a mod's handler counts against the mod's cap, which set it going.
    frame.allocationLimit = m_allocationLimit;

    if (kind != FrameKind::Game)
    {
        const int64_t limit = m_liveBytes + static_cast<int64_t>(ModLuaAllocationCap);
        frame.allocationLimit = m_allocationLimit != 0 ? std::min(m_allocationLimit, limit) : limit;
    }

    m_frames.push_back(frame);
    m_allocationLimit = frame.allocationLimit;
}

void ModLuaSandbox::popFrame()
{
    m_frames.pop_back();
    m_allocationLimit = m_frames.empty() ? 0 : m_frames.back().allocationLimit;
}

void ModLuaSandbox::logError(size_t record, const std::string &message)
{
    const std::string logged = "Mod " + m_owners[m_records[record].owner].owner->modId + ": " + message;
    std::cerr << logged << '\n';
    m_loggedErrors.push_back(logged);
}

int ModLuaSandbox::currentScope(lua_State *pLuaState)
{
    const ModLuaSandbox &sandbox = *static_cast<const ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));
    const bool global = !sandbox.m_frames.empty() && sandbox.m_frames.back().kind != FrameKind::Game
        && sandbox.m_records[sandbox.m_frames.back().record].scope == ScriptedEventScope::Global;
    lua_pushstring(pLuaState, global ? "global" : "map");
    return 1;
}

int ModLuaSandbox::messageHandler(lua_State *pLuaState)
{
    const char *pMessage = lua_tostring(pLuaState, 1);

    if (pMessage == nullptr)
    {
        lua_pushstring(pLuaState, "an error that is not a string");
        pMessage = lua_tostring(pLuaState, -1);
    }

    // A message Lua placed in the mod's file already says where; one from the game's side (a bad argument to an evt
    // function) gets the innermost line of the mod's own code.
    if (std::string_view(pMessage).starts_with("mods/"))
    {
        lua_pushstring(pLuaState, pMessage);
        return 1;
    }

    lua_Debug debug = {};

    for (int level = 1; lua_getstack(pLuaState, level, &debug) != 0; ++level)
    {
        if (lua_getinfo(pLuaState, "Sl", &debug) != 0 && debug.source != nullptr
            && std::string_view(debug.source).starts_with("@mods/") && debug.currentline > 0)
        {
            lua_pushfstring(pLuaState, "%s:%d: %s", debug.source + 1, debug.currentline, pMessage);
            return 1;
        }
    }

    lua_pushstring(pLuaState, pMessage);
    return 1;
}

int ModLuaSandbox::ownedCall(lua_State *pLuaState)
{
    ModLuaSandbox &sandbox = *static_cast<ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));
    const size_t record = static_cast<size_t>(lua_tointeger(pLuaState, lua_upvalueindex(2)));

    if (sandbox.m_records[record].disabled)
    {
        return 0;
    }

    const int argumentCount = lua_gettop(pLuaState);
    lua_pushcfunction(pLuaState, messageHandler);
    lua_insert(pLuaState, 1);
    lua_pushvalue(pLuaState, lua_upvalueindex(3));
    lua_insert(pLuaState, 2);
    sandbox.pushFrame(sandbox.m_records[record].kind, record);
    const int status = lua_pcall(pLuaState, argumentCount, LUA_MULTRET, 1);
    sandbox.popFrame();

    if (status == LUA_OK)
    {
        lua_remove(pLuaState, 1);
        return lua_gettop(pLuaState);
    }

    if (status == LUA_ERRMEM)
    {
        lua_pop(pLuaState, 1);
        lua_pushfstring(pLuaState, "%s: ran past its memory cap of %d MiB", sandbox.m_records[record].where.c_str(),
            static_cast<int>(ModLuaAllocationCap / (1024 * 1024)));
    }

    // The top level fails its chunk; a shut chest ends the event as the game means it to.
    if (sandbox.m_records[record].kind == FrameKind::TopLevel
        || (sandbox.m_handlerEndedCheck && sandbox.m_handlerEndedCheck()))
    {
        return lua_error(pLuaState);
    }

    {
        const char *pMessage = lua_tostring(pLuaState, -1);
        sandbox.logError(record, firstLine(pMessage != nullptr ? pMessage : "?") + " (the handler is off until the "
            "map loads again)");
    }

    sandbox.m_records[record].disabled = true;
    lua_settop(pLuaState, 0);
    return 0;
}

std::string ModLuaSandbox::checkCall(lua_State *pLuaState, const ModLuaApiEntry &entry)
{
    if (m_frames.empty() || m_frames.back().kind == FrameKind::Game)
    {
        return entry.name + " is for a mod's script";
    }

    Frame &frame = m_frames.back();
    const CallRecord &caller = m_records[frame.record];
    const ModLuaOwner &owner = *m_owners[caller.owner].owner;
    const bool allowed = [&]
    {
        switch (entry.kind)
        {
            case ModLuaApiKind::Register: return frame.kind == FrameKind::TopLevel;
            case ModLuaApiKind::Action:
            case ModLuaApiKind::Draw: return frame.kind == FrameKind::Handler;
            case ModLuaApiKind::Query: return frame.kind != FrameKind::TopLevel;
            default: return true;
        }
    }();

    if (!allowed)
    {
        return entry.name + " " + kindPhrase(entry.kind);
    }

    if (entry.scope == ModLuaApiScope::Map && caller.scope != ScriptedEventScope::Map)
    {
        return entry.name + " is for a map's script";
    }

    if (entry.scope == ModLuaApiScope::Global && caller.scope != ScriptedEventScope::Global)
    {
        return entry.name + " is for a global script (mod.yml scripts: without a map)";
    }

    if (entry.ownMapOnly && !caller.ownMap)
    {
        return entry.name + " is for the script of a map the mod adds";
    }

    if (entry.queued && ++frame.queued > ModLuaQueueCap)
    {
        return entry.name + ": one handler queued more than " + std::to_string(ModLuaQueueCap)
            + " messages, sounds, items, spells and monsters";
    }

    if (entry.ownedArgument != 0)
    {
        const lua_Integer value = luaL_checkinteger(pLuaState, entry.ownedArgument);
        const std::optional<uint32_t> id = ownedArgumentId(entry.ownedDomain, value);

        if (!id || *id == 0 || !owner.owns(entry.ownedDomain, *id))
        {
            return entry.name + "(" + std::to_string(id ? lua_Integer(*id) : value) + "): not the mod's "
                + entry.ownedDomain
                + (entry.ownedDomain == "qbits"
                    ? " (its own range, a required mod's, or one mod.yml writes_qbits names)"
                    : " (its own range or a required mod's)");
        }
    }

    if (entry.selectorArgument != 0)
    {
        const lua_Integer selector = luaL_checkinteger(pLuaState, entry.selectorArgument);
        const uint32_t tag = static_cast<uint32_t>(selector & 0xFFFF);
        const uint32_t index = static_cast<uint32_t>((selector >> 16) & 0xFFFFFFFF);
        const char *pDomain = tag == QBitsTag ? "qbits" : tag == AwardsTag ? "awards"
            : tag == AutonotesTag ? "autonotes" : nullptr;
        const bool permitted = selector >= 0
            && (pDomain != nullptr ? owner.owns(pDomain, index)
                : (tag >= MapVarFirstTag && tag <= MapVarLastTag && index == 0) || m_variableTags.contains(tag));

        if (!permitted)
        {
            return entry.name + ": the variable " + std::to_string(selector) + " is not the mod's to change";
        }
    }

    if (entry.eventArgument != 0)
    {
        const lua_Integer eventId = luaL_checkinteger(pLuaState, entry.eventArgument);

        if (eventId <= 0 || eventId > 0xFFFF
            || (eventId >= ModLuaObserverEventFirst && eventId <= ModLuaObserverEventLast))
        {
            return entry.name + ": " + std::to_string(eventId) + " is no event number a mod registers";
        }

        if (entry.eventTable != "map" && !owner.owns("npc_topics", static_cast<uint32_t>(eventId)))
        {
            return entry.name + ": " + std::to_string(eventId) + " is not in the mod's npc_topics range";
        }

        bool taken = false;
        const int top = lua_gettop(pLuaState);

        if (lua_getglobal(pLuaState, "evt") == LUA_TTABLE
            && lua_getfield(pLuaState, -1, entry.eventTable.c_str()) == LUA_TTABLE)
        {
            taken = lua_rawgeti(pLuaState, -1, eventId) != LUA_TNIL;
        }

        lua_settop(pLuaState, top);

        if (taken)
        {
            return entry.name + ": event " + std::to_string(eventId) + " is already registered on this "
                + (entry.eventTable == "map" ? "map" : "game") + "; use a free number";
        }
    }

    if (entry.handlerArgument != 0 && !(entry.handlerMayBeNil && lua_isnoneornil(pLuaState, entry.handlerArgument)))
    {
        luaL_checktype(pLuaState, entry.handlerArgument, LUA_TFUNCTION);
        CallRecord record;
        record.owner = caller.owner;
        record.kind = entry.predicate ? FrameKind::Predicate : FrameKind::Handler;
        record.scope = caller.scope;
        record.ownMap = caller.ownMap;
        record.where = definitionPlace(pLuaState, entry.handlerArgument);
        m_records.push_back(std::move(record));
        pushOwnedCall(pLuaState, entry.handlerArgument, m_records.size() - 1);
        lua_replace(pLuaState, entry.handlerArgument);
    }

    if (entry.passesOwner)
    {
        lua_pushlstring(pLuaState, owner.modId.data(), owner.modId.size());
        lua_insert(pLuaState, 1);
    }

    return {};
}

int ModLuaSandbox::trampoline(lua_State *pLuaState)
{
    ModLuaSandbox &sandbox = *static_cast<ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));
    const ModLuaApiEntry &entry = entryAt(static_cast<size_t>(lua_tointeger(pLuaState, lua_upvalueindex(2))));

    // The problem goes on the stack before the string is gone: lua_error does not return.
    bool refused = false;

    {
        const std::string problem = sandbox.checkCall(pLuaState, entry);

        if (!problem.empty())
        {
            luaL_where(pLuaState, 1);
            lua_pushlstring(pLuaState, problem.data(), problem.size());
            lua_concat(pLuaState, 2);
            refused = true;
        }
        else if (lua_isnil(pLuaState, lua_upvalueindex(3)))
        {
            luaL_where(pLuaState, 1);
            lua_pushfstring(pLuaState, "%s is not available here", entry.name.c_str());
            lua_concat(pLuaState, 2);
            refused = true;
        }
    }

    if (refused)
    {
        return lua_error(pLuaState);
    }

    const int argumentCount = lua_gettop(pLuaState);
    lua_pushvalue(pLuaState, lua_upvalueindex(3));
    lua_insert(pLuaState, 1);
    lua_call(pLuaState, argumentCount, LUA_MULTRET);
    return lua_gettop(pLuaState);
}
}
