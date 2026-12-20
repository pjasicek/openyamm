#include "core/OutdoorDecorationCollision.h"

#include "core/OutdoorModel.h"
#include "core/StagedMods.h"
#include "game/FaceEnums.h"

#include <cgltf/cgltf.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <map>
#include <memory>
#include <optional>
#include <regex>

namespace OpenYAMM::Studio
{
namespace
{
// The texture the hidden faces carry (never drawn): a stone every world mounts.
constexpr const char *CollisionTexture = "cwb1";

using CollisionBinding = DecorationCollisionModels::Binding;
using CollisionShape = DecorationCollisionModels::Shape;

std::string lowercase(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(), [](unsigned char character)
    {
        return static_cast<char>(std::tolower(character));
    });
    return text;
}

// The bindings that ask for collision, by decoration name: the engine's, each replaced by the world's of that name (a
// world entry without `collision` or with `model: null` takes the engine's away), then the content mods' staged in
// `mountRoot` (core/StagedMods.h), whose models under their own assets/ are named by their paths on disk. `drawn`:
// every binding to a model on the ground, collision or not.
std::map<std::string, CollisionBinding> collisionBindings(const std::filesystem::path &assetRoot,
    const std::string &world, const std::string &mapStem, bool indoors, bool drawn,
    const std::filesystem::path &mountRoot)
{
    std::map<std::string, CollisionBinding> bindings;
    const std::string manifest = indoors ? "indoor_decorations.yml" : "decorations.yml";
    std::vector<std::vector<YAML::Node>> entrySets;

    for (const std::filesystem::path &path : {assetRoot / "engine" / "models" / manifest,
             assetRoot / "worlds" / world / "models" / manifest})
    {
        std::error_code error;

        if (!std::filesystem::exists(path, error))
        {
            continue;
        }

        try
        {
            const YAML::Node entries = YAML::LoadFile(path.string())["decorations"];
            entrySets.emplace_back(entries && entries.IsSequence() ? std::vector<YAML::Node>(entries.begin(),
                entries.end()) : std::vector<YAML::Node>());
        }
        catch (const YAML::Exception &)
        {
            continue;
        }
    }

    // A mod's entries name decorations of its own (<mod>_...): they replace none of the game's.
    std::vector<std::string> modWarnings;
    entrySets.push_back(contentModDecorationBindings(stagedContentMods(mountRoot, modWarnings), indoors, modWarnings));

    for (const std::vector<YAML::Node> &entries : entrySets)
    {
        std::map<std::string, bool> seen;

        for (const YAML::Node &entry : entries)
        {

            if (!entry.IsMap() || !entry["name"])
            {
                continue;
            }

            const YAML::Node maps = entry["maps"];

            if (maps && maps.IsSequence())
            {
                bool listed = false;

                for (const YAML::Node &map : maps)
                {
                    const std::string name = lowercase(map.as<std::string>(""));
                    listed = listed || name == lowercase(mapStem) || name == lowercase(mapStem + (indoors ? ".blv" : ".odm"));
                }

                if (!listed)
                {
                    continue;
                }
            }

            const std::string name = lowercase(entry["name"].as<std::string>(""));

            // A world's entry for a name replaces every entry of that name before it (the engine's).
            if (!seen[name])
            {
                bindings.erase(name);
                seen[name] = true;
            }

            if (!entry["model"] || entry["model"].IsNull()
                || (!drawn && entry["collision"].as<std::string>("") != "model")
                || entry["mount"].as<std::string>("ground") != "ground")
            {
                continue;
            }

            CollisionBinding binding;
            binding.model = entry["model"].as<std::string>("");
            binding.collisionModel = entry["collision_model"].as<std::string>("");
            binding.scatter = entry["collision_scatter"].as<bool>(false);
            std::string placementError;

            if (!binding.model.empty() && Game::decorationGroundPlacementOf(entry, binding.placement, placementError))
            {
                bindings[name] = binding;
            }
        }
    }

    return bindings;
}

// The last mesh of a mesh's `openyamm_lods` chain (the engine's LOD metadata in its extras), or the mesh itself.
const cgltf_mesh *coarsestLodOf(const cgltf_data &data, const cgltf_mesh &mesh)
{
    cgltf_size size = 0;
    cgltf_copy_extras_json(&data, &mesh.extras, nullptr, &size);

    if (size <= 1)
    {
        return &mesh;
    }

    std::string json(size, '\0');

    if (cgltf_copy_extras_json(&data, &mesh.extras, json.data(), &size) != cgltf_result_success)
    {
        return &mesh;
    }

    try
    {
        const YAML::Node lods = YAML::Load(json.c_str())["openyamm_lods"];

        if (lods && lods.IsSequence() && lods.size() > 0)
        {
            const size_t index = lods[lods.size() - 1].as<size_t>();

            if (index < data.meshes_count)
            {
                return &data.meshes[index];
            }
        }
    }
    catch (const YAML::Exception &)
    {
    }

    return &mesh;
}

// `coarsestLod`: each node's mesh is replaced by the coarsest of its LODs (a model without LODs keeps its mesh).
std::optional<CollisionShape> readCollisionShape(const std::filesystem::path &glbPath, bool boundsOnly = false,
    bool coarsestLod = false)
{
    cgltf_options options = {};
    cgltf_data *pData = nullptr;
    const std::string path = glbPath.string();

    if (cgltf_parse_file(&options, path.c_str(), &pData) != cgltf_result_success)
    {
        return std::nullopt;
    }

    const std::unique_ptr<cgltf_data, decltype(&cgltf_free)> owned(pData, &cgltf_free);

    if (cgltf_load_buffers(&options, pData, path.c_str()) != cgltf_result_success)
    {
        return std::nullopt;
    }

    static const std::regex lodWords("_lod[0-9]");
    CollisionShape shape;
    bool any = false;

    for (size_t nodeIndex = 0; nodeIndex < pData->nodes_count; ++nodeIndex)
    {
        const cgltf_node &node = pData->nodes[nodeIndex];

        if (node.mesh == nullptr || node.skin != nullptr || std::regex_search(lowercase(
                std::string(node.mesh->name ? node.mesh->name : "") + (node.name ? node.name : "")), lodWords))
        {
            continue;
        }

        const cgltf_mesh &mesh = coarsestLod ? *coarsestLodOf(*pData, *node.mesh) : *node.mesh;
        float matrix[16];
        cgltf_node_transform_world(&node, matrix);
        const auto toAsset = [&matrix](const float *local)
        {
            return std::array<double, 3>{
                double(matrix[0] * local[0] + matrix[4] * local[1] + matrix[8] * local[2] + matrix[12]),
                double(matrix[1] * local[0] + matrix[5] * local[1] + matrix[9] * local[2] + matrix[13]),
                double(matrix[2] * local[0] + matrix[6] * local[1] + matrix[10] * local[2] + matrix[14])};
        };

        for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives_count; ++primitiveIndex)
        {
            const cgltf_primitive &primitive = mesh.primitives[primitiveIndex];
            const cgltf_accessor *pPositions = nullptr;

            for (size_t attributeIndex = 0; attributeIndex < primitive.attributes_count; ++attributeIndex)
            {
                if (primitive.attributes[attributeIndex].type == cgltf_attribute_type_position)
                {
                    pPositions = primitive.attributes[attributeIndex].data;
                }
            }

            if (pPositions == nullptr || primitive.type != cgltf_primitive_type_triangles)
            {
                continue;
            }

            std::vector<std::array<double, 3>> points(pPositions->count);

            for (size_t vertex = 0; vertex < pPositions->count; ++vertex)
            {
                float local[3] = {0.0f, 0.0f, 0.0f};
                cgltf_accessor_read_float(pPositions, vertex, local, 3);
                points[vertex] = toAsset(local);

                if (!any || points[vertex][1] < shape.low)
                {
                    shape.low = points[vertex][1];
                }

                if (!any || points[vertex][1] > shape.high)
                {
                    shape.high = points[vertex][1];
                }

                any = true;
            }

            if (boundsOnly)
            {
                continue;
            }

            const size_t count = primitive.indices ? primitive.indices->count : points.size();

            for (size_t corner = 0; corner + 2 < count; corner += 3)
            {
                for (size_t offset = 0; offset < 3; ++offset)
                {
                    const size_t index = primitive.indices
                        ? cgltf_accessor_read_index(primitive.indices, corner + offset) : corner + offset;

                    if (index < points.size())
                    {
                        shape.triangles.push_back(points[index]);
                    }
                }
            }
        }
    }

