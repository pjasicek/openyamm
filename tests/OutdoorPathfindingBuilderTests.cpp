#include "doctest/doctest.h"

#include "game/FaceEnums.h"
#include "game/maps/MapDeltaData.h"
#include "game/outdoor/OutdoorMovementController.h"
#include "game/outdoor/OutdoorPathfindingBuilder.h"
#include "game/outdoor/OutdoorWideSearches.h"
#include "game/pathfinding/ActorPathRuntime.h"
#include "game/pathfinding/PathPlanner.h"
#include "tests/RegressionMapLoader.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <optional>
#include <utility>
#include <vector>

TEST_SUITE_BEGIN(OpenYAMM::Tests::SharedRegressionMapSuite);

using OpenYAMM::Game::FaceAttribute;
using OpenYAMM::Game::MapDeltaData;
using OpenYAMM::Game::MapBoundaryEdge;
using OpenYAMM::Game::MapBounds;
using OpenYAMM::Game::OutdoorBModel;
using OpenYAMM::Game::OutdoorBModelFace;
using OpenYAMM::Game::OutdoorMapData;
using OpenYAMM::Game::OutdoorMovementController;
using OpenYAMM::Game::OutdoorNavigationData;
using OpenYAMM::Game::OutdoorNavigationFacetKind;
using OpenYAMM::Game::OutdoorNavigationFacetReference;
using OpenYAMM::Game::OutdoorPathMapBuildOptions;
using OpenYAMM::Game::OutdoorPathMapBuildResult;
using OpenYAMM::Game::OutdoorPathTerrainMode;
using OpenYAMM::Game::OutdoorPathfindingBuilder;
using OpenYAMM::Game::OutdoorSupportKind;
using OpenYAMM::Game::OutdoorSceneProfile;
using OpenYAMM::Game::PathFacetKind;
using OpenYAMM::Game::PathFloorSample;
using OpenYAMM::Game::PathObject;
using OpenYAMM::Game::PathPlanRequest;
using OpenYAMM::Game::PathPlanResult;
using OpenYAMM::Game::PathPlanStatus;
using OpenYAMM::Game::PathPlanner;
using OpenYAMM::Game::PathPoint;
using OpenYAMM::Tests::regressionMapLoader;
using OpenYAMM::Tests::regressionMapLoaderFailure;
using OpenYAMM::Tests::regressionMapLoaderLoaded;
using OpenYAMM::Game::faceAttributeBit;
using OpenYAMM::Game::outdoorGridCornerWorldX;
using OpenYAMM::Game::outdoorGridCornerWorldY;
using OpenYAMM::Game::sampleOutdoorRenderedTerrainHeight;

namespace
{
constexpr uint8_t OutdoorPolygonWall = 0x1;
constexpr uint8_t OutdoorPolygonFloor = 0x3;
constexpr uint8_t OutdoorPolygonInBetweenFloorAndWall = 0x4;
constexpr uint8_t OutdoorPolygonCeiling = 0x5;
constexpr uint8_t OutdoorTerrainWater = 0x02;

size_t terrainSampleIndex(size_t gridX, size_t gridY)
{
    return gridY * static_cast<size_t>(OutdoorMapData::TerrainWidth) + gridX;
}

OutdoorMapData makeOutdoorMapWithTerrain()
{
    OutdoorMapData mapData = {};
    mapData.heightMap.assign(
        static_cast<size_t>(OutdoorMapData::TerrainWidth) * static_cast<size_t>(OutdoorMapData::TerrainHeight),
        0);
    mapData.attributeMap.assign(mapData.heightMap.size(), 0);
    return mapData;
}

std::vector<uint8_t> makeOutdoorLandMask(uint8_t value = 1)
{
    return std::vector<uint8_t>(
        static_cast<size_t>(OutdoorMapData::TerrainWidth - 1)
            * static_cast<size_t>(OutdoorMapData::TerrainHeight - 1),
        value);
}

OutdoorBModelFace makeOutdoorFace(std::vector<uint16_t> vertexIndices, uint8_t polygonType, uint32_t attributes = 0)
{
    OutdoorBModelFace face = {};
    face.vertexIndices = std::move(vertexIndices);
    face.polygonType = polygonType;
    face.attributes = attributes;
    return face;
}

OutdoorBModel makePathTestBModel(uint32_t wallAttributes = 0)
{
    OutdoorBModel bModel = {};
    bModel.name = "path_test";
    bModel.vertices = {
        {-100, -100, 0},
        {100, -100, 0},
        {100, 100, 0},
        {-100, 100, 0},
        {0, -40, 0},
        {0, 40, 0},
        {0, 40, 120},
        {0, -40, 120}
    };
    bModel.faces = {
        makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonFloor),
        makeOutdoorFace({4, 5, 6, 7}, OutdoorPolygonWall, wallAttributes)
    };
    return bModel;
}

OutdoorBModel makeOutdoorPlannerBModel()
{
    OutdoorBModel bModel = {};
    bModel.name = "planner_test";
    bModel.vertices = {
        {-48, -120, 0},
        {192, -120, 0},
        {192, 120, 0},
        {-48, 120, 0},
        {72, -60, 0},
        {72, 60, 0},
        {72, 60, 120},
        {72, -60, 120}
    };
    bModel.faces = {
        makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonFloor),
        makeOutdoorFace({4, 5, 6, 7}, OutdoorPolygonWall)
    };
    return bModel;
}

OutdoorBModel makeOutdoorBridgeBModel(float centerX, float centerY, float z)
{
    OutdoorBModel bModel = {};
    bModel.name = "bridge_test";
    bModel.vertices = {
        {static_cast<int>(centerX - 192.0f), static_cast<int>(centerY - 192.0f), static_cast<int>(z)},
        {static_cast<int>(centerX + 192.0f), static_cast<int>(centerY - 192.0f), static_cast<int>(z)},
        {static_cast<int>(centerX + 192.0f), static_cast<int>(centerY + 192.0f), static_cast<int>(z)},
        {static_cast<int>(centerX - 192.0f), static_cast<int>(centerY + 192.0f), static_cast<int>(z)}
    };
    bModel.faces = {
        makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonFloor)
    };
    return bModel;
}

OutdoorMapData makeBModelStepTestMap(bool addOverheadFace)
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.noTerrain = true;

    OutdoorBModel bModel = {};
    bModel.name = "bmodel_step_test";
    bModel.vertices = {
        {-200, -100, 0},
        {0, -100, 0},
        {0, 100, 0},
        {-200, 100, 0},
        {-20, -100, 80},
        {200, -100, 80},
        {200, 100, 80},
        {-20, 100, 80},
        {0, -100, 0},
        {0, 100, 0},
        {0, 100, 80},
        {0, -100, 80},
        {-20, -100, 40},
        {200, -100, 40},
        {200, 100, 40},
        {-20, 100, 40},
    };
    bModel.faces = {
        makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonFloor),
        makeOutdoorFace({4, 5, 6, 7}, OutdoorPolygonFloor),
        makeOutdoorFace({8, 9, 10, 11}, OutdoorPolygonWall),
    };

    if (addOverheadFace)
    {
        bModel.faces.push_back(makeOutdoorFace({12, 15, 14, 13}, OutdoorPolygonCeiling));
    }

    mapData.bmodels.push_back(std::move(bModel));
    return mapData;
}

OpenYAMM::Game::OutdoorMoveState moveAcrossBModelStep(
    const OutdoorMovementController &controller,
    const OpenYAMM::Game::OutdoorBodyDimensions &body)
{
    OpenYAMM::Game::OutdoorMoveState state = controller.initializeStateForBody(-80.0f, 0.0f, 1.0f, body.radius);

    for (int step = 0; step < 80; ++step)
    {
        state = controller.resolveMoveForBody(
            state,
            body,
            384.0f,
            0.0f,
            0.0f,
            false,
            false,
            false,
            false,
            false,
            480.0f,
            1536.0f,
            4000.0f,
            1.0f / 128.0f);
    }

    return state;
}

OutdoorBModel makeOutdoorBridgeRampToFlatBModel(float centerX, float centerY)
{
    OutdoorBModel bModel = {};
    bModel.name = "bridge_ramp_to_flat_test";
    bModel.vertices = {
        {static_cast<int>(centerX - 192.0f), static_cast<int>(centerY - 128.0f), 80},
        {static_cast<int>(centerX), static_cast<int>(centerY - 128.0f), 160},
        {static_cast<int>(centerX), static_cast<int>(centerY + 128.0f), 160},
        {static_cast<int>(centerX - 192.0f), static_cast<int>(centerY + 128.0f), 80},
        {static_cast<int>(centerX), static_cast<int>(centerY - 128.0f), 160},
        {static_cast<int>(centerX + 384.0f), static_cast<int>(centerY - 128.0f), 160},
        {static_cast<int>(centerX + 384.0f), static_cast<int>(centerY + 128.0f), 160},
        {static_cast<int>(centerX), static_cast<int>(centerY + 128.0f), 160}
    };
    bModel.faces = {
        makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonInBetweenFloorAndWall),
        makeOutdoorFace({4, 5, 6, 7}, OutdoorPolygonFloor)
    };
    return bModel;
}

float bridgeRampHeightAt(float seamX, float x)
{
    return 80.0f + ((x - (seamX - 192.0f)) / 192.0f) * 80.0f;
}

PathObject makeOutdoorPathObject()
{
    PathObject object = {};
    object.radius = 8.0f;
    object.stepLength = 24.0f;
    object.stepHeight = 48.0f;
    object.dropHeight = 48.0f;
    return object;
}

PathPlanRequest makeOutdoorPathRequest()
{
    PathPlanRequest request = {};
    request.object = makeOutdoorPathObject();
    request.nodeLimit = 8000;
    return request;
}
}

TEST_CASE("outdoor BModel movement honors the configured body step height")
{
    const OutdoorMapData mapData = makeBModelStepTestMap(false);
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);

    const OpenYAMM::Game::OutdoorMoveState lowStep =
        moveAcrossBModelStep(controller, OpenYAMM::Game::OutdoorBodyDimensions{10.0f, 30.0f, 40.96f});
    const OpenYAMM::Game::OutdoorMoveState highStep =
        moveAcrossBModelStep(controller, OpenYAMM::Game::OutdoorBodyDimensions{10.0f, 30.0f, 128.0f});

    INFO("low step position=" << lowStep.x << "," << lowStep.y << "," << lowStep.footZ);
    INFO("high step position=" << highStep.x << "," << highStep.y << "," << highStep.footZ);
    CHECK_LT(lowStep.footZ, 40.0f);
    CHECK_GT(highStep.footZ, 80.0f);
}

