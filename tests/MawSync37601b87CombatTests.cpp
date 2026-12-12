// The combat and model rows of the MAW 37601b87 sync (devdocs/maw/UPSTREAM_SYNC_37601b87.md): Carnage split by target
// count (B1, I2), legendary 29's speed stacks (B2), legendary 26's shared crit (B4), the hit tables, the model
// statistic and order (B5, B6, B8, B9), monster HP x resistance factor (B7), sheet power per 100 ticks (B10), the
// turn-based recovery floor (B11), the Spear stack (K1), the heal pick (K2), revive recovery (K3), legendary 36 (I1)
// and the total-damage message (O3).
#include "doctest/doctest.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/party/Party.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/maw/MawBalanceModel.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawExperienceRules.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawMonsterRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MonsterTable.h"
#include "tests/RegressionGameData.h"

#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <random>
#include <string>

using namespace OpenYAMM::Game;

namespace
{
MawItemData installedItemData()
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/items.yml");
    const std::string text((std::istreambuf_iterator<char>(input)), std::istreambuf_iterator<char>());
    MawItemData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(text, error), error);
    return data;
}

void wearLegendary(Character &character, int affixId)
{
    character.equipment.amulet = 1;
    character.equipmentRuntime.amulet.rulesetFields.legendaryAffixId = uint16_t(affixId);
}

Character partyMember(const std::string &name, int health)
{
    Character member;
    member.name = name;
    member.className = "Knight";
    member.level = 50;
    member.maxHealth = 100;
    member.health = health;
    member.endurance = 100;
    member.birthYear = CharacterAgeReferenceYear - 30;
    return member;
}

Party partyOf(const GameRules &rules, const std::vector<Character> &members)
{
    PartySeed seed;
    seed.members = members;
    Party party;
    party.seed(seed);
    party.setRules(&rules);

    for (size_t index = 0; index < members.size(); ++index)
    {
        party.member(index)->health = members[index].health;
        party.member(index)->conditions = members[index].conditions;
    }

    return party;
}

MawModelConfig difficultyConfig(int difficulty)
{
    MawModelConfig config;
    config.difficulty = difficulty;
    config.partyCount = 5;
    return config;
}
}

TEST_CASE("MAW sync 37601b87 B1: a Carnage arrow's share falls with the monsters its explosion reaches")
{
    // max(0.4, 1 / (n x the area multiplier)): whole on one monster, halved on two, never below 40 % (carnageHitMult).
    for (int difficulty = 1; difficulty <= 9; ++difficulty)
    {
        CAPTURE(difficulty);
        const double area = mawDensityAreaMultiplier(difficulty);

        for (int targets = 0; targets <= 6; ++targets)
        {
            CAPTURE(targets);
            CHECK(mawCarnageShare(targets, difficulty)
                == doctest::Approx(std::max(0.4, 1 / (std::max(targets, 1) * area))));
        }
    }

    CHECK(mawCarnageShare(1, 3) == doctest::Approx(1.0 / mawDensityAreaMultiplier(3)));
    CHECK(mawCarnageShare(5, 3) == doctest::Approx(0.4));

    // The count: the monsters the area impact damages and the one the arrow struck.
    GameplayProjectileService::ProjectileFrameResult frame;
    CHECK_EQ(GameplayProjectileService::impactMonsterCount(frame), 0);
    frame.directActorImpact = GameplayProjectileService::ProjectileDirectActorImpact{};
    CHECK_EQ(GameplayProjectileService::impactMonsterCount(frame), 1);
    GameplayProjectileService::ProjectileFrameAreaImpactResult area;
    area.impact.actorHits.resize(2);
    frame.areaImpact = area;
    CHECK_EQ(GameplayProjectileService::impactMonsterCount(frame), 3);
}

