// The spell rows of the MAW 37601b87 sync (devdocs/maw/UPSTREAM_SYNC_37601b87.md): Focused Ascension (F1-F7), Mass
// Distortion's real level and Austerity rework (C2, C3), Austerity's Shared Life (C5) and Fire Spike's oldest spike
// (C1); the outdoor map case is in MawSync37601b87SpellRuntimeTests.cpp.
#include "doctest/doctest.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellIds.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellFormulas.h"
#include "game/rules/maw/MawTexts.h"
#include "game/tables/SpellTable.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include <vector>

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

CharacterSpellCast castOf(const Character &member, const SpellEntry &spell, SkillMastery mastery, uint32_t skill)
{
    CharacterSpellCast cast;
    cast.pCaster = &member;
    cast.pSpell = &spell;
    cast.mastery = mastery;
    cast.skillLevel = skill;
    return cast;
}

SpellEntry spellWithId(int spellId)
{
    SpellEntry spell;
    spell.id = spellId;
    return spell;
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

TEST_CASE("Focused Ascension: Austerity only, trained Ascension above trained Meditation, not every class (F1)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    CHECK(mawAscensionFocused(austerity, caster("Sorcerer", 20, 10)));
    CHECK(mawAscensionFocused(austerity, caster("Seraphim", 20, 10)));
    CHECK_FALSE(mawAscensionFocused(austerity, caster("Sorcerer", 20, 20)));
    CHECK_FALSE(mawAscensionFocused(austerity, caster("Sorcerer", 0, 0)));
    CHECK_FALSE(mawAscensionFocused(maw, caster("Sorcerer", 20, 10)));

    // Item bonuses do not count: the trained levels decide.
    Character bonus = caster("Sorcerer", 10, 10);
    bonus.itemSkillBonuses["Learning"] = 30;
    CHECK_FALSE(mawAscensionFocused(austerity, bonus));

    for (const char *pClass : {"DeathKnight", "Shaman", "Elementalist", "Assassin", "Dragon"})
    {
        CAPTURE(pClass);
        CHECK_FALSE(mawAscensionFocusAllowed(austerity, caster(pClass, 20, 10)));
        CHECK_FALSE(mawAscensionFocused(austerity, caster(pClass, 20, 10)));
    }

    CHECK(mawFocusSpell(2));
    CHECK(mawFocusSpell(99));
    CHECK_FALSE(mawFocusSpell(44));
    CHECK_FALSE(mawFocusSpell(55));
    CHECK_FALSE(mawFocusSpell(100));
    CHECK_FALSE(mawFocusSpell(0));
}

TEST_CASE("A focused caster's damage dice take the focus curves, with no school term (F2)")
{
    // Base 10, dice 1-10 at Ascension 20: flat round(10 x (1 + 20^3.5 / 2180) x 0.7) = 122, top round(11 x (1 +
    // 20^3 / 2260) x 0.7 - 1) = 34; the low end stays.
    const MawSpellDice focused = mawFocusedSpellDice({1, 10, 10}, 20);
    CHECK_EQ(focused.diceMin, 1);
    CHECK_EQ(focused.diceMax, 34);
    CHECK_EQ(focused.add, 122);
    CHECK_EQ(mawFocusBaseScale(0), doctest::Approx(1));
    CHECK_EQ(mawFocusDiceScale(0), doctest::Approx(1));

    SpellEntry fireBolt = spellWithId(2);
    fireBolt.damageDiceMin = 1;
    fireBolt.damageDiceSides = 10;
    fireBolt.damageBase = 10;
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    // A cast rolls its share of them, 1 / 1.016^20, as it no longer slows with Ascension (user, 2026-12-08).
    const MawSpellDice dice = mawCasterSpellDice(austerity, caster("Sorcerer", 20, 0), fireBolt).value();
    CHECK_EQ(dice.diceMax, 25);
    CHECK_EQ(dice.add, 89);

    // Unfocused, Austerity's Ascension formula (no Fire Magic trained, no Grandmaster cost: no boost); outside
    // Austerity the normal one (A2, MAW c63f2610).
    const auto shared = [](MawSpellDice dice)
    {
        const double share = mawAscensionCastShare(20);
        dice.diceMax = int(mawRound(dice.diceMax * share));
        dice.add = int(mawRound(dice.add * share));
        return dice;
    };
    const MawSpellDice normal = shared(mawAscendedSpellDice({1, 10, 10}, 20));
    const MawSpellDice unfocused = shared(MawAusteritySpell.dice({1, 10, 10}, 20, 0, 0));
    CHECK_EQ(mawCasterSpellDice(austerity, caster("Sorcerer", 20, 20), fireBolt)->diceMax, unfocused.diceMax);
    CHECK_EQ(mawCasterSpellDice(austerity, caster("Sorcerer", 20, 20), fireBolt)->add, unfocused.add);
    CHECK_EQ(mawCasterSpellDice(maw, caster("Sorcerer", 20, 0), fireBolt)->add, normal.add);
    // The Shaman cannot focus: in Austerity it reads the Learning skill like the rest (C7, MAW ade59c61).
    CHECK_EQ(mawCasterSpellDice(austerity, caster("Shaman", 20, 0), fireBolt)->add, unfocused.add);
}

TEST_CASE("A focused caster's mana grows with the spell's own cost, heals keep their table share (F3, F4)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    const SpellRules &spells = austerity.gameRules().spells;
    const Character focused = caster("Sorcerer", 20, 0);
    const Character unfocused = caster("Sorcerer", 20, 20);

    // (c^(a/25 + 1.2) + a^3.25 / 500 + max(c - 2, 0) a) x (1 - 0.125m), Ascension 20 at Master.
    CHECK_EQ(mawFocusMana(2, 20, SkillMastery::Master), doctest::Approx(23.6474).epsilon(0.0001));
    CHECK_EQ(mawFocusMana(0, 20, SkillMastery::Master), doctest::Approx(0));

    // Damage, a table-priced spell (Town Portal) and crowd control (Slow): ceil. A damage or heal cast costs its
    // share, 1 / 1.016^20 (user, 2026-12-08): Fire Bolt's 23.65 x 0.728 is 18.
    const SpellEntry fireBolt = spellWithId(2);
    const SpellEntry townPortal = spellWithId(31);
    const SpellEntry slow = spellWithId(35);
    CHECK_EQ(spells.manaCost(castOf(focused, fireBolt, SkillMastery::Normal, 10), 2), 18);
    CHECK_EQ(spells.manaCost(castOf(focused, townPortal, SkillMastery::Master, 10), 20), 497);
    CHECK_EQ(spells.manaCost(castOf(focused, slow, SkillMastery::Master, 10), 10), 184);
    CHECK_EQ(spells.manaCost(castOf(unfocused, townPortal, SkillMastery::Master, 10), 20), 20);

    // Heal at Grandmaster: focusMana(8) x 8 / 8 x the share, rounded (MAW's 136).
    const SpellEntry heal = spellWithId(68);
    CHECK_EQ(spells.manaCost(castOf(focused, heal, SkillMastery::Grandmaster, 10), 8), 99);

    // Mass Distortion and Resurrection are no focus spells; an aura still reserves instead.
    const SpellEntry massDistortion = spellWithId(44);
    const SpellEntry resurrection = spellWithId(55);
    CHECK_EQ(spells.manaCost(castOf(focused, massDistortion, SkillMastery::Expert, 10), 10),
        spells.manaCost(castOf(unfocused, massDistortion, SkillMastery::Expert, 10), 10));
    CHECK_EQ(spells.manaCost(castOf(focused, resurrection, SkillMastery::Grandmaster, 10), 100),
        spells.manaCost(castOf(unfocused, resurrection, SkillMastery::Grandmaster, 10), 100));
    CHECK_EQ(spells.manaCost(castOf(focused, spellWithId(3), SkillMastery::Master, 10), 10), 0);
}

TEST_CASE("A focused caster heals by the focus curves (F3)")
{
    // Heal at Grandmaster (16 + 6 per point) at Ascension 20: round(16 x 17.787) = 285, round(6 x 2.6262) = 16.
    const MawHealSpell focusedHeal = mawFocusedHealSpell({8, 16, 6}, 20);
    CHECK_EQ(focusedHeal.base, doctest::Approx(285));
    CHECK_EQ(focusedHeal.perPoint, doctest::Approx(16));

    MawRules austerity(austerityOptions(), MawMapLevels{});
    const SpellRules &spells = austerity.gameRules().spells;
    const SpellEntry heal = spellWithId(68);
    // 285 + 16 x 10 = 445 at the cast's share of 1 / 1.016^20.
    CHECK_EQ(spells.healAmount(castOf(caster("Sorcerer", 20, 0), heal, SkillMastery::Grandmaster, 10)).value(), 327);
    // Unfocused, the normal Ascension growth.
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    CHECK_EQ(spells.healAmount(castOf(caster("Sorcerer", 20, 20), heal, SkillMastery::Grandmaster, 10)).value(),
        maw.gameRules().spells.healAmount(castOf(caster("Sorcerer", 20, 20), heal, SkillMastery::Grandmaster, 10))
            .value());
}

TEST_CASE("Austerity's Shared Life gives twice the per point for every point of Spirit, with no cut (C5)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellEntry sharedLife = spellWithId(54);
    const Character plain = caster("Cleric", 0, 0);
    CharacterSpellCast cast = castOf(plain, sharedLife, SkillMastery::Grandmaster, 10);

    // Grandmaster: 18 x 10 in Austerity; elsewhere 9 x 10 / 2 - 4 x 10.
    CHECK_EQ(austerity.gameRules().spells.healAmount(cast).value(), 180);
    CHECK_EQ(maw.gameRules().spells.healAmount(cast).value(), 5);
    // Master: 14 x 10.
    cast.mastery = SkillMastery::Master;
    CHECK_EQ(austerity.gameRules().spells.healAmount(cast).value(), 140);
    // Scrolls too.
    cast.mastery = SkillMastery::Grandmaster;
    cast.fromScroll = true;
    CHECK_EQ(austerity.gameRules().spells.healAmount(cast).value(), 180);
    CHECK_EQ(maw.gameRules().spells.healAmount(cast).value(), 5);

    // A focused caster's Shared Life is a focus spell: round(18 x 2.6262) = 47 per point, 470 at the cast's share of
    // 1 / 1.016^20.
    CHECK_EQ(austerity.gameRules().spells.healAmount(castOf(caster("Cleric", 20, 0), sharedLife,
                 SkillMastery::Grandmaster, 10)).value(),
        340);
}

TEST_CASE("Mass Distortion reads the monster's real level past 255 (C2)")
{
    const SpellEntry massDistortion = spellWithId(44);
    const Character plain = caster("Sorcerer", 0, 0);
    const CharacterSpellCast cast = castOf(plain, massDistortion, SkillMastery::Grandmaster, 10);
    ActorRulesetFacts facts;
    facts.level = 300;
    const SpellTargetState target = {10000, 20000, &facts};

    // 20 % of 10000 x (300 / 250)^2 at MAW difficulty (the stored 255 gave 2081).
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    CHECK_EQ(maw.gameRules().combat.spellDamageOnTarget(cast, target).value_or(0), 2880);

    // Doom boss: 3.33 (1 + 300 / 75) x 2 (1 + 300 / 80), both by the real level (176 before).
    RulesetOptions doom;
    doom.challengeMode = RulesetChallengeMode::Doom;
    MawRules doomRules(doom, MawMapLevels{});
    facts.bossAffix = 1;
    CHECK_EQ(doomRules.gameRules().combat.spellDamageOnTarget(cast, target).value_or(0), 229);
}

TEST_CASE("Austerity's Mass Distortion: 2 % + 2 % per point, bosses divided at every difficulty, at most 90 % (C3)")
{
    const SpellEntry massDistortion = spellWithId(44);
    const Character plain = caster("Sorcerer", 0, 0);
    CharacterSpellCast cast = castOf(plain, massDistortion, SkillMastery::Grandmaster, 10);
    ActorRulesetFacts facts;
    facts.level = 300;
    const SpellTargetState target = {10000, 20000, &facts};
    MawRules austerity(austerityOptions(), MawMapLevels{});
    const CombatRules &combat = austerity.gameRules().combat;

    // 22 % of 10000 / root(4); no growth with the level.
    CHECK_EQ(combat.spellDamageOnTarget(cast, target).value_or(0), 1100);
    // A boss of level 100: / root(4 x 2 (1 + 100 / 80)).
    facts.level = 100;
    facts.bossAffix = 1;
    CHECK_EQ(combat.spellDamageOnTarget(cast, target).value_or(0), 519);
    // Never more than 90 % of what is left.
    facts.bossAffix = 0;
    cast.skillLevel = 100;
    CHECK_EQ(combat.spellDamageOnTarget(cast, target).value_or(0), 9000);
    CHECK_EQ(mawMassDistortionShare(true, 10), doctest::Approx(0.22));
    CHECK_EQ(mawMassDistortionShare(false, 10), doctest::Approx(0.2));
}

TEST_CASE("Austerity's Grandmaster Mass Distortion costs by trained Earth, recovers by level (C3)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SpellEntry massDistortion = spellWithId(44);
    Character earth = caster("Sorcerer", 0, 0);
    earth.skills["EarthMagic"] = {"EarthMagic", 20, SkillMastery::Grandmaster};
    earth.itemSkillBonuses["EarthMagic"] = 30;

    // ceil(20^2.1 / 15) = 36, items not counted; at least 1.
    CHECK_EQ(austerity.gameRules().spells.manaCost(castOf(earth, massDistortion, SkillMastery::Grandmaster, 50), 30),
        36);
    const Character noEarth = caster("Sorcerer", 0, 0);
    CHECK_EQ(
        austerity.gameRules().spells.manaCost(castOf(noEarth, massDistortion, SkillMastery::Grandmaster, 0), 30), 1);
    // Elsewhere still by level.
    CHECK_EQ(maw.gameRules().spells.manaCost(castOf(earth, massDistortion, SkillMastery::Grandmaster, 50), 30),
        int(std::ceil(std::pow(50.0, 1.4) / 12.5)));

    // Recovery: as if by Ascension 70 / 7 + 4 = 14, 100 x 1.015^14, whatever the caster's Ascension. Elsewhere
    // Ascension no longer slows it (user, 2026-12-08).
    Character austere = caster("Sorcerer", 30, 0);
    austere.level = 70;
    Character reference = caster("Sorcerer", 14, 0);
    reference.level = 70;
    const int austerityTicks =
        austerity.gameRules().spells.recoveryTicks(castOf(austere, massDistortion, SkillMastery::Master, 10), 100);
    CHECK_EQ(austerityTicks, 123);
    CHECK_EQ(maw.gameRules().spells.recoveryTicks(castOf(reference, massDistortion, SkillMastery::Master, 10), 100),
        100);
    CHECK_EQ(maw.gameRules().spells.recoveryTicks(castOf(austere, massDistortion, SkillMastery::Master, 10), 100),
        100);
}

TEST_CASE("A focused caster cannot take up Immolation it could not cast, and burns without dice (F5, DEVIATIONS 143)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    // The regression table's Immolation has no flat part; MAW's has 10 (spellPowers, SP:2065).
    SpellTable spellTable = gameData.spellTable;
    SpellEntry *pImmolation = const_cast<SpellEntry *>(spellTable.findById(8));
    REQUIRE(pImmolation != nullptr);
    pImmolation->damageBase = 10;
    MawRules rules(austerityOptions(), MawMapLevels{});
    rules.setSpellTable(&spellTable);
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    party.setRules(&rules.gameRules());
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    Character &sorcerer = *party.member(3);
    sorcerer.skills["FireMagic"] = {"FireMagic", 10, SkillMastery::Grandmaster};
    sorcerer.skills["Learning"] = {"Learning", 60, SkillMastery::Grandmaster};
    const SpellRules &spells = rules.gameRules().spells;

    // Ascension 60 prices the cast far past the pool: refused with the cost, through the cast too.
    const std::optional<std::string> refusal = spells.castRefusal(party, 3, 8);
    REQUIRE(refusal.has_value());
    CHECK(refusal->find("Immolation would cost") != std::string::npos);
    PartySpellCastRequest request;
    request.casterMemberIndex = 3;
    request.spellId = 8;
    const PartySpellCastResult refused = PartySpellSystem::castSpell(party, world, spellTable, request);
    CHECK(refused.status == PartySpellCastStatus::NotEnoughSpellPoints);
    CHECK(refused.statusText.find("Immolation would cost") != std::string::npos);
    CHECK_FALSE(party.rulesetState().auraHolders.contains(8));

    // Unfocused it holds as before; a holder letting it go is never refused.
    sorcerer.skills["Meditation"] = {"Meditation", 60, SkillMastery::Grandmaster};
    CHECK_FALSE(spells.castRefusal(party, 3, 8).has_value());
    REQUIRE(spells.castAura(party, 3, 8) == AuraCastResult::Held);
    spells.updateAuras(party, 0.5f);
    std::set<int> unfocusedBurns;

    for (int roll = 0; roll < 200; ++roll)
    {
        unfocusedBurns.insert(spells.auraDamage(party, 8).value_or(-1));
    }

    sorcerer.skills.erase("Meditation");
    CHECK_FALSE(spells.castRefusal(party, 3, 8).has_value());

    // Focused, the burn is the focused flat part alone, as MAW's tick: no dice, only a crit can change it.
    std::set<int> focusedBurns;

    for (int roll = 0; roll < 200; ++roll)
    {
        focusedBurns.insert(spells.auraDamage(party, 8).value_or(-1));
    }

    const MawSpellDice flat = mawFocusedSpellDice(
        {pImmolation->damageDiceMin, pImmolation->damageDiceSides, pImmolation->damageBase}, 60);
    CHECK(unfocusedBurns.size() > 2);
    CHECK(focusedBurns.size() <= 2);
    CHECK(flat.add > 1000);
    CHECK(*focusedBurns.begin() >= flat.add);
    CHECK(*focusedBurns.begin() < flat.add * 2);
}

TEST_CASE("Austerity's texts: the focused and unfocused Ascension popups, Mass Distortion and Shared Life (F6, C3, C5)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules austerity(austerityOptions(), MawMapLevels{}, {}, {}, {}, installedTexts());
    MawRules maw(RulesetOptions{}, MawMapLevels{}, {}, {}, {}, installedTexts());
    Character focused = caster("Sorcerer", 20, 0);
    focused.skills["EarthMagic"] = {"EarthMagic", 10, SkillMastery::Grandmaster};
    focused.skills["SpiritMagic"] = {"SpiritMagic", 10, SkillMastery::Grandmaster};
    Character unfocused = focused;
    unfocused.skills["Meditation"] = {"Meditation", 30, SkillMastery::Master};
    PartySeed seed;
    seed.members = {focused, unfocused, caster("Shaman", 20, 0)};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&austerity.gameRules());
    const SkillTooltipText table = {"Table description.", {"N", "E", "M", "G"}};

    const auto learning = [&](const MawRules &rules, size_t memberIndex)
    {
        const SkillTooltipText text = rules.gameRules().skills.skillTooltip(party, party.members()[memberIndex],
            "Learning", table);
        CHECK(text.description.find('{') == std::string::npos);
        return withoutColor(text.description);
    };
    const std::string on = learning(austerity, 0);
    CHECK(on.find("Focused casting: ON (trained Ascension 20 is above Meditation 0)") != std::string::npos);
    CHECK(on.find("a 2 mana spell costs 18") != std::string::npos);
    const std::string off = learning(austerity, 1);
    CHECK(off.find("Focused casting: OFF") != std::string::npos);
    CHECK(off.find("(now 20 vs 30)") != std::string::npos);
    CHECK(off.find("control spells:") != std::string::npos);
    // A Shaman cannot focus; outside Austerity nobody hears of it.
    CHECK(learning(austerity, 2).find("Focused casting") == std::string::npos);
    CHECK(learning(maw, 0).find("Focused casting") == std::string::npos);

    const auto spellText = [&](const MawRules &rules, int spellId)
    {
        const SpellTooltipText text =
            rules.gameRules().spells.spellTooltip(party, party.members()[1], *gameData.spellTable.findById(spellId));
        CHECK(text.description.find('{') == std::string::npos);

        for (const std::string &line : text.masteryLines)
        {
            CHECK(line.find('{') == std::string::npos);
        }

        return text;
    };
    CHECK(withoutColor(spellText(austerity, 44).description).find("22 % of the monster's current hit points")
        != std::string::npos);
    CHECK(withoutColor(spellText(austerity, 44).description).find("never more than 90 %") != std::string::npos);
    CHECK(withoutColor(spellText(maw, 44).description).find("20 % of the monster's current hit points")
        != std::string::npos);
    CHECK(withoutColor(spellText(austerity, 54).masteryLines[3]).find("hit points per point of skill to the pool")
        != std::string::npos);
    CHECK(withoutColor(spellText(maw, 54).masteryLines[3]).find("per two points of skill") != std::string::npos);
}

