// Row C8 of the MAW 37601b87 sync (devdocs/maw/UPSTREAM_SYNC_37601b87.md): Austerity's old chance-based crowd control
// (MAW da0d7bc0, the CC as of a08f29f1), with no diminishing returns, Stun included. Other modes keep the February
// 2026 rework.
#include "doctest/doctest.h"
#include "game/party/Party.h"
#include "game/rules/ActorRulesetFacts.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawMonsterRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellFormulas.h"
#include "game/rules/maw/MawTexts.h"
#include "game/tables/SpellTable.h"
#include "tests/RegressionGameData.h"

#include <array>
#include <filesystem>
#include <fstream>
#include <optional>
#include <sstream>
#include <string>
#include <utility>

using namespace OpenYAMM::Game;

namespace
{
RulesetOptions austerityOptions(RulesetDifficulty difficulty = RulesetDifficulty::Maw)
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    options.difficulty = difficulty;
    return options;
}

Character controlCaster(uint32_t level = 50)
{
    Character character;
    character.name = "Caster";
    character.className = "Sorcerer";
    character.level = level;
    character.maxHealth = 1000;
    character.health = 1000;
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

// A cast that always lands under the old roll: a level-1 monster without resistance, skill 10.
CrowdControlCast sureCast(uint32_t spellId, const Character &caster, uint64_t key, double nowSeconds)
{
    CrowdControlCast cast;
    cast.spellId = spellId;
    cast.mastery = SkillMastery::Grandmaster;
    cast.skillLevel = 10;
    cast.pCaster = &caster;
    cast.targetLevel = 1;
    cast.tableLevel = 1;
    cast.targetKey = key;
    cast.partySize = 4;
    cast.nowSeconds = nowSeconds;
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

TEST_CASE("Austerity's old CC chance: old resistance, bosses doubled, 15 % floor except Stun (C8)")
{
    const MawCrowdControlSpell &slow = *mawOldCrowdControlSpell(35);
    const MawCrowdControlSpell &stun = *mawOldCrowdControlSpell(34);
    CHECK_EQ(slow.chanceMult, doctest::Approx(0.03));
    CHECK_EQ(stun.chanceMult, doctest::Approx(0.01));
    // Stun is no rework crowd control, only an old one.
    CHECK(mawCrowdControlSpell(34) == nullptr);

    // Old resistance: own + max(round((min(L, 255) - table level) / 2), 0), at most that part + 200.
    CHECK_EQ(mawOldCrowdControlResistance(100, 60, 30), 50);
    CHECK_EQ(mawOldCrowdControlResistance(100, 100, 250), 200);
    CHECK_EQ(mawOldCrowdControlResistance(400, 100, 0), 78);
    CHECK_EQ(mawOldCrowdControlResistance(40, 60, 30), 30);
    CHECK_EQ(mawOldCrowdControlResistance(100, 0, 30), 30);

    // Slow, skill 20, level 100 (table 60), resistance 30 -> 50: (25 + 50 + 30) / 1.6 - 30 = 35.625, x4 = 142.5 ->
    // 143; 30 / (30 + 143 / 4) = 0.4563; a boss doubles it to 286: 30 / 101.5 = 0.2956.
    CHECK_EQ(mawOldCrowdControlChance(slow, 100, 60, 30, 20, false), doctest::Approx(30 / 65.75));
    CHECK_EQ(mawOldCrowdControlChance(slow, 100, 60, 30, 20, true), doctest::Approx(30 / 101.5));
    // The generalised roll at 0.01 a point is the Stun chance of the other modes.
    CHECK_EQ(mawCrowdControlChance(100, 50, 20, 0.01, true), doctest::Approx(mawStunChance(100, 50, 20, true)));

    // A boss at level 200 (table 50), resistance 100 -> 175, skill 10. Stun: 255 / 1.1 - 30 = 201.82, x4 -> 807, x2
    // = 1614: 30 / 433.5 = 6.9 %, with no floor. Slow: 255 / 1.3 - 30 -> 665 x2 = 1330: 8.3 %, raised to 15 %.
    CHECK_EQ(mawOldCrowdControlChance(stun, 200, 50, 100, 10, true), doctest::Approx(30 / 433.5));
    CHECK_EQ(mawOldCrowdControlChance(slow, 200, 50, 100, 10, true), doctest::Approx(0.15));
    // A sure hit never goes past 100 %.
    CHECK_EQ(mawOldCrowdControlChance(slow, 1, 1, 0, 10, false), doctest::Approx(1));

    // The spellbook's chance: min(30 / (30 + 0.75 L) x (1 + skill x mult), 1), floored except Stun.
    CHECK_EQ(mawOldCrowdControlTooltipChance(slow, 50, 10), doctest::Approx(30 / 67.5 * 1.3));
    CHECK_EQ(mawOldCrowdControlTooltipChance(stun, 50, 10), doctest::Approx(30 / 67.5 * 1.1));
    CHECK_EQ(mawOldCrowdControlTooltipChance(*mawOldCrowdControlSpell(48), 200, 10),
        doctest::Approx(30 / 180.0 * 1.05));
    CHECK_EQ(mawOldCrowdControlTooltipChance(*mawOldCrowdControlSpell(48), 400, 10), doctest::Approx(0.15));
    CHECK_EQ(mawOldCrowdControlTooltipChance(*mawOldCrowdControlSpell(63), 1, 50), doctest::Approx(1));
}

TEST_CASE("Austerity's old CC holds its flat time with no diminishing returns, Stun included (C8)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    const SpellRules &spells = austerity.gameRules().spells;
    const Character caster = controlCaster();

    // OLD_CC_MINUTES x 2 real seconds; Blind (102, not in MAW's CCMAP) has the old Enslave's.
    const std::array<std::pair<uint32_t, float>, 13> seconds = {{
        {35, 12}, {60, 14}, {113, 24}, {62, 6}, {63, 10}, {122, 6}, {66, 8},
        {81, 8}, {92, 8}, {96, 12}, {48, 10}, {94, 8}, {102, 8},
    }};
    uint64_t key = 1;
    RulesetOptions options = austerityOptions();
    options.soloRun = true;
    MawRules solo(options, MawMapLevels{});

    for (const auto &[spellId, expected] : seconds)
    {
        CAPTURE(spellId);

        // A regular party of one holds for triple time. Dedicated solo keeps the existing duration.
        for (int recast = 0; recast < 6; ++recast)
        {
            CrowdControlCast cast = sureCast(spellId, caster, key, recast * expected);
            cast.mastery = recast % 2 == 0 ? SkillMastery::Normal : SkillMastery::Grandmaster;
            cast.partySize = recast < 3 ? 4 : 1;
            cast.boss = recast == 5;
            const float duration = cast.partySize == 1 ? 3 * expected : expected;
            CHECK_EQ(spells.crowdControlSeconds(cast).value_or(-1), doctest::Approx(duration));
            CHECK_EQ(solo.gameRules().spells.crowdControlSeconds(cast).value_or(-1), doctest::Approx(expected));
        }

        ++key;
    }

    // Stun keeps the engine's paralysis, 2 s + skill x mastery / 128, with no group-3 returns or boss halving.
    for (int recast = 0; recast < 10; ++recast)
    {
        CrowdControlCast stun = sureCast(34, caster, 99, recast);
        stun.boss = recast % 2 == 1;
        CHECK_EQ(spells.crowdControlSeconds(stun).value_or(-1), doctest::Approx(2.0 + 10.0 * 4 / 128));
    }

    // An Unstoppable boss is immune.
    ActorRulesetFacts unstoppable;
    unstoppable.level = 1;
    unstoppable.bossAffix = uint8_t(MawBossAffix::Unstoppable);

    for (const uint32_t spellId : {34u, 35u, 81u, 102u})
    {
        CAPTURE(spellId);
        CrowdControlCast cast = sureCast(spellId, caster, 200 + spellId, 0);
        cast.boss = true;
        cast.pTargetFacts = &unstoppable;
        CHECK_EQ(spells.crowdControlSeconds(cast).value_or(-1), 0.0f);
    }

    // Spells that are no crowd control keep the engine's handling.
    CHECK_FALSE(spells.crowdControlSeconds(sureCast(2, caster, 300, 0)).has_value());
}

TEST_CASE("Austerity's old CC lands at its chance, counted on the table level the worlds pass (C8)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    Character member = controlCaster();
    PartySeed seed;
    seed.members = {member};
    Party party;
    party.seed(seed);
    party.setRules(&austerity.gameRules());
    ActorRulesetFacts facts;
    facts.level = 100;

    // Slow, skill 20 on a level-100 monster of table level 60, resistance 30: 45.6 % (without the table level's part
    // it would be 56.3 %). 4000 casts, 5 standard deviations either way.
    constexpr int Casts = 4000;
    int landed = 0;

    for (int cast = 0; cast < Casts; ++cast)
    {
        const std::optional<float> seconds = partyCrowdControlSeconds(
            &party, 0, 35, 20, SkillMastery::Master, 30, facts, 60, false, "test", size_t(cast % 7), cast);
        REQUIRE(seconds.has_value());
        CHECK((*seconds == 0.0f || *seconds == doctest::Approx(36)));
        landed += *seconds > 0 ? 1 : 0;
    }

    CHECK_EQ(double(landed) / Casts, doctest::Approx(30 / 65.75).epsilon(0.09));
}

TEST_CASE("Austerity's old CC mana: level and difficulty, every mastery, Personality; focus still last (C8)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    const SpellRules &spells = austerity.gameRules().spells;
    const Character caster = controlCaster(50);
    const SpellEntry slow = spellWithId(35);

    // Difficulty: max((bolster - 100) / 200 + 1, 1) x 2.5 in Austerity, 3 at 600, 5 in the madness modes.
    CHECK_EQ(mawCrowdControlDifficulty(100, false, true), doctest::Approx(2.5));
    CHECK_EQ(mawCrowdControlDifficulty(0, false, true), doctest::Approx(2.5));
    CHECK_EQ(mawCrowdControlDifficulty(200, false, true), doctest::Approx(3.75));
    CHECK_EQ(mawCrowdControlDifficulty(600, false, false), doctest::Approx(3));
    CHECK_EQ(mawCrowdControlDifficulty(600, true, false), doctest::Approx(5));

    // MAW difficulty: x(1 + 2 x 2.5) = 6. Slow round((1 + 50 / 3 / 3) x 6) = 39, Mind Charm (5 + 50 / 4 / 3) x 6 =
    // 55, Stun (1 + 50 / 10 / 3) x 6 = 16, Mass Fear (1 + 50 / 0.5 / 3) x 6 = 206; the same at every mastery.
    for (const SkillMastery mastery : {SkillMastery::Normal, SkillMastery::Expert, SkillMastery::Grandmaster})
    {
        CAPTURE(int(mastery));
        CHECK_EQ(spells.manaCost(castOf(caster, slow, mastery, 10), 10), 39);
        CHECK_EQ(spells.manaCost(castOf(caster, spellWithId(60), mastery, 10), 10), 55);
        CHECK_EQ(spells.manaCost(castOf(caster, spellWithId(34), mastery, 10), 2), 16);
        CHECK_EQ(spells.manaCost(castOf(caster, spellWithId(63), mastery, 10), 15), 206);
    }

    // Hell: x(1 + 2 x 3.75) = 8.5, round(55.72) = 56; Nightmare x11: 72.
    MawRules hell(austerityOptions(RulesetDifficulty::Hell), MawMapLevels{});
    CHECK_EQ(hell.gameRules().spells.manaCost(castOf(caster, slow, SkillMastery::Master, 10), 10), 56);
    MawRules nightmare(austerityOptions(RulesetDifficulty::Nightmare), MawMapLevels{});
    CHECK_EQ(nightmare.gameRules().spells.manaCost(castOf(caster, slow, SkillMastery::Master, 10), 10), 72);
    // Personality cheapens it after the rounding: ceil(39 x factor).
    CHECK_EQ(mawOldCrowdControlManaCost(*mawOldCrowdControlSpell(35), 50, 2.5, 0.9), 36);

    // Dragon Fear keeps 15/15/25/30; Blind, outside MAW's CCMAP, keeps the table's cost.
    CHECK_EQ(spells.manaCost(castOf(caster, spellWithId(122), SkillMastery::Master, 10), 20), 25);
    CHECK_EQ(spells.manaCost(castOf(caster, spellWithId(102), SkillMastery::Master, 10), 20), 20);

    // A focused caster's mana runs last and prices crowd control too (F4).
    Character focused = controlCaster(50);
    focused.skills["Learning"] = {"Learning", 20, SkillMastery::Master};
    CHECK_EQ(spells.manaCost(castOf(focused, slow, SkillMastery::Master, 10), 10), 184);

    // Other modes keep the rework's Ascension-scaled cost.
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const MawAscension ascension = mawAscension(caster, MawAscensionUse::Cost);
    CHECK_EQ(maw.gameRules().spells.manaCost(castOf(caster, slow, SkillMastery::Master, 10), 10),
        mawSpellManaCost(MawSpellCategory::CrowdControl, 10, ascension.skill, ascension.mastery, 1));
}

TEST_CASE("Austerity's old CC recovers like any other spell; other modes keep the CC delay (C8)")
{
    MawRules austerity(austerityOptions(), MawMapLevels{});
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Character caster = controlCaster(50);
    caster.skills["Learning"] = {"Learning", 20, SkillMastery::Master};
    caster.skills["Meditation"] = {"Meditation", 30, SkillMastery::Master};
    const SpellEntry slow = spellWithId(35);
    const SpellEntry fireBolt = spellWithId(2);

    // The normal path: the same as a damage spell's at the same table delay.
    CHECK_EQ(austerity.gameRules().spells.recoveryTicks(castOf(caster, slow, SkillMastery::Master, 10), 100),
        austerity.gameRules().spells.recoveryTicks(castOf(caster, fireBolt, SkillMastery::Master, 10), 100));
    // Elsewhere round(table x 1.015^(Ascension - school skill)).
    CHECK_EQ(maw.gameRules().spells.recoveryTicks(castOf(caster, slow, SkillMastery::Master, 10), 100),
        mawCrowdControlDelay(100, 20, 10));
}

TEST_CASE("Other MAW modes keep the rework and Standard keeps its own roll (C8)")
{
    const Character caster = controlCaster();

    // The rework: Turn Undead at Novice is 5 x 0.5 game minutes, 5 s; a recast in the window is shortened (group 2).
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    CrowdControlCast novice = sureCast(48, caster, 1, 0);
    novice.mastery = SkillMastery::Normal;
    CHECK_EQ(maw.gameRules().spells.crowdControlSeconds(novice).value_or(-1), doctest::Approx(5));
    novice.nowSeconds = 5;
    CHECK(maw.gameRules().spells.crowdControlSeconds(novice).value_or(-1) < 5);
    // Austerity: the flat 10 s, again and again.
    MawRules austerity(austerityOptions(), MawMapLevels{});
    novice.nowSeconds = 0;
    CHECK_EQ(austerity.gameRules().spells.crowdControlSeconds(novice).value_or(-1), doctest::Approx(10));
    novice.nowSeconds = 10;
    CHECK_EQ(austerity.gameRules().spells.crowdControlSeconds(novice).value_or(-1), doctest::Approx(10));

    // Standard: nothing, its own resistance roll and durations (no boss history given).
    for (const uint32_t spellId : {34u, 35u, 102u})
    {
        CrowdControlCast cast = sureCast(spellId, caster, 5, 0);
        CHECK_FALSE(standardSpellRules().crowdControlSeconds(cast).has_value());
    }
}

TEST_CASE("Austerity's CC texts: flat time and chance, and the Ascension popup's CC mana line (C8)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawRules austerity(austerityOptions(), MawMapLevels{}, {}, {}, {}, installedTexts());
    MawRules maw(RulesetOptions{}, MawMapLevels{}, {}, {}, {}, installedTexts());
    Character member = controlCaster(50);
    member.skills["EarthMagic"] = {"EarthMagic", 10, SkillMastery::Grandmaster};
    member.skills["Learning"] = {"Learning", 20, SkillMastery::Master};
    member.skills["Meditation"] = {"Meditation", 30, SkillMastery::Master};
    PartySeed seed;
    // Two members: a party of one would double the rework's durations.
    seed.members = {member, controlCaster(50)};
    Party party;
    party.setItemTable(&gameData.itemTable);
    party.seed(seed);
    party.setRules(&austerity.gameRules());

    const auto spellText = [&](const MawRules &rules, int spellId)
    {
        const SpellTooltipText text =
            rules.gameRules().spells.spellTooltip(party, party.members()[0], *gameData.spellTable.findById(spellId));
        CHECK(text.description.find('{') == std::string::npos);

        for (const std::string &line : text.masteryLines)
        {
            CHECK(line.find('{') == std::string::npos);
        }

        return text;
    };

    // Slow at level 50, Earth 10: 30 / 67.5 x 1.3 = 58 %, 12 s flat at every mastery.
    const SpellTooltipText slow = spellText(austerity, 35);
    CHECK(withoutColor(slow.masteryLines[0]).find(
              "Lasts 12 seconds, 58 % chance against a monster of your level (+3 % per skill point)")
        != std::string::npos);
    CHECK(withoutColor(slow.masteryLines[3]).find("Lasts 12 seconds, 58 %") != std::string::npos);
    CHECK(withoutColor(slow.masteryLines[3]).find("1/8 speed") != std::string::npos);
    CHECK(withoutColor(slow.description).find("Ascension") == std::string::npos);
    // Stun: 30 / 67.5 x 1.1 = 49 %, paralysis 2 + 10 x 4 / 128 at Grandmaster.
    const SpellTooltipText stun = spellText(austerity, 34);
    CHECK(withoutColor(stun.masteryLines[3]).find("Paralyses for 2.3 seconds, 49 % chance") != std::string::npos);
    // Other modes keep the rework's durations: Ascension lengthens Grandmaster's 12 s up to Earth's 10 points, to
    // 13.9 (MAW's 16.2 at Ascension 20 slowed the cast; user, 2026-12-08).
    const SpellTooltipText rework = spellText(maw, 35);
    CHECK(withoutColor(rework.masteryLines[0]).find("chance") == std::string::npos);
    CHECK(withoutColor(rework.masteryLines[3]).find("Lasts 13.9 seconds") != std::string::npos);

    const SkillTooltipText table = {"Table description.", {"N", "E", "M", "G"}};
    const auto learning = [&](const MawRules &rules)
    {
        return withoutColor(
            rules.gameRules().skills.skillTooltip(party, party.members()[0], "Learning", table).description);
    };
    CHECK(learning(austerity).find("control spells: set by your level, not Ascension") != std::string::npos);
    CHECK(learning(maw).find("control spells: set by your level") == std::string::npos);
    CHECK(learning(maw).find("control spells:") != std::string::npos);
}
