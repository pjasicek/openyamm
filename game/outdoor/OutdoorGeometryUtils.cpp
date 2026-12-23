#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/events/EvtEnums.h"

#include <algorithm>
#include <cmath>
#include <limits>

namespace OpenYAMM::Game
{
namespace
{
constexpr float GeometryEpsilon = 0.0001f;
constexpr uint8_t OutdoorPolygonFloor = 0x3;
constexpr uint8_t OutdoorPolygonInBetweenFloorAndWall = 0x4;
constexpr uint8_t TerrainTileBurn = 0x01;
constexpr uint8_t TerrainTileWater = 0x02;
constexpr float FloorCheckSlack = 5.0f;
constexpr float FloorSelectionHeightTolerance = 5.0f;
constexpr float TerrainSteepTileHeight = static_cast<float>(OutdoorMapData::TerrainTileSize);
constexpr float OutdoorFacePlaneScale = 65536.0f;
constexpr uint16_t OutdoorFaceReservedNotAStep = 0x0001;
constexpr float BModelGroundSupportRise = 128.0f;
constexpr float MaximumTerrainSmoothingDeviation = 32.0f;

float terrainVertexHeight(const OutdoorMapData &map, int gridX, int gridY)
{
    gridX = std::clamp(gridX, 0, map.terrainSide - 1);
    gridY = std::clamp(gridY, 0, map.terrainSide - 1);
    return float(map.heightMap[size_t(gridY * map.terrainSide + gridX)] * OutdoorMapData::TerrainHeightScale);
}

float catmullRom(float p0, float p1, float p2, float p3, float t)
{
    return 0.5f * (2.0f * p1 + (p2 - p0) * t + (2.0f * p0 - 5.0f * p1 + 4.0f * p2 - p3) * t * t
        + (3.0f * p1 - p0 - 3.0f * p2 + p3) * t * t * t);
}

bool outdoorFaceIsEthereal(uint32_t attributes)
{
    return hasFaceAttribute(attributes, FaceAttribute::Untouchable);
}

bx::Vec3 vecSubtract(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return {left.x - right.x, left.y - right.y, left.z - right.z};
}

bx::Vec3 vecCross(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return {
        left.y * right.z - left.z * right.y,
        left.z * right.x - left.x * right.z,
        left.x * right.y - left.y * right.x
    };
}

float vecDot(const bx::Vec3 &left, const bx::Vec3 &right)
{
    return left.x * right.x + left.y * right.y + left.z * right.z;
}

float vecLength(const bx::Vec3 &value)
{
    return std::sqrt(vecDot(value, value));
}

bx::Vec3 vecNormalize(const bx::Vec3 &value)
{
    const float length = vecLength(value);

    if (length <= GeometryEpsilon)
    {
        return {0.0f, 0.0f, 0.0f};
    }

    return {value.x / length, value.y / length, value.z / length};
}

bool hasAuthoredPlaneNormal(const OutdoorBModelFace &face)
{
    return face.planeNormalX != 0 || face.planeNormalY != 0 || face.planeNormalZ != 0;
}

bx::Vec3 authoredPlaneNormal(const OutdoorBModelFace &face)
{
    return vecNormalize({
        static_cast<float>(face.planeNormalX) / OutdoorFacePlaneScale,
        static_cast<float>(face.planeNormalY) / OutdoorFacePlaneScale,
        static_cast<float>(face.planeNormalZ) / OutdoorFacePlaneScale
    });
}
}

bool outdoorFaceOccupiesSameGridCells(
    const OutdoorFaceGeometryData &before,
    const OutdoorFaceGeometryData &after,
    float gridMinX,
    float gridMinY,
    size_t gridWidth,
    size_t gridHeight,
    float cellSize)
{
    if (gridWidth == 0 || gridHeight == 0 || cellSize <= 0.0f)
    {
        return false;
    }

    const float gridMaxX = gridMinX + static_cast<float>(gridWidth) * cellSize;
    const float gridMaxY = gridMinY + static_cast<float>(gridHeight) * cellSize;

    if (after.minX < gridMinX || after.maxX > gridMaxX || after.minY < gridMinY || after.maxY > gridMaxY)
    {
        return false;
    }

    const auto cellIndex =
        [cellSize](float value, float gridMinimum, size_t cellCount)
        {
            return std::min(
                cellCount - 1,
                static_cast<size_t>(std::floor((value - gridMinimum) / cellSize)));
        };

    return cellIndex(before.minX, gridMinX, gridWidth) == cellIndex(after.minX, gridMinX, gridWidth)
        && cellIndex(before.maxX, gridMinX, gridWidth) == cellIndex(after.maxX, gridMinX, gridWidth)
        && cellIndex(before.minY, gridMinY, gridHeight) == cellIndex(after.minY, gridMinY, gridHeight)
        && cellIndex(before.maxY, gridMinY, gridHeight) == cellIndex(after.maxY, gridMinY, gridHeight);
}

bool isOutdoorWalkablePolygonType(uint8_t polygonType)
{
    return polygonType == OutdoorPolygonFloor || polygonType == OutdoorPolygonInBetweenFloorAndWall;
}

bool outdoorMapUsesBModelGround(const OutdoorMapData &outdoorMapData)
{
    if (!outdoorMapData.noTerrain || outdoorMapData.bmodels.empty() || outdoorMapData.heightMap.empty())
    {
        return false;
    }

    const uint8_t firstHeightSample = outdoorMapData.heightMap.front();

    for (uint8_t heightSample : outdoorMapData.heightMap)
    {
        if (heightSample != firstHeightSample)
        {
            return false;
        }
    }

    return true;
}

bx::Vec3 outdoorBModelPointToWorld(int x, int y, int z)
{
    return {
        static_cast<float>(x),
        static_cast<float>(y),
        static_cast<float>(z)
    };
}

bx::Vec3 outdoorBModelVertexToWorld(const OutdoorBModelVertex &vertex)
{
    return outdoorBModelPointToWorld(vertex.x, vertex.y, vertex.z);
}

bx::Vec3 transformOutdoorBModelPoint(
    const bx::Vec3 &point,
    const OutdoorBModelTransform &transform,
    float fraction)
{
    const float clampedFraction = std::clamp(fraction, 0.0f, 1.0f);
    const float radiansX = bx::toRad(transform.rotationDegreesX * clampedFraction);
    const float radiansY = bx::toRad(transform.rotationDegreesY * clampedFraction);
    const float radiansZ = bx::toRad(transform.rotationDegreesZ * clampedFraction);
    bx::Vec3 result = {
        point.x - transform.pivotX,
        point.y - transform.pivotY,
        point.z - transform.pivotZ
    };

    if (std::fabs(radiansX) > GeometryEpsilon)
    {
        const float cosine = std::cos(radiansX);
        const float sine = std::sin(radiansX);
        result = {result.x, result.y * cosine - result.z * sine, result.y * sine + result.z * cosine};
    }

    if (std::fabs(radiansY) > GeometryEpsilon)
    {
        const float cosine = std::cos(radiansY);
        const float sine = std::sin(radiansY);
        result = {result.x * cosine + result.z * sine, result.y, -result.x * sine + result.z * cosine};
    }

    if (std::fabs(radiansZ) > GeometryEpsilon)
    {
        const float cosine = std::cos(radiansZ);
        const float sine = std::sin(radiansZ);
        result = {result.x * cosine - result.y * sine, result.x * sine + result.y * cosine, result.z};
    }

    result.x += transform.pivotX + transform.translationX * clampedFraction;
    result.y += transform.pivotY + transform.translationY * clampedFraction;
    result.z += transform.pivotZ + transform.translationZ * clampedFraction;
    return result;
}

OutdoorBModel transformOutdoorBModel(
    const OutdoorBModel &bmodel,
    const OutdoorBModelTransform &transform,
    float fraction)
{
    OutdoorBModel transformed = bmodel;

    for (OutdoorBModelVertex &vertex : transformed.vertices)
    {
        const bx::Vec3 transformedPoint = transformOutdoorBModelPoint(
            {static_cast<float>(vertex.x), static_cast<float>(vertex.y), static_cast<float>(vertex.z)},
            transform,
            fraction);
        vertex.x = static_cast<int>(std::lround(transformedPoint.x));
        vertex.y = static_cast<int>(std::lround(transformedPoint.y));
        vertex.z = static_cast<int>(std::lround(transformedPoint.z));
    }

    if (!transformed.vertices.empty())
    {
        transformed.minX = transformed.maxX = transformed.vertices.front().x;
        transformed.minY = transformed.maxY = transformed.vertices.front().y;
        transformed.minZ = transformed.maxZ = transformed.vertices.front().z;

        for (const OutdoorBModelVertex &vertex : transformed.vertices)
        {
            transformed.minX = std::min(transformed.minX, vertex.x);
            transformed.maxX = std::max(transformed.maxX, vertex.x);
            transformed.minY = std::min(transformed.minY, vertex.y);
            transformed.maxY = std::max(transformed.maxY, vertex.y);
            transformed.minZ = std::min(transformed.minZ, vertex.z);
            transformed.maxZ = std::max(transformed.maxZ, vertex.z);
        }

        transformed.boundingCenterX = (transformed.minX + transformed.maxX) / 2;
        transformed.boundingCenterY = (transformed.minY + transformed.maxY) / 2;
        transformed.boundingCenterZ = (transformed.minZ + transformed.maxZ) / 2;
        transformed.positionX = transformed.boundingCenterX;
        transformed.positionY = transformed.boundingCenterY;
        transformed.positionZ = transformed.boundingCenterZ;
    }

    OutdoorBModelTransform normalTransform = transform;
    normalTransform.translationX = 0.0f;
    normalTransform.translationY = 0.0f;
    normalTransform.translationZ = 0.0f;
    normalTransform.pivotX = 0.0f;
    normalTransform.pivotY = 0.0f;
    normalTransform.pivotZ = 0.0f;

    for (OutdoorBModelFace &face : transformed.faces)
    {
        const bx::Vec3 transformedNormal = transformOutdoorBModelPoint(
            {
                static_cast<float>(face.planeNormalX) / 65536.0f,
                static_cast<float>(face.planeNormalY) / 65536.0f,
                static_cast<float>(face.planeNormalZ) / 65536.0f
            },
            normalTransform,
            fraction);
        face.planeNormalX = static_cast<int32_t>(std::lround(transformedNormal.x * 65536.0f));
        face.planeNormalY = static_cast<int32_t>(std::lround(transformedNormal.y * 65536.0f));
        face.planeNormalZ = static_cast<int32_t>(std::lround(transformedNormal.z * 65536.0f));
    }

    return transformed;
}

float sampleOutdoorTerrainHeight(const OutdoorMapData &outdoorMapData, float x, float y)
{
    return sampleOutdoorRenderedTerrainHeight(outdoorMapData, x, y);
}

float sampleOutdoorRenderedTerrainHeight(const OutdoorMapData &outdoorMapData, float x, float y)
{
    return sampleOutdoorTerrainHeight(outdoorMapData, outdoorMapData.heightMap, x, y);
}

float sampleOutdoorTerrainHeight(
    const OutdoorMapData &outdoorMapData, const std::vector<uint8_t> &heightMap, float x, float y)
{
    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int sampleX0 = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int sampleY0 = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    const int sampleX1 = sampleX0 + 1;
    const int sampleY1 = sampleY0 + 1;
    const float fractionX = std::clamp(gridX - static_cast<float>(sampleX0), 0.0f, 1.0f);
    const float fractionY = std::clamp(gridY - static_cast<float>(sampleY0), 0.0f, 1.0f);

    const size_t index00 = static_cast<size_t>(sampleY0 * outdoorMapData.terrainSide + sampleX0);
    const size_t index10 = static_cast<size_t>(sampleY0 * outdoorMapData.terrainSide + sampleX1);
    const size_t index01 = static_cast<size_t>(sampleY1 * outdoorMapData.terrainSide + sampleX0);
    const size_t index11 = static_cast<size_t>(sampleY1 * outdoorMapData.terrainSide + sampleX1);

    const float height00 = static_cast<float>(heightMap[index00]);
    const float height10 = static_cast<float>(heightMap[index10]);
    const float height01 = static_cast<float>(heightMap[index01]);
    const float height11 = static_cast<float>(heightMap[index11]);

    float heightSample = 0.0f;

    // Native ODM cells share the top-left / bottom-right diagonal.
    if (fractionX >= fractionY)
    {
        heightSample =
            height00
            + (height10 - height00) * fractionX
            + (height11 - height10) * fractionY;
    }
    else
    {
        heightSample =
            height00
            + (height11 - height01) * fractionX
            + (height01 - height00) * fractionY;
    }

    return heightSample * static_cast<float>(OutdoorMapData::TerrainHeightScale);
}

bx::Vec3 sampleOutdoorRenderedTerrainNormal(const OutdoorMapData &outdoorMapData, float x, float y)
{
    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int sampleX0 = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int sampleY0 = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    const int sampleX1 = sampleX0 + 1;
    const int sampleY1 = sampleY0 + 1;
    const float fractionX = std::clamp(gridX - static_cast<float>(sampleX0), 0.0f, 1.0f);
    const float fractionY = std::clamp(gridY - static_cast<float>(sampleY0), 0.0f, 1.0f);
    const float tileSize = static_cast<float>(OutdoorMapData::TerrainTileSize);

    const size_t index00 = static_cast<size_t>(sampleY0 * outdoorMapData.terrainSide + sampleX0);
    const size_t index10 = static_cast<size_t>(sampleY0 * outdoorMapData.terrainSide + sampleX1);
    const size_t index01 = static_cast<size_t>(sampleY1 * outdoorMapData.terrainSide + sampleX0);
    const size_t index11 = static_cast<size_t>(sampleY1 * outdoorMapData.terrainSide + sampleX1);

    const float height00 =
        static_cast<float>(outdoorMapData.heightMap[index00] * OutdoorMapData::TerrainHeightScale);
    const float height10 =
        static_cast<float>(outdoorMapData.heightMap[index10] * OutdoorMapData::TerrainHeightScale);
    const float height01 =
        static_cast<float>(outdoorMapData.heightMap[index01] * OutdoorMapData::TerrainHeightScale);
    const float height11 =
        static_cast<float>(outdoorMapData.heightMap[index11] * OutdoorMapData::TerrainHeightScale);

    if (fractionX >= fractionY)
    {
        return vecNormalize({
            (height00 - height10) / tileSize,
            (height11 - height10) / tileSize,
            1.0f
        });
    }

    return vecNormalize({
        (height01 - height11) / tileSize,
        (height01 - height00) / tileSize,
        1.0f
    });
}

float sampleOutdoorTerrainNormalZ(const OutdoorMapData &outdoorMapData, float x, float y)
{
    const float sampleOffset = static_cast<float>(OutdoorMapData::TerrainTileSize);
    const float heightLeft = sampleOutdoorTerrainHeight(outdoorMapData, x - sampleOffset, y);
    const float heightRight = sampleOutdoorTerrainHeight(outdoorMapData, x + sampleOffset, y);
    const float heightDown = sampleOutdoorTerrainHeight(outdoorMapData, x, y - sampleOffset);
    const float heightUp = sampleOutdoorTerrainHeight(outdoorMapData, x, y + sampleOffset);
    const float gradientX = (heightRight - heightLeft) / (sampleOffset * 2.0f);
    const float gradientY = (heightUp - heightDown) / (sampleOffset * 2.0f);
    return 1.0f / std::sqrt(gradientX * gradientX + gradientY * gradientY + 1.0f);
}

bool outdoorTerrainSlopeTooHigh(const OutdoorMapData &outdoorMapData, float x, float y)
{
    const float gridXFloat = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridYFloat = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int gridX = std::clamp(static_cast<int>(std::floor(gridXFloat)), 0, outdoorMapData.terrainSide - 2);
    const int gridY = std::clamp(static_cast<int>(std::floor(gridYFloat)), 0, outdoorMapData.terrainSide - 2);
    const size_t index00 = static_cast<size_t>(gridY * outdoorMapData.terrainSide + gridX);
    const size_t index01 = static_cast<size_t>((gridY + 1) * outdoorMapData.terrainSide + gridX);
    const size_t index10 = static_cast<size_t>(gridY * outdoorMapData.terrainSide + (gridX + 1));
    const size_t index11 = static_cast<size_t>((gridY + 1) * outdoorMapData.terrainSide + (gridX + 1));
    const int z00 = static_cast<int>(outdoorMapData.heightMap[index00]) * OutdoorMapData::TerrainHeightScale;
    const int z01 = static_cast<int>(outdoorMapData.heightMap[index01]) * OutdoorMapData::TerrainHeightScale;
    const int z10 = static_cast<int>(outdoorMapData.heightMap[index10]) * OutdoorMapData::TerrainHeightScale;
    const int z11 = static_cast<int>(outdoorMapData.heightMap[index11]) * OutdoorMapData::TerrainHeightScale;
    const float fractionX = std::clamp(gridXFloat - static_cast<float>(gridX), 0.0f, 1.0f);
    const float fractionY = std::clamp(gridYFloat - static_cast<float>(gridY), 0.0f, 1.0f);
    // The triangle under the point, not its whole cell; the same diagonal as the rendered height and normal samples.
    const int sideZ = fractionX >= fractionY ? z10 : z01;
    return outdoorTerrainTriangleTooSteep(
        static_cast<float>(z00), static_cast<float>(sideZ), static_cast<float>(z11));
}

bool outdoorTerrainTriangleTooSteep(float heightA, float heightB, float heightC)
{
    return std::max({heightA, heightB, heightC}) - std::min({heightA, heightB, heightC}) > TerrainSteepTileHeight;
}

uint8_t sampleOutdoorTerrainTileAttributes(const OutdoorMapData &outdoorMapData, float x, float y)
{
    if (outdoorMapData.attributeMap.empty())
    {
        return 0;
    }

    const float gridX = outdoorWorldToGridXFloat(outdoorMapData, x);
    const float gridY = outdoorWorldToGridYFloat(outdoorMapData, y);
    const int tileX = std::clamp(static_cast<int>(std::floor(gridX)), 0, outdoorMapData.terrainSide - 2);
    const int tileY = std::clamp(static_cast<int>(std::floor(gridY)), 0, outdoorMapData.terrainSide - 2);
    const size_t tileIndex = static_cast<size_t>(tileY * outdoorMapData.terrainSide + tileX);

    if (tileIndex >= outdoorMapData.attributeMap.size())
    {
        return 0;
    }

    return outdoorMapData.attributeMap[tileIndex];
}

std::optional<uint8_t> sampleOutdoorTerrainTileset(const OutdoorMapData &outdoorMapData, float x, float y)
{
    const int tileX = std::clamp(static_cast<int>(std::floor(outdoorWorldToGridXFloat(outdoorMapData, x))), 0,
        outdoorMapData.terrainSide - 2);
    const int tileY = std::clamp(static_cast<int>(std::floor(outdoorWorldToGridYFloat(outdoorMapData, y))), 0,
        outdoorMapData.terrainSide - 2);
    const size_t tileIndex = static_cast<size_t>(tileY * outdoorMapData.terrainSide + tileX);

    if (tileIndex >= outdoorMapData.tileMap.size()
        || outdoorMapData.tileMap[tileIndex] >= outdoorMapData.tileTilesets.size())
    {
        return std::nullopt;
    }

    return outdoorMapData.tileTilesets[outdoorMapData.tileMap[tileIndex]];
}

bool isOutdoorTerrainWater(const OutdoorMapData &outdoorMapData, float x, float y)
{
    return (sampleOutdoorTerrainTileAttributes(outdoorMapData, x, y) & TerrainTileWater) != 0;
}

bool isOutdoorTerrainBurning(const OutdoorMapData &outdoorMapData, float x, float y)
{
    return (sampleOutdoorTerrainTileAttributes(outdoorMapData, x, y) & TerrainTileBurn) != 0;
}

bool isOutdoorVoidCell(const OutdoorMapData &outdoorMapData, int cellX, int cellY)
{
    if (outdoorMapData.voidCells.empty() || cellX < 0 || cellY < 0 || cellX >= outdoorMapData.terrainSide
        || cellY >= outdoorMapData.terrainSide)
    {
        return false;
    }

    return outdoorMapData.voidCells[size_t(cellY) * outdoorMapData.terrainSide + size_t(cellX)] != 0;
}

std::vector<uint8_t> outdoorWalkableCellsFrom(
    const OutdoorMapData &outdoorMapData,
    const std::vector<uint8_t> *pLandMask,
    float x,
    float y)
{
    const int side = outdoorMapData.terrainSide;
    const int cells = side - 1;

    if (cells <= 0 || outdoorMapData.heightMap.size() < size_t(side) * size_t(side))
    {
        return {};
    }

    const auto height = [&outdoorMapData, side](int gridX, int gridY) -> float
    {
        return float(int(outdoorMapData.heightMap[size_t(gridY) * size_t(side) + size_t(gridX)])
            * OutdoorMapData::TerrainHeightScale);
    };
    const auto walkable = [&](int cellX, int cellY) -> bool
    {
        const size_t maskIndex = size_t(cellY) * size_t(cells) + size_t(cellX);

        if (isOutdoorVoidCell(outdoorMapData, cellX, cellY)
            || (pLandMask != nullptr && maskIndex < pLandMask->size() && (*pLandMask)[maskIndex] == 0))
        {
            return false;
        }

        const float middle = float(OutdoorMapData::TerrainTileSize) * 0.5f;

        if (isOutdoorTerrainWater(outdoorMapData, outdoorGridCornerWorldX(outdoorMapData, cellX) + middle,
                outdoorGridCornerWorldY(outdoorMapData, cellY) - middle))
        {
            return false;
        }

        const float corner = height(cellX, cellY);
        const float farCorner = height(cellX + 1, cellY + 1);
        return !outdoorTerrainTriangleTooSteep(corner, height(cellX + 1, cellY), farCorner)
            && !outdoorTerrainTriangleTooSteep(corner, height(cellX, cellY + 1), farCorner);
    };

    std::vector<uint8_t> reached(size_t(cells) * size_t(cells), 0);
    const int startX = std::clamp(int(std::floor(outdoorWorldToGridXFloat(outdoorMapData, x))), 0, cells - 1);
    const int startY = std::clamp(int(std::floor(outdoorWorldToGridYFloat(outdoorMapData, y))), 0, cells - 1);
    std::vector<int> open = {startY * cells + startX};
    reached[size_t(open.front())] = 1;

    for (size_t next = 0; next < open.size(); ++next)
    {
        const int cellX = open[next] % cells;
        const int cellY = open[next] / cells;
        const int neighbours[4][2] = {
            {cellX + 1, cellY}, {cellX - 1, cellY}, {cellX, cellY + 1}, {cellX, cellY - 1}};

        for (const int (&neighbour)[2] : neighbours)
        {
            if (neighbour[0] < 0 || neighbour[1] < 0 || neighbour[0] >= cells || neighbour[1] >= cells)
            {
                continue;
            }

            const int index = neighbour[1] * cells + neighbour[0];

            if (reached[size_t(index)] == 0 && walkable(neighbour[0], neighbour[1]))
            {
                reached[size_t(index)] = 1;
                open.push_back(index);
            }
        }
    }

    return reached;
}

bool buildOutdoorFaceGeometry(
    const OutdoorBModel &bModel,
    size_t bModelIndex,
    const OutdoorBModelFace &face,
    size_t faceIndex,
    OutdoorFaceGeometryData &geometry,
    bool includeEtherealFaces
)
{
    if (!includeEtherealFaces && outdoorFaceIsEthereal(face.attributes))
    {
        return false;
    }

    if (face.vertexIndices.size() < 3)
    {
        return false;
    }

    geometry = {};
    geometry.bModelIndex = bModelIndex;
    geometry.faceIndex = faceIndex;
    geometry.modelName = bModel.name;
    geometry.polygonType = face.polygonType;
    geometry.attributes = face.attributes;
    geometry.isWalkable = isOutdoorWalkablePolygonType(face.polygonType);
    geometry.notAStep = (face.reserved & OutdoorFaceReservedNotAStep) != 0;
    geometry.vertices.reserve(face.vertexIndices.size());

    for (uint16_t vertexIndex : face.vertexIndices)
    {
        if (vertexIndex >= bModel.vertices.size())
        {
            geometry.vertices.clear();
            return false;
        }

        geometry.vertices.push_back(outdoorBModelVertexToWorld(bModel.vertices[vertexIndex]));
    }

    if (geometry.vertices.size() < 3)
    {
        return false;
    }

    geometry.minX = geometry.maxX = geometry.vertices[0].x;
    geometry.minY = geometry.maxY = geometry.vertices[0].y;
    geometry.minZ = geometry.maxZ = geometry.vertices[0].z;

    for (const bx::Vec3 &vertex : geometry.vertices)
    {
        geometry.minX = std::min(geometry.minX, vertex.x);
        geometry.maxX = std::max(geometry.maxX, vertex.x);
        geometry.minY = std::min(geometry.minY, vertex.y);
        geometry.maxY = std::max(geometry.maxY, vertex.y);
        geometry.minZ = std::min(geometry.minZ, vertex.z);
        geometry.maxZ = std::max(geometry.maxZ, vertex.z);
    }

    const bx::Vec3 edge1 = vecSubtract(geometry.vertices[1], geometry.vertices[0]);
    const bx::Vec3 edge2 = vecSubtract(geometry.vertices[2], geometry.vertices[0]);
    geometry.normal = hasAuthoredPlaneNormal(face) ? authoredPlaneNormal(face) : vecNormalize(vecCross(edge1, edge2));
    geometry.hasPlane = vecLength(geometry.normal) > GeometryEpsilon;
    return true;
}

bool isPointInsideOutdoorPolygon(float x, float y, const std::vector<bx::Vec3> &vertices)
{
    if (vertices.size() < 3)
    {
        return false;
    }

    bool isInside = false;
    size_t previousIndex = vertices.size() - 1;

    for (size_t currentIndex = 0; currentIndex < vertices.size(); ++currentIndex)
    {
        const bx::Vec3 &currentVertex = vertices[currentIndex];
        const bx::Vec3 &previousVertex = vertices[previousIndex];
        const bool intersects =
            ((currentVertex.y > y) != (previousVertex.y > y))
            && (x < (previousVertex.x - currentVertex.x) * (y - currentVertex.y)
                    / ((previousVertex.y - currentVertex.y) + GeometryEpsilon)
                + currentVertex.x);

        if (intersects)
        {
            isInside = !isInside;
        }

        previousIndex = currentIndex;
    }

    return isInside;
}

bool isPointInsideOutdoorPolygonProjected(
    const bx::Vec3 &point,
    const std::vector<bx::Vec3> &vertices,
    const bx::Vec3 &normal
)
{
    if (vertices.size() < 3)
    {
        return false;
    }

    enum class ProjectionAxis
    {
        X,
        Y,
        Z
    };

    const float absNormalX = std::fabs(normal.x);
    const float absNormalY = std::fabs(normal.y);
    const float absNormalZ = std::fabs(normal.z);
    ProjectionAxis projectionAxis = ProjectionAxis::Z;

    if (absNormalX >= absNormalY && absNormalX >= absNormalZ)
    {
        projectionAxis = ProjectionAxis::X;
    }
    else if (absNormalY >= absNormalX && absNormalY >= absNormalZ)
    {
        projectionAxis = ProjectionAxis::Y;
    }

    auto projectedX = [projectionAxis](const bx::Vec3 &vertex) -> float
    {
        if (projectionAxis == ProjectionAxis::X)
        {
            return vertex.y;
        }

        if (projectionAxis == ProjectionAxis::Y)
        {
            return vertex.x;
        }

        return vertex.x;
    };
    auto projectedY = [projectionAxis](const bx::Vec3 &vertex) -> float
    {
        if (projectionAxis == ProjectionAxis::X || projectionAxis == ProjectionAxis::Y)
        {
            return vertex.z;
        }

        return vertex.y;
    };

    const float x = projectedX(point);
    const float y = projectedY(point);
    bool isInside = false;
    size_t previousIndex = vertices.size() - 1;

    for (size_t currentIndex = 0; currentIndex < vertices.size(); ++currentIndex)
    {
        const float currentX = projectedX(vertices[currentIndex]);
        const float currentY = projectedY(vertices[currentIndex]);
        const float previousX = projectedX(vertices[previousIndex]);
        const float previousY = projectedY(vertices[previousIndex]);
        const bool intersects =
            ((currentY > y) != (previousY > y))
            && (x < (previousX - currentX) * (y - currentY)
                    / ((previousY - currentY) + GeometryEpsilon)
                + currentX);

        if (intersects)
        {
            isInside = !isInside;
        }

        previousIndex = currentIndex;
    }

    return isInside;
}

bool intersectOutdoorSegmentWithFace(
    const OutdoorFaceGeometryData &geometry,
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    float &intersectionFactor,
    bx::Vec3 &intersectionPoint
)
{
    if (!geometry.hasPlane || geometry.vertices.size() < 3)
    {
        return false;
    }

    if (std::max(segmentStart.x, segmentEnd.x) < geometry.minX
        || std::min(segmentStart.x, segmentEnd.x) > geometry.maxX
        || std::max(segmentStart.y, segmentEnd.y) < geometry.minY
        || std::min(segmentStart.y, segmentEnd.y) > geometry.maxY
        || std::max(segmentStart.z, segmentEnd.z) < geometry.minZ
        || std::min(segmentStart.z, segmentEnd.z) > geometry.maxZ)
    {
        return false;
    }

    const bx::Vec3 segment = vecSubtract(segmentEnd, segmentStart);
    const float denominator = vecDot(geometry.normal, segment);

    if (std::fabs(denominator) <= GeometryEpsilon)
    {
        return false;
    }

    const bx::Vec3 startToPlane = vecSubtract(geometry.vertices[0], segmentStart);
    const float factor = vecDot(geometry.normal, startToPlane) / denominator;

    if (factor < 0.0f || factor > 1.0f)
    {
        return false;
    }

    const bx::Vec3 candidatePoint = {
        segmentStart.x + segment.x * factor,
        segmentStart.y + segment.y * factor,
        segmentStart.z + segment.z * factor
    };

    if (!isPointInsideOutdoorPolygonProjected(candidatePoint, geometry.vertices, geometry.normal))
    {
        return false;
    }

    intersectionFactor = factor;
    intersectionPoint = candidatePoint;
    return true;
}

float calculateOutdoorFaceHeight(const OutdoorFaceGeometryData &geometry, float x, float y)
{
    if (geometry.polygonType == OutdoorPolygonFloor)
    {
        return geometry.vertices[0].z;
    }

    if (!geometry.hasPlane || std::fabs(geometry.normal.z) <= GeometryEpsilon)
    {
        return geometry.minZ;
    }

    return geometry.vertices[0].z
        - (geometry.normal.x * (x - geometry.vertices[0].x) + geometry.normal.y * (y - geometry.vertices[0].y))
            / geometry.normal.z;
}

bool isPointInsideOrNearOutdoorPolygon(float x, float y, const std::vector<bx::Vec3> &vertices, float slack)
{
    if (isPointInsideOutdoorPolygon(x, y, vertices))
    {
        return true;
    }

    const float slackSquared = slack * slack;

    for (size_t index = 0; index < vertices.size(); ++index)
    {
        const size_t nextIndex = (index + 1) % vertices.size();
        const float segmentX = vertices[nextIndex].x - vertices[index].x;
        const float segmentY = vertices[nextIndex].y - vertices[index].y;
        const float segmentLengthSquared = segmentX * segmentX + segmentY * segmentY;

        if (segmentLengthSquared <= GeometryEpsilon)
        {
            continue;
        }

        const float projection =
            ((x - vertices[index].x) * segmentX + (y - vertices[index].y) * segmentY) / segmentLengthSquared;
        const float clampedProjection = std::clamp(projection, 0.0f, 1.0f);
        const float closestX = vertices[index].x + segmentX * clampedProjection;
        const float closestY = vertices[index].y + segmentY * clampedProjection;
        const float deltaX = x - closestX;
        const float deltaY = y - closestY;

        if ((deltaX * deltaX + deltaY * deltaY) <= slackSquared)
        {
            return true;
        }
    }

    return false;
}

bool isOutdoorCylinderBlockedByFace(
    const OutdoorFaceGeometryData &geometry,
    float x,
    float y,
    float z,
    float radius,
    float height
)
{
    if (!geometry.hasPlane || geometry.vertices.empty())
    {
        return false;
    }

    if ((x + radius) < geometry.minX
        || (x - radius) > geometry.maxX
        || (y + radius) < geometry.minY
        || (y - radius) > geometry.maxY
        || (z + height) < geometry.minZ
        || z > geometry.maxZ)
    {
        return false;
    }

    const bx::Vec3 center = {
        x,
        y,
        z + std::min(height * 0.5f, std::max(radius, 1.0f))
    };
    const bx::Vec3 pointDelta = vecSubtract(center, geometry.vertices.front());
    const float signedDistance = vecDot(pointDelta, geometry.normal);

    if (std::abs(signedDistance) > radius)
    {
        return false;
    }

    const bx::Vec3 projectedPoint = {
        center.x - geometry.normal.x * signedDistance,
        center.y - geometry.normal.y * signedDistance,
        center.z - geometry.normal.z * signedDistance
    };

    return isPointInsideOutdoorPolygonProjected(projectedPoint, geometry.vertices, geometry.normal);
}

namespace
{
// Whether (x, y) lies within the b-model's vertices' horizontal extent: no face outside it can hold the point. From the
// vertices themselves, so moved mechanisms and edited b-models are always current.
bool outdoorBModelSpansXY(const OutdoorBModel &bModel, float x, float y)
{
    if (bModel.vertices.empty())
    {
        return false;
    }
    int minX = bModel.vertices.front().x;
    int maxX = minX;
    int minY = bModel.vertices.front().y;
    int maxY = minY;
    for (const OutdoorBModelVertex &vertex : bModel.vertices)
    {
        minX = std::min(minX, vertex.x);
        maxX = std::max(maxX, vertex.x);
        minY = std::min(minY, vertex.y);
        maxY = std::max(maxY, vertex.y);
    }
    return x >= float(minX) && x <= float(maxX) && y >= float(minY) && y <= float(maxY);
}
} // namespace

OutdoorSupportFloorSample sampleOutdoorSupportFloor(
    const OutdoorMapData &outdoorMapData,
    float x,
    float y,
    float z,
    float maxRise,
    float xySlack
)
{
    const bool bModelGround = outdoorMapUsesBModelGround(outdoorMapData);
    const float effectiveMaxRise = bModelGround ? std::max(maxRise, BModelGroundSupportRise) : maxRise;
    const float terrainHeight = bModelGround ? std::numeric_limits<float>::lowest()
                                             : sampleOutdoorTerrainHeight(outdoorMapData, x, y);
    OutdoorSupportFloorSample bestSample = {};
    bestSample.height = bModelGround ? z : terrainHeight;
    bestSample.hasFloor = !bModelGround;

    for (size_t bModelIndex = 0; bModelIndex < outdoorMapData.bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bModel = outdoorMapData.bmodels[bModelIndex];

        // The faces' own extent test below needs their geometry built first; most b-models are nowhere near.
        if (!outdoorBModelSpansXY(bModel, x, y))
        {
            continue;
        }

        for (size_t faceIndex = 0; faceIndex < bModel.faces.size(); ++faceIndex)
        {
            OutdoorFaceGeometryData geometry = {};

            if (!buildOutdoorFaceGeometry(bModel, bModelIndex, bModel.faces[faceIndex], faceIndex, geometry)
                || !geometry.isWalkable
                || x < geometry.minX
                || x > geometry.maxX
                || y < geometry.minY
                || y > geometry.maxY
                || !isPointInsideOrNearOutdoorPolygon(x, y, geometry.vertices, xySlack))
            {
                continue;
            }

            const float faceHeight = calculateOutdoorFaceHeight(geometry, x, y);

            if (faceHeight < terrainHeight
                || faceHeight > z + effectiveMaxRise
                || (geometry.notAStep && faceHeight > z + maxRise))
            {
                continue;
            }

            if (!bestSample.hasFloor || !bestSample.fromBModel || faceHeight >= bestSample.height)
            {
                bestSample.height = faceHeight;
                bestSample.fromBModel = true;
                bestSample.hasFloor = true;
                bestSample.bModelIndex = bModelIndex;
                bestSample.faceIndex = faceIndex;
            }
        }
    }

    return bestSample;
}

float sampleOutdoorSupportFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z)
{
    return sampleOutdoorSupportFloor(
        outdoorMapData,
        x,
        y,
        z,
        FloorSelectionHeightTolerance,
        FloorCheckSlack).height;
}

float sampleOutdoorPlacementFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z)
{
    return sampleOutdoorSupportFloor(
        outdoorMapData,
        x,
        y,
        z,
        std::numeric_limits<float>::max(),
        FloorCheckSlack).height;
}

float sampleOutdoorActorPlacementFloorHeight(
    const OutdoorMapData &outdoorMapData,
    float x,
    float y,
    float z,
    float xySlack)
{
    const OutdoorSupportFloorSample support = sampleOutdoorSupportFloor(
        outdoorMapData,
        x,
        y,
        z,
        FloorSelectionHeightTolerance,
        xySlack);

    if (outdoorMapUsesBModelGround(outdoorMapData))
    {
        return support.hasFloor ? support.height : z;
    }

    const float terrainHeight = sampleOutdoorRenderedTerrainHeight(outdoorMapData, x, y);

    if (support.fromBModel)
    {
        return std::max(terrainHeight, support.height);
    }

    return terrainHeight;
}

float sampleOutdoorActorPlacementFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z)
{
    return sampleOutdoorActorPlacementFloorHeight(outdoorMapData, x, y, z, FloorCheckSlack);
}

float outdoorNativeTerrainHeight(const OutdoorMapData &map, float gridX, float gridY)
{
    const int x0 = std::clamp(int(std::floor(gridX)), 0, map.terrainSide - 2);
    const int y0 = std::clamp(int(std::floor(gridY)), 0, map.terrainSide - 2);
    const float fx = std::clamp(gridX - float(x0), 0.0f, 1.0f);
    const float fy = std::clamp(gridY - float(y0), 0.0f, 1.0f);
    const float h00 = terrainVertexHeight(map, x0, y0);
    const float h10 = terrainVertexHeight(map, x0 + 1, y0);
    const float h01 = terrainVertexHeight(map, x0, y0 + 1);
    const float h11 = terrainVertexHeight(map, x0 + 1, y0 + 1);
    // The native diagonal runs from the north-west to the south-east corner.
    return fx >= fy ? h00 + fx * (h10 - h00) + fy * (h11 - h10) : h00 + fy * (h01 - h00) + fx * (h11 - h01);
}

