#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/NamedMods.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/maps/MapRegistry.h"
#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"
#include "game/party/Party.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// Content mods, step 2 of docs/plans/MODDING_IMPLEMENTATION.md: which enabled format 2 mods are on together, the
// numbers they own (the collision audit as regression cases), the references they may write, and a selection checked
// under another ruleset before anything of the running game changes.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

// A format 2 manifest with `extra` keys and the texts of its table files, as readNamedModCatalog leaves it.
ContentModManifest contentMod(
    const std::string &id,
    const std::string &extra = "",
    const std::vector<std::pair<std::string, std::string>> &tableTexts = {},
    const std::string &version = "1.0.0")
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"" + version + "\"\napi: \"1.0\"\nsave_schema: 1\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);

    for (ContentModTableEntry &table : manifest->tables)
    {
        for (const auto &[path, text] : tableTexts)
        {
            if (path == table.path)
            {
                table.text = text;
            }
        }
    }

    for (ContentModMapEntry &map : manifest->maps)
    {
        for (const auto &[path, text] : tableTexts)
        {
            if (path == map.operationsPath)
            {
                map.operationsText = text;
            }
        }
    }

    return *manifest;
}

ContentModManifest translationAddOn(const std::string &id, const std::string &target)
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: " + id
        + "\nversion: \"1.0\"\napi: \"1.0\"\ntranslation_for: " + target + "\n", id, error);
    REQUIRE_MESSAGE(manifest, error);
    return *manifest;
}

// `extra`, or when it declares no ranges a range of the one number, as an added record needs (package EF2-D).
std::string withOwnRange(const std::string &extra, const std::string &domain, uint32_t number)
{
    return extra.find("idRanges:") != std::string::npos ? extra
        : extra + "idRanges:\n  " + domain + ": {begin: " + std::to_string(number) + ", end: "
            + std::to_string(number) + "}\n";
}

// A mod that adds one placed monster name under a fixed number.
ContentModManifest placedNameMod(const std::string &id, uint32_t number, const std::string &extra = "")
{
    return contentMod(id, withOwnRange(extra, "placed_monster_names", number)
            + "tables:\n  - {table: placed_monster_names, append: tables/names.yml}\n",
        {{"tables/names.yml", "- number: " + std::to_string(number) + "\n  name: Warden of " + id + "\n"}});
}

// A mod that adds one map under a fixed number.
ContentModManifest newMapMod(const std::string &id, uint32_t number, const std::string &extra = "")
{
    return contentMod(id,
        withOwnRange(extra, "maps", number) + "tables:\n  - {table: map_stats, append: tables/maps.yml}\n",
        {{"tables/maps.yml", "- number: " + std::to_string(number) + "\n  world: mm6\n  file: " + id
            + "_hall.blv\n  name: Hall of " + id + "\n"}});
}

std::string reasonOf(const ContentModSelection &selection, const std::string &id)
{
    const ContentModRefusal *pRefusal = selection.findRefusal(id);
    const std::string missing = id + " is not refused";
    REQUIRE_MESSAGE(pRefusal != nullptr, missing);
    return pRefusal->reason;
}

// The ranges the shipped packages declare, as the collision audit of 2026-12-19 found them.
std::vector<ContentIdReservation> auditedReservations()
{
    return {
        contentIdReservation("ruleset maw", "monster_names", 205, 301),
        contentIdReservation("ruleset maw", "npc_topics", 10001, 10099),
        contentIdReservation("ruleset maw", "qbits", 10001, 10099),
        contentIdReservation("world xeen", "placed_monster_names", 401, 499),
        contentIdReservation("world xeen", "roster", 401, 499),
        contentIdReservation("world xeen", "awards", 401, 499),
        contentIdReservation("world xeen", "maps", 9101, 9199),
        contentIdReservation("world hesper", "placed_monster_names", 501, 599),
        contentIdReservation("world mm9", "qbits", 90000, 99999),
        contentIdReservation("layer rise_of_baa", "monsters", 14000, 14999),
    };
}

ContentModSelectionContext auditedContext()
{
    ContentModSelectionContext context;
    context.worlds = {"mm6", "mm7", "mm8", "mm9", "xeen", "hesper"};
    context.reservations = auditedReservations();
    context.packageIds = {"engine", "mm6", "mm7", "mm8", "mm9", "xeen", "hesper", "maw", "rise_of_baa", "kore"};
    return context;
}
}

TEST_CASE("content mod selection: requirements, order, versions, cycles and worlds decide which mods are on")
{
    const ContentModManifest base = contentMod("saltwatch", "worlds: [mm6]\n", {}, "1.2.0");
    const ContentModManifest compat = contentMod("lantern", "requires:\n  - {mod: saltwatch, version: \"1.1\"}\n");
    ContentModSelectionContext context = auditedContext();

    // In order, at a version that is new enough: both on.
    ContentModSelection selection = resolveContentModSelection({base, compat}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"saltwatch", "lantern"});
    CHECK(selection.refused.empty());

    // Listed after the mod that requires it: the remedy says which way to move.
    selection = resolveContentModSelection({compat, base}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"saltwatch"});
    CHECK(textContains(reasonOf(selection, "lantern"), "lists after it: move saltwatch before lantern"));

    // Too old, off, not installed, a format 1 mod.
    const ContentModManifest old = contentMod("saltwatch", "worlds: [mm6]\n", {}, "1.0.9");
    selection = resolveContentModSelection({old, compat}, context);
    CHECK(textContains(reasonOf(selection, "lantern"), "requires saltwatch 1.1.0 or later; saltwatch 1.0.9 is"));
    context.installedOffIds = {"saltwatch"};
    selection = resolveContentModSelection({compat}, context);
    CHECK(textContains(reasonOf(selection, "lantern"), "installed and off: switch it on (mods enable saltwatch)"));
    context.installedOffIds.clear();
    selection = resolveContentModSelection({compat}, context);
    CHECK(textContains(reasonOf(selection, "lantern"), "which is not installed"));
    context.overlayModIds = {"saltwatch"};
    selection = resolveContentModSelection({compat}, context);
    CHECK(textContains(reasonOf(selection, "lantern"), "format 1 mod"));
    context.overlayModIds.clear();

    // A refused mod takes the mods that require it along, with its own reason in theirs.
    const ContentModManifest frozen = contentMod("saltwatch", "worlds: [mm6]\ntables:\n"
        "  - {table: spells, append: tables/spells.yml}\n", {}, "1.2.0");
    selection = resolveContentModSelection({frozen, compat}, context);
    CHECK(selection.gameplay.empty());
    CHECK(textContains(reasonOf(selection, "saltwatch"), "spells"));
    CHECK(textContains(reasonOf(selection, "lantern"), "which is refused (table 'spells'"));

    // A cycle is named as one, whichever mod comes first.
    const ContentModManifest ring = contentMod("ring", "requires:\n  - {mod: bell, version: \"1\"}\n");
    const ContentModManifest bell = contentMod("bell", "requires:\n  - {mod: ring, version: \"1\"}\n");
    selection = resolveContentModSelection({ring, bell}, context);
    CHECK(selection.gameplay.empty());
    CHECK(textContains(reasonOf(selection, "ring"), "cycle (ring requires bell requires ring)"));
    selection = resolveContentModSelection({bell, ring}, context);
    CHECK(textContains(reasonOf(selection, "bell"), "cycle"));

    // A world this game does not mount, and an id the game's own packages use.
    const ContentModManifest away = contentMod("away", "worlds: [kore]\n");
    selection = resolveContentModSelection({away}, context);
    CHECK(textContains(reasonOf(selection, "away"), "needs the world kore"));
    context.worldsKnown = false;
    CHECK(resolveContentModSelection({away}, context).gameplay == std::vector<std::string>{"away"});
    context.worldsKnown = true;
    selection = resolveContentModSelection({contentMod("kore")}, context);
    CHECK(textContains(reasonOf(selection, "kore"), "one of this game's own packages"));

    // An API this build does not play.
    ContentModManifest newer = contentMod("newer");
    newer.apiMinor = 4;
    selection = resolveContentModSelection({newer}, context);
    CHECK(textContains(reasonOf(selection, "newer"), "1.4"));
}

