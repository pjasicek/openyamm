// The Ascension spell formula (A1-A6) and the Shaman in Austerity (C7) of the MAW 37601b87 sync
// (devdocs/maw/UPSTREAM_SYNC_37601b87.md). The balance model's Austerity spell power (A5) is checked against MAW's own
// numbers by MawBalanceModelTests (data/balance_golden.csv).
#include "doctest/doctest.h"
#include "game/party/Party.h"
#include "game/rules/ClassRules.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawBalanceModel.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellFormulas.h"
#include "game/rules/maw/MawTexts.h"
#include "game/tables/ClassMultiplierTable.h"
#include "game/tables/SpellTable.h"
#include "tests/RegressionGameData.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <random>
#include <sstream>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
RulesetOptions austerityOptions()
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    return options;
}

Character caster(const std::string &className, uint32_t ascension, uint32_t meditation)
{
    Character character;
    character.name = "Caster";
    character.className = className;
    character.level = 50;
    character.maxHealth = 1000;
    character.health = 1000;

    if (ascension > 0)
    {
        character.skills["Learning"] = {"Learning", ascension, SkillMastery::Master};
    }

    if (meditation > 0)
    {
        character.skills["Meditation"] = {"Meditation", meditation, SkillMastery::Master};
    }

    return character;
}

// A Shaman with every one of the seven schools at `level`, Grandmaster.
Character shaman(const std::string &className, uint32_t level)
{
    Character character = caster(className, 0, 0);

    for (const char *pSchool :
         {"FireMagic", "AirMagic", "WaterMagic", "EarthMagic", "SpiritMagic", "MindMagic", "BodyMagic"})
    {
        character.skills[pSchool] = {pSchool, level, SkillMastery::Grandmaster};
    }

    return character;
}

SpellEntry fireBolt()
{
    // Fire Bolt costs two mana at every mastery.
    SpellEntry spell;
    spell.id = 2;
    spell.damageDiceMin = 1;
    spell.damageDiceSides = 1;
    spell.damageBase = 3;
    spell.normalRecoveryTicks = 100;
    spell.normalManaCost = spell.expertManaCost = spell.masterManaCost = spell.grandmasterManaCost = 2;
    return spell;
}

CharacterSpellCast castOf(const Character &member, const SpellEntry &spell, SkillMastery mastery)
{
    CharacterSpellCast cast;
    cast.pCaster = &member;
    cast.pSpell = &spell;
    cast.mastery = mastery;
    cast.skillLevel = 10;
    return cast;
}

std::string withoutColor(std::string text)
{
    for (size_t at = text.find('\f'); at != std::string::npos; at = text.find('\f', at))
    {
        text.erase(at, 6);
    }

    return text;
}

MawTextData installedTexts()
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/texts.yml");
    std::ostringstream yaml;
    yaml << input.rdbuf();
    MawTextData texts;
    std::string error;
    REQUIRE_MESSAGE(texts.loadFromYaml(yaml.str(), error), error);
    return texts;
}
}

TEST_CASE("MAW sync 37601b87 A3: Austerity's cheap-spell boost gives Fire Bolt x1.54 at Ascension 20")
{
    // R = (30 / 2)^0.7 = 6.657; R / ((R - 1) / (1 + 0.035 a) + 1).
    CHECK_EQ(MawAusteritySpell.cheapBoost(20, 2), doctest::Approx(1.5382).epsilon(0.0001));
    CHECK_EQ(MawAusteritySpell.cheapBoost(100, 2), doctest::Approx(2.9493).epsilon(0.0001));
    CHECK_EQ(MawAusteritySpell.cheapBoost(0, 2), doctest::Approx(1));
    // At or above the reference cost, or with no cost, no boost.
    CHECK_EQ(MawAusteritySpell.cheapBoost(20, 30), doctest::Approx(1));
    CHECK_EQ(MawAusteritySpell.cheapBoost(20, 60), doctest::Approx(1));
    CHECK_EQ(MawAusteritySpell.cheapBoost(20, 0), doctest::Approx(1));
}

