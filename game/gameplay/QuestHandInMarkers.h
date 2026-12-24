#pragma once

#include "game/events/ScriptedEventProgram.h"
#include "game/gameplay/HouseDoors.h"
#include "game/mm9/Mm9QuestMarkers.h"

#include <cstdint>
#include <memory>
#include <optional>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
class EventRuntime;
class HouseTable;
class ISceneEventContext;
class JournalQuestTable;
class NpcDialogTable;
class Party;
struct EventRuntimeState;

// Quest markers where NPC topics are global events (MM6, MM7, MM8; docs/QUEST_MARKERS.md): a grey ? where an
// active journal quest is handed in, a gold ? where the party can hand it in now. A topic event hands in the journal
// quests it clears (ScriptedEventProgram::QuestHandIn, which the Lua exporter writes from the legacy event's steps).
// The marker goes over an NPC placed on the map who shows that topic now, and over the door of the house such an NPC
// lives in. MM9 has its own (Mm9QuestMarkers.h); both share the marker states and their look (QuestMarkerGeometry.h).

// What the markers read; all of it must be set.
struct QuestHandInMarkerSources
{
    const Party *pParty = nullptr;
    const JournalQuestTable *pJournalQuestTable = nullptr;
    const NpcDialogTable *pNpcDialogTable = nullptr;
    const HouseTable *pHouseTable = nullptr;
    const EventRuntimeState *pEventRuntimeState = nullptr;
    const std::optional<ScriptedEventProgram> *pGlobalProgram = nullptr;
    const ISceneEventContext *pSceneEventContext = nullptr;
};

// One journal quest an NPC hands in now, and whether the party can hand it in (Ready) or not yet (InProgress).
struct QuestMarkerHandIn
{
    uint32_t npcId = 0;
    uint32_t qbitId = 0;
    Mm9QuestMarkerState state = Mm9QuestMarkerState::None;
};

// Whether the party meets a hand-in's checks now; an unknown hand-in never does. Items count anywhere in the party.
bool questHandInChecksHold(const ScriptedEventProgram::QuestHandIn &handIn, const Party &party);

// The marker of an NPC from the topics it shows now: Ready when one hands in an active journal quest whose checks the
// party meets, InProgress when one hands in an active quest, else None. The items the checks of the active hand-ins
// ask for are added to watchedItems, and each active quest the NPC hands in to pHandIns (once, at its best state).
// eventRuntime answers the topics' canShowTopic and keeps its Lua session.
Mm9QuestMarkerState questHandInMarkerForNpc(uint32_t npcId, const QuestHandInMarkerSources &sources,
    const EventRuntime &eventRuntime, std::vector<uint32_t> &watchedItems,
    std::vector<QuestMarkerHandIn> *pHandIns = nullptr);

// A placed NPC of the loaded map: an actor with an npc.txt id that the party can talk to.
struct QuestMarkerNpcActor
{
    uint32_t actorIndex = 0;
    uint32_t npcId = 0;
};

struct QuestMarkerDoor
{
    GameplayHouseDoor door;
    Mm9QuestMarkerState state = Mm9QuestMarkerState::None;
    // The quests handed in behind the door, by its residents in order (the journal map's hover lists them).
    std::vector<QuestMarkerHandIn> handIns;
};

// The loaded map's markers. The session updates it each frame; it rebuilds only when the stamp (the party's dialogue
// revision, the map, its NPC actors) or the presence of an item some active hand-in asks for changed.
class QuestHandInMarkerCache
{
public:
    QuestHandInMarkerCache();
    ~QuestHandInMarkerCache();

    void update(uint64_t stamp, const std::vector<GameplayHouseDoor> &doors,
        const std::vector<QuestMarkerNpcActor> &actors, const QuestHandInMarkerSources &sources);
    void clear();

    bool active() const;
    Mm9QuestMarkerState markerForActor(uint32_t actorIndex) const;
    // The doors with a marker.
    const std::vector<QuestMarkerDoor> &doorMarkers() const;
    uint64_t rebuildCount() const;
    // Whether the NPC, on whatever map, takes the active journal quest from the party now (the journal's Quests page).
    bool takesNow(uint32_t npcId, uint32_t qbitId, const QuestHandInMarkerSources &sources);

private:
    uint64_t itemSignature(const Party &party) const;

    bool m_active = false;
    uint64_t m_stamp = 0;
    uint64_t m_itemSignature = 0;
    std::vector<uint32_t> m_watchedItems;
    std::vector<QuestMarkerDoor> m_doorMarkers;
    std::unordered_map<uint32_t, Mm9QuestMarkerState> m_actorMarkers;
    // Kept between rebuilds: its Lua session holds the global script the topics' canShowTopic runs in.
    std::unique_ptr<EventRuntime> m_pEventRuntime;
    uint64_t m_rebuildCount = 0;
};
}