TEST_CASE("MAW text variants sit over the ruleset's text and under a class line's")
{
    MawTextData texts;
    std::string error;
    REQUIRE_MESSAGE(texts.loadFromYaml(R"(
spells:
  44:
    description: general
    grandmaster: general line
classes:
  assassin:
    44:
      description: assassin
variants:
  austerity:
    spells:
      44:
        description: austere
      45:
        description: only austere
    skills:
      Learning:
        append: austere skill
skills:
  Learning:
    append: general skill
    normal: general normal
)",
                        error),
        error);

    CHECK_EQ(*texts.find("", 44)->description, "general");
    CHECK_EQ(*texts.find("", 44, {"austerity"})->description, "austere");
    CHECK_EQ(*texts.find("", 44, {"austerity"})->masteryLines[3], "general line");
    CHECK_EQ(*texts.find("assassin", 44, {"austerity"})->description, "assassin");
    CHECK_EQ(*texts.find("", 45, {"austerity"})->description, "only austere");
    CHECK_FALSE(texts.find("", 45).has_value());
    CHECK_FALSE(texts.find("", 44, {"unknown"})->masteryLines[0].has_value());
    CHECK_EQ(*texts.findSkill("", "Learning", {"austerity"})->append, "austere skill");
    CHECK_EQ(*texts.findSkill("", "Learning", {"austerity"})->masteryLines[0], "general normal");
    CHECK_EQ(*texts.findSkill("", "Learning")->append, "general skill");
}

