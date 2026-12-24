#pragma once

#include <cstdint>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
// What the global topic events say and pay about quests, read from the loaded script's text (docs/QUEST_JOURNAL.md):
// the journal's Quests page shows a giver's own words and a hand-in's reward from it, so neither is written down twice.
class QuestScriptIndex
{
public:
    // A topic event that sets a quest's bit, with what is said on the way: a literal message, or a text's id.
    struct Giving
    {
        uint32_t eventId = 0;
        std::string speech;
        uint32_t speechTextId = 0;
    };

    // A topic event that clears a quest's bit, with what that way through it pays (its best way).
    struct Taking
    {
        uint32_t eventId = 0;
        uint32_t gold = 0;
        uint32_t experience = 0;
    };

    // Reads the events of a global script. A later registration of an event replaces the earlier one.
    void read(std::string_view lua);
    // An event known otherwise than by its script.
    void addGiving(uint32_t qbitId, Giving giving);
    void addTaking(uint32_t qbitId, const Taking &taking);

    const std::vector<Giving> &giving(uint32_t qbitId) const;
    const std::vector<Taking> &taking(uint32_t qbitId) const;

private:
    void readEvent(uint32_t eventId, const std::vector<std::string_view> &body);

    std::unordered_map<uint32_t, std::vector<Giving>> m_giving;
    std::unordered_map<uint32_t, std::vector<Taking>> m_taking;
};
}
