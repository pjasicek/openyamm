#include "game/maps/MapLayoutIdentity.h"
#include "game/maps/MapStateCarryOver.h"
#include "game/maps/SaveGame.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <optional>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
IndoorMapData smallIndoorMap()
{
    IndoorMapData map;
    map.vertices = {{0, 0, 0}, {512, 0, 0}, {512, 512, 0}, {0, 512, 0}, {0, 0, 256}, {512, 0, 256}};
    IndoorFace floor;
    floor.vertexIndices = {0, 1, 2, 3};
    floor.textureName = "floor01";
    IndoorFace wall;
    wall.vertexIndices = {0, 1, 5, 4};
    wall.cogNumber = 7;
    wall.textureName = "wall01";
    map.faces = {floor, wall};
    map.sectors.resize(2);
    IndoorEntity torch;
    torch.decorationListId = 12;
    torch.x = 100;
    torch.y = 100;
    map.entities = {torch};
    IndoorLight light;
    light.radius = 256;
    map.lights = {light};
    return map;
}

MapDeltaData smallIndoorState()
{
    MapDeltaData state;
    MapDeltaDoor gate;
    gate.doorId = 3;
    gate.directionZ = 65536;
    gate.moveLength = 256;
    gate.vertexIds = {4, 5};
    gate.faceIds = {1};
    state.doorSlotCount = 1;
    state.doors = {gate};
    state.chests.resize(2);
    state.actors.resize(4);
    return state;
}

OutdoorMapData smallOutdoorMap()
{
    OutdoorMapData map;
    map.heightMap.assign(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight, 10);
    OutdoorBModel house;
    house.vertices = {{0, 0, 0}, {256, 0, 0}, {256, 256, 0}, {0, 256, 256}};
    OutdoorBModelFace face;
    face.vertexIndices = {0, 1, 2, 3};
    face.textureName = "roof01";
    house.faces = {face};
    map.bmodels = {house};
    return map;
}

std::optional<GameSaveData> roundTrip(const GameSaveData &save, std::string &error)
{
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_map_layout_" + std::to_string(ticks) + ".oysav");
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    return restored;
}
}

TEST_CASE("Doomfall density changes a map's layout identity indoors and outdoors")
{
    MapDeltaData state = smallIndoorState();
    const uint64_t indoor = computeIndoorMapLayoutIdentity(smallIndoorMap(), state);
    const uint64_t outdoor = computeOutdoorMapLayoutIdentity(smallOutdoorMap(), state);
    state.doomfallDensity = 2;
    CHECK_NE(indoor, computeIndoorMapLayoutIdentity(smallIndoorMap(), state));
    CHECK_NE(outdoor, computeOutdoorMapLayoutIdentity(smallOutdoorMap(), state));
    state.doomfallDensity = 0;
    CHECK_EQ(indoor, computeIndoorMapLayoutIdentity(smallIndoorMap(), state));
    CHECK_EQ(outdoor, computeOutdoorMapLayoutIdentity(smallOutdoorMap(), state));
}

TEST_CASE("an indoor map's layout identity follows its geometry and doors, not its textures or lights")
{
    const IndoorMapData map = smallIndoorMap();
    const std::optional<MapDeltaData> state = smallIndoorState();
    const uint64_t identity = computeIndoorMapLayoutIdentity(map, state);
    CHECK_NE(identity, 0u);
    CHECK_EQ(computeIndoorMapLayoutIdentity(smallIndoorMap(), smallIndoorState()), identity);

    SUBCASE("unchanged by texture names, lights and actor stats")
    {
        IndoorMapData retextured = map;
        retextured.faces[0].textureName = "floor02";
        retextured.lights[0].radius = 1024;
        std::optional<MapDeltaData> restatted = state;
        restatted->actors[0].hp = 999;
        restatted->actors[0].monsterId = 40;
        CHECK_EQ(computeIndoorMapLayoutIdentity(retextured, restatted), identity);
    }
    SUBCASE("a moved vertex")
    {
        IndoorMapData moved = map;
        moved.vertices[2].x += 1;
        CHECK_NE(computeIndoorMapLayoutIdentity(moved, state), identity);
    }
    SUBCASE("a vertex more (the reconverted Anskram Keep)")
    {
        IndoorMapData grown = map;
        grown.vertices.push_back({0, 512, 256});
        CHECK_NE(computeIndoorMapLayoutIdentity(grown, state), identity);
    }
    SUBCASE("a face's vertex list or event")
    {
        IndoorMapData rewired = map;
        rewired.faces[1].vertexIndices = {1, 2, 5, 4};
        CHECK_NE(computeIndoorMapLayoutIdentity(rewired, state), identity);
        IndoorMapData reevented = map;
        reevented.faces[1].cogNumber = 8;
        CHECK_NE(computeIndoorMapLayoutIdentity(reevented, state), identity);
    }
    SUBCASE("a door's vertices, travel or count")
    {
        std::optional<MapDeltaData> door = state;
        door->doors[0].vertexIds = {4};
        CHECK_NE(computeIndoorMapLayoutIdentity(map, door), identity);
        door = state;
        door->doors[0].moveLength = 512;
        CHECK_NE(computeIndoorMapLayoutIdentity(map, door), identity);
        door = state;
        door->doors.push_back(door->doors[0]);
        CHECK_NE(computeIndoorMapLayoutIdentity(map, door), identity);
    }
    SUBCASE("the chest, actor and decoration counts")
    {
        std::optional<MapDeltaData> chests = state;
        chests->chests.resize(3);
        CHECK_NE(computeIndoorMapLayoutIdentity(map, chests), identity);
        std::optional<MapDeltaData> actors = state;
        actors->actors.resize(5);
        CHECK_NE(computeIndoorMapLayoutIdentity(map, actors), identity);
        IndoorMapData decorated = map;
        decorated.entities.push_back(decorated.entities[0]);
        CHECK_NE(computeIndoorMapLayoutIdentity(decorated, state), identity);
    }
}