TEST_CASE("outdoor BModel movement cannot step through an overhead face")
{
    const OutdoorMapData mapData = makeBModelStepTestMap(true);
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorMoveState state =
        moveAcrossBModelStep(controller, OpenYAMM::Game::OutdoorBodyDimensions{10.0f, 30.0f, 128.0f});

    CHECK_LT(state.footZ, 40.0f);
}

TEST_CASE("outdoor actor leaving elevated support falls instead of snapping to terrain")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.bmodels.push_back(makeOutdoorBridgeBModel(0.0f, 0.0f, 160.0f));
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeActorStateForBodyPreservingZ(190.0f, 0.0f, 161.0f, 40.0f);
    REQUIRE_EQ(state.supportKind, OutdoorSupportKind::BModelFace);
    REQUIRE_FALSE(state.airborne);

    for (int tick = 0; tick < 16 && !state.airborne; ++tick)
    {
        const float previousZ = state.footZ;
        state = controller.resolveOutdoorActorMove(
            state, {40.0f, 128.0f}, 1000.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
        CHECK(state.footZ >= previousZ - 1.0f);
    }
    REQUIRE(state.airborne);
    CHECK(state.footZ > 150.0f);

    for (int tick = 0; tick < 256 && state.airborne; ++tick)
    {
        state = controller.resolveOutdoorActorMove(
            state, {40.0f, 128.0f}, 384.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
        CHECK(state.footZ >= 1.0f);
    }
    CHECK_FALSE(state.airborne);
    CHECK_EQ(state.supportKind, OutdoorSupportKind::Terrain);
    CHECK(state.footZ == doctest::Approx(1.0f));
    CHECK(state.verticalVelocity == doctest::Approx(0.0f));
}

TEST_CASE("outdoor actor retains ground adhesion across a small downward step")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.bmodels.push_back(makeOutdoorBridgeBModel(0.0f, 0.0f, 8.0f));
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeActorStateForBodyPreservingZ(190.0f, 0.0f, 9.0f, 40.0f);

    for (int tick = 0; tick < 16; ++tick)
    {
        state = controller.resolveOutdoorActorMove(
            state, {40.0f, 128.0f}, 1000.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
        CHECK_FALSE(state.airborne);
    }
    CHECK_EQ(state.supportKind, OutdoorSupportKind::Terrain);
    CHECK(state.footZ == doctest::Approx(1.0f));
}

TEST_CASE("outdoor actor gravity accumulates while moving and while stationary")
{
    const OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    for (float horizontalVelocity : {0.0f, 384.0f})
    {
        OpenYAMM::Game::OutdoorMoveState state =
            controller.initializeActorStateForBodyPreservingZ(0.0f, 0.0f, 1000.0f, 40.0f);
        for (int tick = 0; tick < 128; ++tick)
        {
            state = controller.resolveOutdoorActorMove(
                state, {40.0f, 128.0f}, horizontalVelocity, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
        }
        CHECK(state.airborne);
        CHECK(state.footZ > 350.0f);
        CHECK(state.footZ < 360.0f);
        CHECK(state.verticalVelocity == doctest::Approx(-1280.0f));
    }
}

TEST_CASE("outdoor actor step checks the entire lift and destination body clearance")
{
    for (int ceilingZ : {40, 96, 112})
    {
        for (bool untouchable : {false, true})
        {
            OutdoorMapData mapData = makeBModelStepTestMap(true);
            mapData.bmodels[0].faces[2].vertexIndices = {8, 11, 10, 9};
            for (size_t vertexIndex = 12; vertexIndex < 16; ++vertexIndex)
            {
                mapData.bmodels[0].vertices[vertexIndex].z = ceilingZ;
            }
            if (untouchable)
            {
                mapData.bmodels[0].faces.back().attributes = faceAttributeBit(FaceAttribute::Untouchable);
            }
            const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
            OpenYAMM::Game::OutdoorMoveState state =
                controller.initializeActorStateForBodyPreservingZ(-80.0f, 0.0f, 1.0f, 10.0f);
            for (int tick = 0; tick < 80; ++tick)
            {
                state = controller.resolveOutdoorActorMove(
                    state, {10.0f, 30.0f, 128.0f}, 384.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
            }
            INFO("ceiling=" << ceilingZ << " untouchable=" << untouchable);
            if (ceilingZ == 112 || untouchable)
            {
                CHECK(state.x > 100.0f);
                CHECK(state.footZ == doctest::Approx(81.0f));
            }
            else
            {
                CHECK(state.x < 0.0f);
                CHECK(state.footZ < 40.0f);
            }
        }
    }
}

TEST_CASE("outdoor actor step still honors body step height without overhead geometry")
{
    const OutdoorMapData mapData = makeBModelStepTestMap(false);
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    for (float stepHeight : {40.0f, 128.0f})
    {
        OpenYAMM::Game::OutdoorMoveState state =
            controller.initializeActorStateForBodyPreservingZ(-80.0f, 0.0f, 1.0f, 10.0f);
        for (int tick = 0; tick < 80; ++tick)
        {
            state = controller.resolveOutdoorActorMove(
                state, {10.0f, 30.0f, stepHeight}, 384.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
        }
        if (stepHeight == 40.0f)
        {
            CHECK(state.footZ < 40.0f);
        }
        else
        {
            CHECK(state.footZ == doctest::Approx(81.0f));
        }
    }
}

TEST_CASE("outdoor actor step checks sloped and off-center overhead geometry across its radius")
{
    for (int obstruction = 0; obstruction < 4; ++obstruction)
    {
        OutdoorMapData mapData = makeBModelStepTestMap(true);
        OutdoorBModel &model = mapData.bmodels[0];
        model.faces[2].vertexIndices = {8, 11, 10, 9};
        if (obstruction == 0)
        {
            // Center clearance is 115, but the sloped ceiling enters the raised body's footprint.
            model.vertices[12].z = model.vertices[13].z = 65;
            model.vertices[14].z = model.vertices[15].z = 165;
        }
        else
        {
            const int nearY = obstruction == 3 ? 11 : 8;
            model.vertices[12] = {-20, nearY, 96};
            model.vertices[13] = {200, nearY, 96};
            model.vertices[14] = {200, 14, 96};
            model.vertices[15] = {-20, 14, 96};
            if (obstruction == 2)
            {
                // A suspended vertical face touches the raised body, but misses its initial height.
                model.vertices[12] = {-20, 8, 85};
                model.vertices[13] = {200, 8, 85};
                model.vertices[14] = {200, 8, 100};
                model.vertices[15] = {-20, 8, 100};
                model.faces.back().polygonType = OutdoorPolygonWall;
            }
        }

        const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        // Start under the obstruction's footprint so this checks the lift itself, not later steering around it.
        const OpenYAMM::Game::OutdoorMoveState start =
            controller.initializeActorStateForBodyPreservingZ(-17.0f, 0.0f, 1.0f, 10.0f);
        const OpenYAMM::Game::OutdoorMoveState state = controller.resolveOutdoorActorMove(
            start, {10.0f, 30.0f, 128.0f}, 384.0f, 0.0f, 0.0f, false, 1.0f / 128.0f);
        INFO("obstruction=" << obstruction);
        if (obstruction == 3)
        {
            CHECK(state.footZ == doctest::Approx(81.0f));
        }
        else
        {
            CHECK(state.x < 0.0f);
            CHECK(state.footZ < 40.0f);
        }
    }
}

namespace
{
enum class LipKind
{
    Tread,
    WallFront,
    WallBack
};

// D-192: terrain level at 2048 or rising 1 in 16 along +x (2048 at x 0), and at x 0 a lip `height` over the land: a
// tread 48 deep with vertical faces from its top to 300 below it (a Xeen hull piece's shape), or a bare wall seen from
// its front or its back. A ground actor (radius 40, height 146, step 128) walks at it from x -200 for 256 ticks.
OpenYAMM::Game::OutdoorMoveState walkAtLip(bool uphill, LipKind kind, int height)
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    for (size_t gridY = 0; gridY < size_t(OutdoorMapData::TerrainHeight); ++gridY)
    {
        for (size_t gridX = 0; gridX < size_t(OutdoorMapData::TerrainWidth); ++gridX)
        {
            mapData.heightMap[terrainSampleIndex(gridX, gridY)] = uint8_t(uphill ? gridX : 64);
        }
    }

    const int top = 2048 + height;
    const int bottom = top - 300;
    OutdoorBModel bModel = {};
    bModel.name = "lip_test";
    if (kind == LipKind::Tread)
    {
        bModel.vertices = {
            {0, -256, top}, {48, -256, top}, {48, 256, top}, {0, 256, top},
            {0, 256, bottom}, {0, -256, bottom}, {0, -256, top}, {0, 256, top},
            {48, -256, bottom}, {48, 256, bottom}, {48, 256, top}, {48, -256, top}
        };
        bModel.faces = {
            makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonFloor),
            makeOutdoorFace({4, 5, 6, 7}, OutdoorPolygonWall),
            makeOutdoorFace({8, 9, 10, 11}, OutdoorPolygonWall)
        };
    }
    else if (kind == LipKind::WallFront)
    {
        bModel.vertices = {{0, 256, bottom}, {0, -256, bottom}, {0, -256, top}, {0, 256, top}};
        bModel.faces = {makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonWall)};
    }
    else
    {
        bModel.vertices = {{0, -256, bottom}, {0, 256, bottom}, {0, 256, top}, {0, -256, top}};
        bModel.faces = {makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonWall)};
    }
    mapData.bmodels.push_back(std::move(bModel));

    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    const float startX = -200.0f;
    OpenYAMM::Game::OutdoorMoveState state = controller.initializeActorStateForBodyPreservingZ(
        startX, 0.0f, 2048.0f + (uphill ? startX / 16.0f : 0.0f) + 1.0f, 40.0f);
    for (int tick = 0; tick < 256; ++tick)
    {
        state = controller.resolveOutdoorActorMove(
            state, {40.0f, 146.0f, 128.0f}, 384.0f, 0.0f, state.verticalVelocity, false, 1.0f / 128.0f);
    }
    return state;
}
}

TEST_CASE("outdoor actor walking uphill crosses a tread a few units over the land as on level ground (D-192)")
{
    for (bool uphill : {false, true})
    {
        for (int height : {3, 16, 32})
        {
            const OpenYAMM::Game::OutdoorMoveState state = walkAtLip(uphill, LipKind::Tread, height);
            INFO("uphill=" << uphill << " tread=" << height << " at " << state.x << "," << state.footZ);
            CHECK(state.x > 200.0f);
            CHECK_FALSE(state.airborne);
        }
    }
}