TEST_CASE("content mod selection: translation add-ons follow their target and never carry gameplay")
{
    const ContentModManifest saltwatch = contentMod("saltwatch");
    const ContentModManifest czech = translationAddOn("saltwatch_cs", "saltwatch");
    ContentModSelectionContext context = auditedContext();

    // On with its target, wherever it is listed; never in the gameplay order.
    for (const std::vector<ContentModManifest> &order :
        {std::vector<ContentModManifest>{saltwatch, czech}, std::vector<ContentModManifest>{czech, saltwatch}})
    {
        const ContentModSelection selection = resolveContentModSelection(order, context);
        CHECK(selection.gameplay == std::vector<std::string>{"saltwatch"});
        CHECK(selection.translations == std::vector<std::string>{"saltwatch_cs"});
        CHECK(selection.refused.empty());
    }

    // Its target off or missing: it waits, nothing is wrong with it.
    context.installedOffIds = {"saltwatch"};
    ContentModSelection selection = resolveContentModSelection({czech}, context);
    CHECK(selection.translations.empty());
    REQUIRE(selection.inactive.size() == 1);
    CHECK(textContains(selection.inactive[0].reason, "which is off"));
    CHECK(selection.refused.empty());
    context.installedOffIds.clear();
    selection = resolveContentModSelection({czech}, context);
    CHECK(textContains(selection.inactive[0].reason, "not installed"));

    // A refused target: the add-on waits with it.
    ContentModManifest broken = saltwatch;
    broken.apiMinor = 9;
    selection = resolveContentModSelection({broken, czech}, context);
    CHECK(selection.gameplay.empty());
    CHECK(textContains(selection.inactive[0].reason, "which is refused"));

    // Gameplay never depends on a translation, and an add-on translates a gameplay mod only.
    const ContentModManifest dependent =
        contentMod("dependent", "requires:\n  - {mod: saltwatch_cs, version: \"1\"}\n");
    selection = resolveContentModSelection({saltwatch, czech, dependent}, context);
    CHECK(textContains(reasonOf(selection, "dependent"), "gameplay never depends on a translation"));
    selection = resolveContentModSelection({saltwatch, czech, translationAddOn("saltwatch_sk", "saltwatch_cs")},
        context);
    CHECK(textContains(reasonOf(selection, "saltwatch_sk"), "a translation add-on itself"));
}

TEST_CASE("content mod selection: the collision audit of 2026-12-19 as regression cases")
{
    const ContentModSelectionContext context = auditedContext();

    // MAW keeps placed names 205-301 under its legacy spelling; a mod's fixed name under the new spelling meets it,
    // at both inclusive ends, and the message names the lookup, the number, both owners and a free number.
    for (const uint32_t number : {205u, 250u, 301u})
    {
        const ContentModSelection selection = resolveContentModSelection({placedNameMod("warden", number)}, context);
        CAPTURE(number);
        CHECK(selection.gameplay.empty());
        const std::string reason = reasonOf(selection, "warden");
        CHECK(textContains(reason, "placed_monster_names " + std::to_string(number) + " (warden tables/names.yml:1)"));
        CHECK(textContains(reason, "lies in 205-301 of ruleset maw, which keeps every number there, used or not"));
        CHECK(textContains(reason, "(302 is free)"));
    }

    CHECK(resolveContentModSelection({placedNameMod("warden", 204)}, context).gameplay.size() == 1);
    CHECK(resolveContentModSelection({placedNameMod("warden", 302)}, context).gameplay.size() == 1);

    // A declared range over MAW's under either spelling.
    for (const char *pSpelling : {"monster_names", "placed_monster_names"})
    {
        const ContentModManifest ranged = contentMod("ranged",
            std::string("idRanges:\n  ") + pSpelling + ": {begin: 300, end: 310}\n");
        const ContentModSelection selection = resolveContentModSelection({ranged}, context);
        CAPTURE(pSpelling);
        CHECK(textContains(reasonOf(selection, "ranged"),
            "its range placed_monster_names 300-310 overlaps 205-301 of ruleset maw"));
    }

    // Xeen's 401: roster, placed name, award and transport are four lookups, and a mod's placed name 401 meets only
    // the placed name. Hesper's placed names begin where Xeen's end.
    ContentModSelection selection = resolveContentModSelection({placedNameMod("vexor", 401)}, context);
    CHECK(textContains(reasonOf(selection, "vexor"), "lies in 401-499 of world xeen"));
    CHECK(textContains(reasonOf(selection, "vexor"), "(500 is free)"));
    CHECK_FALSE(textContains(reasonOf(selection, "vexor"), "roster"));
    selection = resolveContentModSelection({contentMod("recruits", "idRanges:\n  roster: {begin: 401, end: 401}\n")},
        context);
    CHECK(textContains(reasonOf(selection, "recruits"), "its range roster 401 overlaps 401-499 of world xeen"));
    CHECK(resolveContentModSelection({contentMod("medals", "idRanges:\n  autonotes: {begin: 401, end: 401}\n")},
        context).gameplay.size() == 1);

    // MAW's npc_topics 10001-10099 hold engine topics and a replaced handler: a reservation is no claim to them, and
    // a new claim on 10003 fails like any number in the block.
    selection = resolveContentModSelection(
        {contentMod("talk", "idRanges:\n  npc_topics: {begin: 10003, end: 10003}\n")}, context);
    CHECK(textContains(reasonOf(selection, "talk"), "overlaps 10001-10099 of ruleset maw"));

    // A hidden MM9 QBit: world.yml's own `qbits` block reserves bits no journal row names.
    selection = resolveContentModSelection({contentMod("bits", "idRanges:\n  qbits: {begin: 95000, end: 95010}\n")},
        context);
    CHECK(textContains(reasonOf(selection, "bits"), "overlaps 90000-99999 of world mm9"));

    // Rise of Baa's monsters are a layer's, reserved although the layer is a scenario's.
    selection = resolveContentModSelection(
        {contentMod("beasts", "idRanges:\n  monsters: {begin: 14999, end: 15001}\n")}, context);
    CHECK(textContains(reasonOf(selection, "beasts"), "overlaps 14000-14999 of layer rise_of_baa"));
}

