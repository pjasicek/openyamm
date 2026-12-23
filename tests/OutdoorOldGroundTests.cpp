#include "game/maps/MapLayoutIdentity.h"
#include "game/maps/OutdoorSceneYml.h"
#include "game/maps/SceneOverlayOperations.h"
#include "game/outdoor/OutdoorGeometryUtils.h"
#include "game/outdoor/OutdoorOldGround.h"

#include <doctest/doctest.h>

#include <algorithm>

using namespace OpenYAMM::Game;

namespace
{
// Flat ground at 320 that had a spike of 1600 at the map's middle and a pit of 0 four cells east of it.
OutdoorMapData smoothedMap()
{
    OutdoorMapData map;
    const size_t count = size_t(map.terrainSide) * size_t(map.terrainSide);
    map.heightMap.assign(count, 10);
    map.oldHeightMap = map.heightMap;
    const size_t middle = size_t(map.terrainSide / 2) * size_t(map.terrainSide) + size_t(map.terrainSide / 2);
    map.oldHeightMap[middle] = 50;
    map.oldHeightMap[middle + 4] = 0;
    return map;
}

constexpr float PitX = 4.0f * 512.0f;
}

TEST_CASE("something saved on ground that was smoothed since stands on the new ground")
{
    const OutdoorMapData map = smoothedMap();
    REQUIRE_EQ(sampleOutdoorTerrainHeight(map, map.oldHeightMap, 0.0f, 0.0f), 1600.0f);
    REQUIRE_EQ(sampleOutdoorTerrainHeight(map, 0.0f, 0.0f), 320.0f);

    CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 1600.0f), 320.0f);
    CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 1630.0f), 320.0f);    // on the drawn ground
    CHECK_EQ(heightOnNewGround(map, PitX, 0.0f, 0.0f), 320.0f);

    SUBCASE("again changes nothing, so a state from after the change stays as it is")
    {
        CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 320.0f), 320.0f);
        CHECK_EQ(heightOnNewGround(map, PitX, 0.0f, 320.0f), 320.0f);
    }
    SUBCASE("what is in the air stays there, unless the ground rose over it")
    {
        CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 2400.0f), 2400.0f);
        CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 1610.0f, true), 1610.0f);
        CHECK_EQ(heightOnNewGround(map, PitX, 0.0f, 200.0f, true), 320.0f);
        CHECK_EQ(heightOnNewGround(map, PitX, 0.0f, 500.0f, true), 500.0f);
    }
    SUBCASE("ground that did not change moves nothing, nor what was kept far under the old ground")
    {
        CHECK_EQ(heightOnNewGround(map, 8192.0f, 8192.0f, 300.0f), 300.0f);
        CHECK_EQ(heightOnNewGround(map, 0.0f, 0.0f, 900.0f), 900.0f);
    }
    SUBCASE("a map without old heights moves nothing")
    {
        OutdoorMapData plain = map;
        plain.oldHeightMap.clear();
        CHECK_EQ(heightOnNewGround(plain, 0.0f, 0.0f, 1600.0f), 1600.0f);
    }
}

