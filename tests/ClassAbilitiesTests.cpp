#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/maps/SaveGame.h"
#include "game/party/BattleOrders.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/CrowdControlDiminishing.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/CombatRules.h"
#include "game/rules/SoloTalents.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSoloTalents.h"
#include "game/ui/SpellbookUiLayout.h"
#include "tests/PartySpellTestHarness.h"

#include <algorithm>
#include <filesystem>
#include <memory>
#include <string>
#include <vector>

// The class ability pages (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 3): the Barbarian's Fury and the
// Jarl's Runes, read from the advanced_classes layer's class_abilities.yml and spell rows 155-162.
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
    setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    REQUIRE(loaded);
    return tables;
}

Character member(const std::string &className, const std::string &skill, uint32_t level, SkillMastery mastery)
{
    Character character;
    character.name = className;
    character.className = className;
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;

    if (!skill.empty())
    {
        character.skills[skill] = {skill, level, mastery};
    }

    return character;
}

constexpr uint32_t Cleave = spellIdValue(SpellId::FuryCleave);
constexpr uint32_t SecondWind = spellIdValue(SpellId::FurySecondWind);
constexpr uint32_t Frenzy = spellIdValue(SpellId::FuryFrenzy);
constexpr uint32_t ThunderRune = spellIdValue(SpellId::RunesThunderRune);
constexpr uint32_t ThunderBolt = spellIdValue(SpellId::RunesThunderBolt);
constexpr uint32_t Thunderclap = spellIdValue(SpellId::RunesThunderclap);
constexpr uint32_t Terrify = spellIdValue(SpellId::FuryTerrify);
constexpr uint32_t Whirlwind = spellIdValue(SpellId::FuryWhirlwind);

// Binds the rules Character::knowsSpell reads for the scope (a MAW solo run's, a party's), then the default again.
struct BoundRules
{
    explicit BoundRules(const GameRules &rules)
    {
        bindGameRules(&rules);
    }

    ~BoundRules()
    {
        bindGameRules(nullptr);
    }
};
}

TEST_CASE("the class ability pages: spell rows 155-160, the Fury and Runes schools, known by mastery")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const SpellTable &spells = tables->loader.getSpellTable();

    const std::vector<std::pair<uint32_t, std::string>> names = {{Cleave, "Cleave"}, {SecondWind, "Second Wind"},
        {Frenzy, "Frenzy"}, {ThunderRune, "Thunder Rune"}, {ThunderBolt, "Thunder Bolt"}, {Thunderclap, "Thunderclap"}};

    for (const auto &[spellId, name] : names)
    {
        CAPTURE(spellId);
        const SpellEntry *pSpell = spells.findById(int(spellId));
        REQUIRE(pSpell != nullptr);
        CHECK_EQ(pSpell->name, name);
        CHECK(isClassAbilitySpell(spellId));
        REQUIRE(classAbility(spellId) != nullptr);
        CHECK_EQ(resolveMagicSkillName(spellId), spellId <= Frenzy ? "Fury" : "Runes");
    }

    CHECK_FALSE(isClassAbilitySpell(154));
    CHECK_FALSE(isClassAbilitySpell(163));
    CHECK_EQ(spellIdRangeForMagicSkill("Fury"), std::pair<uint32_t, uint32_t>{155, 157});
    CHECK_EQ(spellIdRangeForMagicSkill("Runes"), std::pair<uint32_t, uint32_t>{158, 160});
    CHECK_EQ(classAbilitySpellMastery(Cleave), SkillMastery::Normal);
    CHECK_EQ(classAbilitySpellMastery(SecondWind), SkillMastery::Expert);
    CHECK_EQ(classAbilitySpellMastery(Frenzy), SkillMastery::Master);
    CHECK_EQ(classAbilitySpellMastery(ThunderRune), SkillMastery::Normal);
    CHECK_EQ(classAbilitySpellMastery(ThunderBolt), SkillMastery::Expert);
    CHECK_EQ(classAbilitySpellMastery(Thunderclap), SkillMastery::Master);

    // Known by the page's mastery, one ability a step; Grandmaster adds none. No SP cost.
    Character barbarian = member("Chieftain", "Fury", 4, SkillMastery::Normal);
    CHECK(barbarian.knowsSpell(Cleave));
    CHECK_FALSE(barbarian.knowsSpell(SecondWind));
    barbarian.skills["Fury"].mastery = SkillMastery::Expert;
    CHECK(barbarian.knowsSpell(SecondWind));
    CHECK_FALSE(barbarian.knowsSpell(Frenzy));
    barbarian.skills["Fury"].mastery = SkillMastery::Grandmaster;
    CHECK(barbarian.knowsSpell(Frenzy));
    CHECK_FALSE(barbarian.knowsSpell(ThunderRune));
    CHECK_EQ(PartySpellSystem::manaCost(Party{}, barbarian, spells, Cleave), std::optional<uint32_t>(0u));
}