TEST_CASE("content mod selection: two mods' fixed numbers and ranges meet in both orders")
{
    const ContentModSelectionContext context = auditedContext();
    const ContentModManifest claimer = newMapMod("claimer", 9601);
    const ContentModManifest blocker = newMapMod("blocker", 9605, "idRanges:\n  maps: {begin: 9600, end: 9610}\n");

    // The range came first: the later claim lies in it, unused hole or not.
    ContentModSelection selection = resolveContentModSelection({blocker, claimer}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"blocker"});
    CHECK(textContains(reasonOf(selection, "claimer"), "maps 9601 (claimer tables/maps.yml:1) lies in 9600-9610 of "
        "mod blocker"));
    CHECK(textContains(reasonOf(selection, "claimer"), "(9611 is free)"));

    // The claim came first: the later range holds it.
    selection = resolveContentModSelection({claimer, blocker}, context);
    CHECK(selection.gameplay == std::vector<std::string>{"claimer"});
    CHECK(textContains(reasonOf(selection, "blocker"), "its range maps 9600-9610 holds maps 9601 of claimer "
        "tables/maps.yml:1"));

    // Two fixed claims of one number: no order fixes it.
    for (const std::vector<ContentModManifest> &order :
        {std::vector<ContentModManifest>{claimer, newMapMod("second", 9601)},
            std::vector<ContentModManifest>{newMapMod("second", 9601), claimer}})
    {
        selection = resolveContentModSelection(order, context);
        CHECK(selection.gameplay.size() == 1);
        CHECK(textContains(reasonOf(selection, order[1].id), "cannot be on together in any order"));
        CHECK(textContains(reasonOf(selection, order[1].id), "(9602 is free)"));
    }

    // A mod that declares a block keeps its own numbers inside it, and a number in a world's block is refused.
    selection = resolveContentModSelection(
        {newMapMod("outside", 9650, "idRanges:\n  maps: {begin: 9600, end: 9610}\n")}, context);
    CHECK(textContains(reasonOf(selection, "outside"), "lies outside the maps range the mod declares"));
    selection = resolveContentModSelection({newMapMod("xeenish", 9150)}, context);
    CHECK(textContains(reasonOf(selection, "xeenish"), "lies in 9101-9199 of world xeen"));
    CHECK(selection.claims.empty());

    // The selection keeps each mod's claims for the save and the composition.
    selection = resolveContentModSelection({claimer}, context);
    REQUIRE(selection.claims.size() == 1);
    CHECK(selection.claims[0].domain == "maps");
    CHECK(selection.claims[0].id == 9601);
    CHECK(selection.claims[0].mod == "claimer");
}

TEST_CASE("content mod references: own names, qualified owners and the wrong kind")
{
    ContentModReferenceScope scope;
    scope.mod = "lantern";
    scope.requiredMods = {"saltwatch"};
    scope.packageIds = {"engine", "mm6"};
    scope.translationAddOns = {"saltwatch_cs"};
    std::string error;

    CHECK(qualifyContentModReference("tide_ring", "item", scope, error) == std::optional<std::string>(
        "lantern:item/tide_ring"));
    CHECK(qualifyContentModReference("saltwatch:item/tide_ring", "item", scope, error)
        == std::optional<std::string>("saltwatch:item/tide_ring"));
    CHECK(qualifyContentModReference("mm6:npc/andover_potbello", "npc", scope, error)
        == std::optional<std::string>("mm6:npc/andover_potbello"));

    CHECK_FALSE(qualifyContentModReference("saltwatch:npc/tide_ring", "item", scope, error));
    CHECK(textContains(error, "names a npc where a item is expected"));
    CHECK_FALSE(qualifyContentModReference("otherwatch:item/tide_ring", "item", scope, error));
    CHECK(textContains(error, "lantern does not require: add it to requires"));
    CHECK_FALSE(qualifyContentModReference("saltwatch_cs:item/tide_ring", "item", scope, error));
    CHECK(textContains(error, "owns no records"));
    CHECK_FALSE(qualifyContentModReference("Tide Ring", "item", scope, error));
    CHECK_FALSE(qualifyContentModReference("saltwatch:item", "item", scope, error));
    CHECK_FALSE(qualifyContentModReference("saltwatch:item/a/b", "item", scope, error));
}

TEST_CASE("content mod ids: saved numbers first, then the lowest free group, and never a split family")
{
    const std::vector<ContentIdPool> pools = {{"qbits", 200000, 200009, 1}, {"monsters", 1, 12, 3}};
    const std::vector<ContentIdReservation> reservations = {contentIdReservation("world mm6", "monsters", 5, 5)};
    std::vector<ContentIdAssignment> assignments;
    std::vector<std::string> problems;

    // Families of three, aligned: 1-3 is free, 4-6 holds a reserved 5, so the next family starts at 7.
    REQUIRE(assignContentIds(pools, reservations, {}, {},
        {{"monsters", "a:monster/wolf"}, {"monsters", "a:monster/bear"}, {"qbits", "a:qbit/paid"}},
        assignments, problems));
    CHECK(assignments == std::vector<ContentIdAssignment>{
        {"monsters", "a:monster/bear", 1}, {"monsters", "a:monster/wolf", 7}, {"qbits", "a:qbit/paid", 200000}});

    // The input order changes nothing.
    std::vector<ContentIdAssignment> reordered;
    REQUIRE(assignContentIds(pools, reservations, {}, {},
        {{"qbits", "a:qbit/paid"}, {"monsters", "a:monster/wolf"}, {"monsters", "a:monster/bear"}},
        reordered, problems));
    CHECK(reordered == assignments);

    // A save's numbers are kept as saved; the new symbols fill around them, and a saved symbol that is gone keeps its
    // number retired.
    const std::vector<ContentIdAssignment> saved = {
        {"monsters", "a:monster/wolf", 1}, {"monsters", "a:monster/gone", 7}};
    REQUIRE(assignContentIds(pools, reservations, {}, saved,
        {{"monsters", "a:monster/wolf"}, {"monsters", "a:monster/bear"}}, assignments, problems));
    CHECK(assignments == std::vector<ContentIdAssignment>{
        {"monsters", "a:monster/bear", 10}, {"monsters", "a:monster/gone", 7}, {"monsters", "a:monster/wolf", 1}});

    // Exhaustion: one family left, two wanted. Nothing is assigned and nothing wraps around.
    problems.clear();
    CHECK_FALSE(assignContentIds(pools, reservations, {}, saved,
        {{"monsters", "a:monster/bear"}, {"monsters", "a:monster/boar"}}, assignments, problems));
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "no free monsters number is left for a:monster/boar"));

    // A saved number something else holds now, a saved number that splits a family, a doubly saved symbol and a
    // symbol defined twice.
    problems.clear();
    const ContentIdClaim fixed{"monsters", 2, "b", {"b", "tables/monsters.yml", 4}};
    CHECK_FALSE(assignContentIds(pools, reservations, {fixed}, saved, {}, assignments, problems));
    CHECK(textContains(problems.at(0), "taken by b tables/monsters.yml:4 now"));
    problems.clear();
    CHECK_FALSE(assignContentIds(pools, reservations, {}, {{"monsters", "a:monster/wolf", 2}}, {}, assignments,
        problems));
    CHECK(textContains(problems.at(0), "no number that lookup can hold"));
    problems.clear();
    CHECK_FALSE(assignContentIds(pools, reservations, {}, {{"qbits", "a:qbit/paid", 200001},
        {"qbits", "a:qbit/paid", 200002}}, {}, assignments, problems));
    CHECK(textContains(problems.at(0), "twice"));
    problems.clear();
    CHECK_FALSE(assignContentIds(pools, reservations, {}, {}, {{"qbits", "a:qbit/x"}, {"qbits", "a:qbit/x"}},
        assignments, problems));
    CHECK(textContains(problems.at(0), "defined twice"));
    problems.clear();
    CHECK_FALSE(assignContentIds(pools, reservations, {}, {}, {{"spells", "a:spell/x"}}, assignments, problems));
    CHECK(textContains(problems.at(0), "gives mods no numbers"));
}

