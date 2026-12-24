#include "doctest/doctest.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/gameplay/GameMechanics.h"
#include "game/rules/maw/MawBalanceModel.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/MapStats.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::vector<std::string> monsterRow(int id, const std::string &picture, int level)
{
    std::vector<std::string> row(38);
    row[0] = std::to_string(id);
    row[1] = picture;
    row[2] = picture;
    row[3] = std::to_string(level);
    row[4] = "100";
    row[10] = "Short";
    row[11] = "Normal";
    row[17] = "Phys";
    row[18] = "1d6";
    return row;
}

// The families of BALANCE_MODEL.md §7.7 with MAW's base levels.
MonsterTable exampleMonsters()
{
    std::vector<std::vector<std::string>> rows;
    const auto family = [&rows](int firstId, const std::string &picture, int a, int b, int c)
    {
        rows.push_back(monsterRow(firstId, picture + " A", a));
        rows.push_back(monsterRow(firstId + 1, picture + " B", b));
        rows.push_back(monsterRow(firstId + 2, picture + " C", c));
    };
    family(85, "Dire Wolf", 9, 14, 19);
    family(100, "Centaur", 11, 14, 18);
    family(193, "Human Mercenary", 10, 17, 24);
    family(538, "FighterLeath", 14, 20, 26);
    family(637, "BThief", 8, 12, 18);
    MonsterTable table;
    REQUIRE(table.loadStatsFromRows(rows));
    return table;
}

MawMapLevels exampleMapLevels()
{
    MawMapLevels mapLevels;
    std::string error;
    REQUIRE_MESSAGE(
        mapLevels.loadFromYaml(
            "bands:\n  out02.odm: [14, 14, 17]\n  6d03.blv: [11, 13, 15]\n"
            "horizontal_starter_maps: [out01.odm]\n"
            "madness:\n  starting_maps: [out01.odm]\n  levels:\n    6d03.blv: 43\n",
            error),
        error);
    return mapLevels;
}

std::vector<int> levelsOf(const std::unordered_map<int, int> &levels, const std::vector<int> &ids)
{
    std::vector<int> result;

    for (int id : ids)
    {
        result.push_back(levels.at(id));
    }

    return result;
}
}

TEST_CASE("MAW monster levels follow the Ravenshore worked example")
{
    const MonsterTable monsters = exampleMonsters();
    const MawMapLevels mapLevels = exampleMapLevels();
    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "out02.odm";
    inputs.encounterPictures = {"Human Mercenary", "Centaur", "Dire Wolf"};
    const std::vector<int> ids = {85, 86, 87, 100, 101, 102, 193, 194, 195};

    CHECK_EQ(levelsOf(resolveMawMonsterLevels(monsters, mapLevels, inputs), ids),
             std::vector<int>{9, 14, 19, 11, 14, 18, 10, 17, 24});

    inputs.partyLevel = 100;
    CHECK_EQ(levelsOf(resolveMawMonsterLevels(monsters, mapLevels, inputs), ids),
             std::vector<int>{105, 110, 115, 107, 110, 114, 106, 113, 119});

    inputs.partyLevel = 0;
    inputs.horizontalProgression = true;
    CHECK_EQ(levelsOf(resolveMawMonsterLevels(monsters, mapLevels, inputs), ids),
             std::vector<int>{23, 28, 33, 25, 28, 32, 24, 31, 38});

    inputs.resetCount = 1;
    CHECK_EQ(levelsOf(resolveMawMonsterLevels(monsters, mapLevels, inputs), ids),
             std::vector<int>{43, 48, 53, 45, 48, 52, 44, 51, 58});
}

