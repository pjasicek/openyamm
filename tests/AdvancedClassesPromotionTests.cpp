#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/MasteryTeacherDialog.h"
#include "game/party/BattleOrders.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/CharacterInspectTable.h"

#include <algorithm>
#include <filesystem>
#include <memory>
#include <optional>
#include <string>
#include <vector>

// Promotions and the masteries they gate for the advanced classes and the Summoner
// (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, "Promotions and mastery"): a teacher sells what the class step's
// cap allows and names the promotion that allows the rest; a class change grants the masteries that rise with level
// and no teacher (Fury and Runes under every ruleset; MAW's Cover, Mana Shield and Enlightenment) as far as the new
// step allows, with the new abilities' battle orders. The world scripts' promotions are played in
// tests/scenarios/advanced_classes/promotions_*.yml.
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

Character member(const std::string &className, const std::string &skill, uint32_t level)
{
    Character character = {};
    character.name = className;
    character.className = className;
    character.role = className;
    character.level = 30;
    character.might = 60;
    character.intellect = 60;
    character.personality = 60;
    character.endurance = 60;
    character.maxHealth = 100;
    character.health = 100;
    character.skills[skill] = {skill, level, SkillMastery::Normal};
    return character;
}

// A teacher's lesson for a member of `className`: the evaluation's answer (approved, or the refusal's text).
struct Lesson
{
    const char *pClass;
    const char *pSkill;
    SkillMastery mastery;
    // Empty: sold; else a word of the refusal (the class to be promoted to, or the class that never learns it).
    const char *pRefusal;
};

