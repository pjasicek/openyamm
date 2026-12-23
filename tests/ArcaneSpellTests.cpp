#include "doctest/doctest.h"

#include "game/gameplay/ActorActiveEffects.h"
#include "game/gameplay/ActorEffectTime.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/maps/SaveSections.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellIds.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/CombatRules.h"
#include "game/rules/CrowdControlDiminishing.h"
#include "game/rules/GameRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellFormulas.h"
#include "tests/RegressionGameData.h"

#include <cmath>
#include <numbers>
#include <random>
#include <vector>

// Arcane Magic's phase 2A spells (docs/plans/arcane_implementation/PHASE2A_SPELLS.md): the numbers and pure rules of
// game/rules/ArcaneSpellRules.h, the Mark and Reaver stages of both damage pipelines, Power Draw's once-only refund,
// the Silence and Cage holds under diminishing returns, and the saved actor state.
namespace
{
using namespace OpenYAMM::Game;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

Character arcaneCaster()
{
    Character character;
    character.name = "Caster";
    character.className = "Sorcerer";
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;
    return character;
}

// A party spell (or, with spellId 0, an arrow) of `damage` on a monster with this resistance, through the rules.
int partyHitOnMonster(
    const CombatRules &rules,
    const Character &caster,
    uint32_t spellId,
    int damage,
    CombatDamageType type,
    int resistance,
    const ArcaneHitModifiers &arcane,
    uint32_t seed = 1)
{
    std::mt19937 rng(seed);
    PartyMissileSource source{&caster, nullptr, spellId, 1000};
    source.resistances = {resistance, resistance, resistance, resistance, resistance, resistance, resistance,
        resistance, resistance, 0};
    source.arcane = arcane;
    return resolveDamageToMonster(rules, damage, type, resistance, 0, rng, {}, {}, source);
}

constexpr uint32_t MagicArrow = spellIdValue(SpellId::ArcaneMagicArrow);
constexpr uint32_t Silence = spellIdValue(SpellId::ArcaneSilence);
constexpr uint32_t Cage = spellIdValue(SpellId::ArcaneCage);
}

TEST_CASE("arcane cones take what stands in front of the party within reach, widened by a body's radius")
{
    const float east = 0.0f;
    const float range = ArcaneSpell::ForceWaveRange;
    const float halfAngle = ArcaneSpell::ForceWaveHalfAngleDegrees;

    // Ahead, at the edge of reach, and past it by less than its radius.
    CHECK(ArcaneSpell::insideCone(0.0f, 0.0f, east, halfAngle, range, 200.0f, 0.0f, 30.0f));
    CHECK(ArcaneSpell::insideCone(0.0f, 0.0f, east, halfAngle, range, range + 20.0f, 0.0f, 30.0f));
    CHECK_FALSE(ArcaneSpell::insideCone(0.0f, 0.0f, east, halfAngle, range, range + 40.0f, 0.0f, 30.0f));
    // 40 degrees off is in the 90 degree cone, 60 is not; behind never is.
    const float radians40 = 40.0f * std::numbers::pi_v<float> / 180.0f;
    const float radians60 = 60.0f * std::numbers::pi_v<float> / 180.0f;
    CHECK(ArcaneSpell::insideCone(
        0.0f, 0.0f, east, halfAngle, range, 300.0f * std::cos(radians40), 300.0f * std::sin(radians40), 0.0f));
    CHECK_FALSE(ArcaneSpell::insideCone(
        0.0f, 0.0f, east, halfAngle, range, 300.0f * std::cos(radians60), 300.0f * std::sin(radians60), 0.0f));
    CHECK_FALSE(ArcaneSpell::insideCone(0.0f, 0.0f, east, halfAngle, range, -200.0f, 0.0f, 30.0f));
    // A body the party stands in is always taken.
    CHECK(ArcaneSpell::insideCone(0.0f, 0.0f, east, halfAngle, range, -20.0f, 0.0f, 30.0f));
    // The yaw turns the cone: north (pi/2) takes what is at +y.
    CHECK(ArcaneSpell::insideCone(
        0.0f, 0.0f, std::numbers::pi_v<float> / 2.0f, halfAngle, range, 0.0f, 300.0f, 0.0f));

    // Mana Storm: 60 degrees and 7 m, 90 degrees and 9 m at Grandmaster.
    CHECK_EQ(ArcaneSpell::manaStormRange(SkillMastery::Master), doctest::Approx(7.0f * 105.0f));
    CHECK_EQ(ArcaneSpell::manaStormRange(SkillMastery::Grandmaster), doctest::Approx(9.0f * 105.0f));
    CHECK_EQ(ArcaneSpell::manaStormHalfAngleDegrees(SkillMastery::Master), doctest::Approx(30.0f));
    CHECK_EQ(ArcaneSpell::manaStormHalfAngleDegrees(SkillMastery::Grandmaster), doctest::Approx(45.0f));
}

TEST_CASE("mana storm strikes each monster harder than inferno at the same skill")
{
    // Standard's table: even Mana Storm's lowest roll beats Inferno's fixed damage, at every skill. (MAW's patch,
    // 10 + 1-11 against Inferno's 10 + 1-5, keeps it twice as strong on average.)
    const SpellEntry *pInferno = gameData().spellTable.findById(spellIdValue(SpellId::Inferno));
    const SpellEntry *pStorm = gameData().spellTable.findById(spellIdValue(SpellId::ArcaneManaStorm));
    REQUIRE(pInferno != nullptr);
    REQUIRE(pStorm != nullptr);

    for (int skill = 1; skill <= 60; ++skill)
    {
        const int infernoHighest = pInferno->damageBase + skill * pInferno->damageDiceSides;
        const int stormLowest = pStorm->damageBase + skill * pStorm->damageDiceMin;
        CHECK_GT(stormLowest, infernoHighest);
    }
}