float outdoorSmoothedTerrainHeight(const OutdoorMapData &map, float gridX, float gridY, float smoothing)
{
    const float native = outdoorNativeTerrainHeight(map, gridX, gridY);
    if (smoothing <= 0.0f)
    {
        return native;
    }
    const int x0 = std::clamp(int(std::floor(gridX)), 0, map.terrainSide - 2);
    const int y0 = std::clamp(int(std::floor(gridY)), 0, map.terrainSide - 2);
    const float fx = std::clamp(gridX - float(x0), 0.0f, 1.0f);
    const float fy = std::clamp(gridY - float(y0), 0.0f, 1.0f);
    std::array<float, 4> rows = {};
    for (int row = 0; row < 4; ++row)
    {
        const int y = y0 - 1 + row;
        rows[row] = catmullRom(terrainVertexHeight(map, x0 - 1, y), terrainVertexHeight(map, x0, y),
            terrainVertexHeight(map, x0 + 1, y), terrainVertexHeight(map, x0 + 2, y), fx);
    }
    // Through every native vertex; overshoot beside cliffs is limited to the cell's own height range, and the
    // departure from the native (collision) triangles is softly capped so creatures and walls stay grounded.
    const float lowest = std::min({terrainVertexHeight(map, x0, y0), terrainVertexHeight(map, x0 + 1, y0),
        terrainVertexHeight(map, x0, y0 + 1), terrainVertexHeight(map, x0 + 1, y0 + 1)});
    const float highest = std::max({terrainVertexHeight(map, x0, y0), terrainVertexHeight(map, x0 + 1, y0),
        terrainVertexHeight(map, x0, y0 + 1), terrainVertexHeight(map, x0 + 1, y0 + 1)});
    const float cubic = std::clamp(catmullRom(rows[0], rows[1], rows[2], rows[3], fy), lowest - 16.0f,
        highest + 16.0f);
    return native + MaximumTerrainSmoothingDeviation * std::tanh((cubic - native) / MaximumTerrainSmoothingDeviation) * smoothing;
}

