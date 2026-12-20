#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModArchive.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/NamedMods.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "tests/ContentModsTestSupport.h"
#include "tests/TestTempPath.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <filesystem>
#include <map>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// The second engine review of the content mods (devdocs/plans/modding_finish/reviews_astra_2/review_1.md findings 6,
// 7, 8, 9 and 12, and the registry's fixed claims; package EF2-D): one regression case or more per finding.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

ContentModManifest secondReviewMod(
    const std::string &id,
    const std::string &extra = "",
    const std::vector<std::pair<std::string, std::string>> &texts = {})
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);

    for (ContentModTableEntry &table : manifest->tables)
    {
        for (const auto &[path, text] : texts)
        {
            table.text = path == table.path ? text : table.text;
        }
    }

    for (ContentModMapEntry &map : manifest->maps)
    {
        for (const auto &[path, text] : texts)
        {
            map.operationsText = path == map.operationsPath ? text : map.operationsText;
        }
    }

    return *manifest;
}

std::string joinedProblems(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

// The problems of a preflight under Standard; empty when it passes.
std::string preflightProblems(
    const OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
    std::vector<ContentModManifest> mods)
{
    GameDataLoader loader;
    loader.setContentMods(std::move(mods));
    std::vector<std::string> problems;
    const bool passed = loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems);
    CHECK(passed == problems.empty());
    return passed ? std::string() : joinedProblems(problems) + (problems.empty() ? "refused without a problem" : "");
}

// A mods folder of its own in the temporary folder, removed with it; its mods are mounted with the files written.
class SecondReviewModsFolder
{
public:
    explicit SecondReviewModsFolder(const std::string &name) : m_root(processTempPath(name))
    {
        std::filesystem::remove_all(m_root);
        std::filesystem::create_directories(m_root);
    }

    ~SecondReviewModsFolder()
    {
        std::filesystem::remove_all(m_root);
    }

    void write(const std::string &mod, const std::string &path, const std::string &text)
    {
        writeContentModTestFile(m_root / mod / path, text);
        m_files[mod].push_back(path);
    }

    const std::filesystem::path &root() const
    {
        return m_root;
    }

    void initialize(OpenYAMM::Engine::AssetFileSystem &assetFileSystem) const
    {
        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_root;
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
    }

    void mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::vector<std::string> &mods)
    {
        initialize(assetFileSystem);
        std::vector<OpenYAMM::Engine::PrivateModRoot> roots;

        for (const std::string &mod : mods)
        {
            std::filesystem::create_directories(m_root / mod);
            roots.push_back({mod, m_files[mod], {}});
        }

        REQUIRE(assetFileSystem.setPrivateMods(roots));
    }

private:
    std::filesystem::path m_root;
    std::map<std::string, std::vector<std::string>> m_files;
};

// The isle of the first review's entrance case: a mod with a new map, isle_keep.odm, and its scene file.
ContentModManifest isleWithKeep()
{
    return secondReviewMod("isle",
        "worlds: [mm7]\nidRanges:\n  maps: {begin: 9701, end: 9701}\n  npc_texts: {begin: 61001, end: 61099}\n"
        "tables:\n  - {table: map_stats, append: tables/maps.yml}\n"
        "  - {table: bolster_maps, append: tables/bolster_maps.yml}\n"
        "  - {table: npc_texts, append: tables/texts.yml}\n"
        "maps:\n  - {world: mm7, file: isle_keep.odm, kind: new}\n",
        {{"tables/maps.yml", "- number: 9701\n  world: mm7\n  file: isle_keep.odm\n  name: Isle Keep\n"},
            {"tables/bolster_maps.yml", "- {number: 9701, continent: 2}\n"},
            {"tables/texts.yml", "- {number: 61001, text: The keep is cold.}\n"}});
}

const std::string RequiresIsle = "requires:\n  - {mod: isle, version: \"1.0\"}\n";
}

