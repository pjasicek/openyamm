#pragma once

#include "game/render/SoftParticleDepth.h"

#include <bgfx/bgfx.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct WorldFxParticleVertex
{
    float x;
    float y;
    float z;
    float u;
    float v;
    uint32_t abgr;
    // Soft particles: the place on the sprite (-1 to 1) and softParticleThickness(), 0 = a flat sprite.
    float softX = 0.0f;
    float softY = 0.0f;
    float softThickness = 0.0f;

    static void init();

    static bgfx::VertexLayout ms_layout;
};

struct WorldFxParticleTexture
{
    std::string textureName;
    int width = 0;
    int height = 0;
    bgfx::TextureHandle textureHandle = BGFX_INVALID_HANDLE;
};

class WorldFxRenderResources
{
public:
    static constexpr size_t ParticleMaterialCount = 6;
    static constexpr size_t ParticleBlendModeCount = 2;
    static constexpr size_t ParticleBatchCount = ParticleMaterialCount * ParticleBlendModeCount;

    void reset();
    void shutdown();

    bool isReady() const;

    bgfx::ProgramHandle particleProgramHandle() const;
    void setParticleProgramHandle(bgfx::ProgramHandle handle);

    bgfx::UniformHandle particleParamsUniformHandle() const;
    void setParticleParamsUniformHandle(bgfx::UniformHandle handle);

    bgfx::UniformHandle textureSamplerHandle() const;
    void setTextureSamplerHandle(bgfx::UniformHandle handle);

    const std::array<uint16_t, ParticleMaterialCount> &particleTextureHandleIndices() const;
    std::array<uint16_t, ParticleMaterialCount> &particleTextureHandleIndices();

    const std::array<std::vector<WorldFxParticleVertex>, ParticleBatchCount> &particleVertexBatches() const;
    std::array<std::vector<WorldFxParticleVertex>, ParticleBatchCount> &particleVertexBatches();

    const WorldFxParticleTexture *findParticleTexture(const std::string &textureName) const;
    void addParticleTexture(WorldFxParticleTexture texture);

    // Soft particles (CinematicGrading::softParticleDepth), or null: set once per frame before the effects draw.
    void setSoftParticleDepth(const SoftParticleDepth *pDepth);
    bool softParticles() const
    {
        return m_softDepth.has_value();
    }
    // The world depth and its uniforms, for a draw with one of the soft programs.
    void bindSoftParticleDepth() const;
    // Draws the particle vertices: the soft variant while soft particles are on. Binds what it needs.
    bgfx::ProgramHandle bindParticleProgram() const;

    // Bloom (CinematicGrading::glowView): additive particles and effects draw again into this view, or UINT16_MAX.
    uint16_t glowView() const
    {
        return m_glowView;
    }
    // Also forgets whether anything glowed: set once per frame before the effects draw.
    void setGlowView(uint16_t view)
    {
        m_glowView = view;
        m_glowDrawn = false;
    }
    // Whether an effect drew into the glow view since setGlowView (the bloom chain is skipped otherwise).
    bool glowDrawn() const
    {
        return m_glowDrawn;
    }
    void markGlowDrawn()
    {
        m_glowDrawn = true;
    }

private:
    std::optional<SoftParticleDepth> m_softDepth;
    bool m_softProgramAttempted = false;
    bgfx::ProgramHandle m_softParticleProgramHandle = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_softDepthSampler = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_softScreenUniform = BGFX_INVALID_HANDLE;
    uint16_t m_glowView = UINT16_MAX;
    bool m_glowDrawn = false;
    bgfx::ProgramHandle m_particleProgramHandle = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_particleParamsUniformHandle = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_textureSamplerHandle = BGFX_INVALID_HANDLE;
    std::vector<WorldFxParticleTexture> m_particleTextures;
    std::array<uint16_t, ParticleMaterialCount> m_particleTextureHandleIndices = {{
        bgfx::kInvalidHandle,
        bgfx::kInvalidHandle,
        bgfx::kInvalidHandle,
        bgfx::kInvalidHandle,
        bgfx::kInvalidHandle,
        bgfx::kInvalidHandle
    }};
    std::array<std::vector<WorldFxParticleVertex>, ParticleBatchCount> m_particleVertexBatches;
};
}