TEST_CASE("outdoor actor walking uphill is still stopped by a high tread, a wall and the back of a low wall (D-192)")
{
    for (bool uphill : {false, true})
    {
        for (const auto &[kind, height] : {std::pair{LipKind::Tread, 64}, std::pair{LipKind::Tread, 150},
                 std::pair{LipKind::WallFront, 64}, std::pair{LipKind::WallBack, 48}})
        {
            if (kind == LipKind::WallBack && !uphill)
            {
                // On level ground no lift is checked and the sweep ignores a single-sided face from behind.
                continue;
            }

            const OpenYAMM::Game::OutdoorMoveState state = walkAtLip(uphill, kind, height);
            INFO("uphill=" << uphill << " kind=" << int(kind) << " height=" << height << " at " << state.x << ","
                << state.footZ);
            CHECK(state.x < 0.0f);
        }
    }
}

TEST_CASE("outdoor pathfinding builder materializes terrain triangles matching rendered terrain height")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.heightMap[terrainSampleIndex(64, 64)] = 1;
    mapData.heightMap[terrainSampleIndex(65, 64)] = 5;
    mapData.heightMap[terrainSampleIndex(64, 65)] = 9;
    // Non-planar cell: the opposite diagonal must produce different floor heights.
    mapData.heightMap[terrainSampleIndex(65, 65)] = 2;

    OutdoorPathMapBuildOptions options = {};
    options.includeBModels = false;
    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, options);

    REQUIRE_EQ(
        result.terrainTriangleCount,
        static_cast<size_t>(OutdoorMapData::TerrainWidth - 1)
            * static_cast<size_t>(OutdoorMapData::TerrainHeight - 1) * 2);
    REQUIRE_EQ(result.pathFacetCount, result.terrainTriangleCount);

    const float firstTriangleX = outdoorGridCornerWorldX(64) + 128.0f;
    const float firstTriangleY = outdoorGridCornerWorldY(64) - 128.0f;
    const float firstExpectedHeight = sampleOutdoorRenderedTerrainHeight(mapData, firstTriangleX, firstTriangleY);
    CHECK(firstExpectedHeight == doctest::Approx(40.0f));
    const OpenYAMM::Game::PathFloorSample firstFloor =
        result.pathMap.floorAt({firstTriangleX, firstTriangleY, firstExpectedHeight + 256.0f});

    REQUIRE(firstFloor.hasFloor);
    CHECK_FALSE(firstFloor.inVoid);
    CHECK_GT(firstFloor.normalZ, 0.0f);
    CHECK(firstFloor.z == doctest::Approx(firstExpectedHeight));

    const float secondTriangleX = outdoorGridCornerWorldX(64) + 384.0f;
    const float secondTriangleY = outdoorGridCornerWorldY(64) - 384.0f;
    const float secondExpectedHeight = sampleOutdoorRenderedTerrainHeight(mapData, secondTriangleX, secondTriangleY);
    CHECK(secondExpectedHeight == doctest::Approx(56.0f));
    const OpenYAMM::Game::PathFloorSample secondFloor =
        result.pathMap.floorAt({secondTriangleX, secondTriangleY, secondExpectedHeight + 256.0f});

    REQUIRE(secondFloor.hasFloor);
    CHECK_FALSE(secondFloor.inVoid);
    CHECK_GT(secondFloor.normalZ, 0.0f);
    CHECK(secondFloor.z == doctest::Approx(secondExpectedHeight));
}

TEST_CASE("outdoor pathfinding builder can exclude water terrain from land-only maps")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.attributeMap[terrainSampleIndex(64, 64)] = OutdoorTerrainWater;

    OutdoorPathMapBuildOptions fullOptions = {};
    fullOptions.includeBModels = false;
    const OutdoorPathMapBuildResult fullResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, fullOptions);

    const float waterCellX = outdoorGridCornerWorldX(64) + 256.0f;
    const float waterCellY = outdoorGridCornerWorldY(64) - 256.0f;
    CHECK(fullResult.pathMap.floorAt({waterCellX, waterCellY, 256.0f}).hasFloor);

    OutdoorPathMapBuildOptions landOnlyOptions = {};
    landOnlyOptions.includeBModels = false;
    landOnlyOptions.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult landOnlyResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, landOnlyOptions);

    CHECK_EQ(landOnlyResult.skippedWaterTerrainTriangleCount, 2u);
    CHECK_FALSE(landOnlyResult.pathMap.floorAt({waterCellX, waterCellY, 256.0f}).hasFloor);
}

TEST_CASE("outdoor pathfinding builder leaves the void past the world's edge out for every body")
{
    // F75, X6 p14: a route over the Sphinx cove's void led Xeen's sand worms onto the hull's lip, where they stuck.
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.voidCells.assign(mapData.terrainSampleCount(), 0);
    mapData.voidCells[size_t(64) * size_t(mapData.terrainSide) + 64] = 1;
    const float voidCellX = outdoorGridCornerWorldX(64) + 256.0f;
    const float voidCellY = outdoorGridCornerWorldY(64) - 256.0f;
    const float landCellX = outdoorGridCornerWorldX(66) + 256.0f;

    for (const OutdoorPathTerrainMode mode : {OutdoorPathTerrainMode::Full, OutdoorPathTerrainMode::LandOnly})
    {
        OutdoorPathMapBuildOptions options = {};
        options.includeBModels = false;
        options.terrainMode = mode;
        const OutdoorPathMapBuildResult result =
            OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, options);
        CHECK_EQ(result.skippedVoidTerrainTriangleCount, 2u);
        // Its four sides are walls the planner keeps a body's radius from.
        CHECK_EQ(result.voidRimWallCount, 4u);
        CHECK_FALSE(result.pathMap.floorAt({voidCellX, voidCellY, 256.0f}).hasFloor);
        CHECK(result.pathMap.floorAt({landCellX, voidCellY, 256.0f}).hasFloor);
    }
}

TEST_CASE("outdoor pathfinding builder can route land actors around land-mask water")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    std::vector<uint8_t> landMask = makeOutdoorLandMask();
    constexpr size_t BarrierX = 64;

    for (size_t gridY = 62; gridY <= 66; ++gridY)
    {
        landMask[gridY * static_cast<size_t>(OutdoorMapData::TerrainWidth - 1) + BarrierX] = 0;
    }

    OutdoorPathMapBuildOptions fullOptions = {};
    fullOptions.includeBModels = false;
    const OutdoorPathMapBuildResult fullResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, fullOptions, &landMask);

    const float waterCellX = outdoorGridCornerWorldX(static_cast<int>(BarrierX)) + 256.0f;
    const float waterCellY = outdoorGridCornerWorldY(64) - 256.0f;
    CHECK(fullResult.pathMap.floorAt({waterCellX, waterCellY, 256.0f}).hasFloor);

    OutdoorPathMapBuildOptions landOnlyOptions = {};
    landOnlyOptions.includeBModels = false;
    landOnlyOptions.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult landOnlyResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, landOnlyOptions, &landMask);

    CHECK_EQ(landOnlyResult.skippedWaterTerrainTriangleCount, 10u);
    CHECK_FALSE(landOnlyResult.pathMap.floorAt({waterCellX, waterCellY, 256.0f}).hasFloor);

    PathPlanRequest request = makeOutdoorPathRequest();
    request.source = {
        outdoorGridCornerWorldX(static_cast<int>(BarrierX) - 1) + 256.0f,
        waterCellY,
        0.0f
    };
    request.target = {
        outdoorGridCornerWorldX(static_cast<int>(BarrierX) + 1) + 256.0f,
        waterCellY,
        0.0f
    };
    request.mapRevision = landOnlyResult.pathMap.revision();

    CHECK_FALSE(landOnlyResult.pathMap.canReachDirectly(request.source, request.target, request.object));

    PathPlanner planner;
    const PathPlanResult planResult = planner.plan(landOnlyResult.pathMap, request);

    REQUIRE(planResult.status == PathPlanStatus::Success);
    REQUIRE(planResult.waypoints.size() > 1);
    CHECK(planResult.waypoints.back().x == doctest::Approx(request.target.x));
    CHECK(planResult.waypoints.back().y == doctest::Approx(request.target.y));
}

TEST_CASE("outdoor land path can recover actor source from land-mask water")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    std::vector<uint8_t> landMask = makeOutdoorLandMask();
    constexpr size_t WaterX = 64;
    constexpr size_t WaterY = 64;
    landMask[WaterY * static_cast<size_t>(OutdoorMapData::TerrainWidth - 1) + WaterX] = 0;

    OutdoorPathMapBuildOptions landOnlyOptions = {};
    landOnlyOptions.includeBModels = false;
    landOnlyOptions.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult landOnlyResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, landOnlyOptions, &landMask);

    PathPlanRequest request = makeOutdoorPathRequest();
    request.source = {
        outdoorGridCornerWorldX(static_cast<int>(WaterX)) + 256.0f,
        outdoorGridCornerWorldY(static_cast<int>(WaterY)) - 256.0f,
        0.0f
    };
    request.target = {
        outdoorGridCornerWorldX(static_cast<int>(WaterX) - 1) + 256.0f,
        request.source.y,
        0.0f
    };
    request.mapRevision = landOnlyResult.pathMap.revision();
    request.sourceSnapDistance = static_cast<float>(OutdoorMapData::TerrainTileSize);

    PathPlanner planner;
    const PathPlanResult planResult = planner.plan(landOnlyResult.pathMap, request);

    CHECK(planResult.status == PathPlanStatus::Success);
    CHECK(planResult.debug.sourceValid);
    CHECK(planResult.debug.preferredSourceSnapUsed);
    const bool sourceSnappedAway =
        std::fabs(planResult.debug.snappedSource.x - request.source.x) > 0.001f
        || std::fabs(planResult.debug.snappedSource.y - request.source.y) > 0.001f;
    CHECK(sourceSnappedAway);
    REQUIRE_FALSE(planResult.waypoints.empty());
}

TEST_CASE("outdoor actor support query treats non-fluid BModel above water as bridge support")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.attributeMap[terrainSampleIndex(64, 64)] = OutdoorTerrainWater;
    const float bridgeX = outdoorGridCornerWorldX(64) + 256.0f;
    const float bridgeY = outdoorGridCornerWorldY(64) - 256.0f;
    constexpr float BridgeZ = 160.0f;
    mapData.bmodels.push_back(makeOutdoorBridgeBModel(bridgeX, bridgeY, BridgeZ));

    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeActorStateForBodyPreservingZ(bridgeX, bridgeY, BridgeZ + 1.0f, 37.0f);

    REQUIRE_EQ(state.supportKind, OutdoorSupportKind::BModelFace);
    CHECK_FALSE(state.supportIsFluid);
    CHECK(controller.hasNonFluidBModelFloorUnder(bridgeX, bridgeY, state.footZ, 8.0f, 32.0f));
    CHECK_FALSE(controller.hasNonFluidBModelFloorUnder(bridgeX + 512.0f, bridgeY, state.footZ, 8.0f, 32.0f));
}