TEST_CASE("class abilities: costs, cooldowns and shares per point with their caps, and the Grandmaster step")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);

    SUBCASE("Cleave: 15 rage, 10 s, three blows, two more monsters; (32 + 0.25 s) %, at most 55 %; GM three")
    {
        Character barbarian = member("Chieftain", "Fury", 20, SkillMastery::Master);
        CHECK_EQ(ClassAbilities::barNeeded(barbarian, Cleave), doctest::Approx(15.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Cleave), doctest::Approx(10.0f));
        ClassResources::set(barbarian, 14.0f);
        CHECK(ClassAbilities::castRefusal(barbarian, Cleave, "Cleave").has_value());
        ClassResources::set(barbarian, 40.0f);
        CHECK_FALSE(ClassAbilities::castRefusal(barbarian, Cleave, "Cleave").has_value());
        CHECK_EQ(ClassAbilities::spend(barbarian, Cleave), doctest::Approx(15.0f));
        CHECK_EQ(barbarian.classResource, doctest::Approx(25.0f));
        ClassAbilities::start(barbarian, Cleave, 15.0f);
        CHECK_EQ(barbarian.classAbilities.cleaveBlows, 3);
        CHECK_EQ(ClassAbilities::cleaveShare(barbarian), doctest::Approx(0.37f));
        CHECK_EQ(ClassAbilities::cleaveTargets(barbarian), 2);
        // While its blows last, another Cleave is refused.
        CHECK(ClassAbilities::castRefusal(barbarian, Cleave, "Cleave").has_value());
        barbarian.skills["Fury"].level = 200;
        CHECK_EQ(ClassAbilities::cleaveShare(barbarian), doctest::Approx(0.55f));
        barbarian.skills["Fury"].mastery = SkillMastery::Grandmaster;
        CHECK_EQ(ClassAbilities::cleaveTargets(barbarian), 3);
        CHECK_EQ(ClassAbilities::cleaveShare(barbarian), doctest::Approx(0.55f));

        for (int blow = 0; blow < 3; ++blow)
        {
            ClassAbilities::cleaveBlowUsed(barbarian);
        }

        CHECK_EQ(ClassAbilities::cleaveTargets(barbarian), 0);
        CHECK_FALSE(ClassAbilities::effectRunning(barbarian, Cleave));
    }

    SUBCASE("Second Wind: the whole bar, at least 30; 0.3 % HP a point; 30 - 0.1 s s, at least 20; GM 20 and 15")
    {
        Character barbarian = member("Chieftain", "Fury", 10, SkillMastery::Expert);
        CHECK_EQ(ClassAbilities::barNeeded(barbarian, SecondWind), doctest::Approx(30.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, SecondWind), doctest::Approx(29.0f));
        barbarian.skills["Fury"].level = 150;
        CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, SecondWind), doctest::Approx(20.0f));
        ClassResources::set(barbarian, 80.0f);
        CHECK_EQ(ClassAbilities::barSpent(barbarian, SecondWind), doctest::Approx(80.0f));
        CHECK_EQ(ClassAbilities::secondWindHeal(barbarian, SecondWind, 80.0f, 200), 48);
        CHECK_EQ(ClassAbilities::secondWindHeal(barbarian, SecondWind, 100.0f, 200), 60);
        ClassResources::set(barbarian, 25.0f);
        CHECK(ClassAbilities::castRefusal(barbarian, SecondWind, "Second Wind").has_value());

        barbarian.skills["Fury"].mastery = SkillMastery::Grandmaster;
        CHECK_EQ(ClassAbilities::barNeeded(barbarian, SecondWind), doctest::Approx(20.0f));
        CHECK_FALSE(ClassAbilities::castRefusal(barbarian, SecondWind, "Second Wind").has_value());
        CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, SecondWind), doctest::Approx(15.0f));
        // The heal per point stays.
        CHECK_EQ(ClassAbilities::secondWindHeal(barbarian, SecondWind, 100.0f, 200), 60);

        // At full health it is refused (its heal would be lost with the bar); hurt, it is not; other abilities never.
        barbarian.health = 200;
        CHECK(ClassAbilities::healthRefusal(barbarian, SecondWind, 200).has_value());
        barbarian.health = 199;
        CHECK_FALSE(ClassAbilities::healthRefusal(barbarian, SecondWind, 200).has_value());
        barbarian.health = 200;
        CHECK_FALSE(ClassAbilities::healthRefusal(barbarian, Cleave, 200).has_value());
    }

    SUBCASE("Thunder Rune: 35 Runic Power, 15 s, 10 s, its share with its cap, GM 28 and 12 s; Thunder Bolt")
    {
        Character jarl = member("Warlord", "Runes", 20, SkillMastery::Master);
        CHECK_EQ(ClassAbilities::barNeeded(jarl, ThunderRune), doctest::Approx(35.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, ThunderRune), doctest::Approx(15.0f));
        ClassResources::set(jarl, 70.0f);
        ClassAbilities::spend(jarl, ThunderRune);
        ClassAbilities::start(jarl, ThunderRune, 35.0f);
        CHECK_EQ(jarl.classAbilities.thunderRuneSeconds, doctest::Approx(10.0f));
        CHECK_EQ(ClassAbilities::thunderRuneShare(jarl), doctest::Approx(0.30f));
        CHECK_EQ(ClassAbilities::thunderRuneRadius(jarl), doctest::Approx(512.0f));
        // A lone target: the struck monster itself, for the jump's share (phase 7's rulings).
        CHECK_EQ(ClassAbilities::thunderRuneLoneShare(jarl), doctest::Approx(0.30f));
        jarl.skills["Runes"].level = 100;
        CHECK_EQ(ClassAbilities::thunderRuneShare(jarl), doctest::Approx(0.40f));
        CHECK_EQ(ClassAbilities::thunderRuneLoneShare(jarl), doctest::Approx(0.40f));
        CHECK(ClassAbilities::castRefusal(jarl, ThunderRune, "Thunder Rune").has_value());
        ClassAbilities::advance(jarl, 10.0f);
        CHECK_EQ(ClassAbilities::thunderRuneShare(jarl), doctest::Approx(0.0f));
        CHECK_EQ(ClassAbilities::thunderRuneLoneShare(jarl), doctest::Approx(0.0f));

        // The three Runes casts recover in a third of the melee recovery; the Fury page keeps its rows'.
        for (const uint32_t spellId : {ThunderRune, ThunderBolt, Thunderclap})
        {
            CHECK_EQ(ClassAbilities::meleeRecoveryDivisor(jarl, spellId), doctest::Approx(3.0f));
        }

        CHECK_EQ(ClassAbilities::meleeRecoveryDivisor(member("Chieftain", "Fury", 20, SkillMastery::Master), Cleave),
            doctest::Approx(0.0f));

        jarl.skills["Runes"].mastery = SkillMastery::Grandmaster;
        CHECK_EQ(ClassAbilities::barNeeded(jarl, ThunderRune), doctest::Approx(28.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, ThunderRune), doctest::Approx(12.0f));

        // Thunder Bolt: 10 Runic Power (15 before phase 7), 6 s (5 at Grandmaster), reach 1536, (100 + s) % of a
        // blow at most 150 %, a 1 s stun; the reach is its own (no other ability has one).
        CHECK_EQ(ClassAbilities::barNeeded(jarl, ThunderBolt), doctest::Approx(10.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, ThunderBolt), doctest::Approx(5.0f));
        jarl.skills["Runes"] = {"Runes", 20, SkillMastery::Expert};
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, ThunderBolt), doctest::Approx(6.0f));
        CHECK_EQ(ClassAbilities::targetRange(jarl, ThunderBolt), doctest::Approx(1536.0f));
        CHECK_EQ(ClassAbilities::targetRange(jarl, ThunderRune), doctest::Approx(0.0f));
        CHECK_EQ(ClassAbilities::thunderBoltShare(jarl), doctest::Approx(1.2f));
        CHECK_EQ(ClassAbilities::thunderBoltStunSeconds(jarl), doctest::Approx(1.0f));
        jarl.skills["Runes"].level = 100;
        CHECK_EQ(ClassAbilities::thunderBoltShare(jarl), doctest::Approx(1.5f));
        ClassResources::set(jarl, 9.0f);
        CHECK(ClassAbilities::castRefusal(jarl, ThunderBolt, "Thunder Bolt").has_value());
        ClassResources::set(jarl, 10.0f);
        CHECK_FALSE(ClassAbilities::castRefusal(jarl, ThunderBolt, "Thunder Bolt").has_value());
    }

    SUBCASE("Thunderclap: 40 Runic Power; 15 - 0.1 s s, at least 10; the cone 90 degrees, GM 120")
    {
        Character jarl = member("Warlord", "Runes", 20, SkillMastery::Master);
        CHECK_EQ(ClassAbilities::barNeeded(jarl, Thunderclap), doctest::Approx(40.0f));
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, Thunderclap), doctest::Approx(13.0f));
        ClassResources::set(jarl, 39.0f);
        CHECK(ClassAbilities::castRefusal(jarl, Thunderclap, "Thunderclap").has_value());
        ClassResources::set(jarl, 40.0f);
        CHECK_FALSE(ClassAbilities::castRefusal(jarl, Thunderclap, "Thunderclap").has_value());
        // It spends its cost, not the bar.
        ClassResources::set(jarl, 92.0f);
        CHECK_EQ(ClassAbilities::spend(jarl, Thunderclap), doctest::Approx(40.0f));
        CHECK_EQ(ClassResources::amount(jarl), doctest::Approx(52.0f));
        const ClassAbilityNumbers *pNumbers = ClassAbilities::numbersFor(jarl, Thunderclap);
        REQUIRE(pNumbers != nullptr);
        CHECK_EQ(pNumbers->coneDegrees, doctest::Approx(90.0f));
        CHECK_EQ(pNumbers->stunSeconds, doctest::Approx(1.5f));
        jarl.skills["Runes"] = {"Runes", 80, SkillMastery::Grandmaster};
        CHECK_EQ(ClassAbilities::cooldownSeconds(jarl, Thunderclap), doctest::Approx(10.0f));
        CHECK_EQ(ClassAbilities::numbersFor(jarl, Thunderclap)->coneDegrees, doctest::Approx(120.0f));
    }

    SUBCASE("the cost the interface shows beside the bar's name: points, a whole bar's range, a full bar")
    {
        Character barbarian = member("Chieftain", "Fury", 10, SkillMastery::Master);
        CHECK_EQ(ClassAbilities::costText(barbarian, Cleave), "15");
        CHECK_EQ(ClassAbilities::costText(barbarian, SecondWind), "30-100");
        CHECK_EQ(ClassAbilities::costText(barbarian, Frenzy), "20-100");
        barbarian.skills["Fury"].mastery = SkillMastery::Grandmaster;
        CHECK_EQ(ClassAbilities::costText(barbarian, SecondWind), "20-100");
        Character jarl = member("Warlord", "Runes", 10, SkillMastery::Master);
        CHECK_EQ(ClassAbilities::costText(jarl, ThunderRune), "35");
        CHECK_EQ(ClassAbilities::costText(jarl, ThunderBolt), "10");
        CHECK_EQ(ClassAbilities::costText(jarl, Thunderclap), "40");
        CHECK_EQ(ClassAbilities::costText(jarl, spellIdValue(SpellId::FireBolt)), "");
    }
}

