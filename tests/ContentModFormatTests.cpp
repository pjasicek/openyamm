#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/tables/JournalQuestTable.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// Content mods, the format and its envelope (docs/plans/modding_finish/FINISH_PLAN.md package B): the id limits of
// every lookup, scripts refused until the mod Lua API, the item flags and the item_effects and kill_credits tables,
// the additions' on_killed and house entrances, bindings and the mod's asset paths.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string ManifestHead = "format: 2\nid: a_mod\nname: A\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n";

// A format 2 manifest of `id` with `extra` keys, and the texts of its table and operations files.
ContentModManifest formatMod(
    const std::string &id,
    const std::string &extra,
    const std::vector<std::pair<std::string, std::string>> &texts = {})
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: " + id + "\nname: Mod " + id
        + "\nversion: \"1.0.0\"\napi: \"1.1\"\nsave_schema: 1\n" + extra, id, error);
    REQUIRE_MESSAGE(manifest, error);

    for (const auto &[path, text] : texts)
    {
        for (ContentModTableEntry &table : manifest->tables)
        {
            table.text = table.path == path ? text : table.text;
        }

        for (ContentModMapEntry &map : manifest->maps)
        {
            map.operationsText = map.operationsPath == path ? text : map.operationsText;
        }
    }

    return *manifest;
}

// The refusal of the last of `mods`, empty when every one is on.
std::string refusalOf(const std::vector<ContentModManifest> &mods)
{
    ContentModSelectionContext context;
    context.worlds = {"mm6", "mm7", "mm8"};
    const ContentModSelection selection = resolveContentModSelection(mods, context);
    const ContentModRefusal *pRefusal = selection.findRefusal(mods.back().id);
    return pRefusal != nullptr ? pRefusal->reason : std::string();
}

// The rows of one table composed from one mod's file on no rows of the game.
bool composeOwnTable(const std::string &table, const ContentModManifest &mod, std::vector<ContentModRow> &rows,
    std::string &problems)
{
    const ContentModTableDescriptor *pDescriptor = findContentModTable(table);
    REQUIRE(pDescriptor != nullptr);
    ContentModTableProvenance provenance;
    std::vector<ContentModDiagnostic> diagnostics;
    rows.clear();
    const bool composed =
        composeContentModTable(*pDescriptor, contentModTableContributions({mod}, table), rows, provenance, diagnostics);

    for (const ContentModDiagnostic &diagnostic : diagnostics)
    {
        problems += diagnostic.text() + "\n";
    }

    return composed;
}
}

TEST_CASE("content mod format: scripts parse, global or bound to a map, and the mod is not refused for them")
{
    const ContentModManifest scripted =
        formatMod("scripted", "scripts: [events/a.lua, {file: events/b.lua, map: Out09.odm}]\n");
    CHECK(scripted.scripts == std::vector<std::string>{"events/a.lua", "events/b.lua"});
    CHECK(scripted.scriptMaps == std::vector<std::string>{"", "out09.odm"});
    CHECK(refusalOf({scripted}).empty());
    CHECK(refusalOf({formatMod("plain", "scripts: []\n")}).empty());
}

