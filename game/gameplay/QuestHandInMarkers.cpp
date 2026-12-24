#include "game/gameplay/QuestHandInMarkers.h"

#include "game/events/EventDialogContent.h"
#include "game/events/EventRuntime.h"
#include "game/party/Party.h"
#include "game/tables/HouseTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <algorithm>
#include <array>

namespace OpenYAMM::Game
{
namespace
{
// The higher of two states in the markers' priority (the enum's order).
Mm9QuestMarkerState higherMarker(Mm9QuestMarkerState left, Mm9QuestMarkerState right)
{
    return static_cast<uint8_t>(left) >= static_cast<uint8_t>(right) ? left : right;
}

// Whether the quest is in the party's journal now.
bool questActive(uint32_t qbit, const QuestHandInMarkerSources &sources)
{
    const JournalQuestEntry *pEntry = sources.pJournalQuestTable->find(qbit);
    return pEntry != nullptr && !pEntry->text.empty()
        && sources.pJournalQuestTable->isVisible(*pEntry, *sources.pParty);
}

// Adds the quest at state, or raises the state it is listed at.
void addHandIn(std::vector<QuestMarkerHandIn> &handIns, const QuestMarkerHandIn &handIn)
{
    const auto listed = std::find_if(handIns.begin(), handIns.end(),
        [&handIn](const QuestMarkerHandIn &other)
        {
            return other.npcId == handIn.npcId && other.qbitId == handIn.qbitId;
        });

    if (listed == handIns.end())
    {
        handIns.push_back(handIn);
    }
    else
    {
        listed->state = higherMarker(listed->state, handIn.state);
    }
}

void watchItem(uint32_t item, std::vector<uint32_t> &watchedItems)
{
    if (std::find(watchedItems.begin(), watchedItems.end(), item) == watchedItems.end())
    {
        watchedItems.push_back(item);
    }
}

void watchItems(const ScriptedEventProgram::QuestHandIn &handIn, std::vector<uint32_t> &watchedItems)
{
    for (const std::vector<uint32_t> *pItems : {&handIn.heldItems, &handIn.missingItems})
    {
        for (const uint32_t item : *pItems)
        {
            watchItem(item, watchedItems);
        }
    }

    for (const std::vector<std::array<uint32_t, 3>> *pCounts : {&handIn.itemCounts, &handIn.missingItemCounts})
    {
        for (const std::array<uint32_t, 3> &count : *pCounts)
        {
            for (uint32_t item = count[0]; item <= count[1]; ++item)
            {
                watchItem(item, watchedItems);
            }
        }
    }
}

// Whether the party carries at least count[2] items of the range count[0]..count[1], the one on the cursor included
// (as evt.CheckItemsCount and a content mod's hand-in count it).
bool carriesItemCount(const Party &party, const std::array<uint32_t, 3> &count)
{
    int carried = 0;

    for (uint32_t item = count[0]; item <= count[1]; ++item)
    {
        carried += party.inventoryItemCount(item) + (party.heldItemIdForQueries() == item ? 1 : 0);
    }

    return carried >= int(count[2]);
}
}

bool questHandInChecksHold(const ScriptedEventProgram::QuestHandIn &handIn, const Party &party)
{
    if (handIn.unknown)
    {
        return false;
    }

    const CampaignState &campaign = party.campaign();
    return std::all_of(handIn.setQBits.begin(), handIn.setQBits.end(),
               [&campaign](uint32_t qbit) { return campaign.hasQuestBit(qbit); })
        && std::none_of(handIn.unsetQBits.begin(), handIn.unsetQBits.end(),
            [&campaign](uint32_t qbit) { return campaign.hasQuestBit(qbit); })
        && std::all_of(handIn.heldItems.begin(), handIn.heldItems.end(),
            [&party](uint32_t item) { return party.hasItemAnywhere(item); })
        && std::none_of(handIn.missingItems.begin(), handIn.missingItems.end(),
            [&party](uint32_t item) { return party.hasItemAnywhere(item); })
        && std::all_of(handIn.itemCounts.begin(), handIn.itemCounts.end(),
            [&party](const std::array<uint32_t, 3> &count) { return carriesItemCount(party, count); })
        && std::none_of(handIn.missingItemCounts.begin(), handIn.missingItemCounts.end(),
            [&party](const std::array<uint32_t, 3> &count) { return carriesItemCount(party, count); });
}

Mm9QuestMarkerState questHandInMarkerForNpc(uint32_t npcId, const QuestHandInMarkerSources &sources,
    const EventRuntime &eventRuntime, std::vector<uint32_t> &watchedItems, std::vector<QuestMarkerHandIn> *pHandIns)
{
    const ScriptedEventProgram *pGlobalProgram = *sources.pGlobalProgram ? &**sources.pGlobalProgram : nullptr;
    const EventRuntimeState &runtimeState = *sources.pEventRuntimeState;

    if (pGlobalProgram == nullptr || npcId == 0 || runtimeState.unavailableNpcIds.contains(npcId))
    {
        return Mm9QuestMarkerState::None;
    }

    const auto overrides = runtimeState.npcTopicOverrides.find(npcId);
    const std::vector<NpcDialogTable::ResolvedTopic> topics = sources.pNpcDialogTable->getTopicsForNpc(
        npcId, overrides != runtimeState.npcTopicOverrides.end() ? &overrides->second : nullptr);
    Mm9QuestMarkerState marker = Mm9QuestMarkerState::None;

    for (const NpcDialogTable::ResolvedTopic &topic : topics)
    {
        const std::vector<ScriptedEventProgram::QuestHandIn> *pTopicHandIns =
            topic.topic.empty() ? nullptr : pGlobalProgram->questHandIns(static_cast<uint16_t>(topic.id));

        if (pTopicHandIns == nullptr)
        {
            continue;
        }

        Mm9QuestMarkerState topicMarker = Mm9QuestMarkerState::None;
        std::vector<QuestMarkerHandIn> topicHandIns;

        for (const ScriptedEventProgram::QuestHandIn &handIn : *pTopicHandIns)
        {
            const Mm9QuestMarkerState handInMarker = questHandInChecksHold(handIn, *sources.pParty)
                ? Mm9QuestMarkerState::Ready
                : Mm9QuestMarkerState::InProgress;
            bool active = false;

            for (const uint32_t qbit : handIn.clearedQBits)
            {
                if (questActive(qbit, sources))
                {
                    active = true;
                    addHandIn(topicHandIns, {npcId, qbit, handInMarker});
                }
            }

            if (!active)
            {
                continue;
            }

            if (!handIn.unknown)
            {
                watchItems(handIn, watchedItems);
            }

            topicMarker = higherMarker(topicMarker, handInMarker);
        }

        // The topic's own condition last: it runs the global script.
        if (topicMarker != Mm9QuestMarkerState::None
            && eventRuntime.canShowTopic(*sources.pGlobalProgram, static_cast<uint16_t>(topic.id), runtimeState,
                sources.pParty, sources.pSceneEventContext))
        {
            marker = higherMarker(marker, topicMarker);

            for (size_t index = 0; pHandIns != nullptr && index < topicHandIns.size(); ++index)
            {
                addHandIn(*pHandIns, topicHandIns[index]);
            }
        }
    }

    return marker;
}

QuestHandInMarkerCache::QuestHandInMarkerCache() = default;

QuestHandInMarkerCache::~QuestHandInMarkerCache() = default;

uint64_t QuestHandInMarkerCache::itemSignature(const Party &party) const
{
    uint64_t signature = 1469598103934665603ULL;

    for (const uint32_t item : m_watchedItems)
    {
        // The cursor's item apart: it counts beside the packs' (hasItemAnywhere, carriesItemCount).
        signature ^= uint64_t(party.inventoryItemCount(item)) * 2 + (party.heldItemIdForQueries() == item ? 1 : 0);
        signature *= 1099511628211ULL;
    }

    return signature;
}

void QuestHandInMarkerCache::update(uint64_t stamp, const std::vector<GameplayHouseDoor> &doors,
    const std::vector<QuestMarkerNpcActor> &actors, const QuestHandInMarkerSources &sources)
{
    if (m_active && stamp == m_stamp && itemSignature(*sources.pParty) == m_itemSignature)
    {
        return;
    }

    if (m_pEventRuntime == nullptr)
    {
        m_pEventRuntime = std::make_unique<EventRuntime>();
    }

    m_active = true;
    m_stamp = stamp;
    m_watchedItems.clear();
    m_doorMarkers.clear();
    m_actorMarkers.clear();
    ++m_rebuildCount;
    struct NpcMarker
    {
        Mm9QuestMarkerState state = Mm9QuestMarkerState::None;
        std::vector<QuestMarkerHandIn> handIns;
    };

    std::unordered_map<uint32_t, NpcMarker> npcMarkers;
    const auto markerForNpc = [&](uint32_t npcId) -> const NpcMarker &
    {
        const auto known = npcMarkers.find(npcId);

        if (known != npcMarkers.end())
        {
            return known->second;
        }

        NpcMarker marker;
        marker.state = questHandInMarkerForNpc(npcId, sources, *m_pEventRuntime, m_watchedItems, &marker.handIns);
        return npcMarkers.emplace(npcId, std::move(marker)).first->second;
    };

    for (const GameplayHouseDoor &door : doors)
    {
        const HouseEntry *pHouse = sources.pHouseTable->get(door.houseId);

        if (pHouse == nullptr)
        {
            continue;
        }

        QuestMarkerDoor marker = {door};

        for (const uint32_t npcId :
            collectSelectableResidentNpcIds(*pHouse, *sources.pNpcDialogTable, *sources.pEventRuntimeState))
        {
            const NpcMarker &npcMarker = markerForNpc(npcId);
            marker.state = higherMarker(marker.state, npcMarker.state);
            marker.handIns.insert(marker.handIns.end(), npcMarker.handIns.begin(), npcMarker.handIns.end());
        }

        if (marker.state != Mm9QuestMarkerState::None)
        {
            m_doorMarkers.push_back(std::move(marker));
        }
    }

    for (const QuestMarkerNpcActor &actor : actors)
    {
        const Mm9QuestMarkerState marker = markerForNpc(actor.npcId).state;

        if (marker != Mm9QuestMarkerState::None)
        {
            m_actorMarkers[actor.actorIndex] = marker;
        }
    }

    m_itemSignature = itemSignature(*sources.pParty);
}

void QuestHandInMarkerCache::clear()
{
    m_active = false;
    m_watchedItems.clear();
    m_doorMarkers.clear();
    m_actorMarkers.clear();
    m_pEventRuntime.reset();
}

bool QuestHandInMarkerCache::takesNow(uint32_t npcId, uint32_t qbitId, const QuestHandInMarkerSources &sources)
{
    if (m_pEventRuntime == nullptr)
    {
        m_pEventRuntime = std::make_unique<EventRuntime>();
    }

    std::vector<uint32_t> watchedItems;
    std::vector<QuestMarkerHandIn> handIns;
    questHandInMarkerForNpc(npcId, sources, *m_pEventRuntime, watchedItems, &handIns);
    return std::any_of(handIns.begin(), handIns.end(), [qbitId](const QuestMarkerHandIn &handIn)
        { return handIn.qbitId == qbitId && handIn.state == Mm9QuestMarkerState::Ready; });
}

bool QuestHandInMarkerCache::active() const
{
    return m_active;
}

Mm9QuestMarkerState QuestHandInMarkerCache::markerForActor(uint32_t actorIndex) const
{
    const auto marker = m_actorMarkers.find(actorIndex);
    return marker != m_actorMarkers.end() ? marker->second : Mm9QuestMarkerState::None;
}

const std::vector<QuestMarkerDoor> &QuestHandInMarkerCache::doorMarkers() const
{
    return m_doorMarkers;
}

uint64_t QuestHandInMarkerCache::rebuildCount() const
{
    return m_rebuildCount;
}
}
