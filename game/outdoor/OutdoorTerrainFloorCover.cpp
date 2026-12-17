#include "game/outdoor/OutdoorTerrainFloorCover.h"

#include "game/FaceEnums.h"
#include "game/outdoor/OutdoorMapData.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
namespace
{
using Point = std::array<double, 2>;
using Polygon = std::vector<Point>;

double signedArea(const Polygon &polygon)
{
    double area = 0.0;
    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const Point &current = polygon[index];
        const Point &next = polygon[(index + 1) % polygon.size()];
        area += current[0] * next[1] - next[0] * current[1];
    }
    return area * 0.5;
}

// Positive on the inside (left) of the edge from -> to of a counter-clockwise polygon.
double edgeSide(const Point &from, const Point &to, const Point &point)
{
    return (to[0] - from[0]) * (point[1] - from[1]) - (to[1] - from[1]) * (point[0] - from[0]);
}

// The parts of a convex polygon on the inside and outside of one edge's line.
void splitByEdge(const Polygon &polygon, const Point &from, const Point &to, Polygon &inside, Polygon &outside)
{
    inside.clear();
    outside.clear();
    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const Point &current = polygon[index];
        const Point &next = polygon[(index + 1) % polygon.size()];
        const double currentSide = edgeSide(from, to, current);
        const double nextSide = edgeSide(from, to, next);
        if (currentSide >= 0.0)
        {
            inside.push_back(current);
        }
        if (currentSide <= 0.0)
        {
            outside.push_back(current);
        }
        if ((currentSide > 0.0 && nextSide < 0.0) || (currentSide < 0.0 && nextSide > 0.0))
        {
            const double t = currentSide / (currentSide - nextSide);
            const Point crossing = {current[0] + (next[0] - current[0]) * t, current[1] + (next[1] - current[1]) * t};
            inside.push_back(crossing);
            outside.push_back(crossing);
        }
    }
}

bool keep(const Polygon &polygon)
{
    return polygon.size() >= 3 && std::abs(signedArea(polygon)) >= TerrainFloorMinPieceArea;
}

std::array<double, 3> barycentric(const std::array<Point, 3> &triangle, const Point &point)
{
    const double area = edgeSide(triangle[0], triangle[1], triangle[2]);
    const double first = edgeSide(triangle[1], triangle[2], point) / area;
    const double second = edgeSide(triangle[2], triangle[0], point) / area;
    return {first, second, 1.0 - first - second};
}
}

std::vector<OutdoorTerrainFloor> collectOutdoorTerrainFloors(const OutdoorMapData &map)
{
    std::vector<OutdoorTerrainFloor> floors;
    uint32_t faceId = 0;
    for (size_t bModelIndex = 0; bModelIndex < map.bmodels.size(); ++bModelIndex)
    {
        const OutdoorBModel &bmodel = map.bmodels[bModelIndex];
        for (size_t faceIndex = 0; faceIndex < bmodel.faces.size(); ++faceIndex)
        {
            const OutdoorBModelFace &face = bmodel.faces[faceIndex];
            const uint32_t id = faceId++;
            if (face.vertexIndices.size() < 3 || face.textureName.empty() || face.planeNormalZ <= 0
                || hasFaceAttribute(face.attributes, FaceAttribute::Invisible)
                || std::any_of(face.vertexIndices.begin(), face.vertexIndices.end(),
                    [&bmodel](uint16_t index) { return index >= bmodel.vertices.size(); }))
            {
                continue;
            }
            const int z = bmodel.vertices[face.vertexIndices.front()].z;
            OutdoorTerrainFloor floor;
            floor.faceId = id;
            floor.bModelIndex = uint32_t(bModelIndex);
            floor.faceIndex = uint32_t(faceIndex);
            floor.z = float(z);
            bool flat = true;
            for (uint16_t index : face.vertexIndices)
            {
                const OutdoorBModelVertex &vertex = bmodel.vertices[index];
                flat = flat && vertex.z == z;
                floor.points.push_back({double(vertex.x), double(vertex.y)});
            }
            const double area = signedArea(floor.points);
            if (!flat || std::abs(area) < 1.0)
            {
                continue;
            }
            if (area < 0.0)
            {
                std::reverse(floor.points.begin(), floor.points.end());
            }
            // Convex: no corner turns clockwise (collinear corners are fine).
            bool convex = true;
            for (size_t index = 0; index < floor.points.size() && convex; ++index)
            {
                convex = edgeSide(floor.points[index], floor.points[(index + 1) % floor.points.size()],
                    floor.points[(index + 2) % floor.points.size()]) >= -1.0e-6;
            }
            if (!convex)
            {
                continue;
            }
            floor.boundsMin = floor.points.front();
            floor.boundsMax = floor.points.front();
            for (const Point &point : floor.points)
            {
                floor.boundsMin = {std::min(floor.boundsMin[0], point[0]), std::min(floor.boundsMin[1], point[1])};
                floor.boundsMax = {std::max(floor.boundsMax[0], point[0]), std::max(floor.boundsMax[1], point[1])};
            }
            floors.push_back(std::move(floor));
        }
    }
    return floors;
}

std::vector<OutdoorTerrainPiece> splitOutdoorTerrainTriangle(const std::array<Point, 3> &triangle,
    std::span<const OutdoorTerrainFloor> floors, std::span<const uint32_t> candidates)
{
    std::vector<Polygon> uncovered = {Polygon(triangle.begin(), triangle.end())};
    // The triangle's winding: clipping runs counter-clockwise and the pieces are turned back to match.
    const bool clockwise = signedArea(uncovered.front()) < 0.0;
    if (clockwise)
    {
        std::reverse(uncovered.front().begin(), uncovered.front().end());
    }
    std::vector<OutdoorTerrainPiece> pieces;
    const auto emit = [&](Polygon polygon, int32_t floor)
    {
        if (clockwise)
        {
            std::reverse(polygon.begin(), polygon.end());
        }
        OutdoorTerrainPiece piece;
        piece.floor = floor;
        for (const Point &point : polygon)
        {
            piece.corners.push_back(barycentric(triangle, point));
        }
        pieces.push_back(std::move(piece));
    };
    bool covered = false;
    Polygon inside;
    Polygon outside;
    for (uint32_t candidate : candidates)
    {
        const OutdoorTerrainFloor &floor = floors[candidate];
        std::vector<Polygon> remaining;
        for (Polygon &piece : uncovered)
        {
            // Each edge of the floor cuts off the part of the piece outside it; what is left lies under the floor.
            Polygon current = std::move(piece);
            for (size_t edge = 0; edge < floor.points.size() && keep(current); ++edge)
            {
                splitByEdge(current, floor.points[edge], floor.points[(edge + 1) % floor.points.size()], inside,
                    outside);
                if (keep(outside))
                {
                    remaining.push_back(outside);
                }
                current = inside;
            }
            if (keep(current))
            {
                covered = true;
                emit(current, int32_t(candidate));
            }
        }
        uncovered = std::move(remaining);
    }
    if (!covered)
    {
        return {};
    }
    for (Polygon &piece : uncovered)
    {
        emit(std::move(piece), -1);
    }
    return pieces;
}
}