TEST_CASE("arcane spell numbers follow the study by mastery and skill")
{
    CHECK_EQ(ArcaneSpell::forceWavePushDistance(SkillMastery::Normal), doctest::Approx(210.0f));
    CHECK_EQ(ArcaneSpell::forceWavePushDistance(SkillMastery::Grandmaster), doctest::Approx(525.0f));
    // A game minute is two effect seconds, as the engine's other monster debuffs count it.
    CHECK_EQ(ArcaneSpell::silenceSeconds(SkillMastery::Normal, 4), doctest::Approx(8.0f));
    CHECK_EQ(ArcaneSpell::silenceSeconds(SkillMastery::Expert, 4), doctest::Approx(12.0f));
    CHECK_EQ(ArcaneSpell::markDamagePercent(SkillMastery::Normal), 10);
    CHECK_EQ(ArcaneSpell::markDamagePercent(SkillMastery::Grandmaster), 25);
    CHECK_EQ(ArcaneSpell::markSeconds(10), doctest::Approx(20.0f));
    CHECK_EQ(ArcaneSpell::reaverRadius(SkillMastery::Expert), doctest::Approx(315.0f));
    CHECK_EQ(ArcaneSpell::reaverRadius(SkillMastery::Grandmaster), doctest::Approx(525.0f));
    CHECK_EQ(ArcaneSpell::cageRadius(SkillMastery::Master), doctest::Approx(315.0f));
    CHECK_EQ(ArcaneSpell::cageRadius(SkillMastery::Grandmaster), doctest::Approx(420.0f));
    // 2 s + 0.1 (Master) or 0.15 (Grandmaster) a point, at most 6.
    CHECK_EQ(ArcaneSpell::cageSeconds(SkillMastery::Master, 10), doctest::Approx(3.0f));
    CHECK_EQ(ArcaneSpell::cageSeconds(SkillMastery::Grandmaster, 10), doctest::Approx(3.5f));
    CHECK_EQ(ArcaneSpell::cageSeconds(SkillMastery::Grandmaster, 60), doctest::Approx(6.0f));
}

TEST_CASE("arcane mark adds its percent to party spells after the resistance, in Standard and MAW")
{
    const Character caster = arcaneCaster();
    const CombatRules &standard = standardGameRules().combat;
    ArcaneHitModifiers marked;
    marked.spellDamageTakenPercent = 25;

    // Resistance 0 never halves a Standard hit.
    CHECK_EQ(partyHitOnMonster(standard, caster, MagicArrow, 100, CombatDamageType::Arcane, 0, {}), 100);
    CHECK_EQ(partyHitOnMonster(standard, caster, MagicArrow, 100, CombatDamageType::Arcane, 0, marked), 125);
    // An arrow is no spell.
    CHECK_EQ(partyHitOnMonster(standard, caster, 0, 100, CombatDamageType::Physical, 0, marked), 100);

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const CombatRules &mawCombat = maw.gameRules().combat;
    const int plain = partyHitOnMonster(mawCombat, caster, MagicArrow, 1000, CombatDamageType::Arcane, 40, {});
    const int boosted = partyHitOnMonster(mawCombat, caster, MagicArrow, 1000, CombatDamageType::Arcane, 40, marked);
    REQUIRE(plain > 0);
    CHECK_EQ(double(boosted) / double(plain), doctest::Approx(1.25).epsilon(0.01));
    CHECK_EQ(partyHitOnMonster(mawCombat, caster, 0, 1000, CombatDamageType::Physical, 40, marked),
        partyHitOnMonster(mawCombat, caster, 0, 1000, CombatDamageType::Physical, 40, {}));
}

TEST_CASE("spell reaver halves the nine magic resistances, an immunity to 100")
{
    CHECK_EQ(ArcaneSpell::reavedResistance(200), 100);
    CHECK_EQ(ArcaneSpell::reavedResistance(250), 100);
    CHECK_EQ(ArcaneSpell::reavedResistance(50), 25);
    CHECK_EQ(ArcaneSpell::reavedResistance(1050), 25);
    CHECK_EQ(ArcaneSpell::reavedResistance(-10), 0);

    const Character caster = arcaneCaster();
    ArcaneHitModifiers reaved;
    reaved.magicResistancesHalved = true;

    // Standard: an immune monster takes nothing, a reaved one sometimes takes the hit.
    const CombatRules &standard = standardGameRules().combat;
    int reavedTotal = 0;

    for (uint32_t seed = 1; seed <= 40; ++seed)
    {
        CHECK_EQ(partyHitOnMonster(standard, caster, MagicArrow, 64, CombatDamageType::Fire, 200, {}, seed), 0);
        reavedTotal += partyHitOnMonster(standard, caster, MagicArrow, 64, CombatDamageType::Fire, 200, reaved, seed);
    }

    CHECK(reavedTotal > 0);

    // MAW: the divisor of resistance 100 instead of 200; physical is not a magic resistance.
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const CombatRules &mawCombat = maw.gameRules().combat;
    CHECK_EQ(partyHitOnMonster(mawCombat, caster, MagicArrow, 1000, CombatDamageType::Fire, 200, reaved),
        partyHitOnMonster(mawCombat, caster, MagicArrow, 1000, CombatDamageType::Fire, 100, {}));
    CHECK_EQ(partyHitOnMonster(mawCombat, caster, 0, 1000, CombatDamageType::Physical, 80, reaved),
        partyHitOnMonster(mawCombat, caster, 0, 1000, CombatDamageType::Physical, 80, {}));
}

TEST_CASE("power draw refunds once per monster, half its damage up to the rules' cap")
{
    CHECK_EQ(ArcaneSpell::powerDrawRefund(50, 30), 25);
    CHECK_EQ(ArcaneSpell::powerDrawRefund(100, 30), 30);
    CHECK_EQ(ArcaneSpell::powerDrawRefund(-5, 30), 0);
    CHECK_EQ(standardSpellRules().powerDrawRefundCap(15), 30);
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    CHECK_EQ(maw.gameRules().spells.powerDrawRefundCap(20), 40);

    // The flag stays through Dispel Magic, which ends the timed effects.
    const GameplayActorService service = {};
    GameplayActorSpellEffectState state;
    GameplayActorArcaneEffect drawn;
    drawn.kind = GameplayActorArcaneEffectKind::PowerDrawn;
    CHECK(GameplayActorService::applyArcaneEffect(state, drawn));
    state.arcane.markRemainingSeconds = 30.0f;
    state.arcane.markDamagePercent = 20;
    CHECK(service.clearSpellEffects(state, true));
    CHECK(state.arcane.powerDrawn);
    CHECK_EQ(state.arcane.markRemainingSeconds, 0.0f);
    CHECK_EQ(state.arcane.markDamagePercent, 0);
}