std::vector<float> outdoorTerrainVertexFaceUp(const std::vector<float> &heights, int side, float spacing)
{
    if (side < 2 || spacing <= 0.0f || heights.size() != size_t(side) * side)
    {
        return {};
    }
    std::vector<float> faceUp(heights.size(), 0.0f);
    const auto normalZ = [spacing](float riseX, float riseY)
    {
        return spacing / std::sqrt(spacing * spacing + riseX * riseX + riseY * riseY);
    };
    for (int y = 0; y + 1 < side; ++y)
    {
        for (int x = 0; x + 1 < side; ++x)
        {
            const size_t nw = size_t(y) * side + x;
            const size_t ne = nw + 1;
            const size_t sw = nw + side;
            const size_t se = sw + 1;
            // The mesh splits each quad from northwest to southeast. Its two triangles share those vertices.
            const float upper = normalZ(heights[ne] - heights[nw], heights[se] - heights[ne]);
            const float lower = normalZ(heights[se] - heights[sw], heights[sw] - heights[nw]);
            const float shared = std::max(upper, lower);
            faceUp[nw] = std::max(faceUp[nw], shared);
            faceUp[se] = std::max(faceUp[se], shared);
            faceUp[ne] = std::max(faceUp[ne], upper);
            faceUp[sw] = std::max(faceUp[sw], lower);
        }
    }
    return faceUp;
}

