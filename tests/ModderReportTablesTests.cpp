#include "game/app/GameSettings.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/ContentModTables.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/tables/HouseTable.h"
#include "game/tables/MapStats.h"
#include "game/tables/MergedBaseTables.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <optional>
#include <string>
#include <utility>
#include <vector>

// Part M2 of docs/plans/modding_finish/MODDER_REPORT_20261221.md: the map_navigation table and its ownership checks,
// the houses' picture and sounds and their numeric videos, the house_rules section tables, the mod icon name rule and
// the minimap name, and [debug] allow_changed_mods' acceptance of a save with changed mod files.
namespace
{
using namespace OpenYAMM::Game;

ContentModManifest reportMod(const std::string &extra, const std::vector<std::pair<std::string, std::string>> &texts)
{
    std::string error;
    std::optional<ContentModManifest> manifest = parseContentModManifest("format: 2\nid: isle\nname: Isle\n"
        "version: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\nworlds: [mm7]\n" + extra, "isle", error);
    REQUIRE_MESSAGE(manifest, error);

    for (const auto &[path, text] : texts)
    {
        for (ContentModTableEntry &table : manifest->tables)
        {
            table.text = table.path == path ? text : table.text;
        }
    }

    return *manifest;
}

std::string joined(const std::vector<std::string> &lines)
{
    std::string text;

    for (const std::string &line : lines)
    {
        text += line + "\n";
    }

    return text;
}

bool compose(const std::string &table, const ContentModManifest &mod, std::vector<ContentModRow> &rows,
    std::string &problems)
{
    const ContentModTableDescriptor *pDescriptor = findContentModTable(table);
    REQUIRE(pDescriptor != nullptr);
    ContentModTableProvenance provenance;
    std::vector<ContentModDiagnostic> diagnostics;
    const bool composed =
        composeContentModTable(*pDescriptor, contentModTableContributions({mod}, table), rows, provenance, diagnostics);

    for (const ContentModDiagnostic &diagnostic : diagnostics)
    {
        problems += diagnostic.text() + "\n";
    }

    return composed;
}

const std::string NavigationHead = "maps:\n  - {world: mm7, file: isle.odm, kind: new}\n"
    "  - {world: mm7, file: reef.odm, kind: new}\n"
    "  - {world: mm7, file: cave.blv, kind: new}\n"
    "tables:\n  - {table: map_navigation, append: tables/navigation.yml}\n";

SavedContentMod savedMod(const std::string &id, const std::string &version, const std::string &fingerprint)
{
    SavedContentMod mod;
    mod.id = id;
    mod.version = version;
    mod.apiMajor = 1;
    mod.saveSchema = 1;
    mod.fingerprint = fingerprint;
    return mod;
}
}

TEST_CASE("modder report tables: map_navigation gives a mod's own outdoor map its box and edges")
{
    const ContentModManifest mod = reportMod(NavigationHead, {{"tables/navigation.yml",
        "- {map: isle.odm, min_x: -20000, max_x: 20000, min_y: -18000, max_y: 18000, north_map: reef.odm,\n"
        "   north_days: 1, north_heading: 90, north_x: 100, north_y: -200, north_z: 30}\n"}});
    CHECK(contentModOwnedRecordProblems(mod, {}).empty());

    std::vector<ContentModRow> rows = {{"MapFile", "MinX"}};
    std::string problems;
    REQUIRE_MESSAGE(compose("map_navigation", mod, rows, problems), problems);
    REQUIRE(rows.size() == 2);
    const ContentModRow &row = rows[1];
    REQUIRE(row.size() >= ContentModNavigationColumnCount);
    CHECK(row[ContentModNavigationMapColumn] == "isle.odm");
    CHECK(row[ContentModNavigationBoundsColumn] == "-20000");
    CHECK(row[ContentModNavigationBoundsColumn + 3] == "18000");
    // North is the first edge: its map, days, heading; its arrival point the first three arrival cells.
    CHECK(row[ContentModNavigationFirstEdgeColumn] == "reef.odm");
    CHECK(row[ContentModNavigationFirstEdgeColumn + 1] == "1");
    CHECK(row[ContentModNavigationFirstEdgeColumn + 2] == "90");
    CHECK(row[ContentModNavigationFirstArrivalColumn] == "100");
    CHECK(row[ContentModNavigationFirstArrivalColumn + 2] == "30");
    // South has no transition: map 0, and no arrival point.
    CHECK(row[ContentModNavigationFirstEdgeColumn + 3] == "0");
    CHECK(row[ContentModNavigationFirstArrivalColumn + 3].empty());
}

