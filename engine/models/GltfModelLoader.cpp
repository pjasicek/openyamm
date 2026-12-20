#include "engine/models/GltfModelLoader.h"
#include "engine/models/ModelAnimation.h"

#include "engine/AssetFileSystem.h"
#include "engine/render/CookedTexture.h"

#include <cgltf/cgltf.h>
#include <meshoptimizer/src/meshoptimizer.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <limits>
#include <memory>
#include <string_view>
#include <unordered_set>

namespace OpenYAMM::Engine
{
namespace
{
struct CgltfDeleter
{
    void operator()(cgltf_data *pData) const
    {
        cgltf_free(pData);
    }
};

struct AssetFileContext
{
    const AssetFileSystem *pAssetFileSystem = nullptr;
};

void *cgltfAllocate(const cgltf_memory_options *pMemoryOptions, size_t size)
{
    if (pMemoryOptions->alloc_func != nullptr)
    {
        return pMemoryOptions->alloc_func(pMemoryOptions->user_data, size);
    }
    return std::malloc(size);
}

void cgltfReleaseMemory(const cgltf_memory_options *pMemoryOptions, void *pData)
{
    if (pMemoryOptions->free_func != nullptr)
    {
        pMemoryOptions->free_func(pMemoryOptions->user_data, pData);
        return;
    }
    std::free(pData);
}

cgltf_result readAssetFile(
    const cgltf_memory_options *pMemoryOptions,
    const cgltf_file_options *pFileOptions,
    const char *pPath,
    cgltf_size *pSize,
    void **ppData
)
{
    const AssetFileContext *pContext = static_cast<const AssetFileContext *>(pFileOptions->user_data);
    if (pContext->pAssetFileSystem == nullptr)
    {
        return cgltf_result_file_not_found;
    }
    const std::optional<std::vector<uint8_t>> bytes = pContext->pAssetFileSystem->readBinaryFile(pPath);
    if (!bytes)
    {
        return cgltf_result_file_not_found;
    }
    if (pSize != nullptr && *pSize != 0 && bytes->size() < *pSize)
    {
        return cgltf_result_data_too_short;
    }

    void *pCopy = cgltfAllocate(pMemoryOptions, bytes->size());
    if (pCopy == nullptr && !bytes->empty())
    {
        return cgltf_result_out_of_memory;
    }
    if (!bytes->empty())
    {
        std::memcpy(pCopy, bytes->data(), bytes->size());
    }
    if (pSize != nullptr)
    {
        *pSize = bytes->size();
    }
    *ppData = pCopy;
    return cgltf_result_success;
}

void releaseAssetFile(
    const cgltf_memory_options *pMemoryOptions,
    const cgltf_file_options *,
    void *pData,
    cgltf_size
)
{
    cgltfReleaseMemory(pMemoryOptions, pData);
}

std::string cgltfResultName(cgltf_result result)
{
    switch (result)
    {
    case cgltf_result_success:
        return "success";
    case cgltf_result_data_too_short:
        return "data is truncated";
    case cgltf_result_unknown_format:
        return "unknown format";
    case cgltf_result_invalid_json:
        return "invalid JSON";
    case cgltf_result_invalid_gltf:
        return "invalid glTF";
    case cgltf_result_invalid_options:
        return "invalid loader options";
    case cgltf_result_file_not_found:
        return "referenced file was not found";
    case cgltf_result_io_error:
        return "I/O error";
    case cgltf_result_out_of_memory:
        return "out of memory";
    case cgltf_result_legacy_gltf:
        return "legacy glTF is unsupported";
    default:
        return "unknown cgltf error";
    }
}

bool isSafeRelativeUri(const char *pUri)
{
    if (pUri == nullptr || std::string_view(pUri).starts_with("data:"))
    {
        return true;
    }
    const std::string uri = pUri;
    if (uri.empty() || uri.find("://") != std::string::npos || uri[0] == '/' || uri[0] == '\\')
    {
        return false;
    }
    for (const std::filesystem::path &component : std::filesystem::path(uri))
    {
        if (component == "..")
        {
            return false;
        }
    }
    return true;
}

std::string joinedVirtualPath(const std::string &modelPath, const std::string &relativePath)
{
    const std::filesystem::path parent = std::filesystem::path(modelPath).parent_path();
    return (parent / relativePath).lexically_normal().generic_string();
}

bool hasPngSignature(const std::vector<uint8_t> &bytes)
{
    constexpr std::array<uint8_t, 8> Signature = {137, 80, 78, 71, 13, 10, 26, 10};
    return bytes.size() >= Signature.size() && std::equal(Signature.begin(), Signature.end(), bytes.begin());
}

// Limits a model file is held to before anything is allocated for it, about ten times the largest shipped model's
// (2026-12-20: 67,200 elements in one accessor, 1.48 million in all, 482 nodes 36 deep, 44 primitives, 15 variants).
constexpr size_t GltfMaxAccessorElements = size_t(1) << 20;
constexpr size_t GltfMaxTotalElements = size_t(1) << 23;
constexpr size_t GltfMaxNodes = 16384;
constexpr size_t GltfMaxHierarchyDepth = 256;
constexpr size_t GltfMaxPrimitives = 16384;
constexpr size_t GltfMaxVariants = 256;
// glTF's own limit on a buffer view's byteStride.
constexpr size_t GltfMaxByteStride = 252;

// `count` items of `itemBytes` from `offset` lie within `size` bytes (without overflow).
bool rangeFits(size_t offset, size_t itemBytes, size_t count, size_t size)
{
    return offset <= size && (count == 0 || (itemBytes != 0 && count <= (size - offset) / itemBytes));
}

// The bytes a data: URI's base64 text decodes to at most.
size_t base64DecodedBytes(const char *pUri)
{
    const char *pComma = std::strchr(pUri, ',');
    return pComma != nullptr ? std::strlen(pComma + 1) / 4 * 3 + 3 : 0;
}

// The counts, sizes and offsets of a parsed file, checked before its buffers are read or allocated and before
// cgltf_validate (whose own offset sums can overflow on hostile values): false with the reason for a file past the
// limits above or whose buffer views and accessors do not lie inside their buffers.
bool checkGltfLimits(const cgltf_data &data, std::string &error)
{
    size_t primitiveCount = 0;
    for (size_t meshIndex = 0; meshIndex < data.meshes_count; ++meshIndex)
    {
        primitiveCount += data.meshes[meshIndex].primitives_count;
    }
    if (data.nodes_count > GltfMaxNodes || primitiveCount > GltfMaxPrimitives || data.variants_count > GltfMaxVariants)
    {
        error = "model has more nodes, primitives or material variants than a model may have";
        return false;
    }
    for (size_t bufferIndex = 0; bufferIndex < data.buffers_count; ++bufferIndex)
    {
        const cgltf_buffer &buffer = data.buffers[bufferIndex];
        if (buffer.uri != nullptr && std::string_view(buffer.uri).starts_with("data:")
            && buffer.size > base64DecodedBytes(buffer.uri))
        {
            error = "model buffer " + std::to_string(bufferIndex) + " is longer than its data";
            return false;
        }
    }
    for (size_t viewIndex = 0; viewIndex < data.buffer_views_count; ++viewIndex)
    {
        const cgltf_buffer_view &view = data.buffer_views[viewIndex];
        if (view.buffer == nullptr || view.stride > GltfMaxByteStride
            || !rangeFits(view.offset, 1, view.size, view.buffer->size))
        {
            error = "model buffer view " + std::to_string(viewIndex) + " lies outside its buffer";
            return false;
        }
    }
    size_t totalElements = 0;
    for (size_t accessorIndex = 0; accessorIndex < data.accessors_count; ++accessorIndex)
    {
        const cgltf_accessor &accessor = data.accessors[accessorIndex];
        const size_t elementBytes = cgltf_calc_size(accessor.type, accessor.component_type);
        totalElements += accessor.count;
        if (accessor.count > GltfMaxAccessorElements || totalElements > GltfMaxTotalElements)
        {
            error = "model accessor " + std::to_string(accessorIndex) + " has more elements than a model may have";
            return false;
        }
        // The last element starts (count - 1) strides in.
        if (accessor.buffer_view != nullptr && accessor.count != 0
            && (accessor.stride > std::max(GltfMaxByteStride, elementBytes)
                || !rangeFits(accessor.offset, 1, (accessor.count - 1) * accessor.stride + elementBytes,
                    accessor.buffer_view->size)))
        {
            error = "model accessor " + std::to_string(accessorIndex) + " lies outside its buffer view";
            return false;
        }
        if (accessor.is_sparse)
        {
            const cgltf_accessor_sparse &sparse = accessor.sparse;
            if (sparse.count > accessor.count || sparse.indices_buffer_view == nullptr
                || sparse.values_buffer_view == nullptr
                || !rangeFits(sparse.indices_byte_offset, cgltf_component_size(sparse.indices_component_type),
                    sparse.count, sparse.indices_buffer_view->size)
                || !rangeFits(sparse.values_byte_offset, elementBytes, sparse.count, sparse.values_buffer_view->size))
            {
                error = "model accessor " + std::to_string(accessorIndex) + " has invalid sparse data";
                return false;
            }
        }
    }
    return true;
}

const cgltf_accessor *findAttribute(const cgltf_primitive &primitive, cgltf_attribute_type type, int index = 0)
{
    for (size_t attributeIndex = 0; attributeIndex < primitive.attributes_count; ++attributeIndex)
    {
        const cgltf_attribute &attribute = primitive.attributes[attributeIndex];
        if (attribute.type == type && attribute.index == index)
        {
            return attribute.data;
        }
    }
    return nullptr;
}

bool readAccessor(const cgltf_accessor &accessor, size_t index, size_t count, float *pValues)
{
    std::array<float, 16> values = {};
    if (count > values.size() || cgltf_accessor_read_float(&accessor, index, values.data(), count) == 0)
    {
        return false;
    }
    if (!std::all_of(values.begin(), values.begin() + count, [](float value) { return std::isfinite(value); }))
    {
        return false;
    }
    std::copy_n(values.data(), count, pValues);
    return true;
}

void expandBounds(ModelBounds &bounds, const std::array<float, 3> &point)
{
    if (!bounds.valid)
    {
        bounds.min = point;
        bounds.max = point;
        bounds.valid = true;
        return;
    }
    for (size_t axis = 0; axis < 3; ++axis)
    {
        bounds.min[axis] = std::min(bounds.min[axis], point[axis]);
        bounds.max[axis] = std::max(bounds.max[axis], point[axis]);
    }
}

std::array<float, 3> transformPoint(const ModelMatrix &matrix, const std::array<float, 3> &point)
{
    return {
        matrix[0] * point[0] + matrix[4] * point[1] + matrix[8] * point[2] + matrix[12],
        matrix[1] * point[0] + matrix[5] * point[1] + matrix[9] * point[2] + matrix[13],
        matrix[2] * point[0] + matrix[6] * point[1] + matrix[10] * point[2] + matrix[14],
    };
}

bool visitHierarchy(
    const ModelAsset &asset,
    uint32_t nodeIndex,
    size_t depth,
    std::vector<uint8_t> &states,
    std::vector<uint32_t> &order,
    std::string &error
)
{
    if (depth > GltfMaxHierarchyDepth)
    {
        error = "model node hierarchy is deeper than " + std::to_string(GltfMaxHierarchyDepth) + " levels";
        return false;
    }
    if (states[nodeIndex] == 1)
    {
        error = "model node hierarchy contains a cycle at node " + std::to_string(nodeIndex);
        return false;
    }
    if (states[nodeIndex] == 2)
    {
        return true;
    }

    states[nodeIndex] = 1;
    order.push_back(nodeIndex);
    for (uint32_t childIndex : asset.nodes[nodeIndex].childIndices)
    {
        if (!visitHierarchy(asset, childIndex, depth + 1, states, order, error))
        {
            return false;
        }
    }
    states[nodeIndex] = 2;
    return true;
}

bool buildHierarchy(ModelAsset &asset, std::string &error)
{
    std::vector<uint8_t> states(asset.nodes.size(), 0);
    for (uint32_t nodeIndex = 0; nodeIndex < asset.nodes.size(); ++nodeIndex)
    {
        if (asset.nodes[nodeIndex].parentIndex < 0 &&
            !visitHierarchy(asset, nodeIndex, 0, states, asset.hierarchyOrder, error))
        {
            return false;
        }
    }
    if (asset.hierarchyOrder.size() != asset.nodes.size())
    {
        error = "model node hierarchy has no root for one or more nodes";
        return false;
    }
    return true;
}

// A cooked model texture its own package leaves out (`<package>/models/textures/<file>.oytex`, package `engine` or
// `worlds/<id>`): the packager drops one that the engine or another world ships byte for byte (cooked names are a key
// of the source image and its sampling, so every copy is the same texture). The engine's copy, then each other
// mounted world's, the first found; its path becomes the image's, so the renderer's cache shares one texture. Only on
// a miss at model load.
std::unique_ptr<AssetReadStream> openSharedModelTexture(const AssetFileSystem &fileSystem, std::string &sourcePath)
{
    const std::string_view path = sourcePath;
    const size_t marker = path.find("/models/textures/");
    if (marker == std::string_view::npos || !path.ends_with(".oytex"))
    {
        return nullptr;
    }
    const std::string_view package = path.substr(0, marker);
    const std::string_view file = path.substr(marker + std::string_view("/models/textures/").size());
    const bool world = package.starts_with("worlds/") && package.find('/', 7) == std::string_view::npos;
    if ((package != "engine" && !world) || file.empty() || file.find('/') != std::string_view::npos)
    {
        return nullptr;
    }
    std::vector<std::string> candidates;
    if (package != "engine")
    {
        candidates.push_back("engine/models/textures/" + std::string(file));
    }
    for (const std::string &worldId : fileSystem.enumerate("worlds"))
    {
        const std::string candidatePackage = "worlds/" + worldId;
        if (candidatePackage != package)
        {
            candidates.push_back(candidatePackage + "/models/textures/" + std::string(file));
        }
    }
    for (const std::string &candidate : candidates)
    {
        std::unique_ptr<AssetReadStream> pStream = fileSystem.openReadStream(candidate);
        if (pStream != nullptr && pStream->isOpen())
        {
            sourcePath = candidate;
            return pStream;
        }
    }
    return nullptr;
}

bool loadImages(
    const AssetFileSystem *pAssetFileSystem,
    const std::string &virtualPath,
    const cgltf_data &data,
    ModelAsset &asset,
    std::string &error
)
{
    asset.images.reserve(data.images_count);
    for (size_t imageIndex = 0; imageIndex < data.images_count; ++imageIndex)
    {
        const cgltf_image &source = data.images[imageIndex];
        ModelImage image;
        image.name = source.name != nullptr ? source.name : "";
        if (source.buffer_view != nullptr)
        {
            if (source.mime_type == nullptr || std::string_view(source.mime_type) != "image/png")
            {
                error = "embedded model image " + std::to_string(imageIndex) + " is not PNG";
                return false;
            }
            const uint8_t *pBytes = cgltf_buffer_view_data(source.buffer_view);
            if (pBytes == nullptr)
            {
                error = "embedded model image " + std::to_string(imageIndex) + " has no buffer data";
                return false;
            }
            image.bytes.assign(pBytes, pBytes + source.buffer_view->size);
            image.sourcePath = virtualPath + "#image" + std::to_string(imageIndex);
        }
        else if (source.uri != nullptr)
        {
            if (!isSafeRelativeUri(source.uri) || std::string_view(source.uri).starts_with("data:"))
            {
                error = "model image URI must be a package-relative PNG or .oytex path: " + std::string(source.uri);
                return false;
            }
            if (pAssetFileSystem == nullptr)
            {
                error = "a standalone model must embed its images: " + std::string(source.uri);
                return false;
            }
            image.sourcePath = joinedVirtualPath(virtualPath, source.uri);
            std::unique_ptr<AssetReadStream> pStream = pAssetFileSystem->openReadStream(image.sourcePath);
            if (pStream == nullptr || !pStream->isOpen())
            {
                std::string sharedPath = image.sourcePath;
                pStream = openSharedModelTexture(*pAssetFileSystem, sharedPath);
                if (pStream == nullptr)
                {
                    error = "model image was not found: " + image.sourcePath;
                    return false;
                }
                image.sourcePath = sharedPath;
            }
            // Only the signature is read here; the renderer reads the rest when it uploads the texture.
            std::vector<uint8_t> signature(8);
            signature.resize(size_t(std::max<int64_t>(pStream->read(signature.data(), signature.size()), 0)));
            image.cooked = hasCookedTextureSignature(signature);
            if (!image.cooked && !hasPngSignature(signature))
            {
                error = "model image is neither a PNG nor a cooked texture: " + image.sourcePath;
                return false;
            }
            image.pFileSystem = pAssetFileSystem;
        }
        else
        {
            error = "model image " + std::to_string(imageIndex) + " has neither URI nor buffer view";
            return false;
        }
        if (image.pFileSystem == nullptr && !hasPngSignature(image.bytes))
        {
            error = "model image is neither a PNG nor a cooked texture: " + image.sourcePath;
            return false;
        }
        asset.images.push_back(std::move(image));
    }
    return true;
}

bool rejectUnsupportedFeatures(const cgltf_data &data, std::string &error)
{
    for (size_t animationIndex = 0; animationIndex < data.animations_count; ++animationIndex)
    {
        const cgltf_animation &animation = data.animations[animationIndex];
        for (size_t samplerIndex = 0; samplerIndex < animation.samplers_count; ++samplerIndex)
        {
            if (animation.samplers[samplerIndex].interpolation == cgltf_interpolation_type_cubic_spline)
            {
                const std::string name = animation.name != nullptr ? animation.name : std::to_string(animationIndex);
                error = "animation " + name + " uses unsupported CUBICSPLINE interpolation";
                return false;
            }
        }
    }
    return true;
}

bool loadMaterialTexture(const cgltf_data &data, const cgltf_texture_view &view,
    int &imageIndex, ModelSampler &sampler, std::string &error)
{
    if (view.texture == nullptr)
    {
        return true;
    }
    if (view.texcoord != 0 || view.has_transform || view.texture->image == nullptr)
    {
        error = "material texture requires UV0, an image, and no texture transform";
        return false;
    }
    imageIndex = int(cgltf_image_index(&data, view.texture->image));
    if (view.texture->sampler != nullptr)
    {
        const cgltf_sampler &source = *view.texture->sampler;
        sampler = {source.min_filter, source.mag_filter, source.wrap_s, source.wrap_t};
    }
    const auto validWrap = [](int value) { return value == 10497 || value == 33071 || value == 33648; };
    if (!validWrap(sampler.wrapS) || !validWrap(sampler.wrapT)
        || (sampler.magFilter != 0 && sampler.magFilter != 9728 && sampler.magFilter != 9729)
        || (sampler.minFilter != 0 && sampler.minFilter != 9728 && sampler.minFilter != 9729
            && (sampler.minFilter < 9984 || sampler.minFilter > 9987)))
    {
        error = "material texture has an invalid sampler";
        return false;
    }
    return true;
}

bool loadColorRegions(const cgltf_data &data, const YAML::Node &extras, ModelMaterial &material, std::string &error)
{
    const YAML::Node mask = extras["openyamm_region_mask"];
    const YAML::Node ramps = extras["openyamm_region_ramps"];
    if (!mask && !ramps)
    {
        return true;
    }
    if (!mask || !ramps || !ramps.IsSequence() || ramps.size() == 0 || ramps.size() > ModelMaxColorRegions)
    {
        error = "colour regions need a region mask and one to four ramps";
        return false;
    }
    const int textureIndex = mask["index"] ? mask["index"].as<int>() : -1;
    if (textureIndex < 0 || size_t(textureIndex) >= data.textures_count)
    {
        error = "region mask names no texture";
        return false;
    }
    cgltf_texture_view view = {};
    view.texture = &data.textures[textureIndex];
    if (!loadMaterialTexture(data, view, material.regionMaskImageIndex, material.regionMaskSampler, error))
    {
        return false;
    }
    const auto unitValue = [](float value) { return std::isfinite(value) && value >= 0.0f && value <= 1.0f; };
    for (const YAML::Node &node : ramps)
    {
        const std::vector<float> range = node["range"].as<std::vector<float>>();
        const std::vector<std::vector<float>> colors = node["colors"].as<std::vector<std::vector<float>>>();
        if (range.size() != 2 || !unitValue(range[0]) || !unitValue(range[1]) || range[0] >= range[1]
            || colors.size() != ModelColorRampStops)
        {
            error = "colour ramp needs a luminance range lo < hi in 0..1 and 16 colours";
            return false;
        }
        ModelColorRamp ramp;
        ramp.luminanceRange = {range[0], range[1]};
        for (size_t stop = 0; stop < ModelColorRampStops; ++stop)
        {
            if (colors[stop].size() != 3 || !std::all_of(colors[stop].begin(), colors[stop].end(), unitValue))
            {
                error = "colour ramp colours must be linear RGB in 0..1";
                return false;
            }
            std::copy_n(colors[stop].begin(), 3, ramp.colors[stop].begin());
        }
        material.regionRamps.push_back(ramp);
    }
    return true;
}

bool loadMaterials(const cgltf_data &data, ModelAsset &asset, std::vector<bool> &authoredEdgeDarkening,
    std::string &error)
{
    authoredEdgeDarkening.assign(data.materials_count, false);
    for (size_t index = 0; index < data.variants_count; ++index)
    {
        const char *pName = data.variants[index].name;
        if (pName == nullptr || *pName == '\0' || asset.findMaterialVariant(pName))
        {
            error = "material variants require nonempty unique names";
            return false;
        }
        asset.materialVariants.emplace_back(pName);
    }
    asset.materials.reserve(data.materials_count);
    for (size_t materialIndex = 0; materialIndex < data.materials_count; ++materialIndex)
    {
        const cgltf_material &source = data.materials[materialIndex];
        if (source.has_pbr_specular_glossiness || source.has_clearcoat || source.has_transmission ||
            source.has_volume ||
            source.has_ior || source.has_specular || source.has_sheen || source.has_iridescence ||
            source.has_diffuse_transmission || source.has_anisotropy || source.has_dispersion)
        {
            error = "material " + std::to_string(materialIndex) + " uses an unsupported material extension";
            return false;
        }

        ModelMaterial material;
        material.name = source.name != nullptr ? source.name : "";
        material.doubleSided = source.double_sided != 0;
        material.unlit = source.unlit != 0;
        std::copy_n(source.emissive_factor, 3, material.emissive.begin());
        if (!loadMaterialTexture(data, source.normal_texture, material.normalImageIndex,
                material.normalSampler, error))
        {
            return false;
        }
        if (!loadMaterialTexture(data, source.emissive_texture, material.emissiveImageIndex,
                material.emissiveSampler, error))
        {
            error = "material " + std::to_string(materialIndex) + " emissive texture: " + error;
            return false;
        }
        material.bloom = material.emissiveImageIndex >= 0;
        material.normalScale = source.normal_texture.scale;
        cgltf_size materialExtrasSize = 0;
        cgltf_copy_extras_json(&data, &source.extras, nullptr, &materialExtrasSize);
        if (materialExtrasSize > 1)
        {
            std::string json(materialExtrasSize, '\0');
            if (cgltf_copy_extras_json(&data, &source.extras, json.data(), &materialExtrasSize) != cgltf_result_success)
            {
                error = "cannot read material " + std::to_string(materialIndex) + " extras";
                return false;
            }
            try
            {
                const YAML::Node extras = YAML::Load(json.c_str());
                if (!loadColorRegions(data, extras, material, error))
                {
                    error = "material " + std::to_string(materialIndex) + " " + error;
                    return false;
                }
                if (const YAML::Node detail = extras["openyamm_surface_detail"])
                {
                    const int textureIndex = detail["index"].as<int>(-1);
                    material.detailTileWorldUnits = detail["tile_world_units"].as<float>(0.0f);
                    material.detailStrength = detail["strength"] ? detail["strength"].as<float>(-1.0f) : 1.0f;
                    if (textureIndex < 0 || size_t(textureIndex) >= data.textures_count
                        || !std::isfinite(material.detailTileWorldUnits) || material.detailTileWorldUnits <= 0.0f
                        || !(material.detailStrength >= 0.0f && material.detailStrength <= 1.0f)
                        || source.alpha_mode != cgltf_alpha_mode_opaque || source.unlit)
                    {
                        error = "surface detail needs a lit opaque material, a texture index, positive tile_world_units and strength in 0..1";
                        return false;
                    }
                    cgltf_texture_view view = {};
                    view.texture = &data.textures[textureIndex];
                    if (!loadMaterialTexture(data, view, material.detailImageIndex, material.detailSampler, error))
                    {
                        return false;
                    }
                    if (material.detailSampler.wrapS != 10497 || material.detailSampler.wrapT != 10497
                        || material.detailSampler.minFilter == 9728 || material.detailSampler.minFilter == 9729)
                    {
                        error = "surface detail needs a repeating mipmapped sampler";
                        return false;
                    }
                }
                if (const YAML::Node burnMap = extras["openyamm_burn_map"])
                {
                    const int textureIndex = burnMap["index"] ? burnMap["index"].as<int>() : -1;
                    if (textureIndex < 0 || size_t(textureIndex) >= data.textures_count)
                    {
                        error = "material " + std::to_string(materialIndex) + " burn map names no texture";
                        return false;
                    }
                    cgltf_texture_view view = {};
                    view.texture = &data.textures[textureIndex];
                    if (!loadMaterialTexture(data, view, material.burnMapImageIndex, material.burnMapSampler, error))
                    {
                        error = "material " + std::to_string(materialIndex) + " burn map: " + error;
                        return false;
                    }
                }
                if (extras["openyamm_wind"])
                {
                    material.wind = extras["openyamm_wind"].as<float>();
                    if (!std::isfinite(material.wind) || material.wind < 0.0f || material.wind > 4.0f)
                    {
                        error = "material " + std::to_string(materialIndex) + " wind must be 0..4 metres";
                        return false;
                    }
                }
                if (extras["openyamm_billboard"])
                {
                    const std::string mode = extras["openyamm_billboard"].as<std::string>();
                    if (mode == "card")
                    {
                        material.billboard = true;
                        material.billboardCard = true;
                    }
                    else
                    {
                        material.billboard = extras["openyamm_billboard"].as<bool>();
                    }
                }
                if (extras["openyamm_additive"])
                {
                    material.additive = extras["openyamm_additive"].as<bool>();
                }
                if (extras["openyamm_bloom"])
                {
                    material.bloom = extras["openyamm_bloom"].as<bool>();
                }
                if (extras["openyamm_uv_scroll"])
                {
                    const std::vector<float> scroll = extras["openyamm_uv_scroll"].as<std::vector<float>>();
                    if (scroll.size() != 2 || !std::isfinite(scroll[0]) || !std::isfinite(scroll[1]))
                    {
                        error = "material " + std::to_string(materialIndex) + " uv_scroll needs two finite values";
                        return false;
                    }
                    std::copy_n(scroll.begin(), 2, material.uvScroll.begin());
                }
                if (extras["openyamm_flipbook"])
                {
                    const std::vector<float> flipbook = extras["openyamm_flipbook"].as<std::vector<float>>();
                    if (flipbook.size() != 3 || !(flipbook[0] >= 1.0f && flipbook[0] <= 64.0f)
                        || !(flipbook[1] >= 1.0f && flipbook[1] <= 64.0f) || !(flipbook[2] > 0.0f && flipbook[2] <= 120.0f)
                        || flipbook[0] != std::floor(flipbook[0]) || flipbook[1] != std::floor(flipbook[1]))
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " flipbook needs integer columns and rows (1..64) and frames per second (0..120]";
                        return false;
                    }
                    std::copy_n(flipbook.begin(), 3, material.flipbook.begin());
                }
                if (extras["openyamm_flutter"])
                {
                    material.flutter = extras["openyamm_flutter"].as<float>();
                    if (!std::isfinite(material.flutter) || material.flutter < 0.0f || material.flutter > 4.0f)
                    {
                        error = "material " + std::to_string(materialIndex) + " flutter must be 0..4 model units";
                        return false;
                    }
                }
                if (extras["openyamm_pulse"])
                {
                    const std::vector<float> pulse = extras["openyamm_pulse"].as<std::vector<float>>();
                    if (pulse.size() != 2 || !(pulse[0] > 0.0f && pulse[0] <= 1.0f)
                        || !(pulse[1] >= 0.1f && pulse[1] <= 60.0f))
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " pulse needs an amplitude (0..1] and a period of 0.1..60 seconds";
                        return false;
                    }
                    std::copy_n(pulse.begin(), 2, material.pulse.begin());
                }
                if (extras["openyamm_flicker"])
                {
                    const std::vector<float> flicker = extras["openyamm_flicker"].as<std::vector<float>>();
                    if (extras["openyamm_pulse"] || flicker.size() != 2 || !(flicker[0] > 0.0f && flicker[0] <= 1.0f)
                        || !(flicker[1] >= 0.5f && flicker[1] <= 30.0f))
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " flicker needs an amplitude (0..1] and 0.5..30 changes per second, and no pulse";
                        return false;
                    }
                    material.pulse = {flicker[0], -1.0f / flicker[1]};
                }
                if (extras["openyamm_specular"])
                {
                    material.specular = extras["openyamm_specular"].as<float>();
                    if (!std::isfinite(material.specular) || material.specular < 0.0f || material.specular > 1.0f)
                    {
                        error = "material " + std::to_string(materialIndex) + " specular must be 0..1";
                        return false;
                    }
                }
                if (extras["openyamm_edge_darkening"])
                {
                    material.edgeDarkening = extras["openyamm_edge_darkening"].as<float>();
                    if (!std::isfinite(material.edgeDarkening) || material.edgeDarkening < 0.0f
                        || material.edgeDarkening > 1.0f)
                    {
                        error = "material " + std::to_string(materialIndex) + " edge darkening must be 0..1";
                        return false;
                    }
                    authoredEdgeDarkening[materialIndex] = true;
                }
                if (extras["openyamm_specular_mask"])
                {
                    material.specularMask = extras["openyamm_specular_mask"].as<bool>();
                    if (material.specularMask
                        && source.pbr_metallic_roughness.metallic_roughness_texture.texture == nullptr)
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " specular mask needs a metallic-roughness texture";
                        return false;
                    }
                }
                if (extras["openyamm_specular_occlusion"])
                {
                    const std::string occlusion = extras["openyamm_specular_occlusion"].as<std::string>();
                    if (occlusion == "orm" && !material.specularMask
                        && source.pbr_metallic_roughness.metallic_roughness_texture.texture != nullptr)
                    {
                        material.specularOcclusion = ModelMaterial::SpecularOcclusion::Orm;
                    }
                    else if (occlusion == "color0")
                    {
                        material.specularOcclusion = ModelMaterial::SpecularOcclusion::Color0;
                    }
                    else
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " specular occlusion must be orm (with a metallic-roughness texture and no specular"
                              " mask) or color0";
                        return false;
                    }
                    material.specularOcclusionReference =
                        extras["openyamm_specular_occlusion_reference"].as<float>(1.0f);
                    if (!std::isfinite(material.specularOcclusionReference)
                        || material.specularOcclusionReference <= 0.0f)
                    {
                        error = "material " + std::to_string(materialIndex)
                            + " specular occlusion reference must be positive";
                        return false;
                    }
                }
                if (extras["openyamm_translucency"])
                {
                    material.translucency = extras["openyamm_translucency"].as<float>();
                    if (!std::isfinite(material.translucency) || material.translucency < 0.0f
                        || material.translucency > 1.0f)
                    {
                        error = "material " + std::to_string(materialIndex) + " translucency must be 0..1";
                        return false;
                    }
                }
            }
            catch (const YAML::Exception &exception)
            {
                error = "material " + std::to_string(materialIndex) + " extras: " + exception.what();
                return false;
            }
        }
        material.alphaCutoff = source.alpha_cutoff;
        switch (source.alpha_mode)
        {
        case cgltf_alpha_mode_opaque:
            material.alphaMode = ModelAlphaMode::Opaque;
            break;
        case cgltf_alpha_mode_mask:
            material.alphaMode = ModelAlphaMode::Mask;
            break;
        case cgltf_alpha_mode_blend:
            material.alphaMode = ModelAlphaMode::Blend;
            break;
        default:
            error = "material " + std::to_string(materialIndex) + " has an invalid alpha mode";
            return false;
        }

        if (source.has_pbr_metallic_roughness)
        {
            std::copy_n(source.pbr_metallic_roughness.base_color_factor, 4, material.baseColor.begin());
            material.metallic = source.pbr_metallic_roughness.metallic_factor;
            material.roughness = source.pbr_metallic_roughness.roughness_factor;
            if (!loadMaterialTexture(data, source.pbr_metallic_roughness.base_color_texture,
                    material.imageIndex, material.baseSampler, error)
                || !loadMaterialTexture(data, source.pbr_metallic_roughness.metallic_roughness_texture,
                    material.metallicRoughnessImageIndex, material.metallicRoughnessSampler, error))
            {
                return false;
            }
        }
        const auto unitValue = [](float value) { return std::isfinite(value) && value >= 0 && value <= 1; };
        if (!std::all_of(material.baseColor.begin(), material.baseColor.end(), unitValue)
            || !unitValue(material.metallic) || !unitValue(material.roughness)
            || !std::isfinite(material.alphaCutoff) || material.alphaCutoff < 0.0f
            || !std::isfinite(material.normalScale) || material.normalScale < 0
            || !std::all_of(material.emissive.begin(), material.emissive.end(), unitValue))
        {
            error = "material " + std::to_string(materialIndex) + " has invalid colour or surface factors";
            return false;
        }
        if (source.has_emissive_strength)
        {
            // KHR_materials_emissive_strength: brighter than the 0..1 factor allows (a stronger bloom).
            const float strength = source.emissive_strength.emissive_strength;
            if (!std::isfinite(strength) || strength < 0.0f || strength > 16.0f)
            {
                error = "material " + std::to_string(materialIndex) + " emissive strength must be 0..16";
                return false;
            }
            for (float &channel : material.emissive)
            {
                channel *= strength;
            }
        }
        asset.materials.push_back(std::move(material));
    }
    return true;
}