TEST_CASE("content mod selection: the game's packages are read as owners, layers and MM9's bits included")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm8"));
    NamedModResolveContext context;
    std::string error;
    REQUIRE_MESSAGE(collectNamedModResolveContext(assetFileSystem, context, error), error);
    REQUIRE(context.worlds);

    const auto declares = [&context](const std::string &owner, const std::string &domain, uint32_t begin,
                              uint32_t end)
    {
        for (const NamedModRangeOwner &rangeOwner : context.owners)
        {
            for (const ContentIdRangeDefinition &range : rangeOwner.ranges)
            {
                if (rangeOwner.name == owner && range.domain == domain && range.begin == begin && range.end == end)
                {
                    return true;
                }
            }
        }

        return false;
    };

    CHECK(declares("world mm9", "qbits", 90000, 99999));
    CHECK(declares("ruleset maw", "monster_names", 205, 301));
    CHECK(declares("ruleset maw", "npc_topics", 10001, 10099));
    CHECK(declares("layer rise_of_baa", "monsters", 14000, 14999));
    CHECK(declares("world xeen", "placed_monster_names", 401, 499));
    CHECK(std::find(context.worlds->begin(), context.worlds->end(), "mm6") != context.worlds->end());

    for (const char *pPackage : {"mm6", "mm9", "maw", "rise_of_baa", "advanced_classes"})
    {
        CAPTURE(pPackage);
        CHECK(std::find(context.packageIds.begin(), context.packageIds.end(), pPackage) != context.packageIds.end());
    }
}

TEST_CASE("content mod selection: a table that composes under Standard but not under MAW is refused before a change")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    // Two tables: a new map that composes under both rulesets, and the name of placed monster 162, which MAW's own
    // patch of place_mon.txt changes: the mod's expectation holds under Standard only.
    const ContentModManifest mod = contentMod("warden",
        "worlds: [mm6]\ntables:\n  - {table: map_stats, append: tables/maps.yml}\n"
        "  - {table: placed_monster_names, patch: tables/names.yml}\n"
        "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
        "maps:\n  - {world: mm6, file: warden_hall.blv, kind: new}\n",
        {{"tables/maps.yml", "- number: 9601\n  world: mm6\n  file: warden_hall.blv\n  name: Warden Hall\n"},
            {"tables/bolster_maps.yml", "- {number: 9601, continent: 3}\n"},
            {"tables/names.yml", "- target: engine:placed_name/162\n  expect: {name: Placeholder}\n"
                "  set: {name: Saltwatch Warden}\n"}});

    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm8"));
    std::string error;
    const std::optional<RulesetDefinition> maw = loadRulesetDefinition(assetFileSystem, "maw", error);
    REQUIRE_MESSAGE(maw, error);

    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));
    CHECK(loader.getMonsterTable().getUniqueName(162) == std::optional<std::string>("Saltwatch Warden"));
    REQUIRE(loader.getMapRegistry().findById(9601));
    // The new map reads its files from the mod's folder; the town it patches stays the game's.
    CHECK(loader.getMapStats().findByFileName("warden_hall.blv")->contentOwner == "warden");
    CHECK(loader.getMapStats().findByFileName("oute3.odm")->contentOwner.empty());
    const ContentModTableProvenance *pNames = loader.contentModProvenance("placed_monster_names");
    REQUIRE(pNames != nullptr);
    CHECK(pNames->textOwner("engine:placed_name/162", "name") == "warden");
    CHECK(pNames->findField("engine:placed_name/162", "name")->textContext == "placed_name:162.name");

    // Under Standard the same check passes; under MAW (party or solo scenario alike) it fails on the second table and
    // names the record, the field and both values. The loaded tables are the ones the game plays on: unchanged.
    std::vector<std::string> problems;
    CHECK(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK(problems.empty());
    CHECK_FALSE(loader.preflightContentMods(assetFileSystem, *maw, AdventureScenario::Original, problems));
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "warden tables/names.yml:2: placed_monster_names engine:placed_name/162 field "
        "name: expected 'Placeholder' but the field holds '162'"));
    CHECK(loader.activeRuleset().id == standardRulesetDefinition().id);
    CHECK(loader.getMonsterTable().getUniqueName(162) == std::optional<std::string>("Saltwatch Warden"));
    REQUIRE(loader.getMapRegistry().findById(9601));
    CHECK(loader.getMapRegistry().findById(9601)->name == "Warden Hall");

    // A world switch, and twice in a row: the same answer, and the same tables.
    REQUIRE(assetFileSystem.switchActiveWorld("mm6"));
    problems.clear();
    CHECK_FALSE(loader.preflightContentMods(assetFileSystem, *maw, AdventureScenario::Original, problems));
    CHECK_FALSE(loader.preflightContentMods(assetFileSystem, *maw, AdventureScenario::Original, problems));
    CHECK(problems.size() == 2);
    CHECK(loader.getMapRegistry().findById(9601)->name == "Warden Hall");

    // Without content mods there is nothing to check, and no table is read.
    GameDataLoader plain;
    problems.clear();
    CHECK(plain.preflightContentMods(assetFileSystem, *maw, AdventureScenario::Original, problems));
    CHECK(problems.empty());
}

TEST_CASE("content mod maps: a row a mod adds names a map it ships, and a map it ships has its row")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm8"));
    const std::string row = "- number: 9601\n  world: mm6\n  file: warden_hall.blv\n  name: Warden Hall\n";
    std::vector<std::string> problems;

    // A row without the map: the registry would hold a map nobody can load.
    GameDataLoader rowOnly;
    rowOnly.setContentMods({contentMod("warden", "tables:\n  - {table: map_stats, append: tables/maps.yml}\n",
        {{"tables/maps.yml", row}})});
    CHECK_FALSE(rowOnly.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems));
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "warden tables/maps.yml"));
    CHECK(textContains(problems[0], "map_stats world.mm6.map.warden_hall adds a map its mod does not ship: declare "
        "the map under maps: with kind new"));

    // The map without a row, and a map another mod's row adds: neither reads as the mod's.
    GameDataLoader mapOnly;
    mapOnly.setContentMods({contentMod("warden", "maps:\n  - {world: mm6, file: warden_hall.blv, kind: new}\n", {}),
        contentMod("other", "tables:\n  - {table: map_stats, append: tables/maps.yml}\n", {{"tables/maps.yml", row}})});
    problems.clear();
    CHECK_FALSE(mapOnly.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems));
    REQUIRE(problems.size() == 2);
    const std::string both = problems[0] + "\n" + problems[1];
    CHECK(textContains(both, "warden: its new map warden_hall.blv of world mm6 has no row: append one to map_stats in "
        "the same mod"));
    CHECK(textContains(both, "map_stats world.mm6.map.warden_hall adds a map its mod does not ship"));
}

