// The map finishing checks (core/Audit.h auditFinishing; devdocs/modding/MAP_FINISHING.md): each rule on a small map
// built here, once where it must fire and once where it must not.
#include "core/Audit.h"
#include "core/Reachability.h"

#include "game/outdoor/OutdoorGeometryUtils.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <cmath>
#include <map>
#include <string>
#include <vector>

using namespace OpenYAMM::Studio;
namespace Game = OpenYAMM::Game;

namespace
{
// Rows 1-6 (list ids 0-5): a barrel, a brazier, a statue, a rock, a flower (no collision) and a standing torch.
const std::string FinishTable = "Decoration Data\n#\tInternalName\tHint\tType\tRadius\tHeight\tLightRadius\tLightRed\t"
    "LightGreen\tLightBlue\tSoundId\tFlags\tSpriteId\n"
    "1\tbigbarel\tbarrel\t0\t30\t40\t0\t0\t0\t0\t0\t0\t100\n"
    "2\tbrzier00\tbrazier\t0\t30\t64\t256\t0\t0\t0\t0\t0\t101\n"
    "3\tstatue\tStatue\t0\t40\t160\t0\t0\t0\t0\t0\t0\t102\n"
    "4\trock01\trock\t0\t40\t60\t0\t0\t0\t0\t0\t0\t103\n"
    "5\tflower03\tflower\t0\t0\t40\t0\t0\t0\t0\t0\t0\t104\n"
    "6\tdec06\ttorch\t0\t16\t180\t128\t0\t0\t0\t0\t0\t105\n";

const char *const FinishNames[] = {"bigbarel", "brzier00", "statue", "rock01", "flower03", "dec06"};

// A room (x 0-2000, y 0-1600) with a doorway (a portal) in its west wall at y 700-900 and a corridor 200 wide leaving
// its east wall (x 2000-3500, y 700-900); one floor at 0, walls 256 high.
LoadedMap corridorMap()
{
    LoadedMap map;
    map.world = "mm7";
    map.indoor = Game::IndoorMapData();
    Game::IndoorMapData &indoor = *map.indoor;
    const auto face = [&indoor](const std::vector<Game::IndoorVertex> &points, bool portal, bool floor)
    {
        Game::IndoorFace added;

        for (const Game::IndoorVertex &point : points)
        {
            added.vertexIndices.push_back(static_cast<uint16_t>(indoor.vertices.size()));
            indoor.vertices.push_back(point);
        }

        added.isPortal = portal;
        added.textureName = floor ? "floor" : "wall";

        if (floor)
        {
            added.planeNormal = std::array<int32_t, 3>{0, 0, 65536};
        }

        indoor.faces.push_back(added);
    };
    const auto wall = [&face](int x0, int y0, int x1, int y1, bool portal = false)
    {
        face({{x0, y0, 0}, {x1, y1, 0}, {x1, y1, 256}, {x0, y0, 256}}, portal, false);
    };
    face({{0, 0, 0}, {2000, 0, 0}, {2000, 1600, 0}, {0, 1600, 0}}, false, true);
    face({{2000, 700, 0}, {3500, 700, 0}, {3500, 900, 0}, {2000, 900, 0}}, false, true);
    wall(0, 0, 2000, 0);
    wall(2000, 0, 2000, 700);
    wall(2000, 900, 2000, 1600);
    wall(2000, 1600, 0, 1600);
    wall(0, 1600, 0, 900);
    wall(0, 700, 0, 0);
    wall(0, 900, 0, 700, true);
    wall(2000, 700, 3500, 700);
    wall(3500, 900, 2000, 900);
    wall(3500, 700, 3500, 900);
    return map;
}

Game::IndoorEntity indoorDecoration(uint16_t listId, int x, int y, int z = 0)
{
    Game::IndoorEntity placed;
    placed.decorationListId = listId;
    placed.name = FinishNames[listId];
    placed.x = x;
    placed.y = y;
    placed.z = z;
    return placed;
}

Game::OutdoorEntity outdoorDecoration(uint16_t listId, int x, int y, int z = 0)
{
    Game::OutdoorEntity placed;
    placed.decorationListId = listId;
    placed.name = FinishNames[listId];
    placed.x = x;
    placed.y = y;
    placed.z = z;
    return placed;
}

// Flat land at 0, rising steeply (640 a cell) east of grid column 70 (x 3072).
LoadedMap landMap()
{
    LoadedMap map;
    map.world = "mm7";
    map.outdoor = Game::OutdoorMapData();
    map.outdoor->heightMap.assign(128 * 128, 0);
    map.outdoor->tileMap.assign(128 * 128, 0);

    for (int y = 0; y < 128; ++y)
    {
        for (int x = 71; x < 128; ++x)
        {
            map.outdoor->heightMap[size_t(y * 128 + x)] = static_cast<uint8_t>(std::min(255, (x - 70) * 20));
        }
    }

    return map;
}

FinishingData finishingData()
{
    FinishingData data;
    data.decorationTableText = FinishTable;
    return data;
}

// "<code> <severity> <object>" of each finding of the finishing checks.
std::vector<std::string> finishFindings(const LoadedMap &map, const FinishingData &data, const std::string &code)
{
    std::vector<std::string> found;

    for (const AuditFinding &finding : auditFinishing(map, data))
    {
        if (finding.code == code)
        {
            found.push_back(finding.severity + " " + finding.object);
        }
    }

    return found;
}
}

