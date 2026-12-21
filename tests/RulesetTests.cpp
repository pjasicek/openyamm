#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/TextTable.h"
#include "game/content/ContentTableComposer.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/debug/MawTestParties.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemEnchantTables.h"
#include "game/maps/ActorModelManifest.h"
#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"
#include "game/party/SkillData.h"
#include "game/rules/GameRules.h"
#include "game/rules/LootFilter.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/SpellTable.h"
#include "tests/SaveIndoorResetCarryCuts.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <array>
#include <cctype>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <map>
#include <optional>
#include <random>
#include <string>
#include <unordered_set>
#include <vector>

#include <yaml-cpp/yaml.h>

using OpenYAMM::Game::RulesetChallengeMode;
using OpenYAMM::Game::RulesetDefinition;
using OpenYAMM::Game::RulesetDifficulty;
using OpenYAMM::Game::RulesetLootFilterPreset;
using OpenYAMM::Game::RulesetOptions;
using OpenYAMM::Game::RulesetProgression;
using OpenYAMM::Game::RulesetSelection;

namespace
{
using Rows = std::vector<std::vector<std::string>>;

// GameDataLoader::setActiveRuleset sets the skill display names process-wide; put Standard's back after a MAW load so
// the tests that run later (the teachers' topics) do not read MAW's names ("Ascension" for Learning).
struct StandardSkillNamesRestorer
{
    ~StandardSkillNamesRestorer()
    {
        OpenYAMM::Game::setSkillDisplayNameOverrides(OpenYAMM::Game::standardRulesetDefinition().skillNames);
    }
};

constexpr const char *MawRulesetYaml =
    "id: maw\n"
    "name: MAW\n"
    "description: Might and Magic rebalance\n"
    "credits: [Malekith, Rawsugar]\n"
    "guide_url: https://example.org/maw-guide/\n"
    "contentSchemaVersion: 2\n"
    "options:\n"
    "  difficulties: [easy, normal, maw, hard, hell, nightmare]\n"
    "  defaultDifficulty: maw\n"
    "  progressions: [free, horizontal]\n"
    "  defaultProgression: free\n"
    "  challengeModes: [none, doom]\n"
    "  randomizer: false\n"
    "  preferences: true\n"
    "skillNames:\n"
    "  Learning: Ascension\n"
    "tables:\n"
    "  - table: class_skills.txt\n"
    "    mode: override\n"
    "    path: patches/class_skills.txt\n"
    "  - table: items.txt\n"
    "    mode: override\n"
    "    path: patches/items.txt\n"
    "    headerRow: 1\n"
    "  - table: english/potion.txt\n"
    "    mode: replace\n"
    "    path: tables/potion.txt\n"
    "  - table: class_skills.txt\n"
    "    mode: override\n"
    "    path: content/class_skills_patch.txt\n";

std::filesystem::path makeTemporaryRoot(const std::string &name)
{
    const uint64_t tickCount = static_cast<uint64_t>(
        std::chrono::steady_clock::now().time_since_epoch().count());
    return std::filesystem::temp_directory_path() / ("openyamm_" + name + "_" + std::to_string(tickCount));
}

void writeTextFile(const std::filesystem::path &path, const std::string &contents)
{
    std::filesystem::create_directories(path.parent_path());
    std::ofstream file(path, std::ios::binary);
    file << contents;
}

Rows classSkillRows()
{
    return {
        {"", "Archer", "Cleric", "Knight"},
        {"Staff", "B", "B", "E"},
        {"Sword", "E", "-", "M"},
        {"Bow", "G", "-", "E"},
    };
}

RulesetDefinition parseMaw()
{
    std::string error;
    const std::optional<RulesetDefinition> definition =
        OpenYAMM::Game::parseRulesetDefinition(MawRulesetYaml, "maw", error);
    REQUIRE_MESSAGE(definition.has_value(), error);
    return *definition;
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
}

void writeBytes(const std::filesystem::path &path, const std::vector<uint8_t> &bytes)
{
    std::ofstream file(path, std::ios::binary);
    file.write(reinterpret_cast<const char *>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
}

// The layout identities of minimalSave's current outdoor and indoor states (save version 162).
constexpr uint64_t OutdoorLayoutMarker = 0x0dd0a11ce0dd0a11ull;
constexpr uint64_t IndoorLayoutMarker = 0x0bb1a5e0bb1a5e01ull;
// The time left of the party's last buff (MM9's Fleet Foot, version 168), which older saves lack.
constexpr float FleetFootBuffMarker = 4321.875f;
// The time left of the indoor state's Armageddon (version 170), which older saves lack.
constexpr float IndoorArmageddonMarker = 6543.125f;
// The indoor party's movement accumulator, followed by its pending jump and its swim memory (version 166).
constexpr float IndoorMoveAccumulatorMarker = 7654.375f;

OpenYAMM::Game::GameSaveData minimalSave()
{
    OpenYAMM::Game::GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "ruleset check";
    save.outdoorWorld.mapLayoutIdentity = OutdoorLayoutMarker;
    save.indoorScene.mapLayoutIdentity = IndoorLayoutMarker;
    save.party.partyBuffs[size_t(OpenYAMM::Game::PartyBuffId::FleetFoot)].remainingSeconds = FleetFootBuffMarker;
    save.indoorScene.worldRuntime.armageddon.remainingSeconds = IndoorArmageddonMarker;
    save.indoorScene.partyRuntime.movementAccumulatorSeconds = IndoorMoveAccumulatorMarker;
    return save;
}

std::optional<OpenYAMM::Game::GameSaveData> roundTrip(const OpenYAMM::Game::GameSaveData &save, std::string &error)
{
    const std::filesystem::path path = makeTemporaryRoot("ruleset_save").replace_extension(".oysav");
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);
    std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    return restored;
}
}

TEST_CASE("ruleset table overrides set cells by key and by column name or index")
{
    Rows rows = classSkillRows();
    const Rows patch = {
        {"key", "column", "value"},
        {"Sword", "Archer", "M"},
        {"Bow", "#3", "G"},
        {"Staff", "Cleric", ""},
        {"", "", ""},
    };

    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::applyTableCellOverrides(rows, patch, 0, 0, error), error);
    CHECK_EQ(rows[2][1], "M");
    CHECK_EQ(rows[3][3], "G");
    CHECK_EQ(rows[1][2], "");
    // Untouched cells and the header keep their values.
    CHECK_EQ(rows[2][3], "M");
    CHECK_EQ(rows[0], classSkillRows()[0]);
}

TEST_CASE("ruleset table overrides use the configured key column and header row")
{
    Rows rows = {
        {"", "", ""},
        {"Name", "Item #", "Value"},
        {"Longsword", "1", "100"},
        {"Dagger", "2", "40"},
    };
    const Rows patch = {{"key", "column", "value"}, {"2", "Value", "55"}, {"1", "Name", "Broadsword"}};

    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::applyTableCellOverrides(rows, patch, 1, 1, error), error);
    CHECK_EQ(rows[3][2], "55");
    CHECK_EQ(rows[2][0], "Broadsword");
}

TEST_CASE("ruleset table overrides can extend a short row")
{
    Rows rows = {{"", "A", "B", "C"}, {"x", "1"}};
    const Rows patch = {{"key", "column", "value"}, {"x", "C", "3"}};

    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::applyTableCellOverrides(rows, patch, 0, 0, error), error);
    REQUIRE_EQ(rows[1].size(), 4u);
    CHECK_EQ(rows[1][3], "3");
}

TEST_CASE("ruleset table overrides can key rows by their number and append rows")
{
    Rows rows = {{"Bonus", "Suffix"}, {"Fire", "of Fire"}, {"Note", "a note"}};
    const Rows patch = {{"key", "column", "value"}, {"2", "Suffix", "of Ice"}, {"3", "Bonus", "Air"}};

    std::string error;
    REQUIRE_MESSAGE(
        OpenYAMM::Game::applyTableCellOverrides(rows, patch, OpenYAMM::Game::RowNumberKeyColumn, 0, error), error);
    REQUIRE_EQ(rows.size(), 4u);
    CHECK_EQ(rows[2][1], "of Ice");
    CHECK_EQ(rows[3][0], "Air");
    // The header row is not a patch target.
    Rows header = {{"key", "column", "value"}, {"0", "Bonus", "x"}};
    CHECK_FALSE(OpenYAMM::Game::applyTableCellOverrides(rows, header, OpenYAMM::Game::RowNumberKeyColumn, 0, error));

    Rows keyed = {{"Id", "Name"}, {"1", "One"}};
    REQUIRE_MESSAGE(OpenYAMM::Game::appendTableRows(keyed, {{"2", "Two"}}, 0, 0, error), error);
    CHECK_EQ(keyed.back()[1], "Two");
    CHECK_FALSE(OpenYAMM::Game::appendTableRows(keyed, {{"1", "Again"}}, 0, 0, error));
}

TEST_CASE("ruleset tables can gain columns for the rows they name")
{
    Rows rows = {{"Skill", "Archer", "Knight"}, {"Staff", "B", "E"}, {"Sword", "E"}, {"Bow", "M", "B"}};
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::appendTableColumns(
        rows, {{"", "Seraphim", "Shaman"}, {"Sword", "M", "-"}, {"Staff", "E"}}, 0, 0, error), error);
    CHECK_EQ(rows[0], std::vector<std::string>{"Skill", "Archer", "Knight", "Seraphim", "Shaman"});
    CHECK_EQ(rows[1], std::vector<std::string>{"Staff", "B", "E", "E", ""});
    // A short row is padded to the header before the new cells.
    CHECK_EQ(rows[2], std::vector<std::string>{"Sword", "E", "", "M", "-"});
    CHECK_EQ(rows[3], std::vector<std::string>{"Bow", "M", "B", "", ""});

    CHECK_FALSE(OpenYAMM::Game::appendTableColumns(rows, {{"", "Knight"}}, 0, 0, error));
    CHECK_FALSE(OpenYAMM::Game::appendTableColumns(rows, {{"", "Monk"}, {"Spear", "E"}}, 0, 0, error));
    CHECK_FALSE(OpenYAMM::Game::appendTableColumns(rows, {{"", "Monk"}, {"Bow", "E"}, {"Bow", "M"}}, 0, 0, error));

    // A cell past the header would be pushed under a new column, so it fails; empty trailing cells are dropped.
    Rows wide = {{"Skill", "Archer"}, {"Staff", "B", "stray"}};
    CHECK_FALSE(OpenYAMM::Game::appendTableColumns(wide, {{"", "Monk"}, {"Staff", "E"}}, 0, 0, error));
    Rows trailing = {{"Skill", "Archer"}, {"Staff", "B", ""}};
    REQUIRE_MESSAGE(OpenYAMM::Game::appendTableColumns(trailing, {{"", "Monk"}, {"Staff", "E"}}, 0, 0, error), error);
    CHECK_EQ(trailing[1], std::vector<std::string>{"Staff", "B", "E"});
}

TEST_CASE("ruleset table overrides reject what they cannot place exactly")
{
    const auto fails = [](Rows rows, const Rows &patch)
    {
        std::string error;
        const bool applied = OpenYAMM::Game::applyTableCellOverrides(rows, patch, 0, 0, error);
        CHECK_FALSE(error.empty());
        return !applied;
    };

    // Missing header, unknown key, unknown column, the key column itself, a cell patched twice.
    CHECK(fails(classSkillRows(), {{"Sword", "Archer", "M"}}));
    CHECK(fails(classSkillRows(), {{"key", "column", "value"}, {"Spear", "Archer", "M"}}));
    CHECK(fails(classSkillRows(), {{"key", "column", "value"}, {"Sword", "Paladin", "M"}}));
    CHECK(fails(classSkillRows(), {{"key", "column", "value"}, {"Sword", "#0", "Axe"}}));
    CHECK(fails(classSkillRows(), {{"key", "column", "value"}, {"Sword", "Archer", "M"}, {"Sword", "#1", "G"}}));

    // A key on two rows, a column name twice in the header.
    Rows repeatedKey = classSkillRows();
    repeatedKey.push_back({"Sword", "B", "B", "B"});
    CHECK(fails(repeatedKey, {{"key", "column", "value"}, {"Sword", "Archer", "M"}}));
    Rows repeatedColumn = classSkillRows();
    repeatedColumn[0][3] = "Archer";
    CHECK(fails(repeatedColumn, {{"key", "column", "value"}, {"Sword", "Archer", "M"}}));
    // The repeated column stays reachable by index.
    std::string error;
    CHECK(OpenYAMM::Game::applyTableCellOverrides(
        repeatedColumn, {{"key", "column", "value"}, {"Sword", "#3", "G"}}, 0, 0, error));
}

TEST_CASE("ruleset definitions parse choices, credits and tables")
{
    const RulesetDefinition maw = parseMaw();
    CHECK_EQ(maw.id, "maw");
    CHECK_EQ(maw.name, "MAW");
    CHECK_EQ(maw.contentSchemaVersion, 2u);
    CHECK_EQ(maw.credits.size(), 2u);
    CHECK_EQ(maw.guideUrl, "https://example.org/maw-guide/");
    CHECK(OpenYAMM::Game::standardRulesetDefinition().guideUrl.empty());
    CHECK_EQ(maw.choices.difficulties.size(), 6u);
    CHECK(maw.choices.defaultDifficulty == RulesetDifficulty::Maw);
    CHECK_EQ(maw.choices.progressions.size(), 2u);
    CHECK_EQ(maw.choices.challengeModes.size(), 2u);
    CHECK_FALSE(maw.choices.randomizer);
    CHECK(maw.choices.preferences);
    REQUIRE_EQ(maw.tables.size(), 4u);
    REQUIRE_EQ(maw.skillNames.size(), 1u);
    CHECK_EQ(maw.skillNames.at("Learning"), "Ascension");

    const std::vector<const OpenYAMM::Game::RulesetTableContribution *> items =
        maw.findTables("engine/data_tables/items.txt");
    REQUIRE_EQ(items.size(), 1u);
    CHECK(items.front()->mode == OpenYAMM::Game::TableContributionMode::Override);
    CHECK_EQ(items.front()->headerRow, 1u);
    const std::vector<const OpenYAMM::Game::RulesetTableContribution *> potions =
        maw.findTables("engine/data_tables/english/potion.txt");
    REQUIRE_EQ(potions.size(), 1u);
    CHECK(potions.front()->mode == OpenYAMM::Game::TableContributionMode::Replace);
    // A table's contributions apply in the order listed.
    const std::vector<const OpenYAMM::Game::RulesetTableContribution *> classSkills =
        maw.findTables("engine/data_tables/class_skills.txt");
    REQUIRE_EQ(classSkills.size(), 2u);
    CHECK_EQ(classSkills.front()->path, "patches/class_skills.txt");
    CHECK_EQ(classSkills.back()->path, "content/class_skills_patch.txt");
    CHECK(maw.findTables("engine/data_tables/spells.txt").empty());
    CHECK(maw.findTables("worlds/mm8/data_tables/items.txt").empty());
}

TEST_CASE("ruleset definitions reject invalid packages")
{
    const auto rejects = [](const std::string &yaml, const std::string &expectedId)
    {
        std::string error;
        const bool parsed = OpenYAMM::Game::parseRulesetDefinition(yaml, expectedId, error).has_value();
        CHECK_FALSE(error.empty());
        return !parsed;
    };

    CHECK(rejects("id: maw\nname: MAW\n", "other"));
    CHECK(rejects("id: mmerge\nname: Standard\n", "mmerge"));
    CHECK(rejects("id: Maw\nname: MAW\n", "Maw"));
    CHECK(rejects("id: maw\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\noptions:\n  difficulties: [easy]\n  defaultDifficulty: hell\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\noptions:\n  difficulties: [easy, easy]\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\noptions:\n  challengeModes: [doom, none]\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\ntables:\n  - {table: items.txt, mode: append, path: a.txt}\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\nskillNames:\n  Juggling: Ascension\n", "maw"));
    CHECK(rejects("id: maw\nname: MAW\ntables:\n  - {table: ../items.txt, mode: replace, path: a.txt}\n", "maw"));
    CHECK(rejects(
        "id: maw\nname: MAW\ntables:\n  - {table: a.txt, mode: override, path: b.txt}\n"
        "  - {table: a.txt, mode: override, path: b.txt}\n",
        "maw"));
}

TEST_CASE("a ruleset's table contributions name an engine table or a world's table")
{
    std::string error;
    const std::optional<RulesetDefinition> ruleset = OpenYAMM::Game::parseRulesetDefinition(
        "id: maw\nname: MAW\ntables:\n"
        "  - {table: monster_data.txt, mode: override, path: patches/monster_data.txt}\n"
        "  - {world: mm9, table: data_tables/monster_data.txt, mode: override, path: worlds/mm9/monster_data.txt}\n"
        "  - {world: mm9, table: data_tables/vendor_stock.txt, mode: replace, path: worlds/mm9/vendor_stock.txt}\n",
        "maw", error);
    REQUIRE_MESSAGE(ruleset.has_value(), error);

    const std::vector<const OpenYAMM::Game::RulesetTableContribution *> engine =
        ruleset->findTables("engine/data_tables/monster_data.txt");
    REQUIRE_EQ(engine.size(), 1u);
    CHECK_EQ(engine.front()->path, "patches/monster_data.txt");

    const std::vector<const OpenYAMM::Game::RulesetTableContribution *> world =
        ruleset->findTables("worlds/mm9/data_tables/monster_data.txt");
    REQUIRE_EQ(world.size(), 1u);
    CHECK_EQ(world.front()->world, "mm9");
    CHECK_EQ(world.front()->path, "worlds/mm9/monster_data.txt");
    CHECK_EQ(ruleset->findTables("worlds/mm9/data_tables/vendor_stock.txt").size(), 1u);

    // Another world's table of the same name, and the engine path of a world's table, are left alone.
    CHECK(ruleset->findTables("worlds/mm8/data_tables/monster_data.txt").empty());
    CHECK(ruleset->findTables("engine/data_tables/data_tables/monster_data.txt").empty());

    CHECK_FALSE(OpenYAMM::Game::parseRulesetDefinition(
        "id: maw\nname: MAW\ntables:\n  - {world: ../mm9, table: data_tables/a.txt, mode: override, path: a.txt}\n",
        "maw", error).has_value());
    // The same patch may name the engine table and a world's table of the same name.
    CHECK(OpenYAMM::Game::parseRulesetDefinition(
        "id: maw\nname: MAW\ntables:\n  - {table: a.txt, mode: override, path: b.txt}\n"
        "  - {world: mm9, table: a.txt, mode: override, path: b.txt}\n",
        "maw", error).has_value());
}

