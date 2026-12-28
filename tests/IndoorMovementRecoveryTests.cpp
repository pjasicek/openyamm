#include <doctest/doctest.h>

#include "game/FaceEnums.h"
#include "game/indoor/IndoorGeometryUtils.h"
#include "game/indoor/IndoorMapData.h"
#include "game/indoor/IndoorMovementController.h"
#include "game/indoor/IndoorPartyRuntime.h"
#include "game/maps/IndoorSceneYml.h"
#include "game/maps/MapDeltaData.h"
#include "tests/RegressionMapLoader.h"

#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <utility>

TEST_SUITE_BEGIN(OpenYAMM::Tests::SharedRegressionMapSuite);

using namespace OpenYAMM::Game;

namespace
{
IndoorMapData recoveryRoom()
{
    IndoorMapData map;
    map.vertices = {
        {-512, -512, 0}, {512, -512, 0}, {512, 512, 0}, {-512, 512, 0},
        {0, -512, 0}, {0, -512, 256}, {0, 512, 256}, {0, 512, 0}
    };
    IndoorFace floor;
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    IndoorFace wall;
    wall.vertexIndices = {4, 5, 6, 7};
    wall.facetType = 1;
    wall.roomNumber = 1;
    map.faces = {floor, wall};
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = sector.minY = -512;
    sector.maxX = sector.maxY = 512;
    sector.minZ = 0;
    sector.maxZ = 256;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = sector.nonBspFaceIds = {0, 1};
    sector.floorCount = sector.wallCount = 1;
    sector.faceCount = sector.nonBspFaceCount = 2;
    return map;
}

IndoorMoveState pressIntoWall(IndoorMovementController &controller, const IndoorMoveState &state)
{
    return controller.resolveMove(state, {56.0f, 145.0f}, -255.0f, 0.0f, false, 1.0f / 128.0f,
        nullptr, 0, false, nullptr, false, false, 420.0f, 1.0f, false, true, false, true, true);
}
}

TEST_CASE("a flyer lower than two radii stays under a flat ceiling and out of the wall (OY-681)")
{
    // A Fire Dragonfly (30 high, radius 60) held at its own height under the ceiling had the centre of its ball above
    // it, where the wall (x 0) ends, and passed into the wall.
    IndoorMapData map = recoveryRoom();
    const size_t firstVertex = map.vertices.size();
    map.vertices.insert(map.vertices.end(), {{-512, -512, 256}, {512, -512, 256}, {512, 512, 256}, {-512, 512, 256}});
    IndoorFace ceiling;

    for (size_t corner : {3, 2, 1, 0})
    {
        ceiling.vertexIndices.push_back(static_cast<uint16_t>(firstVertex + corner));
    }

    ceiling.facetType = 5;
    ceiling.roomNumber = 1;
    map.faces.push_back(ceiling);
    IndoorSector &sector = map.sectors[1];
    sector.ceilingFaceIds = {2};
    sector.ceilingCount = 1;
    sector.faceIds = sector.nonBspFaceIds = {0, 1, 2};
    sector.faceCount = sector.nonBspFaceCount = 3;

    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    const IndoorBodyDimensions body = {60.0f, 30.0f};
    IndoorMoveState state = controller.initializeStateFromEyePosition(400.0f, 0.0f, 100.0f + body.height, body);

    for (int step = 0; step < 256; ++step)
    {
        state.verticalVelocity = 200.0f;
        state = controller.resolveFlyingActorMove(state, body, -300.0f, 0.0f, 1.0f / 128.0f);
    }

    CHECK_GT(state.footZ, 100.0f);
    CHECK_LT(state.footZ, 256.0f - 2.0f * body.radius + 2.0f);
    CHECK_GT(state.x, 55.0f);
    // It reached the wall and was not held up on the way.
    CHECK_LT(state.x, 100.0f);
}

namespace
{
// A floor at 0 (x -400..0), a riser of the given height, a 45 degree slope up to 200 and a floor there (to x 600).
IndoorMapData rampOf45Degrees(int riserHeight)
{
    const int slopeEnd = 200 - riserHeight;
    IndoorMapData map;
    map.vertices = {
        {-400, -256, 0}, {0, -256, 0}, {0, 256, 0}, {-400, 256, 0},
        {0, -256, riserHeight}, {slopeEnd, -256, 200}, {slopeEnd, 256, 200}, {0, 256, riserHeight},
        {600, -256, 200}, {600, 256, 200}
    };
    std::vector<std::pair<std::vector<uint16_t>, uint8_t>> faces = {
        {{0, 1, 2, 3}, 3}, {{4, 5, 6, 7}, 4}, {{5, 8, 9, 6}, 3}
    };

    if (riserHeight > 0)
    {
        faces.push_back({{1, 4, 7, 2}, 1});
    }

    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];

    for (const auto &[vertexIndices, facetType] : faces)
    {
        const uint16_t faceId = static_cast<uint16_t>(map.faces.size());
        IndoorFace face;
        face.vertexIndices = vertexIndices;
        face.facetType = facetType;
        face.roomNumber = 1;
        map.faces.push_back(face);
        (facetType == 1 ? sector.wallFaceIds : sector.floorFaceIds).push_back(faceId);
        sector.faceIds.push_back(faceId);
    }

    sector.minX = -400;
    sector.maxX = 600;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 1024;
    sector.nonBspFaceIds = sector.faceIds;
    sector.floorCount = static_cast<uint16_t>(sector.floorFaceIds.size());
    sector.wallCount = static_cast<uint16_t>(sector.wallFaceIds.size());
    sector.faceCount = sector.nonBspFaceCount = static_cast<uint16_t>(sector.faceIds.size());
    return map;
}

IndoorMoveState monsterWalksEast(const IndoorMapData &map)
{
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    const IndoorBodyDimensions body = {56.0f, 145.0f};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-200.0f, 0.0f, body.height, body);
    REQUIRE(state.grounded);

    for (int step = 0; step < 384; ++step)
    {
        state = controller.resolveMove(state, body, 255.0f, 0.0f, false, 1.0f / 128.0f,
            nullptr, 0, false, nullptr, false, false, 420.0f, 1.0f, false, true, false, true, true);
    }

    return state;
}
}

TEST_CASE("a monster climbs a 45 degree ramp, also with a riser at its foot (OY-878)")
{
    for (int riserHeight : {0, 32})
    {
        CAPTURE(riserHeight);
        const IndoorMoveState state = monsterWalksEast(rampOf45Degrees(riserHeight));
        CHECK_GT(state.x, 250.0f);
        CHECK_EQ(state.footZ, doctest::Approx(200.0f).epsilon(0.02));
    }

    // An open-air map whose scene blocks steep slopes keeps them blocked for monsters as for the party.
    IndoorMapData blocked = rampOf45Degrees(0);
    blocked.partySteepSlopesBlock = true;
    CHECK_LT(monsterWalksEast(blocked).footZ, 110.0f);
}

