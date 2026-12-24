#include "game/gameplay/QuestJournal.h"

#include "game/content/ContentModHandIns.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/mm9/Mm9QuestMarkers.h"
#include "game/mm9/Mm9RudeDialogue.h"
#include "game/tables/JournalQuestTable.h"
#include "game/tables/NpcDialogTable.h"

#include <algorithm>
#include <array>
#include <charconv>
#include <cstdio>
#include <filesystem>

namespace OpenYAMM::Game
{
namespace
{
// A row's title that says it is no quest (MM7's "Congratulations").
constexpr const char *NoQuestTitle = "-";

template <typename T>
bool parseNumber(const std::string &text, T &value)
{
    const std::from_chars_result result = std::from_chars(text.data(), text.data() + text.size(), value);
    return result.ec == std::errc() && result.ptr == text.data() + text.size();
}

bool contains(const std::vector<uint32_t> &values, uint32_t value)
{
    return std::find(values.begin(), values.end(), value) != values.end();
}

// The quest bits whose being set puts the entry in the journal; none for one that stands from the start.
std::vector<uint32_t> standingBits(const JournalQuestEntry &entry)
{
    return entry.usesExplicitConditions ? entry.requiredQBitIds : std::vector<uint32_t>{entry.qbitId};
}

bool stoodOnce(const JournalQuestEntry &entry, const CampaignState &campaign)
{
    const std::vector<uint32_t> bits = standingBits(entry);
    return std::all_of(bits.begin(), bits.end(), [&campaign](uint32_t bit) { return campaign.everHadQuestBit(bit); });
}

// The entry stood once and was dropped without being completed. Where the hand-in leaves quest bits of its own they
// decide, as one event may complete a quest or drop it; else the event that cleared it does (0: a map's script).
bool droppedByEvent(const JournalQuestEntry &entry, const CampaignState &campaign)
{
    const JournalQuestLinks &links = entry.links;

    if (links.closedBy.empty())
    {
        return false;
    }

    if (!links.doneQBits.empty())
    {
        return std::none_of(links.doneQBits.begin(), links.doneQBits.end(),
            [&campaign](uint32_t bit) { return campaign.everHadQuestBit(bit); });
    }

    for (const uint32_t bit : standingBits(entry))
    {
        const auto cleared = campaign.clearedQuestBits().find(bit);

        if (cleared != campaign.clearedQuestBits().end() && contains(links.closedBy, cleared->second))
        {
            return true;
        }
    }

    return false;
}

// The entry's end is only a wait for the quest's next step, and nothing says yet that the quest is over.
bool waitsOn(const JournalQuestEntry &entry, const Party &party)
{
    const JournalQuestLinks &links = entry.links;
    return links.waits
        && std::none_of(links.doneAwards.begin(), links.doneAwards.end(),
            [&party](uint32_t award) { return party.hasAward(award); })
        && std::none_of(links.doneQBits.begin(), links.doneQBits.end(),
            [&party](uint32_t bit) { return party.campaign().everHadQuestBit(bit); });
}

const JournalQuestPlace *placeOf(const JournalQuestEntry &entry, size_t person)
{
    return person < entry.turnInPlaces.size() ? &entry.turnInPlaces[person] : nullptr;
}

bool samePay(const QuestPerson &left, const QuestPerson &right)
{
    return left.gold == right.gold && left.experience == right.experience;
}

// The rows that make one quest: those of an owner, and of a mod, with one title. A row that shows until its own bit is
// set only
// reports progress of the quest whose title it has.
class QuestGroups
{
public:
    explicit QuestGroups(const JournalQuestTable &quests)
    {
        std::unordered_map<std::string, uint32_t> firstByTitle;

        for (const JournalQuestEntry &entry : quests.entries())
        {
            const std::string title = entry.questTitle();
            uint32_t group = entry.qbitId;

            if (title == NoQuestTitle)
            {
                group = 0;
            }
            else if (!title.empty())
            {
                group = firstByTitle.emplace(entry.owner + '\n' + entry.mod + '\n' + title, entry.qbitId).first->second;
            }

            m_groups[entry.qbitId] = group;
        }
    }

