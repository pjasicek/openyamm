#include "game/content/ContentModBehaviors.h"

#include "game/content/ContentModManifest.h"
#include "game/events/ModLuaApi.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <set>
#include <string_view>

namespace OpenYAMM::Game
{
namespace
{
constexpr const char *BehaviorsSchema = "openyamm.actorBehaviors.v1";
constexpr const char *BehaviorScriptFolder = "assets/";

// The handlers a mod's behaviour may have: the shared ones, without those of an MM9 monster's own loop.
constexpr std::array<std::string_view, 10> HandlerNames = {"onStart", "onLoad", "onThink", "onDamaged",
    "onWardBlocked", "onWardExpired", "onPerformDone", "onDeath", "onTrigger", "onChargeEnd"};
constexpr std::array<std::string_view, 2> HandlerTableNames = {"onHealthBelow", "onTimer"};

bool isBehaviorName(const std::string &name)
{
    return !name.empty() && name.size() <= 64 && std::all_of(name.begin(), name.end(),
        [](char character)
        {
            return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                || character == '_';
        });
}

std::string firstLine(const std::string &text)
{
    return text.substr(0, text.find('\n'));
}

// A handler table: onTimer = {name = fn}, onHealthBelow = {[0.5] = fn}.
std::string handlerTableProblem(lua_State *pLuaState, const std::string &name)
{
    std::string problem;
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, -2) != 0)
    {
        const bool fraction = lua_type(pLuaState, -2) == LUA_TNUMBER && lua_tonumber(pLuaState, -2) > 0.0
            && lua_tonumber(pLuaState, -2) <= 1.0;
        const bool key = name == "onHealthBelow" ? fraction : lua_type(pLuaState, -2) == LUA_TSTRING;

        if (!key || !lua_isfunction(pLuaState, -1))
        {
            problem = name + (name == "onHealthBelow" ? " needs {[<fraction from 0 to 1>] = function}"
                                                       : " needs {<timer name> = function} or a function");
        }

        lua_pop(pLuaState, 1);
    }

    return problem;
}

// The behaviour table on the top of the stack: its handler names and what they hold.
std::string behaviorTableProblem(lua_State *pLuaState)
{
    if (!lua_istable(pLuaState, -1))
    {
        return "a behaviour script must return Behavior.define{...}";
    }

    std::string problem;
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, -2) != 0)
    {
        const std::string name = lua_type(pLuaState, -2) == LUA_TSTRING ? lua_tostring(pLuaState, -2) : "";

        if (!name.starts_with("_") && name != "version")
        {
            if (name == "think_interval")
            {
                problem = lua_type(pLuaState, -1) == LUA_TNUMBER ? problem : "think_interval needs a number of seconds";
            }
            else if (std::find(HandlerTableNames.begin(), HandlerTableNames.end(), name) != HandlerTableNames.end()
                && lua_istable(pLuaState, -1))
            {
                const std::string tableProblem = handlerTableProblem(pLuaState, name);
                problem = tableProblem.empty() ? problem : tableProblem;
            }
            else if (std::find(HandlerNames.begin(), HandlerNames.end(), name) == HandlerNames.end()
                && name != "onTimer")
            {
                problem = "a mod's behaviour has no field '" + name + "'";
            }
            else if (!lua_isfunction(pLuaState, -1))
            {
                problem = name + " needs a function";
            }
        }

        lua_pop(pLuaState, 1);
    }

    return problem;
}
}

