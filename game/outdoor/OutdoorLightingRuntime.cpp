#include "game/outdoor/OutdoorLightingRuntime.h"

#include "game/render/lighting/FxLightClustering.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
namespace
{
constexpr float OutdoorFxLightGridCellSize = 512.0f;
constexpr float OutdoorLocalFxLightSelectionPadding = 96.0f;
constexpr float OutdoorMaxUniformFxLightIntensity = 2.5f;
constexpr float OutdoorFxLightingAmbient = 1.0f;
constexpr float OutdoorFxLightingScale = 1.6f;
constexpr float OutdoorFxClusterCellSize = 768.0f;
constexpr float MaxOutdoorFxClusterRadius = 960.0f;
constexpr float OutdoorLargeLightRadius = 8192.0f;
// The cells cover at most this many to each side of the origin (131072 units, twice the largest map's half side); a
// light reaching further out is tested by every query instead.
constexpr float OutdoorFxLightGridCellLimit = 256.0f;

float redChannel(uint32_t colorAbgr)
{
    return static_cast<float>(colorAbgr & 0xffu) / 255.0f;
}

float greenChannel(uint32_t colorAbgr)
{
    return static_cast<float>((colorAbgr >> 8) & 0xffu) / 255.0f;
}

float blueChannel(uint32_t colorAbgr)
{
    return static_cast<float>((colorAbgr >> 16) & 0xffu) / 255.0f;
}

float alphaChannel(uint32_t colorAbgr)
{
    return static_cast<float>((colorAbgr >> 24) & 0xffu) / 255.0f;
}

bx::Vec3 outdoorBoundsCenter(const OutdoorLightSelectionBounds &bounds)
{
    return {
        (bounds.min.x + bounds.max.x) * 0.5f,
        (bounds.min.y + bounds.max.y) * 0.5f,
        (bounds.min.z + bounds.max.z) * 0.5f
    };
}

bx::Vec3 closestPointOnOutdoorBounds(const bx::Vec3 &point, const OutdoorLightSelectionBounds &bounds)
{
    return {
        std::clamp(point.x, bounds.min.x, bounds.max.x),
        std::clamp(point.y, bounds.min.y, bounds.max.y),
        std::clamp(point.z, bounds.min.z, bounds.max.z)
    };
}

float outdoorDistanceSquared(const bx::Vec3 &left, const bx::Vec3 &right)
{
    const float dx = left.x - right.x;
    const float dy = left.y - right.y;
    const float dz = left.z - right.z;
    return dx * dx + dy * dy + dz * dz;
}

int32_t outdoorFxLightGridCell(float value)
{
    return static_cast<int32_t>(std::floor(value / OutdoorFxLightGridCellSize));
}

bool outdoorLightTouchesBounds(const WorldFxLightEmitter &light, const OutdoorLightSelectionBounds &bounds)
{
    if (!bounds.valid)
    {
        return true;
    }

    const bx::Vec3 lightPosition = {light.x, light.y, light.z};
    const bx::Vec3 closestPoint = closestPointOnOutdoorBounds(lightPosition, bounds);
    const float effectiveRadius = light.radius + OutdoorLocalFxLightSelectionPadding;
    return outdoorDistanceSquared(lightPosition, closestPoint) <= effectiveRadius * effectiveRadius;
}

RenderLight renderLightFromOutdoorEmitter(const WorldFxLightEmitter &emitter)
{
    RenderLight light = {};
    light.position = {emitter.x, emitter.y, emitter.z};
    light.radius = emitter.radius;
    light.colorAbgr = emitter.colorAbgr;
    light.intensity = emitter.intensity;
    light.sectorId = emitter.sectorId;
    light.kind = emitter.kind;
    light.stableId = emitter.stableId;
    light.dynamic = true;
    light.important = emitter.important;
    return light;
}

WorldFxLightEmitter outdoorEmitterFromRenderLight(const RenderLight &light)
{
    WorldFxLightEmitter emitter = {};
    emitter.x = light.position.x;
    emitter.y = light.position.y;
    emitter.z = light.position.z;
    emitter.radius = light.radius;
    emitter.colorAbgr = light.colorAbgr;
    emitter.intensity = light.intensity;
    emitter.sectorId = light.sectorId;
    emitter.kind = light.kind;
    emitter.stableId = light.stableId;
    emitter.important = light.important;
    return emitter;
}

std::vector<WorldFxLightEmitter> buildClusteredOutdoorFxLights(
    const std::vector<WorldFxLightEmitter> &sourceLights,
    uint32_t clusterThreshold,
    uint32_t &clusteredInputLightCount,
    uint32_t &outputClusterLightCount)
{
    clusteredInputLightCount = 0;
    outputClusterLightCount = 0;

    std::vector<RenderLight> renderLights;
    renderLights.reserve(sourceLights.size());

    for (const WorldFxLightEmitter &emitter : sourceLights)
    {
        renderLights.push_back(renderLightFromOutdoorEmitter(emitter));
    }

    FxLightClusterConfig clusterConfig = {};
    clusterConfig.cellSize = OutdoorFxClusterCellSize;
    clusterConfig.thresholdPerSector = clusterThreshold;
    clusterConfig.maxClustersPerSector = clusterThreshold;
    clusterConfig.maxRadius = MaxOutdoorFxClusterRadius;
    clusterConfig.maxIntensity = OutdoorMaxUniformFxLightIntensity;
    clusterConfig.allowSectorlessLights = true;

    const FxLightClusterResult clusteredLights =
        FxLightClustering::clusterSectorFxLights(renderLights, clusterConfig);

    clusteredInputLightCount = clusteredLights.clusteredInputLights;
    outputClusterLightCount = clusteredLights.outputClusterLights;

    std::vector<WorldFxLightEmitter> emitters;
    emitters.reserve(clusteredLights.lights.size());

    for (const RenderLight &light : clusteredLights.lights)
    {
        emitters.push_back(outdoorEmitterFromRenderLight(light));
    }

    return emitters;
}

bool insertOutdoorRankedLight(
    std::array<std::pair<const WorldFxLightEmitter *, float>, OutdoorSelectedFxLights::MaxLights> &rankedLights,
    size_t &rankedLightCount,
    const WorldFxLightEmitter &light,
    float score)
{
    if (rankedLightCount == OutdoorSelectedFxLights::MaxLights && score <= rankedLights[rankedLightCount - 1].second)
    {
        return false;
    }

    size_t insertIndex = rankedLightCount;

    if (rankedLightCount < OutdoorSelectedFxLights::MaxLights)
    {
        ++rankedLightCount;
    }
    else
    {
        insertIndex = OutdoorSelectedFxLights::MaxLights - 1;
    }

    while (insertIndex > 0 && score > rankedLights[insertIndex - 1].second)
    {
        rankedLights[insertIndex] = rankedLights[insertIndex - 1];
        --insertIndex;
    }

    rankedLights[insertIndex] = {&light, score};
    return true;
}

void appendUniqueCandidate(
    std::vector<uint32_t> &candidates,
    std::vector<uint8_t> &seen,
    uint32_t lightIndex)
{
    if (lightIndex >= seen.size() || seen[lightIndex] != 0)
    {
        return;
    }

    seen[lightIndex] = 1;
    candidates.push_back(lightIndex);
}
}