// The model cook (tools/cook_models.py) records its geometry passes in asset.extras.openyamm_cooked.geometry.
bool cookedForVertexCache(const cgltf_data &data)
{
    cgltf_size size = 0;
    cgltf_copy_extras_json(&data, &data.asset.extras, nullptr, &size);
    if (size <= 1)
    {
        return false;
    }
    std::string json(size, '\0');
    if (cgltf_copy_extras_json(&data, &data.asset.extras, json.data(), &size) != cgltf_result_success)
    {
        return false;
    }
    try
    {
        const YAML::Node geometry = YAML::Load(json.c_str())["openyamm_cooked"]["geometry"];
        return geometry && geometry["vertex_cache"] && geometry["vertex_cache"].as<bool>();
    }
    catch (const YAML::Exception &)
    {
        return false;
    }
}

bool loadMeshes(const cgltf_data &data, ModelAsset &asset, std::string &error)
{
    asset.meshes.reserve(data.meshes_count);
    const bool vertexCacheOrdered = cookedForVertexCache(data);
    for (size_t meshIndex = 0; meshIndex < data.meshes_count; ++meshIndex)
    {
        const cgltf_mesh &sourceMesh = data.meshes[meshIndex];
        ModelMesh mesh;
        mesh.name = sourceMesh.name != nullptr ? sourceMesh.name : "";
        cgltf_size extrasSize = 0;
        cgltf_copy_extras_json(&data, &sourceMesh.extras, nullptr, &extrasSize);
        if (extrasSize > 1)
        {
            try
            {
                std::string json(extrasSize, '\0');
                if (cgltf_copy_extras_json(&data, &sourceMesh.extras, json.data(), &extrasSize)
                    != cgltf_result_success)
                {
                    error = "cannot read model mesh LOD metadata";
                    return false;
                }
                const YAML::Node extras = YAML::Load(json.c_str());
                for (const char *pKey : {"openyamm_lods", "openyamm_shadow_lods"})
                {
                    if (!extras[pKey])
                    {
                        continue;
                    }
                    std::vector<uint32_t> &indices = std::string_view(pKey) == "openyamm_lods"
                        ? mesh.lodMeshes : mesh.shadowMeshes;
                    indices = extras[pKey].as<std::vector<uint32_t>>();
                    const size_t maximum = std::string_view(pKey) == "openyamm_lods" ? 3 : 4;
                    if (indices.empty() || indices.size() > maximum)
                    {
                        error = "model mesh LOD chain must contain at most four levels";
                        return false;
                    }
                    std::unordered_set<uint32_t> unique;
                    for (uint32_t index : indices)
                    {
                        if (index >= data.meshes_count || index == meshIndex || !unique.insert(index).second)
                        {
                            error = "model mesh LOD reference is invalid or duplicated";
                            return false;
                        }
                    }
                }
            }
            catch (const YAML::Exception &exception)
            {
                error = std::string("invalid model mesh LOD metadata: ") + exception.what();
                return false;
            }
        }
        const size_t targetCount = sourceMesh.primitives_count != 0 ? sourceMesh.primitives[0].targets_count : 0;
        mesh.weights.resize(targetCount, 0.0f);
        if (sourceMesh.weights_count != 0)
        {
            if (sourceMesh.weights_count != targetCount)
            {
                error = "mesh morph weight count differs from its target count";
                return false;
            }
            std::copy_n(sourceMesh.weights, targetCount, mesh.weights.begin());
        }
        mesh.primitives.reserve(sourceMesh.primitives_count);
        for (size_t primitiveIndex = 0; primitiveIndex < sourceMesh.primitives_count; ++primitiveIndex)
        {
            const cgltf_primitive &source = sourceMesh.primitives[primitiveIndex];
            if (source.type != cgltf_primitive_type_triangles)
            {
                error = "mesh " + std::to_string(meshIndex) + " primitive " + std::to_string(primitiveIndex) +
                    " is not a triangle list";
                return false;
            }
            if (source.targets_count != targetCount)
            {
                error = "mesh primitives have inconsistent morph target counts";
                return false;
            }

            const cgltf_accessor *pPosition = findAttribute(source, cgltf_attribute_type_position);
            const cgltf_accessor *pNormal = findAttribute(source, cgltf_attribute_type_normal);
            const cgltf_accessor *pTexCoord = findAttribute(source, cgltf_attribute_type_texcoord);
            if (pPosition == nullptr || pPosition->type != cgltf_type_vec3)
            {
                error = "mesh " + std::to_string(meshIndex) + " primitive " + std::to_string(primitiveIndex) +
                    " has no VEC3 POSITION attribute";
                return false;
            }
            if (pNormal != nullptr && (pNormal->type != cgltf_type_vec3 || pNormal->count != pPosition->count))
            {
                error = "mesh " + std::to_string(meshIndex) + " has an invalid NORMAL attribute";
                return false;
            }
            if (pTexCoord != nullptr && (pTexCoord->type != cgltf_type_vec2 || pTexCoord->count != pPosition->count))
            {
                error = "mesh " + std::to_string(meshIndex) + " has an invalid TEXCOORD_0 attribute";
                return false;
            }

            ModelPrimitive primitive;
            primitive.materialIndices.assign(data.variants_count + 1, source.material != nullptr
                ? int(cgltf_material_index(&data, source.material)) : -1);
            std::vector<bool> mapped(data.variants_count, false);
            for (size_t mappingIndex = 0; mappingIndex < source.mappings_count; ++mappingIndex)
            {
                const cgltf_material_mapping &mapping = source.mappings[mappingIndex];
                if (mapping.variant >= mapped.size() || mapped[mapping.variant] || mapping.material == nullptr)
                {
                    error = "material variant mapping is invalid or duplicated";
                    return false;
                }
                mapped[mapping.variant] = true;
                primitive.materialIndices[mapping.variant + 1] = int(cgltf_material_index(&data, mapping.material));
            }
            primitive.vertices.resize(pPosition->count);
            for (size_t vertexIndex = 0; vertexIndex < pPosition->count; ++vertexIndex)
            {
                ModelVertex &vertex = primitive.vertices[vertexIndex];
                if (!readAccessor(*pPosition, vertexIndex, 3, vertex.position.data()) ||
                    (pNormal != nullptr && !readAccessor(*pNormal, vertexIndex, 3, vertex.normal.data())) ||
                    (pTexCoord != nullptr && !readAccessor(*pTexCoord, vertexIndex, 2, vertex.texCoord.data())))
                {
                    error = "mesh " + std::to_string(meshIndex) + " contains unreadable vertex data";
                    return false;
                }
            }
            for (size_t attributeIndex = 0; attributeIndex < source.attributes_count; ++attributeIndex)
            {
                const cgltf_attribute &attribute = source.attributes[attributeIndex];
                if (attribute.type != cgltf_attribute_type_custom || attribute.name == nullptr
                    || std::string_view(attribute.name) != "_BURN_ORDER")
                {
                    continue;
                }
                if (attribute.data == nullptr || attribute.data->type != cgltf_type_scalar
                    || attribute.data->count != pPosition->count)
                {
                    error = "mesh " + std::to_string(meshIndex) + " has an invalid _BURN_ORDER attribute";
                    return false;
                }
                primitive.burnOrder.resize(pPosition->count);
                for (size_t vertexIndex = 0; vertexIndex < pPosition->count; ++vertexIndex)
                {
                    if (!readAccessor(*attribute.data, vertexIndex, 1, &primitive.burnOrder[vertexIndex]))
                    {
                        error = "mesh " + std::to_string(meshIndex) + " contains an unreadable burn order";
                        return false;
                    }
                }
            }
            if (const cgltf_accessor *pColor = findAttribute(source, cgltf_attribute_type_color))
            {
                if ((pColor->type != cgltf_type_vec3 && pColor->type != cgltf_type_vec4)
                    || pColor->count != pPosition->count)
                {
                    error = "mesh " + std::to_string(meshIndex) + " has an invalid COLOR_0 attribute";
                    return false;
                }
                const size_t components = pColor->type == cgltf_type_vec4 ? 4 : 3;
                primitive.colors.resize(pPosition->count);
                for (size_t vertexIndex = 0; vertexIndex < pPosition->count; ++vertexIndex)
                {
                    float color[4] = {1.0f, 1.0f, 1.0f, 1.0f};
                    if (!readAccessor(*pColor, vertexIndex, components, color))
                    {
                        error = "mesh " + std::to_string(meshIndex) + " contains unreadable vertex colours";
                        return false;
                    }
                    for (size_t channel = 0; channel < 4; ++channel)
                    {
                        primitive.colors[vertexIndex][channel] =
                            uint8_t(std::lround(std::clamp(color[channel], 0.0f, 1.0f) * 255.0f));
                    }
                }
            }

            for (size_t attributeIndex = 0; attributeIndex < source.attributes_count; ++attributeIndex)
            {
                const cgltf_attribute &attribute = source.attributes[attributeIndex];
                if ((attribute.type == cgltf_attribute_type_joints || attribute.type == cgltf_attribute_type_weights)
                    && (attribute.index < 0 || attribute.index > 1))
                {
                    error = "model supports at most eight joint influences per vertex";
                    return false;
                }
            }
            for (int set = 0; set < 2; ++set)
            {
                const cgltf_accessor *pJoints = findAttribute(source, cgltf_attribute_type_joints, set);
                const cgltf_accessor *pWeights = findAttribute(source, cgltf_attribute_type_weights, set);
                if (pJoints == nullptr && pWeights == nullptr)
                {
                    continue;
                }
                if (pJoints == nullptr || pWeights == nullptr || pJoints->type != cgltf_type_vec4
                    || pWeights->type != cgltf_type_vec4 || pJoints->count != pPosition->count
                    || pWeights->count != pPosition->count || (set == 1 && primitive.influences.empty()))
                {
                    error = "invalid paired JOINTS/WEIGHTS accessors";
                    return false;
                }
                primitive.influences.resize(pPosition->count);
                for (size_t vertexIndex = 0; vertexIndex < pPosition->count; ++vertexIndex)
                {
                    std::array<float, 4> joints = {}, weights = {};
                    if (!readAccessor(*pJoints, vertexIndex, 4, joints.data())
                        || !readAccessor(*pWeights, vertexIndex, 4, weights.data()))
                    {
                        error = "unreadable joint influence data";
                        return false;
                    }
                    for (size_t influence = 0; influence < 4; ++influence)
                    {
                        if (joints[influence] < 0 || joints[influence] > 65535
                            || std::floor(joints[influence]) != joints[influence] || weights[influence] < 0)
                        {
                            error = "invalid joint index or weight";
                            return false;
                        }
                        primitive.influences[vertexIndex].joints[set * 4 + influence] = uint16_t(joints[influence]);
                        primitive.influences[vertexIndex].weights[set * 4 + influence] = weights[influence];
                    }
                }
            }
            for (ModelVertexInfluences &influences : primitive.influences)
            {
                float sum = 0.0f;
                for (float weight : influences.weights)
                {
                    sum += weight;
                }
                if (std::abs(sum - 1.0f) > 0.001f)
                {
                    error = "joint weights must sum to one";
                    return false;
                }
                for (float &weight : influences.weights)
                {
                    weight /= sum;
                }
            }
            for (size_t targetIndex = 0; targetIndex < source.targets_count; ++targetIndex)
            {
                ModelMorphTarget target;
                const cgltf_morph_target &sourceTarget = source.targets[targetIndex];
                for (size_t attributeIndex = 0; attributeIndex < sourceTarget.attributes_count; ++attributeIndex)
                {
                    const cgltf_attribute &attribute = sourceTarget.attributes[attributeIndex];
                    if (attribute.type != cgltf_attribute_type_position
                        && attribute.type != cgltf_attribute_type_normal)
                    {
                        error = "unsupported morph target attribute";
                        return false;
                    }
                    if (attribute.data == nullptr || attribute.data->type != cgltf_type_vec3
                        || attribute.data->count != pPosition->count)
                    {
                        error = "invalid morph target accessor";
                        return false;
                    }
                    std::vector<std::array<float, 3>> &values = attribute.type == cgltf_attribute_type_position
                        ? target.positions : target.normals;
                    values.resize(pPosition->count);
                    for (size_t vertexIndex = 0; vertexIndex < pPosition->count; ++vertexIndex)
                    {
                        if (!readAccessor(*attribute.data, vertexIndex, 3, values[vertexIndex].data()))
                        {
                            error = "unreadable morph target data";
                            return false;
                        }
                    }
                }
                primitive.morphTargets.push_back(std::move(target));
            }
            const size_t indexCount = source.indices != nullptr ? source.indices->count : pPosition->count;
            if (indexCount % 3 != 0)
            {
                error = "mesh " + std::to_string(meshIndex) + " triangle index count is not divisible by three";
                return false;
            }
            primitive.indices.reserve(indexCount);
            for (size_t index = 0; index < indexCount; ++index)
            {
                const size_t vertexIndex = source.indices != nullptr
                    ? cgltf_accessor_read_index(source.indices, index) : index;
                if (vertexIndex >= primitive.vertices.size() || vertexIndex > std::numeric_limits<uint32_t>::max())
                {
                    error = "mesh " + std::to_string(meshIndex) + " contains an out-of-range index";
                    return false;
                }
                primitive.indices.push_back(static_cast<uint32_t>(vertexIndex));
            }
            // Triangle order for the GPU's post-transform vertex cache. Exported meshes reuse a transformed vertex
            // poorly (about 1.46 vertex shader runs per vertex over all models; a creature crowd's largest GPU cost
            // after the depth prepass); this brings it to about 1.03. The FIFO variant is three times faster than the
            // full optimizer for 0.01 more (every model in the game: about 70 ms). Blended materials keep their
            // authored order, which is also their draw order. Cooked models were ordered by the cook already.
            if (!vertexCacheOrdered
                && (source.material == nullptr || source.material->alpha_mode != cgltf_alpha_mode_blend))
            {
                meshopt_optimizeVertexCacheFifo(primitive.indices.data(), primitive.indices.data(),
                    primitive.indices.size(), primitive.vertices.size(), 16);
            }
            mesh.primitives.push_back(std::move(primitive));
        }
        asset.meshes.push_back(std::move(mesh));
    }
    return true;
}

