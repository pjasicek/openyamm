#include "game/events/ModLuaSandbox.h"

#include "engine/scripting/LuaStateOwner.h"

#include <algorithm>
#include <iostream>
#include <optional>
#include <utility>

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
api.settings = {}
api.endings = {}
-- [mod]["7d05.blv/501"]: the shipped events its mod.yml replaces_events names, each with the mod it supersedes or "".
api.replaces = {}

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

local function hasTimer(meta, eventId)
    for _, timer in ipairs(meta.timers) do
        if timer.eventId == eventId or timer.sourceEventId == eventId then
            return true
        end
    end
    return false
end

-- What but an interaction runs the event, or nil: replacing it would change what the map does by itself.
local function runsByItself(meta, eventId)
    for field, values in pairs(meta) do
        if field == "onLoad" or field == "onLeave" or field:find("Hooks$") then
            for _, id in ipairs(values) do
                if id == eventId then
                    return field == "onLoad" and "runs when the map loads"
                        or field == "onLeave" and "runs when the party leaves the map" or "is one of the game's hooks"
                end
            end
        end
    end
    return hasTimer(meta, eventId) and "runs on a timer" or nil
end

-- Per mod and event: `previous`, the handler replaced (the game's, or a superseded mod's), and `resumes`, whether it
-- asked the question that waits, so that the answer is its own. One flag an event: co-op, which refuses content mods
-- today, needs one a player.
local replacements = {}

-- Runs what the entry replaced, from its beginning or at the step an answer continues it at.
local function runPrevious(entry, step)
    entry.resumes = false
    if entry.previous ~= nil then
        entry.resumes = evt._RunReplacedEvent(entry.previous, step) == true
        entry.prompts = evt._PromptCount()
    end
end

function api.replaceEvent(owner, eventId, title, handler, hint)
    local map = api.map()
    local superseded = api.replaces[owner][map .. "/" .. eventId]
    if superseded == nil then
        error("mod.replaceEvent: event " .. eventId .. " of " .. map .. " is not in mod.yml replaces_events "
            .. "({map, event, reason})", 0)
    end

    local meta = metaScope("map")
    meta.replaced = meta.replaced or {}
    local by = meta.replaced[eventId]
    if by == owner then
        error("mod.replaceEvent: event " .. eventId .. " is replaced already", 0)
    elseif by ~= nil and by ~= superseded then
        error("mod.replaceEvent: " .. by .. " replaces event " .. eventId .. "; require it and name it in "
            .. "replaces_events supersedes", 0)
    elseif by == nil and evt.map[eventId] ~= nil and meta.owners[eventId] ~= nil then
        error("mod.replaceEvent: event " .. eventId .. " is " .. meta.owners[eventId]
            .. "'s, not the game's", 0)
    end

    local use = runsByItself(meta, eventId)
    if use ~= nil then
        error("mod.replaceEvent: event " .. eventId .. " " .. use .. "; only an interaction can be replaced", 0)
    end
    if title == nil and hint ~= nil then
        error("mod.replaceEvent: a hint needs a title (both nil keep the shipped ones)", 0)
    end

    local entry = {previous = evt.map[eventId], resumes = false}
    replacements[owner] = replacements[owner] or {}
    replacements[owner][eventId] = entry
    meta.replaced[eventId] = owner

    if title ~= nil then
        meta.title[eventId] = nil
        meta.hint[eventId] = nil
        if meta.textContexts ~= nil then meta.textContexts[eventId] = nil end
        meta.owners[eventId] = owner
    end

    -- The rest of the shipped event's metadata (its chest, context action and quest hand-ins) stays.
    support.registerEvent(eventId, title, function(step)
        if step ~= nil and entry.resumes then
            runPrevious(entry, step)
            return
        end
        entry.resumes = false
        if api.isOff(handler) then
            -- The mod's handler failed: the shipped event is back.
            if step == nil then runPrevious(entry) end
            return
        end
        handler(step)
        -- A question of the mod's own after the shipped event's is the one that waits.
        if entry.resumes and entry.prompts ~= evt._PromptCount() then entry.resumes = false end
    end, hint)
end