TEST_CASE("standard silence and cage hold by the study and shorten under diminishing returns")
{
    const SpellRules &rules = standardSpellRules();
    CrowdControlDiminishingReturns history;
    CrowdControlCast cast;
    cast.spellId = Cage;
    cast.mastery = SkillMastery::Master;
    cast.skillLevel = 10;
    cast.targetKey = 7;
    cast.partySize = 4;
    cast.nowSeconds = 100.0;
    cast.pHistory = &history;

    // 3 s; recast as it ends, 3 of the last 20 s held: three quarters.
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(3.0f));
    cast.nowSeconds = 103.0;
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(2.25f));
    // Without a history the hold is whole.
    cast.pHistory = nullptr;
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(3.0f));

    // Silence is in the control group, apart from the cage's paralysis: the first silence holds whole, the next
    // while it holds is refused.
    cast.pHistory = &history;
    cast.spellId = Silence;
    cast.mastery = SkillMastery::Normal;
    cast.skillLevel = 10;
    cast.nowSeconds = 104.0;
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(20.0f));
    cast.nowSeconds = 120.0;
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(0.0f));

    // A boss-modifier monster is held by MAW's numbers as a boss: Cage's 3 minutes x 0.8 at Master, 4.8 s, halved.
    CrowdControlDiminishingReturns bossHistory;
    cast.spellId = Cage;
    cast.mastery = SkillMastery::Master;
    cast.targetKey = 8;
    cast.pBossHistory = &bossHistory;
    CHECK_EQ(rules.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(2.4f));
}

TEST_CASE("MAW silence and cage are its crowd control: groups 2 and 3, diminished, half on a boss")
{
    REQUIRE(mawCrowdControlSpell(Silence) != nullptr);
    REQUIRE(mawCrowdControlSpell(Cage) != nullptr);
    CHECK_EQ(mawCrowdControlSpell(Silence)->group, CrowdControlDiminishingReturns::ControlGroup);
    CHECK_EQ(mawCrowdControlSpell(Cage)->group, CrowdControlDiminishingReturns::ParalyzeGroup);

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellRules &spells = maw.gameRules().spells;
    const Character caster = arcaneCaster();
    const ActorRulesetFacts facts;
    CrowdControlCast cast;
    cast.spellId = Cage;
    cast.mastery = SkillMastery::Grandmaster;
    cast.skillLevel = 10;
    cast.pCaster = &caster;
    cast.pTargetFacts = &facts;
    cast.targetLevel = 1;
    cast.targetKey = 11;
    cast.partySize = 4;
    cast.nowSeconds = 10.0;
    const float first = spells.crowdControlSeconds(cast).value_or(-1.0f);
    CHECK(first >= 6.0f);
    cast.nowSeconds += first;
    CHECK(spells.crowdControlSeconds(cast).value_or(-1.0f) < first);

    cast.targetKey = 12;
    cast.boss = true;
    CHECK_EQ(spells.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(first / 2.0f));
}

TEST_CASE("silence, mark and cage land on a monster's effect state and run down with its timers")
{
    GameplayActorService service = {};
    service.bindTables(&gameData().monsterTable, &gameData().spellTable);

    GameplayActorSpellEffectState state;
    GameplayActorService::SharedSpellEffectResult result = service.tryApplySharedSpellEffect(
        Silence, 4, SkillMastery::Expert, false, true, 0, state);
    CHECK(result.disposition == GameplayActorService::SharedSpellDisposition::Applied);
    CHECK_EQ(state.arcane.silenceRemainingSeconds, doctest::Approx(12.0f));
    // The solo talent's silence is another effect.
    CHECK_EQ(state.silenceRemainingSeconds, 0.0f);

    result = service.tryApplySharedSpellEffect(
        spellIdValue(SpellId::ArcaneMark), 10, SkillMastery::Grandmaster, false, true, 0, state);
    CHECK(result.disposition == GameplayActorService::SharedSpellDisposition::Applied);
    CHECK_EQ(state.arcane.markDamagePercent, 25);
    CHECK(state.arcane.markJumps);
    CHECK_EQ(GameplayActorService::arcaneHitModifiers(state.arcane).spellDamageTakenPercent, 25);

    // A ruleset's diminished hold replaces the cage's own; it holds as a paralysis.
    result = service.tryApplySharedSpellEffect(Cage, 10, SkillMastery::Master, false, true, 0, state, 2.25f);
    CHECK(result.effectKind == GameplayActorService::SharedSpellEffectKind::Paralyze);
    CHECK_EQ(state.paralyzeRemainingSeconds, doctest::Approx(2.25f));
    CHECK_EQ(state.arcane.cageRemainingSeconds, doctest::Approx(2.25f));
    // Immune by diminishing returns: refused.
    GameplayActorSpellEffectState immune;
    result = service.tryApplySharedSpellEffect(Cage, 10, SkillMastery::Master, false, true, 0, immune, 0.0f);
    CHECK(result.disposition == GameplayActorService::SharedSpellDisposition::Rejected);
    // Never past six seconds, whatever the ruleset gives (MAW's doubled hold for a party of one).
    GameplayActorSpellEffectState solo;
    service.tryApplySharedSpellEffect(Cage, 10, SkillMastery::Master, false, true, 0, solo, 8.65f);
    CHECK_EQ(solo.arcane.cageRemainingSeconds, doctest::Approx(ArcaneSpell::CageMaximumSeconds));
    CHECK_EQ(solo.paralyzeRemainingSeconds, doctest::Approx(ArcaneSpell::CageMaximumSeconds));

    CHECK(GameplayActorService::hasRunningSpellEffectTimer(state));
    service.updateSpellEffectTimers(state, 3.0f, true);
    CHECK_EQ(state.arcane.cageRemainingSeconds, 0.0f);
    CHECK_EQ(state.arcane.silenceRemainingSeconds, doctest::Approx(9.0f));
    service.updateSpellEffectTimers(state, 600.0f, true);
    CHECK_EQ(state.arcane.markRemainingSeconds, 0.0f);
    CHECK_EQ(state.arcane.markDamagePercent, 0);
    CHECK_FALSE(GameplayActorService::hasRunningSpellEffectTimer(state));
}