TEST_CASE("MAW sync 37601b87 B1: a Carnage hit takes its share where it strikes, the shot stays whole")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    const CombatRules &combat = rules.gameRules().combat;
    const int difficulty = mawModelConfig(RulesetOptions{}, 5).difficulty;
    const double area = mawDensityAreaMultiplier(difficulty);
    Character archer;
    archer.className = "Archer";
    archer.level = 20;
    archer.equipment.bow = 56;
    archer.skills["Bow"] = {"Bow", 10, SkillMastery::Expert};

    const auto hitWith = [&](bool carnage, int targets)
    {
        MonsterDamageHit hit;
        hit.amount = 1000;
        hit.pMissileAttacker = &archer;
        hit.pItemTable = &items;
        hit.carnageArrow = carnage;
        hit.carnageTargets = targets;
        std::mt19937 rng(7);
        hit.pRng = &rng;
        return combat.damageToMonster(hit);
    };

    // The area density applies after the share, as stage_aoeDensity does.
    const int plain = hitWith(false, 0);
    REQUIRE(plain > 100);
    CHECK(hitWith(true, 1) == doctest::Approx(plain * area * mawCarnageShare(1, difficulty)).epsilon(0.01));
    CHECK(hitWith(true, 2) == doctest::Approx(plain * area * mawCarnageShare(2, difficulty)).epsilon(0.01));
    CHECK(hitWith(true, 6) == doctest::Approx(plain * area * 0.4).epsilon(0.01));
    CHECK(hitWith(true, 2) < hitWith(true, 1));
}

TEST_CASE("MAW sync 37601b87 B2: legendary 29's stack is the hit's speed, less for arrows")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character member;
    member.className = "Archer";
    member.level = 30;
    member.speed = 60;
    member.skills["Learning"] = {"Learning", 10, SkillMastery::Expert};
    const double melee = mawCharacterAttackDelay(rules, member, items, CharacterAttackMode::Melee, 0).damageMultiplier;
    const double bow = mawCharacterAttackDelay(rules, member, items, CharacterAttackMode::Bow, 0).damageMultiplier;

    CHECK(mawLegendaryDamageTakenStack(rules, member, items, true, 0, false, false) == doctest::Approx(melee));
    CHECK(mawLegendaryDamageTakenStack(rules, member, items, false, 0, true, false) == doctest::Approx(melee));
    CHECK(mawLegendaryDamageTakenStack(rules, member, items, false, 0, false, false) == doctest::Approx(bow * 0.5));
    CHECK(mawLegendaryDamageTakenStack(rules, member, items, false, 0, false, true) == doctest::Approx(bow * 0.25));
    // A spell: MAW's 1.015^Learning, at the cast's share of 1 / 1.016^Learning (user, 2026-12-08).
    CHECK(mawLegendaryDamageTakenStack(rules, member, items, false, 11, false, false)
        == doctest::Approx(std::pow(1.015, 10) / std::pow(1.016, 10)));

    // A Death Knight's spell counts the melee speed.
    member.className = "DeathKnight";
    const double knightMelee =
        mawCharacterAttackDelay(rules, member, items, CharacterAttackMode::Melee, 0).damageMultiplier;
    CHECK(mawLegendaryDamageTakenStack(rules, member, items, false, 11, false, false)
        == doctest::Approx(knightMelee));
}

TEST_CASE("MAW sync 37601b87 B4: legendary 26's enchantments crit with the shot, drawing nothing of their own")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    Character archer;
    archer.className = "Archer";
    archer.level = 50;
    archer.luck = 300;
    archer.equipment.bow = 56;
    archer.equipmentRuntime.bow.specialEnchantId = 12;
    archer.equipmentRuntime.bow.rulesetFields.itemPower = 10;
    archer.skills["Bow"] = {"Bow", 10, SkillMastery::Expert};
    Character wearer = archer;
    wearLegendary(wearer, 26);

    const auto shoot = [&](const Character &character, uint32_t seed)
    {
        CharacterAttackResult attack;
        attack.mode = CharacterAttackMode::Bow;
        attack.canAttack = true;
        CharacterAttackOnMonster context;
        context.pCharacter = &character;
        context.pItemTable = &items;
        context.minimumDamage = 100;
        context.maximumDamage = 200;
        std::mt19937 rng(seed);
        context.pRng = &rng;
        rules.gameRules().combat.resolveCharacterAttack(attack, context);
        return attack;
    };

    // The same draws with and without the affix: a hit that does not crit is the same, one that crits is larger.
    int crits = 0;
    int plainHits = 0;

    for (uint32_t seed = 1; seed <= 200; ++seed)
    {
        CAPTURE(seed);
        const CharacterAttackResult plain = shoot(archer, seed);
        const CharacterAttackResult legendary = shoot(wearer, seed);
        REQUIRE_EQ(plain.criticalDamage, legendary.criticalDamage);

        if (plain.criticalDamage)
        {
            ++crits;
            CHECK(legendary.damage > plain.damage);
        }
        else
        {
            ++plainHits;
            CHECK_EQ(legendary.damage, plain.damage);
        }
    }

    CHECK(crits > 0);
    CHECK(plainHits > 0);
}