TEST_CASE("a ruleset plays in the worlds it lists, or in every world")
{
    std::string error;
    const std::optional<RulesetDefinition> limited = OpenYAMM::Game::parseRulesetDefinition(
        "id: maw\nname: MAW\nworlds: [mm6, mm7, mm8]\n", "maw", error);
    REQUIRE_MESSAGE(limited.has_value(), error);
    CHECK(limited->supportsWorld("mm8"));
    CHECK_FALSE(limited->supportsWorld("mm9"));
    // A world that plays as one of the listed games (world.yml sourceGame) plays under the ruleset too.
    CHECK(limited->supportsWorld("island", "mm7"));
    CHECK_FALSE(limited->supportsWorld("island"));
    CHECK_FALSE(limited->supportsWorld("island", "mm9"));
    CHECK(OpenYAMM::Game::standardRulesetDefinition().supportsWorld("mm9"));
    // MAW's four continents, Jadame, Antagarich, Enroth and Chedian (docs/maw/MM9_SUPPORT.md), and the World of
    // Xeen (docs/maw/XEEN_SUPPORT.md).
    for (const char *pWorld : {"mm6", "mm7", "mm8", "mm9", "xeen"})
    {
        CHECK(parseMaw().supportsWorld(pWorld));
    }
    CHECK_FALSE(OpenYAMM::Game::parseRulesetDefinition("id: maw\nname: MAW\nworlds: mm8\n", "maw", error).has_value());
}

TEST_CASE("rulesets offer only their listed options")
{
    const RulesetDefinition maw = parseMaw();
    const RulesetOptions defaults = maw.defaultOptions();
    CHECK(defaults.difficulty == RulesetDifficulty::Maw);
    CHECK(defaults.progression == RulesetProgression::Free);
    CHECK(maw.offers(defaults));

    RulesetOptions options = defaults;
    options.difficulty = RulesetDifficulty::Nightmare;
    options.progression = RulesetProgression::Horizontal;
    options.challengeMode = RulesetChallengeMode::Doom;
    options.preferences.lootFilter = OpenYAMM::Game::rulesetLootFilterWithPreset(RulesetLootFilterPreset::Strict);
    CHECK(maw.offers(options));
    options.challengeMode = RulesetChallengeMode::Austerity;
    CHECK_FALSE(maw.offers(options));
    options.challengeMode = RulesetChallengeMode::None;
    options.randomizer = true;
    CHECK_FALSE(maw.offers(options));

    // Standard offers nothing but its defaults.
    const RulesetDefinition standard = OpenYAMM::Game::standardRulesetDefinition();
    CHECK(standard.isStandard());
    CHECK(standard.offers(standard.defaultOptions()));
    RulesetOptions hell = standard.defaultOptions();
    hell.difficulty = RulesetDifficulty::Hell;
    CHECK_FALSE(standard.offers(hell));
}

TEST_CASE("ruleset difficulty locks and the load-screen badge")
{
    RulesetSelection selection;
    CHECK(selection.isStandard());
    CHECK(OpenYAMM::Game::describeRulesetSelection(selection, "Standard").empty());

    selection.id = "maw";
    selection.options.difficulty = RulesetDifficulty::Hell;
    selection.options.progression = RulesetProgression::Horizontal;
    CHECK_FALSE(selection.options.difficultyLocked());
    CHECK_EQ(OpenYAMM::Game::describeRulesetSelection(selection, "MAW"), "MAW · Hell difficulty · Horizontal progression");

    selection.options.difficulty = RulesetDifficulty::Nightmare;
    CHECK(selection.options.difficultyLocked());
    selection.options.difficulty = RulesetDifficulty::Easy;
    selection.options.challengeMode = RulesetChallengeMode::RoadToInsanity;
    CHECK(selection.options.difficultyLocked());
    CHECK_EQ(
        OpenYAMM::Game::describeRulesetSelection(selection, ""),
        "maw · Easy difficulty · Horizontal progression · Road to Insanity");
}

TEST_CASE("Rise of Baa is an independent adventure scenario under both rulesets")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    RulesetSelection &selection = save.ruleset;
    CHECK(selection.options.scenario == AdventureScenario::Original);
    REQUIRE(applyRulesetOptionIds("rise_of_baa:solo:df_brutal", selection.options));
    CHECK(selection.options.scenario == AdventureScenario::RiseOfBaa);
    CHECK(describeRulesetSelection(selection, "") == "Solo run · Rise of Baa · Doomfall Brutal / Normal / Off");
    for (const char *id : {StandardRulesetId, MawRulesetId})
    {
        selection.id = id;
        std::string error;
        const auto restored = roundTrip(save, error);
        REQUIRE_MESSAGE(restored.has_value(), error);
        CHECK(restored->ruleset == selection);
    }

    selection.options.scenario = AdventureScenario(3);
    CHECK_FALSE(rulesetOptionsValid(selection.options));
    REQUIRE(applyRulesetOptionIds("original", selection.options));
    CHECK(selection.options.scenario == AdventureScenario::Original);
}

TEST_CASE("Standard friendly fire defaults on and older saves keep each ruleset's behaviour")
{
    using namespace OpenYAMM::Game;
    CHECK(RulesetSelection{}.options.preferences.friendlyFire);
    CHECK(standardRulesetDefinition().defaultOptions().preferences.friendlyFire);
    GameSaveData save = minimalSave();
    std::string error;
    for (const char *id : {StandardRulesetId, MawRulesetId})
    {
        CAPTURE(id);
        save.ruleset.id = id;
        save.ruleset.options.preferences.friendlyFire = false;
        const auto current = roundTrip(save, error);
        REQUIRE_MESSAGE(current.has_value(), error);
        CHECK_FALSE(current->ruleset.options.preferences.friendlyFire);

        // Version 229 has the same layout but for the buffs' display spells (231). Its friendly fire flag only
        // applied to MAW.
        std::vector<uint8_t> bytes = SaveIndoorResetCarryCuts::serialize(save);
        const std::vector<size_t> buffCuts = SaveIndoorResetCarryCuts::buffDisplaySpellOffsets(save);
        for (auto it = buffCuts.rbegin(); it != buffCuts.rend(); ++it)
        {
            bytes.erase(bytes.begin() + std::ptrdiff_t(*it));
        }
        SaveIndoorResetCarryCuts::eraseSummaryContentMods(bytes);
        const uint32_t version = 229;
        std::memcpy(bytes.data() + 8, &version, sizeof(version));
        const auto legacy = SaveSections::decodeGame(bytes, error);
        REQUIRE_MESSAGE(legacy.has_value(), error);
        CHECK(legacy->ruleset.options.preferences.friendlyFire == save.ruleset.isStandard());
    }
}

TEST_CASE("A version 227 save keeps Doomfall and starts in the Original scenario")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    save.ruleset.options.doomfall = {4, 3, 2, false};
    save.saveName = "Before Rise of Baa";
    save.indoorSceneStates["6d01.blv"] = {};
    save.outdoorWorldStates["oute3.odm"] = {};
    std::vector<uint8_t> bytes = SaveIndoorResetCarryCuts::serialize(save);
    const std::vector<size_t> cuts = SaveIndoorResetCarryCuts::mapDoomfallOffsets(save);
    for (auto it = cuts.rbegin(); it != cuts.rend(); ++it)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(*it));
    }
    SaveIndoorResetCarryCuts::eraseRulesetTail(save, bytes, 1);
    const uint32_t version = 227;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    std::string error;
    const auto restored = SaveSections::decodeGame(bytes, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->ruleset == save.ruleset);
    CHECK(restored->indoorSceneStates.at("6d01.blv").doomfall == save.ruleset.options.doomfall);
    CHECK(restored->outdoorWorldStates.at("oute3.odm").doomfall == save.ruleset.options.doomfall);
    CHECK(restored->saveName == save.saveName);
}

TEST_CASE("Doomfall choices are independent of MAW and survive the save under either ruleset")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    RulesetSelection &selection = save.ruleset;
    CHECK_FALSE(selection.options.doomfall.active());
    REQUIRE(applyRulesetOptionIds("df_brutal:density_plenty:bosses_swarm:full_rewards", selection.options));
    CHECK(selection.options.difficulty == RulesetDifficulty::Maw);
    CHECK(describeRulesetSelection(selection, "") == "Doomfall Brutal / Plenty / Swarm");
    save.outdoorWorld.doomfall = {3, 0, 1, true};
    save.indoorSceneStates["6d01.blv"].doomfall = {5, 1, 0, false};
    for (const char *id : {StandardRulesetId, MawRulesetId})
    {
        selection.id = id;
        std::string error;
        const auto restored = roundTrip(save, error);
        REQUIRE_MESSAGE(restored.has_value(), error);
        CHECK(restored->ruleset == selection);
        CHECK(restored->outdoorWorld.doomfall == save.outdoorWorld.doomfall);
        CHECK(restored->indoorSceneStates.at("6d01.blv").doomfall == save.indoorSceneStates.at("6d01.blv").doomfall);
    }

    for (const DoomfallOptions invalid : {DoomfallOptions{7}, DoomfallOptions{2, 5}, DoomfallOptions{2, 0, 5}})
    {
        selection.options.doomfall = invalid;
        CHECK_FALSE(rulesetOptionsValid(selection.options));
    }
}

TEST_CASE("Doomfall scales both attacks once and combines kill XP bonuses with density")
{
    using namespace OpenYAMM::Game;
    Party party;
    party.seed(Party::createDefaultSeed());
    MonsterTable::MonsterStatsEntry stats;
    stats.hitPoints = 60;
    stats.speed = 100;
    stats.attack1Damage.diceRolls = 2;
    stats.attack1Damage.diceSides = 5;
    stats.attack2Damage.bonus = 10;
    stats.spell1SkillLevel = 10;
    party.setDoomfall({4, 3});
    const GameplayMonsterBolsterResult monster =
        party.rules().monsters.resolveMonster({.pParty = &party}, stats, nullptr);
    CHECK(monster.maxHp == 120);
    CHECK(monster.moveSpeed == 110);
    CHECK(monster.attack1DamageDiceRolls == 2);
    CHECK(monster.attack1DamageDiceSides == 8);
    CHECK(monster.attack2DamageBonus == 15);
    CHECK(monster.spell1SkillLevel == 12);
    CHECK(monster.spell2SkillLevel == 0);
    CHECK(monster.rewardMultiplier == 1);
    MonsterKillReward kill{.baseExperience = 100, .baseHitPoints = 60};
    CHECK(party.grantMonsterKillExperience(kill) == 48);
    kill.facts.bossAffix = 1;
    CHECK(party.grantMonsterKillExperience(kill) == 96);

    CorpseLoot loot;
    loot.loot.goldDiceRolls = 100;
    loot.loot.goldDiceSides = 1;
    const auto gold = [&]() { return rollMonsterCarriedLoot("", loot, nullptr, &party, "").items.at(0).goldAmount; };
    CHECK(gold() == 40);
    party.setDoomfall({4, 3, 0, false});
    CHECK(gold() == 100);
    CHECK(party.grantMonsterKillExperience(kill) == 240);
    kill.facts = {};
    constexpr std::array<uint32_t, 7> expectedXp = {100, 100, 100, 110, 120, 135, 150};
    for (uint8_t difficulty = 0; difficulty < expectedXp.size(); ++difficulty)
    {
        party.setDoomfall({difficulty});
        CHECK(party.grantMonsterKillExperience(kill) == expectedXp[difficulty]);
        CHECK(gold() == 100);
    }
}

TEST_CASE("ruleset option ids parse back to their values")
{
    for (const RulesetDifficulty difficulty :
         {RulesetDifficulty::Easy, RulesetDifficulty::Normal, RulesetDifficulty::Maw, RulesetDifficulty::Hard,
          RulesetDifficulty::Hell, RulesetDifficulty::Nightmare})
    {
        CHECK(OpenYAMM::Game::parseRulesetDifficulty(OpenYAMM::Game::rulesetDifficultyId(difficulty)) == difficulty);
    }

    CHECK(OpenYAMM::Game::parseRulesetChallengeMode("beyond_madness") == RulesetChallengeMode::BeyondMadness);
    CHECK(OpenYAMM::Game::parseRulesetLootFilterPreset("very_strict") == RulesetLootFilterPreset::VeryStrict);
    CHECK_FALSE(OpenYAMM::Game::parseRulesetProgression("vertical").has_value());
}

TEST_CASE("mounted ruleset packages are listed after Standard")
{
    const std::filesystem::path temporaryRoot = makeTemporaryRoot("rulesets");
    const std::filesystem::path assetRoot = temporaryRoot / "assets_dev";
    writeTextFile(assetRoot / "engine" / "rulesets" / "maw" / "ruleset.yml", MawRulesetYaml);
    writeTextFile(assetRoot / "engine" / "rulesets" / "notes" / "readme.txt", "not a ruleset package\n");

    {
        OpenYAMM::Engine::AssetFileSystem assetFileSystem;
        REQUIRE(assetFileSystem.initialize(temporaryRoot, assetRoot, OpenYAMM::Engine::AssetScaleTier::X1, "mm8"));

        std::vector<RulesetDefinition> rulesets;
        std::string error;
        REQUIRE_MESSAGE(OpenYAMM::Game::loadAvailableRulesets(assetFileSystem, rulesets, error), error);
        REQUIRE_EQ(rulesets.size(), 2u);
        CHECK(rulesets[0].isStandard());
        CHECK_EQ(rulesets[1].id, "maw");

        CHECK(OpenYAMM::Game::loadRulesetDefinition(assetFileSystem, "mmerge", error).has_value());
        CHECK_FALSE(OpenYAMM::Game::loadRulesetDefinition(assetFileSystem, "hardcore", error).has_value());
        CHECK_FALSE(error.empty());
    }

    std::filesystem::remove_all(temporaryRoot);
}

TEST_CASE("saves keep the ruleset and its options")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.id = "maw";
    save.ruleset.options.difficulty = RulesetDifficulty::Hell;
    save.ruleset.options.progression = RulesetProgression::Horizontal;
    save.ruleset.options.challengeMode = RulesetChallengeMode::Doom;
    save.ruleset.options.randomizer = true;
    save.ruleset.options.preferences.homingProjectiles = false;
    save.ruleset.options.preferences.friendlyFire = true;
    save.ruleset.options.preferences.trainerHints = true;
    save.ruleset.options.preferences.bowDisabled = true;
    save.ruleset.options.preferences.lootFilter =
        OpenYAMM::Game::rulesetLootFilterWithPreset(RulesetLootFilterPreset::VeryStrict, true);
    save.ruleset.options.preferences.lootFilter.goldKinds |= 1u << unsigned(OpenYAMM::Game::RulesetLootKind::Gems);

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->ruleset == save.ruleset);

    // A Custom filter keeps its rules and what becomes of everything else.
    OpenYAMM::Game::RulesetLootFilter &custom = save.ruleset.options.preferences.lootFilter;
    custom = OpenYAMM::Game::lootFilterAsCustom(custom);
    custom.rules.push_back({1u << unsigned(OpenYAMM::Game::LootItemType::Belt), 5, 30,
        OpenYAMM::Game::LootFilterAction::Gold});
    custom.otherwise = OpenYAMM::Game::LootFilterAction::Ground;
    const std::optional<OpenYAMM::Game::GameSaveData> customRestored = roundTrip(save, error);
    REQUIRE_MESSAGE(customRestored.has_value(), error);
    CHECK(customRestored->ruleset == save.ruleset);
    CHECK_EQ(customRestored->ruleset.options.preferences.lootFilter.rules.size(), custom.rules.size());

    // A rule outside its ranges is a damaged save.
    custom.rules.back().rarityAtMost = 9;
    CHECK_FALSE(roundTrip(save, error).has_value());
    CHECK_EQ(restored->saveName, "ruleset check");

    const std::optional<OpenYAMM::Game::GameSaveData> standard = roundTrip(minimalSave(), error);
    REQUIRE_MESSAGE(standard.has_value(), error);
    CHECK(standard->ruleset.isStandard());
    CHECK(standard->ruleset == RulesetSelection{});
}

TEST_CASE("saves with out-of-range ruleset options are refused")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.id = "maw";
    save.ruleset.options.difficulty = RulesetDifficulty(9);

    std::string error;
    CHECK_FALSE(roundTrip(save, error).has_value());
    CHECK_FALSE(error.empty());
}