TEST_CASE("Frenzy: the bar is its timer and drains over it, the whole bar spent enrages him, kills add up to 5 s")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    Character barbarian = member("Chieftain", "Fury", 20, SkillMastery::Master);
    ClassResources::set(barbarian, 15.0f);
    CHECK(ClassAbilities::castRefusal(barbarian, Frenzy, "Frenzy").has_value());
    ClassResources::set(barbarian, 100.0f);
    // A full bar held gives nothing (Enrage, the user, 2026-12-12).
    const double before = ClassResources::blowDamageScale(barbarian);
    const ClassResourceDefinition &rage = *classResourceOf(barbarian);
    const double enraged = ClassResources::enragePercentFor(rage, 100.0f);
    const float spent = ClassAbilities::spend(barbarian, Frenzy);
    CHECK_EQ(spent, doctest::Approx(100.0f));
    ClassAbilities::start(barbarian, Frenzy, spent);
    // (100 / 10) x (1 + 0.01 x 20) = 12 s; the bar stays full, then drains with the time.
    CHECK_EQ(barbarian.classAbilities.frenzySeconds, doctest::Approx(12.0f));
    CHECK_EQ(barbarian.classResource, doctest::Approx(100.0f));
    CHECK(ClassAbilities::frenzyRunning(barbarian));
    // Frenzy's 30 % adds to the Enrage of the whole bar spent, inside the +60 % cap; its cooldown is 25 s.
    CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0 + (enraged + 30.0) / 100.0));
    CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Frenzy), doctest::Approx(25.0f));
    CHECK_EQ(before, doctest::Approx(1.0));
    CHECK_EQ(ClassAbilities::frenzyRecoveryScale(barbarian), doctest::Approx(1.0f / 1.3f));

    ClassAbilities::advance(barbarian, 6.0f);
    CHECK_EQ(barbarian.classResource, doctest::Approx(50.0f));
    // The draining bar gives nothing; Enrage runs out on its own time.
    const double still = 6.0f < rage.enrageSeconds ? enraged : 0.0;
    CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0 + (still + 30.0) / 100.0));
    // Nothing fills the bar or spends it while it is the timer.
    ClassResources::killed(barbarian);
    CHECK_EQ(barbarian.classAbilities.frenzySeconds, doctest::Approx(7.0f));
    CHECK(ClassAbilities::castRefusal(barbarian, Cleave, "Cleave").has_value());

    for (int kill = 0; kill < 8; ++kill)
    {
        ClassAbilities::killed(barbarian);
    }

    // At most 5 s from kills.
    CHECK_EQ(barbarian.classAbilities.frenzySeconds, doctest::Approx(11.0f));
    CHECK_EQ(barbarian.classAbilities.frenzyKillSeconds, doctest::Approx(5.0f));
    ClassAbilities::advance(barbarian, 20.0f);
    CHECK_FALSE(ClassAbilities::frenzyRunning(barbarian));
    CHECK_EQ(barbarian.classResource, doctest::Approx(0.0f));
    CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0));

    // The skill's factor stops at x 1.5; the Grandmaster cooldown is 20 s.
    barbarian.skills["Fury"] = {"Fury", 90, SkillMastery::Grandmaster};
    ClassResources::set(barbarian, 100.0f);
    ClassAbilities::start(barbarian, Frenzy, ClassAbilities::spend(barbarian, Frenzy));
    CHECK_EQ(barbarian.classAbilities.frenzySeconds, doctest::Approx(15.0f));
    CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Frenzy), doctest::Approx(20.0f));
}

