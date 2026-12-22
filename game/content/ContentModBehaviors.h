#pragma once

#include "engine/scripting/LuaStateOwner.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct ContentModManifest;

// A content mod's actor behaviours (mod.yml `bindings: {kind: behaviors}`), in the schema of the game's own
// behaviors.yml: `behaviors` names the mod's scripts, `monsters` attaches them to the mod's own monsters. `library` and
// `tactics` stay the game's.
struct ContentModBehaviors
{
    struct Script
    {
        // "<mod>/<name>".
        std::string id;
        // In the mod's folder: assets/behaviors/warden.lua.
        std::string path;
    };

    std::vector<Script> scripts;
    std::vector<std::pair<int16_t, std::string>> monsters;
};

std::optional<ContentModBehaviors> parseContentModBehaviors(
    const std::string &yamlText,
    const ContentModManifest &mod,
    std::string &error);

// What one mod's behaviour scripts may use. A handler runs several times a second for every actor that has it, so its
// budget is far below an event handler's (LuaStateOwner::EventInstructionBudget).
inline constexpr uint64_t ContentModBehaviorLoadBudget = 1000000;
inline constexpr uint64_t ContentModBehaviorCallBudget = 20000;
inline constexpr size_t ContentModBehaviorMemoryCap = size_t(16) * 1024 * 1024;
inline constexpr size_t ContentModBehaviorStateCap = size_t(64) * 1024;

// The Lua state of one mod's behaviours: the contract's library subset (ModLuaApi.yml `library`) and the shared
// Behavior table, nothing of the game's or another mod's scripts, with the caps above on every run.
class ContentModBehaviorState
{
public:
    explicit ContentModBehaviorState(std::string modId);
    ~ContentModBehaviorState();
    ContentModBehaviorState(const ContentModBehaviorState &) = delete;
    ContentModBehaviorState &operator=(const ContentModBehaviorState &) = delete;

    // Runs the game's behaviour library, then takes away what a mod's script may not have.
    bool open(const std::string &librarySource, const std::string &libraryPath, std::string &error);
    // Runs a script and leaves the behaviour table it returned on the stack, its fields checked; false with nothing
    // left there.
    bool loadModule(const std::string &path, const std::string &source, std::string &error);
    // LuaStateOwner::call with the memory cap on; an error is its first line.
    bool call(int argumentCount, int resultCount, std::optional<std::string> &error);

    const std::string &modId() const;
    const Engine::LuaStateOwner &lua() const;

private:
    static void *allocate(void *pUserData, void *pBlock, size_t oldSize, size_t newSize);

    std::string m_modId;
    lua_Alloc m_baseAllocator = nullptr;
    void *m_pBaseAllocatorData = nullptr;
    size_t m_liveBytes = 0;
    // Only while a script runs: a refused allocation outside a protected call would end the game.
    bool m_capped = false;
    Engine::LuaStateOwner m_lua;
};

// Everything wrong with a mod's behaviours, each "<file>: ...": the binding file and each script, loaded as the game
// loads it. `readFile` reads a path of the mod's folder. For the game's check of its mods and `oymap mod check`.
std::vector<std::string> contentModBehaviorProblems(
    const ContentModManifest &mod,
    const std::function<std::optional<std::string>(const std::string &)> &readFile,
    const std::string &librarySource);
}