// A "card" material turns each primitive about its own centre (ModelMaterial::billboardCard). Exporters often put
// all of a model's flame cards in one primitive (MM9's chandeliers: eight cards for four candles), which would turn
// them all about the model's centre; each connected group of triangles (vertices joined by index or by position)
// becomes a primitive of its own, in the authored triangle order. Static primitives only.
void splitCardPrimitives(ModelAsset &asset)
{
    for (ModelMesh &mesh : asset.meshes)
    {
        std::vector<ModelPrimitive> primitives;
        for (ModelPrimitive &primitive : mesh.primitives)
        {
            const int material = primitive.materialIndices.empty() ? -1 : primitive.materialIndices.front();
            const bool card = material >= 0 && size_t(material) < asset.materials.size()
                && asset.materials[size_t(material)].billboardCard;
            if (!card || !primitive.influences.empty() || !primitive.morphTargets.empty()
                || primitive.indices.size() < 6)
            {
                primitives.push_back(std::move(primitive));
                continue;
            }
            const size_t vertexCount = primitive.vertices.size();
            std::vector<uint32_t> parents(vertexCount);
            for (uint32_t index = 0; index < vertexCount; ++index)
            {
                parents[index] = index;
            }
            const auto root = [&parents](uint32_t index)
            {
                while (parents[index] != index)
                {
                    parents[index] = parents[parents[index]];
                    index = parents[index];
                }
                return index;
            };
            const auto join = [&](uint32_t a, uint32_t b)
            {
                parents[root(a)] = root(b);
            };
            for (size_t index = 0; index + 2 < primitive.indices.size(); index += 3)
            {
                join(primitive.indices[index], primitive.indices[index + 1]);
                join(primitive.indices[index], primitive.indices[index + 2]);
            }
            // Vertices at one position (a quad exported as two unshared triangles) belong together.
            std::vector<uint32_t> order(vertexCount);
            for (uint32_t index = 0; index < vertexCount; ++index)
            {
                order[index] = index;
            }
            std::sort(order.begin(), order.end(), [&primitive](uint32_t a, uint32_t b)
            {
                return primitive.vertices[a].position < primitive.vertices[b].position;
            });
            for (size_t index = 1; index < order.size(); ++index)
            {
                if (primitive.vertices[order[index]].position == primitive.vertices[order[index - 1]].position)
                {
                    join(order[index], order[index - 1]);
                }
            }
            // The groups in the order of their first triangle.
            std::vector<int> groupOfRoot(vertexCount, -1);
            std::vector<std::vector<uint32_t>> groupTriangles;
            for (size_t index = 0; index + 2 < primitive.indices.size(); index += 3)
            {
                const uint32_t group = root(primitive.indices[index]);
                if (groupOfRoot[group] < 0)
                {
                    groupOfRoot[group] = int(groupTriangles.size());
                    groupTriangles.emplace_back();
                }
                groupTriangles[size_t(groupOfRoot[group])].push_back(uint32_t(index));
            }
            if (groupTriangles.size() <= 1)
            {
                primitives.push_back(std::move(primitive));
                continue;
            }
            // One map for every group, its entries cleared after each: a fresh one per group would make many small
            // cards cost groups times vertices.
            std::vector<uint32_t> remap(vertexCount, std::numeric_limits<uint32_t>::max());
            std::vector<uint32_t> remapped;
            for (const std::vector<uint32_t> &triangles : groupTriangles)
            {
                ModelPrimitive part;
                part.materialIndices = primitive.materialIndices;
                for (const uint32_t vertex : remapped)
                {
                    remap[vertex] = std::numeric_limits<uint32_t>::max();
                }
                remapped.clear();
                for (uint32_t triangle : triangles)
                {
                    for (uint32_t corner = 0; corner < 3; ++corner)
                    {
                        const uint32_t vertex = primitive.indices[triangle + corner];
                        if (remap[vertex] == std::numeric_limits<uint32_t>::max())
                        {
                            remap[vertex] = uint32_t(part.vertices.size());
                            remapped.push_back(vertex);
                            part.vertices.push_back(primitive.vertices[vertex]);
                            if (!primitive.colors.empty())
                            {
                                part.colors.push_back(primitive.colors[vertex]);
                            }
                            if (!primitive.burnOrder.empty())
                            {
                                part.burnOrder.push_back(primitive.burnOrder[vertex]);
                            }
                        }
                        part.indices.push_back(remap[vertex]);
                    }
                }
                primitives.push_back(std::move(part));
            }
        }
        mesh.primitives = std::move(primitives);
    }
}

