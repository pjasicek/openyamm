#pragma once

#include "game/party/CampaignState.h"

#include <cmath>

namespace OpenYAMM::Game
{
// Below house pins. The low 16 bits identify the map event, even when several doors share that event.
constexpr uint32_t TransitionJournalMapNoteIdBase = 0x20000000u;

inline bool isTransitionJournalMapNote(uint32_t id)
{
    return id >= TransitionJournalMapNoteIdBase && id < HouseJournalMapNoteIdBase;
}

inline void rememberMapTransition(CampaignState &campaign, const std::string &map, uint16_t eventId,
    int32_t x, int32_t y, const std::string &destination)
{
    if (map.empty() || destination.empty() || map == destination || eventId == 0)
    {
        return;
    }

    // Keep the first hit on a doorway. Separate distant uses of the same event, as in tools/map_entrances.py.
    for (uint32_t id = TransitionJournalMapNoteIdBase + eventId; id < HouseJournalMapNoteIdBase; id += 0x10000u)
    {
        const JournalMapNote *pNote = campaign.findJournalMapNote(map, id);
        if (!pNote)
        {
            campaign.setJournalMapNote({id, x, y, map, destination});
            return;
        }
        if (std::hypot(double(pNote->x) - x, double(pNote->y) - y) < 512.0)
        {
            if (pNote->text != destination)
            {
                campaign.setJournalMapNote({id, pNote->x, pNote->y, map, destination});
            }
            return;
        }
    }
}
}