TEST_CASE("an outdoor map's layout identity follows its models, not its terrain heights")
{
    const OutdoorMapData map = smallOutdoorMap();
    const std::optional<MapDeltaData> state = MapDeltaData{};
    const uint64_t identity = computeOutdoorMapLayoutIdentity(map, state);
    CHECK_NE(identity, 0u);
    CHECK_NE(identity, computeIndoorMapLayoutIdentity(IndoorMapData{}, state));

    OutdoorMapData reshaped = map;
    reshaped.heightMap[100] = 50;
    reshaped.bmodels[0].faces[0].textureName = "roof02";
    CHECK_EQ(computeOutdoorMapLayoutIdentity(reshaped, state), identity);

    OutdoorMapData rebuilt = map;
    rebuilt.bmodels[0].vertices[3].z = 300;
    CHECK_NE(computeOutdoorMapLayoutIdentity(rebuilt, state), identity);

    std::optional<MapDeltaData> chests = state;
    chests->chests.resize(1);
    CHECK_NE(computeOutdoorMapLayoutIdentity(map, chests), identity);
}

TEST_CASE("a saved map state is kept only on its own layout; older saves keep only MM6-MM8 maps")
{
    CHECK_EQ(judgeSavedMapState(42, 42, "mm9"), SavedMapStateVerdict::Keep);
    CHECK_EQ(judgeSavedMapState(42, 43, "mm8"), SavedMapStateVerdict::ResetChanged);
    CHECK_EQ(judgeSavedMapState(0, 43, "mm6"), SavedMapStateVerdict::Keep);
    CHECK_EQ(judgeSavedMapState(0, 43, " MM7 "), SavedMapStateVerdict::Keep);
    CHECK_EQ(judgeSavedMapState(0, 43, "mm8"), SavedMapStateVerdict::Keep);
    CHECK_EQ(judgeSavedMapState(0, 43, "mm9"), SavedMapStateVerdict::ResetUnknown);
    CHECK_EQ(judgeSavedMapState(0, 43, "hesper"), SavedMapStateVerdict::ResetUnknown);
    CHECK_EQ(judgeSavedMapState(0, 43, "xeen"), SavedMapStateVerdict::ResetUnknown);
    CHECK_EQ(judgeSavedMapState(7, 7, "xeen"), SavedMapStateVerdict::Keep);
}

