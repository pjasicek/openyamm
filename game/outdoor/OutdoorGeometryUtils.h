#pragma once

#include "game/outdoor/OutdoorMapData.h"

#include <bx/math.h>

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// World <-> terrain grid on the map's own grid (centre at terrainHalfSide: 64 on a classic map, 80 on a 160 map).
inline float outdoorGridCornerWorldX(const OutdoorMapData &map, int gridX)
{
    return static_cast<float>((gridX - map.terrainHalfSide()) * OutdoorMapData::TerrainTileSize);
}

inline float outdoorGridCornerWorldY(const OutdoorMapData &map, int gridY)
{
    return static_cast<float>((map.terrainHalfSide() - gridY) * OutdoorMapData::TerrainTileSize);
}

inline float outdoorWorldToGridXFloat(const OutdoorMapData &map, float x)
{
    return x / static_cast<float>(OutdoorMapData::TerrainTileSize) + static_cast<float>(map.terrainHalfSide());
}

inline float outdoorWorldToGridYFloat(const OutdoorMapData &map, float y)
{
    return static_cast<float>(map.terrainHalfSide()) - (y / static_cast<float>(OutdoorMapData::TerrainTileSize));
}

// The classic 128 grid only (Map Studio, tests of classic maps); game code uses the map-aware forms above.
inline float outdoorGridCornerWorldX(int gridX)
{
    return static_cast<float>((gridX - 64) * OutdoorMapData::TerrainTileSize);
}

inline float outdoorGridCornerWorldY(int gridY)
{
    return static_cast<float>((64 - gridY) * OutdoorMapData::TerrainTileSize);
}

inline float outdoorWorldToGridXFloat(float x)
{
    return x / static_cast<float>(OutdoorMapData::TerrainTileSize) + 64.0f;
}

inline float outdoorWorldToGridYFloat(float y)
{
    return 64.0f - (y / static_cast<float>(OutdoorMapData::TerrainTileSize));
}

// The steepest floor the party walks without sliding off (a face's unit normal z): about 45 degrees.
constexpr float OutdoorWalkableNormalZ = 0.70767211914f;

struct OutdoorFaceGeometryData
{
    size_t bModelIndex = 0;
    size_t faceIndex = 0;
    std::string modelName;
    uint8_t polygonType = 0;
    uint32_t attributes = 0;
    bool isWalkable = false;
    bool notAStep = false;
    bool hasPlane = false;
    float minX = 0.0f;
    float maxX = 0.0f;
    float minY = 0.0f;
    float maxY = 0.0f;
    float minZ = 0.0f;
    float maxZ = 0.0f;
    bx::Vec3 normal = {0.0f, 0.0f, 0.0f};
    std::vector<bx::Vec3> vertices;
};

struct OutdoorSupportFloorSample
{
    float height = 0.0f;
    bool fromBModel = false;
    size_t bModelIndex = 0;
    size_t faceIndex = 0;
    bool hasFloor = true;
};

struct OutdoorBModelTransform
{
    float translationX = 0.0f;
    float translationY = 0.0f;
    float translationZ = 0.0f;
    float pivotX = 0.0f;
    float pivotY = 0.0f;
    float pivotZ = 0.0f;
    float rotationDegreesX = 0.0f;
    float rotationDegreesY = 0.0f;
    float rotationDegreesZ = 0.0f;
};

bool outdoorFaceOccupiesSameGridCells(
    const OutdoorFaceGeometryData &before,
    const OutdoorFaceGeometryData &after,
    float gridMinX,
    float gridMinY,
    size_t gridWidth,
    size_t gridHeight,
    float cellSize);
bool isOutdoorWalkablePolygonType(uint8_t polygonType);
bool outdoorMapUsesBModelGround(const OutdoorMapData &outdoorMapData);
bx::Vec3 outdoorBModelPointToWorld(int x, int y, int z);
bx::Vec3 outdoorBModelVertexToWorld(const OutdoorBModelVertex &vertex);
bx::Vec3 transformOutdoorBModelPoint(
    const bx::Vec3 &point,
    const OutdoorBModelTransform &transform,
    float fraction);
OutdoorBModel transformOutdoorBModel(
    const OutdoorBModel &bmodel,
    const OutdoorBModelTransform &transform,
    float fraction);
float sampleOutdoorTerrainHeight(const OutdoorMapData &outdoorMapData, float x, float y);
float sampleOutdoorRenderedTerrainHeight(const OutdoorMapData &outdoorMapData, float x, float y);
// The same over another height map of the map's size (OutdoorMapData::oldHeightMap).
float sampleOutdoorTerrainHeight(
    const OutdoorMapData &outdoorMapData, const std::vector<uint8_t> &heightMap, float x, float y);
// Terrain heights at fractional grid coordinates: the native triangles, and the materials-style smoothed surface
// (bicubic through every native vertex, departing at most a few dozen units from the native triangles).
float outdoorNativeTerrainHeight(const OutdoorMapData &map, float gridX, float gridY);
float outdoorSmoothedTerrainHeight(const OutdoorMapData &map, float gridX, float gridY, float smoothing);
// Keeps a rendered terrain grid (side x side vertices, steps per native cell) under the BModels' upward-facing faces:
// the smoothed surface may rise above the native one the BModels were fitted to, through pools, channels and floors.
void capRenderedTerrainUnderBModels(const OutdoorMapData &map, std::vector<float> &heights, int side, int steps);
// Decorations stand on the native triangles, so the drawn land yields to them (Xeen D-253, every world): under the
// footprint of each decoration standing on the terrain the smoothing falls to nothing, so every rendered triangle
// touching the footprint has native corners, and it comes back to full over one rendered mesh step. Built once when
// the terrain mesh is (outdoorDrawnTerrainHeight); plants read the finished mesh (renderedHeight).
struct OutdoorTerrainPropFootprint
{
    float x = 0.0f;
    float y = 0.0f;
    float radius = 0.0f;
};