TEST_CASE("MAW sync 37601b87 B5, B6: monster HP in hits and hits to kill a character by difficulty")
{
    constexpr std::array<double, 10> monsterHits = {0, 1, 1.5, 2, 2.5, 2.7, 3, 3.2, 3.4, 3.6};
    constexpr std::array<double, 10> characterHits = {0, 14, 10, 7, 6, 5, 4.5, 4, 3.6, 3.2};

    for (int difficulty = 1; difficulty <= 9; ++difficulty)
    {
        CAPTURE(difficulty);
        MawBalanceModel model(difficultyConfig(difficulty));

        for (const double level : {20.0, 100.0})
        {
            CHECK(model.monsterHealth(level) / model.power(level) == doctest::Approx(monsterHits[size_t(difficulty)]));
            CHECK(model.vitality(level) / model.monsterDamage(level)
                == doctest::Approx(characterHits[size_t(difficulty)]));
        }
    }

    // Austerity keeps its own tables (Estimates.lua:746, 503).
    MawModelConfig austerity = difficultyConfig(5);
    austerity.austerity = true;
    MawBalanceModel model(austerity);
    CHECK(model.monsterHealth(50) / model.power(50) == doctest::Approx(8));
    CHECK(model.vitality(50) / model.monsterDamage(50) == doctest::Approx(3));
}

TEST_CASE("MAW sync 37601b87 B8: the caster's statistic, as MAW's Lua estimates it")
{
    // estimateStat(level) and estimateStat(level, true) at 3c6c990f, party of one, MAW difficulty (the balance-model
    // harness, devdocs/maw/harness/mawmon/lua/harness.lua).
    MawModelConfig config = difficultyConfig(3);
    config.partyCount = 1;
    MawBalanceModel model(config);
    CHECK(model.stat(50) == doctest::Approx(67.482837).epsilon(1e-6));
    CHECK(model.stat(50, true) == doctest::Approx(76.1442).epsilon(1e-5));
    CHECK(model.stat(150) == doctest::Approx(192.709).epsilon(1e-5));
    CHECK(model.stat(150, true) == doctest::Approx(227.232).epsilon(1e-5));
    CHECK(model.weaponLevelDamage(50, true, 0) == doctest::Approx(151.625).epsilon(1e-5));
    CHECK(model.weaponLevelDamage(150, true, 0) == doctest::Approx(582.118).epsilon(1e-5));
}

TEST_CASE("MAW sync 37601b87 B7: monster HP carries its row's resistance factor, kill experience does not")
{
    MonsterTable::MonsterStatsEntry stats;
    CHECK(mawMonsterResistanceHealthFactor(stats) == doctest::Approx(1.0));

    // Physical 100 halves what it takes; the nine elements at 0 take it whole: sqrt((0.5 + 1) / 2).
    stats.physicalResistance = 100;
    CHECK(mawMonsterResistanceHealthFactor(stats) == doctest::Approx(std::sqrt(0.75)));

    // Resistances count up to 200; an immunity is a quarter like 200.
    stats.physicalResistance = 0;
    stats.fireResistance = 200;
    stats.airResistance = 200;
    stats.waterResistance = 200;
    stats.earthResistance = 200;
    stats.spiritResistance = 200;
    stats.mindResistance = 200;
    stats.bodyResistance = 200;
    stats.lightResistance = 200;
    stats.darkResistance = 200;
    const double capped = mawMonsterResistanceHealthFactor(stats);
    CHECK(capped == doctest::Approx(std::sqrt((1 + 0.25) / 2)));
    stats.fireResistance = 10000;
    CHECK(mawMonsterResistanceHealthFactor(stats) == doctest::Approx(capped));

    // The kill reads the HP without the factor (zzzMaw_Experience.lua:193).
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character member = partyMember("Killer", 100);
    const double award = mawMemberKillExperience(rules, member, 1, 10, 500).award;
    REQUIRE(award > 0);
    CHECK(mawMemberKillExperience(rules, member, 1, 10, 1000, 2.0).award == doctest::Approx(award));

    RulesetOptions options;
    options.doomfall = {.difficulty = 4, .density = 3};
    rules.setOptions(options);
    CHECK(mawMemberKillExperience(rules, member, 1, 10, 2000, 2.0).award == doctest::Approx(award * 0.48));
    options.doomfall.densityRewards = false;
    rules.setOptions(options);
    CHECK(mawMemberKillExperience(rules, member, 1, 10, 2000, 2.0).award == doctest::Approx(award * 1.2));
    const double cappedXp = (member.level + 1) * 1000.0;
    CHECK(mawMemberKillExperience(rules, member, 1, 1e9, 2000, 2.0).award == doctest::Approx(cappedXp * 1.2));
}

