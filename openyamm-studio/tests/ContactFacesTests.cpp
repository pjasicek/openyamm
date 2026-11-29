// D-213 (devdocs/xeen/reviews/D213_DECISION.md): the studio does not build the upright sides and undersides of static,
// solid blocks that opposite faces of their own plane wholly cover (a raised level's edge on its room's wall, the shared
// edge of two side-by-side levels, a flight's head against the level it climbs to, a platform's underside on a level or
// platform top). Faces only partly covered stay, and so do faces of moving parts, unseen, passable or event-changed
// blocks, and faces covered only by a see-through, translucent, liquid, moving or event-changed face.
#include "core/ContactFaces.h"
#include "core/Coplanar.h"
#include "core/IndoorBuild.h"
#include "core/IndoorLowering.h"
#include "core/Project.h"

#include "game/indoor/IndoorMapData.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <optional>
#include <random>
#include <set>
#include <string>
#include <vector>

using namespace OpenYAMM::Studio;

namespace
{
struct BuiltContact
{
    bool built = false;
    std::string issues;
    BuildResult result;
    OpenYAMM::Game::IndoorMapData map;
};

const char *const ContactThemes =
    "format: 0\n"
    "themes:\n"
    "  - id: theme:plain\n"
    "    wall: {texture: wall, size: [128, 128]}\n"
    "    floor: {texture: floor, size: [128, 128]}\n"
    "    ceiling: {texture: ceil, size: [128, 128]}\n"
    "defaults: {theme: theme:plain}\n";

// Rooms (after the themes), objects and wiring built to a BLV and read back; `seeThrough`: the textures the build
// takes for cut-outs (bars a face shows the space behind through).
BuiltContact buildContact(
    const std::string &rooms,
    const std::string &objects,
    const std::string &wiring = "",
    const std::set<std::string> &seeThrough = {})
{
    const std::filesystem::path root = std::filesystem::temp_directory_path()
        / ("oymap_contact_" + std::to_string(std::random_device{}()));
    std::filesystem::create_directories(root);
    std::ofstream(root / "project.yml", std::ios::binary) << "format: 0\nid: testmap\nworld: mm6\nkind: indoor\n";
    std::ofstream(root / "rooms.yml", std::ios::binary) << std::string(ContactThemes) + rooms;
    std::ofstream(root / "objects.yml", std::ios::binary) << objects;

    if (!wiring.empty())
    {
        std::ofstream(root / "wiring.yml", std::ios::binary) << wiring;
    }

    BuiltContact built;
    Project project;
    std::vector<ProjectIssue> loadIssues;

    if (loadProject(root, project, loadIssues))
    {
        BuildOptions options;
        options.outputDirectory = root / "build";
        std::shared_ptr<LoweringOptions> lowering = std::make_shared<LoweringOptions>();
        lowering->seeThroughTextures = seeThrough;
        options.lowering = lowering;
        built.built = buildProject(project, options, built.result);

        if (built.built)
        {
            std::ifstream stream(root / "build" / "testmap.blv", std::ios::binary);
            const std::vector<uint8_t> bytes(
                (std::istreambuf_iterator<char>(stream)), std::istreambuf_iterator<char>());
            const std::optional<OpenYAMM::Game::IndoorMapData> map =
                OpenYAMM::Game::IndoorMapDataLoader().loadFromBytes(bytes);
            built.built = map.has_value();

            if (map)
            {
                built.map = *map;
            }
        }
    }

    for (const ProjectIssue &issue : loadIssues)
    {
        built.issues += issue.path + ": " + issue.message + "\n";
    }

    for (const ProjectIssue &issue : built.result.issues)
    {
        built.issues += issue.path + ": " + issue.message + "\n";
    }

    std::filesystem::remove_all(root);
    return built;
}

// The faces (not portals) that lie in the plane where coordinate `axis` is `value`, face the way `sign` gives along
// that axis and lie wholly within [low, high]: how many, and their area.
struct PlaneFaces
{
    size_t count = 0;
    double area = 0.0;
};

PlaneFaces facesInPlane(
    const BuiltContact &built,
    int axis,
    int value,
    int sign,
    const std::array<double, 3> &low = {-1.0e6, -1.0e6, -1.0e6},
    const std::array<double, 3> &high = {1.0e6, 1.0e6, 1.0e6})
{
    PlaneFaces found;

    for (const OpenYAMM::Game::IndoorFace &face : built.map.faces)
    {
        if (face.isPortal || face.vertexIndices.size() < 3)
        {
            continue;
        }

        std::vector<std::array<double, 3>> corners;
        bool inside = true;

        for (const uint16_t index : face.vertexIndices)
        {
            const OpenYAMM::Game::IndoorVertex &vertex = built.map.vertices[index];
            const std::array<double, 3> point = {
                static_cast<double>(vertex.x), static_cast<double>(vertex.y), static_cast<double>(vertex.z)};
            inside = inside && std::abs(point[axis] - value) < 0.5;

            for (int other = 0; other < 3; ++other)
            {
                inside = inside && point[other] >= low[other] - 0.5 && point[other] <= high[other] + 0.5;
            }

            corners.push_back(point);
        }

        if (!inside)
        {
            continue;
        }

        std::array<double, 3> normal = {0.0, 0.0, 0.0};

        for (size_t index = 0; index < corners.size(); ++index)
        {
            const std::array<double, 3> &a = corners[index];
            const std::array<double, 3> &b = corners[(index + 1) % corners.size()];
            normal[0] += (a[1] - b[1]) * (a[2] + b[2]);
            normal[1] += (a[2] - b[2]) * (a[0] + b[0]);
            normal[2] += (a[0] - b[0]) * (a[1] + b[1]);
        }

        if (normal[axis] * sign <= 0.0)
        {
            continue;
        }

        ++found.count;
        found.area += std::sqrt(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]) / 2.0;
    }