TEST_CASE("content mod format: every lookup has its limits, QBits from 10000 and topics clear of the event band")
{
    for (const char *pDomain : {"maps", "items", "monsters", "placed_monster_names", "objects", "decorations",
             "sprites", "qbits", "npcs", "npc_topics", "npc_texts", "npc_greetings", "houses", "sounds", "portraits",
             "vendors", "continents", "awards", "autonotes", "roster", "transport_locations"})
    {
        CAPTURE(pDomain);
        REQUIRE(canonicalContentIdDomain(pDomain));
        CHECK(contentIdLimits(pDomain).has_value());
    }

    CHECK(contentIdLimits("qbits")->minimum == 10000);
    CHECK(contentIdLimits("items")->maximum == 65535);
    CHECK(contentIdLimits("npc_topics")->maximum == 65535);
    CHECK(contentIdLimits("maps")->maximum == 32767);
    CHECK_FALSE(contentIdLimits("spells"));

    CHECK(textContains(refusalOf({formatMod("low_bits", "idRanges:\n  qbits: {begin: 500, end: 600}\n")}),
        "custom QBits start at 10000"));
    CHECK(textContains(refusalOf({formatMod("big_items", "idRanges:\n  items: {begin: 65000, end: 70000}\n")}),
        "lies outside 1-65535"));
    CHECK(textContains(refusalOf({formatMod("band", "idRanges:\n  npc_topics: {begin: 61900, end: 62100}\n")}),
        "reaches 62000-64899"));
    CHECK(refusalOf({formatMod("fine", "idRanges:\n  qbits: {begin: 140001, end: 140099}\n"
        "  npc_topics: {begin: 61001, end: 61099}\n  items: {begin: 14001, end: 14099}\n")}).empty());

    // A topic lies in the npc_topics range the mod declares, and the table takes no topic above 65535.
    const std::string topics = "tables:\n  - {table: npc_topics, append: tables/topics.yml}\n";
    const std::string topic = "- {number: 61005, title: Moon}\n";
    CHECK(textContains(refusalOf({formatMod("talk", topics, {{"tables/topics.yml", topic}})}),
        "declare idRanges npc_topics"));
    CHECK(textContains(refusalOf({formatMod("talk", topics + "idRanges:\n  npc_topics: {begin: 61001, end: 61004}\n",
        {{"tables/topics.yml", topic}})}), "lies outside the npc_topics range"));
    CHECK(refusalOf({formatMod("talk", topics + "idRanges:\n  npc_topics: {begin: 61001, end: 61099}\n",
        {{"tables/topics.yml", topic}})}).empty());
    CHECK(findContentModTable("npc_topics")->findField("number")->maximum == 65535);
    CHECK(findContentModTable("hand_ins")->findField("topic")->maximum == 65535);
    CHECK(findContentModTable("houses")->findField("number")->maximum == 65535);

    // A quest's QBit is a claim of the mod: below 10000 it is refused.
    CHECK(textContains(refusalOf({formatMod("quest", "tables:\n  - {table: quests, append: tables/q.yml}\n",
        {{"tables/q.yml", "- {number: 500, text: Find it}\n"}})}), "qbits 500"));
}

TEST_CASE("content mod format: an item's content flags come from the set the item code reads")
{
    const std::string items = "idRanges:\n  items: {begin: 14001, end: 14099}\n"
        "tables:\n  - {table: items, append: tables/items.yml}\n";
    const std::string item = "- {number: 14001, picture: item001, name: Ring, equip_stat: Ring, content_flags: ";
    CHECK(refusalOf({formatMod("flags", items, {{"tables/items.yml", item + "\"QuestItem|NoRandom\"}\n"}})}).empty());
    const std::string refused =
        refusalOf({formatMod("flags", items, {{"tables/items.yml", item + "\"QuestItem|Glowing\"}\n"}})});
    CHECK(textContains(refused, "content_flags 'Glowing' is no flag this game reads"));
    CHECK(textContains(refused, "tables/items.yml:1"));

    const std::vector<std::string> &flags = contentModItemContentFlags();
    CHECK(std::find(flags.begin(), flags.end(), "NoRandom") != flags.end());
    CHECK(std::find(flags.begin(), flags.end(), "QuestItem") != flags.end());
}

TEST_CASE("content mod format: item_effects give signed bonuses to the mod's own items only")
{
    const std::string tables = "tables:\n  - {table: item_effects, append: tables/effects.yml}\n";
    const std::string effect = "- {item_id: 14002, might: 10, luck: -5, skill_bonuses: \"Sword:2\"}\n";
    const ContentModManifest own =
        formatMod("ringer", "idRanges:\n  items: {begin: 14001, end: 14099}\n" + tables,
            {{"tables/effects.yml", effect}});
    CHECK(refusalOf({own}).empty());

    std::vector<ContentModRow> rows;
    std::string problems;
    REQUIRE_MESSAGE(composeOwnTable("item_effects", own, rows, problems), problems);
    REQUIRE(rows.size() == 1);
    CHECK(rows[0][ContentModItemEffectItemColumn] == "14002");
    CHECK(rows[0][ContentModItemEffectProfileColumn].empty());
    CHECK(rows[0][2] == "10");
    CHECK(rows[0][8] == "-5");
    CHECK(rows[0][24] == "Sword:2");
    CHECK(contentModItemEffectProfile("ringer", 14002) == "ringer:item_effect/14002");

    // An item outside the range, or a mod without one, is refused; the profile is not authored.
    CHECK(textContains(refusalOf({formatMod("ringer", "idRanges:\n  items: {begin: 14001, end: 14001}\n" + tables,
        {{"tables/effects.yml", effect}})}), "item 14002 is not the mod's own"));
    CHECK(textContains(refusalOf({formatMod("ringer", tables, {{"tables/effects.yml", effect}})}),
        "which the mod does not declare"));
    CHECK(findContentModTable("item_effects")->findField("effect_profile") == nullptr);
}