TEST_CASE("modder report tables: map_navigation refuses another map, an indoor map, a bad box and half a point")
{
    const ContentModManifest mod = reportMod(NavigationHead, {{"tables/navigation.yml",
        "- {map: out09.odm, min_x: 0, max_x: 10, min_y: 0, max_y: 10}\n"
        "- {map: cave.blv, min_x: 0, max_x: 10, min_y: 0, max_y: 10}\n"
        "- {map: isle.odm, min_x: 10, max_x: 10, min_y: 0, max_y: 10, east_map: out09.odm, west_x: 5}\n"}});
    const std::string problems = joined(contentModOwnedRecordProblems(mod, {}));
    CHECK(problems.find("map 'out09.odm' is no new outdoor map of the mod") != std::string::npos);
    CHECK(problems.find("map 'cave.blv' is no new outdoor map of the mod") != std::string::npos);
    CHECK(problems.find("max_x 10 is not above min_x 10") != std::string::npos);
    CHECK(problems.find("east_map 'out09.odm' is no new map of the mod") != std::string::npos);
    CHECK(problems.find("west") != std::string::npos);
}

TEST_CASE("modder report tables: a mod house reads its picture, entering sound, sound base and numeric video")
{
    std::vector<std::string> house(ContentModHouseColumnCount);
    house[0] = "2121";
    house[2] = "House";
    house[3] = "68";
    house[4] = "246";
    house[5] = "Moon Hut";
    house[ContentModHousePictureColumn] = "isle_hall";
    house[ContentModHouseEnterSoundColumn] = "isle_chime";
    house[ContentModHouseSoundBaseColumn] = "38120";
    std::vector<std::string> plain = house;
    plain[0] = "2122";
    plain[4] = "";
    plain[ContentModHousePictureColumn] = "";
    plain[ContentModHouseEnterSoundColumn] = "";
    plain[ContentModHouseSoundBaseColumn] = "";

    HouseTable table;
    REQUIRE(table.loadFromRows({house, plain}));
    REQUIRE(table.loadAnimationRows({}, {{"246", "hpoor1"}}));
    const HouseEntry *pHut = table.get(2121);
    REQUIRE(pHut != nullptr);
    CHECK(pHut->pictureName == "isle_hall");
    CHECK(pHut->enterSoundName == "isle_chime");
    CHECK(pHut->houseSoundBaseId == 38120);
    CHECK(pHut->movieId == 246);
    CHECK_FALSE(pHut->videoName.empty());
    // Entering greets with base + 1, the mod's own sound.
    CHECK(deriveHouseSoundId(*pHut, houseEntrySoundType(*pHut, nullptr, nullptr)) == std::optional<uint32_t>(38121));

    const HouseEntry *pPlain = table.get(2122);
    REQUIRE(pPlain != nullptr);
    CHECK(pPlain->videoName.empty());
    CHECK(pPlain->pictureName.empty());
    CHECK(pPlain->houseSoundBaseId == 0);

    // The new cells are a new house's only: a patch of a shipped house cannot set them.
    const ContentModTableDescriptor *pHouses = findContentModTable("houses");
    REQUIRE(pHouses != nullptr);

    for (const char *pName : {"picture", "enter_sound", "sound_base"})
    {
        const ContentModField *pField = pHouses->findField(pName);
        REQUIRE(pField != nullptr);
        CHECK_FALSE(pField->patchable);
    }
}