TEST_CASE("outdoor map bounds clamp flying party movement and report the blocked edge")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    const MapBounds bounds = {
        .enabled = true,
        .minX = -23143,
        .maxX = 23143,
        .minY = -23143,
        .maxY = 23143,
    };
    const OutdoorMovementController controller(
        mapData,
        bounds,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);
    constexpr float PartyRadius = 37.0f;
    const float expectedMaxPartyX = static_cast<float>(bounds.maxX) - PartyRadius;
    OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeState(expectedMaxPartyX - 1.0f, 0.0f, 0.0f);
    state.footZ = 1000.0f;
    state.airborne = true;
    state.fallStartZ = state.footZ;

    const OpenYAMM::Game::OutdoorMoveState resolved = controller.resolveMove(
        state,
        1024.0f,
        0.0f,
        0.0f,
        false,
        false,
        false,
        true,
        false,
        480.0f,
        1536.0f,
        4000.0f,
        0.1f);

    CHECK_EQ(resolved.x, doctest::Approx(expectedMaxPartyX));
    CHECK_EQ(resolved.y, doctest::Approx(0.0f));
    CHECK_EQ(resolved.footZ, doctest::Approx(1000.0f));
    const std::optional<MapBoundaryEdge> blockedEdge =
        controller.detectBoundaryBlock(state, resolved, 1024.0f, 0.0f);
    REQUIRE(blockedEdge.has_value());
    CHECK(*blockedEdge == MapBoundaryEdge::East);
}

TEST_CASE("outdoor actor placement initialization grounds a static source position immediately")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    const float actorX = outdoorGridCornerWorldX(64) + 256.0f;
    const float actorY = outdoorGridCornerWorldY(64) - 256.0f;
    constexpr float SourceFootZ = 129.0f;
    constexpr float ActorRadius = 37.0f;

    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorMoveState preserved =
        controller.initializeActorStateForBodyPreservingZ(actorX, actorY, SourceFootZ, ActorRadius);
    const OpenYAMM::Game::OutdoorMoveState grounded =
        controller.initializeActorStateForBody(actorX, actorY, SourceFootZ, ActorRadius);

    CHECK(preserved.airborne);
    CHECK(preserved.footZ == doctest::Approx(SourceFootZ));
    CHECK_FALSE(grounded.airborne);
    CHECK_EQ(grounded.supportKind, OutdoorSupportKind::Terrain);
    CHECK(grounded.footZ == doctest::Approx(1.0f));
}

TEST_CASE("outdoor actor movement keeps BModel support across ramp to flat bridge seam")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.attributeMap[terrainSampleIndex(64, 64)] = OutdoorTerrainWater;
    const float seamX = outdoorGridCornerWorldX(64) + 256.0f;
    const float bridgeY = outdoorGridCornerWorldY(64) - 256.0f;
    mapData.bmodels.push_back(makeOutdoorBridgeRampToFlatBModel(seamX, bridgeY));

    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    constexpr float ActorRadius = 37.0f;
    const float startX = seamX - 8.0f;
    const float startFootZ = bridgeRampHeightAt(seamX, startX) + 1.0f;
    const OpenYAMM::Game::OutdoorMoveState start =
        controller.initializeActorStateForBodyPreservingZ(startX, bridgeY, startFootZ, ActorRadius);

    REQUIRE_EQ(start.supportKind, OutdoorSupportKind::BModelFace);
    CHECK_EQ(start.supportFaceIndex, 0u);

    const OpenYAMM::Game::OutdoorMoveState resolved =
        controller.resolveOutdoorActorMove(
            start,
            OpenYAMM::Game::OutdoorBodyDimensions{ActorRadius, 128.0f},
            160.0f,
            0.0f,
            0.0f,
            false,
            0.1f);

    CHECK(resolved.x > seamX);
    CHECK_EQ(resolved.supportKind, OutdoorSupportKind::BModelFace);
    CHECK_EQ(resolved.supportFaceIndex, 1u);
    CHECK_FALSE(resolved.supportIsFluid);
    CHECK_FALSE(resolved.supportOnWater);
    CHECK(resolved.footZ == doctest::Approx(161.0f));
}

TEST_CASE("outdoor pathfinding builder converts BModel floors and walls into path facets")
{
    OutdoorMapData mapData = {};
    mapData.bmodels.push_back(makePathTestBModel());

    OutdoorPathMapBuildOptions options = {};
    options.includeTerrain = false;
    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, options);

    REQUIRE_EQ(result.sourceBModelFaceCount, 2u);
    REQUIRE_EQ(result.bModelPathFacetCount, 2u);
    REQUIRE_EQ(result.pathFacetCount, 2u);
    REQUIRE_EQ(result.pathMap.facets().size(), 2u);

    CHECK_EQ(result.pathMap.facets()[0].kind, PathFacetKind::Floor);
    CHECK(result.pathMap.facets()[0].walkableFloor);
    CHECK_EQ(result.pathMap.facets()[0].sourceId, OutdoorPathfindingBuilder::bModelSourceId(0, 0));
    CHECK_EQ(result.pathMap.facets()[1].kind, PathFacetKind::Wall);
    CHECK_FALSE(result.pathMap.facets()[1].walkableFloor);
    CHECK_EQ(result.pathMap.facets()[1].sourceId, OutdoorPathfindingBuilder::bModelSourceId(0, 1));
    CHECK(result.pathMap.floorAt({-50.0f, 0.0f, 64.0f}).hasFloor);
    CHECK_FALSE(
        result.pathMap.canReachDirectly(
            {-50.0f, 0.0f, 0.0f},
            {50.0f, 0.0f, 0.0f},
            makeOutdoorPathObject()));
}

TEST_CASE("outdoor pathfinding builder applies map delta face attributes to BModel blockers")
{
    OutdoorMapData mapData = {};
    mapData.bmodels.push_back(makePathTestBModel());

    MapDeltaData deltaData = {};
    deltaData.faceAttributes = {
        mapData.bmodels[0].faces[0].attributes,
        faceAttributeBit(FaceAttribute::Untouchable)
    };

    OutdoorPathMapBuildOptions options = {};
    options.includeTerrain = false;
    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, &deltaData, nullptr, options);

    REQUIRE_EQ(result.pathMap.facets().size(), 2u);
    CHECK(result.pathMap.facets()[1].attributes.untouchable);
    CHECK_FALSE(result.pathMap.facets()[1].blocking);
    CHECK(
        result.pathMap.canReachDirectly(
            {-50.0f, 0.0f, 0.0f},
            {50.0f, 0.0f, 0.0f},
            makeOutdoorPathObject()));
}

TEST_CASE("outdoor pathfinding builder feeds the generic planner around a BModel blocker")
{
    OutdoorMapData mapData = {};
    mapData.bmodels.push_back(makeOutdoorPlannerBModel());

    OutdoorPathMapBuildOptions options = {};
    options.includeTerrain = false;
    const OutdoorPathMapBuildResult buildResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, nullptr, options);

    PathPlanRequest request = makeOutdoorPathRequest();
    request.source = {0.0f, 0.0f, 0.0f};
    request.target = {144.0f, 0.0f, 0.0f};
    request.mapRevision = buildResult.pathMap.revision();

    CHECK_FALSE(buildResult.pathMap.canReachDirectly(request.source, request.target, request.object));

    PathPlanner planner;
    const PathPlanResult planResult = planner.plan(buildResult.pathMap, request);

    REQUIRE(planResult.status == PathPlanStatus::Success);
    REQUIRE(planResult.waypoints.size() > 1);
    CHECK(planResult.analyzedNodeCount > 0u);
    CHECK(planResult.waypoints.back().x == doctest::Approx(request.target.x));
    CHECK(planResult.waypoints.back().y == doctest::Approx(request.target.y));
}

TEST_CASE("new sorpigal bridge path exposes terrain to bridge route")
{
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());

    OpenYAMM::Game::GameDataLoader gameDataLoader = regressionMapLoader().gameDataLoader;
    REQUIRE(gameDataLoader.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "oute3.odm"));
    const std::optional<OpenYAMM::Game::MapAssetInfo> &selectedMap = gameDataLoader.getSelectedMap();
    REQUIRE(selectedMap.has_value());
    REQUIRE(selectedMap->outdoorMapData.has_value());

    OutdoorPathMapBuildOptions options = {};
    options.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult buildResult =
        OutdoorPathfindingBuilder::buildPathMap(
            *selectedMap->outdoorMapData,
            selectedMap->outdoorMapDeltaData ? &*selectedMap->outdoorMapDeltaData : nullptr,
            nullptr,
            options,
            selectedMap->outdoorLandMask ? &*selectedMap->outdoorLandMask : nullptr);

    PathObject object = {};
    object.radius = 40.0f;
    object.stepLength = 64.0f;
    object.stepHeight = 128.0f;
    object.dropHeight = 128.0f;

    PathPlanRequest request = {};
    request.source = {-17420.1f, -7168.5f, 1.0f};
    request.target = {-16367.8f, -4737.73f, 353.0f};
    request.object = object;
    request.nodeLimit = 8000;
    request.mapRevision = buildResult.pathMap.revision();
    request.sourceSnapDistance = 512.0f;
    request.allowPartialPath = true;

    PathPlanner planner;
    const PathPlanResult planResult = planner.plan(buildResult.pathMap, request);

    bool routeUsesBModelRamp = false;
    bool routeReachesBridgeDeck = false;

    for (const PathPoint &waypoint : planResult.waypoints)
    {
        const PathFloorSample floor =
            buildResult.pathMap.floorAt({waypoint.x, waypoint.y, waypoint.z + 128.0f});

        if (!floor.hasFloor)
        {
            continue;
        }

        const int32_t sourceId = buildResult.pathMap.facets()[floor.facetIndex].sourceId;
        routeUsesBModelRamp = routeUsesBModelRamp || (sourceId >= 0 && floor.z > 0.0f && floor.z < 256.0f);
        routeReachesBridgeDeck =
            routeReachesBridgeDeck || (sourceId >= 0 && std::fabs(floor.z - 256.0f) < 0.01f);
    }

    REQUIRE(planResult.status == PathPlanStatus::Success);
    CHECK(routeUsesBModelRamp);
    CHECK(routeReachesBridgeDeck);
}