function api.original(owner, eventId)
    local entry = replacements[owner][eventId]
    runPrevious(entry)
    return not entry.resumes
end

local function freeMapEvent(eventId)
    local meta = metaScope("map")
    -- The stock timer helper removes a previous event, including metadata with no Lua handler.
    local function taken()
        error("map event " .. eventId .. " is already registered", 0)
    end
    for _, key in ipairs({"owners", "title", "hint", "summary", "openedChestIds", "contextActions"}) do
        if meta[key] and meta[key][eventId] ~= nil then taken() end
    end
    for _, list in ipairs({meta.onLoad, meta.onLeave}) do
        for _, id in ipairs(list) do
            if id == eventId then taken() end
        end
    end
    if hasTimer(meta, eventId) then taken() end
    return meta
end

function api.registerMapOnLoadEvent(owner, eventId, title, handler, hint)
    local meta = freeMapEvent(eventId)
    support.registerMapOnLoadEvent(eventId, title, handler, hint)
    meta.owners[eventId] = owner
end

local function checkDelay(seconds)
    if seconds ~= nil and not (seconds >= 0 and seconds < math.huge) then
        error("timer delay must be finite and nonnegative", 0)
    end
end

function api.registerMapTimerEvent(owner, eventId, interval, handler, title, hint, delay)
    local meta = freeMapEvent(eventId)
    if not (interval > 0 and interval < math.huge) then
        error("timer interval must be finite and positive", 0)
    end
    checkDelay(delay)
    support.registerMapTimerEvent(eventId, interval, handler, title, hint, delay)
    meta.owners[eventId] = owner
end

local function checkTimer(owner, eventId)
    local meta = metaScope("map")
    -- The engine controls all timers with the same event number, including global timers.
    if meta.owners[eventId] ~= owner or not hasTimer(meta, eventId) or hasTimer(metaScope("global"), eventId) then
        error("event " .. eventId .. " is not exclusively this mod's map timer", 0)
    end
end

function api.startTimer(owner, eventId, delay)
    checkTimer(owner, eventId)
    checkDelay(delay)
    evt.StartTimer(eventId, delay)
end

function api.stopTimer(owner, eventId)
    checkTimer(owner, eventId)
    evt.StopTimer(eventId)
end

function api.setMonsterBit(actor, bit, on)
    if actor < 0 or actor > 65535 or (bit ~= MonsterBits.Hostile and bit ~= MonsterBits.Invisible) then
        error("evt.SetMonsterBit requires an actor index 0-65535 and one MonsterBits flag", 0)
    end
    evt.SetMonsterBit(actor, bit, on)
end

local function checkActor(name, actor)
    if actor < 0 or actor > 65535 then error(name .. " requires an actor index 0-65535", 0) end
end

function api.mapActorPosition(actor)
    checkActor("evt.GetMapActorPosition", actor)
    return evt.GetMapActorPosition(actor)
end

function api.isMapActorHostile(actor)
    checkActor("evt.IsMapActorHostile", actor)
    return evt.IsMapActorHostile(actor)
end

function api.setMapActorPosition(actor, x, y, z)
    checkActor("evt.SetMapActorPosition", actor)
    for _, value in ipairs({x, y, z}) do
        if not (value >= -100000 and value <= 100000) then
            error("evt.SetMapActorPosition requires a point on the map", 0)
        end
    end
    return evt.SetMapActorPosition(actor, x, y, z)
end

function api.mapActorHp(actor)
    checkActor("evt.GetMapActorHp", actor)
    return evt.GetMapActorHp(actor)
end

function api.setMapActorHp(actor, hp)
    checkActor("evt.SetMapActorHp", actor)
    return evt.SetMapActorHp(actor, hp)
end

function api.reviveMapActor(actor)
    checkActor("evt.ReviveMapActor", actor)
    return evt.ReviveMapActor(actor)
end