TEST_CASE("modder report tables: a mod's shop and tavern rows are composed on their house_rules sections")
{
    const ContentModManifest mod = reportMod("idRanges:\n  houses: {begin: 2121, end: 2129}\n"
        "tables:\n  - {table: weapon_shop_standard, append: tables/standard.yml}\n"
        "  - {table: arcomage_taverns, append: tables/arcomage.yml}\n"
        "  - {table: boat_routes, append: tables/boats.yml}\n",
        {{"tables/standard.yml", "- {number: 2122, quality: 2, item_kind_1: 27}\n"},
            {"tables/arcomage.yml", "- {number: 2123, tower_to_win: 20, resources_to_win: 60, tower_at_start: 5, "
                "wall_at_start: 3, quarry: 1, magic: 1, dungeon: 1, bricks: 4, gems: 4, recruits: 4, "
                "rules_text: 61121}\n"},
            {"tables/boats.yml", "- {number: 2124, destination_1: 3, destination_2: 900}\n"}});
    CHECK(contentModOwnedRecordProblems(mod, {}).empty());

    const auto missing = contentModLinkProblems({mod}, [](const std::string &domain, uint32_t id)
        { return domain == "transport_locations" && id == 3; },
        [](const std::string &) { return false; }, [](const std::string &) { return false; });
    REQUIRE(missing.size() == 2);
    CHECK(missing[0].find("arcomage_taverns.rules_text 61121") != std::string::npos);
    CHECK(missing[1].find("boat_routes.destination_2 900") != std::string::npos);

    // Each section's own rows: its title row and a row of the game.
    std::vector<ContentModRow> weapons = {{"Weapon shops Standart"}, {"1", "1", "23", "27", "25", "20"}};
    std::vector<ContentModRow> taverns = {{"Arcomage in taverns", "Tower to win"},
        {"1", "30", "100", "15", "5", "2", "2", "2", "10", "10", "10", "0", "137"}};
    std::vector<ContentModRow> boats = {{"Boats", "Loc1", "Loc2", "Loc3", "Loc4"}, {"1", "0", "2", "3", "15"}};
    std::string problems;
    REQUIRE_MESSAGE(compose("weapon_shop_standard", mod, weapons, problems), problems);
    REQUIRE_MESSAGE(compose("arcomage_taverns", mod, taverns, problems), problems);
    REQUIRE_MESSAGE(compose("boat_routes", mod, boats, problems), problems);
    REQUIRE(weapons.size() == 3);
    CHECK(weapons[2][0] == "2122");
    CHECK(weapons[2][1] == "2");
    CHECK(weapons[2][2] == "27");
    REQUIRE(taverns.size() == 3);
    CHECK(taverns[2][1] == "20");
    CHECK(taverns[2][12] == "61121");
    REQUIRE(boats.size() == 3);
    CHECK(boats[2][1] == "3");
    CHECK(boats[2][2] == "900");
    CHECK(boats[2][3].empty());

    // The service reads them by the house's type_index.
    std::vector<std::vector<std::string>> ruleRows = {{"Index by type", "Quality"}};
    ruleRows.insert(ruleRows.end(), weapons.begin(), weapons.end());
    ruleRows.push_back({"Weapon shops Special"});
    ruleRows.insert(ruleRows.end(), taverns.begin(), taverns.end());
    MergedHouseRuleTable rules;
    REQUIRE(rules.loadFromRows(ruleRows));

    std::vector<std::string> shop(ContentModHouseColumnCount);
    shop[0] = "2122";
    shop[1] = "2122";
    shop[2] = "Weapon Shop";
    shop[5] = "Moon Bowyer";
    std::vector<std::string> tavern(ContentModHouseColumnCount);
    tavern[0] = "2123";
    tavern[1] = "2123";
    tavern[2] = "Tavern";
    tavern[5] = "Moon Tavern";
    HouseTable houses;
    REQUIRE(houses.loadFromRows({shop, tavern}));
    REQUIRE(houses.applyHouseRules(rules, MergedTransportIndexTable(), MergedTransportLocationTable(), MapStats()));
    const HouseEntry *pShop = houses.get(2122);
    REQUIRE(pShop != nullptr);
    CHECK(pShop->standardStockRule.quality == 2);
    CHECK(pShop->standardStockRule.itemTypes == std::vector<uint32_t>{27});
    const HouseEntry *pTavern = houses.get(2123);
    REQUIRE(pTavern != nullptr);
    REQUIRE(pTavern->arcomageRule.has_value());
    CHECK(pTavern->arcomageRule->towerToWin == 20);
    CHECK(pTavern->arcomageRule->rulesTextId == 61121);
}