namespace
{
void eraseBytes(std::vector<uint8_t> &bytes, size_t offset, size_t count)
{
    bytes.erase(
        bytes.begin() + static_cast<std::ptrdiff_t>(offset),
        bytes.begin() + static_cast<std::ptrdiff_t>(offset + count));
}

template <typename T>
size_t findValue(const std::vector<uint8_t> &bytes, const T &value)
{
    uint8_t pattern[sizeof(T)] = {};
    std::memcpy(pattern, &value, sizeof(T));
    const auto found = std::search(bytes.begin(), bytes.end(), std::begin(pattern), std::end(pattern));
    REQUIRE(found != bytes.end());
    CHECK(std::search(found + 1, bytes.end(), std::begin(pattern), std::end(pattern)) == bytes.end());
    return static_cast<size_t>(found - bytes.begin());
}

// Saves from version 175 end the summary block with the playthrough id and the time played up to the save (an empty
// string and 0 in these saves); older ones keep the id before the statistics timeline, at the save's end. Moves the
// id back and cuts the time, the first step for a save then stamped with an older version.
// Saves before version 236 do not record content mods: cuts the numbers' count (none) that ends the save since
// version 237 (SaveIndoorResetCarryCuts::erase already cut the mods' count that ends the summary).
void eraseEmptyContentModRecord(std::vector<uint8_t> &bytes)
{
    REQUIRE(bytes.size() >= sizeof(uint32_t));
    const size_t offset = bytes.size() - sizeof(uint32_t);
    REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset), bytes.end(),
        [](uint8_t value) { return value == 0; }));
    eraseBytes(bytes, offset, sizeof(uint32_t));
}

void moveSummaryPlaythroughToLegacyPlace(std::vector<uint8_t> &bytes)
{
    constexpr size_t HeaderSize = 8 + sizeof(uint32_t);
    constexpr size_t PlaythroughSize = sizeof(uint64_t) + sizeof(double);
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + HeaderSize, sizeof(summarySize));
    REQUIRE(summarySize >= PlaythroughSize);
    const size_t offset = HeaderSize + sizeof(summarySize) + summarySize - PlaythroughSize;
    REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset),
        bytes.begin() + static_cast<std::ptrdiff_t>(offset + PlaythroughSize),
        [](uint8_t value) { return value == 0; }));
    eraseBytes(bytes, offset, PlaythroughSize);
    summarySize -= uint32_t(PlaythroughSize);
    std::memcpy(bytes.data() + HeaderSize, &summarySize, sizeof(summarySize));
    // The empty id before the empty timeline that ends the save.
    bytes.insert(bytes.end() - static_cast<std::ptrdiff_t>(sizeof(uint64_t)), sizeof(uint64_t), uint8_t(0));
}

void eraseEmptyCounts(std::vector<uint8_t> &bytes, size_t offset, size_t count);

// Where the party's pouches start after the initial cuts: after its last outdoor map (empty in these saves).
// Found by writing the save again with that map named.
size_t partyPouchesOffset(const OpenYAMM::Game::GameSaveData &save)
{
    REQUIRE(save.party.lastOutdoorMapFileName.empty());
    OpenYAMM::Game::GameSaveData probe = save;
    const std::string marker = "pouchprobemarker";
    probe.party.lastOutdoorMapFileName = marker;
    const std::filesystem::path path = makeTemporaryRoot("pouch_probe").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, probe, error), error);
    std::vector<uint8_t> probeBytes = readBytes(path);
    std::filesystem::remove(path);
    SaveIndoorResetCarryCuts::erase(probe, probeBytes);
    const auto markerIt = std::search(probeBytes.begin(), probeBytes.end(), marker.begin(), marker.end());
    REQUIRE(markerIt != probeBytes.end());
    // The map's name starts where, with no name, the pouches' counts do.
    return static_cast<size_t>(markerIt - probeBytes.begin());
}

// Saves before version 198 do not record the number of players a map's monsters are sized for: cuts the count (1)
// that ends each world's state, after minimalSave's outdoor layout identity and after its indoor Armageddon (its time
// left, skill level, mastery, caster, shake steps and sequence, and shake yaw and pitch). Found by the markers, so
// before either of them is cut.
void eraseMonsterHealthPlayers(std::vector<uint8_t> &bytes)
{
    const size_t outdoorOffset = findValue(bytes, OutdoorLayoutMarker) + sizeof(uint64_t);
    REQUIRE(outdoorOffset < bytes.size());
    REQUIRE_EQ(bytes[outdoorOffset], 1);
    eraseBytes(bytes, outdoorOffset, sizeof(uint8_t));
    const size_t indoorOffset = findValue(bytes, IndoorArmageddonMarker) + 3 * sizeof(float) + 4 * sizeof(uint32_t)
        + sizeof(std::underlying_type_t<OpenYAMM::Game::SkillMastery>);
    REQUIRE(indoorOffset < bytes.size());
    REQUIRE_EQ(bytes[indoorOffset], 1);
    eraseBytes(bytes, indoorOffset, sizeof(uint8_t));
}

// Saves before version 192 end the party without its pouches: cuts the empty counts of the crafting, alchemy and quest
// pouches, the waiting given items' (version 199) that follows them and the loot pouch's (202) after that. Called on the save as written, before anything else is cut.
void erasePartyPouches(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save, size_t cutBefore = 0)
{
    eraseEmptyCounts(bytes, partyPouchesOffset(save) - cutBefore, OpenYAMM::Game::ItemPouchCount + 1);
}

// Saves before version 205 keep no implant kill count on their items (InventoryItem::implantKills): cuts its four bytes
// from every item the save holds, found by a probe save whose items carry markers. The first cut after version 214's
// (SaveIndoorResetCarryCuts, in the map states after the party), on the save as written.
void eraseItemImplantKills(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save)
{
    OpenYAMM::Game::GameSaveData probe = save;
    uint32_t marker = 0x7e570001u;
    std::vector<uint32_t> markers;
    const auto mark = [&marker, &markers](OpenYAMM::Game::InventoryItem &item)
    {
        item.implantKills = marker;
        markers.push_back(marker++);
    };
    const auto markCharacter = [&mark](OpenYAMM::Game::Character &character)
    {
        for (OpenYAMM::Game::InventoryItem &item : character.implants)
        {
            mark(item);
        }

        for (OpenYAMM::Game::InventoryItem &item : character.inventory)
        {
            mark(item);
        }
    };
    mark(probe.heldInventoryItem);

    for (std::vector<OpenYAMM::Game::InventoryItem> &pouch : probe.party.pouches)
    {
        for (OpenYAMM::Game::InventoryItem &item : pouch)
        {
            mark(item);
        }
    }

    for (OpenYAMM::Game::InventoryItem &item : probe.party.waitingGivenItems)
    {
        mark(item);
    }

    for (OpenYAMM::Game::InventoryItem &item : probe.party.campaign.questPouch)
    {
        mark(item);
    }

    for (OpenYAMM::Game::Character &member : probe.party.members)
    {
        markCharacter(member);
    }

    for (OpenYAMM::Game::Mm9PartyHireling &hireling : probe.party.mm9Hirelings)
    {
        markCharacter(hireling.character);
    }

    const std::filesystem::path path = makeTemporaryRoot("implant_kill_probe").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, probe, error), error);
    std::vector<uint8_t> probeBytes = readBytes(path);
    std::filesystem::remove(path);
    SaveIndoorResetCarryCuts::erase(probe, probeBytes);
    REQUIRE_EQ(probeBytes.size(), bytes.size());
    std::vector<size_t> offsets;

    for (const uint32_t value : markers)
    {
        offsets.push_back(findValue(probeBytes, value));
    }

    std::sort(offsets.rbegin(), offsets.rend());

    for (const size_t offset : offsets)
    {
        REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset),
            bytes.begin() + static_cast<std::ptrdiff_t>(offset + sizeof(uint32_t)),
            [](uint8_t byte) { return byte == 0; }));
        eraseBytes(bytes, offset, sizeof(uint32_t));
    }
}

// An empty implant socket as saves before version 205 hold it in a character: an item without its kill count.
size_t oldEmptyImplantItemSize()
{
    return OpenYAMM::Game::SaveSections::encode(OpenYAMM::Game::InventoryItem{}).size() - sizeof(uint32_t);
}

// Saves before version 204 have one party buff fewer: cuts minimalSave's last (Lava Walk, empty), after Fleet Foot's
// time left, spell id, skill level, mastery, power and caster.
void eraseLavaWalkBuff(std::vector<uint8_t> &bytes)
{
    constexpr size_t BuffSize = sizeof(float) + 2 * sizeof(uint32_t)
        + sizeof(std::underlying_type_t<OpenYAMM::Game::SkillMastery>) + sizeof(int) + sizeof(uint32_t);
    const size_t offset = findValue(bytes, FleetFootBuffMarker) + BuffSize;
    REQUIRE(offset + BuffSize <= bytes.size());
    REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset),
        bytes.begin() + static_cast<std::ptrdiff_t>(offset + BuffSize), [](uint8_t byte) { return byte == 0; }));
    eraseBytes(bytes, offset, BuffSize);
}

void eraseArcaneTimeStop(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save);

// Saves before version 181 have no solo run: cuts the ruleset's last byte (the solo flag, before the name, the preview
// and the playthrough id and time that end the summary block) and every character's empty action bar (twenty slots of
// a kind byte, an id and a quick item slot, between the six empty quick item slots and the spellbook page, -1 in these
// saves), and every character's empty talent ranks (version 182) that end it. The first step for a save then stamped
// with an older version, while the playthrough is still in the summary.
void eraseSoloRun(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save)
{
    eraseItemImplantKills(bytes, save);
    // The characters' items, whose kill counts were cut, come before the pouches.
    size_t characterItems = 0;

    for (const OpenYAMM::Game::Character &member : save.party.members)
    {
        characterItems += member.implants.size() + member.inventory.size();
    }

    for (const OpenYAMM::Game::Mm9PartyHireling &hireling : save.party.mm9Hirelings)
    {
        characterItems += hireling.character.implants.size() + hireling.character.inventory.size();
    }

    erasePartyPouches(bytes, save, characterItems * sizeof(uint32_t));
    eraseArcaneTimeStop(bytes, save);
    eraseMonsterHealthPlayers(bytes);
    constexpr size_t HeaderSize = 8 + sizeof(uint32_t);
    constexpr size_t PlaythroughSize = sizeof(uint64_t) + sizeof(double);
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + HeaderSize, sizeof(summarySize));
    const size_t nameAndPreviewSize =
        sizeof(uint64_t) + save.saveName.size() + sizeof(uint64_t) + save.previewBmp.size();
    // The loot filter's Custom rules (version 186) follow the solo run byte: an empty list and the otherwise action.
    constexpr size_t LootRulesSize = sizeof(uint64_t) + sizeof(uint8_t);
    REQUIRE(save.ruleset.options.preferences.lootFilter.rules.empty());
    const size_t rulesOffset = HeaderSize + sizeof(summarySize) + summarySize - PlaythroughSize - nameAndPreviewSize
        - LootRulesSize;
    eraseBytes(bytes, rulesOffset, LootRulesSize);
    summarySize -= uint32_t(LootRulesSize);
    const size_t soloOffset =
        HeaderSize + sizeof(summarySize) + summarySize - PlaythroughSize - nameAndPreviewSize - sizeof(bool);
    REQUIRE_EQ(bytes[soloOffset], uint8_t(save.ruleset.options.soloRun ? 1 : 0));
    eraseBytes(bytes, soloOffset, sizeof(bool));
    --summarySize;
    std::memcpy(bytes.data() + HeaderSize, &summarySize, sizeof(summarySize));

    constexpr size_t QuickSlotsSize = OpenYAMM::Game::QuickItemSlotCount * (sizeof(uint32_t) + sizeof(uint8_t));
    constexpr size_t SlotSize = sizeof(uint8_t) + sizeof(uint32_t) + sizeof(uint32_t) + sizeof(uint8_t);
    constexpr size_t BarSize = OpenYAMM::Game::ActionBarSlotCount * SlotSize;
    std::vector<uint8_t> pattern(QuickSlotsSize + BarSize, uint8_t(0));
    pattern.insert(pattern.end(), sizeof(int32_t), uint8_t(0xff));
    const size_t characters = save.party.members.size() + save.party.mm9Hirelings.size();
    // The characters come first in the party, so their bars are the first matches (later zero runs can match too).
    size_t found = 0;
    auto it = bytes.begin();
    while (found < characters && (it = std::search(it, bytes.end(), pattern.begin(), pattern.end())) != bytes.end())
    {
        const size_t offset = static_cast<size_t>(it - bytes.begin()) + QuickSlotsSize;
        eraseBytes(bytes, offset, BarSize);
        // After the bar: the spellbook page, then the implants: saves before version 204 have four item ids, not six
        // items.
        constexpr size_t OldImplantsSize = 4 * sizeof(uint32_t);
        const size_t implantsOffset = offset + sizeof(int32_t);
        eraseBytes(bytes, implantsOffset, OpenYAMM::Game::ImplantSocketCount * oldEmptyImplantItemSize());
        bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(implantsOffset), OldImplantsSize, uint8_t(0));
        // Then the condition expiry times, the empty statistics id, the empty battle orders, their fallback byte, the
        // empty upkeep list, then the empty talent ranks' count.
        const size_t talentsOffset = offset + sizeof(int32_t) + OldImplantsSize
            + sizeof(OpenYAMM::Game::Character::conditionExpireGameMinutes) + sizeof(uint64_t) + sizeof(uint64_t)
            + sizeof(uint8_t) + sizeof(uint64_t);
        REQUIRE(talentsOffset + sizeof(uint64_t) <= bytes.size());
        REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(talentsOffset),
            bytes.begin() + static_cast<std::ptrdiff_t>(talentsOffset + sizeof(uint64_t)),
            [](uint8_t byte) { return byte == 0; }));
        eraseBytes(bytes, talentsOffset, sizeof(uint64_t));
        // The talent state (version 187), all zero: the empty cooldowns' count, eight floats, an int and three bools.
        constexpr size_t TalentStateSize = sizeof(uint64_t) + 8 * sizeof(float) + sizeof(int32_t) + 3 * sizeof(bool);
        REQUIRE(talentsOffset + TalentStateSize <= bytes.size());
        REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(talentsOffset),
            bytes.begin() + static_cast<std::ptrdiff_t>(talentsOffset + TalentStateSize),
            [](uint8_t byte) { return byte == 0; }));
        eraseBytes(bytes, talentsOffset, TalentStateSize);
        it = bytes.begin() + static_cast<std::ptrdiff_t>(offset);
        ++found;
    }
    REQUIRE_EQ(found, characters);
    // Last, so that the offsets worked out from the save above still hold.
    eraseLavaWalkBuff(bytes);
}

// Saves from version 181 to 203: every character's four implant ids, not six items, after its action bar and spellbook
// page, and one party buff fewer (eraseLavaWalkBuff). Called last, after the cuts whose offsets come from the save
// (and after eraseItemImplantKills, the first).
void eraseImplantSocketsAndLavaWalk(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save)
{
    constexpr size_t QuickSlotsSize = OpenYAMM::Game::QuickItemSlotCount * (sizeof(uint32_t) + sizeof(uint8_t));
    constexpr size_t SlotSize = sizeof(uint8_t) + sizeof(uint32_t) + sizeof(uint32_t) + sizeof(uint8_t);
    constexpr size_t BarSize = OpenYAMM::Game::ActionBarSlotCount * SlotSize;
    constexpr size_t OldImplantsSize = 4 * sizeof(uint32_t);
    std::vector<uint8_t> pattern(QuickSlotsSize + BarSize, uint8_t(0));
    pattern.insert(pattern.end(), sizeof(int32_t), uint8_t(0xff));
    const size_t characters = save.party.members.size() + save.party.mm9Hirelings.size();
    size_t found = 0;
    auto it = bytes.begin();
    while (found < characters && (it = std::search(it, bytes.end(), pattern.begin(), pattern.end())) != bytes.end())
    {
        const size_t offset = static_cast<size_t>(it - bytes.begin()) + pattern.size();
        eraseBytes(bytes, offset, OpenYAMM::Game::ImplantSocketCount * oldEmptyImplantItemSize());
        bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(offset), OldImplantsSize, uint8_t(0));
        it = bytes.begin() + static_cast<std::ptrdiff_t>(offset + OldImplantsSize);
        ++found;
    }
    REQUIRE_EQ(found, characters);
    eraseLavaWalkBuff(bytes);
}

// Saves before version 211 keep no Time Stop: cuts each world's (its time left and total and caster, zero in these
// saves; 211 and 212 also wrote a turn-based flag) after the monster health players count that ends minimalSave's
// outdoor and indoor states, and every character's daily spell casts and day (zero) that end it, after its empty
// talent state, with version 212's empty spell cooldown list after them. Called after eraseItemImplantKills and the
// cuts placed by the save as written, before those of the layout identities, the indoor Armageddon and the players
// count.
void eraseArcaneTimeStop(std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save)
{
    const auto eraseZeros = [&bytes](size_t offset, size_t count)
    {
        REQUIRE(offset + count <= bytes.size());
        REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset),
            bytes.begin() + static_cast<std::ptrdiff_t>(offset + count), [](uint8_t byte) { return byte == 0; }));
        eraseBytes(bytes, offset, count);
    };
    constexpr size_t TimeStopSize = 2 * sizeof(float) + sizeof(uint32_t);
    eraseZeros(findValue(bytes, OutdoorLayoutMarker) + sizeof(uint64_t) + sizeof(uint8_t), TimeStopSize);
    eraseZeros(findValue(bytes, IndoorArmageddonMarker) + 3 * sizeof(float) + 4 * sizeof(uint32_t)
            + sizeof(std::underlying_type_t<OpenYAMM::Game::SkillMastery>) + sizeof(uint8_t),
        TimeStopSize);

    // Each character's record from its quick item slots, action bar and spellbook page (-1) on: the implants (without
    // their kill counts), the condition expiry times, the empty statistics id, battle orders, fallback byte, upkeep
    // list and talent ranks, and the talent state (an empty list, eight floats, an int and three flags).
    constexpr size_t QuickSlotsSize = OpenYAMM::Game::QuickItemSlotCount * (sizeof(uint32_t) + sizeof(uint8_t));
    constexpr size_t SlotSize = sizeof(uint8_t) + sizeof(uint32_t) + sizeof(uint32_t) + sizeof(uint8_t);
    constexpr size_t BarSize = OpenYAMM::Game::ActionBarSlotCount * SlotSize;
    constexpr size_t TalentStateSize = sizeof(uint64_t) + 8 * sizeof(float) + sizeof(int32_t) + 3 * sizeof(bool);
    constexpr size_t DailySize = 2 * sizeof(uint8_t) + sizeof(int32_t) + sizeof(uint64_t);
    std::vector<uint8_t> pattern(QuickSlotsSize + BarSize, uint8_t(0));
    pattern.insert(pattern.end(), sizeof(int32_t), uint8_t(0xff));
    const size_t characters = save.party.members.size() + save.party.mm9Hirelings.size();
    size_t found = 0;
    auto it = bytes.begin();
    while (found < characters && (it = std::search(it, bytes.end(), pattern.begin(), pattern.end())) != bytes.end())
    {
        const size_t offset = static_cast<size_t>(it - bytes.begin()) + pattern.size()
            + OpenYAMM::Game::ImplantSocketCount * oldEmptyImplantItemSize()
            + sizeof(OpenYAMM::Game::Character::conditionExpireGameMinutes) + 4 * sizeof(uint64_t) + sizeof(uint8_t)
            + TalentStateSize;
        eraseZeros(offset, DailySize);
        it = bytes.begin() + static_cast<std::ptrdiff_t>(offset);
        ++found;
    }
    REQUIRE_EQ(found, characters);
}