// S1#6: a mod whose only map content is a script bound to a map is checked as play builds that map's program.
TEST_CASE("content mod review 2: script-only map mods are refused for one event twice, an unknown map or no requires")
{
    SecondReviewModsFolder folder("openyamm_content_review2_scripts");
    folder.write("isle", "maps/isle_keep.scene.yml", "");
    folder.write("bell", "events/bell.lua", "RegisterEvent(20001, \"Bell\", function() end)\n");
    folder.write("horn", "events/horn.lua", "RegisterEvent(20001, \"Horn\", function() end)\n");
    folder.write("horn", "events/quiet.lua", "RegisterEvent(20002, \"Quiet\", function() end)\n");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"isle", "bell", "horn"});
    const auto scripted = [](const std::string &id, const std::string &script, const std::string &map,
                              const std::string &extra = "")
    {
        return secondReviewMod(id, extra + "scripts:\n  - {file: " + script + ", map: " + map + "}\n");
    };
    const ContentModManifest bell = scripted("bell", "events/bell.lua", "out09.odm");

    // Each alone, and two that keep to their own events, pass.
    std::string problems = preflightProblems(assetFileSystem, {bell});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflightProblems(assetFileSystem, {bell, scripted("horn", "events/quiet.lua", "out09.odm")});
    CHECK_MESSAGE(problems.empty(), problems);

    // The second registration of event 20001 on Evenmorn would be left out of the map's program in play.
    problems = preflightProblems(assetFileSystem, {bell, scripted("horn", "events/horn.lua", "out09.odm")});
    CHECK_MESSAGE(textContains(problems, "RegisterEvent: event 20001 is already registered on this map"), problems);
    CHECK_MESSAGE(textContains(problems, "beside every mod's script of out09.odm"), problems);

    // A map no table holds.
    problems = preflightProblems(assetFileSystem, {scripted("bell", "events/bell.lua", "nowhere.odm")});
    CHECK_MESSAGE(textContains(problems, "bell events/bell.lua: it runs on nowhere.odm, which is no map the game "
        "knows"), problems);

    // Another mod's map: there only while that mod is on, which `requires` makes sure of.
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), scripted("bell", "events/bell.lua",
        "isle_keep.odm")});
    CHECK_MESSAGE(textContains(problems, "bell events/bell.lua: it runs on isle_keep.odm, a map of mod isle: require "
        "that mod"), problems);
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), scripted("bell", "events/bell.lua",
        "isle_keep.odm", RequiresIsle)});
    CHECK_MESSAGE(problems.empty(), problems);
}

// S1#7: the installer, the mount and the fingerprint serve one inventory: a script under assets/ and a declared map
// companion are served once.
TEST_CASE("content mod review 2: a file named twice is served once, and the folder and the mount agree on it")
{
    SecondReviewModsFolder folder("openyamm_content_review2_files");
    const std::filesystem::path mods = folder.root();
    writeContentModTestFile(mods / "twice" / "mod.yml",
        "format: 2\nid: twice\nname: Twice\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n"
        "maps:\n  - {world: mm7, file: isle.odm, kind: new}\n"
        "scripts:\n  - assets/quest.lua\n  - {file: maps/isle.lua, map: isle.odm}\n");
    writeContentModTestFile(mods / "twice" / "assets" / "quest.lua", "-- the quest\n");
    writeContentModTestFile(mods / "twice" / "maps" / "isle.odm", "not a map");
    writeContentModTestFile(mods / "twice" / "maps" / "isle.lua", "-- the isle\n");
    writeContentModTestFile(mods / "enabled.yml", "format: 1\nenabled: [twice]\n");

    NamedModCatalog catalog = readNamedModCatalog(mods);
    const NamedModEntry *pEntry = catalog.find("twice");
    REQUIRE(pEntry != nullptr);
    REQUIRE_MESSAGE(pEntry->contentManifest, pEntry->reason);

    // Declared: the map, its companion found beside it, then the scripts; the companion once.
    CHECK(declaredContentModFiles(*pEntry->contentManifest)
        == std::vector<std::string>{"maps/isle.odm", "maps/isle.lua", "assets/quest.lua"});
    const ContentModServedFiles served = contentModServedFiles(*pEntry->contentManifest);
    CHECK(served.files == std::vector<std::string>{"maps/isle.odm", "maps/isle.lua"});
    CHECK(served.directories == std::vector<std::string>{"assets", "cooked/android"});

    resolveNamedMods(catalog, {});
    REQUIRE(catalog.contentOrder == std::vector<std::string>{"twice"});
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.initialize(assetFileSystem);
    REQUIRE(assetFileSystem.setPrivateMods(catalog.privateRoots()));
    std::vector<std::string> mounted = assetFileSystem.privateModFiles("twice");
    std::sort(mounted.begin(), mounted.end());
    CHECK(mounted == std::vector<std::string>{"assets/quest.lua", "maps/isle.lua", "maps/isle.odm"});

    // The save's fingerprint of the mounted mod is the folder's, as the archive reads a folder that is not mounted.
    const std::string manifestText = readContentModTestFile(mods / "twice" / "mod.yml");
    const std::optional<std::string> mountedPrint =
        contentModGameplayFingerprint(assetFileSystem, "twice", manifestText);
    std::string error;
    const std::optional<std::string> folderPrint = contentModFolderFingerprint(mods / "twice", error);
    REQUIRE(mountedPrint);
    REQUIRE_MESSAGE(folderPrint, error);
    CHECK(*mountedPrint == *folderPrint);
}