    // 0 for a row that is no quest.
    uint32_t of(uint32_t qbitId) const
    {
        const auto group = m_groups.find(qbitId);
        return group != m_groups.end() ? group->second : qbitId;
    }

    std::vector<uint32_t> of(const std::vector<uint32_t> &qbitIds) const
    {
        std::vector<uint32_t> groups;

        for (const uint32_t qbitId : qbitIds)
        {
            groups.push_back(of(qbitId));
        }

        return groups;
    }

    bool onlyProgress(const JournalQuestEntry &entry) const
    {
        return of(entry.qbitId) != entry.qbitId && contains(entry.forbiddenQBitIds, entry.qbitId);
    }

private:
    std::unordered_map<uint32_t, uint32_t> m_groups;
};

// Builds a quest row's people from what the game runs on.
class QuestPeople
{
public:
    QuestPeople(const QuestJournalSources &sources, std::deque<QuestPerson> &people)
        : m_sources(sources)
        , m_people(people)
    {
        if (sources.pNpcDialogTable == nullptr)
        {
            return;
        }

        std::vector<NpcEntry> npcs = sources.pNpcDialogTable->entries();
        std::sort(npcs.begin(), npcs.end(),
            [](const NpcEntry &left, const NpcEntry &right) { return left.id < right.id; });

        for (const NpcEntry &npc : npcs)
        {
            for (const uint32_t topicId : npc.topicIds)
            {
                m_npcsByTopic[topicId].push_back(npc.id);
            }
        }
    }

    std::vector<const QuestPerson *> givers(const JournalQuestEntry &entry)
    {
        std::vector<uint32_t> events;

        for (const QuestScriptIndex::Giving &giving : scripts().giving(entry.qbitId))
        {
            events.push_back(giving.eventId);
        }

        std::vector<QuestPerson *> found = people(entry.givenBy, events);

        for (QuestPerson *pPerson : found)
        {
            pPerson->mapFileName = entry.givenInMapFileName;
            pPerson->speech = speech(entry.qbitId, *pPerson);
        }

        return {found.begin(), found.end()};
    }

    std::vector<QuestPerson *> takers(const JournalQuestEntry &entry)
    {
        std::vector<QuestScriptIndex::Taking> takings;
        std::vector<uint32_t> events;

        for (const QuestScriptIndex::Taking &taking : scripts().taking(entry.qbitId))
        {
            // An event that only drops the quest takes and pays nothing.
            if (!contains(entry.links.closedBy, taking.eventId) || !entry.links.doneQBits.empty())
            {
                takings.push_back(taking);
                events.push_back(taking.eventId);
            }
        }

        const std::vector<uint32_t> itemIds = items(entry, events);
        std::vector<QuestPerson *> found = people(entry.turnInTo, events);

        // A spot without a name is still where to go.
        if (found.empty() && !entry.turnInPlaces.empty())
        {
            found.push_back(&m_people.emplace_back());
        }

        for (size_t index = 0; index < found.size(); ++index)
        {
            QuestPerson &person = *found[index];
            person.itemIds = itemIds;
            pay(person, entry, takings, found);

            if (const JournalQuestPlace *pPlace = placeOf(entry, index))
            {
                person.mapFileName = pPlace->mapFileName;
                person.hasPosition = pPlace->hasPosition;
                person.x = pPlace->x;
                person.y = pPlace->y;
                person.z = pPlace->z;
            }
        }

        return found;
    }

    // Of the several who take a finished quest, puts the one who took it first, by the topic that cleared it. When
    // nobody can tell, a pay that depends on who it was is not stated.
    void settle(std::vector<QuestPerson *> &takers, const JournalQuestEntry &entry, const CampaignState &campaign) const
    {
        for (const uint32_t bit : standingBits(entry))
        {
            const auto cleared = campaign.clearedQuestBits().find(bit);

            if (cleared == campaign.clearedQuestBits().end())
            {
                continue;
            }

            const auto taker = std::find_if(takers.begin(), takers.end(),
                [&](const QuestPerson *pPerson) { return hasTopic(*pPerson, cleared->second); });

            if (taker != takers.end())
            {
                std::rotate(takers.begin(), taker, taker + 1);
                return;
            }
        }

        if (std::any_of(takers.begin(), takers.end(),
                [&takers](const QuestPerson *pPerson) { return !samePay(*pPerson, *takers.front()); }))
        {
            takers.front()->gold = 0;
            takers.front()->experience = 0;
        }
    }

private:
    bool hasTopic(const QuestPerson &person, uint32_t eventId) const
    {
        const NpcEntry *pNpc = person.npcId != 0 ? m_sources.pNpcDialogTable->getNpc(person.npcId) : nullptr;
        return pNpc != nullptr && contains(pNpc->topicIds, eventId);
    }

