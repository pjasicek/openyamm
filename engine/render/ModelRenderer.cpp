#include "engine/render/ModelRenderer.h"

#include "engine/AssetFileSystem.h"
#include "engine/BgfxContext.h"
#include "engine/ImageAssetLoader.h"
#include "engine/ImageMipmaps.h"
#include "engine/ParallelFor.h"
#include "engine/render/CookedTexture.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <limits>
#include <optional>
#include <stdexcept>
#include <string_view>
#include <tuple>
#include <unordered_set>
#include <utility>

namespace OpenYAMM::Engine
{
namespace
{
static_assert(sizeof(ModelVertex) == sizeof(float) * 8);

constexpr uint64_t OpaqueState = BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_WRITE_Z |
    BGFX_STATE_DEPTH_TEST_LEQUAL | BGFX_STATE_MSAA;
constexpr uint64_t BlendState = BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_DEPTH_TEST_LEQUAL |
    BGFX_STATE_BLEND_ALPHA | BGFX_STATE_MSAA;
// Static glow cards ("openyamm_additive"): colour times alpha added to what is behind.
constexpr uint64_t AdditiveState = BGFX_STATE_WRITE_RGB | BGFX_STATE_DEPTH_TEST_LEQUAL
    | BGFX_STATE_BLEND_FUNC(BGFX_STATE_BLEND_SRC_ALPHA, BGFX_STATE_BLEND_ONE) | BGFX_STATE_MSAA;
// Bloom glow (lighting plan, phase 7): emitters drawn again into the glow view over the world depth, adding their
// glow. Cards add colour times alpha; emissive surfaces add their emission.
constexpr uint64_t GlowCardState = BGFX_STATE_WRITE_RGB | BGFX_STATE_DEPTH_TEST_LEQUAL
    | BGFX_STATE_BLEND_FUNC(BGFX_STATE_BLEND_SRC_ALPHA, BGFX_STATE_BLEND_ONE) | BGFX_STATE_MSAA;
constexpr uint64_t GlowEmissionState = BGFX_STATE_WRITE_RGB | BGFX_STATE_DEPTH_TEST_LEQUAL | BGFX_STATE_BLEND_ADD
    | BGFX_STATE_MSAA;
// Glow weights: additive glow cards already carry their halo in the flipbook (MM8 candle glows, torch and campfire
// blaze), so they glow less than blended flame cards; emissive surfaces glow with their emission.
constexpr float GlowAdditiveCardWeight = 0.45f;
constexpr float GlowFlameCardWeight = 0.8f;
// A depth prepass writes only depth; the shaded pass after it tests equal depth without writing it.
constexpr uint64_t DepthPrepassState = BGFX_STATE_WRITE_Z | BGFX_STATE_DEPTH_TEST_LEQUAL | BGFX_STATE_MSAA;
constexpr uint64_t PrepassedState = BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_DEPTH_TEST_EQUAL
    | BGFX_STATE_MSAA;
// u_modelOutline in a depth prepass: fs_model returns right after the alpha test (the vertex shaders inflate only the
// hover outline's 1 and keep the surface where it is).
constexpr float DepthOnlyOutline[4] = {0, 0, 0, 2};
// The fire over a burning creature's burnt surface: premultiplied over what is behind it (added light would turn pale
// over a bright sky), both faces, no depth written.
constexpr uint64_t BurnFireState = BGFX_STATE_WRITE_RGB | BGFX_STATE_DEPTH_TEST_LEQUAL
    | BGFX_STATE_BLEND_FUNC(BGFX_STATE_BLEND_ONE, BGFX_STATE_BLEND_INV_SRC_ALPHA) | BGFX_STATE_MSAA;
// Inspector markers intentionally ignore scene depth so empty and occluded attachment nodes remain inspectable.
constexpr uint64_t MarkerState = BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_PT_LINES | BGFX_STATE_MSAA;
constexpr float MarkerAxisLength = 0.4f;
// Creature contour (the sprites' dark rim): an inverted hull this many pixels wide per 1080 view rows, coloured as the
// albedo times this fraction of the ambient light.
constexpr float CreatureContourPixels = 1.5f;
constexpr float CreatureContourDarkness = 0.25f;

bgfx::VertexLayout modelVertexLayout()
{
    bgfx::VertexLayout layout;
    layout.begin()
        .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Normal, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
        .end();
    return layout;
}

// Unskinned vertex buffers carry the glTF vertex colour (white when absent) for static placements.
struct ColoredVertex
{
    ModelVertex vertex;
    std::array<uint8_t, 4> color;
};

bgfx::VertexLayout coloredVertexLayout()
{
    bgfx::VertexLayout layout;
    layout.begin()
        .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Normal, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Color0, 4, bgfx::AttribType::Uint8, true)
        .end();
    return layout;
}

struct SkinnedVertex
{
    ModelVertex vertex;
    ModelVertexInfluences influences;
};

bgfx::VertexLayout skinnedVertexLayout()
{
    bgfx::VertexLayout layout;
    layout.begin()
        .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Normal, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
        .add(bgfx::Attrib::Indices, 4, bgfx::AttribType::Uint16)
        .add(bgfx::Attrib::TexCoord5, 4, bgfx::AttribType::Uint16)
        .add(bgfx::Attrib::Weight, 4, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord3, 4, bgfx::AttribType::Float)
        .end();
    return layout;
}

std::array<float, 3> transformPoint(const ModelMatrix &matrix, const std::array<float, 3> &point)
{
    return {
        matrix[0] * point[0] + matrix[4] * point[1] + matrix[8] * point[2] + matrix[12],
        matrix[1] * point[0] + matrix[5] * point[1] + matrix[9] * point[2] + matrix[13],
        matrix[2] * point[0] + matrix[6] * point[1] + matrix[10] * point[2] + matrix[14],
    };
}

bool samplerUsesMips(const ModelSampler &sampler)
{
    return sampler.minFilter == 0 || sampler.minFilter >= 9984;
}

uint32_t samplerFlags(const ModelSampler &sampler)
{
    uint32_t flags = 0;
    if (sampler.wrapS == 33071)
    {
        flags |= BGFX_SAMPLER_U_CLAMP;
    }
    if (sampler.wrapS == 33648)
    {
        flags |= BGFX_SAMPLER_U_MIRROR;
    }
    if (sampler.wrapT == 33071)
    {
        flags |= BGFX_SAMPLER_V_CLAMP;
    }
    if (sampler.wrapT == 33648)
    {
        flags |= BGFX_SAMPLER_V_MIRROR;
    }
    if (sampler.magFilter == 9728)
    {
        flags |= BGFX_SAMPLER_MAG_POINT;
    }
    if (sampler.minFilter == 9728 || sampler.minFilter == 9984 || sampler.minFilter == 9986)
    {
        flags |= BGFX_SAMPLER_MIN_POINT;
    }
    else
    {
        flags |= BGFX_SAMPLER_MIN_ANISOTROPIC;
    }
    if (sampler.minFilter == 9984 || sampler.minFilter == 9985)
    {
        flags |= BGFX_SAMPLER_MIP_POINT;
    }
    return flags;
}

// A model texture ready for upload, read and decoded without touching bgfx: the cooked blocks, or RGBA mip levels.
struct PreparedModelTexture
{
    std::optional<CookedTexture> cooked;
    std::vector<BgraMipLevel> levels;
    std::string sourcePath;
    bool srgb = false;
    bool mips = true;
};

// A cooked texture is uploaded as it was prepared offline. It must match how the material samples it, and the GPU
// must support its codec (each platform's package carries its own texture profile); there is no RGBA fallback.
// Safe on any thread (reads bgfx's capabilities only).
PreparedModelTexture prepareTexture(const ModelImage &image, ImageMipSemantic semantic, uint8_t alphaCutoff,
    bool mips)
{
    PreparedModelTexture prepared;
    prepared.sourcePath = image.sourcePath;
    prepared.srgb = semantic == ImageMipSemantic::Srgb;
    prepared.mips = mips;
    // An image referenced by URI is read from its file only now; an embedded one carries its bytes.
    std::optional<std::vector<uint8_t>> fileBytes;
    if (image.pFileSystem != nullptr)
    {
        fileBytes = image.pFileSystem->readBinaryFile(image.sourcePath);
        if (!fileBytes)
        {
            throw std::runtime_error("Cannot read model texture " + image.sourcePath);
        }
    }
    const std::vector<uint8_t> &bytes = fileBytes ? *fileBytes : image.bytes;
    if (image.cooked)
    {
        try
        {
            prepared.cooked = decodeCookedTexture(bytes);
        }
        catch (const std::exception &exception)
        {
            throw std::runtime_error("Cannot upload model texture " + image.sourcePath + ": " + exception.what());
        }
        const CookedTexture &cooked = *prepared.cooked;
        if (cooked.semantic != semantic || cooked.alphaCutoff != alphaCutoff || (cooked.levels > 1) != mips)
        {
            throw std::runtime_error("Cooked model texture " + image.sourcePath
                + " was prepared for another use (semantic, alpha cutoff or mips); re-cook the model");
        }
        const bgfx::TextureFormat::Enum format = textureBlockFormat(cooked.codec);
        const uint16_t required = prepared.srgb ? BGFX_CAPS_FORMAT_TEXTURE_2D_SRGB : BGFX_CAPS_FORMAT_TEXTURE_2D;
        if ((bgfx::getCaps()->formats[format] & required) == 0)
        {
            throw std::runtime_error("The GPU cannot sample " + std::string(textureBlockCodecName(cooked.codec))
                + (prepared.srgb ? " (sRGB)" : "") + " textures, used by " + image.sourcePath
                + "; install the asset package built for this platform's texture profile");
        }
        if (cooked.width > bgfx::getCaps()->limits.maxTextureSize
            || cooked.height > bgfx::getCaps()->limits.maxTextureSize)
        {
            throw std::runtime_error("Cooked model texture exceeds the GPU size limit: " + image.sourcePath);
        }
        return prepared;
    }
    const std::optional<ImagePixelsBgra> decoded = decodeImagePixelsBgra(bytes, image.sourcePath);
    if (!decoded || decoded->width <= 0 || decoded->height <= 0
        || decoded->width > bgfx::getCaps()->limits.maxTextureSize
        || decoded->height > bgfx::getCaps()->limits.maxTextureSize)
    {
        throw std::runtime_error("Cannot upload model texture: " + image.sourcePath);
    }
    prepared.levels = prepareBgraMipChain(
        uint16_t(decoded->width), uint16_t(decoded->height), decoded->pixels, alphaCutoff, semantic);
    if (!mips)
    {
        prepared.levels.resize(1);
    }
    for (BgraMipLevel &level : prepared.levels)
    {
        for (size_t offset = 0; offset < level.pixels.size(); offset += 4)
        {
            std::swap(level.pixels[offset], level.pixels[offset + 2]);
        }
    }
    return prepared;
}

bgfx::TextureHandle uploadTexture(const PreparedModelTexture &prepared)
{
    bgfx::TextureHandle texture = BGFX_INVALID_HANDLE;
    if (prepared.cooked)
    {
        const CookedTexture &cooked = *prepared.cooked;
        texture = bgfx::createTexture2D(cooked.width, cooked.height, cooked.levels > 1, 1,
            textureBlockFormat(cooked.codec), prepared.srgb ? BGFX_TEXTURE_SRGB : BGFX_TEXTURE_NONE,
            bgfx::copy(cooked.blocks.data(), uint32_t(cooked.blocks.size())));
    }
    else
    {
        const BgraMipLevel &top = prepared.levels.front();
        texture = bgfx::createTexture2D(top.width, top.height, prepared.mips, 1, bgfx::TextureFormat::RGBA8,
            prepared.srgb ? BGFX_TEXTURE_SRGB : BGFX_TEXTURE_NONE);
        for (uint8_t index = 0; bgfx::isValid(texture) && index < prepared.levels.size(); ++index)
        {
            const BgraMipLevel &level = prepared.levels[index];
            bgfx::updateTexture2D(texture, 0, index, 0, 0, level.width, level.height,
                bgfx::copy(level.pixels.data(), uint32_t(level.pixels.size())));
        }
    }
    if (!bgfx::isValid(texture))
    {
        throw std::runtime_error("Cannot allocate model texture: " + prepared.sourcePath);
    }
    return texture;
}

// The images a material samples, in MaterialTextures order without the colour ramps (base, normal,
// metallic-roughness, region mask, burn map, emissive, static surface detail).
struct MaterialImageUse
{
    int imageIndex = -1;
    ImageMipSemantic semantic = ImageMipSemantic::Linear;
    uint8_t alphaCutoff = 0;
    bool mips = true;
};

std::array<MaterialImageUse, 7> materialImageUses(const ModelMaterial &material)
{
    const uint8_t cutoff = material.alphaMode == ModelAlphaMode::Mask
        ? uint8_t(std::clamp(std::ceil(material.alphaCutoff * 255 / std::max(material.baseColor[3], 1.0e-6f)),
            1.0f, 255.0f)) : 0;
    return {{
        {material.imageIndex, ImageMipSemantic::Srgb, cutoff, samplerUsesMips(material.baseSampler)},
        {material.normalImageIndex, ImageMipSemantic::Normal, 0, samplerUsesMips(material.normalSampler)},
        {material.metallicRoughnessImageIndex, ImageMipSemantic::Linear, 0,
            samplerUsesMips(material.metallicRoughnessSampler)},
        {material.regionMaskImageIndex, ImageMipSemantic::Linear, 0, samplerUsesMips(material.regionMaskSampler)},
        {material.burnMapImageIndex, ImageMipSemantic::Linear, 0, samplerUsesMips(material.burnMapSampler)},
        {material.emissiveImageIndex, ImageMipSemantic::Srgb, 0, samplerUsesMips(material.emissiveSampler)},
        {material.detailStrength > 0.0f ? material.detailImageIndex : -1, ImageMipSemantic::Linear, 0, true},
    }};
}

// Models share textures: a file is keyed by its path (cooked textures are named by their content), an embedded image
// by its bytes.
uint64_t sharedTextureKey(const ModelImage &image, const MaterialImageUse &use)
{
    const std::string_view bytes = image.pFileSystem != nullptr ? std::string_view(image.sourcePath)
        : std::string_view(reinterpret_cast<const char *>(image.bytes.data()), image.bytes.size());
    return (std::hash<std::string_view>()(bytes) ^ (uint64_t(bytes.size()) * 0x9e3779b97f4a7c15ull))
        + (uint64_t(use.semantic) << 56) + (uint64_t(use.alphaCutoff) << 48) + (use.mips ? 1ull << 47 : 0) + 1;
}

// One row per colour region (mask channel order), 16 stops, sRGB-encoded so the sampler decodes and interpolates.
bgfx::TextureHandle createRampTexture(const std::vector<ModelColorRamp> &ramps)
{
    if (ramps.empty())
    {
        return BGFX_INVALID_HANDLE;
    }
    std::vector<uint8_t> pixels(ModelColorRampStops * ModelMaxColorRegions * 4, 255);
    for (size_t region = 0; region < ramps.size() && region < ModelMaxColorRegions; ++region)
    {
        for (size_t stop = 0; stop < ModelColorRampStops; ++stop)
        {
            uint8_t *pPixel = &pixels[(region * ModelColorRampStops + stop) * 4];
            for (size_t channel = 0; channel < 3; ++channel)
            {
                const float encoded = linearToSrgb(ramps[region].colors[stop][channel]);
                pPixel[channel] = uint8_t(std::lround(std::clamp(encoded, 0.0f, 1.0f) * 255.0f));
            }
        }
    }
    return bgfx::createTexture2D(uint16_t(ModelColorRampStops), uint16_t(ModelMaxColorRegions), false, 1,
        bgfx::TextureFormat::RGBA8, BGFX_TEXTURE_SRGB, bgfx::copy(pixels.data(), uint32_t(pixels.size())));
}

bgfx::TextureHandle createRampTexture(const ModelMaterial &material)
{
    const bgfx::TextureHandle texture = createRampTexture(material.regionRamps);
    if (!material.regionRamps.empty() && !bgfx::isValid(texture))
    {
        throw std::runtime_error("Cannot allocate model colour ramps: " + material.name);
    }
    return texture;
}

// A recolour as the key of its ramp textures: its display colour in eight bits a channel.
uint32_t regionRecolorKey(const std::array<float, 3> &srgbColor)
{
    const auto channel = [](float value)
    {
        return uint32_t(std::lround(std::clamp(value, 0.0f, 1.0f) * 255.0f));
    };
    return channel(srgbColor[0]) | (channel(srgbColor[1]) << 8) | (channel(srgbColor[2]) << 16);
}

uint64_t cullState(const ModelMaterial &material, const ModelMatrix &matrix)
{
    if (material.doubleSided)
    {
        return 0;
    }
    return determinant3x3(matrix) < 0.0f ? BGFX_STATE_CULL_CCW : BGFX_STATE_CULL_CW;
}

// Static placement instance data: three affine matrix rows, then light, then point light and LOD crossfade.
constexpr uint16_t StaticInstanceStride = 5 * 4 * sizeof(float);
// Instanced skinned creature: ambient light and sun visibility, then the joint palette row (w).
constexpr uint16_t SkinnedInstanceStride = 2 * 4 * sizeof(float);

// u_modelEnvironment: sky reflection colour (the ambient light times the environment scale) and the cube's last mip.
// u_modelLighting[3].w: the point light count, negative when the lights add only their specular highlight.
float modelPointCountUniform(const ModelRenderLighting &lighting)
{
    const float count = float(std::min(lighting.pointCount, 12u));
    return lighting.pointSpecularOnly ? -count : count;
}

// u_modelLighting[1].w: 0 linear lighting, 1 display-space lighting, 2 fixed-function (MM9) lighting.
float modelLightingModeUniform(const ModelRenderLighting &lighting)
{
    return lighting.fixedFunctionLighting ? 2.0f : lighting.displaySpaceLighting ? 1.0f : 0.0f;
}

// u_modelLighting[0].w: the sun strength, or with fixed-function lighting (which has no sun) the point light scale.
float modelSunOrPointScaleUniform(const ModelRenderLighting &lighting, float sun)
{
    return lighting.fixedFunctionLighting ? lighting.fixedPointScale : sun;
}

std::array<float, 4> modelEnvironmentUniform(const ModelRenderLighting &lighting, float maxLod)
{
    std::array<float, 4> environment = {0, 0, 0, maxLod};
    for (size_t channel = 0; channel < 3; ++channel)
    {
        environment[channel] = lighting.ambientColor[channel] * lighting.ambient * lighting.environmentScale[channel];
    }
    return environment;
}

// Lighting that instanced skinned draws share; the rest (ambient light and sun visibility) is per instance.
bool sameSharedLighting(const ModelRenderLighting &left, const ModelRenderLighting &right)
{
    return left.lightDirection == right.lightDirection && left.directColor == right.directColor
        && left.environmentScale == right.environmentScale
        && left.displaySpaceLighting == right.displaySpaceLighting && left.keyDirection == right.keyDirection
        && left.keyFraction == right.keyFraction && left.pLightGrid == right.pLightGrid
        && left.pointSpecularOnly == right.pointSpecularOnly
        && left.fixedFunctionLighting == right.fixedFunctionLighting && left.fixedPointScale == right.fixedPointScale;
}

// u_modelPbr.w: the specular scale, negated when the metallic-roughness red channel masks it per texel.
// u_modelEdge.z: where specular occlusion comes from (0 none, 1 metallic-roughness red, 2 COLOR_0); w its reference.
float modelSpecularOcclusionSource(const ModelMaterial &material)
{
    switch (material.specularOcclusion)
    {
        case ModelMaterial::SpecularOcclusion::Orm:
            return 1.0f;
        case ModelMaterial::SpecularOcclusion::Color0:
            return 2.0f;
        case ModelMaterial::SpecularOcclusion::None:
            break;
    }
    return 0.0f;
}

float modelSpecularUniform(const ModelMaterial &material)
{
    return material.specularMask ? -material.specular : material.specular;
}

float matrixScale(const ModelMatrix &matrix)
{
    return std::sqrt(matrix[0] * matrix[0] + matrix[1] * matrix[1] + matrix[2] * matrix[2]);
}

ModelBounds transformedBounds(const ModelBounds &bounds, const ModelMatrix &matrix)
{
    ModelBounds result;
    if (!bounds.valid)
    {
        return result;
    }
    for (uint32_t corner = 0; corner < 8; ++corner)
    {
        const std::array<float, 3> point = transformPoint(matrix, {
            (corner & 1) != 0 ? bounds.max[0] : bounds.min[0],
            (corner & 2) != 0 ? bounds.max[1] : bounds.min[1],
            (corner & 4) != 0 ? bounds.max[2] : bounds.min[2]});
        for (size_t axis = 0; axis < 3; ++axis)
        {
            result.min[axis] = result.valid ? std::min(result.min[axis], point[axis]) : point[axis];
            result.max[axis] = result.valid ? std::max(result.max[axis], point[axis]) : point[axis];
        }
        result.valid = true;
    }
    return result;
}

}

