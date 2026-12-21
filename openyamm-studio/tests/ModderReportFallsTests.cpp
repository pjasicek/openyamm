// The modder's report after v3.27, item 8 (docs/plans/modding_finish/MODDER_REPORT_20261221.md): pits the party
// falls into and cannot walk out of (at a waterfall's foot, in a closed cut, anywhere on the land), models whose
// footprint the land buries or leaves in the air, and a waterfall's sheet on a high drop.
#include "doctest/doctest.h"

#include "core/Audit.h"
#include "core/IndoorLowering.h"
#include "core/OutdoorEvents.h"
#include "core/OutdoorLowering.h"
#include "core/OutdoorPits.h"
#include "core/OutdoorThings.h"
#include "core/Schema.h"
#include "game/FaceEnums.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <string>
#include <utility>
#include <vector>

using namespace OpenYAMM::Studio;
namespace Game = OpenYAMM::Game;

namespace
{
// As tests/OutdoorTests.cpp outdoorProject: a project of three files from their texts.
Project fallsProject(const std::string &plan, const std::string &sketch)
{
    const std::vector<std::pair<std::string, std::string>> files = {
        {"project.yml", "format: 0\nid: groundtest\nworld: mm8\nkind: outdoor\n"},
        {"plan.yml", plan},
        {"sketch.yml", "format: 0\npoints:\n  - {id: entrance:north, at: [100, 50], facing: s}\n" + sketch},
    };
    Project project;

    for (const std::pair<std::string, std::string> &entry : files)
    {
        ProjectFile file;
        file.name = entry.first;
        file.text = entry.second;
        file.document = YAML::Load(entry.second);

        for (const ProjectFileKind &kind : projectFileKinds())
        {
            if (file.name == kind.pName)
            {
                file.schema = kind.pSchema;
            }
        }

        project.files[file.name] = file;
    }

    return project;
}

// Level land at 640 over the whole map, with `more` in the sketch's `heights`.
const std::string LevelPlan = "format: 0\nentrances:\n  - {id: entrance:north, kind: arrival, facing: s}\n"
    "height_bands:\n  - {id: band:low, range: [576, 704]}\n";
const std::string LevelLand =
    "heights:\n  bands:\n    - {band: band:low, polygon: [[0, 0], [128, 0], [128, 128], [0, 128]]}\n";

bool anyText(const std::vector<std::string> &texts, const std::string &fragment)
{
    return std::any_of(texts.begin(), texts.end(), [&fragment](const std::string &text)
    {
        return text.find(fragment) != std::string::npos;
    });
}

LoweredOutdoorMap lowered(const Project &project)
{
    LoweredOutdoorMap result;
    std::vector<ProjectIssue> issues;
    const bool ok = lowerOutdoorProject(project, result, issues);

    for (const ProjectIssue &issue : issues)
    {
        MESSAGE(issue.path << ": " << issue.message);
    }

    REQUIRE(ok);
    return result;
}

// Low land (640) in the north, high land (`high`) in the south, a cliff along row 64 between them, and a waterfall
// off it northward with `entry` ("top: ..., foot: ..."); the model it raises.
struct Falls
{
    LoweredOutdoorMap lowered;
    std::vector<Game::OutdoorBModel> models;
};

Falls fallsOff(int high, const std::string &entry)
{
    const std::string plan = LevelPlan + "  - {id: band:high, range: [" + std::to_string(high - 64) + ", "
        + std::to_string(high + 64) + "]}\n";
    const std::string sketch = "heights:\n  bands:\n"
        "    - {band: band:low, polygon: [[0, 0], [128, 0], [128, 64], [0, 64]]}\n"
        "    - {band: band:high, polygon: [[0, 64], [128, 64], [128, 128], [0, 128]]}\n"
        "  cliffs:\n    - {line: [[0, 64], [128, 64]], drop: " + std::to_string(high - 640) + ", down: left}\n"
        "structures:\n  - {id: thing:falls, kind: waterfall, line: [[50, 64], [50, 60]], width: 512, rocks: false, "
        "banks: false, " + entry + "}\n";
    const Project project = fallsProject(plan, sketch);
    Falls result;
    result.lowered = lowered(project);
    std::vector<ProjectIssue> issues;
    std::vector<std::string> warnings;
    IdsLock ids;
    OutdoorEventWords words(project, {}, ids, issues);
    OutdoorThings things;
    raiseOutdoorThings(project, result.lowered, {}, ids, words, things, issues, warnings);

    for (const ProjectIssue &issue : issues)
    {
        MESSAGE(issue.path << ": " << issue.message);
    }

    REQUIRE(issues.empty());
    result.models = things.models;
    return result;
}

// A flat square of land `side` nodes along, `level` high.
OutdoorPitLand flatLand(int side, double level)
{
    OutdoorPitLand land;
    land.side = side;
    land.heights.assign(static_cast<size_t>(side) * static_cast<size_t>(side), level);
    return land;
}

void setNode(OutdoorPitLand &land, int x, int y, double height)
{
    land.heights[static_cast<size_t>(y) * static_cast<size_t>(land.side) + static_cast<size_t>(x)] = height;
}

// Map units of the middle of node (x, y) on a land of `side` nodes.
std::array<double, 2> placeOf(int side, double x, double y)
{
    return {(x - side / 2) * 512.0, (side / 2 - y) * 512.0};
}

// Flat land at 0, rising steeply (640 a cell) east of grid column 70 (x 3072), as tests/FinishAuditTests.cpp.
LoadedMap slopedMap()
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

// A box `size` across and 256 high, its base at `z`, its west side at `west`, y from 0 to `size`.
Game::OutdoorBModel box(int west, int size, int z)
{
    Game::OutdoorBModel model;
    model.name = "house";

    for (const int level : {z, z + 256})
    {
        for (const std::array<int, 2> corner : {std::array<int, 2>{west, 0}, std::array<int, 2>{west + size, 0},
            std::array<int, 2>{west + size, size}, std::array<int, 2>{west, size}})
        {
            Game::OutdoorBModelVertex vertex;
            vertex.x = corner[0];
            vertex.y = corner[1];
            vertex.z = level;
            model.vertices.push_back(vertex);
        }
    }

    const auto face = [&model](std::vector<uint16_t> corners, std::array<int, 3> normal)
    {
        Game::OutdoorBModelFace added;
        added.vertexIndices = std::move(corners);
        added.planeNormalX = normal[0] * 65536;
        added.planeNormalY = normal[1] * 65536;
        added.planeNormalZ = normal[2] * 65536;
        added.textureName = "wall";
        model.faces.push_back(added);
    };
    face({0, 3, 2, 1}, {0, 0, -1});
    face({4, 5, 6, 7}, {0, 0, 1});
    face({0, 1, 5, 4}, {0, -1, 0});
    face({1, 2, 6, 5}, {1, 0, 0});
    face({2, 3, 7, 6}, {0, 1, 0});
    face({3, 0, 4, 7}, {-1, 0, 0});
    model.minX = west;
    model.maxX = west + size;
    model.minY = 0;
    model.maxY = size;
    model.minZ = z;
    model.maxZ = z + 256;
    return model;
}

std::vector<AuditFinding> footprintFindings(const LoadedMap &map)
{
    std::vector<AuditFinding> found;

    for (const AuditFinding &finding : auditFinishing(map, FinishingData()))
    {
        if (finding.code == "finish.footprint")
        {
            found.push_back(finding);
        }
    }

    return found;
}
}

