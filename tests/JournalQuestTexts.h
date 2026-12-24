#pragma once

#include "engine/Localization.h"
#include "game/party/Party.h"
#include "game/tables/JournalQuestTable.h"

#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
// The texts of the quests the party has now, of one owner or of all: what the tests check quest bits by.
inline std::vector<std::string> buildCurrentQuestTexts(const JournalQuestTable &questTable, const Party &party,
    std::string_view owner = {})
{
    std::vector<std::string> questTexts;

    for (const JournalQuestEntry &entry : questTable.entries())
    {
        if ((owner.empty() || entry.owner == owner || (owner == "Shared" && entry.owner.empty()))
            && questTable.isVisible(entry, party))
        {
            questTexts.push_back(Engine::localizeRecord(entry.text, "qbit", entry.qbitId, "text"));
        }
    }

    return questTexts;
}
}
