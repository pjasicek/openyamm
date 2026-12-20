#include "core/OutdoorModelCopies.h"

#include "core/Json.h"
#include "core/Project.h"
#include "core/SketchRead.h"

#include "game/outdoor/OutdoorMapData.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>

namespace OpenYAMM::Studio
{
namespace
{
std::string lowerCased(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

// A copy as a list entry says it: nothing when a field is missing or names what no map file or world folder is.
std::optional<OutdoorModelCopy> copyOf(
    const std::string &model,
    const std::string &world,
    const std::string &map,
    const YAML::Node &sources)
{
    OutdoorModelCopy copy;
    copy.model = model;
    copy.world = world;
    copy.map = lowerCased(map);

    if (copy.model.empty() || copy.map.empty() || copy.map.find('/') != std::string::npos
        || copy.map.find("..") != std::string::npos || copy.world.empty()
        || copy.world.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") != std::string::npos
        || !sources.IsDefined() || !sources.IsSequence() || sources.size() == 0)
    {
        return std::nullopt;
    }

    for (size_t index = 0; index < sources.size(); ++index)
    {
        if (!sources[index].IsScalar() || sources[index].Scalar().empty())
        {
            return std::nullopt;
        }

        copy.sources.push_back(sources[index].Scalar());
    }

    return copy;
}

const OutdoorShippedModels *shippedModelsOf(
    const OutdoorModelCopy &copy,
    const std::filesystem::path &assetRoot,
    OutdoorShippedMaps &shipped)
{
    const std::string key = assetRoot.string() + "|" + copy.world + "|" + copy.map;
    const OutdoorShippedMaps::const_iterator known = shipped.find(key);

    if (known != shipped.end())
    {
        return known->second ? &*known->second : nullptr;
    }

    std::optional<OutdoorShippedModels> read;
    std::string bytes;

    if (readTextFile(assetRoot / "worlds" / copy.world / "maps" / copy.map, bytes))
    {
        std::optional<Game::OutdoorMapData> map =
            Game::OutdoorMapDataLoader().loadFromBytes(std::vector<uint8_t>(bytes.begin(), bytes.end()));

        if (map)
        {
            read.emplace();
            read->models = std::move(map->bmodels);
            read->coplanar = findOutdoorCoplanarFaces(read->models);
            read->backToBack = findOutdoorBackToBackFaces(read->models);
        }
    }

    const std::optional<OutdoorShippedModels> &kept = shipped.emplace(key, std::move(read)).first->second;
    return kept ? &*kept : nullptr;
}
}

std::vector<OutdoorModelCopy> sketchModelCopies(const YAML::Node &sketch, const std::string &world)
{
    std::vector<OutdoorModelCopy> copies;
    const YAML::Node structures = childOf(sketch, "structures");

    for (size_t index = 0; structures.IsDefined() && structures.IsSequence() && index < structures.size(); ++index)
    {
        const YAML::Node structure = structures[index];
        const YAML::Node from = childOf(structure, "from");
        const YAML::Node drop = childOf(structure, "drop_overlaps");

        if (textOf(structure, "kind") != "model" || childOf(from, "glb").IsDefined()
            || (drop.IsDefined() && !(drop.IsScalar() && drop.Scalar() == "false")))
        {
            continue;
        }

        const std::optional<OutdoorModelCopy> copy = copyOf(textOf(structure, "id"),
            textOf(from, "world").empty() ? world : textOf(from, "world"), textOf(from, "map"),
            childOf(from, "models"));

        if (copy)
        {
            copies.push_back(*copy);
        }
    }

    return copies;
}

std::vector<OutdoorModelCopy> studioFileModelCopies(const YAML::Node &studioFile)
{
    std::vector<OutdoorModelCopy> copies;
    const YAML::Node list = childOf(studioFile, "model_copies");

    for (size_t index = 0; list.IsDefined() && list.IsSequence() && index < list.size(); ++index)
    {
        const YAML::Node entry = list[index];
        const std::optional<OutdoorModelCopy> copy = copyOf(textOf(entry, "model"), textOf(entry, "world"),
            textOf(entry, "map"), childOf(entry, "models"));

        if (copy)
        {
            copies.push_back(*copy);
        }
    }

    return copies;
}

std::string modelCopiesStudioText(const std::vector<OutdoorModelCopy> &copies)
{
    if (copies.empty())
    {
        return {};
    }

    std::string text = "# The models copied from shipped maps as they are (sketch.yml `kind: model`, `from: {map, "
        "models}`): the audit says the\n# overlaps the shipped models have themselves as info.\nmodel_copies:\n";

    for (const OutdoorModelCopy &copy : copies)
    {
        text += "  - {model: " + jsonQuote(copy.model) + ", world: " + jsonQuote(copy.world) + ", map: "
            + jsonQuote(copy.map) + ", models: [";

        for (size_t index = 0; index < copy.sources.size(); ++index)
        {
            text += (index == 0 ? "" : ", ") + jsonQuote(copy.sources[index]);
        }

        text += "]}\n";
    }

    return text;
}

size_t markOutdoorPairsAsShipped(
    const std::vector<Game::OutdoorBModel> &models,
    std::vector<OutdoorCoplanarPair> &pairs,
    bool backToBack,
    const std::vector<OutdoorModelCopy> &copies,
    const std::filesystem::path &assetRoot,
    OutdoorShippedMaps &shipped)
{
    size_t marked = 0;

    for (const OutdoorModelCopy &copy : copies)
    {
        // Only a map whose copy holds a pair is read.
        const bool holdsPair = std::any_of(pairs.begin(), pairs.end(), [&](const OutdoorCoplanarPair &pair)
        {
            return !pair.asOriginal && pair.asShipped.empty() && pair.firstModel == pair.secondModel
                && pair.firstModel < models.size() && models[pair.firstModel].name == copy.model;
        });

        if (!holdsPair || assetRoot.empty())
        {
            continue;
        }

        const OutdoorShippedModels *pShipped = shippedModelsOf(copy, assetRoot, shipped);

        if (pShipped != nullptr)
        {
            marked += markOutdoorPairsAsShipped(models, pairs, copy, pShipped->models,
                backToBack ? pShipped->backToBack : pShipped->coplanar);
        }
    }

    return marked;
}
}