TEST_CASE("a party that leaves an open-air map is put back where it last stood")
{
    // Solid ground west of x 0; east of it a sky face 300 lower, and nothing at all beyond x 512.
    IndoorMapData map;
    map.vertices = {
        {-512, -512, 0}, {0, -512, 0}, {0, 512, 0}, {-512, 512, 0},
        {0, -512, -300}, {512, -512, -300}, {512, 512, -300}, {0, 512, -300}
    };
    IndoorFace ground;
    ground.vertexIndices = {0, 1, 2, 3};
    ground.facetType = 3;
    ground.roomNumber = 1;
    IndoorFace sky = ground;
    sky.vertexIndices = {4, 5, 6, 7};
    sky.attributes = static_cast<uint32_t>(FaceAttribute::IndoorSky);
    map.faces = {ground, sky};
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = sector.minY = -2048;
    sector.maxX = sector.maxY = 2048;
    sector.minZ = -8192;
    sector.maxZ = 1024;
    sector.floorFaceIds = sector.faceIds = sector.nonBspFaceIds = {0, 1};
    sector.floorCount = sector.faceCount = sector.nonBspFaceCount = 2;
    IndoorPartyStartPoint start = {};
    start.x = -400;
    start.y = 100;
    map.partyStartPoint = start;

    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    ItemTable items = {};
    const auto run = [&](bool openAir, float x, float footZ, float speed, int frames)
    {
        IndoorPartyRuntime party(IndoorMovementController(map, &delta, &events), items);
        party.setOpenAir(openAir);
        party.initializePartyPosition(x, 0.0f, footZ, true);
        bool told = false;

        for (int frame = 0; frame < frames; ++frame)
        {
            party.update(party.partyX() < 200.0f ? speed : 0.0f, 0.0f, false, false, 1.0f / 60.0f);
            told = told || party.movementStatusText() == "You find your way back.";
        }

        return std::tuple(party.partyX(), party.partyY(), party.partyFootZ(), told);
    };

    // Walks off the ground onto the sky face; stopped on its way back, it stays on the ground.
    const auto [walkedX, walkedY, walkedZ, walkedTold] = run(true, -300.0f, 0.0f, 400.0f, 150);
    CHECK(walkedTold);
    CHECK(walkedZ > -300.0f);
    // Any other map leaves it there.
    const auto [keptX, keptY, keptZ, keptTold] = run(false, -300.0f, 0.0f, 400.0f, 300);
    CHECK_FALSE(keptTold);
    CHECK(keptZ == doctest::Approx(-300.0f).epsilon(0.02));
    // Outside from the first moment (a save made there), on the sky face or with nothing below: the map's start.
    for (const float x : {300.0f, 1200.0f})
    {
        const auto [backX, backY, backZ, backTold] = run(true, x, -299.0f, 0.0f, 240);
        CHECK(backTold);
        CHECK(backX == doctest::Approx(-400.0f));
        CHECK(backY == doctest::Approx(100.0f));
        CHECK(std::fabs(backZ) < 4.0f);
    }
    // Standing on the ground it stays.
    const auto [stoodX, stoodY, stoodZ, stoodTold] = run(true, -300.0f, 0.0f, 0.0f, 240);
    CHECK_FALSE(stoodTold);
    CHECK(stoodX == doctest::Approx(-300.0f));
}

TEST_CASE("indoor wall recovery cannot push a crowded actor through the blocking wall")
{
    const IndoorMapData map = recoveryRoom();
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    IndoorMoveState state = controller.initializeStateFromEyePosition(32.0f, 0.0f, 145.0f, {56.0f, 145.0f});
    REQUIRE(state.grounded);
    REQUIRE_EQ(state.sectorId, 1);
    controller.setActorColliders({
        {.actorIndex = 1, .sectorId = 1, .x = 140, .y = 0, .z = 0, .radius = 56, .height = 145},
        {.actorIndex = 2, .sectorId = 1, .x = 32, .y = 110, .z = 0, .radius = 56, .height = 145},
        {.actorIndex = 3, .sectorId = 1, .x = 32, .y = -110, .z = 0, .radius = 56, .height = 145},
    });

    for (int step = 0; step < 32; ++step)
    {
        const IndoorMoveState resolved = pressIntoWall(controller, state);
        CHECK_GE(resolved.x, state.x);
        state = resolved;
        REQUIRE_GE(state.x, 0.0f);
    }
}

TEST_CASE("goblinwatch wall recovery cannot jump through the closed entrance corridor door")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "6d01.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    const IndoorMapData &map = *loaded.indoorMapData;
    IndoorMovementController controller(map, &loaded.indoorMapDeltaData, &loaded.eventRuntimeState);
    IndoorMoveState state = controller.initializeStateFromEyePosition(-264, 4416, 145, {56, 145});
    REQUIRE(state.grounded);
    REQUIRE_EQ(state.sectorId, 3);
    REQUIRE_EQ(state.supportFaceIndex, 1594u);

    // Replay the crowd at the failing movement step: actor 43 used to jump from
    // Y=4416 to Y=4544 through door face 1623 when the other actors blocked retreat.
    controller.setActorColliders({
        {.actorIndex = 42, .sectorId = 3, .x = -264, .y = 4269.55f, .z = 0, .radius = 56, .height = 145},
        {.actorIndex = 44, .sectorId = 3, .x = -231.525f, .y = 4342.89f, .z = 0, .radius = 56, .height = 145},
        {.actorIndex = 187, .sectorId = 3, .x = -151.858f, .y = 4350.18f, .z = 76.9009f,
            .radius = 59, .height = 109},
    });
    const IndoorMoveState resolved = controller.resolveMove(state, {56, 145}, -154.935f, 202.535f,
        false, 1.0f / 128.0f, nullptr, 43, false, nullptr, false, false, 420, 1, false, true, false, true, true);
    CHECK_LT(resolved.y, 4448.0f);
    CHECK_GE(resolved.x, -320.0f);
}

TEST_CASE("an airborne corpse wedged where it cannot move does not keep gaining fall speed")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "6d20.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    IndoorMovementController controller(*loaded.indoorMapData, &loaded.indoorMapDeltaData, &loaded.eventRuntimeState);

    // A corpse from a playthrough save: it never moved, while its fall speed grew to -72000 and every step ran the
    // maximum substep count with a recovery search in each.
    const IndoorBodyDimensions body = {51.0f, 152.0f};
    IndoorMoveState state = {};
    state.x = 3259.48f;
    state.y = 671.319f;
    state.footZ = -205.011f;
    state.eyeHeight = body.height;
    state.verticalVelocity = -2000.0f;
    state.sectorId = 13;
    state.eyeSectorId = 13;
    state.grounded = false;

    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveMove(state, body, 0.0f, 0.0f, false, 1.0f / 128.0f, nullptr, std::nullopt, true,
            nullptr, false, false, 420.0f, 1.0f, false, true, false, false, true);
    }

    CHECK_EQ(state.footZ, doctest::Approx(-205.011f).epsilon(0.01));
    CHECK_GT(state.verticalVelocity, -32.0f);
}

TEST_CASE("sloped indoor tile edge slack keeps support within the tile height range")
{
    IndoorMapData map;
    map.vertices = {{-2040, -64, 496}, {-1928, -64, 448}, {-1928, 64, 448}, {-2040, 64, 496}};
    IndoorFace tile;
    tile.vertexIndices = {0, 1, 2, 3};
    tile.facetType = 4;
    map.faces = {tile};

    for (const std::pair<float, float> &probe : {std::pair{-1927.24f, 448.0f},
             std::pair{-2041.0f, 496.0f}, std::pair{-1984.0f, 472.0f}})
    {
        const IndoorFloorSample floor = sampleIndoorFloorOnFace(
            map, map.vertices, 0, probe.first, 0, 449.854f, 50, 160);
        REQUIRE(floor.hasFloor);
        CHECK_EQ(floor.height, doctest::Approx(probe.second));
    }
}