TEST_CASE("content mod format: an added journal line requires its own QBit, so it is hidden until the QBit is set")
{
    // Review round 2 (RT2): a mod's quests rows had empty condition columns and showed from the start of the game.
    const std::string tables = "tables:\n  - {table: quests, append: tables/q.yml}\n";
    const std::string lines = "- {number: 140001, text: \"Find the seal.\", forbidden_qbits: \"140002\"}\n"
                              "- {number: 140002, text: \"The seal is returned.\"}\n"
                              "- {number: 140003, text: \"Both.\", required_qbits: \"140001; 140003\"}\n";
    const ContentModManifest mod = formatMod("journal",
        "idRanges:\n  qbits: {begin: 140001, end: 140099}\n" + tables, {{"tables/q.yml", lines}});
    REQUIRE(refusalOf({mod}).empty());

    std::vector<ContentModRow> rows;
    std::string problems;
    REQUIRE_MESSAGE(composeOwnTable("quests", mod, rows, problems), problems);
    JournalQuestTable journal;
    REQUIRE(journal.loadFromRows(rows));
    REQUIRE(journal.entries().size() == 3);

    const JournalQuestEntry *pTaken = journal.find(140001);
    REQUIRE(pTaken != nullptr);
    CHECK(pTaken->usesExplicitConditions);
    CHECK(pTaken->requiredQBitIds == std::vector<uint32_t>{140001});
    CHECK(pTaken->forbiddenQBitIds == std::vector<uint32_t>{140002});
    CHECK(journal.find(140002)->requiredQBitIds == std::vector<uint32_t>{140002});
    // A list that already names the row's own QBit is left as written.
    CHECK(journal.find(140003)->requiredQBitIds == std::vector<uint32_t>{140001, 140003});
}

TEST_CASE("content mod format: kill_credits name the mod's own map and its own QBits, and become kill hooks")
{
    const std::string head = "idRanges:\n  qbits: {begin: 140001, end: 140099}\n"
        "maps:\n  - {world: mm7, file: moonhall.blv, kind: new}\n"
        "tables:\n  - {table: kill_credits, append: tables/kills.yml}\n";
    const ContentModManifest own = formatMod("killer", head,
        {{"tables/kills.yml", "- {map: moonhall.blv, group: 4, set_qbits: [140010], clear_qbits: 140011}\n"}});
    CHECK(refusalOf({own}).empty());

    std::vector<ContentModRow> rows;
    std::string problems;
    REQUIRE_MESSAGE(composeOwnTable("kill_credits", own, rows, problems), problems);
    REQUIRE(rows.size() == 1);
    CHECK(rows[0][ContentModKillCreditMapColumn] == "moonhall.blv");
    CHECK(rows[0][ContentModKillCreditGroupColumn] == "4");
    CHECK(rows[0][ContentModKillCreditSetColumn] == "140010");
    CHECK(rows[0][ContentModKillCreditClearColumn] == "140011");

    // One row per map and group.
    const ContentModManifest twice = formatMod("killer", head, {{"tables/kills.yml",
        "- {map: moonhall.blv, group: 4, set_qbits: 140010}\n- {map: moonhall.blv, group: 4, set_qbits: 140012}\n"}});
    CHECK_FALSE(composeOwnTable("kill_credits", twice, rows, problems));

    CHECK(textContains(refusalOf({formatMod("killer", head,
        {{"tables/kills.yml", "- {map: out09.odm, group: 4, set_qbits: 140010}\n"}})}), "no new map of the mod"));
    CHECK(textContains(refusalOf({formatMod("killer", head,
        {{"tables/kills.yml", "- {map: moonhall.blv, group: 4, set_qbits: 900}\n"}})}), "QBit 900 is not the mod's"));

    const std::string lua = contentModKillCreditsLua({{"killer", "moonhall.blv group 4", 62000, 4, {{140010}, {}}}});
    CHECK(textContains(lua, "RegisterMonsterKilledHook(62000, \"content mod killer: moonhall.blv group 4 killed\""));
    CHECK(textContains(lua, "if context.group ~= 4 or not context.byParty then"));
    CHECK(textContains(lua, "SetQBit(QBit(140010))"));
    CHECK(textContains(lua, "if evt.map[62000] ~= nil then"));
}