    // What this person pays: the best of their own topics, else of those that are nobody's here.
    void pay(QuestPerson &person, const JournalQuestEntry &entry,
        const std::vector<QuestScriptIndex::Taking> &takings, const std::vector<QuestPerson *> &people) const
    {
        if (entry.links.statesPay)
        {
            person.gold = entry.links.gold;
            person.experience = entry.links.experience;
            return;
        }

        const bool own = std::any_of(takings.begin(), takings.end(),
            [&](const QuestScriptIndex::Taking &taking) { return hasTopic(person, taking.eventId); });

        for (const QuestScriptIndex::Taking &taking : takings)
        {
            const bool theirs = own ? hasTopic(person, taking.eventId)
                : std::none_of(people.begin(), people.end(),
                    [&](const QuestPerson *pOther) { return hasTopic(*pOther, taking.eventId); });

            if (theirs && std::pair(taking.experience, taking.gold) > std::pair(person.experience, person.gold))
            {
                person.gold = taking.gold;
                person.experience = taking.experience;
            }
        }
    }

    const QuestScriptIndex &scripts() const
    {
        static const QuestScriptIndex None;
        return m_sources.pDetails != nullptr ? m_sources.pDetails->scripts() : None;
    }

    QuestPerson *npcPerson(uint32_t npcId)
    {
        const NpcEntry *pNpc =
            m_sources.pNpcDialogTable != nullptr ? m_sources.pNpcDialogTable->getNpc(npcId) : nullptr;

        if (pNpc == nullptr || pNpc->name.empty())
        {
            return nullptr;
        }

        QuestPerson &person = m_people.emplace_back();
        person.npcId = npcId;
        person.name = pNpc->name;
        person.houseId = pNpc->houseId;

        if (pNpc->pictureId != 0)
        {
            std::array<char, 16> portrait = {};
            std::snprintf(portrait.data(), portrait.size(), "npc%04u", pNpc->pictureId);
            person.portrait = portrait.data();
        }

        return &person;
    }

    // The people the row names; without any, whoever has one of the topics in npc.txt.
    std::vector<QuestPerson *> people(const std::vector<std::string> &named, const std::vector<uint32_t> &events)
    {
        std::vector<QuestPerson *> found;

        for (const std::string &who : named)
        {
            uint32_t npcId = 0;

            if (!parseNumber(who, npcId))
            {
                QuestPerson &person = m_people.emplace_back();
                person.name = who;
                found.push_back(&person);
            }
            else if (QuestPerson *pPerson = npcPerson(npcId))
            {
                found.push_back(pPerson);
            }
        }

        for (size_t index = 0; index < events.size() && found.empty(); ++index)
        {
            const auto npcs = m_npcsByTopic.find(events[index]);

            if (npcs != m_npcsByTopic.end())
            {
                if (QuestPerson *pPerson = npcPerson(npcs->second.front()))
                {
                    found.push_back(pPerson);
                }
            }
        }

        return found;
    }

    std::string speech(uint32_t qbitId, const QuestPerson &person) const
    {
        const NpcEntry *pNpc = person.npcId != 0 ? m_sources.pNpcDialogTable->getNpc(person.npcId) : nullptr;
        const QuestScriptIndex::Giving *pSaid = nullptr;

        for (const QuestScriptIndex::Giving &giving : scripts().giving(qbitId))
        {
            const bool own = pNpc != nullptr && contains(pNpc->topicIds, giving.eventId);

            // Their own topic's words before those of a topic a script gives them later.
            if ((!giving.speech.empty() || giving.speechTextId != 0) && (own || pSaid == nullptr))
            {
                pSaid = &giving;

                if (own)
                {
                    break;
                }
            }
        }

        if (pSaid != nullptr)
        {
            return !pSaid->speech.empty() || m_sources.pNpcDialogTable == nullptr
                ? pSaid->speech : m_sources.pNpcDialogTable->getText(pSaid->speechTextId).value_or("");
        }

        return mm9Speech(qbitId, person);
    }