TEST_CASE("silver helm sloped platforms admit slow walking without jumping")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "6d07.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.indoorMapDeltaData.has_value());
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    for (const MapDeltaDoor &door : loaded.indoorMapDeltaData->doors)
    {
        if (door.doorId >= 21 && door.doorId <= 27)
        {
            // Open has distance zero: these horizontal mechanisms are the first flight of tiles.
            events->mechanisms[door.doorId] = RuntimeMechanismState{};
        }
    }

    for (float speed : {96.0f, 384.0f, 768.0f})
    {
        CAPTURE(speed);
        IndoorMovementController controller(*loaded.indoorMapData, &loaded.indoorMapDeltaData, &events);
        const IndoorBodyDimensions body = {};
        IndoorMoveState state = controller.initializeStateFromEyePosition(-1419.356f, 4787.935f, 416, body);
        REQUIRE(state.grounded);
        const int stepCount = int(std::ceil(1024.0f / speed * 128.0f));
        for (int step = 0; step < stepCount; ++step)
        {
            state = controller.resolveMove(state, body, speed * std::cos(3.119f), speed * std::sin(3.119f),
                false, 1.0f / 128.0f, nullptr, std::nullopt, true);
        }
        CHECK_LT(state.x, -2330.0f);
        CHECK(state.grounded);
        CHECK_EQ(state.footZ, doctest::Approx(640.0f));
        CHECK_EQ(state.supportFaceIndex, 1520u);
    }
}

TEST_CASE("the party running at the base of plane of earth cave slopes stays inside its room")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "eleme.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    IndoorMovementController controller(*loaded.indoorMapData, &loaded.indoorMapDeltaData, &loaded.eventRuntimeState);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    constexpr float RunSpeed = 768.0f;

    // Running west off floor 3072 toward slope 1600: the footprint probe ahead reached under the slope and found
    // room 15's floor 384 below, which dropped the party into room 15 and through the slope.
    // Running along the base of the near-vertical slope 1428: the floor sample skipped the slope above the knees
    // and took room 22's floor 950 below, inside the rock.
    struct Run
    {
        float x;
        float y;
        float footZ;
        float yaw;
        int16_t sectorId;
    };

    for (const Run &run : {Run{-3408, 4736, -384, 3.14159f, 20}, Run{-1488, 3200, -1044, 0.5236f, 16}})
    {
        CAPTURE(run.x);
        IndoorMoveState state = controller.initializeStateFromEyePosition(run.x, run.y, run.footZ + 160, body);
        REQUIRE(state.grounded);
        REQUIRE_EQ(state.sectorId, run.sectorId);

        for (int step = 0; step < 128; ++step)
        {
            state = controller.resolveMove(state, body, RunSpeed * std::cos(run.yaw), RunSpeed * std::sin(run.yaw),
                false, 1.0f / 128.0f, nullptr, std::nullopt, true, nullptr, false, false, 480.0f, 0.0f, false,
                false, false, false, false, 1280.0f);
            REQUIRE_EQ(state.sectorId, run.sectorId);
        }

        CHECK(state.grounded);
        CHECK_GE(state.footZ, run.footZ - 64.0f);
    }
}

TEST_CASE("a party falling straight down lands on a steep slope")
{
    // Between about 35 and 45 degrees it rested on its body's round bottom, out of the landing's reach, and slid along
    // "in the air" without ever landing: no fall damage, no pressure plate.
    for (int risePerHundred : {35, 60, 78, 95, 100})
    {
        CAPTURE(risePerHundred);
        IndoorMapData map;
        map.vertices = {
            {-400, -400, 0}, {400, -400, 8 * risePerHundred}, {400, 400, 8 * risePerHundred}, {-400, 400, 0}
        };
        IndoorFace slope;
        slope.vertexIndices = {0, 1, 2, 3};
        slope.facetType = 4;
        slope.roomNumber = 1;
        map.faces = {slope};
        map.sectors.resize(2);
        IndoorSector &sector = map.sectors[1];
        sector.minX = sector.minY = -400;
        sector.maxX = sector.maxY = 400;
        sector.minZ = 0;
        sector.maxZ = 2048;
        sector.floorFaceIds = sector.faceIds = sector.nonBspFaceIds = {0};
        sector.floorCount = sector.faceCount = sector.nonBspFaceCount = 1;

        std::optional<MapDeltaData> delta = MapDeltaData{};
        std::optional<EventRuntimeState> events = EventRuntimeState{};
        IndoorMovementController controller(map, &delta, &events);
        controller.setSlopeRule(IndoorSlopeRule::Party);
        const IndoorBodyDimensions body = {};
        IndoorMoveState state = {};
        state.x = 100.0f;
        state.footZ = state.fallStartZ = 1400.0f;
        state.eyeHeight = body.height;
        state.sectorId = state.eyeSectorId = 1;
        int landingCount = 0;

        for (int step = 0; step < 384; ++step)
        {
            state = controller.resolveMove(state, body, 0.0f, 0.0f, false, 1.0f / 128.0f, nullptr, std::nullopt, true,
                nullptr, false, false, 480.0f, 0.0f, false, false, false, false, false, 1280.0f);
            landingCount += state.landedThisFrame ? 1 : 0;
        }

        CHECK(state.grounded);
        CHECK_EQ(state.supportFaceIndex, 0u);
        CHECK_EQ(landingCount, 1);
        CHECK_LT(std::abs(state.footZ - (state.x + 400.0f) * risePerHundred / 100.0f), 1.0f);
    }
}

TEST_CASE("the party running over steep cave slopes is not stopped by landing on them")
{
    // Landing the party on every steep slope it touches, also while it runs, set it down in creases it had passed in
    // short hops: it stopped there for good after about 120 (7d21) and 80 units (d49).
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    constexpr float RunSpeed = 768.0f;

    struct Run
    {
        const char *pMapName;
        float x;
        float y;
        float footZ;
        float yawDegrees;
    };

    for (const Run &run : {
            Run{"7d21.blv", -6209.0f, 6070.0f, 289.0f, 319.58f}, Run{"d49.blv", -3776.0f, 539.0f, 1777.0f, 40.03f}})
    {
        CAPTURE(run.pMapName);
        GameDataLoader data = regressionMapLoader().gameDataLoader;
        REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, run.pMapName));
        const MapAssetInfo &loaded = *data.getSelectedMap();
        IndoorMovementController controller(
            *loaded.indoorMapData, &loaded.indoorMapDeltaData, &loaded.eventRuntimeState);
        controller.setSlopeRule(IndoorSlopeRule::Party);
        const IndoorBodyDimensions body = {};
        IndoorMoveState state =
            controller.initializeStateFromEyePosition(run.x, run.y, run.footZ + body.height, body);
        REQUIRE(state.grounded);
        const float yaw = run.yawDegrees * 3.14159265f / 180.0f;

        for (int step = 0; step < 128; ++step)
        {
            state = controller.resolveMove(state, body, RunSpeed * std::cos(yaw), RunSpeed * std::sin(yaw), false,
                1.0f / 128.0f, nullptr, std::nullopt, true, nullptr, false, false, 480.0f, 0.0f, false, false, false,
                false, false, 1280.0f);
        }

        CHECK_GT(std::hypot(state.x - run.x, state.y - run.y), 350.0f);
    }
}