void capRenderedTerrainUnderBModels(const OutdoorMapData &map, std::vector<float> &heights, int side, int steps)
{
    // A pool cut into a hillside sits a dozen units above a flat native terrace, while the bicubic surface bulges up
    // to its rising neighbours. Under a face the ground stays this far below it, or at most drops back to native.
    constexpr float Clearance = 4.0f;
    // Faces steeper than this are walls; the terrain beside them is not covered.
    constexpr float MinimumNormalZ = 0.25f;
    const float spacing = float(OutdoorMapData::TerrainTileSize) / float(steps);
    // Every rendered triangle overlapping a face keeps all three corners capped.
    const float reach = spacing * 1.5f;
    const float halfExtent = map.terrainHalfExtent();
    for (const OutdoorBModel &bmodel : map.bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            const bx::Vec3 normal = {float(face.planeNormalX), float(face.planeNormalY), float(face.planeNormalZ)};
            const float normalLength = bx::length(normal);
            if (face.vertexIndices.size() < 3 || normalLength <= 0.0f || normal.z < normalLength * MinimumNormalZ)
            {
                continue;
            }
            std::vector<bx::Vec3> points;
            points.reserve(face.vertexIndices.size());
            for (uint16_t index : face.vertexIndices)
            {
                if (index < bmodel.vertices.size())
                {
                    points.push_back(outdoorBModelVertexToWorld(bmodel.vertices[index]));
                }
            }
            if (points.size() != face.vertexIndices.size())
            {
                continue;
            }
            float minX = points.front().x;
            float maxX = minX;
            float minY = points.front().y;
            float maxY = minY;
            for (const bx::Vec3 &point : points)
            {
                minX = std::min(minX, point.x);
                maxX = std::max(maxX, point.x);
                minY = std::min(minY, point.y);
                maxY = std::max(maxY, point.y);
            }
            const int firstI = std::max(int(std::ceil((minX - reach + halfExtent) / spacing)), 0);
            const int lastI = std::min(int(std::floor((maxX + reach + halfExtent) / spacing)), side - 1);
            const int firstJ = std::max(int(std::ceil((halfExtent - maxY - reach) / spacing)), 0);
            const int lastJ = std::min(int(std::floor((halfExtent - minY + reach) / spacing)), side - 1);
            for (int j = firstJ; j <= lastJ; ++j)
            {
                for (int i = firstI; i <= lastI; ++i)
                {
                    const float x = float(i) * spacing - halfExtent;
                    const float y = halfExtent - float(j) * spacing;
                    bool inside = false;
                    float nearestSquared = std::numeric_limits<float>::max();
                    for (size_t a = 0, b = points.size() - 1; a < points.size(); b = a++)
                    {
                        const bx::Vec3 &p = points[a];
                        const bx::Vec3 &q = points[b];
                        if ((p.y > y) != (q.y > y) && x < p.x + (y - p.y) * (q.x - p.x) / (q.y - p.y))
                        {
                            inside = !inside;
                        }
                        const float edgeX = q.x - p.x;
                        const float edgeY = q.y - p.y;
                        const float edgeSquared = edgeX * edgeX + edgeY * edgeY;
                        const float t = edgeSquared > 0.0f
                            ? std::clamp(((x - p.x) * edgeX + (y - p.y) * edgeY) / edgeSquared, 0.0f, 1.0f) : 0.0f;
                        const float dx = x - (p.x + edgeX * t);
                        const float dy = y - (p.y + edgeY * t);
                        nearestSquared = std::min(nearestSquared, dx * dx + dy * dy);
                    }
                    if (!inside && nearestSquared > reach * reach)
                    {
                        continue;
                    }
                    const bx::Vec3 &origin = points.front();
                    const float faceZ = origin.z - (normal.x * (x - origin.x) + normal.y * (y - origin.y)) / normal.z;
                    const float native =
                        outdoorNativeTerrainHeight(map, float(i) / float(steps), float(j) / float(steps));
                    float &height = heights[size_t(j) * size_t(side) + size_t(i)];
                    height = std::min(height, std::max(native, faceZ - Clearance));
                }
            }
        }
    }
}