TEST_CASE("MAW sync 37601b87 A2, A3: Austerity's dice grow with Ascension and the school, the boost lifts the average")
{
    // Fire Bolt at Ascension and Fire 20 gets 30% more recovery and a 1.538 cheap-spell bonus.
    const MawSpellDice dice = MawAusteritySpell.dice({1, 2, 8}, 20, 20, 2);
    CHECK_EQ(dice.diceMin, 1);
    CHECK_EQ(dice.diceMax, 4);
    CHECK_EQ(dice.add, 67);
    // The average roll takes the whole boost: (1 + top) / 2 = boost x (1 + 2.458) / 2 before rounding.
    const double boost = MawAusteritySpell.cheapBoost(20, 2);
    const double top = 2 * MawAusteritySpell.diceScale(20, 20) * MawSpellDamageMultiplier;
    CHECK_EQ((1 + top * boost + (boost - 1)) / 2, doctest::Approx(boost * (1 + top) / 2));
    // No boost at the reference cost; the school term alone separates two casters of the same Ascension.
    const MawSpellDice untrained = MawAusteritySpell.dice({1, 2, 8}, 20, 0, 30);
    CHECK_EQ(untrained.diceMax, 2);
    CHECK_EQ(untrained.add, 43);
    CHECK_EQ(MawAusteritySpell.addAscension(20), doctest::Approx(7 * 1.3));
    CHECK_EQ(MawAusteritySpell.diceAscension(20), doctest::Approx(1.4 * 1.3));
}

TEST_CASE("MAW sync 3c6c990f A1, A2: the caster's dice take Austerity's formula; focus first, other modes unchanged")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellEntry spell = fireBolt();

    // Unfocused (Meditation as high as Ascension), Fire 20 trained: the school counts, its item bonus does not.
    Character sorcerer = caster("Sorcerer", 20, 20);
    sorcerer.skills["FireMagic"] = {"FireMagic", 20, SkillMastery::Grandmaster};
    sorcerer.itemSkillBonuses["FireMagic"] = 30;
    const MawSpellDice dice = mawCasterSpellDice(austerity, sorcerer, spell).value();
    CHECK_EQ(dice.diceMin, 1);
    CHECK_EQ(dice.diceMax, 1);
    CHECK_EQ(dice.add, 25);

    // Ascension's item bonus counts.
    Character withItems = sorcerer;
    withItems.itemSkillBonuses["Learning"] = 10;
    const MawSpellDice itemDice = MawAusteritySpell.dice({1, 0, 3}, 30, 20, 2);
    CHECK_EQ(mawCasterSpellDice(austerity, withItems, spell)->add, itemDice.add);

    // Outside Austerity the spell's mana and recovery determine the roll.
    const auto normal = mawCasterSpellDice(maw, sorcerer, spell);
    REQUIRE(normal);
    CHECK_GT(normal->add, 3);
    CHECK_GE(normal->diceMax, normal->diceMin);

    // A focused caster keeps the focused curves: MAW checks focus first (zzMaw-Spells.lua:2321-2331).
    Character focused = sorcerer;
    focused.skills.erase("Meditation");
    const MawSpellDice focusedDice = mawFocusedSpellDice({1, 0, 3}, 20);
    CHECK_EQ(mawCasterSpellDice(austerity, focused, spell)->diceMax, focusedDice.diceMax);
    CHECK_EQ(mawCasterSpellDice(austerity, focused, spell)->add, focusedDice.add);

    // An Elementalist's Ascension is the average of the four elements, at Fire's school.
    Character elementalist = caster("Elementalist", 0, 0);
    elementalist.skills["FireMagic"] = {"FireMagic", 20, SkillMastery::Grandmaster};
    elementalist.skills["AirMagic"] = {"AirMagic", 12, SkillMastery::Grandmaster};
    const MawSpellDice elementDice = MawAusteritySpell.dice({1, 0, 3}, 8, 20, 2);
    CHECK_EQ(mawCasterSpellDice(austerity, elementalist, spell)->add, elementDice.add);
}