TEST_CASE("an outdoor state is kept when its map only gained buildings after its last (the Arcane guilds of 3.12)")
{
    const OutdoorMapData outdoor = smallOutdoorMap();
    const std::optional<MapDeltaData> state = MapDeltaData{};
    const uint64_t saved = computeOutdoorMapLayoutIdentity(outdoor, state);
    const size_t savedFaces = outdoor.bmodels[0].faces.size();

    OutdoorMapData grown = outdoor;
    grown.bmodels.push_back(grown.bmodels[0]);
    grown.bmodels[1].vertices[0].x = 4096;
    grown.bmodels.push_back(grown.bmodels[1]);
    grown.bmodels[2].faces.push_back(grown.bmodels[2].faces[0]);
    REQUIRE_NE(computeOutdoorMapLayoutIdentity(grown, state), saved);
    CHECK_EQ(computeOutdoorMapLayoutIdentity(grown, state, 1), saved);
    CHECK(outdoorMapOnlyGainedBModels(saved, savedFaces, grown, state));
    // A state whose face attributes stop short of its map's faces is found too.
    OutdoorMapData twoFaces = outdoor;
    twoFaces.bmodels[0].faces.push_back(twoFaces.bmodels[0].faces[0]);
    OutdoorMapData twoFacesGrown = twoFaces;
    twoFacesGrown.bmodels.push_back(grown.bmodels[1]);
    CHECK(outdoorMapOnlyGainedBModels(computeOutdoorMapLayoutIdentity(twoFaces, state), 1, twoFacesGrown, state));

    // The map's scripts change its faces' hint bits after its identity is computed: the attributes as loaded stand in.
    std::vector<uint32_t> loaded;

    for (const OutdoorBModel &bmodel : grown.bmodels)
    {
        for (const OutdoorBModelFace &face : bmodel.faces)
        {
            loaded.push_back(face.attributes);
        }
    }

    OutdoorMapData normalized = grown;
    normalized.bmodels[0].faces[0].attributes ^= 0x1000;
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, savedFaces, normalized, state));
    CHECK(outdoorMapOnlyGainedBModels(saved, savedFaces, normalized, state, loaded));

    // The other way round, a state with the buildings on a map without them, is not.
    CHECK_FALSE(outdoorMapOnlyGainedBModels(computeOutdoorMapLayoutIdentity(grown, state), 3, outdoor, state));
    // Nor one without identity or face attributes.
    CHECK_FALSE(outdoorMapOnlyGainedBModels(0, savedFaces, grown, state));
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, 0, grown, state));

    // Anything else changed with them is a rebuild: a building before the last, a face's flags or event, a chest.
    OutdoorMapData inserted = outdoor;
    inserted.bmodels.insert(inserted.bmodels.begin(), grown.bmodels[1]);
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, savedFaces, inserted, state));
    OutdoorMapData reflagged = grown;
    reflagged.bmodels[0].faces[0].attributes |= 0x2000000;
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, savedFaces, reflagged, state));
    OutdoorMapData renumbered = grown;
    renumbered.bmodels[0].faces[0].cogNumber = 9;
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, savedFaces, renumbered, state));
    std::optional<MapDeltaData> chests = state;
    chests->chests.resize(1);
    CHECK_FALSE(outdoorMapOnlyGainedBModels(saved, savedFaces, grown, chests));
}

TEST_CASE("revealed automap lines are found again by their end points")
{
    IndoorMapData map = smallIndoorMap();
    IndoorOutline bottom;
    bottom.vertex1Id = 0;
    bottom.vertex2Id = 1;
    IndoorOutline right;
    right.vertex1Id = 1;
    right.vertex2Id = 2;
    IndoorOutline top;
    top.vertex1Id = 2;
    top.vertex2Id = 3;
    map.outlines = {bottom, right, top};
    // Lines 0 and 2 revealed: the first outline is a byte's highest bit.
    const std::vector<uint64_t> keys = revealedIndoorOutlineKeys(map, {0xa0});
    CHECK_EQ(keys.size(), 2u);

    // The rebuilt map: vertices renumbered, the lines in another order and one more.
    IndoorMapData rebuilt;
    rebuilt.vertices = {{0, 512, 0}, {512, 512, 0}, {512, 0, 0}, {0, 0, 0}, {0, 0, 256}};
    IndoorOutline rebuiltTop;
    rebuiltTop.vertex1Id = 0;
    rebuiltTop.vertex2Id = 1;
    IndoorOutline rebuiltBottom;
    rebuiltBottom.vertex1Id = 2;
    rebuiltBottom.vertex2Id = 3;
    IndoorOutline rebuiltRight;
    rebuiltRight.vertex1Id = 2;
    rebuiltRight.vertex2Id = 1;
    IndoorOutline rebuiltPost;
    rebuiltPost.vertex1Id = 3;
    rebuiltPost.vertex2Id = 4;
    rebuilt.outlines = {rebuiltRight, rebuiltPost, rebuiltTop, rebuiltBottom};
    std::vector<uint8_t> visible;
    revealIndoorOutlinesByKeys(rebuilt, keys, visible);
    CHECK_EQ(visible, std::vector<uint8_t>{0x30});
}