function api.setActorBehavior(owner, actor, behavior)
    checkActor("evt.SetActorBehavior", actor)
    if behavior:sub(1, #owner + 1) ~= owner .. "/" then
        error("evt.SetActorBehavior names a behaviour of the mod itself: " .. owner .. "/<name>", 0)
    end
    return evt.SetActorBehavior(actor, behavior)
end

function api.triggerActor(actor, message)
    checkActor("evt.TriggerActor", actor)
    return evt.TriggerActor(actor, message)
end

function api.setChestBit(chest, bit, on)
    if chest < 0 or chest > 65535 or
        (bit ~= ChestFlag.Trapped and bit ~= ChestFlag.ItemsPlaced and bit ~= ChestFlag.Opened) then
        error("evt.SetChestBit requires a chest index 0-65535 and one ChestFlag", 0)
    end
    evt.SetChestBit(chest, bit, on)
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

function api.equipped(slot, item)
    if slot < 0 or slot >= evt.GetPartyMemberCount() or item < 1 or item > 65535 then
        error("PartyMemberHasEquippedItem requires a member slot and an item number", 0)
    end
    return evt.PartyMemberHasEquippedItem(slot, item)
end

function api.setting(owner, key)
    local option = api.settings[owner][key]
    if not option then error("undeclared mod setting " .. key, 0) end
    local value = evt.GetGlobalVar("mod_setting:" .. owner .. ":" .. key, option.initial)
    if value < 0 or value > option.maximum then return option.initial end
    return value
end

function api.ending(owner, key)
    if not api.endings[owner][key] then error("undeclared ending " .. key, 0) end
    local name = "mod_ending:" .. owner .. ":" .. key
    if evt.GetGlobalVar(name, 0) == 0 then evt.SetGlobalVar(name, 1) end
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

function api.mapFileName()
    return evt.GetCurrentMapFile()
end

-- A filter's `map` as the payloads have it: the map's file name in lower case. Another name (the one the game shows)
-- never matches: the log says so, and `oymap mod check` refuses it. The mod still loads, as it did before.
local function mapFilter(kind, name)
    local file = tostring(name):lower()
    if not file:find("%.odm$") and not file:find("%.blv$") then
        api.log(kind .. ": map is the map's file name, such as out09.odm, not " .. tostring(name)
            .. ": this handler never runs")
    end
    return file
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

local damageFields = {sourceKind="string", targetKind="string", sourceMember="integer", targetMember="integer",
    sourceActor="integer", targetActor="integer", sourceMonster="integer", targetMonster="integer",
    attack="string", spellId="integer", weaponItemId="integer", damageType="integer", critical="boolean"}
local gameplayFields = {damage=damageFields, damage_applied=damageFields,
    equipment_changed={member="integer", slot="integer", previousItem="integer", item="integer"},
    spell_cast={member="integer", spellId="integer"}, event_completed={event="integer", scope="string"}}

local function gameplay(owner, kind, filter, handler)
    local wanted = {}
    for key, value in pairs(filter) do
        local expected = key == "map" and "string" or gameplayFields[kind][key]
        if not expected or (math.type(value) or type(value)) ~= expected then
            error(kind .. ": invalid filter " .. tostring(key), 0)
        end
        wanted[key] = key == "map" and mapFilter(kind, value) or value
    end
    local scope = api.scope()
    local meta = metaScope(scope)
    local id = freeObserverId(scope)
    local function run()
        local hit = evt.GetHookContext()
        if kind == "damage" then
            local amount = handler(hit)
            if amount ~= nil then evt.SetHookDamage(amount) end
        else
            handler(hit)
        end
    end
    meta.gameplayFilters = meta.gameplayFilters or {}
    meta.gameplayFilters[id] = wanted
    appendList(meta, kind, id)
    support.registerScopeEvent(scope, scope, id, "mod:" .. owner .. ":" .. kind, run)
    meta.owners[id] = owner
end

function api.modify(owner, kind, filter, handler)
    if kind ~= "damage" then error("mod.modify expects damage", 0) end
    gameplay(owner, kind, filter, handler)
end

function api.on(owner, kind, filter, handler)
    if kind ~= "damage" and gameplayFields[kind] then
        gameplay(owner, kind, filter, handler)
        return
    end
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
        wanted[key] = key == "map" and mapFilter(kind, value) or value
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
            run({map = evt.GetCurrentMapFile(), monster = context.monsterId, actor = context.actorIndex,
                group = context.group, byParty = context.byParty})
        end
        appendList(meta, "monsterKilledHooks", eventId)
    elseif kind == "dialogue_topic" then
        body = function()
            local context = evt.GetHookContext()
            run({map = evt.GetCurrentMapFile(), topic = context.topicId})
        end
        appendList(meta, "dialogueTopicHooks", eventId)
    elseif kind == "time_of_day" then
        body = function()
            run({map = evt.GetCurrentMapFile(), hour = hour, minute = minute})
        end
        table.insert(meta.timers, {eventId = eventId, sourceEventId = eventId, origin = "legacy",
            triggerKind = "timer", scheduleKind = "daily", startHour = hour, startMinute = minute})
    elseif kind == "map_enter" then
        body = function()
            run({map = evt.GetCurrentMapFile(), cause = evt.GetMapEnterCause()})
        end
        appendList(meta, "onLoad", eventId)
    else
        body = function()
            run({map = evt.GetCurrentMapFile()})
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

ModLuaValueKind valueKind(lua_State *pLuaState, int index)
{
    switch (lua_type(pLuaState, index))
    {
        case LUA_TNONE:
        case LUA_TNIL: return ModLuaValueKind::Nil;
        case LUA_TNUMBER:
        {
            if (lua_isinteger(pLuaState, index))
            {
                return ModLuaValueKind::Integer;
            }

            // 5.0 is an integer to the game's functions (luaL_checkinteger), 5.5 is not.
            lua_Integer value = 0;
            return lua_numbertointeger(lua_tonumber(pLuaState, index), &value) != 0
                    && static_cast<lua_Number>(value) == lua_tonumber(pLuaState, index)
                ? ModLuaValueKind::Integer
                : ModLuaValueKind::Number;
        }
        case LUA_TSTRING: return ModLuaValueKind::String;
        case LUA_TBOOLEAN: return ModLuaValueKind::Boolean;
        case LUA_TFUNCTION: return ModLuaValueKind::Function;
        case LUA_TTABLE: return ModLuaValueKind::Table;
        default: return ModLuaValueKind::Unknown;
    }
}

// Where the table at `index` does not have the shape of a list or record type ("answers[2].step is a string, not
// integer"), or empty.
std::string tableShapeProblem(lua_State *pLuaState, int index, const ModLuaApiType &type, const std::string &path,
    int depth)
{
    index = lua_absindex(pLuaState, index);

    if (depth > 4 || !lua_istable(pLuaState, index))
    {
        return {};
    }

    // A union: fine when one of its table types fits; else the first one's problem.
    if (type.kind == ModLuaApiTypeKind::Union)
    {
        std::string first;

        for (const ModLuaApiType &item : type.items)
        {
            if (!modLuaApiTypeAccepts(item, ModLuaValueKind::Table))
            {
                continue;
            }

            std::string problem = tableShapeProblem(pLuaState, index, item, path, depth);

            if (problem.empty())
            {
                return {};
            }

            first = first.empty() ? std::move(problem) : first;
        }

        return first;
    }

    if (type.kind != ModLuaApiTypeKind::List && type.kind != ModLuaApiTypeKind::Record)
    {
        return {};
    }

    // The value on top of the stack, popped, against `expected`.
    const auto check = [&](const ModLuaApiType &expected, bool optional, const std::string &place)
    {
        const ModLuaValueKind kind = valueKind(pLuaState, -1);
        std::string problem;

        if (!(kind == ModLuaValueKind::Nil && optional) && !modLuaApiTypeAccepts(expected, kind))
        {
            problem = place + " is " + (kind == ModLuaValueKind::Nil ? "missing" : modLuaValueKindName(kind))
                + ", not " + modLuaApiTypeText(expected);
        }
        else
        {
            problem = tableShapeProblem(pLuaState, -1, expected, place, depth + 1);
        }

        lua_pop(pLuaState, 1);
        return problem;
    };

    if (type.kind == ModLuaApiTypeKind::List)
    {
        const lua_Integer length = static_cast<lua_Integer>(lua_rawlen(pLuaState, index));

        for (lua_Integer item = 1; item <= length; ++item)
        {
            lua_rawgeti(pLuaState, index, item);
            const std::string problem = check(type.items.front(), false, path + "[" + std::to_string(item) + "]");

            if (!problem.empty())
            {
                return problem;
            }
        }

        return {};
    }

    for (const ModLuaApiField &field : type.fields)
    {
        lua_pushlstring(pLuaState, field.name.data(), field.name.size());
        lua_rawget(pLuaState, index);
        const std::string problem = check(field.type, field.optional, path + "." + field.name);

        if (!problem.empty())
        {
            return problem;
        }
    }

    return {};
}

// The problem of a mod's call against the entry's signatures (count, kinds and the shape of table arguments), or
// empty.
std::string signatureProblem(lua_State *pLuaState, const ModLuaApiEntry &entry)
{
    std::vector<ModLuaValueKind> arguments;

    for (int index = 1; index <= lua_gettop(pLuaState); ++index)
    {
        arguments.push_back(valueKind(pLuaState, index));
    }

    const ModLuaApiSignature *pSignature = modLuaApiMatchSignature(entry, arguments);

    if (pSignature == nullptr)
    {
        return modLuaApiCallProblem(entry, arguments);
    }

    for (size_t index = 0; index < pSignature->parameters.size() && index < arguments.size(); ++index)
    {
        const ModLuaApiParameter &parameter = pSignature->parameters[index];
        const std::string problem =
            tableShapeProblem(pLuaState, static_cast<int>(index) + 1, parameter.type, parameter.name, 0);

        if (!problem.empty())
        {
            return entry.name + ": " + problem + "; its form: " + modLuaApiDeclaration(entry, *pSignature);
        }
    }

    return {};
}

constexpr size_t TriggerMessageCap = 1024;
constexpr uint32_t QBitsTag = 0x10;
constexpr uint32_t AwardsTag = 0x0C;
constexpr uint32_t AutonotesTag = 0xDF;
constexpr uint32_t MapVarFirstTag = 0x7B;
constexpr uint32_t MapVarLastTag = 0xC5;
constexpr uint32_t PlayerBitsTag = 0xE7;

std::string summonOptionsProblem(lua_State *pLuaState, const ModLuaApiEntry &entry, size_t &queueCost)
{
    // Keep engine-only spawn options out of the public call even as the native table grows.
    const std::vector<ModLuaApiField> &fields = entry.signatures.front().parameters.front().type.fields;
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, 1) != 0)
    {
        size_t length = 0;
        const char *pKey = lua_type(pLuaState, -2) == LUA_TSTRING ? lua_tolstring(pLuaState, -2, &length) : "";
        const std::string_view key(pKey, length);

        if (std::none_of(fields.begin(), fields.end(),
                [key](const ModLuaApiField &field) { return field.name == key; }))
        {
            return entry.name + ": unknown option '" + std::string(key) + "'";
        }

        if (lua_type(pLuaState, -1) == LUA_TNUMBER)
        {
            const double value = lua_tonumber(pLuaState, -1);
            const bool coordinate = key == "x" || key == "y" || key == "z";
            const bool positive = key == "count" || key == "monster";
            const double low = coordinate ? INT32_MIN : int(positive);
            const double high = key == "count" ? ModLuaQueueCap : (key == "monster" ? INT16_MAX : INT32_MAX);

            if (!(value >= low && value <= high))
            {
                return entry.name + ": " + std::string(key) + " is out of range";
            }

            if (key == "count")
            {
                queueCost = static_cast<size_t>(value);
            }
        }

        lua_pop(pLuaState, 1);
    }

    return {};
}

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
    lua_pushlightuserdata(pLuaState, this);
    lua_pushcclosure(pLuaState, currentMap, 1);
    lua_setfield(pLuaState, -2, "map");
    lua_pushlightuserdata(pLuaState, this);
    lua_pushcclosure(pLuaState, logMessage, 1);
    lua_setfield(pLuaState, -2, "log");
    lua_pushlightuserdata(pLuaState, this);
    lua_pushcclosure(pLuaState, handlerIsOff, 1);
    lua_setfield(pLuaState, -2, "isOff");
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

        if (name == "math")
        {
            // Gate the function itself so a local alias cached at registration cannot bypass the check.
            lua_newtable(pLuaState);
            lua_newtable(pLuaState);
            lua_pushvalue(pLuaState, -3);
            lua_setfield(pLuaState, -2, "__index");
            lua_setmetatable(pLuaState, -2);
            for (const char *function : {"random", "randomseed"})
            {
                lua_pushlightuserdata(pLuaState, this);
                lua_getfield(pLuaState, -3, function);
                lua_pushcclosure(pLuaState, [](lua_State *pState)
                {
                    const auto *pSandbox = static_cast<ModLuaSandbox *>(lua_touserdata(pState, lua_upvalueindex(1)));
                    if (!pSandbox->m_frames.empty())
                    {
                        const Frame &frame = pSandbox->m_frames.back();
                        if (frame.kind == FrameKind::Predicate || (frame.kind == FrameKind::Handler
                            && pSandbox->m_records[frame.record].gameplayObserver))
                        {
                            return luaL_error(pState, "random draws are unavailable in this callback");
                        }
                    }
                    const int count = lua_gettop(pState);
                    lua_pushvalue(pState, lua_upvalueindex(2));
                    lua_insert(pState, 1);
                    lua_call(pState, count, LUA_MULTRET);
                    return lua_gettop(pState);
                }, 2);
                lua_setfield(pLuaState, -2, function);
            }
            lua_remove(pLuaState, -2);
        }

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
    lua_pop(pLuaState, 1);
    lua_getfield(pLuaState, -1, "settings");
    lua_newtable(pLuaState);
    for (const auto &[id, bounds] : owner->settings)
    {
        lua_newtable(pLuaState);
        lua_pushinteger(pLuaState, bounds.first);
        lua_setfield(pLuaState, -2, "initial");
        lua_pushinteger(pLuaState, bounds.second);
        lua_setfield(pLuaState, -2, "maximum");
        lua_setfield(pLuaState, -2, id.c_str());
    }
    lua_setfield(pLuaState, -2, owner->modId.c_str());
    lua_pop(pLuaState, 1);
    lua_getfield(pLuaState, -1, "endings");
    lua_newtable(pLuaState);
    for (const std::string &id : owner->endings)
    {
        lua_pushboolean(pLuaState, true);
        lua_setfield(pLuaState, -2, id.c_str());
    }
    lua_setfield(pLuaState, -2, owner->modId.c_str());
    lua_pop(pLuaState, 1);
    lua_getfield(pLuaState, -1, "replaces");
    lua_newtable(pLuaState);
    for (const auto &[event, superseded] : owner->replacedEvents)
    {
        lua_pushstring(pLuaState, superseded.c_str());
        lua_setfield(pLuaState, -2, event.c_str());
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
    record.map = chunk.map;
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

bool ModLuaSandbox::leaveGameCode()
{
    const bool success = !m_frames.back().failed;
    popFrame();
    return success;
}

void ModLuaSandbox::setHandlerEndedCheck(std::function<bool(std::string_view message)> check)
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

int ModLuaSandbox::currentMap(lua_State *pLuaState)
{
    const ModLuaSandbox &sandbox = *static_cast<const ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));
    const bool inMod = !sandbox.m_frames.empty() && sandbox.m_frames.back().kind != FrameKind::Game;
    lua_pushstring(pLuaState, inMod ? sandbox.m_records[sandbox.m_frames.back().record].map.c_str() : "");
    return 1;
}