TEST_CASE("content mod maps: additions to a shipped map are checked, numbered and written as entrance handlers")
{
    using namespace OpenYAMM::Engine;
    std::string error;
    const std::string additionsText =
        "- {id: crimson_ship, add: entrance, decoration: SHP, at: [8000, -3000, 0], facing: 90,\n"
        "   hint: \"Sail to \\\"Crimson\\\" Reach\", to: {map: out09.odm, at: [100, 200, 0], facing: 180}}\n"
        "- {id: pier_light, add: decoration, decoration: brazir2f, at: [8100, -3100, 0]}\n";
    std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(additionsText, error);
    REQUIRE_MESSAGE(additions, error);
    REQUIRE(additions->size() == 2);
    CHECK(additions->at(0).travel->map == "out09.odm");
    CHECK(additions->at(0).hint == "Sail to \"Crimson\" Reach");
    CHECK_FALSE(additions->at(1).travel);

    // The handler quotes the author's text and checks the event is free.
    const std::string lua =
        contentModMapAdditionsLua({{"crimson", *additions, {154, 144}, {0, 0}, {62000, 0}, {0, 0}, "out09.odm"}});
    CHECK(textContains(lua, "if evt.map[62000] ~= nil then"));
    CHECK(textContains(lua, "RegisterEvent(62000, _ModText(\"crimson\", \"map_addition:out09/crimson_ship.hint\", "
        "\"Sail to \\\"Crimson\\\" Reach\"), function()"));
    CHECK(textContains(lua, "evt.MoveToMap(100, 200, 0, 1024, 0, 0, 0, 0, \"out09.odm\")"));
    CHECK_FALSE(textContains(lua, "62001"));

    // What the parser refuses, each with its line.
    const std::vector<std::pair<std::string, std::string>> refused = {
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0, 0], to: {map: out09.odm, at: [0, 0, 0]}}\n",
            "line 1: an entrance needs a hint"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0]}\n", "line 1: at is [x, y, z]"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0, 0, 0]}\n- {id: a, add: decoration, decoration: SHP, "
            "at: [0, 0, 0]}\n", "line 2: the id 'a' is used twice"},
        {"- {id: a, add: building, decoration: SHP, at: [0, 0, 0]}\n", "add is decoration, entrance, actor, chest"},
        {"- {id: a, add: actor, decoration: SHP, at: [0, 0, 0]}\n", "an actor names its monster"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0, 0, 0], colour: red}\n", "unknown key 'colour'"},
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0, 0], hint: Go, to: {map: ../x.odm, at: [0, 0, 0]}}\n",
            "to.map is a map's file name"},
    };

    for (const auto &[text, expected] : refused)
    {
        error.clear();
        CHECK_FALSE(parseContentModMapAdditions(text, error));
        CHECK_MESSAGE(textContains(error, expected), error);
    }

    // In the loader: a known decoration and map pass and take the first event of the band; an unknown decoration, a
    // map no one knows and an indoor target are refused.
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string overlay = "maps:\n  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n";
    GameDataLoader good;
    good.setContentMods({contentMod("crimson", overlay, {{"maps/out09.yml", additionsText}})});
    std::vector<std::string> problems;
    CHECK(good.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK(problems.empty());

    GameDataLoader bad;
    bad.setContentMods({contentMod("crimson",
        overlay + "  - {world: mm7, file: 7d05.blv, kind: overlay, operations: maps/7d05.yml}\n",
        {{"maps/out09.yml", "- {id: a, add: entrance, decoration: NoSuchDeco, at: [0, 0, 0], hint: Go, "
            "to: {map: nowhere.odm, at: [0, 0, 0]}}\n"},
         {"maps/7d05.yml", "- {id: b, add: decoration, decoration: SHP, at: [30000, 30000, 0]}\n"}})});
    problems.clear();
    CHECK_FALSE(bad.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    CHECK_MESSAGE(textContains(all, "crimson maps/out09.yml:1: no decoration of the game is named 'NoSuchDeco'"), all);
    CHECK_MESSAGE(textContains(all, "the entrance leads to nowhere.odm, which is no map the game knows"), all);
    CHECK_MESSAGE(textContains(all, "[30000, 30000, 0] lies in no sector of 7d05.blv"), all);

    // An actor's monster is checked once the monster table is read: a picture of the game passes, another does not.
    GameDataLoader goblin;
    goblin.setContentMods({contentMod("crimson", overlay,
        {{"maps/out09.yml", "- {id: g, add: actor, monster: Goblin A, at: [0, 0, 0]}\n"}})});
    problems.clear();
    CHECK(goblin.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
        problems));
    CHECK(problems.empty());

    GameDataLoader noGoblin;
    noGoblin.setContentMods({contentMod("crimson", overlay,
        {{"maps/out09.yml", "- {id: g, add: actor, monster: No Such Goblin, at: [0, 0, 0]}\n"}})});
    problems.clear();
    CHECK_FALSE(noGoblin.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems));
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems[0], "crimson out09.odm addition g (line 1): no monster of the game has the picture "
        "'No Such Goblin'"));
}