OutdoorTerrainPropYield::OutdoorTerrainPropYield(
    const OutdoorMapData &map,
    const std::vector<OutdoorTerrainPropFootprint> &footprints,
    int steps)
    : m_cells(std::max(map.terrainSide - 1, 1))
    , m_step(1.0f / float(std::max(steps, 1)))
{
    for (const OutdoorTerrainPropFootprint &footprint : footprints)
    {
        if (footprint.radius > 0.0f)
        {
            m_footprints.push_back({outdoorWorldToGridXFloat(map, footprint.x),
                outdoorWorldToGridYFloat(map, footprint.y), footprint.radius / float(OutdoorMapData::TerrainTileSize)});
        }
    }
    if (m_footprints.empty())
    {
        return;
    }
    // The native cells a footprint reaches: its radius, the mesh step whose corners stay native and the blend step.
    const auto cellRange = [this](const GridFootprint &footprint, int axis, bool last)
    {
        const float reach = footprint.radius + 2.0f * m_step;
        const float centre = axis == 0 ? footprint.gridX : footprint.gridY;
        return std::clamp(int(std::floor(last ? centre + reach : centre - reach)), 0, m_cells - 1);
    };
    const size_t cellCount = size_t(m_cells) * size_t(m_cells);
    m_cellFirst.assign(cellCount + 1, 0);
    for (int pass = 0; pass < 2; ++pass)
    {
        std::vector<uint32_t> fill;
        if (pass == 1)
        {
            for (size_t cell = 0; cell < cellCount; ++cell)
            {
                m_cellFirst[cell + 1] += m_cellFirst[cell];
            }
            m_cellFootprints.resize(m_cellFirst[cellCount]);
            fill.assign(m_cellFirst.begin(), m_cellFirst.end() - 1);
        }
        for (uint32_t index = 0; index < uint32_t(m_footprints.size()); ++index)
        {
            const GridFootprint &footprint = m_footprints[index];
            for (int cellY = cellRange(footprint, 1, false); cellY <= cellRange(footprint, 1, true); ++cellY)
            {
                for (int cellX = cellRange(footprint, 0, false); cellX <= cellRange(footprint, 0, true); ++cellX)
                {
                    const size_t cell = size_t(cellY) * size_t(m_cells) + size_t(cellX);
                    if (pass == 0)
                    {
                        ++m_cellFirst[cell + 1];
                    }
                    else
                    {
                        m_cellFootprints[fill[cell]++] = index;
                    }
                }
            }
        }
    }
}