TEST_CASE("new sorpigal bridge lip path keeps ramp waypoints when direct handoff is disabled")
{
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());

    OpenYAMM::Game::GameDataLoader gameDataLoader = regressionMapLoader().gameDataLoader;
    REQUIRE(gameDataLoader.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "oute3.odm"));
    const std::optional<OpenYAMM::Game::MapAssetInfo> &selectedMap = gameDataLoader.getSelectedMap();
    REQUIRE(selectedMap.has_value());
    REQUIRE(selectedMap->outdoorMapData.has_value());

    OutdoorPathMapBuildOptions options = {};
    options.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult buildResult =
        OutdoorPathfindingBuilder::buildPathMap(
            *selectedMap->outdoorMapData,
            selectedMap->outdoorMapDeltaData ? &*selectedMap->outdoorMapDeltaData : nullptr,
            nullptr,
            options,
            selectedMap->outdoorLandMask ? &*selectedMap->outdoorLandMask : nullptr);

    PathObject object = {};
    object.radius = 40.0f;
    object.stepLength = 64.0f;
    object.stepHeight = 128.0f;
    object.dropHeight = 128.0f;

    PathPlanRequest request = {};
    request.source = {-15118.1f, -4840.0f, 1.0f};
    request.target = {-15715.6f, -4717.21f, 353.0f};
    request.object = object;
    request.nodeLimit = 8000;
    request.mapRevision = buildResult.pathMap.revision();
    request.sourceSnapDistance = 512.0f;
    request.allowPartialPath = true;
    request.allowDirect = false;

    PathPlanner planner;
    const PathPlanResult planResult = planner.plan(buildResult.pathMap, request);

    bool routeUsesBModelRamp = false;
    bool routeReachesBridgeDeck = false;

    for (const PathPoint &waypoint : planResult.waypoints)
    {
        const PathFloorSample floor =
            buildResult.pathMap.floorAt({waypoint.x, waypoint.y, waypoint.z + 128.0f});

        if (!floor.hasFloor)
        {
            continue;
        }

        const int32_t sourceId = buildResult.pathMap.facets()[floor.facetIndex].sourceId;
        routeUsesBModelRamp = routeUsesBModelRamp || (sourceId >= 0 && floor.z > 0.0f && floor.z < 256.0f);
        routeReachesBridgeDeck =
            routeReachesBridgeDeck || (sourceId >= 0 && std::fabs(floor.z - 256.0f) < 0.01f);
    }

    REQUIRE(planResult.status == PathPlanStatus::Success);
    REQUIRE(planResult.waypoints.size() > 1u);
    CHECK(routeUsesBModelRamp);
    CHECK(routeReachesBridgeDeck);
}

TEST_CASE("new sorpigal bridge path terrain waypoint can step onto bridge ramp")
{
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());

    OpenYAMM::Game::GameDataLoader gameDataLoader = regressionMapLoader().gameDataLoader;
    REQUIRE(gameDataLoader.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "oute3.odm"));
    const std::optional<OpenYAMM::Game::MapAssetInfo> &selectedMap = gameDataLoader.getSelectedMap();
    REQUIRE(selectedMap.has_value());
    REQUIRE(selectedMap->outdoorMapData.has_value());

    const OutdoorMovementController controller(
        *selectedMap->outdoorMapData,
        std::nullopt,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    constexpr float ActorRadius = 40.0f;
    OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeActorStateForBodyPreservingZ(-15108.0f, -4795.15f, 1.0f, ActorRadius);
    REQUIRE_EQ(state.supportKind, OutdoorSupportKind::Terrain);

    const float targetX = -15172.0f;
    const float targetY = -4731.15f;

    for (int step = 0; step < 80 && state.supportKind != OutdoorSupportKind::BModelFace; ++step)
    {
        const float deltaX = targetX - state.x;
        const float deltaY = targetY - state.y;
        const float distance = std::sqrt(deltaX * deltaX + deltaY * deltaY);
        REQUIRE(distance > 0.001f);
        const float velocityX = deltaX / distance * 420.0f;
        const float velocityY = deltaY / distance * 420.0f;

        state =
            controller.resolveOutdoorActorMove(
                state,
                OpenYAMM::Game::OutdoorBodyDimensions{ActorRadius, 128.0f},
                velocityX,
                velocityY,
                0.0f,
                false,
                1.0f / 128.0f);
    }

    CHECK_EQ(state.supportKind, OutdoorSupportKind::BModelFace);
    CHECK(state.footZ > 1.0f);
}

TEST_CASE("new sorpigal tavern balcony path leaves railing contact through the stairs")
{
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());

    OpenYAMM::Game::GameDataLoader gameDataLoader = regressionMapLoader().gameDataLoader;
    REQUIRE(gameDataLoader.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "oute3.odm"));
    const std::optional<OpenYAMM::Game::MapAssetInfo> &selectedMap = gameDataLoader.getSelectedMap();
    REQUIRE(selectedMap.has_value());
    REQUIRE(selectedMap->outdoorMapData.has_value());

    OutdoorPathMapBuildOptions options = {};
    options.terrainMode = OutdoorPathTerrainMode::LandOnly;
    const OutdoorPathMapBuildResult buildResult = OutdoorPathfindingBuilder::buildPathMap(
        *selectedMap->outdoorMapData,
        selectedMap->outdoorMapDeltaData ? &*selectedMap->outdoorMapDeltaData : nullptr,
        nullptr,
        options,
        selectedMap->outdoorLandMask ? &*selectedMap->outdoorLandMask : nullptr);

    PathPlanRequest request = {};
    request.target = {-11954.8f, -3201.93f, 424.639f};
    request.object.radius = 40.0f;
    request.object.stepLength = 64.0f;
    request.object.stepHeight = 128.0f;
    request.object.dropHeight = 128.0f;
    request.mapRevision = buildResult.pathMap.revision();
    request.preferredSourceFacetSourceId = OutdoorPathfindingBuilder::bModelSourceId(83, 17);
    request.sourceSnapDistance = 512.0f;
    request.allowPartialPath = true;
    request.allowDirect = false;

    const OutdoorMovementController controller(*selectedMap->outdoorMapData,
        selectedMap->outdoorLandMask, std::nullopt, std::nullopt, std::nullopt);

    // GOBLIN_PF_TEST: the corner goblin, the goblin along the railing, and the unobstructed king.
    for (const PathPoint &source : std::vector<PathPoint>{
        {-13224.0f, -1312.0f, 833.0f},
        {-13481.9f, -1312.0f, 833.0f},
        {-13588.9f, -1178.06f, 833.0f}})
    {
        request.source = source;
        INFO("source=" << source.x << "," << source.y << "," << source.z);
        const OpenYAMM::Game::PathWalkSegmentDebug departure = buildResult.pathMap.debugTraceWalkSegment(
            {source.x, source.y, 832.0f}, {source.x - 64.0f, source.y + 64.0f, 832.0f}, request.object);
        CHECK(departure.success);

        PathPlanner planner;
        const PathPlanResult plan = planner.plan(buildResult.pathMap, request);
        REQUIRE(plan.status == PathPlanStatus::Success);
        REQUIRE_FALSE(plan.waypoints.empty());
        bool usedStairs = false;
        for (const PathPoint &waypoint : plan.waypoints)
        {
            const PathFloorSample floor = buildResult.pathMap.floorAt({waypoint.x, waypoint.y, waypoint.z + 1.0f});
            REQUIRE(floor.hasFloor);
            const int32_t sourceId = buildResult.pathMap.facets()[floor.facetIndex].sourceId;
            usedStairs = usedStairs || (sourceId >= OutdoorPathfindingBuilder::bModelSourceId(82, 0)
                && sourceId < OutdoorPathfindingBuilder::bModelSourceId(83, 0));
        }
        CHECK(usedStairs);
        CHECK(plan.waypoints.back().x == doctest::Approx(request.target.x));
        CHECK(plan.waypoints.back().y == doctest::Approx(request.target.y));

        OpenYAMM::Game::OutdoorMoveState state = controller.initializeActorStateForBodyPreservingZ(
            source.x, source.y, source.z, request.object.radius);
        OpenYAMM::Game::ActorPathRuntime runtime;
        OpenYAMM::Game::ActorPathResolveRequest follow = {};
        follow.target = request.target;
        follow.object = request.object;
        follow.mapRevision = request.mapRevision;
        follow.waypointReachDistance = 48.0f;
        follow.allowDirect = false;
        bool descendedStairs = false;
        bool arrived = false;

        for (int step = 0; step < 30 * 128; ++step)
        {
            const float targetX = state.x - request.target.x;
            const float targetY = state.y - request.target.y;
            if (targetX * targetX + targetY * targetY <= 128.0f * 128.0f)
            {
                arrived = true;
                break;
            }

            follow.source = {state.x, state.y, state.footZ};
            follow.nowSeconds = step / 128.0;
            const OpenYAMM::Game::ActorPathResolveResult waypoint =
                runtime.resolveWaypoint(buildResult.pathMap, follow);
            REQUIRE(waypoint.pathActive);
            const float deltaX = waypoint.waypoint.x - state.x;
            const float deltaY = waypoint.waypoint.y - state.y;
            const float distance = std::sqrt(deltaX * deltaX + deltaY * deltaY);
            REQUIRE(distance > 0.0f);
            state = controller.resolveOutdoorActorMove(state,
                OpenYAMM::Game::OutdoorBodyDimensions{40.0f, 128.0f},
                deltaX / distance * 300.0f, deltaY / distance * 300.0f,
                state.verticalVelocity, false, 1.0f / 128.0f);
            descendedStairs = descendedStairs || (state.supportKind == OutdoorSupportKind::BModelFace
                && state.supportBModelIndex == 82 && state.footZ < 832.0f);
        }

        CHECK(descendedStairs);
        CHECK(arrived);
        CHECK(state.supportKind == OutdoorSupportKind::Terrain);
    }
}