// Step 5: the quest and dialogue tables, items and routes, read by the game's own readers.
TEST_CASE("content mod quest tables: a mod adds a quest, an NPC with a topic, a house, an item and a boat route")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string manifest =
        "idRanges:\n"
        "  qbits: {begin: 140001, end: 140099}\n"
        "  npcs: {begin: 7001, end: 7099}\n"
        "  npc_topics: {begin: 61001, end: 61099}\n"
        "  npc_texts: {begin: 61001, end: 61099}\n"
        "  houses: {begin: 2001, end: 2099}\n"
        "  items: {begin: 14001, end: 14099}\n"
        "  transport_locations: {begin: 900, end: 909}\n"
        "tables:\n"
        "  - {table: quests, append: tables/quests.yml}\n"
        "  - {table: npc_texts, append: tables/texts.yml}\n"
        "  - {table: npc_topics, append: tables/topics.yml}\n"
        "  - {table: houses, append: tables/houses.yml}\n"
        "  - {table: npcs, append: tables/npcs.yml}\n"
        "  - {table: npcs, attach: tables/npc_topics.yml}\n"
        "  - {table: items, append: tables/items.yml}\n"
        "  - {table: transport_locations, append: tables/locations.yml}\n"
        "  - {table: boat_routes, attach: tables/boats.yml}\n";
    const std::vector<std::pair<std::string, std::string>> files = {
        {"tables/quests.yml", "- {number: 140001, text: Break the blood pact in the House of the Blood Moon.}\n"},
        {"tables/texts.yml", "- number: 61001\n  text: |-\n    The moon bleeds.\n    Will you help us?\n"},
        {"tables/topics.yml", "- {number: 61001, title: The blood moon, text: 61001}\n"},
        {"tables/houses.yml", "- {number: 2001, type: House, name: Vela's Hut, map: 9674}\n"},
        {"tables/npcs.yml", "- {number: 7001, name: Sister Vela, portrait: 1465, house: 2001, title: Moon Seer}\n"},
        {"tables/npc_topics.yml",
            "- {target: engine:npc/7001, topics: 61001}\n- {target: engine:npc/6, topics: 61001}\n"},
        {"tables/items.yml", "- {number: 14001, picture: item001, name: Moonsilver Blade, value: 900, "
            "equip_stat: Weapon, "
            "skill_group: Sword, mod1: 3d3, mod2: 4}\n"},
        {"tables/locations.yml", "- {number: 900, map: out09.odm, monday: x, thursday: x, days: 3, x: 100, y: 200, "
            "z: 0, direction: 512, name: Bloodmoon Isle}\n"},
        {"tables/boats.yml", "- {target: engine:boat/7, destinations: 900}\n"},
    };

    GameDataLoader loader;
    loader.setContentMods({contentMod("isle", manifest, files)});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));

    const JournalQuestEntry *pQuest = loader.getJournalQuestTable().find(140001);
    REQUIRE(pQuest != nullptr);
    CHECK(pQuest->text == "Break the blood pact in the House of the Blood Moon.");

    const NpcDialogTable &dialog = loader.getNpcDialogTable();
    const NpcEntry *pVela = dialog.getNpc(7001);
    REQUIRE(pVela != nullptr);
    CHECK(pVela->name == "Sister Vela");
    CHECK(pVela->houseId == 2001);
    CHECK(pVela->title == "Moon Seer");
    CHECK(pVela->topicIds == std::vector<uint32_t>{61001});
    // The shipped NPC keeps its own topics and gains the mod's in a free place.
    const NpcEntry *pShipped = dialog.getNpc(6);
    REQUIRE(pShipped != nullptr);
    CHECK(std::count(pShipped->topicIds.begin(), pShipped->topicIds.end(), 61001u) == 1);
    REQUIRE(dialog.getTopicById(61001));
    CHECK(dialog.getTopicById(61001)->topic == "The blood moon");
    CHECK(dialog.getTopicById(61001)->text == "The moon bleeds.\nWill you help us?");
    CHECK(dialog.getText(61001) == std::optional<std::string>("The moon bleeds.\nWill you help us?"));

    REQUIRE(loader.getHouseTable().get(2001) != nullptr);
    CHECK(loader.getHouseTable().get(2001)->name == "Vela's Hut");
    REQUIRE(loader.getItemTable().get(14001) != nullptr);
    CHECK(loader.getItemTable().get(14001)->name == "Moonsilver Blade");
    CHECK(loader.getItemTable().get(14001)->mod1 == "3d3");

    // Boat 7 (house 485, Lady Margaret) sails to 19 and 21, and now to the isle too.
    const HouseEntry *pBoat = loader.getHouseTable().get(485);
    REQUIRE(pBoat != nullptr);
    std::vector<std::string> destinations;

    for (const HouseEntry::TransportRoute &route : pBoat->transportRoutes)
    {
        destinations.push_back(route.destinationName);
    }

    CAPTURE(destinations.size());
    CHECK(std::find(destinations.begin(), destinations.end(), "Bloodmoon Isle") != destinations.end());
    CHECK(destinations.size() == 3);

    // What attach refuses: a number already there, a full group, a group the table does not have.
    const std::vector<std::pair<std::string, std::string>> refused = {
        {"- {target: engine:boat/8, destinations: 900}\n", "destinations has no free place left (it holds 4)"},
        {"- {target: engine:boat/7, destinations: 19}\n", "the transport location 19 is in destinations already"},
        {"- {target: engine:boat/7, stops: 900}\n", "the table has no such group to attach to (it has: destinations)"},
        {"- {target: engine:boat/999, destinations: 900}\n", "the table has no record with this key"},
    };

    for (const auto &[text, expected] : refused)
    {
        std::vector<std::pair<std::string, std::string>> badFiles = files;
        badFiles.back().second = text;
        GameDataLoader bad;
        bad.setContentMods({contentMod("isle", manifest, badFiles)});
        std::vector<std::string> problems;
        CHECK_FALSE(bad.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
            AdventureScenario::Original, problems));
        std::string all;

        for (const std::string &problem : problems)
        {
            all += problem + "\n";
        }

        CHECK_MESSAGE(textContains(all, expected), all);
    }
}

TEST_CASE("content mod hand-ins: a topic's hand-in is read, written as its event and checked against its mod")
{
    using namespace OpenYAMM::Engine;

    // The generated script: a hand-in topic runs evt._ContentHandIn and speaks; a plain topic says its answer.
    ContentModHandIn handIn;
    handIn.mod = "isle";
    handIn.topic = 61002;
    handIn.requiresQBits = {140001};
    handIn.forbidsQBits = {140002};
    handIn.consumeItem = 14002;
    handIn.rewardItem = 14001;
    handIn.rewardGold = 500;
    handIn.setQBits = {140002};
    handIn.text = "The pact is broken.\n5 thanks";
    handIn.notReadyText = "Bring me the seal.";
    handIn.show = ContentModHandInShow::QuestState;
    const std::string lua = contentModTopicsLua(
        {{"isle", 61001, "The blood moon", "The moon bleeds."}, {"isle", 61002, "The seal", ""},
            {"isle", 61003, "Silent", ""}},
        {handIn});
    CAPTURE(lua);
    CHECK(textContains(lua, "RegisterGlobalEvent(61001, \"The blood moon\", function()\n"
        "    evt.SetMessage(_ModText(\"isle\", \"npc_topic:61001.text\", \"The moon bleeds.\"))"));
    CHECK(textContains(lua, "requires = {140001}, forbids = {140002}"));
    CHECK(textContains(lua, "consume = 14002, count = 1, item = 14001, gold = 500"));
    CHECK(textContains(lua, "if evt._ContentHandIn(handIn) then"));
    // A line break before a digit stays a line break.
    CHECK(textContains(lua, "\"The pact is broken.\\0105 thanks\""));
    CHECK(textContains(lua, "evt._ContentHandInReady(handIn, \"quest_state\")"));
    CHECK_FALSE(textContains(lua, "61003"));

    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", AssetScaleTier::X1, "mm7"));
    const std::string manifest =
        "idRanges:\n"
        "  qbits: {begin: 140001, end: 140099}\n"
        "  npc_topics: {begin: 61001, end: 61099}\n"
        "  items: {begin: 14001, end: 14099}\n"
        "tables:\n"
        "  - {table: quests, append: tables/quests.yml}\n"
        "  - {table: npc_topics, append: tables/topics.yml}\n"
        "  - {table: items, append: tables/items.yml}\n"
        "  - {table: hand_ins, append: tables/hand_ins.yml}\n";
    const std::string handIns =
        "- topic: 61002\n  requires_qbits: [140001]\n  forbids_qbits: [140002]\n  consume_item: 14002\n"
        "  reward_item: 14001\n  reward_gold: 500\n  set_qbits: [140002]\n  clear_qbits: 140001\n"
        "  text: The pact is broken.\n  not_ready_text: Bring me the seal.\n  show: quest_state\n";
    const std::vector<std::pair<std::string, std::string>> files = {
        {"tables/quests.yml", "- {number: 140001, text: Bring the blood seal to Sister Vela.}\n"},
        {"tables/topics.yml", "- {number: 61002, title: The seal, text: 0}\n"},
        {"tables/items.yml", "- {number: 14001, picture: item001, name: Moonsilver Blade, equip_stat: Weapon}\n"
            "- {number: 14002, picture: item001, name: Blood Seal, equip_stat: Misc}\n"},
        {"tables/hand_ins.yml", handIns},
    };

    GameDataLoader loader;
    loader.setContentMods({contentMod("isle", manifest, files)});
    REQUIRE(loader.loadCommonForGameplay(assetFileSystem));

    const std::vector<std::pair<std::string, std::string>> refused = {
        {"- {topic: 61003, text: Hi}\n", "the topic is not one the mod adds"},
        {"- {topic: 61002, text: Hi, reward_item: 14099}\n", "the game has no item 14099"},
        {"- {topic: 61002, text: Hi, set_qbits: [500]}\n", "QBit 500 is not inside the mod's idRanges qbits"},
        {"- {topic: 61002, text: Hi, requires_qbits: [140001, 140001]}\n", "names 140001 twice"},
        {"- {topic: 61002, text: Hi, show: [always]}\n", "takes one value, not a list"},
        {"- {topic: 61002}\n", "text"},
    };

    for (const auto &[text, expected] : refused)
    {
        std::vector<std::pair<std::string, std::string>> badFiles = files;
        badFiles.back().second = text;
        GameDataLoader bad;
        bad.setContentMods({contentMod("isle", manifest, badFiles)});
        std::vector<std::string> problems;
        CHECK_FALSE(bad.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
            AdventureScenario::Original, problems));
        std::string all;

        for (const std::string &problem : problems)
        {
            all += problem + "\n";
        }

        CHECK_MESSAGE(textContains(all, expected), all);
    }

    // A hand-in topic with an answer of its own would never say it.
    std::vector<std::pair<std::string, std::string>> spoken = files;
    spoken[1].second = "- {number: 61002, title: The seal, text: 2}\n";
    GameDataLoader withText;
    withText.setContentMods({contentMod("isle", manifest, spoken)});
    std::vector<std::string> problems;
    CHECK_FALSE(withText.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems));
    REQUIRE_FALSE(problems.empty());
    CHECK(textContains(problems.back(), "give it text 0"));
}