// Saves before version 210 keep no Arcane state on an outdoor actor (GameplayActorArcaneState, after its spawn
// heading): markActorArcaneStates gives each actor a silence and a cage marker, eraseActorArcaneStates cuts each record
// (four floats, an int and two flags from the first marker to the flag after the last, then the root and Time Stop
// times of version 211).
template <typename Actor>
void markActorArcaneStates(std::vector<Actor> &actors)
{
    for (size_t index = 0; index < actors.size(); ++index)
    {
        actors[index].arcane.silenceRemainingSeconds = 7123.25f + float(index);
        actors[index].arcane.cageRemainingSeconds = 8123.75f + float(index);
    }
}

template <typename Actor>
void eraseActorArcaneStates(std::vector<uint8_t> &bytes, const std::vector<Actor> &actors)
{
    for (const Actor &actor : actors)
    {
        const size_t begin = findValue(bytes, actor.arcane.silenceRemainingSeconds);
        const size_t end = findValue(bytes, actor.arcane.cageRemainingSeconds) + sizeof(float) + sizeof(bool);
        REQUIRE_EQ(end - begin, 4 * sizeof(float) + sizeof(int) + 2 * sizeof(bool));
        eraseBytes(bytes, begin, end - begin + 2 * sizeof(float));
        // Then a Lobber pod's launcher and a Lobber's launch count (save version 232): none and 0 here.
        size_t podOwner = 0;
        int launchedPods = -1;
        std::memcpy(&podOwner, bytes.data() + begin, sizeof(podOwner));
        std::memcpy(&launchedPods, bytes.data() + begin + sizeof(podOwner), sizeof(launchedPods));
        REQUIRE_EQ(podOwner, static_cast<size_t>(-1));
        REQUIRE_EQ(launchedPods, 0);
        eraseBytes(bytes, begin, sizeof(podOwner) + sizeof(launchedPods));
    }
}

// Saves before version 162 have no map layout identities: cuts minimalSave's two, for a save stamped older.
// Saves from version 163 end with the playthrough id and its statistics timeline: two strings, empty in these saves.
void erasePlaythroughStatistics(std::vector<uint8_t> &bytes)
{
    REQUIRE(bytes.size() >= 2 * sizeof(uint64_t));
    const size_t offset = bytes.size() - 2 * sizeof(uint64_t);
    REQUIRE(std::all_of(bytes.begin() + static_cast<std::ptrdiff_t>(offset), bytes.end(),
        [](uint8_t value) { return value == 0; }));
    eraseBytes(bytes, offset, 2 * sizeof(uint64_t));
}

// Cuts `count` empty counts or strings (a zero length each) at offset.
void eraseEmptyCounts(std::vector<uint8_t> &bytes, size_t offset, size_t count)
{
    for (size_t index = 0; index < count; ++index)
    {
        uint64_t value = 1;
        std::memcpy(&value, bytes.data() + offset + index * sizeof(uint64_t), sizeof(value));
        REQUIRE_EQ(value, 0u);
    }

    eraseBytes(bytes, offset, count * sizeof(uint64_t));
}

void eraseMapLayoutIdentities(std::vector<uint8_t> &bytes)
{
    eraseBytes(bytes, findValue(bytes, OutdoorLayoutMarker), sizeof(uint64_t));
    eraseBytes(bytes, findValue(bytes, IndoorLayoutMarker), sizeof(uint64_t));
}

// Saves before version 168 have one party buff fewer: cuts minimalSave's last (Fleet Foot), its time left, spell id,
// skill level, mastery, power and caster.
void eraseFleetFootBuff(std::vector<uint8_t> &bytes)
{
    eraseBytes(bytes, findValue(bytes, FleetFootBuffMarker),
        sizeof(float) + 2 * sizeof(uint32_t) + sizeof(std::underlying_type_t<OpenYAMM::Game::SkillMastery>)
            + sizeof(int) + sizeof(uint32_t));
}

// Saves before version 170 have no indoor Armageddon: cuts minimalSave's, its time left, skill level, mastery, caster,
// shake steps and sequence, and shake yaw and pitch.
void eraseIndoorArmageddon(std::vector<uint8_t> &bytes)
{
    eraseBytes(bytes, findValue(bytes, IndoorArmageddonMarker),
        3 * sizeof(float) + 4 * sizeof(uint32_t) + sizeof(std::underlying_type_t<OpenYAMM::Game::SkillMastery>));
}

// Saves before version 166 have no indoor swim memory: cuts its two flags, after minimalSave's indoor movement
// accumulator and pending jump.
void eraseIndoorSwimMemory(std::vector<uint8_t> &bytes)
{
    const size_t offset = findValue(bytes, IndoorMoveAccumulatorMarker) + sizeof(float) + sizeof(bool);
    REQUIRE(offset + 2 * sizeof(bool) <= bytes.size());
    REQUIRE_EQ(bytes[offset], 0);
    REQUIRE_EQ(bytes[offset + 1], 0);
    eraseBytes(bytes, offset, 2 * sizeof(bool));
}

// Saves from version 140 lead with the summary block (its size, the map, the time, the ruleset, the name and the
// preview); older ones keep the map after the scene kind, the time before the camera yaw, the ruleset before the
// random root seed and the name and preview at the end. Moves them back, for a save then stamped with an older version.
// Saves before version 143 end the party without its completion records; save carries one record named by marker.
void eraseWorldCompletions(std::vector<uint8_t> &bytes, const std::string &marker)
{
    const auto markerIt = std::search(bytes.begin(), bytes.end(), marker.begin(), marker.end());
    REQUIRE(markerIt != bytes.end());
    // The record count and the id's length before the id; game minutes, score, real time and the timed flag after it,
    // then the untracked flag, and the empty counts of chosen MM9 talk rows (version 146), of bought Ledgers of
    // Teachers (153), of MM9 hirelings (157) and of member formation cells (158) and the empty last outdoor map (155)
    // that follow.
    const size_t offset = static_cast<size_t>(markerIt - bytes.begin()) - 2 * sizeof(uint64_t);
    eraseBytes(bytes, offset,
        2 * sizeof(uint64_t) + marker.size() + sizeof(float) + sizeof(uint64_t) + sizeof(int64_t) + 2 * sizeof(bool)
            + 5 * sizeof(uint64_t));
}

// The party's empty count of member formation cells (version 158) and its empty last outdoor map (155), the last of
// the party, after its one completion record (named by marker), the untracked flag and the empty counts of chosen MM9
// talk rows, Ledgers of Teachers and MM9 hirelings.
void eraseMemberFormationCount(std::vector<uint8_t> &bytes, const std::string &marker)
{
    const auto markerIt = std::search(bytes.begin(), bytes.end(), marker.begin(), marker.end());
    REQUIRE(markerIt != bytes.end());
    const size_t offset = static_cast<size_t>(markerIt - bytes.begin()) + marker.size() + sizeof(float)
        + sizeof(uint64_t) + sizeof(int64_t) + 2 * sizeof(bool) + 3 * sizeof(uint64_t);
    eraseEmptyCounts(bytes, offset, 2);
}

// The party's empty count of MM9 hirelings (version 157), after its one completion record (named by marker), the
// untracked flag and the empty counts of chosen MM9 talk rows and Ledgers of Teachers; with the formation cells'
// count after it (158) and the last outdoor map (155), so the party ends as before version 155.
void eraseMm9HirelingCount(std::vector<uint8_t> &bytes, const std::string &marker)
{
    eraseMemberFormationCount(bytes, marker);
    const auto markerIt = std::search(bytes.begin(), bytes.end(), marker.begin(), marker.end());
    REQUIRE(markerIt != bytes.end());
    const size_t offset = static_cast<size_t>(markerIt - bytes.begin()) + marker.size() + sizeof(float)
        + sizeof(uint64_t) + sizeof(int64_t) + 2 * sizeof(bool) + 2 * sizeof(uint64_t);
    uint64_t count = 1;
    std::memcpy(&count, bytes.data() + offset, sizeof(count));
    REQUIRE_EQ(count, 0u);
    eraseBytes(bytes, offset, sizeof(uint64_t));
}

void moveSummaryToLegacyPlaces(
    std::vector<uint8_t> &bytes, const OpenYAMM::Game::GameSaveData &save, float yawMarker, uint64_t seedMarker)
{
    constexpr size_t HeaderSize = 8 + sizeof(uint32_t);
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + HeaderSize, sizeof(summarySize));
    const std::vector<uint8_t> summary(
        bytes.begin() + static_cast<std::ptrdiff_t>(HeaderSize + sizeof(summarySize)),
        bytes.begin() + static_cast<std::ptrdiff_t>(HeaderSize + sizeof(summarySize) + summarySize));
    eraseBytes(bytes, HeaderSize, sizeof(summarySize) + summarySize);

    const size_t mapSize = sizeof(uint64_t) + save.mapFileName.size();
    const size_t minutesSize = sizeof(float);
    const size_t nameAndPreviewSize =
        sizeof(uint64_t) + save.saveName.size() + sizeof(uint64_t) + save.previewBmp.size();
    REQUIRE(summary.size() > mapSize + minutesSize + nameAndPreviewSize);
    const auto piece = [&summary](size_t offset, size_t size)
    {
        return std::vector<uint8_t>(summary.begin() + static_cast<std::ptrdiff_t>(offset),
            summary.begin() + static_cast<std::ptrdiff_t>(offset + size));
    };
    const std::vector<uint8_t> map = piece(0, mapSize);
    const std::vector<uint8_t> minutes = piece(mapSize, minutesSize);
    const size_t rulesetOffset = mapSize + minutesSize;
    // Without its last two bytes, the trainer hints and the bow preference of versions 152 and 154, which no
    // summary-less save has.
    const std::vector<uint8_t> ruleset =
        piece(rulesetOffset, summary.size() - rulesetOffset - nameAndPreviewSize - 2 * sizeof(bool));
    const std::vector<uint8_t> nameAndPreview = piece(summary.size() - nameAndPreviewSize, nameAndPreviewSize);

    // The save ends with the map instance id of version 195 (empty here: its length alone), which no summary-less
    // save has.
    eraseBytes(bytes, bytes.size() - sizeof(uint64_t), sizeof(uint64_t));
    bytes.insert(bytes.end(), nameAndPreview.begin(), nameAndPreview.end());
    const size_t seedOffset = findValue(bytes, seedMarker);
    bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(seedOffset), ruleset.begin(), ruleset.end());
    const size_t yawOffset = findValue(bytes, yawMarker);
    bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(yawOffset), minutes.begin(), minutes.end());
    const size_t sceneKindEnd = HeaderSize + sizeof(OpenYAMM::Game::SceneKind);
    bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(sceneKindEnd), map.begin(), map.end());
}
}

TEST_CASE("a Lobber's launch count and its pods' launcher survive a save (ruling Q1 of pin archive p11)")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    auto &actors = save.outdoorWorld.mapActors;
    actors.resize(2);
    actors[0].mm9World.launchedPods = 7;
    actors[1].mm9World.podOwnerActorIndex = 0;
    const auto path = makeTemporaryRoot("lobber_pods").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const auto restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 2);
    CHECK_EQ(restored->outdoorWorld.mapActors[0].mm9World.launchedPods, 7);
    CHECK_EQ(restored->outdoorWorld.mapActors[0].mm9World.podOwnerActorIndex, static_cast<size_t>(-1));
    CHECK_EQ(restored->outdoorWorld.mapActors[1].mm9World.podOwnerActorIndex, 0u);
    std::filesystem::remove(path);
}

TEST_CASE("an outdoor spawn keeps its original and combat headings when saved, including the older single-heading save")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    auto &actors = save.outdoorWorld.mapActors;
    actors.resize(2);
    actors[0].spawnedAtRuntime = true;
    actors[0].spawnYawRadians = 1.2345678f;
    actors[0].yawRadians = -2.2222f;
    actors[1].yawRadians = 2.75f;
    markActorArcaneStates(actors);
    const auto path = makeTemporaryRoot("outdoor_spawn_heading").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    auto restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 2);
    CHECK(restored->outdoorWorld.mapActors[0].spawnYawRadians == actors[0].spawnYawRadians);
    CHECK(restored->outdoorWorld.mapActors[0].yawRadians == actors[0].yawRadians);
    CHECK(restored->outdoorWorld.mapActors[1].yawRadians == actors[1].yawRadians);

    auto bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseItemImplantKills(bytes, save);
    eraseArcaneTimeStop(bytes, save);
    eraseActorArcaneStates(bytes, actors);
    eraseBytes(bytes, findValue(bytes, actors[0].spawnYawRadians), sizeof(float));
    eraseImplantSocketsAndLavaWalk(bytes, save);
    const uint32_t oldVersion = 202;
    std::memcpy(bytes.data() + 8, &oldVersion, sizeof(oldVersion));
    writeBytes(path, bytes);
    restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 2);
    CHECK(restored->outdoorWorld.mapActors[0].spawnYawRadians == actors[0].yawRadians);
    CHECK(restored->outdoorWorld.mapActors[1].yawRadians == actors[1].yawRadians);
    std::filesystem::remove(path);
}

TEST_CASE("saves written before rulesets load as the Standard ruleset")
{
    // Write a save, then cut out what versions 96-98 added and stamp version 95: the ruleset block, the random root
    // seed, the absent MAW state and the held item's ruleset-fields byte. Marker values locate each.
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.id = "rulesetmarker";
    save.ruleset.options.difficulty = RulesetDifficulty::Nightmare;
    const uint64_t seedMarker = 0x1122334455667788ull;
    save.randomRootSeed = seedMarker;
    const float heldItemMarker = 12345.678f;
    save.heldInventoryItem.temporaryBonusRemainingSeconds = heldItemMarker;
    const float yawMarker = 2.71828f;
    save.cameraYawRadians = yawMarker;
    const std::string completionMarker = "completionmarker";
    save.party.campaign.worldCompletions.push_back({completionMarker});
    const std::filesystem::path path = makeTemporaryRoot("ruleset_legacy").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    eraseEmptyContentModRecord(bytes);
    moveSummaryPlaythroughToLegacyPlace(bytes);
    erasePlaythroughStatistics(bytes);
    eraseWorldCompletions(bytes, completionMarker);
    moveSummaryToLegacyPlaces(bytes, save, yawMarker, seedMarker);
    // The seed directly follows the ruleset and the MAW state's presence byte follows the seed, so cut them first.
    eraseBytes(bytes, findValue(bytes, seedMarker), sizeof(seedMarker) + 1);
    const std::string marker = "rulesetmarker";
    const auto markerIt = std::search(bytes.begin(), bytes.end(), marker.begin(), marker.end());
    REQUIRE(markerIt != bytes.end());
    // The id (length and text) and ten option bytes (the disintegration preference since version 113, the loot filter's
    // preset, kinds and ground flag in place of its one rarity byte since 126).
    eraseBytes(
        bytes,
        static_cast<size_t>(markerIt - bytes.begin()) - sizeof(uint64_t),
        sizeof(uint64_t) + marker.size() + 10);
    // The held item ends with the bonus timer, the hardened flag, the ruleset-fields byte and the Workshop mod (136).
    eraseBytes(bytes, findValue(bytes, heldItemMarker) + sizeof(float) + 1, 1 + sizeof(uint16_t));
    eraseMapLayoutIdentities(bytes);
    eraseFleetFootBuff(bytes);
    eraseIndoorArmageddon(bytes);
    eraseIndoorSwimMemory(bytes);
    const uint32_t previousVersion = 95;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->ruleset == RulesetSelection{});
    CHECK_EQ(restored->randomRootSeed, 0u);
    CHECK_EQ(restored->heldInventoryItem.temporaryBonusRemainingSeconds, heldItemMarker);
    CHECK_EQ(restored->saveName, "ruleset check");
}