TEST_CASE("modder report tables: a mod's house_rules rows lie inside its houses range")
{
    const ContentModManifest mod = reportMod("idRanges:\n  houses: {begin: 2121, end: 2129}\n"
        "tables:\n  - {table: training_halls, append: tables/training.yml}\n"
        "  - {table: stable_routes, append: tables/stables.yml}\n",
        {{"tables/training.yml", "- {number: 7, max_level: 40}\n"},
            {"tables/stables.yml", "- {number: 3000, destination_1: 1}\n"}});
    const std::string problems = joined(contentModOwnedRecordProblems(mod, {}));
    CHECK(problems.find("training_halls tables/training.yml:1: row 7 of the mod's house rules must lie inside its "
                        "range 2121-2129") != std::string::npos);
    CHECK(problems.find("stable_routes tables/stables.yml:1: row 3000") != std::string::npos);

    // A table over a section that is not appended to is no row of the mod's: attach stays as it was.
    const ContentModTableDescriptor *pTraining = findContentModTable("training_halls");
    REQUIRE(pTraining != nullptr);
    CHECK(pTraining->allows(ContentModOperation::Append));
    CHECK_FALSE(pTraining->allows(ContentModOperation::Patch));
    CHECK(findContentModTable("boat_routes")->allows(ContentModOperation::Attach));
}

TEST_CASE("modder report tables: a mod's icons are named for it, or are portraits under its own npcs numbers")
{
    const ContentModManifest mod = reportMod("idRanges:\n  npcs: {begin: 7001, end: 7099}\n", {});
    CHECK(contentModIconNameProblem(mod, "isle_hall").empty());
    CHECK(contentModIconNameProblem(mod, "npc7001").empty());
    CHECK(contentModIconNameProblem(mod, "npc7099").empty());
    CHECK(contentModIconNameProblem(mod, "npc7100").find("idRanges npcs (7001-7099)") != std::string::npos);
    CHECK(contentModIconNameProblem(mod, "npc07001").find("named for the mod") != std::string::npos);
    CHECK(contentModIconNameProblem(mod, "npc701").find("named for the mod") != std::string::npos);
    CHECK(contentModIconNameProblem(mod, "isle").find("isle_isle.png") != std::string::npos);
    CHECK(contentModIconNameProblem(mod, "amberisle").find("named for the mod: isle_amberisle.png")
        != std::string::npos);

    const ContentModManifest noNpcs = reportMod("", {});
    CHECK(contentModIconNameProblem(noNpcs, "npc0042").find("declares none") != std::string::npos);

    // The minimap of a new outdoor map: <mod>_<stem>, or the scene's own name of the mod.
    CHECK(contentModMinimapName("isle", "BloodMoonIsle.odm") == "isle_bloodmoonisle");
    CHECK(contentModMinimapProblem(mod, "").empty());
    CHECK(contentModMinimapProblem(mod, "Isle_Map").empty());
    CHECK_FALSE(contentModMinimapProblem(mod, "out09").empty());
}

TEST_CASE("modder report tables: allow_changed_mods accepts changed files under the same version only")
{
    const std::vector<SavedContentMod> current = {savedMod("isle", "1.0.0", "bbbb"), savedMod("reef", "2.0.0", "cc")};
    const std::vector<SavedContentMod> changed = {savedMod("isle", "1.0.0", "aaaa"), savedMod("reef", "2.0.0", "cc")};

    CHECK(savedContentModsWithChangedFiles(changed, current) == std::vector<std::string>{"isle"});
    const std::vector<SavedContentMod> accepted = savedContentModsAcceptingChangedFiles(changed, current);
    CHECK(contentModSaveMismatch({accepted, {}}, {current, {}}).empty());
    CHECK_FALSE(contentModSaveMismatch({changed, {}}, {current, {}}).empty());

    // Another version, a mod the save lacks or another order: refused as before.
    const std::vector<SavedContentMod> otherVersion = {
        savedMod("isle", "0.9.0", "aaaa"), savedMod("reef", "2.0.0", "cc")};
    CHECK(savedContentModsWithChangedFiles(otherVersion, current).empty());
    CHECK_FALSE(contentModSaveMismatch({savedContentModsAcceptingChangedFiles(otherVersion, current), {}},
        {current, {}}).empty());
    const std::vector<SavedContentMod> lacking = {savedMod("isle", "1.0.0", "aaaa")};
    CHECK_FALSE(contentModSaveMismatch({savedContentModsAcceptingChangedFiles(lacking, current), {}},
        {current, {}}).empty());
    const std::vector<SavedContentMod> reordered = {
        savedMod("reef", "2.0.0", "cc"), savedMod("isle", "1.0.0", "aaaa")};
    CHECK_FALSE(contentModSaveMismatch({savedContentModsAcceptingChangedFiles(reordered, current), {}},
        {current, {}}).empty());

    // Another save schema is no changed file.
    std::vector<SavedContentMod> otherSchema = changed;
    otherSchema[0].saveSchema = 2;
    CHECK(savedContentModsWithChangedFiles(otherSchema, current).empty());
}