TEST_CASE("Fury, Runes and Summoning gain mastery at the ruleset's levels up to the class cap")
{
    SUBCASE("Standard: 4, 7 and 10")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
        const ClassSkillTable *pSkills = &tables->loader.getClassSkillTable();
        const SkillRules &rules = standardGameRules().skills;

        Character chieftain = member("Chieftain", "Fury", 3, SkillMastery::Normal);
        CHECK(ClassAbilities::grantMasteries(chieftain, rules, pSkills).empty());
        chieftain.skills["Fury"].level = 4;
        CHECK_FALSE(ClassAbilities::grantMasteries(chieftain, rules, pSkills).empty());
        CHECK_EQ(chieftain.skills["Fury"].mastery, SkillMastery::Expert);
        chieftain.skills["Fury"].level = 10;
        ClassAbilities::grantMasteries(chieftain, rules, pSkills);
        CHECK_EQ(chieftain.skills["Fury"].mastery, SkillMastery::Grandmaster);

        // The class step's cap: Barbarian Novice, Warmonger Expert; Jarl Novice, Thane Expert.
        Character barbarian = member("Barbarian", "Fury", 10, SkillMastery::Normal);
        CHECK(ClassAbilities::grantMasteries(barbarian, rules, pSkills).empty());
        CHECK_EQ(barbarian.skills["Fury"].mastery, SkillMastery::Normal);
        Character warmonger = member("Warmonger", "Fury", 10, SkillMastery::Normal);
        ClassAbilities::grantMasteries(warmonger, rules, pSkills);
        CHECK_EQ(warmonger.skills["Fury"].mastery, SkillMastery::Expert);
        Character thane = member("Thane", "Runes", 8, SkillMastery::Normal);
        ClassAbilities::grantMasteries(thane, rules, pSkills);
        CHECK_EQ(thane.skills["Runes"].mastery, SkillMastery::Expert);
        Character warlord = member("Warlord", "Runes", 8, SkillMastery::Normal);
        ClassAbilities::grantMasteries(warlord, rules, pSkills);
        CHECK_EQ(warlord.skills["Runes"].mastery, SkillMastery::Master);

        // Never lowers a mastery; other skills are untouched.
        Character knight = member("Knight", "Sword", 10, SkillMastery::Normal);
        CHECK(ClassAbilities::grantMasteries(knight, rules, pSkills).empty());
        CHECK_EQ(knight.skills["Sword"].mastery, SkillMastery::Normal);

        // The trainer finder lists automatic masteries without a teacher.
        const auto ladders = rules.teacherlessMasteryLadders();
        for (const char *pSkill : {"Fury", "Runes", "Summoning"})
        {
            const auto found = std::find_if(ladders.begin(), ladders.end(),
                [pSkill](const auto &ladder) { return ladder.first == pSkill; });
            REQUIRE(found != ladders.end());
            CHECK_EQ(found->second, std::array<uint32_t, 3>{4, 7, 10});
        }
    }

    SUBCASE("MAW: the run's mode's levels")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables("maw");
        const ClassSkillTable *pSkills = &tables->loader.getClassSkillTable();

        struct Mode
        {
            RulesetProgression progression;
            RulesetChallengeMode challenge;
            std::array<uint32_t, 3> levels;
        };

        const std::vector<Mode> modes = {
            {RulesetProgression::Free, RulesetChallengeMode::None, {4, 7, 10}},
            {RulesetProgression::Horizontal, RulesetChallengeMode::None, {6, 12, 20}},
            {RulesetProgression::Horizontal, RulesetChallengeMode::Austerity, {4, 7, 10}},
            {RulesetProgression::Free, RulesetChallengeMode::Doom, {6, 12, 20}},
            {RulesetProgression::Free, RulesetChallengeMode::RoadToInsanity, {8, 16, 25}},
            {RulesetProgression::Free, RulesetChallengeMode::BeyondMadness, {10, 24, 40}},
        };

        for (const Mode &mode : modes)
        {
            RulesetOptions options;
            options.progression = mode.progression;
            options.challengeMode = mode.challenge;
            MawRules maw(options, MawMapLevels{});
            const SkillRules &rules = maw.gameRules().skills;
            CAPTURE(int(mode.challenge));
            CAPTURE(int(mode.progression));

            for (const auto &[pSkill, pClass] : {std::pair{"Fury", "Chieftain"}, std::pair{"Runes", "Warlord"},
                     std::pair{"Summoning", "Archsummoner"}})
            {
                CAPTURE(pSkill);
                const std::array<SkillMastery, 3> steps = {
                    SkillMastery::Expert, SkillMastery::Master, SkillMastery::Grandmaster};

                for (size_t step = 0; step < steps.size(); ++step)
                {
                    CHECK_EQ(rules.masteryRequiredLevel(pSkill, steps[step]), mode.levels[step]);
                    Character below = member(pClass, pSkill, mode.levels[step] - 1, SkillMastery::Normal);
                    ClassAbilities::grantMasteries(below, rules, pSkills);
                    CHECK_LT(below.skills[pSkill].mastery, steps[step]);
                    Character reached = member(pClass, pSkill, mode.levels[step], SkillMastery::Normal);
                    ClassAbilities::grantMasteries(reached, rules, pSkills);
                    CHECK_EQ(reached.skills[pSkill].mastery, steps[step]);
                }

                const auto ladders = rules.teacherlessMasteryLadders();
                const auto ladder = std::find_if(ladders.begin(), ladders.end(),
                    [pSkill](const auto &entry) { return entry.first == pSkill; });
                REQUIRE(ladder != ladders.end());
                CHECK_EQ(ladder->second, mode.levels);
            }

            // Still the step's cap: a Warmonger stops at Expert.
            Character warmonger = member("Warmonger", "Fury", 40, SkillMastery::Normal);
            ClassAbilities::grantMasteries(warmonger, rules, pSkills);
            CHECK_EQ(warmonger.skills["Fury"].mastery, SkillMastery::Expert);
        }
    }
}

TEST_CASE("no default battle orders: a Barbarian or Jarl starts with none, and a mastery adds none (user, 2026-12-12)")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ClassSkillTable *pSkills = &tables->loader.getClassSkillTable();
    const SkillRules &rules = standardGameRules().skills;

    Character barbarian = member("Chieftain", "Fury", 7, SkillMastery::Normal);
    const std::string status = ClassAbilities::grantMasteries(barbarian, rules, pSkills);
    CHECK_EQ(barbarian.skills["Fury"].mastery, SkillMastery::Master);
    CHECK_EQ(status.find("battle orders"), std::string::npos);
    CHECK(barbarian.battleOrders.empty());

    Character warlord = member("Warlord", "Runes", 10, SkillMastery::Normal);
    ClassAbilities::grantMasteries(warlord, rules, pSkills);
    CHECK(warlord.battleOrders.empty());
}