std::array<float, 3> spriteKeyLightDirection(const std::array<float, 3> &viewForward)
{
    // left = up x forward, then forward * -0.55 + left * 0.45 + up * 0.7.
    const float leftLength = std::hypot(viewForward[0], viewForward[1]);
    const float leftX = leftLength > 0.0f ? -viewForward[1] / leftLength : 0.0f;
    const float leftY = leftLength > 0.0f ? viewForward[0] / leftLength : 0.0f;
    const std::array<float, 3> key = {-0.55f * viewForward[0] + 0.45f * leftX,
        -0.55f * viewForward[1] + 0.45f * leftY, -0.55f * viewForward[2] + 0.7f};
    const float length = std::sqrt(key[0] * key[0] + key[1] * key[1] + key[2] * key[2]);
    return {key[0] / length, key[1] / length, key[2] / length};
}

struct ModelRenderer::Draw
{
    const PrimitiveResources *pPrimitive = nullptr;
    const AssetResources *pResources = nullptr;
    const ModelMaterial *pMaterial = nullptr;
    int materialIndex = -1;
    ModelMatrix matrix = {};
    const ModelMatrix *pCullMatrix = nullptr;
    const std::vector<ModelVertex> *pVertices = nullptr;
    uint64_t deformationRevision = 0;
    const ModelSkin *pSkin = nullptr;
    const ModelPose *pPose = nullptr;
    const ModelRenderLighting *pLighting = nullptr;
    uint32_t outlineColorAbgr = 0;
    float distanceSquared = 0.0f;
    ModelInstanceHandle instance;
    // Creature hit flash (ModelInstanceSystem::hitFlash), carried in u_modelEdge.y.
    float hitFlash = 0.0f;
    bool infected = false;
    // Creature emission multiplier (ModelInstanceSystem::emissionMultiplier).
    float emissionMultiplier = 1.0f;
    // The colour the instance's colour regions are turned to (ModelInstanceSystem::regionRecolor), null for none.
    const std::array<float, 3> *pRegionRecolor = nullptr;
    // The instance's burn (ModelInstanceSystem::burn), null when whole.
    const ModelBurn *pBurn = nullptr;
    // The instance's energy shield shell (ModelInstanceSystem::shieldShell), null without one.
    const ModelShieldShell *pShield = nullptr;
};

ModelBounds ModelStaticGroup::placementBounds(const ModelStaticPlacement &placement) const
{
    if (asset == nullptr)
    {
        return {};
    }
    float wind = 0.0f;
    for (const ModelMaterial &material : asset->materials)
    {
        wind = std::max(wind, material.wind);
    }
    ModelBounds placed = transformedBounds(asset->staticBounds, placement.matrix);
    const float sway = wind * matrixScale(placement.matrix);
    for (size_t axis = 0; axis < 2; ++axis)
    {
        placed.min[axis] -= sway;
        placed.max[axis] += sway;
    }
    return placed;
}

bool ModelRenderer::bindGeometry(const Draw &draw)
{
    bgfx::setTransform(draw.matrix.data());
    bindSkin(draw);
    if (draw.pSkin != nullptr)
    {
        bgfx::setVertexBuffer(0, draw.pPrimitive->skinnedVertexBuffer);
    }
    else if (draw.pVertices != nullptr)
    {
        const uint32_t count = uint32_t(draw.pVertices->size());
        if (count == 0)
        {
            return false;
        }
        DeformedBuffer &buffer = m_deformedVertexBuffers[draw.pVertices];
        if (buffer.owner != draw.instance || buffer.count != count)
        {
            if (bgfx::isValid(buffer.handle))
            {
                bgfx::destroy(buffer.handle);
            }
            buffer = {draw.instance, bgfx::createDynamicVertexBuffer(count, modelVertexLayout()), count, 0};
        }
        if (!bgfx::isValid(buffer.handle))
        {
            throw std::runtime_error("Cannot allocate animated model vertex buffer");
        }
        if (buffer.revision != draw.deformationRevision)
        {
            bgfx::update(buffer.handle, 0, bgfx::copy(draw.pVertices->data(), count * sizeof(ModelVertex)));
            buffer.revision = draw.deformationRevision;
        }
        bgfx::setVertexBuffer(0, buffer.handle);
    }
    else
    {
        bgfx::setVertexBuffer(0, draw.pPrimitive->vertexBuffer);
    }
    bgfx::setIndexBuffer(draw.pPrimitive->indexBuffer, 0, draw.pPrimitive->indexCount);
    return true;
}

uint32_t ModelRenderer::jointPaletteRow(const Draw &draw)
{
    constexpr uint32_t JointsPerRow = 128;
    constexpr uint16_t PaletteWidth = JointsPerRow * 4;
    const ModelSkin &skin = *draw.pSkin;
    const uint32_t count = uint32_t(skin.joints.size());
    if (count == 0)
    {
        throw std::runtime_error("Skinned model has no joints");
    }
    const uint32_t rows = (count + JointsPerRow - 1) / JointsPerRow;
    JointSlot &slot = m_jointSlots[draw.pCullMatrix];
    if (slot.owner != draw.instance || slot.rows != rows)
    {
        releaseJointRows(slot.row, slot.rows);
        slot = {draw.instance};
    }
    if (slot.rows == 0)
    {
        // First fit; a full palette doubles. Rows other skins already used this frame stay valid: bgfx destroys the
        // old texture only after the frame, and every slot re-uploads into the new one.
        uint32_t row = 0;
        while (row + rows <= m_jointRowsUsed.size()
            && std::find(m_jointRowsUsed.begin() + row, m_jointRowsUsed.begin() + row + rows, 1)
                != m_jointRowsUsed.begin() + row + rows)
        {
            ++row;
        }
        if (row + rows > m_jointRowsUsed.size())
        {
            // The search stops short of the end for multi-row skins without checking that start: the grown rows
            // continue only the free run at the old end, never a row another skin uses.
            row = uint32_t(m_jointRowsUsed.size());
            while (row > 0 && m_jointRowsUsed[row - 1] == 0)
            {
                --row;
            }
            const uint32_t limit = bgfx::getCaps()->limits.maxTextureSize;
            uint32_t height = std::max<uint32_t>(64, uint32_t(m_jointRowsUsed.size()));
            while (height < row + rows)
            {
                height *= 2;
            }
            if (height > limit || PaletteWidth > limit
                || !bgfx::isTextureValid(0, false, 1, bgfx::TextureFormat::RGBA32F,
                    BGFX_SAMPLER_POINT | BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP))
            {
                throw std::runtime_error("GPU cannot hold the model joint palette");
            }
            if (bgfx::isValid(m_jointPalette))
            {
                bgfx::destroy(m_jointPalette);
            }
            m_jointPalette = bgfx::createTexture2D(PaletteWidth, uint16_t(height), false, 1,
                bgfx::TextureFormat::RGBA32F, BGFX_SAMPLER_POINT | BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP);
            if (!bgfx::isValid(m_jointPalette))
            {
                throw std::runtime_error("Cannot allocate model joint palette");
            }
            m_jointRowsUsed.resize(height, 0);
            ++m_jointPaletteGeneration;
            for (auto &[pMatrix, other] : m_jointSlots)
            {
                other.revision = 0;
            }
        }
        std::fill_n(m_jointRowsUsed.begin() + row, rows, 1);
        slot.row = row;
        slot.rows = rows;
        slot.revision = 0;
    }
    if (slot.revision != draw.pPose->matrixRevision || slot.revision == 0)
    {
        // Written straight into bgfx-owned memory: no per-frame allocation or extra copy.
        const uint16_t width = rows == 1 ? uint16_t(count * 4) : PaletteWidth;
        const bgfx::Memory *pMemory = bgfx::alloc(uint32_t(width) * rows * 4 * sizeof(float));
        std::fill_n(pMemory->data, pMemory->size, uint8_t(0));
        ModelMatrix *pMatrices = reinterpret_cast<ModelMatrix *>(pMemory->data);
        for (size_t index = 0; index < count; ++index)
        {
            pMatrices[index] = multiplyModelMatrices(
                draw.pPose->globalMatrices[skin.joints[index]], skin.inverseBindMatrices[index]);
        }
        bgfx::updateTexture2D(m_jointPalette, 0, 0, 0, uint16_t(slot.row), width, uint16_t(rows), pMemory);
        slot.revision = draw.pPose->matrixRevision;
    }
    return slot.row;
}

void ModelRenderer::releaseJointRows(uint32_t row, uint32_t rows)
{
    if (rows != 0 && row + rows <= m_jointRowsUsed.size())
    {
        std::fill_n(m_jointRowsUsed.begin() + row, rows, 0);
    }
}

uint64_t ModelRenderer::colorCullState(const ModelMaterial &material, const ModelMatrix &matrix) const
{
    return m_reflectionPass ? 0 : cullState(material, matrix);
}

bool ModelRenderer::drawsContour(const ModelMaterial &material) const
{
    return m_creatureContour && material.edgeDarkening > 0.0f && material.alphaMode != ModelAlphaMode::Blend && !m_reflectionPass;
}

void ModelRenderer::submitContour(uint16_t viewId, bgfx::ProgramHandle program, const ModelMatrix &cullMatrix)
{
    const float contour[4] = {CreatureContourDarkness, CreatureContourPixels, 0.0f, 3.0f};
    const float noOutline[4] = {};
    bgfx::setUniform(m_outlineUniformHandle, contour);
    // Back faces only (the hull's far side), with depth: the body in front hides all but the rim.
    bgfx::setState(OpaqueState | (determinant3x3(cullMatrix) < 0 ? BGFX_STATE_CULL_CW : BGFX_STATE_CULL_CCW));
    bgfx::submit(viewId, program);
    bgfx::setUniform(m_outlineUniformHandle, noOutline);
}

void ModelRenderer::bindSkin(const Draw &draw)
{
    float params[4] = {};
    if (draw.pSkin != nullptr)
    {
        params[2] = float(jointPaletteRow(draw));
        params[0] = 1;
        params[1] = 1.0f / float(m_jointRowsUsed.size());
        bgfx::setTexture(5, m_skinSamplerHandle, m_jointPalette);
    }
    else
    {
        bgfx::setTexture(5, m_skinSamplerHandle, m_whiteTextureHandle);
    }
    bgfx::setUniform(m_skinParamsHandle, params);
    bindTextureScroll(*draw.pMaterial);
}

void ModelRenderer::bindTextureScroll(const ModelMaterial &material)
{
    // Wrapped to one texture period (repeat sampling), so a long session keeps its precision.
    const float u = material.uvScroll[0] * m_creatureTimeSeconds;
    const float v = material.uvScroll[1] * m_creatureTimeSeconds;
    float scroll[4] = {u - std::floor(u), v - std::floor(v), 0.0f, 0.0f};
    // A flipbook (openyamm_flipbook [columns, rows, frames per second]) shows one cell of its grid, the frame at the
    // creature clock, every creature of the material in step (MM9's .spr skins: the Nettle Spore): the shaders map
    // texture coordinates to uv x zw + xy (zw 0: whole texture).
    if (material.flipbook[2] > 0.0f && material.flipbook[0] >= 1.0f && material.flipbook[1] >= 1.0f)
    {
        const float columns = material.flipbook[0];
        const float rows = material.flipbook[1];
        const float frame = std::fmod(std::floor(m_creatureTimeSeconds * material.flipbook[2]), columns * rows);
        const float column = std::fmod(frame, columns);
        const float row = std::floor(frame / columns);
        scroll[0] = (column + scroll[0]) / columns;
        scroll[1] = (row + scroll[1]) / rows;
        scroll[2] = 1.0f / columns;
        scroll[3] = 1.0f / rows;
    }
    bgfx::setUniform(m_scrollUniformHandle, scroll);
}

void ModelRenderer::submit(const Draw &draw, uint16_t viewId, const ModelRenderLighting &lighting, OpaquePass pass)
{
    if (!bindGeometry(draw))
    {
        return;
    }
    const ModelMaterial &material = *draw.pMaterial;
    if (pass == OpaquePass::Depth)
    {
        // Only the base texture's alpha test runs: no lighting uniforms or other textures.
        bindStaticMaterial(*draw.pResources, material, draw.materialIndex, 0.0f, true);
        bgfx::setUniform(m_outlineUniformHandle, DepthOnlyOutline);
        bgfx::setState(DepthPrepassState | colorCullState(material, *draw.pCullMatrix));
        bgfx::submit(viewId, m_programHandle);
        return;
    }
    const float materialValues[8] = {
        material.baseColor[0], material.baseColor[1], material.baseColor[2], material.baseColor[3],
        material.alphaCutoff,
        material.alphaMode == ModelAlphaMode::Mask ? 1.0f : 0.0f,
        material.unlit ? 1.0f : 0.0f,
        material.doubleSided ? 1.0f : 0.0f,
    };
    const float lightingValues[16] = {
        lighting.lightDirection[0], lighting.lightDirection[1], lighting.lightDirection[2],
        modelSunOrPointScaleUniform(lighting, lighting.direct),
        lighting.directColor[0], lighting.directColor[1], lighting.directColor[2],
        modelLightingModeUniform(lighting),
        lighting.ambientColor[0], lighting.ambientColor[1], lighting.ambientColor[2], lighting.ambient,
        lighting.keyDirection[0] * lighting.keyFraction, lighting.keyDirection[1] * lighting.keyFraction,
        lighting.keyDirection[2] * lighting.keyFraction, modelPointCountUniform(lighting),
    };
    const ModelMatrix transformedNormals = modelNormalMatrix(draw.matrix);
    AssetResources::MaterialTextures textures;
    if (draw.materialIndex >= 0)
    {
        textures = draw.pResources->materialTextures[draw.materialIndex];
        if (draw.pRegionRecolor != nullptr && bgfx::isValid(textures.regionRamps))
        {
            textures.regionRamps =
                recoloredRampTexture(*draw.pResources, draw.materialIndex, material, *draw.pRegionRecolor);
        }
    }
    const bgfx::TextureHandle texture = bgfx::isValid(textures.base) ? textures.base : m_whiteTextureHandle;

    bgfx::setTexture(0, m_textureSamplerHandle, texture, samplerFlags(material.baseSampler));
    const bool hasNormal = bgfx::isValid(textures.normal);
    // Single draws are creatures (skinned or morphing): their pulse scales the emission here.
    const std::array<float, 4> surface = surfaceUniform(material, textures,
        modelCreaturePulse(material, m_creatureTimeSeconds) * draw.emissionMultiplier);
    const float pbr[4] = {material.metallic, material.roughness, material.translucency, modelSpecularUniform(material)};
    bgfx::setTexture(1, m_normalSamplerHandle, hasNormal ? textures.normal : m_whiteTextureHandle,
        samplerFlags(material.normalSampler));
    bgfx::setTexture(2, m_metallicRoughnessSamplerHandle,
        bgfx::isValid(textures.metallicRoughness) ? textures.metallicRoughness : m_whiteTextureHandle,
        samplerFlags(material.metallicRoughnessSampler));
    // Model uniforms persist between draws and the main/transparent views are sequential, so the next draw of the
    // same instance in the same view (e.g. a second material) keeps the instance's lighting uniforms.
    const bool sameInstance = m_lastSubmit.viewId == viewId && m_lastSubmit.instance == draw.instance
        && m_lastSubmit.pLighting == &lighting;
    m_lastSubmit = {viewId, draw.instance, &lighting};
    bgfx::setUniform(m_pbrUniformHandle, pbr);
    if (!sameInstance)
    {
        // The shader reads only the first pointCount entries.
        const uint16_t pointCount = uint16_t(std::clamp(lighting.pointCount, 1u, 12u));
        bgfx::setUniform(m_pointPositionsUniformHandle, lighting.pointPositions.data(), pointCount);
        bgfx::setUniform(m_pointColorsUniformHandle, lighting.pointColors.data(), pointCount);
        bgfx::setUniform(m_lightingUniformHandle, lightingValues, 4);
        bgfx::setUniform(m_normalMatrixUniformHandle, transformedNormals.data());
        const std::array<float, 4> environment = modelEnvironmentUniform(lighting, m_environmentMaxLod);
        bgfx::setUniform(m_environmentUniformHandle, environment.data());
    }
    bgfx::setUniform(m_surfaceUniformHandle, surface.data());
    bgfx::setUniform(m_materialUniformHandle, materialValues, 2);
    const float edge[4] = {material.edgeDarkening, draw.hitFlash, modelSpecularOcclusionSource(material),
        material.specularOcclusionReference};
    bgfx::setUniform(m_edgeUniformHandle, edge);
    bindColorRegions(material, textures);
    bindBurn(draw.pBurn, material, textures, false, draw.infected);
    bindEmissiveTexture(material, textures);
    bgfx::setTexture(3, m_environmentSamplerHandle, m_environmentTextureHandle);
    bgfx::setTexture(4, m_environmentBrdfSamplerHandle, m_environmentBrdfTextureHandle);
    bindLightGrid(lighting);
    const float sector[4] = {float(lighting.sector), 0.0f, 0.0f, 0.0f};
    bgfx::setUniform(m_sectorUniformHandle, sector);
    if (hasSunShadows())
    {
        bindSunShadows();
    }
    const uint64_t state = material.alphaMode == ModelAlphaMode::Blend ? BlendState
        : pass == OpaquePass::AfterDepth ? PrepassedState : OpaqueState;
    if (draw.outlineColorAbgr != 0 && !m_reflectionPass)
    {
        const float outline[4] = {float(draw.outlineColorAbgr & 255) / 255,
            float((draw.outlineColorAbgr >> 8) & 255) / 255, float((draw.outlineColorAbgr >> 16) & 255) / 255, 1};
        bgfx::setUniform(m_outlineUniformHandle, outline);
        bgfx::setState((OpaqueState & ~BGFX_STATE_WRITE_Z)
            | (determinant3x3(*draw.pCullMatrix) < 0 ? BGFX_STATE_CULL_CW : BGFX_STATE_CULL_CCW));
        bgfx::submit(viewId, m_programHandle, 0, BGFX_DISCARD_NONE);
    }
    if (!sameInstance || draw.outlineColorAbgr != 0)
    {
        const float noOutline[4] = {};
        bgfx::setUniform(m_outlineUniformHandle, noOutline);
    }
    bgfx::setState(state | colorCullState(material, *draw.pCullMatrix));
    const bgfx::ProgramHandle program = colorProgram(textures, m_programHandle, m_emissivePrograms.single);
    const bool glow = creatureGlows(material, textures);
    // A burning body has no contour: the shell would outline the parts already burnt away.
    if (drawsContour(material) && draw.pBurn == nullptr)
    {
        bgfx::submit(viewId, program, 0, BGFX_DISCARD_NONE);
        if (glow)
        {
            submitCreatureGlow(program, material, *draw.pCullMatrix, true);
        }
        submitContour(viewId, program, *draw.pCullMatrix);
        return;
    }
    bgfx::submit(viewId, program, 0, glow ? BGFX_DISCARD_NONE : BGFX_DISCARD_ALL);
    if (glow)
    {
        submitCreatureGlow(program, material, *draw.pCullMatrix, false);
    }
}

// A renderer without a loader (terrain bushes) draws emissive textures without emission.
bool ModelRenderer::ensureEmissivePrograms()
{
    if (!m_emissiveProgramsAttempted && m_emissiveProgramLoader)
    {
        m_emissiveProgramsAttempted = true;
        ModelEmissivePrograms programs = m_emissiveProgramLoader();
        // Each colour program this renderer draws with needs its variant.
        const bool complete = bgfx::isValid(programs.single)
            && (!bgfx::isValid(m_skinnedInstancedProgramHandle) || bgfx::isValid(programs.skinnedInstanced))
            && (!bgfx::isValid(m_staticProgramHandle) || bgfx::isValid(programs.staticInstanced));
        if (complete && !bgfx::isValid(m_emissiveSamplerHandle))
        {
            m_emissiveSamplerHandle = bgfx::createUniform("s_modelEmissive", bgfx::UniformType::Sampler);
        }
        if (!complete || !bgfx::isValid(m_emissiveSamplerHandle))
        {
            for (const bgfx::ProgramHandle handle : {programs.single, programs.skinnedInstanced,
                     programs.staticInstanced})
            {
                if (bgfx::isValid(handle))
                {
                    bgfx::destroy(handle);
                }
            }
            programs = {};
        }
        m_emissivePrograms = programs;
    }
    if (m_emissiveProgramLoader && !bgfx::isValid(m_emissivePrograms.single))
    {
        throw std::runtime_error("Cannot load the emissive model programs (fs_model_emissive)");
    }
    return bgfx::isValid(m_emissivePrograms.single);
}

void ModelRenderer::ensureStaticDetailProgram()
{
    if (!m_staticDetailProgramLoader)
    {
        throw std::runtime_error("No static model surface detail shader loader");
    }
    if (!bgfx::isValid(m_detailSamplerHandle))
    {
        m_detailSamplerHandle = bgfx::createUniform("s_modelSurfaceDetail", bgfx::UniformType::Sampler);
    }
    if (!bgfx::isValid(m_detailUniformHandle))
    {
        m_detailUniformHandle = bgfx::createUniform("u_modelDetail", bgfx::UniformType::Vec4);
    }
    if (!bgfx::isValid(m_emissiveSamplerHandle))
    {
        m_emissiveSamplerHandle = bgfx::createUniform("s_modelEmissive", bgfx::UniformType::Sampler);
    }
    if (!bgfx::isValid(m_detailSamplerHandle) || !bgfx::isValid(m_detailUniformHandle)
        || !bgfx::isValid(m_emissiveSamplerHandle))
    {
        throw std::runtime_error("Cannot allocate static model surface detail uniforms");
    }
    m_staticDetailProgram = m_staticDetailProgramLoader();
    if (!bgfx::isValid(m_staticDetailProgram))
    {
        throw std::runtime_error("Cannot load the static model surface detail program (fs_model_detail)");
    }
}

