#include "game/outdoor/OutdoorPathfindingBuilder.h"

#include "game/FaceEnums.h"
#include "game/maps/MapDeltaData.h"
#include "game/outdoor/OutdoorDecorationMeshCollision.h"
#include "game/outdoor/OutdoorGeometryUtils.h"

#include <algorithm>
#include <cmath>
#include <limits>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
constexpr size_t OutdoorBModelSourceFaceStride = 4096;
// How far the planner's wall round the void (terrain.void) reaches under and over the land at its rim.
constexpr float VoidRimWallBelow = 512.0f;
constexpr float VoidRimWallAbove = 2048.0f;
constexpr size_t OutdoorBModelSourceMaxBModelIndex =
    static_cast<size_t>((std::numeric_limits<int32_t>::max() - 1) / OutdoorBModelSourceFaceStride);

float terrainHeightAtSample(const OutdoorMapData &outdoorMapData, size_t gridX, size_t gridY)
{
    const size_t sampleIndex = gridY * static_cast<size_t>(outdoorMapData.terrainSide) + gridX;
    return static_cast<float>(outdoorMapData.heightMap[sampleIndex])
        * static_cast<float>(OutdoorMapData::TerrainHeightScale);
}

bool outdoorTerrainDataIsUsable(const OutdoorMapData &outdoorMapData)
{
    return !outdoorMapData.noTerrain && outdoorMapData.heightMap.size() >= outdoorMapData.terrainSampleCount();
}

bool outdoorLandMaskCellIsWater(
    const OutdoorMapData &outdoorMapData,
    const std::vector<uint8_t> *pOutdoorLandMask,
    size_t gridX,
    size_t gridY)
{
    if (pOutdoorLandMask == nullptr || pOutdoorLandMask->empty())
    {
        return false;
    }

    const size_t tileIndex = gridY * size_t(outdoorMapData.terrainSide - 1) + gridX;

    if (tileIndex >= pOutdoorLandMask->size())
    {
        return false;
    }

    return (*pOutdoorLandMask)[tileIndex] == 0;
}

bool terrainCellIsWater(
    const OutdoorMapData &outdoorMapData,
    const std::vector<uint8_t> *pOutdoorLandMask,
    size_t gridX,
    size_t gridY)
{
    const float centerX =
        (outdoorGridCornerWorldX(outdoorMapData, static_cast<int>(gridX))
            + outdoorGridCornerWorldX(outdoorMapData, static_cast<int>(gridX + 1))) * 0.5f;
    const float centerY =
        (outdoorGridCornerWorldY(outdoorMapData, static_cast<int>(gridY))
            + outdoorGridCornerWorldY(outdoorMapData, static_cast<int>(gridY + 1))) * 0.5f;
    return isOutdoorTerrainWater(outdoorMapData, centerX, centerY)
        || outdoorLandMaskCellIsWater(outdoorMapData, pOutdoorLandMask, gridX, gridY);
}

PathFacet buildTerrainTriangle(const PathPoint &a, const PathPoint &b, const PathPoint &c)
{
    PathFacet facet = {};
    facet.vertices = {a, b, c};
    facet.kind = PathFacetKind::Floor;
    facet.walkableFloor = true;
    // Movement pushes walkers back from such a triangle: routes straight up a hill held them at its foot (OY-415).
    facet.steepSlope = outdoorTerrainTriangleTooSteep(a.z, b.z, c.z);
    facet.blocking = false;
    return facet;
}

PathFacetKind convertOutdoorPathFacetKind(const OutdoorFaceGeometryData &geometry, uint32_t attributes)
{
    if (hasFaceAttribute(attributes, FaceAttribute::IsPortal))
    {
        return PathFacetKind::Portal;
    }

    if (geometry.isWalkable)
    {
        return PathFacetKind::Floor;
    }

    if (std::fabs(geometry.normal.z) < 0.5f)
    {
        return PathFacetKind::Wall;
    }

    return PathFacetKind::Generic;
}

std::vector<size_t> bModelFaceOffsets(const OutdoorMapData &outdoorMapData)
{
    std::vector<size_t> offsets;
    offsets.reserve(outdoorMapData.bmodels.size());
    size_t flattenedFaceIndex = 0;

    for (const OutdoorBModel &bModel : outdoorMapData.bmodels)
    {
        offsets.push_back(flattenedFaceIndex);
        flattenedFaceIndex += bModel.faces.size();
    }

    return offsets;
}