    return found;
}

const char *const ContactStart = "format: 0\nstart: {room: room:a, at: [900, 700]}\n";

std::string roomWith(const std::string &features)
{
    return "rooms:\n"
           "  - id: room:a\n"
           "    outline: [[0, 0], [1024, 0], [1024, 768], [0, 768]]\n"
           "    floor: 0\n"
           "    ceiling: 512\n"
        + features;
}
}

TEST_CASE("D-213 (1): a raised level against its room's wall loses only that edge face, and the wall stays whole")
{
    const BuiltContact built = buildContact(
        roomWith("    levels:\n      - {outline: [[0, 256], [256, 256], [256, 512], [0, 512]], floor: 128}\n"),
        ContactStart);
    INFO(built.issues);
    REQUIRE(built.built);
    // The edge on the west wall (x 0, facing west, out of the room) is not built; the wall (facing east) is whole.
    CHECK(facesInPlane(built, 0, 0, -1).count == 0);
    CHECK(facesInPlane(built, 0, 0, 1).area == doctest::Approx(768.0 * 512.0));
    // The level's three free sides stay, each 256 long and 128 high, and its top.
    CHECK(facesInPlane(built, 0, 256, 1).area == doctest::Approx(256.0 * 128.0));
    CHECK(facesInPlane(built, 1, 256, -1, {0, 0, 0}, {256, 768, 512}).area == doctest::Approx(256.0 * 128.0));
    CHECK(facesInPlane(built, 1, 512, 1, {0, 0, 0}, {256, 768, 512}).area == doctest::Approx(256.0 * 128.0));
    CHECK(facesInPlane(built, 2, 128, 1).area == doctest::Approx(256.0 * 256.0));
    // The build says what it left out.
    CHECK(built.result.contactFaces == 1);
    CHECK(built.result.contactFaceArea == doctest::Approx(256.0 * 128.0));
    // No two faces of one plane face the same way over each other (the build's coplanar check).
    CHECK(findCoplanarFaces(built.map, nullptr).empty());
}

TEST_CASE("D-213 (2): of two side-by-side levels the lower one's shared face goes, at equal heights both go")
{
    const auto twoLevels = [](int west, int east)
    {
        return roomWith("    levels:\n"
                        "      - {outline: [[256, 256], [512, 256], [512, 512], [256, 512]], floor: "
            + std::to_string(west) + "}\n"
                                     "      - {outline: [[512, 256], [768, 256], [768, 512], [512, 512]], floor: "
            + std::to_string(east) + "}\n");
    };
    const BuiltContact uneven = buildContact(twoLevels(128, 256), ContactStart);
    INFO(uneven.issues);
    REQUIRE(uneven.built);
    // The west level's east face (facing east, 128 high) is gone; the east level's west face stays from floor to top.
    CHECK(facesInPlane(uneven, 0, 512, 1).count == 0);
    CHECK(facesInPlane(uneven, 0, 512, -1).area == doctest::Approx(256.0 * 256.0));
    CHECK(findCoplanarFaces(uneven.map, nullptr).empty());

    const BuiltContact even = buildContact(twoLevels(128, 128), ContactStart);
    INFO(even.issues);
    REQUIRE(even.built);
    CHECK(facesInPlane(even, 0, 512, 1).count == 0);
    CHECK(facesInPlane(even, 0, 512, -1).count == 0);
    CHECK(even.result.contactFaces == 2);
}