TEST_CASE("the save list reads a save's summary alone, and older saves' summary from the whole save")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.savedGameMinutes = 98765.0f;
    save.ruleset.id = "maw";
    save.ruleset.options.difficulty = RulesetDifficulty::Hell;
    save.previewBmp = {'B', 'M', 1, 2, 3};
    const float yawMarker = 2.71828f;
    save.cameraYawRadians = yawMarker;
    const uint64_t seedMarker = 0x1122334455667788ull;
    save.randomRootSeed = seedMarker;
    const std::string completionMarker = "completionmarker";
    save.party.campaign.worldCompletions.push_back({completionMarker});
    const std::filesystem::path path = makeTemporaryRoot("save_summary").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    const auto checkSummary = [&save](const std::optional<OpenYAMM::Game::GameSaveSummary> &summary)
    {
        REQUIRE(summary.has_value());
        CHECK_EQ(summary->mapFileName, save.mapFileName);
        CHECK_EQ(summary->savedGameMinutes, save.savedGameMinutes);
        CHECK(summary->ruleset == save.ruleset);
        CHECK_EQ(summary->saveName, save.saveName);
        CHECK(summary->previewBmp == save.previewBmp);
    };
    checkSummary(OpenYAMM::Game::loadGameSaveSummaryFromPath(path, error));

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->cameraYawRadians, yawMarker);
    CHECK_EQ(restored->randomRootSeed, seedMarker);
    checkSummary(OpenYAMM::Game::GameSaveSummary{restored->mapFileName, restored->savedGameMinutes,
        restored->ruleset, restored->saveName, restored->previewBmp});

    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    eraseEmptyContentModRecord(bytes);
    moveSummaryPlaythroughToLegacyPlace(bytes);
    erasePlaythroughStatistics(bytes);
    eraseWorldCompletions(bytes, completionMarker);
    moveSummaryToLegacyPlaces(bytes, save, yawMarker, seedMarker);
    eraseMapLayoutIdentities(bytes);
    eraseFleetFootBuff(bytes);
    eraseIndoorArmageddon(bytes);
    eraseIndoorSwimMemory(bytes);
    const uint32_t previousVersion = 139;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);
    checkSummary(OpenYAMM::Game::loadGameSaveSummaryFromPath(path, error));

    // A summary that claims more than the file holds is refused rather than read past the end.
    bytes = readBytes(path);
    const uint32_t currentVersion = 140;
    std::memcpy(bytes.data() + 8, &currentVersion, sizeof(currentVersion));
    const uint32_t oversizedSummary = uint32_t(bytes.size());
    bytes.insert(bytes.begin() + 12, reinterpret_cast<const uint8_t *>(&oversizedSummary),
        reinterpret_cast<const uint8_t *>(&oversizedSummary) + sizeof(oversizedSummary));
    writeBytes(path, bytes);
    CHECK_FALSE(OpenYAMM::Game::loadGameSaveSummaryFromPath(path, error).has_value());
    std::filesystem::remove(path);
}

TEST_CASE("saves with the retired per-game loot choice load without it")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.id = "maw";
    save.ruleset.options.preferences.trainerHints = true;
    save.ruleset.options.preferences.bowDisabled = true;
    const std::filesystem::path path = makeTemporaryRoot("retired_world_loot").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    // Versions 172 to 177 wrote the choice as the ruleset's last byte, in the summary block before the name, the
    // preview and the playthrough id and time. Put one back (off) and stamp version 177.
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    constexpr size_t HeaderSize = 8 + sizeof(uint32_t);
    constexpr size_t PlaythroughSize = sizeof(uint64_t) + sizeof(double);
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + HeaderSize, sizeof(summarySize));
    const size_t nameAndPreviewSize =
        sizeof(uint64_t) + save.saveName.size() + sizeof(uint64_t) + save.previewBmp.size();
    const size_t offset =
        HeaderSize + sizeof(summarySize) + summarySize - PlaythroughSize - nameAndPreviewSize;
    REQUIRE_EQ(bytes[offset - 1], 1);
    bytes.insert(bytes.begin() + static_cast<std::ptrdiff_t>(offset), uint8_t(0));
    ++summarySize;
    std::memcpy(bytes.data() + HeaderSize, &summarySize, sizeof(summarySize));
    const uint32_t previousVersion = 177;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    const std::optional<OpenYAMM::Game::GameSaveSummary> summary =
        OpenYAMM::Game::loadGameSaveSummaryFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->ruleset == save.ruleset);
    CHECK_EQ(restored->saveName, "ruleset check");
    REQUIRE(summary.has_value());
    CHECK(summary->ruleset == save.ruleset);
}

TEST_CASE("saves before the Bow preference load with the bow on")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.id = "maw";
    save.ruleset.options.preferences.trainerHints = true;
    save.ruleset.options.preferences.bowDisabled = true;
    const std::string completionMarker = "completionmarker";
    save.party.campaign.worldCompletions.push_back({completionMarker});
    const std::filesystem::path path = makeTemporaryRoot("bow_preference").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    // The summary block holds the map, the time, the ruleset, the name and the preview; the Bow preference (version
    // 154) is the ruleset's last byte, after the trainer hints (152). Cut it and stamp version 153.
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    eraseEmptyContentModRecord(bytes);
    moveSummaryPlaythroughToLegacyPlace(bytes);
    constexpr size_t HeaderSize = 8 + sizeof(uint32_t);
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + HeaderSize, sizeof(summarySize));
    const size_t nameAndPreviewSize =
        sizeof(uint64_t) + save.saveName.size() + sizeof(uint64_t) + save.previewBmp.size();
    const size_t bowOffset = HeaderSize + sizeof(summarySize) + summarySize - nameAndPreviewSize - sizeof(bool);
    REQUIRE_EQ(bytes[bowOffset], 1);
    REQUIRE_EQ(bytes[bowOffset - 1], 1);
    eraseBytes(bytes, bowOffset, sizeof(bool));
    --summarySize;
    std::memcpy(bytes.data() + HeaderSize, &summarySize, sizeof(summarySize));
    eraseMm9HirelingCount(bytes, completionMarker);
    erasePlaythroughStatistics(bytes);
    eraseMapLayoutIdentities(bytes);
    eraseFleetFootBuff(bytes);
    eraseIndoorArmageddon(bytes);
    eraseIndoorSwimMemory(bytes);
    const uint32_t previousVersion = 153;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    const std::optional<OpenYAMM::Game::GameSaveSummary> summary =
        OpenYAMM::Game::loadGameSaveSummaryFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_FALSE(restored->ruleset.options.preferences.bowDisabled);
    CHECK(restored->ruleset.options.preferences.trainerHints);
    CHECK_EQ(restored->saveName, "ruleset check");
    REQUIRE(summary.has_value());
    CHECK_FALSE(summary->ruleset.options.preferences.bowDisabled);
}

TEST_CASE("saves before the MM9 hirelings load with none")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.ruleset.options.preferences.bowDisabled = true;
    const std::string completionMarker = "completionmarker";
    save.party.campaign.worldCompletions.push_back({completionMarker});
    const std::filesystem::path path = makeTemporaryRoot("mm9_hirelings").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    // Cut the party's hireling count (version 157) and stamp version 154 (before the last outdoor map, 155).
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    eraseEmptyContentModRecord(bytes);
    moveSummaryPlaythroughToLegacyPlace(bytes);
    eraseMm9HirelingCount(bytes, completionMarker);
    erasePlaythroughStatistics(bytes);
    eraseMapLayoutIdentities(bytes);
    eraseFleetFootBuff(bytes);
    eraseIndoorArmageddon(bytes);
    eraseIndoorSwimMemory(bytes);
    const uint32_t previousVersion = 154;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->party.mm9Hirelings.empty());
    REQUIRE_EQ(restored->party.campaign.worldCompletions.size(), 1u);
    CHECK_EQ(restored->party.campaign.worldCompletions[0].certificateId, completionMarker);
    CHECK(restored->ruleset.options.preferences.bowDisabled);
    CHECK_EQ(restored->saveName, "ruleset check");
}

TEST_CASE("saves before the MM9 formation load without member cells and with neutral hireling stats")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::Mm9PartyHireling hireling;
    hireling.rudeId = 42;
    hireling.character.name = "Hrolf Spearmaster";
    // The hireling's last saved field, found again in the bytes: the formation cell count follows it.
    const int32_t cellMarker = 0x7e57ce11;
    hireling.formationCell = cellMarker;
    // Its character's condition expiry times (version 159, after the formation): found by the first one's value.
    const float expiryMarker = 123456.5f;
    hireling.character.conditionExpireGameMinutes[0] = expiryMarker;
    // Its quick spell, which older saves follow with the attack spell.
    const std::string quickSpellMarker = "quickspellmarker";
    hireling.character.quickSpellName = quickSpellMarker;
    save.party.mm9Hirelings.push_back(hireling);
    const std::filesystem::path path = makeTemporaryRoot("mm9_formation").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);

    // Cut the party's formation cell count (version 158) and stamp version 157.
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseSoloRun(bytes, save);
    eraseEmptyContentModRecord(bytes);
    moveSummaryPlaythroughToLegacyPlace(bytes);
    std::array<uint8_t, sizeof(cellMarker)> markerBytes = {};
    std::memcpy(markerBytes.data(), &cellMarker, sizeof(cellMarker));
    const auto markerIt = std::search(bytes.begin(), bytes.end(), markerBytes.begin(), markerBytes.end());
    REQUIRE(markerIt != bytes.end());
    // The party's empty last outdoor map after it (version 155) stays.
    const size_t countOffset = static_cast<size_t>(markerIt - bytes.begin()) + sizeof(cellMarker);
    eraseEmptyCounts(bytes, countOffset, 1);
    // A version 157 character has no condition expiry times either (version 159), nor what follows them: the
    // statistics identity (163), the empty battle orders and their fallback (167) and the empty upkeep list (176).
    std::array<uint8_t, sizeof(expiryMarker)> expiryBytes = {};
    std::memcpy(expiryBytes.data(), &expiryMarker, sizeof(expiryMarker));
    const auto expiryIt = std::search(bytes.begin(), bytes.end(), expiryBytes.begin(), expiryBytes.end());
    REQUIRE(expiryIt != bytes.end());
    eraseBytes(bytes, static_cast<size_t>(expiryIt - bytes.begin()),
        sizeof(float) * hireling.character.conditionExpireGameMinutes.size() + sizeof(uint64_t) + sizeof(uint64_t)
            + sizeof(uint8_t) + sizeof(uint64_t));
    // Saves before the battle orders (167) hold the attack spell's name (empty here) right after the quick spell's.
    const auto quickSpellIt = std::search(bytes.begin(), bytes.end(), quickSpellMarker.begin(), quickSpellMarker.end());
    REQUIRE(quickSpellIt != bytes.end());
    bytes.insert(quickSpellIt + static_cast<std::ptrdiff_t>(quickSpellMarker.size()), sizeof(uint64_t), uint8_t(0));
    erasePlaythroughStatistics(bytes);
    eraseMapLayoutIdentities(bytes);
    eraseFleetFootBuff(bytes);
    eraseIndoorArmageddon(bytes);
    eraseIndoorSwimMemory(bytes);
    const uint32_t previousVersion = 157;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);

    const std::optional<OpenYAMM::Game::GameSaveData> restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->party.memberFormationCells.empty());
    REQUIRE_EQ(restored->party.mm9Hirelings.size(), 1u);
    const OpenYAMM::Game::Character &character = restored->party.mm9Hirelings[0].character;
    CHECK_EQ(character.name, hireling.character.name);
    CHECK_EQ(character.quickSpellName, quickSpellMarker);
    CHECK_EQ(restored->party.mm9Hirelings[0].formationCell, cellMarker);
    CHECK_EQ(character.might, OpenYAMM::Game::Party::Mm9HirelingPrimaryStat);
    CHECK_EQ(character.speed, OpenYAMM::Game::Party::Mm9HirelingPrimaryStat);
    CHECK_EQ(character.luck, OpenYAMM::Game::Party::Mm9HirelingPrimaryStat);
    CHECK_EQ(restored->saveName, "ruleset check");
}

TEST_CASE("saves keep a character's experience past 32 bits")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::Character member;
    member.name = "Ascended";
    member.level = 1100;
    member.experience = 4011174940ull + 123;
    member.extraQuickSpellNames = {"Fire Bolt", "", "Heal", "Meteor Shower"};
    member.quickItemSlots[0] = {222, OpenYAMM::Game::QuickItemBottleRule::Weakest};
    member.quickItemSlots[4] = {300, OpenYAMM::Game::QuickItemBottleRule::Strongest};
    save.party.members.push_back(member);

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK_EQ(restored->party.members[0].experience, 4011174940ull + 123);
    // MMMerge's extra quick spells (save version 122).
    CHECK(restored->party.members[0].extraQuickSpellNames == member.extraQuickSpellNames);
    // The potion radial's slots (save version 125).
    CHECK(restored->party.members[0].quickItemSlots == member.quickItemSlots);
}

TEST_CASE("older saves move the MM6 maps' SetTexture swaps to the face they name")
{
    // Audit STD3-6, plan D10: the MM6 scripts name faces with a negative reference now, stored under the face key;
    // saves before version 115 kept the face number itself, which the renderer now reads as a cog.
    const uint32_t faceKey = OpenYAMM::Game::EventRuntime::indoorFaceReferenceKey(2011);
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.sourceSaveVersion = 94;
    save.indoorSceneStates["6d01.blv"].eventRuntimeState.emplace().textureOverrides[2011] = "lever_down";
    save.indoorSceneStates["7d08.blv"].eventRuntimeState.emplace().textureOverrides[1] = "cog_swap";
    const auto isMm6 = [](const std::string &mapFileName) { return mapFileName == "6d01.blv"; };

    OpenYAMM::Game::GameSaveData current = save;
    current.sourceSaveVersion = 115;
    OpenYAMM::Game::migrateLegacyMm6FaceTextureKeys(current, isMm6);
    CHECK(current.indoorSceneStates["6d01.blv"].eventRuntimeState->textureOverrides.contains(2011));

    OpenYAMM::Game::migrateLegacyMm6FaceTextureKeys(save, isMm6);
    const auto &mm6 = save.indoorSceneStates["6d01.blv"].eventRuntimeState->textureOverrides;
    CHECK_FALSE(mm6.contains(2011));
    REQUIRE(mm6.contains(faceKey));
    CHECK_EQ(mm6.at(faceKey), "lever_down");
    // MM7 and MM8 maps swap whole cogs; their keys stay.
    CHECK_EQ(save.indoorSceneStates["7d08.blv"].eventRuntimeState->textureOverrides.at(1), "cog_swap");
}

TEST_CASE("saves keep an indoor floor item whole: charges and ruleset fields")
{
    // Audit ITM-1: the MM record of an item on the floor indoors has no room for these.
    OpenYAMM::Game::InventoryItem item;
    item.objectDescriptionId = 101;
    item.rulesetFields.lootRarity = 5;
    item.currentCharges = 7;
    item.maxCharges = 20;
    item.rulesetFields.secondStandardEnchantId = 3;
    item.rulesetFields.legendaryAffixId = 17;
    item.rulesetFields.itemPower = 340;
    item.rulesetFields.dropLevel = 88;
    OpenYAMM::Game::MapDeltaSpriteObject floorItem;
    floorItem.rawContainingItem.assign(0x24, 0);
    floorItem.rawContainingItem[0] = 101;
    floorItem.heldItem = item;
    OpenYAMM::Game::MapDeltaData delta;
    delta.spriteObjects.push_back(floorItem);
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.indoorSceneStates["d01.blv"].mapDeltaData = delta;

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    const auto &objects = restored->indoorSceneStates.at("d01.blv").mapDeltaData->spriteObjects;
    REQUIRE_EQ(objects.size(), 1u);
    REQUIRE(objects[0].heldItem.has_value());
    CHECK(*objects[0].heldItem == item);
}

TEST_CASE("saves keep item ruleset fields and the random root seed")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.randomRootSeed = 0xfeedfacecafebeefull;
    save.heldInventoryItem.objectDescriptionId = 101;
    save.heldInventoryItem.rulesetFields.secondStandardEnchantId = 3;
    save.heldInventoryItem.rulesetFields.secondStandardEnchantPower = 12;
    save.heldInventoryItem.rulesetFields.lootRarity = 5;
    save.heldInventoryItem.rulesetFields.legendaryAffixId = 17;
    save.heldInventoryItem.rulesetFields.itemPower = 340;
    save.heldInventoryItem.rulesetFields.dropLevel = 88;
    save.heldInventoryItem.rulesetFields.qualityPercent = 73;
    save.heldInventoryItem.rulesetFields.craftSeed = 0xabcdef01u;
    save.heldInventoryItem.rulesetFields.potionCharges = 4;
    save.heldInventoryItem.rulesetFields.craftCount = 9;
    save.heldInventoryItem.rulesetFields.craftState = 19;
    save.heldInventoryItem.rulesetFields.ancientTier = 1;
    save.heldInventoryItem.currentCharges = 3;

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->randomRootSeed, save.randomRootSeed);
    CHECK(restored->heldInventoryItem.rulesetFields == save.heldInventoryItem.rulesetFields);
    CHECK_EQ(restored->heldInventoryItem.currentCharges, 3);
    CHECK(minimalSave().heldInventoryItem.rulesetFields.empty());
}

TEST_CASE("saves keep each character's ruleset state: toggles, elemental progress, potion effects and steps")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::Character member;
    member.name = "Drinker";
    member.rulesetState.rememberedMasteries["Bow"] = OpenYAMM::Game::SkillMastery::Expert;
    member.rulesetState.classToggles = {68};
    member.rulesetState.elementalProgress = {1, 2.5, 0, 4};
    member.rulesetState.potionEffects.push_back({OpenYAMM::Game::TimedPotionEffect::Kind::Aura, 5, 120, 21600});
    member.rulesetState.potionEffects.push_back(
        {OpenYAMM::Game::TimedPotionEffect::Kind::Regeneration, 0, 60, 300.5f});
    member.rulesetState.potionSteps[252] = 3;
    member.rulesetState.progressionStoredMasteries["Sword"] = OpenYAMM::Game::SkillMastery::Master;
    member.rulesetState.soloStoredMasteries["Merchant"] = OpenYAMM::Game::SkillMastery::Expert;
    // The next Divine Intervention (version 206).
    member.rulesetState.divineInterventionReadyGameMinutes = 4321.5f;
    member.rulesetState.oneHeroChallenge = true;
    save.party.members.push_back(member);

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK(restored->party.members[0].rulesetState == member.rulesetState);
}