uint32_t currentOutdoorFaceAttributes(
    const OutdoorFaceGeometryData &geometry,
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData *pMapDeltaData,
    const std::vector<size_t> &faceOffsets)
{
    uint32_t attributes = geometry.attributes;

    if (pMapDeltaData == nullptr || geometry.bModelIndex >= faceOffsets.size())
    {
        return attributes;
    }

    const size_t flattenedFaceIndex = faceOffsets[geometry.bModelIndex] + geometry.faceIndex;

    if (flattenedFaceIndex >= pMapDeltaData->faceAttributes.size())
    {
        return attributes;
    }

    if (geometry.bModelIndex >= outdoorMapData.bmodels.size()
        || geometry.faceIndex >= outdoorMapData.bmodels[geometry.bModelIndex].faces.size())
    {
        return attributes;
    }

    return pMapDeltaData->faceAttributes[flattenedFaceIndex];
}

PathFacet buildBModelPathFacet(const OutdoorFaceGeometryData &geometry, uint32_t attributes)
{
    PathFacet facet = {};
    facet.kind = convertOutdoorPathFacetKind(geometry, attributes);
    facet.attributes.portal = hasFaceAttribute(attributes, FaceAttribute::IsPortal);
    facet.attributes.invisible = hasFaceAttribute(attributes, FaceAttribute::Invisible);
    facet.attributes.untouchable = hasFaceAttribute(attributes, FaceAttribute::Untouchable);
    facet.walkableFloor = geometry.isWalkable;
    facet.blocking = !facet.attributes.portal && !facet.attributes.untouchable;
    facet.sourceId = OutdoorPathfindingBuilder::bModelSourceId(geometry.bModelIndex, geometry.faceIndex);
    facet.vertices.reserve(geometry.vertices.size());

    for (const bx::Vec3 &vertex : geometry.vertices)
    {
        facet.vertices.push_back({vertex.x, vertex.y, vertex.z});
    }

    return facet;
}

bool mergeCookedFloorTriangle(PathFacet &leader, const OutdoorFaceGeometryData &geometry)
{
    std::vector<PathPoint> vertices = leader.vertices;

    for (const bx::Vec3 &candidate : geometry.vertices)
    {
        const std::vector<PathPoint>::const_iterator existing = std::find_if(
            vertices.cbegin(),
            vertices.cend(),
            [&candidate](const PathPoint &vertex)
            {
                return std::fabs(vertex.x - candidate.x) < 0.01f
                    && std::fabs(vertex.y - candidate.y) < 0.01f
                    && std::fabs(vertex.z - candidate.z) < 0.01f;
            });

        if (existing == vertices.cend())
        {
            vertices.push_back({candidate.x, candidate.y, candidate.z});
        }
    }

    if (vertices.size() != 4)
    {
        return false;
    }

    PathPoint center = {};

    for (const PathPoint &vertex : vertices)
    {
        center.x += vertex.x;
        center.y += vertex.y;
    }

    center.x /= static_cast<float>(vertices.size());
    center.y /= static_cast<float>(vertices.size());
    std::sort(
        vertices.begin(),
        vertices.end(),
        [&center](const PathPoint &left, const PathPoint &right)
        {
            return std::atan2(left.y - center.y, left.x - center.x)
                < std::atan2(right.y - center.y, right.x - center.x);
        });
    leader.vertices = std::move(vertices);
    return true;
}