std::array<float, 4> ModelRenderer::surfaceUniform(const ModelMaterial &material,
    const AssetResources::MaterialTextures &textures, float emissionScale) const
{
    // An emissive texture without its program would light the whole material with the factor: no emission instead.
    const float emission = material.emissiveImageIndex >= 0 && !bgfx::isValid(textures.emissive) ? 0.0f
        : emissionScale;
    return {material.emissive[0] * emission, material.emissive[1] * emission, material.emissive[2] * emission,
        bgfx::isValid(textures.normal) ? material.normalScale : -1.0f};
}

bgfx::ProgramHandle ModelRenderer::colorProgram(const AssetResources::MaterialTextures &textures,
    bgfx::ProgramHandle program, bgfx::ProgramHandle emissiveProgram) const
{
    return bgfx::isValid(textures.emissive) && bgfx::isValid(emissiveProgram) ? emissiveProgram : program;
}

void ModelRenderer::bindEmissiveTexture(const ModelMaterial &material,
    const AssetResources::MaterialTextures &textures) const
{
    // Only the emissive programs sample stage 7: other draws bind nothing there.
    if (bgfx::isValid(textures.emissive))
    {
        bgfx::setTexture(7, m_emissiveSamplerHandle, textures.emissive, samplerFlags(material.emissiveSampler));
    }
}

bool ModelRenderer::creatureGlows(const ModelMaterial &material,
    const AssetResources::MaterialTextures &textures) const
{
    return m_glowView != UINT16_MAX && !m_reflectionPass && !m_portraitPass && material.bloom
        && (material.emissive[0] > 0.0f || material.emissive[1] > 0.0f || material.emissive[2] > 0.0f)
        && (material.emissiveImageIndex < 0 || bgfx::isValid(textures.emissive));
}

void ModelRenderer::submitCreatureGlow(bgfx::ProgramHandle program, const ModelMaterial &material,
    const ModelMatrix &cullMatrix, bool keepBindings)
{
    // As the static emitters (submitStatic): the same draw again into the glow view over the world depth, writing
    // only its emission (fs_model's glow output, fogged).
    const float glow[4] = {1.0f, 0.0f, 0.0f, 0.0f};
    bgfx::setUniform(m_glowUniformHandle, glow);
    bgfx::setState(GlowEmissionState | colorCullState(material, cullMatrix));
    bgfx::submit(m_glowView, program, 0, keepBindings ? BGFX_DISCARD_NONE : BGFX_DISCARD_ALL);
    m_glowDrawn = true;
    const float noGlow[4] = {};
    bgfx::setUniform(m_glowUniformHandle, noGlow);
}

bool ModelRenderer::ensureShieldShellProgram()
{
    if (!m_shieldShellProgramAttempted)
    {
        m_shieldShellProgramAttempted = true;
        if (m_shieldShellProgramLoader)
        {
            m_shieldShellProgram = m_shieldShellProgramLoader();
        }
        if (bgfx::isValid(m_shieldShellProgram))
        {
            m_shieldShellUniformHandle = bgfx::createUniform("u_shieldShell", bgfx::UniformType::Vec4, 8);
        }
    }
    return bgfx::isValid(m_shieldShellProgram) && bgfx::isValid(m_shieldShellUniformHandle);
}

void ModelRenderer::submitShieldShell(const Draw &draw, uint16_t viewId, const std::array<float, 3> &cameraPosition)
{
    const ModelShieldShell &shell = *draw.pShield;
    std::array<std::array<float, 4>, 8> values = {};
    values[0] = {shell.color[0], shell.color[1], shell.color[2], shell.strength};
    values[1] = {shell.seconds, shell.breakSeconds, shell.raiseSeconds, shell.fraction};
    values[2] = {shell.footZ, shell.bodyHeight, 0.0f, shell.thickness};
    values[3] = {cameraPosition[0], cameraPosition[1], cameraPosition[2], 0.0f};
    for (size_t hit = 0; hit < ModelShieldShell::MaxHits; ++hit)
    {
        values[4 + hit] = shell.hits[hit];
    }
    // Additive over the scene, depth-tested without depth writes and with both faces, like the ward dome.
    constexpr uint64_t ShellState = BGFX_STATE_WRITE_RGB | BGFX_STATE_DEPTH_TEST_LEQUAL | BGFX_STATE_BLEND_ADD
        | BGFX_STATE_MSAA;
    const bool glow = m_glowView != UINT16_MAX && !m_portraitPass;
    if (!bindGeometry(draw))
    {
        return;
    }
    bgfx::setUniform(m_shieldShellUniformHandle, values.data(), 8);
    bgfx::setState(ShellState);
    bgfx::submit(viewId, m_shieldShellProgram, 0, glow ? BGFX_DISCARD_NONE : BGFX_DISCARD_ALL);
    if (glow)
    {
        // The same shell into the bloom view at a share of its brightness, so it blooms with the other emitters.
        values[2][2] = 0.45f;
        bgfx::setUniform(m_shieldShellUniformHandle, values.data(), 8);
        bgfx::setState(ShellState);
        bgfx::submit(m_glowView, m_shieldShellProgram);
        m_glowDrawn = true;
    }
    m_lastSubmit = {};
}

void ModelRenderer::submitBurnFire(const Draw &draw, uint16_t viewId)
{
    if (!bindGeometry(draw))
    {
        return;
    }
    AssetResources::MaterialTextures textures;
    if (draw.materialIndex >= 0)
    {
        textures = draw.pResources->materialTextures[draw.materialIndex];
    }
    const float noOutline[4] = {};
    bgfx::setUniform(m_outlineUniformHandle, noOutline);
    bindBurn(draw.pBurn, *draw.pMaterial, textures, true);
    bgfx::setState(BurnFireState);
    bgfx::submit(viewId, m_programHandle);
    m_lastSubmit = {};
}

std::vector<ModelRenderer::SkinnedRun> ModelRenderer::prepareInstancedSkinned(const std::vector<Draw> &draws,
    std::vector<Draw> &leftover)
{
    // One run per primitive, material and winding; inside a run the creatures stay in front-to-back order.
    std::vector<uint32_t> order(draws.size());
    for (uint32_t index = 0; index < order.size(); ++index)
    {
        order[index] = index;
    }
    const auto mirrored = [](const Draw &draw)
    {
        return determinant3x3(*draw.pCullMatrix) < 0;
    };
    const auto runKey = [&](uint32_t index)
    {
        const Draw &draw = draws[index];
        return std::make_tuple(draw.pPrimitive, draw.materialIndex, mirrored(draw));
    };
    std::stable_sort(order.begin(), order.end(), [&](uint32_t left, uint32_t right)
    {
        return runKey(left) < runKey(right);
    });
    std::vector<SkinnedRun> runs;
    for (size_t first = 0; first < order.size();)
    {
        size_t end = first + 1;
        while (end < order.size() && runKey(order[end]) == runKey(order[first]))
        {
            ++end;
        }
        const uint32_t count = uint32_t(end - first);
        if (bgfx::getAvailInstanceDataBuffer(count, SkinnedInstanceStride) < count)
        {
            for (size_t slot = first; slot < end; ++slot)
            {
                leftover.push_back(draws[order[slot]]);
            }
            first = end;
            continue;
        }
        SkinnedRun &run = runs.emplace_back();
        run.pDraw = &draws[order[first]];
        bgfx::allocInstanceDataBuffer(&run.buffer, count, SkinnedInstanceStride);
        float *pData = reinterpret_cast<float *>(run.buffer.data);
        for (size_t slot = first; slot < end; ++slot)
        {
            const Draw &draw = draws[order[slot]];
            const ModelRenderLighting &lighting = *draw.pLighting;
            for (size_t channel = 0; channel < 3; ++channel)
            {
                pData[channel] = lighting.ambientColor[channel] * lighting.ambient;
                pData[4 + channel] = 0.0f;
            }
            pData[3] = lighting.direct;
            pData[4] = float(lighting.sector);
            // Rows were allocated for every draw before submission (render()), so this only looks the row up.
            pData[7] = float(jointPaletteRow(draw));
            pData += 8;
        }
        first = end;
    }
    return runs;
}

void ModelRenderer::submitInstancedSkinned(const std::vector<SkinnedRun> &runs, const ModelRenderLighting &shared,
    uint16_t viewId, bool depthPass)
{
    const float skin[4] = {1.0f, 1.0f / float(m_jointRowsUsed.size()), 0.0f, 0.0f};
    bgfx::setUniform(m_skinParamsHandle, skin);
    if (depthPass)
    {
        bgfx::setUniform(m_outlineUniformHandle, DepthOnlyOutline);
        for (const SkinnedRun &run : runs)
        {
            if (!run.prepassed)
            {
                continue;
            }
            const Draw &draw = *run.pDraw;
            bindStaticMaterial(*draw.pResources, *draw.pMaterial, draw.materialIndex, 0.0f, true);
            bindTextureScroll(*draw.pMaterial);
            bgfx::setTexture(5, m_skinSamplerHandle, m_jointPalette);
            bgfx::setVertexBuffer(0, draw.pPrimitive->skinnedVertexBuffer);
            bgfx::setIndexBuffer(draw.pPrimitive->indexBuffer, 0, draw.pPrimitive->indexCount);
            bgfx::setInstanceDataBuffer(&run.buffer);
            bgfx::setState(DepthPrepassState | colorCullState(*draw.pMaterial, *draw.pCullMatrix));
            bgfx::submit(viewId, m_skinnedInstancedProgramHandle);
        }
        return;
    }
    // Ambient and sun strength arrive per instance (v_color0), as on static placements.
    const float lightingValues[16] = {
        shared.lightDirection[0], shared.lightDirection[1], shared.lightDirection[2],
        modelSunOrPointScaleUniform(shared, 1.0f),
        shared.directColor[0], shared.directColor[1], shared.directColor[2],
        modelLightingModeUniform(shared),
        1.0f, 1.0f, 1.0f, 1.0f,
        shared.keyDirection[0] * shared.keyFraction, shared.keyDirection[1] * shared.keyFraction,
        shared.keyDirection[2] * shared.keyFraction, 0.0f,
    };
    const float environment[4] = {shared.environmentScale[0], shared.environmentScale[1], shared.environmentScale[2],
        m_environmentMaxLod};
    const float noOutline[4] = {};
    bgfx::setUniform(m_lightingUniformHandle, lightingValues, 4);
    bgfx::setUniform(m_environmentUniformHandle, environment);
    bgfx::setUniform(m_outlineUniformHandle, noOutline);
    for (const SkinnedRun &run : runs)
    {
        const Draw &draw = *run.pDraw;
        bindStaticMaterial(*draw.pResources, *draw.pMaterial, draw.materialIndex, 0.0f, false, nullptr,
            modelCreaturePulse(*draw.pMaterial, m_creatureTimeSeconds));
        bindTextureScroll(*draw.pMaterial);
        bgfx::setTexture(3, m_environmentSamplerHandle, m_environmentTextureHandle);
        bgfx::setTexture(4, m_environmentBrdfSamplerHandle, m_environmentBrdfTextureHandle);
        bgfx::setTexture(5, m_skinSamplerHandle, m_jointPalette);
        bindLightGrid(shared);
        if (hasSunShadows())
        {
            bindSunShadows();
        }
        bgfx::setVertexBuffer(0, draw.pPrimitive->skinnedVertexBuffer);
        bgfx::setIndexBuffer(draw.pPrimitive->indexBuffer, 0, draw.pPrimitive->indexCount);
        bgfx::setInstanceDataBuffer(&run.buffer);
        bgfx::setState((run.prepassed ? PrepassedState : OpaqueState)
            | colorCullState(*draw.pMaterial, *draw.pCullMatrix));
        AssetResources::MaterialTextures textures;
        if (draw.materialIndex >= 0)
        {
            textures = draw.pResources->materialTextures[draw.materialIndex];
        }
        const bgfx::ProgramHandle program = colorProgram(textures, m_skinnedInstancedProgramHandle,
            m_emissivePrograms.skinnedInstanced);
        const bool glow = creatureGlows(*draw.pMaterial, textures);
        if (drawsContour(*draw.pMaterial))
        {
            bgfx::submit(viewId, program, 0, BGFX_DISCARD_NONE);
            if (glow)
            {
                submitCreatureGlow(program, *draw.pMaterial, *draw.pCullMatrix, true);
            }
            submitContour(viewId, program, *draw.pCullMatrix);
        }
        else
        {
            bgfx::submit(viewId, program, 0, glow ? BGFX_DISCARD_NONE : BGFX_DISCARD_ALL);
            if (glow)
            {
                submitCreatureGlow(program, *draw.pMaterial, *draw.pCullMatrix, false);
            }
        }
    }
    m_lastSubmit = {};
}

bool ModelRenderer::motionVisible(const ModelInstanceSystem &instances, ModelInstanceHandle handle,
    const std::function<bool(const ModelBounds &)> &visibleBounds) const
{
    const ModelBounds *pMotion = instances.motionBounds(handle);
    if (!pMotion || !pMotion->valid || !visibleBounds)
    {
        return true;
    }
    if (instances.attachments(handle).empty())
    {
        return visibleBounds(*pMotion);
    }
    const auto reach = m_attachmentReach.find(handle.index);
    if (reach == m_attachmentReach.end() || reach->second.generation != handle.generation)
    {
        return true;
    }
    ModelBounds padded = *pMotion;
    for (size_t axis = 0; axis < 3; ++axis)
    {
        padded.min[axis] -= reach->second.reach;
        padded.max[axis] += reach->second.reach;
    }
    return visibleBounds(padded);
}

void ModelRenderer::collectAttachments(const ModelInstanceSystem &instances,
    const std::function<bool(const ModelBounds &)> &visibleBounds)
{
    std::vector<ModelStaticGroup> groups;
    std::vector<std::vector<ModelInstanceHandle>> owners;
    std::vector<bool> standIns;
    // The stand-in groups come first and change only with the instances' stand-in revision: unchanged, they carry
    // over whole (with their LOD state), and only the carried items are collected again.
    const bool standInsCurrent = m_pStandInInstances == &instances
        && m_standInRevision == instances.standInRevision() && m_standInGroupCount <= m_attachmentGroups.size();
    if (standInsCurrent)
    {
        groups.assign(std::make_move_iterator(m_attachmentGroups.begin()),
            std::make_move_iterator(m_attachmentGroups.begin() + ptrdiff_t(m_standInGroupCount)));
        owners.assign(std::make_move_iterator(m_attachmentOwners.begin()),
            std::make_move_iterator(m_attachmentOwners.begin() + ptrdiff_t(m_standInGroupCount)));
        standIns.assign(m_standInGroupCount, true);
    }
    const auto groupFor = [&](const std::shared_ptr<const ModelAsset> &asset, uint32_t variant, bool standIn,
        float minimumPixels)
    {
        size_t group = 0;
        while (group < groups.size()
            && (groups[group].asset != asset || groups[group].variant != variant || standIns[group] != standIn
                || groups[group].minimumPixels != minimumPixels))
        {
            ++group;
        }
        if (group == groups.size())
        {
            groups.push_back({asset, variant});
            owners.emplace_back();
            standIns.push_back(standIn);
            groups.back().minimumPixels = minimumPixels;
            if (standIn)
            {
                groups.back().lodPixels = ModelStandInLodPixels;
            }
        }
        return group;
    };
    const std::vector<ModelInstanceHandle> handles = instances.handles();
    if (!standInsCurrent)
    {
        for (const ModelInstanceHandle handle : handles)
        {
            const std::shared_ptr<const ModelAsset> &standIn = instances.staticStandIn(handle);
            const ModelTransform *pRoot = instances.rootTransform(handle);
            if (standIn == nullptr || pRoot == nullptr || !instances.isVisible(handle))
            {
                continue;
            }
            const size_t group = groupFor(standIn, instances.materialVariant(handle), true,
                instances.staticStandInMinimumPixels(handle));
            ModelStaticPlacement placement;
            placement.matrix = composeModelTransform(*pRoot);
            placement.outlineColorAbgr = instances.outlineColor(handle);
            placement.coverage = instances.coverage(handle);
            groups[group].bounds.push_back(groups[group].placementBounds(placement));
            groups[group].placements.push_back(placement);
            owners[group].push_back(handle);
        }
    }
    const size_t standInGroupCount = groups.size();
    for (const ModelInstanceHandle handle : handles)
    {
        if (!instances.isVisible(handle))
        {
            continue;
        }
        const std::vector<ModelAttachment> &attachments = instances.attachments(handle);
        if (attachments.empty())
        {
            continue;
        }
        if (visibleBounds && !motionVisible(instances, handle, visibleBounds))
        {
            continue;
        }
        float carrierReach = 0.0f;
        for (const ModelAttachment &attachment : attachments)
        {
            const ModelMatrix *pMatrix = instances.nodeMatrix(handle, attachment.nodeIndex);
            if (pMatrix == nullptr || !modelMatrixVisible(*pMatrix))
            {
                continue;
            }
            const ModelMatrix placedMatrix = attachment.placed(*pMatrix);
            const ModelBounds &local = attachment.asset->staticBounds;
            float radiusSquared = 0.0f;
            for (size_t axis = 0; axis < 3 && local.valid; ++axis)
            {
                const float extent = std::max(std::abs(local.min[axis]), std::abs(local.max[axis]));
                radiusSquared += extent * extent;
            }
            carrierReach = std::max(carrierReach, std::sqrt(radiusSquared) * matrixScale(placedMatrix));
            const size_t group = groupFor(attachment.asset, attachment.materialVariant, false, 0.0f);
            ModelStaticPlacement placement;
            placement.matrix = placedMatrix;
            placement.outlineColorAbgr = instances.outlineColor(handle);
            placement.coverage = instances.coverage(handle);
            groups[group].bounds.push_back(groups[group].placementBounds(placement));
            groups[group].placements.push_back(placement);
            owners[group].push_back(handle);
        }
        m_attachmentReach[handle.index] = {handle.generation, carrierReach};
    }
    // Each carrier keeps its LOD hysteresis and crossfade from the previous frame's placement (carried-over stand-in
    // groups still have theirs).
    for (size_t group = standInsCurrent ? standInGroupCount : 0; group < groups.size(); ++group)
    {
        groups[group].lodLevels.resize(groups[group].placements.size());
        groups[group].fades.resize(groups[group].placements.size());
        for (size_t previous = standInsCurrent ? m_standInGroupCount : 0; previous < m_attachmentGroups.size();
             ++previous)
        {
            const ModelStaticGroup &old = m_attachmentGroups[previous];
            if (old.asset != groups[group].asset || old.variant != groups[group].variant)
            {
                continue;
            }
            std::unordered_map<uint32_t, size_t> oldSlots;
            for (size_t slot = 0; slot < m_attachmentOwners[previous].size() && slot < old.lodLevels.size(); ++slot)
            {
                const ModelInstanceHandle owner = m_attachmentOwners[previous][slot];
                oldSlots[owner.index] = slot;
            }
            for (size_t slot = 0; slot < owners[group].size(); ++slot)
            {
                const auto found = oldSlots.find(owners[group][slot].index);
                if (found != oldSlots.end() && m_attachmentOwners[previous][found->second] == owners[group][slot])
                {
                    groups[group].lodLevels[slot] = old.lodLevels[found->second];
                    if (found->second < old.fades.size())
                    {
                        groups[group].fades[slot] = old.fades[found->second];
                    }
                }
            }
        }
    }
    m_attachmentGroups = std::move(groups);
    m_attachmentOwners = std::move(owners);
    m_attachmentStandIns = std::move(standIns);
    m_pStandInInstances = &instances;
    m_standInRevision = instances.standInRevision();
    m_standInGroupCount = standInGroupCount;
}