TEST_CASE("MAW monster levels on a Beyond Madness fixed-level map")
{
    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "6d03.blv";
    inputs.encounterPictures = {"BThief", "FighterLeath", "0"};
    inputs.horizontalProgression = true;
    inputs.madness = true;

    // BALANCE_MODEL.md §7.7: Thief 31, Burglar 39, Rogue 51, Thug 35, Ruffian 47, Brigand 59 (its text gives the band
    // as 11/15/15; map_levels.yml and these levels use 11/13/15).
    CHECK_EQ(levelsOf(resolveMawMonsterLevels(exampleMonsters(), exampleMapLevels(), inputs),
                      {637, 638, 639, 538, 539, 540}),
             std::vector<int>{31, 39, 51, 35, 47, 59});
    CHECK_EQ(mawMonsterFamily(nullptr, 637).row(2), 638);
    CHECK_EQ(mawMonsterFamily(nullptr, 639).row(2), 638);
}

TEST_CASE("MAW reads a world's monster families by picture and gives them map levels")
{
    std::vector<std::vector<std::string>> rows;
    // MAW's own triple, a row of MMMerge's later ones, and MM9-like rows off MAW's id % 3 grid: a townsperson, a
    // family whose A row sits at id % 3 == 0, and a family without an A row.
    rows.push_back(monsterRow(85, "Dire Wolf A", 9));
    rows.push_back(monsterRow(86, "Dire Wolf B", 14));
    rows.push_back(monsterRow(87, "Dire Wolf C", 19));
    rows.push_back(monsterRow(901, "custom:crusader_green", 5));
    rows.push_back(monsterRow(9074, "MM9 74 Townsfolk Child", 1));
    rows.push_back(monsterRow(9075, "MM9 Dragonfly A", 6));
    rows.push_back(monsterRow(9076, "MM9 Dragonfly B", 10));
    rows.push_back(monsterRow(9077, "MM9 Dragonfly C", 14));
    rows.push_back(monsterRow(9100, "MM9 Pod B", 20));
    rows.push_back(monsterRow(9101, "MM9 Pod C", 24));
    // A family whose rows lie apart (MM9's Honk: A 9216, B 9187, C 9188).
    rows.push_back(monsterRow(9187, "MM9 Honk B", 75));
    rows.push_back(monsterRow(9188, "MM9 Honk C", 80));
    rows.push_back(monsterRow(9216, "MM9 Honk A", 70));
    MonsterTable monsters;
    REQUIRE(monsters.loadStatsFromRows(rows));

    // MAW's rows keep their triples by id.
    const MawMonsterFamily wolf = mawMonsterFamily(&monsters, 87);
    CHECK_EQ(wolf.tier, 3);
    CHECK_EQ(wolf.row(1), 85);
    CHECK_EQ(wolf.row(2), 86);

    const MawMonsterFamily mite = mawMonsterFamily(&monsters, 9075);
    CHECK_EQ(mite.tier, 1);
    CHECK_EQ(mite.row(2), 9076);
    CHECK_EQ(mite.row(3), 9077);
    CHECK_EQ(mawMonsterFamily(&monsters, 9077).tier, 3);
    CHECK_EQ(mawMonsterFamily(&monsters, 9077).row(1), 9075);

    // A row without a tier is a family of its own at tier B.
    const MawMonsterFamily child = mawMonsterFamily(&monsters, 9074);
    CHECK_EQ(child.tier, 2);
    CHECK_EQ(child.row(2), 9074);
    CHECK_EQ(child.row(3), 9074);

    const MawMonsterFamily honk = mawMonsterFamily(&monsters, 9216);
    CHECK_EQ(honk.tier, 1);
    CHECK_EQ(honk.row(2), 9187);
    CHECK_EQ(honk.row(3), 9188);

    // A family without an A row falls back to its B row.
    const MawMonsterFamily pod = mawMonsterFamily(&monsters, 9101);
    CHECK_EQ(pod.tier, 3);
    CHECK_EQ(pod.row(2), 9100);
    CHECK_EQ(pod.row(1), 9100);

    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "out02.odm";
    inputs.encounterPictures = {"MM9 Dragonfly", "Dire Wolf", "0"};
    inputs.partyLevel = 100;
    const std::unordered_map<int, int> levels = resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs);
    // The world's rows climb with the party as MAW's do; MMMerge's later rows keep their table levels.
    CHECK(levels.at(9076) > 100);
    CHECK(levels.at(9077) > levels.at(9076));
    CHECK(levels.at(9074) > 100);
    CHECK_FALSE(levels.contains(901));

    CHECK(mawArenaMap("D42.blv"));
    CHECK(mawArenaMap("7d05.blv"));
    CHECK(mawArenaMap("thearena.blv"));
    CHECK(mawArenaMap("xeen_xd20.blv"));
    CHECK_FALSE(mawArenaMap("isleofashes.blv"));
}