std::optional<ContentModBehaviors> parseContentModBehaviors(
    const std::string &yamlText,
    const ContentModManifest &mod,
    std::string &error)
{
    error.clear();
    ContentModBehaviors behaviors;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root.IsMap() || root["schema"].as<std::string>("") != BehaviorsSchema)
        {
            error = std::string("needs schema: ") + BehaviorsSchema;
            return std::nullopt;
        }

        for (const auto &entry : root)
        {
            const std::string key = entry.first.as<std::string>("");

            if (key != "schema" && key != "behaviors" && key != "monsters")
            {
                error = "a mod's behaviours file has schema, behaviors and monsters, not '" + key + "'";
                return std::nullopt;
            }

            if (key != "schema" && !entry.second.IsMap())
            {
                error = "'" + key + "' must be a map";
                return std::nullopt;
            }
        }

        const std::string prefix = mod.id + "/";
        std::set<std::string> ids;

        for (const auto &entry : root["behaviors"])
        {
            ContentModBehaviors::Script script;
            script.id = entry.first.as<std::string>("");
            script.path = entry.second.as<std::string>("");

            if (!script.id.starts_with(prefix) || !isBehaviorName(script.id.substr(prefix.size()))
                || !ids.insert(script.id).second)
            {
                error = "behaviour '" + script.id + "' needs a name of its own as " + prefix
                    + "<lower case letters, digits, _>";
                return std::nullopt;
            }

            std::string pathProblem;

            if (!script.path.starts_with(BehaviorScriptFolder) || !script.path.ends_with(".lua")
                || !resolveContentModAssetPath(mod.id, script.path, pathProblem))
            {
                error = "behaviour " + script.id + " needs a Lua file of the mod, as assets/behaviors/<name>.lua, not '"
                    + script.path + "'";
                return std::nullopt;
            }

            behaviors.scripts.push_back(std::move(script));
        }

        const ContentModIdRange *pRange = mod.findIdRange("monsters");
        std::set<uint32_t> monsters;

        for (const auto &entry : root["monsters"])
        {
            const uint32_t monsterId = entry.first.as<uint32_t>(0);
            const std::string id = entry.second.as<std::string>("");

            if (pRange == nullptr || monsterId < pRange->begin || monsterId > pRange->end || monsterId > 32767
                || !monsters.insert(monsterId).second)
            {
                error = "monster " + entry.first.as<std::string>("") + " is not one of the mod's own monsters "
                    "(idRanges monsters), named once";
                return std::nullopt;
            }

            if (!ids.contains(id))
            {
                error = "monster " + std::to_string(monsterId) + " names the behaviour '" + id
                    + "', which 'behaviors' lacks";
                return std::nullopt;
            }

            behaviors.monsters.emplace_back(static_cast<int16_t>(monsterId), id);
        }
    }
    catch (const std::exception &exception)
    {
        error = exception.what();
        return std::nullopt;
    }

    return behaviors;
}

ContentModBehaviorState::ContentModBehaviorState(std::string modId)
    : m_modId(std::move(modId))
{
    if (m_lua.isValid())
    {
        m_baseAllocator = lua_getallocf(m_lua.state(), &m_pBaseAllocatorData);
        lua_setallocf(m_lua.state(), allocate, this);
    }
}

ContentModBehaviorState::~ContentModBehaviorState()
{
    if (m_lua.isValid())
    {
        lua_setallocf(m_lua.state(), m_baseAllocator, m_pBaseAllocatorData);
    }
}

void *ContentModBehaviorState::allocate(void *pUserData, void *pBlock, size_t oldSize, size_t newSize)
{
    ContentModBehaviorState &state = *static_cast<ContentModBehaviorState *>(pUserData);
    // Without a block, oldSize is the kind of object Lua makes. Blocks from before the hook are not counted in, so a
    // free may take off more than was added.
    const size_t previous = pBlock != nullptr ? oldSize : 0;

    if (state.m_capped && newSize > previous && state.m_liveBytes + (newSize - previous) > ContentModBehaviorMemoryCap)
    {
        return nullptr;
    }

    void *pResult = state.m_baseAllocator(state.m_pBaseAllocatorData, pBlock, oldSize, newSize);

    if (pResult != nullptr || newSize == 0)
    {
        state.m_liveBytes += newSize;
        state.m_liveBytes -= std::min(state.m_liveBytes, previous);
    }

    return pResult;
}

bool ContentModBehaviorState::open(const std::string &librarySource, const std::string &libraryPath,
    std::string &error)
{
    if (!m_lua.isValid())
    {
        error = "no Lua state";
        return false;
    }

    m_lua.openApprovedLibraries();
    m_lua.removeCodeLoading();
    std::optional<std::string> libraryError;

    if (!m_lua.runChunk(librarySource, "@" + libraryPath, libraryError))
    {
        error = libraryError.value_or("the behaviour library failed");
        return false;
    }

    // Keep the contract's library and Behavior; self:random() is the only randomness, so a fight replays from a save.
    lua_State *pLuaState = m_lua.state();
    const std::vector<std::string> &library = modLuaApi().library;
    std::vector<std::string> removed;
    lua_pushglobaltable(pLuaState);
    lua_pushnil(pLuaState);

    while (lua_next(pLuaState, -2) != 0)
    {
        const std::string name = lua_type(pLuaState, -2) == LUA_TSTRING ? lua_tostring(pLuaState, -2) : "";

        if (name != "Behavior" && std::find(library.begin(), library.end(), name) == library.end())
        {
            removed.push_back(name);
        }

        lua_pop(pLuaState, 1);
    }

    for (const std::string &name : removed)
    {
        lua_pushnil(pLuaState);
        lua_setfield(pLuaState, -2, name.c_str());
    }

    lua_getfield(pLuaState, -1, LUA_MATHLIBNAME);

    for (const char *pName : {"random", "randomseed"})
    {
        lua_pushnil(pLuaState);
        lua_setfield(pLuaState, -2, pName);
    }

    lua_pop(pLuaState, 2);
    m_lua.setInstructionBudget(ContentModBehaviorCallBudget);
    return true;
}