TEST_CASE("a saved outdoor state's actors, homes, items and party move to the new ground")
{
    const OutdoorMapData map = smoothedMap();
    OutdoorWorldRuntime::Snapshot snapshot;
    snapshot.mapActors.resize(3);

    for (OutdoorWorldRuntime::MapActorState &actor : snapshot.mapActors)
    {
        actor.preciseZ = actor.homePreciseZ = 1600.0f;
        actor.z = actor.homeZ = 1600;
        actor.movementState.footZ = actor.movementState.fallStartZ = 1601.0f;
    }

    snapshot.mapActors[1].canFly = true;
    snapshot.mapActors[2].canFly = true;
    snapshot.mapActors[2].isDead = true;
    snapshot.worldItems.resize(1);
    snapshot.worldItems[0].x = PitX;
    moveToNewGround(map, snapshot);
    CHECK_EQ(snapshot.mapActors[0].preciseZ, 320.0f);
    CHECK_EQ(snapshot.mapActors[0].z, 320);
    CHECK_EQ(snapshot.mapActors[0].movementState.footZ, 321.0f);
    CHECK_EQ(snapshot.mapActors[0].movementState.fallStartZ, 321.0f);
    CHECK_EQ(snapshot.mapActors[0].homePreciseZ, 320.0f);
    CHECK_EQ(snapshot.mapActors[0].homeZ, 320);
    CHECK_EQ(snapshot.mapActors[1].preciseZ, 1600.0f);
    CHECK_EQ(snapshot.mapActors[1].movementState.footZ, 1601.0f);
    CHECK_EQ(snapshot.mapActors[2].preciseZ, 320.0f);
    CHECK_EQ(snapshot.worldItems[0].z, 320.0f);

    OutdoorPartyRuntime::Snapshot party;
    party.movementState.footZ = 1600.0f;
    party.movementState.fallStartZ = 1600.0f;
    moveToNewGround(map, party);
    CHECK_EQ(party.movementState.footZ, 320.0f);
    CHECK_EQ(party.movementState.fallStartZ, 320.0f);

    party.movementState.footZ = 1610.0f;
    party.partyMovementState.flying = true;
    moveToNewGround(map, party);
    CHECK_EQ(party.movementState.footZ, 1610.0f);
}

TEST_CASE("the old heights file holds the side and one byte per vertex")
{
    std::string error;
    std::vector<uint8_t> bytes = {'O', 'Y', 'O', 'H', 1, 0, 0, 0, 2, 0, 0, 0, 5, 6, 7, 8};
    const std::optional<std::vector<uint8_t>> heights = parseOldTerrainHeights(bytes, 2, error);
    REQUIRE(heights);
    CHECK_EQ(*heights, std::vector<uint8_t>{5, 6, 7, 8});
    CHECK_FALSE(parseOldTerrainHeights(bytes, 3, error));
    bytes[0] = 'X';
    CHECK_FALSE(parseOldTerrainHeights(bytes, 2, error));
    CHECK_FALSE(parseOldTerrainHeights({}, 2, error));
}

TEST_CASE("placements moved with their ground keep the saved map identity and are found by their old height")
{
    OutdoorMapData map = smoothedMap();
    map.entities.resize(1);
    map.entities[0].z = 1600;
    map.spawns.resize(1);
    map.spawns[0].z = 1600;
    map.spawns[0].typeId = 3;
    const uint64_t before = computeOutdoorMapLayoutIdentity(map, std::nullopt);
    map.entities[0].z = 320;
    map.spawns[0].z = 320;
    CHECK_NE(computeOutdoorMapLayoutIdentity(map, std::nullopt), before);
    map.entities[0].layoutZ = 1600;
    map.spawns[0].layoutZ = 1600;
    CHECK_EQ(computeOutdoorMapLayoutIdentity(map, std::nullopt), before);

    for (const char *pPosition : {"1600", "320"})
    {
        std::vector<OutdoorSceneSpawn> spawns(1);
        spawns[0].spawn = map.spawns[0];
        std::string error;
        const YAML::Node removals = YAML::Load(std::string("[{position: [0, 0, ") + pPosition + "]}]");
        CHECK_MESSAGE(applySceneSpawnRemovals(removals, spawns, error), error);
        CHECK_EQ(spawns[0].spawn.typeId, 0);
    }
}

TEST_CASE("a content mod's object set by hand moves with the smoothed ground it stood on")
{
    CHECK(placedHeightOnNewGround(100, 100, 196) == 196);
    CHECK(placedHeightOnNewGround(112, 100, 4) == 16);
    // Set for the new ground by a newer mod, on a roof, or where nothing changed.
    CHECK(placedHeightOnNewGround(196, 100, 196) == 196);
    CHECK(placedHeightOnNewGround(400, 100, 196) == 400);
    CHECK(placedHeightOnNewGround(100, 100, 100) == 100);
}