bool loadNodes(const cgltf_data &data, ModelAsset &asset, std::string &error)
{
    asset.nodes.resize(data.nodes_count);
    for (size_t nodeIndex = 0; nodeIndex < data.nodes_count; ++nodeIndex)
    {
        const cgltf_node &source = data.nodes[nodeIndex];
        if (source.has_mesh_gpu_instancing)
        {
            error = "node " + std::to_string(nodeIndex) + " uses unsupported GPU instancing";
            return false;
        }

        ModelNode &node = asset.nodes[nodeIndex];
        node.name = source.name != nullptr ? source.name : "";
        node.parentIndex = source.parent != nullptr ? static_cast<int>(cgltf_node_index(&data, source.parent)) : -1;
        node.meshIndex = source.mesh != nullptr ? static_cast<int>(cgltf_mesh_index(&data, source.mesh)) : -1;
        node.skinIndex = source.skin != nullptr ? int(cgltf_skin_index(&data, source.skin)) : -1;
        if (node.meshIndex >= 0)
        {
            node.weights = asset.meshes[node.meshIndex].weights;
        }
        if (source.weights_count != 0)
        {
            if (source.weights_count != node.weights.size())
            {
                error = "node morph weight count differs from its mesh";
                return false;
            }
            std::copy_n(source.weights, source.weights_count, node.weights.begin());
        }
        for (float weight : node.weights)
        {
            if (!std::isfinite(weight))
            {
                error = "non-finite default morph weight";
                return false;
            }
        }
        node.usesMatrix = source.has_matrix != 0;
        if (node.usesMatrix)
        {
            std::copy_n(source.matrix, 16, node.matrix.begin());
        }
        else
        {
            std::copy_n(source.translation, 3, node.transform.translation.begin());
            std::copy_n(source.rotation, 4, node.transform.rotation.begin());
            std::copy_n(source.scale, 3, node.transform.scale.begin());
            node.matrix = composeModelTransform(node.transform);
        }
        node.childIndices.reserve(source.children_count);
        for (size_t childIndex = 0; childIndex < source.children_count; ++childIndex)
        {
            node.childIndices.push_back(static_cast<uint32_t>(cgltf_node_index(&data, source.children[childIndex])));
        }
        if (!node.name.empty())
        {
            const auto [iterator, inserted] = asset.nodeIndicesByName.emplace(node.name, nodeIndex);
            if (!inserted)
            {
                error = "duplicate model node name: " + node.name + " (indices " +
                    std::to_string(iterator->second) + " and " + std::to_string(nodeIndex) + ")";
                return false;
            }
        }
    }
    return buildHierarchy(asset, error);
}

