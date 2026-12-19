#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/coop/CoopCharacter.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameMechanics.h"
#include "game/maps/SaveSections.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/party/SpellCooldowns.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSoloTalents.h"

#include <algorithm>
#include <cmath>
#include <random>
#include <filesystem>
#include <memory>
#include <string>
#include <vector>

// The class bars (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 2): the Barbarian's rage and the Jarl's
// Runic Power in place of spell points, read from the advanced_classes layer's class_resources.yml.
namespace
{
using namespace OpenYAMM::Game;

// The engine tables under a ruleset, the layers' with them (the class registry and the bars bound while they live).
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

Character member(const std::string &className)
{
    Character character;
    character.name = className;
    character.className = className;
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;
    return character;
}

// The first item of a weapon skill in the item table.
uint32_t weaponOf(const ItemTable &items, const std::string &skill)
{
    for (const ItemDefinition &item : items.entries())
    {
        if (item.itemId != 0 && canonicalSkillName(item.skillGroup) == skill)
        {
            return item.itemId;
        }
    }

    FAIL("no " << skill << " in the item table");
    return 0;
}

const char *const Yaml = R"(
resources:
  - id: fury
    name: Fury
    description: Test bar.
    class_kinds: [22]
    colors: ["#ff0000", "#800000", "#400000"]
    maximum: 50
    gain:
      per_recovery_second: 10
      limit_per_second: 25
      blow_weapons: [Axe]
      per_hand: true
      off_hand_share: 0.25
      per_hit_taken: 3
      per_health_percent_taken: 0.5
      hit_taken_cap: 12
      per_kill: 7
      low_health: {below: 0.25, multiplier: 2}
    drain: {per_second: 2, after_seconds: 1}
    damage_cap_percent: 30
    enrage: {max_percent: 20, half_at: 25, seconds: 6, stacks: true}
)";
}

TEST_CASE("a class_resources.yml reads every field, and a later layer's bar takes a class kind over")
{
    std::string error;
    const std::optional<ClassResourceTable> table = ClassResourceTable::parse(Yaml, error);
    REQUIRE_MESSAGE(table.has_value(), error);
    const ClassResourceDefinition *pFury = table->forClassKind(22);
    REQUIRE(pFury != nullptr);
    CHECK_EQ(pFury->id, "fury");
    CHECK_EQ(pFury->name, "Fury");
    CHECK_EQ(pFury->colors[0], 0xff0000u);
    CHECK_EQ(pFury->colors[2], 0x400000u);
    CHECK_EQ(pFury->maximum, doctest::Approx(50.0f));
    CHECK_EQ(pFury->perRecoverySecond, doctest::Approx(10.0f));
    CHECK_EQ(pFury->limitPerSecond, doctest::Approx(25.0f));
    CHECK_EQ(pFury->damageCapPercent, doctest::Approx(30.0f));
    CHECK_EQ(pFury->blowWeapons, std::vector<std::string>{"Axe"});
    CHECK(pFury->perHand);
    CHECK_EQ(pFury->offHandShare, doctest::Approx(0.25f));
    CHECK_EQ(pFury->perHitTaken, doctest::Approx(3.0f));
    CHECK_EQ(pFury->perHealthPercentTaken, doctest::Approx(0.5f));
    CHECK_EQ(pFury->hitTakenCap, doctest::Approx(12.0f));
    CHECK_EQ(pFury->perKill, doctest::Approx(7.0f));
    CHECK_EQ(pFury->lowHealthShare, doctest::Approx(0.25f));
    CHECK_EQ(pFury->lowHealthMultiplier, doctest::Approx(2.0f));
    CHECK_EQ(pFury->drainPerSecond, doctest::Approx(2.0f));
    CHECK_EQ(pFury->drainDelaySeconds, doctest::Approx(1.0f));
    CHECK_EQ(pFury->enrageMaxPercent, doctest::Approx(20.0f));
    CHECK_EQ(pFury->enrageHalfAt, doctest::Approx(25.0f));
    CHECK_EQ(pFury->enrageSeconds, doctest::Approx(6.0f));
    CHECK(pFury->enrageStacks);
    // Enrage needs all three numbers above 0.
    CHECK_FALSE(ClassResourceTable::parse("resources:\n  - {id: bad, name: Bad, class_kinds: [22], colors: ['#010203',"
        " '#000000', '#000000'], enrage: {max_percent: 20, seconds: 6}}\n", error).has_value());
    CHECK_FALSE(pFury->armsRage);
    CHECK(table->forClassKind(23) == nullptr);

    ClassResourceTable merged = *table;
    std::optional<ClassResourceTable> later = ClassResourceTable::parse(
        "resources:\n  - {id: other, name: Other, class_kinds: [22, 23], colors: ['#010203', '#000000', '#000000']}\n",
        error);
    REQUIRE_MESSAGE(later.has_value(), error);
    merged.append(*later);
    REQUIRE(merged.forClassKind(22) != nullptr);
    CHECK_EQ(merged.forClassKind(22)->id, "other");
    CHECK_EQ(merged.forClassKind(23)->id, "other");

    CHECK_FALSE(ClassResourceTable::parse("resources: 3\n", error).has_value());
}

