#include "game/data/MapScriptSources.h"

#include "game/StringUtils.h"
#include "game/maps/MapIdentity.h"

#include <algorithm>

namespace OpenYAMM::Game
{
std::optional<std::string> readFirstExistingText(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::string> &candidates,
    std::string &resolvedPath
)
{
    for (const std::string &candidate : candidates)
    {
        const std::optional<std::string> text = assetFileSystem.readTextFile(candidate);

        if (text)
        {
            resolvedPath = candidate;
            return text;
        }
    }

    return std::nullopt;
}

std::optional<std::string> readExistingTexts(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::string> &candidates,
    std::string &resolvedPath
)
{
    std::string combinedText;
    std::string combinedPath;

    for (const std::string &candidate : candidates)
    {
        const std::optional<std::string> text = assetFileSystem.readTextFile(candidate);

        if (!text)
        {
            continue;
        }

        if (!combinedText.empty())
        {
            combinedText += "\n\n";
        }

        combinedText += *text;

        if (!combinedPath.empty())
        {
            combinedPath += "; ";
        }

        combinedPath += candidate;
    }

    if (combinedText.empty())
    {
        return std::nullopt;
    }

    resolvedPath = combinedPath;
    return combinedText;
}

std::string mapScriptBaseName(const std::string &fileName)
{
    const std::filesystem::path path(fileName);
    return path.stem().string();
}

std::vector<std::string> buildLuaScriptPathCandidates(const std::string &baseName, bool globalScope)
{
    if (globalScope)
    {
        return {
            "events/Global.lua",
            "events/global.lua",
        };
    }

    const std::string lowerBaseName = toLowerCopy(baseName);
    return {
        "events/maps/" + lowerBaseName + ".lua",
        "events/maps/" + baseName + ".lua",
    };
}

bool isLuaMapOverlayFileName(const std::string &entryName, const std::string &baseName)
{
    const std::string lowerEntryName = toLowerCopy(entryName);
    const std::string lowerBaseName = toLowerCopy(baseName);

    if (!lowerEntryName.ends_with(".lua"))
    {
        return false;
    }

    return lowerEntryName.starts_with(lowerBaseName + "_")
        || lowerEntryName == lowerBaseName + ".fixup.lua";
}

// Map overlays of the mounted packages, then those of the active ruleset's package (`rulesetRoot`, empty for
// Standard), followed by the selected scenario.
std::vector<std::string> buildLuaScriptOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &baseName,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot)
{
    std::vector<std::string> directories = {"events/maps"};
    std::vector<std::string> candidates;

    if (!rulesetRoot.empty())
    {
        directories.push_back(rulesetRoot + "events/maps");
    }

    if (!scenarioRoot.empty())
    {
        directories.push_back(scenarioRoot + "events/maps");
    }

    for (const std::string &directory : directories)
    {
        for (const std::string &entryName : assetFileSystem.enumerate(directory))
        {
            if (isLuaMapOverlayFileName(entryName, baseName))
            {
                candidates.push_back(directory + "/" + entryName);
            }
        }
    }

    return candidates;
}

// Global overlays of the mounted packages, then those of the active ruleset's package (`rulesetRoot`, empty for
// Standard), followed by the selected scenario.
std::vector<std::string> buildLuaGlobalScriptOverlayPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &rulesetRoot,
    const std::string &scenarioRoot)
{
    std::vector<std::string> directories = {"events"};
    std::vector<std::string> candidates;

    if (!rulesetRoot.empty())
    {
        directories.push_back(rulesetRoot + "events");
    }

    if (!scenarioRoot.empty())
    {
        directories.push_back(scenarioRoot + "events");
    }

    for (const std::string &directory : directories)
    {
        for (const std::string &entryName : assetFileSystem.enumerate(directory))
        {
            if (isLuaMapOverlayFileName(entryName, "Global"))
            {
                candidates.push_back(directory + "/" + entryName);
            }
        }
    }

    return candidates;
}

std::vector<std::filesystem::path> buildLuaScriptSidecarPathCandidates(
    const std::string &baseName,
    const std::optional<std::filesystem::path> &geometryPath,
    const std::optional<std::filesystem::path> &scenePath)
{
    const std::string lowerBaseName = toLowerCopy(baseName);
    std::vector<std::filesystem::path> candidates;

    const auto appendDirectoryCandidates =
        [&](const std::optional<std::filesystem::path> &directory)
    {
        if (!directory || directory->empty())
        {
            return;
        }

        const std::filesystem::path normalizedDirectory = directory->lexically_normal();
        const std::filesystem::path lowerCandidate = normalizedDirectory / (lowerBaseName + ".lua");
        candidates.push_back(lowerCandidate);

        const std::filesystem::path exactCandidate = normalizedDirectory / (baseName + ".lua");

        if (exactCandidate != lowerCandidate)
        {
            candidates.push_back(exactCandidate);
        }
    };

    appendDirectoryCandidates(geometryPath ? std::optional<std::filesystem::path>(geometryPath->parent_path()) : std::nullopt);
    appendDirectoryCandidates(scenePath ? std::optional<std::filesystem::path>(scenePath->parent_path()) : std::nullopt);
    appendDirectoryCandidates(std::filesystem::current_path());
    return candidates;
}