TEST_CASE("MAW sync 3c6c990f A4: the Ascension popup shows Austerity's Ascension part")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules austerity(austerityOptions(), MawMapLevels{}, {}, {}, {}, installedTexts());
    MawRules maw(RulesetOptions{}, MawMapLevels{}, {}, {}, {}, installedTexts());
    PartySeed seed;
    seed.members = {caster("Sorcerer", 20, 20)};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&austerity.gameRules());
    const SkillTooltipText table = {"Table description.", {"N", "E", "M", "G"}};

    const auto learning = [&](const MawRules &rules)
    {
        return withoutColor(
            rules.gameRules().skills.skillTooltip(party, party.members()[0], "Learning", table).description);
    };
    // The normal popup uses the reference spell's cost curve.
    CHECK(learning(austerity).find("Spell damage: +810 % base, +82 % per point of skill") != std::string::npos);
    CHECK(learning(austerity).find("Recovery time: +30 %") != std::string::npos);
    CHECK(learning(maw).find("Spell damage: +") != std::string::npos);
    CHECK_NE(learning(maw), learning(austerity));
}

TEST_CASE("MAW Silver Cove Chain Lightning uses the caster's own Ascension for damage, cost and recovery")
{
    // Save229's schools, banked levels, Empower and Hour of Power. Marabou uses internal Ascension.
    RulesetOptions options;
    options.difficulty = RulesetDifficulty::Nightmare;
    options.challengeMode = RulesetChallengeMode::BeyondMadness;
    MawRules rules(options, MawMapLevels{});
    rules.state().continentLevels = {50.4497, 38.1473, 49.2624, 43.0813, 57.9598};
    rules.setActiveAuras({{28, MawAuraSource{44, 4, 239, 0}}, {86, MawAuraSource{41, 4, 239, 0}}});
    SpellEntry bolt;
    bolt.id = 18;
    bolt.masterManaCost = 15;
    bolt.normalRecoveryTicks = 100;
    const auto check = [&](const Character &member, int base, int top, int cost, int ticks)
    {
        const auto dice = mawCasterSpellDice(rules, member, bolt, SkillMastery::Master);
        REQUIRE(dice);
        CHECK_EQ(dice->add, base);
        CHECK_EQ(dice->diceMin, 1);
        CHECK_EQ(dice->diceMax, top);
        const CharacterSpellCast cast = castOf(member, bolt, SkillMastery::Master);
        CHECK_EQ(rules.gameRules().spells.manaCost(cast, 15), cost);
        CHECK_EQ(rules.gameRules().spells.recoveryTicks(cast, 100), ticks);
    };

    Character marabou = shaman("Marabou", 46);
    marabou.personality = 343;
    marabou.speed = 277;
    marabou.skills["AirMagic"].mastery = SkillMastery::Master;
    check(marabou, 1464, 50, 116, 130);

    Character elements = caster("MasterOfElements", 0, 0);
    elements.personality = 299;
    elements.speed = 570;
    for (const char *pSchool : {"FireMagic", "AirMagic", "WaterMagic", "EarthMagic"})
    {
        elements.skills[pSchool] = {pSchool, 44, SkillMastery::Master};
    }
    elements.skills["AirMagic"].level = 45;
    check(elements, 1286, 46, 433, 168);
}

