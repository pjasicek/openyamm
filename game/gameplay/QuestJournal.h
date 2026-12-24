#pragma once

#include "game/gameplay/QuestScriptIndex.h"
#include "game/maps/MapPresentation.h"
#include "game/party/Party.h"

#include <cstdint>
#include <deque>
#include <functional>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
struct ContentModHandIn;
struct JournalQuestEntry;
struct JournalQuestNeed;
class JournalQuestTable;
class Mm9QuestInteractionTable;
class Mm9RudeDialogueTable;
class NpcDialogTable;
class ScriptedEventProgram;

// The journal's Quests page (docs/QUEST_JOURNAL.md): the state of every quest, read from the party's quest bits, with
// who gives and takes it. What only a person can write down is in quests.txt's optional columns (JournalQuestTable);
// names, portraits, houses, words, items and rewards come from the tables and scripts the game runs on.

// Somebody who gives or takes a quest.
struct QuestPerson
{
    // 0 for a person without an npc.txt row (MM9's).
    uint32_t npcId = 0;
    // English; shown through the localization.
    std::string name;
    std::string portrait;
    uint32_t houseId = 0;
    // Lower-case; empty when nobody wrote it down.
    std::string mapFileName;
    // Whether (x, y, z) is their spot on that map.
    bool hasPosition = false;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    // A giver's words, a taker's items to bring and reward.
    std::string speech;
    std::vector<uint32_t> itemIds;
    uint32_t gold = 0;
    uint32_t experience = 0;
};

// What the page reads besides quests.txt, put together once when the game's tables load.
class QuestJournalTable
{
public:
    // The global topic events' text: the game's, its overlays' and the worlds' common scripts.
    void readScripts(std::string_view lua);
    // A content mod's quest topic, which is data and no script to read.
    void addHandIn(const ContentModHandIn &handIn);
    const QuestScriptIndex &scripts() const;
    // The painted map of a map that is no classic outdoor map (MM9's).
    void setMapPresentation(const std::string &mapFileName, MapPresentation presentation);
    const MapPresentation *mapPresentation(const std::string &mapFileName) const;
    // A classic outdoor map's picture: named after the map, or set for a mod's new map, whose icons carry its id.
    void setMapPicture(const std::string &mapFileName, std::string textureName);
    std::string mapPicture(const std::string &mapFileName) const;

private:
    QuestScriptIndex m_scripts;
    std::unordered_map<std::string, MapPresentation> m_mapPresentations;
    std::unordered_map<std::string, std::string> m_mapPictures;
};

// In the order the journal lists them.
enum class QuestState : uint8_t
{
    Ready,
    Open,
    Done,
    // Dropped for another quest: it can no longer be done.
    Closed,
    NotMet,
};

inline constexpr size_t QuestStateCount = 5;

struct QuestJournalQuest
{
    // The quest's identity: the QBit of its first row.
    uint32_t id = 0;
    // The row the page shows: the step that stands now, else the last one that did.
    const JournalQuestEntry *pEntry = nullptr;
    // The rows that only report progress of this quest and stand now.
    std::vector<const JournalQuestEntry *> progress;
    // English; empty when the table has none (the page then takes the text's start).
    std::string title;
    // The journal tab: a continent card's English title, or "Shared".
    std::string owner;
    std::string placeMapFileName;
    QuestState state = QuestState::NotMet;
    const QuestPerson *pGiver = nullptr;
    const QuestPerson *pHandIn = nullptr;
    // Others who take the quest as well.
    std::vector<const QuestPerson *> otherHandIns;
    uint32_t after = 0;
    std::vector<uint32_t> with;
    std::vector<uint32_t> either;

    bool standing() const;
};

// Every quest of the mounted worlds with its state for one party. Points into itself and into quests.txt's table.
struct QuestJournal
{
    QuestJournal() = default;
    QuestJournal(QuestJournal &&) = default;
    QuestJournal &operator=(QuestJournal &&) = default;
    QuestJournal(const QuestJournal &) = delete;
    QuestJournal &operator=(const QuestJournal &) = delete;

    std::vector<QuestJournalQuest> quests;
    // The quests' people; a deque keeps them in place while it grows.
    std::deque<QuestPerson> people;

    const QuestJournalQuest *find(uint32_t id) const;
    // The story chain the quest is in, first to last; the quest alone when it is in none.
    std::vector<uint32_t> chain(uint32_t id) const;
};

// Whether the person would take the quest of this quests.txt row from the party now.
using QuestHandInReady = std::function<bool(const QuestPerson &person, uint32_t qbitId)>;

// Null for what the game at hand has not (a test, a world that is not mounted).
struct QuestJournalSources
{
    const QuestJournalTable *pDetails = nullptr;
    const NpcDialogTable *pNpcDialogTable = nullptr;
    // The items a hand-in asks for (questHandIns).
    const ScriptedEventProgram *pGlobalProgram = nullptr;
    const Mm9RudeDialogueTable *pMm9RudeDialogueTable = nullptr;
    const Mm9QuestInteractionTable *pMm9QuestInteractionTable = nullptr;
    QuestHandInReady handInReady;
    // The continent of a map file, for a quest without an owner (a mod's); empty for a map of no continent card.
    std::function<std::string(const std::string &mapFileName)> continentOfMap;
};

QuestJournal buildQuestJournal(const JournalQuestTable &quests, const Party &party, const QuestJournalSources &sources);

// Whether everything a row needs (JournalQuestLinks) holds for the party.
bool questNeedsHold(const std::vector<JournalQuestNeed> &needs, const Party &party);

// A game saved before the cleared quest bits were kept: records the quests whose traces (JournalQuestLinks) say that
// they are finished as cleared, by no known event. Done where the game is loaded, since the traces may be awards: in
// co-op only the host's party has them, and everybody reads the campaign.
void rememberFinishedQuests(const JournalQuestTable &quests, Party::Snapshot &party);
}