void appendTerrainFacets(
    const OutdoorMapData &outdoorMapData,
    const std::vector<uint8_t> *pOutdoorLandMask,
    const OutdoorPathMapBuildOptions &options,
    OutdoorPathMapBuildResult &result,
    std::vector<PathFacet> &pathFacets)
{
    if (!options.includeTerrain || !outdoorTerrainDataIsUsable(outdoorMapData))
    {
        return;
    }

    const size_t terrainCells = size_t(outdoorMapData.terrainSide - 1);
    pathFacets.reserve(pathFacets.size() + terrainCells * terrainCells * 2);

    for (size_t gridY = 0; gridY < terrainCells; ++gridY)
    {
        for (size_t gridX = 0; gridX < terrainCells; ++gridX)
        {
            if (options.terrainMode == OutdoorPathTerrainMode::LandOnly
                && terrainCellIsWater(outdoorMapData, pOutdoorLandMask, gridX, gridY))
            {
                result.skippedWaterTerrainTriangleCount += 2;
                continue;
            }

            // The void past the world's edge (the scene's terrain.void) is no ground for anyone: a route over it led
            // Xeen's sand worms across the Sphinx cove onto its hull's lip and held them there (F75, X6 p14).
            if (isOutdoorVoidCell(outdoorMapData, static_cast<int>(gridX), static_cast<int>(gridY)))
            {
                result.skippedVoidTerrainTriangleCount += 2;
                continue;
            }

            const float x0 = outdoorGridCornerWorldX(outdoorMapData, static_cast<int>(gridX));
            const float x1 = outdoorGridCornerWorldX(outdoorMapData, static_cast<int>(gridX + 1));
            const float y0 = outdoorGridCornerWorldY(outdoorMapData, static_cast<int>(gridY));
            const float y1 = outdoorGridCornerWorldY(outdoorMapData, static_cast<int>(gridY + 1));
            const float z00 = terrainHeightAtSample(outdoorMapData, gridX, gridY);
            const float z10 = terrainHeightAtSample(outdoorMapData, gridX + 1, gridY);
            const float z01 = terrainHeightAtSample(outdoorMapData, gridX, gridY + 1);
            const float z11 = terrainHeightAtSample(outdoorMapData, gridX + 1, gridY + 1);
            const PathPoint p00 = {x0, y0, z00};
            const PathPoint p10 = {x1, y0, z10};
            const PathPoint p01 = {x0, y1, z01};
            const PathPoint p11 = {x1, y1, z11};

            pathFacets.push_back(buildTerrainTriangle(p00, p11, p10));
            pathFacets.push_back(buildTerrainTriangle(p00, p01, p11));
            result.terrainTriangleCount += 2;
        }
    }

    if (outdoorMapData.voidCells.empty())
    {
        return;
    }

    // The void's rim is a wall to the planner: a route keeps a body's radius from it, as from a model's wall. Without
    // it a route ran along the rim's last cell with the body hanging over the void, against the hull's kerb there
    // (F75, X6's Sphinx cove).
    const auto addRimWall = [&](int cornerX0, int cornerY0, int cornerX1, int cornerY1)
    {
        const float zA = terrainHeightAtSample(outdoorMapData, size_t(cornerX0), size_t(cornerY0));
        const float zB = terrainHeightAtSample(outdoorMapData, size_t(cornerX1), size_t(cornerY1));
        const float low = std::min(zA, zB) - VoidRimWallBelow;
        const float high = std::max(zA, zB) + VoidRimWallAbove;
        const float xA = outdoorGridCornerWorldX(outdoorMapData, cornerX0);
        const float yA = outdoorGridCornerWorldY(outdoorMapData, cornerY0);
        const float xB = outdoorGridCornerWorldX(outdoorMapData, cornerX1);
        const float yB = outdoorGridCornerWorldY(outdoorMapData, cornerY1);
        PathFacet facet = {};
        facet.vertices = {{xA, yA, low}, {xB, yB, low}, {xB, yB, high}, {xA, yA, high}};
        facet.kind = PathFacetKind::Wall;
        facet.blocking = true;
        facet.walkableFloor = false;
        pathFacets.push_back(std::move(facet));
        ++result.voidRimWallCount;
    };
    const auto isVoid = [&outdoorMapData](int cellX, int cellY)
    {
        return isOutdoorVoidCell(outdoorMapData, cellX, cellY);
    };
    const int cells = static_cast<int>(terrainCells);

    for (int gridY = 0; gridY < cells; ++gridY)
    {
        for (int gridX = 0; gridX < cells; ++gridX)
        {
            if (isVoid(gridX, gridY))
            {
                continue;
            }

            if (gridX + 1 < cells && isVoid(gridX + 1, gridY))
            {
                addRimWall(gridX + 1, gridY, gridX + 1, gridY + 1);
            }

            if (gridX > 0 && isVoid(gridX - 1, gridY))
            {
                addRimWall(gridX, gridY, gridX, gridY + 1);
            }

            if (gridY + 1 < cells && isVoid(gridX, gridY + 1))
            {
                addRimWall(gridX, gridY + 1, gridX + 1, gridY + 1);
            }

            if (gridY > 0 && isVoid(gridX, gridY - 1))
            {
                addRimWall(gridX, gridY, gridX + 1, gridY);
            }
        }
    }
}