// Step 3: what a save records of the content mods, and when it can be continued.
namespace
{
SavedContentMod savedMod(const std::string &id, const std::string &version, const std::string &fingerprint)
{
    return {id, version, 1, 0, 1, fingerprint};
}
}

TEST_CASE("content mod saves: a direct author-approved upgrade needs the same order, schema and ownership")
{
    const std::string base = "format: 2\nid: isle\nname: Isle\nversion: '0.2.10'\napi: '1.1'\nsave_schema: 1\n"
        "scripts: [{file: maps/castle.lua, map: castle.blv}]\n";
    std::string error;
    const auto mod = parseContentModManifest(base + "compatible_from: '0.2.2'\nmap_state_revisions: {castle.blv: 2}",
        "isle", error);
    REQUIRE_MESSAGE(mod, error);
    CHECK(parseContentModManifest(base + "map_state_revisions: {castle.blv: 4294967295}", "isle", error));
    CHECK_FALSE(parseContentModManifest(base + "map_state_revisions: {castle.blv: 4294967296}", "isle", error));
    CHECK(parseContentModVersion("1.0.4294967295"));
    CHECK_FALSE(parseContentModVersion("1.0.4294967296"));
    for (const char *bad : {"compatible_from: '0.2.10'", "compatible_from: broken", "compatible_from: '0.3'",
            "map_state_revisions: {unknown.blv: 2}", "map_state_revisions: {castle.blv: 0}",
            "map_state_revisions: {castle.blv: 2, castle.blv: 3}", "map_state_revisions: {Castle.blv: 1}"})
    {
        CHECK_FALSE(parseContentModManifest(base + bad, "isle", error));
    }
    std::string older = base;
    older.replace(older.find("1.1"), 3, "1.0");
    CHECK_FALSE(parseContentModManifest(older + "compatible_from: '0.2.2'", "isle", error));

    ContentModSaveRecord saved;
    saved.mods = {savedMod("isle", "0.2.2", "a"), savedMod("lamp", "1.2", "b")};
    saved.owners = {{"items", "isle", 14502}};
    ContentModSaveRecord now = saved;
    now.mods[0] = {"isle", "0.2.10", 1, 1, 1, "c"};
    CHECK_FALSE(contentModUpgradeAvailable(saved.mods, now.mods, {}));
    CHECK_FALSE(contentModUpgradeAvailable(now.mods, now.mods, {*mod}));
    CHECK(contentModSaveMismatch(saved, now, {*mod}).empty());
    now.owners[0].key = "lamp";
    CHECK_FALSE(contentModSaveMismatch(saved, now, {*mod}).empty());
    now.owners.push_back(saved.owners[0]);
    CHECK_FALSE(contentModSaveRecordProblem(now).empty());
    saved.mods[0].version = "0.2.9";
    CHECK(contentModUpgradeAvailable(saved.mods, now.mods, {*mod}));
    saved.mods[1].fingerprint = "edited";
    CHECK_FALSE(contentModUpgradeAvailable(saved.mods, now.mods, {*mod}));
    saved.mods[1].fingerprint = "b";
    std::swap(saved.mods[0], saved.mods[1]);
    CHECK_FALSE(contentModUpgradeAvailable(saved.mods, now.mods, {*mod}));
    CHECK(textContains(contentModSaveMismatch(saved, now), "order"));
    std::swap(saved.mods[0], saved.mods[1]);
    saved.mods[0].saveSchema = 2;
    CHECK_FALSE(contentModUpgradeAvailable(saved.mods, now.mods, {*mod}));
    saved.mods[0].saveSchema = 1;
    for (const char *version : {"0.2.1", "0.2.10", "0.2.11"})
    {
        saved.mods[0].version = version;
        CHECK_FALSE(contentModUpgradeAvailable(saved.mods, now.mods, {*mod}));
    }
}

TEST_CASE("content mod saves: map revisions compose and placement order matters independently of balance")
{
    ContentModManifest a;
    a.id = "isle";
    ContentModManifest b;
    b.id = "lamp";
    CHECK(contentMapRevision({a, b}, "castle.blv") == 0);
    b.mapStateRevisions["castle.blv"] = 5;
    const uint64_t before = contentMapRevision({a, b}, "castle.blv");
    a.mapStateRevisions["castle.blv"] = 2;
    CHECK(contentMapRevision({a, b}, "castle.blv") != before);
    CHECK(contentMapRevision({a, b}, "town.odm") == 0);

    std::vector<ContentModMapAdditionSet> sets(1);
    sets[0].mod = "isle";
    sets[0].additions = {{.id = "one", .kind = "actor"}, {.id = "two", .kind = "actor"},
        {.id = "loot", .kind = "chest"}};
    sets[0].actorMonsterIds = {{42}, {42}, {}};
    REQUIRE(numberContentModMapAdditions(sets).empty());
    const uint64_t signature = contentMapPlacements(sets, 3);
    sets[0].additions.back().items = {100};
    CHECK(contentMapPlacements(sets, 3) == signature);
    CHECK(contentMapPlacements(sets, 4) != signature);
    std::swap(sets[0].additions[0], sets[0].additions[1]);
    CHECK(contentMapPlacements(sets, 3) != signature);
}