TEST_CASE("MAW sync 37601b87 B11, K3: the turn-based recovery floor and the recovery after a revive")
{
    const CombatRules standard;
    CHECK_EQ(standard.turnBasedMinimumRecoveryTicks(), 30);
    CHECK_EQ(standard.reviveRecoverySeconds(CharacterCondition::Dead), 0.0f);

    MawRules rules(RulesetOptions{}, MawMapLevels{});
    const CombatRules &combat = rules.gameRules().combat;
    CHECK_EQ(combat.turnBasedMinimumRecoveryTicks(), 1);
    // 60, 120 and 180 ticks, as a blow's ticks become seconds.
    const float tick = combat.reviveRecoverySeconds(CharacterCondition::Unconscious) / 60;
    REQUIRE(tick > 0.0f);
    CHECK(combat.reviveRecoverySeconds(CharacterCondition::Dead) == doctest::Approx(120 * tick));
    CHECK(combat.reviveRecoverySeconds(CharacterCondition::Eradicated) == doctest::Approx(180 * tick));
    CHECK(tick == doctest::Approx(2.133333 / 128).epsilon(1e-4));

    // A heal that wakes a member leaves the recovery; one that does not wake, or regeneration, leaves none.
    Character down = partyMember("Down", -5);
    down.conditions.set(size_t(CharacterCondition::Unconscious));
    Party party = partyOf(rules.gameRules(), {down, down, down});
    REQUIRE(party.members()[0].conditions.test(size_t(CharacterCondition::Unconscious)));
    party.healMember(0, 2);
    CHECK_EQ(party.members()[0].recoverySecondsRemaining, 0.0f);
    party.healMember(0, 20);
    CHECK_FALSE(party.members()[0].conditions.test(size_t(CharacterCondition::Unconscious)));
    CHECK(party.members()[0].recoverySecondsRemaining == doctest::Approx(60 * tick));
    party.healMember(1, 20, true);
    CHECK_EQ(party.members()[1].recoverySecondsRemaining, 0.0f);

    // Never shorter than what it already is.
    party.member(2)->recoverySecondsRemaining = 5.0f;
    party.healMember(2, 20);
    CHECK_EQ(party.members()[2].recoverySecondsRemaining, 5.0f);

    // A revive from death leaves 120 ticks, from eradication 180.
    Character dead = partyMember("Dead", 0);
    dead.conditions.set(size_t(CharacterCondition::Dead));
    Character gone = partyMember("Gone", 0);
    gone.conditions.set(size_t(CharacterCondition::Eradicated));
    Party fallen = partyOf(rules.gameRules(), {dead, gone});
    REQUIRE(fallen.reviveMember(0, 10, false));
    REQUIRE(fallen.reviveMember(1, 10, false));
    CHECK(fallen.members()[0].recoverySecondsRemaining == doctest::Approx(120 * tick));
    CHECK(fallen.members()[1].recoverySecondsRemaining == doctest::Approx(180 * tick));

    // Standard leaves none.
    Party standardParty = partyOf(standardGameRules(), {dead});
    REQUIRE(standardParty.reviveMember(0, 10, false));
    CHECK_EQ(standardParty.members()[0].recoverySecondsRemaining, 0.0f);
}