std::vector<std::string> buildLuaScenarioCommonPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &scenarioRoot)
{
    std::vector<std::string> candidates;

    if (scenarioRoot.empty())
    {
        return candidates;
    }

    const std::string directory = scenarioRoot + "events/common";

    for (const std::string &entry : assetFileSystem.enumerate(directory))
    {
        if (toLowerCopy(entry).ends_with(".lua"))
        {
            candidates.push_back(directory + "/" + entry);
        }
    }

    std::sort(candidates.begin(), candidates.end(), [](const std::string &left, const std::string &right)
    {
        return toLowerCopy(left) < toLowerCopy(right);
    });
    return candidates;
}

std::string appendLuaScriptOverlays(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &baseName,
    const std::string &rulesetRoot,
    const std::string &luaSource,
    std::string &resolvedPath,
    const std::string &scenarioRoot)
{
    std::string combinedLuaSource = luaSource;
    const auto append = [&](const std::string &path, const std::string &label)
    {
        if (const std::optional<std::string> source = assetFileSystem.readTextFile(path))
        {
            combinedLuaSource += "\n\n" + label + path + "\n" + *source + "\n";
            resolvedPath += " + " + path;
        }
    };

    // The scenario's common scripts: events/common/*.lua for every map, in name order; events/common.lua (Rise of
    // Baa's) only in front of the map's own scenario overlays.
    const std::vector<std::string> scenarioCommon = buildLuaScenarioCommonPathCandidates(assetFileSystem, scenarioRoot);
    bool scenarioStarted = false;
    const auto startScenario = [&](bool withOverlays)
    {
        scenarioStarted = true;

        for (const std::string &path : scenarioCommon)
        {
            append(path, "-- scenario common: ");
        }

        if (withOverlays)
        {
            append(scenarioRoot + "events/common.lua", "-- scenario common: ");
        }
    };

    for (const std::string &overlayPath :
         buildLuaScriptOverlayPathCandidates(assetFileSystem, baseName, rulesetRoot, scenarioRoot))
    {
        if (!scenarioStarted && !scenarioRoot.empty() && overlayPath.starts_with(scenarioRoot))
        {
            startScenario(true);
        }

        append(overlayPath, "-- map overlay: ");
    }

    if (!scenarioStarted && !scenarioCommon.empty())
    {
        startScenario(false);
    }

    return combinedLuaSource;
}

std::string appendLuaGlobalScriptOverlays(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &rulesetRoot,
    const std::string &luaSource,
    std::string &resolvedPath,
    const std::string &scenarioRoot)
{
    std::string combinedLuaSource = luaSource;

    for (const std::string &overlayPath :
         buildLuaGlobalScriptOverlayPathCandidates(assetFileSystem, rulesetRoot, scenarioRoot))
    {
        const std::optional<std::string> overlaySource = assetFileSystem.readTextFile(overlayPath);

        if (!overlaySource)
        {
            continue;
        }

        combinedLuaSource += "\n\n-- global overlay: " + overlayPath + "\n";
        combinedLuaSource += *overlaySource;
        resolvedPath += " + " + overlayPath;
    }

    return combinedLuaSource;
}


std::vector<std::string> buildLuaSupportPathCandidates()
{
    return {
        "scripts/common/event_support.lua",
        "scripts/common/EventSupport.lua",
    };
}

std::vector<std::string> buildLuaWorldCommonPathCandidates(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &worldId,
    const std::vector<std::string> &sharedScriptPaths)
{
    const std::string normalizedWorldId = normalizeWorldId(worldId);

    if (normalizedWorldId.empty())
    {
        return {};
    }

    const std::string directory = "worlds/" + normalizedWorldId + "/events/common/";
    const std::string ownPrefix = normalizedWorldId + "_";
    const std::string ownCommon = ownPrefix + "common.lua";
    std::vector<std::string> candidates = sharedScriptPaths;
    candidates.push_back(directory + "world_common.lua");
    candidates.push_back(directory + "common.lua");
    candidates.push_back(directory + ownCommon);
    std::vector<std::string> ownScripts;

    for (const std::string &entry : assetFileSystem.enumerate(directory.substr(0, directory.size() - 1)))
    {
        const std::string name = toLowerCopy(entry);

        if (name.starts_with(ownPrefix) && name.ends_with(".lua") && name != ownCommon)
        {
            ownScripts.push_back(directory + entry);
        }
    }

    std::sort(ownScripts.begin(), ownScripts.end());
    candidates.insert(candidates.end(), ownScripts.begin(), ownScripts.end());
    return candidates;
}

std::string prependLuaSupport(
    const std::optional<std::string> &supportSource,
    const std::optional<std::string> &worldCommonSource,
    const std::optional<std::string> &scriptSource)
{
    if (!scriptSource)
    {
        return {};
    }

    std::string combinedSource;

    if (supportSource && !supportSource->empty())
    {
        combinedSource += *supportSource;
        combinedSource += "\n\n";
    }

    if (worldCommonSource && !worldCommonSource->empty())
    {
        combinedSource += *worldCommonSource;
        combinedSource += "\n\n";
    }

    combinedSource += *scriptSource;
    return combinedSource;
}
}