TEST_CASE("modder report tables: [debug] allow_changed_mods is read and written, off by default")
{
    std::string error;
    const std::optional<GameSettings> defaults = loadGameSettingsFromText("", error);
    REQUIRE_MESSAGE(defaults, error);
    CHECK_FALSE(defaults->allowChangedMods);

    const std::optional<GameSettings> on = loadGameSettingsFromText("[debug]\nallow_changed_mods = true\n", error);
    REQUIRE_MESSAGE(on, error);
    CHECK(on->allowChangedMods);
    const std::vector<SettingsEntry> entries = serializeGameSettings(*on);
    CHECK(std::find(entries.begin(), entries.end(), SettingsEntry{"debug", "allow_changed_mods", "true"})
        != entries.end());
}

TEST_CASE("Content mods compose journal, travel, item, house and missile records")
{
    for (const auto &[table, fields] : std::vector<std::pair<std::string, std::string>>{
             {"awards", "number: 301, text: Medal, sort: 7"},
             {"autonotes", "number: 301, text: Note, category: Teacher"},
             {"npc_greetings", "number: 301, first: Greetings, again: Welcome"},
             {"scrolls", "number: 301, text: Hello"},
             {"transitions", "number: 301, text: Enter"},
             {"transition_map_texts", "map: cave.blv, transition: 301"},
             {"outdoor_travels", "map: isle.odm, up_map: reef.odm, up_side: down, up_days: 1"},
             {"house_exits", "map: cave.blv, x_1: 1, y_1: 2, z_1: 3"},
             {"house_movies", "number: 301, video: lmedhs1"},
             {"house_animations", "number: 301, movie: 301"},
             {"random_items", "number: 301, level_2: 10"},
             {"item_visuals", "item: 301, cells_x: 1, cells_y: 4, inventory_scale: 0.75"},
             {"item_placements", "item: 301, doll: 2, slot: Armor, x: -7"},
             {"complex_item_pictures", "item: 301, x_3: -1, y_3: 10"},
             {"complex_item_picture_offsets", "item: 301, portrait: 1, x: -4"},
             {"object_list", "number: 301, name: Missile, sprite: obj001, sprite_id: 2"},
             {"monster_projectiles", "token: Flare, object: 301"}})
    {
        CAPTURE(table);
        const ContentModManifest mod = reportMod("tables:\n  - {table: " + table + ", append: rows.yml}\n",
            {{"rows.yml", "- {" + fields + "}\n"}});
        std::vector<ContentModRow> rows;
        std::string error;
        REQUIRE_MESSAGE(compose(table, mod, rows, error), error);
        REQUIRE(rows.size() == 1);
        const ContentModTableDescriptor &descriptor = *findContentModTable(table);
        REQUIRE(descriptor.identify(rows[0]));
        CHECK(descriptor.allows(ContentModOperation::Patch));
        CHECK_FALSE(compose(table, mod, rows, error));
        CHECK(rows.size() == 1);
    }
}

TEST_CASE("Content mod item scales require a decimal value in (0, 1]")
{
    ContentModField field;
    field.type = ContentModFieldType::Scale;
    std::string normalized;
    for (const char *pText : {"1", ".75", "2.5e-1"})
    {
        CAPTURE(pText);
        CHECK(checkContentModFieldValue(field, pText, normalized).empty());
        CHECK(normalized == pText);
    }
    for (const char *pText : {"0", "-1", "1.1", "+0.5", "0x1p-1", "0,5", "0.5px", "1e", "nan", "inf"})
    {
        CAPTURE(pText);
        CHECK_FALSE(checkContentModFieldValue(field, pText, normalized).empty());
    }
}