TEST_CASE("class bars under Standard: the shipped numbers, gains, the low-HP share, the cap, the drain and the bonuses")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const ItemTable &items = tables->loader.getItemTable();

    // The shipped layer: rage for the Barbarian line, Runic Power for the Jarl line, nothing for the Marksman.
    for (const char *pClass : {"Barbarian", "Warmonger", "Chieftain"})
    {
        const ClassResourceDefinition *pBar = classResourceOf(member(pClass));
        REQUIRE(pBar != nullptr);
        CHECK_EQ(pBar->id, "rage");
        CHECK(pBar->armsRage);
    }

    for (const char *pClass : {"Jarl", "Thane", "Warlord"})
    {
        const ClassResourceDefinition *pBar = classResourceOf(member(pClass));
        REQUIRE(pBar != nullptr);
        CHECK_EQ(pBar->id, "runic_power");
        CHECK(pBar->armsRage);
    }

    for (const char *pClass : {"Marksman", "Deadeye", "Knight", "Sorcerer"})
    {
        CHECK(classResourceOf(member(pClass)) == nullptr);
    }

    // World of Warcraft's rage rules for both bars (user, 2026-12-12): 6 a second of swing for the main hand, half for
    // the off hand, nothing for a kill, a 1.25-a-second drain after 4 s. Every hit taken: 3 + 1 a per cent of the full
    // HP it took, at most 25 (the user, 2026-12-12: "some minimal value + more if the blow is big"; three deciders).
    SUBCASE("rage: 6 a second of recovery, the off hand half, every hit 3 + 1 a per cent of HP, x1.5 below half HP")
    {
        Character barbarian = member("Barbarian");
        REQUIRE_EQ(Party::effectiveMaximumHealth(barbarian), 100);
        ClassResources::blowLanded(barbarian, &items, 1.0f, false, false);
        CHECK_EQ(barbarian.classResource, doctest::Approx(6.0f));
        ClassResources::hitTaken(barbarian, 2);
        CHECK_EQ(barbarian.classResource, doctest::Approx(11.0f));
        // The next hit fills too at once (no once-a-second gate), and holds the drain off.
        barbarian.classResourceIdleSeconds = 2.0f;
        ClassResources::hitTaken(barbarian, 1);
        CHECK_EQ(barbarian.classResource, doctest::Approx(15.0f));
        CHECK_EQ(barbarian.classResourceIdleSeconds, doctest::Approx(0.0f));
        ClassResources::advanceGainLimit(barbarian, 1.0f);
        // A heavy blow gives more: 3 + 15.
        ClassResources::hitTaken(barbarian, 15);
        CHECK_EQ(barbarian.classResource, doctest::Approx(33.0f));
        ClassResources::advanceGainLimit(barbarian, 1.0f);
        // A blow of 40 %: at most 25, and the 20-a-second guard binds first.
        ClassResources::hitTaken(barbarian, 40);
        CHECK_EQ(barbarian.classResource, doctest::Approx(53.0f));
        // No kill gain, by a blow or any other hit.
        ClassResources::killed(barbarian);
        CHECK_EQ(barbarian.classResource, doctest::Approx(53.0f));
        ClassResources::advanceGainLimit(barbarian, 1.0f);

        // A two-hander in each hand: the second is the off hand, 3 a second of recovery.
        const uint32_t axe = weaponOf(items, "Axe");
        barbarian.equipment.mainHand = axe;
        barbarian.equipment.offHand = axe;
        ClassResources::blowLanded(barbarian, &items, 1.0f, false, false);
        CHECK_EQ(barbarian.classResource, doctest::Approx(62.0f));
        // A half-second swing gives half; a talent's extra blow nothing, a kill nothing more.
        ClassResources::blowLanded(barbarian, &items, 0.5f, false, false);
        CHECK_EQ(barbarian.classResource, doctest::Approx(66.5f));
        ClassResources::blowLanded(barbarian, &items, 2.0f, true, true);
        CHECK_EQ(barbarian.classResource, doctest::Approx(66.5f));
        // The second's limit: 20 together (9 + 4.5 so far), 6.5 more fit.
        ClassResources::blowLanded(barbarian, &items, 1.0f, false, false);
        CHECK_EQ(barbarian.classResource, doctest::Approx(73.0f));
        ClassResources::advanceGainLimit(barbarian, 1.0f);

        // Below half health x1.5: a 4 % hit 7 x 1.5; then the swing's 13.5 finds 9.5 of the second's 20 left.
        barbarian.health = 49;
        ClassResources::hitTaken(barbarian, 4);
        CHECK_EQ(barbarian.classResource, doctest::Approx(83.5f));
        ClassResources::blowLanded(barbarian, &items, 1.0f, false, false);
        CHECK_EQ(barbarian.classResource, doctest::Approx(93.0f));
        for (int second = 0; second < 4; ++second)
        {
            ClassResources::advanceGainLimit(barbarian, 1.0f);
            ClassResources::blowLanded(barbarian, &items, 2.0f, false, false);
        }
        CHECK_EQ(barbarian.classResource, doctest::Approx(100.0f));
        CHECK(ClassResources::full(barbarian));
        CHECK_EQ(ClassResources::share(barbarian), doctest::Approx(1.0f));
    }

    SUBCASE("Runic Power: 6 a second of recovery for a mace in the main hand, 3 in the off hand, nothing for another")
    {
        Character jarl = member("Jarl");
        const uint32_t mace = weaponOf(items, "Mace");
        const uint32_t axe = weaponOf(items, "Axe");
        jarl.equipment.mainHand = mace;
        ClassResources::blowLanded(jarl, &items, 0.8f, false, false);
        CHECK_EQ(jarl.classResource, doctest::Approx(4.8f));
        ClassResources::advanceGainLimit(jarl, 1.0f);
        jarl.equipment.offHand = mace;
        ClassResources::blowLanded(jarl, &items, 0.8f, false, false);
        CHECK_EQ(jarl.classResource, doctest::Approx(12.0f));
        ClassResources::advanceGainLimit(jarl, 1.0f);
        jarl.equipment.mainHand = axe;
        jarl.equipment.offHand = 0;
        jarl.classResourceIdleSeconds = 3.0f;
        ClassResources::blowLanded(jarl, &items, 1.0f, false, false);
        CHECK_EQ(jarl.classResource, doctest::Approx(12.0f));
        // A blow that fills nothing still holds the drain off.
        CHECK_EQ(jarl.classResourceIdleSeconds, doctest::Approx(0.0f));
        // A lone mace in the off hand counts as the main hand's; a killing blow gives twice its gain (the user,
        // 2026-12-12).
        jarl.equipment.offHand = mace;
        ClassResources::blowLanded(jarl, &items, 1.0f, true, false);
        CHECK_EQ(jarl.classResource, doctest::Approx(24.0f));
        ClassResources::advanceGainLimit(jarl, 1.0f);
        // Only damage dealt fills it: a blow that took no HP (an energy shield took it whole) and hits taken give
        // nothing, at low HP too.
        ClassResources::blowLanded(jarl, &items, 1.0f, false, false, false);
        CHECK_EQ(jarl.classResource, doctest::Approx(24.0f));
        ClassResources::hitTaken(jarl, 5);
        CHECK_EQ(jarl.classResource, doctest::Approx(24.0f));
        jarl.health = 10;
        ClassResources::hitTaken(jarl, 5);
        CHECK_EQ(jarl.classResource, doctest::Approx(24.0f));
        // The Barbarian's rage still fills from a blow that took no HP: only Runic Power needs damage.
        Character barbarian = member("Barbarian");
        ClassResources::blowLanded(barbarian, &items, 1.0f, false, false, false);
        CHECK_GT(barbarian.classResource, 0.0f);
    }

    SUBCASE("the bar holds 4 seconds after the last fight, then drains 1.25 a second, in steps of any size")
    {
        Character barbarian = member("Barbarian");
        ClassResources::set(barbarian, 60.0f);
        ClassResources::update(barbarian, 3.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(60.0f));
        ClassResources::update(barbarian, 2.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(58.75f));
        ClassResources::update(barbarian, 1.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(57.5f));
        // A hit taken holds it again.
        ClassResources::hitTaken(barbarian, 2);
        ClassResources::update(barbarian, 4.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(62.5f));
        ClassResources::update(barbarian, 100.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(0.0f));
        ClassResources::set(barbarian, 400.0f);
        CHECK_EQ(barbarian.classResource, doctest::Approx(100.0f));
    }

    SUBCASE("no spell points, from any source")
    {
        for (const char *pClass : {"Barbarian", "Jarl", "Chieftain", "Warlord"})
        {
            Character character = member(pClass);
            character.maxSpellPoints = 40;
            character.permanentBonuses.maxSpellPoints = 10;
            character.magicalBonuses.maxSpellPoints = 25;
            CAPTURE(pClass);
            CHECK_EQ(GameMechanics::calculateEffectiveCharacterMaxSpellPoints(character), 0);
            CHECK_EQ(GameMechanics::calculateBaseCharacterMaxSpellPoints(
                         character, &tables->loader.getClassMultiplierTable()), 0);
        }

        Character marksman = member("Marksman");
        marksman.maxSpellPoints = 40;
        CHECK_EQ(GameMechanics::calculateEffectiveCharacterMaxSpellPoints(marksman), 40);
    }

    SUBCASE("Enrage (the user, 2026-12-12): a held bar gives nothing; a spend gives at most +20 %, less for less")
    {
        Character barbarian = member("Barbarian");
        ClassResources::set(barbarian, 100.0f);
        CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0));
        CHECK_EQ(ClassResources::recoveryScale(barbarian), doctest::Approx(1.0f));
        // The shipped curve: the user's +20 % at most; a whole bar near it, a 15-point Cleave a modest part of it.
        const ClassResourceDefinition &rage = *classResourceOf(barbarian);
        CHECK_EQ(rage.enrageMaxPercent, doctest::Approx(20.0f));
        const float whole = ClassResources::enragePercentFor(rage, 100.0f);
        const float cleave = ClassResources::enragePercentFor(rage, 15.0f);
        CHECK_GT(whole, 15.0f);
        CHECK_LT(whole, 20.0f);
        CHECK_GT(cleave, 0.0f);
        CHECK_LT(cleave, whole * 0.6f);
        CHECK_EQ(ClassResources::enragePercentFor(rage, 0.0f), doctest::Approx(0.0f));
        ClassResources::enrage(barbarian, 100.0f);
        CHECK_EQ(barbarian.classAbilities.enrageSeconds, doctest::Approx(rage.enrageSeconds));
        CHECK_EQ(ClassResources::blowDamageScale(barbarian), doctest::Approx(1.0 + whole / 100.0));
        CHECK_EQ(ClassResources::recoveryScale(barbarian), doctest::Approx(1.0f));

        // A Jarl's Runic Power has no Enrage: a spend gives him nothing.
        Character jarl = member("Jarl");
        ClassResources::set(jarl, 100.0f);
        ClassResources::enrage(jarl, 100.0f);
        CHECK_EQ(jarl.classAbilities.enrageSeconds, doctest::Approx(0.0f));
        CHECK_EQ(ClassResources::blowDamageScale(jarl), doctest::Approx(1.0));
        CHECK_EQ(ClassResources::recoveryScale(jarl), doctest::Approx(1.0f));

        // The curve 20 x spent / (spent + 25); spends that add up (stacks) stop at 20, each starts the 6 s again.
        std::string error;
        const std::optional<ClassResourceTable> stacking = ClassResourceTable::parse(
            "resources:\n  - {id: steep, name: Steep, class_kinds: [22], colors: ['#010203', '#000000', '#000000'],"
            " damage_cap_percent: 60, enrage: {max_percent: 20, half_at: 25, seconds: 6, stacks: true}}\n",
            error);
        REQUIRE_MESSAGE(stacking.has_value(), error);
        const ClassResourceTable *pShipped = &classResourceTable();
        bindClassResourceTable(&*stacking);
        Character hero = member("Barbarian");
        ClassResources::enrage(hero, 25.0f);
        CHECK_EQ(hero.classAbilities.enragePercent, doctest::Approx(10.0f));
        CHECK_EQ(ClassResources::blowDamageScale(hero), doctest::Approx(1.1));
        ClassAbilities::advance(hero, 4.0f);
        CHECK_EQ(hero.classAbilities.enrageSeconds, doctest::Approx(2.0f));
        ClassResources::enrage(hero, 75.0f);
        CHECK_EQ(hero.classAbilities.enragePercent, doctest::Approx(20.0f));
        CHECK_EQ(hero.classAbilities.enrageSeconds, doctest::Approx(6.0f));
        ClassAbilities::advance(hero, 6.0f);
        CHECK_EQ(hero.classAbilities.enragePercent, doctest::Approx(0.0f));
        CHECK_EQ(ClassResources::blowDamageScale(hero), doctest::Approx(1.0));

        // Spends that do not add up keep the larger per cent; the class cap holds Enrage and Frenzy together.
        const std::optional<ClassResourceTable> larger = ClassResourceTable::parse(
            "resources:\n  - {id: steep, name: Steep, class_kinds: [22], colors: ['#010203', '#000000', '#000000'],"
            " damage_cap_percent: 12, enrage: {max_percent: 20, half_at: 25, seconds: 6}}\n",
            error);
        REQUIRE_MESSAGE(larger.has_value(), error);
        bindClassResourceTable(&*larger);
        ClassResources::enrage(hero, 25.0f);
        ClassResources::enrage(hero, 10.0f);
        CHECK_EQ(hero.classAbilities.enragePercent, doctest::Approx(10.0f));
        ClassResources::enrage(hero, 75.0f);
        CHECK_EQ(hero.classAbilities.enragePercent, doctest::Approx(15.0f));
        CHECK_EQ(ClassResources::blowDamageScale(hero), doctest::Approx(1.12));
        bindClassResourceTable(pShipped);

        // Enrage runs on the cooldown clock (the world's time, a turn-based turn's time too) as Frenzy does.
        PartySeed seed;
        seed.members = {member("Barbarian")};
        Party party;
        party.seed(seed);
        Character &partyMember = *party.member(0);
        ClassResources::enrage(partyMember, 100.0f);
        party.advanceTimedStates((rage.enrageSeconds - 0.5f) * GameSecondsPerCooldownSecond);
        CHECK_EQ(partyMember.classAbilities.enrageSeconds, doctest::Approx(0.5f));
        CHECK_EQ(ClassResources::blowDamageScale(partyMember), doctest::Approx(1.0 + whole / 100.0));
        party.advanceTimedStates(1.0f * GameSecondsPerCooldownSecond);
        CHECK_EQ(ClassResources::blowDamageScale(partyMember), doctest::Approx(1.0));
    }
}