void OutdoorLightingRuntime::reset()
{
    m_lights.clear();
    m_gridLights.clear();
    m_cellCountX = 0;
    m_cellCountY = 0;
    m_cellOffsets.clear();
    m_cellLightIndices.clear();
    m_globalLightIndices.clear();
    m_sourceLightCount = 0;
    m_clusteredInputLightCount = 0;
    m_outputClusterLightCount = 0;
    ++m_revision;
}

void OutdoorLightingRuntime::build(const WorldFxSystem &worldFxSystem, uint32_t clusterThreshold)
{
    build(worldFxSystem.lightEmitters(), clusterThreshold);
}

void OutdoorLightingRuntime::build(const std::vector<WorldFxLightEmitter> &lightEmitters, uint32_t clusterThreshold)
{
    reset();
    m_clusterThreshold = clusterThreshold;

    m_sourceLightCount = static_cast<uint32_t>(lightEmitters.size());
    m_lights = buildClusteredOutdoorFxLights(
        lightEmitters,
        clusterThreshold,
        m_clusteredInputLightCount,
        m_outputClusterLightCount);
    m_gridLights.reserve(m_lights.size());

    for (const WorldFxLightEmitter &light : m_lights)
    {
        const float intensity = emitterUniformIntensity(light);

        if (light.radius <= 1.0f || intensity <= 0.01f)
        {
            continue;
        }

        Engine::LightGridLight gridLight;
        gridLight.position = {light.x, light.y, light.z};
        gridLight.radius = light.radius;
        gridLight.color = {redChannel(light.colorAbgr), greenChannel(light.colorAbgr), blueChannel(light.colorAbgr)};
        gridLight.intensity = intensity * OutdoorFxLightingScale;
        gridLight.dynamic = light.kind != RenderLightKind::Static;
        m_gridLights.push_back(gridLight);
    }

    indexLights();
}