TEST_CASE("map finishing: a prop that leaves the party no way past it in a corridor, one against its wall")
{
    LoadedMap map = corridorMap();
    // 0 in the corridor's middle (70 free on each side), 1 against its wall (135 free), 2 in the room, 3-5 a row of
    // barrels in the room with 8 between them (the party goes round).
    map.indoor->entities = {indoorDecoration(0, 2700, 800), indoorDecoration(0, 3100, 735),
        indoorDecoration(0, 1000, 800), indoorDecoration(0, 600, 400), indoorDecoration(0, 668, 400),
        indoorDecoration(0, 736, 400)};
    CHECK(finishFindings(map, finishingData(), "finish.narrow") == std::vector<std::string>{"warning decoration 0"});

    // Two barrels side by side that each would leave the way open, together leave 40 at most.
    map.indoor->entities = {indoorDecoration(0, 3200, 750), indoorDecoration(0, 3200, 850)};
    CHECK(finishFindings(map, finishingData(), "finish.narrow")
        == std::vector<std::string>{"warning decoration 0", "warning decoration 1"});
}

TEST_CASE("map finishing: braziers in a hallway and in a doorway, not in a room or beside the doorway")
{
    LoadedMap map = corridorMap();
    // 0 against the corridor's wall (a hallway 200 wide), 1 in the room, 2 just inside the west doorway, 3 beside it,
    // 4 a torch on a pole in the room, 5 a torch against the room's south wall (on the wall: not judged).
    map.indoor->entities = {indoorDecoration(1, 2700, 735), indoorDecoration(1, 1000, 400),
        indoorDecoration(1, 80, 800), indoorDecoration(1, 80, 1100), indoorDecoration(5, 1000, 1000),
        indoorDecoration(5, 1000, 20)};
    CHECK(finishFindings(map, finishingData(), "finish.fire_in_way")
        == std::vector<std::string>{"warning decoration 0", "warning decoration 2"});
}

TEST_CASE("map finishing: decorations and items sunk in the floor")
{
    LoadedMap map = corridorMap();
    // 0 a barrel 30 under the floor (more than half its 40: an error), 1 a statue 30 under (a warning), 2 a rock 30
    // under (natural: allowed), 3 a barrel on the floor.
    map.indoor->entities = {indoorDecoration(0, 500, 500, -30), indoorDecoration(2, 900, 500, -30),
        indoorDecoration(3, 1300, 500, -30), indoorDecoration(0, 500, 1000)};
    // Items: 0 40 under the floor, 1 resting on it.
    map.state = Game::MapDeltaData();
    Game::MapDeltaSpriteObject sunk;
    sunk.x = 700;
    sunk.y = 1200;
    sunk.z = -40;
    Game::MapDeltaSpriteObject lying = sunk;
    lying.z = 8;
    map.state->spriteObjects = {sunk, lying};
    CHECK(finishFindings(map, finishingData(), "finish.sunk")
        == std::vector<std::string>{"error decoration 0", "warning decoration 1", "warning item 0"});
}

TEST_CASE("map finishing: a flower floating over the land, one on it")
{
    LoadedMap map = landMap();
    map.outdoor->entities = {outdoorDecoration(4, -2000, 0, 100), outdoorDecoration(4, -1000, 0, 0)};
    CHECK(finishFindings(map, finishingData(), "finish.floating") == std::vector<std::string>{"warning decoration 0"});
}

TEST_CASE("map finishing: two barrels outdoors inside each other, two apart")
{
    LoadedMap map = landMap();
    map.outdoor->entities = {outdoorDecoration(0, -2000, 0), outdoorDecoration(0, -1970, 0),
        outdoorDecoration(0, -1000, 0), outdoorDecoration(0, -920, 0)};
    CHECK(finishFindings(map, finishingData(), "finish.overlap") == std::vector<std::string>{"warning decoration 0"});
}

TEST_CASE("map finishing: monsters in a wall, in the rock and in the air, one standing well")
{
    LoadedMap map = corridorMap();
    map.state = Game::MapDeltaData();
    const auto actor = [](int x, int y, int z)
    {
        Game::MapDeltaActor placed;
        placed.x = x;
        placed.y = y;
        placed.z = z;
        placed.radius = 40;
        placed.height = 128;
        return placed;
    };
    // 0 10 from the corridor's wall, 1 outside every floor, 2 200 over the room's floor, 3 in the room.
    map.state->actors = {actor(2700, 710, 0), actor(5000, 5000, 0), actor(1000, 400, 200), actor(1000, 800, 0)};
    CHECK(finishFindings(map, finishingData(), "finish.monster_in_geometry")
        == std::vector<std::string>{"warning actor 0", "warning actor 1"});
    CHECK(finishFindings(map, finishingData(), "finish.monster_off_floor")
        == std::vector<std::string>{"warning actor 2"});
}