TEST_CASE("the rage bonuses apply to the attack either ruleset resolved")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Character barbarian = member("Barbarian");
    ClassResources::enrage(barbarian, 100.0f);
    const double enraged = 1.0 + ClassResources::enragePercentFor(*classResourceOf(barbarian), 100.0f) / 100.0;

    for (const GameRules *pRules : {&standardGameRules(), &maw.gameRules()})
    {
        CharacterAttackResult blow;
        blow.mode = CharacterAttackMode::Melee;
        blow.canAttack = true;
        blow.hit = true;
        blow.damage = 20;
        blow.minimumDamage = 10;
        blow.maximumDamage = 30;
        blow.recoverySeconds = 1.0f;
        CharacterAttackOnMonster context;
        context.pCharacter = &barbarian;
        context.pItemTable = &tables->loader.getItemTable();
        context.minimumDamage = 10;
        context.maximumDamage = 30;
        std::mt19937 rng(3);
        context.pRng = &rng;
        pRules->combat.resolveCharacterAttack(blow, context);
        const CharacterAttackResult resolved = blow;
        ClassResources::applyBuiltInBonuses(barbarian, blow);
        CHECK_EQ(blow.damage, int(std::lround(resolved.damage * enraged)));
        CHECK_EQ(blow.maximumDamage, int(std::lround(resolved.maximumDamage * enraged)));
        CHECK_EQ(blow.recoverySeconds, doctest::Approx(resolved.recoverySeconds));

        // A bow's arrow hits no harder.
        CharacterAttackResult arrow = resolved;
        arrow.mode = CharacterAttackMode::Bow;
        ClassResources::applyBuiltInBonuses(barbarian, arrow);
        CHECK_EQ(arrow.damage, resolved.damage);
        CHECK_EQ(arrow.recoverySeconds, doctest::Approx(resolved.recoverySeconds));
    }
}

