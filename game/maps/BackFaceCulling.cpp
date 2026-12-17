#include "game/maps/BackFaceCulling.h"

#include <algorithm>
#include <cmath>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
using Point3 = std::array<float, 3>;
using Point2 = std::array<double, 2>;

std::array<double, 3> newellNormal(std::span<const Point3> points)
{
    std::array<double, 3> normal = {0.0, 0.0, 0.0};
    for (size_t index = 0; index < points.size(); ++index)
    {
        const Point3 &current = points[index];
        const Point3 &next = points[(index + 1) % points.size()];
        normal[0] += (double(current[1]) - next[1]) * (double(current[2]) + next[2]);
        normal[1] += (double(current[2]) - next[2]) * (double(current[0]) + next[0]);
        normal[2] += (double(current[0]) - next[0]) * (double(current[1]) + next[1]);
    }
    return normal;
}

double length(const std::array<double, 3> &vector)
{
    return std::sqrt(vector[0] * vector[0] + vector[1] * vector[1] + vector[2] * vector[2]);
}

double dot(const std::array<double, 3> &left, const Point3 &right)
{
    return left[0] * right[0] + left[1] * right[1] + left[2] * right[2];
}

// An in-plane basis for a unit normal.
std::array<std::array<double, 3>, 2> planeBasis(const std::array<double, 3> &normal)
{
    const std::array<double, 3> reference = std::abs(normal[2]) < 0.9 ? std::array<double, 3>{0.0, 0.0, 1.0}
                                                                         : std::array<double, 3>{1.0, 0.0, 0.0};
    std::array<double, 3> axisU = {reference[1] * normal[2] - reference[2] * normal[1],
        reference[2] * normal[0] - reference[0] * normal[2], reference[0] * normal[1] - reference[1] * normal[0]};
    const double axisLength = length(axisU);
    for (double &value : axisU)
    {
        value /= axisLength;
    }
    const std::array<double, 3> axisV = {normal[1] * axisU[2] - normal[2] * axisU[1],
        normal[2] * axisU[0] - normal[0] * axisU[2], normal[0] * axisU[1] - normal[1] * axisU[0]};
    return {axisU, axisV};
}

std::vector<Point2> project(std::span<const Point3> points, const std::array<std::array<double, 3>, 2> &basis)
{
    std::vector<Point2> projected;
    projected.reserve(points.size());
    for (const Point3 &point : points)
    {
        projected.push_back({dot(basis[0], point), dot(basis[1], point)});
    }
    return projected;
}

double signedArea(const std::vector<Point2> &polygon)
{
    double area = 0.0;
    for (size_t index = 0; index < polygon.size(); ++index)
    {
        const Point2 &current = polygon[index];
        const Point2 &next = polygon[(index + 1) % polygon.size()];
        area += current[0] * next[1] - next[0] * current[1];
    }
    return area * 0.5;
}

struct PreparedFace
{
    std::array<double, 3> normal = {0.0, 0.0, 0.0};
    double distance = 0.0;
    double area = 0.0;
    Point3 boundsMin = {0.0f, 0.0f, 0.0f};
    Point3 boundsMax = {0.0f, 0.0f, 0.0f};
    bool valid = false;
};

PreparedFace prepare(const BackFaceCullingFace &face)
{
    PreparedFace prepared;
    if (face.points.size() < 3)
    {
        return prepared;
    }
    const std::array<double, 3> normal = newellNormal(face.points);
    const double normalLength = length(normal);
    // Twice the area; a face under one square unit has no side to show.
    if (normalLength < 2.0)
    {
        return prepared;
    }
    prepared.normal = {normal[0] / normalLength, normal[1] / normalLength, normal[2] / normalLength};
    prepared.area = normalLength * 0.5;
    double distance = 0.0;
    prepared.boundsMin = face.points.front();
    prepared.boundsMax = face.points.front();
    for (const Point3 &point : face.points)
    {
        distance += dot(prepared.normal, point);
        for (size_t axis = 0; axis < 3; ++axis)
        {
            prepared.boundsMin[axis] = std::min(prepared.boundsMin[axis], point[axis]);
            prepared.boundsMax[axis] = std::max(prepared.boundsMax[axis], point[axis]);
        }
    }
    prepared.distance = distance / double(face.points.size());
    prepared.valid = true;
    return prepared;
}