float OutdoorTerrainPropYield::smoothingWeight(float gridX, float gridY) const
{
    if (m_cellFirst.empty())
    {
        return 1.0f;
    }
    const int cellX = std::clamp(int(std::floor(gridX)), 0, m_cells - 1);
    const int cellY = std::clamp(int(std::floor(gridY)), 0, m_cells - 1);
    const size_t cell = size_t(cellY) * size_t(m_cells) + size_t(cellX);
    float weight = 1.0f;
    for (uint32_t slot = m_cellFirst[cell]; slot < m_cellFirst[cell + 1]; ++slot)
    {
        const GridFootprint &footprint = m_footprints[m_cellFootprints[slot]];
        // The distance from the footprint to the square of the four mesh cells around the point: under the radius,
        // one of the rendered triangles with this corner touches the footprint.
        const float outX = std::max(std::abs(gridX - footprint.gridX) - m_step, 0.0f);
        const float outY = std::max(std::abs(gridY - footprint.gridY) - m_step, 0.0f);
        const float blend = (std::sqrt(outX * outX + outY * outY) - footprint.radius) / m_step;
        if (blend <= 0.0f)
        {
            return 0.0f;
        }
        if (blend < 1.0f)
        {
            weight = std::min(weight, blend * blend * (3.0f - 2.0f * blend));
        }
    }
    return weight;
}

