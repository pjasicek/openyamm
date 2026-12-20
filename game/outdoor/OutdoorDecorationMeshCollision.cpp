#include "game/outdoor/OutdoorDecorationMeshCollision.h"

#include "engine/AssetFileSystem.h"
#include "game/FaceEnums.h"

#include <cgltf/cgltf.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>
#include <memory>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint32_t GlbMagic = 0x46546c67;
constexpr uint32_t GlbJsonChunk = 0x4e4f534a;
constexpr size_t GlbHeaderBytes = 20;
// The level and wall tests of Map Studio's face types (openyamm-studio/core/OutdoorModel.cpp).
constexpr float LevelNormalEpsilon = 1.0e-4f;
// A corner may lie this share of the polygon's size off its plane (the cook's float rounding).
constexpr float PlanarTolerance = 1.0e-3f;
// Twice the area must reach this share of the size squared.
constexpr float AreaTolerance = 1.0e-6f;
// A placed polygon with less than this twice its area (square map units) is left out.
constexpr float GeometryAreaFloor = 1.0e-3f;

struct CgltfDeleter
{
    void operator()(cgltf_data *pData) const
    {
        cgltf_free(pData);
    }
};

using Polygon = std::vector<std::array<float, 3>>;

// Newell's normal (its length is twice the area) and the polygon's size (its bounding box diagonal).
std::array<float, 3> newellNormal(const Polygon &polygon)
{
    std::array<float, 3> normal = {};

    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const std::array<float, 3> &current = polygon[index];
        const std::array<float, 3> &next = polygon[(index + 1) % polygon.size()];
        normal[0] += (current[1] - next[1]) * (current[2] + next[2]);
        normal[1] += (current[2] - next[2]) * (current[0] + next[0]);
        normal[2] += (current[0] - next[0]) * (current[1] + next[1]);
    }

    return normal;
}

float polygonSize(const Polygon &polygon)
{
    std::array<float, 3> low = polygon.front();
    std::array<float, 3> high = polygon.front();

    for (const std::array<float, 3> &corner : polygon)
    {
        for (size_t axis = 0; axis < 3; ++axis)
        {
            low[axis] = std::min(low[axis], corner[axis]);
            high[axis] = std::max(high[axis], corner[axis]);
        }
    }

    return std::sqrt((high[0] - low[0]) * (high[0] - low[0]) + (high[1] - low[1]) * (high[1] - low[1])
        + (high[2] - low[2]) * (high[2] - low[2]));
}

float length3(const std::array<float, 3> &value)
{
    return std::sqrt(value[0] * value[0] + value[1] * value[1] + value[2] * value[2]);
}

// The drawn meshes' Y range: each POSITION accessor's box (glTF requires its bounds), its eight corners through its
// node's world matrix, as the drawn model's bounds hold them for a static model.
bool drawnHeightRange(const cgltf_data &data, float &low, float &high, std::string &error)
{
    low = std::numeric_limits<float>::max();
    high = std::numeric_limits<float>::lowest();

    for (size_t nodeIndex = 0; nodeIndex < data.nodes_count; ++nodeIndex)
    {
        const cgltf_node &node = data.nodes[nodeIndex];

        if (node.mesh == nullptr)
        {
            continue;
        }

        if (node.skin != nullptr)
        {
            error = "a skinned model cannot have a collision mesh";
            return false;
        }

        std::array<float, 16> matrix = {};
        cgltf_node_transform_world(&node, matrix.data());

        for (size_t primitiveIndex = 0; primitiveIndex < node.mesh->primitives_count; ++primitiveIndex)
        {
            const cgltf_primitive &primitive = node.mesh->primitives[primitiveIndex];

            for (size_t attributeIndex = 0; attributeIndex < primitive.attributes_count; ++attributeIndex)
            {
                const cgltf_attribute &attribute = primitive.attributes[attributeIndex];
                const cgltf_accessor *pPositions = attribute.data;

                if (attribute.type != cgltf_attribute_type_position || attribute.index != 0 || pPositions == nullptr
                    || !pPositions->has_min || !pPositions->has_max)
                {
                    continue;
                }

                for (uint32_t corner = 0; corner < 8; ++corner)
                {
                    const float x = (corner & 1) != 0 ? pPositions->max[0] : pPositions->min[0];
                    const float y = (corner & 2) != 0 ? pPositions->max[1] : pPositions->min[1];
                    const float z = (corner & 4) != 0 ? pPositions->max[2] : pPositions->min[2];
                    const float worldY = matrix[1] * x + matrix[5] * y + matrix[9] * z + matrix[13];
                    low = std::min(low, worldY);
                    high = std::max(high, worldY);
                }
            }
        }
    }

    if (!(high > low) || !std::isfinite(low) || !std::isfinite(high))
    {
        error = "the model has no drawn mesh with a height";
        return false;
    }

    return true;
}