bool boundsOverlap(const PreparedFace &first, const PreparedFace &second)
{
    for (size_t axis = 0; axis < 3; ++axis)
    {
        if (first.boundsMin[axis] > second.boundsMax[axis] + TwinPlaneSlack
            || second.boundsMin[axis] > first.boundsMax[axis] + TwinPlaneSlack)
        {
            return false;
        }
    }
    return true;
}

bool cornersInPlane(const BackFaceCullingFace &face, const PreparedFace &plane)
{
    return std::all_of(face.points.begin(), face.points.end(), [&plane](const Point3 &point)
        {
            return std::abs(dot(plane.normal, point) - plane.distance) <= TwinPlaneSlack;
        });
}
}

std::optional<BackFaceCulling> parseBackFaceCulling(std::string_view text)
{
    if (text == "off")
    {
        return BackFaceCulling::Off;
    }
    if (text == "twins")
    {
        return BackFaceCulling::Twins;
    }
    if (text == "original")
    {
        return BackFaceCulling::Original;
    }
    return std::nullopt;
}

std::string_view backFaceCullingName(BackFaceCulling mode)
{
    switch (mode)
    {
    case BackFaceCulling::Off:
        return "off";
    case BackFaceCulling::Twins:
        return "twins";
    case BackFaceCulling::Original:
        return "original";
    }
    return "off";
}

float sharedPlanarArea(std::span<const Point3> first, std::span<const Point3> second)
{
    if (first.size() < 3 || second.size() < 3)
    {
        return 0.0f;
    }
    const std::array<double, 3> normal = newellNormal(first);
    const double normalLength = length(normal);
    if (normalLength <= 0.0)
    {
        return 0.0f;
    }
    const std::array<double, 3> unit = {normal[0] / normalLength, normal[1] / normalLength, normal[2] / normalLength};
    const std::array<std::array<double, 3>, 2> basis = planeBasis(unit);
    const std::vector<Point2> clipper = project(first, basis);
    std::vector<Point2> polygon = project(second, basis);
    // Inside every edge of the clipper, on the side its winding turns to.
    const double orientation = signedArea(clipper) >= 0.0 ? 1.0 : -1.0;
    for (size_t edge = 0; edge < clipper.size() && !polygon.empty(); ++edge)
    {
        const Point2 &from = clipper[edge];
        const Point2 &to = clipper[(edge + 1) % clipper.size()];
        const double edgeX = to[0] - from[0];
        const double edgeY = to[1] - from[1];
        if (edgeX == 0.0 && edgeY == 0.0)
        {
            continue;
        }
        const auto side = [&](const Point2 &point)
        {
            return orientation * (edgeX * (point[1] - from[1]) - edgeY * (point[0] - from[0]));
        };
        std::vector<Point2> clipped;
        clipped.reserve(polygon.size() + 1);
        for (size_t index = 0; index < polygon.size(); ++index)
        {
            const Point2 &current = polygon[index];
            const Point2 &next = polygon[(index + 1) % polygon.size()];
            const double currentSide = side(current);
            const double nextSide = side(next);
            if (currentSide >= 0.0)
            {
                clipped.push_back(current);
            }
            if ((currentSide >= 0.0) != (nextSide >= 0.0))
            {
                const double t = currentSide / (currentSide - nextSide);
                clipped.push_back({current[0] + (next[0] - current[0]) * t, current[1] + (next[1] - current[1]) * t});
            }
        }
        polygon = std::move(clipped);
    }
    return polygon.size() < 3 ? 0.0f : float(std::abs(signedArea(polygon)));
}