std::vector<ModelRenderer::StaticBatch> ModelRenderer::collectStaticBatches(
    const std::vector<ModelStaticGroup> &groups, const std::function<bool(const ModelBounds &)> &visibleBounds,
    const ModelLodView &view, float timeSeconds)
{
    std::vector<StaticBatch> batches;
    const bool shadow = view.shadowCascade >= 0;
    const size_t slot = shadow ? size_t(1 + view.shadowCascade) : 0;
    for (const ModelStaticGroup &group : groups)
    {
        const AssetResources *pResources = prepare(group.asset);
        if (pResources == nullptr || group.bounds.size() != group.placements.size())
        {
            continue;
        }
        group.lodLevels.resize(group.placements.size());
        group.fades.resize(group.placements.size());
        const ModelAsset &asset = *group.asset;
        for (uint32_t nodeIndex = 0; nodeIndex < asset.nodes.size(); ++nodeIndex)
        {
            const ModelNode &node = asset.nodes[nodeIndex];
            if (node.meshIndex < 0 || node.skinIndex >= 0 || size_t(node.meshIndex) >= pResources->meshes.size())
            {
                continue;
            }
            const ModelMesh &base = asset.meshes[node.meshIndex];
            const uint32_t count = uint32_t(base.lodMeshes.size() + 1);
            const size_t first = batches.size();
            for (uint32_t level = 0; level < count; ++level)
            {
                batches.push_back({&group, pResources, nodeIndex,
                    level == 0 ? uint32_t(node.meshIndex) : base.lodMeshes[level - 1], level, {}, {}});
            }
            for (uint32_t index = 0; index < group.placements.size(); ++index)
            {
                const ModelBounds &bounds = group.bounds[index];
                if (!group.placements[index].visible || !bounds.valid || (visibleBounds && !visibleBounds(bounds)))
                {
                    continue;
                }
                uint8_t keptLevel = group.lodLevels[index][slot];
                uint8_t &level = view.keepState ? keptLevel : group.lodLevels[index][slot];
                const uint8_t previous = level;
                const float pixels = shadow ? modelBoundsDiameter(bounds) * view.orthographicPixelsPerUnit
                    : modelProjectedPixels(bounds, view.camera, view.focalPixels);
                if (!shadow && view.focalPixels > 0 && pixels < group.minimumPixels)
                {
                    // Back in sight, it shows its level without a crossfade from the level it had before.
                    if (!view.keepState)
                    {
                        group.fades[index].seen = false;
                    }
                    continue;
                }
                level = uint8_t(view.enabled && (shadow || view.focalPixels > 0)
                    ? modelLodLevel(pixels, level, count, shadow, group.lodPixels) : 0);
                if (!shadow && group.placements[index].colorLevel >= 0)
                {
                    level = uint8_t(std::min(uint32_t(group.placements[index].colorLevel), count - 1));
                }
                if (!shadow && view.forcedLevel >= 0)
                {
                    level = uint8_t(std::min(uint32_t(view.forcedLevel), count - 1));
                }
                // A dissolving placement casts its full shadow until it is gone.
                const float coverage = group.placements[index].coverage;
                if (coverage <= 0.0f)
                {
                    continue;
                }
                if (!shadow && coverage < 1.0f)
                {
                    batches[first + level].placements.push_back(index);
                    batches[first + level].fades.push_back(std::clamp(coverage, 0.001f, 0.999f));
                    continue;
                }
                float progress = 1.0f;
                if (!shadow && !view.keepState)
                {
                    // A level change crossfades from the level shown before; the first sight of a placement does not.
                    ModelStaticFade &fade = group.fades[index];
                    if (!fade.seen || view.forcedLevel >= 0)
                    {
                        fade = {level, true, -ModelStaticFadeSeconds};
                    }
                    else if (level != previous)
                    {
                        fade = {previous, true, timeSeconds};
                    }
                    progress = (timeSeconds - fade.startSeconds) / ModelStaticFadeSeconds;
                    if (fade.from != level && fade.from < count && progress >= 0.0f && progress < 1.0f)
                    {
                        const float shown = std::clamp(progress, 0.001f, 0.999f);
                        batches[first + fade.from].placements.push_back(index);
                        batches[first + fade.from].fades.push_back(1.0f + shown);
                        batches[first + level].placements.push_back(index);
                        batches[first + level].fades.push_back(shown);
                        continue;
                    }
                }
                batches[first + level].placements.push_back(index);
                batches[first + level].fades.push_back(0.0f);
            }
        }
    }
    std::erase_if(batches, [](const StaticBatch &batch) { return batch.placements.empty(); });
    return batches;
}

bool ModelRenderer::allocateStaticInstances(const StaticBatch &batch, const ModelMatrix &nodeMatrix,
    bgfx::InstanceDataBuffer &buffer) const
{
    const uint32_t count = uint32_t(batch.placements.size());
    if (count == 0 || bgfx::getAvailInstanceDataBuffer(count, StaticInstanceStride) < count)
    {
        return false;
    }
    bgfx::allocInstanceDataBuffer(&buffer, count, StaticInstanceStride);
    float *pData = reinterpret_cast<float *>(buffer.data);
    for (size_t slot = 0; slot < batch.placements.size(); ++slot)
    {
        const ModelStaticPlacement &placement = batch.pGroup->placements[batch.placements[slot]];
        const ModelMatrix matrix = multiplyModelMatrices(placement.matrix, nodeMatrix);
        for (size_t row = 0; row < 3; ++row)
        {
            pData[row * 4 + 0] = matrix[row];
            pData[row * 4 + 1] = matrix[4 + row];
            pData[row * 4 + 2] = matrix[8 + row];
            pData[row * 4 + 3] = matrix[12 + row];
        }
        std::copy(placement.light.begin(), placement.light.end(), pData + 12);
        std::copy(placement.pointLight.begin(), placement.pointLight.end(), pData + 16);
        // The crossfade (0..2) shares the component with the indoor sector (vs_model_instanced decodes both).
        pData[19] = (slot < batch.fades.size() ? batch.fades[slot] : 0.0f) + 4.0f * float(placement.sector + 1);
        pData += 20;
    }
    return true;
}

void ModelRenderer::bindStaticMaterial(const AssetResources &resources, const ModelMaterial &material,
    int materialIndex, float timeSeconds, bool shadow, const std::array<float, 3> *pCardPivot, float emissionScale)
{
    AssetResources::MaterialTextures textures;
    if (materialIndex >= 0)
    {
        textures = resources.materialTextures[materialIndex];
    }
    bgfx::setTexture(0, m_textureSamplerHandle, bgfx::isValid(textures.base) ? textures.base : m_whiteTextureHandle,
        samplerFlags(material.baseSampler));
    const bool card = material.billboardCard && pCardPivot != nullptr;
    const float billboard = card ? 2.0f : material.billboard ? 1.0f : 0.0f;
    const std::array<float, 3> pivot = card ? *pCardPivot : std::array<float, 3>{};
    // Leaves look their sun shadow up toward the sun by 4 % of the model's height (model units here; the vertex
    // shader scales it by the placement and caps it at 32 world units).
    const float foliageShadowLift = material.translucency > 0.0f ? 0.04f * resources.height : 0.0f;
    const float staticValues[16] = {timeSeconds, material.wind, resources.height, billboard,
        material.uvScroll[0], material.uvScroll[1], material.flipbook[0], material.flipbook[1],
        material.flipbook[2], material.flutter, material.pulse[0], material.pulse[1], pivot[0], pivot[1], pivot[2],
        foliageShadowLift};
    bgfx::setUniform(m_staticUniformHandle, staticValues, 4);
    bindBurn(nullptr, material, textures);
    if (shadow)
    {
        const float mask[8] = {0, 0, 0, material.baseColor[3], material.alphaCutoff,
            material.alphaMode == ModelAlphaMode::Mask ? 1.0f : 0.0f, 0, 0};
        bgfx::setUniform(m_materialUniformHandle, mask, 2);
        return;
    }
    const float materialValues[8] = {
        material.baseColor[0], material.baseColor[1], material.baseColor[2], material.baseColor[3],
        material.alphaCutoff,
        material.alphaMode == ModelAlphaMode::Mask ? 1.0f : 0.0f,
        material.unlit ? 1.0f : 0.0f,
        material.doubleSided ? 1.0f : 0.0f,
    };
    const bool hasNormal = bgfx::isValid(textures.normal);
    const std::array<float, 4> surface = surfaceUniform(material, textures, emissionScale);
    const float pbr[4] = {material.metallic, material.roughness, material.translucency, modelSpecularUniform(material)};
    bgfx::setTexture(1, m_normalSamplerHandle, hasNormal ? textures.normal : m_whiteTextureHandle,
        samplerFlags(material.normalSampler));
    bgfx::setTexture(2, m_metallicRoughnessSamplerHandle,
        bgfx::isValid(textures.metallicRoughness) ? textures.metallicRoughness : m_whiteTextureHandle,
        samplerFlags(material.metallicRoughnessSampler));
    const float edge[4] = {material.edgeDarkening, 0.0f, modelSpecularOcclusionSource(material),
        material.specularOcclusionReference};
    bgfx::setUniform(m_materialUniformHandle, materialValues, 2);
    bgfx::setUniform(m_surfaceUniformHandle, surface.data());
    bgfx::setUniform(m_pbrUniformHandle, pbr);
    bgfx::setUniform(m_edgeUniformHandle, edge);
    bindColorRegions(material, textures);
    bindEmissiveTexture(material, textures);
}

bgfx::TextureHandle ModelRenderer::recoloredRampTexture(const AssetResources &resources, int materialIndex,
    const ModelMaterial &material, const std::array<float, 3> &srgbColor) const
{
    const uint32_t colorKey = regionRecolorKey(srgbColor);
    // Where no texture could be made the material keeps its own colours.
    const bgfx::TextureHandle own = resources.materialTextures[size_t(materialIndex)].regionRamps;
    for (const AssetResources::RecoloredRamps &ramps : resources.recoloredRamps)
    {
        if (ramps.materialIndex == materialIndex && ramps.colorKey == colorKey)
        {
            return bgfx::isValid(ramps.handle) ? ramps.handle : own;
        }
    }
    std::vector<ModelColorRamp> ramps;
    ramps.reserve(material.regionRamps.size());
    for (const ModelColorRamp &ramp : material.regionRamps)
    {
        ramps.push_back(recoloredModelRamp(ramp, srgbColor));
    }
    const bgfx::TextureHandle texture = createRampTexture(ramps);
    resources.recoloredRamps.push_back({materialIndex, colorKey, texture});
    return bgfx::isValid(texture) ? texture : own;
}

void ModelRenderer::bindColorRegions(
    const ModelMaterial &material, const AssetResources::MaterialTextures &textures) const
{
    // Rows 0/1: luminance range start/end per region (mask channel); row 2: 1 for each region with a ramp.
    float regions[12] = {0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0};
    const bool enabled = bgfx::isValid(textures.regionMask) && bgfx::isValid(textures.regionRamps);
    if (enabled)
    {
        for (size_t region = 0; region < material.regionRamps.size(); ++region)
        {
            regions[region] = material.regionRamps[region].luminanceRange[0];
            regions[4 + region] = material.regionRamps[region].luminanceRange[1];
            regions[8 + region] = 1.0f;
        }
    }
    bgfx::setUniform(m_regionUniformHandle, regions, 3);
    bgfx::setTexture(8, m_regionMaskSamplerHandle, enabled ? textures.regionMask : m_whiteTextureHandle,
        samplerFlags(material.regionMaskSampler));
    bgfx::setTexture(9, m_regionRampSamplerHandle, enabled ? textures.regionRamps : m_whiteTextureHandle,
        BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP | BGFX_SAMPLER_MIP_POINT);
}

void ModelRenderer::bindBurn(const ModelBurn *pBurn, const ModelMaterial &material,
    const AssetResources::MaterialTextures &textures, bool fire, bool infected) const
{
    // Rows: front, char, edge and fire widths (burn-map units); emission colour and clock; pass (0 none, 1 the
    // burning surface, 2 the fire over its burnt part). A material without a burn map burns with the last texels.
    float values[12] = {};
    if (pBurn != nullptr)
    {
        const float burn[12] = {pBurn->front, pBurn->charWidth, pBurn->edgeWidth, pBurn->fireWidth,
            pBurn->color[0], pBurn->color[1], pBurn->color[2], pBurn->seconds, fire ? 2.0f : 1.0f, 0, 0, 0};
        std::copy(std::begin(burn), std::end(burn), std::begin(values));
    }
    // The second channel of the pass row carries the infection overlay independently of burning.
    values[9] = infected ? 1.0f : 0.0f;
    bgfx::setUniform(m_burnUniformHandle, values, 3);
    bgfx::setTexture(10, m_burnSamplerHandle,
        pBurn != nullptr && bgfx::isValid(textures.burnMap) ? textures.burnMap : m_whiteTextureHandle,
        samplerFlags(material.burnMapSampler));
}

void ModelRenderer::renderStatic(
    const std::vector<ModelStaticGroup> &groups,
    uint16_t viewId,
    const std::array<float, 3> &cameraPosition,
    const ModelRenderLighting &lighting,
    const ModelSkyEnvironment *pSkyEnvironment,
    const std::function<bool(const ModelBounds &)> &visibleBounds, float focalPixels, int forcedLod,
    float timeSeconds, uint16_t transparentView)
{
    if (!bgfx::isValid(m_staticProgramHandle) || groups.empty())
    {
        return;
    }
    m_staticDrawn = true;
    prepareEnvironment(pSkyEnvironment);
    // Uniform values persist between draws: only the glow submissions turn the glow output on.
    const float noGlow[4] = {};
    bgfx::setUniform(m_glowUniformHandle, noGlow);
    submitStatic(groups, viewId, cameraPosition, lighting, visibleBounds, focalPixels, forcedLod, timeSeconds,
        transparentView);
}