void OutdoorLightingRuntime::indexLights()
{
    m_cellRanges.clear();
    int32_t minCellX = 0;
    int32_t maxCellX = 0;
    int32_t minCellY = 0;
    int32_t maxCellY = 0;

    for (size_t lightIndex = 0; lightIndex < m_lights.size(); ++lightIndex)
    {
        const WorldFxLightEmitter &light = m_lights[lightIndex];

        if (light.radius <= 1.0f || emitterUniformIntensity(light) <= 0.01f)
        {
            continue;
        }

        const float effectiveRadius = light.radius + OutdoorLocalFxLightSelectionPadding;
        const float reachCells = (std::max(std::abs(light.x), std::abs(light.y)) + effectiveRadius)
            / OutdoorFxLightGridCellSize;

        // The comparison is false for a position that is not a number, which then stays out of the cells too.
        if (light.radius > OutdoorLargeLightRadius || !(reachCells < OutdoorFxLightGridCellLimit))
        {
            m_globalLightIndices.push_back(static_cast<uint32_t>(lightIndex));
            continue;
        }

        CellRange range = {};
        range.lightIndex = static_cast<uint32_t>(lightIndex);
        range.minCellX = outdoorFxLightGridCell(light.x - effectiveRadius);
        range.maxCellX = outdoorFxLightGridCell(light.x + effectiveRadius);
        range.minCellY = outdoorFxLightGridCell(light.y - effectiveRadius);
        range.maxCellY = outdoorFxLightGridCell(light.y + effectiveRadius);

        if (m_cellRanges.empty())
        {
            minCellX = range.minCellX;
            maxCellX = range.maxCellX;
            minCellY = range.minCellY;
            maxCellY = range.maxCellY;
        }
        else
        {
            minCellX = std::min(minCellX, range.minCellX);
            maxCellX = std::max(maxCellX, range.maxCellX);
            minCellY = std::min(minCellY, range.minCellY);
            maxCellY = std::max(maxCellY, range.maxCellY);
        }

        m_cellRanges.push_back(range);
    }

    if (m_cellRanges.empty())
    {
        return;
    }

    m_cellMinX = minCellX;
    m_cellMinY = minCellY;
    m_cellCountX = maxCellX - minCellX + 1;
    m_cellCountY = maxCellY - minCellY + 1;
    const size_t cellCount = static_cast<size_t>(m_cellCountX) * static_cast<size_t>(m_cellCountY);

    // Count each cell's lights one entry ahead, turn the counts into the cells' first entries, fill the entries
    // while moving each cell's offset to its end, then shift the offsets back by one cell.
    m_cellOffsets.assign(cellCount + 1, 0);

    for (const CellRange &range : m_cellRanges)
    {
        for (int32_t cellY = range.minCellY; cellY <= range.maxCellY; ++cellY)
        {
            const size_t row = static_cast<size_t>(cellY - m_cellMinY) * static_cast<size_t>(m_cellCountX);

            for (int32_t cellX = range.minCellX; cellX <= range.maxCellX; ++cellX)
            {
                ++m_cellOffsets[row + static_cast<size_t>(cellX - m_cellMinX) + 1];
            }
        }
    }

    for (size_t cell = 0; cell < cellCount; ++cell)
    {
        m_cellOffsets[cell + 1] += m_cellOffsets[cell];
    }

    m_cellLightIndices.resize(m_cellOffsets[cellCount]);

    for (const CellRange &range : m_cellRanges)
    {
        for (int32_t cellY = range.minCellY; cellY <= range.maxCellY; ++cellY)
        {
            const size_t row = static_cast<size_t>(cellY - m_cellMinY) * static_cast<size_t>(m_cellCountX);

            for (int32_t cellX = range.minCellX; cellX <= range.maxCellX; ++cellX)
            {
                m_cellLightIndices[m_cellOffsets[row + static_cast<size_t>(cellX - m_cellMinX)]++] = range.lightIndex;
            }
        }
    }

    for (size_t cell = cellCount; cell > 0; --cell)
    {
        m_cellOffsets[cell] = m_cellOffsets[cell - 1];
    }

    m_cellOffsets[0] = 0;
}

std::span<const uint32_t> OutdoorLightingRuntime::cellLights(int32_t cellX, int32_t cellY) const
{
    const int32_t column = cellX - m_cellMinX;
    const int32_t row = cellY - m_cellMinY;

    if (column < 0 || column >= m_cellCountX || row < 0 || row >= m_cellCountY)
    {
        return {};
    }

    const size_t cell = static_cast<size_t>(row) * static_cast<size_t>(m_cellCountX) + static_cast<size_t>(column);
    return {m_cellLightIndices.data() + m_cellOffsets[cell], m_cellOffsets[cell + 1] - m_cellOffsets[cell]};
}