TEST_CASE("Content mod price multipliers take two decimals and descriptions 700 characters")
{
    const ContentModTableDescriptor &houses = *findContentModTable("houses");
    const ContentModField &price = *houses.findField("price_multiplier");
    std::string normalized;

    for (const auto &[text, expected] : std::vector<std::pair<std::string, std::string>>{
             {"1", "1"}, {"1.5", "1.5"}, {"1.50", "1.5"}, {"2.0", "2"}, {"1.05", "1.05"}, {"100", "100"}})
    {
        CAPTURE(text);
        CHECK(checkContentModFieldValue(price, text, normalized).empty());
        CHECK(normalized == expected);
    }

    for (const char *pText :
        {"0", "0.99", "100.01", "-1", "-1.5", "1.-5", "1.", ".5", "1,5", "1.505", "1e1", "+2", "x"})
    {
        CAPTURE(pText);
        CHECK_FALSE(checkContentModFieldValue(price, pText, normalized).empty());
    }

    const ContentModTableDescriptor &items = *findContentModTable("items");
    const auto repeated = [](const std::string &character, size_t count)
    {
        std::string text;

        for (size_t index = 0; index < count; ++index)
        {
            text += character;
        }

        return text;
    };
    // Counted in characters: a Cyrillic letter has two bytes.
    CHECK(checkContentModFieldValue(*items.findField("description"), repeated("\u0436", 700), normalized).empty());
    CHECK(checkContentModFieldValue(*items.findField("description"), repeated("\u0436", 701), normalized)
        == "is longer than 700 characters");
    CHECK(checkContentModFieldValue(*items.findField("name"), repeated("\u0436", 200), normalized).empty());
    CHECK(checkContentModFieldValue(*items.findField("name"), repeated("a", 201), normalized)
        == "is longer than 200 characters");
}

TEST_CASE("Content mods refuse fields the gameplay readers would silently skip")
{
    for (const auto &[table, fields] : std::vector<std::pair<std::string, std::string>>{
             {"house_exits", "map: cave.blv, x_1: 0, y_1: 0, z_1: 0, x_2: 5"},
             {"outdoor_travels", "map: isle.odm, up_days: 5"},
             {"object_list", "number: 301, name: //comment, sprite: obj001"}})
    {
        CAPTURE(table);
        const ContentModManifest mod = reportMod("tables:\n  - {table: " + table + ", append: rows.yml}\n",
            {{"rows.yml", "- {" + fields + "}\n"}});
        std::vector<ContentModRow> rows;
        std::string error;
        CHECK_FALSE(compose(table, mod, rows, error));
        CHECK(rows.empty());
    }
}

TEST_CASE("Content mods patch just one fit of an item and reject incomplete references")
{
    const ContentModManifest mod = reportMod("tables:\n  - {table: item_placements, patch: fit.yml}\n",
        {{"fit.yml", "- target: engine:item_placements/10/2/Helm\n  expect: {x: 4}\n  set: {x: -3}\n"}});
    std::vector<ContentModRow> rows = {{"placement", "10", "1", "Helm", "4", "0"},
        {"placement", "10", "2", "Helm", "4", "0"}, {"inventory", "10"}};
    std::string error;
    REQUIRE_MESSAGE(compose("item_placements", mod, rows, error), error);
    CHECK(rows[0][4] == "4");
    CHECK(rows[1][4] == "-3");
    CHECK(rows[2].size() == 2);
    const ContentModManifest missile = reportMod("tables:\n  - {table: monster_projectiles, append: row.yml}\n",
        {{"row.yml", "- {token: Unknown, object: 999}\n"}});
    const auto never = [](const std::string &) { return false; };
    CHECK(contentModLinkProblems({missile}, [](const std::string &, uint32_t) { return false; },
        never, never).size() == 1);
}

TEST_CASE("Content mods append and patch voice columns without moving the original sets")
{
    const ContentModTableDescriptor &d = *findContentModTable("character_voices");
    std::vector<ContentModRow> rows;
    for (const std::string &name : d.columnHeaders)
    {
        rows.push_back({name, "0", "1"});
    }
    const ContentModManifest mod = reportMod("tables:\n  - {table: character_voices, append: voice.yml}\n"
        "  - {table: character_voices, patch: lines.yml}\n",
        {{"voice.yml", "- {number: 125, name: Reader, disarmed: 34, disarmed_2: 35, man: x}\n"},
            {"lines.yml", "- target: engine:voice/1\n  expect: {disarmed: 1}\n  set: {disarmed: 30}\n"}});
    std::string error;
    REQUIRE_MESSAGE(compose("character_voices", mod, rows, error), error);
    MergedCharacterVoiceTable voices;
    REQUIRE(voices.loadFromRows(rows));
    CHECK(voices.voiceSetProperty(125, "Name") == "Reader");
    CHECK(voices.voiceSetProperty(124, "Name").empty());
    CHECK(voices.voiceSetProperty(1, "Disarmed") == "30");
    CHECK(voices.soundIdsForTypes(125, {"Disarmed"}) == std::vector<uint32_t>{34, 35});
}