TEST_CASE("content mod format: additions take on_killed, house entrances and negative facings")
{
    std::string error;
    const std::string text =
        "- {id: boss, add: actor, monster: Goblin A, at: [0, 0, 0], facing: -90,\n"
        "   on_killed: {set_qbits: [140010, 140011], clear_qbits: 140012}}\n"
        "- {id: hut_door, add: entrance, decoration: SHP, at: [10, 10, 0], hint: Enter the hut, to: {house: 2001}}\n"
        "- {id: guard, add: actor, monster: Goblin A, at: [5, 5, 0]}\n"
        "- {id: boat, add: entrance, decoration: SHP, at: [0, 0, 0], hint: Sail, to: {map: out09.odm, at: [1, 2, 3],"
        " facing: -180}}\n";
    std::optional<std::vector<ContentModMapAddition>> additions = parseContentModMapAdditions(text, error);
    REQUIRE_MESSAGE(additions, error);
    REQUIRE(additions->size() == 4);
    CHECK(additions->at(0).facingDegrees == 270);
    REQUIRE(additions->at(0).onKilled);
    CHECK(additions->at(0).onKilled->setQBits == std::vector<uint32_t>{140010, 140011});
    CHECK(additions->at(0).onKilled->clearQBits == std::vector<uint32_t>{140012});
    CHECK(additions->at(1).house == 2001);
    CHECK_FALSE(additions->at(1).travel);
    CHECK(additions->at(3).travel->facingDegrees == 180);
    CHECK(contentModYawUnits(-90) == 1536);
    CHECK(contentModYawUnits(270) == 1536);
    CHECK(contentModYawUnits(0) == 0);
    CHECK(contentModMapAdditionNeedsEvent(additions->at(0)));
    CHECK(contentModMapAdditionNeedsEvent(additions->at(1)));
    CHECK_FALSE(contentModMapAdditionNeedsEvent(additions->at(2)));

    // Two mods on one map, numbered in order: events for the hook and the doors, a group for the actor with on_killed.
    std::vector<ContentModMapAdditionSet> sets = {{"first", *additions}, {"second", *additions}};
    CHECK(numberContentModMapAdditions(sets).empty());
    CHECK(sets[0].eventIds == std::vector<uint16_t>{62000, 62001, 0, 62002});
    CHECK(sets[0].groupIds == std::vector<uint32_t>{30000, 0, 0, 0});
    CHECK(sets[1].eventIds == std::vector<uint16_t>{62003, 62004, 0, 62005});
    CHECK(sets[1].groupIds == std::vector<uint32_t>{30001, 0, 0, 0});

    const std::string lua = contentModMapAdditionsLua(sets);
    CHECK(textContains(lua, "RegisterMonsterKilledHook(62000, \"content mod first: boss killed\", function(context)"));
    CHECK(textContains(lua, "if context.group ~= 30000 or not context.byParty then"));
    CHECK(textContains(lua, "SetQBit(QBit(140011))"));
    CHECK(textContains(lua, "ClearQBit(QBit(140012))"));
    CHECK(textContains(lua, "RegisterEvent(62001, _ModText(\"first\", \"map_addition:/hut_door.hint\", "
        "\"Enter the hut\"), "
        "function()\n    evt.EnterHouse(2001)\nend"));
    CHECK(textContains(lua, "evt.MoveToMap(1, 2, 3, 1024, 0, 0, 0, 0, \"out09.odm\")"));
    CHECK(textContains(lua, "if context.group ~= 30001"));

    const std::vector<std::pair<std::string, std::string>> refused = {
        {"- {id: a, add: decoration, decoration: SHP, at: [0, 0, 0], on_killed: {set_qbits: 140010}}\n",
            "on_killed belongs to an actor"},
        {"- {id: a, add: actor, monster: Goblin A, at: [0, 0, 0], on_killed: {}}\n", "names the QBits"},
        {"- {id: a, add: actor, monster: Goblin A, at: [0, 0, 0], on_killed: {set_qbits: [5, 5]}}\n",
            "different QBits"},
        {"- {id: a, add: actor, monster: Goblin A, at: [0, 0, 0], on_killed: {give: 5}}\n", "unknown key 'give'"},
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0, 0], hint: Go, to: {house: 0}}\n", "to.house"},
        {"- {id: a, add: entrance, decoration: SHP, at: [0, 0, 0], hint: Go, to: {house: 5, at: [0, 0, 0]}}\n",
            "names only its house"},
        {"- {id: a, add: decoration, decoration: SHP, at: [0, 0, 0], facing: 360}\n", "above -360 and below 360"},
    };

    for (const auto &[bad, expected] : refused)
    {
        error.clear();
        CAPTURE(bad);
        CHECK_FALSE(parseContentModMapAdditions(bad, error));
        CHECK_MESSAGE(textContains(error, expected), error);
    }

    // The selection: on_killed sets the mod's own QBits, and a door enters the mod's own house or a required mod's.
    const std::string overlay = "maps:\n  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/out09.yml}\n";
    const std::string ranges = "idRanges:\n  qbits: {begin: 140001, end: 140099}\n  houses: {begin: 2001, end: 2099}\n";
    CHECK(refusalOf({formatMod("adder", overlay + ranges, {{"maps/out09.yml", text}})}).empty());
    CHECK(textContains(refusalOf({formatMod("adder", overlay + "idRanges:\n  houses: {begin: 2001, end: 2099}\n",
        {{"maps/out09.yml", text}})}), "QBit 140010 is not the mod's own"));
    const std::string door =
        "- {id: hut_door, add: entrance, decoration: SHP, at: [10, 10, 0], hint: Enter, to: {house: 2001}}\n";
    CHECK(textContains(refusalOf({formatMod("adder", overlay, {{"maps/out09.yml", door}})}),
        "house 2001 is neither the mod's own"));
    const ContentModManifest owner = formatMod("owner", "idRanges:\n  houses: {begin: 2001, end: 2099}\n");
    CHECK(refusalOf({owner, formatMod("adder", overlay + "requires:\n  - {mod: owner, version: \"1.0\"}\n",
        {{"maps/out09.yml", door}})}).empty());
}