TEST_CASE("MAW sizes the Arena's monsters by the Endless Arena's level")
{
    const MonsterTable monsters = exampleMonsters();
    // The families by table level of their C row, a tie by id: Centaur, BThief, Dire Wolf, Mercenary, FighterLeath.
    CHECK_EQ(mawArenaWaveMonster(1, monsters), 101);
    CHECK_EQ(mawArenaWaveMonster(2, monsters), 638);
    CHECK_EQ(mawArenaWaveMonster(3, monsters), 86);
    CHECK_EQ(mawArenaWaveMonster(6, monsters), 101);
    CHECK_EQ(mawArenaWaveMonster(0, monsters), 0);

    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "d42.blv";
    inputs.partyLevel = 300;
    inputs.arenaLevel = 1;
    std::unordered_map<int, int> levels = resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs);
    // Level 1: every B row at 6 + 6, the second wave's family 2 higher, the third's 4; the party's levels add nothing.
    CHECK_EQ(levels.at(101), 12);
    CHECK_EQ(levels.at(638), 14);
    CHECK_EQ(levels.at(86), 16);
    CHECK_EQ(levels.at(194), 12);
    // The A and C rows keep 1.2 times their table distance from the B row, never below 5.
    CHECK_EQ(levels.at(85), 10);
    CHECK_EQ(levels.at(87), 22);
    CHECK_EQ(levels.at(193), 5);
    CHECK_EQ(levels.at(195), 20);

    // Level 2 brings the next three families; past the last one the list starts again, at the level's numbers.
    inputs.arenaLevel = 2;
    levels = resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs);
    CHECK_EQ(levels.at(194), 18);
    CHECK_EQ(levels.at(539), 20);
    CHECK_EQ(levels.at(101), 22);
    CHECK_EQ(levels.at(86), 18);

    // Before the first bout the Arena is sized for level 1; Beyond Madness climbs 8 a level.
    inputs.arenaLevel = 0;
    CHECK_EQ(resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs).at(638), 14);
    inputs.arenaLevel = 3;
    inputs.madness = true;
    CHECK_EQ(resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs).at(539), 32);

    // The rules resolve the Arena again when its level moves.
    MawRules rules(RulesetOptions{}, exampleMapLevels());
    MapStatsEntry arena;
    arena.fileName = "d42.blv";
    CHECK_EQ(rules.monsterLevels(monsters, arena).at(194), 12);
    rules.setArenaLevel(2);
    CHECK_EQ(rules.monsterLevels(monsters, arena).at(194), 18);
}

