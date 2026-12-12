#pragma once

#include "game/party/SkillData.h"

#include <cstdint>
#include <optional>

namespace OpenYAMM::Game
{
// MAW's spell costs, cast times and heals (devdocs/maw/CLASSES_SPELLS_SPEC.md §1-2). Pure.

enum class MawSpellCategory : uint8_t
{
    // Costs and cast times follow the table.
    Other,
    // The 37 spells MAW rolls itself (spellPowers) and the Arcane school's seven damaging spells: Ascension raises
    // their cost (and in MAW their cast time; here their share, mawAscensionCastShare).
    Damage,
    // Heal, Remove Curse, Shared Life, Resurrection, Greater Heal (was Cure Disease) and Power Cure.
    Heal,
    // The 13 crowd-control spells, and the Arcane school's Silence and Arcane Cage.
    CrowdControl,
};

MawSpellCategory mawSpellCategory(uint32_t spellId);

// Personality cheapens spells: 0.99^(Personality / (10 + 0.06 x min(partyTotalLevel, 1000))) (SP:2172-2179).
double mawPersonalityCostFactor(double personality, double partyTotalLevel);

// No spell costs more than this (SP:2186, 2269-2272, 2363).
constexpr int MawMaximumManaCost = 65000;

// A cast's mana: damage ceil(base x (1 + 0.125s) x 1.04^s x (1 - 0.125m) x P), heals the same curve rounded, crowd
// control ceil(base x (1 + 0.2s) x 1.03^s x (1 - 0.125m) x P) (§1.1); s and m are the Ascension skill and mastery.
int mawSpellManaCost(
    MawSpellCategory category,
    int baseCost,
    double ascensionSkill,
    SkillMastery ascensionMastery,
    double personalityFactor,
    bool shamanDiscount = false);

// A crowd-control spell's cast time: round(table x 1.015^(Ascension - school skill)) (§1.3), never above the table's
// here (DEVIATIONS 216).
int mawCrowdControlDelay(int tableDelay, double ascensionSkill, double schoolSkill);

// A crowd-control spell (CCMAP, CLASSES_SPELLS_SPEC.md §4.1): its duration in game minutes at Grandmaster, its
// diminishing-returns group (1 is exempt) and its special rules.
struct MawCrowdControlSpell
{
    uint32_t spellId = 0;
    double baseMinutes = 0;
    int group = 1;
    // Shrinking Ray lasts its base at every mastery; Dragon Fear's duration follows its Dragon Ability mastery
    // without Ascension or resistance (applyCCDebuff, zzMaw-Spells.lua:1406-1414).
    bool flat = false;
    bool ignoresAscension = false;
    // Austerity's old chance-based crowd control (MAW da0d7bc0: CCMAP and OLD_CC_MINUTES, zzMaw-Spells.lua:1405-1447):
    // the chance each point of school skill adds, the flat game minutes a landed cast holds, and the mana's base and
    // level divisor.
    double chanceMult = 0;
    double oldMinutes = 0;
    double baseCost = 1;
    double scalingCost = 1;
};

// Null for a spell that is not crowd control under MAW (Stun has its own roll, mawStunChance).
const MawCrowdControlSpell *mawCrowdControlSpell(uint32_t spellId);
// The same for Austerity's old crowd control, which also has a row for Stun (its chance and mana; its paralysis keeps
// the engine's length).
const MawCrowdControlSpell *mawOldCrowdControlSpell(uint32_t spellId);

// A cast's duration in game minutes before diminishing returns: base x {0.5, 0.65, 0.8, 1}[mastery] x 1.015^Ascension
// / (1 + resistance / 100), twice as long for a party of one (SP:1406-1427). Ascension above the spell's school counts
// only up to the school, as it no longer slows the cast (mawCrowdControlDelay).
double mawCrowdControlMinutes(
    const MawCrowdControlSpell &spell,
    SkillMastery mastery,
    double ascensionSkill,
    double schoolSkill,
    int resistance,
    bool soloParty);

// The duration multiplier of diminishing returns from the share of the last 10 game minutes the target spent under
// the group's crowd control: 0 (immune) from 0.6, 0.25 from 0.45, 0.5 from 0.3, 0.75 from 0.15 (SP:1734-1852).
double mawDiminishingReturnsMultiplier(double recentShare);

// A control roll's chance (calcEffectChance, SP:2031-2041): 30 / (30 + L / 4), L = max(round(((level / 4 + resistance
// + 30) / (1 + chanceMult x skill) - 30) x 4), 0), doubled on bosses.
double mawCrowdControlChance(int monsterLevel, int resistance, double skill, double chanceMult, bool boss);
// Stun's chance: the control roll at 0.01 a point (DM:334-357).
double mawStunChance(int monsterLevel, int resistance, double skill, bool boss);

// The resistance a monster carried under the old bolster (oldCCResistance, SP:1457-1462): its own plus
// max(round((min(level, 255) - table level) / 2), 0), at most that part + 200. A table level of 0 (a caller that does
// not know it) adds no part.
int mawOldCrowdControlResistance(int monsterLevel, int tableLevel, int resistance);
// Austerity's old chance (oldCCChance, SP:1464-1473): the control roll on min(level, 255) and the old resistance, at
// least 15 % except for Stun.
double mawOldCrowdControlChance(
    const MawCrowdControlSpell &spell,
    int monsterLevel,
    int tableLevel,
    int resistance,
    double skill,
    bool boss);
// The old chance the spellbook shows (ascendCCTooltips, SP:2522-2541): against a monster of the caster's level with
// resistance half its level, min(30 / (30 + 0.75 x min(level, 255)) x (1 + skill x chanceMult), 1), at least 15 %
// except for Stun.
double mawOldCrowdControlTooltipChance(const MawCrowdControlSpell &spell, int casterLevel, double skill);
// The difficulty factor of crowd-control mana (getCCDiffMult, SP:1420-1432): max((bolster - 100) / 200 + 1, 1), 3 at
// bolster 600, 5 in the madness modes, x2.5 in Austerity.
double mawCrowdControlDifficulty(int bolsterAmount, bool insanity, bool austerity);
// Austerity's old crowd-control mana at every mastery (ascendCCSpellCosts, SP:2481-2493): min(ceil(round((base +
// level / scalingCost / 3) x (1 + 2 x difficulty)) x Personality), 65000).
int mawOldCrowdControlManaCost(
    const MawCrowdControlSpell &spell,
    int casterLevel,
    double difficulty,
    double personalityFactor);

// A healing spell's numbers at a mastery (§1.6), or nothing below its mastery.
struct MawHealSpell
{
    int cost = 0;
    double base = 0;
    double perPoint = 0;
};

// Road to Insanity and Beyond Madness have their own costlier table (getBaseHealingSpells, SP:2335-2343).
std::optional<MawHealSpell> mawHealSpell(uint32_t spellId, SkillMastery mastery, bool insanity);

// A heal: (round(base x (1 + 0.01s^2) x 1.015^s) + round(perPoint x (1 + 0.02s) x 1.015^s) x points) x
// (1 + Personality / min(1000 + 3 x level, 4000)); `points` is the school skill (Shared Life uses half of it).
double mawHealAmount(
    const MawHealSpell &spell,
    double points,
    double ascensionSkill,
    double personality,
    double casterLevel);

// Mass Distortion's share of its target's current hit points before the difficulty scale (CalcSpellDamage,
// zzMaw-Spells.lua:2120-2128): 0.15 + 0.005 per point of Earth Magic; Austerity 0.02 + 0.02 per point (MAW 22d14b9a).
double mawMassDistortionShare(bool austerity, double earthSkill);

// Focused Ascension's heal curves (Austerity; Formulas.focusHealBaseScale, focusHealDiceScale): (1 + a^2.5 / 100) x
// 0.997^a for the base, (1 + a^2.5 / 1000) x 0.997^a per point.
double mawFocusHealBaseScale(double ascensionSkill);
double mawFocusHealDiceScale(double ascensionSkill);
// A focused caster's heal (focusedHealValues, zzMaw-Spells.lua:2720-2730): base and per point grown by the focus
// curves and rounded, for mawHealAmount with no further Ascension.
MawHealSpell mawFocusedHealSpell(const MawHealSpell &spell, double ascensionSkill);
// A focused caster's mana for a spell whose cost is `cost`, before Personality (Formulas.focusMana): (cost^(a/25 +
// 1.2) + a^3.25 / 500 + max(cost - 2, 0) x a) x (1 - 0.125m), m the Ascension mastery; 0 for a free spell.
double mawFocusMana(double cost, double ascensionSkill, SkillMastery ascensionMastery);
}