    if (!any || shape.high - shape.low <= 0.0 || (!boundsOnly && shape.triangles.size() < 3))
    {
        return std::nullopt;
    }

    shape.triangles.resize(shape.triangles.size() / 3 * 3);
    return shape;
}
}

std::map<std::string, double> decorationDrawnReach(const std::filesystem::path &assetRoot, const std::string &world,
    const std::string &mapStem, const std::vector<std::string> &names, const std::filesystem::path &mountRoot)
{
    std::map<std::string, double> reach;

    if (assetRoot.empty() || names.empty())
    {
        return reach;
    }

    const std::map<std::string, CollisionBinding> bindings =
        collisionBindings(assetRoot, world, mapStem, false, true, mountRoot);

    for (const std::string &name : names)
    {
        const std::map<std::string, CollisionBinding>::const_iterator found = bindings.find(lowercase(name));

        if (found == bindings.end() || reach.contains(found->first))
        {
            continue;
        }

        // A mod's model is named by its path on disk, which the asset root does not change.
        const std::optional<CollisionShape> shape = readCollisionShape(assetRoot / found->second.model);

        if (!shape)
        {
            continue;
        }

        // The game scales the model to the binding's height (glTF is y-up): across x and z from its origin.
        const double scale = double(found->second.placement.height) / (shape->high - shape->low);
        double farthest = 0.0;

        for (const std::array<double, 3> &point : shape->triangles)
        {
            farthest = std::max({farthest, std::fabs(point[0]), std::fabs(point[2])});
        }

        reach[found->first] = farthest * scale;
    }

    return reach;
}