TEST_CASE("class bars under MAW: no mana, no regeneration or Meditation; the Marksman keeps MAW's spell points")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    MawRules rules(RulesetOptions{}, MawMapLevels{});

    for (const char *pClass : {"Barbarian", "Jarl"})
    {
        Character character = member(pClass);
        character.maxSpellPoints = 40;
        character.spellPoints = 40;
        rules.classRules().applyClassBonuses(character);
        CAPTURE(pClass);
        CHECK_EQ(character.spellPoints, 0);
        CHECK_EQ(character.maxSpellPoints + character.permanentBonuses.maxSpellPoints
                + character.magicalBonuses.maxSpellPoints, 0);
    }

    Character marksman = member("Marksman");
    marksman.maxSpellPoints = 40;
    marksman.spellPoints = 40;
    rules.classRules().applyClassBonuses(marksman);
    CHECK_EQ(marksman.spellPoints, 40);
    CHECK_GT(GameMechanics::calculateEffectiveCharacterMaxSpellPoints(marksman), 0);

    // A minute of MAW's regeneration with Meditation gives the Barbarian no spell point and leaves the bar alone (as a
    // turn-based turn's regeneration does); the real-time drain (GameSession, outside turn-based combat) empties it.
    Character barbarian = member("Barbarian");
    barbarian.skills["Meditation"] = {"Meditation", 10, SkillMastery::Master};
    ClassResources::set(barbarian, 50.0f);
    PartySeed seed;
    seed.members = {barbarian};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    for (int second = 0; second < 60; ++second)
    {
        party.updateRegeneration(1.0f);
    }
    REQUIRE(party.member(0) != nullptr);
    CHECK_EQ(party.member(0)->spellPoints, 0);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(50.0f));
    party.updateClassResources(4.0f, true);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(50.0f));
    party.updateClassResources(2.0f, true);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(47.5f));
    party.updateClassResources(30.0f, false);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(47.5f));
    party.updateClassResources(60.0f, true);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(0.0f));

    // A rest leaves it empty and gives no spell points.
    ClassResources::set(*party.member(0), 70.0f);
    party.restAndHealAll();
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(0.0f));
    CHECK_EQ(party.member(0)->spellPoints, 0);
}

