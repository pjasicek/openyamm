#pragma once

#include "game/party/SkillData.h"
#include "game/tables/HiveMindTable.h"

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class ClassSkillTable;
class IGameplayWorldRuntime;
class NpcDialogTable;
class Party;
struct Character;

// What the hive mind does (devdocs/kreegan/HIVE_MIND.md), apart from drawing it: the offers of a mind to a member,
// learning and training through the code the guilds, teachers and halls use, the Queen's limit by purged cities,
// paying from the purse then the Hoard (the party's bank), and the directives' states and rewards. The screen
// (game/ui/GameplayHiveMind) and the scripts (evt.ReportDirective) call it.
namespace HiveMindServices
{
// The gold the screen shows: the purse and the Hoard (the bank) together.
struct Gold
{
    int purse = 0;
    int hoard = 0;

    int total() const
    {
        return purse + hoard;
    }
};

Gold partyGold(const Party &party);
// Moves from the Hoard into the purse what the purse lacks of the price, before paying; returns how much moved.
int drawFromHoard(Party &party, int price);
// Puts back what drawFromHoard moved when the payment did not happen.
void returnToHoard(Party &party, int amount);

size_t purgedCities(const Party &party, const HiveMindTable &table);
// The level the Queen trains up to now (0: no limit): the table's row for the party's ruleset.
uint32_t trainingLimit(const Party &party, const HiveMindTable &table);
// Whether a script has shut the hive mind (the table's silence bit).
bool silenced(const Party &party, const HiveMindTable &table);

enum class OfferKind : uint8_t
{
    // Learn a skill at Normal, level 1.
    Skill,
    // Raise a known skill to the next rank.
    Rank,
    Spell,
};

enum class OfferState : uint8_t
{
    // Allowed and affordable.
    Available,
    // Allowed, the gold is short.
    Short,
    // Not yet: a skill level, a rank or the promotion first.
    Later,
    // Already learned.
    Known,
    // Never, for this class.
    Never,
};

struct Offer
{
    OfferKind kind = OfferKind::Skill;
    std::string skill;
    SkillMastery mastery = SkillMastery::Normal;
    uint32_t spellId = 0;
    int price = 0;
    OfferState state = OfferState::Never;
    // Why it cannot be learned now ("Needs Hellfire 7", "Not for a Brute", "Short 1,200 gold").
    std::string reason;
};

std::vector<Offer> mindOffers(const Party &party, size_t memberIndex, const HiveMindMind &mind,
    const HiveMindTable &table, const ClassSkillTable &classSkillTable, const NpcDialogTable &npcDialogTable);

enum class MindGlow : uint8_t
{
    // Nothing for this class.
    Dark,
    // Something later (a level, gold or the promotion).
    Quiet,
    // Something to learn now.
    Glowing,
};

struct MindSummary
{
    MindGlow glow = MindGlow::Dark;
    // How many offers can be learned now.
    size_t available = 0;
    // What the member learned there: one strand per skill rank or spell, and the best rank learned.
    size_t strands = 0;
    SkillMastery bestRank = SkillMastery::None;
};

MindSummary summarizeMind(const Party &party, size_t memberIndex, const HiveMindMind &mind,
    const std::vector<Offer> &offers);

// Learns the offer for the member and pays for it from the purse, then the Hoard. False with the reason when refused.
bool learnOffer(Party &party, size_t memberIndex, const Offer &offer, const HiveMindTable &table,
    const ClassSkillTable &classSkillTable, const NpcDialogTable &npcDialogTable, std::string &message);

struct TrainingQuote
{
    uint32_t level = 0;
    uint32_t limit = 0;
    int price = 0;
    // Experience beyond the next level (negative: still needed).
    int64_t experienceToSpare = 0;
    bool allowed = false;
    std::string reason;
};

TrainingQuote trainingQuote(const Party &party, size_t memberIndex, const HiveMindTable &table);
// Trains the active member one level as a training hall does: the Queen's limit, the price from the purse then the
// Hoard, the hall's time and rest (none while other players share the world).
bool trainActiveMember(Party &party, const HiveMindTable &table, IGameplayWorldRuntime *pWorldRuntime,
    std::string &message);

enum class DirectiveState : uint8_t
{
    // Not given yet.
    Hidden,
    Open,
    // Objectives done: Report, or bring it to the Secretary.
    Ready,
    Done,
};

bool objectiveDone(const Party &party, const HiveMindObjective &objective);
// A counter's bits set (or the items carried) against what it needs.
uint32_t objectiveProgress(const Party &party, const HiveMindObjective &objective);
DirectiveState directiveState(const Party &party, const HiveMindDirective &directive);
// Directives that can be reported on the hive mind now (the stud's brood-light).
bool anyDirectiveToReport(const Party &party, const HiveMindTable &table);

struct DirectiveResult
{
    bool succeeded = false;
    std::string message;
    // NPC followers the hand-in takes (the scripts' follower state removes them).
    std::vector<uint32_t> followersTaken;
};

// Closes a ready directive: takes its items (a Secretary directive), pays gold and each member's experience (as an
// event's: ExperienceRules::eventExperience on `continentId`), gives a Secretary directive's items into the party's
// hands (a report's go to the mailbox: deliverMail), promotes its class line, clears its bit and sets its done bit.
// A repeatable directive pays once per item count handed in and stays open.
DirectiveResult reportDirective(Party &party, const HiveMindTable &table, const HiveMindDirective &directive,
    uint32_t continentId);

// Gives the directives due now: the start ones at a new game, those of the map entered, those after a done one.
// Returns the Voice's lines of the newly given ones.
std::vector<std::string> updateDirectives(Party &party, const HiveMindTable &table, const std::string &mapFileName);

// The mailbox's items now due (a reported directive's items not yet mailed), and marks them mailed.
std::vector<uint32_t> takeDueMail(Party &party, const HiveMindTable &table);

// evt.ReplaceItem: the first carried or worn `fromItemId` becomes `toItemId`, keeping its enchantment, charges,
// identification and every other property. False when the party has none.
bool replaceItem(Party &party, uint32_t fromItemId, uint32_t toItemId);

// "4,380".
std::string formatGold(int64_t value);
}
}
