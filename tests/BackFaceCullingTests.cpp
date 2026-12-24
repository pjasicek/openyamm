#include "doctest/doctest.h"

#include "game/maps/BackFaceCulling.h"

#include <array>
#include <vector>

namespace
{
using OpenYAMM::Game::BackFaceCulling;
using OpenYAMM::Game::BackFaceCullingFace;
using OpenYAMM::Game::backCulledFaces;
using OpenYAMM::Game::findBackToBackTwins;
using OpenYAMM::Game::parseBackFaceCulling;
using OpenYAMM::Game::sharedPlanarArea;

// A wall in the plane x = 0 from y0 to y1, z 0 to 100, facing +x (counter-clockwise seen from +x) or -x.
BackFaceCullingFace wall(float y0, float y1, bool facingPlusX, float x = 0.0f)
{
    BackFaceCullingFace face;
    face.points = {{x, y0, 0.0f}, {x, y1, 0.0f}, {x, y1, 100.0f}, {x, y0, 100.0f}};
    if (!facingPlusX)
    {
        face.points = {face.points[3], face.points[2], face.points[1], face.points[0]};
    }
    return face;
}
}

TEST_CASE("back face culling modes parse from world.yml words")
{
    CHECK(parseBackFaceCulling("original") == BackFaceCulling::Original);
    CHECK(parseBackFaceCulling("twins") == BackFaceCulling::Twins);
    CHECK(parseBackFaceCulling("off") == BackFaceCulling::Off);
    CHECK_FALSE(parseBackFaceCulling("on").has_value());
}

TEST_CASE("back face culling finds the back-to-back twin of a zero-thickness bulwark")
{
    // The Windling's bulwark: two faces in one plane, facing apart, overlapping; a third face beside them and a fourth
    // facing the same way as the first are no twins.
    const std::vector<BackFaceCullingFace> faces = {
        wall(0.0f, 200.0f, true),
        wall(50.0f, 300.0f, false),
        wall(400.0f, 500.0f, false),
        wall(0.0f, 200.0f, true),
        wall(0.0f, 200.0f, false, 2.0f),
    };
    const std::vector<uint8_t> twins = findBackToBackTwins(faces);
    CHECK(twins == std::vector<uint8_t>{1, 1, 0, 1, 0});
}

TEST_CASE("back face culling leaves faces sharing only an edge or a sliver untwinned")
{
    const std::vector<BackFaceCullingFace> faces = {
        wall(0.0f, 200.0f, true),
        wall(200.0f, 400.0f, false),
        // 0.01 units of overlap over 100 units of height: 1 square unit, under the minimum.
        wall(199.99f, 300.0f, false),
    };
    CHECK(findBackToBackTwins(faces) == std::vector<uint8_t>{0, 0, 0});
}

TEST_CASE("back face culling never culls ineligible faces and culls every eligible one in original mode")
{
    std::vector<BackFaceCullingFace> faces = {wall(0.0f, 200.0f, true), wall(0.0f, 200.0f, false),
        wall(400.0f, 500.0f, true)};
    faces[1].eligible = false;
    CHECK(backCulledFaces(BackFaceCulling::Off, faces) == std::vector<uint8_t>{0, 0, 0});
    // The ineligible (portal, translucent) face still hides its twin's back.
    CHECK(backCulledFaces(BackFaceCulling::Twins, faces) == std::vector<uint8_t>{1, 0, 0});
    CHECK(backCulledFaces(BackFaceCulling::Original, faces) == std::vector<uint8_t>{1, 0, 1});
}

TEST_CASE("back face culling takes a thin slab's sides as a pair and leaves a roof without an underside")
{
    const std::vector<BackFaceCullingFace> faces = {
        // A board 5 units thick: its two sides turn away from each other.
        wall(0.0f, 200.0f, true, 5.0f), wall(0.0f, 200.0f, false, 0.0f),
        // A gap 5 units wide: the two sides face each other, and their backs are seen from outside.
        wall(400.0f, 600.0f, true, 0.0f), wall(400.0f, 600.0f, false, 5.0f),
        // A lone face with a beam behind a tenth of it.
        wall(800.0f, 1000.0f, true, 5.0f), wall(800.0f, 820.0f, false, 0.0f),
        // A wall 20 units thick.
        wall(1200.0f, 1400.0f, true, 20.0f), wall(1200.0f, 1400.0f, false, 0.0f),
    };
    CHECK(backCulledFaces(BackFaceCulling::Twins, faces, 8.0f) == std::vector<uint8_t>{1, 1, 0, 0, 0, 1, 0, 0});
    CHECK(backCulledFaces(BackFaceCulling::Twins, faces) == std::vector<uint8_t>(8, 0));
}

TEST_CASE("back face culling pairs a slightly tilted slab far from the map's origin")
{
    // A canopy 6 units thick at (20000, 20000), its underside tilted by a third of a degree: the two planes pass the
    // origin more than 100 units apart.
    const float tilt = 200.0f * 0.006f;
    std::vector<BackFaceCullingFace> faces(2);
    faces[0].points = {{20000.0f, 20000.0f, 506.0f}, {20200.0f, 20000.0f, 506.0f}, {20200.0f, 20200.0f, 506.0f},
        {20000.0f, 20200.0f, 506.0f}};
    faces[1].points = {{20000.0f, 20200.0f, 500.0f}, {20200.0f, 20200.0f, 500.0f + tilt},
        {20200.0f, 20000.0f, 500.0f + tilt}, {20000.0f, 20000.0f, 500.0f}};
    CHECK(backCulledFaces(BackFaceCulling::Twins, faces, 8.0f) == std::vector<uint8_t>{1, 1});
}

TEST_CASE("back face culling measures the area two coplanar faces share")
{
    const BackFaceCullingFace first = wall(0.0f, 200.0f, true);
    const BackFaceCullingFace second = wall(50.0f, 300.0f, false);
    CHECK(sharedPlanarArea(first.points, second.points) == doctest::Approx(150.0f * 100.0f));
    CHECK(sharedPlanarArea(second.points, first.points) == doctest::Approx(150.0f * 100.0f));
}

TEST_CASE("back face culling leaves faces whose winding disagrees with their stored normal")
{
    // The original engines took the front from the stored plane normal; the GPU takes it from the winding. A face
    // where the two disagree would lose the side the original showed, so it is drawn from both sides.
    std::vector<BackFaceCullingFace> faces = {wall(0.0f, 200.0f, true), wall(0.0f, 200.0f, true),
        wall(400.0f, 500.0f, true)};
    faces[0].storedNormal = std::array<float, 3>{1.0f, 0.0f, 0.0f};
    faces[1].storedNormal = std::array<float, 3>{-1.0f, 0.0f, 0.0f};
    faces[2].storedNormal = std::array<float, 3>{0.0f, 0.0f, 0.0f};
    CHECK(backCulledFaces(BackFaceCulling::Original, faces) == std::vector<uint8_t>{1, 0, 1});
}
