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
// The share of MAW's output and mana a caster's damage or heal cast gives and costs, as it no longer slows with
// Ascension (user, 2026-12-08).
double castShare(const MawRules &rules, const Character &caster)
{
    return mawAscensionCastShare(mawAscension(rules, caster, MawAscensionUse::CastTime).skill);
}

MawSpellDice shared(const MawRules &rules, const Character &caster, MawSpellDice dice)
{
    const double share = castShare(rules, caster);
    dice.diceMax = int(mawRound(dice.diceMax * share));
    dice.add = int(mawRound(dice.add * share));
    return dice;
}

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
    // MAW's Fire Bolt (spellPowers[2]): 8 + 1-2 per point, 2 mana at every mastery.
    SpellEntry spell;
    spell.id = 2;
    spell.damageDiceMin = 1;
    spell.damageDiceSides = 2;
    spell.damageBase = 8;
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
    // Fire Bolt at Ascension 20 and Fire 20: flat 8 x 0.85 x 7 x 1.015^20 x 0.7 = 44.88, x 1.538 = 69; top 2 x 0.665
    // x 1.4 x 1.4 x 1.015^20 x 0.7 = 2.458, x 1.538 + 0.538 x 1 = 4.32 = 4; the low end stays 1.
    const MawSpellDice dice = MawAusteritySpell.dice({1, 2, 8}, 20, 20, 2);
    CHECK_EQ(dice.diceMin, 1);
    CHECK_EQ(dice.diceMax, 4);
    CHECK_EQ(dice.add, 69);
    // The average roll takes the whole boost: (1 + top) / 2 = boost x (1 + 2.458) / 2 before rounding.
    const double boost = MawAusteritySpell.cheapBoost(20, 2);
    const double top = 2 * MawAusteritySpell.diceScale(20, 20) * MawSpellDamageMultiplier;
    CHECK_EQ((1 + top * boost + (boost - 1)) / 2, doctest::Approx(boost * (1 + top) / 2));
    // No boost at the reference cost; the school term alone separates two casters of the same Ascension.
    const MawSpellDice untrained = MawAusteritySpell.dice({1, 2, 8}, 20, 0, 30);
    CHECK_EQ(untrained.diceMax, 2);
    CHECK_EQ(untrained.add, 45);
    // The Ascension popup's parts: (1 + 0.015 a^2) 1.015^a and (1 + 0.02 a) 1.015^a.
    CHECK_EQ(MawAusteritySpell.addAscension(20), doctest::Approx(7 * std::pow(1.015, 20)));
    CHECK_EQ(MawAusteritySpell.diceAscension(20), doctest::Approx(1.4 * std::pow(1.015, 20)));
}

TEST_CASE("MAW sync 37601b87 A1, A2: the caster's dice take Austerity's formula; focus first, other modes unchanged")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellEntry spell = fireBolt();

    // Unfocused (Meditation as high as Ascension), Fire 20 trained: the school counts, its item bonus does not.
    Character sorcerer = caster("Sorcerer", 20, 20);
    sorcerer.skills["FireMagic"] = {"FireMagic", 20, SkillMastery::Grandmaster};
    sorcerer.itemSkillBonuses["FireMagic"] = 30;
    // MAW's 4 and 69, at the cast's share of 1 / 1.016^20.
    const MawSpellDice dice = mawCasterSpellDice(austerity, sorcerer, spell).value();
    CHECK_EQ(dice.diceMin, 1);
    CHECK_EQ(dice.diceMax, 3);
    CHECK_EQ(dice.add, 50);

    // Ascension's item bonus counts.
    Character withItems = sorcerer;
    withItems.itemSkillBonuses["Learning"] = 10;
    const MawSpellDice itemDice = shared(austerity, withItems, MawAusteritySpell.dice({1, 2, 8}, 30, 20, 2));
    CHECK_EQ(mawCasterSpellDice(austerity, withItems, spell)->add, itemDice.add);

    // Every other mode keeps MAW's formula (c63f2610).
    const MawSpellDice normal = shared(maw, sorcerer, mawAscendedSpellDice({1, 2, 8}, 20));
    CHECK_EQ(mawCasterSpellDice(maw, sorcerer, spell)->diceMax, normal.diceMax);
    CHECK_EQ(mawCasterSpellDice(maw, sorcerer, spell)->add, normal.add);

    // A focused caster keeps the focused curves: MAW checks focus first (zzMaw-Spells.lua:2321-2331).
    Character focused = sorcerer;
    focused.skills.erase("Meditation");
    const MawSpellDice focusedDice = shared(austerity, focused, mawFocusedSpellDice({1, 2, 8}, 20));
    CHECK_EQ(mawCasterSpellDice(austerity, focused, spell)->diceMax, focusedDice.diceMax);
    CHECK_EQ(mawCasterSpellDice(austerity, focused, spell)->add, focusedDice.add);

    // An Elementalist's Ascension is the average of the four elements, at Fire's school.
    Character elementalist = caster("Elementalist", 0, 0);
    elementalist.skills["FireMagic"] = {"FireMagic", 20, SkillMastery::Grandmaster};
    elementalist.skills["AirMagic"] = {"AirMagic", 12, SkillMastery::Grandmaster};
    const MawSpellDice elementDice = shared(austerity, elementalist, MawAusteritySpell.dice({1, 2, 8}, 8, 20, 2));
    CHECK_EQ(mawCasterSpellDice(austerity, elementalist, spell)->add, elementDice.add);
}