TEST_CASE("MAW sync 37601b87 K1: the Grandmaster Spear stack is (3 + 0.03 s) x the melee speed")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ItemTable &items = OpenYAMM::Tests::regressionGameData().itemTable;
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character lancer;
    lancer.className = "Knight";
    lancer.level = 40;
    lancer.skills["Spear"] = {"Spear", 20, SkillMastery::Grandmaster};
    const double melee = mawCharacterAttackDelay(rules, lancer, items, CharacterAttackMode::Melee, 0).damageMultiplier;
    CHECK(mawSpearStackPercent(rules, lancer, items) == doctest::Approx((3 + 0.03 * 20) * melee));
}

TEST_CASE("MAW sync 37601b87 K2: a heal of the most hurt goes to the downed member closest to waking")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{});

    // Nobody down: the lowest share of HP.
    {
        Party party = partyOf(rules.gameRules(), {partyMember("A", 80), partyMember("B", 30), partyMember("C", 60)});
        CHECK_EQ(mawMostHurtMember(party), std::optional<size_t>(1));
    }

    // Two down: the one at -3, not the one at -40; the dead are passed over.
    {
        Character deep = partyMember("Deep", -40);
        deep.conditions.set(size_t(CharacterCondition::Unconscious));
        Character shallow = partyMember("Shallow", -3);
        shallow.conditions.set(size_t(CharacterCondition::Unconscious));
        Character dead = partyMember("Dead", -10);
        dead.conditions.set(size_t(CharacterCondition::Dead));
        Party party = partyOf(rules.gameRules(), {partyMember("Up", 10), deep, dead, shallow});
        CHECK_EQ(mawMostHurtMember(party), std::optional<size_t>(3));
    }
}

TEST_CASE("MAW sync 37601b87 I1: legendary 36 makes a blow's enchantments physical")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    CHECK_EQ(MawLegendaryAffixCount, 26);
    CHECK_EQ(rules.itemData().legendaryAffixText(36), "Your weapon enchants deal physical damage instead");
    const CombatRules &combat = rules.gameRules().combat;

    const auto blow = [&](const Character &attacker, int fireResistance)
    {
        MonsterDamageHit hit;
        hit.amount = 500;
        hit.pMeleeAttacker = &attacker;
        ElementalDamageBonuses elements;
        elements.fire = 300;
        hit.weaponElements = elements;
        hit.resistances.fire = fireResistance;
        std::mt19937 rng(3);
        hit.pRng = &rng;
        return combat.damageToMonster(hit);
    };

    Character plain;
    plain.className = "Knight";
    Character wearer = plain;
    wearLegendary(wearer, 36);

    // A fire-proof monster shrugs off the fire part, unless it is physical.
    CHECK(blow(plain, 200) < blow(plain, 0));
    CHECK_EQ(blow(wearer, 200), blow(plain, 0));
}

TEST_CASE("MAW sync 37601b87 I2, O3: Carnage's text and the total of its explosions")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    InventoryItem bow;
    bow.objectDescriptionId = 56;
    bow.specialEnchantId = 3;
    REQUIRE(gameData.specialItemEnchantTable.get(3) != nullptr);
    REQUIRE(gameData.specialItemEnchantTable.get(3)->kind == SpecialItemEnchantKind::Carnage);
    const std::string text = rules.itemRules().specialText(bow, *gameData.itemTable.get(56),
        &gameData.standardItemEnchantTable, &gameData.specialItemEnchantTable, nullptr);
    CHECK_EQ(text, "Explosive Impact! (full damage to a single target, split among more targets, at least 40% each)");

    // A Carnage arrow that reached two monsters tells its total, as a spell does; one monster is a plain shot.
    PartyHitStatus status;
    status.attackerName = "Archer";
    status.targetName = "Goblin";
    status.damage = 120;
    status.missile = true;
    status.monstersHit = 2;
    CHECK_EQ(rules.gameRules().combat.partyHitStatusText(status).value_or(""),
        "Archer hits for a total of 120 points!");
    status.monstersHit = 1;
    CHECK_EQ(rules.gameRules().combat.partyHitStatusText(status).value_or(""), "Archer shoots Goblin for 120 points!");
}