// __modapi.log(message): an error of the running chunk that stops nothing.
int ModLuaSandbox::logMessage(lua_State *pLuaState)
{
    ModLuaSandbox &sandbox = *static_cast<ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));

    if (!sandbox.m_frames.empty() && sandbox.m_frames.back().kind != FrameKind::Game)
    {
        sandbox.logError(sandbox.m_frames.back().record, luaL_checkstring(pLuaState, 1));
    }

    return 0;
}

int ModLuaSandbox::handlerIsOff(lua_State *pLuaState)
{
    const ModLuaSandbox &sandbox = *static_cast<const ModLuaSandbox *>(lua_touserdata(pLuaState, lua_upvalueindex(1)));
    bool off = false;

    // The record of pushOwnedCall's closure.
    if (lua_tocfunction(pLuaState, 1) == ownedCall && lua_getupvalue(pLuaState, 1, 2) != nullptr)
    {
        off = sandbox.m_records[static_cast<size_t>(lua_tointeger(pLuaState, -1))].disabled;
    }

    lua_pushboolean(pLuaState, off);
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
        if (!sandbox.m_frames.empty())
        {
            sandbox.m_frames.back().failed = true;
        }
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

    bool invalidAmount = false;
    if (status == LUA_OK && sandbox.m_records[record].damageModifier)
    {
        const int count = lua_gettop(pLuaState) - 1;
        invalidAmount = count > 1 || (count == 1 && !lua_isnil(pLuaState, -1)
            && (!lua_isinteger(pLuaState, -1) || lua_tointeger(pLuaState, -1) < 0
                || lua_tointeger(pLuaState, -1) > 10000000));
        if (invalidAmount)
        {
            lua_pushliteral(pLuaState, "damage modifier must return nil or one integer from 0 to 10000000");
        }
    }

    if (status == LUA_OK && !invalidAmount)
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
    const char *pError = lua_tostring(pLuaState, -1);

    if (sandbox.m_records[record].kind == FrameKind::TopLevel
        || (sandbox.m_handlerEndedCheck && sandbox.m_handlerEndedCheck(pError != nullptr ? pError : "")))
    {
        return lua_error(pLuaState);
    }

    {
        const char *pMessage = lua_tostring(pLuaState, -1);
        sandbox.logError(record, firstLine(pMessage != nullptr ? pMessage : "?") + " (the handler is off until the "
            "map loads again)");
    }

    sandbox.m_records[record].disabled = true;
    if (!sandbox.m_frames.empty())
    {
        sandbox.m_frames.back().failed = true;
    }
    lua_settop(pLuaState, 0);
    return 0;
}