TEST_CASE("a world's MAW balance adds its maps, story bands and completion exclusions")
{
    MawMapLevels mapLevels = exampleMapLevels();
    std::string error;
    REQUIRE_MESSAGE(mapLevels.loadWorldBalance(
                        "completion_exclude: [\"MM9 Sea Monster\"]\n"
                        "maps:\n"
                        "  isleofashes.blv: {band: [3, 3, 4], horizontal_starter: true, madness_start: true,"
                        " madness_level: 4}\n"
                        "  frosgardcity.blv: {band: [24, 28, 32], story_bands: [{qbit: 90104, band: [66, 72, 78]}],"
                        " completion_exclude: [9107, Horde Grunt]}\n"
                        "  inventastorca.blv: {band: [28, 33, 48], natives: [MM9 Icky, MM9 Highwayman, MM9 Lich]}\n",
                        error),
        error);
    CHECK(mapLevels.lists("isleofashes.blv"));
    CHECK(mapLevels.isHorizontalStarterMap("isleofashes.blv"));
    CHECK(mapLevels.isMadnessStartingMap("isleofashes.blv"));
    CHECK_EQ(mapLevels.madnessLevel("isleofashes.blv"), 4);
    REQUIRE(mapLevels.natives("InventaStorca.blv") != nullptr);
    CHECK_EQ((*mapLevels.natives("inventastorca.blv"))[2], "MM9 Lich");
    CHECK(mapLevels.natives("isleofashes.blv") == nullptr);

    // The story band waits for its quest bit.
    CHECK(mapLevels.band("frosgardcity.blv") == std::array<double, 3>{24, 28, 32});
    CHECK_EQ(mapLevels.storyBandQBits(), std::vector<uint32_t>{90104});
    CHECK(mapLevels.setReachedStoryQBits({90104}));
    CHECK_FALSE(mapLevels.setReachedStoryQBits({90104}));
    CHECK(mapLevels.band("FrosgardCity.blv") == std::array<double, 3>{66, 72, 78});

    // Left out of the clearing: the file's families on every map, a map's own rows and names.
    MonsterTable::MonsterStatsEntry seaMonster;
    seaMonster.id = 9178;
    seaMonster.name = "Sea Monster Female";
    seaMonster.pictureName = "MM9 Sea Monster B";
    MonsterTable::MonsterStatsEntry guard;
    guard.id = 9107;
    guard.pictureName = "MM9 107 Town Guard";
    MonsterTable::MonsterStatsEntry grunt;
    grunt.id = 9129;
    grunt.name = "Horde Grunt";
    grunt.pictureName = "MM9 Horde A";
    MonsterTable::MonsterStatsEntry seaSerpent = seaMonster;
    seaSerpent.pictureName = "MM9 Sea Monsters B";
    CHECK_FALSE(mapLevels.countsForCompletion("isleofashes.blv", seaMonster));
    CHECK(mapLevels.countsForCompletion("isleofashes.blv", guard));
    CHECK(mapLevels.countsForCompletion("isleofashes.blv", seaSerpent));
    CHECK_FALSE(mapLevels.countsForCompletion("frosgardcity.blv", guard));
    CHECK_FALSE(mapLevels.countsForCompletion("frosgardcity.blv", grunt));
    CHECK_FALSE(mapLevels.countsForCompletion("frosgardcity.blv", seaMonster));
    // Maps of MAW's own list are untouched.
    CHECK(mapLevels.countsForCompletion("out02.odm", seaMonster));

    // A map both lists is an error.
    MawMapLevels twice = exampleMapLevels();
    CHECK_FALSE(twice.loadWorldBalance("maps:\n  out02.odm: {band: [1, 2, 3]}\n", error));

    // Without a band, a listed map's entry only leaves monsters out of its clear (a scenario's sparring pit).
    MawMapLevels pit = exampleMapLevels();
    const std::array<double, 3> band = pit.band("out02.odm");
    REQUIRE_MESSAGE(pit.loadWorldBalance("maps:\n  out02.odm: {completion_exclude: [9107]}\n", error), error);
    CHECK_FALSE(pit.countsForCompletion("out02.odm", guard));
    CHECK(pit.countsForCompletion("out02.odm", grunt));
    CHECK(pit.band("out02.odm") == band);
}