TEST_CASE("saves keep the MAW level banks, loot counters and each actor's ruleset facts")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::MawGameState mawState;
    mawState.continentLevels = {12.5, 3, 0, 0.25, 7.5};
    mawState.bankedExperience = 98765.5;
    mawState.bankedLevel = 15.75;
    mawState.mapResetCounts["d08.blv"] = 2;
    mawState.completedMaps.insert("d08.blv");
    mawState.clearedSinceRefill.insert("d12.blv");
    mawState.celestialPity = 412.5;
    mawState.legendaryPity = 31.25;
    mawState.primordialPity = 7;
    mawState.artifactPity = 151;
    mawState.artifactDrops[533] = 2;
    mawState.legendaryAffixDrops[19] = 1;
    mawState.craftingPity[1061] = 120;
    mawState.craftingPity[1070] = 3;
    // The party's own part lies inside MAW's state in the file and goes back to the party.
    save.party.rulesetState.heldFood = 24;
    save.party.rulesetState.auraHolders[5] = 0;
    mawState.broodlordPity = 17;
    mawState.omnipotentPity = 140;
    // The Journal's Progress tab: the maps left, the runs cleared and the bounties claimed.
    mawState.mapVisits["d10.blv"] = {7, 20, 31};
    mawState.dimensionRunsCleared = 3;
    mawState.highestDimensionLevel = 325;
    mawState.bountiesClaimed = 5;
    mawState.usedStatDecorations["d10.blv"] = {{3, 0}, {7, 0}};
    save.party.rulesetState.madnessDeaths = 4;
    mawState.pendingRefills.insert("d11.blv");
    // The gold the ordinary Arena bouts paid (version 206).
    mawState.arenaGoldPaid = 654321;
    // A rift (version 195): where the party entered it from, how far it got, and the party standing in it.
    OpenYAMM::Game::MawDimensionRun rift;
    rift.power = 12;
    rift.questTier = 110;
    rift.originMapFileName = "out02.odm";
    rift.originX = -1200;
    rift.originY = 3400;
    rift.originZ = 96;
    rift.slain = 41;
    rift.counted = 180;
    rift.mapsDropped = 1;
    mawState.dimensionRuns["d08.blv"] = rift;
    save.mawState = mawState;
    save.mapInstanceId = "rift";

    OpenYAMM::Game::ActorRulesetFacts facts;
    facts.level = 412;
    facts.familyLevel = 400;
    facts.tier = 3;
    facts.bossAffix = 6;
    facts.bossHealthMultiplier = 3.25f;
    facts.bossDamageMultiplier = 1.3f;
    facts.unique = true;
    facts.attack1Damage = 1234.5f;
    facts.attack2Damage = 987.25f;
    facts.experience = 77777;
    OpenYAMM::Game::OutdoorWorldRuntime::MapActorState outdoorActor = {};
    outdoorActor.rulesetFacts = facts;
    save.outdoorWorld.mapActors.push_back(outdoorActor);
    OpenYAMM::Game::MapDeltaData indoorDelta = {};
    OpenYAMM::Game::MapDeltaActor indoorActor = {};
    // MAW monsters outgrow the 16-bit HP of the map format.
    indoorActor.hp = 123456;
    indoorActor.rulesetFacts = facts;
    indoorDelta.actors.push_back(indoorActor);
    save.indoorScene.mapDeltaData = indoorDelta;

    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE(restored->mawState.has_value());
    CHECK(*restored->mawState == mawState);
    CHECK(restored->party.rulesetState == save.party.rulesetState);
    CHECK_EQ(restored->mapInstanceId, "rift");
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 1u);
    CHECK(restored->outdoorWorld.mapActors[0].rulesetFacts == facts);
    REQUIRE(restored->indoorScene.mapDeltaData.has_value());
    REQUIRE_EQ(restored->indoorScene.mapDeltaData->actors.size(), 1u);
    CHECK_EQ(restored->indoorScene.mapDeltaData->actors[0].hp, 123456);
    CHECK(restored->indoorScene.mapDeltaData->actors[0].rulesetFacts == facts);
    CHECK_FALSE(roundTrip(minimalSave(), error)->mawState.has_value());
}

TEST_CASE("version 225 saves start without Guardian Angel or a Create Food limit")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    save.mawState.emplace();
    save.mawState->highestDimensionLevel = 77;
    save.party.food = 13;
    save.party.partyBuffs[size_t(PartyBuffId::LavaWalk)].remainingSeconds = 120.0f;
    std::vector<uint8_t> bytes = SaveIndoorResetCarryCuts::serialize(save);
    SaveIndoorResetCarryCuts::eraseRestoredSpells(save, bytes);
    SaveIndoorResetCarryCuts::eraseRulesetTail(save, bytes, 1);
    const uint32_t version = 225;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    std::string error;
    const auto restored = SaveSections::decodeGame(bytes, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE(restored->mawState.has_value());
    CHECK(restored->mawState->highestDimensionLevel == 77);
    CHECK(restored->party.food == 13);
    CHECK_FALSE(restored->party.rulesetState.createdFoodDay);
    CHECK_FALSE(restored->party.partyBuffs[size_t(PartyBuffId::GuardianAngel)].active());
    CHECK_FALSE(restored->party.campaign.lastTemple);
    CHECK(restored->party.partyBuffs[size_t(PartyBuffId::LavaWalk)].remainingSeconds == 120.0f);
}

TEST_CASE("MAW saves before version 224 keep recruiting and start without a rift record")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.mawState.emplace();
    save.mawState->arenaGoldPaid = 123456;
    save.mawState->highestDimensionLevel = 0x1234abcd;
    constexpr float Ready = 4321.5f;
    save.party.members.emplace_back().rulesetState.divineInterventionReadyGameMinutes = Ready;
    save.party.members.front().rulesetState.holdDivisorMasteries = true;
    const std::filesystem::path path = makeTemporaryRoot("maw_223").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::saveGameDataToPath(path, save, error), error);
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::eraseRestoredSpells(save, bytes);
    eraseBytes(bytes, findValue(bytes, save.mawState->highestDimensionLevel), sizeof(int32_t));
    eraseBytes(bytes, findValue(bytes, Ready) + sizeof(float) + sizeof(bool), sizeof(bool));
    SaveIndoorResetCarryCuts::eraseDoomfall(save, bytes);
    const uint32_t version = 223;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    writeBytes(path, bytes);
    const auto restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE(restored->mawState.has_value());
    CHECK_EQ(restored->mawState->arenaGoldPaid, 123456u);
    CHECK_EQ(restored->mawState->highestDimensionLevel, 0);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK(restored->party.members.front().rulesetState.holdDivisorMasteries);
    CHECK_FALSE(restored->party.members.front().rulesetState.oneHeroChallenge);
}

TEST_CASE("ruleset option ids apply in any order")
{
    RulesetOptions options;
    CHECK(OpenYAMM::Game::applyRulesetOptionIds("horizontal:hell:randomizer:doom", options));
    // Doom sets its own difficulty over the one given.
    CHECK(options.difficulty == RulesetDifficulty::Nightmare);
    CHECK(options.progression == RulesetProgression::Horizontal);
    CHECK(options.challengeMode == RulesetChallengeMode::Doom);
    CHECK(options.randomizer);

    RulesetOptions unchanged;
    CHECK(OpenYAMM::Game::applyRulesetOptionIds("", unchanged));
    CHECK(unchanged == RulesetOptions{});
    CHECK_FALSE(OpenYAMM::Game::applyRulesetOptionIds("hell:sideways", unchanged));
}

TEST_CASE("beyond madness plays at nightmare with horizontal progression only")
{
    std::string yaml = MawRulesetYaml;
    yaml.replace(yaml.find("[none, doom]"), 12, "[none, beyond_madness]");
    std::string error;
    const std::optional<RulesetDefinition> maw = OpenYAMM::Game::parseRulesetDefinition(yaml, "maw", error);
    REQUIRE_MESSAGE(maw.has_value(), error);

    RulesetOptions options = maw->defaultOptions();
    options.challengeMode = RulesetChallengeMode::BeyondMadness;
    CHECK(options.progression == RulesetProgression::Free);
    CHECK_FALSE(maw->offers(options));
    options.progression = RulesetProgression::Horizontal;
    CHECK_FALSE(maw->offers(options));
    options.difficulty = RulesetDifficulty::Nightmare;
    CHECK(maw->offers(options));
    CHECK(OpenYAMM::Game::rulesetChallengeModeProgression(RulesetChallengeMode::BeyondMadness)
          == RulesetProgression::Horizontal);
    CHECK_FALSE(OpenYAMM::Game::rulesetChallengeModeProgression(RulesetChallengeMode::Doom).has_value());
}

TEST_CASE("ruleset definitions read the rules panel text")
{
    const std::string panel =
        "rulesPanel:\n"
        "  title: MAW Rules\n"
        "  summary: MAW rebalances monsters.\n"
        "  difficultyColumns: [Monster HP, Loot]\n"
        "  difficulties:\n"
        "    hell: {values: [x1.58, +20 %], description: As Hard., warning: Careful.}\n"
        "  progressions:\n"
        "    horizontal: Fixed map levels.\n"
        "  challengeModes:\n"
        "    beyond_madness: Restart at level 1.\n"
        "  randomizer: Shuffles quest items.\n";
    std::string error;
    const std::optional<RulesetDefinition> maw =
        OpenYAMM::Game::parseRulesetDefinition(std::string(MawRulesetYaml) + panel, "maw", error);
    REQUIRE_MESSAGE(maw.has_value(), error);
    CHECK_EQ(maw->panel.title, "MAW Rules");
    CHECK_EQ(maw->panel.summary, "MAW rebalances monsters.");
    REQUIRE_EQ(maw->panel.difficultyColumns.size(), 2u);
    const auto hell = maw->panel.difficulties.find(RulesetDifficulty::Hell);
    REQUIRE(hell != maw->panel.difficulties.end());
    CHECK_EQ(hell->second.values, std::vector<std::string>{"x1.58", "+20 %"});
    CHECK_EQ(hell->second.warning, "Careful.");
    CHECK_EQ(maw->panel.progressions.at(RulesetProgression::Horizontal), "Fixed map levels.");
    CHECK_EQ(maw->panel.challengeModes.at(RulesetChallengeMode::BeyondMadness), "Restart at level 1.");
    CHECK_EQ(maw->panel.randomizer, "Shuffles quest items.");

    const std::string tooManyValues =
        "rulesPanel:\n"
        "  difficultyColumns: [Monster HP]\n"
        "  difficulties:\n"
        "    hell: {values: [x1.58, +20 %]}\n";
    CHECK_FALSE(
        OpenYAMM::Game::parseRulesetDefinition(std::string(MawRulesetYaml) + tooManyValues, "maw", error).has_value());
    CHECK_FALSE(OpenYAMM::Game::parseRulesetDefinition(
                    std::string(MawRulesetYaml) + "rulesPanel:\n  progressions:\n    sideways: No.\n", "maw", error)
                    .has_value());
}