TEST_CASE("D-213 (3): a flight climbing to a level loses its head face, and the level's edge stays")
{
    const BuiltContact built = buildContact(
        roomWith("    levels:\n"
                 "      - {outline: [[512, 128], [896, 128], [896, 640], [512, 640]], floor: 192}\n"
                 "    flights:\n"
                 "      - {from: [128, 384], to: [512, 384], width: 128, steps: 6}\n"),
        ContactStart);
    INFO(built.issues);
    REQUIRE(built.built);
    // The steps' backs (facing east) on the level's edge: none; the edge (facing west) is whole, 512 wide, 192 high.
    CHECK(facesInPlane(built, 0, 512, 1).count == 0);
    CHECK(facesInPlane(built, 0, 512, -1).area == doctest::Approx(512.0 * 192.0));
    CHECK(built.result.contactFaces >= 1);
    CHECK(findCoplanarFaces(built.map, nullptr).empty());
}

TEST_CASE("D-213 (4): a platform on a level and one on a platform lose their undersides, and the tops stay")
{
    const BuiltContact built = buildContact(
        roomWith("    levels:\n"
                 "      - {outline: [[0, 0], [384, 0], [384, 768], [0, 768]], floor: 128}\n"
                 "    platforms:\n"
                 "      - {at: [192, 384], size: [128, 128], rise: 64, base: 128}\n"
                 "      - {at: [704, 384], size: [192, 192], rise: 256}\n"
                 "      - {at: [704, 384], size: [128, 128], rise: 32, base: 256}\n"),
        ContactStart);
    INFO(built.issues);
    REQUIRE(built.built);
    // No underside (facing down) at the level's top or at the pier's top; both tops are whole.
    CHECK(facesInPlane(built, 2, 128, -1).count == 0);
    CHECK(facesInPlane(built, 2, 256, -1).count == 0);
    CHECK(facesInPlane(built, 2, 128, 1).area == doctest::Approx(384.0 * 768.0));
    CHECK(facesInPlane(built, 2, 256, 1, {512, 0, 0}, {1024, 768, 512}).area == doctest::Approx(192.0 * 192.0));
    CHECK(findCoplanarFaces(built.map, nullptr).empty());
}

TEST_CASE("D-213 kept: a side half on a block and half free, an unseen block, a block an event changes")
{
    // A platform's east side half against a higher level's edge: partly covered, kept whole.
    const BuiltContact half = buildContact(
        roomWith("    platforms:\n"
                 "      - {outline: [[256, 256], [512, 256], [512, 512], [256, 512]], rise: 128}\n"
                 "    levels:\n"
                 "      - {outline: [[512, 384], [768, 384], [768, 640], [512, 640]], floor: 256}\n"),
        ContactStart);
    INFO(half.issues);
    REQUIRE(half.built);
    CHECK(facesInPlane(half, 0, 512, 1).area == doctest::Approx(256.0 * 128.0));
    CHECK(half.result.contactFaces == 0);

    // A `visible: false` platform against the west wall keeps its side there (it is not drawn, and stands).
    const BuiltContact unseen = buildContact(
        roomWith("    platforms:\n"
                 "      - {outline: [[0, 256], [128, 256], [128, 512], [0, 512]], rise: 64, visible: false}\n"),
        ContactStart);
    INFO(unseen.issues);
    REQUIRE(unseen.built);
    CHECK(facesInPlane(unseen, 0, 0, -1).count == 1);

    // A platform hidden when the map loads (shown later by an event) keeps its side on the wall.
    const BuiltContact hidden = buildContact(
        roomWith("    platforms:\n"
                 "      - {id: platform:ghost, outline: [[0, 256], [128, 256], [128, 512], [0, 512]], rise: 64}\n"),
        ContactStart,
        "format: 0\nevents:\n"
        "  - {id: evt:hide, preset: script, trigger: load, effects: [{hide: platform:ghost}]}\n");
    INFO(hidden.issues);
    REQUIRE(hidden.built);
    CHECK(facesInPlane(hidden, 0, 0, -1).count == 1);
}