bool loadSkins(const cgltf_data &data, ModelAsset &asset, std::string &error)
{
    for (size_t skinIndex = 0; skinIndex < data.skins_count; ++skinIndex)
    {
        const cgltf_skin &source = data.skins[skinIndex];
        if (source.joints_count == 0 || source.joints_count > 65536
            || (source.inverse_bind_matrices != nullptr
                && (source.inverse_bind_matrices->type != cgltf_type_mat4
                    || source.inverse_bind_matrices->count != source.joints_count)))
        {
            error = "invalid skin joints or inverse bind matrices";
            return false;
        }
        ModelSkin skin;
        skin.inverseBindMatrices.resize(source.joints_count, identityModelMatrix());
        for (size_t joint = 0; joint < source.joints_count; ++joint)
        {
            skin.joints.push_back(uint32_t(cgltf_node_index(&data, source.joints[joint])));
            if (source.inverse_bind_matrices != nullptr
                && !readAccessor(*source.inverse_bind_matrices, joint, 16, skin.inverseBindMatrices[joint].data()))
            {
                error = "unreadable inverse bind matrix";
                return false;
            }
        }
        asset.skins.push_back(std::move(skin));
    }
    for (const ModelNode &node : asset.nodes)
    {
        if (node.skinIndex < 0 || node.meshIndex < 0)
        {
            continue;
        }
        std::vector<uint32_t> meshes = {uint32_t(node.meshIndex)};
        const ModelMesh &mesh = asset.meshes[node.meshIndex];
        meshes.insert(meshes.end(), mesh.lodMeshes.begin(), mesh.lodMeshes.end());
        meshes.insert(meshes.end(), mesh.shadowMeshes.begin(), mesh.shadowMeshes.end());
        for (uint32_t meshIndex : meshes)
        {
            for (const ModelPrimitive &primitive : asset.meshes[meshIndex].primitives)
            {
                if (primitive.influences.empty())
                {
                    error = "skinned primitive has no joint influences";
                    return false;
                }
                for (const ModelVertexInfluences &influences : primitive.influences)
                {
                    for (size_t i = 0; i < influences.joints.size(); ++i)
                    {
                        if (influences.weights[i] > 0
                            && influences.joints[i] >= asset.skins[node.skinIndex].joints.size())
                        {
                            error = "vertex joint index exceeds its skin";
                            return false;
                        }
                    }
                }
            }
        }
    }
    return true;
}