DecorationCollisionModels::DecorationCollisionModels(const std::filesystem::path &assets,
    const std::string &world, const std::string &mapStem, bool indoors, const std::filesystem::path &mountRoot)
    : m_assets(assets), m_bindings(collisionBindings(assets, world, mapStem, indoors, false, mountRoot))
{
}

std::vector<std::array<double, 3>> DecorationCollisionModels::place(const std::string &name, double x, double y,
    double z, double facing, bool scattered, std::vector<std::string> &warnings)
{
    const auto found = m_bindings.find(lowercase(name));
    if (found == m_bindings.end() || (scattered && !found->second.scatter))
    {
        return {};
    }
    const Binding &binding = found->second;
    // `collision_model: lod`: the visible model's coarsest LOD (its base mesh when it has none).
    const bool coarsestLod = binding.collisionModel == "lod";
    const std::string &file = binding.collisionModel.empty() || coarsestLod ? binding.model : binding.collisionModel;
    // A proxy is in the visible model's coordinate system. Its own height can exclude the plume or tall thin trim.
    const std::string key = binding.model + "|" + binding.collisionModel;
    auto [cached, inserted] = m_shapes.try_emplace(key);
    if (inserted)
    {
        cached->second = readCollisionShape(m_assets / file, false, coarsestLod);
        if (cached->second && !binding.collisionModel.empty())
        {
            const auto visible = readCollisionShape(m_assets / binding.model, true);
            if (visible)
            {
                cached->second->low = visible->low;
                cached->second->high = visible->high;
            }
            else
            {
                cached->second.reset();
            }
        }
        if (!cached->second)
        {
            warnings.push_back("decoration collision: " + file + " (`collision: model` of " + name
                + ") cannot be read as a glTF model of triangles: no collision under it");
        }
    }
    if (!cached->second)
    {
        return {};
    }
    const Shape &shape = *cached->second;
    // Placed as the game places the drawn model (DecorationModelSet, decorationGroundMatrix).
    const std::array<double, 16> m =
        Game::decorationGroundMatrix(binding.placement, shape.high - shape.low, x, y, z, facing);
    std::vector<std::array<double, 3>> triangles;
    triangles.reserve(shape.triangles.size());
    for (const auto &p : shape.triangles)
    {
        triangles.push_back({m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12],
            m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]});
    }
    return triangles;
}

std::vector<Game::OutdoorBModel> raiseDecorationCollision(const std::filesystem::path &assetRoot,
    const std::string &world, const std::string &mapStem, const std::vector<OutdoorPlacedDecoration> &decorations,
    const std::vector<std::string> &ids, const std::vector<bool> &hidden, std::vector<std::string> &warnings,
    const std::vector<OutdoorPlacedDecoration> &scatter, const std::filesystem::path &mountRoot)
{
    DecorationCollisionModels library(assetRoot, world, mapStem, false, mountRoot);
    std::vector<Game::OutdoorBModel> models;
    const auto add = [&](const OutdoorPlacedDecoration &decoration, const std::string &id, bool scattered)
    {
        const auto triangles = library.place(decoration.name, decoration.x, decoration.y, decoration.z,
            decoration.facing, scattered, warnings);
        Game::OutdoorBModel model;
        model.name = "collision:" + id;
        OutdoorModelBuilder builder(model);
        for (size_t corner = 0; corner + 2 < triangles.size(); corner += 3)
        {
            builder.hide(builder.addSurface({triangles[corner], triangles[corner + 1], triangles[corner + 2]}, CollisionTexture, 0));
        }
        if (builder.faceCount() > 0)
        {
            builder.finish();
            models.push_back(std::move(model));
        }
    };
    for (size_t i = 0; i < decorations.size(); ++i)
    {
        if (i >= hidden.size() || !hidden[i])
        {
            add(decorations[i], i < ids.size() ? ids[i] : decorations[i].name, false);
        }
    }
    for (size_t i = 0; i < scatter.size(); ++i)
    {
        add(scatter[i], "scatter_" + std::to_string(i), true);
    }
    return models;
}
}