std::optional<DecorationCollisionMesh> parseCollisionJson(const char *pJson, size_t size, std::string &error)
{
    cgltf_options options = {};
    options.type = cgltf_file_type_gltf;
    cgltf_data *pParsed = nullptr;

    if (cgltf_parse(&options, pJson, size, &pParsed) != cgltf_result_success || pParsed == nullptr)
    {
        error = "the glTF JSON cannot be read";
        return std::nullopt;
    }

    const std::unique_ptr<cgltf_data, CgltfDeleter> data(pParsed);

    if (cgltf_validate(data.get()) != cgltf_result_success)
    {
        error = "the glTF JSON is not valid";
        return std::nullopt;
    }

    for (size_t nodeIndex = 0; nodeIndex < data->nodes_count; ++nodeIndex)
    {
        const char *pName = data->nodes[nodeIndex].name;

        if (pName != nullptr && std::strncmp(pName, "collision_", 10) == 0)
        {
            error = std::string("node ") + pName + " is still in the model: cook the GLB (tools/install_model.py), "
                "which moves collision_* nodes into its collision mesh";
            return std::nullopt;
        }
    }

    size_t extrasSize = 0;
    cgltf_copy_extras_json(data.get(), &data->asset.extras, nullptr, &extrasSize);
    std::string extrasJson(extrasSize, '\0');

    if (extrasSize == 0
        || cgltf_copy_extras_json(data.get(), &data->asset.extras, extrasJson.data(), &extrasSize)
            != cgltf_result_success)
    {
        error = "the model has no collision mesh (nodes named collision_* in its source GLB, cooked)";
        return std::nullopt;
    }

    DecorationCollisionMesh mesh;

    try
    {
        const YAML::Node extras = YAML::Load(extrasJson.c_str());
        const YAML::Node collision = extras[DecorationCollisionExtrasKey];

        if (!collision)
        {
            error = "the model has no collision mesh (nodes named collision_* in its source GLB, cooked)";
            return std::nullopt;
        }

        if (collision["version"].as<int>(0) != 1 || !collision["polygons"].IsSequence())
        {
            error = std::string(DecorationCollisionExtrasKey) + " needs version 1 and a polygons list";
            return std::nullopt;
        }

        const YAML::Node polygons = collision["polygons"];

        if (polygons.size() == 0)
        {
            error = "the collision mesh has no polygons";
            return std::nullopt;
        }

        if (polygons.size() > DecorationCollisionMaxPolygonsPerModel)
        {
            error = "the collision mesh has " + std::to_string(polygons.size()) + " polygons, more than "
                + std::to_string(DecorationCollisionMaxPolygonsPerModel);
            return std::nullopt;
        }

        for (size_t polygonIndex = 0; polygonIndex < polygons.size(); ++polygonIndex)
        {
            const YAML::Node values = polygons[polygonIndex];

            if (!values.IsSequence() || values.size() % 3 != 0)
            {
                error = "collision polygon " + std::to_string(polygonIndex) + " is not a list of x, y, z corners";
                return std::nullopt;
            }

            Polygon polygon;

            for (size_t value = 0; value + 2 < values.size(); value += 3)
            {
                polygon.push_back({values[value].as<float>(), values[value + 1].as<float>(),
                    values[value + 2].as<float>()});
            }

            const std::string problem = decorationCollisionPolygonProblem(polygon);

            if (!problem.empty())
            {
                error = "collision polygon " + std::to_string(polygonIndex) + ": " + problem;
                return std::nullopt;
            }

            mesh.polygons.push_back(std::move(polygon));
        }
    }
    catch (const YAML::Exception &exception)
    {
        error = std::string(DecorationCollisionExtrasKey) + ": " + exception.what();
        return std::nullopt;
    }

    if (!drawnHeightRange(*data, mesh.drawnLow, mesh.drawnHigh, error))
    {
        return std::nullopt;
    }

    return mesh;
}
}