TEST_CASE("ravenshore house stairs move party onto bmodel support")
{
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());

    OpenYAMM::Game::GameDataLoader gameDataLoader = regressionMapLoader().gameDataLoader;
    REQUIRE(gameDataLoader.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "out02.odm"));
    const std::optional<OpenYAMM::Game::MapAssetInfo> &selectedMap = gameDataLoader.getSelectedMap();
    REQUIRE(selectedMap.has_value());
    REQUIRE(selectedMap->outdoorMapData.has_value());

    const OutdoorMovementController controller(
        *selectedMap->outdoorMapData,
        selectedMap->outdoorLandMask,
        std::nullopt,
        std::nullopt,
        std::nullopt);

    OpenYAMM::Game::OutdoorMoveState state =
        controller.initializeState(12323.1f, -7892.64f, 1.0f);
    REQUIRE_EQ(state.supportKind, OutdoorSupportKind::Terrain);

    for (int step = 0; step < 256 && state.y < -7297.5f; ++step)
    {
        state =
            controller.resolveMove(
                state,
                3.68373f,
                383.982f,
                0.0f,
                false,
                false,
                false,
                false,
                false,
                512.0f,
                0.0f,
                4000.0f,
                1.0f / 128.0f);
    }

    INFO("final position=" << state.x << "," << state.y << "," << state.footZ
        << " support=" << static_cast<int>(state.supportKind)
        << " bmodel=" << state.supportBModelIndex
        << " face=" << state.supportFaceIndex);
    CHECK_EQ(state.supportKind, OutdoorSupportKind::BModelFace);
    CHECK(state.footZ > 1.0f);
}

TEST_CASE("BModel-world cooked navigation uses 64-bit face identity beyond the classic stride")
{
    constexpr size_t FaceIndex = 5000;
    OutdoorMapData mapData = {};
    mapData.sceneProfile = OutdoorSceneProfile::BModelWorld;
    mapData.noTerrain = true;
    mapData.bmodels.resize(1);
    mapData.bmodels[0].faces.resize(FaceIndex + 1);

    OutdoorNavigationData navigation = {};
    navigation.formatVersion = 1;
    OutdoorNavigationFacetReference reference = {};
    reference.sourceKey = OutdoorPathfindingBuilder::bModelSourceKey(0, FaceIndex);
    reference.bModelIndex = 0;
    reference.faceIndex = FaceIndex;
    reference.kind = OutdoorNavigationFacetKind::Floor;
    reference.walkable = true;
    navigation.facets.push_back(reference);
    mapData.navigationData = navigation;

    OpenYAMM::Game::OutdoorFaceGeometryData geometry = {};
    geometry.bModelIndex = 0;
    geometry.faceIndex = FaceIndex;
    geometry.polygonType = OutdoorPolygonFloor;
    geometry.isWalkable = true;
    geometry.hasPlane = true;
    geometry.normal = {0.0f, 0.0f, 1.0f};
    geometry.vertices = {
        {-64.0f, -64.0f, 0.0f},
        {64.0f, -64.0f, 0.0f},
        {64.0f, 64.0f, 0.0f},
        {-64.0f, 64.0f, 0.0f}
    };
    const std::vector<OpenYAMM::Game::OutdoorFaceGeometryData> geometries = {geometry};

    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, &geometries);

    REQUIRE_EQ(result.pathMap.facets().size(), 1);
    CHECK_EQ(OutdoorPathfindingBuilder::bModelSourceId(0, FaceIndex), -1);
    CHECK_EQ(result.pathMap.facets()[0].sourceId, 0);
    CHECK(result.pathMap.facets()[0].walkableFloor);

    bool snapValid = false;
    const PathPoint snapped = result.pathMap.snapToWalkableSourceFacet(
        result.pathMap.facets()[0].sourceId,
        {0.0f, 0.0f, 20.0f},
        64.0f,
        snapValid);
    CHECK(snapValid);
    CHECK_EQ(snapped.z, doctest::Approx(0.0f));
}

TEST_CASE("BModel-world cooked navigation preserves stacked walkable floors")
{
    OutdoorMapData mapData = {};
    mapData.sceneProfile = OutdoorSceneProfile::BModelWorld;
    mapData.noTerrain = true;
    mapData.bmodels.resize(1);
    mapData.bmodels[0].faces.resize(2);

    OutdoorNavigationData navigation = {};
    navigation.formatVersion = 1;

    for (uint32_t faceIndex = 0; faceIndex < 2; ++faceIndex)
    {
        OutdoorNavigationFacetReference reference = {};
        reference.sourceKey = OutdoorPathfindingBuilder::bModelSourceKey(0, faceIndex);
        reference.faceIndex = faceIndex;
        reference.kind = OutdoorNavigationFacetKind::Floor;
        reference.walkable = true;
        navigation.facets.push_back(reference);
    }

    mapData.navigationData = navigation;
    std::vector<OpenYAMM::Game::OutdoorFaceGeometryData> geometries;

    for (size_t faceIndex = 0; faceIndex < 2; ++faceIndex)
    {
        const float z = static_cast<float>(faceIndex) * 256.0f;
        OpenYAMM::Game::OutdoorFaceGeometryData geometry = {};
        geometry.faceIndex = faceIndex;
        geometry.isWalkable = true;
        geometry.hasPlane = true;
        geometry.normal = {0.0f, 0.0f, 1.0f};
        geometry.vertices = {
            {-64.0f, -64.0f, z},
            {64.0f, -64.0f, z},
            {64.0f, 64.0f, z},
            {-64.0f, 64.0f, z}
        };
        geometries.push_back(geometry);
    }

    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, &geometries);

    REQUIRE_EQ(result.pathMap.facets().size(), 2);
    const PathFloorSample lowerFloor = result.pathMap.floorAt({0.0f, 0.0f, 100.0f});
    const PathFloorSample upperFloor = result.pathMap.floorAt({0.0f, 0.0f, 300.0f});
    REQUIRE(lowerFloor.hasFloor);
    REQUIRE(upperFloor.hasFloor);
    CHECK_EQ(lowerFloor.z, doctest::Approx(0.0f));
    CHECK_EQ(upperFloor.z, doctest::Approx(256.0f));
}

TEST_CASE("BModel-world cooked dynamic barriers follow mechanism geometry")
{
    OutdoorMapData mapData = {};
    mapData.sceneProfile = OutdoorSceneProfile::BModelWorld;
    mapData.bmodels.resize(1);
    mapData.bmodels[0].faces.resize(1);
    OutdoorNavigationData navigation = {};
    OutdoorNavigationFacetReference reference = {};
    reference.sourceKey = OutdoorPathfindingBuilder::bModelSourceKey(0, 0);
    reference.kind = OutdoorNavigationFacetKind::Barrier;
    reference.blocking = true;
    reference.dynamic = true;
    reference.mechanismId = 900001;
    navigation.facets.push_back(reference);
    mapData.navigationData = navigation;

    OpenYAMM::Game::OutdoorFaceGeometryData geometry = {};
    geometry.hasPlane = true;
    geometry.normal = {1.0f, 0.0f, 0.0f};
    geometry.vertices = {
        {0.0f, -100.0f, 0.0f},
        {0.0f, 100.0f, 0.0f},
        {0.0f, 100.0f, 160.0f},
        {0.0f, -100.0f, 160.0f}
    };
    std::vector<OpenYAMM::Game::OutdoorFaceGeometryData> geometries = {geometry};
    const PathObject object = {true, 20.0f, 24.0f, 40.0f};

    const OutdoorPathMapBuildResult closedResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, &geometries);
    REQUIRE_EQ(closedResult.dynamicNavigationFacetCount, 1);
    CHECK_FALSE(closedResult.pathMap.canReachDirectly(
        {-80.0f, 0.0f, 40.0f},
        {80.0f, 0.0f, 40.0f},
        object));

    for (bx::Vec3 &vertex : geometries[0].vertices)
    {
        vertex.x += 300.0f;
    }

    const OutdoorPathMapBuildResult openResult =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, &geometries);
    CHECK(openResult.pathMap.canReachDirectly(
        {-80.0f, 0.0f, 40.0f},
        {80.0f, 0.0f, 40.0f},
        object));
}

TEST_CASE("BModel-world cooked navigation merges marked coplanar triangle pairs")
{
    OutdoorMapData mapData = {};
    mapData.sceneProfile = OutdoorSceneProfile::BModelWorld;
    mapData.bmodels.resize(1);
    mapData.bmodels[0].faces.resize(2);
    OutdoorNavigationData navigation = {};

    for (uint32_t faceIndex = 0; faceIndex < 2; ++faceIndex)
    {
        OutdoorNavigationFacetReference reference = {};
        reference.sourceKey = OutdoorPathfindingBuilder::bModelSourceKey(0, faceIndex);
        reference.faceIndex = faceIndex;
        reference.kind = OutdoorNavigationFacetKind::Floor;
        reference.walkable = true;
        reference.pathSourceId = 0;
        reference.mergeLeaderOffset = faceIndex;
        navigation.facets.push_back(reference);
    }

    mapData.navigationData = navigation;
    OpenYAMM::Game::OutdoorFaceGeometryData first = {};
    first.hasPlane = true;
    first.isWalkable = true;
    first.normal = {0.0f, 0.0f, 1.0f};
    first.vertices = {{0.0f, 0.0f, 0.0f}, {100.0f, 0.0f, 0.0f}, {100.0f, 100.0f, 0.0f}};
    OpenYAMM::Game::OutdoorFaceGeometryData second = first;
    second.faceIndex = 1;
    second.vertices = {{0.0f, 0.0f, 0.0f}, {100.0f, 100.0f, 0.0f}, {0.0f, 100.0f, 0.0f}};
    const std::vector<OpenYAMM::Game::OutdoorFaceGeometryData> geometries = {first, second};

    const OutdoorPathMapBuildResult result =
        OutdoorPathfindingBuilder::buildPathMap(mapData, nullptr, &geometries);

    CHECK_EQ(result.cookedNavigationFacetCount, 2);
    CHECK_EQ(result.pathFacetCount, 1);
    REQUIRE_EQ(result.pathMap.facets().size(), 1);
    CHECK_EQ(result.pathMap.facets()[0].vertices.size(), 4);
    CHECK(result.pathMap.floorAt({50.0f, 50.0f, 32.0f}).hasFloor);
}

namespace
{
// D-208 outdoors: a walker pressed into the corner between a BModel wall (x 0) and a wall fixture's round collider
// (radius 30, axis 12 off the wall at y 77, 128..168 up) that its 60-radius, 202-high body touches. How far it gets in
// one second of actor steps whose way leads `degreesIntoWall` off the wall's line toward the fixture, steered afresh
// each step as the actor AI does; with or without the fixture.
float outdoorCornerEscapeDistance(float degreesIntoWall, bool withFixture)
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    OutdoorBModel wall = {};
    wall.name = "corner_wall";
    wall.vertices = {{0, -512, 0}, {0, 512, 0}, {0, 512, 256}, {0, -512, 256}};
    wall.faces = {makeOutdoorFace({0, 1, 2, 3}, OutdoorPolygonWall)};
    mapData.bmodels.push_back(wall);
    OpenYAMM::Game::OutdoorDecorationCollisionSet decorations = {};