TEST_CASE("spell reaver's effect never shortens and strips a monster's buffs at Master")
{
    GameplayActorSpellEffectState state;
    state.heroismRemainingSeconds = 100.0f;
    state.heroismPower = 5;
    state.stunRemainingSeconds = 2.0f;
    GameplayActorArcaneEffect reaver;
    reaver.kind = GameplayActorArcaneEffectKind::Reaver;
    reaver.seconds = 300.0f;
    CHECK(GameplayActorService::applyArcaneEffect(state, reaver));
    CHECK_EQ(state.heroismRemainingSeconds, doctest::Approx(100.0f));
    reaver.seconds = 60.0f;
    reaver.stripBuffs = true;
    CHECK(GameplayActorService::applyArcaneEffect(state, reaver));
    CHECK_EQ(state.arcane.reaverRemainingSeconds, doctest::Approx(300.0f));
    CHECK_EQ(state.heroismRemainingSeconds, 0.0f);
    CHECK_EQ(state.heroismPower, 0);
    CHECK_EQ(state.stunRemainingSeconds, doctest::Approx(2.0f));
    CHECK(GameplayActorService::arcaneHitModifiers(state.arcane).magicResistancesHalved);
}

TEST_CASE("the monster popup's table names every effect on a monster (OY-908)")
{
    GameplayActorInspectState actor;
    CHECK(actorActiveEffects(actor, {}).empty());
    // The refund flag of Power Draw does nothing to the monster.
    actor.arcane.powerDrawn = true;
    CHECK(actorActiveEffects(actor, {}).empty());

    float seconds = 1.0f;
    for (float *pSeconds : {&actor.slowRemainingSeconds, &actor.stunRemainingSeconds,
             &actor.paralyzeRemainingSeconds, &actor.fearRemainingSeconds, &actor.shrinkRemainingSeconds,
             &actor.darkGraspRemainingSeconds, &actor.blindRemainingSeconds, &actor.armorClassHalvedRemainingSeconds,
             &actor.silenceRemainingSeconds, &actor.moveSlowRemainingSeconds, &actor.demoralizeRemainingSeconds,
             &actor.dayOfProtectionRemainingSeconds, &actor.hourOfPowerRemainingSeconds,
             &actor.painReflectionRemainingSeconds, &actor.hammerhandsRemainingSeconds, &actor.hasteRemainingSeconds,
             &actor.shieldRemainingSeconds, &actor.stoneskinRemainingSeconds, &actor.blessRemainingSeconds,
             &actor.fateRemainingSeconds, &actor.heroismRemainingSeconds, &actor.arcane.silenceRemainingSeconds,
             &actor.arcane.markRemainingSeconds, &actor.arcane.reaverRemainingSeconds,
             &actor.arcane.rootRemainingSeconds, &actor.arcane.timeStopRemainingSeconds,
             &actor.arcane.tauntRemainingSeconds})
    {
        *pSeconds = seconds;
        const std::vector<ActorActiveEffect> one = actorActiveEffects(actor, {});
        REQUIRE_EQ(one.size(), 1u);
        CHECK_FALSE(one.front().name.empty());
        CHECK_EQ(one.front().remainingSeconds, seconds);
        *pSeconds = 0.0f;
        seconds += 1.0f;
    }

    // A new field in either state changes its size: give a timed effect its row in ActorActiveEffects.cpp and its
    // line in the list above, then the new size here.
    CHECK_EQ(sizeof(GameplayActorArcaneState), 44u);
    CHECK_EQ(sizeof(GameplayActorSpellEffectState), 188u);

    // Arcane Cage goes by its own name, not by the paralysis that holds the monster; a longer paralysis shows too.
    actor.paralyzeRemainingSeconds = 5.0f;
    actor.arcane.cageRemainingSeconds = 5.0f;
    REQUIRE_EQ(actorActiveEffects(actor, {}).size(), 1u);
    CHECK(actorActiveEffects(actor, {}).front().name == "Arcane Cage");
    actor.paralyzeRemainingSeconds = 9.0f;
    CHECK_EQ(actorActiveEffects(actor, {}).size(), 2u);
    actor = {};

    // A charm has its time; one for good has none to show.
    actor.controlMode = GameplayActorControlMode::Charm;
    actor.controlRemainingSeconds = 12.0f;
    REQUIRE_EQ(actorActiveEffects(actor, {}).size(), 1u);
    CHECK_EQ(actorActiveEffects(actor, {}).front().remainingSeconds, 12.0f);
    actor.controlMode = GameplayActorControlMode::Enslaved;
    actor.controlRemainingSeconds = TurnedForGoodSeconds;
    REQUIRE_EQ(actorActiveEffects(actor, {}).size(), 1u);
    CHECK_EQ(actorActiveEffects(actor, {}).front().remainingSeconds, 0.0f);
}

TEST_CASE("the monster popup shows no time for a control that lasts until the party leaves the map (OY-908)")
{
    constexpr uint32_t Charm = uint32_t(SpellId::Charm);
    constexpr uint32_t ControlUndead = uint32_t(SpellId::ControlUndead);
    constexpr uint32_t Berserk = uint32_t(SpellId::Berserk);
    // Beyond any skill a character reaches: the longest real time of each spell is still a time.
    constexpr uint32_t HighestSkill = 200;
    GameplayActorService service = {};
    service.bindTables(&gameData().monsterTable, &gameData().spellTable);

    const auto shownSeconds = [&service](uint32_t spellId, uint32_t skill, SkillMastery mastery, float ran)
    {
        GameplayActorSpellEffectState state;
        const GameplayActorService::SharedSpellEffectResult result =
            service.tryApplySharedSpellEffect(spellId, skill, mastery, true, true, 0, state);
        CHECK(result.disposition == GameplayActorService::SharedSpellDisposition::Applied);
        service.updateSpellEffectTimers(state, ran, true);
        GameplayActorInspectState actor;
        actor.controlMode = state.controlMode;
        actor.controlRemainingSeconds = state.controlRemainingSeconds;
        const std::vector<ActorActiveEffect> effects = actorActiveEffects(actor, {});
        REQUIRE_EQ(effects.size(), 1u);
        return effects.front().remainingSeconds;
    };

    // Hours after the cast too: the stand-in for "until the party leaves the map" runs down.
    for (const float ran : {0.5f, 12.0f, 4.0f * 3600.0f})
    {
        CHECK_EQ(shownSeconds(Charm, 10, SkillMastery::Grandmaster, ran), 0.0f);
        CHECK_EQ(shownSeconds(ControlUndead, 10, SkillMastery::Grandmaster, ran), 0.0f);
    }

    CHECK_EQ(shownSeconds(Charm, HighestSkill, SkillMastery::Master, 1.0f), doctest::Approx(3999.0f));
    CHECK_EQ(shownSeconds(ControlUndead, HighestSkill, SkillMastery::Master, 1.0f), doctest::Approx(1999.0f));
    // The longest of all controls, 120 seconds a point.
    CHECK_EQ(shownSeconds(Berserk, HighestSkill, SkillMastery::Grandmaster, 1.0f), doctest::Approx(23999.0f));

    // A reanimated ally stays for good whatever its time says.
    GameplayActorInspectState reanimated;
    reanimated.controlMode = GameplayActorControlMode::Reanimated;
    reanimated.controlRemainingSeconds = 60.0f;
    CHECK_EQ(actorActiveEffects(reanimated, {}).front().remainingSeconds, 0.0f);
}

