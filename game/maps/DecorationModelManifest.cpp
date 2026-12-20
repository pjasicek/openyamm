#include "game/maps/DecorationModelManifest.h"

#include "engine/AssetFileSystem.h"
#include "game/StringUtils.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentModManifest.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/WorldDecorations.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <optional>

namespace OpenYAMM::Game
{
namespace
{
std::vector<std::string> manifestPaths(const std::string &worldId, const std::string &fileName)
{
    return {"engine/models/" + fileName, "worlds/" + worldId + "/models/" + fileName};
}

// The entries of the manifests in order; a later manifest's entry for a name replaces the earlier entries of that
// name, and one whose payload (model, or overlay states) is null removes them.
bool mergedManifestEntries(const Engine::AssetFileSystem &assets, const std::vector<std::string> &paths,
    const std::string &sequenceKey, const std::string &payloadKey, std::vector<YAML::Node> &entries,
    std::string &error)
{
    entries.clear();
    for (size_t pathIndex = 0; pathIndex < paths.size(); ++pathIndex)
    {
        const std::optional<std::string> text = assets.readTextFile(paths[pathIndex]);
        if (!text)
        {
            continue;
        }
        try
        {
            const YAML::Node document = YAML::Load(*text);
            if (!document[sequenceKey].IsSequence())
            {
                error = "decoration manifest requires a " + sequenceKey + " sequence: " + paths[pathIndex];
                return false;
            }
            std::vector<YAML::Node> added;
            for (const YAML::Node &entry : document[sequenceKey])
            {
                added.push_back(entry);
            }
            if (pathIndex > 0)
            {
                std::vector<std::string> replaced;
                for (const YAML::Node &entry : added)
                {
                    replaced.push_back(toLowerCopy(entry["name"].as<std::string>()));
                }
                // Filtered into a new vector: assigning a YAML::Node (as erase_if would) overwrites the node it
                // refers to instead of rebinding it.
                std::vector<YAML::Node> kept;
                for (const YAML::Node &earlier : entries)
                {
                    if (std::find(replaced.begin(), replaced.end(), toLowerCopy(earlier["name"].as<std::string>()))
                        == replaced.end())
                    {
                        kept.push_back(earlier);
                    }
                }
                entries.swap(kept);
            }
            for (const YAML::Node &entry : added)
            {
                if (!entry[payloadKey].IsNull())
                {
                    entries.push_back(entry);
                }
            }
        }
        catch (const YAML::Exception &exception)
        {
            error = paths[pathIndex] + ": " + exception.what();
            return false;
        }
    }
    return true;
}

// The content mods' bindings of their own decorations (their binding decoration_models is models/decorations.yml,
// indoor_decoration_models models/indoor_decorations.yml), after the game's: each entry names a decoration of its mod
// (<mod>_...), and its model paths name the mod's assets/ through resolveContentModAssetPath.
bool appendContentModEntries(const Engine::AssetFileSystem &assets, const std::string &fileName,
    std::vector<YAML::Node> &entries, std::string &error)
{
    for (const Engine::PrivateModRoot &mod : assets.installedContentOptions().privateMods)
    {
        const std::string path = Engine::AssetFileSystem::privateModPath(mod.id, contentModDecorationModelsPath(
            fileName == "indoor_decorations.yml" ? "indoor_decoration_models" : "decoration_models"));
        const std::optional<std::string> text = assets.readTextFile(path);

        if (!text)
        {
            continue;
        }

        try
        {
            const YAML::Node document = YAML::Load(*text);

            if (!document["decorations"] || !document["decorations"].IsSequence())
            {
                error = "decoration manifest requires a decorations sequence: " + path;
                return false;
            }

            const std::string prefix = toLowerCopy(mod.id) + "_";

            for (const YAML::Node &source : document["decorations"])
            {
                YAML::Node entry = YAML::Clone(source);
                const std::string name = toLowerCopy(source["name"].as<std::string>(""));

                if (!name.starts_with(prefix) || !source["model"] || !source["model"].IsScalar())
                {
                    error = path + ": an entry binds a decoration of its own mod (" + prefix + "...) to a model: "
                        + name;
                    return false;
                }

                const auto resolve = [&mod, &path, &error](YAML::Node node) -> bool
                {
                    std::string pathError;
                    const std::optional<std::string> resolved =
                        resolveContentModAssetPath(mod.id, node.as<std::string>(), pathError);

                    if (!resolved)
                    {
                        error = path + ": " + pathError;
                        return false;
                    }

                    node = *resolved;
                    return true;
                };

                for (const char *pKey : {"model", "animated", "free_model"})
                {
                    if (source[pKey] && source[pKey].IsScalar() && !resolve(entry[pKey]))
                    {
                        return false;
                    }
                }

                if (source["parts"] && source["parts"].IsSequence())
                {
                    for (YAML::Node part : entry["parts"])
                    {
                        if (!resolve(part))
                        {
                            return false;
                        }
                    }
                }

                entries.push_back(entry);
            }
        }
        catch (const YAML::Exception &exception)
        {
            error = path + ": " + exception.what();
            return false;
        }
    }

    return true;
}
}

std::vector<std::string> decorationModelManifestPaths(const std::string &worldId, const std::string &mapFile)
{
    const bool indoor = toLowerCopy(mapFile).ends_with(".blv");
    return manifestPaths(worldId, indoor ? "indoor_decorations.yml" : "decorations.yml");
}

std::vector<std::string> decorationOverlayManifestPaths(const std::string &worldId)
{
    return manifestPaths(worldId, "decoration_overlays.yml");
}

bool decorationModelBindsOnMap(const YAML::Node &entry, const std::string &mapFile)
{
    if (!entry["maps"])
    {
        return true;
    }
    const std::string lowerMap = toLowerCopy(mapFile);
    const std::vector<std::string> maps = entry["maps"].as<std::vector<std::string>>();
    return std::any_of(maps.begin(), maps.end(),
        [&](const std::string &map) { return toLowerCopy(map) == lowerMap; });
}

bool decorationModelEntries(const Engine::AssetFileSystem &assets, const std::string &worldId,
    const std::string &mapFile, std::vector<YAML::Node> &entries, std::string &error)
{
    // Scenario layers bind the decorations of their own rows (engine/layers/<id>/models/), after the engine and
    // before the world. A layer's rows exist only while its scenario is chosen, so its entries bind nothing otherwise.
    std::vector<std::string> paths = decorationModelManifestPaths(worldId, mapFile);
    const std::string fileName = std::filesystem::path(paths.front()).filename().string();
    std::vector<std::string> layers = assets.enumerate(LayersRoot);
    std::sort(layers.begin(), layers.end());
    for (const std::string &layer : layers)
    {
        paths.insert(paths.end() - 1, layerPackageRoot(layer) + "models/" + fileName);
    }
    if (!mergedManifestEntries(assets, paths, "decorations", "model", entries, error)
        || !appendContentModEntries(assets, fileName, entries, error))
    {
        return false;
    }
    try
    {
        std::vector<YAML::Node> binding;
        for (const YAML::Node &entry : entries)
        {
            if (decorationModelBindsOnMap(entry, mapFile))
            {
                binding.push_back(entry);
            }
        }
        entries.swap(binding);
    }
    catch (const YAML::Exception &exception)
    {
        error = "decoration model manifest maps: " + std::string(exception.what());
        return false;
    }
    return true;
}

bool decorationOverlayEntries(const Engine::AssetFileSystem &assets, const std::string &worldId,
    std::vector<YAML::Node> &entries, std::string &error)
{
    return mergedManifestEntries(assets, decorationOverlayManifestPaths(worldId), "overlays", "states", entries,
        error);
}

bool decorationModelCollisionOf(const YAML::Node &entry, DecorationModelCollision &collision, std::string &error)
{
    try
    {
        const std::string value = entry["collision"].as<std::string>("");
        collision = value == "model" ? DecorationModelCollision::Model
            : value == "mesh" ? DecorationModelCollision::Mesh : DecorationModelCollision::Cylinder;

        if (!value.empty() && collision == DecorationModelCollision::Cylinder)
        {
            error = "decoration model collision must be model or mesh, not " + value;
            return false;
        }

        if (collision == DecorationModelCollision::Mesh
            && (entry["mount"].as<std::string>("ground") != "ground" || entry["swing"]))
        {
            error = "decoration model collision: mesh needs a model standing still on the ground (no mount: wall, "
                "no swing)";
            return false;
        }
    }
    catch (const YAML::Exception &exception)
    {
        error = "decoration model collision: " + std::string(exception.what());
        return false;
    }

    return true;
}

bool modelledDecorationNames(const Engine::AssetFileSystem &assets, const std::string &worldId,
    const std::string &mapFile, std::vector<std::string> &names, std::string &error,
    std::vector<DecorationMeshCollisionBinding> *pMeshCollision)
{
    names.clear();
    if (pMeshCollision != nullptr)
    {
        pMeshCollision->clear();
    }
    std::vector<YAML::Node> entries;
    if (!decorationModelEntries(assets, worldId, mapFile, entries, error))
    {
        return false;
    }
    const bool outdoor = !toLowerCopy(mapFile).ends_with(".blv");
    try
    {
        for (const YAML::Node &entry : entries)
        {
            names.push_back(toLowerCopy(entry["name"].as<std::string>()));
            DecorationModelCollision collision = DecorationModelCollision::Cylinder;
            std::string fieldError;
            DecorationMeshCollisionBinding binding;
            if (pMeshCollision != nullptr && outdoor && decorationModelCollisionOf(entry, collision, fieldError)
                && collision == DecorationModelCollision::Mesh
                && decorationGroundPlacementOf(entry, binding.placement, fieldError))
            {
                binding.name = names.back();
                binding.model = entry["model"].as<std::string>();
                pMeshCollision->push_back(std::move(binding));
            }
        }
    }
    catch (const YAML::Exception &exception)
    {
        error = "decoration model manifest names: " + std::string(exception.what());
        return false;
    }
    return true;
}

std::unordered_set<std::string> mapEventSpriteNames(const Engine::AssetFileSystem &assets, const std::string &worldId,
    const std::string &mapFile)
{
    // The map's script and its overlays (<map>_*.lua), as the event runtime loads them, and the world's common scripts
    // (events/common/*.lua), which every map of the world runs (Hesper's pickups swap their sprites there).
    const std::string directory = "worlds/" + worldId + "/events/maps";
    const std::string stem = toLowerCopy(std::filesystem::path(mapFile).stem().string());
    std::vector<std::string> scripts = {directory + "/" + stem + ".lua"};
    for (const std::string &entry : assets.enumerate(directory))
    {
        const std::string lowerEntry = toLowerCopy(entry);
        if (lowerEntry.starts_with(stem + "_") && lowerEntry.ends_with(".lua"))
        {
            scripts.push_back(directory + "/" + entry);
        }
    }
    // The shared common scripts its world.yml names (sharedScripts) run on every map of the world too.
    const std::vector<std::string> sharedScripts = worldSharedScriptPaths(assets, worldId);
    scripts.insert(scripts.end(), sharedScripts.begin(), sharedScripts.end());
    const std::string commonDirectory = "worlds/" + worldId + "/events/common";
    for (const std::string &entry : assets.enumerate(commonDirectory))
    {
        if (toLowerCopy(entry).ends_with(".lua"))
        {
            scripts.push_back(commonDirectory + "/" + entry);
        }
    }
    std::unordered_set<std::string> names;
    for (const std::string &script : scripts)
    {
        const std::optional<std::string> text = assets.readTextFile(script);
        if (!text)
        {
            continue;
        }
        // SetSprite(cog, setting, "name"): the third argument when it is a string literal.
        static const std::string Call = "SetSprite(";
        for (size_t found = text->find(Call); found != std::string::npos; found = text->find(Call, found + 1))
        {
            size_t cursor = found + Call.size();
            int commas = 0;
            while (cursor < text->size() && commas < 2 && (*text)[cursor] != ')' && (*text)[cursor] != '\n')
            {
                commas += (*text)[cursor] == ',' ? 1 : 0;
                ++cursor;
            }
            while (cursor < text->size() && (*text)[cursor] == ' ')
            {
                ++cursor;
            }
            if (commas != 2 || cursor >= text->size() || (*text)[cursor] != '"')
            {
                continue;
            }
            const size_t end = text->find('"', cursor + 1);
            if (end != std::string::npos)
            {
                names.insert(toLowerCopy(text->substr(cursor + 1, end - cursor - 1)));
            }
        }
    }
    return names;
}
}