// Materials drawn on skinned meshes (creatures) without an authored value get the creature edge darkening; the
// corpse stand-in copies them, so the contour stays when an actor dies.
void applyCreatureEdgeDarkening(ModelAsset &asset, const std::vector<bool> &authoredEdgeDarkening)
{
    for (const ModelNode &node : asset.nodes)
    {
        if (node.skinIndex < 0 || node.meshIndex < 0)
        {
            continue;
        }
        std::vector<uint32_t> meshes = {uint32_t(node.meshIndex)};
        const ModelMesh &mesh = asset.meshes[node.meshIndex];
        meshes.insert(meshes.end(), mesh.lodMeshes.begin(), mesh.lodMeshes.end());
        for (uint32_t meshIndex : meshes)
        {
            for (const ModelPrimitive &primitive : asset.meshes[meshIndex].primitives)
            {
                for (int materialIndex : primitive.materialIndices)
                {
                    if (materialIndex >= 0 && !authoredEdgeDarkening[materialIndex])
                    {
                        asset.materials[materialIndex].edgeDarkening = DefaultCreatureEdgeDarkening;
                    }
                }
            }
        }
    }
}

bool validateMeshLods(const ModelAsset &asset, std::string &error)
{
    for (const ModelMesh &mesh : asset.meshes)
    {
        if ((!mesh.lodMeshes.empty() || !mesh.shadowMeshes.empty()) && !mesh.weights.empty())
        {
            error = "mesh LODs require skeletal or static geometry, not morph targets";
            return false;
        }
        for (const std::vector<uint32_t> *pChain : {&mesh.lodMeshes, &mesh.shadowMeshes})
        {
            for (uint32_t index : *pChain)
            {
                const ModelMesh &lower = asset.meshes[index];
                if (lower.primitives.empty() || !lower.weights.empty()
                    || !lower.lodMeshes.empty() || !lower.shadowMeshes.empty())
                {
                    error = "LOD meshes must not contain morph targets or nested LOD chains";
                    return false;
                }
                for (const ModelNode &node : asset.nodes)
                {
                    if (node.meshIndex == int(index))
                    {
                        error = "LOD meshes must be referenced only by their owning mesh";
                        return false;
                    }
                }
                if (pChain == &mesh.shadowMeshes)
                {
                    for (const ModelPrimitive &primitive : lower.primitives)
                    {
                        for (int materialIndex : primitive.materialIndices)
                        {
                            if (materialIndex >= 0
                                && asset.materials[materialIndex].alphaMode != ModelAlphaMode::Opaque)
                            {
                                error = "dedicated shadow LODs require opaque geometry";
                                return false;
                            }
                        }
                    }
                }
            }
        }
    }
    return true;
}

