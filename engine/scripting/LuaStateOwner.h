#pragma once

#include <lua.hpp>

#include <cstdint>
#include <memory>
#include <optional>
#include <string>

namespace OpenYAMM::Engine
{
class LuaStateOwner
{
public:
    // The instruction budget of one event handler call or event chunk run (openEventLibraries).
    static const uint64_t EventInstructionBudget;

    LuaStateOwner();
    ~LuaStateOwner();

    LuaStateOwner(const LuaStateOwner &) = delete;
    LuaStateOwner &operator=(const LuaStateOwner &) = delete;

    LuaStateOwner(LuaStateOwner &&other) noexcept;
    LuaStateOwner &operator=(LuaStateOwner &&other) noexcept;

    lua_State *state() const;
    bool isValid() const;

    void openApprovedLibraries();

    // Event scripts (the global program and map programs, mods' map scripts among them): the approved libraries
    // without code loading, and EventInstructionBudget on every chunk run and call.
    void openEventLibraries();

    // Removes load, loadfile, dofile, require and string.dump: a script runs only the source it was handed and can
    // neither build nor load a binary chunk.
    void removeCodeLoading();

    // From now on every outermost runChunk or call ends with a Lua error once it has run this many VM instructions;
    // a call made from C inside it (one handler running another) counts against the outer one. Call it before any
    // script runs, so that coroutines inherit the hook.
    void setInstructionBudget(uint64_t instructionLimit);

    // Runs source text only: a binary chunk is refused.
    bool runChunk(
        const std::string &chunkText,
        const std::string &chunkName,
        std::optional<std::string> &errorMessage) const;

    bool call(
        int argumentCount,
        int resultCount,
        std::optional<std::string> &errorMessage) const;

    int createRegistryReference() const;
    void releaseRegistryReference(int reference) const;
    void pushRegistryReference(int reference) const;

private:
    struct InstructionBudget
    {
        uint64_t limit = 0;
        uint64_t used = 0;
        int depth = 0;
    };

    static int traceback(lua_State *pLuaState);
    static void instructionBudgetHook(lua_State *pLuaState, lua_Debug *pDebug);

    // Declared before the state: closing the state can run __gc handlers, whose hook still reads the budget.
    std::unique_ptr<InstructionBudget> m_pInstructionBudget;
    std::unique_ptr<lua_State, void (*)(lua_State *)> m_state;
};
}