TEST_CASE("land pits: a hollow with sheer sides is a pit, one with a ramp or gentle sides is not")
{
    // A hollow 1536 deep (nodes 10 to 15 at 512 in land at 2048): a party that walks off its rim cannot climb back.
    OutdoorPitLand land = flatLand(32, 2048.0);

    for (int y = 10; y <= 15; ++y)
    {
        for (int x = 10; x <= 15; ++x)
        {
            setNode(land, x, y, 512.0);
        }
    }

    const std::array<double, 2> start = placeOf(32, 25.5, 25.5);
    const std::vector<OutdoorPit> pits = findOutdoorPits(land, start);
    REQUIRE(pits.size() == 1);
    CHECK(pits[0].cells == doctest::Approx(25.0));
    CHECK(pits[0].floor == doctest::Approx(512.0));
    CHECK(pits[0].cell[0] == doctest::Approx(12.5));
    CHECK(pits[0].cell[1] == doctest::Approx(12.5));
    CHECK(outdoorPitWarning(pits[0]).find("cannot walk out of: 25 cells round cell [12.5, 12.5]")
        != std::string::npos);
    // Started in it, the party never reaches the land above: no pit.
    CHECK(findOutdoorPits(land, placeOf(32, 12.5, 12.5)).empty());

    // A ramp two nodes wide up its east side, 384 a cell.
    OutdoorPitLand ramped = land;

    for (int y = 12; y <= 13; ++y)
    {
        for (int x = 16; x <= 18; ++x)
        {
            setNode(ramped, x, y, 512.0 + 384.0 * (x - 15));
        }
    }

    CHECK(findOutdoorPits(ramped, start).empty());

    // Sides of 512 a cell exactly are not steep (the game's terrainSlopeTooHigh is "more than 512").
    OutdoorPitLand gentle = flatLand(32, 1024.0);

    for (int y = 10; y <= 15; ++y)
    {
        for (int x = 10; x <= 15; ++x)
        {
            setNode(gentle, x, y, 512.0);
        }
    }

    CHECK(findOutdoorPits(gentle, start).empty());

    // Out of the square the party walks: not judged.
    OutdoorPitLand bounded = land;
    bounded.bounds = 512.0;
    CHECK(findOutdoorPits(bounded, placeOf(32, 16.5, 16.5)).empty());
}