TEST_CASE("Beyond Madness centres extra families on fixed maps unless excluded and respects native slots")
{
    MawMapLevels levels = exampleMapLevels();
    const MonsterTable monsters = exampleMonsters();
    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "6d03.blv";
    inputs.encounterPictures = {"BThief", "FighterLeath", "0"};
    inputs.horizontalProgression = true;
    inputs.madness = true;
    const auto original = resolveMawMonsterLevels(monsters, levels, inputs);

    std::string error;
    REQUIRE_MESSAGE(levels.loadWorldBalance(
        "madness_map_level_exclusions: [101, 638]\n"
        "band_overrides:\n  out02.odm: {band: [30, 40, 50], madness_level: 300}\n", error), error);
    CHECK(levels.band("OUT02.ODM")[1] == 40);
    CHECK(levels.madnessLevel("out02.odm") == 300);
    const auto scaled = resolveMawMonsterLevels(monsters, levels, inputs);
    CHECK_EQ(levelsOf(scaled, {85, 86, 87}), std::vector<int>{33, 43, 53});
    CHECK(scaled.at(638) == original.at(638)); // BThief is already native in the low slot.
    CHECK(original.at(101) == 43);
    CHECK(scaled.at(101) == 17); // Excluded Centaurs keep the original MAW offset.
    inputs.madness = false;
    CHECK(resolveMawMonsterLevels(monsters, levels, inputs)
        == resolveMawMonsterLevels(monsters, exampleMapLevels(), inputs));
    CHECK_FALSE(levels.loadWorldBalance("band_overrides:\n  absent.blv: {band: [1, 2, 3]}\n", error));
    CHECK_FALSE(levels.loadWorldBalance("madness_map_level_exclusions: [101]\n", error));
}

TEST_CASE("Beyond Madness keeps a map's traps halfway to their own level")
{
    MawMapLevels plain;
    MawMapLevels trapped;
    std::string error;
    REQUIRE_MESSAGE(plain.loadWorldBalance(
        "maps:\n  lake.odm: {band: [6, 9, 12], madness_level: 18}\n", error), error);
    REQUIRE_MESSAGE(trapped.loadWorldBalance(
        "maps:\n  lake.odm: {band: [6, 9, 12], madness_level: 18, madness_traps: [101]}\n", error), error);
    CHECK(trapped.isMadnessTrap("LAKE.ODM", 101));
    CHECK_FALSE(trapped.isMadnessTrap("lake.odm", 86));
    CHECK_FALSE(trapped.isMadnessTrap("out02.odm", 101));

    const MonsterTable monsters = exampleMonsters();
    MawMonsterLevelInputs inputs;
    inputs.mapFileName = "lake.odm";
    inputs.encounterPictures = {"0", "0", "0"};
    inputs.horizontalProgression = true;
    inputs.madness = true;
    const auto before = resolveMawMonsterLevels(monsters, plain, inputs);
    const auto after = resolveMawMonsterLevels(monsters, trapped, inputs);
    CHECK(before.at(101) == 18);
    CHECK(after.at(101) > before.at(101));
    for (const auto &[monsterId, level] : before)
    {
        if (monsterId < 100 || monsterId > 102)
        {
            CHECK(after.at(monsterId) == level);
        }
    }
    // The other modes read no trap.
    inputs.madness = false;
    CHECK(resolveMawMonsterLevels(monsters, plain, inputs) == resolveMawMonsterLevels(monsters, trapped, inputs));
    CHECK_FALSE(trapped.loadWorldBalance(
        "maps:\n  pond.odm: {band: [6, 9, 12], madness_level: 18, madness_traps: [101, 101]}\n", error));
}

TEST_CASE("a world's MAW balance names its placed bosses' health multipliers")
{
    MawMapLevels mapLevels = exampleMapLevels();
    std::string error;
    REQUIRE_MESSAGE(mapLevels.loadWorldBalance("bosses:\n  10239: 4\n  10186: 2.5\n", error), error);
    CHECK(mapLevels.bossHealthMultiplier(10239) == doctest::Approx(4.0));
    CHECK(mapLevels.bossHealthMultiplier(10186) == doctest::Approx(2.5));
    // Every other row, MM's own bosses included, keeps MAW's own sizing.
    CHECK(mapLevels.bossHealthMultiplier(646) == doctest::Approx(1.0));
    CHECK(mapLevels.bossHealthMultiplier(10180) == doctest::Approx(1.0));

    MawMapLevels zero = exampleMapLevels();
    CHECK_FALSE(zero.loadWorldBalance("bosses:\n  10239: 0\n", error));
    MawMapLevels twice = exampleMapLevels();
    REQUIRE(twice.loadWorldBalance("bosses:\n  10239: 3\n", error));
    CHECK_FALSE(twice.loadWorldBalance("bosses:\n  10239: 3\n", error));
}