TEST_CASE("the battle orders and the upkeep list pass over a spell on cooldown, a running ability or a short bar")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const SpellTable &spells = tables->loader.getSpellTable();
    PartySeed seed;
    seed.members = {member("Warlord", "Runes", 10, SkillMastery::Master)};
    Party party;
    party.seed(seed);
    Character &jarl = *party.member(0);
    const SpellEntry &thunderRune = *spells.findById(int(ThunderRune));
    const SpellEntry &thunderclap = *spells.findById(int(Thunderclap));

    // A short bar.
    ClassResources::set(jarl, 20.0f);
    CHECK(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    ClassResources::set(jarl, 60.0f);
    CHECK_FALSE(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    // Its buff up.
    ClassAbilities::start(jarl, ThunderRune, 35.0f);
    CHECK(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    ClassAbilities::advance(jarl, 10.0f);
    CHECK_FALSE(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    // On cooldown (any spell: the Summoner's too).
    startSpellCooldown(jarl, ThunderRune, 5.0f);
    CHECK(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    advanceSpellCooldowns(jarl, 5.0f);
    CHECK_FALSE(PartySpellSystem::readinessRefusal(party, 0, thunderRune).has_value());
    const SpellEntry &conjureSwarm = *spells.findById(spellIdValue(SpellId::SummonConjureSwarm));
    startSpellCooldown(jarl, uint32_t(conjureSwarm.id), 30.0f);
    CHECK(PartySpellSystem::readinessRefusal(party, 0, conjureSwarm).has_value());

    // Second Wind waits for its caster to be hurt: at full health its order passes over it, bar or not.
    PartySeed barbarianSeed;
    barbarianSeed.members = {member("Chieftain", "Fury", 10, SkillMastery::Expert)};
    Party barbarianParty;
    barbarianParty.seed(barbarianSeed);
    Character &barbarian = *barbarianParty.member(0);
    const SpellEntry &secondWind = *spells.findById(int(SecondWind));
    ClassResources::set(barbarian, 100.0f);
    barbarian.health = barbarianParty.reachableMaximumHealth(0);
    CHECK(PartySpellSystem::readinessRefusal(barbarianParty, 0, secondWind).has_value());
    barbarian.health -= 1;
    CHECK_FALSE(PartySpellSystem::readinessRefusal(barbarianParty, 0, secondWind).has_value());

    // The order's class bar condition: Thunderclap waits for a full bar.
    BattleOrder order;
    order.kind = BattleOrderKind::Spell;
    order.spellName = thunderclap.name;
    order.classBarAtLeastPercent = 100;
    BattleOrderSituation situation;
    situation.classBarShare = 0.99f;
    CHECK_FALSE(battleOrderConditionsHold(order, situation));
    situation.classBarShare = 1.0f;
    CHECK(battleOrderConditionsHold(order, situation));
    order.classBarAtLeastPercent = 0;
    situation.classBarShare = 0.0f;
    CHECK(battleOrderConditionsHold(order, situation));
}

TEST_CASE("a MAW solo run: the Barbarian's page drops Cleave and Frenzy, the Jarl's whole page stays")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    RulesetOptions solo;
    solo.soloRun = true;
    MawRules soloRules(solo, MawMapLevels{});
    MawRules partyRules(RulesetOptions{}, MawMapLevels{});

    for (const uint32_t spellId : {Cleave, SecondWind, Frenzy, ThunderRune, ThunderBolt, Thunderclap})
    {
        CAPTURE(spellId);
        CHECK(ClassAbilities::offered(partyRules.gameRules(), spellId));
        CHECK(ClassAbilities::offered(standardGameRules(), spellId));
        CHECK_EQ(ClassAbilities::offered(soloRules.gameRules(), spellId),
            spellId != Cleave && spellId != Frenzy);
    }
}

TEST_CASE("Thunderclap's stun: Standard holds it whole; MAW through group 3's diminishing returns, a boss half")
{
    CrowdControlCast cast;
    cast.spellId = Thunderclap;
    cast.targetKey = 77;
    cast.nowSeconds = 100.0;
    const int group = CrowdControlDiminishingReturns::ParalyzeGroup;
    CHECK_EQ(standardGameRules().spells.classAbilityHoldSeconds(cast, 1.5f, group), doctest::Approx(1.5f));

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellRules &spells = maw.gameRules().spells;
    // Held 1.5 s at 100, 102 and 104: 3 s of the last 20 under paralysis at 104 (15 %) leave three quarters.
    CHECK_EQ(spells.classAbilityHoldSeconds(cast, 1.5f, group), doctest::Approx(1.5f));
    cast.nowSeconds = 102.0;
    CHECK_EQ(spells.classAbilityHoldSeconds(cast, 1.5f, group), doctest::Approx(1.5f));
    cast.nowSeconds = 104.0;
    CHECK_EQ(spells.classAbilityHoldSeconds(cast, 1.5f, group), doctest::Approx(1.125f));
    // Another monster, a boss: half.
    cast.targetKey = 78;
    cast.boss = true;
    CHECK_EQ(spells.classAbilityHoldSeconds(cast, 1.5f, group), doctest::Approx(0.75f));
}

TEST_CASE("the class abilities' looks: the runes' accents on a blow, the weapons' glow, the knockback's dust")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    Character jarl = member("Warlord", "Runes", 20, SkillMastery::Master);
    CharacterAttackResult blow;
    blow.mode = CharacterAttackMode::Melee;
    blow.damage = 100;
    blow.rulesElementalDamage.fire = 7;

    // No rune: nothing on the blow, no glow.
    CHECK_EQ(ClassAbilityLooks::runeAccents(jarl, blow).total(), 0);
    CHECK_EQ(ClassAbilityLooks::weaponGlow(jarl).count, 0u);

    // Thunder Rune: its share as air (not the blow's own fire), the storm blue glow.
    ClassAbilities::start(jarl, ThunderRune, 35.0f);
    ElementalDamageBonuses accents = ClassAbilityLooks::runeAccents(jarl, blow);
    CHECK_EQ(accents.fire, 0);
    CHECK_EQ(accents.air, 30);
    ClassAbilityLooks::WeaponGlow glow = ClassAbilityLooks::weaponGlow(jarl);
    REQUIRE_EQ(glow.count, 1u);
    CHECK_GT(glow.colors[0][2], glow.colors[0][0]);

    // An arrow does not carry it.
    CharacterAttackResult arrow = blow;
    arrow.mode = CharacterAttackMode::Bow;
    CHECK_EQ(ClassAbilityLooks::runeAccents(jarl, arrow).total(), 0);

    // Frenzy glows red first.
    Character barbarian = member("Chieftain", "Fury", 20, SkillMastery::Master);
    barbarian.classAbilities.frenzySeconds = 5.0f;
    glow = ClassAbilityLooks::weaponGlow(barbarian);
    REQUIRE_EQ(glow.count, 1u);
    CHECK_GT(glow.colors[0][0], glow.colors[0][1]);

    // The knockback's dust is sized by the monster within its limits.
    CHECK_EQ(ClassAbilityLooks::knockbackScale(ClassAbilityLooks::KnockbackReferenceHeight), doctest::Approx(1.0f));
    CHECK_EQ(ClassAbilityLooks::knockbackScale(10.0f), doctest::Approx(ClassAbilityLooks::KnockbackMinScale));
    CHECK_EQ(ClassAbilityLooks::knockbackScale(2000.0f), doctest::Approx(ClassAbilityLooks::KnockbackMaxScale));
}

TEST_CASE("a save from Fire Rune's page (220-221): its orders and cooldown go, the rows' cooldowns follow them")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    Character jarl = member("Warlord", "Runes", 10, SkillMastery::Master);
    const auto spellOrder = [](const std::string &name)
    {
        BattleOrder order;
        order.kind = BattleOrderKind::Spell;
        order.spellName = name;
        return order;
    };
    BattleOrder melee;
    melee.kind = BattleOrderKind::Melee;
    jarl.battleOrders = {spellOrder("Thunderclap"), spellOrder("Fire Rune"), spellOrder("Thunder Rune"), melee};
    jarl.upkeepOrders = {spellOrder("Fire Rune")};
    // The old rows: 158 Fire Rune, 159 Thunderclap, 160 Thunder Rune.
    jarl.spellCooldowns = {{158, 3.0f}, {159, 4.0f}, {160, 5.0f}};

    migrateThunderBoltRunesPage(jarl);

    const std::vector<SpellCooldown> cooldowns = jarl.spellCooldowns;
    REQUIRE_EQ(cooldowns.size(), 2u);
    CHECK_EQ(cooldowns[0].spellId, Thunderclap);
    CHECK_EQ(cooldowns[0].remainingSeconds, doctest::Approx(4.0f));
    CHECK_EQ(cooldowns[1].spellId, ThunderRune);
    CHECK_EQ(cooldowns[1].remainingSeconds, doctest::Approx(5.0f));
    CHECK(jarl.upkeepOrders.empty());
    std::vector<std::string> names;
    for (const BattleOrder &order : jarl.battleOrders)
    {
        names.push_back(order.kind == BattleOrderKind::Spell ? order.spellName : std::string("melee"));
    }
    // No order is added for Thunder Bolt (no default orders since 2026-12-12, the user).
    CHECK_EQ(names, std::vector<std::string>{"Thunderclap", "Thunder Rune", "melee"});

    // A Novice Jarl loses Fire Rune's order too.
    Character novice = member("Warlord", "Runes", 4, SkillMastery::Normal);
    novice.battleOrders = {spellOrder("Fire Rune"), melee};
    migrateThunderBoltRunesPage(novice);
    REQUIRE_EQ(novice.battleOrders.size(), 1u);
    CHECK_EQ(novice.battleOrders[0].kind, BattleOrderKind::Melee);
}

// The Barbarian's solo page (ADVANCED_CLASSES_IMPLEMENTATION.md "The Barbarian's solo page"): Terrify (161) and
// Whirlwind (162), offered only in a MAW solo run with talents, in Cleave's and Frenzy's places.
TEST_CASE("the Barbarian's solo page: Terrify and Whirlwind only in a MAW solo run, in Cleave's and Frenzy's places")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const SpellTable &spells = tables->loader.getSpellTable();
    RulesetOptions solo;
    solo.soloRun = true;
    MawRules soloRules(solo, MawMapLevels{});
    MawRules partyRules(RulesetOptions{}, MawMapLevels{});

    for (const auto &[spellId, name] : std::vector<std::pair<uint32_t, std::string>>{
             {Terrify, "Terrify"}, {Whirlwind, "Whirlwind"}})
    {
        CAPTURE(spellId);
        REQUIRE(spells.findById(int(spellId)) != nullptr);
        CHECK_EQ(spells.findById(int(spellId))->name, name);
        CHECK(isClassAbilitySpell(spellId));
        REQUIRE(classAbility(spellId) != nullptr);
        CHECK_EQ(resolveMagicSkillName(spellId), "Fury");
        CHECK(ClassAbilities::offered(soloRules.gameRules(), spellId));
        CHECK_FALSE(ClassAbilities::offered(partyRules.gameRules(), spellId));
        CHECK_FALSE(ClassAbilities::offered(standardGameRules(), spellId));
        const SpellbookSchoolUiDefinition *pSchool = findSpellbookSchoolUiDefinitionForSpellId(spellId);
        REQUIRE(pSchool != nullptr);
        CHECK_EQ(pSchool->school, SpellbookSchool::Fury);
    }

    CHECK_EQ(classAbilitySpellMastery(Terrify), SkillMastery::Normal);
    CHECK_EQ(classAbilitySpellMastery(Whirlwind), SkillMastery::Master);
    CHECK_EQ(classAbilityPageSlotSpell(Terrify), Cleave);
    CHECK_EQ(classAbilityPageSlotSpell(Whirlwind), Frenzy);
    CHECK_EQ(ClassAbilities::pageSpell(soloRules.gameRules(), Cleave), Terrify);
    CHECK_EQ(ClassAbilities::pageSpell(soloRules.gameRules(), SecondWind), SecondWind);
    CHECK_EQ(ClassAbilities::pageSpell(soloRules.gameRules(), Frenzy), Whirlwind);
    CHECK_EQ(ClassAbilities::pageSpell(partyRules.gameRules(), Cleave), Cleave);
    CHECK_EQ(ClassAbilities::pageSpell(standardGameRules(), Frenzy), Frenzy);
    CHECK_EQ(spellbookSpellLayoutIdForSpell(Terrify), "SpellbookPageFurySpellTerrify");
    CHECK_EQ(spellbookSpellLayoutIdForSpell(Whirlwind), "SpellbookPageFurySpellWhirlwind");
    CHECK_EQ(spellbookSpellLayoutIdForSpell(Cleave), "SpellbookPageFurySpellCleave");

    // Known by mastery where offered: the page shows Terrify, Second Wind and Whirlwind in a MAW solo run, Cleave,
    // Second Wind and Frenzy elsewhere.
    Character barbarian = member("Barbarian", "Fury", 20, SkillMastery::Master);
    const auto page = [&barbarian]()
    {
        std::vector<uint32_t> shown;

        for (const uint32_t place : {Cleave, SecondWind, Frenzy})
        {
            const uint32_t spellId =
                spellbookPlaceSpellId(place, [&barbarian](uint32_t spell) { return barbarian.knowsSpell(spell); });
            shown.push_back(barbarian.knowsSpell(spellId) ? spellId : 0);
        }

        return shown;
    };
    {
        const BoundRules bound(soloRules.gameRules());
        CHECK_EQ(page(), std::vector<uint32_t>{Terrify, SecondWind, Whirlwind});
        barbarian.skills["Fury"].mastery = SkillMastery::Expert;
        CHECK_EQ(page(), std::vector<uint32_t>{Terrify, SecondWind, 0});
        barbarian.skills["Fury"].mastery = SkillMastery::Master;
    }
    {
        const BoundRules bound(partyRules.gameRules());
        CHECK_EQ(page(), std::vector<uint32_t>{Cleave, SecondWind, Frenzy});
    }
    CHECK_EQ(page(), std::vector<uint32_t>{Cleave, SecondWind, Frenzy});
}