TEST_CASE("the party walks off the low edge of a sloped lip")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "d18.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    IndoorMovementController controller(*loaded.indoorMapData, &loaded.indoorMapDeltaData, &loaded.eventRuntimeState);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    constexpr float RunSpeed = 768.0f;
    constexpr float Yaw = 5.5978f;

    // The lip ends above a lower floor, so the footprint probe takes that floor while the centre is on the lip. The
    // body must leave: refusing every lower floor ahead held it at the lip's edge, z 840.
    IndoorMoveState state = controller.initializeStateFromEyePosition(5969, -1088, 1004, body);

    for (int step = 0; step < 64; ++step)
    {
        state = controller.resolveMove(state, body, RunSpeed * std::cos(Yaw), RunSpeed * std::sin(Yaw), false,
            1.0f / 128.0f, nullptr, std::nullopt, true, nullptr, false, false, 480.0f, 0.0f, false, false, false, false,
            false, 1280.0f);
    }

    CHECK_GT(state.x, 6100.0f);
    CHECK_LT(state.footZ, 800.0f);
}

namespace
{
// A street (z 0) and a terrace 61 over it from x 0, MM9's 24 LT raised floor; with `halfStep`, the MM9 city
// converter's invisible half step in front of it (level_generation/projects/mm9r_common/city/hooks.py `half_steps`:
// a top at half the rise, 20 LT = 51 deep, and its riser).
IndoorMapData raisedTerrace(bool halfStep)
{
    constexpr int Rise = 61;
    constexpr int Half = 30;
    constexpr int Depth = 51;
    IndoorMapData map;
    map.vertices = {
        {-600, -256, 0}, {0, -256, 0}, {0, 256, 0}, {-600, 256, 0},
        {0, -256, Rise}, {600, -256, Rise}, {600, 256, Rise}, {0, 256, Rise},
        {-Depth, -256, Half}, {0, -256, Half}, {0, 256, Half}, {-Depth, 256, Half},
        {-Depth, -256, 0}, {-Depth, 256, 0}
    };
    IndoorFace street;
    street.vertexIndices = {0, 1, 2, 3};
    street.facetType = 3;
    street.roomNumber = 1;
    IndoorFace terrace;
    terrace.vertexIndices = {4, 5, 6, 7};
    terrace.facetType = 3;
    terrace.roomNumber = 1;
    IndoorFace riser;
    riser.vertexIndices = {1, 4, 7, 2};
    riser.facetType = 1;
    riser.roomNumber = 1;
    map.faces = {street, terrace, riser};

    if (halfStep)
    {
        IndoorFace stepTop;
        stepTop.vertexIndices = {8, 9, 10, 11};
        stepTop.facetType = 3;
        stepTop.roomNumber = 1;
        stepTop.attributes = static_cast<uint32_t>(FaceAttribute::Invisible);
        IndoorFace stepRiser;
        stepRiser.vertexIndices = {12, 8, 11, 13};
        stepRiser.facetType = 1;
        stepRiser.roomNumber = 1;
        stepRiser.attributes = static_cast<uint32_t>(FaceAttribute::Invisible);
        map.faces.push_back(stepTop);
        map.faces.push_back(stepRiser);
    }

    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = -600;
    sector.maxX = 600;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 512;
    sector.floorFaceIds = halfStep ? std::vector<uint16_t>{0, 1, 3} : std::vector<uint16_t>{0, 1};
    sector.wallFaceIds = halfStep ? std::vector<uint16_t>{2, 4} : std::vector<uint16_t>{2};
    for (uint16_t faceId = 0; faceId < map.faces.size(); ++faceId)
    {
        sector.faceIds.push_back(faceId);
    }
    sector.nonBspFaceIds = sector.faceIds;
    sector.floorCount = static_cast<uint16_t>(sector.floorFaceIds.size());
    sector.wallCount = static_cast<uint16_t>(sector.wallFaceIds.size());
    sector.faceCount = sector.nonBspFaceCount = static_cast<uint16_t>(sector.faceIds.size());
    return map;
}

IndoorMoveState walkTowardTerrace(bool halfStep)
{
    const IndoorMapData map = raisedTerrace(halfStep);
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-300.0f, 0.0f, body.height, body);
    REQUIRE(state.grounded);

    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveMove(state, body, 384.0f, 0.0f, false, 1.0f / 128.0f, nullptr, std::nullopt, true,
            nullptr, false, false, 480.0f, 0.0f, false, false, false, false, false, 1280.0f);
    }

    return state;
}
}

TEST_CASE("the party climbs a 61-unit terrace only over the city converter's invisible half step")
{
    // The party steps 50 (MaximumRise): the bare 61 riser stops it on the street.
    const IndoorMoveState bare = walkTowardTerrace(false);
    CHECK_LT(bare.x, 0.0f);
    CHECK_EQ(bare.footZ, doctest::Approx(0.0f));

    // Two rises of 30 and 31: it walks on onto the terrace.
    const IndoorMoveState stepped = walkTowardTerrace(true);
    CHECK_GT(stepped.x, 200.0f);
    CHECK_EQ(stepped.footZ, doctest::Approx(61.0f));
}

namespace
{
IndoorMoveState walkTowardTerraceWith(IndoorMovementController &controller)
{
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-300.0f, 0.0f, body.height, body);
    REQUIRE(state.grounded);

    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveMove(state, body, 384.0f, 0.0f, false, 1.0f / 128.0f, nullptr, std::nullopt, true,
            nullptr, false, false, 480.0f, 0.0f, false, false, false, false, false, 1280.0f);
    }

    return state;
}

void setHalfStepUntouchable(const IndoorMapData &map, MapDeltaData &delta, bool untouchable)
{
    while (delta.faceAttributes.size() < map.faces.size())
    {
        delta.faceAttributes.push_back(map.faces[delta.faceAttributes.size()].attributes);
    }

    for (size_t faceId : {size_t(3), size_t(4)})
    {
        uint32_t &attributes = delta.faceAttributes[faceId];
        attributes = untouchable ? attributes | faceAttributeBit(FaceAttribute::Untouchable)
                                 : attributes & ~faceAttributeBit(FaceAttribute::Untouchable);
    }

    ++delta.surfaceRevision;
}
}

TEST_CASE("a warm movement cache follows face bit changes as a freshly built one does")
{
    // A face made untouchable and back (evt.SetFacetBit, a destructible broken) redoes only the changed faces of a
    // warm controller's cache (refreshChangedFaceAttributes): it must move the party as a controller built anew.
    const IndoorMapData map = raisedTerrace(true);
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController warm(map, &delta, &events);
    warm.setSlopeRule(IndoorSlopeRule::Party);
    CHECK_GT(walkTowardTerraceWith(warm).x, 200.0f);

    const auto expectSameAsFresh = [&](bool climbs)
    {
        IndoorMovementController fresh(map, &delta, &events);
        fresh.setSlopeRule(IndoorSlopeRule::Party);
        const IndoorMoveState warmState = walkTowardTerraceWith(warm);
        const IndoorMoveState freshState = walkTowardTerraceWith(fresh);
        CHECK_EQ(warmState.x, doctest::Approx(freshState.x));
        CHECK_EQ(warmState.footZ, doctest::Approx(freshState.footZ));
        CHECK_EQ(warmState.supportFaceIndex, freshState.supportFaceIndex);
        CHECK_EQ(warmState.x > 200.0f, climbs);
    };

    // The half step untouchable: no support ramp, the 61 riser stops the party.
    setHalfStepUntouchable(map, *delta, true);
    expectSameAsFresh(false);

    // And back: it climbs again.
    setHalfStepUntouchable(map, *delta, false);
    expectSameAsFresh(true);
}