void appendBModelFacetsFromGeometry(
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData *pMapDeltaData,
    const std::vector<OutdoorFaceGeometryData> &faceGeometries,
    OutdoorPathMapBuildResult &result,
    std::vector<PathFacet> &pathFacets)
{
    const std::vector<size_t> faceOffsets = bModelFaceOffsets(outdoorMapData);
    result.sourceBModelFaceCount = faceGeometries.size();
    pathFacets.reserve(pathFacets.size() + faceGeometries.size());

    for (const OutdoorFaceGeometryData &geometry : faceGeometries)
    {
        if (!geometry.hasPlane || geometry.vertices.size() < 3)
        {
            ++result.skippedBModelFaceCount;
            continue;
        }

        const uint32_t attributes =
            currentOutdoorFaceAttributes(geometry, outdoorMapData, pMapDeltaData, faceOffsets);
        pathFacets.push_back(buildBModelPathFacet(geometry, attributes));
        ++result.bModelPathFacetCount;
    }
}

void appendBModelFacetsFromMapData(
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData *pMapDeltaData,
    OutdoorPathMapBuildResult &result,
    std::vector<PathFacet> &pathFacets)
{
    const std::vector<size_t> faceOffsets = bModelFaceOffsets(outdoorMapData);
    size_t sourceFaceCount = 0;

    for (const OutdoorBModel &bModel : outdoorMapData.bmodels)
    {
        sourceFaceCount += bModel.faces.size();
    }

    result.sourceBModelFaceCount = sourceFaceCount;
    pathFacets.reserve(pathFacets.size() + sourceFaceCount);

    for (size_t bModelIndex = 0; bModelIndex < outdoorMapData.bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bModel = outdoorMapData.bmodels[bModelIndex];

        for (size_t faceIndex = 0; faceIndex < bModel.faces.size(); ++faceIndex)
        {
            OutdoorFaceGeometryData geometry = {};

            if (!buildOutdoorFaceGeometry(bModel, bModelIndex, bModel.faces[faceIndex], faceIndex, geometry, true))
            {
                ++result.skippedBModelFaceCount;
                continue;
            }

            const uint32_t attributes =
                currentOutdoorFaceAttributes(geometry, outdoorMapData, pMapDeltaData, faceOffsets);
            pathFacets.push_back(buildBModelPathFacet(geometry, attributes));
            ++result.bModelPathFacetCount;
        }
    }
}

void appendCookedNavigationFacets(
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData *pMapDeltaData,
    const std::vector<OutdoorFaceGeometryData> &faceGeometries,
    OutdoorPathMapBuildResult &result,
    std::vector<PathFacet> &pathFacets)
{
    if (!outdoorMapData.navigationData)
    {
        return;
    }

    const std::vector<size_t> faceOffsets = bModelFaceOffsets(outdoorMapData);
    std::unordered_map<uint64_t, const OutdoorFaceGeometryData *> geometriesBySourceKey;
    geometriesBySourceKey.reserve(faceGeometries.size());

    for (const OutdoorFaceGeometryData &geometry : faceGeometries)
    {
        geometriesBySourceKey.emplace(
            OutdoorPathfindingBuilder::bModelSourceKey(geometry.bModelIndex, geometry.faceIndex),
            &geometry);
    }

    result.sourceBModelFaceCount = faceGeometries.size();
    pathFacets.reserve(pathFacets.size() + outdoorMapData.navigationData->facets.size());
    std::vector<size_t> pathFacetByReference(
        outdoorMapData.navigationData->facets.size(),
        std::numeric_limits<size_t>::max());

    for (size_t referenceIndex = 0;
         referenceIndex < outdoorMapData.navigationData->facets.size();
         ++referenceIndex)
    {
        const OutdoorNavigationFacetReference &reference =
            outdoorMapData.navigationData->facets[referenceIndex];

        if (referenceIndex > static_cast<size_t>(std::numeric_limits<int32_t>::max()))
        {
            ++result.skippedBModelFaceCount;
            continue;
        }

        const std::unordered_map<uint64_t, const OutdoorFaceGeometryData *>::const_iterator geometryIterator =
            geometriesBySourceKey.find(reference.sourceKey);

        if (geometryIterator == geometriesBySourceKey.end())
        {
            ++result.skippedBModelFaceCount;
            continue;
        }

        const OutdoorFaceGeometryData &geometry = *geometryIterator->second;

        if (reference.mergeLeaderOffset != 0)
        {
            const size_t leaderReferenceIndex = referenceIndex - reference.mergeLeaderOffset;
            const size_t leaderPathFacetIndex = pathFacetByReference[leaderReferenceIndex];

            if (leaderPathFacetIndex >= pathFacets.size()
                || !mergeCookedFloorTriangle(pathFacets[leaderPathFacetIndex], geometry))
            {
                ++result.skippedBModelFaceCount;
                continue;
            }

            pathFacetByReference[referenceIndex] = leaderPathFacetIndex;
            ++result.cookedNavigationFacetCount;
            continue;
        }

        const uint32_t attributes =
            currentOutdoorFaceAttributes(geometry, outdoorMapData, pMapDeltaData, faceOffsets);
        PathFacet facet = buildBModelPathFacet(geometry, attributes);
        facet.kind = reference.kind == OutdoorNavigationFacetKind::Floor
            ? PathFacetKind::Floor
            : PathFacetKind::Wall;
        facet.walkableFloor = reference.walkable;
        facet.blocking = reference.blocking;
        facet.dynamic = reference.dynamic;
        facet.sourceId = reference.pathSourceId >= 0
            ? reference.pathSourceId
            : static_cast<int32_t>(referenceIndex);
        pathFacets.push_back(std::move(facet));
        pathFacetByReference[referenceIndex] = pathFacets.size() - 1;
        ++result.bModelPathFacetCount;
        ++result.cookedNavigationFacetCount;
        result.dynamicNavigationFacetCount += reference.dynamic ? 1 : 0;
    }
}
}