TEST_CASE("Terrify: 20 rage, cooldown 30 s less 0.1 s a point (at least 20), radius 1024, fear (4 + 0.05 s) s up to 8")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    Character barbarian = member("Barbarian", "Fury", 20, SkillMastery::Normal);
    CHECK_EQ(ClassAbilities::barNeeded(barbarian, Terrify), doctest::Approx(20.0f));
    CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Terrify), doctest::Approx(28.0f));
    CHECK_EQ(ClassAbilities::terrifyRadius(barbarian), doctest::Approx(1024.0f));
    CHECK_EQ(ClassAbilities::terrifySeconds(barbarian), doctest::Approx(5.0f));

    // No Grandmaster step (the user, 2026-12-11): the same radius; the caps hold.
    barbarian.skills["Fury"] = {"Fury", 150, SkillMastery::Grandmaster};
    CHECK_EQ(ClassAbilities::terrifyRadius(barbarian), doctest::Approx(1024.0f));
    CHECK_EQ(ClassAbilities::terrifySeconds(barbarian), doctest::Approx(8.0f));
    CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Terrify), doctest::Approx(20.0f));
    CHECK_EQ(ClassAbilities::barNeeded(barbarian, Terrify), doctest::Approx(20.0f));

    // The fear: Standard holds it whole; MAW through the fear and control group's diminishing returns, a boss half.
    CrowdControlCast cast;
    cast.spellId = Terrify;
    cast.targetKey = 91;
    cast.nowSeconds = 100.0;
    const int group = CrowdControlDiminishingReturns::ControlGroup;
    CHECK_EQ(standardGameRules().spells.classAbilityHoldSeconds(cast, 6.0f, group), doctest::Approx(6.0f));
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellRules &mawSpells = maw.gameRules().spells;
    CHECK_EQ(mawSpells.classAbilityHoldSeconds(cast, 6.0f, group), doctest::Approx(6.0f));
    cast.nowSeconds = 106.0;
    CHECK_LT(mawSpells.classAbilityHoldSeconds(cast, 6.0f, group), 6.0f);
    cast.targetKey = 92;
    cast.boss = true;
    CHECK_EQ(mawSpells.classAbilityHoldSeconds(cast, 6.0f, group), doctest::Approx(3.0f));
}