TEST_CASE("goblinwatch floors made untouchable and back stand the same in a warm and a fresh movement cache")
{
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "6d01.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    const IndoorMapData &map = *loaded.indoorMapData;
    std::optional<MapDeltaData> delta = loaded.indoorMapDeltaData;
    std::optional<EventRuntimeState> events = loaded.eventRuntimeState;
    REQUIRE(delta.has_value());
    const IndoorBodyDimensions body = {56, 145};

    // Every 40th walkable floor face of the map, probed at its centroid.
    std::vector<size_t> floors;
    IndoorFaceGeometryCache probeCache(map.faces.size());
    for (size_t faceId = 0; faceId < map.faces.size(); ++faceId)
    {
        const IndoorFaceGeometryData *pGeometry = probeCache.geometryForFace(map, map.vertices, faceId);
        if (pGeometry != nullptr && pGeometry->kind == IndoorFaceKind::Floor && pGeometry->isWalkable
            && !pGeometry->vertices.empty())
        {
            floors.push_back(faceId);
        }
    }
    REQUIRE_GT(floors.size(), 40u);
    std::vector<size_t> toggled;
    for (size_t index = 0; index < floors.size(); index += 40)
    {
        toggled.push_back(floors[index]);
    }

    const auto standAt = [&](IndoorMovementController &controller, size_t faceId)
    {
        const IndoorFaceGeometryData *pGeometry = probeCache.geometryForFace(map, map.vertices, faceId);
        bx::Vec3 centroid = {0.0f, 0.0f, 0.0f};
        for (const bx::Vec3 &vertex : pGeometry->vertices)
        {
            centroid = {centroid.x + vertex.x, centroid.y + vertex.y, centroid.z + vertex.z};
        }
        const float count = float(pGeometry->vertices.size());
        return controller.initializeStateFromEyePosition(
            centroid.x / count, centroid.y / count, centroid.z / count + body.height, body);
    };
    const auto setUntouchable = [&](bool untouchable)
    {
        while (delta->faceAttributes.size() < map.faces.size())
        {
            delta->faceAttributes.push_back(map.faces[delta->faceAttributes.size()].attributes);
        }
        for (size_t faceId : toggled)
        {
            uint32_t &attributes = delta->faceAttributes[faceId];
            attributes = untouchable ? attributes | faceAttributeBit(FaceAttribute::Untouchable)
                                     : attributes & ~faceAttributeBit(FaceAttribute::Untouchable);
        }
        ++delta->surfaceRevision;
    };

    IndoorMovementController warm(map, &delta, &events);
    for (size_t faceId : toggled)
    {
        CHECK_EQ(standAt(warm, faceId).supportFaceIndex, faceId);
    }

    for (bool untouchable : {true, false})
    {
        CAPTURE(untouchable);
        setUntouchable(untouchable);
        IndoorMovementController fresh(map, &delta, &events);

        for (size_t faceId : toggled)
        {
            CAPTURE(faceId);
            const IndoorMoveState warmState = standAt(warm, faceId);
            const IndoorMoveState freshState = standAt(fresh, faceId);
            CHECK_EQ(warmState.supportFaceIndex, freshState.supportFaceIndex);
            CHECK_EQ(warmState.footZ, doctest::Approx(freshState.footZ));
            CHECK_EQ(warmState.grounded, freshState.grounded);
            CHECK_EQ(warmState.supportFaceIndex == faceId, !untouchable);
        }
    }
}

TEST_CASE("indoor face geometry cache rebuilds a face whose attributes changed under the same delta")
{
    const IndoorMapData map = raisedTerrace(false);
    MapDeltaData delta;
    delta.faceAttributes.assign(map.faces.size(), 0);
    IndoorFaceGeometryCache cache(map.faces.size());
    cache.setAttributeOverrides(&delta);
    const std::vector<IndoorVertex> &vertices = map.vertices;

    const IndoorFaceGeometryData *pBefore = cache.geometryForFace(map, vertices, 1);
    REQUIRE(pBefore != nullptr);
    CHECK(pBefore->isWalkable);

    delta.faceAttributes[1] = faceAttributeBit(FaceAttribute::Untouchable);
    ++delta.surfaceRevision;
    cache.setAttributeOverrides(&delta);
    const IndoorFaceGeometryData *pAfter = cache.geometryForFace(map, vertices, 1);
    REQUIRE(pAfter != nullptr);
    CHECK_FALSE(pAfter->isWalkable);
    CHECK_EQ(pAfter->attributes, faceAttributeBit(FaceAttribute::Untouchable));
}

namespace
{
// MM9 terrain converted to BLV floors: seven sloped triangles round one shared corner of the Isle of Ashes (faces
// 9866, 9867, 9872, 9873, 5229, 10141, 10452 of the pilot, moved to the corner at the origin). The body's sweep meets
// the edge of a rising face at the corner, whose first vertex lies 41 higher.
IndoorMapData terrainCorner()
{
    const std::vector<std::vector<std::array<int16_t, 3>>> triangles = {
        {{-288, 41, 41}, {-288, -286, 56}, {0, 0, 0}},
        {{0, -287, 41}, {0, 0, 0}, {-288, -286, 56}},
        {{0, 286, 0}, {0, 0, 0}, {288, 245, 82}},
        {{288, 0, 41}, {288, 245, 82}, {0, 0, 0}},
        {{288, 0, 41}, {0, 0, 0}, {0, -287, 41}, {288, -287, 82}, {576, 0, 82}},
        {{-288, 41, 41}, {0, 0, 0}, {0, 286, 0}},
        {{-288, 41, 41}, {0, 286, 0}, {-288, 245, 0}}
    };
    IndoorMapData map;
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    for (const std::vector<std::array<int16_t, 3>> &corners : triangles)
    {
        IndoorFace face;
        face.facetType = 3;
        face.roomNumber = 1;
        for (const std::array<int16_t, 3> &corner : corners)
        {
            face.vertexIndices.push_back(static_cast<uint16_t>(map.vertices.size()));
            map.vertices.push_back({corner[0], corner[1], corner[2]});
        }
        sector.floorFaceIds.push_back(static_cast<uint16_t>(map.faces.size()));
        map.faces.push_back(face);
    }
    sector.minX = -288;
    sector.maxX = 576;
    sector.minY = -287;
    sector.maxY = 286;
    sector.minZ = 0;
    sector.maxZ = 512;
    sector.faceIds = sector.nonBspFaceIds = sector.floorFaceIds;
    sector.floorCount = static_cast<uint16_t>(sector.floorFaceIds.size());
    sector.faceCount = sector.nonBspFaceCount = sector.floorCount;
    return map;
}
}

TEST_CASE("the party walking over sloped terrain faces stays on them where it meets a rising face's edge")
{
    // A floor edge the sweep meets was a tread at its first vertex's height: on terrain that lifted the party 41 and
    // dropped it again (head bob on the Isle of Ashes, 2026-11-01). It takes the face's height at the contact.
    const IndoorMapData map = terrainCorner();
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-114.0f, -141.0f, 30.0f + body.height, body);
    REQUIRE(state.grounded);
    const float yaw = 0.890f;

    for (int step = 0; step < 30; ++step)
    {
        state = controller.resolveMove(state, body, 727.0f * std::cos(yaw), 727.0f * std::sin(yaw), false,
            1.0f / 60.0f, nullptr, std::nullopt, true);
        const IndoorFloorSample floor =
            sampleIndoorFloor(map, map.vertices, state.x, state.y, state.footZ, 50.0f, 1024.0f, int16_t(1));
        CAPTURE(step);
        CAPTURE(state.x);
        CAPTURE(state.y);
        REQUIRE(floor.hasFloor);
        CHECK(state.grounded);
        CHECK_LT(std::abs(state.footZ - floor.height), 8.0f);
    }

    CHECK_GT(state.x, 100.0f);
}