// S1#8: a world's numbers are reserved in the lookups the game finds its rows by, and its rows count as the game's.
TEST_CASE("content mod review 2: Xeen's transport and topic text numbers are reserved and attachable as the game's")
{
    SecondReviewModsFolder folder("openyamm_content_review2_worlds");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"port"});
    NamedModResolveContext context;
    std::string error;
    REQUIRE_MESSAGE(collectNamedModResolveContext(assetFileSystem, context, error), error);
    const auto xeen = std::find_if(context.owners.begin(), context.owners.end(),
        [](const NamedModRangeOwner &owner) { return owner.name == "world xeen"; });
    REQUIRE(xeen != context.owners.end());
    const auto holds = [&xeen](const std::string &domain, uint32_t begin, uint32_t end)
    {
        return std::any_of(xeen->ranges.begin(), xeen->ranges.end(), [&](const ContentIdRangeDefinition &range)
            { return range.domain == domain && range.begin == begin && range.end == end; });
    };
    // world.yml says `transport` and numbers npc_topic_text.txt in npc_topics.
    CHECK(holds("transport_locations", 401, 499));
    CHECK(holds("npc_texts", 40000, 49999));

    // A mod's ranges over them are refused, as over any world's.
    NamedModCatalog catalog;
    NamedModEntry entry;
    entry.id = "port";
    entry.format = ContentModManifestFormat;
    entry.contentManifest = secondReviewMod("port",
        "idRanges:\n  transport_locations: {begin: 410, end: 420}\n  npc_texts: {begin: 40040, end: 40060}\n");
    catalog.mods.push_back(entry);
    catalog.enabledIds = {"port"};
    resolveNamedMods(catalog, context);
    REQUIRE(catalog.find("port")->state == NamedModState::Refused);
    const std::string reason = catalog.find("port")->reason;
    CHECK_MESSAGE(textContains(reason, "transport_locations 410-420 overlaps 401-499 of world xeen"), reason);
    CHECK_MESSAGE(textContains(reason, "npc_texts 40040-40060 overlaps 40000-49999 of world xeen"), reason);

    // Xeen's destination 413 is one of the game's: a boat may sail to it. 498 is no destination at all.
    const auto boat = [](const std::string &destination)
    {
        return secondReviewMod("port", "tables:\n  - {table: boat_routes, attach: tables/boats.yml}\n",
            {{"tables/boats.yml", "- {target: engine:boat/11, destinations: " + destination + "}\n"}});
    };
    std::string problems = preflightProblems(assetFileSystem, {boat("413")});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflightProblems(assetFileSystem, {boat("498")});
    CHECK_MESSAGE(textContains(problems, "attaches transport location 498, which neither the game nor a mod that is "
        "on has"), problems);
}

