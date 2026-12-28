#pragma once

#include "game/party/SkillData.h"

#include <array>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class ClassSkillTable;
class GameDataRepository;
struct CharacterDollEntry;
struct MergedCharacterSelectionContinent;
struct MergedRaceSkillOverride;

// Rules behind the party creation sheet (approach C2 of level_generation/ui/party_creation_study_20261101): what the
// skill list, race card and party board show. No drawing here.

// A skill for one adventurer: a fixed starting skill, one of the two choices (chosen or not), one a teacher can teach
// later (now or after a promotion), or one the class line never learns.
enum class CreationSkillState
{
    Fixed,
    Chosen,
    Option,
    Later,
    Never,
};

struct CreationSkillGroup
{
    std::string title;
    std::vector<std::string> skills;
};

// The sheet's skill groups in display order: weapons, armour (with a ruleset's Cover, Retaliation and Mana Shield),
// magic, the racial abilities and the rest.
const std::vector<CreationSkillGroup> &creationSkillGroups();

// The mastery a skill reaches now and the best it reaches through the class line's promotions.
using CreationSkillReach = SkillMasteryReach;

CreationSkillReach creationSkillReach(
    const ClassSkillTable &table, const std::string &className, uint32_t raceId, const std::string &skill);

CreationSkillState creationSkillState(
    const std::vector<std::string> &fixedSkills,
    const std::vector<std::string> &optionalSkills,
    const std::vector<std::string> &chosenSkills,
    const CreationSkillReach &reach,
    const std::string &skill);

// Whether the race changes what the class line can reach in the skill (the skill's race tag).
bool creationRaceChangesSkill(
    const ClassSkillTable &table, const std::string &className, uint32_t raceId, const std::string &skill);

// The class line from a starting class: the class, then its first promotions, then the second ones (by class id).
std::vector<std::vector<std::string>> creationClassLine(const ClassSkillTable &table, const std::string &className);

// One line of the race card.
struct RaceCardLine
{
    enum class Kind
    {
        Even,
        Strong,
        Weak,
        Skill,
        Note,
    };

    Kind kind = Kind::Even;
    std::string text;
};

// A race's starting attributes: start value, maximum, the gain per bonus point and the bonus points per +1.
struct RaceStatLine
{
    int base = 11;
    int maximum = 25;
    int gainPerPoint = 1;
    int pointsPerGain = 1;
};

constexpr size_t CreationStatCount = 7;

// Might, Intellect, Personality, Endurance, Accuracy, Speed, Luck.
const std::array<const char *, CreationStatCount> &creationStatNames();

// Creation's attribute rules: an attribute starts at NeutralBaseStatValue; a race that starts one higher buys 2 with a
// bonus point up to BoostedMaximumStatValue, one that starts it lower pays 2 points a +1, and race_starting_stats may
// set its own steps and maximum.
constexpr int NeutralBaseStatValue = 11;
constexpr int MaximumStatValue = 25;
constexpr int BoostedMaximumStatValue = 34;

struct RaceStatRule
{
    int baseStep = 1;
    int droppedStep = 1;
    int maximumValue = MaximumStatValue;
};

RaceStatRule raceRuleForBaseStat(int baseStatValue);
// How far below the race's starting value an attribute can go.
inline constexpr int CreationMinimumStatOffset = 2;
std::array<RaceStatRule, CreationStatCount> raceRulesForData(
    const GameDataRepository *pGameData, const std::string &raceName, const std::array<int, CreationStatCount> &baseStats);
// A race as the sheet names it, in the interface language ("DarkElf" as "Dark Elf").
std::string raceDisplayName(const std::string &race);
// The race's starting attributes; NeutralBaseStatValue each for a race the table lacks.
std::array<int, CreationStatCount> raceStartingStats(const GameDataRepository *pGameData, const std::string &raceName);
// The race card's attribute lines for these starting attributes.
std::array<RaceStatLine, CreationStatCount> raceStatLines(
    const GameDataRepository *pGameData, const std::string &raceName, const std::array<int, CreationStatCount> &baseStats);

// The race card: attributes that differ from the even 1-for-1 rule (attributes alike share a line), the race's skill
// rules grouped by effect, then the ruleset's notes.
std::vector<RaceCardLine> raceCardLines(
    const std::array<RaceStatLine, CreationStatCount> &stats,
    const std::array<const char *, CreationStatCount> &statNames,
    const std::vector<MergedRaceSkillOverride> &raceSkillRules,
    uint32_t raceId,
    const ClassSkillTable &table,
    const std::vector<std::string> &notes);
// A character's race card as the class view shows it in game: the race's starting attributes, its skill rules and the
// ruleset's notes for the character; empty for a race the tables lack.
std::vector<RaceCardLine> characterRaceCardLines(
    const GameDataRepository &data, uint32_t raceId, const std::vector<std::string> &notes);

// The marker shown for an attribute on the sheet: +1 when a bonus point buys more than 1, -1 when +1 costs more than
// a point, 0 otherwise; and its explanation.
int raceStatTrend(const RaceStatLine &stat);
std::string raceStatTrendText(const RaceStatLine &stat);

// One adventurer as the party board sees it.
struct CreationPartyMember
{
    std::string className;
    uint32_t raceId = 0;
    std::vector<std::string> fixedSkills;
    std::vector<std::string> optionalSkills;
    std::vector<std::string> chosenSkills;
};

// "Party covers N of M reachable skills · K to Grandmaster": skills some member reaches, those a member starts with,
// and of those the ones a member starting with them takes to Grandmaster.
struct CreationPartyCoverage
{
    size_t reachable = 0;
    size_t covered = 0;
    size_t grandmaster = 0;
};

// What a member reaches in a skill, by the game's rules.
using CreationReach = std::function<CreationSkillReach(const CreationPartyMember &member, const std::string &skill)>;

CreationPartyCoverage creationPartyCoverage(const CreationReach &reachOf,
                                            const std::vector<CreationPartyMember> &members);

std::string portraitTextureNameForEntry(const CharacterDollEntry &entry);
// The class's menu icon; a class without an icon of its own shows the icon of the line it comes from.
std::string classIconTextureName(const std::string &className);
// The class with the continent's own caster class for another's: Jadame's Priest and Necromancer for Cleric and Sorcerer.
uint32_t startingCasterClassId(uint32_t classId, const MergedCharacterSelectionContinent &continent);
} // namespace OpenYAMM::Game