    if (withFixture)
    {
        OpenYAMM::Game::OutdoorDecorationCollision sconce = {};
        sconce.radius = 30;
        sconce.height = 40;
        sconce.worldX = 12;
        sconce.worldY = 77;
        sconce.worldZ = 128;
        sconce.name = "scon100";
        decorations.colliders.push_back(sconce);
    }

    const OutdoorMovementController controller(mapData, std::nullopt, decorations, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorBodyDimensions body = {60.0f, 202.0f};
    const OpenYAMM::Game::OutdoorMoveState start =
        controller.initializeActorStateForBodyPreservingZ(60.5f, 0.0f, 1.0f, body.radius);
    OpenYAMM::Game::OutdoorMoveState state = start;
    const float angle = degreesIntoWall * 3.14159265f / 180.0f;

    for (int step = 0; step < 128; ++step)
    {
        state = controller.resolveOutdoorActorMove(state, body, -std::sin(angle) * 300.0f, std::cos(angle) * 300.0f,
            state.verticalVelocity, false, 1.0f / 128.0f);
        REQUIRE_GE(state.x, 59.0f);
    }

    return std::hypot(state.x - start.x, state.y - start.y);
}
}

// D-208 found the indoor sweep holding actors in the corner of a wall and a wall fixture. Since D-209 an outdoor
// decoration stops a body that touches it as indoors, so the corner exists outdoors too; the actor goes round the
// fixture's far side (slideIntoFixtureCorner, the outdoor roundColliderDetour) and gets as far as the wall alone lets
// it. A body steered almost straight into the wall stops there either way.
TEST_CASE("an outdoor actor walking into the corner of a wall and a wall fixture gets as far as without the fixture")
{
    for (float degreesIntoWall : {35.0f, 45.0f, 60.0f, 75.0f, 85.0f})
    {
        CAPTURE(degreesIntoWall);
        const float withoutFixture = outdoorCornerEscapeDistance(degreesIntoWall, false);
        CHECK_GE(outdoorCornerEscapeDistance(degreesIntoWall, true), std::min(32.0f, withoutFixture) - 1.0f);
    }
}


namespace
{
// D-209: a lone round decoration (a tree trunk, radius 96, 400 high) at the origin on flat land.
OpenYAMM::Game::OutdoorDecorationCollision makeTrunk(int x, int y, int16_t radius = 96)
{
    OpenYAMM::Game::OutdoorDecorationCollision trunk = {};
    trunk.radius = radius;
    trunk.height = 400;
    trunk.worldX = x;
    trunk.worldY = y;
    trunk.worldZ = 0;
    trunk.name = "6tree01";
    return trunk;
}

float axisDistance(const OpenYAMM::Game::OutdoorMoveState &state, float x, float y)
{
    return std::hypot(state.x - x, state.y - y);
}
}