TEST_CASE("a MAW solo Barbarian or Jarl on the Arms path has one rage: the class bar, filled by the Arms rules")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const SoloTalentTable &talents = soloTalentTable();
    REQUIRE(talents.rage().maximum > 0.0f);
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character barbarian = member("Barbarian");
    barbarian.level = 300;
    barbarian.skills["Axe"] = {"Axe", 10, SkillMastery::Master};
    REQUIRE(learnTalent(talents, barbarian, "cleave"));
    REQUIRE(hasRageBar(talents, barbarian));
    CHECK(armsRageIsClassBar(barbarian));
    PartySeed seed;
    seed.members = {barbarian};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    Character &hero = *party.member(0);

    // The bar is the Arms rage: the Arms path's rules fill and drain it there, the class's own leave it alone.
    ClassResources::blowLanded(hero, &tables->loader.getItemTable(), 1.0f, true, false);
    ClassResources::hitTaken(hero, 10);
    CHECK_EQ(hero.classResource, doctest::Approx(0.0f));
    CHECK(ClassResources::filledByArmsPath(hero));
    // A half-second swing that took a fifth of the monster's bar: 6 x 0.5 + 30 x 0.2; a tenth of its own bar: 6.
    MawSoloTalents::gainRageFromBlow(hero, 0.2, 0.5f, false);
    CHECK_EQ(armsRage(hero), doctest::Approx(9.0f));
    MawSoloTalents::gainRageFromHit(hero, 0.1);
    CHECK_EQ(hero.classResource, doctest::Approx(15.0f));
    CHECK_EQ(&armsRage(hero), &hero.classResource);
    CHECK_EQ(hero.talentState.rage, doctest::Approx(0.0f));
    CHECK_EQ(armsRageMaximum(talents, hero), doctest::Approx(100.0f));
    // The Arms drain out of a fight, not the class's.
    ClassResources::update(hero, 10.0f);
    CHECK_EQ(hero.classResource, doctest::Approx(15.0f));
    // The window that gained rage was still a fight; the next drains.
    MawSoloTalents::update(party, 0, 0, true, 2.0f);
    CHECK_EQ(hero.classResource, doctest::Approx(15.0f));
    MawSoloTalents::update(party, 0, 0, true, 2.0f);
    CHECK_EQ(hero.classResource, doctest::Approx(5.0f));
    // Holding it gives nothing; spending it (an Arms talent, GameplayInteractionController) enrages him.
    ClassResources::set(hero, 50.0f);
    CHECK_EQ(ClassResources::blowDamageScale(hero), doctest::Approx(1.0));
    ClassResources::enrage(hero, 50.0f);
    CHECK_EQ(ClassResources::blowDamageScale(hero),
        doctest::Approx(1.0 + ClassResources::enragePercentFor(*classResourceOf(hero), 50.0f) / 100.0));

    // The Jarl's Runic Power is the Arms rage on that path too.
    Character jarl = barbarian;
    jarl.className = "Jarl";
    CHECK(armsRageIsClassBar(jarl));
    CHECK(ClassResources::filledByArmsPath(jarl));
    armsRage(jarl) = 40.0f;
    CHECK_EQ(jarl.classResource, doctest::Approx(40.0f));

    // Spending the full bar (Heroic Strike's 100) empties the class bar.
    ClassResources::set(hero, 100.0f);
    armsRage(hero) = std::max(0.0f, armsRage(hero) - 100.0f);
    CHECK_EQ(hero.classResource, doctest::Approx(0.0f));

    // Another class on the Arms path keeps the talents' own rage.
    Character knight = barbarian;
    knight.className = "Knight";
    CHECK_FALSE(armsRageIsClassBar(knight));
    armsRage(knight) = 30.0f;
    CHECK_EQ(knight.talentState.rage, doctest::Approx(30.0f));
}