namespace
{
// MM9 terrain over an MM9 floor: a flat floor at 0 runs on under a 60-degree slope rising from x = 100 (the Isle of
// Ashes' cliffs over its PhysicsBSP floors).
IndoorMapData cliffOverFloor()
{
    IndoorMapData map;
    map.vertices = {
        {-400, -256, 0}, {600, -256, 0}, {600, 256, 0}, {-400, 256, 0},
        {100, -256, 0}, {400, -256, 520}, {400, 256, 520}, {100, 256, 0}
    };
    IndoorFace floor;
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    IndoorFace cliff;
    cliff.vertexIndices = {4, 5, 6, 7};
    cliff.facetType = 4;
    cliff.roomNumber = 1;
    map.faces = {floor, cliff};
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = -400;
    sector.maxX = 600;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 1024;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = sector.nonBspFaceIds = {0, 1};
    sector.floorCount = 2;
    sector.faceCount = sector.nonBspFaceCount = 2;
    return map;
}
}

TEST_CASE("a body under a steep slope's plane collides with it instead of walking on under it")
{
    // The steep-floor sweep exemption is for a body standing on the slope; one walking into it from under its plane
    // passed through (the Isle of Ashes' cliffs, 2026-11-02). With the monsters' slope rule the cliff stops it.
    const IndoorMapData map = cliffOverFloor();
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Actor);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-200.0f, 0.0f, body.height, body);
    REQUIRE(state.grounded);
    for (int step = 0; step < 120; ++step)
    {
        state = controller.resolveMove(state, body, 720.0f, 0.0f, false, 1.0f / 60.0f, nullptr, std::nullopt, true);
    }
    CHECK_LT(state.x, 160.0f);
    CHECK_LT(state.footZ, 110.0f);
}

TEST_CASE("the party crossing a crease between sloped faces follows the ground without a sawtooth")
{
    // Sloped faces meeting at a crease (MM9 terrain: one falling 30 over 300, the next rising 60 over 300). Stepping
    // early onto the face ahead at its height a radius away lifted and dropped the body by up to 5 at each step.
    IndoorMapData map;
    map.vertices = {{-300, -256, 30}, {0, -256, 0}, {0, 256, 0}, {-300, 256, 30}, {300, -256, 60}, {300, 256, 60}};
    IndoorFace down;
    down.vertexIndices = {0, 1, 2, 3};
    down.facetType = 3;
    down.roomNumber = 1;
    IndoorFace up;
    up.vertexIndices = {1, 4, 5, 2};
    up.facetType = 3;
    up.roomNumber = 1;
    map.faces = {down, up};
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = -300;
    sector.maxX = 300;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 512;
    sector.floorFaceIds = {0, 1};
    sector.faceIds = sector.nonBspFaceIds = {0, 1};
    sector.floorCount = 2;
    sector.faceCount = sector.nonBspFaceCount = 2;

    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-250.0f, 0.0f, 25.0f + body.height, body);
    for (int step = 0; step < 35; ++step)
    {
        state = controller.resolveMove(state, body, 720.0f, 0.0f, false, 1.0f / 60.0f, nullptr, std::nullopt, true);
        const float ground = state.x < 0.0f ? -state.x * 0.1f : state.x * 0.2f;
        CAPTURE(state.x);
        CHECK(state.grounded);
        CHECK_LT(std::abs(state.footZ - ground), 1.0f);
    }
}

namespace
{
// A floor 1 000 long with an invisible, untouchable wall across it at x = 300 (MM9's AIBarrier along a bridge): face 1.
IndoorMapData floorWithBarrier()
{
    IndoorMapData map;
    map.vertices = {{-500, -256, 0}, {500, -256, 0}, {500, 256, 0}, {-500, 256, 0},
        {300, -256, 0}, {300, 256, 0}, {300, 256, 300}, {300, -256, 300}};
    IndoorFace floor;
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    IndoorFace barrier;
    barrier.vertexIndices = {4, 5, 6, 7};
    barrier.facetType = 1;
    barrier.roomNumber = 1;
    barrier.attributes = faceAttributeBit(FaceAttribute::Invisible) | faceAttributeBit(FaceAttribute::Untouchable);
    map.faces = {floor, barrier};
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = -500;
    sector.maxX = 500;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = 0;
    sector.maxZ = 512;
    sector.floorFaceIds = {0};
    sector.wallFaceIds = {1};
    sector.faceIds = sector.nonBspFaceIds = {0, 1};
    sector.floorCount = 1;
    sector.wallCount = 1;
    sector.faceCount = sector.nonBspFaceCount = 2;
    return map;
}

float walkEast(const IndoorMapData &map, bool blockedByActorBarriers)
{
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setBlockedByActorBarriers(blockedByActorBarriers);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(0.0f, 0.0f, body.height, body);
    for (int step = 0; step < 90; ++step)
    {
        state = controller.resolveMove(state, body, 720.0f, 0.0f, false, 1.0f / 60.0f, nullptr, std::nullopt, true);
    }
    return state.x;
}
}

TEST_CASE("the scene's monster-only walls stop monsters and nothing else")
{
    IndoorMapData map = floorWithBarrier();
    // Not listed in the scene: the untouchable face stops nobody (every MM6-MM8 map).
    CHECK_GT(walkEast(map, true), 400.0f);
    map.actorBarrierFaceIds = {1};
    // The party's controller walks through, the monsters' stops at the wall.
    CHECK_GT(walkEast(map, false), 400.0f);
    CHECK_LT(walkEast(map, true), 300.0f);
}

TEST_CASE("flying monsters pass the scene's monster-only walls (pin 140)")
{
    // MM9's flyers do not check AIBarriers: Beethoven's Ickies stood on a barrier slab's top, out of reach.
    IndoorMapData map = floorWithBarrier();
    map.actorBarrierFaceIds = {1};
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setBlockedByActorBarriers(true);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(0.0f, 0.0f, 100.0f + body.height, body);
    for (int step = 0; step < 90; ++step)
    {
        state = controller.resolveFlyingActorMove(state, body, 720.0f, 0.0f, 1.0f / 60.0f);
    }
    CHECK_GT(state.x, 400.0f);
    // A walker on the same controller is still stopped.
    CHECK_LT(walkEast(map, true), 300.0f);
}

TEST_CASE("a flyer pressed into the foot of a cave wall stays under the cave's sloped roof")
{
    // Goblinwatch's Blood Suckers followed the party into the rock: the steep floor at the foot of a wall lifted them
    // through the roof sloping down to it (faces 1174 and 1190), and nothing could hit them there.
    using namespace OpenYAMM::Tests;
    REQUIRE_MESSAGE(regressionMapLoaderLoaded(), regressionMapLoaderFailure());
    GameDataLoader data = regressionMapLoader().gameDataLoader;
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(regressionMapLoader().assetFileSystem, "6d01.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    const IndoorMapData &map = *loaded.indoorMapData;
    std::optional<MapDeltaData> delta = loaded.indoorMapDeltaData;
    std::optional<EventRuntimeState> events = loaded.eventRuntimeState;
    IndoorMovementController controller(map, &delta, &events);
    IndoorFaceGeometryCache geometryCache(map.faces.size());
    const IndoorFaceGeometryData *pRoof = geometryCache.geometryForFace(map, map.vertices, 1190);
    REQUIRE(pRoof != nullptr);
    REQUIRE_LT(pRoof->normal.z, 0.0f);

    const IndoorBodyDimensions body = {59, 109};
    IndoorMoveState state = controller.initializeStateFromEyePosition(6942.32f, 6828.65f, 226.17f + body.height, body);
    float highestOverRoof = 0.0f;
    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveFlyingActorMove(state, body, 520.951f, 733.901f, 1.0f / 128.0f);
        const bx::Vec3 &corner = pRoof->vertices.front();
        const float roofZ = corner.z - (pRoof->normal.x * (state.x - corner.x) + pRoof->normal.y * (state.y - corner.y))
            / pRoof->normal.z;
        highestOverRoof = std::max(highestOverRoof, state.footZ + body.height - roofZ);
    }
    CHECK_LT(highestOverRoof, 2.0f);
}