TEST_CASE("the monster popup lists the party's effects first and two talents the actor does not time (OY-908)")
{
    GameplayActorInspectState actor;
    actor.heroismRemainingSeconds = 100.0f;
    actor.dayOfProtectionRemainingSeconds = 100.0f;
    actor.slowRemainingSeconds = 100.0f;
    actor.arcane.markRemainingSeconds = 100.0f;
    actor.arcane.reaverRemainingSeconds = 100.0f;
    actor.rulesetFacts.exposedPercent = 9.0f;
    actor.rulesetFacts.exposedUntilGameMinutes = 1005.0f;
    ActorEffectSurroundings surroundings;
    surroundings.gameMinutes = 1002.0f;
    surroundings.markPreySeconds = 8.0f;

    const std::vector<ActorActiveEffect> effects = actorActiveEffects(actor, surroundings);
    std::vector<std::string> names;
    for (const ActorActiveEffect &effect : effects)
    {
        names.emplace_back(effect.name);
    }
    CHECK(names == std::vector<std::string>{"Expose Weakness", "Mark Prey", "Arcane Mark", "Spell Reaver", "Slow",
        "Day of Protection", "Heroism"});
    // Three game minutes are six seconds.
    CHECK_EQ(effects[0].remainingSeconds, doctest::Approx(6.0f));
    CHECK_EQ(effects[1].remainingSeconds, 8.0f);

    // Past its minute the talent is over, though the percent stays on the actor.
    surroundings.gameMinutes = 1005.0f;
    CHECK(actorActiveEffects(actor, surroundings).front().name == "Mark Prey");
}

TEST_CASE("every timer of a monster's effects keeps the world's countdown going (OY-908)")
{
    using State = GameplayActorSpellEffectState;
    using Arcane = GameplayActorArcaneState;
    const GameplayActorService service;
    CHECK_FALSE(GameplayActorService::hasRunningSpellEffectTimer(State{}));

    const auto runsOut = [&service](const char *pName, const auto &timer)
    {
        CAPTURE(pName);
        State state;
        // The cage is a mark on the paralysis that holds the monster and ends with it.
        const bool cage = &timer(state) == &state.arcane.cageRemainingSeconds;
        timer(state) = 10.0f;
        // Alone, it must be enough for the outdoor world to run the timers down.
        CHECK(GameplayActorService::hasRunningSpellEffectTimer(state));
        state.paralyzeRemainingSeconds = cage ? 10.0f : state.paralyzeRemainingSeconds;
        service.updateSpellEffectTimers(state, 4.0f, true);
        CHECK_EQ(timer(state), doctest::Approx(6.0f));
        service.updateSpellEffectTimers(state, 7.0f, true);
        CHECK_EQ(timer(state), 0.0f);
        CHECK_FALSE(GameplayActorService::hasRunningSpellEffectTimer(state));
    };

    // The sizes checked in the popup's test above also guard these lists: a new timer takes its line here.
    const std::vector<std::pair<const char *, float State::*>> timers = {
        {"slow", &State::slowRemainingSeconds}, {"stun", &State::stunRemainingSeconds},
        {"paralyze", &State::paralyzeRemainingSeconds}, {"fear", &State::fearRemainingSeconds},
        {"blind", &State::blindRemainingSeconds}, {"control", &State::controlRemainingSeconds},
        {"shrink", &State::shrinkRemainingSeconds}, {"armor halved", &State::armorClassHalvedRemainingSeconds},
        {"dark grasp", &State::darkGraspRemainingSeconds}, {"challenge", &State::silenceRemainingSeconds},
        {"hamstring", &State::moveSlowRemainingSeconds}, {"demoralize", &State::demoralizeRemainingSeconds},
        {"day of protection", &State::dayOfProtectionRemainingSeconds},
        {"hour of power", &State::hourOfPowerRemainingSeconds},
        {"pain reflection", &State::painReflectionRemainingSeconds},
        {"hammerhands", &State::hammerhandsRemainingSeconds}, {"haste", &State::hasteRemainingSeconds},
        {"shield", &State::shieldRemainingSeconds}, {"stoneskin", &State::stoneskinRemainingSeconds},
        {"bless", &State::blessRemainingSeconds}, {"fate", &State::fateRemainingSeconds},
        {"heroism", &State::heroismRemainingSeconds}};
    // Without Time Stop, which the world itself runs down.
    const std::vector<std::pair<const char *, float Arcane::*>> arcaneTimers = {
        {"silence", &Arcane::silenceRemainingSeconds}, {"mark", &Arcane::markRemainingSeconds},
        {"reaver", &Arcane::reaverRemainingSeconds}, {"cage", &Arcane::cageRemainingSeconds},
        {"root", &Arcane::rootRemainingSeconds}, {"taunt", &Arcane::tauntRemainingSeconds}};

    for (const auto &[pName, pTimer] : timers)
    {
        runsOut(pName, [pTimer = pTimer](State &state) -> float & { return state.*pTimer; });
    }

    for (const auto &[pName, pTimer] : arcaneTimers)
    {
        runsOut(pName, [pTimer = pTimer](State &state) -> float & { return state.arcane.*pTimer; });
    }
}

