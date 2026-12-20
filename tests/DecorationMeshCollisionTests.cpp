#include "doctest/doctest.h"

#include "engine/models/ModelAsset.h"
#include "game/FaceEnums.h"
#include "game/maps/DecorationModelManifest.h"
#include "game/maps/DecorationGroundPlacement.h"
#include "game/outdoor/OutdoorDecorationMeshCollision.h"
#include "game/outdoor/OutdoorMovementController.h"
#include "game/outdoor/OutdoorPathfindingBuilder.h"

#include <yaml-cpp/yaml.h>

#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
using Corner = std::array<float, 3>;
using Polygon = std::vector<Corner>;

// A closed box in asset space (glTF, +Y up), each face counter-clockwise seen from outside.
std::vector<Polygon> assetBox(Corner low, Corner high)
{
    const float x0 = low[0];
    const float y0 = low[1];
    const float z0 = low[2];
    const float x1 = high[0];
    const float y1 = high[1];
    const float z1 = high[2];
    return {
        {{x1, y0, z0}, {x1, y1, z0}, {x1, y1, z1}, {x1, y0, z1}},
        {{x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}, {x0, y1, z0}},
        {{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}},
        {{x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {x0, y0, z1}},
        {{x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {x0, y1, z1}},
        {{x0, y0, z0}, {x0, y1, z0}, {x1, y1, z0}, {x1, y0, z0}},
    };
}

std::string polygonJson(const Polygon &polygon)
{
    std::string json = "[";

    for (const Corner &corner : polygon)
    {
        for (float value : corner)
        {
            json += (json.size() > 1 ? "," : "") + std::to_string(value);
        }
    }

    return json + "]";
}

// A GLB (header and JSON chunk) with one drawn triangle spanning drawn Y 0..height and the given collision extras
// value ("" for none) and extra node.
std::vector<uint8_t> makeGlb(const std::string &collisionValue, float height, const std::string &extraNode = "")
{
    std::string json = "{\"asset\":{\"version\":\"2.0\"";

    if (!collisionValue.empty())
    {
        json += ",\"extras\":{\"openyamm_collision\":" + collisionValue + "}";
    }

    json += "},\"buffers\":[{\"byteLength\":36}],\"bufferViews\":[{\"buffer\":0,\"byteLength\":36}],"
        "\"accessors\":[{\"bufferView\":0,\"componentType\":5126,\"count\":3,\"type\":\"VEC3\","
        "\"min\":[-1,0,-1],\"max\":[1," + std::to_string(height) + ",1]}],"
        "\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0}}]}],\"nodes\":[{\"mesh\":0}"
        + (extraNode.empty() ? "" : "," + extraNode) + "],\"scenes\":[{\"nodes\":[0]}]}";

    while (json.size() % 4 != 0)
    {
        json += ' ';
    }

    const uint32_t header[5] = {0x46546c67, 2, uint32_t(20 + json.size()), uint32_t(json.size()), 0x4e4f534a};
    std::vector<uint8_t> bytes(sizeof(header) + json.size());
    std::memcpy(bytes.data(), header, sizeof(header));
    std::memcpy(bytes.data() + sizeof(header), json.data(), json.size());
    return bytes;
}

std::string collisionValue(const std::vector<Polygon> &polygons)
{
    std::string list;

    for (const Polygon &polygon : polygons)
    {
        list += (list.empty() ? "" : ",") + polygonJson(polygon);
    }

    return "{\"version\":1,\"polygons\":[" + list + "]}";
}

DecorationGroundPlacement facingPlacement(float height)
{
    DecorationGroundPlacement placement;
    placement.height = height;
    placement.heightJitter = 0.0f;
    placement.randomYaw = false;
    placement.yawOffset = 0.0f;
    placement.zOffset = 0.0f;
    return placement;
}

DecorationCollisionMesh boxMesh(Corner low, Corner high)
{
    DecorationCollisionMesh mesh;
    mesh.polygons = assetBox(low, high);
    mesh.drawnLow = low[1];
    mesh.drawnHigh = high[1];
    return mesh;
}

OutdoorMapData flatMap()
{
    OutdoorMapData map = {};
    map.heightMap.assign(size_t(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight), 0);
    map.attributeMap.assign(size_t(OutdoorMapData::TerrainWidth * OutdoorMapData::TerrainHeight), 0);
    return map;
}

OutdoorMoveState walk(const OutdoorMovementController &controller, OutdoorMoveState state, float velocityX,
    float velocityY, int steps)
{
    for (int step = 0; step < steps; ++step)
    {
        state = controller.resolveMove(
            state, velocityX, velocityY, 0.0f, false, false, false, false, false, 512.0f, 0.0f, 4000.0f, 0.05f);
    }

    return state;
}
}

TEST_CASE("a decoration collision mesh is placed as the decoration model is drawn")
{
    // Asset +X maps to map -X, asset +Z (forward) to map +Y, asset +Y (up) to map +Z; height scales.
    const DecorationCollisionMesh mesh = boxMesh({0.0f, 0.0f, 0.0f}, {1.0f, 1.0f, 2.0f});
    const OpenYAMM::Engine::ModelMatrix placement =
        decorationGroundPlacement(facingPlacement(100.0f), mesh.drawnHigh - mesh.drawnLow, 1000, 2000, 50.0f, 0);
    std::vector<OutdoorFaceGeometryData> faces;
    appendOutdoorDecorationMeshFaces(mesh, placement, 7, "test_gate", faces);

    REQUIRE_EQ(faces.size(), 6u);
    CHECK_EQ(faces.front().bModelIndex, OutdoorDecorationMeshModelBase + 7);
    CHECK(isOutdoorDecorationMeshModel(faces.front().bModelIndex));
    CHECK_EQ(outdoorDecorationMeshEntity(faces.front().bModelIndex), 7u);
    CHECK_EQ(faces.front().modelName, "collision:test_gate");
    CHECK(hasFaceAttribute(faces.front().attributes, FaceAttribute::Invisible));
    CHECK_EQ(faces[0].minX, doctest::Approx(900.0f));
    CHECK_EQ(faces[0].maxX, doctest::Approx(900.0f));
    CHECK_EQ(faces[4].minY, doctest::Approx(2200.0f));
    CHECK_EQ(faces[2].minZ, doctest::Approx(150.0f));
    CHECK_EQ(faces[3].maxZ, doctest::Approx(50.0f));

    // Facing 90 degrees turns the decoration a quarter to the left: asset forward then runs along map -X.
    const OpenYAMM::Engine::ModelMatrix turned =
        decorationGroundPlacement(facingPlacement(100.0f), 1.0f, 0, 0, 0.0f, 90);
    faces.clear();
    appendOutdoorDecorationMeshFaces(mesh, turned, 0, "test_gate", faces);
    REQUIRE_EQ(faces.size(), 6u);
    CHECK_EQ(faces[4].minX, doctest::Approx(-200.0f).epsilon(0.001));
    CHECK_EQ(faces[4].normal.x, doctest::Approx(-1.0f).epsilon(0.001));
}

TEST_CASE("a decoration ground placement is the renderer's glTF model placement")
{
    DecorationGroundPlacement placement = facingPlacement(250.0f);
    placement.yawOffset = 0.3f;
    placement.zOffset = -12.0f;

    for (int facing : {0, 37, 90, 211})
    {
        const std::array<float, 16> matrix = decorationGroundPlacement(placement, 2.0f, 1500, -700, 96.0f, facing);
        const float yaw = float(facing) * 3.14159265f / 180.0f + 0.3f;
        const OpenYAMM::Engine::ModelMatrix engine = OpenYAMM::Engine::composeModelTransform(
            OpenYAMM::Engine::gltfModelPlacement({1500.0f, -700.0f, 84.0f}, yaw, 125.0f));

        for (size_t index = 0; index < 16; ++index)
        {
            CHECK_EQ(matrix[index], doctest::Approx(engine[index]).epsilon(1.0e-4).scale(1.0));
        }
    }
}

TEST_CASE("a decoration collision mesh splits into floors, walls and ceilings by its placed normals")
{
    std::vector<OutdoorFaceGeometryData> faces;
    const DecorationCollisionMesh box = boxMesh({-1.0f, 0.0f, -1.0f}, {1.0f, 1.0f, 1.0f});
    appendOutdoorDecorationMeshFaces(box,
        decorationGroundPlacement(facingPlacement(100.0f), 1.0f, 0, 0, 0.0f, 0), 0, "box", faces);
    REQUIRE_EQ(faces.size(), 6u);

    for (size_t index : {size_t(0), size_t(1), size_t(4), size_t(5)})
    {
        CHECK_EQ(faces[index].polygonType, 1);
        CHECK_FALSE(faces[index].isWalkable);
    }

    CHECK_EQ(faces[2].polygonType, 3);
    CHECK(faces[2].isWalkable);
    CHECK_EQ(faces[2].normal.z, doctest::Approx(1.0f));
    CHECK_EQ(faces[3].polygonType, 5);
    CHECK_FALSE(faces[3].isWalkable);

    // A ramp the party walks up is a sloped floor; one steeper than the walkable slope is a wall.
    CHECK_EQ(outdoorDecorationPolygonType({0.0f, -0.6f, 0.8f}), 4);
    CHECK_EQ(outdoorDecorationPolygonType({0.0f, -0.8f, 0.6f}), 1);
    CHECK_EQ(outdoorDecorationPolygonType({0.0f, 0.6f, -0.8f}), 6);
}

TEST_CASE("decoration collision meshes are read from cooked GLB extras within their caps")
{
    const std::vector<Polygon> box = assetBox({-1.0f, 0.0f, -1.0f}, {1.0f, 2.0f, 1.0f});
    std::string error;
    const std::vector<uint8_t> good = makeGlb(collisionValue(box), 4.0f);
    const std::optional<DecorationCollisionMesh> mesh = readDecorationCollisionMesh(good, error);
    REQUIRE_MESSAGE(mesh, error);
    CHECK_EQ(mesh->polygons.size(), 6u);
    CHECK_EQ(mesh->drawnLow, doctest::Approx(0.0f));
    CHECK_EQ(mesh->drawnHigh, doctest::Approx(4.0f));

    CHECK_FALSE(readDecorationCollisionMesh(makeGlb("", 4.0f), error));
    CHECK_NE(error.find("no collision mesh"), std::string::npos);

    CHECK_FALSE(readDecorationCollisionMesh(
        makeGlb(collisionValue(box), 4.0f, "{\"name\":\"collision_walls\",\"mesh\":0}"), error));
    CHECK_NE(error.find("collision_walls"), std::string::npos);

    std::vector<Polygon> tooMany;

    for (size_t index = 0; index <= DecorationCollisionMaxPolygonsPerModel; ++index)
    {
        tooMany.push_back({{float(index), 0.0f, 0.0f}, {float(index) + 1.0f, 0.0f, 0.0f}, {float(index), 1.0f, 0.0f}});
    }

    CHECK_FALSE(readDecorationCollisionMesh(makeGlb(collisionValue(tooMany), 4.0f), error));
    CHECK_NE(error.find("more than 512"), std::string::npos);

    const Polygon degenerate = {{0.0f, 0.0f, 0.0f}, {1.0f, 0.0f, 0.0f}, {2.0f, 0.0f, 0.0f}};
    CHECK_FALSE(readDecorationCollisionMesh(makeGlb(collisionValue({degenerate}), 4.0f), error));
    CHECK_NE(error.find("degenerate"), std::string::npos);

    CHECK_NE(decorationCollisionPolygonProblem({{0.0f, 0.0f, 0.0f}, {1.0f, 0.0f, 0.0f}}).find("corners"),
        std::string::npos);
    CHECK_NE(decorationCollisionPolygonProblem(
        {{0.0f, 0.0f, 0.0f}, {1.0f, 0.0f, 0.0f}, {1.0f, 1.0f, 0.5f}, {0.0f, 1.0f, 0.0f}}).find("plane"),
        std::string::npos);
    CHECK(decorationCollisionPolygonProblem(box.front()).empty());
}

TEST_CASE("a decoration model binding opts into mesh collision only on the ground")
{
    DecorationModelCollision collision = DecorationModelCollision::Cylinder;
    std::string error;
    CHECK(decorationModelCollisionOf(YAML::Load("{name: a, model: m.glb}"), collision, error));
    CHECK_EQ(collision, DecorationModelCollision::Cylinder);
    CHECK(decorationModelCollisionOf(YAML::Load("{name: a, collision: mesh}"), collision, error));
    CHECK_EQ(collision, DecorationModelCollision::Mesh);
    CHECK(decorationModelCollisionOf(YAML::Load("{name: a, collision: model}"), collision, error));
    CHECK_EQ(collision, DecorationModelCollision::Model);
    CHECK_FALSE(decorationModelCollisionOf(YAML::Load("{name: a, collision: box}"), collision, error));
    CHECK_FALSE(decorationModelCollisionOf(YAML::Load("{name: a, collision: mesh, mount: wall}"), collision, error));

    DecorationGroundPlacement placement;
    CHECK(decorationGroundPlacementOf(YAML::Load("{height: 300, yaw: facing}"), placement, error));
    CHECK_FALSE(placement.randomYaw);
    CHECK_FALSE(decorationGroundPlacementOf(YAML::Load("{height: 0}"), placement, error));
    CHECK_FALSE(decorationGroundPlacementOf(YAML::Load("{height: 10, yaw: sideways}"), placement, error));
}

TEST_CASE("party movement meets a decoration collision mesh, stands on its floor and passes it once hidden")
{
    const OutdoorMapData map = flatMap();
    OutdoorDecorationCollisionSet collisionSet;
    // A wall 400 wide, 300 high and 40 thick across map Y = 0 (entity 0) and a deck 100 high at (3000, 3000)
    // (entity 1).
    const DecorationCollisionMesh wall = boxMesh({-200.0f, 0.0f, -20.0f}, {200.0f, 300.0f, 20.0f});
    appendOutdoorDecorationMeshFaces(wall, decorationGroundPlacement(facingPlacement(300.0f), 300.0f, 0, 0, 0.0f, 0),
        0, "wall", collisionSet.meshFaces);
    const DecorationCollisionMesh deck = boxMesh({-200.0f, 0.0f, -200.0f}, {200.0f, 50.0f, 200.0f});
    appendOutdoorDecorationMeshFaces(deck,
        decorationGroundPlacement(facingPlacement(100.0f), 50.0f, 3000, 3000, 0.0f, 0), 1, "deck",
        collisionSet.meshFaces);
    collisionSet.clearRules.resize(2);
    OutdoorMovementController controller(map, std::nullopt, collisionSet, std::nullopt, std::nullopt);

    const OutdoorMoveState start = controller.initializeState(0.0f, -400.0f, 0.0f);
    const OutdoorMoveState blocked = walk(controller, start, 0.0f, 600.0f, 30);
    CHECK_LT(blocked.y, -20.0f);
    CHECK_GT(blocked.y, -200.0f);

    const OutdoorMoveState standing = walk(controller, controller.initializeState(3000.0f, 3000.0f, 400.0f),
        0.0f, 0.0f, 40);
    CHECK_EQ(standing.footZ, doctest::Approx(100.0f).epsilon(0.02));
    CHECK_EQ(standing.supportBModelIndex, OutdoorDecorationMeshModelBase + 1);

    controller.setHiddenDecorationEntities({true, false});
    const OutdoorMoveState passed = walk(controller, start, 0.0f, 600.0f, 30);
    CHECK_GT(passed.y, 100.0f);

    controller.setHiddenDecorationEntities({false, true});
    const OutdoorMoveState fallen = walk(controller, standing, 0.0f, 0.0f, 40);
    CHECK_LT(fallen.footZ, 10.0f);
}

TEST_CASE("decoration collision meshes join a cooked navigation map's path facets and leave it when hidden")
{
    // An MM9-style map: its path facets come from cooked navigation references, which know no decoration.
    OutdoorMapData map = flatMap();
    map.sceneProfile = OutdoorSceneProfile::BModelWorld;
    map.navigationData = OutdoorNavigationData{};
    std::vector<OutdoorFaceGeometryData> faces;
    const DecorationCollisionMesh wall = boxMesh({-200.0f, 0.0f, -20.0f}, {200.0f, 300.0f, 20.0f});
    appendOutdoorDecorationMeshFaces(wall, decorationGroundPlacement(facingPlacement(300.0f), 300.0f, 0, 0, 0.0f, 0),
        3, "wall", faces);

    const OutdoorPathMapBuildResult built =
        OutdoorPathfindingBuilder::buildPathMap(map, nullptr, &faces, OutdoorPathMapBuildOptions{}, nullptr);
    REQUIRE_EQ(built.pathMap.facets().size(), faces.size());
    size_t blocking = 0;

    for (const PathFacet &facet : built.pathMap.facets())
    {
        blocking += facet.blocking ? 1 : 0;
    }

    CHECK_EQ(blocking, faces.size());

    std::vector<bool> hidden(4, false);
    hidden[3] = true;
    CHECK(applyHiddenDecorationMeshFaces(faces, 0, hidden));
    const OutdoorPathMapBuildResult rebuilt =
        OutdoorPathfindingBuilder::buildPathMap(map, nullptr, &faces, OutdoorPathMapBuildOptions{}, nullptr);

    for (const PathFacet &facet : rebuilt.pathMap.facets())
    {
        CHECK_FALSE(facet.blocking);
    }

    CHECK_FALSE(applyHiddenDecorationMeshFaces(faces, 0, hidden));
}