bool loadAnimations(const cgltf_data &data, ModelAsset &asset, std::string &error)
{
    asset.clips.reserve(data.animations_count);
    for (size_t animationIndex = 0; animationIndex < data.animations_count; ++animationIndex)
    {
        const cgltf_animation &sourceAnimation = data.animations[animationIndex];
        ModelAnimationClip clip;
        clip.name = sourceAnimation.name != nullptr && sourceAnimation.name[0] != '\0'
            ? sourceAnimation.name : "clip_" + std::to_string(animationIndex);
        if (!asset.clipIndicesByName.emplace(clip.name, animationIndex).second)
        {
            error = "duplicate model animation name: " + clip.name;
            return false;
        }
        std::unordered_set<uint64_t> animatedTargets;
        clip.channels.reserve(sourceAnimation.channels_count);
        for (size_t channelIndex = 0; channelIndex < sourceAnimation.channels_count; ++channelIndex)
        {
            const cgltf_animation_channel &sourceChannel = sourceAnimation.channels[channelIndex];
            if (sourceChannel.target_node == nullptr || sourceChannel.sampler == nullptr)
            {
                error = "animation " + clip.name + " contains an unbound channel";
                return false;
            }
            if (sourceChannel.sampler->interpolation == cgltf_interpolation_type_cubic_spline)
            {
                error = "animation " + clip.name + " uses unsupported CUBICSPLINE interpolation";
                return false;
            }
            if (sourceChannel.sampler->interpolation != cgltf_interpolation_type_linear &&
                sourceChannel.sampler->interpolation != cgltf_interpolation_type_step)
            {
                error = "animation " + clip.name + " uses an invalid interpolation mode";
                return false;
            }

            ModelAnimationChannel channel;
            channel.nodeIndex = static_cast<uint32_t>(cgltf_node_index(&data, sourceChannel.target_node));
            channel.interpolation = sourceChannel.sampler->interpolation == cgltf_interpolation_type_step
                ? ModelAnimationInterpolation::Step : ModelAnimationInterpolation::Linear;
            size_t valueComponentCount = 0;
            switch (sourceChannel.target_path)
            {
            case cgltf_animation_path_type_translation:
                channel.target = ModelAnimationTarget::Translation;
                valueComponentCount = 3;
                break;
            case cgltf_animation_path_type_rotation:
                channel.target = ModelAnimationTarget::Rotation;
                valueComponentCount = 4;
                break;
            case cgltf_animation_path_type_scale:
                channel.target = ModelAnimationTarget::Scale;
                valueComponentCount = 3;
                break;
            case cgltf_animation_path_type_weights:
                channel.target = ModelAnimationTarget::Weights;
                valueComponentCount = asset.nodes[channel.nodeIndex].weights.size();
                if (valueComponentCount == 0)
                {
                    error = "weight animation targets a node without morph targets";
                    return false;
                }
                break;
            default:
                error = "animation " + clip.name + " uses an invalid target path";
                return false;
            }
            if (channel.target != ModelAnimationTarget::Weights && asset.nodes[channel.nodeIndex].usesMatrix)
            {
                error = "animation " + clip.name + " targets matrix node " +
                    std::to_string(channel.nodeIndex) + " with TRS data";
                return false;
            }
            const uint64_t targetKey = static_cast<uint64_t>(channel.nodeIndex) * 5 +
                static_cast<uint64_t>(channel.target);
            if (!animatedTargets.insert(targetKey).second)
            {
                error = "animation " + clip.name + " contains duplicate channels for one node property";
                return false;
            }

            const cgltf_accessor *pTimes = sourceChannel.sampler->input;
            const cgltf_accessor *pValues = sourceChannel.sampler->output;
            if (pTimes == nullptr || pValues == nullptr || pTimes->type != cgltf_type_scalar ||
                pTimes->component_type != cgltf_component_type_r_32f || pTimes->count == 0 ||
                pValues->count != pTimes->count * (channel.target == ModelAnimationTarget::Weights
                    ? valueComponentCount : 1))
            {
                error = "animation " + clip.name + " has invalid sampler accessors";
                return false;
            }
            if (channel.target == ModelAnimationTarget::Weights ? pValues->type != cgltf_type_scalar :
                ((valueComponentCount == 3 && pValues->type != cgltf_type_vec3) ||
                (valueComponentCount == 4 && pValues->type != cgltf_type_vec4)))
            {
                error = "animation " + clip.name + " has an invalid output accessor type";
                return false;
            }

            channel.times.resize(pTimes->count);
            channel.values.resize(pTimes->count);
            if (channel.target == ModelAnimationTarget::Weights)
            {
                channel.weightValues.resize(pTimes->count, std::vector<float>(valueComponentCount));
            }
            for (size_t keyIndex = 0; keyIndex < pTimes->count; ++keyIndex)
            {
                if (!readAccessor(*pTimes, keyIndex, 1, &channel.times[keyIndex]) ||
                    (channel.target != ModelAnimationTarget::Weights
                        && !readAccessor(*pValues, keyIndex, valueComponentCount, channel.values[keyIndex].data())))
                {
                    error = "animation " + clip.name + " contains unreadable keyframe data";
                    return false;
                }
                if (!std::isfinite(channel.times[keyIndex]) || channel.times[keyIndex] < 0.0f ||
                    (keyIndex != 0 && channel.times[keyIndex] <= channel.times[keyIndex - 1]))
                {
                    error = "animation " + clip.name + " keyframe times are not finite and strictly increasing";
                    return false;
                }
                for (size_t component = 0; component < valueComponentCount; ++component)
                {
                    if (channel.target == ModelAnimationTarget::Weights
                        ? !readAccessor(*pValues, keyIndex * valueComponentCount + component, 1,
                            &channel.weightValues[keyIndex][component])
                        : !std::isfinite(channel.values[keyIndex][component]))
                    {
                        error = "animation " + clip.name + " contains a non-finite keyframe value";
                        return false;
                    }
                }
            }
            clip.durationSeconds = std::max(clip.durationSeconds, channel.times.back());
            clip.channels.push_back(std::move(channel));
        }
        asset.clips.push_back(std::move(clip));
    }
    return true;
}

void calculateStaticBounds(ModelAsset &asset)
{
    ModelPose pose;
    resetModelPose(asset, pose);
    evaluateModelHierarchy(asset, identityModelMatrix(), pose);
    deformModelPose(asset, pose);
    for (size_t nodeIndex = 0; nodeIndex < asset.nodes.size(); ++nodeIndex)
    {
        const ModelNode &node = asset.nodes[nodeIndex];
        if (node.meshIndex < 0 || !modelMatrixVisible(pose.globalMatrices[nodeIndex]))
        {
            continue;
        }
        const ModelMesh &mesh = asset.meshes[node.meshIndex];
        for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives.size(); ++primitiveIndex)
        {
            const ModelPrimitive &primitive = mesh.primitives[primitiveIndex];
            const std::vector<ModelVertex> &vertices = node.skinIndex >= 0 || !primitive.morphTargets.empty()
                ? pose.deformedVertices[nodeIndex][primitiveIndex] : primitive.vertices;
            const ModelMatrix matrix = node.skinIndex >= 0 ? identityModelMatrix() : pose.globalMatrices[nodeIndex];
            for (const ModelVertex &vertex : vertices)
            {
                expandBounds(asset.staticBounds, transformPoint(matrix, vertex.position));
            }
        }
    }
}
}

