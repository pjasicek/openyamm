#include "engine/scripting/LuaStateOwner.h"

extern "C"
{
#include <lauxlib.h>
#include <lualib.h>
}

namespace OpenYAMM::Engine
{
namespace
{
// The budget hook runs every this many instructions, so a budget is exact to within this count.
constexpr int InstructionBudgetHookInterval = 1000;

void closeLuaState(lua_State *pLuaState)
{
    if (pLuaState != nullptr)
    {
        lua_close(pLuaState);
    }
}
}

// Measured on 2026-12-20 (the whole unit suite and twelve MM6-MM9 and mod scenarios, counting instructions per
// outermost call): the costliest chunk run was the merged global program with MAW's events at about 201,000
// instructions, the costliest handler call a Dungeon of Secrets trial at about 13,000. One hundred million is about
// 500 times the first, so no shipped script comes near it, and an endless loop in a mod's script runs it out in about
// 0.4 seconds on the development PC and ends with an error naming its event instead of freezing the game.
const uint64_t LuaStateOwner::EventInstructionBudget = 100000000;

LuaStateOwner::LuaStateOwner()
    : m_pInstructionBudget(nullptr)
    , m_state(luaL_newstate(), closeLuaState)
{
}

LuaStateOwner::~LuaStateOwner() = default;

LuaStateOwner::LuaStateOwner(LuaStateOwner &&other) noexcept
    : m_pInstructionBudget(std::move(other.m_pInstructionBudget))
    , m_state(std::move(other.m_state))
{
}

LuaStateOwner &LuaStateOwner::operator=(LuaStateOwner &&other) noexcept
{
    if (this != &other)
    {
        // The old state closes while its own budget is still alive.
        m_state = std::move(other.m_state);
        m_pInstructionBudget = std::move(other.m_pInstructionBudget);
    }

    return *this;
}

lua_State *LuaStateOwner::state() const
{
    return m_state.get();
}

bool LuaStateOwner::isValid() const
{
    return m_state != nullptr;
}

void LuaStateOwner::openApprovedLibraries()
{
    lua_State *pLuaState = state();

    if (pLuaState == nullptr)
    {
        return;
    }

    luaL_requiref(pLuaState, "_G", luaopen_base, 1);
    lua_pop(pLuaState, 1);
    luaL_requiref(pLuaState, LUA_TABLIBNAME, luaopen_table, 1);
    lua_pop(pLuaState, 1);
    luaL_requiref(pLuaState, LUA_STRLIBNAME, luaopen_string, 1);
    lua_pop(pLuaState, 1);
    luaL_requiref(pLuaState, LUA_MATHLIBNAME, luaopen_math, 1);
    lua_pop(pLuaState, 1);
    luaL_requiref(pLuaState, LUA_COLIBNAME, luaopen_coroutine, 1);
    lua_pop(pLuaState, 1);
}

void LuaStateOwner::openEventLibraries()
{
    if (state() == nullptr)
    {
        return;
    }

    openApprovedLibraries();
    removeCodeLoading();
    setInstructionBudget(EventInstructionBudget);
}

void LuaStateOwner::removeCodeLoading()
{
    lua_State *pLuaState = state();

    if (pLuaState == nullptr)
    {
        return;
    }

    for (const char *pName : {"dofile", "loadfile", "load", "require"})
    {
        lua_pushnil(pLuaState);
        lua_setglobal(pLuaState, pName);
    }

    // Strings index this same table through their metatable, so ("").dump goes too.
    lua_getglobal(pLuaState, LUA_STRLIBNAME);

    if (lua_istable(pLuaState, -1))
    {
        lua_pushnil(pLuaState);
        lua_setfield(pLuaState, -2, "dump");
    }

    lua_pop(pLuaState, 1);
}

void LuaStateOwner::setInstructionBudget(uint64_t instructionLimit)
{
    lua_State *pLuaState = state();

    if (pLuaState == nullptr)
    {
        return;
    }

    if (instructionLimit == 0)
    {
        lua_sethook(pLuaState, nullptr, 0, 0);
        *static_cast<InstructionBudget **>(lua_getextraspace(pLuaState)) = nullptr;
        m_pInstructionBudget.reset();
        return;
    }

    if (m_pInstructionBudget == nullptr)
    {
        m_pInstructionBudget = std::make_unique<InstructionBudget>();
    }

    m_pInstructionBudget->limit = instructionLimit;
    // Every thread starts with a copy of the main thread's extra space and hook, so coroutines share this budget.
    *static_cast<InstructionBudget **>(lua_getextraspace(pLuaState)) = m_pInstructionBudget.get();
    lua_sethook(pLuaState, instructionBudgetHook, LUA_MASKCOUNT, InstructionBudgetHookInterval);
}

bool LuaStateOwner::runChunk(
    const std::string &chunkText,
    const std::string &chunkName,
    std::optional<std::string> &errorMessage) const
{
    lua_State *pLuaState = state();

    if (pLuaState == nullptr)
    {
        errorMessage = "lua state unavailable";
        return false;
    }

    if (luaL_loadbufferx(pLuaState, chunkText.c_str(), chunkText.size(), chunkName.c_str(), "t") != LUA_OK)
    {
        errorMessage = lua_tostring(pLuaState, -1);
        lua_pop(pLuaState, 1);
        return false;
    }

    return call(0, 0, errorMessage);
}

bool LuaStateOwner::call(
    int argumentCount,
    int resultCount,
    std::optional<std::string> &errorMessage) const
{
    lua_State *pLuaState = state();

    if (pLuaState == nullptr)
    {
        errorMessage = "lua state unavailable";
        return false;
    }

    InstructionBudget *pBudget = m_pInstructionBudget.get();

    if (pBudget != nullptr)
    {
        if (pBudget->depth == 0)
        {
            // A budget that ran out may have left the hook firing on every instruction.
            pBudget->used = 0;
            lua_sethook(pLuaState, instructionBudgetHook, LUA_MASKCOUNT, InstructionBudgetHookInterval);
        }

        ++pBudget->depth;
    }

    const int baseIndex = lua_gettop(pLuaState) - argumentCount;
    lua_pushcfunction(pLuaState, traceback);
    lua_insert(pLuaState, baseIndex);
    const int status = lua_pcall(pLuaState, argumentCount, resultCount, baseIndex);

    if (pBudget != nullptr)
    {
        --pBudget->depth;
    }

    if (status != LUA_OK)
    {
        errorMessage = lua_tostring(pLuaState, -1);
        lua_pop(pLuaState, 1);
        lua_remove(pLuaState, baseIndex);
        return false;
    }

    lua_remove(pLuaState, baseIndex);
    return true;
}

int LuaStateOwner::createRegistryReference() const
{
    return luaL_ref(state(), LUA_REGISTRYINDEX);
}

void LuaStateOwner::releaseRegistryReference(int reference) const
{
    if (reference != LUA_NOREF && reference != LUA_REFNIL)
    {
        luaL_unref(state(), LUA_REGISTRYINDEX, reference);
    }
}

void LuaStateOwner::pushRegistryReference(int reference) const
{
    lua_rawgeti(state(), LUA_REGISTRYINDEX, reference);
}

int LuaStateOwner::traceback(lua_State *pLuaState)
{
    const char *pMessage = lua_tostring(pLuaState, 1);

    if (pMessage == nullptr)
    {
        if (luaL_callmeta(pLuaState, 1, "__tostring") != 0)
        {
            return 1;
        }

        pMessage = "lua error object is not a string";
    }

    luaL_traceback(pLuaState, pLuaState, pMessage, 1);
    return 1;
}

void LuaStateOwner::instructionBudgetHook(lua_State *pLuaState, lua_Debug *)
{
    InstructionBudget *pBudget = *static_cast<InstructionBudget **>(lua_getextraspace(pLuaState));

    if (pBudget == nullptr || pBudget->depth == 0)
    {
        return;
    }

    pBudget->used += InstructionBudgetHookInterval;

    if (pBudget->used <= pBudget->limit)
    {
        return;
    }

    // From here the hook fires on every instruction, so a script's own pcall cannot catch the error and carry on.
    lua_sethook(pLuaState, instructionBudgetHook, LUA_MASKCOUNT, 1);
    luaL_error(
        pLuaState,
        "the script ran past its limit of %I instructions (an endless loop?)",
        static_cast<lua_Integer>(pBudget->limit));
}
}