// S1#9: a typed value a mod writes names a record of the game, of its writer or of a mod its writer requires.
TEST_CASE("content mod review 2: a topic's text and a transport location's map of another mod need it required")
{
    SecondReviewModsFolder folder("openyamm_content_review2_references");
    folder.write("isle", "maps/isle_keep.scene.yml", "");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.mount(assetFileSystem, {"isle", "port"});
    const auto port = [](bool required, const std::string &tables,
                          const std::vector<std::pair<std::string, std::string>> &texts)
    {
        return secondReviewMod("port", std::string("worlds: [mm7]\n") + (required ? RequiresIsle : "")
            + "idRanges:\n  npc_topics: {begin: 61101, end: 61199}\n  transport_locations: {begin: 951, end: 959}\n"
            + "tables:\n" + tables, texts);
    };

    // A topic answered with the isle's text.
    const std::string topicTables = "  - {table: npc_topics, append: tables/topics.yml}\n";
    const auto topic = [](const std::string &text)
    {
        return std::vector<std::pair<std::string, std::string>>{
            {"tables/topics.yml", "- {number: 61101, title: The keep, text: " + text + "}\n"}};
    };
    std::string problems =
        preflightProblems(assetFileSystem, {isleWithKeep(), port(true, topicTables, topic("61001"))});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), port(false, topicTables, topic("61001"))});
    CHECK_MESSAGE(textContains(problems, "npc_topics 61101: its text 61001 belongs to mod isle: add it to this mod's "
        "requires"), problems);
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), port(true, topicTables, topic("61050"))});
    CHECK_MESSAGE(textContains(problems, "npc_topics 61101: its text 61050 is no npc_texts record"), problems);

    // A trip that arrives on the isle's map.
    const std::string tripTables = "  - {table: transport_locations, append: tables/trips.yml}\n";
    const auto trip = [](const std::string &map)
    {
        return std::vector<std::pair<std::string, std::string>>{{"tables/trips.yml",
            "- {number: 951, map: " + map + ", monday: x, days: 2, x: 0, y: 0, z: 0, direction: 0, name: The keep}\n"}};
    };
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), port(true, tripTables, trip("isle_keep.odm"))});
    CHECK_MESSAGE(problems.empty(), problems);
    problems = preflightProblems(assetFileSystem, {isleWithKeep(), port(false, tripTables, trip("isle_keep.odm"))});
    CHECK_MESSAGE(textContains(problems, "transport_locations 951: its map isle_keep.odm is a map of mod isle: require "
        "that mod"), problems);
    problems = preflightProblems(assetFileSystem, {port(false, tripTables, trip("nowhere.odm"))});
    CHECK_MESSAGE(textContains(problems, "transport_locations 951: its map nowhere.odm is no map the game knows"),
        problems);
}

TEST_CASE("content mod review 2: an adventurer's picture of another mod's portrait needs it required")
{
    // isle adds portrait 7002; port's adventurer 7101 wears it (picture 7001 is character 7002); hunt patches the
    // game's adventurer 3 to wear it.
    ContentModTableProvenance characters;
    characters.records.push_back({"engine:character/7002", {"isle", "tables/characters.yml", 1}});
    ContentModTableProvenance roster;
    roster.records.push_back({"engine:roster/7101", {"port", "tables/roster.yml", 1}});
    ContentModFieldOrigin patched;
    patched.key = "engine:roster/3";
    patched.field = "picture";
    patched.value = "7001";
    patched.source = {"hunt", "tables/roster.yml", 2};
    patched.patched = true;
    roster.fields.push_back(patched);
    const auto row = [](const std::string &number, const std::string &picture)
    {
        ContentModRow cells(ContentModRosterPictureColumn + 1);
        cells[0] = number;
        cells[ContentModRosterPictureColumn] = picture;
        return cells;
    };
    const std::vector<ContentModRow> rows = {row("3", "7001"), row("7101", "7001"), row("7102", "0")};
    std::map<std::string, std::vector<std::string>> requirements;
    const auto reaches = [&requirements](const std::string &writer, const std::string &owner)
    {
        const std::vector<std::string> &required = requirements[writer];
        return owner.empty() || owner == writer
            || std::find(required.begin(), required.end(), owner) != required.end();
    };

    std::vector<std::string> problems = contentModRosterPictureOwnerProblems(rows, roster, characters, reaches);
    REQUIRE(problems.size() == 2);
    CHECK_MESSAGE(textContains(joinedProblems(problems), "roster 3: picture 7001 is the portrait character_data 7002 "
        "of mod isle: add it to this mod's requires"), joinedProblems(problems));
    CHECK(textContains(problems[0] + problems[1], "hunt tables/roster.yml:2"));
    CHECK(textContains(problems[0] + problems[1], "port tables/roster.yml:1"));

    requirements = {{"hunt", {"isle"}}, {"port", {"isle"}}};
    CHECK(contentModRosterPictureOwnerProblems(rows, roster, characters, reaches).empty());
}