OutdoorSelectedFxLights OutdoorLightingRuntime::selectForBounds(
    const bx::Vec3 &fallbackReferencePosition,
    const OutdoorLightSelectionBounds &bounds) const
{
    OutdoorSelectedFxLights result = {};
    std::array<std::pair<const WorldFxLightEmitter *, float>, OutdoorSelectedFxLights::MaxLights> rankedLights = {};
    size_t rankedLightCount = 0;
    const bx::Vec3 referencePosition = bounds.valid ? outdoorBoundsCenter(bounds) : fallbackReferencePosition;
    const std::vector<uint32_t> candidateIndices = lightCandidatesForBounds(bounds);

    if (candidateIndices.size() < m_lights.size())
    {
        result.filteredEmitterCount += static_cast<uint32_t>(m_lights.size() - candidateIndices.size());
    }

    for (uint32_t lightIndex : candidateIndices)
    {
        if (lightIndex >= m_lights.size())
        {
            continue;
        }

        const WorldFxLightEmitter &light = m_lights[lightIndex];

        if (light.radius <= 1.0f)
        {
            ++result.filteredEmitterCount;
            continue;
        }

        const float intensity = emitterUniformIntensity(light);

        if (intensity <= 0.01f)
        {
            ++result.filteredEmitterCount;
            continue;
        }

        if (!outdoorLightTouchesBounds(light, bounds))
        {
            ++result.filteredEmitterCount;
            continue;
        }

        const bx::Vec3 lightPosition = {light.x, light.y, light.z};
        const bx::Vec3 closestPoint = bounds.valid
            ? closestPointOnOutdoorBounds(lightPosition, bounds)
            : referencePosition;
        const float distance = std::sqrt(outdoorDistanceSquared(lightPosition, closestPoint));
        const float importantScale = light.important ? 1.35f : 1.0f;
        const float score = (light.radius * intensity * importantScale) / std::max(distance, 64.0f);
        ++result.rankedCandidateCount;
        insertOutdoorRankedLight(rankedLights, rankedLightCount, light, score);
    }

    result.positions.fill(0.0f);
    result.colors.fill(0.0f);

    for (size_t index = 0; index < rankedLightCount; ++index)
    {
        const WorldFxLightEmitter &light = *rankedLights[index].first;
        const size_t baseIndex = index * 4;
        result.positions[baseIndex + 0] = light.x;
        result.positions[baseIndex + 1] = light.y;
        result.positions[baseIndex + 2] = light.z;
        result.positions[baseIndex + 3] = light.radius;
        result.colors[baseIndex + 0] = redChannel(light.colorAbgr);
        result.colors[baseIndex + 1] = greenChannel(light.colorAbgr);
        result.colors[baseIndex + 2] = blueChannel(light.colorAbgr);
        result.colors[baseIndex + 3] = emitterUniformIntensity(light);
    }

    result.lightCount = static_cast<uint32_t>(rankedLightCount);
    result.params = {{
        static_cast<float>(result.lightCount),
        OutdoorFxLightingAmbient,
        OutdoorFxLightingScale,
        0.0f
    }};
    return result;
}

OutdoorSelectedFxLights OutdoorLightingRuntime::ambientOnlyLights()
{
    OutdoorSelectedFxLights result = {};
    result.params = {{0.0f, OutdoorFxLightingAmbient, OutdoorFxLightingScale, 0.0f}};
    return result;
}