// Class caps before race bonuses or solo mastery.
void checkLineCaps(const ClassSkillTable &classes, SkillMastery summonerEnlightenment)
{
    for (const char *pClass : {"Barbarian", "Warmonger", "Chieftain", "Jarl", "Thane", "Warlord", "Marksman",
             "Sharpshooter", "Deadeye"})
    {
        CAPTURE(pClass);
        CHECK_EQ(classes.getClassCap(pClass, "Alchemy"), SkillMastery::Expert);
    }
    CHECK_EQ(classes.getClassCap("Summoner", "Alchemy"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Conjurer", "Alchemy"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Archsummoner", "Alchemy"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Summoner", "RepairItem"), SkillMastery::Normal);
    CHECK_EQ(classes.getClassCap("Conjurer", "RepairItem"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Archsummoner", "RepairItem"), SkillMastery::Expert);
    for (const char *pClass : {"Summoner", "Conjurer", "Archsummoner"})
    {
        CAPTURE(pClass);
        CHECK_EQ(classes.getClassCap(pClass, "Bodybuilding"), SkillMastery::Expert);
        CHECK_EQ(classes.getClassCap(pClass, "DisarmTraps"), SkillMastery::Normal);
        CHECK_EQ(classes.getClassCap(pClass, "Enlightenment"), summonerEnlightenment);
    }

    CHECK_EQ(classes.getClassCap("Marksman", "IdentifyMonster"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Sharpshooter", "IdentifyMonster"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Deadeye", "IdentifyMonster"), SkillMastery::Grandmaster);

    for (const char *pSkill : {"Armsmaster", "LeatherArmor"})
    {
        CAPTURE(pSkill);
        CHECK_EQ(classes.getClassCap("Barbarian", pSkill), SkillMastery::Master);
        CHECK_EQ(classes.getClassCap("Warmonger", pSkill), SkillMastery::Master);
        CHECK_EQ(classes.getClassCap("Chieftain", pSkill), SkillMastery::Grandmaster);
    }
}

void checkLessons(const ClassSkillTable &classes, const GameDataLoader &loader, const GameRules &rules,
    const std::vector<Lesson> &lessons)
{
    for (const Lesson &lesson : lessons)
    {
        CAPTURE(lesson.pClass);
        CAPTURE(lesson.pSkill);
        CAPTURE(int(lesson.mastery));
        Character character = member(lesson.pClass, lesson.pSkill, 40);
        character.skills[lesson.pSkill].mastery = SkillMastery(int(lesson.mastery) - 1);
        PartySeed seed = {};
        seed.gold = 1000000;
        seed.members = {character};
        Party party = {};
        party.seed(seed);
        party.setClassSkillTable(&classes);
        party.setRules(&rules);
        SkillMasteryTrainingRequest request = {};
        request.skillName = lesson.pSkill;
        request.targetMastery = lesson.mastery;
        const std::optional<MasteryTeacherEvaluation> evaluation =
            evaluateSkillMasteryTraining(request, party, 0, classes, loader.getNpcDialogTable());
        REQUIRE(evaluation.has_value());
        CAPTURE(evaluation->displayText);

        if (std::string(lesson.pRefusal).empty())
        {
            CHECK(evaluation->approved);
        }
        else
        {
            CHECK_FALSE(evaluation->approved);
            CHECK_NE(evaluation->displayText.find(lesson.pRefusal), std::string::npos);
        }
    }
}

bool hasOrder(const Character &character, const std::string &spellName)
{
    return std::any_of(character.battleOrders.begin(), character.battleOrders.end(),
        [&spellName](const BattleOrder &order) { return order.spellName == spellName; });
}
}

TEST_CASE("Standard teachers sell the masteries a new class's step allows and name the promotion for the rest")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();
    checkLessons(classes, tables->loader, standardGameRules(), {
        // The Barbarian line: Sword Master at once and Grandmaster with the Chieftain; never Grandmaster Axe (the user,
        // 2026-12-12).
        {"Barbarian", "Sword", SkillMastery::Master, ""},
        {"Barbarian", "Sword", SkillMastery::Grandmaster, "Chieftain"},
        {"Chieftain", "Sword", SkillMastery::Grandmaster, ""},
        {"Warmonger", "Axe", SkillMastery::Grandmaster, "Warmonger"},
        {"Chieftain", "Axe", SkillMastery::Grandmaster, "Chieftain"},
        // Standard's Axe stops at Expert before the Chieftain's Master, as the Knight line's does (phase 7's ruling).
        {"Barbarian", "Axe", SkillMastery::Expert, ""},
        {"Barbarian", "Axe", SkillMastery::Master, "Chieftain"},
        {"Warmonger", "Axe", SkillMastery::Master, "Chieftain"},
        {"Chieftain", "Axe", SkillMastery::Master, ""},
        // Armsmaster and Leather Master at once and Grandmaster with the Chieftain (the user, 2026-12-12); Chain Master
        // at once, never Grandmaster (Standard's Expert rows went with the leather, three deciders, 2026-12-12).
        {"Barbarian", "Armsmaster", SkillMastery::Master, ""},
        {"Warmonger", "Armsmaster", SkillMastery::Grandmaster, "Chieftain"},
        {"Chieftain", "Armsmaster", SkillMastery::Grandmaster, ""},
        {"Barbarian", "LeatherArmor", SkillMastery::Master, ""},
        {"Warmonger", "LeatherArmor", SkillMastery::Grandmaster, "Chieftain"},
        {"Chieftain", "LeatherArmor", SkillMastery::Grandmaster, ""},
        {"Barbarian", "ChainArmor", SkillMastery::Master, ""},
        {"Warmonger", "ChainArmor", SkillMastery::Master, ""},
        {"Barbarian", "Throwing", SkillMastery::Expert, "Warmonger"},
        {"Barbarian", "Regeneration", SkillMastery::Master, "Warmonger"},
        {"Warmonger", "Regeneration", SkillMastery::Master, ""},
        {"Chieftain", "Bodybuilding", SkillMastery::Grandmaster, ""},
        {"Chieftain", "PlateArmor", SkillMastery::Normal, "Chieftain"},
        // The Jarl line.
        {"Jarl", "Mace", SkillMastery::Master, ""},
        {"Thane", "Mace", SkillMastery::Grandmaster, "Warlord"},
        {"Warlord", "Mace", SkillMastery::Grandmaster, ""},
        {"Jarl", "PlateArmor", SkillMastery::Grandmaster, "Warlord"},
        {"Warlord", "RepairItem", SkillMastery::Grandmaster, ""},
        {"Thane", "Regeneration", SkillMastery::Master, "Warlord"},
        {"Warlord", "Shield", SkillMastery::Normal, "Warlord"},
        // The Marksman line: Grandmaster Bow from the first promotion, Chain and Perception from the second.
        {"Marksman", "Bow", SkillMastery::Master, ""},
        {"Marksman", "Bow", SkillMastery::Grandmaster, "Sharpshooter"},
        {"Sharpshooter", "Bow", SkillMastery::Grandmaster, ""},
        {"Sharpshooter", "Perception", SkillMastery::Grandmaster, "Deadeye"},
        {"Sharpshooter", "IdentifyMonster", SkillMastery::Grandmaster, "Deadeye"},
        {"Deadeye", "IdentifyMonster", SkillMastery::Grandmaster, ""},
        {"Deadeye", "ChainArmor", SkillMastery::Grandmaster, ""},
        {"Marksman", "DisarmTraps", SkillMastery::Expert, "Sharpshooter"},
        {"Sharpshooter", "DisarmTraps", SkillMastery::Master, "Deadeye"},
        {"Deadeye", "Bodybuilding", SkillMastery::Master, "Deadeye"},
        {"Deadeye", "FireMagic", SkillMastery::Normal, "Deadeye"},
        // The Summoner line (Summoning at the Fire teachers: SummonerLayerTests).
        {"Summoner", "Summoning", SkillMastery::Master, "Conjurer"},
        {"Conjurer", "Summoning", SkillMastery::Grandmaster, "Archsummoner"},
        {"Archsummoner", "Summoning", SkillMastery::Grandmaster, ""},
        {"Conjurer", "Alchemy", SkillMastery::Grandmaster, "Archsummoner"},
        {"Archsummoner", "Alchemy", SkillMastery::Grandmaster, ""},
    });

    // The step's own paragraph in the class view (ClassInfoPanel::characterClassContent, after the line's) names the
    // masteries the step lifts as the class table has them.
    const struct
    {
        const char *pClass;
        const char *pLifts;
        const char *pSkill;
        SkillMastery cap;
    } steps[] = {
        {"Warmonger", "Expert in Fury", "Fury", SkillMastery::Expert},
        {"Warmonger", "Master in Regeneration", "Regeneration", SkillMastery::Master},
        {"Chieftain", "Grandmaster in Fury", "Fury", SkillMastery::Grandmaster},
        {"Thane", "Expert in Runes", "Runes", SkillMastery::Expert},
        {"Warlord", "Grandmaster in Runes", "Runes", SkillMastery::Grandmaster},
        {"Warlord", "Master in Regeneration", "Regeneration", SkillMastery::Master},
        {"Sharpshooter", "Grandmaster in Bow", "Bow", SkillMastery::Grandmaster},
        {"Deadeye", "Grandmaster in Chain Armor", "ChainArmor", SkillMastery::Grandmaster},
        {"Archsummoner", "Grandmaster in Summoning", "Summoning", SkillMastery::Grandmaster},
        {"Archsummoner", "Alchemy", "Alchemy", SkillMastery::Grandmaster},
    };

    for (const auto &step : steps)
    {
        CAPTURE(step.pClass);
        CAPTURE(step.pLifts);
        const ClassInspectEntry *pEntry = tables->loader.getCharacterInspectTable().getClass(step.pClass);
        REQUIRE(pEntry != nullptr);
        CHECK_NE(pEntry->description.find(step.pLifts), std::string::npos);
        CHECK_EQ(classes.getClassCap(step.pClass, step.pSkill), step.cap);
    }

    // The caps only Standard reads (the layer's rulesets/mmerge/class_skills.txt): Axe at Expert before the Chieftain;
    // Chain keeps the columns' Master.
    CHECK_EQ(classes.getClassCap("Barbarian", "Axe"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Warmonger", "Axe"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Chieftain", "Axe"), SkillMastery::Master);
    for (const char *pClass : {"Barbarian", "Warmonger", "Chieftain"})
    {
        CAPTURE(pClass);
        CHECK_EQ(classes.getClassCap(pClass, "ChainArmor"), SkillMastery::Master);
    }

    CHECK_EQ(classes.getClassCap("Chieftain", "Sword"), SkillMastery::Grandmaster);
    checkLineCaps(classes, SkillMastery::None);
}

TEST_CASE("MAW teachers gate Master Body Building and Meditation at the first and second Marksman promotions")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();
    RulesetOptions options;
    options.progression = RulesetProgression::Horizontal;
    MawRules maw(options, MawMapLevels{});
    checkLessons(classes, tables->loader, maw.gameRules(), {
        {"Marksman", "Bodybuilding", SkillMastery::Expert, ""},
        {"Marksman", "Bodybuilding", SkillMastery::Master, "Sharpshooter"},
        {"Sharpshooter", "Bodybuilding", SkillMastery::Master, ""},
        {"Deadeye", "Bodybuilding", SkillMastery::Grandmaster, "Deadeye"},
        {"Marksman", "Meditation", SkillMastery::Expert, "Sharpshooter"},
        {"Sharpshooter", "Meditation", SkillMastery::Expert, ""},
        {"Sharpshooter", "Meditation", SkillMastery::Master, "Deadeye"},
        {"Deadeye", "Meditation", SkillMastery::Master, ""},
        {"Deadeye", "Meditation", SkillMastery::Grandmaster, "Deadeye"},
        {"Archsummoner", "Alchemy", SkillMastery::Grandmaster, ""},
        {"Marksman", "Bow", SkillMastery::Grandmaster, "Sharpshooter"},
        {"Barbarian", "Sword", SkillMastery::Grandmaster, "Chieftain"},
        {"Jarl", "Mace", SkillMastery::Grandmaster, "Warlord"},
        // MAW keeps the Axe at Master from the start and never Grandmaster (Standard's Expert is a Standard-only
        // patch); Chain keeps the layer's Master.
        {"Barbarian", "Axe", SkillMastery::Master, ""},
        {"Chieftain", "Axe", SkillMastery::Grandmaster, "Chieftain"},
        {"Warmonger", "ChainArmor", SkillMastery::Master, ""},
        {"Warmonger", "Armsmaster", SkillMastery::Grandmaster, "Chieftain"},
        {"Warmonger", "LeatherArmor", SkillMastery::Grandmaster, "Chieftain"},
    });
    CHECK_EQ(classes.getClassCap("Barbarian", "Axe"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Warmonger", "Axe"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Chieftain", "Axe"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Chieftain", "Sword"), SkillMastery::Grandmaster);
    checkLineCaps(classes, SkillMastery::Master);
}

TEST_CASE("a promotion grants the masteries the new step allows: Fury and Runes always, MAW's ladder skills too")
{
    SUBCASE("Standard: Fury and Runes by 4, 7, 10; Mana Shield is no Standard skill")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
        const ClassSkillTable &classes = tables->loader.getClassSkillTable();
        Character barbarian = member("Barbarian", "Fury", 10);
        Character jarl = member("Jarl", "Runes", 7);
        Character marksman = member("Marksman", "Bow", 10);
        marksman.skills["Bow"].mastery = SkillMastery::Master;
        PartySeed seed = {};
        seed.members = {barbarian, jarl, marksman};
        Party party = {};
        party.setClassSkillTable(&classes);
        party.seed(seed);

        REQUIRE(party.setMemberClassName(0, "Warmonger"));
        CHECK_EQ(party.members()[0].findSkill("Fury")->mastery, SkillMastery::Expert);
        CHECK(party.members()[0].knowsSpell(156));
        CHECK_FALSE(party.members()[0].knowsSpell(157));
        CHECK_NE(party.lastStatus().find("Expert Fury learned"), std::string::npos);
        REQUIRE(party.setMemberClassName(0, "Chieftain"));
        CHECK_EQ(party.members()[0].findSkill("Fury")->mastery, SkillMastery::Grandmaster);
        CHECK(party.members()[0].knowsSpell(157));
        CHECK_FALSE(hasOrder(party.members()[0], "Frenzy"));

        REQUIRE(party.setMemberClassName(1, "Thane"));
        CHECK_EQ(party.members()[1].findSkill("Runes")->mastery, SkillMastery::Expert);
        REQUIRE(party.setMemberClassName(1, "Warlord"));
        CHECK_EQ(party.members()[1].findSkill("Runes")->mastery, SkillMastery::Master);
        CHECK(party.members()[1].knowsSpell(160));
        CHECK_FALSE(hasOrder(party.members()[1], "Thunderclap"));

        // A promotion raises caps only: the Bow stays Master until a teacher sells Grandmaster.
        REQUIRE(party.setMemberClassName(2, "Sharpshooter"));
        CHECK_EQ(party.members()[2].findSkill("Bow")->mastery, SkillMastery::Master);
    }

    SUBCASE("MAW horizontal: 6, 12, 20 for Fury, Runes, Mana Shield and Cover")
    {
        const std::unique_ptr<LoadedTables> tables = loadTables("maw");
        const ClassSkillTable &classes = tables->loader.getClassSkillTable();
        RulesetOptions options;
        options.progression = RulesetProgression::Horizontal;
        MawRules maw(options, MawMapLevels{});
        Character barbarian = member("Barbarian", "Fury", 12);
        barbarian.skills["Cover"] = {"Cover", 20, SkillMastery::Normal};
        Character jarl = member("Jarl", "Runes", 20);
        Character marksman = member("Marksman", "ManaShield", 12);
        PartySeed seed = {};
        seed.members = {barbarian, jarl, marksman};
        Party party = {};
        party.seed(seed);
        party.setClassSkillTable(&classes);
        party.setRules(&maw.gameRules());

        REQUIRE(party.setMemberClassName(0, "Warmonger", true));
        CHECK_EQ(party.members()[0].findSkill("Fury")->mastery, SkillMastery::Expert);
        CHECK_EQ(party.members()[0].findSkill("Cover")->mastery, SkillMastery::Master);
        REQUIRE(party.setMemberClassName(0, "Chieftain", true));
        CHECK_EQ(party.members()[0].findSkill("Fury")->mastery, SkillMastery::Master);
        CHECK_EQ(party.members()[0].findSkill("Cover")->mastery, SkillMastery::Grandmaster);
        CHECK_FALSE(hasOrder(party.members()[0], "Frenzy"));

        // Straight to the last step (MAW's way): Runes 20 is Grandmaster at once.
        REQUIRE(party.setMemberClassName(1, "Warlord", true));
        CHECK_EQ(party.members()[1].findSkill("Runes")->mastery, SkillMastery::Grandmaster);
        CHECK(party.members()[1].knowsSpell(159));
        CHECK(party.members()[1].knowsSpell(160));

        REQUIRE(party.setMemberClassName(2, "Sharpshooter", true));
        CHECK_EQ(party.members()[2].findSkill("ManaShield")->mastery, SkillMastery::Master);
        REQUIRE(party.setMemberClassName(2, "Deadeye", true));
        CHECK_EQ(party.members()[2].findSkill("ManaShield")->mastery, SkillMastery::Master);
    }
}

TEST_CASE("MAW hires the layers' class lines where the continent offers them, as Standard does")
{
    // The load registers the layers' promotion lines (21 -> 14, 22 and 23 -> 6, 24 -> 1).
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const ClassRules &classes = maw.gameRules().classes;
    const std::vector<uint32_t> offered = {1, 6, 14, 21, 22, 23, 24};

    for (uint32_t continent : {1u, 2u, 3u})
    {
        CAPTURE(continent);
        const std::vector<uint32_t> kinds = classes.mercenaryClassKinds(continent, offered);

        for (uint32_t layerKind : {21u, 22u, 23u, 24u})
        {
            CHECK_EQ(std::count(kinds.begin(), kinds.end(), layerKind), 1);
        }
    }

    // Not offered there, not hired; MAW's own fixed lists are kept (no Archers in Jadame).
    const std::vector<uint32_t> jadame = classes.mercenaryClassKinds(1, {6, 22});
    CHECK(std::find(jadame.begin(), jadame.end(), 22u) != jadame.end());
    CHECK(std::find(jadame.begin(), jadame.end(), 24u) == jadame.end());
    CHECK(std::find(jadame.begin(), jadame.end(), 1u) == jadame.end());
}