TEST_CASE("the debug console's MAW test parties parse, and requests name a stage, a party, kits and options")
{
    using OpenYAMM::Game::MawTestPartyCatalog;
    using OpenYAMM::Game::MawTestPartyRequest;
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev" / OpenYAMM::Game::MawTestPartyCatalogPath);
    const std::string text{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    MawTestPartyCatalog catalog;
    std::string error;
    REQUIRE_MESSAGE(catalog.loadFromYaml(text, error), error);

    for (const OpenYAMM::Game::MawTestPartyStage &stage : catalog.stages)
    {
        CHECK_MESSAGE((stage.party.empty() || catalog.party(stage.party) != nullptr), stage.id);
    }

    MawTestPartyRequest request;
    REQUIRE(OpenYAMM::Game::parseMawTestPartyRequest(
        {"mid", "newclasses", "+crafting", "hell", "horizontal"}, catalog, request, error));
    CHECK_EQ(request.pStage->id, "mid");
    CHECK_EQ(request.pParty->id, "newclasses");
    REQUIRE_EQ(request.kits.size(), 1u);
    CHECK_EQ(request.kits.front()->id, "crafting");
    CHECK_EQ(request.rulesetOptions, "hell:horizontal");

    // Without a party, the stage's own.
    REQUIRE(OpenYAMM::Game::parseMawTestPartyRequest({"early"}, catalog, request, error));
    CHECK_EQ(request.pParty->id, "classic");
    CHECK_FALSE(OpenYAMM::Game::parseMawTestPartyRequest({"nowhere"}, catalog, request, error));
    CHECK_FALSE(OpenYAMM::Game::parseMawTestPartyRequest({"mid", "+nothing"}, catalog, request, error));
}

TEST_CASE("the installed MAW ruleset parses with MAW's own defaults")
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/ruleset.yml");
    const std::string text{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    std::string error;
    const std::optional<RulesetDefinition> maw = OpenYAMM::Game::parseRulesetDefinition(text, "maw", error);
    REQUIRE_MESSAGE(maw.has_value(), error);

    // A new MAW game starts on MAW difficulty with free progression ("monster bolster on").
    const RulesetOptions defaults = maw->defaultOptions();
    CHECK(defaults.difficulty == RulesetDifficulty::Maw);
    CHECK(defaults.progression == RulesetProgression::Free);
    CHECK(defaults.challengeMode == RulesetChallengeMode::None);
    CHECK_FALSE(defaults.randomizer);
    CHECK(defaults.preferences.homingProjectiles);
    CHECK_FALSE(defaults.preferences.friendlyFire);
    CHECK_FALSE(defaults.preferences.trainerHints);
    CHECK_FALSE(defaults.preferences.bowDisabled);
    // The loot filter starts off; a player picks a preset in Settings (OY-216).
    CHECK(defaults.preferences.lootFilter.preset == RulesetLootFilterPreset::Off);

    // Every offered difficulty has a full row in the Rules panel.
    for (const RulesetDifficulty difficulty : maw->choices.difficulties)
    {
        const auto row = maw->panel.difficulties.find(difficulty);
        REQUIRE(row != maw->panel.difficulties.end());
        CHECK_EQ(row->second.values.size(), maw->panel.difficultyColumns.size());
        CHECK_FALSE(row->second.description.empty());
    }
}

TEST_CASE("the generated MAW patches apply cleanly to the engine tables")
{
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    const auto readTable = [&source](const std::filesystem::path &path)
    {
        std::ifstream input(source / path, std::ios::binary);
        const std::string text{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
        const std::optional<OpenYAMM::Engine::TextTable> table = OpenYAMM::Engine::TextTable::parseTabSeparated(text);
        REQUIRE_MESSAGE(table.has_value(), path.string());
        Rows rows;

        for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
        {
            rows.push_back(table->getRow(rowIndex));
        }

        return rows;
    };

    std::ifstream manifest(source / "assets_dev/engine/rulesets/maw/ruleset.yml");
    const std::string text{std::istreambuf_iterator<char>(manifest), std::istreambuf_iterator<char>()};
    std::string error;
    const std::optional<RulesetDefinition> maw = OpenYAMM::Game::parseRulesetDefinition(text, "maw", error);
    REQUIRE_MESSAGE(maw.has_value(), error);
    REQUIRE_FALSE(maw->tables.empty());
    // A table's contributions apply in order, each on what the ones before it made.
    std::map<std::string, Rows> composed;

    for (const OpenYAMM::Game::RulesetTableContribution &table : maw->tables)
    {
        CAPTURE(table.table);
        CAPTURE(table.path);
        const std::filesystem::path package = "assets_dev/engine/rulesets/maw";

        if (table.mode == OpenYAMM::Game::TableContributionMode::Replace)
        {
            std::ifstream input(source / package / table.path, std::ios::binary);
            CHECK(input.peek() != std::ifstream::traits_type::eof());
            continue;
        }

        // A world's entry names that world's own table (world.yml's path); a world not in the checkout (Xeen's
        // package is git-ignored) has nothing to patch here.
        const std::filesystem::path base = table.world.empty()
            ? std::filesystem::path("assets_dev/engine/data_tables") / table.table
            : std::filesystem::path("assets_dev/worlds") / table.world / table.table;
        const std::string key = table.world.empty() ? table.table : table.world + "/" + table.table;

        if (!table.world.empty() && !std::filesystem::exists(source / base))
        {
            MESSAGE("skipped: " << base.string() << " is not in this checkout");
            continue;
        }

        if (!composed.contains(key))
        {
            composed[key] = readTable(base);
        }

        Rows &rows = composed[key];

        // An append-only contribution (the blaster ladders' rows) patches no cell.
        if (!table.path.empty())
        {
            REQUIRE_MESSAGE(
                OpenYAMM::Game::applyTableCellOverrides(
                    rows, readTable(package / table.path), table.keyColumn, table.headerRow, error),
                error);
        }

        if (!table.appendPath.empty())
        {
            REQUIRE_MESSAGE(
                OpenYAMM::Game::appendTableRows(
                    rows, readTable(package / table.appendPath), table.keyColumn, table.headerRow, error),
                error);
        }

        if (!table.appendColumnsPath.empty())
        {
            REQUIRE_MESSAGE(
                OpenYAMM::Game::appendTableColumns(
                    rows, readTable(package / table.appendColumnsPath), table.keyColumn, table.headerRow, error),
                error);
        }
    }

    const Rows &spells = composed["spells.txt"];
    const Rows &randomItems = composed["random_items.txt"];

    // MAW's specials (GAPS.md A2.1): its added and renamed rows parse and roll; Standard's "of Sparking" never rolls.
    OpenYAMM::Game::SpecialItemEnchantTable specials;
    REQUIRE(specials.load(composed["special_item_enchants.txt"]));
    REQUIRE(specials.get(80) != nullptr);
    CHECK_EQ(specials.get(39)->kind, OpenYAMM::Game::SpecialItemEnchantKind::RulesetSpecial);
    CHECK_EQ(specials.get(74)->kind, OpenYAMM::Game::SpecialItemEnchantKind::RulesetSpecial);
    CHECK_EQ(specials.get(80)->kind, OpenYAMM::Game::SpecialItemEnchantKind::RulesetSpecial);
    CHECK_EQ(specials.get(73)->kind, OpenYAMM::Game::SpecialItemEnchantKind::None);
    CHECK_EQ(specials.get(18)->name, "Disease and Curse Immunity");
    // OpenYAMM's school specials after MAW's class specials (Standard's 74 and 75), rolled on rings and amulets as
    // of Fire Magic (30) is, and nothing after them.
    REQUIRE(specials.get(81) != nullptr);
    REQUIRE(specials.get(82) != nullptr);
    CHECK_EQ(specials.get(81)->kind, OpenYAMM::Game::SpecialItemEnchantKind::ArcaneMagic);
    CHECK_EQ(specials.get(82)->kind, OpenYAMM::Game::SpecialItemEnchantKind::SummoningMagic);
    CHECK_EQ(specials.get(81)->slotWeights, specials.get(30)->slotWeights);
    CHECK_EQ(specials.get(82)->slotWeights, specials.get(30)->slotWeights);
    CHECK_EQ(specials.get(81)->rarityLevel, specials.get(30)->rarityLevel);
    CHECK_EQ(specials.get(82)->rarityLevel, specials.get(30)->rarityLevel);
    CHECK(specials.get(83) == nullptr);
    // MAW's own pick (an Epic ring's special at pools 5 and 6): about as often as of Fire Magic.
    OpenYAMM::Game::ItemDefinition ring;
    ring.itemId = 137;
    ring.equipStat = "Ring";
    ring.skillGroup = "Misc";

    for (const int pool : {5, 6})
    {
        CAPTURE(pool);
        std::mt19937 rng{uint32_t(pool)};
        std::map<uint16_t, int> counts;

        for (int roll = 0; roll < 20000; ++roll)
        {
            ++counts[OpenYAMM::Game::ItemEnchantRuntime::chooseSpecialEnchantId(ring, specials, pool, rng).value_or(0)];
        }

        CAPTURE(counts[30]);
        CAPTURE(counts[81]);
        CAPTURE(counts[82]);
        REQUIRE_GT(counts[30], 200);
        CHECK_GT(counts[81] * 3, counts[30] * 2);
        CHECK_LT(counts[81] * 3, counts[30] * 4);
        CHECK_GT(counts[82] * 3, counts[30] * 2);
        CHECK_LT(counts[82] * 3, counts[30] * 4);
    }

    // The new classes' skill caps (class_perks.yml skill_caps.new_classes) and MAW's Supreme reading as Grandmaster.
    OpenYAMM::Game::ClassSkillTable classSkills;
    REQUIRE(classSkills.loadCapsFromRows(composed["class_skills.txt"]));
    // This test loads raw columns without registering MAW's class aliases first.
    CHECK_EQ(classSkills.getClassCap("Death Knight", "Axe"), OpenYAMM::Game::SkillMastery::Master);
    CHECK_EQ(classSkills.getClassCap("Lich King", "DarkMagic"), OpenYAMM::Game::SkillMastery::Grandmaster);
    CHECK_EQ(classSkills.getClassCap("Master of Elements", "ManaShield"), OpenYAMM::Game::SkillMastery::Grandmaster);
    CHECK_EQ(classSkills.getClassCap("Seraphim", "Cover"), OpenYAMM::Game::SkillMastery::Master);
    CHECK_EQ(classSkills.getClassCap("Shaman", "Learning"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(classSkills.getClassCap("Champion", "Armsmaster"), OpenYAMM::Game::SkillMastery::Grandmaster);
    CHECK_EQ(classSkills.getClassCap("Knight", "Learning"), OpenYAMM::Game::SkillMastery::None);

    // MAW's Meteor Shower (docs/maw/CLASSES_SPELLS_SPEC.md §1.4): 40 mana, recovery 200 and 180 at GM.
    OpenYAMM::Game::SpellTable spellTable;
    REQUIRE(spellTable.loadFromRows(spells));
    const OpenYAMM::Game::SpellEntry *pMeteor = spellTable.findByName("Meteor Shower");
    REQUIRE(pMeteor != nullptr);
    CHECK_EQ(OpenYAMM::Game::spellNumbersAtMastery(*pMeteor, OpenYAMM::Game::SkillMastery::Normal).manaCost, 40);
    CHECK_EQ(
        OpenYAMM::Game::spellNumbersAtMastery(*pMeteor, OpenYAMM::Game::SkillMastery::Grandmaster).recoveryTicks, 180);

    // Costs keyed by spell id (GAPS.md A7.6, A7.7): Mind Charm 5, the vampires' Charm keeps 15. The damage spells'
    // costs by mastery come from MAW's spellPowers (8967ae88): Lightning Bolt, Lifedrain, Inferno and Flame Blast.
    const auto manaAt = [&spellTable](int spellId, OpenYAMM::Game::SkillMastery mastery)
    {
        const OpenYAMM::Game::SpellEntry *pSpell = spellTable.findById(spellId);
        REQUIRE(pSpell != nullptr);
        return OpenYAMM::Game::spellNumbersAtMastery(*pSpell, mastery).manaCost;
    };
    CHECK_EQ(manaAt(60, OpenYAMM::Game::SkillMastery::Normal), 5);
    CHECK_EQ(manaAt(113, OpenYAMM::Game::SkillMastery::Normal), 15);
    CHECK_EQ(manaAt(18, OpenYAMM::Game::SkillMastery::Master), 15);
    CHECK_EQ(manaAt(18, OpenYAMM::Game::SkillMastery::Grandmaster), 20);
    // Inferno 50 since MAW e6dcec35 (25 before).
    CHECK_EQ(manaAt(10, OpenYAMM::Game::SkillMastery::Normal), 50);
    CHECK_EQ(manaAt(123, OpenYAMM::Game::SkillMastery::Grandmaster), 60);
    CHECK_EQ(manaAt(111, OpenYAMM::Game::SkillMastery::Master), 5);
    CHECK_EQ(manaAt(111, OpenYAMM::Game::SkillMastery::Grandmaster), 5);

    // MAW's item rows (GAPS.md A2.4, A2.12, A2.13, L4.4, A4.9): two-handed halberds, book and special prices, the
    // removed potions and the black potions' art.
    const auto itemRow = [&composed](const std::string &id) -> std::vector<std::string>
    {
        for (const std::vector<std::string> &row : composed["items.txt"])
        {
            if (!row.empty() && row[0] == id)
            {
                return row;
            }
        }

        return {};
    };
    CHECK_EQ(itemRow("46").at(4), "Weapon2");
    CHECK_EQ(itemRow("1640").at(4), "Weapon2");
    CHECK_EQ(itemRow("473").at(2), "Greater Heal");
    CHECK_EQ(itemRow("516").at(3), "20000");
    CHECK_EQ(itemRow("1439").at(3), "2500");
    CHECK_EQ(itemRow("270").at(2), "Potion Deleted in MAW");
    CHECK_EQ(itemRow("270").at(16), "This potion has been removed");
    CHECK_EQ(itemRow("255").at(1), "item182");
    CHECK_NE(itemRow("290").at(2), "Potion Deleted in MAW");

    // MAW's run-time monster changes (GAPS.md A3.7): thieves break an item, only wimps flee, Zombies and Ghouls are
    // hostile to the party.
    const auto rowOf = [&composed](const std::string &table, const std::string &key) -> std::vector<std::string>
    {
        for (const std::vector<std::string> &row : composed[table])
        {
            if (!row.empty() && row[0] == key)
            {
                return row;
            }
        }

        return {};
    };
    CHECK_EQ(rowOf("monster_data.txt", "406").at(16), "BrkItemx2");
    CHECK_EQ(rowOf("monster_data.txt", "6").at(11), "Suicidal");
    CHECK_EQ(rowOf("monster_data.txt", "1").at(11), "Wimp");
    // A monster's attitude toward the party is the Party row's cell in the monster's column.
    const std::vector<std::string> &hostileHeader = composed["hostile.txt"].front();
    const std::vector<std::string> partyRelations = rowOf("hostile.txt", "Party");
    const auto partyRelationTo = [&](const std::string &faction) -> std::string
    {
        for (size_t column = 1; column < hostileHeader.size(); ++column)
        {
            if (hostileHeader[column] == faction)
            {
                return partyRelations.at(column);
            }
        }

        return {};
    };
    CHECK_EQ(partyRelationTo("Zombie"), "4");
    CHECK_EQ(partyRelationTo("Ghoul"), "4");
    // Houses that opened at 6 open at 5 (GAPS.md A5.11).
    CHECK_EQ(rowOf("house_data.txt", "1").at(18), "5");
    // Spellbook shops of types 1 and 5 sell one quality higher (GAPS.md E.5).
    REQUIRE_GT(composed["house_rules.txt"].size(), 281);
    CHECK_EQ(composed["house_rules.txt"][276].at(0), "Spellbook shops");
    CHECK_EQ(composed["house_rules.txt"][277].at(1), "5");
    CHECK_EQ(composed["house_rules.txt"][281].at(1), "6");
    CHECK_EQ(composed["house_rules.txt"][278].at(1), "7");
    // Types 3 and 6 sell up to spell 10 (MAW 8fbb48d1); type 8, Standard's for MM8's Regna guild, stays at 10.
    REQUIRE_GT(composed["house_rules.txt"].size(), 284);
    CHECK_EQ(composed["house_rules.txt"][279].at(1), "10");
    CHECK_EQ(composed["house_rules.txt"][282].at(1), "10");
    CHECK_EQ(composed["house_rules.txt"][284].at(0), "8");
    CHECK_EQ(composed["house_rules.txt"][284].at(1), "10");

    // Spellbooks keep MAW's (MMMerge's) drop weights, not Standard's raised ones (audit DAT-3, decision D4): 418 and
    // 1220 drop at treasure level 5 only (columns 2-7 are levels 1-6), and books are 5 % of level 3 drops, not 13.6 %.
    std::unordered_set<std::string> books;

    for (const std::vector<std::string> &row : composed["items.txt"])
    {
        if (row.size() > 4 && row[4] == "Book")
        {
            books.insert(row[0]);
        }
    }

    REQUIRE_FALSE(books.empty());
    int levelThreeWeight = 0;
    int levelThreeBooks = 0;

    for (const std::vector<std::string> &row : randomItems)
    {
        if (!row.empty() && (row[0] == "418" || row[0] == "1220"))
        {
            CHECK_EQ(row[5], "0");
            CHECK_EQ(row[6], "1");
        }

        if (row.size() > 4 && !row[0].empty() && std::isdigit(static_cast<unsigned char>(row[0][0])) != 0
            && !row[4].empty() && std::isdigit(static_cast<unsigned char>(row[4][0])) != 0)
        {
            const int weight = std::stoi(row[4]);
            levelThreeWeight += weight;
            levelThreeBooks += books.contains(row[0]) ? weight : 0;
        }
    }

    REQUIRE_GT(levelThreeWeight, 0);
    CHECK(double(levelThreeBooks) / levelThreeWeight == doctest::Approx(0.050).epsilon(0.05));
}

TEST_CASE("the MAW ruleset declares every monster name it adds (audit CNT-13)")
{
    const std::filesystem::path package = std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw";
    const YAML::Node ruleset = YAML::LoadFile((package / "ruleset.yml").string());
    const uint32_t begin = ruleset["idRanges"]["monster_names"]["begin"].as<uint32_t>();
    const uint32_t end = ruleset["idRanges"]["monster_names"]["end"].as<uint32_t>();
    std::ifstream names(package / "content/place_mon_names.txt");
    std::string line;
    size_t count = 0;

    while (std::getline(names, line))
    {
        if (line.empty() || !std::isdigit(static_cast<unsigned char>(line[0])))
        {
            continue;
        }

        const uint32_t id = uint32_t(std::stoul(line));
        CHECK(id >= begin);
        CHECK(id <= end);
        ++count;
    }

    CHECK(count > 0);
}

TEST_CASE("Rise of Baa encounters and models follow the adventure when changing games under the same ruleset")
{
    using namespace OpenYAMM::Game;
    const StandardSkillNamesRestorer restoreSkillNames;
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(source, source / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
    GameDataLoader data;
    data.setActorModels(true, {});

    for (const char *pId : {StandardRulesetId, MawRulesetId})
    {
        CAPTURE(pId);
        std::string error;
        const std::optional<RulesetDefinition> ruleset = loadRulesetDefinition(assets, pId, error);
        REQUIRE_MESSAGE(ruleset.has_value(), error);

        for (const AdventureScenario scenario : {AdventureScenario::RiseOfBaa, AdventureScenario::Original})
        {
            const bool occupied = scenario == AdventureScenario::RiseOfBaa;
            CAPTURE(occupied);
            data.setActiveRuleset(*ruleset, scenario);
            REQUIRE(data.loadCommonForGameplay(assets));
            REQUIRE(data.ensureActorModelManifest(assets));
            REQUIRE(data.actorModelManifest() != nullptr);
            const MonsterTable &monsters = data.getMonsterTable();
            const ActorModelManifest &models = *data.actorModelManifest();
            CHECK(models.bindsMonster(952)); // The Summoner keeps its own Imp in both adventures.
            CHECK_EQ(models.binds("BaaShepherd A"), occupied);
            REQUIRE_EQ((monsters.findStatsById(14257) != nullptr), occupied);
            CHECK_EQ((monsters.getRelationToParty(14164) > 0), occupied);

            if (ruleset->id == MawRulesetId)
            {
                const MawMapLevels *pLevels = data.mawMapLevels();
                REQUIRE(pLevels != nullptr);
                CHECK(pLevels->bossHealthMultiplier(14257) == (occupied ? 2.25 : 1.0));
                CHECK(pLevels->madnessLevel("oracle.blv") == (occupied ? 307 : 0));
                CHECK(pLevels->usesMadnessMapLevel(14264));
                CHECK(pLevels->usesMadnessMapLevel(14204) == !occupied); // Infected peasant
                CHECK(pLevels->usesMadnessMapLevel(14117) == !occupied); // Delayed zombie
            }
            if (occupied)
            {
                const MapStatsEntry *pDesert = data.getMapStats().findByFileName("out04.odm");
                REQUIRE(pDesert != nullptr);
                CHECK(pDesert->encounter1.pictureName == (ruleset->id == MawRulesetId ? "BaaTroll" : "BaaMagog"));
                CHECK(monsters.findStatsById(14257)->level == (ruleset->id == MawRulesetId ? 8 : 5));
            }

            const MapStatsEntry *pTown = data.getMapStats().findByFileName("oute3.odm");
            REQUIRE(pTown != nullptr);
            CHECK_EQ(pTown->encounter1.pictureName, occupied ? "BaaGoblin" : "BGoblin");
            for (const MapStatsEntry &map : data.getMapStats().getEntries())
            {
                for (const MapEncounterInfo *pSlot : {&map.encounter1, &map.encounter2, &map.encounter3})
                {
                    if (!pSlot->pictureName.starts_with("Baa"))
                    {
                        continue;
                    }

                    CAPTURE(map.fileName);
                    CAPTURE(pSlot->pictureName);
                    REQUIRE(occupied);
                    CHECK_EQ(pSlot->monsterName, pSlot->pictureName);
                    for (int tier = 1; tier <= 3; ++tier)
                    {
                        const std::string picture = pSlot->pictureName + " " + char('A' + tier - 1);
                        const MonsterTable::MonsterStatsEntry *pStats = monsters.findStatsByPictureName(picture);
                        REQUIRE_MESSAGE(pStats != nullptr, picture);
                        CHECK(models.bindsMonster(pStats->id));
                        CHECK(monsters.getRelationToParty(pStats->id) > 0);
                        CHECK_EQ(mawMonsterFamily(&monsters, pStats->id).row(2), pStats->id - tier + 2);
                    }
                }
            }
        }
    }
}

TEST_CASE("the MAW ruleset's every table contribution reaches a loader")
{
    // Composing the tables by hand (above) passes even when no loader reads a contribution, as map_stats.txt went
    // unread until the 2026-10-24 audit (DAT-1). This loads the game data with MAW active instead.
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(source, source / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::loadAvailableRulesets(assetFileSystem, rulesets, error), error);
    const auto maw = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &ruleset) { return ruleset.id == "maw"; });
    REQUIRE(maw != rulesets.end());

    const StandardSkillNamesRestorer restoreSkillNames;
    OpenYAMM::Game::GameDataLoader data;
    data.setActiveRuleset(*maw);
    REQUIRE(data.loadForGameplay(assetFileSystem));

    for (const OpenYAMM::Game::RulesetTableContribution &table : maw->tables)
    {
        // A world's tables are read only while that world is active (the default world here is MM8's).
        if (!table.world.empty() && table.world != "mm8")
        {
            continue;
        }

        CAPTURE(table.table);
        CHECK(data.appliedRulesetContributions().contains(table.path));
    }

    // Dagger Wound Island: treasure level 0 in Standard, 6 in MAW (patches/map_stats.txt).
    const OpenYAMM::Game::MapStatsEntry *pMap = data.getMapStats().findByFileName("out01.odm");
    REQUIRE(pMap != nullptr);
    CHECK_EQ(pMap->treasureLevel, 6);

    // Behemoth A shrinks to three quarters so it gets stuck less (content/monster_descriptors_patch.txt, audit DAT-4).
    const OpenYAMM::Game::MonsterEntry *pBehemoth = data.getMonsterTable().findById(208);
    REQUIRE(pBehemoth != nullptr);
    CHECK_EQ(pBehemoth->radius, 120);
    CHECK_EQ(pBehemoth->height, 192);
}

TEST_CASE("the MAW ruleset's global events leave the base game's events alone")
{
    // MAW's hatchling and circus hooks once took ids 65310/65311, the Amethyst and Diamond crystals (audit CNT-1);
    // global hooks now need a free id.
    const std::filesystem::path source = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    REQUIRE(assetFileSystem.initialize(source, source / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(OpenYAMM::Game::loadAvailableRulesets(assetFileSystem, rulesets, error), error);
    const auto maw = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &ruleset) { return ruleset.id == "maw"; });
    REQUIRE(maw != rulesets.end());

    const StandardSkillNamesRestorer restoreSkillNames;
    OpenYAMM::Game::GameDataLoader data;
    data.setActiveRuleset(*maw);
    REQUIRE(data.loadForHeadlessGameplay(assetFileSystem));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assetFileSystem, "out01.odm"));
    REQUIRE(data.getSelectedMap().has_value());
    const std::optional<OpenYAMM::Game::ScriptedEventProgram> &global = data.getSelectedMap()->globalEventProgram;
    REQUIRE(global.has_value());

    for (const uint16_t crystal : {65310, 65311})
    {
        CAPTURE(crystal);
        const std::optional<std::string> summary = global->summarizeEvent(crystal);
        REQUIRE(summary.has_value());
        CHECK(summary->find("Crystals") != std::string::npos);
    }

    CHECK(global->hasEvent(65400));
    CHECK(global->hasEvent(65401));
}

TEST_CASE("a member's timed condition keeps its end time across a save")
{
    using OpenYAMM::Game::CharacterCondition;
    constexpr size_t Paralyzed = static_cast<size_t>(CharacterCondition::Paralyzed);
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::Character member;
    member.name = "Timed";
    member.conditions.set(Paralyzed);
    member.conditionStartGameMinutes[Paralyzed] = 600.0f;
    member.conditionExpireGameMinutes[Paralyzed] = 610.0f;
    save.party.members.push_back(member);
    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK(restored->party.members[0].conditions.test(Paralyzed));
    CHECK(restored->party.members[0].conditionExpireGameMinutes[Paralyzed] == doctest::Approx(610.0f));
}

TEST_CASE("saves keep the outdoor map the party was last on (OY-303)")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    save.party.lastOutdoorMapFileName = "oute3.odm";
    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->party.lastOutdoorMapFileName, "oute3.odm");
}

