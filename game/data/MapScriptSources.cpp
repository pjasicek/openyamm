#include "game/data/MapScriptSources.h"

#include "game/StringUtils.h"
#include "game/content/ContentModManifest.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/maps/MapIdentity.h"

#include <algorithm>
#include <map>
#include <set>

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

std::shared_ptr<const ModLuaOwner> contentModLuaOwner(
    const ContentModManifest &mod,
    const std::vector<ContentModManifest> &mods)
{
    std::shared_ptr<ModLuaOwner> owner = std::make_shared<ModLuaOwner>();
    owner->modId = mod.id;
    const auto addRanges = [&owner](const ContentModManifest &source)
    {
        for (const ContentModIdRange &range : source.idRanges)
        {
            owner->ownedRanges[range.domain].emplace_back(range.begin, range.end);
        }
    };
    addRanges(mod);
    for (const ContentModSetting &setting : mod.settings)
    {
        owner->settings.emplace(setting.id, std::pair{setting.initial, setting.maximum});
    }
    for (const ContentModEnding &ending : mod.endings)
    {
        owner->endings.push_back(ending.id);
    }

    for (const ContentModAlias &alias : mod.aliases)
    {
        owner->aliases[alias.domain + "/" + alias.name] = alias.value;
    }

    for (const ContentModRequirement &requirement : mod.requirements)
    {
        const auto required = std::find_if(mods.begin(), mods.end(),
            [&requirement](const ContentModManifest &candidate) { return candidate.id == requirement.id; });

        if (required == mods.end())
        {
            continue;
        }

        addRanges(*required);

        for (const ContentModAlias &alias : required->aliases)
        {
            owner->aliases[alias.domain + "/" + required->id + ":" + alias.name] = alias.value;
        }
    }

    for (const ContentModQBitWrite &write : mod.writesQBits)
    {
        owner->ownedRanges["qbits"].emplace_back(write.qbit, write.qbit);
    }

    for (const ContentModEventReplacement &replacement : mod.replacesEvents)
    {
        owner->replacedEvents.emplace(replacement.map + "/" + std::to_string(replacement.event),
            replacement.supersedes);
    }

    return owner;
}

namespace
{
// The mods' files as the game serves them: each from its private folder.
ContentModFileReader assetModFileReader(const Engine::AssetFileSystem &assetFileSystem)
{
    return [&assetFileSystem](const std::string &modId, const std::string &path)
    {
        std::string resolvedPath;
        return readFirstExistingText(
            assetFileSystem, {Engine::AssetFileSystem::privateModPath(modId, path)}, resolvedPath);
    };
}

ModLuaChunk modChunkOf(
    const std::shared_ptr<const ModLuaOwner> &owner,
    const std::string &path,
    std::string text,
    bool ownMap)
{
    ModLuaChunk chunk;
    chunk.owner = owner;
    chunk.path = path;
    chunk.text = std::move(text);
    chunk.ownMap = ownMap;
    return chunk;
}

std::optional<ModLuaChunk> readModChunk(
    const ContentModFileReader &readModFile,
    const std::shared_ptr<const ModLuaOwner> &owner,
    const std::string &path,
    bool ownMap,
    std::vector<std::string> &problems)
{
    std::optional<std::string> text = readModFile(owner->modId, path);

    if (!text)
    {
        problems.push_back(owner->modId + ": " + path + ": the script cannot be read");
        return std::nullopt;
    }

    return modChunkOf(owner, path, std::move(*text), ownMap);
}
}

std::vector<ModLuaChunk> contentModMapScriptChunks(
    const ContentModFileReader &readModFile,
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFileName,
    const std::string &contentOwner,
    std::vector<std::string> &problems)
{
    std::vector<ModLuaChunk> chunks;
    const std::string map = toLowerCopy(mapFileName);

    for (const ContentModManifest &mod : mods)
    {
        std::shared_ptr<const ModLuaOwner> owner;

        if (mod.id == contentOwner)
        {
            owner = contentModLuaOwner(mod, mods);
            const std::string path = contentModMapFilePath(mapScriptBaseName(map) + ".lua");

            // A new map without a script of its own has only what the game generates for it.
            if (std::optional<std::string> text = readModFile(mod.id, path))
            {
                chunks.insert(chunks.begin(), modChunkOf(owner, path, std::move(*text), true));
                chunks.front().map = map;
            }
        }

        for (size_t index = 0; index < mod.scripts.size(); ++index)
        {
            if (index < mod.scriptMaps.size() && mod.scriptMaps[index] == map)
            {
                owner = owner != nullptr ? owner : contentModLuaOwner(mod, mods);

                if (std::optional<ModLuaChunk> chunk =
                        readModChunk(readModFile, owner, mod.scripts[index], mod.id == contentOwner, problems))
                {
                    chunk->map = map;
                    chunks.push_back(std::move(*chunk));
                }
            }
        }
    }

    return chunks;
}