TEST_CASE("content mod saves: a save continues only with the mods it was made with, and says what to change")
{
    const ContentModSaveRecord none;
    const ContentModSaveRecord both = {{savedMod("saltwatch", "1.0.0", "aa"), savedMod("lantern", "1.2.0", "bb")}, {}};

    // A save from before content mods, and a game without them: as before.
    CHECK(contentModSaveMismatch(none, none).empty());
    CHECK(contentModSaveMismatch(both, both).empty());

    // A mod gone while the party stands on a stock map or in the mod's dungeon: the same answer, before any map or
    // item number of the save is read.
    ContentModSaveRecord current = {{savedMod("lantern", "1.2.0", "bb")}, {}};
    std::string mismatch = contentModSaveMismatch(both, current);
    CHECK(textContains(mismatch, "it needs mod saltwatch 1.0.0, which is not on: install it or switch it on"));
    mismatch = contentModSaveMismatch(both, none);
    CHECK(textContains(mismatch, "saltwatch 1.0.0"));
    CHECK(textContains(mismatch, "lantern 1.2.0"));

    // A mod added to a game that had none: a new game, until a migration exists.
    mismatch = contentModSaveMismatch(none, both);
    CHECK(textContains(mismatch, "it was made without mod saltwatch: switch saltwatch off to continue it"));

    // Another release, changed bytes under the same version, another save schema.
    current = {{savedMod("saltwatch", "1.1.0", "cc"), savedMod("lantern", "1.2.0", "bb")}, {}};
    CHECK(textContains(contentModSaveMismatch(both, current),
        "made with mod saltwatch 1.0.0 and 1.1.0 is on: install saltwatch 1.0.0"));
    current = {{savedMod("saltwatch", "1.0.0", "ff"), savedMod("lantern", "1.2.0", "bb")}, {}};
    CHECK(textContains(contentModSaveMismatch(both, current), "its files changed under the same version"));
    current = both;
    current.mods[0].saveSchema = 2;
    CHECK(textContains(contentModSaveMismatch(both, current), "files changed under the same version"));

    // The same mods in another order.
    current = {{savedMod("lantern", "1.2.0", "bb"), savedMod("saltwatch", "1.0.0", "aa")}, {}};
    CHECK(textContains(contentModSaveMismatch(both, current), "in the order saltwatch, lantern"));
}

TEST_CASE("content mod saves: the record round-trips with a hidden QBit and a bound item, and a damaged one is refused")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    Party party;
    party.seed(Party::createDefaultSeed());
    // A bit of a mod's quest past the 16-bit range the old events use.
    party.campaign().setQuestBit(200001, true);
    save.party = party.snapshot();
    save.contentMods.mods = {savedMod("saltwatch", "1.0.0", std::string(64, 'a'))};
    save.contentMods.owners = {{"items", "saltwatch", 13501}};
    save.indoorSceneStates["castle.blv"].modRevision = 12;
    save.indoorSceneStates["castle.blv#rift"].modRevision = 23;
    save.outdoorWorldStates["out09.odm"].modPlacements = 42;
    save.contentMods.assignments = {
        {"qbits", "saltwatch:qbit/paid", 200001}, {"items", "saltwatch:item/tide_ring", 13500}};

    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_content_mod_save_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK(loaded->contentMods == save.contentMods);
    CHECK(loaded->indoorSceneStates.at("castle.blv").modRevision == 12);
    CHECK(loaded->indoorSceneStates.at("castle.blv#rift").modRevision == 23);
    CHECK(loaded->outdoorWorldStates.at("out09.odm").modPlacements == 42);
    Party loadedParty;
    loadedParty.restoreSnapshot(loaded->party);
    CHECK(loadedParty.campaign().hasQuestBit(200001));
    CHECK(contentModSaveMismatch(loaded->contentMods, save.contentMods).empty());

    // A record no game writes: the load is refused and the file is left as it is.
    for (const ContentModSaveRecord &damaged :
        {ContentModSaveRecord{{savedMod("saltwatch", "1.0.0", "a"), savedMod("saltwatch", "1.0.0", "a")}, {}},
            ContentModSaveRecord{{savedMod("Salt Watch", "1.0.0", "a")}, {}},
            ContentModSaveRecord{{}, {{"qbits", "a:qbit/x", 200001}, {"qbits", "a:qbit/y", 200001}}},
            ContentModSaveRecord{{}, {{"qbits", "a:qbit/x", 200001}, {"qbits", "a:qbit/x", 200002}}},
            ContentModSaveRecord{{}, {{"spells", "a:spell/x", 1}}},
            ContentModSaveRecord{{}, {{"qbits", "a:qbit/x", 0}}}})
    {
        CHECK_FALSE(contentModSaveRecordProblem(damaged).empty());
        save.contentMods = damaged;
        // The game's writer refuses it (saveDataWriteProblem); a damaged file is written by hand.
        CHECK_FALSE(saveGameDataToPath(path, save, error));
        const std::vector<uint8_t> bytes = SaveSections::encodeGame(save);
        {
            std::ofstream file(path, std::ios::binary | std::ios::trunc);
            file.write(reinterpret_cast<const char *>(bytes.data()), std::streamsize(bytes.size()));
        }
        const uintmax_t size = std::filesystem::file_size(path);
        CHECK_FALSE(loadGameDataFromPath(path, error));
        CHECK(std::filesystem::file_size(path) == size);
    }

    std::filesystem::remove(path);
}

TEST_CASE("content mod saves: a fingerprint follows the mod's gameplay bytes, not translations or the game's tables")
{
    using namespace OpenYAMM::Engine;
    const std::filesystem::path root = copyContentModFixture("first_change");
    const std::filesystem::path mods = root / "mods";
    writeContentModTestFile(root / "assets_dev" / "engine" / "data_tables" / "map_stats.txt", "shipped rows\n");
    writeContentModTestFile(root / "assets_dev" / "worlds" / "mm6" / "world.yml", "id: mm6\nname: MM6\n");
    writeContentModTestFile(mods / "fc_cellar" / "assets" / "icons" / "cellar.png", "icon");
    writeContentModTestFile(mods / "fc_cellar" / "languages" / "cs" / "text" / "mod.po", "msgid \"\"\nmsgstr \"\"\n");
    const AssetScaleProfile profile = createUniformAssetScaleProfile(AssetScaleTier::X1);
    const std::string manifestText = readContentModTestFile(mods / "fc_cellar" / "mod.yml");

    const auto fingerprint = [&]()
    {
        InstalledContentOptions options;
        options.modsRoot = mods;
        AssetFileSystem fs;
        REQUIRE(fs.initialize(root, root / "assets_dev", AssetScaleTier::X1, profile, "mm6", options));
        REQUIRE(fs.setPrivateMods({{"fc_cellar", {"tables/new_maps.yml", "tables/town.yml",
            "languages/cs/text/mod.po"}, {"assets"}}}));
        const std::optional<std::string> digest = contentModGameplayFingerprint(fs, "fc_cellar", manifestText);
        REQUIRE(digest);
        CHECK(digest->size() == 64);
        return *digest;
    };

    const std::string first = fingerprint();
    CHECK(fingerprint() == first);

    // An unrelated update of the game's own table, and a changed translation: the same mod.
    writeContentModTestFile(root / "assets_dev" / "engine" / "data_tables" / "map_stats.txt", "updated rows\n");
    writeContentModTestFile(mods / "fc_cellar" / "languages" / "cs" / "text" / "mod.po", "msgid \"x\"\nmsgstr \"y\"\n");
    CHECK(fingerprint() == first);

    // One changed byte of a table or of an asset: another mod, whatever its version says.
    writeContentModTestFile(mods / "fc_cellar" / "assets" / "icons" / "cellar.png", "Icon");
    const std::string changedAsset = fingerprint();
    CHECK(changedAsset != first);
    writeContentModTestFile(mods / "fc_cellar" / "tables" / "town.yml",
        readContentModTestFile(contentModFixtureRoot() / "first_change/fc_cellar/tables/town.yml") + "\n");
    CHECK(fingerprint() != changedAsset);

    std::filesystem::remove_all(root);
}