TEST_CASE("map finishing: a spawn point the walk does not reach, one it does; nothing without the walk")
{
    LoadedMap map = corridorMap();
    Game::IndoorSpawn spawn;
    spawn.typeId = 3;
    spawn.x = 3000;
    spawn.y = 800;
    map.indoor->spawns = {spawn, spawn};
    map.indoor->spawns[1].x = 1000;
    ReachabilityResult reach;
    reach.ran = true;
    reach.spawnsTotal = 2;
    reach.unreachableSpawns = {0};
    FinishingData data = finishingData();
    CHECK(finishFindings(map, data, "finish.unreachable").empty());
    data.pReach = &reach;
    CHECK(finishFindings(map, data, "finish.unreachable") == std::vector<std::string>{"warning spawn 0"});
}

TEST_CASE("map finishing: an item in a sector neither the walk nor the solve reaches; one the solve reaches")
{
    // Sector 1 the room, sector 2 the corridor (its floor face 1), both cut off from the start by the walk.
    LoadedMap map = corridorMap();
    Game::IndoorMapData &indoor = *map.indoor;
    indoor.sectors.resize(3);
    indoor.sectors[1].floorFaceIds = {0};
    indoor.sectors[2].floorFaceIds = {1};
    indoor.faces[0].roomNumber = 1;
    indoor.faces[1].roomNumber = 2;
    indoor.sectors[1].minX = 0;
    indoor.sectors[1].maxX = 2000;
    indoor.sectors[1].minY = 0;
    indoor.sectors[1].maxY = 1600;
    indoor.sectors[1].minZ = 0;
    indoor.sectors[1].maxZ = 256;
    indoor.sectors[2].minX = 2000;
    indoor.sectors[2].maxX = 3500;
    indoor.sectors[2].minY = 700;
    indoor.sectors[2].maxY = 900;
    indoor.sectors[2].minZ = 0;
    indoor.sectors[2].maxZ = 256;
    map.state = Game::MapDeltaData();
    Game::MapDeltaSpriteObject inRoom;
    inRoom.x = 1000;
    inRoom.y = 800;
    inRoom.z = 8;
    Game::MapDeltaSpriteObject inCorridor = inRoom;
    inCorridor.x = 3000;
    map.state->spriteObjects = {inRoom, inCorridor};
    ReachabilityResult reach;
    reach.ran = true;
    reach.unreachableSectors = {1, 2};
    SolveResult solved;
    solved.ran = true;
    solved.neverReached = {2};
    FinishingData data = finishingData();
    data.pReach = &reach;
    CHECK(finishFindings(map, data, "finish.unreachable")
        == std::vector<std::string>{"warning item 0", "warning item 1"});
    data.pSolved = &solved;
    CHECK(finishFindings(map, data, "finish.unreachable") == std::vector<std::string>{"warning item 1"});
}

TEST_CASE("map finishing: a barrel and an item on ground too steep to walk, others on level land")
{
    LoadedMap map = landMap();
    const auto ground = [&map](int x, int y)
    {
        return static_cast<int>(std::lround(Game::outdoorNativeTerrainHeight(*map.outdoor,
            Game::outdoorWorldToGridXFloat(*map.outdoor, float(x)),
            Game::outdoorWorldToGridYFloat(*map.outdoor, float(y)))));
    };
    map.outdoor->entities = {outdoorDecoration(0, 6000, 0, ground(6000, 0)), outdoorDecoration(0, -2000, 0)};
    map.state = Game::MapDeltaData();
    Game::MapDeltaSpriteObject steep;
    steep.x = 6400;
    steep.y = 1000;
    steep.z = ground(6400, 1000) + 8;
    Game::MapDeltaSpriteObject level;
    level.x = -3000;
    level.z = 8;
    map.state->spriteObjects = {steep, level};
    CHECK(finishFindings(map, finishingData(), "finish.slope")
        == std::vector<std::string>{"warning item 0", "warning decoration 0"});
}

TEST_CASE("map finishing: a barrel and a monster spawn in water, others on land")
{
    LoadedMap map = landMap();
    FinishingData data = finishingData();
    // The cell holding (256, -256) is water.
    data.cellKinds.assign(128 * 128, 0);
    data.cellKinds[64 * 128 + 64] = 2;
    map.outdoor->entities = {outdoorDecoration(0, 256, -256), outdoorDecoration(0, -2000, 0)};
    Game::OutdoorSpawn spawn;
    spawn.typeId = 3;
    spawn.x = 300;
    spawn.y = -300;
    map.outdoor->spawns = {spawn, spawn};
    map.outdoor->spawns[1].x = -3000;
    CHECK(finishFindings(map, data, "finish.water")
        == std::vector<std::string>{"warning spawn 0", "warning decoration 0"});
}

TEST_CASE("map finishing: findings name a project's decoration by its id")
{
    LoadedMap map = corridorMap();
    map.indoor->entities = {indoorDecoration(0, 2700, 800)};
    FinishingData data = finishingData();
    data.decorationIds[0] = "deco:keg";
    CHECK(finishFindings(map, data, "finish.narrow") == std::vector<std::string>{"warning deco:keg"});
}
