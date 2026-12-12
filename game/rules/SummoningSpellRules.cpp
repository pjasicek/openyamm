#include "game/rules/SummoningSpellRules.h"

#include "game/party/SkillData.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game::SummoningSpell
{
const Numbers &numbers(bool maw)
{
    return maw ? MawNumbers : StandardNumbers;
}

size_t masteryIndex(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Expert:
            return 1;
        case SkillMastery::Master:
            return 2;
        case SkillMastery::Grandmaster:
            return 3;
        default:
            return 0;
    }
}

int anchoredAmount(double share, double anchorHp, int skillLevel, double skillPercent, double personalityFactor)
{
    const double skill = 1.0 + skillPercent / 100.0 * std::max(0, skillLevel);
    return std::max(1, int(std::lround(share * std::max(0.0, anchorHp) * skill * std::max(0.0, personalityFactor))));
}

float empowerSeconds(const Numbers &numbers, int skillLevel)
{
    return numbers.empowerBaseSeconds + numbers.empowerSecondsPerSkill * float(std::max(0, skillLevel));
}

int empowerDamagePercent(const Numbers &numbers, SkillMastery mastery)
{
    return numbers.empowerDamagePercent[masteryIndex(mastery)];
}

int empoweredDamage(int damage, int percent)
{
    return std::max(1, int(std::lround(double(damage) * (100.0 + std::max(0, percent)) / 100.0)));
}

int spiritLinkPercent(const Numbers &numbers, SkillMastery mastery)
{
    return numbers.spiritLinkPercent[masteryIndex(mastery)];
}

int spiritLinkShare(int damage, int percent, int petCapacity)
{
    if (damage <= 0 || percent <= 0 || petCapacity <= 0)
    {
        return 0;
    }

    return std::min(petCapacity, int(std::lround(double(damage) * std::min(100, percent) / 100.0)));
}

float bulwarkSeconds(const Numbers &numbers, SkillMastery mastery, bool boss)
{
    const float seconds = numbers.bulwarkSeconds[masteryIndex(mastery)];
    return boss ? seconds * numbers.bulwarkBossShare : seconds;
}

int sacrificeDamage(const Numbers &numbers, SkillMastery mastery, int petHp)
{
    return std::max(1, int(std::lround(numbers.sacrificeShare[masteryIndex(mastery)] * std::max(0, petHp))));
}

int absorbByWard(int &wardHp, int damage)
{
    if (wardHp <= 0 || damage <= 0)
    {
        return damage;
    }

    const int absorbed = std::min(wardHp, damage);
    wardHp -= absorbed;
    return damage - absorbed;
}
}
