#pragma once

#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
enum class SkillMastery
{
    None = 0,
    Normal = 1,
    Expert = 2,
    Master = 3,
    Grandmaster = 4,
};

// The mastery a skill reaches now and the best it reaches through the class's promotions.
struct SkillMasteryReach
{
    SkillMastery now = SkillMastery::None;
    SkillMastery best = SkillMastery::None;
};

// 0: the mastery is reachable now, 1: after a promotion, 2: never.
constexpr int masteryAvailability(const SkillMasteryReach &reach, SkillMastery mastery)
{
    return reach.now >= mastery ? 0 : reach.best >= mastery ? 1 : 2;
}

enum class StartingSkillAvailability
{
    None,
    CanLearn,
    HasByDefault,
};

// The skill sheet's groups. Skills outside the listed groups are shown under Misc.
enum class SkillSheetGroup
{
    Weapons,
    Magic,
    Armor,
    Misc,
    Technology,
};

// Skill ids: the 40 classic MM skills keep their MMerge ids 0-39; the technology skills (Energy Guns, Energy
// Blades, Shield Tech, Hacking) follow from this id. Technology skills have no class caps and are raised with tech
// points instead of skill points.
constexpr uint32_t FirstTechnologySkillId = 40;
// MAW's skills (Cover, Mana Shield, Enlightenment, Retaliation) follow the technology skills. Only a ruleset's class
// table gives them caps, so Standard characters never learn them.
constexpr uint32_t FirstRulesetSkillId = 44;
// Implants (Hesper's implant sockets; once the technology skill Cybernetics, `cybernetics` is its alias) came after
// MAW's skills had their ids. An ordinary skill raised with skill points; every class can reach Grandmaster, but only a
// script teaches it (the Archive of the Eaten), so no class card or mercenary lists it (isTaughtOnlySkill).
constexpr uint32_t ImplantsSkillId = 48;
// Arcane Magic, the tenth magic school (spells 133-143), came after Implants. An ordinary class skill.
constexpr uint32_t ArcaneMagicSkillId = 49;
// Summoning, the Summoner's school (spells 144-154), came after Arcane Magic. Only the Summoner layer's class tables
// give it a cap, so no other class is offered it.
constexpr uint32_t SummoningSkillId = 50;
// Fury (the Barbarian's) and Runes (the Jarl's), the class ability pages of the advanced_classes layer
// (docs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md). Only that layer's class tables give them a cap.
constexpr uint32_t FurySkillId = 51;
constexpr uint32_t RunesSkillId = 52;
// The four Kreegan schools of the Mandate of the Hive scenario (docs/kreegan/CLASSES_AND_MAGIC.md; spells
// 171-214). Only the scenario layer's class tables give them a cap, so no other class is offered them.
constexpr uint32_t HellfireSkillId = 53;
constexpr uint32_t VoidSkillId = 54;
constexpr uint32_t BroodSkillId = 55;
constexpr uint32_t DominionSkillId = 56;

struct CharacterSkill
{
    std::string name;
    uint32_t level = 0;
    SkillMastery mastery = SkillMastery::None;
};

// A class of class_extra.txt (the base rows, then the active ruleset's and the layers' appended rows).
struct ClassRecord
{
    uint32_t id = 0;
    uint32_t kind = 0;
    uint32_t promotionStep = 0;
    // The name saves, scripts and the other class tables use ("WarriorMage"): classNameFromClassExtraName of the
    // English name.
    std::string name;
    // class_extra's English name, shown to the player ("Warrior Mage").
    std::string displayName;
};

