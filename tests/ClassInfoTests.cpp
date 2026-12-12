#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/party/SkillData.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassTraits.h"
#include "game/ui/GameplayClassInfoHeader.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/UiLayoutManager.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

// The class info of the user's request of 2026-12-11 (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, "Class info"):
// the layer classes' traits with their numbers from the rule tables, per ruleset, and where the character screen's
// class view opens.
namespace
{
using namespace OpenYAMM::Game;

struct LoadedTables
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    GameDataLoader loader;
};

std::unique_ptr<LoadedTables> loadTables(const std::string &rulesetId)
{
    std::unique_ptr<LoadedTables> tables = std::make_unique<LoadedTables>();
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(tables->assetFileSystem.initialize(
        sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm8"));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(tables->assetFileSystem, rulesets, error), error);
    const auto ruleset = std::find_if(rulesets.begin(), rulesets.end(),
        [&rulesetId](const RulesetDefinition &definition) { return definition.id == rulesetId; });
    REQUIRE(ruleset != rulesets.end());
    tables->loader.setActiveRuleset(*ruleset);
    const bool loaded = tables->loader.loadCommonForGameplay(tables->assetFileSystem);
    // setActiveRuleset sets the skill names process-wide: Standard's go back for the tests that run later.
    setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    REQUIRE(loaded);
    return tables;
}

// One line a trait, marked by its kind: "+ " a bonus, "- " a malus, "= " a rule.
std::string joined(const std::vector<ClassTraitLine> &lines)
{
    std::string text;

    for (const ClassTraitLine &line : lines)
    {
        const char *pMark = line.kind == ClassTraitKind::Bonus ? "+ " : line.kind == ClassTraitKind::Malus ? "- " : "= ";
        text += pMark + line.text + "\n";
    }

    return text;
}

bool has(const std::string &text, const std::string &part)
{
    return text.find(part) != std::string::npos;
}

// Every line filled: no brace left of a placeholder.
void checkFilled(const std::vector<ClassTraitLine> &lines)
{
    for (const ClassTraitLine &line : lines)
    {
        INFO(line.text);
        CHECK(line.text.find('{') == std::string::npos);
        CHECK(line.text.find('}') == std::string::npos);
    }
}

std::string argument(uint32_t classKind, const std::string &name)
{
    for (const OpenYAMM::Engine::TextArgument &value : ClassTraits::arguments(classKind))
    {
        if (value.name == name)
        {
            return value.value;
        }
    }

    return "(none)";
}
}

TEST_CASE("class traits under Standard: the layers' lines with the rule tables' numbers")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);

    // Every step of a line shows its traits; base classes have none.
    const std::string barbarian = joined(ClassTraits::lines("Barbarian"));
    CHECK_EQ(ClassTraits::lines("Chieftain"), ClassTraits::lines("Barbarian"));
    CHECK(ClassTraits::lines("Knight").empty());
    CHECK(ClassTraits::lines("Sorcerer").empty());
    CHECK(ClassTraits::lines("NoSuchClass").empty());

    for (const char *pClass : {"Barbarian", "Jarl", "Marksman", "Summoner"})
    {
        INFO(pClass);
        const std::vector<ClassTraitLine> lines = ClassTraits::lines(pClass);
        CHECK(lines.size() >= 4);
        checkFilled(lines);
    }

    // The bar's numbers (class_resources.yml): Enrage at most +20 % (the user), within the 60 % cap; 1.5 times as fast
    // below 50 % health.
    CHECK(has(barbarian, "+ Spending Rage enrages for "));
    CHECK(has(barbarian, " seconds: blows deal up to +20% damage, more the more Rage is spent (+"));
    CHECK_FALSE(has(barbarian, "per point of Rage"));
    CHECK(has(barbarian,
        "= Rage fills with blows landed and hits taken, the off hand half as much; 1.5× as fast below 50% health."));
    CHECK(has(barbarian, "- No magic and no spell points."));
    // The weapon rules (class_weapons.yml): 0.74 of a two-hander's damage, 5 % slower.
    CHECK(has(barbarian,
        "+ A two-handed sword, axe or mace in each hand: both strike every swing for 74% damage each, recovering 5%"));
    CHECK_FALSE(has(barbarian, "Solo run"));
    CHECK(has(barbarian, "- Never a shield."));
    CHECK_FALSE(has(barbarian, "Sword points"));

    const std::string jarl = joined(ClassTraits::lines("Warlord"));
    CHECK(has(jarl, "= Runic Power fills only with mace blows that deal damage, the off hand half as much; a killing "
                    "blow fills it 2× as much. Hits taken give none."));
    CHECK(has(jarl, "bosses 50% as far"));
    CHECK(has(jarl, "+ Critical blows interrupt a monster's attack, once per 6 s each"));
    CHECK(has(jarl, "- Two maces stun with one roll"));
    CHECK_FALSE(has(jarl, "paralyse"));

    const std::string marksman = joined(ClassTraits::lines("Deadeye"));
    CHECK(has(marksman, "+ Precision: +15% damage"));
    CHECK(has(marksman, "adds 20% of its damage as fire, air, water or earth"));
    CHECK(has(marksman, "- No magic: scrolls work, wands do not."));
    CHECK_FALSE(has(marksman, "Mana Shield"));
    CHECK_FALSE(has(marksman, "Blasters train"));

    const std::string summoner = joined(ClassTraits::lines("Archsummoner"));
    CHECK(has(summoner, "+ A summon costs its spell points once"));
    CHECK_FALSE(has(summoner, "reserved"));

    // A placeholder a class does not fill is named (the loader refuses such a trait); the Marksman has no bar.
    CHECK_EQ(ClassTraits::unknownPlaceholders(22, "{bar} and {pair_share} and {precision}"),
        std::vector<std::string>{"precision"});
    CHECK_EQ(ClassTraits::unknownPlaceholders(24, "{bar}"), std::vector<std::string>{"bar"});
    CHECK(ClassTraits::unknownPlaceholders(24, "{precision} {infusion} {infusion_elements}").empty());
    // The MAW blaster rule is the layer's data under both rulesets; only MAW's traits name it.
    CHECK_EQ(argument(24, "blaster_divisor"), "1.7");
}