TEST_CASE("Whirlwind: a full bar, 35 s, 8 spins a half second apart (GM 10), its share and cap, the bonus held")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    RulesetOptions solo;
    solo.soloRun = true;
    MawRules soloRules(solo, MawMapLevels{});
    const BoundRules bound(soloRules.gameRules());
    Character barbarian = member("Barbarian", "Fury", 20, SkillMastery::Master);
    REQUIRE(classResourceOf(barbarian) != nullptr);
    CHECK_EQ(ClassAbilities::cooldownSeconds(barbarian, Whirlwind), doctest::Approx(35.0f));
    CHECK_EQ(ClassAbilities::barNeeded(barbarian, Whirlwind), doctest::Approx(classResourceOf(barbarian)->maximum));
    CHECK_EQ(ClassAbilities::whirlwindReach(barbarian), doctest::Approx(407.2f));
    CHECK_EQ(ClassAbilities::whirlwindShare(barbarian), doctest::Approx(0.6f));

    // A short bar refuses it; a full one pays all of it.
    ClassResources::set(barbarian, 99.0f);
    CHECK(ClassAbilities::castRefusal(barbarian, Whirlwind, "Whirlwind").has_value());
    ClassResources::set(barbarian, 100.0f);
    CHECK_FALSE(ClassAbilities::castRefusal(barbarian, Whirlwind, "Whirlwind").has_value());
    CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0));
    const ClassResourceDefinition &rage = *classResourceOf(barbarian);
    const double fullScale = 1.0 + ClassResources::enragePercentFor(rage, 100.0f) / 100.0;
    // Enrage outlasts the spin, at Grandmaster too (10 spins, 5 s).
    CHECK_GE(rage.enrageSeconds, 5.0f);
    const float spent = ClassAbilities::spend(barbarian, Whirlwind);
    CHECK_EQ(spent, doctest::Approx(100.0f));
    CHECK_EQ(barbarian.classResource, doctest::Approx(0.0f));
    ClassAbilities::start(barbarian, Whirlwind, spent);

    // Spinning: the full bar spent enrages him (inside the class cap), and nothing else is done.
    CHECK(ClassAbilities::whirlwindSpinning(barbarian));
    CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(fullScale));
    CHECK(ClassAbilities::spinRefusal(barbarian).has_value());
    ClassResources::set(barbarian, 100.0f);
    CHECK(ClassAbilities::castRefusal(barbarian, SecondWind, "Second Wind").has_value());
    CHECK(ClassAbilities::castRefusal(barbarian, Terrify, "Terrify").has_value());
    ClassResources::set(barbarian, 0.0f);

    // The first spin at the cast, then one each half second: eight in four seconds (the user, 2026-12-12: a second
    // more); then the spin ends.
    int spins = 0;
    for (int step = 0; step <= 40; ++step)
    {
        while (ClassAbilities::takeWhirlwindSpin(barbarian))
        {
            ++spins;
            CHECK_LE(float(step) * 0.1f, 0.5f * float(spins - 1) + 0.001f);
        }
        ClassAbilities::advance(barbarian, 0.1f);
    }
    CHECK_EQ(spins, 8);
    ClassAbilities::advance(barbarian, 0.1f);
    CHECK_FALSE(ClassAbilities::whirlwindSpinning(barbarian));
    CHECK_FALSE(ClassAbilities::spinRefusal(barbarian).has_value());

    // Spins a slow frame left behind are struck together, never more than eight.
    ClassAbilities::start(barbarian, Whirlwind, 100.0f);
    ClassAbilities::advance(barbarian, 1.2f);
    spins = 0;
    while (ClassAbilities::takeWhirlwindSpin(barbarian))
    {
        ++spins;
    }
    CHECK_EQ(spins, 3);
    ClassAbilities::advance(barbarian, 5.0f);
    while (ClassAbilities::takeWhirlwindSpin(barbarian))
    {
        ++spins;
    }
    CHECK_EQ(spins, 8);

    // Turn-based: every spin at once, which ends it.
    ClassAbilities::advance(barbarian, 1.0f);
    ClassAbilities::start(barbarian, Whirlwind, 100.0f);
    spins = 0;
    while (ClassAbilities::takeWhirlwindSpin(barbarian, true))
    {
        ++spins;
    }
    CHECK_EQ(spins, 8);
    CHECK_FALSE(ClassAbilities::whirlwindSpinning(barbarian));

    // Grandmaster: 10 spins; the share's cap is 75 %.
    barbarian.skills["Fury"] = {"Fury", 100, SkillMastery::Grandmaster};
    CHECK_EQ(ClassAbilities::whirlwindShare(barbarian), doctest::Approx(0.75f));
    ClassAbilities::start(barbarian, Whirlwind, 100.0f);
    spins = 0;
    while (ClassAbilities::takeWhirlwindSpin(barbarian, true))
    {
        ++spins;
    }
    CHECK_EQ(spins, 10);
}

TEST_CASE("a Whirlwind spin's hit gives no rage in a MAW solo run; a kill still counts for Onslaught and Charge")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    RulesetOptions solo;
    solo.soloRun = true;
    MawRules soloRules(solo, MawMapLevels{});
    Character barbarian = member("Barbarian", "Fury", 20, SkillMastery::Master);
    barbarian.level = 300;
    barbarian.skills["Axe"] = {"Axe", 10, SkillMastery::Master};
    REQUIRE(learnTalent(soloTalentTable(), barbarian, "cleave"));
    PartySeed seed;
    seed.members = {barbarian};
    Party party;
    party.seed(seed);
    party.setRules(&soloRules.gameRules());
    Character &hero = *party.member(0);
    ActorRulesetFacts target;
    target.maxHp = 100;

    PartyHitOnMonster hit;
    hit.memberIndex = 0;
    hit.pTarget = &target;
    hit.damage = 20;
    hit.melee = true;
    hit.recoverySeconds = 0.5f;
    soloRules.gameRules().combat.applyPartyHitEffects(party, hit);
    const float afterBlow = hero.classResource;
    CHECK_GT(afterBlow, 0.0f);

    hit.noRage = true;
    soloRules.gameRules().combat.applyPartyHitEffects(party, hit);
    CHECK_EQ(hero.classResource, doctest::Approx(afterBlow));
}

TEST_CASE("under Standard a Thunderclap or Thunder Bolt hit names the ability, as MAW does, not a shot")
{
    GameplayCombatController::CombatEvent event = {};
    event.type = GameplayCombatController::CombatEventType::PartyProjectileActorImpact;
    event.hit = true;
    event.damage = 69;
    event.spellId = int(Thunderclap);
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText(
                 "Sigrun", "Ogre", event, nullptr, 1, 0, 0.0, nullptr, "Thunderclap"),
        "Thunderclap hits Ogre for 69 points");
    event.killed = true;
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText(
                 "Sigrun", "Ogre", event, nullptr, 1, 0, 0.0, nullptr, "Thunder Bolt"),
        "Thunder Bolt inflicts 69 points killing Ogre");
    // A shot stays a shot.
    event.killed = false;
    event.spellId = 0;
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Sigrun", "Ogre", event),
        "Sigrun shoots Ogre for 69 points");
}

TEST_CASE("no gesture for a class ability its cast would refuse: Thunder Bolt with none in reach, Second Wind unhurt")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const SpellTable &spells = tables->loader.getSpellTable();
    PartySeed seed;
    seed.members = {member("Warlord", "Runes", 10, SkillMastery::Master),
        member("Chieftain", "Fury", 10, SkillMastery::Expert)};
    Party party;
    party.seed(seed);
    const SpellEntry &thunderBolt = *spells.findById(int(ThunderBolt));
    const SpellEntry &secondWind = *spells.findById(int(SecondWind));
    ClassResources::set(*party.member(0), 100.0f);
    ClassResources::set(*party.member(1), 100.0f);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.setPartyPosition(0.0f, 0.0f, 0.0f);

    // No monster at all, then one far beyond the hammer's reach: refused; one within it: cast.
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderBolt, &world));
    GameplayRuntimeActorState far = {};
    far.preciseX = ClassAbilities::targetRange(*party.member(0), ThunderBolt) + 500.0f;
    far.hostileToParty = true;
    world.addActor(far);
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderBolt, &world));
    GameplayRuntimeActorState nearMonster = far;
    nearMonster.preciseX = 300.0f;
    const size_t nearIndex = world.addActor(nearMonster);
    CHECK_FALSE(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderBolt, &world));
    world.actor(nearIndex).isDead = true;
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderBolt, &world));

    // Second Wind at full health is refused; hurt, it is cast.
    Character &barbarian = *party.member(1);
    barbarian.health = party.reachableMaximumHealth(1);
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 1, secondWind, &world));
    barbarian.health -= 10;
    CHECK_FALSE(PartySpellSystem::classAbilityRefusedNow(party, 1, secondWind, &world));
}