    // What an MM9 person answers in the dialogue row that writes the quest down.
    std::string mm9Speech(uint32_t qbitId, const QuestPerson &person) const
    {
        const Mm9RudeDialogueTable *pDialogue = m_sources.pMm9RudeDialogueTable;
        std::string words;

        if (pDialogue == nullptr || m_sources.pMm9QuestInteractionTable == nullptr)
        {
            return words;
        }

        for (const Mm9QuestInteraction &interaction : m_sources.pMm9QuestInteractionTable->interactions())
        {
            if (!interaction.offer || !contains(interaction.activatedJournalEntries, qbitId))
            {
                continue;
            }

            const Mm9RudeRow *pRow = pDialogue->rowByIndex(interaction.rudeId, interaction.rudeRowIndex);
            const bool own = pDialogue->npcName(interaction.rudeId) == person.name;

            // The dialogue's word for saying nothing.
            if (pRow != nullptr && !pRow->response.empty() && pRow->response != "blank" && (own || words.empty()))
            {
                words = pRow->response;

                if (own)
                {
                    break;
                }
            }
        }

        return words;
    }

    // The items the hand-in takes, from the row's own needs or the script's metadata.
    std::vector<uint32_t> items(const JournalQuestEntry &entry, const std::vector<uint32_t> &events) const
    {
        std::vector<uint32_t> result;
        const auto add = [&result](uint32_t itemId)
        {
            if (!contains(result, itemId))
            {
                result.push_back(itemId);
            }
        };

        for (const JournalQuestNeed &need : entry.links.needs)
        {
            if (need.itemId != 0 && !need.negated)
            {
                add(need.itemId);
            }
        }

        for (const uint32_t eventId : events)
        {
            const std::vector<ScriptedEventProgram::QuestHandIn> *pHandIns =
                m_sources.pGlobalProgram != nullptr && result.empty() && eventId <= UINT16_MAX
                ? m_sources.pGlobalProgram->questHandIns(uint16_t(eventId)) : nullptr;

            if (pHandIns == nullptr)
            {
                continue;
            }

            for (const ScriptedEventProgram::QuestHandIn &handIn : *pHandIns)
            {
                if (contains(handIn.clearedQBits, entry.qbitId))
                {
                    std::for_each(handIn.heldItems.begin(), handIn.heldItems.end(), add);

                    for (const std::array<uint32_t, 3> &range : handIn.itemCounts)
                    {
                        add(range[0]);
                    }

                    if (!result.empty())
                    {
                        break;
                    }
                }
            }
        }

        return result;
    }