TEST_CASE("MAW's Fire Spike at the limit takes the caster's oldest spike away; Standard refuses (C1)")
{
    CHECK_FALSE(standardSpellRules().fireSpikeReplacesOldest());
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    CHECK(maw.gameRules().spells.fireSpikeReplacesOldest());

    GameplayProjectileService service;
    GameplayProjectileService::FireSpikeTrapSpawnLimitInput input;
    input.sourcePartyMemberIndex = 1;
    input.skillMastery = uint32_t(SkillMastery::Normal);
    const auto trap = [](uint32_t member, uint32_t trapId, bool expired)
    {
        GameplayProjectileService::FireSpikeActiveTrapFacts facts;
        facts.sourcePartyMemberIndex = member;
        facts.trapId = trapId;
        facts.expired = expired;
        return facts;
    };
    // Three of the caster's (ids 7, 3, 9), one long gone, one of another member's.
    input.traps = {trap(1, 7, false), trap(1, 3, false), trap(0, 1, false), trap(1, 2, true), trap(1, 9, false)};

    GameplayProjectileService::FireSpikeTrapSpawnResult result = service.buildFireSpikeTrapSpawn(input);
    CHECK_FALSE(result.accepted);
    CHECK(result.removedTrapIds.empty());

    input.replaceOldest = true;
    result = service.buildFireSpikeTrapSpawn(input);
    CHECK(result.accepted);
    CHECK_EQ(result.removedTrapIds, std::vector<uint32_t>{3});

    // Past the limit (a lowered mastery), enough go to leave room for one more.
    input.traps.push_back(trap(1, 4, false));
    input.traps.push_back(trap(1, 5, false));
    result = service.buildFireSpikeTrapSpawn(input);
    CHECK(result.accepted);
    CHECK_EQ(result.removedTrapIds, (std::vector<uint32_t>{3, 4, 5}));

    // Below the limit nothing goes.
    input.skillMastery = uint32_t(SkillMastery::Grandmaster);
    result = service.buildFireSpikeTrapSpawn(input);
    CHECK(result.accepted);
    CHECK(result.removedTrapIds.empty());
}