void ModelRenderer::submitStatic(const std::vector<ModelStaticGroup> &groups, uint16_t viewId,
    const std::array<float, 3> &cameraPosition, const ModelRenderLighting &lighting,
    const std::function<bool(const ModelBounds &)> &visibleBounds, float focalPixels, int forcedLod,
    float timeSeconds, uint16_t transparentView)
{
    m_lastSubmit = {};
    std::vector<StaticBatch> sorted = collectStaticBatches(groups, visibleBounds,
        {cameraPosition, focalPixels, 0, -1, true, forcedLod, m_reflectionPass}, timeSeconds);
    if (sorted.empty())
    {
        return;
    }
    const std::array<std::array<float, 4>, 3> fog = {lighting.fogColor, lighting.fogDensities, lighting.fogDistances};
    const float camera[4] = {cameraPosition[0], cameraPosition[1], cameraPosition[2], 0};
    const float lightingValues[16] = {
        lighting.lightDirection[0], lighting.lightDirection[1], lighting.lightDirection[2],
        modelSunOrPointScaleUniform(lighting, lighting.direct),
        lighting.directColor[0], lighting.directColor[1], lighting.directColor[2],
        modelLightingModeUniform(lighting),
        lighting.ambientColor[0], lighting.ambientColor[1], lighting.ambientColor[2], lighting.ambient,
        lighting.keyDirection[0] * lighting.keyFraction, lighting.keyDirection[1] * lighting.keyFraction,
        lighting.keyDirection[2] * lighting.keyFraction, modelPointCountUniform(lighting),
    };
    const std::array<float, 4> environment = modelEnvironmentUniform(lighting, m_environmentMaxLod);
    const float noOutline[4] = {};
    if (lighting.pointCount > 0)
    {
        // One light set for every placement drawn: lights out of a fragment's reach attenuate to nothing.
        const uint16_t pointCount = uint16_t(std::min(lighting.pointCount, 12u));
        bgfx::setUniform(m_pointPositionsUniformHandle, lighting.pointPositions.data(), pointCount);
        bgfx::setUniform(m_pointColorsUniformHandle, lighting.pointColors.data(), pointCount);
    }
    bgfx::setUniform(m_fogUniformHandle, fog.data(), 3);
    bgfx::setUniform(m_skyFogUniformHandle, lighting.skyFog.data(), uint16_t(lighting.skyFog.size()));
    bgfx::setUniform(m_cameraUniformHandle, camera);
    if (!hasSunShadows())
    {
        // Without shadow maps the shaders only read the (zero) enable flag; uniforms persist across draws, so it is
        // set once here instead of re-sending the shadow matrices and textures with every draw.
        bgfx::setUniform(m_shadowParamsUniformHandle, m_shadowParams.data(), 4);
    }
    bgfx::setUniform(m_lightingUniformHandle, lightingValues, 4);
    bgfx::setUniform(m_environmentUniformHandle, environment.data());
    // Nearest placements first inside each instanced draw, so depth testing rejects what they hide.
    for (StaticBatch &batch : sorted)
    {
        std::vector<std::pair<float, uint32_t>> order;
        order.reserve(batch.placements.size());
        for (uint32_t slot = 0; slot < batch.placements.size(); ++slot)
        {
            const ModelMatrix &matrix = batch.pGroup->placements[batch.placements[slot]].matrix;
            float distance = 0.0f;
            for (size_t axis = 0; axis < 3; ++axis)
            {
                distance += (matrix[12 + axis] - cameraPosition[axis]) * (matrix[12 + axis] - cameraPosition[axis]);
            }
            order.emplace_back(distance, slot);
        }
        std::sort(order.begin(), order.end());
        const std::vector<uint32_t> placements = batch.placements;
        const std::vector<float> fades = batch.fades;
        for (size_t slot = 0; slot < order.size(); ++slot)
        {
            batch.placements[slot] = placements[order[slot].second];
            batch.fades[slot] = fades[order[slot].second];
        }
    }
    // Batches nearest first as well (by their nearest placement), so one species' crowns reject the leaves of the
    // species behind them in the depth prepass; the blended pass walks them back to front.
    const auto nearest = [&](const StaticBatch &batch)
    {
        const ModelMatrix &matrix = batch.pGroup->placements[batch.placements.front()].matrix;
        float distance = 0.0f;
        for (size_t axis = 0; axis < 3; ++axis)
        {
            distance += (matrix[12 + axis] - cameraPosition[axis]) * (matrix[12 + axis] - cameraPosition[axis]);
        }
        return distance;
    };
    std::vector<std::pair<float, size_t>> batchOrder;
    batchOrder.reserve(sorted.size());
    for (size_t index = 0; index < sorted.size(); ++index)
    {
        batchOrder.emplace_back(sorted[index].placements.empty() ? 0.0f : nearest(sorted[index]), index);
    }
    std::stable_sort(batchOrder.begin(), batchOrder.end(),
        [](const auto &left, const auto &right) { return left.first < right.first; });
    std::vector<StaticBatch> byDistance;
    byDistance.reserve(sorted.size());
    for (const auto &[distance, index] : batchOrder)
    {
        byDistance.push_back(std::move(sorted[index]));
    }
    sorted = std::move(byDistance);
    std::vector<bgfx::InstanceDataBuffer> instanceData(sorted.size());
    std::vector<uint8_t> allocated(sorted.size(), 0);
    for (size_t index = 0; index < sorted.size(); ++index)
    {
        allocated[index] = allocateStaticInstances(sorted[index],
            sorted[index].pResources->restMatrices[sorted[index].nodeIndex], instanceData[index]) ? 1 : 0;
    }
    const auto materialFor = [](const StaticBatch &batch, size_t primitiveIndex, int &materialIndex)
        -> const ModelMaterial &
    {
        static const ModelMaterial defaultMaterial;
        const ModelAsset &asset = *batch.pGroup->asset;
        materialIndex = asset.meshes[batch.meshIndex].primitives[primitiveIndex].materialIndices[batch.pGroup->variant];
        return materialIndex >= 0 && size_t(materialIndex) < asset.materials.size()
            ? asset.materials[materialIndex] : defaultMaterial;
    };
    // Hover outlines first, without depth writes: the shell is pushed out along the normals (outline flag 1), and the
    // model drawn after it covers all but the rim.
    for (size_t index = 0; index < sorted.size() && !m_reflectionPass; ++index)
    {
        const StaticBatch &batch = sorted[index];
        for (size_t slot = 0; slot < batch.placements.size(); ++slot)
        {
            const ModelStaticPlacement &placement = batch.pGroup->placements[batch.placements[slot]];
            if (placement.outlineColorAbgr == 0 || (slot < batch.fades.size() && batch.fades[slot] > 1.0f))
            {
                continue;
            }
            StaticBatch single = batch;
            single.placements = {batch.placements[slot]};
            single.fades = {0.0f};
            bgfx::InstanceDataBuffer outlineInstance;
            if (!allocateStaticInstances(single, batch.pResources->restMatrices[batch.nodeIndex], outlineInstance))
            {
                continue;
            }
            const uint32_t color = placement.outlineColorAbgr;
            const float outline[4] = {float(color & 255) / 255, float((color >> 8) & 255) / 255,
                float((color >> 16) & 255) / 255, 1.0f};
            const MeshResources &mesh = batch.pResources->meshes[batch.meshIndex];
            for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives.size(); ++primitiveIndex)
            {
                const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
                int materialIndex = -1;
                const ModelMaterial &material = materialFor(batch, primitiveIndex, materialIndex);
                if (material.alphaMode == ModelAlphaMode::Blend || !bgfx::isValid(primitive.vertexBuffer)
                    || !bgfx::isValid(primitive.indexBuffer))
                {
                    continue;
                }
                bindStaticMaterial(*batch.pResources, material, materialIndex, timeSeconds, false,
                    &primitive.center);
                bgfx::setUniform(m_outlineUniformHandle, outline);
                bgfx::setVertexBuffer(0, primitive.vertexBuffer);
                bgfx::setIndexBuffer(primitive.indexBuffer, 0, primitive.indexCount);
                bgfx::setInstanceDataBuffer(&outlineInstance);
                bgfx::setState(BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_DEPTH_TEST_LEQUAL
                    | BGFX_STATE_MSAA);
                bgfx::submit(viewId, m_staticProgramHandle);
            }
        }
    }
    // Alpha-tested foliage overlaps itself many times and its discard defeats early depth rejection. A depth-only
    // prepass resolves the nearest surface with just the alpha test (the outline flag returns right after it), and
    // the shaded pass then tests equal depth without writing it, so each pixel is shaded once; both passes use the
    // same program, so their depths match exactly. Every level gains: measured in New Sorpigal, the coarse levels'
    // overlapping leaf cards cost more shading than their extra depth pass. Under multisampling with alpha to
    // coverage the leaves' prepass writes the samples their sharpened alpha covers (same vertex shader, so the same
    // depths), and the equal-depth shaded pass fills exactly those samples.
    const bool leafCoverage = m_alphaToCoverage && bgfx::isValid(m_staticCoverageProgramHandle);
    bgfx::setUniform(m_outlineUniformHandle, DepthOnlyOutline);
    // The opaque parts of foliage models (inner crown shells, trunks) go into the prepass before the leaves, so the
    // leaf cards they hide are rejected by depth before their alpha test runs. Their shaded pass (less-equal depth)
    // then draws them at the same depth with the same program.
    for (size_t index = 0; index < sorted.size() && m_staticFoliageVisible && !m_reflectionPass; ++index)
    {
        const StaticBatch &batch = sorted[index];
        const MeshResources &mesh = batch.pResources->meshes[batch.meshIndex];
        bool foliage = false;
        for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives.size() && !foliage; ++primitiveIndex)
        {
            int materialIndex = -1;
            foliage = materialFor(batch, primitiveIndex, materialIndex).alphaMode == ModelAlphaMode::Mask;
        }
        for (size_t primitiveIndex = 0; foliage && allocated[index] != 0 && primitiveIndex < mesh.primitives.size();
             ++primitiveIndex)
        {
            const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
            int materialIndex = -1;
            const ModelMaterial &material = materialFor(batch, primitiveIndex, materialIndex);
            if (material.alphaMode != ModelAlphaMode::Opaque || material.billboard
                || !bgfx::isValid(primitive.vertexBuffer) || !bgfx::isValid(primitive.indexBuffer))
            {
                continue;
            }
            bindStaticMaterial(*batch.pResources, material, materialIndex, timeSeconds, false, &primitive.center);
            bgfx::setVertexBuffer(0, primitive.vertexBuffer);
            bgfx::setIndexBuffer(primitive.indexBuffer, 0, primitive.indexCount);
            bgfx::setInstanceDataBuffer(&instanceData[index]);
            bgfx::setState(DepthPrepassState
                | cullState(material, batch.pGroup->placements[batch.placements.front()].matrix));
            bgfx::submit(viewId, m_staticProgramHandle);
        }
    }
    for (size_t index = 0; index < sorted.size(); ++index)
    {
        const StaticBatch &batch = sorted[index];
        const MeshResources &mesh = batch.pResources->meshes[batch.meshIndex];
        for (size_t primitiveIndex = 0; allocated[index] != 0 && primitiveIndex < mesh.primitives.size();
             ++primitiveIndex)
        {
            const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
            int materialIndex = -1;
            const ModelMaterial &material = materialFor(batch, primitiveIndex, materialIndex);
            if (material.alphaMode != ModelAlphaMode::Mask || !m_staticFoliageVisible
                || m_reflectionPass
                || !bgfx::isValid(primitive.vertexBuffer)
                || !bgfx::isValid(primitive.indexBuffer))
            {
                continue;
            }
            bindStaticMaterial(*batch.pResources, material, materialIndex, timeSeconds, false, &primitive.center);
            bgfx::setVertexBuffer(0, primitive.vertexBuffer);
            bgfx::setIndexBuffer(primitive.indexBuffer, 0, primitive.indexCount);
            bgfx::setInstanceDataBuffer(&instanceData[index]);
            bgfx::setState(DepthPrepassState | (leafCoverage ? BGFX_STATE_BLEND_ALPHA_TO_COVERAGE : 0)
                | cullState(material, batch.pGroup->placements[batch.placements.front()].matrix));
            bgfx::submit(viewId, leafCoverage ? m_staticCoverageProgramHandle : m_staticProgramHandle);
        }
    }
    bgfx::setUniform(m_outlineUniformHandle, noOutline);
    // Blended materials (flames, glows) write no depth, so they are shaded after every opaque and alpha-tested
    // primitive: foliage shaded later (equal depth after its prepass) would otherwise paint over a flame in front of
    // it whenever the blended draws share the world view (no separate transparent view without ambient occlusion).
    for (const bool blendedPass : {false, true})
    {
        for (size_t step = 0; step < sorted.size(); ++step)
        {
            const size_t index = blendedPass ? sorted.size() - 1 - step : step;
            const StaticBatch &batch = sorted[index];
            const MeshResources &mesh = batch.pResources->meshes[batch.meshIndex];
            for (size_t primitiveIndex = 0; allocated[index] != 0 && primitiveIndex < mesh.primitives.size();
                 ++primitiveIndex)
            {
                const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
                if (!bgfx::isValid(primitive.vertexBuffer) || !bgfx::isValid(primitive.indexBuffer))
                {
                    continue;
                }
                int materialIndex = -1;
                const ModelMaterial &material = materialFor(batch, primitiveIndex, materialIndex);
                if ((material.alphaMode == ModelAlphaMode::Blend) != blendedPass
                    || (!m_staticFoliageVisible && material.alphaMode == ModelAlphaMode::Mask))
                {
                    continue;
                }
                bindStaticMaterial(*batch.pResources, material, materialIndex, timeSeconds, false,
                    &primitive.center);
                bgfx::setTexture(3, m_environmentSamplerHandle, m_environmentTextureHandle);
                bgfx::setTexture(4, m_environmentBrdfSamplerHandle, m_environmentBrdfTextureHandle);
                bindLightGrid(lighting);
                if (hasSunShadows())
                {
                    bindSunShadows();
                }
                bgfx::setVertexBuffer(0, primitive.vertexBuffer);
                bgfx::setIndexBuffer(primitive.indexBuffer, 0, primitive.indexCount);
                bgfx::setInstanceDataBuffer(&instanceData[index]);
                const bool prepassed = material.alphaMode == ModelAlphaMode::Mask && !m_reflectionPass;
                if (blendedPass)
                {
                    // The fragment shader fades an additive glow out with the fog instead of mixing in its colour.
                    const float glow[4] = {0, 0, 0, material.additive ? -1.0f : 0.0f};
                    bgfx::setUniform(m_outlineUniformHandle, glow);
                }
                const uint64_t state = !blendedPass ? (prepassed ? PrepassedState : OpaqueState)
                    : material.additive ? AdditiveState : BlendState;
                bgfx::setState(state
                    | colorCullState(material, batch.pGroup->placements[batch.placements.front()].matrix));
                // Alpha-tested materials shade with the discard-free program: the prepass depth already holds the
                // cutout.
                const uint16_t submitView = blendedPass && transparentView != UINT16_MAX ? transparentView : viewId;
                // A material with an emissive texture shades with its emissive program, also after a prepass (the
                // alpha test then repeats at equal depth).
                const bgfx::ProgramHandle noProgram = BGFX_INVALID_HANDLE;
                const bgfx::ProgramHandle emissiveProgram = materialIndex < 0 ? noProgram
                    : colorProgram(batch.pResources->materialTextures[materialIndex], noProgram,
                        m_emissivePrograms.staticInstanced);
                bgfx::ProgramHandle program = bgfx::isValid(emissiveProgram) ? emissiveProgram
                    : prepassed ? m_staticPrepassedProgramHandle : m_staticProgramHandle;
                if (materialIndex >= 0 && bgfx::isValid(batch.pResources->materialTextures[materialIndex].detail))
                {
                    if (!bgfx::isValid(m_staticDetailProgram))
                    {
                        ensureStaticDetailProgram();
                    }
                    program = m_staticDetailProgram;
                    const float detail[4] = {1.0f / material.detailTileWorldUnits, material.detailStrength, 0, 0};
                    bgfx::setUniform(m_detailUniformHandle, detail);
                    bgfx::setTexture(12, m_detailSamplerHandle, batch.pResources->materialTextures[materialIndex].detail,
                        samplerFlags(material.detailSampler));
                    if (!bgfx::isValid(emissiveProgram))
                    {
                        // The detail program also supports ordinary emissive factors, using a neutral texture.
                        bgfx::setTexture(7, m_emissiveSamplerHandle, m_whiteTextureHandle);
                    }
                }
                // Emitters also draw their glow into the bloom view, with the same bindings.
                const bool emissive = material.emissive[0] > 0.0f || material.emissive[1] > 0.0f
                    || material.emissive[2] > 0.0f;
                const bool card = material.alphaMode == ModelAlphaMode::Blend
                    && (material.additive || material.unlit || material.flipbook[2] > 0.0f);
                const bool glow = m_glowView != UINT16_MAX && !m_reflectionPass && (emissive || card);
                bgfx::submit(submitView, program, 0, glow ? BGFX_DISCARD_NONE : BGFX_DISCARD_ALL);
                if (glow)
                {
                    const float glowValues[4] = {1.0f,
                        card ? (material.additive ? GlowAdditiveCardWeight : GlowFlameCardWeight) : 0.0f, 0.0f, 0.0f};
                    bgfx::setUniform(m_glowUniformHandle, glowValues);
                    // With the alpha test (not the prepassed program): the glow pass tests depth against the world.
                    bgfx::setState((card ? GlowCardState : GlowEmissionState)
                        | colorCullState(material, batch.pGroup->placements[batch.placements.front()].matrix));
                    bgfx::submit(m_glowView,
                        bgfx::isValid(emissiveProgram) ? emissiveProgram : m_staticProgramHandle);
                    m_glowDrawn = true;
                    const float noGlow[4] = {};
                    bgfx::setUniform(m_glowUniformHandle, noGlow);
                }
            }
        }
    }
    bgfx::setUniform(m_outlineUniformHandle, noOutline);
    m_lastSubmit = {};
}

void ModelRenderer::renderReflection(const ModelInstanceSystem &instances,
    const std::vector<ModelStaticGroup> &staticGroups, uint16_t viewId, const std::array<float, 3> &cameraPosition,
    const ModelRenderLighting &staticLighting, const ModelRenderLighting &lighting,
    const std::function<ModelRenderLighting(ModelInstanceHandle, const ModelBounds &)> &lightingForBounds,
    const ModelSkyEnvironment *pSkyEnvironment, const std::function<bool(const ModelBounds &)> &visibleBounds,
    float focalPixels, float timeSeconds)
{
    m_reflectionPass = true;
    renderStatic(staticGroups, viewId, cameraPosition, staticLighting, pSkyEnvironment, visibleBounds, focalPixels, -1,
        timeSeconds);
    render(instances, viewId, cameraPosition, lighting, lightingForBounds, pSkyEnvironment, visibleBounds,
        focalPixels, -1, timeSeconds, viewId);
    m_reflectionPass = false;
}

void ModelRenderer::submitNodeMarkers(const ModelPose &pose, uint16_t viewId) const
{
    const bgfx::VertexLayout layout = modelVertexLayout();
    for (const ModelMatrix &matrix : pose.globalMatrices)
    {
        constexpr uint32_t vertexCount = 6;
        if (bgfx::getAvailTransientVertexBuffer(vertexCount, layout) < vertexCount)
        {
            return;
        }

        bgfx::TransientVertexBuffer vertices = {};
        bgfx::allocTransientVertexBuffer(&vertices, vertexCount, layout);
        ModelVertex *pVertices = static_cast<ModelVertex *>(static_cast<void *>(vertices.data));
        for (uint32_t vertexIndex = 0; vertexIndex < vertexCount; ++vertexIndex)
        {
            pVertices[vertexIndex] = {};
        }
        pVertices[0].position = {0.0f, 0.0f, 0.0f};
        pVertices[1].position = {MarkerAxisLength, 0.0f, 0.0f};
        pVertices[2].position = {0.0f, 0.0f, 0.0f};
        pVertices[3].position = {0.0f, MarkerAxisLength, 0.0f};
        pVertices[4].position = {0.0f, 0.0f, 0.0f};
        pVertices[5].position = {0.0f, 0.0f, MarkerAxisLength};

        static constexpr std::array<std::array<float, 4>, 3> axisColors = {{
            {1.0f, 0.05f, 0.05f, 1.0f},
            {0.05f, 1.0f, 0.05f, 1.0f},
            {0.05f, 0.35f, 1.0f, 1.0f},
        }};
        const float lightingValues[16] = {};
        const ModelMatrix identity = identityModelMatrix();
        for (uint32_t axis = 0; axis < 3; ++axis)
        {
            const float materialValues[8] = {
                srgbToLinear(axisColors[axis][0]), srgbToLinear(axisColors[axis][1]),
                srgbToLinear(axisColors[axis][2]), axisColors[axis][3],
                0.5f, 0.0f, 1.0f, 0.0f,
            };
            bgfx::setTransform(matrix.data());
            bgfx::setVertexBuffer(0, &vertices, axis * 2, 2);
            bgfx::setTexture(0, m_textureSamplerHandle, m_whiteTextureHandle);
            bgfx::setUniform(m_materialUniformHandle, materialValues, 2);
            bindColorRegions(ModelMaterial{}, AssetResources::MaterialTextures{});
            bgfx::setUniform(m_lightingUniformHandle, lightingValues, 4);
            bgfx::setUniform(m_normalMatrixUniformHandle, identity.data());
            const float surface[4] = {0, 0, 0, -1};
            bgfx::setTexture(1, m_normalSamplerHandle, m_whiteTextureHandle);
            bgfx::setTexture(2, m_metallicRoughnessSamplerHandle, m_whiteTextureHandle);
            bgfx::setTexture(3, m_environmentSamplerHandle, m_environmentTextureHandle);
            bgfx::setTexture(4, m_environmentBrdfSamplerHandle, m_environmentBrdfTextureHandle);
            bgfx::setUniform(m_surfaceUniformHandle, surface);
            bgfx::setState(MarkerState);
            const float noOutline[4] = {};
            bgfx::setUniform(m_skinParamsHandle, noOutline);
            bgfx::setUniform(m_scrollUniformHandle, noOutline);
            bgfx::setTexture(5, m_skinSamplerHandle, m_whiteTextureHandle);
            bgfx::setUniform(m_outlineUniformHandle, noOutline);
            bgfx::submit(viewId, m_programHandle);
        }
    }
}

bool ModelRenderer::initialize(bgfx::ProgramHandle programHandle, bgfx::ProgramHandle shadowProgramHandle,
    bgfx::ProgramHandle skinnedInstancedProgramHandle)
{
    if (!bgfx::isValid(programHandle) || !BgfxContext::isBgfxInitialized())
    {
        return false;
    }
    shutdown(true);
    m_programHandle = programHandle;
    m_shadowProgramHandle = shadowProgramHandle;
    if ((bgfx::getCaps()->supported & BGFX_CAPS_INSTANCING) != 0)
    {
        m_skinnedInstancedProgramHandle = skinnedInstancedProgramHandle;
    }
    else if (bgfx::isValid(skinnedInstancedProgramHandle))
    {
        bgfx::destroy(skinnedInstancedProgramHandle);
    }
    m_shadowSampler = bgfx::createUniform("s_sunShadow", bgfx::UniformType::Sampler);
    m_shadowMatricesUniformHandle = bgfx::createUniform("u_sunShadowMatrices", bgfx::UniformType::Mat4,
        uint16_t(ModelSunShadowCascades));
    m_shadowParamsUniformHandle = bgfx::createUniform("u_sunShadowParams", bgfx::UniformType::Vec4, 4);
    m_normalSamplerHandle = bgfx::createUniform("s_modelNormal", bgfx::UniformType::Sampler);
    m_skinSamplerHandle = bgfx::createUniform("s_modelJoints", bgfx::UniformType::Sampler);
    m_skinParamsHandle = bgfx::createUniform("u_modelSkin", bgfx::UniformType::Vec4);
    m_scrollUniformHandle = bgfx::createUniform("u_modelScroll", bgfx::UniformType::Vec4);
    m_sectorUniformHandle = bgfx::createUniform("u_modelSector", bgfx::UniformType::Vec4);
    m_glowUniformHandle = bgfx::createUniform("u_modelGlow", bgfx::UniformType::Vec4);
    m_surfaceUniformHandle = bgfx::createUniform("u_modelSurface", bgfx::UniformType::Vec4);
    m_metallicRoughnessSamplerHandle = bgfx::createUniform("s_modelMetallicRoughness", bgfx::UniformType::Sampler);
    m_pbrUniformHandle = bgfx::createUniform("u_modelPbr", bgfx::UniformType::Vec4);
    m_environmentSamplerHandle = bgfx::createUniform("s_modelEnvironment", bgfx::UniformType::Sampler);
    m_environmentBrdfSamplerHandle = bgfx::createUniform("s_modelEnvironmentBrdf", bgfx::UniformType::Sampler);
    m_environmentUniformHandle = bgfx::createUniform("u_modelEnvironment", bgfx::UniformType::Vec4);
    m_pointPositionsUniformHandle = bgfx::createUniform("u_modelPointPositions", bgfx::UniformType::Vec4, 12);
    m_pointColorsUniformHandle = bgfx::createUniform("u_modelPointColors", bgfx::UniformType::Vec4, 12);
    m_fogUniformHandle = bgfx::createUniform("u_modelFog", bgfx::UniformType::Vec4, 3);
    m_skyFogUniformHandle = bgfx::createUniform("u_skyFog", bgfx::UniformType::Vec4, ModelSkyFogVectors);
    m_cameraUniformHandle = bgfx::createUniform("u_modelCamera", bgfx::UniformType::Vec4);
    m_outlineUniformHandle = bgfx::createUniform("u_modelOutline", bgfx::UniformType::Vec4);
    m_edgeUniformHandle = bgfx::createUniform("u_modelEdge", bgfx::UniformType::Vec4);
    m_textureSamplerHandle = bgfx::createUniform("s_modelTexture", bgfx::UniformType::Sampler);
    m_materialUniformHandle = bgfx::createUniform("u_modelMaterial", bgfx::UniformType::Vec4, 2);
    m_regionUniformHandle = bgfx::createUniform("u_modelRegion", bgfx::UniformType::Vec4, 3);
    m_regionMaskSamplerHandle = bgfx::createUniform("s_modelRegionMask", bgfx::UniformType::Sampler);
    m_regionRampSamplerHandle = bgfx::createUniform("s_modelRegionRamp", bgfx::UniformType::Sampler);
    m_burnUniformHandle = bgfx::createUniform("u_modelBurn", bgfx::UniformType::Vec4, 3);
    m_burnSamplerHandle = bgfx::createUniform("s_modelBurn", bgfx::UniformType::Sampler);
    m_lightingUniformHandle = bgfx::createUniform("u_modelLighting", bgfx::UniformType::Vec4, 4);
    m_normalMatrixUniformHandle = bgfx::createUniform("u_modelNormalMatrix", bgfx::UniformType::Mat4);
    const bool lightGridCreated = m_lightGridBinding.create();
    const uint32_t white = 0xffffffffu;
    m_whiteTextureHandle = bgfx::createTexture2D(
        1,
        1,
        false,
        1,
        bgfx::TextureFormat::RGBA8,
        BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP,
        bgfx::copy(&white, sizeof(white)));
    const bool initialized = bgfx::isValid(m_skinSamplerHandle) && bgfx::isValid(m_skinParamsHandle)
        && bgfx::isValid(m_scrollUniformHandle) && bgfx::isValid(m_sectorUniformHandle)
        && bgfx::isValid(m_glowUniformHandle)
        && bgfx::isValid(m_metallicRoughnessSamplerHandle) && bgfx::isValid(m_pbrUniformHandle)
        && bgfx::isValid(m_shadowSampler)
        && bgfx::isValid(m_shadowMatricesUniformHandle) && bgfx::isValid(m_shadowParamsUniformHandle)
        && bgfx::isValid(m_pointPositionsUniformHandle) && bgfx::isValid(m_pointColorsUniformHandle)
        && lightGridCreated
        && bgfx::isValid(m_environmentSamplerHandle) && bgfx::isValid(m_environmentBrdfSamplerHandle)
        && bgfx::isValid(m_environmentUniformHandle)
        && bgfx::isValid(m_normalSamplerHandle) && bgfx::isValid(m_surfaceUniformHandle) &&
        bgfx::isValid(m_fogUniformHandle) && bgfx::isValid(m_skyFogUniformHandle)
        && bgfx::isValid(m_cameraUniformHandle)
        && bgfx::isValid(m_outlineUniformHandle) && bgfx::isValid(m_edgeUniformHandle) &&
        bgfx::isValid(m_textureSamplerHandle) && bgfx::isValid(m_materialUniformHandle) &&
        bgfx::isValid(m_regionUniformHandle) && bgfx::isValid(m_regionMaskSamplerHandle)
        && bgfx::isValid(m_regionRampSamplerHandle) && bgfx::isValid(m_burnUniformHandle)
        && bgfx::isValid(m_burnSamplerHandle) &&
        bgfx::isValid(m_lightingUniformHandle) && bgfx::isValid(m_normalMatrixUniformHandle) &&
        bgfx::isValid(m_whiteTextureHandle);
    if (!initialized)
    {
        shutdown(true);
    }
    return initialized;
}

