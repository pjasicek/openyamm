#include "game/rules/maw/MawSpellFormulas.h"

#include <algorithm>
#include <array>
#include <cmath>

namespace OpenYAMM::Game
{
namespace
{
// The Arcane school's damaging spells (Magic Arrow, Force Wave, Spell Reaver, Arcane Missiles, Warding Rune, Power
// Draw, Mana Storm: 133, 134, 137-140, 142) follow MAW's own; Silence (135) and Arcane Cage (141) are crowd control.
constexpr std::array<uint32_t, 44> DamageSpells = {
    2, 6, 7, 8, 9, 10, 11, 15, 18, 20, 22, 24, 26, 29, 32, 37, 39, 41, 43,
    44, 52, 59, 65, 70, 76, 78, 79, 84, 87, 90, 93, 97, 98, 99, 103, 111, 123,
    133, 134, 137, 138, 139, 140, 142,
};
constexpr std::array<uint32_t, 6> HealSpells = {49, 54, 55, 68, 74, 77};
constexpr std::array<uint32_t, 15> CrowdControlSpells = {
    34, 35, 48, 60, 62, 63, 66, 81, 92, 94, 96, 113, 122, 135, 141};

template <size_t Size>
bool contains(const std::array<uint32_t, Size> &list, uint32_t spellId)
{
    return std::find(list.begin(), list.end(), spellId) != list.end();
}

double masteryCostFactor(SkillMastery mastery)
{
    return 1 - 0.125 * std::clamp(int(mastery), 0, 4);
}
}

MawSpellCategory mawSpellCategory(uint32_t spellId)
{
    if (contains(DamageSpells, spellId))
    {
        return MawSpellCategory::Damage;
    }

    if (contains(HealSpells, spellId))
    {
        return MawSpellCategory::Heal;
    }

    return contains(CrowdControlSpells, spellId) ? MawSpellCategory::CrowdControl : MawSpellCategory::Other;
}

double mawPersonalityCostFactor(double personality, double partyTotalLevel)
{
    return std::pow(0.99, std::max(personality, 0.0) / (10 + 0.06 * std::min(partyTotalLevel, 1000.0)));
}

int mawSpellManaCost(
    MawSpellCategory category,
    int baseCost,
    double ascensionSkill,
    SkillMastery ascensionMastery,
    double personalityFactor)
{
    const double s = std::max(ascensionSkill, 0.0);
    const double mastery = masteryCostFactor(ascensionMastery);

    switch (category)
    {
        case MawSpellCategory::Damage:
            return int(std::min(std::ceil(baseCost * (1 + 0.125 * s) * std::pow(1.04, s) * mastery * personalityFactor),
                double(MawMaximumManaCost)));
        case MawSpellCategory::Heal:
            return int(std::min(std::floor(baseCost * (1 + 0.125 * s) * std::pow(1.04, s) * mastery * personalityFactor
                                           + 0.5),
                double(MawMaximumManaCost)));
        case MawSpellCategory::CrowdControl:
            return int(std::min(std::ceil(baseCost * (1 + 0.2 * s) * std::pow(1.03, s) * mastery * personalityFactor),
                double(MawMaximumManaCost)));
        default:
            return baseCost;
    }
}

int mawCrowdControlDelay(int tableDelay, double ascensionSkill, double schoolSkill)
{
    // Ascension above the school no longer slows the cast; mawCrowdControlMinutes takes the time it held back off the
    // duration instead (user, 2026-12-08).
    return int(std::floor(tableDelay * std::pow(1.015, std::min(ascensionSkill - schoolSkill, 0.0)) + 0.5));
}

const MawCrowdControlSpell *mawCrowdControlSpell(uint32_t spellId)
{
    // MAW's CCMAP leaves out the Dark Elf's Blind (102), whose MM8 duration of 5 minutes a skill point holds a
    // monster for hours at MAW's skill levels (issue #60): here it is a control spell like Enslave (DEVIATIONS.md),
    // in Austerity with the old Enslave's chance and time (its mana stays the table's, as MAW's for a spell outside
    // CCMAP).
    // Arcane Silence (135, control group) and Arcane Cage (141, paralysis) are OpenYAMM's own rows
    // (ARCANE_IMPLEMENTATION.md phase 2): Silence 6 minutes at Grandmaster (12 seconds, as Slow), Cage 3 (6 seconds,
    // the study's cap, as Paralyze); their Austerity columns copy Mass Fear's and Paralyze's.
    // Columns: id, minutes, group, flat, no Ascension; then the old chance per point, minutes, base and scaling cost.
    static constexpr std::array<MawCrowdControlSpell, 15> Spells = {{
        {35, 6, 1, false, false, 0.03, 6, 1, 3},
        {60, 10, 2, false, false, 0.05, 7, 5, 4},
        {113, 10, 2, false, false, 0.05, 12, 1, 4},
        {62, 4.5, 2, false, false, 0.04, 3, 1, 1.5},
        {63, 3, 2, false, false, 0.1, 5, 1, 0.5},
        {122, 4, 2, false, true, 0.005, 3, 1, 2},
        {66, 5, 2, false, false, 0.07, 4, 1, 1},
        {81, 3, 3, false, false, 0.04, 4, 1, 3},
        {92, 4, 1, true, false, 0.01, 4, 1, 2},
        {96, 6, 1, false, false, 0.07, 6, 1, 3},
        {48, 5, 2, false, false, 0.005, 5, 1, 0.5},
        {94, 10, 2, false, false, 0.07, 4, 1, 1.5},
        {102, 5, 2, false, false, 0.07, 4, 1, 1},
        {135, 6, 2, false, false, 0.1, 5, 1, 0.5},
        {141, 3, 3, false, false, 0.04, 4, 1, 3},
    }};

    for (const MawCrowdControlSpell &spell : Spells)
    {
        if (spell.spellId == spellId)
        {
            return &spell;
        }
    }

    return nullptr;
}

const MawCrowdControlSpell *mawOldCrowdControlSpell(uint32_t spellId)
{
    // Stun: 0.01 a point, 2 minutes in OLD_CC_MINUTES (unused: CCMAP gives it no debuff to time), 1 + level / 10 / 3.
    static constexpr MawCrowdControlSpell Stun = {34, 0, 3, false, false, 0.01, 2, 1, 10};
    return spellId == Stun.spellId ? &Stun : mawCrowdControlSpell(spellId);
}

double mawCrowdControlMinutes(
    const MawCrowdControlSpell &spell,
    SkillMastery mastery,
    double ascensionSkill,
    double schoolSkill,
    int resistance,
    bool soloParty)
{
    static constexpr std::array<double, 4> MasterySteps = {0.5, 0.65, 0.8, 1.0};
    const double step = spell.flat ? 1 : MasterySteps[size_t(std::clamp(int(mastery), 1, 4)) - 1];
    double minutes = spell.baseMinutes * step;

    if (!spell.ignoresAscension)
    {
        // MAW's 1.015^Ascension, less the slowdown mawCrowdControlDelay no longer makes for Ascension above the
        // school: 1.015^min(Ascension, school).
        const double grown = std::min(std::max(ascensionSkill, 0.0), std::max(schoolSkill, 0.0));
        minutes *= std::pow(1.015, grown) / (1 + std::max(resistance, 0) / 100.0);
    }

    return minutes * (soloParty ? 2 : 1);
}

double mawDiminishingReturnsMultiplier(double recentShare)
{
    return recentShare >= 0.60 ? 0
        : recentShare >= 0.45  ? 0.25
        : recentShare >= 0.30  ? 0.5
        : recentShare >= 0.15  ? 0.75
                               : 1;
}

double mawCrowdControlChance(int monsterLevel, int resistance, double skill, double chanceMult, bool boss)
{
    double level = std::max(
        std::floor(((monsterLevel / 4.0 + resistance + 30) / (1 + chanceMult * skill) - 30) * 4 + 0.5), 0.0);
    level *= boss ? 2 : 1;
    return 30 / (30 + level / 4);
}

double mawStunChance(int monsterLevel, int resistance, double skill, bool boss)
{
    return mawCrowdControlChance(monsterLevel, resistance, skill, 0.01, boss);
}

int mawOldCrowdControlResistance(int monsterLevel, int tableLevel, int resistance)
{
    const int bolster = tableLevel > 0
        ? std::max(int(std::floor((std::min(monsterLevel, 255) - tableLevel) / 2.0 + 0.5)), 0)
        : 0;
    return std::min(resistance + bolster, bolster + 200);
}

double mawOldCrowdControlChance(
    const MawCrowdControlSpell &spell,
    int monsterLevel,
    int tableLevel,
    int resistance,
    double skill,
    bool boss)
{
    constexpr uint32_t Stun = 34;
    const double chance = mawCrowdControlChance(std::min(monsterLevel, 255),
        mawOldCrowdControlResistance(monsterLevel, tableLevel, resistance), skill, spell.chanceMult, boss);
    return spell.spellId == Stun ? chance : std::max(chance, 0.15);
}

double mawOldCrowdControlTooltipChance(const MawCrowdControlSpell &spell, int casterLevel, double skill)
{
    constexpr uint32_t Stun = 34;
    const double level = std::min(std::max(casterLevel, 0), 255);
    const double chance = std::min(30 / (30 + level * 0.75) * (1 + std::max(skill, 0.0) * spell.chanceMult), 1.0);
    return spell.spellId == Stun ? chance : std::max(chance, 0.15);
}

double mawCrowdControlDifficulty(int bolsterAmount, bool insanity, bool austerity)
{
    double difficulty = bolsterAmount == 600 ? 3 : std::max((bolsterAmount - 100) / 200.0 + 1, 1.0);
    difficulty = insanity ? 5 : difficulty;
    return austerity ? difficulty * 2.5 : difficulty;
}

int mawOldCrowdControlManaCost(
    const MawCrowdControlSpell &spell,
    int casterLevel,
    double difficulty,
    double personalityFactor)
{
    const double cost = std::floor((spell.baseCost + casterLevel / spell.scalingCost / 3) * (1 + 2 * difficulty) + 0.5);
    return int(std::min(std::ceil(cost * personalityFactor), double(MawMaximumManaCost)));
}

std::optional<MawHealSpell> mawHealSpell(uint32_t spellId, SkillMastery mastery, bool insanity)
{
    // Cost, base and per point by mastery N/E/M/G; a zero cost means the mastery cannot cast it.
    struct Row
    {
        uint32_t spellId;
        std::array<int, 4> cost;
        std::array<double, 4> base;
        std::array<double, 4> perPoint;
    };

    static constexpr std::array<Row, 6> Rows = {{
        {68, {2, 4, 6, 8}, {4, 8, 12, 16}, {2, 3, 4, 6}},
        {49, {0, 5, 10, 20}, {0, 10, 20, 30}, {0, 4, 6, 8}},
        {74, {0, 0, 15, 25}, {0, 0, 25, 40}, {0, 0, 7, 10}},
        {54, {0, 0, 25, 40}, {0, 0, 0, 0}, {0, 0, 7, 9}},
        {55, {0, 0, 0, 100}, {0, 0, 0, 150}, {0, 0, 0, 21}},
        {77, {0, 0, 0, 30}, {0, 0, 0, 15}, {0, 0, 0, 4}},
    }};
    static constexpr std::array<Row, 6> InsanityRows = {{
        {68, {6, 15, 24, 40}, {12, 24, 36, 48}, {6, 9, 12, 15}},
        {49, {0, 15, 30, 60}, {0, 20, 40, 60}, {0, 8, 12, 16}},
        {74, {0, 0, 45, 100}, {0, 0, 50, 100}, {0, 0, 16, 25}},
        {54, {0, 0, 25, 40}, {0, 0, 0, 0}, {0, 0, 7, 9}},
        {55, {0, 0, 0, 300}, {0, 0, 0, 450}, {0, 0, 0, 50}},
        {77, {0, 0, 0, 150}, {0, 0, 0, 50}, {0, 0, 0, 12}},
    }};

    if (mastery < SkillMastery::Normal)
    {
        return std::nullopt;
    }

    const size_t index = size_t(std::min(int(mastery), 4)) - 1;

    for (const Row &row : insanity ? InsanityRows : Rows)
    {
        if (row.spellId == spellId)
        {
            return row.cost[index] > 0 ? std::optional<MawHealSpell>({row.cost[index], row.base[index],
                                                                         row.perPoint[index]})
                                       : std::nullopt;
        }
    }

    return std::nullopt;
}

double mawHealAmount(
    const MawHealSpell &spell,
    double points,
    double ascensionSkill,
    double personality,
    double casterLevel)
{
    const double s = std::max(ascensionSkill, 0.0);
    const double ascension = std::pow(1.015, s);
    // The scaled base and per-point numbers are rounded, as Ascension rounds spell dice.
    const double base = std::floor(spell.base * (1 + 0.01 * s * s) * ascension + 0.5);
    const double perPoint = std::floor(spell.perPoint * (1 + 0.02 * s) * ascension + 0.5);
    return (base + perPoint * points) * (1 + std::max(personality, 0.0) / std::min(1000 + 3 * casterLevel, 4000.0));
}

double mawMassDistortionShare(bool austerity, double earthSkill)
{
    return austerity ? 0.02 + 0.02 * earthSkill : 0.15 + 0.005 * earthSkill;
}

double mawFocusHealBaseScale(double ascensionSkill)
{
    const double a = std::max(ascensionSkill, 0.0);
    return (1 + std::pow(a, 2.5) / 100) * std::pow(0.997, a);
}

double mawFocusHealDiceScale(double ascensionSkill)
{
    const double a = std::max(ascensionSkill, 0.0);
    return (1 + std::pow(a, 2.5) / 1000) * std::pow(0.997, a);
}

MawHealSpell mawFocusedHealSpell(const MawHealSpell &spell, double ascensionSkill)
{
    MawHealSpell focused = spell;
    focused.base = std::floor(spell.base * mawFocusHealBaseScale(ascensionSkill) + 0.5);
    focused.perPoint = std::floor(spell.perPoint * mawFocusHealDiceScale(ascensionSkill) + 0.5);
    return focused;
}

double mawFocusMana(double cost, double ascensionSkill, SkillMastery ascensionMastery)
{
    if (cost <= 0)
    {
        return 0;
    }

    const double a = std::max(ascensionSkill, 0.0);
    const double mastery = std::clamp(int(ascensionMastery), 0, 4);
    return (std::pow(cost, a / 25 + 1.2) + std::pow(a, 3.25) / 500 + std::max(cost - 2, 0.0) * a)
        * (1 - 0.125 * mastery);
}
}