TEST_CASE("class traits under MAW: MAW's own lines, the same numbers")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(MawRulesetId);

    for (const char *pClass : {"Barbarian", "Jarl", "Marksman", "Summoner"})
    {
        INFO(pClass);
        checkFilled(ClassTraits::lines(pClass));
    }

    const std::string barbarian = joined(ClassTraits::lines("Warmonger"));
    CHECK(has(barbarian, "blows deal up to +20% damage"));
    CHECK(has(barbarian, "= Solo run: the Arms path fills Rage and its talents spend it; Terrify (Novice) and "
                         "Whirlwind (Master) replace Cleave and Frenzy."));
    CHECK(has(barbarian, "- Never a shield."));
    CHECK_FALSE(has(barbarian, "Sword points"));

    const std::string jarl = joined(ClassTraits::lines("Jarl"));
    CHECK(has(jarl, "with paralysis's diminishing returns"));
    CHECK(has(jarl, "paralyse with one roll"));
    CHECK_FALSE(has(jarl, "at most once every"));
    CHECK_FALSE(has(jarl, "stun with one roll"));

    const std::string marksman = joined(ClassTraits::lines("Sharpshooter"));
    CHECK(has(marksman, "- No magic but Mana Shield"));
    CHECK(has(marksman, "+ Blasters train with Bow and shoot as a bow of the same power, 1.7× as fast from Master"));
    CHECK_FALSE(has(marksman, "No magic: scrolls work"));

    const std::string summoner = joined(ClassTraits::lines("Summoner"));
    CHECK(has(summoner, "- A pet keeps its spell points reserved"));
    CHECK_FALSE(has(summoner, "costs its spell points once"));
}

TEST_CASE("class traits take their numbers from the bound tables")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    CHECK_EQ(argument(22, "bar_enrage_max"), "20");

    // A calibrated bar: Enrage at most 30 % for 6 s, half of it for 50 points: 20 % for a full bar.
    std::string error;
    const std::optional<ClassResourceTable> calibrated = ClassResourceTable::parse(R"(
resources:
  - id: rage
    name: Rage
    description: test
    class_kinds: [22]
    colors: ["#f07a66", "#c23a2e", "#6a1a16"]
    maximum: 100
    damage_cap_percent: 60
    enrage: {max_percent: 30, half_at: 50, seconds: 6, stacks: true}
)", error);
    REQUIRE_MESSAGE(calibrated, error);
    const ClassResourceTable *pShipped = &classResourceTable();
    bindClassResourceTable(&*calibrated);
    CHECK_EQ(argument(22, "bar_enrage_max"), "30");
    CHECK_EQ(argument(22, "bar_enrage_seconds"), "6");
    CHECK_EQ(argument(22, "bar_enrage_full"), "20");
    const std::string barbarian = joined(ClassTraits::lines("Barbarian"));
    CHECK(has(barbarian, "Spending Rage enrages for 6 seconds: blows deal up to +30% damage"));
    CHECK(has(barbarian, "(+20% for a full bar)"));
    bindClassResourceTable(pShipped);
}

TEST_CASE("the class view opens with the right button held on a character page's name and class")
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/ui/gameplay/character.yml");
    std::ostringstream text;
    text << input.rdbuf();
    UiLayoutManager layouts;
    REQUIRE(layouts.loadLayoutText("character.yml", text.str()));
    constexpr int Width = 1920;
    constexpr int Height = 1080;
    const std::unordered_map<std::string, float> none;
    const GameplayClassInfoHeader::Resolve resolve = [&](const std::string &id)
    {
        return GameplayHudCommon::resolveHudLayoutElement(layouts, none, none, {}, id, Width, Height, 0, 0);
    };
    using Page = GameplayUiController::CharacterPage;

    for (const Page page : {Page::Stats, Page::Skills, Page::Awards})
    {
        const std::optional<GameplayResolvedHudLayoutElement> header = GameplayClassInfoHeader::rect(page, resolve);
        REQUIRE(header);
        CHECK(header->width > 0);
        const float x = header->x + header->width * 0.75f;
        const float y = header->y + header->height / 2;
        // Held on it: shown; the button up, or the pointer off it: not.
        CHECK(GameplayClassInfoHeader::showsClassView(page, true, x, y, resolve));
        CHECK(GameplayClassInfoHeader::showsClassView(page, true, header->x + 1, y, resolve));
        CHECK_FALSE(GameplayClassInfoHeader::showsClassView(page, false, x, y, resolve));
        CHECK_FALSE(GameplayClassInfoHeader::showsClassView(page, true, x, header->y + header->height + 40, resolve));
    }

    // The inventory has no header; a stat row is not the header.
    CHECK_FALSE(GameplayClassInfoHeader::rect(Page::Inventory, resolve));
    const std::optional<GameplayResolvedHudLayoutElement> statRow = resolve("CharacterStatArmorClassLabel");
    REQUIRE(statRow);
    CHECK_FALSE(GameplayClassInfoHeader::showsClassView(Page::Stats, true, statRow->x + statRow->width / 2,
        statRow->y + statRow->height / 2, resolve));
}