bool ModelRenderer::initializeStatic(bgfx::ProgramHandle programHandle, bgfx::ProgramHandle shadowProgramHandle,
    bgfx::ProgramHandle prepassedProgramHandle)
{
    if (!bgfx::isValid(m_programHandle) || !bgfx::isValid(programHandle) || !bgfx::isValid(shadowProgramHandle)
        || !bgfx::isValid(prepassedProgramHandle) || (bgfx::getCaps()->supported & BGFX_CAPS_INSTANCING) == 0)
    {
        for (const bgfx::ProgramHandle handle : {programHandle, shadowProgramHandle, prepassedProgramHandle})
        {
            if (bgfx::isValid(handle))
            {
                bgfx::destroy(handle);
            }
        }
        return false;
    }
    m_staticProgramHandle = programHandle;
    m_staticShadowProgramHandle = shadowProgramHandle;
    m_staticPrepassedProgramHandle = prepassedProgramHandle;
    m_staticUniformHandle = bgfx::createUniform("u_modelStatic", bgfx::UniformType::Vec4, 4);
    return bgfx::isValid(m_staticUniformHandle);
}

void ModelRenderer::setStaticCoverageProgram(bgfx::ProgramHandle programHandle)
{
    if (bgfx::isValid(m_staticCoverageProgramHandle))
    {
        bgfx::destroy(m_staticCoverageProgramHandle);
    }
    m_staticCoverageProgramHandle = programHandle;
    m_staticCoverageProgramAttempted = true;
}

struct ModelRenderer::PreparedTextures
{
    std::unordered_map<uint64_t, PreparedModelTexture> byKey;
};

void ModelRenderer::preloadStatic(const std::vector<ModelStaticGroup> &groups)
{
    if (!bgfx::isValid(m_staticProgramHandle))
    {
        return;
    }
    std::vector<std::shared_ptr<const ModelAsset>> assets;
    assets.reserve(groups.size());
    for (const ModelStaticGroup &group : groups)
    {
        assets.push_back(group.asset);
    }
    PreparedTextures prepared = prepareTextures(assets);
    for (const std::shared_ptr<const ModelAsset> &asset : assets)
    {
        prepare(asset, &prepared);
    }
}

void ModelRenderer::shutdown(bool destroyGpu)
{
    destroySunShadows(destroyGpu);
    destroyEnvironment(destroyGpu);
    destroyDeformedBuffers(destroyGpu);
    if (destroyGpu && BgfxContext::isBgfxInitialized())
    {
        for (auto &[pAsset, resources] : m_assets)
        {
            destroy(resources);
        }
        for (const bgfx::UniformHandle handle : {m_skinSamplerHandle, m_skinParamsHandle, m_scrollUniformHandle,
                m_sectorUniformHandle, m_glowUniformHandle,
                m_metallicRoughnessSamplerHandle, m_pbrUniformHandle,
                m_pointPositionsUniformHandle, m_pointColorsUniformHandle,
                m_shadowSampler, m_shadowMatricesUniformHandle, m_shadowParamsUniformHandle,
                m_environmentSamplerHandle, m_environmentBrdfSamplerHandle, m_environmentUniformHandle})
        {
            if (bgfx::isValid(handle))
            {
                bgfx::destroy(handle);
            }
        }
        if (bgfx::isValid(m_normalSamplerHandle))
        {
            bgfx::destroy(m_normalSamplerHandle);
        }
        if (bgfx::isValid(m_fogUniformHandle))
        {
            bgfx::destroy(m_fogUniformHandle);
        }
        if (bgfx::isValid(m_skyFogUniformHandle))
        {
            bgfx::destroy(m_skyFogUniformHandle);
        }
        if (bgfx::isValid(m_cameraUniformHandle))
        {
            bgfx::destroy(m_cameraUniformHandle);
        }
        if (bgfx::isValid(m_outlineUniformHandle))
        {
            bgfx::destroy(m_outlineUniformHandle);
        }
        if (bgfx::isValid(m_edgeUniformHandle))
        {
            bgfx::destroy(m_edgeUniformHandle);
        }
        if (bgfx::isValid(m_surfaceUniformHandle))
        {
            bgfx::destroy(m_surfaceUniformHandle);
        }
        if (bgfx::isValid(m_whiteTextureHandle))
        {
            bgfx::destroy(m_whiteTextureHandle);
        }
        if (bgfx::isValid(m_textureSamplerHandle))
        {
            bgfx::destroy(m_textureSamplerHandle);
        }
        if (bgfx::isValid(m_materialUniformHandle))
        {
            bgfx::destroy(m_materialUniformHandle);
        }
        for (const bgfx::UniformHandle handle :
            {m_regionUniformHandle, m_regionMaskSamplerHandle, m_regionRampSamplerHandle, m_burnUniformHandle,
                m_burnSamplerHandle})
        {
            if (bgfx::isValid(handle))
            {
                bgfx::destroy(handle);
            }
        }
        if (bgfx::isValid(m_lightingUniformHandle))
        {
            bgfx::destroy(m_lightingUniformHandle);
        }
        if (bgfx::isValid(m_normalMatrixUniformHandle))
        {
            bgfx::destroy(m_normalMatrixUniformHandle);
        }
        if (bgfx::isValid(m_programHandle))
        {
            bgfx::destroy(m_programHandle);
        }
        if (bgfx::isValid(m_shadowProgramHandle))
        {
            bgfx::destroy(m_shadowProgramHandle);
        }
        if (bgfx::isValid(m_shieldShellUniformHandle))
        {
            bgfx::destroy(m_shieldShellUniformHandle);
        }
        for (const bgfx::ProgramHandle handle :
            {m_staticProgramHandle, m_staticShadowProgramHandle, m_staticPrepassedProgramHandle,
                m_staticCoverageProgramHandle, m_skinnedInstancedProgramHandle, m_emissivePrograms.single,
                m_emissivePrograms.skinnedInstanced, m_emissivePrograms.staticInstanced, m_staticDetailProgram,
                m_shieldShellProgram})
        {
            if (bgfx::isValid(handle))
            {
                bgfx::destroy(handle);
            }
        }
        if (bgfx::isValid(m_staticUniformHandle))
        {
            bgfx::destroy(m_staticUniformHandle);
        }
        if (bgfx::isValid(m_emissiveSamplerHandle))
        {
            bgfx::destroy(m_emissiveSamplerHandle);
        }
        if (bgfx::isValid(m_detailSamplerHandle))
        {
            bgfx::destroy(m_detailSamplerHandle);
        }
        if (bgfx::isValid(m_detailUniformHandle))
        {
            bgfx::destroy(m_detailUniformHandle);
        }
    }
    m_assets.clear();
    m_sharedTextures.clear();
    m_programHandle = BGFX_INVALID_HANDLE;
    m_shadowProgramHandle = BGFX_INVALID_HANDLE;
    m_staticProgramHandle = BGFX_INVALID_HANDLE;
    m_staticShadowProgramHandle = BGFX_INVALID_HANDLE;
    m_staticPrepassedProgramHandle = BGFX_INVALID_HANDLE;
    m_staticCoverageProgramHandle = BGFX_INVALID_HANDLE;
    m_staticCoverageProgramAttempted = false;
    m_skinnedInstancedProgramHandle = BGFX_INVALID_HANDLE;
    m_emissivePrograms = {};
    m_emissiveProgramsAttempted = false;
    m_staticDetailProgram = BGFX_INVALID_HANDLE;
    m_detailSamplerHandle = BGFX_INVALID_HANDLE;
    m_detailUniformHandle = BGFX_INVALID_HANDLE;
    m_shieldShellProgram = BGFX_INVALID_HANDLE;
    m_shieldShellUniformHandle = BGFX_INVALID_HANDLE;
    m_shieldShellProgramAttempted = false;
    m_emissiveSamplerHandle = BGFX_INVALID_HANDLE;
    m_staticUniformHandle = BGFX_INVALID_HANDLE;
    m_shadowSampler = BGFX_INVALID_HANDLE;
    m_shadowMatricesUniformHandle = BGFX_INVALID_HANDLE;
    m_shadowParamsUniformHandle = BGFX_INVALID_HANDLE;
    m_textureSamplerHandle = BGFX_INVALID_HANDLE;
    m_materialUniformHandle = BGFX_INVALID_HANDLE;
    m_regionUniformHandle = BGFX_INVALID_HANDLE;
    m_regionMaskSamplerHandle = BGFX_INVALID_HANDLE;
    m_regionRampSamplerHandle = BGFX_INVALID_HANDLE;
    m_burnUniformHandle = BGFX_INVALID_HANDLE;
    m_burnSamplerHandle = BGFX_INVALID_HANDLE;
    m_lightingUniformHandle = BGFX_INVALID_HANDLE;
    m_normalMatrixUniformHandle = BGFX_INVALID_HANDLE;
    m_whiteTextureHandle = BGFX_INVALID_HANDLE;
    m_metallicRoughnessSamplerHandle = BGFX_INVALID_HANDLE;
    m_pbrUniformHandle = BGFX_INVALID_HANDLE;
    m_environmentSamplerHandle = BGFX_INVALID_HANDLE;
    m_environmentBrdfSamplerHandle = BGFX_INVALID_HANDLE;
    m_environmentUniformHandle = BGFX_INVALID_HANDLE;
    m_pointPositionsUniformHandle = BGFX_INVALID_HANDLE;
    m_pointColorsUniformHandle = BGFX_INVALID_HANDLE;
    m_lightGridBinding.destroy(destroyGpu && BgfxContext::isBgfxInitialized());
    m_normalSamplerHandle = BGFX_INVALID_HANDLE;
    m_skinSamplerHandle = BGFX_INVALID_HANDLE;
    m_skinParamsHandle = BGFX_INVALID_HANDLE;
    m_scrollUniformHandle = BGFX_INVALID_HANDLE;
    m_sectorUniformHandle = BGFX_INVALID_HANDLE;
    m_glowUniformHandle = BGFX_INVALID_HANDLE;
    m_surfaceUniformHandle = BGFX_INVALID_HANDLE;
    m_fogUniformHandle = BGFX_INVALID_HANDLE;
    m_skyFogUniformHandle = BGFX_INVALID_HANDLE;
    m_cameraUniformHandle = BGFX_INVALID_HANDLE;
    m_outlineUniformHandle = BGFX_INVALID_HANDLE;
    m_edgeUniformHandle = BGFX_INVALID_HANDLE;
}

void ModelRenderer::preload(const ModelInstanceSystem &instances)
{
    if (!bgfx::isValid(m_programHandle))
    {
        return;
    }
    pruneUnusedAssets();
    std::vector<std::shared_ptr<const ModelAsset>> assets;
    for (const ModelInstanceHandle handle : instances.handles())
    {
        assets.push_back(instances.sharedAsset(handle));
    }
    PreparedTextures prepared = prepareTextures(assets);
    for (const std::shared_ptr<const ModelAsset> &asset : assets)
    {
        prepare(asset, &prepared);
    }
}

void ModelRenderer::beginFrame()
{
    m_shadowParams[0][0] = 0;
    m_lastSubmit = {};
    m_staticDrawn = false;
}

void ModelRenderer::destroyDeformedBuffers(bool destroyGpu)
{
    if (destroyGpu && BgfxContext::isBgfxInitialized())
    {
        for (const auto &[pVertices, buffer] : m_deformedVertexBuffers)
        {
            if (bgfx::isValid(buffer.handle))
            {
                bgfx::destroy(buffer.handle);
            }
        }
        if (bgfx::isValid(m_jointPalette))
        {
            bgfx::destroy(m_jointPalette);
        }
    }
    m_deformedVertexBuffers.clear();
    m_jointSlots.clear();
    m_jointRowsUsed.clear();
    m_jointPalette = BGFX_INVALID_HANDLE;
    m_lodStates.clear();
}

void ModelRenderer::destroySunShadows(bool destroyGpu)
{
    if (destroyGpu && BgfxContext::isBgfxInitialized() && bgfx::isValid(m_shadowFramebuffer))
    {
        bgfx::destroy(m_shadowFramebuffer);
    }
    m_shadowFramebuffer = BGFX_INVALID_HANDLE;
    m_shadowTexture = BGFX_INVALID_HANDLE;
    m_shadowParams[0][0] = 0;
    m_shadowSize = 0;
}

void ModelRenderer::bindLightGrid(const ModelRenderLighting &lighting) const
{
    m_lightGridBinding.bind(m_reflectionPass ? nullptr : lighting.pLightGrid,
        lighting.pointSpecularOnly ? LightGridModeHighlights : LightGridModeFull);
}

void ModelRenderer::bindSunShadows() const
{
    constexpr uint32_t sampling = BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP | BGFX_SAMPLER_MIN_POINT
        | BGFX_SAMPLER_MAG_POINT | BGFX_SAMPLER_MIP_POINT;
    bgfx::setTexture(6, m_shadowSampler, bgfx::isValid(m_shadowTexture) ? m_shadowTexture : m_whiteTextureHandle,
        sampling);
    bgfx::setUniform(m_shadowMatricesUniformHandle, m_shadowMatrices.data(), uint16_t(ModelSunShadowCascades));
    bgfx::setUniform(m_shadowParamsUniformHandle, m_shadowParams.data(), 4);
}

void ModelRenderer::renderSunShadows(const ModelInstanceSystem &instances, uint16_t firstViewId,
    const ModelSunShadowCamera &camera, const std::array<float, 3> &lightDirection, bool enabled,
    int quality, bool lods, const std::vector<ModelStaticGroup> *pStaticGroups, float timeSeconds,
    const std::function<void(uint16_t, const std::function<bool(const ModelBounds &)> &)> &worldCasters)
{
    const ModelShadowSettings settings = modelShadowSettings(quality);
    m_shadowParams[0][0] = 0;
    const float lengthSquared = lightDirection[0] * lightDirection[0] + lightDirection[1] * lightDirection[1]
        + lightDirection[2] * lightDirection[2];
    const bool staticCasters = pStaticGroups != nullptr && !pStaticGroups->empty()
        && bgfx::isValid(m_staticShadowProgramHandle);
    if (!enabled || settings.size == 0 || !bgfx::isValid(m_shadowProgramHandle)
        || (instances.size() == 0 && !staticCasters && !worldCasters)
        || !std::isfinite(lengthSquared) || lengthSquared < 0.000001f || lightDirection[2] <= 0.0f)
    {
        destroySunShadows(true);
        return;
    }
    const bgfx::Caps &caps = *bgfx::getCaps();
    // The cascades' tiles sit side by side; a smaller texture limit shrinks the tiles.
    const uint16_t size = uint16_t(std::min<uint32_t>(settings.size,
        caps.limits.maxTextureSize / uint32_t(ModelSunShadowCascades)));
    if (m_shadowSize != size)
    {
        destroySunShadows(true);
        m_shadowSize = size;
    }
    const std::array<float, ModelSunShadowCascades + 1> splits = modelSunShadowSplits(settings.distance);
    std::array<ModelSunShadowCascade, ModelSunShadowCascades> cascades;
    std::array<float, ModelSunShadowCascades> radii = {};
    for (size_t index = 0; index < cascades.size(); ++index)
    {
        const ModelSunShadowSphere sphere = modelSunShadowSliceSphere(camera, splits[index], splits[index + 1]);
        radii[index] = sphere.radius;
        cascades[index] = modelSunShadowCascade(sphere.center, lightDirection, sphere.radius,
            caps.homogeneousDepth, caps.originBottomLeft, size);
    }
    const std::array<float, 3> &cameraPosition = camera.position;
    // Only carriers that can cast into a cascade are posed for their attachments.
    collectAttachments(instances, [&](const ModelBounds &bounds)
    {
        return std::any_of(cascades.begin(), cascades.end(), [&](const ModelSunShadowCascade &cascade)
        {
            return modelSunShadowIntersects(cascade, bounds);
        });
    });
    const bool attachmentCasters = !m_attachmentGroups.empty() && bgfx::isValid(m_staticShadowProgramHandle);
    std::array<std::vector<Draw>, ModelSunShadowCascades> cascadeDraws;
    for (size_t index = 0; index < cascades.size(); ++index)
    {
        cascadeDraws[index] = collectDraws(instances, [&](const ModelBounds &bounds)
        {
            return modelSunShadowCasts(cascades, index, bounds);
        }, {cameraPosition, 0, size / (2.0f * radii[index]), int(index), lods});
        std::erase_if(cascadeDraws[index], [](const Draw &draw)
        {
            return draw.pMaterial->alphaMode == ModelAlphaMode::Blend;
        });
    }
    std::array<std::vector<StaticBatch>, ModelSunShadowCascades> staticBatches;
    bool modelCasters = false;
    for (size_t index = 0; index < cascades.size(); ++index)
    {
        const auto inCascade = [&](const ModelBounds &bounds)
        {
            return modelSunShadowCasts(cascades, index, bounds);
        };
        const ModelLodView cascadeView = {cameraPosition, 0, size / (2.0f * radii[index]), int(index), lods};
        if (staticCasters)
        {
            staticBatches[index] = collectStaticBatches(*pStaticGroups, inCascade, cascadeView, timeSeconds);
        }
        if (attachmentCasters)
        {
            std::vector<StaticBatch> carried = collectStaticBatches(m_attachmentGroups, inCascade, cascadeView,
                timeSeconds);
            staticBatches[index].insert(staticBatches[index].end(), carried.begin(), carried.end());
        }
        modelCasters = modelCasters || !cascadeDraws[index].empty() || !staticBatches[index].empty();
    }
    if (!modelCasters && !worldCasters)
    {
        // Camera visibility does not end ownership. Receivers stay disabled until a caster returns.
        return;
    }
    if (!bgfx::isValid(m_shadowFramebuffer))
    {
        const uint16_t width = uint16_t(size * ModelSunShadowCascades);
        constexpr uint64_t textureFlags = BGFX_TEXTURE_RT | BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP;
        const std::array<bgfx::TextureHandle, 2> textures = {
            bgfx::createTexture2D(width, size, false, 1, bgfx::TextureFormat::RGBA8, textureFlags),
            bgfx::createTexture2D(width, size, false, 1, bgfx::TextureFormat::D16, BGFX_TEXTURE_RT_WRITE_ONLY)};
        if (bgfx::isValid(textures[0]) && bgfx::isValid(textures[1]))
        {
            m_shadowFramebuffer = bgfx::createFrameBuffer(uint8_t(textures.size()), textures.data(), true);
        }
        if (!bgfx::isValid(m_shadowFramebuffer))
        {
            for (const bgfx::TextureHandle texture : textures)
            {
                if (bgfx::isValid(texture))
                {
                    bgfx::destroy(texture);
                }
            }
            destroySunShadows(true);
            throw std::runtime_error("Cannot allocate the sunlight shadow atlas");
        }
        m_shadowTexture = textures[0];
    }
    constexpr std::array<const char *, ModelSunShadowCascades> viewNames = {
        "Sunlight shadow near", "Sunlight shadow middle", "Sunlight shadow far"};
    for (size_t index = 0; index < cascades.size(); ++index)
    {
        const uint16_t viewId = uint16_t(firstViewId + index);
        bgfx::setViewName(viewId, viewNames[index]);
        bgfx::setViewFrameBuffer(viewId, m_shadowFramebuffer);
        bgfx::setViewRect(viewId, uint16_t(size * index), 0, size, size);
        bgfx::setViewClear(viewId, BGFX_CLEAR_COLOR | BGFX_CLEAR_DEPTH, 0xffffffffu, 1.0f);
        bgfx::setViewTransform(viewId, cascades[index].view.data(), cascades[index].projection.data());
        bgfx::touch(viewId);
        m_shadowMatrices[index] = cascades[index].textureMatrix;
        for (const Draw &draw : cascadeDraws[index])
        {
            const ModelBounds *pBounds = instances.cullingBounds(draw.instance);
            if (draw.pMaterial->alphaMode == ModelAlphaMode::Blend
                || !modelSunShadowCasts(cascades, index, *pBounds) || !bindGeometry(draw))
            {
                continue;
            }
            const ModelMaterial &material = *draw.pMaterial;
            const float mask[8] = {0, 0, 0, material.baseColor[3], material.alphaCutoff,
                material.alphaMode == ModelAlphaMode::Mask ? 1.0f : 0.0f, 0, 0};
            AssetResources::MaterialTextures textures;
            if (draw.materialIndex >= 0)
            {
                textures = draw.pResources->materialTextures[draw.materialIndex];
            }
            bgfx::setTexture(0, m_textureSamplerHandle,
                bgfx::isValid(textures.base) ? textures.base : m_whiteTextureHandle,
                samplerFlags(material.baseSampler));
            bgfx::setUniform(m_materialUniformHandle, mask, 2);
            bindBurn(draw.pBurn, material, textures, false, draw.infected);
            bgfx::setState((OpaqueState & ~BGFX_STATE_MSAA) | cullState(material, *draw.pCullMatrix));
            bgfx::submit(viewId, m_shadowProgramHandle);
        }
        for (const StaticBatch &batch : staticBatches[index])
        {
            const ModelStaticGroup &group = *batch.pGroup;
            bgfx::InstanceDataBuffer instanceData;
            if (!allocateStaticInstances(batch, batch.pResources->restMatrices[batch.nodeIndex], instanceData))
            {
                continue;
            }
            const MeshResources &mesh = batch.pResources->meshes[batch.meshIndex];
            for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives.size(); ++primitiveIndex)
            {
                const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
                const int materialIndex =
                    group.asset->meshes[batch.meshIndex].primitives[primitiveIndex].materialIndices[group.variant];
                if (materialIndex < 0 || size_t(materialIndex) >= group.asset->materials.size()
                    || !bgfx::isValid(primitive.vertexBuffer) || !bgfx::isValid(primitive.indexBuffer))
                {
                    continue;
                }
                const ModelMaterial &material = group.asset->materials[materialIndex];
                // Camera-facing impostors would cast a camera-dependent shadow; far LODs simply cast none.
                if (material.alphaMode == ModelAlphaMode::Blend || material.billboard)
                {
                    continue;
                }
                bindStaticMaterial(*batch.pResources, material, materialIndex, timeSeconds, true);
                bgfx::setVertexBuffer(0, primitive.vertexBuffer);
                bgfx::setIndexBuffer(primitive.indexBuffer, 0, primitive.indexCount);
                bgfx::setInstanceDataBuffer(&instanceData);
                bgfx::setState((OpaqueState & ~BGFX_STATE_MSAA)
                    | cullState(material, group.placements[batch.placements.front()].matrix));
                bgfx::submit(viewId, m_staticShadowProgramHandle);
            }
        }
        if (worldCasters)
        {
            worldCasters(viewId, [&](const ModelBounds &bounds)
            {
                return modelSunShadowCasts(cascades, index, bounds);
            });
        }
    }
    const float lightLength = std::sqrt(lengthSquared);
    m_shadowParams = {{{1.0f, 1.0f / size, 0.00003f, 0.7f},
        {cameraPosition[0], cameraPosition[1], cameraPosition[2], settings.distance},
        {2.0f * radii[0] / size, 2.0f * radii[1] / size, 2.0f * radii[2] / size, 0},
        {lightDirection[0] / lightLength, lightDirection[1] / lightLength, lightDirection[2] / lightLength,
            quality == 1 ? 1.0f : 0.0f}}};
}