OutdoorPathMapBuildResult OutdoorPathfindingBuilder::buildPathMap(
    const OutdoorMapData &outdoorMapData,
    const MapDeltaData *pMapDeltaData,
    const std::vector<OutdoorFaceGeometryData> *pFaceGeometries,
    const OutdoorPathMapBuildOptions &options,
    const std::vector<uint8_t> *pOutdoorLandMask)
{
    OutdoorPathMapBuildResult result = {};
    std::vector<PathFacet> pathFacets;

    if (outdoorMapData.sceneProfile == OutdoorSceneProfile::BModelWorld)
    {
        if (pFaceGeometries != nullptr)
        {
            appendCookedNavigationFacets(
                outdoorMapData,
                pMapDeltaData,
                *pFaceGeometries,
                result,
                pathFacets);

            // The placed collision meshes of decorations (`collision: mesh`) are not in the cooked navigation: they
            // join it as the faces they are.
            for (const OutdoorFaceGeometryData &geometry : *pFaceGeometries)
            {
                if (isOutdoorDecorationMeshModel(geometry.bModelIndex) && geometry.vertices.size() >= 3)
                {
                    pathFacets.push_back(buildBModelPathFacet(geometry, geometry.attributes));
                    ++result.bModelPathFacetCount;
                }
            }
        }

        result.pathFacetCount = pathFacets.size();
        result.pathMap.setFacets(std::move(pathFacets));
        result.pathMap.buildSpatialGrid(options.spatialGridCellSize);
        return result;
    }

    appendTerrainFacets(outdoorMapData, pOutdoorLandMask, options, result, pathFacets);

    if (options.includeBModels)
    {
        if (pFaceGeometries != nullptr)
        {
            appendBModelFacetsFromGeometry(
                outdoorMapData,
                pMapDeltaData,
                *pFaceGeometries,
                result,
                pathFacets);
        }
        else
        {
            appendBModelFacetsFromMapData(outdoorMapData, pMapDeltaData, result, pathFacets);
        }
    }

    result.pathFacetCount = pathFacets.size();
    result.pathMap.setFacets(std::move(pathFacets));
    result.pathMap.buildSpatialGrid(options.spatialGridCellSize);
    return result;
}

int32_t OutdoorPathfindingBuilder::bModelSourceId(size_t bModelIndex, size_t faceIndex)
{
    if (bModelIndex > OutdoorBModelSourceMaxBModelIndex || faceIndex >= OutdoorBModelSourceFaceStride)
    {
        return -1;
    }

    return static_cast<int32_t>(1 + bModelIndex * OutdoorBModelSourceFaceStride + faceIndex);
}

uint64_t OutdoorPathfindingBuilder::bModelSourceKey(size_t bModelIndex, size_t faceIndex)
{
    if (bModelIndex > std::numeric_limits<uint32_t>::max()
        || faceIndex > std::numeric_limits<uint32_t>::max())
    {
        return InvalidOutdoorNavigationSourceKey;
    }

    return (static_cast<uint64_t>(bModelIndex) << 32) | static_cast<uint64_t>(faceIndex);
}
}