// MM6-MM8 stop a body at a decoration (MM8 0x46e645 clamps the move at 0). The actor's sweep ends exactly at the
// contact, so its next sweep starts a rounding hair inside; the outdoor sweep used to skip a collider it started
// inside, and the walker went straight through the trunk (the Bandit on oute3, D-209).
TEST_CASE("an outdoor actor walking at a decoration stops at it and goes round it")
{
    // Where the decider's probe stood: oute3's 6tree01, the Bandit walking south at it from 600 north.
    constexpr float TrunkX = -10480.0f;
    constexpr float TrunkY = -11168.0f;
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    OpenYAMM::Game::OutdoorDecorationCollisionSet decorations = {};
    decorations.colliders.push_back(makeTrunk(static_cast<int>(TrunkX), static_cast<int>(TrunkY)));
    const OutdoorMovementController controller(mapData, std::nullopt, decorations, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorBodyDimensions body = {52.0f, 162.0f};

    for (float offAxis : {0.5f, 40.0f})
    {
        CAPTURE(offAxis);
        OpenYAMM::Game::OutdoorMoveState state =
            controller.initializeActorStateForBodyPreservingZ(TrunkX + offAxis, TrunkY + 600.0f, 1.0f, body.radius);
        float closest = 1.0e9f;

        for (int step = 0; step < 60; ++step)
        {
            state = controller.resolveOutdoorActorMove(state, body, 0.0f, -300.0f, state.verticalVelocity, false, 0.1f);
            closest = std::min(closest, axisDistance(state, TrunkX, TrunkY));
        }

        CHECK_GE(closest, 96.0f + 52.0f - 1.0f);

        if (offAxis > 1.0f)
        {
            CHECK_LT(state.y, TrunkY - 300.0f);
        }
    }
}

// Inside a decoration (a rounding hair or a spawn inside it): a step toward its axis does not go deeper, a step away
// or along is free, and nothing pushes the body out. For the actor sweep and the party's.
TEST_CASE("a body inside a decoration may leave it but not go deeper")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    OpenYAMM::Game::OutdoorDecorationCollisionSet decorations = {};
    decorations.colliders.push_back(makeTrunk(0, 0));
    const OutdoorMovementController controller(mapData, std::nullopt, decorations, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorBodyDimensions body = {52.0f, 162.0f};
    const float speed = 200.0f;
    const float deltaSeconds = 0.1f;
    // Toward the axis, away from it, along it (the body starts at (100, 0)).
    const std::vector<std::pair<float, float>> directions = {{-1.0f, 0.0f}, {1.0f, 0.0f}, {0.0f, 1.0f}};

    for (bool party : {false, true})
    {
        CAPTURE(party);

        for (size_t index = 0; index < directions.size(); ++index)
        {
            CAPTURE(index);
            const float velocityX = directions[index].first * speed;
            const float velocityY = directions[index].second * speed;
            OpenYAMM::Game::OutdoorMoveState state = {};

            if (party)
            {
                state = controller.initializeState(100.0f, 0.0f, 0.0f);
                state = controller.resolveMove(state, velocityX, velocityY, 0.0f, false, false, false, false, false,
                    512.0f, 0.0f, 4000.0f, deltaSeconds);
            }
            else
            {
                state = controller.initializeActorStateForBodyPreservingZ(100.0f, 0.0f, 1.0f, body.radius);
                state = controller.resolveOutdoorActorMove(state, body, velocityX, velocityY, state.verticalVelocity,
                    false, deltaSeconds);
            }

            const float moved = std::hypot(state.x - 100.0f, state.y);

            if (index == 0)
            {
                CHECK_GE(axisDistance(state, 0.0f, 0.0f), 100.0f - 0.5f);
            }
            else if (index == 1)
            {
                CHECK_GT(axisDistance(state, 0.0f, 0.0f), 100.0f + 0.9f * speed * deltaSeconds);
            }
            else
            {
                CHECK_GE(moved, 0.9f * speed * deltaSeconds);
            }
        }
    }
}

// The decoration sweep tested the decorations in its box one by one and stopped at the first it missed: one beside the
// path (its box overlaps the sweep's, no hit) hid the one on the path behind it (D-209: D2's mushrooms).
TEST_CASE("a decoration behind another in the sweep box still stops the body")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    OpenYAMM::Game::OutdoorDecorationCollisionSet decorations = {};
    decorations.colliders.push_back(makeTrunk(150, -30, 30));
    decorations.colliders.push_back(makeTrunk(85, 85, 30));
    const OutdoorMovementController controller(mapData, std::nullopt, decorations, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorBodyDimensions body = {52.0f, 162.0f};
    // One 150-long step along the diagonal through the second decoration's axis.
    const float velocity = 300.0f / std::sqrt(2.0f);

    const OpenYAMM::Game::OutdoorMoveState actor = controller.resolveOutdoorActorMove(
        controller.initializeActorStateForBodyPreservingZ(0.0f, 0.0f, 1.0f, body.radius), body, velocity, velocity,
        0.0f, false, 0.5f);
    // The actor goes round it within the step; it never gets inside.
    CHECK_GE(axisDistance(actor, 85.0f, 85.0f), 30.0f + 52.0f - 1.0f);

    const OpenYAMM::Game::OutdoorMoveState party = controller.resolveMove(controller.initializeState(0.0f, 0.0f, 0.0f),
        velocity, velocity, 0.0f, false, false, false, false, false, 512.0f, 0.0f, 4000.0f, 0.5f);
    CHECK_GE(axisDistance(party, 85.0f, 85.0f), 30.0f + 37.0f - 1.0f);
    CHECK_LT(axisDistance(party, 0.0f, 0.0f), 60.0f);
}

namespace
{
// OY-664: a model step at x 0 on level ground at 0, seen by a party that comes from -x.
struct PartyStepShape
{
    int rise = 32;
    // How deep the tread is; 0: none, the wall stands flush over the riser.
    int treadDepth = 512;
    // A 300 high wall at the tread's back.
    bool wallBehind = false;
    // A second step of the same rise at the tread's back, 512 deep.
    bool secondStep = false;
    // The height of a ceiling over the tread; 0: none.
    int ceiling = 0;
    bool notAStep = false;
    // The riser's face comes before the tread's in the model.
    bool riserFirst = true;
};

OutdoorMapData makePartyStepMap(const PartyStepShape &shape)
{
    OutdoorBModel bModel = {};
    bModel.name = "party_step_test";

    const auto addFace =
        [&bModel](const std::vector<OpenYAMM::Game::OutdoorBModelVertex> &vertices, uint8_t polygonType)
    {
        std::vector<uint16_t> indices;

        for (const OpenYAMM::Game::OutdoorBModelVertex &vertex : vertices)
        {
            indices.push_back(uint16_t(bModel.vertices.size()));
            bModel.vertices.push_back(vertex);
        }

        bModel.faces.push_back(makeOutdoorFace(std::move(indices), polygonType));
    };
    const auto addWall = [&addFace](int x, int bottom, int top)
    {
        addFace({{x, 512, bottom}, {x, -512, bottom}, {x, -512, top}, {x, 512, top}}, OutdoorPolygonWall);
    };
    const auto addTread = [&addFace, &bModel, &shape](int minX, int maxX, int z)
    {
        addFace({{minX, -512, z}, {maxX, -512, z}, {maxX, 512, z}, {minX, 512, z}}, OutdoorPolygonFloor);
        bModel.faces.back().reserved = shape.notAStep ? 1 : 0;
    };

    if (shape.riserFirst)
    {
        addWall(0, 0, shape.rise);
    }

    if (shape.treadDepth > 0)
    {
        addTread(0, shape.treadDepth, shape.rise);
    }

    if (!shape.riserFirst)
    {
        addWall(0, 0, shape.rise);
    }

    if (shape.wallBehind)
    {
        addWall(shape.treadDepth, shape.rise, shape.rise + 300);
    }

    if (shape.secondStep)
    {
        addWall(shape.treadDepth, shape.rise, shape.rise * 2);
        addTread(shape.treadDepth, shape.treadDepth + 512, shape.rise * 2);
    }

    if (shape.ceiling > 0)
    {
        addFace({{0, -512, shape.ceiling}, {0, 512, shape.ceiling}, {512, 512, shape.ceiling},
            {512, -512, shape.ceiling}}, OutdoorPolygonCeiling);
    }

    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.bmodels.push_back(std::move(bModel));
    return mapData;
}

// The party goes at the step from 300 units away, `degrees` off its normal, until it is 100 past the edge or 320 of
// the game's 1/128 s steps are over.
OpenYAMM::Game::OutdoorMoveState movePartyAtStep(const PartyStepShape &shape, float speed, float degrees = 0.0f)
{
    const OutdoorMapData mapData = makePartyStepMap(shape);
    const OutdoorMovementController controller(mapData, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    const OpenYAMM::Game::OutdoorBodyDimensions body = {};
    const float angle = degrees * 3.14159265f / 180.0f;
    OpenYAMM::Game::OutdoorMoveState state = controller.initializeStateForBody(-300.0f, 0.0f, 1.0f, body.radius);

    for (int step = 0; step < 320 && state.x < 100.0f; ++step)
    {
        state = controller.resolveMoveForBody(state, body, speed * std::cos(angle), speed * std::sin(angle), 0.0f,
            false, false, false, false, false, 480.0f, 1536.0f, 4000.0f, 1.0f / 128.0f);
    }

    return state;
}
}

TEST_CASE("the party climbs a 32 high outdoor step head-on whichever of its faces comes first (OY-664)")
{
    for (bool riserFirst : {true, false})
    {
        for (int rise : {16, 24, 32})
        {
            for (float speed : {384.0f, 768.0f})
            {
                for (float degrees : {0.0f, 5.0f, 10.0f, 30.0f})
                {
                    PartyStepShape shape = {};
                    shape.riserFirst = riserFirst;
                    shape.rise = rise;
                    const OpenYAMM::Game::OutdoorMoveState state = movePartyAtStep(shape, speed, degrees);
                    INFO("riserFirst=" << riserFirst << " rise=" << rise << " speed=" << speed << " degrees="
                        << degrees << " at " << state.x << "," << state.footZ);
                    CHECK_GE(state.x, 100.0f);
                    CHECK(state.footZ == doctest::Approx(float(rise + 1)).epsilon(0.05));
                }
            }
        }
    }
}

TEST_CASE("the party climbs outdoor stairs with treads narrower than its radius head-on (OY-664)")
{
    PartyStepShape shape = {};
    shape.treadDepth = 32;
    shape.secondStep = true;

    for (float speed : {384.0f, 768.0f})
    {
        const OpenYAMM::Game::OutdoorMoveState state = movePartyAtStep(shape, speed);
        INFO("speed=" << speed << " at " << state.x << "," << state.footZ);
        CHECK_GE(state.x, 100.0f);
        CHECK(state.footZ == doctest::Approx(65.0f).epsilon(0.05));
    }
}

TEST_CASE("a step the party may not climb stays a wall head-on (OY-664)")
{
    PartyStepShape flushWall = {};
    flushWall.treadDepth = 0;
    flushWall.wallBehind = true;
    PartyStepShape narrowLedge = {};
    narrowLedge.treadDepth = 20;
    narrowLedge.wallBehind = true;
    PartyStepShape highStep = {};
    highStep.rise = 64;
    PartyStepShape lowCeiling = {};
    lowCeiling.ceiling = 210;
    PartyStepShape notAStep = {};
    notAStep.notAStep = true;
    PartyStepShape bareWall = {};
    bareWall.treadDepth = 0;

    for (const auto &[name, shape] : {std::pair{"flush wall", flushWall}, std::pair{"narrow ledge", narrowLedge},
             std::pair{"64 high", highStep}, std::pair{"low ceiling", lowCeiling},
             std::pair{"not a step", notAStep}, std::pair{"low wall without a tread", bareWall}})
    {
        for (float speed : {384.0f, 768.0f})
        {
            const OpenYAMM::Game::OutdoorMoveState state = movePartyAtStep(shape, speed);
            INFO(name << " speed=" << speed << " at " << state.x << "," << state.footZ);
            CHECK_LT(state.x, -30.0f);
            CHECK_LT(state.footZ, 5.0f);
        }
    }
}

TEST_CASE("the party stands on a ledge deeper than its radius in front of a wall (OY-664)")
{
    PartyStepShape shape = {};
    shape.treadDepth = 60;
    shape.wallBehind = true;
    const OpenYAMM::Game::OutdoorMoveState state = movePartyAtStep(shape, 384.0f);
    INFO("at " << state.x << "," << state.footZ);
    CHECK_GT(state.x, 0.0f);
    CHECK_LT(state.x, 24.0f);
    CHECK(state.footZ == doctest::Approx(33.0f).epsilon(0.05));
}

namespace
{
// OY-415: terrain with a ridge along the grid column 66 (x 1024), `height` samples of 32 high, from grid row 60 to 68
// (y 2048 to -2048), its flanks one cell (512) wide.
OutdoorMapData makeRidgeMap(uint8_t height)
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();

    for (size_t gridY = 60; gridY <= 68; ++gridY)
    {
        mapData.heightMap[terrainSampleIndex(66, gridY)] = height;
    }

    return mapData;
}

PathPlanRequest makeWalkerRequest()
{
    PathPlanRequest request = {};
    request.object.radius = 40.0f;
    request.object.height = 128.0f;
    request.object.stepLength = 64.0f;
    request.object.stepHeight = 128.0f;
    request.object.dropHeight = 128.0f;
    request.nodeLimit = 8000;
    request.allowDirect = false;
    return request;
}
}

TEST_CASE("a terrain slope is measured on the triangle under the point, not on its whole cell (OY-415)")
{
    OutdoorMapData mapData = makeOutdoorMapWithTerrain();
    mapData.heightMap[terrainSampleIndex(65, 64)] = 20;
    // The cell's corner at (512, 0) is 640 high: the triangle with it is steep, the other one level.
    CHECK(OpenYAMM::Game::outdoorTerrainSlopeTooHigh(mapData, 384.0f, -128.0f));
    CHECK_FALSE(OpenYAMM::Game::outdoorTerrainSlopeTooHigh(mapData, 128.0f, -384.0f));
    // A range of exactly 512 is still walkable.
    mapData.heightMap[terrainSampleIndex(65, 64)] = 16;
    CHECK_FALSE(OpenYAMM::Game::outdoorTerrainSlopeTooHigh(mapData, 384.0f, -128.0f));
}

TEST_CASE("an outdoor route goes round a steep ridge and over a gentle one (OY-415)")
{
    for (bool steep : {true, false})
    {
        const OutdoorMapData mapData = makeRidgeMap(steep ? 20 : 8);
        const OutdoorPathMapBuildResult buildResult = OutdoorPathfindingBuilder::buildPathMap(mapData);
        PathPlanRequest request = makeWalkerRequest();
        request.source = {256.0f, 32.0f, 0.0f};
        request.target = {1792.0f, 32.0f, 0.0f};
        request.mapRevision = uint32_t(buildResult.pathMap.revision());
        PathPlanner planner;
        const PathPlanResult result = planner.plan(buildResult.pathMap, request);
        REQUIRE(result.status == PathPlanStatus::Success);
        float highest = 0.0f;
        float widest = 0.0f;

        for (const PathPoint &waypoint : result.waypoints)
        {
            highest = std::max(highest, waypoint.z);
            widest = std::max(widest, std::fabs(waypoint.y));
        }

        INFO("steep=" << steep << " nodes=" << result.analyzedNodeCount << " highest=" << highest << " widest="
            << widest);

        if (steep)
        {
            CHECK_LT(highest, 8.0f);
            CHECK_GT(widest, 2048.0f);
        }
        else
        {
            CHECK_GT(highest, 200.0f);
            CHECK_LT(widest, 512.0f);
        }
    }
}

TEST_CASE("a walker goes down and along steep terrain but not up, and a flyer anywhere (OY-415)")
{
    const OutdoorMapData mapData = makeRidgeMap(20);
    const OutdoorPathMapBuildResult buildResult = OutdoorPathfindingBuilder::buildPathMap(mapData);
    const PathObject walker = makeWalkerRequest().object;
    // The west flank rises from 0 at x 512 to 640 at x 1024.
    const PathPoint foot = {400.0f, 32.0f, 0.0f};
    const PathPoint flank = {768.0f, 32.0f, 320.0f};
    CHECK_FALSE(buildResult.pathMap.canReachDirectly(foot, flank, walker));
    CHECK(buildResult.pathMap.canReachDirectly(flank, foot, walker));
    CHECK(buildResult.pathMap.canReachDirectly(flank, {768.0f, 900.0f, 320.0f}, walker));

    PathObject flyer = walker;
    flyer.canFly = true;
    CHECK(buildResult.pathMap.canReachDirectly({400.0f, 32.0f, 400.0f}, {768.0f, 32.0f, 700.0f}, flyer));
}

TEST_CASE("one walker of a pack at a time searches the land to the full node limit (OY-415)")
{
    OpenYAMM::Game::OutdoorWideSearches searches;
    const PathPoint pack = {0.0f, 0.0f, 0.0f};
    const PathPoint packMate = {600.0f, 300.0f, 90.0f};
    const PathPoint otherPack = {1500.0f, 0.0f, 0.0f};
    const PathPoint party = {3000.0f, 0.0f, 640.0f};
    const PathPoint partyLater = {3300.0f, 200.0f, 640.0f};
    const PathPoint partyElsewhere = {3000.0f, 900.0f, 640.0f};
    CHECK_FALSE(searches.held(pack, party, 1.0));

    searches.hold(pack, party, 1.0);
    CHECK(searches.held(packMate, party, 1.0));
    CHECK(searches.held(packMate, partyLater, 5.0));
    CHECK_FALSE(searches.held(otherPack, party, 5.0));
    CHECK_FALSE(searches.held(packMate, partyElsewhere, 5.0));
    // After ten seconds, or as soon as a way is found, the next one has its turn.
    CHECK_FALSE(searches.held(packMate, party, 11.5));
    searches.release(otherPack, party);
    CHECK(searches.held(packMate, party, 5.0));
    searches.release(packMate, partyLater);
    CHECK_FALSE(searches.held(packMate, party, 5.0));
}

TEST_SUITE_END();