TEST_CASE("content mod format: one entry per map, bindings and the mod's asset paths")
{
    std::string error;

    // One map entry per file name, whatever the world: two overlays would number their additions apart.
    CHECK_FALSE(parseContentModManifest(ManifestHead + "maps:\n"
        "  - {world: mm7, file: out09.odm, kind: overlay, operations: maps/a.yml}\n"
        "  - {world: mm8, file: out09.odm, kind: overlay, operations: maps/b.yml}\n", "a_mod", error));
    CHECK(textContains(error, "declared twice"));

    // Bindings: known kinds, once each, files inside the mod that join the declared files.
    const std::optional<ContentModManifest> bound = parseContentModManifest(ManifestHead + "bindings:\n"
        "  - {kind: actor_models, file: models/actors.yml}\n  - {kind: relations, file: models/relations.yml}\n",
        "a_mod", error);
    REQUIRE_MESSAGE(bound, error);
    REQUIRE(bound->findBinding("relations") != nullptr);
    CHECK(bound->findBinding("sky") == nullptr);
    const std::vector<std::string> files = declaredContentModFiles(*bound);
    CHECK(std::find(files.begin(), files.end(), "models/actors.yml") != files.end());
    CHECK(std::find(files.begin(), files.end(), "models/relations.yml") != files.end());

    const std::vector<std::pair<std::string, std::string>> refused = {
        {"bindings:\n  - {kind: textures, file: a.yml}\n", "does not know"},
        {"bindings:\n  - {kind: sky, file: a.yml}\n  - {kind: sky, file: b.yml}\n", "two sky files"},
        {"bindings:\n  - {kind: sky, file: engine/rendering/sky.yml}\n", "replaces no game file"},
        {"bindings:\n  - {kind: sky, file: ../sky.yml}\n", "inside the mod"},
        {"bindings:\n  - {kind: sky, file: sky.txt}\n", ".yml"},
        {"bindings: {kind: sky}\n", "list"},
    };

    for (const auto &[bad, expected] : refused)
    {
        CAPTURE(bad);
        CHECK_FALSE(parseContentModManifest(ManifestHead + bad, "a_mod", error));
        CHECK_MESSAGE(textContains(error, expected), error);
    }

    CHECK_FALSE(parseContentModManifest("format: 2\nid: a_cs\nname: A\nversion: \"1.0\"\napi: \"1.0\"\n"
        "translation_for: a_mod\nbindings:\n  - {kind: sky, file: sky.yml}\n", "a_cs", error));

    // Asset paths: the mod's assets folder, or a file the game ships; nothing else.
    CHECK(resolveContentModAssetPath("a_mod", "assets/models/ghoul.glb", error)
        == std::optional<std::string>("@mods/a_mod/assets/models/ghoul.glb"));
    CHECK(resolveContentModAssetPath("a_mod", "engine/models/x.glb", error)
        == std::optional<std::string>("engine/models/x.glb"));
    CHECK(resolveContentModAssetPath("a_mod", "worlds/mm7/models/mm7_m470.glb", error)
        == std::optional<std::string>("worlds/mm7/models/mm7_m470.glb"));

    for (const char *pBad : {"/etc/passwd", "../x.glb", "assets/../x.glb", "tables/items.yml", "assets",
             "assets\\x.glb", "@mods/other/assets/x.glb", "Assets/x.glb", ""})
    {
        CAPTURE(pBad);
        CHECK_FALSE(resolveContentModAssetPath("a_mod", pBad, error));
        CHECK_FALSE(error.empty());
    }

    // The sprites lookup, the id length and the houses' type_index.
    CHECK(canonicalContentIdDomain("sprites") == std::optional<std::string>("sprites"));
    CHECK(ContentModIdMaxLength == 48);
    const ContentModField *pTypeIndex = findContentModTable("houses")->findField("type_index");
    REQUIRE(pTypeIndex != nullptr);
    CHECK(textContains(pTypeIndex->description, "house_rules.txt"));
}

