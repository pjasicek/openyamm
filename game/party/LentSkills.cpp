#include "game/party/LentSkills.h"

#include "game/gameplay/GameMechanics.h"
#include "game/party/Party.h"

#include <algorithm>
#include <limits>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint32_t MaxLentSkillLevel = std::numeric_limits<uint16_t>::max();

// A guest's character is as its game sent it. A mastery the game does not know would make every other player's game
// refuse the whole message (CoopCodec::readSessionRules).
uint8_t lentMastery(SkillMastery mastery)
{
    return std::min(uint8_t(mastery), uint8_t(SkillMastery::Grandmaster));
}

LentSkill lentSkillOf(const Character &member, SharedSkill skill)
{
    const std::string &name = sharedSkillName(skill);
    const CharacterSkill *pSkill = member.findSkill(name);
    LentSkill lent;
    lent.skill = skill;

    if (pSkill != nullptr)
    {
        lent.level = uint16_t(std::min<uint32_t>(pSkill->level, MaxLentSkillLevel));
        lent.mastery = lentMastery(pSkill->mastery);
    }

    lent.bonus = int16_t(std::clamp<int>(member.skillBonus(name), std::numeric_limits<int16_t>::min(),
        std::numeric_limits<int16_t>::max()));

    if (skill == SharedSkill::Merchant)
    {
        lent.merchantBonus = member.merchantBonus;
        lent.glamourPower = member.glamourPower;
        lent.glamourMastery = lentMastery(member.glamourMastery);
    }

    return lent;
}
}

const std::string &sharedSkillName(SharedSkill skill)
{
    static const std::string Names[SharedSkillCount] = {
        "RepairItem", "IdentifyItem", "IdentifyMonster", "Merchant", "Merchant"};
    return Names[size_t(skill)];
}

std::vector<LentSkill> skillsToLend(const Party &party)
{
    std::vector<LentSkill> skills;

    for (uint8_t index = 0; index < SharedSkillCount; ++index)
    {
        const SharedSkill skill = SharedSkill(index);
        const Character *pBest = nullptr;
        int bestScore = 0;

        for (const Character &member : party.members())
        {
            const int score = GameMechanics::canAct(member) ? party.sharedSkillScore(skill, member) : 0;

            if (score > bestScore)
            {
                pBest = &member;
                bestScore = score;
            }
        }

        if (pBest != nullptr)
        {
            skills.push_back(lentSkillOf(*pBest, skill));
        }
    }

    return skills;
}

void addLentSkill(std::vector<LentSkill> &skills, const LentSkill &skill, const Party &borrower)
{
    const auto known = std::find_if(skills.begin(), skills.end(),
        [&skill](const LentSkill &other) { return other.skill == skill.skill; });

    if (known == skills.end())
    {
        skills.push_back(skill);
    }
    else if (borrower.sharedSkillScore(skill.skill, lentSkillHolder(skill))
        > borrower.sharedSkillScore(skill.skill, lentSkillHolder(*known)))
    {
        *known = skill;
    }
}

Character lentSkillHolder(const LentSkill &skill)
{
    const std::string &name = sharedSkillName(skill.skill);
    Character holder;
    // For the item log alone: no screen names him.
    holder.name = "another player's";
    holder.health = 1;
    holder.maxHealth = 1;

    if (skill.level > 0)
    {
        holder.skills[name] = CharacterSkill{name, skill.level, SkillMastery(skill.mastery)};
    }

    if (skill.bonus != 0)
    {
        holder.itemSkillBonuses[name] = skill.bonus;
    }

    holder.merchantBonus = skill.merchantBonus;
    holder.glamourPower = skill.glamourPower;
    holder.glamourMastery = SkillMastery(skill.glamourMastery);
    return holder;
}
}