TEST_CASE("the arcane actor state survives the actor records of both worlds")
{
    GameplayActorArcaneState arcane;
    arcane.silenceRemainingSeconds = 12.5f;
    arcane.markRemainingSeconds = 30.0f;
    arcane.markDamagePercent = 20;
    arcane.markJumps = true;
    arcane.reaverRemainingSeconds = 40.0f;
    arcane.cageRemainingSeconds = 3.0f;
    arcane.powerDrawn = true;
    const auto same = [&arcane](const GameplayActorArcaneState &read)
    {
        CHECK_EQ(read.silenceRemainingSeconds, arcane.silenceRemainingSeconds);
        CHECK_EQ(read.markRemainingSeconds, arcane.markRemainingSeconds);
        CHECK_EQ(read.markDamagePercent, arcane.markDamagePercent);
        CHECK_EQ(read.markJumps, arcane.markJumps);
        CHECK_EQ(read.reaverRemainingSeconds, arcane.reaverRemainingSeconds);
        CHECK_EQ(read.cageRemainingSeconds, arcane.cageRemainingSeconds);
        CHECK_EQ(read.powerDrawn, arcane.powerDrawn);
    };

    OutdoorWorldRuntime::MapActorState outdoor;
    outdoor.spawnedAtRuntime = true;
    outdoor.arcane = arcane;
    OutdoorWorldRuntime::MapActorState outdoorRead;
    REQUIRE(SaveSections::decode(SaveSections::encode(outdoor), outdoorRead));
    same(outdoorRead.arcane);

    std::pair<MapDeltaActor, IndoorWorldRuntime::MapActorAiState> indoor;
    indoor.second.spellEffects.arcane = arcane;
    std::pair<MapDeltaActor, IndoorWorldRuntime::MapActorAiState> indoorRead;
    REQUIRE(SaveSections::decode(SaveSections::encode(indoor), indoorRead));
    same(indoorRead.second.spellEffects.arcane);
}

// Phase 2B (docs/plans/arcane_implementation/PHASE2B_SPELLS.md): Arcane Missiles, Warding Rune and Time Stop.
TEST_CASE("arcane missiles, warding rune and time stop follow the study's numbers")
{
    CHECK_EQ(ArcaneSpell::missileIntervalSeconds(SkillMastery::Expert), doctest::Approx(0.4f));
    CHECK_EQ(ArcaneSpell::missileIntervalSeconds(SkillMastery::Master), doctest::Approx(0.35f));
    CHECK_EQ(ArcaneSpell::missileIntervalSeconds(SkillMastery::Grandmaster), doctest::Approx(0.3f));

    CHECK_EQ(ArcaneSpell::runeLimit(SkillMastery::Expert), 1u);
    CHECK_EQ(ArcaneSpell::runeLimit(SkillMastery::Master), 2u);
    CHECK_EQ(ArcaneSpell::runeLimit(SkillMastery::Grandmaster), 3u);
    CHECK_EQ(ArcaneSpell::runeRootSeconds(SkillMastery::Expert), doctest::Approx(2.0f));
    CHECK_EQ(ArcaneSpell::runeRootSeconds(SkillMastery::Grandmaster), doctest::Approx(4.0f));

    // 3 s + 0.2 s a point, at most 10; once a day plus once per 10 points, at most 3.
    CHECK_EQ(ArcaneSpell::timeStopSeconds(10), doctest::Approx(5.0f));
    CHECK_EQ(ArcaneSpell::timeStopSeconds(50), doctest::Approx(10.0f));
    CHECK_EQ(ArcaneSpell::timeStopCastsPerDay(9), 1u);
    CHECK_EQ(ArcaneSpell::timeStopCastsPerDay(10), 2u);
    CHECK_EQ(ArcaneSpell::timeStopCastsPerDay(60), 3u);
    CHECK_EQ(ArcaneSpell::timeStopActorSeconds(8.0f, true), doctest::Approx(4.0f));
    CHECK_EQ(ArcaneSpell::timeStopActorSeconds(8.0f, false), doctest::Approx(8.0f));
}

TEST_CASE("the daily spell counters start again at 03:00, whatever map the party is on")
{
    constexpr float Day = 1440.0f;
    Character caster = arcaneCaster();
    // Day 2, 10:00: two stops and one Armageddon so far.
    const float morning = 2.0f * Day + 600.0f;
    caster.dailySpellDay = ArcaneSpell::dailySpellDay(morning);
    caster.timeStopCastsToday = 2;
    caster.armageddonCastsToday = 1;
    refreshDailySpellCasts(caster, morning + 600.0f);
    CHECK_EQ(caster.timeStopCastsToday, 2);
    // Day 3 at 02:00 is still day 2's night...
    refreshDailySpellCasts(caster, 3.0f * Day + 120.0f);
    CHECK_EQ(caster.timeStopCastsToday, 2);
    // ...and 03:00 is the new day.
    refreshDailySpellCasts(caster, 3.0f * Day + 181.0f);
    CHECK_EQ(caster.timeStopCastsToday, 0);
    CHECK_EQ(caster.armageddonCastsToday, 0);
    CHECK_EQ(caster.dailySpellDay, ArcaneSpell::dailySpellDay(3.0f * Day + 181.0f));
}

