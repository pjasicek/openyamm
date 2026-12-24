#pragma once

#include "game/tables/JournalQuestEntry.h"

#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class Party;

class JournalQuestTable
{
public:
    bool loadFromRows(const std::vector<std::vector<std::string>> &rows);
    void setMod(uint32_t qbitId, const std::string &mod);
    const std::vector<JournalQuestEntry> &entries() const;
    // The entry of this QBit; null when quests.txt has none.
    const JournalQuestEntry *find(uint32_t qbitId) const;
    bool hasQuestText(uint32_t qbitId) const;
    bool isVisible(const JournalQuestEntry &entry, const Party &party) const;
    bool qbitChangeRevealsQuest(uint32_t qbitId, bool wasSet, bool isSet, const Party &party) const;

private:
    std::vector<JournalQuestEntry> m_entries;
};
}