TEST_CASE("land pits: a sloping valley the party slides into and the plateau it cannot climb onto")
{
    // A shelf 1024 below the land along the map's west side: the party slides down a sheer step onto it and cannot
    // climb back, though it is open to the map's edges north and south.
    OutdoorPitLand land = flatLand(32, 2048.0);

    for (int y = 0; y < 32; ++y)
    {
        for (int x = 0; x <= 5; ++x)
        {
            setNode(land, x, y, 1024.0);
        }
    }

    const std::vector<OutdoorPit> pits = findOutdoorPits(land, placeOf(32, 20.5, 20.5));
    REQUIRE(pits.size() == 1);
    CHECK(pits[0].cells == doctest::Approx(5.0 * 31.0));

    // The other way round (started on the shelf), the land above is out of reach and nothing is a pit.
    CHECK(findOutdoorPits(land, placeOf(32, 2.5, 20.5)).empty());
}

TEST_CASE("land pits: a closed cut deeper than a step is warned of, an open one is not")
{
    const Project closed = fallsProject(LevelPlan, LevelLand + "  terraces:\n    - {polygon: [[30, 30], [70, 30], "
        "[70, 70], [30, 70]], height: 1856}\n  cuts:\n    - {polygon: [[40, 40], [44, 40], [44, 50], [40, 50]], "
        "floor: 160}\n");
    const LoweredOutdoorMap sunk = lowered(closed);
    CHECK(anyText(sunk.warnings, "heights.cuts[0]: no edge of the cut is `open` and its walls stand at least 1696 "
        "over its floor"));

    const Project open = fallsProject(LevelPlan, LevelLand + "  terraces:\n    - {polygon: [[30, 30], [70, 30], "
        "[70, 70], [30, 70]], height: 1856}\n  cuts:\n    - {polygon: [[40, 40], [44, 40], [44, 50], [40, 50]], "
        "floor: 160, open: [2], slope: 4}\n");
    CHECK_FALSE(anyText(lowered(open).warnings, "no edge of the cut is `open`"));

    // A closed cut a step deep (the party walks out of it).
    const Project shallow = fallsProject(LevelPlan, LevelLand + "  cuts:\n    - {polygon: [[40, 40], [44, 40], "
        "[44, 50], [40, 50]], floor: 256}\n");
    CHECK_FALSE(anyText(lowered(shallow).warnings, "no edge of the cut is `open`"));

    // A cut with a ramp out.
    const Project ramp = fallsProject(LevelPlan, LevelLand + "  terraces:\n    - {polygon: [[30, 30], [70, 30], "
        "[70, 70], [30, 70]], height: 1856}\n  cuts:\n    - polygon: [[40, 40], [60, 40], [60, 60], [40, 60]]\n"
        "      floor: 1024\n      ramps:\n        - {line: [[50, 40], [50, 46]]}\n");
    CHECK_FALSE(anyText(lowered(ramp).warnings, "no edge of the cut is `open`"));
}