// S1#12: a mod that is off is listed from its mod.yml alone; its files are read once it is on.
TEST_CASE("content mod review 2: a mod that is off is read as its manifest alone")
{
    SecondReviewModsFolder folder("openyamm_content_review2_metadata");
    const std::filesystem::path mods = folder.root();
    const std::string manifest = "format: 2\nid: idle\nname: Idle\nversion: \"1.2.0\"\napi: \"1.0\"\nsave_schema: 1\n"
        "idRanges:\n  items: {begin: 14501, end: 14509}\n"
        "tables:\n  - {table: items, append: tables/items.yml}\n";
    // Its table file is missing: a mod that is on is refused for it, one that is off is still listed.
    writeContentModTestFile(mods / "idle" / "mod.yml", manifest);
    writeContentModTestFile(mods / "enabled.yml", "format: 1\nenabled: []\n");

    NamedModCatalog off = readNamedModCatalog(mods);
    const NamedModEntry *pOff = off.find("idle");
    REQUIRE(pOff != nullptr);
    CHECK(pOff->metadataOnly);
    REQUIRE_MESSAGE(pOff->contentManifest, pOff->reason);
    CHECK(pOff->contentManifest->versionText == "1.2.0");
    CHECK(pOff->contentManifest->tables.size() == 1);
    CHECK(pOff->contentManifest->tables[0].text.empty());

    // Listed after the read: never put on from what was not read.
    off.enabledIds = {"idle"};
    resolveNamedMods(off, {});
    CHECK(off.find("idle")->state == NamedModState::Refused);
    CHECK(off.contentOrder.empty());

    writeContentModTestFile(mods / "enabled.yml", "format: 1\nenabled: [idle]\n");
    const NamedModCatalog on = readNamedModCatalog(mods);
    CHECK_FALSE(on.find("idle")->metadataOnly);
    CHECK_FALSE(on.find("idle")->contentManifest);
    CHECK_MESSAGE(textContains(on.find("idle")->reason, "tables/items.yml"), on.find("idle")->reason);

    writeContentModTestFile(mods / "idle" / "tables" / "items.yml",
        "- {number: 14501, picture: item001, name: Idle Stone, equip_stat: Misc}\n");
    const NamedModCatalog read = readNamedModCatalog(mods);
    REQUIRE(read.find("idle")->contentManifest);
    CHECK_FALSE(read.find("idle")->contentManifest->tables[0].text.empty());
}

// The registry's allocation check sees declared ranges only: a mod's added records keep inside them.
TEST_CASE("content mod review 2: an added record outside every declared range is refused; the example keeps inside")
{
    ContentModSelectionContext context;
    context.worldsKnown = false;
    const ContentModManifest loose = secondReviewMod("loose",
        "tables:\n  - {table: items, append: tables/items.yml}\n",
        {{"tables/items.yml", "- {number: 14601, picture: item001, name: Loose Stone, equip_stat: Misc}\n"}});
    const ContentModSelection refused = resolveContentModSelection({loose}, context);
    const ContentModRefusal *pRefusal = refused.findRefusal("loose");
    REQUIRE(pRefusal != nullptr);
    CHECK_MESSAGE(textContains(pRefusal->reason, "items 14601 (loose tables/items.yml:1) needs a range of the mod's "
        "own: declare idRanges items"), pRefusal->reason);

    // A patch of the game's rows takes no number: no range needed.
    const ContentModManifest patcher = secondReviewMod("patcher",
        "tables:\n  - {table: items, patch: tables/items.yml}\n",
        {{"tables/items.yml",
            "- target: engine:item/1\n  expect: {name: Iron Longsword}\n  set: {name: Iron Sword}\n"}});
    CHECK(resolveContentModSelection({patcher}, context).gameplay == std::vector<std::string>{"patcher"});

    // The example as its folder holds it (Bloodmoon Isle; the published 1.0.0 to 1.1.0 declare the same blocks), with
    // the mounted game's worlds and records.
    SecondReviewModsFolder folder("openyamm_content_review2_example");
    std::filesystem::copy(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "examples" / "mods" / "bloodmoon_isle" / "mods"
            / "bloodmoon_isle", folder.root() / "bloodmoon_isle", std::filesystem::copy_options::recursive);
    writeContentModTestFile(folder.root() / "enabled.yml", "format: 1\nenabled: [bloodmoon_isle]\n");
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    folder.initialize(assetFileSystem);
    NamedModResolveContext gameContext;
    std::string error;
    REQUIRE_MESSAGE(collectNamedModResolveContext(assetFileSystem, gameContext, error), error);
    NamedModCatalog catalog = readNamedModCatalog(folder.root());
    resolveNamedMods(catalog, gameContext);
    CHECK_MESSAGE(catalog.contentOrder == std::vector<std::string>{"bloodmoon_isle"},
        catalog.find("bloodmoon_isle")->reason);
}