void ModelRenderer::appendMeshDraws(std::vector<Draw> &draws, const ModelAsset &asset,
    const AssetResources &resources, const ModelPose &pose, size_t nodeIndex, uint32_t meshIndex, uint32_t variant,
    uint32_t outlineColorAbgr, ModelInstanceHandle handle) const
{
    static const ModelMaterial defaultMaterial;
    const ModelNode &node = asset.nodes[nodeIndex];
    const ModelMatrix &matrix = pose.globalMatrices[nodeIndex];
    const MeshResources &mesh = resources.meshes[meshIndex];
    for (size_t primitiveIndex = 0; primitiveIndex < mesh.primitives.size(); ++primitiveIndex)
    {
        const PrimitiveResources &primitive = mesh.primitives[primitiveIndex];
        if (!bgfx::isValid(primitive.vertexBuffer) || !bgfx::isValid(primitive.indexBuffer) ||
            primitive.indexCount == 0)
        {
            continue;
        }
        const ModelPrimitive &source = asset.meshes[meshIndex].primitives[primitiveIndex];
        const ModelMaterial *pMaterial = &defaultMaterial;
        const int materialIndex = source.materialIndices[variant];
        if (materialIndex >= 0 && static_cast<size_t>(materialIndex) < asset.materials.size())
        {
            pMaterial = &asset.materials[materialIndex];
        }
        draws.push_back({
            &primitive,
            &resources,
            pMaterial,
            materialIndex,
            node.skinIndex >= 0 ? identityModelMatrix() : matrix,
            &matrix,
            !source.morphTargets.empty() ? &pose.deformedVertices[nodeIndex][primitiveIndex] : nullptr,
            pose.deformationRevision,
            node.skinIndex >= 0 && source.morphTargets.empty() ? &asset.skins[node.skinIndex] : nullptr,
            &pose,
            nullptr,
            outlineColorAbgr,
            0,
            handle,
        });
    }
}

std::vector<ModelRenderer::Draw> ModelRenderer::collectDraws(const ModelInstanceSystem &instances,
    const std::function<bool(const ModelBounds &)> &visibleBounds, const ModelLodView &view)
{
    std::erase_if(m_lodStates, [&](const auto &entry) { return !instances.contains(entry.second.owner); });
    pruneUnusedAssets();
    std::erase_if(m_deformedVertexBuffers, [&](const auto &entry)
    {
        if (instances.contains(entry.second.owner))
        {
            return false;
        }
        bgfx::destroy(entry.second.handle);
        return true;
    });
    std::erase_if(m_jointSlots, [&](const auto &entry)
    {
        const ModelBurn *pBurn = instances.contains(entry.second.owner) ? instances.burn(entry.second.owner) : nullptr;
        if (instances.contains(entry.second.owner) && instances.staticStandIn(entry.second.owner) == nullptr
            && (pBurn == nullptr || !modelBurnConsumed(*pBurn)))
        {
            return false;
        }
        releaseJointRows(entry.second.row, entry.second.rows);
        return true;
    });
    if (view.shadowCascade < 0 && !view.keepState)
    {
        m_instanceColorLevels.clear();
    }
    std::vector<Draw> draws;
    for (const ModelInstanceHandle handle : instances.handles())
    {
        if (!instances.isVisible(handle))
        {
            continue;
        }
        const ModelBounds *pBounds = instances.motionBounds(handle);
        if (pBounds == nullptr || !pBounds->valid || (visibleBounds && !visibleBounds(*pBounds)))
        {
            continue;
        }
        pBounds = instances.cullingBounds(handle);
        if (pBounds == nullptr || !pBounds->valid || (visibleBounds && !visibleBounds(*pBounds)))
        {
            continue;
        }
        if (instances.staticStandIn(handle) != nullptr)
        {
            continue;   // drawn as a static placement by collectAttachments
        }
        const ModelBurn *pBurn = instances.burn(handle);
        if (pBurn != nullptr && modelBurnConsumed(*pBurn))
        {
            continue;
        }
        const std::shared_ptr<const ModelAsset> asset = instances.sharedAsset(handle);
        const ModelPose *pPose = instances.pose(handle, false);
        const AssetResources *pResources = prepare(asset);
        if (asset == nullptr || pPose == nullptr || pResources == nullptr)
        {
            continue;
        }
        const uint32_t variant = instances.materialVariant(handle);
        for (size_t nodeIndex = 0; nodeIndex < asset->nodes.size(); ++nodeIndex)
        {
            const ModelNode &node = asset->nodes[nodeIndex];
            if (node.meshIndex < 0 || static_cast<size_t>(node.meshIndex) >= pResources->meshes.size() ||
                nodeIndex >= pPose->globalMatrices.size())
            {
                continue;
            }
            const ModelMatrix &matrix = pPose->globalMatrices[nodeIndex];
            if (!modelMatrixVisible(matrix))
            {
                continue;
            }
            const ModelMesh &base = asset->meshes[node.meshIndex];
            const bool shadow = view.shadowCascade >= 0;
            LodState &state = m_lodStates[&matrix];
            if (state.owner != handle)
            {
                state = {handle};
            }
            uint32_t keptLevel = shadow ? state.shadow[size_t(view.shadowCascade)] : state.color;
            uint32_t &level = view.keepState ? keptLevel
                : shadow ? state.shadow[size_t(view.shadowCascade)] : state.color;
            // A burning body casts from its colour meshes: a merged shadow mesh has one material, so one burn map.
            const bool shadowChain = shadow && !base.shadowMeshes.empty() && pBurn == nullptr;
            const uint32_t count = shadowChain
                ? uint32_t(base.shadowMeshes.size()) : uint32_t(base.lodMeshes.size() + 1);
            const float pixels = shadow ? modelBoundsDiameter(*pBounds) * view.orthographicPixelsPerUnit
                : modelProjectedPixels(*pBounds, view.camera, view.focalPixels);
            level = view.enabled && (shadow || view.focalPixels > 0)
                ? modelLodLevel(pixels, level, count, shadow) : 0;
            if (!shadow && view.forcedLevel >= 0)
            {
                level = std::min(uint32_t(view.forcedLevel), count - 1);
            }
            if (!shadow && !view.keepState)
            {
                uint32_t &carried = m_instanceColorLevels[handle.index];
                carried = std::max(carried, level);
            }
            const uint32_t meshIndex = shadowChain ? base.shadowMeshes[level]
                : level == 0 ? uint32_t(node.meshIndex) : base.lodMeshes[level - 1];
            const size_t firstDraw = draws.size();
            appendMeshDraws(draws, *asset, *pResources, *pPose, nodeIndex, meshIndex, variant,
                instances.outlineColor(handle), handle);
            const float hitFlash = instances.hitFlash(handle);
            const bool infected = !shadow && instances.infected(handle);
            const float emissionMultiplier = instances.emissionMultiplier(handle);
            const std::array<float, 3> *pRegionRecolor = shadow ? nullptr : instances.regionRecolor(handle);
            const ModelShieldShell *pShield = shadow ? nullptr : instances.shieldShell(handle);
            for (size_t drawIndex = firstDraw; drawIndex < draws.size(); ++drawIndex)
            {
                draws[drawIndex].hitFlash = hitFlash;
                draws[drawIndex].infected = infected;
                draws[drawIndex].emissionMultiplier = emissionMultiplier;
                draws[drawIndex].pRegionRecolor = pRegionRecolor;
                draws[drawIndex].pBurn = pBurn;
                draws[drawIndex].pShield = pShield;
            }
        }
    }
    return draws;
}

void ModelRenderer::render(
    const ModelInstanceSystem &instances,
    uint16_t viewId,
    const std::array<float, 3> &cameraPosition,
    const ModelRenderLighting &lighting,
    const std::function<ModelRenderLighting(ModelInstanceHandle, const ModelBounds &)> &lightingForBounds,
    const ModelSkyEnvironment *pSkyEnvironment,
    const std::function<bool(const ModelBounds &)> &visibleBounds, float focalPixels, int forcedLod,
    float timeSeconds, uint16_t transparentView)
{
    if (!bgfx::isValid(m_programHandle))
    {
        return;
    }
    m_creatureTimeSeconds = timeSeconds;
    const float noGlow[4] = {};
    bgfx::setUniform(m_glowUniformHandle, noGlow);
    if (instances.size() == 0 && m_reflectionPass)
    {
        return;
    }
    if (instances.size() == 0)
    {
        pruneUnusedAssets();
        destroyDeformedBuffers(true);
        if (!m_staticDrawn)
        {
            destroyEnvironment(true);
        }
        return;
    }
    m_lastSubmit = {};
    const std::array<std::array<float, 4>, 3> fog = {lighting.fogColor, lighting.fogDensities, lighting.fogDistances};
    const float camera[4] = {cameraPosition[0], cameraPosition[1], cameraPosition[2], 0};
    bgfx::setUniform(m_fogUniformHandle, fog.data(), 3);
    bgfx::setUniform(m_skyFogUniformHandle, lighting.skyFog.data(), uint16_t(lighting.skyFog.size()));
    bgfx::setUniform(m_cameraUniformHandle, camera);
    if (!hasSunShadows())
    {
        // Without shadow maps the shaders only read the (zero) enable flag; uniforms persist across draws, so it is
        // set once here instead of re-sending the shadow matrices and textures with every draw.
        bgfx::setUniform(m_shadowParamsUniformHandle, m_shadowParams.data(), 4);
    }
    std::unordered_map<uint32_t, ModelRenderLighting> instanceLighting;
    std::vector<Draw> opaqueDraws;
    std::vector<Draw> transparentDraws;
    std::vector<Draw> fireDraws;
    std::vector<Draw> shieldDraws;
    // Scene consumers own the environment, even outside the camera. Loading renders prewarm it too.
    prepareEnvironment(pSkyEnvironment);
    std::vector<Draw> draws = collectDraws(instances, visibleBounds,
        {cameraPosition, focalPixels, 0, -1, true, forcedLod, m_reflectionPass});
    for (Draw &draw : draws)
    {
        auto found = instanceLighting.find(draw.instance.index);
        if (found == instanceLighting.end())
        {
            const ModelBounds *pBounds = instances.cullingBounds(draw.instance);
            found = instanceLighting.emplace(draw.instance.index,
                lightingForBounds && pBounds != nullptr ? lightingForBounds(draw.instance, *pBounds) : lighting).first;
        }
        draw.pLighting = &found->second;
        // A blended skin sorts by where its main joint carries it this frame, not by its rest position: a sleeve
        // or a flying head can swing across another blended part.
        const int anchorJoint = draw.pSkin != nullptr && draw.pMaterial->alphaMode == ModelAlphaMode::Blend
            && size_t(draw.pPrimitive->anchorJoint) < draw.pSkin->joints.size() ? draw.pPrimitive->anchorJoint : -1;
        const std::array<float, 3> center = anchorJoint >= 0
            ? transformPoint(multiplyModelMatrices(draw.pPose->globalMatrices[draw.pSkin->joints[anchorJoint]],
                  draw.pSkin->inverseBindMatrices[anchorJoint]), draw.pPrimitive->center)
            : transformPoint(*draw.pCullMatrix, draw.pPrimitive->center);
        for (size_t axis = 0; axis < 3; ++axis)
        {
            const float delta = center[axis] - cameraPosition[axis];
            draw.distanceSquared += delta * delta;
        }
        if (draw.pShield != nullptr && draw.pShield->strength > 0.0f && !m_reflectionPass
            && (draw.pSkin != nullptr || draw.pVertices != nullptr))
        {
            shieldDraws.push_back(draw);
        }
        if (draw.pMaterial->alphaMode == ModelAlphaMode::Blend)
        {
            transparentDraws.push_back(draw);
        }
        else
        {
            opaqueDraws.push_back(draw);
            if (draw.pBurn != nullptr && draw.pBurn->fireWidth > 0.0f)
            {
                fireDraws.push_back(draw);
            }
        }
    }

    // Opaque draws: front to back by instance, with an instance's primitives adjacent (shared lighting uniforms).
    std::unordered_map<uint32_t, float> instanceDistance;
    for (const Draw &draw : opaqueDraws)
    {
        auto [found, inserted] = instanceDistance.emplace(draw.instance.index, draw.distanceSquared);
        found->second = std::min(found->second, draw.distanceSquared);
    }
    std::stable_sort(
        opaqueDraws.begin(),
        opaqueDraws.end(),
        [&](const Draw &left, const Draw &right)
        {
            const float leftDistance = instanceDistance[left.instance.index];
            const float rightDistance = instanceDistance[right.instance.index];
            return leftDistance != rightDistance ? leftDistance < rightDistance
                : left.instance.index < right.instance.index;
        });
    std::stable_sort(
        transparentDraws.begin(),
        transparentDraws.end(),
        [](const Draw &left, const Draw &right)
        {
            return left.distanceSquared > right.distanceSquared;
        });
    // Joint palette rows for every skinned draw before any is submitted. A row allocation may grow the palette (a new
    // texture): draws uploaded before it wrote their joints into the old texture and upload again into the new one
    // (unwritten rows hold undefined data: a skin flung across the screen for a frame), and no pass submitted earlier
    // in the frame can be left reading the old one.
    for (uint32_t paletteGeneration = UINT32_MAX; paletteGeneration != m_jointPaletteGeneration;)
    {
        paletteGeneration = m_jointPaletteGeneration;
        for (const Draw &draw : opaqueDraws)
        {
            if (draw.pSkin != nullptr)
            {
                jointPaletteRow(draw);
            }
        }
    }
    std::vector<Draw> instanced;
    std::vector<SkinnedRun> runs;
    // The instanced draws bind materials like static placements, so they also need the static programs' uniforms.
    if (bgfx::isValid(m_skinnedInstancedProgramHandle) && bgfx::isValid(m_staticUniformHandle) && m_skinnedInstancing)
    {
        // Skinned creatures lit only by the shared sun and their own ambient draw instanced; point-lit, outlined,
        // hit-flashing, glow-boosted, recoloured and morphing ones keep their own draws (point lights, outline
        // shells, flashes, emission multipliers and recoloured ramps are per draw).
        std::vector<Draw> single;
        for (const Draw &draw : opaqueDraws)
        {
            const bool eligible = draw.pSkin != nullptr && draw.outlineColorAbgr == 0 && draw.hitFlash <= 0.0f
                && !draw.infected && draw.emissionMultiplier == 1.0f && draw.pRegionRecolor == nullptr
                && draw.pBurn == nullptr && draw.pLighting->pointCount == 0
                && (instanced.empty() || sameSharedLighting(*instanced.front().pLighting, *draw.pLighting));
            (eligible ? instanced : single).push_back(draw);
        }
        // Out of instance memory this frame: the rest draw one by one.
        runs = prepareInstancedSkinned(instanced, single);
        opaqueDraws = std::move(single);
    }
    // Opaque creatures that are large on screen (colour LOD 0) write their depth first, then light only the nearest
    // surface with an equal-depth test, as alpha-tested static models do (renderStatic). Creature materials are
    // double-sided and creatures overlap, and their lighting is the costly part: a corridor of about 30 swordsmen
    // took 775 -> 578 us of GPU. Smaller creatures shade fewer pixels, and a second pass over their geometry cost more
    // than it saved (LOD 1 too: -35 us in that corridor without it, and outdoors with all levels: up to +29 us). Both passes run the same programs, so their depths match exactly. A water reflection
    // draws in one pass.
    const auto prepassed = [&](const Draw &draw)
    {
        // A burning surface discards what has burnt, which the equal-depth pass after a prepass cannot.
        const auto level = m_instanceColorLevels.find(draw.instance.index);
        return !m_reflectionPass && draw.pBurn == nullptr && level != m_instanceColorLevels.end()
            && level->second == 0;
    };
    for (SkinnedRun &run : runs)
    {
        run.prepassed = prepassed(*run.pDraw);
    }
    if (!runs.empty())
    {
        submitInstancedSkinned(runs, *instanced.front().pLighting, viewId, true);
    }
    for (const Draw &draw : opaqueDraws)
    {
        if (prepassed(draw))
        {
            submit(draw, viewId, *draw.pLighting, OpaquePass::Depth);
        }
    }
    if (!runs.empty())
    {
        submitInstancedSkinned(runs, *instanced.front().pLighting, viewId, false);
    }
    for (const Draw &draw : opaqueDraws)
    {
        submit(draw, viewId, *draw.pLighting, prepassed(draw) ? OpaquePass::AfterDepth : OpaquePass::Shaded);
    }
    m_lastSubmit = {};
    collectAttachments(instances, visibleBounds);
    const ModelRenderLighting *pSharedAttachmentLighting = nullptr;
    if (!m_attachmentGroups.empty() && bgfx::isValid(m_staticProgramHandle))
    {
        // Each attachment takes its carrier's light (ambient, sun visibility, and its point lights as undirected
        // light at the attachment) and colour LOD level.
        for (size_t group = 0; group < m_attachmentGroups.size(); ++group)
        {
            for (size_t slot = 0; slot < m_attachmentGroups[group].placements.size(); ++slot)
            {
                const ModelBounds &placementBounds = m_attachmentGroups[group].bounds[slot];
                if (!placementBounds.valid || (visibleBounds && !visibleBounds(placementBounds)))
                {
                    continue;   // culled by renderStatic; its carrier's light is not needed
                }
                const ModelInstanceHandle owner = m_attachmentOwners[group][slot];
                auto found = instanceLighting.find(owner.index);
                if (found == instanceLighting.end())
                {
                    const ModelBounds *pBounds = instances.cullingBounds(owner);
                    found = instanceLighting.emplace(owner.index, lightingForBounds && pBounds != nullptr
                        ? lightingForBounds(owner, *pBounds) : lighting).first;
                }
                const ModelRenderLighting &carrier = found->second;
                pSharedAttachmentLighting = pSharedAttachmentLighting != nullptr ? pSharedAttachmentLighting : &carrier;
                ModelStaticPlacement &placement = m_attachmentGroups[group].placements[slot];
                const std::array<float, 3> position = {placement.matrix[12], placement.matrix[13],
                    placement.matrix[14]};
                for (size_t channel = 0; channel < 3; ++channel)
                {
                    placement.light[channel] = carrier.ambientColor[channel] * carrier.ambient;
                }
                placement.light[3] = carrier.direct;
                placement.sector = carrier.sector;
                placement.pointLight = {};
                for (uint32_t light = 0; light < std::min(carrier.pointCount, 12u); ++light)
                {
                    float distanceSquared = 0.0f;
                    for (size_t axis = 0; axis < 3; ++axis)
                    {
                        const float delta = carrier.pointPositions[light * 4 + axis] - position[axis];
                        distanceSquared += delta * delta;
                    }
                    const float radius = std::max(carrier.pointPositions[light * 4 + 3], 0.0001f);
                    const float attenuation = std::max(1.0f - distanceSquared / (radius * radius), 0.0f);
                    for (size_t channel = 0; channel < 3; ++channel)
                    {
                        placement.pointLight[channel] += carrier.pointColors[light * 4 + channel]
                            * carrier.pointColors[light * 4 + 3] * attenuation * attenuation;
                    }
                }
                const auto level = m_instanceColorLevels.find(owner.index);
                placement.colorLevel = !m_attachmentStandIns[group] && level != m_instanceColorLevels.end()
                    ? int32_t(level->second) : -1;   // a stand-in picks its own level by projected size
            }
        }
    }
    if (pSharedAttachmentLighting != nullptr)
    {
        ModelRenderLighting shared = *pSharedAttachmentLighting;
        shared.ambient = 1.0f;
        shared.ambientColor = {1.0f, 1.0f, 1.0f};
        shared.direct = 1.0f;
        shared.pointCount = 0;
        renderStatic(m_attachmentGroups, viewId, cameraPosition, shared, pSkyEnvironment, visibleBounds, focalPixels,
            forcedLod, float(std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch())
                .count() - m_attachmentClockOrigin), transparentView);
    }
    for (const Draw &draw : fireDraws)
    {
        submitBurnFire(draw, transparentView == UINT16_MAX ? viewId : transparentView);
    }
    for (const Draw &draw : transparentDraws)
    {
        submit(draw, transparentView == UINT16_MAX ? viewId : transparentView, *draw.pLighting);
    }
    if (!shieldDraws.empty() && ensureShieldShellProgram())
    {
        for (const Draw &draw : shieldDraws)
        {
            submitShieldShell(draw, transparentView == UINT16_MAX ? viewId : transparentView, cameraPosition);
        }
    }
    for (const ModelInstanceHandle handle : instances.handles())
    {
        if (!m_reflectionPass && instances.isVisible(handle) && instances.areNodeMarkersVisible(handle))
        {
            const ModelBounds *pBounds = instances.cullingBounds(handle);
            if (pBounds == nullptr || (pBounds->valid && visibleBounds && !visibleBounds(*pBounds)))
            {
                continue;
            }
            if (const ModelPose *pPose = instances.pose(handle, false))
            {
                bindSunShadows();
                submitNodeMarkers(*pPose, viewId);
            }
        }
    }
}