TEST_CASE("a warding rune is a floor trap of its own: its limit, reach, blast and dice")
{
    GameplayProjectileService service;
    using Service = GameplayProjectileService;
    constexpr uint32_t Rune = spellIdValue(SpellId::ArcaneWardingRune);
    constexpr uint32_t FireSpike = spellIdValue(SpellId::FireSpike);

    // A Master's two runes: the third replaces the oldest; the caster's Fire Spikes do not count.
    Service::FireSpikeTrapSpawnLimitInput limit;
    limit.spellId = Rune;
    limit.skillMastery = uint32_t(SkillMastery::Master);
    limit.traps = {{.spellId = Rune, .trapId = 4}, {.spellId = Rune, .trapId = 2},
        {.spellId = FireSpike, .trapId = 1}};
    const Service::FireSpikeTrapSpawnResult spawn = service.buildFireSpikeTrapSpawn(limit);
    CHECK(spawn.accepted);
    CHECK_EQ(spawn.activeLimit, 2u);
    REQUIRE_EQ(spawn.removedTrapIds.size(), 1u);
    CHECK_EQ(spawn.removedTrapIds.front(), 2u);
    // Another player's runes are theirs.
    limit.sourcePlayer = PlayerId{2};
    CHECK(service.buildFireSpikeTrapSpawn(limit).removedTrapIds.empty());

    // A monster 1.5 m away sets the rune off; the blast takes another at 2.5 m but not one at 4 m, nor a friend.
    Service::FireSpikeTrapTriggerInput trigger;
    trigger.spellId = Rune;
    trigger.trapId = 9;
    trigger.skillLevel = 10;
    trigger.skillMastery = uint32_t(SkillMastery::Master);
    const auto actor = [](size_t index, float metres, bool hostile)
    {
        Service::FireSpikeTrapActorFacts facts;
        facts.actorIndex = index;
        facts.actorId = uint32_t(index + 100);
        facts.x = metres * ArcaneSpell::UnitsPerMetre;
        facts.radius = 20;
        facts.height = 120;
        facts.hostileToParty = hostile;
        return facts;
    };
    trigger.actors = {actor(0, 4.0f, true), actor(1, 2.5f, true), actor(2, 1.5f, true), actor(3, 1.0f, false)};
    const Service::FireSpikeTrapTriggerResult result = service.buildFireSpikeTrapTrigger(trigger);
    REQUIRE(result.triggered);
    CHECK_EQ(result.actorIndex, 2u);
    REQUIRE_EQ(result.hits.size(), 2u);
    CHECK_EQ(result.hits[1].actorIndex, 1u);

    for (const Service::FireSpikeTrapHit &hit : result.hits)
    {
        // Ten d6.
        CHECK(hit.damage >= 10);
        CHECK(hit.damage <= 60);
    }

    // Nobody within 2 m: nothing happens, though a monster stands in the blast's reach.
    trigger.actors = {actor(1, 2.5f, true)};
    CHECK_FALSE(service.buildFireSpikeTrapTrigger(trigger).triggered);
    // A Fire Spike strikes only the creature that set it off.
    trigger.spellId = FireSpike;
    trigger.actors = {actor(1, 0.4f, true), actor(2, 0.5f, true)};
    CHECK_EQ(service.buildFireSpikeTrapTrigger(trigger).hits.size(), 1u);
}

TEST_CASE("a rune's root and a time stop's freeze land on a monster; only the root runs down with its timers")
{
    GameplayActorService service = {};
    service.bindTables(&gameData().monsterTable, &gameData().spellTable);
    GameplayActorSpellEffectState state;
    GameplayActorArcaneEffect root;
    root.kind = GameplayActorArcaneEffectKind::Root;
    root.seconds = 3.0f;
    CHECK(GameplayActorService::applyArcaneEffect(state, root));
    GameplayActorArcaneEffect freeze;
    freeze.kind = GameplayActorArcaneEffectKind::TimeStop;
    freeze.seconds = 6.0f;
    CHECK(GameplayActorService::applyArcaneEffect(state, freeze));
    CHECK(GameplayActorService::hasRunningSpellEffectTimer(state));
    service.updateSpellEffectTimers(state, 2.0f, true);
    CHECK_EQ(state.arcane.rootRemainingSeconds, doctest::Approx(1.0f));
    // The world runs the stop down, all its monsters together (updateTimeStop).
    CHECK_EQ(state.arcane.timeStopRemainingSeconds, doctest::Approx(6.0f));

    // Standard's rune root is the control group's: a second root 4 s after a 4 s one (a fifth of the last 20 s held)
    // holds three quarters.
    CrowdControlDiminishingReturns history;
    CrowdControlCast cast;
    cast.spellId = spellIdValue(SpellId::ArcaneWardingRune);
    cast.mastery = SkillMastery::Grandmaster;
    cast.skillLevel = 10;
    cast.targetKey = 3;
    cast.nowSeconds = 50.0;
    cast.pHistory = &history;
    CHECK_EQ(standardSpellRules().crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(4.0f));
    cast.nowSeconds = 54.0;
    CHECK_EQ(standardSpellRules().crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(3.0f));

    // MAW has no row of its own for it: Standard's root through MAW's diminishing returns.
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const Character caster = arcaneCaster();
    const ActorRulesetFacts facts;
    cast.pHistory = nullptr;
    cast.pCaster = &caster;
    cast.pTargetFacts = &facts;
    cast.targetKey = 4;
    cast.nowSeconds = 10.0;
    const float first = maw.gameRules().spells.crowdControlSeconds(cast).value_or(-1.0f);
    CHECK_EQ(first, doctest::Approx(4.0f));
    cast.nowSeconds = 14.0;
    CHECK_EQ(maw.gameRules().spells.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(3.0f));

    // Austerity's old crowd control has no row for it: Standard's flat root, without diminishing returns.
    RulesetOptions austerityOptions;
    austerityOptions.challengeMode = RulesetChallengeMode::Austerity;
    MawRules austerity(austerityOptions, MawMapLevels{});
    CHECK_EQ(austerity.gameRules().spells.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(4.0f));
    CHECK_EQ(austerity.gameRules().spells.crowdControlSeconds(cast).value_or(-1.0f), doctest::Approx(4.0f));
}

TEST_CASE("the time stop state and the root survive a save")
{
    GameplayActorArcaneState arcane;
    arcane.rootRemainingSeconds = 2.5f;
    arcane.timeStopRemainingSeconds = 7.0f;
    OutdoorWorldRuntime::MapActorState outdoor;
    outdoor.spawnedAtRuntime = true;
    outdoor.arcane = arcane;
    OutdoorWorldRuntime::MapActorState outdoorRead;
    REQUIRE(SaveSections::decode(SaveSections::encode(outdoor), outdoorRead));
    CHECK_EQ(outdoorRead.arcane.rootRemainingSeconds, doctest::Approx(2.5f));
    CHECK_EQ(outdoorRead.arcane.timeStopRemainingSeconds, doctest::Approx(7.0f));

    Party::Snapshot party;
    Character caster = arcaneCaster();
    caster.timeStopCastsToday = 2;
    caster.armageddonCastsToday = 1;
    caster.dailySpellDay = 41;
    party.members.push_back(caster);
    Party::Snapshot partyRead;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(party), partyRead));
    REQUIRE_EQ(partyRead.members.size(), 1u);
    CHECK_EQ(partyRead.members.front().timeStopCastsToday, 2);
    CHECK_EQ(partyRead.members.front().armageddonCastsToday, 1);
    CHECK_EQ(partyRead.members.front().dailySpellDay, 41);
}