TEST_CASE("a MAW solo run's rage fills from a monster's hit, not from a fall")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    const SoloTalentTable &talents = soloTalentTable();
    RulesetOptions options = {};
    options.soloRun = true;
    MawRules rules(options, MawMapLevels{});
    Character jarl = member("Jarl");
    jarl.level = 300;
    jarl.skills["Mace"] = {"Mace", 10, SkillMastery::Master};
    REQUIRE(learnTalent(talents, jarl, "cleave"));
    PartySeed seed;
    seed.members = {jarl};
    Party party;
    party.seed(seed);
    party.setRules(&rules.gameRules());
    Character &hero = *party.member(0);
    REQUIRE(hasRageBar(talents, hero));
    armsRage(hero) = 0.0f;
    const int damage = std::max(1, hero.health / 4);

    party.applyDamageToMember(0, damage, "falling");
    CHECK_EQ(armsRage(hero), doctest::Approx(0.0f));
    party.setIncomingDamageSource(StatDamageTakenKind::Melee, "a Captain");
    party.applyDamageToMember(0, damage, "");
    CHECK_GT(armsRage(hero), 0.0f);
}

TEST_CASE("a class bar survives a save, and co-op puts the host's change on the guest's")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    Party::Snapshot party;
    Character barbarian = member("Barbarian");
    ClassResources::set(barbarian, 37.5f);
    barbarian.classResourceIdleSeconds = 2.0f;
    party.members.push_back(barbarian);
    Party::Snapshot read;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(party), read));
    REQUIRE_EQ(read.members.size(), 1u);
    CHECK_EQ(read.members.front().classResource, doctest::Approx(37.5f));
    // The hold is not saved: a loaded bar waits a moment before it drains.
    CHECK_EQ(read.members.front().classResourceIdleSeconds, doctest::Approx(0.0f));

    // The guest's blows and the host's hits taken both count.
    Party::Snapshot base = party;
    Party::Snapshot host = base;
    host.members[0].classResource = 43.5f;
    host.members[0].classResourceIdleSeconds = 0.0f;
    Party::Snapshot put = base;
    put.members[0].classResource = 45.5f;
    const Party::Snapshot merged = mergeGuestCharacter(base, host, put);
    CHECK_EQ(merged.members[0].classResource, doctest::Approx(51.5f));

    // The bar rides with the vitals.
    const CharacterVitals vitals = takeCharacterVitals(merged);
    REQUIRE_EQ(vitals.members.size(), 1u);
    CHECK_EQ(vitals.members[0].classResource, doctest::Approx(51.5f));
    Party::Snapshot withoutVitals = withoutCharacterVitals(merged);
    CHECK_EQ(withoutVitals.members[0].classResource, doctest::Approx(0.0f));
    REQUIRE(applyCharacterVitals(withoutVitals, vitals));
    CHECK_EQ(withoutVitals.members[0].classResource, doctest::Approx(51.5f));

    // Enrage is saved; in co-op it runs on the host's clock, and a guest's own spend (an Arms talent) comes over.
    Party::Snapshot enraged = party;
    ClassResources::enrage(enraged.members[0], 60.0f);
    ClassAbilities::advance(enraged.members[0], 1.5f);
    const ClassAbilityState kept = enraged.members[0].classAbilities;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(enraged), read));
    CHECK_EQ(read.members.front().classAbilities.enrageSeconds, doctest::Approx(kept.enrageSeconds));
    CHECK_EQ(read.members.front().classAbilities.enragePercent, doctest::Approx(kept.enragePercent));

    Party::Snapshot hostTicked = enraged;
    ClassAbilities::advance(hostTicked.members[0], 1.0f);
    Party::Snapshot guestTicked = enraged;
    ClassAbilities::advance(guestTicked.members[0], 0.5f);
    CHECK_EQ(mergeGuestCharacter(enraged, hostTicked, guestTicked).members[0].classAbilities.enrageSeconds,
        doctest::Approx(hostTicked.members[0].classAbilities.enrageSeconds));
    Party::Snapshot guestSpent = enraged;
    ClassResources::enrage(guestSpent.members[0], 100.0f);
    const Character mergedSpend = mergeGuestCharacter(enraged, hostTicked, guestSpent).members[0];
    const ClassAbilityState &spent = guestSpent.members[0].classAbilities;
    CHECK_EQ(mergedSpend.classAbilities.enrageSeconds, doctest::Approx(spent.enrageSeconds));
    CHECK_EQ(mergedSpend.classAbilities.enragePercent, doctest::Approx(spent.enragePercent));
    // A running Enrage keeps its mark through the vitals-only comparison, as Frenzy's does.
    CHECK_EQ(withoutCharacterVitals(hostTicked).members[0].classAbilities.enrageSeconds, doctest::Approx(1.0f));
}