TEST_CASE("MAW Shaman pays full price for Austerity schools and learns Novice Ascension")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Character member = shaman("Shaman", 10);
    member.skills["Learning"] = {"Learning", 5, SkillMastery::Normal};
    member.skills["AirMagic"].level = 11;
    CHECK_EQ(austerity.gameRules().skills.skillRaiseCost(member, "FireMagic"), 11u);
    CHECK_LT(maw.gameRules().skills.skillRaiseCost(member, "FireMagic"), 11u);
    member.skills["AirMagic"].level = 10;
    const SpellEntry spell = fireBolt();
    CHECK_EQ(austerity.gameRules().skills.masteryCap(member, "Learning", SkillMastery::Grandmaster),
        SkillMastery::Normal);
    CHECK_EQ(mawAscension(austerity, member, MawAscensionUse::Damage).skill, doctest::Approx(5));
    CHECK_EQ(mawAscension(austerity, member, MawAscensionUse::Heal).skill, doctest::Approx(10));
    const auto dice = MawAusteritySpell.dice({1, 0, 3}, 5, 10, 2);
    CHECK_EQ(mawCasterSpellDice(austerity, member, spell)->add, dice.add);
    const double schoolCost = std::pow(1 + 70.0 / 130, 1.75);
    const double scale = (1 + 5 * 0.125) * std::pow(1.04, 5) * 0.875;
    const auto cast = castOf(member, spell, SkillMastery::Grandmaster);
    CHECK_EQ(austerity.gameRules().spells.manaCost(cast, 2),
        int(std::ceil(2 * scale * schoolCost)));

    SpellEntry heal = spell;
    heal.id = 68;
    const int base = mawHealSpell(68, SkillMastery::Grandmaster, false)->cost;
    const int raised = mawSpellManaCost(MawSpellCategory::Heal, base, 10, SkillMastery::Grandmaster,
        1);
    const auto healCast = castOf(member, heal, SkillMastery::Grandmaster);
    CHECK_EQ(austerity.gameRules().spells.manaCost(healCast, 8), int(mawRound(raised * (1 + 70.0 / 260))));
    CHECK_EQ(maw.gameRules().spells.manaCost(healCast, 8), mawSpellManaCost(MawSpellCategory::Heal, base, 10,
        SkillMastery::Grandmaster, 1, true));
}

TEST_CASE("MAW Austerity Shaman schools grow with rank and Water uses the character's level")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    // R = 0.64 x the expected skill at the character's level 50.
    Character member = shaman("Shaman", 0);
    const double reference = 0.64 * austerity.model(1).skill(50);
    CHECK_EQ(mawShamanSchoolReference(austerity, member), doctest::Approx(reference));
    member.skills["FireMagic"] = {"FireMagic", 19, SkillMastery::Grandmaster};
    member.skills["EarthMagic"] = {"EarthMagic", 12, SkillMastery::Grandmaster};
    member.skills["WaterMagic"] = {"WaterMagic", 15, SkillMastery::Grandmaster};
    member.skills["SpiritMagic"] = {"SpiritMagic", 20, SkillMastery::Grandmaster};
    CHECK_EQ(mawClassMeleeFlatDamage(austerity, member), doctest::Approx(144.0 / 7));
    CHECK_EQ(mawClassMeleeFlatDamage(maw, member), doctest::Approx(60));
    CHECK_EQ(mawClassMeleeMultiplier(austerity, member), doctest::Approx(1 + std::pow(20, 1.25) / 100));
    CHECK_EQ(mawClassMeleeMultiplier(maw, member), doctest::Approx(1.2));

    const MawClassDefense defense = mawClassDefense(austerity, member, 1);
    MawBalanceModel &model = austerity.model(1);
    const double level = member.level;
    const double averageTaken = (model.physicalDamageTaken(level + 1) + model.magicDamageTaken(level + 1)) / 2;
    CHECK_EQ(defense.flatReduction,
        doctest::Approx(std::floor(
            model.monsterDamage(level + 1) * averageTaken * 0.4 * std::pow(15 / reference, 1.25) + 0.5)));
    CHECK_EQ(defense.physicalCutSkill, doctest::Approx(mawClassDefense(maw, member, 1).physicalCutSkill));

    const auto blow = [&](const MawRules &rules)
    {
        CharacterAttackResult attack;
        attack.mode = CharacterAttackMode::Melee;
        attack.canAttack = true;
        attack.attackBonus = 10000;
        ActorRulesetFacts facts;
        facts.level = 40;
        CharacterAttackOnMonster context;
        context.pTargetFacts = &facts;
        context.pCharacter = &member;
        context.pItemTable = &items;
        context.minimumDamage = 40;
        context.maximumDamage = 40;
        context.targetCurrentHp = 1000;
        std::mt19937 rng(8);
        context.pRng = &rng;
        rules.gameRules().combat.resolveCharacterAttack(attack, context);
        return attack;
    };
    const CharacterAttackResult austerityBlow = blow(austerity);
    REQUIRE_GT(austerityBlow.damage, 0);
    CHECK_EQ(double(austerityBlow.rulesElementalDamage.fire),
        doctest::Approx(std::pow(19, 1.25) * std::pow(1000, 0.75) / 150).epsilon(0.02));
    CHECK_EQ(blow(maw).rulesElementalDamage.fire, 19);
}