TEST_CASE("Equal dice add the caster's top per point, not the table's, in every MAW mode (F2, MAW 797cbc04)")
{
    // Fire Bolt 8 + 1-2 per point: with no Ascension the top is round(2 x 0.7) = 1, the low end's 1, so each of ten
    // points adds 1 (the table's 2 before): round(8 x 0.7) + 10 = 16.
    SpellEntry fireBolt = spellWithId(2);
    fireBolt.damageDiceMin = 1;
    fireBolt.damageDiceSides = 2;
    fireBolt.damageBase = 8;
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const Character plain = caster("Sorcerer", 0, 0);
    const std::optional<SpellDamagePreview> preview =
        maw.gameRules().combat.spellDamagePreview(castOf(plain, fireBolt, SkillMastery::Normal, 10));
    REQUIRE(preview.has_value());
    CHECK_EQ(preview->minimum, 16);
    CHECK_EQ(preview->maximum, 16);

    // A focused caster at Ascension 1: round(3 x 1.0004 x 0.7 - 1) = 1, also equal; flat round(8 x 1.0005 x 0.7) = 6.
    MawRules austerity(austerityOptions(), MawMapLevels{});
    const std::optional<SpellDamagePreview> focused = austerity.gameRules().combat.spellDamagePreview(
        castOf(caster("Sorcerer", 1, 0), fireBolt, SkillMastery::Normal, 10));
    REQUIRE(focused.has_value());
    CHECK_EQ(focused->maximum, 16);

    // Unequal dice still roll: the focused top at Ascension 20 is round(3 x 4.54 x 0.7 - 1) = 9.
    const std::optional<SpellDamagePreview> rolled = austerity.gameRules().combat.spellDamagePreview(
        castOf(caster("Sorcerer", 20, 0), fireBolt, SkillMastery::Normal, 10));
    REQUIRE(rolled.has_value());
    CHECK(rolled->minimum < rolled->maximum);
}

