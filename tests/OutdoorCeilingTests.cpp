#include "doctest/doctest.h"

#include "game/outdoor/OutdoorMapData.h"
#include "game/outdoor/OutdoorMovementDriver.h"

#include <algorithm>
#include <cmath>
#include <optional>

using namespace OpenYAMM::Game;

namespace
{
constexpr float StepSeconds = 1.0f / 128.0f;

// Ground that rises along x from the middle of the map, under one roof from nearX to farX whose underside runs from
// nearZ to farZ.
OutdoorMapData slopeUnderRoof(int risePerCell, int nearX, int farX, int nearZ, int farZ)
{
    OutdoorMapData map;
    map.heightMap.resize(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight);
    map.attributeMap.assign(map.heightMap.size(), 0);

    for (int y = 0; y < OutdoorMapData::TerrainHeight; ++y)
    {
        for (int x = 0; x < OutdoorMapData::TerrainWidth; ++x)
        {
            map.heightMap[y * OutdoorMapData::TerrainWidth + x] =
                uint8_t(std::clamp((x - 64) * risePerCell, 0, 255));
        }
    }

    OutdoorBModel roof;
    roof.vertices = {{nearX, -2048, nearZ}, {nearX, 2048, nearZ}, {farX, 2048, farZ}, {farX, -2048, farZ}};
    OutdoorBModelFace face;
    face.vertexIndices = {0, 1, 2, 3};
    face.polygonType = 6;
    const float run = float(farX - nearX);
    const float rise = float(farZ - nearZ);
    const float length = std::hypot(run, rise);
    face.planeNormalX = int(65536 * rise / length);
    face.planeNormalZ = int(-65536 * run / length);
    roof.faces.push_back(face);
    map.bmodels.push_back(roof);
    return map;
}

float walkedUphill(const OutdoorMapData &map, float x)
{
    OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
    OutdoorMoveState state = controller.initializeState(x, 100, 1000);
    const float startX = state.x;

    for (int step = 0; step < 256; ++step)
    {
        state = controller.resolveMove(state, 384, 0, 0, false, false, false, false, false, 480, 0, 4000, StepSeconds);
    }

    return state.x - startX;
}
}

TEST_CASE("a fall that ends at a low roof over rising ground hurts the party once")
{
    const OutdoorMapData map = slopeUnderRoof(8, 300, 1400, 320, 320);

    for (int x = 60; x <= 330; x += 15)
    {
        for (int drop = 600; drop <= 1500; drop += 75)
        {
            CAPTURE(x);
            CAPTURE(drop);
            OutdoorMovementDriver driver(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
            driver.initialize(float(x), 100, 0);
            driver.initialize(float(x), 100, driver.state().footZ + drop, true);
            driver.setRunning(false);
            OutdoorMovementInput input;
            input.forward = true;
            int hurt = 0;

            for (int frame = 0; frame < 240; ++frame)
            {
                driver.update(input, 1.0f / 60.0f);
                hurt += driver.consumePendingEffects().maxFallDamageDistance > 0.0f ? 1 : 0;
            }

            CHECK_LE(hurt, 1);
        }
    }
}

TEST_CASE("jumping or flying along a sloped ceiling does not hold the outdoor party in place")
{
    for (const int degrees : {15, 25, 35, 42})
    {
        for (const bool flying : {false, true})
        {
            CAPTURE(degrees);
            CAPTURE(flying);
            const int rise = int(2000 * std::tan(degrees * 3.14159265f / 180));
            const OutdoorMapData map = slopeUnderRoof(0, 0, 2000, 220, 220 + rise);
            OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
            OutdoorMoveState state = controller.initializeState(200, 0, 0);
            const float startY = state.y;

            for (int step = 0; step < 256; ++step)
            {
                const bool jump = !flying && step % 32 < 16;
                state = controller.resolveMove(
                    state, 0, 384, 0, jump, flying, false, flying, false, 512, 512, 4000, StepSeconds);
            }

            CHECK_GT(state.y, startY + 600);
        }
    }
}

TEST_CASE("a roof that leaves the outdoor party its headroom does not stop it on rising ground")
{
    // Parallel to the ground; the round head overlaps the roof by 2 units.
    CHECK_GT(walkedUphill(slopeUnderRoof(8, 300, 1300, 345, 845), 100), 700);
    // The low edge of a steep roof, 2 units above the head.
    CHECK_GT(walkedUphill(slopeUnderRoof(4, 300, 1300, 270, 1235), 100), 700);
    // A party that is already inside a roof can walk on where it gets no deeper.
    CHECK_GT(walkedUphill(slopeUnderRoof(8, 0, 4000, 185, 2185), 1003), 700);
}

TEST_CASE("the outdoor party slides along a low ceiling over rising ground")
{
    const OutdoorMapData map = slopeUnderRoof(8, 0, 1400, 330, 330);

    for (const int degreesUphill : {5, 45})
    {
        CAPTURE(degreesUphill);
        OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);
        OutdoorMoveState state = controller.initializeState(200, -400, 0);

        // Up to where the ceiling stops it, then at an angle.
        for (int step = 0; step < 128; ++step)
        {
            state = controller.resolveMove(
                state, 384, 0, 0, false, false, false, false, false, 480, 0, 4000, StepSeconds);
        }

        const float startX = state.x;
        const float startY = state.y;
        const float angle = degreesUphill * 3.14159265f / 180;

        for (int step = 0; step < 256; ++step)
        {
            state = controller.resolveMove(state, 384 * std::sin(angle), 384 * std::cos(angle), 0, false, false, false,
                false, false, 480, 0, 4000, StepSeconds);
        }

        CHECK_LT(state.x, startX + 10);
        CHECK_GT(state.y, startY + 500);
    }
}