namespace
{
// A glTF file's JSON alone, parsed without its buffers. binChunkOffset: where a binary glTF's BIN chunk data starts
// (0 for a text glTF or a binary one without that chunk).
struct GltfJson
{
    std::unique_ptr<cgltf_data, CgltfDeleter> data;
    uint64_t binChunkOffset = 0;
};

std::optional<GltfJson> readGltfJson(AssetReadStream &stream)
{
    // A binary glTF: the 12-byte header, then the JSON chunk (its length and type, then the text), then the BIN chunk
    // (its length and type, then the data). Only the JSON is read; a text glTF is all JSON.
    std::vector<char> json;
    uint32_t header[5] = {};
    const int64_t headerBytes = stream.read(header, sizeof(header));
    constexpr uint32_t GlbMagic = 0x46546c67;
    constexpr uint32_t JsonChunkType = 0x4e4f534a;
    constexpr uint32_t BinChunkType = 0x004e4942;
    const bool binary = headerBytes == int64_t(sizeof(header)) && header[0] == GlbMagic;
    if (binary)
    {
        if (header[4] != JsonChunkType || header[3] == 0 || header[3] > uint32_t(stream.length()))
        {
            return std::nullopt;
        }
        json.resize(header[3]);
    }
    else
    {
        if (stream.length() <= 0 || !stream.seek(0))
        {
            return std::nullopt;
        }
        json.resize(size_t(stream.length()));
    }
    if (stream.read(json.data(), json.size()) != int64_t(json.size()))
    {
        return std::nullopt;
    }
    GltfJson result;
    uint32_t binHeader[2] = {};
    if (binary && stream.read(binHeader, sizeof(binHeader)) == int64_t(sizeof(binHeader))
        && binHeader[1] == BinChunkType)
    {
        result.binChunkOffset = sizeof(header) + json.size() + sizeof(binHeader);
    }
    cgltf_options options = {};
    options.type = cgltf_file_type_gltf;
    cgltf_data *pParsedData = nullptr;
    if (cgltf_parse(&options, json.data(), json.size(), &pParsedData) != cgltf_result_success
        || pParsedData == nullptr)
    {
        return std::nullopt;
    }
    result.data.reset(pParsedData);
    // The summary walks parent chains (cgltf_node_transform_world): a hierarchy with a cycle or past the limits is
    // refused here as a full load would refuse it.
    std::string error;
    if (!checkGltfLimits(*result.data, error) || cgltf_validate(result.data.get()) != cgltf_result_success)
    {
        return std::nullopt;
    }
    return result;
}

// Column-major 4x4 matrices, as glTF stores them.
std::array<float, 16> multiplyColumnMajor(const std::array<float, 16> &left, const std::array<float, 16> &right)
{
    std::array<float, 16> result = {};
    for (size_t column = 0; column < 4; ++column)
    {
        for (size_t row = 0; row < 4; ++row)
        {
            float sum = 0.0f;
            for (size_t index = 0; index < 4; ++index)
            {
                sum += left[index * 4 + row] * right[column * 4 + index];
            }
            result[column * 4 + row] = sum;
        }
    }
    return result;
}

// The bind pose's lowest and highest point (readGltfModelSummary); stream reads the inverse bind matrix it needs.
std::optional<std::array<float, 2>> gltfBindPoseHeightRange(const GltfJson &gltf, AssetReadStream &stream)
{
    const cgltf_data &data = *gltf.data;
    float minY = std::numeric_limits<float>::max();
    float maxY = std::numeric_limits<float>::lowest();
    for (size_t nodeIndex = 0; nodeIndex < data.nodes_count; ++nodeIndex)
    {
        const cgltf_node &node = data.nodes[nodeIndex];
        if (node.mesh == nullptr)
        {
            continue;
        }
        std::array<float, 16> matrix = {};
        cgltf_node_transform_world(&node, matrix.data());
        // A skinned mesh ignores its node: its bind pose is any joint's world matrix times that joint's inverse bind
        // matrix (one shared transform in a rest pose), read from the BIN chunk for the first joint alone.
        const cgltf_skin *pSkin = node.skin;
        const cgltf_accessor *pInverseBind = pSkin != nullptr ? pSkin->inverse_bind_matrices : nullptr;
        if (pSkin != nullptr && pSkin->joints_count > 0 && pInverseBind != nullptr
            && pInverseBind->buffer_view != nullptr && pInverseBind->component_type == cgltf_component_type_r_32f
            && pInverseBind->type == cgltf_type_mat4 && data.buffers_count > 0
            && pInverseBind->buffer_view->buffer == &data.buffers[0] && data.buffers[0].uri == nullptr
            && gltf.binChunkOffset != 0)
        {
            std::array<float, 16> inverseBind = {};
            const uint64_t offset =
                gltf.binChunkOffset + pInverseBind->buffer_view->offset + pInverseBind->offset;
            if (!stream.seek(offset)
                || stream.read(inverseBind.data(), sizeof(inverseBind)) != int64_t(sizeof(inverseBind)))
            {
                return std::nullopt;
            }
            std::array<float, 16> jointWorld = {};
            cgltf_node_transform_world(pSkin->joints[0], jointWorld.data());
            matrix = multiplyColumnMajor(jointWorld, inverseBind);
        }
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
                // The accessor's box, its eight corners through the matrix: the height of its bind pose.
                for (uint32_t corner = 0; corner < 8; ++corner)
                {
                    const float x = (corner & 1) != 0 ? pPositions->max[0] : pPositions->min[0];
                    const float y = (corner & 2) != 0 ? pPositions->max[1] : pPositions->min[1];
                    const float z = (corner & 4) != 0 ? pPositions->max[2] : pPositions->min[2];
                    const float worldY = matrix[1] * x + matrix[5] * y + matrix[9] * z + matrix[13];
                    minY = std::min(minY, worldY);
                    maxY = std::max(maxY, worldY);
                }
            }
        }
    }
    if (!(maxY > minY) || !std::isfinite(minY) || !std::isfinite(maxY))
    {
        return std::nullopt;
    }
    return std::array<float, 2>{minY, maxY};
}

std::unordered_map<std::string, float> gltfClipDurations(const cgltf_data &data)
{
    std::unordered_map<std::string, float> durations;
    for (size_t animationIndex = 0; animationIndex < data.animations_count; ++animationIndex)
    {
        const cgltf_animation &animation = data.animations[animationIndex];
        float duration = 0.0f;
        for (size_t samplerIndex = 0; samplerIndex < animation.samplers_count; ++samplerIndex)
        {
            const cgltf_accessor *pInput = animation.samplers[samplerIndex].input;
            if (pInput != nullptr && pInput->has_max && std::isfinite(pInput->max[0]))
            {
                duration = std::max(duration, pInput->max[0]);
            }
        }
        // Named as the loader names them.
        durations[animation.name != nullptr && animation.name[0] != '\0'
            ? std::string(animation.name) : "clip_" + std::to_string(animationIndex)] = duration;
    }
    return durations;
}
}

std::optional<GltfModelSummary> readGltfModelSummary(
    const AssetFileSystem &assetFileSystem, const std::string &virtualPath)
{
    std::unique_ptr<AssetReadStream> pStream = assetFileSystem.openReadStream(virtualPath);
    if (pStream == nullptr || !pStream->isOpen())
    {
        return std::nullopt;
    }
    const std::optional<GltfJson> gltf = readGltfJson(*pStream);
    if (!gltf)
    {
        return std::nullopt;
    }
    GltfModelSummary summary;
    summary.clipDurations = gltfClipDurations(*gltf->data);
    summary.bindPoseHeightRange = gltfBindPoseHeightRange(*gltf, *pStream);
    return summary;
}

ModelLoadResult GltfModelLoader::load(
    const AssetFileSystem &assetFileSystem,
    const std::string &virtualPath
) const
{
    const std::optional<std::vector<uint8_t>> sourceBytes = assetFileSystem.readBinaryFile(virtualPath);
    if (!sourceBytes)
    {
        ModelLoadResult result;
        result.error = "model asset was not found: " + virtualPath;
        return result;
    }
    return loadBytes(*sourceBytes, virtualPath, &assetFileSystem);
}

ModelLoadResult GltfModelLoader::loadStandaloneFile(const std::filesystem::path &path) const
{
    std::error_code errorCode;
    const uintmax_t size = std::filesystem::file_size(path, errorCode);
    FILE *pFile = errorCode ? nullptr : std::fopen(path.string().c_str(), "rb");
    if (pFile == nullptr)
    {
        ModelLoadResult result;
        result.error = "standalone model was not found: " + path.string();
        return result;
    }
    const size_t byteCount = size;
    std::vector<uint8_t> bytes(byteCount);
    const size_t read = bytes.empty() ? 0 : std::fread(bytes.data(), 1, bytes.size(), pFile);
    std::fclose(pFile);
    if (read != bytes.size())
    {
        ModelLoadResult result;
        result.error = "could not read standalone model: " + path.string();
        return result;
    }
    return loadBytes(bytes, path.generic_string(), nullptr);
}

ModelLoadResult GltfModelLoader::loadBytes(
    const std::vector<uint8_t> &sourceBytes,
    const std::string &virtualPath,
    const AssetFileSystem *pAssetFileSystem
) const
{
    ModelLoadResult result;
    AssetFileContext fileContext = {pAssetFileSystem};
    cgltf_options options = {};
    options.file.read = readAssetFile;
    options.file.release = releaseAssetFile;
    options.file.user_data = &fileContext;
    cgltf_data *pParsedData = nullptr;
    cgltf_result parseResult = cgltf_parse(&options, sourceBytes.data(), sourceBytes.size(), &pParsedData);
    if (parseResult != cgltf_result_success || pParsedData == nullptr)
    {
        result.error = "could not parse model " + virtualPath + ": " + cgltfResultName(parseResult);
        return result;
    }
    std::unique_ptr<cgltf_data, CgltfDeleter> data(pParsedData);
    if (!checkGltfLimits(*data, result.error))
    {
        result.error = "model " + virtualPath + ": " + result.error;
        return result;
    }

    for (size_t index = 0; index < data->extensions_required_count; ++index)
    {
        if (std::string_view(data->extensions_required[index]) != "KHR_materials_variants")
        {
            result.error = "model " + virtualPath + " requires unsupported glTF extension " +
                std::string(data->extensions_required[index]);
            return result;
        }
    }
    for (size_t bufferIndex = 0; bufferIndex < data->buffers_count; ++bufferIndex)
    {
        if (!isSafeRelativeUri(data->buffers[bufferIndex].uri))
        {
            result.error = "model buffer URI must be package-relative: " +
                std::string(data->buffers[bufferIndex].uri);
            return result;
        }
    }
    for (size_t imageIndex = 0; imageIndex < data->images_count; ++imageIndex)
    {
        if (!isSafeRelativeUri(data->images[imageIndex].uri))
        {
            result.error = "model image URI must be package-relative: " + std::string(data->images[imageIndex].uri);
            return result;
        }
    }

    const cgltf_result bufferResult = cgltf_load_buffers(&options, data.get(), virtualPath.c_str());
    if (bufferResult != cgltf_result_success)
    {
        result.error = "could not load buffers for model " + virtualPath + ": " + cgltfResultName(bufferResult);
        return result;
    }
    if (!rejectUnsupportedFeatures(*data, result.error))
    {
        return result;
    }
    const cgltf_result validationResult = cgltf_validate(data.get());
    if (validationResult != cgltf_result_success)
    {
        result.error = "model " + virtualPath + " failed glTF validation: " + cgltfResultName(validationResult);
        return result;
    }

    std::shared_ptr<ModelAsset> asset = std::make_shared<ModelAsset>();
    asset->sourcePath = virtualPath;
    std::vector<bool> authoredEdgeDarkening;
    if (!loadImages(pAssetFileSystem, virtualPath, *data, *asset, result.error) ||
        !loadMaterials(*data, *asset, authoredEdgeDarkening, result.error) ||
        !loadMeshes(*data, *asset, result.error) ||
        !loadNodes(*data, *asset, result.error) ||
        !validateMeshLods(*asset, result.error) ||
        !loadSkins(*data, *asset, result.error) ||
        !loadAnimations(*data, *asset, result.error))
    {
        return result;
    }
    applyCreatureEdgeDarkening(*asset, authoredEdgeDarkening);
    splitCardPrimitives(*asset);
    calculateStaticBounds(*asset);
    result.asset = std::move(asset);
    return result;
}

ModelLoadResult ModelAssetCache::load(
    const AssetFileSystem &assetFileSystem,
    const std::string &virtualPath
)
{
    const auto iterator = m_assets.find(virtualPath);
    if (iterator != m_assets.end())
    {
        return {iterator->second, {}, {}};
    }
    ModelLoadResult result = m_loader.load(assetFileSystem, virtualPath);
    if (result)
    {
        m_assets.emplace(virtualPath, result.asset);
    }
    return result;
}

void ModelAssetCache::clear()
{
    m_assets.clear();
}

size_t ModelAssetCache::size() const
{
    return m_assets.size();
}
}