std::vector<ModLuaChunk> contentModMapScriptChunks(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFileName,
    const std::string &contentOwner,
    std::vector<std::string> &problems)
{
    return contentModMapScriptChunks(assetModFileReader(assetFileSystem), mods, mapFileName, contentOwner, problems);
}

std::vector<ModLuaChunk> contentModGlobalScriptChunks(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    std::vector<std::string> &problems)
{
    return contentModGlobalScriptChunks(assetModFileReader(assetFileSystem), mods, problems);
}

std::vector<ModLuaChunk> contentModGlobalScriptChunks(
    const ContentModFileReader &readModFile,
    const std::vector<ContentModManifest> &mods,
    std::vector<std::string> &problems)
{
    std::vector<ModLuaChunk> chunks;

    for (const ContentModManifest &mod : mods)
    {
        std::shared_ptr<const ModLuaOwner> owner;

        for (size_t index = 0; index < mod.scripts.size(); ++index)
        {
            if (index >= mod.scriptMaps.size() || mod.scriptMaps[index].empty())
            {
                owner = owner != nullptr ? owner : contentModLuaOwner(mod, mods);

                if (std::optional<ModLuaChunk> chunk =
                        readModChunk(readModFile, owner, mod.scripts[index], false, problems))
                {
                    chunks.push_back(std::move(*chunk));
                }
            }
        }
    }

    return chunks;
}

std::vector<std::string> checkContentModScripts(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<ContentModManifest> &mods,
    const std::optional<std::string> &supportSource)
{
    std::vector<std::string> problems;
    const std::string support = supportSource.value_or(std::string());

    for (const ContentModManifest &mod : mods)
    {
        // Its own map's script as a map script that may set the map's metadata, the others in the scope they run in.
        struct Script
        {
            std::string path;
            bool ownMap = false;
            std::string map;
        };

        std::vector<Script> scripts;

        for (const ContentModMapEntry &map : mod.maps)
        {
            const std::string path = contentModMapFilePath(mapScriptBaseName(map.file) + ".lua");

            if (map.kind == ContentModMapKindNew
                && assetFileSystem.exists(Engine::AssetFileSystem::privateModPath(mod.id, path)))
            {
                scripts.push_back({path, true, map.file});
            }
        }

        for (size_t index = 0; index < mod.scripts.size(); ++index)
        {
            const bool mapBound = index < mod.scriptMaps.size() && !mod.scriptMaps[index].empty();
            const bool ownMap = mapBound && std::any_of(mod.maps.begin(), mod.maps.end(),
                [&](const ContentModMapEntry &map)
                {
                    return map.kind == ContentModMapKindNew && map.file == mod.scriptMaps[index];
                });
            scripts.push_back({mod.scripts[index], ownMap, mapBound ? mod.scriptMaps[index] : std::string()});
        }

        if (scripts.empty())
        {
            continue;
        }

        const std::shared_ptr<const ModLuaOwner> owner = contentModLuaOwner(mod, mods);
        // The scripts of one place (the global ones, or one map's) run in their order in the mod's one environment, so
        // a script may use at its top level what an earlier one defined.
        std::map<std::string, std::vector<ModLuaChunk>> chunksByMap;

        for (const Script &script : scripts)
        {
            std::optional<ModLuaChunk> chunk = readModChunk(assetModFileReader(assetFileSystem), owner, script.path,
                script.ownMap, problems);

            if (!chunk)
            {
                continue;
            }

            chunk->map = script.map;

            for (const std::string &problem : modLuaOwnedWriteProblems(*chunk))
            {
                problems.push_back(mod.id + ": " + problem);
            }

            chunksByMap[script.map].push_back(std::move(*chunk));
        }

        for (const auto &[map, chunks] : chunksByMap)
        {
            const std::string place = map.empty() ? "global scripts" : map;
            std::string error;
            std::vector<std::string> modErrors;
            ScriptedEventProgram::loadFromLuaText(support, "@" + mod.id + "." + place + ".support",
                map.empty() ? ScriptedEventScope::Global : ScriptedEventScope::Map, chunks, error, modErrors);

            for (const std::string &modError : modErrors)
            {
                // "Mod <id>: <file>:<line>: ..." as the game logs it; the check names the mod once.
                const std::string prefix = "Mod " + mod.id + ": ";
                problems.push_back(mod.id + ": "
                    + (modError.starts_with(prefix) ? modError.substr(prefix.size()) : modError));
            }

            if (!error.empty())
            {
                problems.push_back(mod.id + ": " + place + ": " + error);
            }
        }
    }

    return problems;
}
}
