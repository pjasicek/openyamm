#pragma once

#include "game/tables/ClassSkillTable.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class NpcDialogTable;
class Party;
class MergedTeacherTopicTable;
class SkillRules;
struct Character;

struct MasteryTeacherEvaluation
{
    bool approved = false;
    std::string displayText;
    std::string skillName;
    SkillMastery targetMastery = SkillMastery::None;
    int cost = 0;
};

struct MasteryTeacherTopicDefinition
{
    uint32_t topicId = 0;
    uint32_t skillId = 0;
    uint32_t masteryRank = 0;
    uint32_t textId = 0;
    uint32_t requiredGold = 0;
    uint32_t requiredSkill = 0;
    std::string skillName;
    SkillMastery targetMastery = SkillMastery::None;
};

struct SkillMasteryTrainingRequest
{
    std::string skillName;
    SkillMastery targetMastery = SkillMastery::None;
    uint32_t requiredGold = 0;
    uint32_t requiredSkill = 0;
    // False approves a lesson the party cannot pay for yet (the MM9 trainer marker).
    bool checkGold = true;
};

// Grandmaster Dodging and Grandmaster Unarmed each need skill 10 in the other.
inline constexpr uint32_t SecondGrandmasterSkillLevel = 10;

struct SecondMasteryRequirement
{
    std::string skillName;
    uint32_t level = 0;
};

// The other skill a mastery needs besides its own level; none for most masteries.
std::optional<SecondMasteryRequirement> secondMasteryRequirement(
    const std::string &skillName,
    SkillMastery targetMastery
);
// That need in words for the skill cards and the Trainers page, the skill named as the character's sheet names it (a
// MAW Dragon's Unarmed is Fangs); empty when there is none.
std::string secondMasteryRequirementText(
    const SkillRules &rules,
    const Character &character,
    const std::string &skillName,
    SkillMastery targetMastery
);
std::optional<MasteryTeacherTopicDefinition> resolveMasteryTeacherTopic(
    uint32_t topicId,
    const MergedTeacherTopicTable *pTeacherTopicTable
);
// A teacher's price for a mastery when its topic names none (before the ruleset's SkillRules::masteryTeacherCost).
int masteryTeacherStandardCost(const std::string &skillName, SkillMastery targetMastery);
bool isMasteryTeacherTopic(
    uint32_t topicId,
    const MergedTeacherTopicTable *pTeacherTopicTable
);
// The lesson for one party member (the house and MM6-MM8 teachers pass the active member; an MM9 trainer lists
// every member).
std::optional<MasteryTeacherEvaluation> evaluateSkillMasteryTraining(
    const SkillMasteryTrainingRequest &request,
    const Party &party,
    size_t memberIndex,
    const ClassSkillTable &classSkillTable,
    const NpcDialogTable &npcDialogTable
);
bool applySkillMasteryTraining(
    const SkillMasteryTrainingRequest &request,
    Party &party,
    size_t memberIndex,
    const ClassSkillTable &classSkillTable,
    const NpcDialogTable &npcDialogTable,
    std::string &message
);
std::optional<MasteryTeacherEvaluation> evaluateMasteryTeacherTopic(
    uint32_t topicId,
    const Party &party,
    const ClassSkillTable &classSkillTable,
    const NpcDialogTable &npcDialogTable,
    const MergedTeacherTopicTable *pTeacherTopicTable = nullptr
);
bool applyMasteryTeacherTopic(
    uint32_t topicId,
    Party &party,
    const ClassSkillTable &classSkillTable,
    const NpcDialogTable &npcDialogTable,
    const MergedTeacherTopicTable *pTeacherTopicTable,
    std::string &message
);
}