bool ContentModBehaviorState::loadModule(const std::string &path, const std::string &source, std::string &error)
{
    lua_State *pLuaState = m_lua.state();
    const std::string chunkName = "@mods/" + m_modId + "/" + path;

    if (luaL_loadbufferx(pLuaState, source.data(), source.size(), chunkName.c_str(), "t") != LUA_OK)
    {
        error = lua_tostring(pLuaState, -1);
        lua_pop(pLuaState, 1);
        return false;
    }

    // Its own globals, over the shared ones.
    lua_newtable(pLuaState);
    lua_newtable(pLuaState);
    lua_pushglobaltable(pLuaState);
    lua_setfield(pLuaState, -2, "__index");
    lua_setmetatable(pLuaState, -2);
    lua_setupvalue(pLuaState, -2, 1);

    std::optional<std::string> callError;
    m_lua.setInstructionBudget(ContentModBehaviorLoadBudget);
    const bool ran = call(0, 1, callError);
    m_lua.setInstructionBudget(ContentModBehaviorCallBudget);

    if (!ran)
    {
        error = callError.value_or("unknown error");
        return false;
    }

    error = behaviorTableProblem(pLuaState);

    if (!error.empty())
    {
        error = "mods/" + m_modId + "/" + path + ": " + error;
        lua_pop(pLuaState, 1);
        return false;
    }

    return true;
}

bool ContentModBehaviorState::call(int argumentCount, int resultCount, std::optional<std::string> &error)
{
    m_capped = true;
    const bool called = m_lua.call(argumentCount, resultCount, error);
    m_capped = false;

    if (!called)
    {
        error = firstLine(error.value_or("unknown error"));

        if (*error == "not enough memory")
        {
            error = "ran past its memory cap of " + std::to_string(ContentModBehaviorMemoryCap / (1024 * 1024))
                + " MiB";
        }
    }

    return called;
}

const std::string &ContentModBehaviorState::modId() const
{
    return m_modId;
}

const Engine::LuaStateOwner &ContentModBehaviorState::lua() const
{
    return m_lua;
}

std::vector<std::string> contentModBehaviorProblems(
    const ContentModManifest &mod,
    const std::function<std::optional<std::string>(const std::string &)> &readFile,
    const std::string &librarySource)
{
    const ContentModBinding *pBinding = mod.findBinding("behaviors");

    if (pBinding == nullptr)
    {
        return {};
    }

    const std::optional<std::string> text = readFile(pBinding->path);

    if (!text)
    {
        return {pBinding->path + ": the behaviors file could not be read"};
    }

    std::string error;
    const std::optional<ContentModBehaviors> behaviors = parseContentModBehaviors(*text, mod, error);

    if (!behaviors)
    {
        return {pBinding->path + ": " + error};
    }

    ContentModBehaviorState state(mod.id);

    if (!state.open(librarySource, "engine/behaviors/behavior.lua", error))
    {
        return {pBinding->path + ": " + error};
    }

    std::vector<std::string> problems;

    for (const ContentModBehaviors::Script &script : behaviors->scripts)
    {
        const std::optional<std::string> source = readFile(script.path);

        if (!source)
        {
            problems.push_back(pBinding->path + ": behaviour " + script.id + ": " + script.path
                + " could not be read");
        }
        else if (!state.loadModule(script.path, *source, error))
        {
            problems.push_back("behaviour " + script.id + ": " + error);
        }
        else
        {
            lua_pop(state.lua().state(), 1);
        }
    }

    return problems;
}
}