TEST_CASE("killed monsters are found on the rebuilt map by monster and home")
{
    SUBCASE("placed monsters: the same monster, the nearest")
    {
        const std::vector<MapActorHome> previous = {{40, 0.0f, 0.0f, 0.0f}, {40, 1000.0f, 0.0f, 0.0f},
            {12, 0.0f, 0.0f, 0.0f}, {12, 2000.0f, 0.0f, 0.0f}};
        const std::vector<bool> killed = {true, true, true, false};
        const std::vector<MapActorHome> living = {{40, 1010.0f, 0.0f, 0.0f}, {12, 3000.0f, 0.0f, 0.0f},
            {40, 5.0f, 0.0f, 0.0f}, {40, 20.0f, 0.0f, 0.0f}, {12, 2000.0f, 0.0f, 0.0f}};
        const std::vector<MapKillMatch> matches = matchKilledMapActors(previous, killed, living, 512.0f);
        REQUIRE_EQ(matches.size(), 2u);
        CHECK_EQ(matches[0].livingIndex, 2u);
        CHECK_EQ(matches[0].previousIndex, std::optional<size_t>(0));
        CHECK_EQ(matches[1].livingIndex, 0u);
        CHECK_EQ(matches[1].previousIndex, std::optional<size_t>(1));
    }
    SUBCASE("spawn points: another level matches, a cleared one stays clear whatever count it rolled")
    {
        // A cleared spawn point near the origin (two killed), a living one at 4000.
        const std::vector<MapActorHome> previous = {{40, 0.0f, 0.0f, 0.0f, true}, {40, 100.0f, 0.0f, 0.0f, true},
            {12, 4000.0f, 0.0f, 0.0f, true}};
        const std::vector<bool> killed = {true, true, false};
        const std::vector<MapActorHome> living = {{41, 20.0f, 0.0f, 0.0f, true}, {42, 80.0f, 0.0f, 0.0f, true},
            {41, 150.0f, 0.0f, 0.0f, true}, {13, 4050.0f, 0.0f, 0.0f, true}, {40, 30.0f, 0.0f, 0.0f}};
        const std::vector<MapKillMatch> matches = matchKilledMapActors(previous, killed, living, 512.0f);
        REQUIRE_EQ(matches.size(), 3u);
        CHECK_EQ(matches[0].livingIndex, 0u);
        CHECK_EQ(matches[0].previousIndex, std::optional<size_t>(0));
        CHECK_EQ(matches[1].livingIndex, 1u);
        CHECK_EQ(matches[1].previousIndex, std::optional<size_t>(1));
        // The third of the cleared spawn point dies without a corpse of its own; the placed monster 40 and the
        // living spawn point's stay.
        CHECK_EQ(matches[2].livingIndex, 2u);
        CHECK_FALSE(matches[2].previousIndex.has_value());
    }
}

TEST_CASE("a save keeps each map state's layout identity")
{
    GameSaveData save;
    save.currentSceneKind = SceneKind::Indoor;
    save.mapFileName = "d01.blv";
    save.hasIndoorSceneState = true;
    save.indoorScene.mapLayoutIdentity = 0x1234;
    save.indoorSceneStates["d01.blv"].mapLayoutIdentity = 0x1234;
    save.indoorSceneStates["d02.blv"].mapLayoutIdentity = 0x5678;
    save.outdoorWorldStates["out01.odm"].mapLayoutIdentity = 0x9abc;
    save.indoorSceneStates["d02.blv"].revealedOutlineKeys = {5, 9};
    save.indoorSceneStates["d02.blv"].placedActorCount = 41;
    std::string error;
    const std::optional<GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->indoorScene.mapLayoutIdentity, 0x1234u);
    CHECK_EQ(restored->indoorSceneStates.at("d01.blv").mapLayoutIdentity, 0x1234u);
    CHECK_EQ(restored->indoorSceneStates.at("d02.blv").mapLayoutIdentity, 0x5678u);
    CHECK_EQ(restored->outdoorWorldStates.at("out01.odm").mapLayoutIdentity, 0x9abcu);
    const IndoorSceneRuntime::Snapshot &indoor = restored->indoorSceneStates.at("d02.blv");
    CHECK_EQ(indoor.revealedOutlineKeys, std::vector<uint64_t>{5, 9});
    CHECK_EQ(indoor.placedActorCount, 41u);
    CHECK_EQ(restored->indoorSceneStates.at("d01.blv").placedActorCount,
        IndoorSceneRuntime::Snapshot::UnknownPlacedActorCount);
}

TEST_CASE("a save keeps the indoor party's swim memory, so a load in the water swims on as before")
{
    // Found by the MM9 playthrough's save-and-load run (2026-11-08): a party wading on the Dark Passageway's sunken
    // bridge had never been under water; the load guessed it had, so its jump held it at the surface under the rail.
    GameSaveData save;
    save.currentSceneKind = SceneKind::Indoor;
    save.mapFileName = "d01.blv";
    save.hasIndoorSceneState = true;
    save.indoorScene.partyRuntime.swimMemory = IndoorSwimMemory{.wasSubmerged = false, .surfaceJump = true};
    std::string error;
    const std::optional<GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE(restored->indoorScene.partyRuntime.swimMemory.has_value());
    CHECK_FALSE(restored->indoorScene.partyRuntime.swimMemory->wasSubmerged);
    CHECK(restored->indoorScene.partyRuntime.swimMemory->surfaceJump);
}