TEST_CASE("MAW sync 3c6c990f C7: the Austerity Shaman line uses the same health table and caps Dagger at Expert")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    for (const auto &[className, perLevel] : {std::pair<const char *, int>{"Shaman", 3}, {"Sekhem", 4}, {"Marabou", 5}})
    {
        CAPTURE(className);
        ClassMultiplierEntry entry;
        entry.className = className;
        entry.baseHealth = 25;
        entry.healthPerLevel = perLevel;
        Character member = caster(className, 0, 0);
        member.level = 10;
        const int austerityHealth = austerity.gameRules().classes.baseMaxHealth(member, entry).value();
        const int mawHealth = maw.gameRules().classes.baseMaxHealth(member, entry).value();
        CHECK_EQ(austerityHealth, mawHealth);

        CHECK_EQ(austerity.gameRules().skills.masteryCap(member, "Dagger", SkillMastery::Master), SkillMastery::Expert);
        CHECK_EQ(maw.gameRules().skills.masteryCap(member, "Dagger", SkillMastery::Master), SkillMastery::Master);
        CHECK_EQ(austerity.gameRules().skills.masteryCap(member, "Dagger", SkillMastery::Normal), SkillMastery::Normal);
        CHECK_EQ(austerity.gameRules().skills.masteryCap(member, "Spear", SkillMastery::Master), SkillMastery::Master);
    }

    // Other classes keep theirs.
    ClassMultiplierEntry knight;
    knight.className = "Knight";
    knight.baseHealth = 40;
    knight.healthPerLevel = 5;
    const Character member = caster("Knight", 0, 0);
    CHECK_EQ(austerity.gameRules().classes.baseMaxHealth(member, knight),
        maw.gameRules().classes.baseMaxHealth(member, knight));
    CHECK_EQ(austerity.gameRules().skills.masteryCap(member, "Dagger", SkillMastery::Master), SkillMastery::Master);
}

TEST_CASE("MAW Shaman school descriptions and Ascension training follow the challenge mode")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules austerity(austerityOptions(), MawMapLevels{}, {}, {}, {}, installedTexts());
    MawRules maw(RulesetOptions{}, MawMapLevels{}, {}, {}, {}, installedTexts());
    PartySeed seed;
    seed.members = {shaman("Shaman", 12)};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&austerity.gameRules());
    party.setClassSkillTable(&gameData.classSkillTable);
    CHECK(party.canMemberLearnSkill(0, "Learning"));
    const SkillTooltipText table = {"Table description.", {"N", "E", "M", "G"}};

    const auto popup = [&](const MawRules &rules, const char *pSkill)
    {
        const SkillTooltipText text = rules.gameRules().skills.skillTooltip(party, party.members()[0], pSkill, table);
        CHECK(text.description.find('{') == std::string::npos);
        return withoutColor(text.description);
    };
    CHECK(popup(austerity, "FireMagic").find("to the power 0.75") != std::string::npos);
    CHECK(popup(austerity, "EarthMagic").find("square of your skill") != std::string::npos);
    CHECK(popup(austerity, "WaterMagic").find("up to 80 % of the hit") != std::string::npos);
    CHECK(popup(austerity, "AirMagic").find("Novice Ascension strengthens") != std::string::npos);
    party.setRules(&maw.gameRules());
    CHECK_FALSE(party.learnMemberSkill(0, "Learning"));
    CHECK(popup(maw, "AirMagic").find("Grandmaster Ascension") != std::string::npos);
    CHECK(popup(maw, "FireMagic").find("current hit points") != std::string::npos);
    CHECK(popup(maw, "EarthMagic").find("extra damage per point") != std::string::npos);
}