TEST_CASE("D-213 kept: a face covered only by a face an event changes or by a cut-out face")
{
    // A low platform beside a higher one whose texture an event changes: the low one's shared side stays. Without the
    // event it goes.
    const std::string blocks = roomWith(
        "    platforms:\n"
        "      - {outline: [[256, 256], [512, 256], [512, 512], [256, 512]], rise: 128}\n"
        "      - {id: platform:painted, outline: [[512, 256], [768, 256], [768, 512], [512, 512]], rise: 256}\n");
    const BuiltContact painted = buildContact(blocks, ContactStart,
        "format: 0\nevents:\n"
        "  - {id: evt:paint, preset: script, trigger: load, effects: [{set_texture: {of: platform:painted, to: cfb1}}]}\n");
    INFO(painted.issues);
    REQUIRE(painted.built);
    CHECK(facesInPlane(painted, 0, 512, 1).area == doctest::Approx(256.0 * 128.0));
    const BuiltContact plain = buildContact(blocks, ContactStart);
    INFO(plain.issues);
    REQUIRE(plain.built);
    CHECK(facesInPlane(plain, 0, 512, 1).count == 0);

    // A block standing on a grate of bars (a cut-out picture): its underside shows through the bars and stays. On an
    // opaque top of the same shape it goes.
    const std::string grate = roomWith(
        "    platforms:\n"
        "      - {at: [512, 384], size: [256, 256], rise: 128, surface: {texture: bars, size: [128, 128]},\n"
        "         top_surface: {texture: bars, size: [128, 128]}}\n"
        "      - {at: [512, 384], size: [128, 128], rise: 64, base: 128}\n");
    const BuiltContact barred = buildContact(grate, ContactStart, "", {"bars"});
    INFO(barred.issues);
    REQUIRE(barred.built);
    CHECK(facesInPlane(barred, 2, 128, -1).area == doctest::Approx(128.0 * 128.0));
    const BuiltContact solid = buildContact(grate, ContactStart);
    INFO(solid.issues);
    REQUIRE(solid.built);
    CHECK(facesInPlane(solid, 2, 128, -1).count == 0);
}

namespace
{
// A 64 square in the plane x = `x` from y `from` to `to`, facing east (+x) or west.
GlbFace square(double x, bool east, bool tagged, double from = 0.0, double to = 64.0)
{
    GlbFace face;
    face.material = "wall";
    face.positions = {{float(x), float(from), 0.0f}, {float(x), float(to), 0.0f}, {float(x), float(to), 64.0f},
        {float(x), float(from), 64.0f}};

    if (!east)
    {
        std::reverse(face.positions.begin(), face.positions.end());
    }

    face.uvs.assign(face.positions.size(), {0.0f, 0.0f});
    face.solidContact = tagged;
    return face;
}

// A node holding `faces` and a top far from them (a node keeps its faces when every one of them would go).
GlbNode nodeOf(const std::string &name, std::vector<GlbFace> faces)
{
    GlbNode node;
    node.name = name;
    node.faces = std::move(faces);
    GlbFace top;
    top.material = "floor";
    top.positions = {{500.0f, 500.0f, 64.0f}, {564.0f, 500.0f, 64.0f}, {564.0f, 564.0f, 64.0f}, {500.0f, 564.0f, 64.0f}};
    top.uvs.assign(4, {0.0f, 0.0f});
    node.faces.push_back(top);
    return node;
}

// The tagged east face of BLOCK against `cover` (a west face in the plane x 0) in its own node: dropped or not.
bool droppedAgainst(GlbFace cover, const std::string &coverNode = "ROOM_a",
    const OpenYAMM::Editor::EditorIndoorGeometryMetadata &metadata = {}, const std::string &throughTexture = "")
{
    std::vector<GlbNode> nodes = {nodeOf(coverNode, {std::move(cover)}), nodeOf("BLOCK", {square(0.0, true, true)})};
    const ContactFaceDrop dropped = dropCoveredContactFaces(nodes, metadata,
        [&throughTexture](const std::string &texture) { return texture == throughTexture; });
    return dropped.faces == 1 && nodes[1].faces.size() == 1;
}
}

