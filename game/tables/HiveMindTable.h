#pragma once

#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The hive mind (devdocs/kreegan/HIVE_MIND.md): a layer's hive_mind.yml (engine/layers/<id>/hive_mind.yml). The
// minds who teach skills, ranks and spells, the Queen who trains levels up to a limit that rises with the cities
// purged, and the directives (quests) reported on the screen or handed in to the Secretary. Empty when no loaded
// layer has the file: then nothing of the hive mind is shown.
struct HiveMindMind
{
    std::string id;
    std::string name;
    // A short line under the name ("the pit champion").
    std::string title;
    // One line in its voice, at the top of the rail.
    std::string line;
    // The portrait texture (an NPC portrait, e.g. "npc6301"); the screen draws a dark disc while it is missing.
    std::string portrait;
    // Its place on the ring round the Queen, degrees: 0 at 3 o'clock, positive downward.
    float angle = 0;
    // The Queen: she trains levels and teaches nothing else.
    bool training = false;
    // Canonical skill names (Sword, Hellfire) the mind teaches: the skill and its ranks.
    std::vector<std::string> skills;
    // Spell ids the mind teaches.
    std::vector<uint32_t> spells;
};

enum class HiveMindDirectiveGroup : uint8_t
{
    Mandate,
    Queen,
    Requests,
};

enum class HiveMindHandIn : uint8_t
{
    // Closed on the hive mind's Directives page once its objectives are done.
    Report,
    // Closed by the Secretary's topic (evt.ReportDirective) for what the party carries.
    Secretary,
};

struct HiveMindObjective
{
    std::string text;
    // Done when at least `need` of these bits are set (all of them without `need`); shown as a counter with several.
    std::vector<uint32_t> qbits;
    uint32_t need = 0;
    // Done while the party carries `count` of the item; a Secretary directive takes it.
    uint32_t itemId = 0;
    uint32_t count = 1;
    // Done while this NPC follows the party; a Secretary directive takes them.
    uint32_t followerNpcId = 0;
    // Done once the party has this autonote (a fountain drunk from, a place seen).
    uint32_t autonote = 0;
};

struct HiveMindReward
{
    int gold = 0;
    // Each member's, as an event's experience (ExperienceRules::eventExperience).
    int experience = 0;
    // Items: into the party's hands at the Secretary; into the mailbox (Ashfall's script) after a Report.
    std::vector<uint32_t> items;
    // Set once Ashfall's mailbox has the items (the script's guard, never cleared).
    uint32_t mailQBit = 0;
};

struct HiveMindDirective
{
    std::string id;
    HiveMindDirectiveGroup group = HiveMindDirectiveGroup::Queen;
    // The mind that gave it (its portrait on the page); empty: the Queen.
    std::string giver;
    std::string title;
    // The giver's words.
    std::string text;
    // Given: set while it is open; its english/quests.txt row is the journal's quest. Cleared when it is done.
    uint32_t qbit = 0;
    // Done: set once, never cleared (a story bit for the Mandate's steps).
    uint32_t doneQBit = 0;
    HiveMindHandIn handIn = HiveMindHandIn::Report;
    std::vector<HiveMindObjective> objectives;
    HiveMindReward reward;
    // A Secretary directive that stays open: every hand-in pays the reward once per item objective's count.
    bool repeatable = false;
    // Given at a new game, on entering one of these maps, or once another directive is done.
    bool start = false;
    std::vector<std::string> maps;
    std::string after;
    // The Voice when it is given (status line).
    std::string givenLine;
    // The Queen's answer when it is done.
    std::string doneLine;
    // Every member of a class in `promoteFrom` becomes the class `promoteTo` when it is done.
    std::vector<std::string> promoteFrom;
    std::string promoteTo;
};

class HiveMindTable
{
public:
    static std::optional<HiveMindTable> parse(const std::string &yamlText, std::string &errorMessage);

    bool empty() const;
    const std::vector<HiveMindMind> &minds() const;
    const HiveMindMind *findMind(const std::string &id) const;
    const std::vector<HiveMindDirective> &directives() const;
    const HiveMindDirective *findDirective(const std::string &id) const;

    // The cities' purge bits: their count sets the training limit.
    const std::vector<uint32_t> &purgeQBits() const;
    // The Queen's limit for a ruleset and a number of purged cities: 0 for none. A ruleset without its own row uses
    // the first row (Standard's).
    uint32_t trainingLimit(const std::string &rulesetId, size_t purgedCities) const;
    float trainingPriceMultiplier() const;
    // A skill's price before the Merchant discount (MM6's guilds: 500 gold at multiplier 1).
    float skillPriceMultiplier() const;
    // A spell's price by its slot in the school (0-based): what its base spell's book costs.
    int spellPrice(uint32_t slot) const;
    // A script sets this bit to shut the hive mind (the last fight); 0: none.
    uint32_t silenceQBit() const;
    // Set at a new game once the start directives are given (evt.UpdateDirectives).
    uint32_t startedQBit() const;

private:
    struct TrainingRow
    {
        std::string rulesetId;
        std::vector<uint32_t> limits;
    };

    std::vector<HiveMindMind> m_minds;
    std::vector<HiveMindDirective> m_directives;
    std::vector<uint32_t> m_purgeQBits;
    std::vector<TrainingRow> m_trainingRows;
    float m_trainingPriceMultiplier = 1.0f;
    float m_skillPriceMultiplier = 1.0f;
    std::vector<int> m_spellPrices;
    uint32_t m_silenceQBit = 0;
    uint32_t m_startedQBit = 0;
};
}