TEST_CASE("an Arms talent's refusal on a short bar names the class's own bar: Runic Power for a Jarl")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    CHECK_EQ(fullRageRefusal(member("Warlord", "Runes", 10, SkillMastery::Master), "Heroic Strike"),
        "Heroic Strike needs a full Runic Power");
    CHECK_EQ(fullRageRefusal(member("Chieftain", "Fury", 10, SkillMastery::Expert), "Heroic Strike"),
        "Heroic Strike needs a full Rage");
    Character knight;
    knight.className = "Knight";
    CHECK_EQ(fullRageRefusal(knight, "Heroic Strike"), "Heroic Strike needs a full rage bar");
}

TEST_CASE("a death empties the class bar and ends the abilities' effects; a lost fight's wake starts empty")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    PartySeed seed;
    seed.members = {member("Chieftain", "Fury", 10, SkillMastery::Master),
        member("Warlord", "Runes", 10, SkillMastery::Master)};
    Party party;
    party.seed(seed);
    Character &barbarian = *party.member(0);
    Character &jarl = *party.member(1);

    // Killed by a blow.
    ClassResources::set(barbarian, 80.0f);
    ClassAbilities::start(barbarian, Frenzy, 80.0f);
    party.applyDamageToMember(0, barbarian.health + int(barbarian.endurance) + 100, "test");
    REQUIRE(barbarian.conditions.test(static_cast<size_t>(CharacterCondition::Dead)));
    CHECK_EQ(ClassResources::amount(barbarian), doctest::Approx(0.0f));
    CHECK_FALSE(ClassAbilities::frenzyRunning(barbarian));

    // Killed by a condition (a spell, starvation).
    ClassResources::set(jarl, 60.0f);
    ClassAbilities::start(jarl, ThunderRune, 35.0f);
    party.applyMemberCondition(1, CharacterCondition::Dead);
    CHECK_EQ(ClassResources::amount(jarl), doctest::Approx(0.0f));
    CHECK_FALSE(ClassAbilities::effectRunning(jarl, ThunderRune));

    // Down but not dead (unconscious) when the fight is lost: the wake still starts the bars empty.
    party.reviveAndRestoreAll();
    ClassResources::set(barbarian, 45.0f);
    party.reviveAndRestoreAll();
    CHECK_EQ(ClassResources::amount(barbarian), doctest::Approx(0.0f));
}

TEST_CASE("Thunderclap with no hostile monster in its cone is refused at no cost and shows no gesture")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const SpellTable &spells = tables->loader.getSpellTable();
    PartySeed seed;
    seed.members = {member("Warlord", "Runes", 10, SkillMastery::Master)};
    Party party;
    party.seed(seed);
    const SpellEntry &thunderclap = *spells.findById(int(Thunderclap));
    Character &jarl = *party.member(0);
    ClassResources::set(jarl, 100.0f);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.setPartyPosition(0.0f, 0.0f, 0.0f);

    // No monster, then one behind the Jarl (the cone looks along +x): refused before anything is paid.
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderclap, &world));
    GameplayRuntimeActorState monster = {};
    monster.preciseX = -200.0f;
    monster.hostileToParty = true;
    monster.radius = 40;
    monster.height = 160;
    monster.currentHp = 500;
    monster.maxHp = 500;
    const size_t behind = world.addActor(monster);
    CHECK(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderclap, &world));

    PartySpellCastRequest request;
    request.casterMemberIndex = 0;
    request.spellId = Thunderclap;
    const PartySpellCastResult refused = PartySpellSystem::castSpell(party, world, spells, request);
    CHECK_EQ(refused.status, PartySpellCastStatus::Failed);
    CHECK_EQ(refused.statusText, "No monster within reach of Thunderclap");
    CHECK_EQ(ClassResources::amount(jarl), doctest::Approx(100.0f));
    CHECK_EQ(spellCooldownRemaining(jarl, Thunderclap), doctest::Approx(0.0f));

    // One in front, within the cone's reach: the gesture plays and the cast pays its 40.
    world.actor(behind).preciseX = 200.0f;
    CHECK_FALSE(PartySpellSystem::classAbilityRefusedNow(party, 0, thunderclap, &world));
    const PartySpellCastResult cast = PartySpellSystem::castSpell(party, world, spells, request);
    CHECK_EQ(cast.status, PartySpellCastStatus::Succeeded);
    CHECK_EQ(ClassResources::amount(jarl), doctest::Approx(60.0f));
}

TEST_CASE("the portrait popup's running abilities: Cleave's blows, Whirlwind's spins, Thunder Rune's and Frenzy's time")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    Character barbarian = member("Chieftain", "Fury", 10, SkillMastery::Master);
    Character jarl = member("Warlord", "Runes", 10, SkillMastery::Master);
    CHECK(ClassAbilities::runningAbilities(barbarian).empty());

    ClassAbilities::start(barbarian, Cleave, 15.0f);
    ClassAbilities::start(jarl, ThunderRune, 35.0f);
    std::vector<ClassAbilities::RunningAbility> running = ClassAbilities::runningAbilities(barbarian);
    REQUIRE_EQ(running.size(), 1);
    CHECK_EQ(running[0].spellId, Cleave);
    CHECK_EQ(running[0].count, 3);
    running = ClassAbilities::runningAbilities(jarl);
    REQUIRE_EQ(running.size(), 1);
    CHECK_EQ(running[0].spellId, ThunderRune);
    CHECK_EQ(running[0].count, 0);
    CHECK_EQ(running[0].seconds, doctest::Approx(10.0f));

    // Frenzy beside Cleave's last blows, in the table's order; Whirlwind counts its spins.
    ClassResources::set(barbarian, 100.0f);
    ClassAbilities::start(barbarian, Frenzy, 100.0f);
    barbarian.classAbilities.whirlwindSpinsLeft = 4;
    barbarian.classAbilities.whirlwindSeconds = 2.0f;
    running = ClassAbilities::runningAbilities(barbarian);
    REQUIRE_EQ(running.size(), 3);
    CHECK_EQ(running[0].spellId, Cleave);
    CHECK_EQ(running[1].spellId, Frenzy);
    CHECK_GT(running[1].seconds, 0.0f);
    CHECK_EQ(running[2].spellId, Whirlwind);
    CHECK_EQ(running[2].count, 4);

    // Spent effects leave the list.
    for (int blow = 0; blow < 3; ++blow)
    {
        ClassAbilities::cleaveBlowUsed(barbarian);
    }

    barbarian.classAbilities.whirlwindSpinsLeft = 0;
    barbarian.classAbilities.whirlwindSeconds = 0.0f;
    running = ClassAbilities::runningAbilities(barbarian);
    REQUIRE_EQ(running.size(), 1);
    CHECK_EQ(running[0].spellId, Frenzy);
}