TEST_CASE("A focused caster's Immolation text names the flat burn and the cast cost it must fit (F5, DEVIATIONS 143)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules austerity(austerityOptions(), MawMapLevels{}, {}, {}, {}, installedTexts());
    austerity.setSpellTable(&gameData.spellTable);
    Character focused = caster("Sorcerer", 20, 0);
    focused.skills["FireMagic"] = {"FireMagic", 10, SkillMastery::Grandmaster};
    Character unfocused = focused;
    unfocused.skills["Meditation"] = {"Meditation", 30, SkillMastery::Master};
    PartySeed seed;
    seed.members = {focused, unfocused};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&austerity.gameRules());
    const SpellEntry &immolation = *gameData.spellTable.findById(8);

    const std::string on =
        withoutColor(austerity.gameRules().spells.spellTooltip(party, party.members()[0], immolation).description);
    CHECK(on.find('{') == std::string::npos);
    CHECK(on.find("with no dice per point of skill") != std::string::npos);
    // The focused cast cost of Immolation's 15 at Ascension 20, Master: ceil(focusMana(15)), no Personality.
    const int cost = int(std::ceil(mawFocusMana(15, 20, SkillMastery::Master)));
    CHECK(on.find("focused cost of " + std::to_string(cost) + " mana") != std::string::npos);

    const std::string off =
        withoutColor(austerity.gameRules().spells.spellTooltip(party, party.members()[1], immolation).description);
    CHECK(off.find("per point of skill in Fire Magic") != std::string::npos);
    CHECK(off.find("focused") == std::string::npos);
}