TEST_CASE("D-213 the pass: which faces cover, partial covers, movers, a pair covering each other, a node's last face")
{
    // Covered wholly: by one face, or by two halves; not by one half, nor by the face of a block facing the same way.
    CHECK(droppedAgainst(square(0.0, false, false)));
    {
        std::vector<GlbNode> nodes = {nodeOf("ROOM_a", {square(0.0, false, false, 0.0, 32.0),
                                          square(0.0, false, false, 32.0, 64.0)}),
            nodeOf("BLOCK", {square(0.0, true, true)})};
        const ContactFaceDrop dropped =
            dropCoveredContactFaces(nodes, {}, [](const std::string &) { return false; });
        CHECK(dropped.faces == 1);
        CHECK(dropped.area == doctest::Approx(64.0 * 64.0));
    }
    CHECK_FALSE(droppedAgainst(square(0.0, false, false, 0.0, 32.0)));
    CHECK_FALSE(droppedAgainst(square(0.0, true, false)));
    // Within a unit of the plane, not 2 off it.
    CHECK(droppedAgainst(square(0.75, false, false)));
    CHECK_FALSE(droppedAgainst(square(2.0, false, false)));

    // Not a cover: translucent, liquid, see-through, moving, a portal, not drawn, not solid, changed by an event.
    GlbFace translucent = square(0.0, false, false);
    translucent.translucency = GlbFaceTranslucency{};
    CHECK_FALSE(droppedAgainst(translucent));
    GlbFace liquid = square(0.0, false, false);
    liquid.attributes = 0x00000010u;
    CHECK_FALSE(droppedAgainst(liquid));
    CHECK_FALSE(droppedAgainst(square(0.0, false, false), "ROOM_a", {}, "wall"));
    CHECK_FALSE(droppedAgainst(square(0.0, false, false), "MECH_gate"));
    CHECK_FALSE(droppedAgainst(square(0.0, false, false), "PORTAL_ab"));
    OpenYAMM::Editor::EditorIndoorGeometryMetadata moved;
    moved.mechanisms.push_back({});
    moved.mechanisms.back().sourceNodeNames = {"TRIGGER_lift_deck"};
    CHECK_FALSE(droppedAgainst(square(0.0, false, false), "TRIGGER_lift_deck", moved));
    for (const char *pFlag : {"invisible", "untouchable", "water", "lava"})
    {
        OpenYAMM::Editor::EditorIndoorGeometryMetadata flagged;
        flagged.surfaces.push_back({});
        flagged.surfaces.back().sourceNodeName = "TRIGGER_part_cover";
        flagged.surfaces.back().flags = {pFlag};
        CHECK_FALSE(droppedAgainst(square(0.0, false, false), "TRIGGER_part_cover", flagged));
    }
    OpenYAMM::Editor::EditorIndoorGeometryMetadata painted;
    painted.surfaces.push_back({});
    painted.surfaces.back().sourceNodeName = "TRIGGER_part_cover";
    painted.surfaces.back().cogNumber = 7;
    CHECK_FALSE(droppedAgainst(square(0.0, false, false), "TRIGGER_part_cover", painted));

    // A tagged face of a moving part (a door leaf's bottom on its sill) stays.
    {
        std::vector<GlbNode> nodes = {nodeOf("ROOM_a", {square(0.0, false, false)}),
            nodeOf("MECH_gate", {square(0.0, true, true)})};
        CHECK(dropCoveredContactFaces(nodes, {}, [](const std::string &) { return false; }).faces == 0);
        CHECK(nodes[1].faces.size() == 2);
    }

    // Two tagged faces covering each other both go (judged against the faces before the pass).
    {
        std::vector<GlbNode> nodes = {nodeOf("WEST", {square(0.0, false, true)}),
            nodeOf("EAST", {square(0.0, true, true)})};
        CHECK(dropCoveredContactFaces(nodes, {}, [](const std::string &) { return false; }).faces == 2);
        CHECK(nodes[0].faces.size() == 1);
        CHECK(nodes[1].faces.size() == 1);
    }

    // A node whose every face would go keeps them.
    {
        GlbNode lone;
        lone.name = "LONE";
        lone.faces = {square(0.0, true, true)};
        std::vector<GlbNode> nodes = {nodeOf("ROOM_a", {square(0.0, false, false)}), lone};
        CHECK(dropCoveredContactFaces(nodes, {}, [](const std::string &) { return false; }).faces == 0);
        CHECK(nodes[1].faces.size() == 1);
    }
}
