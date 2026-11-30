#pragma once

#include "engine/render/LightGrid.h"
#include "game/fx/WorldFxSystem.h"
#include "game/render/lighting/FxLightClustering.h"

#include <bx/math.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>
#include <vector>

namespace OpenYAMM::Game
{
struct OutdoorLightSelectionBounds
{
    bx::Vec3 min = {0.0f, 0.0f, 0.0f};
    bx::Vec3 max = {0.0f, 0.0f, 0.0f};
    bool valid = false;
};

struct OutdoorSelectedFxLights
{
    static constexpr size_t MaxLights = 8;

    std::array<float, MaxLights * 4> positions = {};
    std::array<float, MaxLights * 4> colors = {};
    std::array<float, 4> params = {};
    uint32_t lightCount = 0;
    uint32_t rankedCandidateCount = 0;
    uint32_t filteredEmitterCount = 0;
};

class OutdoorLightingRuntime
{
public:
    void reset();
    // clusterThreshold: FX lights in view before nearby ones merge (FxLightClusterThresholdHigh/Low).
    void build(const WorldFxSystem &worldFxSystem, uint32_t clusterThreshold = FxLightClusterThresholdHigh);
    void build(const std::vector<WorldFxLightEmitter> &lightEmitters,
        uint32_t clusterThreshold = FxLightClusterThresholdHigh);
    uint32_t clusterThreshold() const
    {
        return m_clusterThreshold;
    }
    // Changes with every build and reset: what a caller derived from the lights holds while it stays the same.
    uint64_t revision() const
    {
        return m_revision;
    }

    OutdoorSelectedFxLights selectForBounds(
        const bx::Vec3 &fallbackReferencePosition,
        const OutdoorLightSelectionBounds &bounds) const;
    // No point lights, only the surfaces' ambient and scale terms: buildings in the main view, which take their
    // lights from the light grid.
    static OutdoorSelectedFxLights ambientOnlyLights();
    std::array<float, 3> sampleLightingRgb(const bx::Vec3 &position) const;
    // Every light for the clustered light grid, coloured and scaled as the per-model light sets pack them (with the
    // OutdoorFxLightingScale creatures take); all but the authored (baked) ones are its dynamic lights.
    const std::vector<Engine::LightGridLight> &gridLights() const
    {
        return m_gridLights;
    }

    uint32_t sourceLightCount() const;
    uint32_t clusteredInputLightCount() const;
    uint32_t outputClusterLightCount() const;

    static float emitterUniformIntensity(const WorldFxLightEmitter &light);
    // What a light adds to a surface at its centre (the dynamic lights' sum on terrain and buildings, and what a
    // bake of the light holds); it falls off as (1 - d^2 / r^2)^2.
    static std::array<float, 3> surfaceLight(const WorldFxLightEmitter &light);

private:
    struct CellRange
    {
        uint32_t lightIndex = 0;
        int32_t minCellX = 0;
        int32_t maxCellX = 0;
        int32_t minCellY = 0;
        int32_t maxCellY = 0;
    };

    void indexLights();
    // The lights that reach a ground cell (indices into m_lights, ascending); none outside the indexed cells.
    std::span<const uint32_t> cellLights(int32_t cellX, int32_t cellY) const;
    std::vector<uint32_t> lightCandidatesForBounds(const OutdoorLightSelectionBounds &bounds) const;

    std::vector<WorldFxLightEmitter> m_lights;
    std::vector<Engine::LightGridLight> m_gridLights;
    // The lights of each ground cell, rebuilt in place by every build (flickering decoration lights change 60 times
    // a second): the cells from (m_cellMinX, m_cellMinY), m_cellCountX by m_cellCountY of them row by row, each the
    // range m_cellOffsets[cell] .. m_cellOffsets[cell + 1] of m_cellLightIndices.
    int32_t m_cellMinX = 0;
    int32_t m_cellMinY = 0;
    int32_t m_cellCountX = 0;
    int32_t m_cellCountY = 0;
    std::vector<uint32_t> m_cellOffsets;
    std::vector<uint32_t> m_cellLightIndices;
    std::vector<CellRange> m_cellRanges;
    // Lights too large or too far out for the cells: every query tests them.
    std::vector<uint32_t> m_globalLightIndices;
    uint64_t m_revision = 0;
    uint32_t m_sourceLightCount = 0;
    uint32_t m_clusterThreshold = FxLightClusterThresholdHigh;
    uint32_t m_clusteredInputLightCount = 0;
    uint32_t m_outputClusterLightCount = 0;
};
}