namespace
{
// MM9 terrain running on under a buried bridge deck (Ravensford's moat bridge, 2026-11-07): the terrain falls 1 in 4
// along x and stands 2 over the deck's top (28) at its end (x = 0); the deck is 41 thick, so the terrain meets its
// underside at x = 172.
IndoorMapData buriedDeck()
{
    IndoorMapData map;
    map.vertices = {
        {-400, -256, 130}, {800, -256, -170}, {800, 256, -170}, {-400, 256, 130},
        {0, -128, 28}, {600, -128, 28}, {600, 128, 28}, {0, 128, 28},
        {0, -128, -13}, {600, -128, -13}, {600, 128, -13}, {0, 128, -13}
    };
    const std::vector<std::pair<std::vector<uint16_t>, uint8_t>> faces = {
        {{0, 1, 2, 3}, 4},      // terrain
        {{4, 5, 6, 7}, 3},      // deck top
        {{11, 10, 9, 8}, 5},    // deck underside
        {{8, 4, 7, 11}, 1},     // buried end, facing -x
        {{9, 10, 6, 5}, 1},     // far end, facing +x
        {{8, 9, 5, 4}, 1},      // side, facing -y
        {{10, 11, 7, 6}, 1}     // side, facing +y
    };
    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    for (const auto &[vertexIndices, facetType] : faces)
    {
        const uint16_t faceId = static_cast<uint16_t>(map.faces.size());
        IndoorFace face;
        face.vertexIndices = vertexIndices;
        face.facetType = facetType;
        face.roomNumber = 1;
        map.faces.push_back(face);
        (facetType == 1 ? sector.wallFaceIds : facetType == 5 ? sector.ceilingFaceIds : sector.floorFaceIds)
            .push_back(faceId);
        sector.faceIds.push_back(faceId);
    }
    sector.minX = -400;
    sector.maxX = 800;
    sector.minY = -256;
    sector.maxY = 256;
    sector.minZ = -170;
    sector.maxZ = 1024;
    sector.nonBspFaceIds = sector.faceIds;
    sector.floorCount = static_cast<uint16_t>(sector.floorFaceIds.size());
    sector.wallCount = static_cast<uint16_t>(sector.wallFaceIds.size());
    sector.ceilingCount = static_cast<uint16_t>(sector.ceilingFaceIds.size());
    sector.faceCount = sector.nonBspFaceCount = static_cast<uint16_t>(sector.faceIds.size());
    return map;
}
}

TEST_CASE("the party walking down terrain onto a buried bridge deck stands on the deck")
{
    // The floor sampled at the feet kept the party on the terrain inside the deck until the terrain met the deck's
    // underside and trapped it. A floor under the centre within a step over the feet is stood on.
    const IndoorMapData map = buriedDeck();
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    IndoorMoveState state = controller.initializeStateFromEyePosition(-200.0f, 0.0f, 80.0f + body.height, body);
    REQUIRE(state.grounded);
    for (int step = 0; step < 50; ++step)
    {
        state = controller.resolveMove(state, body, 720.0f, 0.0f, false, 1.0f / 60.0f, nullptr, std::nullopt, true);
    }
    CHECK_GT(state.x, 350.0f);
    CHECK_EQ(state.footZ, doctest::Approx(28.0f));
}

TEST_CASE("monsters wedged against a tunnel's sloped side leave the crease and walk on")
{
    // Connecting Tunnels' Spectre Dagrells from a playthrough save (2026-11-11): after a fight, against the octagonal
    // tunnel's 51-degree lower sides, each stood with its centre a few units past the crease where the floor ends, its
    // feet under the slope there. Unsupported, it sat on the floor's edge with the slope against it: every move, and
    // every recovery trace at its own height, met that edge, and it never moved again. It recovers onto the floor.
    const std::filesystem::path directory = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/worlds/mm9/maps";
    const auto readBytes = [](const std::filesystem::path &path)
    {
        std::ifstream stream(path, std::ios::binary);
        REQUIRE(stream.good());
        return std::vector<uint8_t>{std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>()};
    };
    std::optional<IndoorMapData> map =
        IndoorMapDataLoader().loadFromBytes(readBytes(directory / "connectingtunnels.blv"));
    REQUIRE(map.has_value());
    const std::vector<uint8_t> sceneBytes = readBytes(directory / "connectingtunnels.scene.yml");
    std::string error;
    const std::optional<IndoorSceneData> scene =
        IndoorSceneYmlLoader().loadFromText(std::string(sceneBytes.begin(), sceneBytes.end()), error);
    REQUIRE_MESSAGE(scene.has_value(), error);
    std::optional<MapDeltaData> delta = MapDeltaData{};
    REQUIRE_MESSAGE(buildIndoorMapStateFromScene(*scene, *map, *delta, error), error);
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(*map, &delta, &events);
    const IndoorBodyDimensions body = {64.0f, 148.0f};
    const std::array<bx::Vec3, 2> starts = {{{4800.807f, -443.598f, -697.075f}, {4829.432f, -804.507f, -688.231f}}};

    for (const bx::Vec3 &start : starts)
    {
        for (bool pathActive : {true, false})
        {
            IndoorMoveState state = {};
            state.x = start.x;
            state.y = start.y;
            state.footZ = start.z;
            state.eyeHeight = body.height;
            state.sectorId = 20;
            state.eyeSectorId = 20;
            state.grounded = false;

            // Two seconds of pursuit west along the tunnel, toward the party, as the actor movement step runs it.
            for (int step = 0; step < 256; ++step)
            {
                state = controller.resolveMove(state, body, -1000.0f, 0.0f, false, 1.0f / 128.0f, nullptr,
                    std::nullopt, false, nullptr, false, false, 420.0f, 1.0f, false, false, pathActive, true, true,
                    IndoorActorGravityPerSecond);
            }

            CHECK_LT(state.x, start.x - 500.0f);
            CHECK(state.grounded);
        }
    }
}