TEST_CASE("the installed MAW map levels load")
{
    MawMapLevels mapLevels;
    std::string error;
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/map_levels.yml");
    const std::string text{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    REQUIRE_MESSAGE(mapLevels.loadFromYaml(text, error), error);
    CHECK_EQ(mapLevels.band("OUT02.ODM"), std::array<double, 3>{14, 14, 17});
    CHECK_EQ(mapLevels.band("7out02.odm")[1], 11.5);
    CHECK_EQ(mapLevels.band("d22.blv"), std::array<double, 3>{40, 40, 40});
    CHECK(mapLevels.isHorizontalStarterMap("oute3.odm"));
    CHECK_EQ(mapLevels.madnessLevel("d37.blv"), 500);
    CHECK_EQ(mapLevels.madnessLevel("out02.odm"), 26);
    CHECK_EQ(mapLevels.madnessLevel("no_such_map.odm"), 0);
}

TEST_CASE("MAW monster rules size a spawn from its family's B level")
{
    const MonsterTable monsters = exampleMonsters();
    MawRules rules(RulesetOptions{}, exampleMapLevels());
    MapStatsEntry map = {};
    map.fileName = "out02.odm";
    map.name = "Ravenshore";
    map.encounter1.pictureName = "Human Mercenary";
    map.encounter2.pictureName = "Centaur";
    map.encounter3.pictureName = "Dire Wolf";
    map.mergedContinentId = 1;
    GameplayBolsterRuntimeContext context = {};
    context.pMap = &map;
    context.pMonsterTable = &monsters;
    const MonsterTable::MonsterStatsEntry *pStrong = monsters.findStatsById(195);
    REQUIRE(pStrong != nullptr);

    const GameplayMonsterBolsterResult strong = rules.gameRules().monsters.resolveMonster(context, *pStrong, nullptr);
    const ActorRulesetFacts &facts = strong.rulesetFacts;
    CHECK_EQ(facts.level, 24);
    CHECK_EQ(facts.familyLevel, 17);
    CHECK_EQ(facts.tier, 3);

    // MAW sizes a placed monster itself: hit points of its own (MM6's Q) count in Standard only.
    MonsterTable named = exampleMonsters();
    REQUIRE(named.loadUniqueNamesFromRows({{"123", "Q", "16000"}}));
    GameplayBolsterRuntimeContext namedContext = context;
    namedContext.pMonsterTable = &named;
    namedContext.uniqueNameId = 123;
    CHECK_EQ(rules.gameRules().monsters.resolveMonster(namedContext, *pStrong, nullptr).maxHp, strong.maxHp);

    // Without a party the model sizes for five; every example row has the same HP, so the tier ratio is 1.
    MawBalanceModel model(mawModelConfig(RulesetOptions{}, 5));
    CHECK_EQ(strong.maxHp, int(mawRound(model.monsterHealth(17))));
    // Attack 1 is sized against the defence its damage kind meets (MAW 249b00da).
    const MawDamageClass attack1Class =
        GameMechanics::parseCombatDamageType(pStrong->attack1Type) == CombatDamageType::Physical
        ? MawDamageClass::Physical
        : MawDamageClass::Magic;
    CHECK(facts.attack1Damage == doctest::Approx(model.monsterDamage(17, attack1Class) * 1.5));
    CHECK_EQ(facts.experience, uint32_t(mawRound(24 * 20 + std::pow(24.0, 1.8))));
    CHECK_FALSE(strong.statsEnabled);

    // A reload keeps the actor's level and rolls: a boss's multipliers apply to the same family numbers.
    ActorRulesetFacts boss = facts;
    boss.bossHealthMultiplier = 3;
    boss.bossDamageMultiplier = 1.25f;
    context.pExistingFacts = &boss;
    const GameplayMonsterBolsterResult bossResult =
        rules.gameRules().monsters.resolveMonster(context, *pStrong, nullptr);
    CHECK_EQ(bossResult.rulesetFacts.level, 24);
    CHECK_EQ(bossResult.maxHp, int(mawRound(model.monsterHealth(17) * 3)));
    CHECK(bossResult.rulesetFacts.attack1Damage
        == doctest::Approx(model.monsterDamage(17, attack1Class) * 1.5 * 1.25));
}

TEST_CASE("MAW level banks follow the experience curve and the continent it was earned on")
{
    MawGameState state;
    state.addBankedExperience(1000, 1);
    CHECK(state.continentLevels[0] == doctest::Approx(2));
    state.addBankedExperience(44000, 3);
    CHECK(state.continentLevels[2] == doctest::Approx(8));
    CHECK(state.totalLevel() == doctest::Approx(10));
    CHECK(state.levelOutside(1) == doctest::Approx(8));
    CHECK(state.levelOutside(7) == doctest::Approx(10));

    // The World of Xeen's two faces (continents 6 and 7) bank into one fifth bank: a face's monsters ignore what was
    // earned on either face and grow with the other worlds' levels; the other worlds' grow with Xeen's.
    MawGameState xeen = state;
    xeen.addBankedExperience(196000, 6);
    const double cloudside = xeen.continentLevels[4];
    CHECK(cloudside > 0);
    xeen.addBankedExperience(200000, 7);
    CHECK(xeen.continentLevels[4] > cloudside);
    CHECK(xeen.continentLevels[0] == doctest::Approx(2));
    CHECK(xeen.levelOn(6) == doctest::Approx(xeen.levelOn(7)));
    CHECK(xeen.levelOutside(7) == doctest::Approx(10));
    CHECK(xeen.levelOutside(1) == doctest::Approx(8 + xeen.continentLevels[4]));

    MawRules rules(RulesetOptions{}, MawMapLevels{});
    CHECK_EQ(rules.gameRules().experience.experienceForNextLevel(1), 1000u);
    CHECK_EQ(rules.gameRules().experience.experienceForNextLevel(100), 5050000u);
    CHECK_EQ(rules.gameRules().experience.experienceForNextLevel(149), 11989625u);
}

TEST_CASE("MAW monster density follows the difficulty")
{
    MapStatsEntry map = {};
    map.encounter1 = {.difficulty = 1, .minCount = 1, .maxCount = 3};
    map.encounter2 = {.difficulty = 2, .minCount = 0, .maxCount = 5};
    map.encounter3 = {.difficulty = 5, .minCount = 1, .maxCount = 1};
    const auto adjusted = [&map](RulesetDifficulty difficulty, RulesetChallengeMode mode)
    {
        RulesetOptions options;
        options.difficulty = difficulty;
        options.challengeMode = mode;
        MawRules rules(options, MawMapLevels{});
        MapStatsEntry copy = map;
        rules.gameRules().monsters.adjustMapEncounters(copy);
        return copy;
    };

    MapStatsEntry maw = adjusted(RulesetDifficulty::Maw, RulesetChallengeMode::None);
    CHECK_EQ(maw.encounter1.maxCount, 3);

    MapStatsEntry hard = adjusted(RulesetDifficulty::Hard, RulesetChallengeMode::None);
    CHECK_EQ(hard.encounter1.maxCount, 4);
    CHECK_EQ(hard.encounter2.maxCount, 5);
    CHECK_EQ(hard.encounter3.minCount, 1);

    MapStatsEntry nightmare = adjusted(RulesetDifficulty::Nightmare, RulesetChallengeMode::None);
    CHECK_EQ(nightmare.encounter1.minCount, 2);
    CHECK_EQ(nightmare.encounter1.difficulty, 2);
    CHECK_EQ(nightmare.encounter3.maxCount, 1);
    CHECK_EQ(nightmare.encounter3.difficulty, 5);

    MapStatsEntry doom = adjusted(RulesetDifficulty::Maw, RulesetChallengeMode::Doom);
    CHECK_EQ(doom.encounter2.maxCount, 7);
    CHECK_EQ(doom.encounter2.minCount, 2);
}

TEST_CASE("MAW picks bosses among a map's hostile unnamed C-tier monsters")
{
    const MonsterTable monsters = exampleMonsters();
    const MonsterTable::MonsterStatsEntry *pStrong = monsters.findStatsById(195);
    const MonsterTable::MonsterStatsEntry *pWeak = monsters.findStatsById(193);
    REQUIRE(pStrong != nullptr);
    REQUIRE(pWeak != nullptr);
    MapStatsEntry map = {};
    map.fileName = "out02.odm";
    GameplayBolsterRuntimeContext context = {};
    context.pMap = &map;
    context.pMonsterTable = &monsters;
    const auto place = [&](RulesetDifficulty difficulty, std::vector<ActorRulesetFacts> &facts)
    {
        RulesetOptions options;
        options.difficulty = difficulty;
        MawRules rules(options, MawMapLevels{});
        rules.setRandomRootSeed(1234);
        std::vector<MapMonsterPlacement> placements;
        for (size_t index = 0; index < facts.size(); ++index)
        {
            facts[index] = {.level = 24, .familyLevel = 17, .tier = 3};
            placements.push_back({index % 2 == 0 ? pStrong : pWeak, index == 0, true, &facts[index]});
        }
        return rules.gameRules().monsters.placeMapMonsters(context, placements);
    };

    std::vector<ActorRulesetFacts> facts(200);
    CHECK_FALSE(place(RulesetDifficulty::Normal, facts));

    REQUIRE(place(RulesetDifficulty::Maw, facts));
    size_t bosses = 0;
    for (size_t index = 0; index < facts.size(); ++index)
    {
        if (facts[index].bossAffix == 0)
        {
            continue;
        }
        ++bosses;
        // Only unnamed C rows: even indices hold the C row, index 0 is named.
        CHECK_EQ(index % 2, 0u);
        CHECK_NE(index, 0u);
        CHECK_EQ(facts[index].level, 2 * 24 - 17);
        CHECK(facts[index].bossHealthMultiplier >= 2.5f * (1 + 31.0f / 255));
        CHECK(facts[index].bossHealthMultiplier <= 3.75f * (1 + 31.0f / 255) + 1e-4f);
        CHECK(facts[index].bossDamageMultiplier >= 1.2f);
        CHECK(facts[index].bossDamageMultiplier <= 1.4f);
    }
    // ceil((200 - 30) / 150)
    CHECK_EQ(bosses, 2u);
}

TEST_CASE("MAW Nightmare rules: food for saving and no teleports near enemies")
{
    RulesetOptions options;
    MawRules maw(options, MawMapLevels{});
    CHECK_EQ(maw.gameRules().monsters.saveFoodCost("d08.blv", true, true, false), 0);
    CHECK_FALSE(maw.gameRules().monsters.teleportBlockedNearEnemies());

    options.difficulty = RulesetDifficulty::Nightmare;
    MawRules nightmare(options, MawMapLevels{});
    const MonsterRules &rules = nightmare.gameRules().monsters;
    CHECK(rules.teleportBlockedNearEnemies());
    CHECK_EQ(rules.saveFoodCost("D08.blv", true, false, false), 2);
    CHECK_EQ(rules.saveFoodCost("d08.blv", true, true, false), 10);
    CHECK_EQ(rules.saveFoodCost("out02.odm", false, false, false), 0);
    CHECK_EQ(rules.saveFoodCost("out02.odm", false, true, false), 3);
    // A map with no monster to clear (DD-25's dwarf hall: only villagers) stands cleared: saving there is free.
    CHECK_EQ(rules.saveFoodCost("xeen_dd25.blv", true, false, true), 0);
    CHECK_EQ(rules.saveFoodCost("xeen_dd25.blv", true, false, false), 2);
    // Free once cleared since the last refill (MON-3).
    nightmare.state().clearedSinceRefill.insert("d08.blv");
    CHECK_EQ(rules.saveFoodCost("D08.blv", true, true, false), 0);
}