TEST_CASE("MAW sync 37601b87 A4: the Ascension popup shows Austerity's Ascension part")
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
    // Austerity: (1 + 0.015 x 400) x 1.015^20 = +843 %, 1.4 x 1.015^20 = +89 %; MAW: 5 x 1.02^20 = +643 %, 1.4 x
    // 1.02^20 = +108 %; each over the cast's 1.016^20.
    CHECK(learning(austerity).find("Spell damage: +586 % base, +37 % per point of skill") != std::string::npos);
    CHECK(learning(maw).find("Spell damage: +441 % base, +51 % per point of skill") != std::string::npos);
}

TEST_CASE("MAW sync 37601b87 C7: an Austerity Shaman's damage spells get no Ascension and cost by the schools")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Character member = shaman("Shaman", 10);
    member.itemSkillBonuses["Learning"] = 5;
    const SpellEntry spell = fireBolt();

    // The roll reads Learning with items (5), Fire 10 as the school; elsewhere the schools' 70 / 7 plus the items'
    // 5 (DEVIATIONS 199).
    CHECK_EQ(mawAscension(austerity, member, MawAscensionUse::Damage).skill, doctest::Approx(5));
    CHECK_EQ(mawAscension(maw, member, MawAscensionUse::Damage).skill, doctest::Approx(15));
    CHECK_EQ(mawAscension(austerity, member, MawAscensionUse::Heal).skill, doctest::Approx(10));
    const MawSpellDice dice = shared(austerity, member, MawAusteritySpell.dice({1, 2, 8}, 5, 10, 2));
    CHECK_EQ(mawCasterSpellDice(austerity, member, spell)->add, dice.add);
    CHECK_EQ(mawCasterSpellDice(austerity, member, spell)->diceMax, dice.diceMax);
    CHECK_EQ(mawCasterSpellDice(maw, member, spell)->add, shared(maw, member, mawAscendedSpellDice({1, 2, 8}, 15)).add);

    // Damage: the table's x (1 + 70 / 200)^2 = 20 x 1.8225 = 36.45, up to 37, before the cast's share. Elsewhere
    // Ascension's growth.
    const SpellRules &austeritySpells = austerity.gameRules().spells;
    const SpellRules &mawSpells = maw.gameRules().spells;
    CHECK_EQ(austeritySpells.manaCost(castOf(member, spell, SkillMastery::Grandmaster), 20),
        int(std::ceil(20 * 1.8225 * castShare(austerity, member))));
    CHECK_EQ(mawSpells.manaCost(castOf(member, spell, SkillMastery::Grandmaster), 20),
        mawSpellManaCost(MawSpellCategory::Damage, 20, 10, SkillMastery::Grandmaster, castShare(maw, member)));

    // Heals keep Ascension's growth and cost x (1 + 70 / 400) more; Power Cure does not.
    SpellEntry heal = spell;
    heal.id = 68;
    const auto healCost = [&](const MawRules &rules)
    {
        return mawSpellManaCost(MawSpellCategory::Heal, mawHealSpell(68, SkillMastery::Grandmaster, false)->cost, 10,
            SkillMastery::Grandmaster, castShare(rules, member));
    };
    CHECK_EQ(mawSpells.manaCost(castOf(member, heal, SkillMastery::Grandmaster), 8), healCost(maw));
    CHECK_EQ(austeritySpells.manaCost(castOf(member, heal, SkillMastery::Grandmaster), 8),
        int(std::floor(healCost(austerity) * 1.175 + 0.5)));
    SpellEntry powerCure = spell;
    powerCure.id = 77;
    CHECK_EQ(austeritySpells.manaCost(castOf(member, powerCure, SkillMastery::Grandmaster), 30),
        mawSpells.manaCost(castOf(member, powerCure, SkillMastery::Grandmaster), 30));
}