void ModelRenderer::renderPortrait(const ModelInstanceSystem &instances, ModelInstanceHandle handle, uint16_t viewId,
    const std::array<float, 3> &cameraPosition, const ModelRenderLighting &lighting, bool singleVariant)
{
    const std::shared_ptr<const ModelAsset> asset = instances.sharedAsset(handle);
    const ModelPose *pPose = instances.pose(handle, false);
    const uint32_t variant = instances.materialVariant(handle);
    const AssetResources *pResources = bgfx::isValid(m_programHandle)
        ? prepare(asset, nullptr, singleVariant ? std::optional(variant) : std::nullopt) : nullptr;
    if (asset == nullptr || pPose == nullptr || pResources == nullptr)
    {
        return;
    }
    // The world's sky environment stays as it is (the portrait has no sky reflection); one is made only when none
    // exists yet, so the samplers have a texture.
    if (!bgfx::isValid(m_environmentTextureHandle))
    {
        prepareEnvironment(nullptr);
    }
    // The world's sun shadow maps do not cover the portrait: its draws read a disabled flag instead.
    const std::array<std::array<float, 4>, 4> shadowParams = m_shadowParams;
    m_shadowParams[0][0] = 0;
    m_portraitPass = true;
    m_lastSubmit = {};
    const std::array<std::array<float, 4>, 3> fog = {lighting.fogColor, lighting.fogDensities, lighting.fogDistances};
    const float camera[4] = {cameraPosition[0], cameraPosition[1], cameraPosition[2], 0};
    bgfx::setUniform(m_fogUniformHandle, fog.data(), 3);
    bgfx::setUniform(m_skyFogUniformHandle, lighting.skyFog.data(), uint16_t(lighting.skyFog.size()));
    bgfx::setUniform(m_cameraUniformHandle, camera);
    bgfx::setUniform(m_shadowParamsUniformHandle, m_shadowParams.data(), 4);
    // Uniform values persist between draws in render order: the portrait view follows the bloom view, whose last
    // glow submission would otherwise turn every portrait draw into its (black) glow output.
    const float noGlow[4] = {};
    bgfx::setUniform(m_glowUniformHandle, noGlow);

    std::vector<Draw> draws;
    for (size_t nodeIndex = 0; nodeIndex < asset->nodes.size(); ++nodeIndex)
    {
        const int meshIndex = asset->nodes[nodeIndex].meshIndex;
        if (meshIndex >= 0 && size_t(meshIndex) < pResources->meshes.size() && nodeIndex < pPose->globalMatrices.size()
            && modelMatrixVisible(pPose->globalMatrices[nodeIndex]))
        {
            appendMeshDraws(draws, *asset, *pResources, *pPose, nodeIndex, uint32_t(meshIndex), variant, 0, handle);
        }
    }
    for (Draw &draw : draws)
    {
        draw.pLighting = &lighting;
        if (draw.pMaterial->alphaMode != ModelAlphaMode::Blend)
        {
            submit(draw, viewId, lighting);
        }
    }

    std::vector<ModelStaticGroup> attachments;
    for (const ModelAttachment &attachment : instances.attachments(handle))
    {
        const ModelMatrix *pMatrix = instances.nodeMatrix(handle, attachment.nodeIndex);
        if (pMatrix == nullptr || !modelMatrixVisible(*pMatrix))
        {
            continue;
        }
        attachments.push_back({attachment.asset, attachment.materialVariant});
        ModelStaticGroup &group = attachments.back();
        ModelStaticPlacement placement;
        placement.matrix = attachment.placed(*pMatrix);
        for (size_t channel = 0; channel < 3; ++channel)
        {
            placement.light[channel] = lighting.ambientColor[channel] * lighting.ambient;
        }
        placement.light[3] = lighting.direct;
        placement.colorLevel = 0;
        group.bounds.push_back(group.placementBounds(placement));
        group.placements.push_back(placement);
    }
    if (!attachments.empty() && bgfx::isValid(m_staticProgramHandle))
    {
        ModelRenderLighting shared = lighting;
        shared.ambient = 1.0f;
        shared.ambientColor = {1.0f, 1.0f, 1.0f};
        shared.direct = 1.0f;
        shared.pointCount = 0;
        submitStatic(attachments, viewId, cameraPosition, shared, {}, 0, 0, 0.0f, UINT16_MAX);
    }
    for (const Draw &draw : draws)
    {
        if (draw.pMaterial->alphaMode == ModelAlphaMode::Blend)
        {
            submit(draw, viewId, lighting);
        }
    }
    const ModelShieldShell *pShield = instances.shieldShell(handle);
    if (pShield != nullptr && pShield->strength > 0.0f && ensureShieldShellProgram())
    {
        for (Draw &draw : draws)
        {
            if (draw.pSkin != nullptr || draw.pVertices != nullptr)
            {
                draw.pShield = pShield;
                submitShieldShell(draw, viewId, cameraPosition);
            }
        }
    }
    m_shadowParams = shadowParams;
    m_portraitPass = false;
    m_lastSubmit = {};
}

void ModelRenderer::destroyEnvironment(bool destroyGpu)
{
    if (destroyGpu && BgfxContext::isBgfxInitialized())
    {
        for (const bgfx::TextureHandle handle : {m_environmentTextureHandle, m_environmentBrdfTextureHandle})
        {
            if (bgfx::isValid(handle))
            {
                bgfx::destroy(handle);
            }
        }
    }
    m_environmentTextureHandle = BGFX_INVALID_HANDLE;
    m_environmentBrdfTextureHandle = BGFX_INVALID_HANDLE;
    m_environmentKey.clear();
    m_environmentMaxLod = 0;
}

void ModelRenderer::prepareEnvironment(const ModelSkyEnvironment *pSkyEnvironment)
{
    const std::string key = pSkyEnvironment != nullptr ? pSkyEnvironment->key : std::string();
    if (bgfx::isValid(m_environmentTextureHandle) && key == m_environmentKey)
    {
        return;
    }
    if (bgfx::isValid(m_environmentTextureHandle))
    {
        bgfx::destroy(m_environmentTextureHandle);
        m_environmentTextureHandle = BGFX_INVALID_HANDLE;
    }
    if (!bgfx::isValid(m_environmentBrdfTextureHandle))
    {
        const std::vector<uint8_t> pixels = prepareModelEnvironmentBrdf();
        m_environmentBrdfTextureHandle = bgfx::createTexture2D(ModelEnvironmentBrdfSize, ModelEnvironmentBrdfSize,
            false, 1, bgfx::TextureFormat::RGBA8, BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP,
            bgfx::copy(pixels.data(), uint32_t(pixels.size())));
        if (!bgfx::isValid(m_environmentBrdfTextureHandle))
        {
            throw std::runtime_error("Cannot allocate model environment BRDF texture");
        }
    }
    // Outdoors the sky's cloud plane; an enclosed room gets a neutral room environment instead (dark floor, lit walls),
    // which the renderer tints per frame by the room's ambient and light colour.
    const std::vector<ModelEnvironmentMip> mips = pSkyEnvironment != nullptr
        ? prepareModelSkyEnvironment(*pSkyEnvironment) : prepareModelRoomEnvironment();
    m_environmentTextureHandle = bgfx::createTextureCube(mips.front().size, true, 1,
        bgfx::TextureFormat::RGBA16F, BGFX_SAMPLER_U_CLAMP | BGFX_SAMPLER_V_CLAMP | BGFX_SAMPLER_W_CLAMP);
    if (!bgfx::isValid(m_environmentTextureHandle))
    {
        throw std::runtime_error("Cannot allocate model environment texture");
    }
    for (uint8_t level = 0; level < mips.size(); ++level)
    {
        for (uint8_t face = 0; face < 6; ++face)
        {
            const ModelEnvironmentMip &mip = mips[level];
            const std::vector<uint16_t> &pixels = mip.rgbaHalfFaces[face];
            bgfx::updateTextureCube(m_environmentTextureHandle, 0, face, level, 0, 0, mip.size, mip.size,
                bgfx::copy(pixels.data(), uint32_t(pixels.size() * sizeof(uint16_t))));
        }
    }
    m_environmentMaxLod = float(mips.size() - 1);
    m_environmentKey = key;
}

ModelRenderer::PreparedTextures ModelRenderer::prepareTextures(
    const std::vector<std::shared_ptr<const ModelAsset>> &assets) const
{
    struct Request
    {
        uint64_t key = 0;
        const ModelImage *pImage = nullptr;
        MaterialImageUse use;
    };
    std::vector<Request> requests;
    std::unordered_set<uint64_t> requested;
    for (const std::shared_ptr<const ModelAsset> &asset : assets)
    {
        if (asset == nullptr || m_assets.contains(asset.get()))
        {
            continue;
        }
        for (const ModelMaterial &material : asset->materials)
        {
            for (const MaterialImageUse &use : materialImageUses(material))
            {
                if (use.imageIndex < 0 || size_t(use.imageIndex) >= asset->images.size())
                {
                    continue;
                }
                const ModelImage &image = asset->images[size_t(use.imageIndex)];
                const uint64_t key = sharedTextureKey(image, use);
                const auto shared = m_sharedTextures.find(key);
                if ((shared == m_sharedTextures.end() || !bgfx::isValid(shared->second.handle))
                    && requested.insert(key).second)
                {
                    requests.push_back({key, &image, use});
                }
            }
        }
    }
    // A texture that fails here is left out; prepare reads it again and reports the error as before.
    std::vector<std::optional<PreparedModelTexture>> decoded(requests.size());
    parallelFor(requests.size(), [&requests, &decoded](size_t index)
    {
        const Request &request = requests[index];
        try
        {
            decoded[index] = prepareTexture(*request.pImage, request.use.semantic, request.use.alphaCutoff,
                request.use.mips);
        }
        catch (const std::exception &)
        {
        }
    });
    PreparedTextures prepared;
    for (size_t index = 0; index < requests.size(); ++index)
    {
        if (decoded[index])
        {
            prepared.byKey.emplace(requests[index].key, std::move(*decoded[index]));
        }
    }
    return prepared;
}

const ModelRenderer::AssetResources *ModelRenderer::prepare(std::shared_ptr<const ModelAsset> asset,
    PreparedTextures *pPrepared, std::optional<uint32_t> onlyVariant)
{
    if (asset == nullptr)
    {
        return nullptr;
    }
    const auto existing = m_assets.find(asset.get());
    if (existing != m_assets.end())
    {
        if (!existing->second.onlyVariant || existing->second.onlyVariant == onlyVariant)
        {
            return &existing->second;
        }
        destroy(existing->second);
        m_assets.erase(existing);
    }

    AssetResources resources;
    resources.asset = asset;
    resources.onlyVariant = onlyVariant;
    resources.textures.reserve(asset->materials.size() * 3);
    resources.materialTextures.reserve(asset->materials.size());
    const auto textureFor = [&](const MaterialImageUse &use)
    {
        if (use.imageIndex < 0)
        {
            return bgfx::TextureHandle{bgfx::kInvalidHandle};
        }
        for (const AssetResources::Texture &texture : resources.textures)
        {
            if (texture.imageIndex == use.imageIndex && texture.semantic == int(use.semantic)
                && texture.alphaCutoff == use.alphaCutoff && texture.mips == use.mips)
            {
                return texture.handle;
            }
        }
        const ModelImage &image = asset->images.at(use.imageIndex);
        const uint64_t key = sharedTextureKey(image, use);
        SharedTexture &shared = m_sharedTextures[key];
        if (!bgfx::isValid(shared.handle))
        {
            std::optional<PreparedModelTexture> prepared;
            if (pPrepared != nullptr)
            {
                const auto found = pPrepared->byKey.find(key);
                if (found != pPrepared->byKey.end())
                {
                    prepared = std::move(found->second);
                    pPrepared->byKey.erase(found);
                }
            }
            shared.handle = uploadTexture(prepared ? *prepared
                : prepareTexture(image, use.semantic, use.alphaCutoff, use.mips));
        }
        ++shared.references;
        resources.textures.push_back({use.imageIndex, int(use.semantic), use.alphaCutoff, use.mips, shared.handle,
            key});
        return shared.handle;
    };
    try
    {
        std::vector<bool> used;
        if (onlyVariant)
        {
            used.resize(asset->materials.size());
            for (const ModelMesh &mesh : asset->meshes)
            {
                for (const ModelPrimitive &primitive : mesh.primitives)
                {
                    const int index = primitive.materialIndices[*onlyVariant];
                    if (index >= 0)
                    {
                        used[index] = true;
                    }
                }
            }
        }
        for (const ModelMaterial &material : asset->materials)
        {
            if (onlyVariant && !used[resources.materialTextures.size()])
            {
                resources.materialTextures.emplace_back();
                continue;
            }
            const auto uses = materialImageUses(material);
            resources.materialTextures.push_back({
                textureFor(uses[0]),
                textureFor(uses[1]),
                textureFor(uses[2]),
                textureFor(uses[3]),
                createRampTexture(material),
                textureFor(uses[4]),
                // Its programs load with the first emissive texture; models without one never ask for them.
                uses[5].imageIndex >= 0 && ensureEmissivePrograms() ? textureFor(uses[5])
                    : bgfx::TextureHandle{bgfx::kInvalidHandle},
                textureFor(uses[6]),
            });
            if (bgfx::isValid(resources.materialTextures.back().regionRamps))
            {
                // Not an image: listed for destruction only (imageIndex -1 never matches a lookup).
                resources.textures.push_back({-1, 0, 0, false, resources.materialTextures.back().regionRamps});
            }
        }
    }
    catch (...)
    {
        destroy(resources);
        throw;
    }
    resources.meshes.reserve(asset->meshes.size());
    for (const ModelMesh &mesh : asset->meshes)
    {
        MeshResources meshResources;
        meshResources.primitives.reserve(mesh.primitives.size());
        for (const ModelPrimitive &primitive : mesh.primitives)
        {
            PrimitiveResources primitiveResources;
            primitiveResources.indexCount = static_cast<uint32_t>(primitive.indices.size());
            if (!primitive.vertices.empty() && !primitive.indices.empty())
            {
                std::vector<ColoredVertex> colored(primitive.vertices.size());
                for (size_t index = 0; index < colored.size(); ++index)
                {
                    colored[index] = {primitive.vertices[index],
                        primitive.colors.empty() ? std::array<uint8_t, 4>{255, 255, 255, 255} : primitive.colors[index]};
                }
                primitiveResources.vertexBuffer = bgfx::createVertexBuffer(
                    bgfx::copy(colored.data(), uint32_t(colored.size() * sizeof(ColoredVertex))), coloredVertexLayout());
                if (!primitive.influences.empty() && primitive.morphTargets.empty())
                {
                    std::vector<SkinnedVertex> vertices(primitive.vertices.size());
                    for (size_t index = 0; index < vertices.size(); ++index)
                    {
                        vertices[index] = {primitive.vertices[index], primitive.influences[index]};
                    }
                    primitiveResources.skinnedVertexBuffer = bgfx::createVertexBuffer(
                        bgfx::copy(vertices.data(), uint32_t(vertices.size() * sizeof(SkinnedVertex))),
                        skinnedVertexLayout());
                    if (!bgfx::isValid(primitiveResources.skinnedVertexBuffer))
                    {
                        throw std::runtime_error("Cannot allocate model skin vertex buffer");
                    }
                }
                primitiveResources.indexBuffer = bgfx::createIndexBuffer(
                    bgfx::copy(
                        primitive.indices.data(),
                        static_cast<uint32_t>(primitive.indices.size() * sizeof(uint32_t))),
                    BGFX_BUFFER_INDEX32);
                std::array<float, 3> min = primitive.vertices.front().position;
                std::array<float, 3> max = min;
                for (const ModelVertex &vertex : primitive.vertices)
                {
                    for (size_t axis = 0; axis < 3; ++axis)
                    {
                        min[axis] = std::min(min[axis], vertex.position[axis]);
                        max[axis] = std::max(max[axis], vertex.position[axis]);
                    }
                }
                std::vector<float> jointWeights;
                for (const ModelVertexInfluences &influence : primitive.influences)
                {
                    for (size_t slot = 0; slot < influence.weights.size(); ++slot)
                    {
                        if (influence.weights[slot] > 0.0f)
                        {
                            if (influence.joints[slot] >= jointWeights.size())
                            {
                                jointWeights.resize(size_t(influence.joints[slot]) + 1, 0.0f);
                            }
                            jointWeights[influence.joints[slot]] += influence.weights[slot];
                        }
                    }
                }
                for (size_t axis = 0; axis < 3; ++axis)
                {
                    primitiveResources.center[axis] = (min[axis] + max[axis]) * 0.5f;
                }
                if (!jointWeights.empty())
                {
                    primitiveResources.anchorJoint =
                        int(std::max_element(jointWeights.begin(), jointWeights.end()) - jointWeights.begin());
                }
            }
            meshResources.primitives.push_back(primitiveResources);
        }
        resources.meshes.push_back(std::move(meshResources));
    }
    ModelPose rest;
    resetModelPose(*asset, rest);
    evaluateModelHierarchy(*asset, identityModelMatrix(), rest);
    resources.restMatrices = rest.globalMatrices;
    resources.height = asset->staticBounds.valid ? asset->staticBounds.max[1] - asset->staticBounds.min[1] : 0.0f;
    return &m_assets.emplace(asset.get(), std::move(resources)).first->second;
}

void ModelRenderer::pruneUnusedAssets()
{
    for (auto entry = m_assets.begin(); entry != m_assets.end();)
    {
        if (entry->second.asset.use_count() == 1)
        {
            destroy(entry->second);
            entry = m_assets.erase(entry);
        }
        else
        {
            ++entry;
        }
    }
}

void ModelRenderer::destroy(AssetResources &resources)
{
    for (const AssetResources::RecoloredRamps &ramps : resources.recoloredRamps)
    {
        if (bgfx::isValid(ramps.handle))
        {
            bgfx::destroy(ramps.handle);
        }
    }
    resources.recoloredRamps.clear();
    for (const AssetResources::Texture &texture : resources.textures)
    {
        if (texture.sharedKey != 0)
        {
            const auto shared = m_sharedTextures.find(texture.sharedKey);
            if (shared != m_sharedTextures.end() && --shared->second.references == 0)
            {
                bgfx::destroy(shared->second.handle);
                m_sharedTextures.erase(shared);
            }
        }
        else if (bgfx::isValid(texture.handle))
        {
            bgfx::destroy(texture.handle);
        }
    }
    for (MeshResources &mesh : resources.meshes)
    {
        for (PrimitiveResources &primitive : mesh.primitives)
        {
            if (bgfx::isValid(primitive.skinnedVertexBuffer))
            {
                bgfx::destroy(primitive.skinnedVertexBuffer);
            }
            if (bgfx::isValid(primitive.vertexBuffer))
            {
                bgfx::destroy(primitive.vertexBuffer);
            }
            if (bgfx::isValid(primitive.indexBuffer))
            {
                bgfx::destroy(primitive.indexBuffer);
            }
        }
    }
}
}
