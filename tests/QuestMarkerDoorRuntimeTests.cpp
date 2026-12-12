#include <doctest/doctest.h>

#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/HouseDoors.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorWorldRuntime.h"

#include <cmath>
#include <filesystem>
#include <vector>

using namespace OpenYAMM::Game;

TEST_CASE("a house door marker stands at the door, not at decorations whose cog number matches its event")
{
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm7"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "7out04.odm"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.outdoorMapData);
    REQUIRE(loaded.localEventProgram);

    OutdoorWorldRuntime world;
    world.initialize(loaded.map, data.getMonsterTable(), data.getMonsterProjectileTable(), data.getObjectTable(),
        data.getSpellTable(), data.getItemTable(), nullptr, nullptr, data.getStandardItemEnchantTable(),
        data.getSpecialItemEnchantTable(), &data.getChestTable(), loaded.outdoorMapData,
        std::nullopt, std::nullopt, std::nullopt);
    world.bindEventPrograms(&loaded.localEventProgram, &loaded.globalEventProgram);

    // Event 56 enters the Green House (Anthony Green, a Discord report): one face of the house carries it, and a fruit
    // tree at (17536, -10496) has cog number 56 while its click runs event 256.
    constexpr uint16_t GreenHouseEventId = 56;
    float faceX = 0.0f;
    float faceY = 0.0f;
    size_t faceVertexCount = 0;

    for (const OutdoorBModel &bmodel : loaded.outdoorMapData->bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            if (face.cogTriggeredNumber != GreenHouseEventId)
            {
                continue;
            }

            for (const uint16_t vertexIndex : face.vertexIndices)
            {
                const bx::Vec3 vertex = outdoorBModelVertexToWorld(bmodel.vertices.at(vertexIndex));
                faceX += vertex.x;
                faceY += vertex.y;
                ++faceVertexCount;
            }
        }
    }

    REQUIRE(faceVertexCount > 0);
    faceX /= float(faceVertexCount);
    faceY /= float(faceVertexCount);

    const std::vector<GameplayHouseDoor> doors = world.houseDoors();
    const GameplayHouseDoor *pGreenHouse = nullptr;

    for (const GameplayHouseDoor &door : doors)
    {
        if (door.eventId == GreenHouseEventId)
        {
            pGreenHouse = &door;
        }
    }

    REQUIRE(pGreenHouse != nullptr);
    CHECK(pGreenHouse->houseId == 950);
    CHECK(pGreenHouse->x == doctest::Approx(faceX));
    CHECK(pGreenHouse->y == doctest::Approx(faceY));
    CHECK(std::hypot(pGreenHouse->x - 17536.0f, pGreenHouse->y + 10496.0f) > 2000.0f);
}