TEST_CASE("MAW sync 37601b87 C7: an Austerity Shaman's Fire, Earth and Water hold steady shares of the reference rank")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    // R = 0.81 x the expected skill at the character's level 50.
    Character member = shaman("Shaman", 0);
    const double reference = 0.81 * austerity.model(1).skill(50);
    CHECK_EQ(mawShamanSchoolReference(austerity, member), doctest::Approx(reference));
    member.skills["FireMagic"] = {"FireMagic", 19, SkillMastery::Grandmaster};
    member.skills["EarthMagic"] = {"EarthMagic", 12, SkillMastery::Grandmaster};
    member.skills["WaterMagic"] = {"WaterMagic", 15, SkillMastery::Grandmaster};
    member.skills["SpiritMagic"] = {"SpiritMagic", 20, SkillMastery::Grandmaster};
    const double fire = std::pow(19 / reference, 2);
    const double earth = std::pow(12 / reference, 2);
    CHECK_EQ(mawShamanSchoolFactor(austerity, member, "FireMagic"), doctest::Approx(fire));

    // Earth: no flat damage, the melee damage x (1 + 0.15 (s/R)^2) after Spirit's 1 + s/100.
    CHECK_EQ(mawClassMeleeFlatDamage(austerity, member), doctest::Approx(0));
    CHECK_EQ(mawClassMeleeFlatDamage(maw, member), doctest::Approx(12 * 4 / 2.0));
    CHECK_EQ(mawClassMeleeMultiplier(austerity, member), doctest::Approx(1.2 * (1 + 0.15 * earth)));
    CHECK_EQ(mawClassMeleeMultiplier(maw, member), doctest::Approx(1.2));

    // Water: a quarter of an average hit at the party's level (L + 1) x (s/R)^2.
    const MawClassDefense defense = mawClassDefense(austerity, member, 1);
    MawBalanceModel &model = austerity.model(1);
    const double level = std::max(1.0, austerity.state().totalLevel());
    const double averageTaken = (model.physicalDamageTaken(level + 1) + model.magicDamageTaken(level + 1)) / 2;
    CHECK_EQ(defense.flatReduction,
        doctest::Approx(std::floor(
            model.monsterDamage(level + 1) * averageTaken * 0.25 * std::pow(15 / reference, 2) + 0.5)));
    CHECK_EQ(defense.physicalCutSkill, doctest::Approx(mawClassDefense(maw, member, 1).physicalCutSkill));

    // Fire: 15 % x (s/R)^2 of the weapon hit as fire; elsewhere a thousandth of the target's health, at least the
    // skill.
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
        doctest::Approx(austerityBlow.damage * 0.15 * fire).epsilon(0.02));
    CHECK_EQ(blow(maw).rulesElementalDamage.fire, 19);
}

TEST_CASE("MAW sync 37601b87 C7: the Austerity Shaman line has one HP per level less and Dagger only to Expert")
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
        // 25 + factor x (level + Endurance's effect): the same multiplier, one factor point apart.
        CHECK_EQ((mawHealth - 25) * (perLevel - 1), (austerityHealth - 25) * perLevel);
        CHECK_LT(austerityHealth, mawHealth);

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

TEST_CASE("MAW sync 37601b87 C7: the Austerity Shaman's school popups name the steady shares")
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
    const SkillTooltipText table = {"Table description.", {"N", "E", "M", "G"}};

    const auto popup = [&](const MawRules &rules, const char *pSkill)
    {
        const SkillTooltipText text = rules.gameRules().skills.skillTooltip(party, party.members()[0], pSkill, table);
        CHECK(text.description.find('{') == std::string::npos);
        return withoutColor(text.description);
    };
    CHECK(popup(austerity, "FireMagic").find("of the weapon hit as fire damage") != std::string::npos);
    CHECK(popup(austerity, "EarthMagic").find("growing with the square of your skill") != std::string::npos);
    CHECK(popup(austerity, "WaterMagic").find("never below a quarter of the hit") != std::string::npos);
    CHECK(popup(austerity, "AirMagic").find("Damage spells get no Ascension") != std::string::npos);
    CHECK(popup(maw, "FireMagic").find("current hit points") != std::string::npos);
    CHECK(popup(maw, "EarthMagic").find("extra damage per point") != std::string::npos);
}