namespace
{
// An arena floor (z 0) and a 256 by 256 trigger plate 4 over it at x 100..356, y -128..128. `solid`: the plate tops a
// block sunk 4 into the floor, with four sides (the Xeen studio's sunk plate, P4's test plate, D-174); else a bare
// invisible sheet (the MM9 converter's invisible trigger plates).
IndoorMapData arenaWithPlate(bool solid)
{
    IndoorMapData map;
    map.vertices = {
        {-600, -512, 0}, {900, -512, 0}, {900, 512, 0}, {-600, 512, 0},
        {100, -128, 4}, {356, -128, 4}, {356, 128, 4}, {100, 128, 4},
        {100, -128, -4}, {356, -128, -4}, {356, 128, -4}, {100, 128, -4}
    };
    IndoorFace floor;
    floor.vertexIndices = {0, 1, 2, 3};
    floor.facetType = 3;
    floor.roomNumber = 1;
    IndoorFace plate;
    plate.vertexIndices = {4, 5, 6, 7};
    plate.facetType = 3;
    plate.roomNumber = 1;
    plate.cogTriggered = 11;
    plate.attributes = faceAttributeBit(FaceAttribute::PressurePlate) | faceAttributeBit(FaceAttribute::TriggerByTouch)
        | (solid ? 0u : faceAttributeBit(FaceAttribute::Invisible));
    map.faces = {floor, plate};
    std::vector<uint16_t> walls;

    if (solid)
    {
        const std::array<std::array<uint16_t, 4>, 4> sides = {{
            {8, 9, 5, 4}, {9, 10, 6, 5}, {10, 11, 7, 6}, {11, 8, 4, 7}
        }};

        for (const std::array<uint16_t, 4> &corners : sides)
        {
            IndoorFace side;
            side.vertexIndices = {corners[0], corners[1], corners[2], corners[3]};
            side.facetType = 1;
            side.roomNumber = 1;
            walls.push_back(static_cast<uint16_t>(map.faces.size()));
            map.faces.push_back(side);
        }
    }

    map.sectors.resize(2);
    IndoorSector &sector = map.sectors[1];
    sector.minX = -600;
    sector.maxX = 900;
    sector.minY = -512;
    sector.maxY = 512;
    sector.minZ = -4;
    sector.maxZ = 512;
    sector.floorFaceIds = {0, 1};
    sector.wallFaceIds = walls;
    for (uint16_t faceId = 0; faceId < map.faces.size(); ++faceId)
    {
        sector.faceIds.push_back(faceId);
    }
    sector.nonBspFaceIds = sector.faceIds;
    sector.floorCount = static_cast<uint16_t>(sector.floorFaceIds.size());
    sector.wallCount = static_cast<uint16_t>(sector.wallFaceIds.size());
    sector.faceCount = sector.nonBspFaceCount = static_cast<uint16_t>(sector.faceIds.size());
    return map;
}

// Walks the party from 320 away towards the plate's middle at `yawDegrees` (0: from the west) and on past it; whether
// it ever stood on the plate (face 1), as the pressure plate's trigger reads it.
bool walkAcrossPlateStandsOnIt(const IndoorMapData &map, float yawDegrees)
{
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    controller.setSlopeRule(IndoorSlopeRule::Party);
    const IndoorBodyDimensions body = {};
    const float yaw = yawDegrees * 3.14159265f / 180.0f;
    const float directionX = std::cos(yaw);
    const float directionY = std::sin(yaw);
    IndoorMoveState state = controller.initializeStateFromEyePosition(
        228.0f - 320.0f * directionX, -320.0f * directionY, body.height, body);
    REQUIRE(state.grounded);
    bool stoodOnPlate = false;

    for (int step = 0; step < 192; ++step)
    {
        state = controller.resolveMove(state, body, 384.0f * directionX, 384.0f * directionY, false, 1.0f / 128.0f,
            nullptr, std::nullopt, true, nullptr, false, false, 480.0f, 0.0f, false, false, false, false, false,
            1280.0f);
        stoodOnPlate = stoodOnPlate || (state.grounded && state.supportFaceIndex == 1);
    }

    return stoodOnPlate;
}
}

TEST_CASE("a trigger plate sunk into the floor is stood on from every side; a bare trigger sheet is not")
{
    const IndoorMapData solid = arenaWithPlate(true);
    const IndoorMapData sheet = arenaWithPlate(false);
    IndoorFaceGeometryCache solidCache(solid.faces.size());
    IndoorFaceGeometryCache sheetCache(sheet.faces.size());
    const IndoorFaceGeometryData *pSolidTop = solidCache.geometryForFace(solid, solid.vertices, 1);
    const IndoorFaceGeometryData *pSide = solidCache.geometryForFace(solid, solid.vertices, 2);
    const IndoorFaceGeometryData *pFloor = solidCache.geometryForFace(solid, solid.vertices, 0);
    REQUIRE(pSolidTop != nullptr);
    REQUIRE(pSide != nullptr);
    REQUIRE(pFloor != nullptr);
    CHECK(indoorFaceRunsDownFromFloorEdge(*pSolidTop, *pSide));
    CHECK_FALSE(indoorFaceRunsDownFromFloorEdge(*pFloor, *pSide));
    CHECK_FALSE(indoorFaceRunsDownFromFloorEdge(*pSolidTop, *pFloor));

    // The arena floor runs on under the plate: a floor sample at the feet takes it, and the party used to walk on
    // inside the 4-high block without standing on its top (Xeen P4's test of Water fired only from some sides).
    for (float yawDegrees : {0.0f, 45.0f, 90.0f, 135.0f, 180.0f, 225.0f, 270.0f, 315.0f, 17.0f, 166.0f})
    {
        CAPTURE(yawDegrees);
        CHECK(walkAcrossPlateStandsOnIt(solid, yawDegrees));
        CHECK_FALSE(walkAcrossPlateStandsOnIt(sheet, yawDegrees));
    }
}

TEST_SUITE_END();

namespace
{
// D-208: a walker pressed into the corner between a wall (x 0, facing +x) and a wall fixture's round collider (radius
// 30, axis 12 off the wall at y 76.5, 128..168 up, a scon100 sconce) that its 60-radius, 202-high body touches.
// Returns how far it got in ten 0.1 s steps of a move `degreesIntoWall` off the wall's line toward the fixture.
float cornerEscapeDistance(float degreesIntoWall, bool actor)
{
    const IndoorMapData map = recoveryRoom();
    std::optional<MapDeltaData> delta = MapDeltaData{};
    std::optional<EventRuntimeState> events = EventRuntimeState{};
    IndoorMovementController controller(map, &delta, &events);
    const IndoorBodyDimensions body = {60.0f, 202.0f};
    controller.setDecorationColliders({{.sourceIndex = 0, .sectorId = 1, .x = 12.0f, .y = 76.5f, .z = 128.0f,
        .radius = 30.0f, .height = 40.0f}});
    const IndoorMoveState start = controller.initializeStateFromEyePosition(60.5f, 0.0f, body.height, body);
    REQUIRE(start.grounded);
    REQUIRE_EQ(start.sectorId, 1);
    const float angle = degreesIntoWall * 3.14159265f / 180.0f;
    const float velocityX = -std::sin(angle) * 300.0f;
    const float velocityY = std::cos(angle) * 300.0f;
    IndoorMoveState state = start;

    for (int step = 0; step < 10; ++step)
    {
        state = controller.resolveMove(state, body, velocityX, velocityY, false, 0.1f, nullptr,
            actor ? std::optional<size_t>(0) : std::nullopt, !actor, nullptr, false, false, 420.0f, 1.0f, false,
            actor, false, actor, actor, IndoorActorGravityPerSecond);
        REQUIRE_GE(state.x, 59.0f);
    }

    return std::hypot(state.x - start.x, state.y - start.y);
}
}

// D-208 (DD-26's Water Elemental against a sconce, DD-12's, XD-12's torches, a Cleric of the Sun at a shipped MM6
// torch): the slide along the fixture led into the wall and the slide along the wall back into the fixture, and the
// actor walked in place for good. An actor turns away from a decoration it meets (as in MM6-MM8) and walks out of the
// corner; the party keeps its slide.
TEST_CASE("an actor pressed into the corner of a wall and a wall fixture walks out of it")
{
    for (float degreesIntoWall : {35.0f, 45.0f, 60.0f, 75.0f, 85.0f})
    {
        CAPTURE(degreesIntoWall);
        CHECK_GE(cornerEscapeDistance(degreesIntoWall, true), 32.0f);
    }
}