bool outdoorDecorationStandsOnTerrain(const OutdoorMapData &map, float x, float y, float z, float radius)
{
    // What the party steps onto still counts as under the base; deeper than this a decoration is sunk on purpose.
    constexpr float Step = 24.0f;
    constexpr float Buried = 64.0f;
    const float gridX = outdoorWorldToGridXFloat(map, x);
    const float gridY = outdoorWorldToGridYFloat(map, y);
    const float reach = std::max(radius, 0.0f) / float(OutdoorMapData::TerrainTileSize);
    float lowest = outdoorNativeTerrainHeight(map, gridX, gridY);
    float highest = lowest;
    for (int direction = 0; direction < 8 && reach > 0.0f; ++direction)
    {
        const float angle = float(direction) * 0.78539816f;
        const float height = outdoorNativeTerrainHeight(map, gridX + reach * std::cos(angle),
            gridY + reach * std::sin(angle));
        lowest = std::min(lowest, height);
        highest = std::max(highest, height);
    }
    return z <= highest + Step && z >= lowest - Buried;
}

float outdoorDrawnTerrainHeight(
    const OutdoorMapData &map,
    const OutdoorTerrainPropYield &yield,
    float gridX,
    float gridY,
    float smoothing)
{
    // The departure from the native triangles scales with the smoothing, so a share of it is a share of the departure.
    return outdoorSmoothedTerrainHeight(map, gridX, gridY,
        smoothing > 0.0f ? smoothing * yield.smoothingWeight(gridX, gridY) : 0.0f);
}
}
