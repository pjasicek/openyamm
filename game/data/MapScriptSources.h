#pragma once

#include "engine/AssetFileSystem.h"
#include "game/events/ModLuaApi.h"

#include <filesystem>
#include <functional>
#include <memory>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// Where a map's and the global event scripts are found and how their source is put together: the script itself, its
// overlays (`<base>_*.lua`, `<base>.fixup.lua`; the active ruleset's last), and the support and world-common scripts
// in front. In their own file, out of GameDataLoader.cpp, so that tools which read a map's events (the map studio's
// audits) use the game's rules without the game's data loader.
// The first of the candidates that exists, and all of them that exist joined in order (a world's common scripts).
std::optional<std::string> readFirstExistingText(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::string> &candidates,
    std::string &resolvedPath);

std::optional<std::string> readExistingTexts(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::string> &candidates,
    std::string &resolvedPath);

std::string mapScriptBaseName(const std::string &fileName);

std::vector<std::string> buildLuaScriptPathCandidates(const std::string &baseName, bool globalScope);

bool isLuaMapOverlayFileName(const std::string &entryName, const std::string &baseName);

std::vector<std::string> buildLuaScriptOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &baseName,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot = {});

std::vector<std::string> buildLuaGlobalScriptOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot = {});

std::vector<std::filesystem::path> buildLuaScriptSidecarPathCandidates(
    const std::string &baseName,
    const std::optional<std::filesystem::path> &geometryPath,
    const std::optional<std::filesystem::path> &scenePath);

// An adventure scenario's common map scripts (`scenarioRoot` events/common/*.lua), in name order; empty for Original.
std::vector<std::string> buildLuaScenarioCommonPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &scenarioRoot);

// The map's script followed by its overlays: the mounted packages', the active ruleset's, then the active scenario's,
// whose common scripts come first (events/common/*.lua for every map; events/common.lua only when the map has a
// scenario overlay, as Rise of Baa's).
std::string appendLuaScriptOverlays(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &baseName,
    const std::string &rulesetRoot,
    const std::string &luaSource,
    std::string &resolvedPath,
    const std::string &scenarioRoot = {});

std::string appendLuaGlobalScriptOverlays(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &rulesetRoot,
    const std::string &luaSource,
    std::string &resolvedPath,
    const std::string &scenarioRoot = {});

std::vector<std::string> buildLuaSupportPathCandidates();

// The common scripts of a map's world: first the shared scripts its world.yml names (sharedScripts, as
// worldSharedScriptPaths gives them; Kore S-5), then its own folder (worlds/<world>/events/common/): world_common.lua
// and common.lua, then <world>_common.lua, then its other <world>_*.lua by name (Xeen's generated xeen_quests.lua).
std::vector<std::string> buildLuaWorldCommonPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &worldId,
    const std::vector<std::string> &sharedScriptPaths = {});

std::string prependLuaSupport(
    const std::optional<std::string> &supportSource,
    const std::optional<std::string> &worldCommonSource,
    const std::optional<std::string> &scriptSource);

struct ContentModManifest;

// Content mods' scripts (the mod Lua API, game/events/ModLuaApi.yml), kept apart from the game's scripts and their
// overlays: each runs after the program's own text, in its mod's environment (ModLuaSandbox).
// Who a mod's scripts run as: the numbers they may write or register (the mod's ranges, its required mods', its
// writes_qbits) and the names its aliases give.
std::shared_ptr<const ModLuaOwner> contentModLuaOwner(
    const ContentModManifest &mod,
    const std::vector<ContentModManifest> &mods);

// A file of a content mod's folder by its path there (maps/<stem>.lua, scripts/isle.lua): its text, or nullopt when
// the folder has none or it cannot be read. The game's serves the mods' private folders (AssetFileSystem); the map
// studio reads mod folders from disk through the same order below.
using ContentModFileReader =
    std::function<std::optional<std::string>(const std::string &modId, const std::string &path)>;

// The mods' scripts a map's program runs, in the order of the enabled mods: the map's own script first when a mod adds
// the map (maps/<stem>.lua of `contentOwner`, which may set the map's metadata), then the scripts each mod binds to
// the map. A bound script that cannot be read is a problem; a map without a script of its own has none.
std::vector<ModLuaChunk> contentModMapScriptChunks(
    const ContentModFileReader &readModFile,
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFileName,
    const std::string &contentOwner,
    std::vector<std::string> &problems);

std::vector<ModLuaChunk> contentModMapScriptChunks(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFileName,
    const std::string &contentOwner,
    std::vector<std::string> &problems);

// The mods' global scripts (`scripts:` entries without a map), in the order of the enabled mods.
std::vector<ModLuaChunk> contentModGlobalScriptChunks(
    const ContentModFileReader &readModFile,
    const std::vector<ContentModManifest> &mods,
    std::vector<std::string> &problems);

std::vector<ModLuaChunk> contentModGlobalScriptChunks(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    std::vector<std::string> &problems);

// Before a game with the mods starts: every mod's scripts read behind the support library, those of one place
// together (their syntax, what their top level calls) and its literal QBit writes against what the mod may
// write, as "<mod>: <file>:<line>: ...".
std::vector<std::string> checkContentModScripts(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    const std::optional<std::string> &supportSource);
}