TEST_CASE("content mod player settings are bounded, loot opts in and endings stay private")
{
    const auto mod = formatMod("isle",
        "settings:\n"
        "  - {id: hint, name: Hint, type: toggle, default: 1}\n"
        "  - {id: drops, name: Drops, type: loot, types: [Sword, Ring]}\n"
        "  - {id: allies, name: Allies, type: integer, max: 4}\n"
        "  - {id: mode, name: Mode, type: choice, choices: [Normal, Hard]}\n"
        "endings:\n  - {id: dawn, headline: Dawn, video: true}\n");
    REQUIRE(mod.settings.size() == 4);
    CHECK(mod.settings.front().checked(-2) == 1);
    CHECK(mod.settings[1].lootTypes == (1u | (1u << 18)));
    CHECK(mod.settings[2].checked(5) == 0);
    CHECK(mod.settings[3].checked(1) == 1);
    CHECK(declaredContentModFiles(mod)
        == std::vector<std::string>{"assets/endings/dawn.png", "assets/videos/dawn.ogv"});

    for (const std::string &bad : {"settings: [{id: drops, name: Drops, type: loot, types: [Bow], default: 1}]",
             "settings: [{id: foo, name: Foo, type: choice, choices: [A, B], default: 2}]",
             "settings: [{id: foo, name: Foo, type: integer, max: 100000}]",
             "endings: [{id: ../world, headline: Game}]"})
    {
        std::string error;
        CHECK_FALSE(parseContentModManifest(
            "format: 2\nid: isle\nname: Isle\nversion: '1'\napi: '1.1'\nsave_schema: 1\n" + bad, "isle", error));
    }
}
