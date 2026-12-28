#include "ContentModsTestSupport.h"

#include "game/content/ContentModDefeats.h"
#include "game/content/ContentModManifest.h"

#include <set>

// mod.yml `defeats` (game/content/ContentModDefeats.h): the list's form, which rule a defeat takes, and what the
// loader and `oymap mod check` refuse. The defeat itself is tests/scenarios/mods/content_defeat.yml.
using namespace OpenYAMM::Game;

namespace
{
std::optional<ContentModManifest> defeatMod(const std::string &defeats, std::string &error,
    const std::string &api = "1.3", const std::string &extra = {})
{
    return parseContentModManifest("format: 2\nid: isle\nname: Isle\nversion: '1'\napi: '" + api
        + "'\nsave_schema: 1\n" + extra + "maps:\n  - {world: mm6, file: Isle.odm, kind: new}\n"
        "  - {world: mm6, file: keep.blv, kind: new}\n"
        "  - {world: mm6, file: oute3.odm, kind: overlay, operations: maps/oute3.yml}\n" + defeats, "isle", error);
}

bool never(const std::string &)
{
    return false;
}
}

TEST_CASE("content mod defeats: the first rule for the map whose QBits hold is taken")
{
    std::string error;
    const std::optional<ContentModManifest> mod = defeatMod(
        "defeats:\n"
        "  - {maps: [KEEP.blv], wake: {map: keep.blv, at: [1, -2, 3], facing: -90}, qbits: [140010, 140011],\n"
        "      not_qbits: [140012], video: assets/videos/isle_fall.ogv}\n"
        "  - {wake: {map: Isle.odm, at: [100, 200, 300]}, video: none}\n", error);
    REQUIRE_MESSAGE(mod.has_value(), error);
    REQUIRE(mod->defeats.size() == 2);
    CHECK(mod->defeats[0].facingDegrees == 270);
    CHECK(mod->defeats[0].position == std::array<int, 3>{1, -2, 3});
    CHECK(mod->defeats[0].hasOwnVideo());
    // Without maps, every new map of the mod and no map it only adds to.
    CHECK(mod->defeats[1].maps == std::vector<std::string>{"isle.odm", "keep.blv"});
    CHECK_FALSE(mod->defeats[1].hasOwnVideo());
    const std::vector<std::string> files = declaredContentModFiles(*mod);
    CHECK(std::find(files.begin(), files.end(), "assets/videos/isle_fall.ogv") != files.end());

    const std::vector<ContentModManifest> mods = {*mod};
    std::set<uint32_t> qbits;
    const auto has = [&qbits](uint32_t qbit) { return qbits.contains(qbit); };
    const auto rule = [&](const std::string &map) -> const ContentModDefeat *
    {
        const std::optional<ContentModDefeatMatch> match = findContentModDefeat(mods, map, has);
        return match ? match->pDefeat : nullptr;
    };
    CHECK(rule("keep.blv") == &mods[0].defeats[1]);
    qbits = {140010};
    CHECK(rule("keep.blv") == &mods[0].defeats[1]);
    qbits = {140010, 140011};
    CHECK(rule("Keep.BLV") == &mods[0].defeats[0]);
    CHECK(rule("isle.odm") == &mods[0].defeats[1]);
    qbits.insert(140012);
    CHECK(rule("keep.blv") == &mods[0].defeats[1]);
    CHECK(rule("oute3.odm") == nullptr);
    CHECK_FALSE(findContentModDefeat({}, "isle.odm", has).has_value());
}

TEST_CASE("content mod defeats: a malformed list is refused with its rule")
{
    const std::string wake = "wake: {map: isle.odm, at: [0, 0, 0]}";
    std::string error;
    CHECK_FALSE(defeatMod("defeats: [{" + wake + "}]", error, "1.2").has_value());
    CHECK(error == "defeats requires api 1.3");

    for (const std::string &bad : {std::string("defeats: []"), std::string("defeats: {}"),
             std::string("defeats: [{maps: [isle.odm]}]"), std::string("defeats: [{wake: {map: isle.odm}}]"),
             std::string("defeats: [{wake: {map: isle.odm, at: [0, 0]}}]"),
             std::string("defeats: [{wake: {map: isle.odm, at: [0, 0, 1.5]}}]"),
             std::string("defeats: [{wake: {map: isle.odm, at: [0, 0, 40000]}}]"),
             std::string("defeats: [{wake: {map: isle.odm, at: [0, 0, 0], facing: 360}}]"),
             std::string("defeats: [{wake: {map: isle, at: [0, 0, 0]}}]"),
             "defeats: [{" + wake + ", maps: [oute3.odm]}]", "defeats: [{" + wake + ", maps: [isle.odm, ISLE.odm]}]",
             "defeats: [{" + wake + ", maps: []}]", "defeats: [{" + wake + ", qbits: [0]}]",
             "defeats: [{" + wake + ", qbits: 140010}]", "defeats: [{" + wake + ", not_qbits: [x]}]",
             "defeats: [{" + wake + ", video: ''}]", "defeats: [{" + wake + ", video: assets/videos/a/b.ogv}]",
             "defeats: [{" + wake + ", video: assets/videos/../b.ogv}]",
             "defeats: [{" + wake + ", video: assets/videos/.ogv}]", "defeats: [{" + wake + ", video: fall.ogv}]",
             "defeats: [{" + wake + ", gold: 1}]"})
    {
        CAPTURE(bad);
        CHECK_FALSE(defeatMod(bad, error).has_value());
        CHECK(error.starts_with("defeats "));
    }
}

TEST_CASE("content mod defeats: wake maps and cutscenes must exist and be within reach")
{
    std::string error;
    const std::string rules = "defeats:\n  - {wake: {map: oute3.odm, at: [0, 0, 0]}, video: 6LoseGame}\n"
        "  - {wake: {map: isle.odm, at: [0, 0, 0]}}\n";
    const std::optional<ContentModManifest> mod = defeatMod(rules, error);
    REQUIRE_MESSAGE(mod.has_value(), error);
    CHECK(contentModDefeatProblems({*mod}, [](const std::string &map) { return map == "oute3.odm"; },
        [](const std::string &movie) { return movie == "6losegame"; }).empty());
    const std::vector<std::string> missing = contentModDefeatProblems({*mod}, never, never);
    REQUIRE(missing.size() == 2);
    CHECK(missing[0].find("no map the game knows") != std::string::npos);
    CHECK(missing[1].find("no cutscene '6LoseGame'") != std::string::npos);

    // Another mod's map: only with `requires`.
    const std::optional<ContentModManifest> town = parseContentModManifest("format: 2\nid: town\nname: Town\n"
        "version: '1'\napi: '1.0'\nsave_schema: 1\nmaps: [{world: mm6, file: town.odm, kind: new}]\n", "town", error);
    REQUIRE_MESSAGE(town.has_value(), error);
    const std::string toTown = "defeats: [{wake: {map: town.odm, at: [0, 0, 0]}}]\n";
    const std::optional<ContentModManifest> stranger = defeatMod(toTown, error);
    const std::optional<ContentModManifest> guest =
        defeatMod(toTown, error, "1.3", "requires: [{mod: town, version: '1'}]\n");
    REQUIRE_MESSAGE((stranger && guest), error);
    CHECK(contentModDefeatProblems({*town, *stranger}, never, never).size() == 1);
    CHECK(contentModDefeatProblems({*town, *guest}, never, never).empty());
}