// Version 234 gave the character buffs a row for the sixth member; versions before it stored five.
TEST_CASE("saves of version 233 load their five members' buffs, and a party of six keeps the sixth's")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    const size_t haste = size_t(CharacterBuffId::Haste);
    save.party.characterBuffs[4][haste].remainingSeconds = 120.0f;
    save.party.characterBuffs[4][haste].power = 7;
    save.party.gold = 4321;
    const std::filesystem::path path = makeTemporaryRoot("party_of_six").replace_extension(".oysav");
    std::string error;
    std::vector<uint8_t> bytes = SaveIndoorResetCarryCuts::serialize(save);
    const std::vector<size_t> cuts = SaveIndoorResetCarryCuts::sixthMemberBuffOffsets(save);
    bytes.erase(bytes.begin() + std::ptrdiff_t(cuts.front()), bytes.begin() + std::ptrdiff_t(cuts.back() + 1));
    SaveIndoorResetCarryCuts::eraseSummaryContentMods(bytes);
    const uint32_t version = 233;
    std::memcpy(bytes.data() + 8, &version, sizeof(version));
    writeBytes(path, bytes);
    std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->party.characterBuffs[4][haste].power, 7);
    CHECK_EQ(restored->party.gold, 4321);
    CHECK_EQ(restored->party.characterBuffs[5][haste].remainingSeconds, 0.0f);

    save.party.characterBuffs[5][haste].remainingSeconds = 60.0f;
    save.party.characterBuffs[5][haste].power = 9;
    REQUIRE(saveGameDataToPath(path, save, error));
    restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->party.characterBuffs[5][haste].power, 9);
    CHECK_EQ(restored->party.gold, 4321);
}

// Version 192 wrote the crafting and alchemy pouches; the quest pouch came with 193.
TEST_CASE("saves of version 192 load their two pouches, with an empty quest pouch")
{
    using OpenYAMM::Game::ItemPouch;
    OpenYAMM::Game::GameSaveData save = minimalSave();
    const size_t pouchesOffset = partyPouchesOffset(save);
    const std::filesystem::path path = makeTemporaryRoot("two_pouches").replace_extension(".oysav");
    std::string error;
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(path, save, error));
    const size_t emptySize = readBytes(path).size();
    OpenYAMM::Game::InventoryItem material;
    material.objectDescriptionId = 1041;
    OpenYAMM::Game::InventoryItem potion;
    potion.objectDescriptionId = 222;
    potion.gridX = 5;
    save.party.pouches[size_t(ItemPouch::Crafting)] = {material};
    save.party.pouches[size_t(ItemPouch::Alchemy)] = {potion, potion};
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(path, save, error));
    std::vector<uint8_t> bytes = readBytes(path);
    // The three pouch items as written, with their kill counts (205), which are cut first after version 214's.
    const size_t pouchItemsSize = bytes.size() - emptySize;
    SaveIndoorResetCarryCuts::erase(save, bytes);
    eraseItemImplantKills(bytes, save);
    // The quest pouch's empty count follows the two pouches' counts and their three items, the waiting given items'
    // (version 199) follows it and the loot pouch's (202) ends the party.
    eraseEmptyCounts(bytes, pouchesOffset + 2 * sizeof(uint64_t) + pouchItemsSize - 3 * sizeof(uint32_t), 3);
    eraseArcaneTimeStop(bytes, save);
    eraseMonsterHealthPlayers(bytes);
    eraseImplantSocketsAndLavaWalk(bytes, save);
    const uint32_t previousVersion = 192;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);
    const auto restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->sourceSaveVersion, 192u);
    CHECK(restored->party.pouches[size_t(ItemPouch::Crafting)] == save.party.pouches[size_t(ItemPouch::Crafting)]);
    CHECK(restored->party.pouches[size_t(ItemPouch::Alchemy)] == save.party.pouches[size_t(ItemPouch::Alchemy)]);
    CHECK(restored->party.campaign.questPouch.empty());
}

// An item an event gave that found no room waits for it with the party (Party::waitingGivenItems): a save keeps it,
// and saves before version 199 (it waited in the map's event state, which a save clears) load with none.
TEST_CASE("saves keep the items an event gave that wait for room")
{
    OpenYAMM::Game::GameSaveData save = minimalSave();
    OpenYAMM::Game::InventoryItem songbird;
    songbird.objectDescriptionId = 12526;
    songbird.identified = true;
    save.party.waitingGivenItems = {songbird};
    std::string error;
    const std::optional<OpenYAMM::Game::GameSaveData> restored = roundTrip(save, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK(restored->party.waitingGivenItems == save.party.waitingGivenItems);

    OpenYAMM::Game::Party party = {};
    party.restoreSnapshot(restored->party);
    REQUIRE_EQ(party.waitingGivenItems().size(), 1u);
    CHECK_EQ(party.waitingGivenItems()[0].objectDescriptionId, 12526u);
    CHECK_EQ(party.snapshot().waitingGivenItems.size(), 1u);

    OpenYAMM::Game::GameSaveData older = minimalSave();
    const size_t pouchesOffset = partyPouchesOffset(older);
    const std::filesystem::path path = makeTemporaryRoot("waiting_given").replace_extension(".oysav");
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(path, older, error));
    std::vector<uint8_t> bytes = readBytes(path);
    SaveIndoorResetCarryCuts::erase(older, bytes);
    // The items' kill counts (205) first; none lies before the pouches in this save.
    eraseItemImplantKills(bytes, older);
    // The waiting given items' empty count after the crafting, alchemy and quest pouches', and the loot pouch's (202).
    eraseEmptyCounts(bytes, pouchesOffset + 3 * sizeof(uint64_t), 2);
    eraseArcaneTimeStop(bytes, older);
    eraseImplantSocketsAndLavaWalk(bytes, older);
    const uint32_t previousVersion = 198;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);
    const auto loaded = OpenYAMM::Game::loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK_EQ(loaded->sourceSaveVersion, 198u);
    CHECK(loaded->party.waitingGivenItems.empty());
}

TEST_CASE("stock save format keeps actor profiles with the last outdoor map")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    save.party.lastOutdoorMapFileName = "7out02.odm";
    Character member;
    member.name = "Merge regression";
    BattleOrder upkeep;
    upkeep.spellName = "Heroism";
    upkeep.place = BattleOrderPlace::Outdoors;
    upkeep.renewBelowMinutes = 45;
    member.upkeepOrders.push_back(upkeep);
    save.playthroughId = "amber-profile-roundtrip";
    save.playthroughPlayedSeconds = 4321;
    save.party.members.push_back(member);
    save.hasOutdoorRuntimeState = true;
    OutdoorWorldRuntime::MapActorState outdoor;
    outdoor.actorProfile = "mm7.test_heroism_caster";
    save.outdoorWorld.mapActors.push_back(outdoor);
    save.hasIndoorSceneState = true;
    save.indoorScene.mapDeltaData = MapDeltaData{};
    MapDeltaActor indoor;
    indoor.actorProfile = "mm7.test_troll_geomancer";
    save.indoorScene.mapDeltaData->actors.push_back(indoor);
    std::string error;
    const auto loaded = roundTrip(save, error);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK_EQ(loaded->playthroughId, save.playthroughId);
    CHECK_EQ(loaded->playthroughPlayedSeconds, save.playthroughPlayedSeconds);
    CHECK_EQ(loaded->party.lastOutdoorMapFileName, "7out02.odm");
    REQUIRE_EQ(loaded->party.members.size(), 1u);
    CHECK(loaded->party.members[0].upkeepOrders == member.upkeepOrders);
    REQUIRE_EQ(loaded->outdoorWorld.mapActors.size(), 1u);
    CHECK_EQ(loaded->outdoorWorld.mapActors[0].actorProfile, "mm7.test_heroism_caster");
    REQUIRE(loaded->indoorScene.mapDeltaData.has_value());
    REQUIRE_EQ(loaded->indoorScene.mapDeltaData->actors.size(), 1u);
    CHECK_EQ(loaded->indoorScene.mapDeltaData->actors[0].actorProfile, "mm7.test_troll_geomancer");
}

TEST_CASE("save format 179 reads actor records without actor profile fields")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    save.party.lastOutdoorMapFileName = "7out01.odm";
    Character member;
    member.name = "Upstream";
    save.party.members.push_back(member);
    save.hasOutdoorRuntimeState = true;
    OutdoorWorldRuntime::MapActorState outdoor;
    outdoor.actorProfile.clear();
    save.outdoorWorld.mapActors.push_back(outdoor);
    save.hasIndoorSceneState = true;
    save.indoorScene.mapDeltaData = MapDeltaData{};
    MapDeltaActor indoor;
    indoor.actorProfile.clear();
    save.indoorScene.mapDeltaData->actors.push_back(indoor);
    const auto path = makeTemporaryRoot("upstream179").replace_extension(".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const auto loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error);
    CHECK_EQ(loaded->party.lastOutdoorMapFileName, "7out01.odm");
    REQUIRE_EQ(loaded->party.members.size(), 1u);
    REQUIRE_EQ(loaded->outdoorWorld.mapActors.size(), 1u);
    CHECK(loaded->outdoorWorld.mapActors[0].actorProfile.empty());
    REQUIRE(loaded->indoorScene.mapDeltaData.has_value());
    REQUIRE_EQ(loaded->indoorScene.mapDeltaData->actors.size(), 1u);
    CHECK(loaded->indoorScene.mapDeltaData->actors[0].actorProfile.empty());
}

TEST_CASE("stock save profile bindings preserve actor slots and unrelated script state")
{
    using namespace OpenYAMM::Game;
    GameSaveData save = minimalSave();
    save.hasOutdoorRuntimeState = true;
    save.outdoorWorld.eventRuntimeState.emplace();
    auto &vars = save.outdoorWorld.eventRuntimeState->namedMapVars;
    vars["Amber.Quest.Progress"] = 7;
    vars["OpenYAMM.ActorProfile/999/stale.profile"] = 59;
    OutdoorWorldRuntime::MapActorState actor;
    actor.monsterId = 59;
    actor.actorId = 100;
    actor.actorProfile = "mm7.troll_warrior";
    actor.currentHp = 0;
    save.outdoorWorld.mapActors.push_back(actor);
    actor.actorId = 101;
    actor.actorProfile = "mm7.plain_troll";
    actor.currentHp = 123;
    save.outdoorWorld.mapActors.push_back(actor);
    actor.actorId = 102;
    actor.actorProfile.clear();
    save.outdoorWorld.mapActors.push_back(actor);
    save.outdoorWorldStates["visited.odm"] = save.outdoorWorld;
    save.hasIndoorSceneState = true;
    save.indoorScene.mapDeltaData.emplace();
    MapDeltaActor indoor;
    indoor.monsterId = 59;
    indoor.actorProfile = "mm7.placed_troll";
    indoor.hp = 0;
    save.indoorScene.mapDeltaData->actors.push_back(indoor);
    save.indoorSceneStates["visited.blv"] = save.indoorScene;
    std::string error;
    const auto loaded = roundTrip(save, error);
    REQUIRE_MESSAGE(loaded, error);
    REQUIRE_EQ(loaded->outdoorWorld.mapActors.size(), 3u);
    CHECK_EQ(loaded->outdoorWorld.mapActors[0].actorProfile, "mm7.troll_warrior");
    CHECK_EQ(loaded->outdoorWorld.mapActors[0].currentHp, 0);
    CHECK_EQ(loaded->outdoorWorld.mapActors[1].actorProfile, "mm7.plain_troll");
    CHECK_EQ(loaded->outdoorWorld.mapActors[1].currentHp, 123);
    CHECK(loaded->outdoorWorld.mapActors[2].actorProfile.empty());
    CHECK_EQ(loaded->outdoorWorldStates.at("visited.odm").mapActors[0].actorProfile, "mm7.troll_warrior");
    REQUIRE(loaded->indoorScene.mapDeltaData);
    CHECK_EQ(loaded->indoorScene.mapDeltaData->actors[0].actorProfile, "mm7.placed_troll");
    CHECK_EQ(loaded->indoorScene.mapDeltaData->actors[0].hp, 0);
    CHECK_EQ(loaded->indoorSceneStates.at("visited.blv").mapDeltaData->actors[0].actorProfile,
        "mm7.placed_troll");
    REQUIRE(loaded->outdoorWorld.eventRuntimeState);
    const auto &loadedVars = loaded->outdoorWorld.eventRuntimeState->namedMapVars;
    CHECK(std::none_of(loadedVars.begin(), loadedVars.end(), [](const auto &entry)
    {
        return entry.first.starts_with("OpenYAMM.ActorProfile/");
    }));
    CHECK_EQ(loaded->outdoorWorld.eventRuntimeState->namedMapVars.at("Amber.Quest.Progress"), 7);
    CHECK_EQ(vars.size(), 2u); // Writing leaves the live event state untouched.
    CHECK_FALSE(save.indoorScene.eventRuntimeState);
    // A removed actor/profile must not inherit the previous save's metadata on the next write.
    GameSaveData next = *loaded;
    next.outdoorWorld.mapActors.erase(next.outdoorWorld.mapActors.begin());
    next.outdoorWorld.mapActors[0].actorProfile.clear();
    const auto reloaded = roundTrip(next, error);
    REQUIRE_MESSAGE(reloaded, error);
    REQUIRE_EQ(reloaded->outdoorWorld.mapActors.size(), 2u);
    CHECK(reloaded->outdoorWorld.mapActors[0].actorProfile.empty());
    CHECK(reloaded->outdoorWorld.mapActors[1].actorProfile.empty());
}

// eraseSoloRun gives back a save of the version before the solo run: it loads, with a hireling (a character outside
// the party's members) too.
TEST_CASE("saves before the solo run load as party games")
{
    for (int variant = 0; variant < 2; ++variant)
    {
        OpenYAMM::Game::GameSaveData save = minimalSave();
        if (variant == 1)
        {
            OpenYAMM::Game::Mm9PartyHireling hireling;
            hireling.character.name = "Hrolf";
            save.party.mm9Hirelings.push_back(hireling);
        }
        const std::filesystem::path path = makeTemporaryRoot("pre_solo").replace_extension(".oysav");
        std::string error;
        REQUIRE(OpenYAMM::Game::saveGameDataToPath(path, save, error));
        std::vector<uint8_t> bytes = readBytes(path);
        SaveIndoorResetCarryCuts::erase(save, bytes);
        eraseSoloRun(bytes, save);
        // Version 180: the last before the solo run (181) and its talents (182).
        const uint32_t previousVersion = 180;
        std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
        writeBytes(path, bytes);
        const auto restored = OpenYAMM::Game::loadGameDataFromPath(path, error);
        std::filesystem::remove(path);
        INFO("variant " << variant << " " << error);
        REQUIRE(restored.has_value());
        CHECK_FALSE(restored->ruleset.options.soloRun);
        CHECK_EQ(restored->party.mm9Hirelings.size(), size_t(variant));
    }
}
