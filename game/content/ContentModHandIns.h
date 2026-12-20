#pragma once

#include "game/content/ContentModTables.h"

#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// A content mod's quest hand-in (devdocs/plans/CONTENT_MODS.md "Quests and dialogue"): what clicking one of its NPC
// topics asks and gives. Checked whole before anything changes (evt._ContentHandIn): the QBits it requires and forbids,
// then the item it takes; then it takes the item, gives the reward and sets and clears its QBits together. A simple
// delivery quest needs no Lua.
enum class ContentModHandInShow
{
    // The topic is always offered; when the hand-in is not ready, its not_ready_text answers.
    Always,
    // Offered while the required QBits are set and no forbidden one is.
    QuestState,
    // Offered when the hand-in would succeed now (QBits and the item).
    Eligible,
};

struct ContentModHandIn
{
    // The mod that added the hand-in: its QBits are that mod's, and its place in messages.
    std::string mod;
    ContentModSource source;
    // The mods whose values these fields hold, when a mod that requires `mod` patched them (the table's provenance:
    // ContentModTableProvenance::fieldOwner); empty: `mod`. A patched text is translated by the catalogue of the mod
    // that wrote it, and a patched item is one that mod reaches.
    std::string textMod;
    std::string notReadyTextMod;
    std::string consumeItemMod;
    std::string rewardItemMod;
    // The topic (npc_topics number) the hand-in answers: a topic of the same mod.
    uint32_t topic = 0;
    std::vector<uint32_t> requiresQBits;
    std::vector<uint32_t> forbidsQBits;
    // The item the party gives up; 0 none.
    uint32_t consumeItem = 0;
    uint32_t consumeCount = 1;
    uint32_t rewardItem = 0;
    int32_t rewardGold = 0;
    // Given to each member.
    int32_t rewardExperience = 0;
    std::vector<uint32_t> setQBits;
    std::vector<uint32_t> clearQBits;
    std::string text;
    std::string notReadyText;
    ContentModHandInShow show = ContentModHandInShow::Always;

    // The owner of a field's value: the mod that patched it, else the one that added the hand-in.
    const std::string &ownerOf(const std::string &fieldMod) const
    {
        return fieldMod.empty() ? mod : fieldMod;
    }

    // The roster adventurer who joins on success (the game's recruit: the party, or the Adventurer's Inn when it is
    // full); 0 none. The hand-in waits while the adventurer is with the party or at the inn.
    uint32_t recruit = 0;
};

// The composed `hand_ins` rows (ContentModTableCatalog: handInsModTable) with the mod and place of each, by the
// table's provenance. False with the first malformed row in `errorMessage`.
bool readContentModHandIns(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance,
    std::vector<ContentModHandIn> &handIns,
    std::string &errorMessage);

// A topic a mod adds (npc_topics), with its answer (npc_texts) when it has one.
struct ContentModTopicLine
{
    // The mod that added the topic.
    std::string mod;
    uint32_t topic = 0;
    std::string title;
    std::string text;
    // The npc_texts number of the answer (its translation context, npc_text:<number>.text); 0: unknown, and the
    // context is npc_topic:<topic>.text.
    uint32_t textId = 0;
    // The mod whose answer `text` is, when it is not `mod` (the mod that added or last patched the npc_texts record);
    // empty: `mod`.
    std::string textMod;
};

// Lua appended to the global event script: the event of each topic the mods add, since a click runs the topic's event
// (the game's own topics speak through their exported scripts). A topic with a hand-in runs evt._ContentHandIn, speaks
// its text or not_ready_text and gets its visibility rule; any other topic says its answer. Every message goes through
// _ModText(mod, context, english). A hand-in that clears QBits also gets its quest marker metadata
// (evt.meta.global.questHandIns, devdocs/QUEST_MARKERS.md) from the same record, so the `?` marker, the topic's
// visibility and the hand-in's check ask the same conditions. Refuses at load (error) a topic number the game's global
// script already handles.
std::string contentModTopicsLua(
    const std::vector<ContentModTopicLine> &topics,
    const std::vector<ContentModHandIn> &handIns);
}