std::vector<uint8_t> findBackToBackTwins(std::span<const BackFaceCullingFace> faces)
{
    std::vector<uint8_t> twins(faces.size(), 0);
    std::vector<PreparedFace> prepared;
    prepared.reserve(faces.size());
    for (const BackFaceCullingFace &face : faces)
    {
        prepared.push_back(prepare(face));
    }
    // Faces by their plane's distance along its normal turned to one hemisphere: a twin, facing the other way, has
    // the same plane. Neighbouring buckets catch distances on either side of a bucket edge.
    constexpr double BucketSize = 4.0;
    const auto canonicalDistance = [](const PreparedFace &face)
    {
        const std::array<double, 3> &n = face.normal;
        const bool flip = n[0] < 0.0 || (n[0] == 0.0 && (n[1] < 0.0 || (n[1] == 0.0 && n[2] < 0.0)));
        return flip ? -face.distance : face.distance;
    };
    std::unordered_map<int64_t, std::vector<uint32_t>> buckets;
    for (uint32_t index = 0; index < prepared.size(); ++index)
    {
        if (prepared[index].valid)
        {
            buckets[int64_t(std::floor(canonicalDistance(prepared[index]) / BucketSize))].push_back(index);
        }
    }
    const double maxCosine = -std::cos(double(TwinMaxAngleDegrees) * 3.14159265358979323846 / 180.0);
    for (uint32_t index = 0; index < prepared.size(); ++index)
    {
        const PreparedFace &face = prepared[index];
        if (!face.valid || !faces[index].eligible)
        {
            continue;
        }
        const int64_t bucket = int64_t(std::floor(canonicalDistance(face) / BucketSize));
        bool found = false;
        for (int64_t neighbour = bucket - 1; neighbour <= bucket + 1 && !found; ++neighbour)
        {
            const auto candidates = buckets.find(neighbour);
            if (candidates == buckets.end())
            {
                continue;
            }
            for (uint32_t other : candidates->second)
            {
                const PreparedFace &candidate = prepared[other];
                if (other == index
                    || face.normal[0] * candidate.normal[0] + face.normal[1] * candidate.normal[1]
                            + face.normal[2] * candidate.normal[2] > maxCosine
                    || !boundsOverlap(face, candidate) || !cornersInPlane(faces[other], face)
                    || !cornersInPlane(faces[index], candidate))
                {
                    continue;
                }
                const double shared = sharedPlanarArea(faces[index].points, faces[other].points);
                if (shared >= TwinMinOverlapArea
                    && shared >= TwinMinOverlapShare * std::min(face.area, candidate.area))
                {
                    found = true;
                    break;
                }
            }
        }
        twins[index] = found ? 1 : 0;
    }
    return twins;
}

std::vector<uint8_t> backCulledFaces(BackFaceCulling mode, std::span<const BackFaceCullingFace> faces)
{
    std::vector<uint8_t> culled(faces.size(), 0);
    if (mode == BackFaceCulling::Off)
    {
        return culled;
    }
    if (mode == BackFaceCulling::Twins)
    {
        culled = findBackToBackTwins(faces);
    }
    for (size_t index = 0; index < faces.size(); ++index)
    {
        const BackFaceCullingFace &face = faces[index];
        if (mode == BackFaceCulling::Original)
        {
            culled[index] = face.eligible && face.points.size() >= 3 ? 1 : 0;
        }
        if (culled[index] != 0 && face.storedNormal)
        {
            const std::array<double, 3> winding = newellNormal(face.points);
            const std::array<float, 3> &stored = *face.storedNormal;
            const bool known = stored[0] != 0.0f || stored[1] != 0.0f || stored[2] != 0.0f;
            if (known && winding[0] * stored[0] + winding[1] * stored[1] + winding[2] * stored[2] <= 0.0)
            {
                culled[index] = 0;
            }
        }
    }
    return culled;
}
}
