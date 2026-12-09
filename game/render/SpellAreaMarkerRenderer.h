#pragma once

#include "game/ui/GameplaySpellTargetingOverlayRenderer.h"

#include <bgfx/bgfx.h>
#include <bx/math.h>

#include <cstdint>
#include <functional>
#include <vector>

namespace OpenYAMM::Game
{
// The ground marker of a spell waiting for its point (GameplaySpellTargetingOverlayRenderer::AreaMarkerVisualPolicy:
// Meteor Shower, Starburst, Arcane Cage, Warding Rune): a disc drawn by vs/fs_spell_area_preview, laid on the floor
// under it. Shared by the outdoor and indoor renderers; drawn into their transparent view, depth-tested. GPU
// resources are created on first use.
class SpellAreaMarkerRenderer
{
public:
    // The floor's height at a point under the marker (the terrain or a building's roof outdoors; indoors the target
    // point's own floor).
    using FloorHeight = std::function<float(float x, float y)>;

    // The shader fogs the marker with u_fogColor, u_fogDensities, u_fogDistances and u_cameraPosition: the outdoor
    // renderer sets its fog before the call; clearFog draws the marker unfogged instead (indoors).
    void render(
        uint16_t viewId,
        const GameplaySpellTargetingOverlayRenderer::AreaMarkerVisualPolicy &policy,
        const bx::Vec3 &center,
        float timeSeconds,
        const FloorHeight &floorHeight,
        bool clearFog);
    void shutdown(bool destroyGpu);

private:
    struct Vertex
    {
        float x;
        float y;
        float z;
        float u;
        float v;
    };

    bool initialize();
    void rebuildMesh(const bx::Vec3 &center, float radius, const FloorHeight &floorHeight);

    bgfx::VertexLayout m_layout;
    bgfx::ProgramHandle m_program = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_params0Uniform = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_params1Uniform = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_colorAUniform = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_colorBUniform = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_fogDensitiesUniform = BGFX_INVALID_HANDLE;
    bgfx::UniformHandle m_fogDistancesUniform = BGFX_INVALID_HANDLE;
    bool m_initializeAttempted = false;

    // The mesh follows the floor, so it is rebuilt only when the marker moves or changes size, at most 30 times a
    // second.
    std::vector<Vertex> m_vertices;
    uint32_t m_meshSpellId = 0;
    bx::Vec3 m_meshCenter = {0.0f, 0.0f, 0.0f};
    float m_meshRadius = 0.0f;
    float m_meshBuiltAtSeconds = -1000.0f;
};
}
