#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// What a hand-in takes: "q12" a set quest bit, "i741*4" items carried; "!" in front asks for the opposite.
struct JournalQuestNeed
{
    uint32_t qbitId = 0;
    // When qbitId is 0.
    uint32_t itemId = 0;
    int count = 1;
    bool negated = false;
};

// A row's Links cell: how the quest stands to others and what shows that it is over, as "after 85; either 33 34;
// closed by 49; done q21 a8; needs i741*4 !q12; pays g500 x4000; waits".
struct JournalQuestLinks
{
    // The quest before it in a story, those done beside it, and those it excludes; each by a QBit of its rows.
    uint32_t after = 0;
    std::vector<uint32_t> with;
    std::vector<uint32_t> either;
    // The topic events that drop the quest instead of completing it (0: a map's script).
    std::vector<uint32_t> closedBy;
    // Quest bits and awards only a finished quest leaves.
    std::vector<uint32_t> doneQBits;
    std::vector<uint32_t> doneAwards;
    // What the hand-in takes, where its script's metadata does not say (questChecksHold).
    std::vector<JournalQuestNeed> needs;
    // What the hand-in pays, where its script cannot be read for it: the party's gold and each member's experience.
    bool statesPay = false;
    uint32_t gold = 0;
    uint32_t experience = 0;
    // The end of this row is not the quest's: it stays open until a later step or one of the done traces comes.
    bool waits = false;
    // The row stands when the quest is over ("You brought the seal back").
    bool finished = false;
};

struct JournalQuestPlace
{
    // Lower-case.
    std::string mapFileName;
    // Whether (x, y, z) is the spot on that map.
    bool hasPosition = false;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
};

struct JournalQuestEntry
{
    uint32_t qbitId = 0;
    std::string text;
    std::string notes;
    std::string owner;
    std::vector<uint32_t> requiredQBitIds;
    std::vector<uint32_t> forbiddenQBitIds;
    bool usesExplicitConditions = false;

    // The optional columns of the journal's Quests page (docs/QUEST_JOURNAL.md); empty where the row has none.
    // Rows of one owner with one title are the steps of one quest; "-" is no quest at all.
    std::string title;
    // npc.txt numbers, or names of people without a row there.
    std::vector<std::string> givenBy;
    std::vector<std::string> turnInTo;
    // Lower-case map file name.
    std::string givenInMapFileName;
    // In the order of turnInTo; people past the last place have none written down.
    std::vector<JournalQuestPlace> turnInPlaces;
    JournalQuestLinks links;
    // The content mod that added the row; empty for the game's. Its titles are its own.
    std::string mod;

    // The title, else the first line of a text that puts one above its body (MM9's).
    std::string questTitle() const;
};

// Reads the optional columns of a quests.txt row. Returns what is wrong with them; empty when they were read.
std::string readQuestPageColumns(const std::vector<std::string> &row, JournalQuestEntry &entry);
}