TEST_CASE("an outdoor party that starts inside a ceiling is not held there")
{
    // Its head is some 60 units into the roof, and the rising ground takes it deeper, up to the roof's far edge.
    CHECK_GT(walkedUphill(slopeUnderRoof(8, 0, 600, 330, 330), 400), 100);
}

TEST_CASE("sliding along a low ceiling does not take the outdoor party through a wall")
{
    constexpr int WallX = 210;
    constexpr int WallHalfLength = 1500;

    for (int wallDegrees = 5; wallDegrees < 180; wallDegrees += 10)
    {
        // A tall wall that crosses the line where the rising ground meets the roof.
        const float wallAngle = wallDegrees * 3.14159265f / 180;
        const float alongX = std::cos(wallAngle);
        const float alongY = std::sin(wallAngle);
        const int offsetX = int(alongX * WallHalfLength);
        const int offsetY = int(alongY * WallHalfLength);

        for (const int side : {-1, 1})
        {
            const float normalX = -alongY * side;
            const float normalY = alongX * side;
            OutdoorMapData map = slopeUnderRoof(8, 0, 1400, 330, 330);
            OutdoorBModel wall;
            wall.vertices = {{WallX - offsetX, -offsetY, -100}, {WallX + offsetX, offsetY, -100},
                {WallX + offsetX, offsetY, 1500}, {WallX - offsetX, -offsetY, 1500}};
            OutdoorBModelFace face;
            face.vertexIndices = {0, 1, 2, 3};
            face.polygonType = 1;
            face.planeNormalX = int(65536 * normalX);
            face.planeNormalY = int(65536 * normalY);
            wall.faces.push_back(face);
            map.bmodels.push_back(wall);
            const OutdoorMovementController controller(map, std::nullopt, std::nullopt, std::nullopt, std::nullopt);

            for (int moveDegrees = 0; moveDegrees < 360; moveDegrees += 15)
            {
                CAPTURE(wallDegrees);
                CAPTURE(side);
                CAPTURE(moveDegrees);
                const float moveAngle = moveDegrees * 3.14159265f / 180;
                OutdoorMoveState state = controller.initializeState(WallX + normalX * 45, normalY * 45, 0);
                float nearest = 45;

                for (int step = 0; step < 384; ++step)
                {
                    state = controller.resolveMove(state, 384 * std::cos(moveAngle), 384 * std::sin(moveAngle), 0,
                        false, false, false, false, false, 480, 0, 4000, StepSeconds);
                    nearest = std::min(nearest, (state.x - WallX) * normalX + state.y * normalY);
                }

                CHECK_GT(nearest, 0);
            }
        }
    }
}
