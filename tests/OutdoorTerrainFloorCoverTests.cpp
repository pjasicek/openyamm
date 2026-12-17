#include "doctest/doctest.h"

#include "game/outdoor/OutdoorTerrainFloorCover.h"

#include <cmath>
#include <vector>

namespace
{
using OpenYAMM::Game::OutdoorTerrainFloor;
using OpenYAMM::Game::OutdoorTerrainPiece;
using OpenYAMM::Game::splitOutdoorTerrainTriangle;

OutdoorTerrainFloor square(double x0, double y0, double x1, double y1)
{
    OutdoorTerrainFloor floor;
    floor.points = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}};
    floor.boundsMin = {x0, y0};
    floor.boundsMax = {x1, y1};
    return floor;
}

// The piece's area in the triangle's plane, from its barycentric corners.
double pieceArea(const OutdoorTerrainPiece &piece, const std::array<std::array<double, 2>, 3> &triangle)
{
    double area = 0.0;
    std::vector<std::array<double, 2>> points;
    for (const std::array<double, 3> &weights : piece.corners)
    {
        points.push_back({weights[0] * triangle[0][0] + weights[1] * triangle[1][0] + weights[2] * triangle[2][0],
            weights[0] * triangle[0][1] + weights[1] * triangle[1][1] + weights[2] * triangle[2][1]});
    }
    for (size_t index = 0; index < points.size(); ++index)
    {
        const std::array<double, 2> &current = points[index];
        const std::array<double, 2> &next = points[(index + 1) % points.size()];
        area += current[0] * next[1] - next[0] * current[1];
    }
    return area * 0.5;
}

// A native terrain triangle: (0, 0), (512, -512), (512, 0), counter-clockwise seen from above.
const std::array<std::array<double, 2>, 3> Triangle = {{{0.0, 0.0}, {512.0, -512.0}, {512.0, 0.0}}};
}

TEST_CASE("terrain under a floor: a floor over the whole triangle covers it in one piece")
{
    const std::vector<OutdoorTerrainFloor> floors = {square(-100.0, -600.0, 600.0, 100.0)};
    const std::vector<uint32_t> candidates = {0};
    const std::vector<OutdoorTerrainPiece> pieces = splitOutdoorTerrainTriangle(Triangle, floors, candidates);
    REQUIRE(pieces.size() == 1);
    CHECK(pieces[0].floor == 0);
    CHECK(pieceArea(pieces[0], Triangle) == doctest::Approx(512.0 * 512.0 * 0.5));
}

TEST_CASE("terrain under a floor: a floor beside the triangle leaves it as it is")
{
    const std::vector<OutdoorTerrainFloor> floors = {square(600.0, 0.0, 700.0, 100.0)};
    const std::vector<uint32_t> candidates = {0};
    CHECK(splitOutdoorTerrainTriangle(Triangle, floors, candidates).empty());
}

TEST_CASE("terrain under a floor: a partly covered triangle splits into covered and uncovered pieces")
{
    // Two adjacent floors, each over part of the triangle; the rest stays land.
    const std::vector<OutdoorTerrainFloor> floors = {square(256.0, -256.0, 600.0, 100.0),
        square(256.0, -600.0, 600.0, -256.0)};
    const std::vector<uint32_t> candidates = {0, 1};
    const std::vector<OutdoorTerrainPiece> pieces = splitOutdoorTerrainTriangle(Triangle, floors, candidates);
    double covered[2] = {0.0, 0.0};
    double uncovered = 0.0;
    for (const OutdoorTerrainPiece &piece : pieces)
    {
        const double area = pieceArea(piece, Triangle);
        // The pieces keep the triangle's counter-clockwise winding.
        CHECK(area > 0.0);
        if (piece.floor < 0)
        {
            uncovered += area;
        }
        else
        {
            covered[piece.floor] += area;
        }
    }
    // Floor 0 takes the square (256..512, -256..0) of which the triangle (x >= -y) holds all but a corner triangle.
    CHECK(covered[0] == doctest::Approx(256.0 * 256.0));
    CHECK(covered[1] == doctest::Approx(256.0 * 256.0 * 0.5));
    CHECK(uncovered == doctest::Approx(512.0 * 512.0 * 0.5 - 256.0 * 256.0 * 1.5));
}

TEST_CASE("terrain under a floor: overlapping floors share no piece")
{
    const std::vector<OutdoorTerrainFloor> floors = {square(-100.0, -600.0, 600.0, 100.0),
        square(-100.0, -600.0, 600.0, 100.0)};
    const std::vector<uint32_t> candidates = {0, 1};
    const std::vector<OutdoorTerrainPiece> pieces = splitOutdoorTerrainTriangle(Triangle, floors, candidates);
    REQUIRE(pieces.size() == 1);
    CHECK(pieces[0].floor == 0);
}

TEST_CASE("terrain under a floor: a clockwise triangle keeps its winding")
{
    const std::array<std::array<double, 2>, 3> clockwise = {{Triangle[0], Triangle[2], Triangle[1]}};
    const std::vector<OutdoorTerrainFloor> floors = {square(256.0, -256.0, 600.0, 100.0)};
    const std::vector<uint32_t> candidates = {0};
    for (const OutdoorTerrainPiece &piece : splitOutdoorTerrainTriangle(clockwise, floors, candidates))
    {
        CHECK(pieceArea(piece, clockwise) < 0.0);
    }
}