TEST_CASE("a waterfall's foot: a cut below the land round it is a pit, one level with it is not")
{
    // The foot at the low land (640): the cut in front of the sheet opens onto it.
    const Falls level = fallsOff(1664, "top: 1664, foot: 640");
    CHECK(anyText(level.lowered.warnings, "the land is cut for the waterfall thing:falls"));
    CHECK_FALSE(anyText(level.lowered.warnings, "leaves a pit at its foot"));

    // The foot 640 under the low land, with no water there: the party that falls in stays.
    const Falls deep = fallsOff(1664, "top: 1664, foot: 0, lean: 1024");
    CHECK(anyText(deep.lowered.warnings, "the waterfall thing:falls leaves a pit at its foot: the land cut in front "
        "of the sheet (down to 0) rises more than 512 a cell on every side"));
}

TEST_CASE("a waterfall's sheet on a drop of 2176 keeps its picture's scale: one texel a unit both ways")
{
    const Falls high = fallsOff(2816, "top: 2816, foot: 640");
    REQUIRE(high.models.size() == 1);
    const Game::OutdoorBModel &model = high.models[0];
    size_t sheets = 0;

    for (const Game::OutdoorBModelFace &face : model.faces)
    {
        int low = 1 << 30;
        int top = -(1 << 30);

        for (const uint16_t index : face.vertexIndices)
        {
            low = std::min(low, model.vertices[index].z);
            top = std::max(top, model.vertices[index].z);
        }

        if (top - low < 2000)
        {
            continue;
        }

        ++sheets;

        // Between every two corners: the texels apart as far as the corners are (the int16 texels round).
        for (size_t one = 0; one < face.vertexIndices.size(); ++one)
        {
            for (size_t other = one + 1; other < face.vertexIndices.size(); ++other)
            {
                const Game::OutdoorBModelVertex &a = model.vertices[face.vertexIndices[one]];
                const Game::OutdoorBModelVertex &b = model.vertices[face.vertexIndices[other]];
                const double units = std::sqrt(double(b.x - a.x) * (b.x - a.x) + double(b.y - a.y) * (b.y - a.y)
                    + double(b.z - a.z) * (b.z - a.z));
                const double du = face.textureUs[other] - face.textureUs[one];
                const double dv = face.textureVs[other] - face.textureVs[one];
                const double texels = std::sqrt(du * du + dv * dv);
                CAPTURE(units);
                CAPTURE(texels);
                CHECK(std::abs(texels - units) <= units * 0.02 + 2.0);
            }

            // Down the sheet the picture runs along one texture axis (v), across it along the other.
            const Game::OutdoorBModelVertex &a = model.vertices[face.vertexIndices[0]];
            const Game::OutdoorBModelVertex &b = model.vertices[face.vertexIndices[one]];

            if (std::abs(b.z - a.z) > 1000 && std::abs(b.x - a.x) + std::abs(b.y - a.y) < 64)
            {
                CHECK(std::abs(face.textureUs[one] - face.textureUs[0]) <= 64);
            }
        }
    }

    CHECK(sheets == 1);
}

TEST_CASE("map finishing: a model's footprint buried past its foundation or with an edge in the air")
{
    // On the flat land at 0: nothing.
    LoadedMap map = slopedMap();
    map.outdoor->bmodels = {box(-1024, 1024, 0)};
    CHECK(footprintFindings(map).empty());

    // Its base at 0 across the foot of the slope (x 3072): its east side 1280 under the land.
    map.outdoor->bmodels = {box(2560, 1536, 0)};
    std::vector<AuditFinding> found = footprintFindings(map);
    REQUIRE(found.size() == 1);
    CHECK(found[0].severity == "warning");
    CHECK(found[0].object == "model 0 (house)");
    CHECK(found[0].message.find("its base lies 1280 under the ground at [4096, ") != std::string::npos);

    // Its base at the slope's top, its west edge 1280 over the flat land.
    map.outdoor->bmodels = {box(2560, 1536, 1280)};
    found = footprintFindings(map);
    REQUIRE(found.size() == 1);
    CHECK(found[0].message.find("an edge of its base stands 1280 over the ground at [2560, ") != std::string::npos);

    // Sunk by a foundation's depth (128 into flat land): not a finding.
    map.outdoor->bmodels = {box(-1024, 1024, -128)};
    CHECK(footprintFindings(map).empty());

    // A water model (a fall's sheet, a fountain) is the water's business.
    map.outdoor->bmodels = {box(2560, 1536, 1280)};
    map.outdoor->bmodels[0].faces[0].attributes = Game::faceAttributeBit(Game::FaceAttribute::Fluid);
    CHECK(footprintFindings(map).empty());
}