std::optional<DecorationCollisionMesh> readDecorationCollisionMesh(std::span<const uint8_t> glb, std::string &error)
{
    uint32_t header[5] = {};

    if (glb.size() < GlbHeaderBytes)
    {
        error = "not a binary glTF (GLB)";
        return std::nullopt;
    }

    std::memcpy(header, glb.data(), GlbHeaderBytes);

    if (header[0] != GlbMagic || header[4] != GlbJsonChunk || header[3] == 0
        || header[3] > glb.size() - GlbHeaderBytes)
    {
        error = "not a binary glTF (GLB)";
        return std::nullopt;
    }

    return parseCollisionJson(reinterpret_cast<const char *>(glb.data() + GlbHeaderBytes), header[3], error);
}

std::optional<DecorationCollisionMesh> readDecorationCollisionMesh(
    const Engine::AssetFileSystem &assets,
    const std::string &virtualPath,
    std::string &error)
{
    const std::unique_ptr<Engine::AssetReadStream> pStream = assets.openReadStream(virtualPath);

    if (pStream == nullptr || !pStream->isOpen())
    {
        error = "the model cannot be read: " + virtualPath;
        return std::nullopt;
    }

    std::vector<uint8_t> bytes(GlbHeaderBytes);

    if (pStream->read(bytes.data(), bytes.size()) != int64_t(bytes.size()))
    {
        error = "not a binary glTF (GLB): " + virtualPath;
        return std::nullopt;
    }

    uint32_t jsonBytes = 0;
    std::memcpy(&jsonBytes, bytes.data() + 12, sizeof(jsonBytes));

    if (jsonBytes == 0 || int64_t(jsonBytes) > pStream->length() - int64_t(GlbHeaderBytes))
    {
        error = "not a binary glTF (GLB): " + virtualPath;
        return std::nullopt;
    }

    bytes.resize(GlbHeaderBytes + jsonBytes);

    if (pStream->read(bytes.data() + GlbHeaderBytes, jsonBytes) != int64_t(jsonBytes))
    {
        error = "the model cannot be read: " + virtualPath;
        return std::nullopt;
    }

    return readDecorationCollisionMesh(std::span<const uint8_t>(bytes), error);
}

std::string decorationCollisionPolygonProblem(const std::vector<std::array<float, 3>> &polygon)
{
    if (polygon.size() < 3 || polygon.size() > DecorationCollisionMaxCorners)
    {
        return "it has " + std::to_string(polygon.size()) + " corners (3 to "
            + std::to_string(DecorationCollisionMaxCorners) + ")";
    }

    for (const std::array<float, 3> &corner : polygon)
    {
        if (!std::isfinite(corner[0]) || !std::isfinite(corner[1]) || !std::isfinite(corner[2]))
        {
            return "a corner is not a finite number";
        }
    }

    const float size = polygonSize(polygon);
    const std::array<float, 3> normal = newellNormal(polygon);
    const float doubleArea = length3(normal);

    if (!(size > 0.0f) || doubleArea <= AreaTolerance * size * size)
    {
        return "it has no area (degenerate)";
    }

    const std::array<float, 3> unit = {normal[0] / doubleArea, normal[1] / doubleArea, normal[2] / doubleArea};
    const std::array<float, 3> &origin = polygon.front();

    for (const std::array<float, 3> &corner : polygon)
    {
        const float distance = (corner[0] - origin[0]) * unit[0] + (corner[1] - origin[1]) * unit[1]
            + (corner[2] - origin[2]) * unit[2];

        if (std::fabs(distance) > PlanarTolerance * size)
        {
            return "its corners are not on one plane";
        }
    }

    return {};
}