TEST_CASE("a spell's cooldown comes from spells.txt, runs in the world's time and survives a save")
{
    const SpellEntry *pCage = gameData().spellTable.findById(int(spellIdValue(SpellId::ArcaneCage)));
    REQUIRE(pCage != nullptr);
    CHECK_EQ(pCage->cooldownSeconds, doctest::Approx(15.0f));
    const SpellEntry *pMark = gameData().spellTable.findById(int(spellIdValue(SpellId::ArcaneMark)));
    REQUIRE(pMark != nullptr);
    CHECK_EQ(pMark->cooldownSeconds, doctest::Approx(0.0f));

    Character caster = arcaneCaster();
    startSpellCooldown(caster, spellIdValue(SpellId::ArcaneMark), 0.0f);
    CHECK(caster.spellCooldowns.empty());
    startSpellCooldown(caster, spellIdValue(SpellId::ArcaneCage), pCage->cooldownSeconds);
    CHECK_EQ(spellCooldownRemaining(caster, spellIdValue(SpellId::ArcaneCage)), doctest::Approx(15.0f));
    CHECK_EQ(spellCooldownRemaining(caster, spellIdValue(SpellId::ArcaneMark)), doctest::Approx(0.0f));

    // The party's timed states take game seconds: 30 of them a second of real time.
    Party::Snapshot snapshot;
    snapshot.members.push_back(caster);
    Party party;
    party.restoreSnapshot(snapshot);
    party.advanceTimedStates(10.0f * GameSecondsPerCooldownSecond);
    REQUIRE(party.member(0) != nullptr);
    CHECK_EQ(spellCooldownRemaining(*party.member(0), spellIdValue(SpellId::ArcaneCage)), doctest::Approx(5.0f));

    Party::Snapshot saved;
    saved.members.push_back(*party.member(0));
    Party::Snapshot read;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(saved), read));
    REQUIRE_EQ(read.members.size(), 1u);
    REQUIRE_EQ(read.members.front().spellCooldowns.size(), 1u);
    CHECK_EQ(read.members.front().spellCooldowns.front().spellId, spellIdValue(SpellId::ArcaneCage));
    CHECK_EQ(read.members.front().spellCooldowns.front().remainingSeconds, doctest::Approx(5.0f));

    party.advanceTimedStates(6.0f * GameSecondsPerCooldownSecond);
    CHECK(party.member(0)->spellCooldowns.empty());
}

TEST_CASE("a solo channel's missiles leave the casting hand under the view as it is when each leaves")
{
    // The party at (1000, 2000), feet at 100, the eye 90 above; the hand at the screen's centre, cast facing +X.
    PartyMissileVolley volley;
    volley.sourceOffsetX = 5.0f;
    volley.sourceOffsetY = 6.0f;
    volley.sourceOffsetZ = 50.0f;
    const std::array<float, 3> fromFeet = partyMissileVolleySource(volley, 1000.0f, 2000.0f, 100.0f, std::nullopt);
    CHECK_EQ(fromFeet[0], doctest::Approx(1005.0f));
    CHECK_EQ(fromFeet[1], doctest::Approx(2006.0f));
    CHECK_EQ(fromFeet[2], doctest::Approx(150.0f));

    volley.handScreenPoint = std::array<float, 2>{0.0f, 0.0f};
    volley.viewOffsetZ = 90.0f;
    volley.viewAspectRatio = 16.0f / 9.0f;
    // The cast's view: 32 in front of the eye along +X.
    const std::array<float, 3> atCast = partyMissileVolleySource(volley, 1000.0f, 2000.0f, 100.0f, std::nullopt);
    CHECK_EQ(atCast[0], doctest::Approx(1032.0f));
    CHECK_EQ(atCast[1], doctest::Approx(2000.0f));
    CHECK_EQ(atCast[2], doctest::Approx(190.0f));
    // Turned to +Y since: the next missile leaves there.
    const std::array<float, 3> turned = partyMissileVolleySource(
        volley, 1000.0f, 2000.0f, 100.0f, std::pair{std::numbers::pi_v<float> / 2.0f, 0.0f});
    CHECK_EQ(turned[0], doctest::Approx(1000.0f).epsilon(0.001));
    CHECK_EQ(turned[1], doctest::Approx(2032.0f));
    CHECK_EQ(turned[2], doctest::Approx(190.0f));
}

TEST_CASE("Arcane missiles leave turned off their line from alternating sides, straight at a monster close by")
{
    const std::array<float, 3> source = {0.0f, 0.0f, 100.0f};
    // 10 m ahead along +X, 50 below the hand.
    const std::array<float, 3> far = {1050.0f, 0.0f, 50.0f};
    const std::array<float, 3> first = ArcaneSpell::missileWeaveAim(source, far, 0);
    const std::array<float, 3> second = ArcaneSpell::missileWeaveAim(source, far, 1);
    // Same distance and height; 30 degrees to the left (+Y), then to the right.
    CHECK_EQ(std::hypot(first[0], first[1]), doctest::Approx(1050.0f));
    CHECK_EQ(first[2], doctest::Approx(50.0f));
    CHECK_EQ(std::atan2(first[1], first[0]), doctest::Approx(std::numbers::pi_v<float> / 6.0f));
    CHECK_EQ(std::atan2(second[1], second[0]), doctest::Approx(-std::numbers::pi_v<float> / 6.0f));
    // 2 m away: straight at it.
    const std::array<float, 3> near = {210.0f, 0.0f, 50.0f};
    const std::array<float, 3> straight = ArcaneSpell::missileWeaveAim(source, near, 0);
    CHECK_EQ(straight[0], doctest::Approx(210.0f));
    CHECK_EQ(straight[1], doctest::Approx(0.0f));
}