TEST_CASE("the Barbarian line takes 15 % more damage from every source; another class takes it as it comes")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    PartySeed seed;
    seed.members = {member("Barbarian"), member("Jarl"), member("Chieftain")};
    Party party;
    party.seed(seed);
    REQUIRE(party.member(2) != nullptr);
    CHECK_EQ(ClassWeapons::damageTakenScale(*party.member(0)), doctest::Approx(1.15f));
    CHECK_EQ(ClassWeapons::damageTakenScale(*party.member(1)), doctest::Approx(1.0f));
    const auto taken = [&](size_t memberIndex, int damage, const std::string &status)
    {
        const int before = party.member(memberIndex)->health;
        party.applyDamageToMember(memberIndex, damage, status);
        return before - party.member(memberIndex)->health;
    };

    // A monster's blow, a fall: x 1.15 for the whole line, rounded; the Jarl takes it as it comes.
    CHECK_EQ(taken(0, 20, ""), 23);
    CHECK_EQ(taken(1, 20, ""), 20);
    CHECK_EQ(taken(2, 10, "falling"), 12);

    // The rage from a monster's hit reads the damage taken, the increased one.
    Character expected = *party.member(0);
    ClassResources::set(expected, 0.0f);
    ClassResources::advanceGainLimit(expected, 1.0f);
    ClassResources::hitTaken(expected, 12);
    ClassResources::set(*party.member(0), 0.0f);
    ClassResources::advanceGainLimit(*party.member(0), 1.0f);
    party.setIncomingDamageSource(StatDamageTakenKind::Melee, "a Captain");
    CHECK_EQ(taken(0, 10, ""), 12);
    CHECK_EQ(party.member(0)->classResource, doctest::Approx(expected.classResource));
}