bool ModLuaSandbox::asksOwnEvent(lua_State *pLuaState, const CallRecord &caller, lua_Integer eventId) const
{
    const ModLuaOwner &owner = *m_owners[caller.owner].owner;

    if (eventId <= 0 || eventId > 0xFFFF)
    {
        return false;
    }

    if (eventId == caller.replacedEvent || owner.owns("npc_topics", static_cast<uint32_t>(eventId)))
    {
        return true;
    }

    const int top = lua_gettop(pLuaState);
    const std::string meta = caller.scope == ScriptedEventScope::Map ? "evt.meta.map." : "evt.meta.global.";
    bool owned = false;

    for (const char *pField : {"owners", "replaced"})
    {
        pushGlobalPath(pLuaState, meta + pField);

        if (lua_istable(pLuaState, -1))
        {
            lua_rawgeti(pLuaState, -1, eventId);
            owned = owned || (lua_type(pLuaState, -1) == LUA_TSTRING && owner.modId == lua_tostring(pLuaState, -1));
        }

        lua_settop(pLuaState, top);
    }

    return owned;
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

    if (caller.gameplayObserver && (entry.kind == ModLuaApiKind::Draw
        || (entry.kind == ModLuaApiKind::Action && entry.name != "mod.set" && entry.name != "mod.mapSet"
            && entry.name != "evt.SetQuestBit" && entry.name != "evt.ClearQuestBit"
            && entry.name != "evt.StatusText" && entry.name != "evt.PlaySound")))
    {
        return entry.name + " is unavailable in a gameplay observer";
    }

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

    if (std::string problem = signatureProblem(pLuaState, entry); !problem.empty())
    {
        return problem;
    }

    size_t queueCost = 1;

    if (entry.name == "evt.SummonMonstersById")
    {
        if (std::string problem = summonOptionsProblem(pLuaState, entry, queueCost); !problem.empty())
        {
            return problem;
        }
    }

    if (entry.queued && (frame.queued += queueCost) > ModLuaQueueCap)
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

    // The answer runs that event at that step with its owner's rights.
    if (entry.name == "evt.AskQuestion" || entry.name == "evt.AskChoiceWithAnswerSteps")
    {
        const lua_Integer eventId = lua_tointeger(pLuaState, 1);

        if (!asksOwnEvent(pLuaState, caller, eventId))
        {
            return entry.name + ": event " + std::to_string(eventId) + " is not the mod's: the answer runs the "
                "handler's own event again";
        }
    }

    if (entry.name == "evt.TriggerActor" && lua_rawlen(pLuaState, 2) > TriggerMessageCap)
    {
        return entry.name + ": a message has at most " + std::to_string(TriggerMessageCap) + " bytes";
    }

    if (entry.name == "evt.MoveNPC" || entry.name == "evt.SetNPCGreeting")
    {
        const lua_Integer target = lua_tointeger(pLuaState, 2);

        if (target < 0 || target > 65535)
        {
            return entry.name + ": expected a row number in 0-65535";
        }
    }

    if (entry.name == "evt.SetNPCTopic")
    {
        const lua_Integer slot = lua_tointeger(pLuaState, 2);
        const lua_Integer topic = lua_tointeger(pLuaState, 3);

        if (slot < 0 || slot >= 6 || topic < 0 || topic > 65535 || (topic != 0 && !owner.owns("npc_topics", topic)))
        {
            return entry.name + ": expected a slot in 0-5 and an owned npc_topics number or zero";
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

        // __modapi.replaceEvent checks whose the event is.
        if (entry.name != "mod.replaceEvent" && lua_getglobal(pLuaState, "evt") == LUA_TTABLE
            && lua_getfield(pLuaState, -1, entry.eventTable.c_str()) == LUA_TTABLE)
        {
            taken = lua_rawgeti(pLuaState, -1, eventId) != LUA_TNIL;
        }

        lua_settop(pLuaState, top);

        if (taken)
        {
            return entry.name + ": event " + std::to_string(eventId) + " is already registered on this "
                + (entry.eventTable == "map" ? "map" : "game") + "; use a free number"
                + (entry.name == "RegisterEvent" ? ", or mod.replaceEvent for one of the game's" : "");
        }
    }

    if (entry.handlerArgument != 0 && !(entry.handlerMayBeNil && lua_isnoneornil(pLuaState, entry.handlerArgument)))
    {
        luaL_checktype(pLuaState, entry.handlerArgument, LUA_TFUNCTION);
        CallRecord record;
        record.owner = caller.owner;
        record.kind = entry.predicate ? FrameKind::Predicate : FrameKind::Handler;
        record.damageModifier = entry.name == "mod.modify";
        if (entry.name == "mod.on")
        {
            const std::string_view kind = lua_tostring(pLuaState, 1);
            record.gameplayObserver = kind == "equipment_changed" || kind == "spell_cast"
                || kind == "damage_applied" || kind == "event_completed";
        }
        record.scope = caller.scope;
        record.ownMap = caller.ownMap;
        record.map = caller.map;
        record.replacedEvent = entry.name == "mod.replaceEvent"
            ? static_cast<uint16_t>(lua_tointeger(pLuaState, entry.eventArgument)) : 0;
        record.where = definitionPlace(pLuaState, entry.handlerArgument);
        m_records.push_back(std::move(record));
        pushOwnedCall(pLuaState, entry.handlerArgument, m_records.size() - 1);
        lua_replace(pLuaState, entry.handlerArgument);
    }

    if (entry.name == "mod.original")
    {
        const uint16_t replacedEvent = m_records[frame.record].replacedEvent;

        if (replacedEvent == 0)
        {
            return entry.name + " is for a handler mod.replaceEvent registered";
        }

        if (std::exchange(frame.ranOriginal, true))
        {
            return entry.name + " ran the event already: once each time the handler runs";
        }

        lua_settop(pLuaState, 0);
        lua_pushinteger(pLuaState, replacedEvent);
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

    // An optional argument passed as nil is one left out (some of the game's functions count their arguments).
    while (lua_gettop(pLuaState) > 0 && lua_isnil(pLuaState, -1))
    {
        lua_pop(pLuaState, 1);
    }

    const int argumentCount = lua_gettop(pLuaState);
    lua_pushvalue(pLuaState, lua_upvalueindex(3));
    lua_insert(pLuaState, 1);
    lua_call(pLuaState, argumentCount, LUA_MULTRET);
    return lua_gettop(pLuaState);
}
}