class OutdoorTerrainPropYield
{
public:
    OutdoorTerrainPropYield() = default;
    // steps: the rendered mesh's vertices per native cell.
    OutdoorTerrainPropYield(
        const OutdoorMapData &map,
        const std::vector<OutdoorTerrainPropFootprint> &footprints,
        int steps);
    // The share of the smoothing kept at a terrain grid point: 0 where a rendered triangle with this corner touches a
    // footprint, 1 one mesh step beyond that and everywhere away from props.
    float smoothingWeight(float gridX, float gridY) const;
    size_t footprintCount() const
    {
        return m_footprints.size();
    }

private:
    struct GridFootprint
    {
        float gridX = 0.0f;
        float gridY = 0.0f;
        float radius = 0.0f;
    };

    int m_cells = 0;
    float m_step = 1.0f;
    std::vector<GridFootprint> m_footprints;
    // Per native cell, the footprints reaching it: m_cellFootprints[m_cellFirst[cell] .. m_cellFirst[cell + 1]).
    std::vector<uint32_t> m_cellFirst;
    std::vector<uint32_t> m_cellFootprints;
};

// Whether a decoration whose base is at z stands on the terrain: no more than a step (24) over the highest native
// ground under its footprint (not on a BModel's floor or hung on a wall) and not buried more than 64 under the lowest.
bool outdoorDecorationStandsOnTerrain(const OutdoorMapData &map, float x, float y, float z, float radius);
// The drawn terrain at a grid point: the smoothed surface with the smoothing yielding to the props.
float outdoorDrawnTerrainHeight(
    const OutdoorMapData &map,
    const OutdoorTerrainPropYield &yield,
    float gridX,
    float gridY,
    float smoothing);
// The largest upward normal component among the rendered triangles touching each terrain vertex.
std::vector<float> outdoorTerrainVertexFaceUp(const std::vector<float> &heights, int side, float spacing);
bx::Vec3 sampleOutdoorRenderedTerrainNormal(const OutdoorMapData &outdoorMapData, float x, float y);
float sampleOutdoorTerrainNormalZ(const OutdoorMapData &outdoorMapData, float x, float y);
// Whether the terrain triangle under the point is too steep to walk up (a height range over 512, as in the original).
bool outdoorTerrainSlopeTooHigh(const OutdoorMapData &outdoorMapData, float x, float y);
bool outdoorTerrainTriangleTooSteep(float heightA, float heightB, float heightC);
uint8_t sampleOutdoorTerrainTileAttributes(const OutdoorMapData &outdoorMapData, float x, float y);
// The tileset of the terrain tile at the point; empty when the map's tile table was not read.
std::optional<uint8_t> sampleOutdoorTerrainTileset(const OutdoorMapData &outdoorMapData, float x, float y);
bool isOutdoorTerrainWater(const OutdoorMapData &outdoorMapData, float x, float y);
bool isOutdoorTerrainBurning(const OutdoorMapData &outdoorMapData, float x, float y);
// Whether a terrain cell lies in the map's void (terrain.void); false on maps without one.
bool isOutdoorVoidCell(const OutdoorMapData &outdoorMapData, int cellX, int cellY);
// The terrain cells ((terrainSide - 1) squared, row by row) a walker can reach from the point's cell over land: 1 for
// each cell joined to it by cells with no water, void or slope too steep to walk up. pLandMask (0: water), when given,
// adds the map's own water cells. Models, so bridges and walls too, are not looked at. Empty without terrain.
std::vector<uint8_t> outdoorWalkableCellsFrom(
    const OutdoorMapData &outdoorMapData,
    const std::vector<uint8_t> *pLandMask,
    float x,
    float y);
bool buildOutdoorFaceGeometry(
    const OutdoorBModel &bModel,
    size_t bModelIndex,
    const OutdoorBModelFace &face,
    size_t faceIndex,
    OutdoorFaceGeometryData &geometry,
    bool includeEtherealFaces = false
);
bool isPointInsideOutdoorPolygon(float x, float y, const std::vector<bx::Vec3> &vertices);
bool isPointInsideOrNearOutdoorPolygon(float x, float y, const std::vector<bx::Vec3> &vertices, float slack);
bool isPointInsideOutdoorPolygonProjected(
    const bx::Vec3 &point,
    const std::vector<bx::Vec3> &vertices,
    const bx::Vec3 &normal
);
float calculateOutdoorFaceHeight(const OutdoorFaceGeometryData &geometry, float x, float y);
bool intersectOutdoorSegmentWithFace(
    const OutdoorFaceGeometryData &geometry,
    const bx::Vec3 &segmentStart,
    const bx::Vec3 &segmentEnd,
    float &intersectionFactor,
    bx::Vec3 &intersectionPoint
);
bool isOutdoorCylinderBlockedByFace(
    const OutdoorFaceGeometryData &geometry,
    float x,
    float y,
    float z,
    float radius,
    float height
);
OutdoorSupportFloorSample sampleOutdoorSupportFloor(
    const OutdoorMapData &outdoorMapData,
    float x,
    float y,
    float z,
    float maxRise,
    float xySlack
);
float sampleOutdoorSupportFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z);
float sampleOutdoorPlacementFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z);
float sampleOutdoorActorPlacementFloorHeight(const OutdoorMapData &outdoorMapData, float x, float y, float z);
float sampleOutdoorActorPlacementFloorHeight(
    const OutdoorMapData &outdoorMapData,
    float x,
    float y,
    float z,
    float xySlack);
}