// The class registry: canonicalClassName, displayClassName, promotionClassNames and classTrainingTier read it. Each
// data load registers class_extra.txt's rows (with its ruleset's and the layers' patches) before any other class
// table; rows replace the registered row of the same id, others stay, so a class once loaded keeps its name as the
// fixed list of names did before the registry (MAW's names after a Standard load).
void registerClasses(const std::vector<ClassRecord> &classes);
// The registered class of a name (any spelling canonicalClassName accepts); null for an unknown class.
const ClassRecord *registeredClass(const std::string &className);
// The layer lines that follow another kind's promotion quests (ClassSkillTable::setPromotionLines' map: 22 -> 6, the
// Barbarian's line follows the Knight's), registered with it by each data load.
void registerClassPromotionLines(const std::map<uint32_t, uint32_t> &lines);
const std::map<uint32_t, uint32_t> &registeredClassPromotionLines();
// Whether className's line follows requiredClassName's line and requiredClassName is the first class of its line: a
// restriction to a whole line ("Knights only") admits the layer lines that follow it, at every step (user,
// 2026-12-11: Knight-only items accept the Barbarian and the Jarl). A restriction to a promoted class (a Necromancer,
// a Lich) admits none.
bool classFollowsLineOf(const std::string &className, const std::string &requiredClassName);
// The first classes of the lines classFollowsLineOf admits to requiredClassName's (Knight: Barbarian, Jarl), by class
// id; none when it is not its line's first class.
std::vector<std::string> classLinesFollowing(const std::string &requiredClassName);
// The canonical name of a class_extra English name: each word capitalised and joined ("Master of Elements" ->
// "MasterOfElements"), or the legacy alias of its MMerge name ("Priest of the Light" -> "PriestLight").
std::string classNameFromClassExtraName(const std::string &englishName);
std::string canonicalClassName(const std::string &name);
std::string canonicalSkillName(const std::string &name);
// The English name class_extra.txt gives the class; the canonical name for a class it does not know.
std::string displayClassName(const std::string &className);
std::string displaySkillName(const std::string &skillName);
// The active ruleset's names for skills it shows differently (MAW: Learning is Ascension); empty for Standard.
void setSkillDisplayNameOverrides(const std::map<std::string, std::string> &displayNames);
std::string masteryDisplayName(SkillMastery mastery);
// Every skill in id order, the technology skills last.
std::vector<std::string> allCanonicalSkillNames();
std::optional<std::string> skillNameForSkillId(uint32_t skillId);
std::optional<uint32_t> skillIdForSkillName(const std::string &skillName);
bool isTechnologySkill(const std::string &skillName);
bool isRulesetSkill(const std::string &skillName);
// Skills no class lists among the skills it can learn (class cards, mercenaries, debug grants): the technology skills
// and Implants. A character who has one still shows it on the skill sheet.
bool isTaughtOnlySkill(const std::string &skillName);
// Hesper's Implants exist in the game only while a mounted world provides the `implants` table (ItemTable): the data
// load sets it once. Without it nothing shows, teaches or lists the skill, the sockets or the overlay (a save's sockets
// and skill are kept, unseen).
void setImplantsAvailable(bool available);
bool implantsAvailable();
// Every skill but Implants while implants are not available.
bool skillAvailable(const std::string &skillName);
const std::vector<std::string> &skillSheetGroupSkillNames(SkillSheetGroup group);
// The registered classes of the same kind one promotion step up, by class id (Priest: the Priests of the Light and
// the Dark and the High Priest); none for kind 0 or an unknown class.
std::vector<std::string> promotionClassNames(const std::string &className);
// The training price's class tier: 1 for a line's first class, 2 for its first promotion, 3 for the second. A line
// that starts promoted (Dark Elf, Dragon, Minotaur, Troll, Vampire, Necromancer at step 1) starts at tier 1; an unknown
// class or kind 0 is tier 1.
int classTrainingTier(const std::string &className);
std::optional<uint32_t> mm8ClassIdForClassName(const std::string &className);
std::optional<std::string> classNameForMm8ClassId(uint32_t classId);
SkillMastery parseSkillMasteryToken(const std::string &token);
StartingSkillAvailability parseStartingSkillAvailabilityToken(const std::string &token);
}
