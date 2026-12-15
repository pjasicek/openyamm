#include "game/render/SpellAreaMarkerRenderer.h"

#include "game/render/RuntimeShader.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <iostream>

namespace OpenYAMM::Game
{
namespace
{
constexpr size_t GridResolution = 24;
constexpr float RefreshIntervalSeconds = 1.0f / 30.0f;
constexpr float RetargetDistance = 72.0f;
// Above the floor, so the disc does not flicker into it.
constexpr float HeightOffset = 7.0f;

std::array<float, 4> colorFromAbgr(uint32_t abgr)
{
    return {
        float(abgr & 0xffu) / 255.0f,
        float((abgr >> 8) & 0xffu) / 255.0f,
        float((abgr >> 16) & 0xffu) / 255.0f,
        1.0f};
}
}

void SpellAreaMarkerRenderer::render(
    uint16_t viewId,
    const GameplaySpellTargetingOverlayRenderer::AreaMarkerVisualPolicy &policy,
    const bx::Vec3 &center,
    float timeSeconds,
    const FloorHeight &floorHeight,
    bool clearFog)
{
    if (policy.radius <= 0.0f || (!bgfx::isValid(m_program) && (m_initializeAttempted || !initialize())))
    {
        return;
    }

    const float deltaX = center.x - m_meshCenter.x;
    const float deltaY = center.y - m_meshCenter.y;
    const float deltaZ = center.z - m_meshCenter.z;
    const float threshold = std::min(RetargetDistance, policy.radius * 0.1f);
    const bool moved = deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ >= threshold * threshold;
    const bool changed = m_vertices.empty() || m_meshSpellId != policy.spellId
        || std::abs(m_meshRadius - policy.radius) > 0.01f || moved;

    if (changed && (m_vertices.empty() || timeSeconds - m_meshBuiltAtSeconds >= RefreshIntervalSeconds
                       || timeSeconds < m_meshBuiltAtSeconds))
    {
        rebuildMesh(center, policy.radius, floorHeight);
        m_meshSpellId = policy.spellId;
        m_meshBuiltAtSeconds = timeSeconds;
    }

    const uint32_t vertexCount = uint32_t(m_vertices.size());

    if (vertexCount == 0 || bgfx::getAvailTransientVertexBuffer(vertexCount, m_layout) < vertexCount)
    {
        return;
    }

    bgfx::TransientVertexBuffer vertexBuffer = {};
    bgfx::allocTransientVertexBuffer(&vertexBuffer, vertexCount, m_layout);
    std::memcpy(vertexBuffer.data, m_vertices.data(), m_vertices.size() * sizeof(Vertex));

    const std::array<float, 4> params0 = {timeSeconds, policy.shaderSpeed, 0.86f, 0.0f};
    const std::array<float, 4> params1 = {
        policy.shaderFrequency, policy.shaderPrimaryBandWidth, policy.shaderSecondaryBandWidth, 0.0f};
    const std::array<float, 4> colorA = colorFromAbgr(policy.baseColorAbgr);
    const std::array<float, 4> colorB = colorFromAbgr(policy.accentColorAbgr);

    if (clearFog)
    {
        // Linear fog that starts past any distance: no fog, full alpha.
        const std::array<float, 4> densities = {0.0f, 0.0f, 0.0f, 1.0f};
        const std::array<float, 4> distances = {1.0e9f, 2.0e9f, 3.0e9f, 0.0f};
        bgfx::setUniform(m_fogDensitiesUniform, densities.data());
        bgfx::setUniform(m_fogDistancesUniform, distances.data());
    }

    float transform[16] = {};
    bx::mtxIdentity(transform);
    bgfx::setTransform(transform);
    bgfx::setVertexBuffer(0, &vertexBuffer, 0, vertexCount);
    bgfx::setUniform(m_params0Uniform, params0.data());
    bgfx::setUniform(m_params1Uniform, params1.data());
    bgfx::setUniform(m_colorAUniform, colorA.data());
    bgfx::setUniform(m_colorBUniform, colorB.data());
    bgfx::setState(
        BGFX_STATE_WRITE_RGB | BGFX_STATE_WRITE_A | BGFX_STATE_DEPTH_TEST_LEQUAL | BGFX_STATE_BLEND_ALPHA
        | BGFX_STATE_MSAA);
    bgfx::submit(viewId, m_program);
}

void SpellAreaMarkerRenderer::rebuildMesh(const bx::Vec3 &center, float radius, const FloorHeight &floorHeight)
{
    m_vertices.clear();
    m_vertices.reserve(GridResolution * GridResolution * 12);
    m_meshCenter = center;
    m_meshRadius = radius;

    const float cellHalfSize = radius / float(GridResolution);
    const auto floorPoint = [&](float x, float y) -> bx::Vec3
    {
        const float z = floorHeight ? floorHeight(x, y) : center.z;
        return {x, y, z + HeightOffset};
    };
    const auto append = [this](const bx::Vec3 &position, float u, float v)
    {
        m_vertices.push_back({position.x, position.y, position.z, u, v});
    };

    // Each cell inside the circle is four triangles round its centre, so the disc bends with the floor.
    for (size_t yIndex = 0; yIndex < GridResolution; ++yIndex)
    {
        const float v0 = float(yIndex) / float(GridResolution);
        const float v1 = float(yIndex + 1) / float(GridResolution);
        const float localY0 = (v0 - 0.5f) * radius * 2.0f;
        const float localY1 = (v1 - 0.5f) * radius * 2.0f;

        for (size_t xIndex = 0; xIndex < GridResolution; ++xIndex)
        {
            const float u0 = float(xIndex) / float(GridResolution);
            const float u1 = float(xIndex + 1) / float(GridResolution);
            const float localX0 = (u0 - 0.5f) * radius * 2.0f;
            const float localX1 = (u1 - 0.5f) * radius * 2.0f;
            const float localCenterX = (localX0 + localX1) * 0.5f;
            const float localCenterY = (localY0 + localY1) * 0.5f;
            const float nearestX = std::max(std::abs(localCenterX) - cellHalfSize, 0.0f);
            const float nearestY = std::max(std::abs(localCenterY) - cellHalfSize, 0.0f);

            if (nearestX * nearestX + nearestY * nearestY > radius * radius)
            {
                continue;
            }

            const bx::Vec3 topLeft = floorPoint(center.x + localX0, center.y + localY0);
            const bx::Vec3 topRight = floorPoint(center.x + localX1, center.y + localY0);
            const bx::Vec3 bottomLeft = floorPoint(center.x + localX0, center.y + localY1);
            const bx::Vec3 bottomRight = floorPoint(center.x + localX1, center.y + localY1);
            const bx::Vec3 middle = floorPoint(center.x + localCenterX, center.y + localCenterY);
            const float middleU = (u0 + u1) * 0.5f;
            const float middleV = (v0 + v1) * 0.5f;

            append(topLeft, u0, v0);
            append(topRight, u1, v0);
            append(middle, middleU, middleV);
            append(topRight, u1, v0);
            append(bottomRight, u1, v1);
            append(middle, middleU, middleV);
            append(bottomRight, u1, v1);
            append(bottomLeft, u0, v1);
            append(middle, middleU, middleV);
            append(bottomLeft, u0, v1);
            append(topLeft, u0, v0);
            append(middle, middleU, middleV);
        }
    }
}

void SpellAreaMarkerRenderer::shutdown(bool destroyGpu)
{
    if (destroyGpu)
    {
        for (bgfx::UniformHandle *pUniform : {&m_params0Uniform, &m_params1Uniform, &m_colorAUniform,
                 &m_colorBUniform, &m_fogDensitiesUniform, &m_fogDistancesUniform})
        {
            if (bgfx::isValid(*pUniform))
            {
                bgfx::destroy(*pUniform);
            }
        }

        if (bgfx::isValid(m_program))
        {
            bgfx::destroy(m_program);
        }
    }

    *this = SpellAreaMarkerRenderer{};
}

bool SpellAreaMarkerRenderer::initialize()
{
    m_initializeAttempted = true;
    m_layout.begin()
        .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
        .add(bgfx::Attrib::TexCoord0, 2, bgfx::AttribType::Float)
        .end();
    m_program = loadRuntimeProgram("vs_spell_area_preview", "fs_spell_area_preview");
    m_params0Uniform = bgfx::createUniform("u_spellAreaParams0", bgfx::UniformType::Vec4);
    m_params1Uniform = bgfx::createUniform("u_spellAreaParams1", bgfx::UniformType::Vec4);
    m_colorAUniform = bgfx::createUniform("u_spellAreaColorA", bgfx::UniformType::Vec4);
    m_colorBUniform = bgfx::createUniform("u_spellAreaColorB", bgfx::UniformType::Vec4);
    m_fogDensitiesUniform = bgfx::createUniform("u_fogDensities", bgfx::UniformType::Vec4);
    m_fogDistancesUniform = bgfx::createUniform("u_fogDistances", bgfx::UniformType::Vec4);

    if (!bgfx::isValid(m_program))
    {
        std::cerr << "Spell area marker rendering unavailable (vs/fs_spell_area_preview)\n";
        shutdown(true);
        m_initializeAttempted = true;
        return false;
    }

    return true;
}
}
