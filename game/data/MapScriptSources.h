#pragma once

#include "engine/AssetFileSystem.h"

#include <filesystem>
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
}