uint8_t outdoorDecorationPolygonType(const bx::Vec3 &normal)
{
    const bool level = std::fabs(normal.x) < LevelNormalEpsilon && std::fabs(normal.y) < LevelNormalEpsilon;

    if (normal.z >= OutdoorWalkableNormalZ)
    {
        return level ? 3 : 4;
    }

    if (normal.z <= -LevelNormalEpsilon)
    {
        return level ? 5 : 6;
    }

    return 1;
}

void appendOutdoorDecorationMeshFaces(
    const DecorationCollisionMesh &mesh,
    const std::array<float, 16> &placement,
    size_t entityIndex,
    const std::string &decorationName,
    std::vector<OutdoorFaceGeometryData> &faces)
{
    const std::array<float, 16> &m = placement;

    for (size_t polygonIndex = 0; polygonIndex < mesh.polygons.size(); ++polygonIndex)
    {
        Polygon placed;
        placed.reserve(mesh.polygons[polygonIndex].size());

        for (const std::array<float, 3> &p : mesh.polygons[polygonIndex])
        {
            placed.push_back({m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12],
                m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]});
        }

        const std::array<float, 3> normal = newellNormal(placed);
        const float doubleArea = length3(normal);

        if (doubleArea <= GeometryAreaFloor)
        {
            continue;
        }

        OutdoorFaceGeometryData geometry;
        geometry.bModelIndex = OutdoorDecorationMeshModelBase + entityIndex;
        geometry.faceIndex = polygonIndex;
        geometry.modelName = "collision:" + decorationName;
        geometry.normal = {normal[0] / doubleArea, normal[1] / doubleArea, normal[2] / doubleArea};
        geometry.hasPlane = true;
        geometry.polygonType = outdoorDecorationPolygonType(geometry.normal);
        geometry.isWalkable = isOutdoorWalkablePolygonType(geometry.polygonType);
        // Not drawn and never picked: the decoration's model draws and picks; only its solid stays.
        geometry.attributes = faceAttributeBit(FaceAttribute::Invisible);
        geometry.minX = geometry.maxX = placed.front()[0];
        geometry.minY = geometry.maxY = placed.front()[1];
        geometry.minZ = geometry.maxZ = placed.front()[2];

        for (const std::array<float, 3> &corner : placed)
        {
            geometry.minX = std::min(geometry.minX, corner[0]);
            geometry.maxX = std::max(geometry.maxX, corner[0]);
            geometry.minY = std::min(geometry.minY, corner[1]);
            geometry.maxY = std::max(geometry.maxY, corner[1]);
            geometry.minZ = std::min(geometry.minZ, corner[2]);
            geometry.maxZ = std::max(geometry.maxZ, corner[2]);
            geometry.vertices.push_back({corner[0], corner[1], corner[2]});
        }

        faces.push_back(std::move(geometry));
    }
}

bool applyHiddenDecorationMeshFaces(
    std::vector<OutdoorFaceGeometryData> &faces,
    size_t first,
    const std::vector<bool> &hiddenEntities)
{
    constexpr uint32_t Untouchable = faceAttributeBit(FaceAttribute::Untouchable);
    bool changed = false;

    for (size_t index = first; index < faces.size(); ++index)
    {
        OutdoorFaceGeometryData &face = faces[index];

        if (!isOutdoorDecorationMeshModel(face.bModelIndex))
        {
            continue;
        }

        const size_t entity = outdoorDecorationMeshEntity(face.bModelIndex);
        const bool hidden = entity < hiddenEntities.size() && hiddenEntities[entity];
        const uint32_t attributes = hidden ? (face.attributes | Untouchable) : (face.attributes & ~Untouchable);

        if (attributes != face.attributes)
        {
            face.attributes = attributes;
            changed = true;
        }
    }

    return changed;
}
}