std::array<float, 3> OutdoorLightingRuntime::sampleLightingRgb(const bx::Vec3 &position) const
{
    std::array<float, 3> rgb = {0.0f, 0.0f, 0.0f};

    const auto sampleLight =
        [&rgb, &position, this](uint32_t lightIndex)
        {
            if (lightIndex >= m_lights.size())
            {
                return;
            }

            const WorldFxLightEmitter &light = m_lights[lightIndex];
            const float intensity = emitterUniformIntensity(light);

            if (light.radius <= 1.0f || intensity <= 0.01f)
            {
                return;
            }

            const bx::Vec3 lightPosition = {light.x, light.y, light.z};
            const float distanceSquared = outdoorDistanceSquared(lightPosition, position);
            const float radius = std::max(light.radius, 1.0f);

            if (distanceSquared > radius * radius)
            {
                return;
            }

            float attenuation = 1.0f - std::clamp(distanceSquared / (radius * radius), 0.0f, 1.0f);
            attenuation *= attenuation;
            const float contribution = intensity * attenuation * OutdoorFxLightingScale;
            rgb[0] += redChannel(light.colorAbgr) * contribution;
            rgb[1] += greenChannel(light.colorAbgr) * contribution;
            rgb[2] += blueChannel(light.colorAbgr) * contribution;
        };

    for (uint32_t lightIndex : m_globalLightIndices)
    {
        sampleLight(lightIndex);
    }

    // Only a position inside the cells is turned into one: no cell number exists for one far outside the map.
    const float cellX = std::floor(position.x / OutdoorFxLightGridCellSize);
    const float cellY = std::floor(position.y / OutdoorFxLightGridCellSize);

    if (std::abs(cellX) <= OutdoorFxLightGridCellLimit && std::abs(cellY) <= OutdoorFxLightGridCellLimit)
    {
        for (uint32_t lightIndex : cellLights(static_cast<int32_t>(cellX), static_cast<int32_t>(cellY)))
        {
            sampleLight(lightIndex);
        }
    }

    rgb[0] = std::clamp(rgb[0], 0.0f, 1.2f);
    rgb[1] = std::clamp(rgb[1], 0.0f, 1.2f);
    rgb[2] = std::clamp(rgb[2], 0.0f, 1.2f);
    return rgb;
}

uint32_t OutdoorLightingRuntime::sourceLightCount() const
{
    return m_sourceLightCount;
}

uint32_t OutdoorLightingRuntime::clusteredInputLightCount() const
{
    return m_clusteredInputLightCount;
}

uint32_t OutdoorLightingRuntime::outputClusterLightCount() const
{
    return m_outputClusterLightCount;
}

float OutdoorLightingRuntime::emitterUniformIntensity(const WorldFxLightEmitter &light)
{
    return std::clamp(
        alphaChannel(light.colorAbgr) * std::max(light.intensity, 0.0f),
        0.0f,
        OutdoorMaxUniformFxLightIntensity);
}

std::array<float, 3> OutdoorLightingRuntime::surfaceLight(const WorldFxLightEmitter &light)
{
    const float strength = emitterUniformIntensity(light) * OutdoorFxLightingScale;
    return {redChannel(light.colorAbgr) * strength, greenChannel(light.colorAbgr) * strength,
        blueChannel(light.colorAbgr) * strength};
}

std::vector<uint32_t> OutdoorLightingRuntime::lightCandidatesForBounds(
    const OutdoorLightSelectionBounds &bounds) const
{
    std::vector<uint32_t> candidates;

    if (m_lights.empty())
    {
        return candidates;
    }

    const int32_t minCellX = outdoorFxLightGridCell(bounds.min.x);
    const int32_t maxCellX = outdoorFxLightGridCell(bounds.max.x);
    const int32_t minCellY = outdoorFxLightGridCell(bounds.min.y);
    const int32_t maxCellY = outdoorFxLightGridCell(bounds.max.y);
    const int64_t cellCount = (int64_t(maxCellX) - minCellX + 1) * (int64_t(maxCellY) - minCellY + 1);

    // Map-wide material groups can span thousands of empty cells. Examining the lights
    // directly is cheaper for broad queries; selectForBounds still tests their actual radii.
    if (!bounds.valid || cellCount >= int64_t(m_lights.size()))
    {
        candidates.reserve(m_lights.size());

        for (size_t lightIndex = 0; lightIndex < m_lights.size(); ++lightIndex)
        {
            candidates.push_back(static_cast<uint32_t>(lightIndex));
        }

        return candidates;
    }

    std::vector<uint8_t> seen(m_lights.size(), 0);
    candidates.reserve(OutdoorSelectedFxLights::MaxLights * 4);

    for (uint32_t lightIndex : m_globalLightIndices)
    {
        appendUniqueCandidate(candidates, seen, lightIndex);
    }

    // Cells outside the indexed ones hold no lights.
    const int32_t firstCellX = std::max(minCellX, m_cellMinX);
    const int32_t lastCellX = std::min(maxCellX, m_cellMinX + m_cellCountX - 1);
    const int32_t firstCellY = std::max(minCellY, m_cellMinY);
    const int32_t lastCellY = std::min(maxCellY, m_cellMinY + m_cellCountY - 1);

    for (int32_t cellY = firstCellY; cellY <= lastCellY; ++cellY)
    {
        for (int32_t cellX = firstCellX; cellX <= lastCellX; ++cellX)
        {
            for (uint32_t lightIndex : cellLights(cellX, cellY))
            {
                appendUniqueCandidate(candidates, seen, lightIndex);
            }
        }
    }

    return candidates;
}

}