    const QuestJournalSources &m_sources;
    std::deque<QuestPerson> &m_people;
    std::unordered_map<uint32_t, std::vector<uint32_t>> m_npcsByTopic;
};
}

void QuestJournalTable::readScripts(std::string_view lua)
{
    m_scripts.read(lua);
}

void QuestJournalTable::addHandIn(const ContentModHandIn &handIn)
{
    for (const uint32_t bit : handIn.setQBits)
    {
        m_scripts.addGiving(bit, {.eventId = handIn.topic, .speech = handIn.text});
    }

    for (const uint32_t bit : handIn.clearQBits)
    {
        m_scripts.addTaking(bit, {.eventId = handIn.topic, .gold = uint32_t(std::max(handIn.rewardGold, 0)),
            .experience = uint32_t(std::max(handIn.rewardExperience, 0))});
    }
}

const QuestScriptIndex &QuestJournalTable::scripts() const
{
    return m_scripts;
}

void QuestJournalTable::setMapPresentation(const std::string &mapFileName, MapPresentation presentation)
{
    m_mapPresentations[mapFileName] = std::move(presentation);
}

const MapPresentation *QuestJournalTable::mapPresentation(const std::string &mapFileName) const
{
    const auto presentation = m_mapPresentations.find(mapFileName);
    return presentation != m_mapPresentations.end() ? &presentation->second : nullptr;
}

void QuestJournalTable::setMapPicture(const std::string &mapFileName, std::string textureName)
{
    m_mapPictures[mapFileName] = std::move(textureName);
}

std::string QuestJournalTable::mapPicture(const std::string &mapFileName) const
{
    const auto picture = m_mapPictures.find(mapFileName);
    return picture != m_mapPictures.end() ? picture->second : std::filesystem::path(mapFileName).stem().string();
}

bool QuestJournalQuest::standing() const
{
    return state == QuestState::Ready || state == QuestState::Open;
}

const QuestJournalQuest *QuestJournal::find(uint32_t id) const
{
    const auto quest = std::lower_bound(quests.begin(), quests.end(), id,
        [](const QuestJournalQuest &left, uint32_t value) { return left.id < value; });
    return quest != quests.end() && quest->id == id ? &*quest : nullptr;
}

std::vector<uint32_t> QuestJournal::chain(uint32_t id) const
{
    std::vector<uint32_t> result = {id};

    // To the first quest, then on from this one. A quest twice would be a loop in the table: stop there.
    for (const QuestJournalQuest *pQuest = find(id); pQuest != nullptr && pQuest->after != 0;)
    {
        if (std::find(result.begin(), result.end(), pQuest->after) != result.end())
        {
            break;
        }

        result.insert(result.begin(), pQuest->after);
        pQuest = find(pQuest->after);
    }

    for (bool found = true; found;)
    {
        found = false;

        for (const QuestJournalQuest &quest : quests)
        {
            if (quest.after == result.back() && std::find(result.begin(), result.end(), quest.id) == result.end())
            {
                result.push_back(quest.id);
                found = true;
                break;
            }
        }
    }

    return result;
}

bool questNeedsHold(const std::vector<JournalQuestNeed> &needs, const Party &party)
{
    return std::all_of(needs.begin(), needs.end(), [&party](const JournalQuestNeed &need)
        {
            const bool holds = need.qbitId != 0 ? party.campaign().hasQuestBit(need.qbitId)
                : need.count <= 1 ? party.hasItemAnywhere(need.itemId)
                : party.inventoryItemCount(need.itemId) + (party.heldItemIdForQueries() == need.itemId ? 1 : 0)
                    >= need.count;
            return holds != need.negated;
        });
}

void rememberFinishedQuests(const JournalQuestTable &quests, Party::Snapshot &party)
{
    CampaignState::Snapshot &campaign = party.campaign;

    if (!campaign.questHistoryUntracked)
    {
        return;
    }

    const auto had = [&campaign](uint32_t bit)
        { return campaign.questBits.contains(bit) || campaign.clearedQuestBits.contains(bit); };

    for (const JournalQuestEntry &entry : quests.entries())
    {
        const JournalQuestLinks &links = entry.links;
        const bool finished = std::any_of(links.doneQBits.begin(), links.doneQBits.end(), had)
            || std::any_of(links.doneAwards.begin(), links.doneAwards.end(), [&party](uint32_t award)
                {
                    return std::any_of(party.members.begin(), party.members.end(),
                        [award](const Character &member) { return member.awards.contains(award); });
                });

        for (const uint32_t bit : finished ? standingBits(entry) : std::vector<uint32_t>())
        {
            if (!had(bit))
            {
                campaign.clearedQuestBits[bit] = CampaignState::UnknownEvent;
            }
        }
    }
}

QuestJournal buildQuestJournal(const JournalQuestTable &quests, const Party &party, const QuestJournalSources &sources)
{
    const CampaignState &campaign = party.campaign();
    const QuestGroups groups(quests);
    QuestJournal journal;
    QuestPeople people(sources, journal.people);
    std::unordered_map<uint32_t, size_t> indexById;
    std::unordered_map<uint32_t, std::vector<QuestPerson *>> takersById;

    // One quest for each group of rows, at the step that stands now or else the last that did.
    for (const JournalQuestEntry &entry : quests.entries())
    {
        const uint32_t id = groups.of(entry.qbitId);

        if (id == 0 || groups.onlyProgress(entry))
        {
            continue;
        }

        const JournalQuestLinks &links = entry.links;
        const bool visible = quests.isVisible(entry, party);
        const bool stood = visible || stoodOnce(entry, campaign);
        const auto [index, added] = indexById.emplace(id, journal.quests.size());

        if (added)
        {
            QuestJournalQuest quest;
            quest.id = id;
            quest.title = entry.questTitle();
            quest.owner = entry.owner.empty() ? "Shared" : entry.owner;
            journal.quests.push_back(std::move(quest));
        }

        QuestJournalQuest &quest = journal.quests[index->second];

        if (quest.placeMapFileName.empty())
        {
            quest.placeMapFileName = entry.givenInMapFileName;

            if (entry.owner.empty() && !quest.placeMapFileName.empty() && sources.continentOfMap)
            {
                const std::string continent = sources.continentOfMap(quest.placeMapFileName);
                quest.owner = continent.empty() ? quest.owner : continent;
            }
        }

        quest.after = quest.after == 0 && links.after != 0 ? groups.of(links.after) : quest.after;
        const std::vector<uint32_t> with = groups.of(links.with);
        const std::vector<uint32_t> either = groups.of(links.either);
        quest.with.insert(quest.with.end(), with.begin(), with.end());
        quest.either.insert(quest.either.end(), either.begin(), either.end());

        if (quest.pGiver == nullptr)
        {
            const std::vector<const QuestPerson *> givers = people.givers(entry);
            quest.pGiver = givers.empty() ? nullptr : givers.front();
        }

        // The latest step that stands wins, then the latest that stood, then the first.
        if (quest.pEntry == nullptr || visible || (stood && !quest.standing()))
        {
            // The step's own takers: the one before may have been handed in to somebody else, somewhere else.
            quest.pEntry = &entry;
            takersById[id] = people.takers(entry);
        }

        if (visible)
        {
            quest.state = links.finished ? QuestState::Done : QuestState::Open;
        }
        else if (stood && !quest.standing())
        {
            quest.state = droppedByEvent(entry, campaign) ? QuestState::Closed
                : waitsOn(entry, party) ? QuestState::Open : QuestState::Done;
        }
    }

    // A quest nobody wrote a place down for is listed once the party has met it: a "???" without a place helps nobody.
    // So is a deed, whose first line already says that it is over: nobody offers it.
    std::erase_if(journal.quests, [](const QuestJournalQuest &quest)
        {
            return quest.state == QuestState::NotMet
                && (quest.placeMapFileName.empty() || quest.pEntry->links.finished);
        });
    std::sort(journal.quests.begin(), journal.quests.end(),
        [](const QuestJournalQuest &left, const QuestJournalQuest &right) { return left.id < right.id; });

    for (QuestJournalQuest &quest : journal.quests)
    {
        std::vector<QuestPerson *> &takers = takersById[quest.id];

        if (quest.state == QuestState::Done && takers.size() > 1)
        {
            people.settle(takers, *quest.pEntry, campaign);
        }

        if (quest.state == QuestState::Open && sources.handInReady)
        {
            const auto ready = std::find_if(takers.begin(), takers.end(), [&](const QuestPerson *pPerson)
                { return sources.handInReady(*pPerson, quest.pEntry->qbitId); });

            if (ready != takers.end())
            {
                // Whoever takes it now is the one to go to.
                quest.state = QuestState::Ready;
                std::rotate(takers.begin(), ready, ready + 1);
            }
        }

        if (!takers.empty())
        {
            quest.pHandIn = takers.front();
            quest.otherHandIns.assign(takers.begin() + 1, takers.end());
        }
    }

    // The other side of a choice made, when its quest was never taken either.
    for (QuestJournalQuest &quest : journal.quests)
    {
        if (quest.state == QuestState::NotMet
            && std::any_of(quest.either.begin(), quest.either.end(), [&journal](uint32_t other)
                {
                    const QuestJournalQuest *pOther = journal.find(other);
                    return pOther != nullptr && pOther->state == QuestState::Done;
                }))
        {
            quest.state = QuestState::Closed;
        }
    }

    for (const JournalQuestEntry &entry : quests.entries())
    {
        if (groups.onlyProgress(entry) && quests.isVisible(entry, party))
        {
            if (const QuestJournalQuest *pQuest = journal.find(groups.of(entry.qbitId)))
            {
                journal.quests[size_t(pQuest - journal.quests.data())].progress.push_back(&entry);
            }
        }
    }

    return journal;
}
}
