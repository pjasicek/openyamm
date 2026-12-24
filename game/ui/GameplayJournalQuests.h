#pragma once

#include "game/ui/GameplayOverlayTypes.h"
#include "game/ui/GameplayUiController.h"

#include <cstddef>
#include <cstdint>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayInputFrame;

// The journal's Quests page (docs/QUEST_JOURNAL.md; mockup D of level_generation/ui/quest_journal_20261222, approved
// 2026-12-22): a book of two leaves in the JournalQuestPage area. Left: "To do" (ready to hand in, bookmarked, then the
// open quests by where to go) or the "Quest log" (every quest by the place it begins in, with filters). Right: the
// chosen quest with its people, the map of where to go, its rewards, story and the player's own note. The map unfolds
// over both leaves. What the quests are and their states come from QuestJournal.h.
//
// One layout serves drawing and the pointer: every pass over the page collects the areas that can be pressed.
enum class JournalQuestTargetKind : uint8_t
{
    None,
    // Any other spot of the page: a press there does nothing but leave the search and the note.
    Page,
    Land,
    ViewToDo,
    ViewLog,
    Search,
    ClearSearch,
    Filter,
    Quest,
    Place,
    Unmet,
    ListBar,
    EntryBar,
    Bookmark,
    Giver,
    HandIn,
    Speech,
    Note,
    // The small map, which unfolds.
    Map,
    // The unfolded map, which drags, its plates and its buttons.
    Sheet,
    Plate,
    ZoomIn,
    ZoomOut,
    Fold,
};

// value: a land's index, a filter, a quest's id, a place's index in the shown log, or a plate's index.
struct JournalQuestTarget
{
    JournalQuestTargetKind kind = JournalQuestTargetKind::None;
    uint32_t value = 0;
};

uint32_t packJournalQuestTarget(const JournalQuestTarget &target);
JournalQuestTarget unpackJournalQuestTarget(uint32_t packed);

JournalQuestTarget journalQuestTargetAt(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y);
void activateJournalQuestTarget(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const JournalQuestTarget &target);

// A press on a scroll bar or the unfolded map holds it: begin says whether the target is one, continue follows the
// pointer.
bool beginJournalQuestDrag(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const JournalQuestTarget &target,
    float x,
    float y);
void continueJournalQuestDrag(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y);

// The wheel at the pointer: the leaf under it scrolls, the unfolded map zooms.
void scrollJournalQuests(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float x,
    float y,
    float delta);
// Typing in the search and the note, and otherwise the page's keys: Up, Down, Page Up, Page Down, Home and End choose,
// Left and Right change the view, "/" goes to the search, Enter unfolds the map or folds it, plus and minus zoom it.
void handleJournalQuestKeys(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    const GameplayInputFrame &input);
// What Escape closes on the page before it closes the journal; false when there is nothing.
bool escapeJournalQuests(GameplayUiController::JournalScreenState &journal);
// Keeps the note being written, when the page is left or something else is pressed.
void finishJournalQuestNote(GameplayScreenRuntime &context, GameplayUiController::JournalScreenState &journal);

void renderJournalQuests(
    GameplayScreenRuntime &context,
    GameplayUiController::JournalScreenState &journal,
    const GameplayResolvedHudLayoutElement &page,
    float pointerX,
    float pointerY,
    bool pointerHeld);
}
