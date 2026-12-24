#include "engine/Utf8Text.h"
#include "engine/Localization.h"
#include "game/gameplay/GameplayOverlayInputController.h"
#include "game/gameplay/GameplayGamepadTargets.h"

#include "engine/Utf8Text.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayItemService.h"
#include "game/gameplay/GameplayPartyOverlayInputController.h"
#include "game/gameplay/GameplaySaveLoadUiSupport.h"
#include "game/gameplay/GameplayWorldItemPolicy.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/gameplay/PlayerCommands.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/items/InventoryBags.h"
#include "game/rules/GameRules.h"
#include "game/rules/RulesetProgress.h"
#include "game/StringUtils.h"
#include "game/tables/ItemTable.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/ui/GameplayDialogueRenderer.h"
#include "game/ui/GameplayHiveMind.h"
#include "game/ui/GameplayHudOverlaySupport.h"
#include "game/ui/GameplayJournalAuras.h"
#include "game/ui/GameplayJournalProgress.h"
#include "game/ui/GameplayJournalQuests.h"
#include "game/ui/GameplayJournalTrainers.h"
#include "game/ui/GameplayMm9TalkBar.h"
#include "game/ui/GameplayTransportSchedule.h"
#include "game/ui/KeyboardScreenLayout.h"
#include "game/ui/GameplayJournalMapUi.h"
#include "game/ui/GameplayMapEntrances.h"
#include "game/ui/GameplayHouseShopLedgerRenderer.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/HouseShopLayout.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <limits>
#include <optional>
#include <random>
#include <span>
#include <string>
#include <tuple>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
int effectiveReputationForView(const GameplayScreenRuntime &view)
{
    const IGameplayWorldRuntime *pWorldRuntime = view.worldRuntime();
    return pWorldRuntime != nullptr
        ? effectivePartyReputation(pWorldRuntime->currentLocationReputation(), pWorldRuntime->eventRuntimeState())
        : 0;
}

bool pointerOnLayoutElement(const GameplayScreenRuntime &view, const std::string &id, int screenWidth,
    int screenHeight, float mouseX, float mouseY)
{
    const std::optional<GameplayResolvedHudLayoutElement> rect =
        view.resolveHudLayoutElement(id, screenWidth, screenHeight, 0, 0);
    return rect && view.isPointerInsideResolvedElement(*rect, mouseX, mouseY);
}

// A click on the sell screen for Sell trash (HouseServiceRuntime::findSellTrash): its button starts the pick and, as
// Cancel, ends it; the confirm button above sells it; and while picking an item under the pointer joins or leaves it. False when the click
// is not Sell trash's, so that it sells the item.
bool handleSellTrashClick(GameplayScreenRuntime &view, const HouseEntry &houseEntry,
    const std::optional<GameplayHudOverlaySupport::InventoryCell> &cell, int screenWidth, int screenHeight,
    float mouseX, float mouseY)
{
    GameplayUiController::InventoryNestedOverlayState &overlay = view.inventoryNestedOverlay();
    Party *pParty = view.party();

    if (pParty == nullptr || view.itemTable() == nullptr || !HouseServiceRuntime::offersSellTrash(*pParty, houseEntry))
    {
        return false;
    }

    const auto playError = [&view]()
    {
        if (view.audioSystem() != nullptr)
        {
            view.audioSystem()->playCommonSound(SoundId::Error, GameAudioSystem::PlaybackGroup::Ui);
        }
    };

    // Sell trash starts the pick; the same button is Cancel while picking. On the loot pouch's tab all of it is
    // trash: the pick is everything there the shop buys. On the shared pouch's tab it is what would be trash in the
    // bags.
    if (pointerOnLayoutElement(view, "DialogueShopSellTrashButton", screenWidth, screenHeight, mouseX, mouseY))
    {
        const std::optional<ItemPouch> tab = GameplayHudOverlaySupport::nestedPouchShown(view);
        const bool lootTab = tab == ItemPouch::Loot || tab == ItemPouch::Shared;
        overlay.sellTrashPicking = !overlay.sellTrashPicking;
        overlay.sellTrashItems = !overlay.sellTrashPicking ? std::vector<BagItemRef>()
            : lootTab ? HouseServiceRuntime::findLootPouchTrash(*pParty, *view.itemTable(), houseEntry, *tab)
                      : HouseServiceRuntime::findSellTrash(*pParty, *view.itemTable(), houseEntry);
        overlay.sellTrashShared.clear();

        for (const BagItemRef &ref : overlay.sellTrashItems)
        {
            const InventoryItem *pPicked =
                ref.bag == InventoryBags::SharedPouchBag ? HouseServiceRuntime::sellTrashItem(*pParty, ref) : nullptr;

            if (pPicked != nullptr)
            {
                overlay.sellTrashShared.push_back(*pPicked);
            }
        }

        if (overlay.sellTrashPicking && overlay.sellTrashItems.empty())
        {
            view.setStatusBarEvent(tab == ItemPouch::Loot ? Engine::tr("This shop buys nothing of the new loot.")
                                               : Engine::tr("Nothing here counts as trash; click items to add them."));
        }

        return true;
    }

    if (!overlay.sellTrashPicking)
    {
        return false;
    }

    if (pointerOnLayoutElement(view, "DialogueShopSellTrashConfirmButton", screenWidth, screenHeight, mouseX, mouseY))
    {
        if (overlay.sellTrashItems.empty())
        {
            playError();
            return true;
        }

        // The shared pouch is sold from in the game that runs the world, and its gold is every player's.
        std::erase_if(overlay.sellTrashItems,
            [](const BagItemRef &ref) { return ref.bag == InventoryBags::SharedPouchBag; });

        std::string statusText;
        const size_t sold = HouseServiceRuntime::trySellTrash(*pParty, *view.itemTable(),
            *view.standardItemEnchantTable(), *view.specialItemEnchantTable(), houseEntry, overlay.sellTrashItems,
            statusText, effectiveReputationForView(view));
        overlay.sellTrashPicking = false;
        overlay.sellTrashItems.clear();

        if (sold > 0)
        {
            view.markHouseShopTransactionPerformed(houseEntry.id);
            view.playSpeechReaction(pParty->activeMemberIndex(), SpeechId::ItemSold, true);
            view.setStatusBarEvent(statusText);
        }

        // After the player's own things: a guest's change of its character from before the host's answer to a command
        // counts, one made while the answer is on its way does not.
        if (!overlay.sellTrashShared.empty())
        {
            view.playerCommands().sharedPouch(
                LocalPlayer, {SharedPouch::Operation::Sell, std::move(overlay.sellTrashShared)});
            overlay.sellTrashShared.clear();
        }

        return true;
    }

    const size_t memberIndex = pParty->activeMemberIndex();
    const InventoryItem *pItem = cell && memberIndex < pParty->members().size()
        ? InventoryBags::itemInBagAt(*pParty, memberIndex, cell->bag, cell->gridX, cell->gridY)
        : nullptr;

    if (pItem == nullptr)
    {
        // Elsewhere on the screen: no sale while picking.
        return cell.has_value();
    }

    const BagItemRef ref = InventoryBags::itemRef(memberIndex, cell->bag, *pItem);
    const auto picked = std::find(overlay.sellTrashItems.begin(), overlay.sellTrashItems.end(), ref);

    if (picked != overlay.sellTrashItems.end())
    {
        overlay.sellTrashItems.erase(picked);

        if (ref.bag == InventoryBags::SharedPouchBag)
        {
            std::erase_if(overlay.sellTrashShared,
                [&ref](const InventoryItem &item) { return item.gridX == ref.gridX && item.gridY == ref.gridY; });
        }
    }
    else if (HouseServiceRuntime::canSellTrashItem(*pParty, *view.itemTable(), houseEntry, *pItem))
    {
        overlay.sellTrashItems.push_back(ref);

        if (ref.bag == InventoryBags::SharedPouchBag)
        {
            overlay.sellTrashShared.push_back(*pItem);
        }
    }
    else
    {
        playError();
        view.setStatusBarEvent(Engine::tr("That item cannot be sold here."));
    }

    return true;
}

// A Ledger shop's list scrolls by whole rows: the wheel moves one, the scrollbar track pages and its thumb drags.
void scrollHouseShopLedger(GameplayScreenRuntime &view, const GameplayHouseShopLedgerView &ledger,
    const GameplayInputFrame &input)
{
    GameplayOverlayInteractionState &interaction = view.interactionState();
    size_t &firstRow = view.houseShopOverlay().ledgerFirstRow;
    const size_t rowCount = ledger.model.rows.size();
    const size_t maximumFirstRow = houseShopLedgerMaximumFirstRow(ledger.layout, rowCount);
    const GameplayResolvedHudLayoutElement &list = ledger.layout.list;
    firstRow = ledger.firstRow;

    if (maximumFirstRow == 0)
    {
        interaction.houseShopLedgerScrollDrag = false;
        return;
    }

    if (input.mouseWheelDelta != 0.0f)
    {
        const size_t steps = std::max<size_t>(1, size_t(std::lround(std::fabs(input.mouseWheelDelta))));
        firstRow = input.mouseWheelDelta > 0.0f ? (firstRow > steps ? firstRow - steps : 0)
                                                : std::min(firstRow + steps, maximumFirstRow);
    }

    const GameplayResolvedHudLayoutElement thumb = GameplayUiSkin::scrollbarThumb(list,
        float(firstRow) / float(maximumFirstRow), float(ledger.layout.visibleRows) / float(rowCount));

    if (interaction.houseShopLedgerScrollDrag)
    {
        if (!input.leftMouseButton.held)
        {
            interaction.houseShopLedgerScrollDrag = false;
            return;
        }

        const float travel = std::max(1.0f, list.height - thumb.height);
        const float fraction =
            std::clamp((input.pointerY - list.y - interaction.houseShopLedgerScrollGrab) / travel, 0.0f, 1.0f);
        firstRow = size_t(std::lround(fraction * float(maximumFirstRow)));
        return;
    }

    const bool press = input.leftMouseButton.held && !interaction.houseShopClickLatch;

    if (!press || !houseShopLedgerOnScrollbar(ledger.layout, input.pointerX, input.pointerY))
    {
        return;
    }

    if (input.pointerY >= thumb.y && input.pointerY <= thumb.y + thumb.height)
    {
        interaction.houseShopLedgerScrollDrag = true;
        interaction.houseShopLedgerScrollGrab = input.pointerY - thumb.y;
    }
    else
    {
        const size_t page = ledger.layout.visibleRows;
        firstRow = input.pointerY < thumb.y ? (firstRow > page ? firstRow - page : 0)
                                            : std::min(firstRow + page, maximumFirstRow);
    }
}

bool hasPendingInputPrompt(const GameplayScreenRuntime &view)
{
    const IGameplayWorldRuntime *pWorldRuntime = view.worldRuntime();
    const EventRuntimeState *pRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    return view.activeEventDialog().isActive
        && pRuntimeState != nullptr
        && pRuntimeState->pendingInputPrompt
        && pRuntimeState->pendingInputPrompt->kind == EventRuntimeState::PendingInputPrompt::Kind::InputString;
}

void latchGameplayMenuEscape(GameplayScreenRuntime &view)
{
    view.interactionState().menuToggleLatch = true;
}

std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> dialogueCloseButtonRect(
    const GameplayScreenRuntime &view,
    int screenWidth,
    int screenHeight)
{
    const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement("DialogueGoodbyeButton");
    return pLayout != nullptr
        ? view.resolveHudLayoutElement(
            "DialogueGoodbyeButton", screenWidth, screenHeight, pLayout->width, pLayout->height)
        : std::nullopt;
}

GameplayDialoguePointerTarget dialogueCloseTargetAt(
    const GameplayScreenRuntime &view,
    int screenWidth,
    int screenHeight,
    float x,
    float y)
{
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> rect =
        dialogueCloseButtonRect(view, screenWidth, screenHeight);

    if (rect && x >= rect->x && x < rect->x + rect->width && y >= rect->y && y < rect->y + rect->height)
    {
        return {GameplayDialoguePointerTargetType::CloseButton, 0};
    }

    return {};
}

void latchControlsEscape(GameplayScreenRuntime &view)
{
    view.interactionState().controlsToggleLatch = true;
}

// The dungeon reset popup's Cancel: the ordinary entrance question is left, its OK selected.
void cancelTransitionResetPopup(GameplayScreenRuntime &view)
{
    dismissTransitionResetPopup(view.activeEventDialog());
    view.eventDialogSelectionIndex() = 0;
}

constexpr float HudFontIntegerSnapThreshold = 0.1f;
constexpr uint64_t SaveGameDoubleClickWindowMs = 500;
constexpr uint64_t SaveGameEraseInitialRepeatDelayMs = 350;
constexpr uint64_t SaveGameEraseRepeatIntervalMs = 65;
constexpr size_t SaveLoadVisibleSlotCount = 10;
constexpr std::string_view DuplicateSaveGameNameError = Engine::trNoop("Save name already exists.");

struct SaveGameKeyBinding
{
    SDL_Scancode scancode;
    char lower;
    char upper;
};

constexpr std::array<SaveGameKeyBinding, 39> SaveGameEditBindings = {{
    {SDL_SCANCODE_A, 'a', 'A'}, {SDL_SCANCODE_B, 'b', 'B'}, {SDL_SCANCODE_C, 'c', 'C'},
    {SDL_SCANCODE_D, 'd', 'D'}, {SDL_SCANCODE_E, 'e', 'E'}, {SDL_SCANCODE_F, 'f', 'F'},
    {SDL_SCANCODE_G, 'g', 'G'}, {SDL_SCANCODE_H, 'h', 'H'}, {SDL_SCANCODE_I, 'i', 'I'},
    {SDL_SCANCODE_J, 'j', 'J'}, {SDL_SCANCODE_K, 'k', 'K'}, {SDL_SCANCODE_L, 'l', 'L'},
    {SDL_SCANCODE_M, 'm', 'M'}, {SDL_SCANCODE_N, 'n', 'N'}, {SDL_SCANCODE_O, 'o', 'O'},
    {SDL_SCANCODE_P, 'p', 'P'}, {SDL_SCANCODE_Q, 'q', 'Q'}, {SDL_SCANCODE_R, 'r', 'R'},
    {SDL_SCANCODE_S, 's', 'S'}, {SDL_SCANCODE_T, 't', 'T'}, {SDL_SCANCODE_U, 'u', 'U'},
    {SDL_SCANCODE_V, 'v', 'V'}, {SDL_SCANCODE_W, 'w', 'W'}, {SDL_SCANCODE_X, 'x', 'X'},
    {SDL_SCANCODE_Y, 'y', 'Y'}, {SDL_SCANCODE_Z, 'z', 'Z'}, {SDL_SCANCODE_1, '1', '!'},
    {SDL_SCANCODE_2, '2', '@'}, {SDL_SCANCODE_3, '3', '#'}, {SDL_SCANCODE_4, '4', '$'},
    {SDL_SCANCODE_5, '5', '%'}, {SDL_SCANCODE_6, '6', '^'}, {SDL_SCANCODE_7, '7', '&'},
    {SDL_SCANCODE_8, '8', '*'}, {SDL_SCANCODE_9, '9', '('}, {SDL_SCANCODE_0, '0', ')'},
    {SDL_SCANCODE_SPACE, ' ', ' '}, {SDL_SCANCODE_MINUS, '-', '_'}, {SDL_SCANCODE_APOSTROPHE, '\'', '"'}
}};

bool isSaveGameTextInputCharacter(char character)
{
    for (const SaveGameKeyBinding &binding : SaveGameEditBindings)
    {
        if (character == binding.lower || character == binding.upper)
        {
            return true;
        }
    }

    return false;
}

void appendSaveGameTextInput(std::string &buffer, const std::string &textInput)
{
    static constexpr size_t MaximumSaveGameTextLength = 30;

    for (const char character : textInput)
    {
        if (buffer.size() >= MaximumSaveGameTextLength)
        {
            break;
        }

        if (isSaveGameTextInputCharacter(character))
        {
            buffer.push_back(character);
        }
    }
}

void resetSaveGameEditInputState(GameplayOverlayInteractionState &state)
{
    state.saveGameEditKeyLatches.fill(false);
    state.saveGameEditBackspaceLatch = false;
    state.saveGameEditEraseHeld = false;
    state.saveGameEditEraseNextRepeatTicks = 0;
}

bool eraseSaveGameEditCharacter(GameplayUiController::SaveGameScreenState &saveGameScreen)
{
    if (saveGameScreen.editBuffer.empty())
    {
        return false;
    }

    saveGameScreen.editBuffer.pop_back();
    saveGameScreen.errorText.clear();
    return true;
}

void updateSaveGameEraseRepeat(
    GameplayUiController::SaveGameScreenState &saveGameScreen,
    GameplayOverlayInteractionState &state,
    bool eraseHeld,
    uint16_t erasePressCount,
    uint64_t nowTicks)
{
    if (erasePressCount > 0)
    {
        for (uint16_t pressIndex = 0; pressIndex < erasePressCount; ++pressIndex)
        {
            if (!eraseSaveGameEditCharacter(saveGameScreen))
            {
                break;
            }
        }

        state.saveGameEditBackspaceLatch = eraseHeld;
        state.saveGameEditEraseHeld = eraseHeld && !saveGameScreen.editBuffer.empty();
        state.saveGameEditEraseNextRepeatTicks = state.saveGameEditEraseHeld
            ? nowTicks + SaveGameEraseInitialRepeatDelayMs
            : 0;
        return;
    }

    if (!eraseHeld)
    {
        state.saveGameEditBackspaceLatch = false;
        state.saveGameEditEraseHeld = false;
        state.saveGameEditEraseNextRepeatTicks = 0;
        return;
    }

    if (!state.saveGameEditBackspaceLatch)
    {
        const bool erased = eraseSaveGameEditCharacter(saveGameScreen);
        state.saveGameEditBackspaceLatch = true;
        state.saveGameEditEraseHeld = erased && !saveGameScreen.editBuffer.empty();
        state.saveGameEditEraseNextRepeatTicks = nowTicks + SaveGameEraseInitialRepeatDelayMs;
        return;
    }

    if (!state.saveGameEditEraseHeld)
    {
        return;
    }

    while (!saveGameScreen.editBuffer.empty() && nowTicks >= state.saveGameEditEraseNextRepeatTicks)
    {
        eraseSaveGameEditCharacter(saveGameScreen);
        state.saveGameEditEraseNextRepeatTicks += SaveGameEraseRepeatIntervalMs;
    }

    if (saveGameScreen.editBuffer.empty())
    {
        state.saveGameEditEraseHeld = false;
    }
}

bool commitSaveGameEditAndSave(
    GameplayScreenRuntime &view,
    GameplayUiController::SaveGameScreenState &saveGameScreen)
{
    if (saveGameScreen.editActive)
    {
        if (saveGameScreen.editSlotIndex >= saveGameScreen.slots.size())
        {
            return false;
        }

        if (saveGameNameConflictsWithExistingSlot(
                saveGameScreen,
                saveGameScreen.editBuffer,
                saveGameScreen.editSlotIndex))
        {
            saveGameScreen.errorText = Engine::tr(DuplicateSaveGameNameError);
            view.setStatusBarEvent(saveGameScreen.errorText);
            return false;
        }

        saveGameScreen.selectedIndex = saveGameScreen.editSlotIndex;
        saveGameScreen.slots[saveGameScreen.editSlotIndex].fileLabel =
            saveGameScreen.editBuffer.empty()
                ? "Empty"
                : saveGameScreen.editBuffer;
        saveGameScreen.editActive = false;
        saveGameScreen.editBuffer.clear();
        saveGameScreen.errorText.clear();
    }

    return view.trySaveToSelectedGameSlot();
}

void editJournalNotesSearch(GameplayUiController::JournalScreenState &journalScreen, const GameplayInputFrame &input)
{
    constexpr size_t MaxSearchLength = 32;
    const std::string before = journalScreen.notesSearch;

    Engine::Utf8::appendPrintable(journalScreen.notesSearch, input.textInput, MaxSearchLength);

    for (uint16_t count = input.scancodePressCount(SDL_SCANCODE_BACKSPACE); count > 0; --count)
    {
        if (!journalScreen.notesSearch.empty())
        {
            Engine::Utf8::popBack(journalScreen.notesSearch);
        }
    }

    if (input.scancodePressCount(SDL_SCANCODE_RETURN) > 0 || input.scancodePressCount(SDL_SCANCODE_KP_ENTER) > 0)
    {
        journalScreen.notesSearchActive = false;
    }

    if (journalScreen.notesSearch != before)
    {
        journalScreen.notesPage = 0;
        journalScreen.trainerPage = 0;
    }
}

// Personal journal map notes (Discord request, 2026-11-02): a right click on the map adds one there, or edits one of the
// player's own, and the typing goes into the note box under the map. Enter or a click away keeps the text (an empty
// note is removed), Escape drops the change (and a new note), Delete removes the personal note under the pointer or
// selected.
constexpr size_t MaxMapNoteLength = 96;

void finishJournalMapNoteEdit(GameplayScreenRuntime &view, GameplayUiController::JournalScreenState &journalScreen,
    bool keep)
{
    Party *pParty = view.party();
    const std::string mapFileName = gameplayJournalNormalizeMapFileName(view.currentMapFileName());
    const JournalMapNote *pNote =
        pParty != nullptr ? pParty->campaign().findJournalMapNote(mapFileName, journalScreen.mapNoteEditId) : nullptr;

    if (pNote != nullptr && pNote->personal)
    {
        std::string text = journalScreen.mapNoteEditText;

        while (!text.empty() && text.back() == ' ')
        {
            text.pop_back();
        }

        if ((keep && text.empty()) || (!keep && journalScreen.mapNoteEditNew))
        {
            pParty->campaign().removeJournalMapNote(mapFileName, journalScreen.mapNoteEditId);
            journalScreen.selectedMapNoteId = 0;
        }
        else if (keep)
        {
            JournalMapNote edited = *pNote;
            edited.text = text;
            pParty->campaign().setJournalMapNote(edited);
        }
    }

    journalScreen.mapNoteEditing = false;
    journalScreen.mapNoteEditId = 0;
    journalScreen.mapNoteEditText.clear();
    journalScreen.mapNoteEditNew = false;
}

void beginJournalMapNoteEdit(GameplayUiController::JournalScreenState &journalScreen, const JournalMapNote &note,
    bool isNew)
{
    journalScreen.mapNoteEditing = true;
    journalScreen.mapNoteEditId = note.id;
    journalScreen.mapNoteEditText = note.text;
    journalScreen.mapNoteEditNew = isNew;
    journalScreen.selectedMapNoteId = note.id;
    journalScreen.notesSearchActive = false;
}

void editJournalMapNote(GameplayScreenRuntime &view, GameplayUiController::JournalScreenState &journalScreen,
    const GameplayInputFrame &input)
{
    Engine::Utf8::appendPrintable(journalScreen.mapNoteEditText, input.textInput, MaxMapNoteLength);

    for (uint16_t count = input.scancodePressCount(SDL_SCANCODE_BACKSPACE); count > 0; --count)
    {
        if (!journalScreen.mapNoteEditText.empty())
        {
            Engine::Utf8::popBack(journalScreen.mapNoteEditText);
        }
    }

    if (input.scancodePressCount(SDL_SCANCODE_RETURN) > 0 || input.scancodePressCount(SDL_SCANCODE_KP_ENTER) > 0)
    {
        finishJournalMapNoteEdit(view, journalScreen, true);
    }
}

// A new personal note's id: one past the highest personal id on the map.
uint32_t nextPersonalJournalMapNoteId(const Party &party, const std::string &mapFileName)
{
    uint32_t id = PersonalJournalMapNoteIdBase;

    for (const JournalMapNote &note : party.campaign().journalMapNotes())
    {
        if (note.personal && note.mapFileName == mapFileName && note.id >= id)
        {
            id = note.id + 1;
        }
    }

    return id;
}

void appendDigitTextInput(std::string &buffer, const std::string &textInput, size_t maximumLength)
{
    for (const char character : textInput)
    {
        if (buffer.size() >= maximumLength)
        {
            break;
        }

        if (character >= '0' && character <= '9')
        {
            buffer.push_back(character);
        }
    }
}

struct HudPointerState
{
    float x = 0.0f;
    float y = 0.0f;
    bool leftButtonPressed = false;
};

// The pin under the pointer (a note or a known entrance, GameplayJournalMapPin), the nearest within reach; 0: none.
uint32_t findJournalMapNoteAtPointer(
    const std::vector<GameplayJournalMapPin> &pins,
    const GameplayUiController::JournalScreenState &journalScreen,
    const GameplayScreenRuntime::ResolvedHudLayoutElement &mapViewport,
    float pointerX,
    float pointerY,
    const GameplayMinimapState *pMinimapState = nullptr)
{
    const float hitRadius = std::max(8.0f, GameplayJournalMapPinLogicalSize * mapViewport.scale * 0.6f);
    const float hitRadiusSquared = hitRadius * hitRadius;
    uint32_t bestNoteId = 0;
    float bestDistanceSquared = hitRadiusSquared;

    for (const GameplayJournalMapPin &pin : pins)
    {
        const GameplayJournalMapPoint screenPoint = gameplayJournalWorldToScreen(
            static_cast<float>(pin.x),
            static_cast<float>(pin.y),
            mapViewport.x,
            mapViewport.y,
            mapViewport.width,
            mapViewport.height,
            journalScreen,
            pMinimapState);
        const float dx = pointerX - screenPoint.x;
        const float dy = pointerY - screenPoint.y;
        const float distanceSquared = dx * dx + dy * dy;

        if (distanceSquared <= bestDistanceSquared)
        {
            bestDistanceSquared = distanceSquared;
            bestNoteId = pin.id;
        }
    }

    return bestNoteId;
}

HudPointerState pointerStateFromInput(const GameplayInputFrame &input)
{
    return {
        input.pointerX,
        input.pointerY,
        input.leftMouseButton.held
    };
}

struct InventoryGridMetrics
{
    float x = 0.0f;
    float y = 0.0f;
    float cellWidth = 0.0f;
    float cellHeight = 0.0f;
    float scale = 1.0f;
};

struct InventoryItemScreenRect
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};

template <typename Target, typename ResolveTargetFn, typename ActivateTargetFn>
void handlePointerClickRelease(
    const HudPointerState &pointerState,
    bool &clickLatch,
    Target &pressedTarget,
    const Target &noneTarget,
    ResolveTargetFn resolveTargetFn,
    ActivateTargetFn activateTargetFn)
{
    if (pointerState.leftButtonPressed)
    {
        if (!clickLatch)
        {
            pressedTarget = resolveTargetFn(pointerState.x, pointerState.y);
            clickLatch = true;
        }
    }
    else if (clickLatch)
    {
        const Target currentTarget = resolveTargetFn(pointerState.x, pointerState.y);

        if (currentTarget == pressedTarget)
        {
            activateTargetFn(currentTarget);
        }

        clickLatch = false;
        pressedTarget = noneTarget;
    }
    else
    {
        pressedTarget = noneTarget;
    }
}

// A question that waits for a typed answer: GameApplication takes the typing, Enter and the keyboard's Escape. The
// Close button and a gamepad's Escape leave it here, as a phone whose on-screen keyboard was put away has neither key.
void handleInputPromptClose(GameplayScreenRuntime &view, const GameplayInputFrame &input)
{
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;

    if (input.pGamepadTargets != nullptr)
    {
        if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> rect =
                dialogueCloseButtonRect(view, screenWidth, screenHeight))
        {
            input.addGamepadTarget(rect->x, rect->y, rect->width, rect->height);
        }
    }

    const HudPointerState pointerState = {input.pointerX, input.pointerY, input.leftMouseButton.held};
    bool closeRequested = false;
    handlePointerClickRelease(
        pointerState,
        view.interactionState().dialogueClickLatch,
        view.interactionState().dialoguePressedTarget,
        GameplayDialoguePointerTarget{},
        [&view, screenWidth, screenHeight](float x, float y)
        {
            return dialogueCloseTargetAt(view, screenWidth, screenHeight, x, y);
        },
        [&closeRequested](const GameplayDialoguePointerTarget &target)
        {
            closeRequested = target.type == GameplayDialoguePointerTargetType::CloseButton;
        });

    const bool escapeHeld = input.keyboardState()[SDL_SCANCODE_ESCAPE];
    closeRequested = closeRequested || (escapeHeld && !view.interactionState().closeOverlayLatch);
    view.interactionState().closeOverlayLatch = escapeHeld;

    if (closeRequested)
    {
        view.handleDialogueCloseRequest();
        latchGameplayMenuEscape(view);
    }
}

std::optional<SDL_Scancode> firstNewlyPressedScancode(
    const bool *pKeyboardState,
    const std::array<uint8_t, SDL_SCANCODE_COUNT> &previousKeyboardState)
{
    if (pKeyboardState == nullptr)
    {
        return std::nullopt;
    }

    for (int scancode = 0; scancode < SDL_SCANCODE_COUNT; ++scancode)
    {
        if (pKeyboardState[scancode] && previousKeyboardState[scancode] == 0)
        {
            return static_cast<SDL_Scancode>(scancode);
        }
    }

    return std::nullopt;
}

enum class JournalShortcutView : uint8_t
{
    None = 0,
    Map,
    Story,
    Quests,
    Progress,
    Auras
};

float snappedHudFontScale(float scale)
{
    const float roundedScale = std::round(scale);

    if (std::abs(scale - roundedScale) <= HudFontIntegerSnapThreshold)
    {
        return std::max(1.0f, roundedScale);
    }

    return std::max(1.0f, scale);
}

GameplayMenuPointerTarget resolveMenuPointerTarget(
    GameplayScreenRuntime &view,
    int screenWidth,
    int screenHeight,
    const char *pLayoutId,
    GameplayMenuPointerTargetType type,
    float pointerX,
    float pointerY)
{
    const UiLayoutManager::LayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

    if (pLayout == nullptr)
    {
        return {};
    }

    const std::optional<GameplayResolvedHudLayoutElement> resolved =
        view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

    if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
    {
        return {};
    }

    GameplayMenuPointerTarget target = {};
    target.type = type;
    return target;
}

GameplaySaveLoadPointerTarget resolveSaveLoadPointerTarget(
    GameplayScreenRuntime &view,
    int screenWidth,
    int screenHeight,
    const char *pLayoutId,
    GameplaySaveLoadPointerTargetType type,
    float pointerX,
    float pointerY)
{
    const UiLayoutManager::LayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

    if (pLayout == nullptr)
    {
        return {};
    }

    const std::optional<GameplayResolvedHudLayoutElement> resolved =
        view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

    if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
    {
        return {};
    }

    GameplaySaveLoadPointerTarget target = {};
    target.type = type;
    return target;
}

uint32_t currentDialogueHostHouseId(const EventRuntimeState *pEventRuntimeState)
{
    return pEventRuntimeState != nullptr ? pEventRuntimeState->dialogueState.hostHouseId : 0;
}

InventoryGridMetrics computeInventoryGridMetrics(
    float x,
    float y,
    float width,
    float height,
    float scale,
    int columns,
    int rows)
{
    InventoryGridMetrics metrics = {};
    metrics.x = x;
    metrics.y = y;
    metrics.cellWidth = width / static_cast<float>(std::max(1, columns));
    metrics.cellHeight = height / static_cast<float>(std::max(1, rows));
    metrics.scale = scale;
    return metrics;
}

InventoryGridMetrics computeInventoryGridMetrics(
    float x,
    float y,
    float width,
    float height,
    float scale)
{
    return computeInventoryGridMetrics(x, y, width, height, scale, Character::InventoryWidth, Character::InventoryHeight);
}

InventoryItemScreenRect computeInventoryItemScreenRect(
    const InventoryGridMetrics &gridMetrics,
    const InventoryItem &item,
    float textureWidth,
    float textureHeight)
{
    const float slotSpanWidth = static_cast<float>(item.width) * gridMetrics.cellWidth;
    const float slotSpanHeight = static_cast<float>(item.height) * gridMetrics.cellHeight;
    const float offsetX = (slotSpanWidth - textureWidth) * 0.5f;
    const float offsetY = (slotSpanHeight - textureHeight) * 0.5f;

    InventoryItemScreenRect rect = {};
    rect.x = std::round(gridMetrics.x + static_cast<float>(item.gridX) * gridMetrics.cellWidth + offsetX);
    rect.y = std::round(gridMetrics.y + static_cast<float>(item.gridY) * gridMetrics.cellHeight + offsetY);
    rect.width = textureWidth;
    rect.height = textureHeight;
    return rect;
}

std::optional<std::pair<int, int>> computeHeldInventoryPlacement(
    const InventoryGridMetrics &gridMetrics,
    uint8_t itemWidthCells,
    uint8_t itemHeightCells,
    float itemWidthPixels,
    float itemHeightPixels,
    float drawX,
    float drawY)
{
    const float centerX = drawX + itemWidthPixels * 0.5f;
    const float centerY = drawY + itemHeightPixels * 0.5f;

    if (gridMetrics.cellWidth <= 0.0f || gridMetrics.cellHeight <= 0.0f)
    {
        return std::nullopt;
    }

    const int itemWidth = std::max<int>(1, itemWidthCells);
    const int itemHeight = std::max<int>(1, itemHeightCells);
    const float slotSpanWidth = static_cast<float>(itemWidth) * gridMetrics.cellWidth;
    const float slotSpanHeight = static_cast<float>(itemHeight) * gridMetrics.cellHeight;
    const int gridX = static_cast<int>(std::floor(
        (centerX - gridMetrics.x - slotSpanWidth * 0.5f + gridMetrics.cellWidth * 0.5f)
        / gridMetrics.cellWidth));
    const int gridY = static_cast<int>(std::floor(
        (centerY - gridMetrics.y - slotSpanHeight * 0.5f + gridMetrics.cellHeight * 0.5f)
        / gridMetrics.cellHeight));
    return std::pair<int, int>{gridX, gridY};
}

InventoryItem chestItemAsInventoryItem(const GameplayChestItemState &chestItem)
{
    InventoryItem item = chestItem.item;
    item.objectDescriptionId = item.objectDescriptionId != 0 ? item.objectDescriptionId : chestItem.itemId;
    item.quantity = chestItem.quantity;
    item.width = chestItem.width;
    item.height = chestItem.height;
    return item;
}

} // namespace

// Takes all gold, then (unless goldOnly) every item that fits somewhere in the party (largest first), each into a bag
// tagged for it as a ground pickup goes; the rest stays in the chest.
GameplayOverlayInputController::ChestTakeAllResult GameplayOverlayInputController::takeAllActiveChestItems(
    IGameplayWorldRuntime &worldRuntime,
    Party &party,
    const ItemTable *pItemTable,
    bool goldOnly)
{
    IGameplayWorldRuntime *pWorldRuntime = &worldRuntime;
    Party *pParty = &party;
    ChestTakeAllResult result = {};
    FoundGold &totalGold = result.gold;
    std::vector<std::pair<uint8_t, uint8_t>> leftBehindCells;
    const auto isLeftBehind =
        [&leftBehindCells](const GameplayChestItemState &item)
        {
            return std::find(leftBehindCells.begin(), leftBehindCells.end(), std::pair(item.gridX, item.gridY))
                != leftBehindCells.end();
        };
    const auto takeOrderKey =
        [](const GameplayChestItemState &item)
        {
            return std::tuple(!item.isGold, -int(item.width) * int(item.height), -int(item.height));
        };

    while (const GameplayChestViewState *pChestView = pWorldRuntime->activeChestView())
    {
        std::optional<size_t> nextIndex;

        for (size_t itemIndex = 0; itemIndex < pChestView->items.size(); ++itemIndex)
        {
            const GameplayChestItemState &candidate = pChestView->items[itemIndex];

            if (candidate.item.rulesetFields.lootFiltered || isLeftBehind(candidate)
                || (goldOnly && !candidate.isGold))
            {
                continue;
            }

            if (!nextIndex)
            {
                nextIndex = itemIndex;
                continue;
            }

            if (takeOrderKey(candidate) < takeOrderKey(pChestView->items[*nextIndex]))
            {
                nextIndex = itemIndex;
            }
        }

        if (!nextIndex)
        {
            break;
        }

        const GameplayChestItemState chestItem = pChestView->items[*nextIndex];
        std::optional<StoredPickup> stored;

        if (!chestItem.isGold
            && !(stored = storePickedUpItem(*pParty, chestItemAsInventoryItem(chestItem), pItemTable)))
        {
            leftBehindCells.emplace_back(chestItem.gridX, chestItem.gridY);
            continue;
        }

        GameplayChestItemState removedItem = {};

        if (!pWorldRuntime->takeActiveChestItem(*nextIndex, removedItem))
        {
            break;
        }

        if (removedItem.isGold)
        {
            const FoundGold foundGold = resolveFoundGold(removedItem.goldAmount, pWorldRuntime->eventRuntimeState(), pParty);
            creditFoundGold(
                *pParty,
                static_cast<int>(foundGold.partyAmount),
                GoldReason::LootChest,
                pWorldRuntime->eventRuntimeState());
            totalGold.amount += foundGold.amount;
            totalGold.followerShare += foundGold.followerShare;
            totalGold.partyAmount += foundGold.partyAmount;
            ++result.taken;
            continue;
        }

        ++result.taken;

        GAMEPLAY_DEBUG_TRACE(
            "item_received destination=inventory source=chest_take_all item_id="
            + std::to_string(removedItem.item.objectDescriptionId)
            + gameplayDebugTraceItemSummary(removedItem.item.objectDescriptionId, pItemTable)
            + " member_index=" + std::to_string(stored ? stored->memberIndex : 0));
    }

    result.leftBehind = !leftBehindCells.empty();
    return result;
}

void GameplayOverlayInputController::performHouseStockAction(
    GameplayScreenRuntime &view,
    const HouseEntry &houseEntry,
    HouseStockMode stockMode,
    size_t slotIndex,
    HouseStockAction action)
{
    if (view.party() == nullptr || view.itemTable() == nullptr || view.worldRuntime() == nullptr)
    {
        return;
    }

    std::string statusText;

    if (action == HouseStockAction::Reroll)
    {
        const bool rerolled = HouseServiceRuntime::tryRerollStock(
            *view.party(),
            *view.itemTable(),
            *view.standardItemEnchantTable(),
            *view.specialItemEnchantTable(),
            houseEntry,
            view.worldRuntime()->gameMinutes(),
            statusText);
        view.setStatusBarEvent(statusText);
        view.playSpeechReaction(
            view.partyReadOnly()->activeMemberIndex(),
            rerolled ? SpeechId::ShopItemBought : SpeechId::NotEnoughGold,
            true);
        return;
    }

    HouseServiceRuntime::ShopItemServiceResult serviceResult = HouseServiceRuntime::ShopItemServiceResult::None;

    if (action == HouseStockAction::Steal)
    {
        static thread_local std::mt19937 rng(std::random_device{}());
        HouseServiceRuntime::tryStealStockItem(
            *view.party(),
            *view.worldRuntime(),
            *view.itemTable(),
            *view.standardItemEnchantTable(),
            *view.specialItemEnchantTable(),
            houseEntry,
            view.worldRuntime()->gameMinutes(),
            stockMode,
            slotIndex,
            std::uniform_int_distribution<uint32_t>(0, 1000000u)(rng),
            std::uniform_int_distribution<uint32_t>(0, 1000000u)(rng),
            statusText,
            &serviceResult,
            effectiveReputationForView(view));
    }
    else
    {
        HouseServiceRuntime::tryBuyStockItem(
            *view.party(),
            *view.itemTable(),
            *view.standardItemEnchantTable(),
            *view.specialItemEnchantTable(),
            houseEntry,
            view.worldRuntime()->gameMinutes(),
            stockMode,
            slotIndex,
            statusText,
            &serviceResult,
            effectiveReputationForView(view));
    }

    if (!statusText.empty())
    {
        view.setStatusBarEvent(statusText);
    }

    const size_t activeMemberIndex = view.partyReadOnly()->activeMemberIndex();

    if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::Success
        || serviceResult == HouseServiceRuntime::ShopItemServiceResult::Stolen)
    {
        if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::Success)
        {
            view.markHouseShopTransactionPerformed(houseEntry.id);
        }

        view.playSpeechReaction(activeMemberIndex, SpeechId::ShopItemBought, true);
    }
    else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::TheftCaught)
    {
        view.playSpeechReaction(activeMemberIndex, SpeechId::WrongShop, true);
    }
    else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::NotEnoughGold)
    {
        view.playSpeechReaction(activeMemberIndex, SpeechId::NotEnoughGold, true);
    }
    else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::InventoryFull)
    {
        view.playSpeechReaction(activeMemberIndex, SpeechId::InventoryRoom, true);
    }
}

void GameplayOverlayInputController::takeAllActiveChestItems(GameplayScreenRuntime &view, bool goldOnly)
{
    IGameplayWorldRuntime *pWorldRuntime = view.worldRuntime();
    Party *pParty = view.party();

    if (pWorldRuntime == nullptr || pParty == nullptr || pWorldRuntime->activeChestView() == nullptr)
    {
        return;
    }

    const ChestTakeAllResult result = takeAllActiveChestItems(*pWorldRuntime, *pParty, view.itemTable(), goldOnly);
    std::string status = result.gold.amount > 0 ? foundGoldStatusText(result.gold) : std::string();

    if (result.leftBehind)
    {
        status += status.empty() ? Engine::tr("Inventory full.") : " " + Engine::tr("Inventory full.");
    }

    if (!status.empty())
    {
        view.setStatusBarEvent(status);
    }
}

bool GameplayOverlayInputController::handleRestOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::RestScreenState &restScreen = view.restScreenState();

    if (!restScreen.active)
    {
        view.interactionState().restClickLatch = false;
        view.interactionState().restPressedTarget = {};
        return false;
    }

    const auto finishOrCloseRestScreen =
        [&view, &restScreen]()
        {
            if (restScreen.mode != GameplayUiController::RestMode::None)
            {
                view.completeRestAction(true);
            }
            else
            {
                view.closeRestOverlay();
            }
        };
    const auto waitUntilDawnMinutes =
        [&view]() -> float
        {
            if (view.worldRuntime() == nullptr)
            {
                return 8.0f * 60.0f;
            }

            return minutesUntilNextDawn(view.worldRuntime()->gameMinutes());
        };

    if (pKeyboardState != nullptr && pKeyboardState[SDL_SCANCODE_ESCAPE])
    {
        if (!view.interactionState().closeOverlayLatch)
        {
            finishOrCloseRestScreen();
            latchGameplayMenuEscape(view);
            view.interactionState().closeOverlayLatch = true;
        }
    }
    else
    {
        view.interactionState().closeOverlayLatch = false;
    }

    if (!restScreen.active)
    {
        return true;
    }

    if (screenWidth <= 0 || screenHeight <= 0)
    {
        view.interactionState().restClickLatch = false;
        view.interactionState().restPressedTarget = {};
        return true;
    }

    addHudGamepadTargets(view, input,
        {"RestButton8Hours", "RestButtonUntilDawn", "RestButton1Hour", "RestButton5Minutes", "RestButtonExit"});
    const HudPointerState pointerState = pointerStateFromInput(input);
    const GameplayRestPointerTarget noneTarget = {};
    const auto resolveTarget =
        [&view, screenWidth, screenHeight](
            const std::string &layoutId,
            GameplayRestPointerTargetType targetType,
            float pointerX,
            float pointerY) -> GameplayRestPointerTarget
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return {};
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(layoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

            if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
            {
                return {};
            }

            return {targetType};
        };
    const auto findPointerTarget =
        [&resolveTarget](float pointerX, float pointerY) -> GameplayRestPointerTarget
        {
            static const std::pair<const char *, GameplayRestPointerTargetType> Targets[] = {
                {"RestButton8Hours", GameplayRestPointerTargetType::Rest8HoursButton},
                {"RestButtonUntilDawn", GameplayRestPointerTargetType::WaitUntilDawnButton},
                {"RestButton1Hour", GameplayRestPointerTargetType::Wait1HourButton},
                {"RestButton5Minutes", GameplayRestPointerTargetType::Wait5MinutesButton},
                {"RestButtonExit", GameplayRestPointerTargetType::ExitButton},
            };

            for (const auto &[layoutId, targetType] : Targets)
            {
                const GameplayRestPointerTarget target = resolveTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayRestPointerTargetType::None)
                {
                    return target;
                }
            }

            return {};
        };

    handlePointerClickRelease(
        pointerState,
        view.interactionState().restClickLatch,
        view.interactionState().restPressedTarget,
        noneTarget,
        findPointerTarget,
        [&view, &finishOrCloseRestScreen, &waitUntilDawnMinutes](const GameplayRestPointerTarget &target)
        {
            switch (target.type)
            {
            case GameplayRestPointerTargetType::Rest8HoursButton:
                view.startRestAction(GameplayUiController::RestMode::Heal, 8.0f * 60.0f);
                break;

            case GameplayRestPointerTargetType::WaitUntilDawnButton:
                view.startRestAction(GameplayUiController::RestMode::Wait, waitUntilDawnMinutes());
                break;

            case GameplayRestPointerTargetType::Wait1HourButton:
                view.startRestAction(GameplayUiController::RestMode::Wait, 60.0f);
                break;

            case GameplayRestPointerTargetType::Wait5MinutesButton:
                view.startRestAction(GameplayUiController::RestMode::Wait, 5.0f);
                break;

            case GameplayRestPointerTargetType::ExitButton:
                finishOrCloseRestScreen();
                break;

            case GameplayRestPointerTargetType::None:
            case GameplayRestPointerTargetType::OpenButton:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleMenuOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::MenuScreenState &menuScreen = view.menuScreenState();

    if (!menuScreen.active)
    {
        view.interactionState().menuToggleLatch = false;
        view.interactionState().menuClickLatch = false;
        view.interactionState().menuPressedTarget = {};
        return false;
    }

    const bool closePressed = pKeyboardState != nullptr && pKeyboardState[SDL_SCANCODE_ESCAPE];

    if (closePressed)
    {
        if (!view.interactionState().menuToggleLatch)
        {
            view.closeMenuOverlay();
            view.interactionState().menuToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().menuToggleLatch = false;
    }

    if (!menuScreen.active)
    {
        return true;
    }

    const HudPointerState menuPointerState = pointerStateFromInput(input);
    const GameplayMenuPointerTarget noneMenuTarget = {};
    const auto findMenuPointerTarget =
        [&view, screenWidth, screenHeight](float pointerX, float pointerY) -> GameplayMenuPointerTarget
        {
            GameplayMenuPointerTarget target = resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonNewGame",
                GameplayMenuPointerTargetType::NewGameButton,
                pointerX,
                pointerY);

            if (target.type != GameplayMenuPointerTargetType::None)
            {
                return target;
            }

            target = resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonSaveGame",
                GameplayMenuPointerTargetType::SaveGameButton,
                pointerX,
                pointerY);

            if (target.type != GameplayMenuPointerTargetType::None)
            {
                return target;
            }

            target = resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonLoadGame",
                GameplayMenuPointerTargetType::LoadGameButton,
                pointerX,
                pointerY);

            if (target.type != GameplayMenuPointerTargetType::None)
            {
                return target;
            }

            target = resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonControls",
                GameplayMenuPointerTargetType::ControlsButton,
                pointerX,
                pointerY);

            if (target.type != GameplayMenuPointerTargetType::None)
            {
                return target;
            }

            target = resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonQuit",
                GameplayMenuPointerTargetType::QuitButton,
                pointerX,
                pointerY);

            if (target.type != GameplayMenuPointerTargetType::None)
            {
                return target;
            }

            return resolveMenuPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "MenuButtonReturn",
                GameplayMenuPointerTargetType::ReturnButton,
                pointerX,
                pointerY);
        };

    handlePointerClickRelease(
        menuPointerState,
        view.interactionState().menuClickLatch,
        view.interactionState().menuPressedTarget,
        noneMenuTarget,
        findMenuPointerTarget,
        [&view, &menuScreen](const GameplayMenuPointerTarget &target)
        {
            switch (target.type)
            {
            case GameplayMenuPointerTargetType::NewGameButton:
                if (menuScreen.newGameConfirmationArmed)
                {
                    menuScreen.bottomBarTextUseWhite = false;

                    if (GameAudioSystem *pAudio = view.audioSystem())
                    {
                        pAudio->playCommonSound(SoundId::ClickIn, GameAudioSystem::PlaybackGroup::Ui);
                    }

                    view.requestOpenNewGameScreen();
                }
                else
                {
                    menuScreen.newGameConfirmationArmed = true;
                    menuScreen.quitConfirmationArmed = false;
                    menuScreen.bottomBarTextUseWhite = true;
                    menuScreen.bottomBarText = Engine::tr("Press New Game again to abandon current progress.");

                    if (GameAudioSystem *pAudio = view.audioSystem())
                    {
                        pAudio->playCommonSound(SoundId::Quest, GameAudioSystem::PlaybackGroup::Ui);
                    }
                }
                break;

            case GameplayMenuPointerTargetType::SaveGameButton:
                menuScreen.newGameConfirmationArmed = false;
                menuScreen.quitConfirmationArmed = false;
                menuScreen.bottomBarTextUseWhite = false;
                menuScreen.bottomBarText.clear();

                if (GameAudioSystem *pAudio = view.audioSystem())
                {
                    pAudio->playCommonSound(SoundId::ClickIn, GameAudioSystem::PlaybackGroup::Ui);
                }

                view.openSaveGameOverlay();
                break;

            case GameplayMenuPointerTargetType::LoadGameButton:
                menuScreen.newGameConfirmationArmed = false;
                menuScreen.quitConfirmationArmed = false;
                menuScreen.bottomBarTextUseWhite = false;
                menuScreen.bottomBarText.clear();

                if (GameAudioSystem *pAudio = view.audioSystem())
                {
                    pAudio->playCommonSound(SoundId::ClickIn, GameAudioSystem::PlaybackGroup::Ui);
                }

                view.requestOpenLoadGameScreen();
                break;

            case GameplayMenuPointerTargetType::ControlsButton:
                menuScreen.newGameConfirmationArmed = false;
                menuScreen.quitConfirmationArmed = false;
                menuScreen.bottomBarTextUseWhite = false;
                menuScreen.bottomBarText.clear();

                if (GameAudioSystem *pAudio = view.audioSystem())
                {
                    pAudio->playCommonSound(SoundId::ClickIn, GameAudioSystem::PlaybackGroup::Ui);
                }

                view.openControlsOverlay();
                break;

            case GameplayMenuPointerTargetType::QuitButton:
                if (menuScreen.quitConfirmationArmed)
                {
                    if (GameAudioSystem *pAudio = view.audioSystem())
                    {
                        pAudio->playCommonSound(SoundId::WoodDoorClosing, GameAudioSystem::PlaybackGroup::Ui);
                    }

                    SDL_Event event = {};
                    event.type = SDL_EVENT_QUIT;
                    SDL_PushEvent(&event);
                }
                else
                {
                    menuScreen.newGameConfirmationArmed = false;
                    menuScreen.quitConfirmationArmed = true;
                    menuScreen.bottomBarTextUseWhite = true;
                    menuScreen.bottomBarText = Engine::tr("Press Quit again to exit.");

                    if (GameAudioSystem *pAudio = view.audioSystem())
                    {
                        pAudio->playCommonSound(SoundId::Quest, GameAudioSystem::PlaybackGroup::Ui);
                    }
                }
                break;

            case GameplayMenuPointerTargetType::ReturnButton:
                menuScreen.newGameConfirmationArmed = false;
                menuScreen.quitConfirmationArmed = false;
                menuScreen.bottomBarTextUseWhite = false;
                menuScreen.bottomBarText.clear();
                view.closeMenuOverlay();
                break;

            case GameplayMenuPointerTargetType::None:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleControlsOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::ControlsScreenState &controlsScreen = view.controlsScreenState();

    if (!controlsScreen.active)
    {
        view.interactionState().controlsToggleLatch = false;
        view.interactionState().controlsClickLatch = false;
        view.interactionState().controlsPressedTarget = {};
        view.interactionState().controlsSliderDragActive = false;
        view.interactionState().controlsDraggedSlider = GameplayControlsPointerTargetType::None;
        return false;
    }

    const bool closePressed =
        pKeyboardState != nullptr && (pKeyboardState[SDL_SCANCODE_ESCAPE] || pKeyboardState[SDL_SCANCODE_RETURN]);

    if (closePressed)
    {
        if (!view.interactionState().controlsToggleLatch)
        {
            view.closeControlsOverlay();
            latchGameplayMenuEscape(view);
            view.interactionState().controlsToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().controlsToggleLatch = false;
    }

    if (!controlsScreen.active)
    {
        return true;
    }

    const HudPointerState pointerState = pointerStateFromInput(input);
    const GameplayControlsPointerTarget noneTarget = {};
    const auto resolveTarget =
        [&view, screenWidth, screenHeight](
            const char *pLayoutId,
            GameplayControlsPointerTargetType type,
            float pointerX,
            float pointerY) -> GameplayControlsPointerTarget
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

            if (pLayout == nullptr)
            {
                return {};
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

            if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
            {
                return {};
            }

            GameplayControlsPointerTarget target = {};
            target.type = type;

            if (type == GameplayControlsPointerTargetType::SoundTrack
                || type == GameplayControlsPointerTargetType::MusicTrack
                || type == GameplayControlsPointerTargetType::VoiceTrack)
            {
                const float trackWidth = std::max(1.0f, resolved->width);
                const float t = std::clamp((pointerX - resolved->x) / trackWidth, 0.0f, 1.0f);
                target.sliderValue = std::clamp(static_cast<int>(std::lround(t * 9.0f)), 0, 9);
            }

            return target;
        };
    const auto findPointerTarget =
        [&resolveTarget](float pointerX, float pointerY) -> GameplayControlsPointerTarget
        {
            static const std::pair<const char *, GameplayControlsPointerTargetType> Targets[] = {
                {"ControlsConfigureKeyboardButton", GameplayControlsPointerTargetType::ConfigureKeyboardButton},
                {"ControlsVideoOptionsButton", GameplayControlsPointerTargetType::VideoOptionsButton},
                {"ControlsTurnRate16Button", GameplayControlsPointerTargetType::TurnRate16Button},
                {"ControlsTurnRate32Button", GameplayControlsPointerTargetType::TurnRate32Button},
                {"ControlsTurnRateSmoothButton", GameplayControlsPointerTargetType::TurnRateSmoothButton},
                {"ControlsWalkSoundButton", GameplayControlsPointerTargetType::WalkSoundButton},
                {"ControlsShowHitsButton", GameplayControlsPointerTargetType::ShowHitsButton},
                {"ControlsAlwaysRunButton", GameplayControlsPointerTargetType::AlwaysRunButton},
                {"ControlsFlipOnExitButton", GameplayControlsPointerTargetType::FlipOnExitButton},
                {"ControlsSoundLeftButton", GameplayControlsPointerTargetType::SoundLeftButton},
                {"ControlsSoundRightButton", GameplayControlsPointerTargetType::SoundRightButton},
                {"ControlsMusicLeftButton", GameplayControlsPointerTargetType::MusicLeftButton},
                {"ControlsMusicRightButton", GameplayControlsPointerTargetType::MusicRightButton},
                {"ControlsVoiceLeftButton", GameplayControlsPointerTargetType::VoiceLeftButton},
                {"ControlsVoiceRightButton", GameplayControlsPointerTargetType::VoiceRightButton},
                {"ControlsReturnButton", GameplayControlsPointerTargetType::ReturnButton},
            };

            for (const auto &[layoutId, targetType] : Targets)
            {
                const GameplayControlsPointerTarget target = resolveTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayControlsPointerTargetType::None)
                {
                    return target;
                }
            }

            return {};
        };
    const auto findSliderPressTarget =
        [&resolveTarget](float pointerX, float pointerY) -> GameplayControlsPointerTarget
        {
            static const std::pair<const char *, GameplayControlsPointerTargetType> Sliders[] = {
                {"ControlsSoundKnobLane", GameplayControlsPointerTargetType::SoundTrack},
                {"ControlsMusicKnobLane", GameplayControlsPointerTargetType::MusicTrack},
                {"ControlsVoiceKnobLane", GameplayControlsPointerTargetType::VoiceTrack},
            };

            for (const auto &[layoutId, targetType] : Sliders)
            {
                const GameplayControlsPointerTarget target = resolveTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayControlsPointerTargetType::None)
                {
                    return target;
                }
            }

            return {};
        };
    const auto applySliderValue =
        [&view](GameplayControlsPointerTargetType type, int sliderValue) -> bool
        {
            GameSettings &settings = view.mutableSettings();
            const int clampedValue = std::clamp(sliderValue, 0, 9);
            int *pSettingValue = nullptr;
            std::optional<GameAudioSystem::PlaybackGroup> previewGroup;

            switch (type)
            {
            case GameplayControlsPointerTargetType::SoundTrack:
                pSettingValue = &settings.soundVolume;
                previewGroup = GameAudioSystem::PlaybackGroup::Ui;
                break;

            case GameplayControlsPointerTargetType::MusicTrack:
                pSettingValue = &settings.musicVolume;
                previewGroup = GameAudioSystem::PlaybackGroup::Music;
                break;

            case GameplayControlsPointerTargetType::VoiceTrack:
                pSettingValue = &settings.voiceVolume;
                previewGroup = GameAudioSystem::PlaybackGroup::Speech;
                break;

            default:
                break;
            }

            if (pSettingValue == nullptr || *pSettingValue == clampedValue)
            {
                return false;
            }

            *pSettingValue = clampedValue;
            view.commitSettingsChange();

            if (previewGroup && view.audioSystem() != nullptr)
            {
                view.audioSystem()->playCommonSound(SoundId::Church, *previewGroup);
            }

            return true;
        };
    const auto updateDraggedSlider =
        [&view, screenWidth, screenHeight, &applySliderValue](GameplayControlsPointerTargetType type, float pointerX)
        {
            const char *pLayoutId = nullptr;

            switch (type)
            {
            case GameplayControlsPointerTargetType::SoundTrack:
                pLayoutId = "ControlsSoundKnobLane";
                break;

            case GameplayControlsPointerTargetType::MusicTrack:
                pLayoutId = "ControlsMusicKnobLane";
                break;

            case GameplayControlsPointerTargetType::VoiceTrack:
                pLayoutId = "ControlsVoiceKnobLane";
                break;

            default:
                return;
            }

            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

            if (pLayout == nullptr)
            {
                return;
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

            if (!resolved)
            {
                return;
            }

            const float trackWidth = std::max(1.0f, resolved->width);
            const float t = std::clamp((pointerX - resolved->x) / trackWidth, 0.0f, 1.0f);
            const int sliderValue = std::clamp(static_cast<int>(std::lround(t * 9.0f)), 0, 9);
            (void)applySliderValue(type, sliderValue);
        };

    if (pointerState.leftButtonPressed)
    {
        if (!view.interactionState().controlsSliderDragActive)
        {
            const GameplayControlsPointerTarget sliderTarget = findSliderPressTarget(pointerState.x, pointerState.y);

            if (sliderTarget.type == GameplayControlsPointerTargetType::SoundTrack
                || sliderTarget.type == GameplayControlsPointerTargetType::MusicTrack
                || sliderTarget.type == GameplayControlsPointerTargetType::VoiceTrack)
            {
                view.interactionState().controlsSliderDragActive = true;
                view.interactionState().controlsDraggedSlider = sliderTarget.type;
                view.interactionState().controlsClickLatch = false;
                view.interactionState().controlsPressedTarget = {};
                (void)applySliderValue(sliderTarget.type, sliderTarget.sliderValue);
                return true;
            }
        }
        else
        {
            updateDraggedSlider(view.interactionState().controlsDraggedSlider, pointerState.x);
            return true;
        }
    }
    else if (view.interactionState().controlsSliderDragActive)
    {
        view.interactionState().controlsSliderDragActive = false;
        view.interactionState().controlsDraggedSlider = GameplayControlsPointerTargetType::None;
        view.interactionState().controlsClickLatch = false;
        view.interactionState().controlsPressedTarget = {};
        return true;
    }

    handlePointerClickRelease(
        pointerState,
        view.interactionState().controlsClickLatch,
        view.interactionState().controlsPressedTarget,
        noneTarget,
        findPointerTarget,
        [&view, &applySliderValue](const GameplayControlsPointerTarget &target)
        {
            GameSettings &settings = view.mutableSettings();

            switch (target.type)
            {
            case GameplayControlsPointerTargetType::ConfigureKeyboardButton:
                view.openKeyboardOverlay();
                break;

            case GameplayControlsPointerTargetType::VideoOptionsButton:
                view.openVideoOptionsOverlay();
                break;

            case GameplayControlsPointerTargetType::TurnRate16Button:
                settings.turnRate = TurnRateMode::X16;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::TurnRate32Button:
                settings.turnRate = TurnRateMode::X32;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::TurnRateSmoothButton:
                settings.turnRate = TurnRateMode::Smooth;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::WalkSoundButton:
                settings.walksound = !settings.walksound;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::ShowHitsButton:
                settings.showHits = !settings.showHits;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::AlwaysRunButton:
                settings.alwaysRun = !settings.alwaysRun;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::FlipOnExitButton:
                settings.flipOnExit = !settings.flipOnExit;
                view.commitSettingsChange();
                break;

            case GameplayControlsPointerTargetType::SoundLeftButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::SoundTrack, settings.soundVolume - 1);
                break;

            case GameplayControlsPointerTargetType::SoundRightButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::SoundTrack, settings.soundVolume + 1);
                break;

            case GameplayControlsPointerTargetType::MusicLeftButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::MusicTrack, settings.musicVolume - 1);
                break;

            case GameplayControlsPointerTargetType::MusicRightButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::MusicTrack, settings.musicVolume + 1);
                break;

            case GameplayControlsPointerTargetType::VoiceLeftButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::VoiceTrack, settings.voiceVolume - 1);
                break;

            case GameplayControlsPointerTargetType::VoiceRightButton:
                (void)applySliderValue(GameplayControlsPointerTargetType::VoiceTrack, settings.voiceVolume + 1);
                break;

            case GameplayControlsPointerTargetType::ReturnButton:
                view.closeControlsOverlay();
                break;

            case GameplayControlsPointerTargetType::SoundTrack:
            case GameplayControlsPointerTargetType::MusicTrack:
            case GameplayControlsPointerTargetType::VoiceTrack:
            case GameplayControlsPointerTargetType::None:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleKeyboardOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::KeyboardScreenState &keyboardScreen = view.keyboardScreenState();

    if (!keyboardScreen.active)
    {
        view.interactionState().keyboardToggleLatch = false;
        view.interactionState().keyboardClickLatch = false;
        view.interactionState().keyboardPressedTarget = {};
        return false;
    }

    const bool closePressed = pKeyboardState != nullptr && pKeyboardState[SDL_SCANCODE_ESCAPE];

    if (closePressed)
    {
        if (!view.interactionState().keyboardToggleLatch)
        {
            view.closeKeyboardOverlayToControls();
            latchControlsEscape(view);
            view.interactionState().keyboardToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().keyboardToggleLatch = false;
    }

    if (!keyboardScreen.active)
    {
        return true;
    }

    if (keyboardScreen.waitingForBinding)
    {
        if (input.mouseWheelDelta != 0.0f)
        {
            view.mutableSettings().keyboard.setBinding(
                keyboardScreen.pendingAction,
                mouseWheelInputBinding(input.mouseWheelDelta));
            keyboardScreen.waitingForBinding = false;
            view.commitSettingsChange();
            return true;
        }

        const std::optional<SDL_Scancode> reboundScancode =
            firstNewlyPressedScancode(pKeyboardState, view.previousKeyboardState());

        if (reboundScancode.has_value())
        {
            view.mutableSettings().keyboard.setBinding(keyboardScreen.pendingAction, *reboundScancode);
            keyboardScreen.waitingForBinding = false;
            view.commitSettingsChange();
            return true;
        }

        if (input.leftMouseButton.pressed)
        {
            view.mutableSettings().keyboard.setBinding(
                keyboardScreen.pendingAction,
                mouseButtonInputBinding(SDL_BUTTON_LEFT));
            keyboardScreen.waitingForBinding = false;
            view.commitSettingsChange();
            return true;
        }
    }

    const HudPointerState pointerState = pointerStateFromInput(input);
    const GameplayKeyboardPointerTarget noneTarget = {};
    const auto resolveLayoutTarget =
        [&view, screenWidth, screenHeight](
            const char *pLayoutId,
            GameplayKeyboardPointerTargetType type,
            float pointerX,
            float pointerY) -> GameplayKeyboardPointerTarget
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

            if (pLayout == nullptr)
            {
                return {};
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

            if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
            {
                return {};
            }

            GameplayKeyboardPointerTarget target = {};
            target.type = type;
            return target;
        };
    const auto resolveBindingRowTarget =
        [&view, &keyboardScreen, screenWidth, screenHeight](float pointerX, float pointerY) -> GameplayKeyboardPointerTarget
        {
            const std::optional<KeyboardScreenLayout> keyboardLayout =
                resolveKeyboardScreenLayout(view, screenWidth, screenHeight);

            if (!keyboardLayout)
            {
                return {};
            }

            for (const KeyboardBindingDefinition &definition : keyboardBindingDefinitions())
            {
                if (definition.page != keyboardScreen.page)
                {
                    continue;
                }

                const float rowX = keyboardLayout->labelColumnX(definition.column);
                const float rowY = keyboardLayout->rowY(definition.row);

                if (pointerX < rowX
                    || pointerX >= rowX + keyboardLayout->rowWidth(definition.column)
                    || pointerY < rowY
                    || pointerY >= rowY + keyboardLayout->rowHeight)
                {
                    continue;
                }

                GameplayKeyboardPointerTarget target = {};
                target.type = GameplayKeyboardPointerTargetType::BindingRow;
                target.action = definition.action;
                return target;
            }

            return {};
        };
    const auto findPointerTarget =
        [&resolveLayoutTarget, &resolveBindingRowTarget](float pointerX, float pointerY) -> GameplayKeyboardPointerTarget
        {
            if (const GameplayKeyboardPointerTarget bindingTarget = resolveBindingRowTarget(pointerX, pointerY);
                bindingTarget.type != GameplayKeyboardPointerTargetType::None)
            {
                return bindingTarget;
            }

            static const std::pair<const char *, GameplayKeyboardPointerTargetType> Targets[] = {
                {"KeyboardPage1Button", GameplayKeyboardPointerTargetType::Page1Button},
                {"KeyboardPage2Button", GameplayKeyboardPointerTargetType::Page2Button},
                {"KeyboardDefaultButton", GameplayKeyboardPointerTargetType::DefaultButton},
                {"KeyboardBackButton", GameplayKeyboardPointerTargetType::BackButton},
                {"KeyboardReturnButton", GameplayKeyboardPointerTargetType::ReturnButton},
            };

            for (const auto &[layoutId, targetType] : Targets)
            {
                const GameplayKeyboardPointerTarget target =
                    resolveLayoutTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayKeyboardPointerTargetType::None)
                {
                    return target;
                }
            }

            return {};
        };

    handlePointerClickRelease(
        pointerState,
        view.interactionState().keyboardClickLatch,
        view.interactionState().keyboardPressedTarget,
        noneTarget,
        findPointerTarget,
        [&view, &keyboardScreen](const GameplayKeyboardPointerTarget &target)
        {
            switch (target.type)
            {
            case GameplayKeyboardPointerTargetType::BindingRow:
                keyboardScreen.waitingForBinding = true;
                keyboardScreen.pendingAction = target.action;
                break;

            case GameplayKeyboardPointerTargetType::Page1Button:
                keyboardScreen.page = KeyboardBindingPage::Page1;
                keyboardScreen.waitingForBinding = false;
                break;

            case GameplayKeyboardPointerTargetType::Page2Button:
                keyboardScreen.page = KeyboardBindingPage::Page2;
                keyboardScreen.waitingForBinding = false;
                break;

            case GameplayKeyboardPointerTargetType::DefaultButton:
                view.mutableSettings().keyboard.restoreDefaults(view.mutableSettings().controlScheme);
                keyboardScreen.waitingForBinding = false;
                view.commitSettingsChange();
                break;

            case GameplayKeyboardPointerTargetType::BackButton:
                view.closeKeyboardOverlayToControls();
                break;

            case GameplayKeyboardPointerTargetType::ReturnButton:
                view.closeKeyboardOverlayToMenu();
                break;

            case GameplayKeyboardPointerTargetType::None:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleVideoOptionsOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::VideoOptionsScreenState &videoOptionsScreen = view.videoOptionsScreenState();

    if (!videoOptionsScreen.active)
    {
        view.interactionState().videoOptionsToggleLatch = false;
        view.interactionState().videoOptionsClickLatch = false;
        view.interactionState().videoOptionsPressedTarget = {};
        return false;
    }

    const bool closePressed =
        pKeyboardState != nullptr && (pKeyboardState[SDL_SCANCODE_ESCAPE] || pKeyboardState[SDL_SCANCODE_RETURN]);

    if (closePressed)
    {
        if (!view.interactionState().videoOptionsToggleLatch)
        {
            view.closeVideoOptionsOverlay();
            latchControlsEscape(view);
            view.interactionState().videoOptionsToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().videoOptionsToggleLatch = false;
    }

    if (!videoOptionsScreen.active)
    {
        return true;
    }

    const HudPointerState pointerState = pointerStateFromInput(input);
    const GameplayVideoOptionsPointerTarget noneTarget = {};
    const auto resolveTarget =
        [&view, screenWidth, screenHeight](
            const char *pLayoutId,
            GameplayVideoOptionsPointerTargetType type,
            float pointerX,
            float pointerY) -> GameplayVideoOptionsPointerTarget
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(pLayoutId);

            if (pLayout == nullptr)
            {
                return {};
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, pLayout->width, pLayout->height);

            if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
            {
                return {};
            }

            GameplayVideoOptionsPointerTarget target = {};
            target.type = type;
            return target;
        };
    const auto findPointerTarget =
        [&resolveTarget](float pointerX, float pointerY) -> GameplayVideoOptionsPointerTarget
        {
            static const std::pair<const char *, GameplayVideoOptionsPointerTargetType> Targets[] = {
                {"VideoOptionsBloodSplatsButton", GameplayVideoOptionsPointerTargetType::BloodSplatsButton},
                {"VideoOptionsColoredLightsButton", GameplayVideoOptionsPointerTargetType::ColoredLightsButton},
                {"VideoOptionsTintingButton", GameplayVideoOptionsPointerTargetType::TintingButton},
                {"VideoOptionsCinematicButton", GameplayVideoOptionsPointerTargetType::CinematicButton},
                {"VideoOptionsCinematicStrengthTrack", GameplayVideoOptionsPointerTargetType::CinematicStrengthTrack},
                {"VideoOptionsReturnButton", GameplayVideoOptionsPointerTargetType::ReturnButton},
            };

            for (const auto &[layoutId, targetType] : Targets)
            {
                const GameplayVideoOptionsPointerTarget target = resolveTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayVideoOptionsPointerTargetType::None)
                {
                    return target;
                }
            }

            return {};
        };

    // Dragging remains attached to the track even when the pointer leaves its bounds.
    if (pointerState.leftButtonPressed)
    {
        if (!view.interactionState().videoOptionsClickLatch)
        {
            const GameplayVideoOptionsPointerTarget target = findPointerTarget(pointerState.x, pointerState.y);
            if (target.type == GameplayVideoOptionsPointerTargetType::CinematicStrengthTrack)
            {
                view.interactionState().videoOptionsClickLatch = true;
                view.interactionState().videoOptionsPressedTarget = target;
            }
        }
        if (view.interactionState().videoOptionsPressedTarget.type
            == GameplayVideoOptionsPointerTargetType::CinematicStrengthTrack)
        {
            const auto *pLayout = view.findHudLayoutElement("VideoOptionsCinematicStrengthTrack");
            const auto track = view.resolveHudLayoutElement(pLayout->id, screenWidth, screenHeight,
                pLayout->width, pLayout->height);
            if (track && track->width > 0.0f)
            {
                const int strength = std::clamp(int(std::lround(
                    100.0f * (pointerState.x - track->x) / track->width)), 0, 100);
                GameSettings &settings = view.mutableSettings();
                if (settings.cinematicStrength != strength)
                {
                    settings.cinematicStrength = strength;
                    view.commitSettingsChange();
                }
            }
            return true;
        }
    }

    handlePointerClickRelease(
        pointerState,
        view.interactionState().videoOptionsClickLatch,
        view.interactionState().videoOptionsPressedTarget,
        noneTarget,
        findPointerTarget,
        [&view](const GameplayVideoOptionsPointerTarget &target)
        {
            GameSettings &settings = view.mutableSettings();

            switch (target.type)
            {
            case GameplayVideoOptionsPointerTargetType::BloodSplatsButton:
                settings.bloodSplats = !settings.bloodSplats;
                view.commitSettingsChange();
                break;

            case GameplayVideoOptionsPointerTargetType::ColoredLightsButton:
                settings.coloredLights = !settings.coloredLights;
                view.commitSettingsChange();
                break;

            case GameplayVideoOptionsPointerTargetType::TintingButton:
                settings.tinting = !settings.tinting;
                view.commitSettingsChange();
                break;

            case GameplayVideoOptionsPointerTargetType::CinematicButton:
                settings.cinematicGrading = !settings.cinematicGrading;
                view.commitSettingsChange();
                break;

            case GameplayVideoOptionsPointerTargetType::CinematicStrengthTrack:
                break;

            case GameplayVideoOptionsPointerTargetType::ReturnButton:
                view.closeVideoOptionsOverlay();
                break;

            case GameplayVideoOptionsPointerTargetType::None:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleSaveGameOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::SaveGameScreenState &saveGameScreen = view.saveGameScreenState();

    if (!saveGameScreen.active)
    {
        view.interactionState().saveGameToggleLatch = false;
        view.interactionState().saveGameClickLatch = false;
        view.interactionState().saveGamePressedTarget = {};
        resetSaveGameEditInputState(view.interactionState());
        return false;
    }

    const bool escapePressed =
        pKeyboardState != nullptr
        && pKeyboardState[SDL_SCANCODE_ESCAPE];
    // A phone's on-screen keyboard sends Enter's press and release between two frames: its press counts as well.
    const bool commitPressed =
        pKeyboardState != nullptr
        && saveGameScreen.editActive
        && (pKeyboardState[SDL_SCANCODE_RETURN] || input.scancodePressCount(SDL_SCANCODE_RETURN) > 0);

    if (escapePressed)
    {
        if (!view.interactionState().saveGameToggleLatch)
        {
            view.closeSaveGameOverlay();
            latchGameplayMenuEscape(view);
            view.interactionState().saveGameToggleLatch = true;
        }
    }
    else if (commitPressed)
    {
        if (!view.interactionState().saveGameToggleLatch)
        {
            commitSaveGameEditAndSave(view, saveGameScreen);
            resetSaveGameEditInputState(view.interactionState());
            view.interactionState().saveGameToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().saveGameToggleLatch = false;
    }

    if (!saveGameScreen.active)
    {
        return true;
    }

    if (saveGameScreen.editActive && pKeyboardState != nullptr)
    {
        const std::string textBeforeAppend = saveGameScreen.editBuffer;
        appendSaveGameTextInput(saveGameScreen.editBuffer, input.textInput);

        if (saveGameScreen.editBuffer != textBeforeAppend)
        {
            saveGameScreen.errorText.clear();
        }

        const bool shiftPressed =
            pKeyboardState[SDL_SCANCODE_LSHIFT] || pKeyboardState[SDL_SCANCODE_RSHIFT];

        for (size_t bindingIndex = 0; bindingIndex < SaveGameEditBindings.size(); ++bindingIndex)
        {
            const SaveGameKeyBinding &binding = SaveGameEditBindings[bindingIndex];
            const bool pressed = pKeyboardState[binding.scancode];

            if (pressed)
            {
                if (input.textInput.empty()
                    && !view.interactionState().saveGameEditKeyLatches[bindingIndex]
                    && saveGameScreen.editBuffer.size() < 30)
                {
                    saveGameScreen.editBuffer.push_back(shiftPressed ? binding.upper : binding.lower);
                    saveGameScreen.errorText.clear();
                    view.interactionState().saveGameEditKeyLatches[bindingIndex] = true;
                }
            }
            else
            {
                view.interactionState().saveGameEditKeyLatches[bindingIndex] = false;
            }
        }

        updateSaveGameEraseRepeat(
            saveGameScreen,
            view.interactionState(),
            pKeyboardState[SDL_SCANCODE_BACKSPACE] || pKeyboardState[SDL_SCANCODE_DELETE],
            input.scancodePressCount(SDL_SCANCODE_BACKSPACE)
                + input.scancodePressCount(SDL_SCANCODE_DELETE),
            SDL_GetTicks());
    }
    else
    {
        resetSaveGameEditInputState(view.interactionState());
    }

    const HudPointerState savePointerState = pointerStateFromInput(input);
    const GameplaySaveLoadPointerTarget noneSaveTarget = {};
    const auto findSavePointerTarget =
        [&view, screenWidth, screenHeight](float pointerX, float pointerY) -> GameplaySaveLoadPointerTarget
        {
            for (size_t row = 0; row < SaveLoadVisibleSlotCount; ++row)
            {
                const std::string layoutId = "SaveGameSlotRow" + std::to_string(row);
                GameplaySaveLoadPointerTarget target = resolveSaveLoadPointerTarget(
                    view,
                    screenWidth,
                    screenHeight,
                    layoutId.c_str(),
                    GameplaySaveLoadPointerTargetType::Slot,
                    pointerX,
                    pointerY);

                if (target.type != GameplaySaveLoadPointerTargetType::None)
                {
                    target.slotIndex = row;
                    return target;
                }
            }

            GameplaySaveLoadPointerTarget target = resolveSaveLoadPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "SaveGameScrollUpButton",
                GameplaySaveLoadPointerTargetType::ScrollUpButton,
                pointerX,
                pointerY);

            if (target.type != GameplaySaveLoadPointerTargetType::None)
            {
                return target;
            }

            target = resolveSaveLoadPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "SaveGameScrollDownButton",
                GameplaySaveLoadPointerTargetType::ScrollDownButton,
                pointerX,
                pointerY);

            if (target.type != GameplaySaveLoadPointerTargetType::None)
            {
                return target;
            }

            target = resolveSaveLoadPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "SaveGameConfirmButton",
                GameplaySaveLoadPointerTargetType::ConfirmButton,
                pointerX,
                pointerY);

            if (target.type != GameplaySaveLoadPointerTargetType::None)
            {
                return target;
            }

            return resolveSaveLoadPointerTarget(
                view,
                screenWidth,
                screenHeight,
                "SaveGameCancelButton",
                GameplaySaveLoadPointerTargetType::CancelButton,
                pointerX,
                pointerY);
        };

    handlePointerClickRelease(
        savePointerState,
        view.interactionState().saveGameClickLatch,
        view.interactionState().saveGamePressedTarget,
        noneSaveTarget,
        findSavePointerTarget,
        [&view, &saveGameScreen](const GameplaySaveLoadPointerTarget &target)
        {
            switch (target.type)
            {
            case GameplaySaveLoadPointerTargetType::Slot:
                if (!saveGameScreen.slots.empty())
                {
                    const size_t slotIndex = std::min(target.slotIndex, saveGameScreen.slots.size() - 1);

                    if (saveGameScreen.editActive && saveGameScreen.editSlotIndex != slotIndex)
                    {
                        saveGameScreen.editActive = false;
                        saveGameScreen.editBuffer.clear();
                        saveGameScreen.errorText.clear();
                        resetSaveGameEditInputState(view.interactionState());
                    }

                    saveGameScreen.selectedIndex = slotIndex;
                    saveGameScreen.errorText.clear();
                    const uint64_t nowTicks = SDL_GetTicks();

                    if (view.interactionState().lastSaveGameClickedSlotIndex == slotIndex
                        && nowTicks - view.interactionState().lastSaveGameSlotClickTicks <= SaveGameDoubleClickWindowMs)
                    {
                        saveGameScreen.editActive = true;
                        saveGameScreen.editSlotIndex = slotIndex;
                        saveGameScreen.editBuffer =
                            saveGameScreen.slots[slotIndex].fileLabel == "Empty"
                                ? std::string()
                                : saveGameScreen.slots[slotIndex].fileLabel;
                        saveGameScreen.errorText.clear();
                        resetSaveGameEditInputState(view.interactionState());
                    }

                    view.interactionState().lastSaveGameSlotClickTicks = nowTicks;
                    view.interactionState().lastSaveGameClickedSlotIndex = slotIndex;
                }
                break;

            case GameplaySaveLoadPointerTargetType::ScrollUpButton:
            case GameplaySaveLoadPointerTargetType::ScrollDownButton:
                break;

            case GameplaySaveLoadPointerTargetType::ConfirmButton:
                commitSaveGameEditAndSave(view, saveGameScreen);
                break;

            case GameplaySaveLoadPointerTargetType::CancelButton:
                view.closeSaveGameOverlay();
                break;

            case GameplaySaveLoadPointerTargetType::None:
                break;
            }
        });

    return true;
}

bool GameplayOverlayInputController::handleJournalOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input,
    bool canToggleJournal,
    bool mapShortcutPressed,
    bool storyShortcutPressed,
    bool questsShortcutPressed,
    bool progressShortcutPressed,
    bool zoomInPressed,
    bool zoomOutPressed,
    float mouseWheelDelta)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    GameplayUiController::JournalScreenState &journalScreen = view.journalScreenState();
    GameplayMinimapState journalMinimapState = {};
    const bool hasJournalMinimapState = view.tryGetGameplayMinimapState(journalMinimapState);
    const GameplayMinimapState *pJournalMinimapState = hasJournalMinimapState
        ? &journalMinimapState
        : nullptr;
    JournalShortcutView requestedJournalView = JournalShortcutView::None;
    // MAW's Open Auras key: the aura panel in the Journal's frame.
    const bool aurasShortcutPressed = !GameplayUiController::journalSearchActive(journalScreen)
        && input.action(KeyboardAction::OpenAuras).held && journalHasAuraPanel(view);

    // A gamepad's D-pad: the zoom buttons, the tabs and Close down the right-hand column.
    if (journalScreen.active && journalScreen.view != GameplayUiController::JournalView::Auras)
    {
        if (journalScreen.view == GameplayUiController::JournalView::Map)
        {
            addHudGamepadTargets(view, input, {"JournalMapZoomInButton", "JournalMapZoomOutButton"});
        }

        if (journalHasProgressTab(view))
        {
            addHudGamepadTargets(view, input,
                {"JournalTabs5Map", "JournalTabs5Quests", "JournalTabs5Story", "JournalTabs5Notes",
                    "JournalTabs5Progress"});
        }
        else
        {
            addHudGamepadTargets(view, input,
                {"JournalMainViewMap", "JournalMainViewQuests", "JournalMainViewStory", "JournalMainViewNotes"});
        }

        addHudGamepadTargets(view, input, {"JournalCloseButton"});
    }

    if (mapShortcutPressed)
    {
        requestedJournalView = JournalShortcutView::Map;
    }
    else if (storyShortcutPressed)
    {
        requestedJournalView = JournalShortcutView::Story;
    }
    else if (questsShortcutPressed)
    {
        requestedJournalView = JournalShortcutView::Quests;
    }
    else if (progressShortcutPressed)
    {
        requestedJournalView = JournalShortcutView::Progress;
    }
    else if (aurasShortcutPressed)
    {
        requestedJournalView = JournalShortcutView::Auras;
    }

    if (requestedJournalView != JournalShortcutView::None)
    {
        if (!view.interactionState().journalToggleLatch)
        {
            const auto activateJournalView =
                [&view, &journalScreen](JournalShortcutView targetView)
                {
                    if (!journalScreen.active)
                    {
                        view.openJournalOverlay();
                    }

                    switch (targetView)
                    {
                    case JournalShortcutView::Map:
                        journalScreen.view = GameplayUiController::JournalView::Map;
                        break;

                    case JournalShortcutView::Story:
                        journalScreen.view = GameplayUiController::JournalView::Story;
                        journalScreen.mapDragActive = false;
                        break;

                    case JournalShortcutView::Quests:
                        journalScreen.view = GameplayUiController::JournalView::Quests;
                        journalScreen.mapDragActive = false;
                        break;

                    case JournalShortcutView::Progress:
                        journalScreen.view = GameplayUiController::JournalView::Progress;
                        journalScreen.progress.reset();
                        journalScreen.mapDragActive = false;
                        break;

                    case JournalShortcutView::Auras:
                        openJournalAuraPanel(view);
                        break;

                    case JournalShortcutView::None:
                        break;
                    }
                };

            const auto currentJournalView =
                [&journalScreen]() -> JournalShortcutView
                {
                    if (!journalScreen.active)
                    {
                        return JournalShortcutView::None;
                    }

                    switch (journalScreen.view)
                    {
                    case GameplayUiController::JournalView::Map:
                        return JournalShortcutView::Map;

                    case GameplayUiController::JournalView::Story:
                        return JournalShortcutView::Story;

                    case GameplayUiController::JournalView::Notes:
                        return JournalShortcutView::None;

                    case GameplayUiController::JournalView::Progress:
                        return JournalShortcutView::Progress;

                    case GameplayUiController::JournalView::Auras:
                        return JournalShortcutView::Auras;

                    case GameplayUiController::JournalView::Quests:
                        return JournalShortcutView::Quests;
                    }

                    return JournalShortcutView::None;
                };

            if (journalScreen.active && requestedJournalView == JournalShortcutView::Map)
            {
                view.closeJournalOverlay();
            }
            else if (journalScreen.active
                && currentJournalView() == requestedJournalView
                && requestedJournalView != JournalShortcutView::Map)
            {
                view.closeJournalOverlay();
            }
            else if (canToggleJournal || journalScreen.active)
            {
                activateJournalView(requestedJournalView);
            }

            view.interactionState().journalToggleLatch = true;
        }
    }
    else
    {
        view.interactionState().journalToggleLatch = false;
    }

    // A note being written is kept when the journal closes or leaves the map.
    if (journalScreen.mapNoteEditing
        && (!journalScreen.active || journalScreen.view != GameplayUiController::JournalView::Map))
    {
        finishJournalMapNoteEdit(view, journalScreen, true);
    }

    if (!journalScreen.active || journalScreen.view != GameplayUiController::JournalView::Quests)
    {
        finishJournalQuestNote(view, journalScreen);
        journalScreen.quests.searchActive = false;
        journalScreen.quests.drag = GameplayUiController::JournalQuestPageState::Drag::None;
    }

    if (!journalScreen.active)
    {
        view.interactionState().journalClickLatch = false;
        view.interactionState().journalPressedTarget = {};
        view.interactionState().journalMapKeyZoomLatch = false;
        journalScreen.hoveredMapNoteId = 0;
        journalScreen.mapCursorWorldValid = false;
        return false;
    }

    const auto zoomMap = [&view, &journalScreen, pJournalMinimapState](int delta)
    {
        const IGameplayWorldRuntime *pWorld = view.worldRuntime();
        journalScreen.mapZoomStep =
            journalMapZoomStep(journalScreen.mapZoomStep, delta, pWorld != nullptr && pWorld->isIndoorMap());
        clampGameplayJournalMapState(journalScreen, pJournalMinimapState);
        journalScreen.cachedMapValid = false;
    };

    const auto adjustPage =
        [&journalScreen](int delta)
        {
            if (journalScreen.view == GameplayUiController::JournalView::Story)
            {
                if (delta < 0 && journalScreen.storyPage > 0)
                {
                    --journalScreen.storyPage;
                }
                else if (delta > 0)
                {
                    ++journalScreen.storyPage;
                }
            }
            else if (journalTrainersShown(journalScreen))
            {
                turnJournalTrainerPage(journalScreen, delta);
            }
            else if (journalScreen.view == GameplayUiController::JournalView::Notes)
            {
                if (delta < 0 && journalScreen.notesPage > 0)
                {
                    --journalScreen.notesPage;
                }
                else if (delta > 0)
                {
                    ++journalScreen.notesPage;
                }
            }
        };

    if (journalScreen.view == GameplayUiController::JournalView::Map)
    {
        if ((zoomInPressed || zoomOutPressed) && !view.interactionState().journalMapKeyZoomLatch)
        {
            zoomMap(zoomInPressed ? 1 : -1);
            view.interactionState().journalMapKeyZoomLatch = true;
        }
        else if (!zoomInPressed && !zoomOutPressed)
        {
            view.interactionState().journalMapKeyZoomLatch = false;
        }

        if (mouseWheelDelta != 0.0f)
        {
            zoomMap(mouseWheelDelta > 0.0f ? 1 : -1);
        }
    }
    else
    {
        view.interactionState().journalMapKeyZoomLatch = false;
    }

    if (pKeyboardState != nullptr && pKeyboardState[SDL_SCANCODE_ESCAPE])
    {
        if (!view.interactionState().closeOverlayLatch)
        {
            // Escape first drops the map note being written or leaves the search field, then closes the journal.
            if (journalScreen.mapNoteEditing)
            {
                finishJournalMapNoteEdit(view, journalScreen, false);
            }
            else if (journalScreen.view == GameplayUiController::JournalView::Quests
                && escapeJournalQuests(journalScreen))
            {
                // The quest page folded its map up, or left its search or note.
            }
            else if (GameplayUiController::journalSearchActive(journalScreen))
            {
                journalScreen.notesSearchActive = false;
            }
            else if (journalScreen.view == GameplayUiController::JournalView::Auras && journalScreen.auraMoveMenuOpen)
            {
                journalScreen.auraMoveMenuOpen = false;
            }
            else if (journalTrainerMapShown(journalScreen))
            {
                // A trainer's map returns to the list where it was.
                journalScreen.trainerShown.reset();
                journalScreen.mapDragActive = false;
            }
            else
            {
                view.closeJournalOverlay();
                latchGameplayMenuEscape(view);
            }

            view.interactionState().closeOverlayLatch = true;
        }
    }
    else
    {
        view.interactionState().closeOverlayLatch = false;
    }

    if (!journalScreen.active)
    {
        return true;
    }

    if (journalScreen.mapNoteEditing)
    {
        editJournalMapNote(view, journalScreen, input);
    }
    else if (journalScreen.view != GameplayUiController::JournalView::Quests
        && GameplayUiController::journalSearchActive(journalScreen))
    {
        editJournalNotesSearch(journalScreen, input);
    }

    if (screenWidth <= 0 || screenHeight <= 0)
    {
        view.interactionState().journalClickLatch = false;
        view.interactionState().journalPressedTarget = {};
        return true;
    }

    const HudPointerState journalPointerState = pointerStateFromInput(input);
    const GameplayJournalPointerTarget noneJournalTarget = {};
    const Party *pJournalParty = view.partyReadOnly();
    const std::string normalizedCurrentMapFileName =
        gameplayJournalNormalizeMapFileName(view.currentMapFileName());
    // The Map view's pins: the campaign's notes on this map and the entrances the party knows here.
    const std::vector<GameplayJournalMapPin> journalMapPins =
        journalScreen.view == GameplayUiController::JournalView::Map
        ? gameplayJournalMapPins(pJournalParty != nullptr ? &pJournalParty->campaign() : nullptr,
            normalizedCurrentMapFileName, view.knownMapEntrances(), view.settingsSnapshot().entranceMarkers)
        : std::vector<GameplayJournalMapPin>();

    const auto resolveJournalTarget =
        [&view, screenWidth, screenHeight](
            const std::string &layoutId,
            GameplayJournalPointerTargetType targetType,
            float pointerX,
            float pointerY) -> GameplayJournalPointerTarget
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(layoutId);

            if (pLayout == nullptr)
            {
                return {};
            }

            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                view.resolveHudLayoutElement(
                    layoutId,
                    screenWidth,
                    screenHeight,
                    pLayout->width,
                    pLayout->height);

            if (!resolved || !view.isPointerInsideResolvedElement(*resolved, pointerX, pointerY))
            {
                return {};
            }

            return {targetType};
        };

    const auto resolveTrainerPage =
        [&view, screenWidth, screenHeight]() -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement("JournalTrainerPage");
            return pLayout != nullptr
                ? view.resolveHudLayoutElement("JournalTrainerPage", screenWidth, screenHeight, pLayout->width,
                    pLayout->height)
                : std::nullopt;
        };

    const auto resolveQuestPage =
        [&view, screenWidth, screenHeight]() -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement("JournalQuestPage");
            return pLayout != nullptr
                ? view.resolveHudLayoutElement("JournalQuestPage", screenWidth, screenHeight, pLayout->width,
                    pLayout->height)
                : std::nullopt;
        };

    const auto findJournalPointerTarget =
        [
            &view,
            &resolveQuestPage,
            &resolveTrainerPage,
            &journalScreen,
            &resolveJournalTarget,
            screenWidth,
            screenHeight,
            &journalMapPins,
            pJournalMinimapState
        ](float pointerX, float pointerY) -> GameplayJournalPointerTarget
        {
            static const std::pair<const char *, GameplayJournalPointerTargetType> FourTabs[] = {
                {"JournalMainViewMap", GameplayJournalPointerTargetType::MainMapView},
                {"JournalMainViewQuests", GameplayJournalPointerTargetType::MainQuestsView},
                {"JournalMainViewStory", GameplayJournalPointerTargetType::MainStoryView},
                {"JournalMainViewNotes", GameplayJournalPointerTargetType::MainNotesView},
                {"JournalCloseButton", GameplayJournalPointerTargetType::CloseButton},
            };
            // MAW's journal: five shorter tabs, the fifth Progress.
            static const std::pair<const char *, GameplayJournalPointerTargetType> FiveTabs[] = {
                {"JournalTabs5Map", GameplayJournalPointerTargetType::MainMapView},
                {"JournalTabs5Quests", GameplayJournalPointerTargetType::MainQuestsView},
                {"JournalTabs5Story", GameplayJournalPointerTargetType::MainStoryView},
                {"JournalTabs5Notes", GameplayJournalPointerTargetType::MainNotesView},
                {"JournalTabs5Progress", GameplayJournalPointerTargetType::MainProgressView},
                {"JournalCloseButton", GameplayJournalPointerTargetType::CloseButton},
            };
            const bool progressTab = journalHasProgressTab(view);

            // The aura panel: its own rail and Close in place of the tabs.
            if (journalScreen.view == GameplayUiController::JournalView::Auras)
            {
                const GameplayScreenRuntime::HudLayoutElement *pPage = view.findHudLayoutElement("JournalAuraPage");
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = pPage != nullptr
                    ? view.resolveHudLayoutElement("JournalAuraPage", screenWidth, screenHeight, pPage->width,
                        pPage->height)
                    : std::nullopt;
                const JournalAuraTarget target =
                    page ? journalAuraTargetAt(view, journalScreen, *page, pointerX, pointerY) : JournalAuraTarget{};

                if (target.kind != JournalAuraTargetKind::None)
                {
                    return {GameplayJournalPointerTargetType::AuraPanel, packJournalAuraTarget(target)};
                }

                return resolveJournalTarget(
                    "JournalCloseButton", GameplayJournalPointerTargetType::CloseButton, pointerX, pointerY);
            }

            static const std::pair<const char *, GameplayJournalPointerTargetType> MapTargets[] = {
                {"JournalMapZoomInButton", GameplayJournalPointerTargetType::MapZoomInButton},
                {"JournalMapZoomOutButton", GameplayJournalPointerTargetType::MapZoomOutButton},
            };
            static const std::pair<const char *, GameplayJournalPointerTargetType> PageTargets[] = {
                {"JournalPrevPageButton", GameplayJournalPointerTargetType::PrevPageButton},
                {"JournalNextPageButton", GameplayJournalPointerTargetType::NextPageButton},
            };
            static const std::pair<const char *, GameplayJournalPointerTargetType> NotesTargets[] = {
                {"JournalNotesPotionButton", GameplayJournalPointerTargetType::NotesPotionButton},
                {"JournalNotesFountainButton", GameplayJournalPointerTargetType::NotesFountainButton},
                {"JournalNotesObeliskButton", GameplayJournalPointerTargetType::NotesObeliskButton},
                {"JournalNotesSeerButton", GameplayJournalPointerTargetType::NotesSeerButton},
                {"JournalNotesMiscButton", GameplayJournalPointerTargetType::NotesMiscButton},
                {"JournalNotesTrainerButton", GameplayJournalPointerTargetType::NotesTrainerButton},
                {"JournalNotesArcomageButton", GameplayJournalPointerTargetType::NotesArcomageButton},
                {"JournalNotesSearch", GameplayJournalPointerTargetType::NotesSearchField},
            };

            for (const auto &[layoutId, targetType] : progressTab ? std::span<const std::pair<const char *, GameplayJournalPointerTargetType>>(FiveTabs)
                     : std::span<const std::pair<const char *, GameplayJournalPointerTargetType>>(FourTabs))
            {
                const GameplayJournalPointerTarget target =
                    resolveJournalTarget(layoutId, targetType, pointerX, pointerY);

                if (target.type != GameplayJournalPointerTargetType::None)
                {
                    return target;
                }
            }

            if (journalScreen.view == GameplayUiController::JournalView::Quests)
            {
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveQuestPage();
                const JournalQuestTarget target =
                    page ? journalQuestTargetAt(view, journalScreen, *page, pointerX, pointerY) : JournalQuestTarget{};

                if (target.kind == JournalQuestTargetKind::None)
                {
                    return {};
                }

                return {GameplayJournalPointerTargetType::QuestPage, packJournalQuestTarget(target)};
            }

            if (journalOwnerTabsShown(journalScreen))
            {
                if (const auto page = resolveTrainerPage())
                    if (const uint32_t continent = journalOwnerTargetAt(view, *page, pointerX, pointerY))
                        return {GameplayJournalPointerTargetType::JournalContinent, continent};
            }

            if (journalScreen.view == GameplayUiController::JournalView::Progress)
            {
                const GameplayScreenRuntime::HudLayoutElement *pPage = view.findHudLayoutElement("JournalProgressPage");
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = pPage != nullptr
                    ? view.resolveHudLayoutElement("JournalProgressPage", screenWidth, screenHeight, pPage->width,
                        pPage->height)
                    : std::nullopt;

                if (!page)
                {
                    return {};
                }

                const JournalProgressTarget target =
                    journalProgressTargetAt(view, journalScreen, *page, pointerX, pointerY);

                switch (target.kind)
                {
                    case JournalProgressTargetKind::Continent:
                        return {GameplayJournalPointerTargetType::ProgressContinent, uint32_t(target.index)};
                    case JournalProgressTargetKind::Filter:
                        return {GameplayJournalPointerTargetType::ProgressFilter, uint32_t(target.index)};
                    case JournalProgressTargetKind::Map:
                        return {GameplayJournalPointerTargetType::ProgressMap, uint32_t(target.index)};
                    case JournalProgressTargetKind::Guide:
                        return {GameplayJournalPointerTargetType::ProgressGuide, 0};
                    case JournalProgressTargetKind::AllContinents:
                        return {GameplayJournalPointerTargetType::ProgressAllContinents, 0};
                    case JournalProgressTargetKind::ScrollBar:
                        return {GameplayJournalPointerTargetType::ProgressScrollBar, 0};
                    case JournalProgressTargetKind::None:
                        break;
                }

                return {};
            }

            if (journalScreen.view == GameplayUiController::JournalView::Map)
            {
                const GameplayScreenRuntime::HudLayoutElement *pMapLayout =
                    view.findHudLayoutElement("JournalMapViewport");

                if (pMapLayout != nullptr)
                {
                    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapViewport =
                        view.resolveHudLayoutElement(
                            "JournalMapViewport",
                            screenWidth,
                            screenHeight,
                            pMapLayout->width,
                            pMapLayout->height);

                    if (mapViewport && view.isPointerInsideResolvedElement(*mapViewport, pointerX, pointerY))
                    {
                        const uint32_t noteId = findJournalMapNoteAtPointer(
                            journalMapPins,
                            journalScreen,
                            *mapViewport,
                            pointerX,
                            pointerY,
                            pJournalMinimapState);

                        if (noteId != 0)
                        {
                            return {GameplayJournalPointerTargetType::MapNote, noteId};
                        }
                    }
                }

                for (const auto &[layoutId, targetType] : MapTargets)
                {
                    const GameplayJournalPointerTarget target =
                        resolveJournalTarget(layoutId, targetType, pointerX, pointerY);

                    if (target.type != GameplayJournalPointerTargetType::None)
                    {
                        return target;
                    }
                }
            }
            else
            {
                // The Trainers notes' finder: its own targets, and on a trainer's map the zoom buttons for Previous
                // and Next.
                if (journalTrainersShown(journalScreen))
                {
                    if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveTrainerPage())
                    {
                        const JournalTrainerTarget target =
                            journalTrainerTargetAt(view, journalScreen, *page, pointerX, pointerY);

                        if (target.kind != JournalTrainerTargetKind::None)
                        {
                            return {GameplayJournalPointerTargetType::TrainerFinder, packJournalTrainerTarget(target)};
                        }
                    }
                }

                const bool trainerMap = journalTrainerMapShown(journalScreen);

                for (const auto &[layoutId, targetType] : trainerMap
                         ? std::span<const std::pair<const char *, GameplayJournalPointerTargetType>>(MapTargets)
                         : std::span<const std::pair<const char *, GameplayJournalPointerTargetType>>(PageTargets))
                {
                    const GameplayJournalPointerTarget target =
                        resolveJournalTarget(layoutId, targetType, pointerX, pointerY);

                    if (target.type != GameplayJournalPointerTargetType::None)
                    {
                        return target;
                    }
                }

                if (journalScreen.view == GameplayUiController::JournalView::Notes)
                {
                    for (const auto &[layoutId, targetType] : NotesTargets)
                    {
                        // The finder has its own search field.
                        if (targetType == GameplayJournalPointerTargetType::NotesSearchField
                            && journalTrainersShown(journalScreen))
                        {
                            continue;
                        }

                        const GameplayJournalPointerTarget target =
                            resolveJournalTarget(layoutId, targetType, pointerX, pointerY);

                        if (target.type != GameplayJournalPointerTargetType::None)
                        {
                            return target;
                        }
                    }
                }
            }

            return {};
        };

    const auto resolveJournalViewport =
        [&view, screenWidth, screenHeight]() -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement("JournalMapViewport");

            if (pLayout == nullptr)
            {
                return std::nullopt;
            }

            return view.resolveHudLayoutElement(
                "JournalMapViewport",
                screenWidth,
                screenHeight,
                pLayout->width,
                pLayout->height);
        };

    if (journalScreen.view == GameplayUiController::JournalView::Map)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapViewport = resolveJournalViewport();

        if (mapViewport
            && view.isPointerInsideResolvedElement(*mapViewport, journalPointerState.x, journalPointerState.y))
        {
            const GameplayJournalMapPoint cursorWorld = gameplayJournalScreenToWorld(
                journalPointerState.x,
                journalPointerState.y,
                mapViewport->x,
                mapViewport->y,
                mapViewport->width,
                mapViewport->height,
                journalScreen,
                pJournalMinimapState);

            journalScreen.mapCursorWorldX = cursorWorld.x;
            journalScreen.mapCursorWorldY = cursorWorld.y;
            journalScreen.mapCursorWorldValid = true;
            journalScreen.hoveredMapNoteId = findJournalMapNoteAtPointer(
                journalMapPins,
                journalScreen,
                *mapViewport,
                journalPointerState.x,
                journalPointerState.y,
                pJournalMinimapState);
        }
        else
        {
            journalScreen.mapCursorWorldValid = false;
            journalScreen.hoveredMapNoteId = 0;
        }
    }
    else
    {
        journalScreen.mapCursorWorldValid = false;
        journalScreen.hoveredMapNoteId = 0;
    }

    // The Progress tab: the map under the pointer shows its details, and the wheel scrolls the list.
    if (journalScreen.view == GameplayUiController::JournalView::Progress)
    {
        const GameplayJournalPointerTarget hovered =
            findJournalPointerTarget(journalPointerState.x, journalPointerState.y);
        const std::vector<const RulesetProgressMap *> maps = journalProgressMaps(journalScreen);
        journalScreen.progressHoveredMap =
            hovered.type == GameplayJournalPointerTargetType::ProgressMap && hovered.noteId < maps.size()
                ? maps[hovered.noteId]->fileName : std::string();
        const size_t maxScroll = maps.size() > JournalProgressVisibleRows ? maps.size() - JournalProgressVisibleRows : 0;

        if (mouseWheelDelta > 0.0f)
        {
            journalScreen.progressScroll = journalScreen.progressScroll > 3 ? journalScreen.progressScroll - 3 : 0;
        }
        else if (mouseWheelDelta < 0.0f)
        {
            journalScreen.progressScroll = std::min(journalScreen.progressScroll + 3, maxScroll);
        }
    }

    // The aura panel: the wheel scrolls its list.
    if (journalScreen.view == GameplayUiController::JournalView::Auras)
    {
        scrollJournalAuras(view, journalScreen, mouseWheelDelta);
    }

    // The quest page: its keys, and the wheel on the leaf or the map under the pointer.
    if (journalScreen.view == GameplayUiController::JournalView::Quests)
    {
        if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveQuestPage())
        {
            handleJournalQuestKeys(view, journalScreen, *page, input);

            if (mouseWheelDelta != 0.0f)
            {
                scrollJournalQuests(
                    view, journalScreen, *page, journalPointerState.x, journalPointerState.y, mouseWheelDelta);
            }
        }
    }

    // The trainer finder: the wheel turns the list's pages, or zooms a trainer's map as on the Map view.
    if (journalTrainersShown(journalScreen) && mouseWheelDelta != 0.0f)
    {
        if (journalTrainerMapShown(journalScreen))
        {
            zoomJournalTrainerMap(journalScreen, mouseWheelDelta > 0.0f ? 1 : -1);
        }
        else
        {
            turnJournalTrainerPage(journalScreen, mouseWheelDelta > 0.0f ? -1 : 1);
        }
    }

    const auto activateJournalTarget =
        [&view, &journalScreen, &adjustPage, &resolveTrainerPage, &resolveQuestPage, &zoomMap](
            const GameplayJournalPointerTarget &target)
        {
            switch (target.type)
            {
            case GameplayJournalPointerTargetType::QuestPage:
                if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveQuestPage())
                {
                    activateJournalQuestTarget(view, journalScreen, *page, unpackJournalQuestTarget(target.noteId));
                }

                break;

            case GameplayJournalPointerTargetType::TrainerFinder:
                if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveTrainerPage())
                {
                    activateJournalTrainerTarget(
                        view, journalScreen, *page, unpackJournalTrainerTarget(target.noteId));
                }

                break;

            case GameplayJournalPointerTargetType::AuraPanel:
                activateJournalAuraTarget(view, journalScreen, unpackJournalAuraTarget(target.noteId));
                break;

            case GameplayJournalPointerTargetType::MainMapView:
                journalScreen.view = GameplayUiController::JournalView::Map;
                break;

            case GameplayJournalPointerTargetType::MainQuestsView:
                journalScreen.view = GameplayUiController::JournalView::Quests;
                journalScreen.mapDragActive = false;
                break;

            case GameplayJournalPointerTargetType::MainStoryView:
                journalScreen.view = GameplayUiController::JournalView::Story;
                journalScreen.mapDragActive = false;
                break;

            case GameplayJournalPointerTargetType::MainNotesView:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.mapDragActive = false;
                break;

            case GameplayJournalPointerTargetType::MainProgressView:
                // Built afresh each time the tab opens.
                journalScreen.view = GameplayUiController::JournalView::Progress;
                journalScreen.progress.reset();
                journalScreen.progressScroll = 0;
                journalScreen.mapDragActive = false;
                break;

            case GameplayJournalPointerTargetType::JournalContinent:
                journalScreen.notesContinent = target.noteId;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::ProgressContinent:
                journalScreen.progressContinent = target.noteId;
                journalScreen.progressAllContinents = false;
                journalScreen.progressSelectedMap.clear();
                journalScreen.progressScroll = 0;
                break;

            case GameplayJournalPointerTargetType::ProgressAllContinents:
                journalScreen.progressAllContinents = !journalScreen.progressAllContinents;
                journalScreen.progressScroll = 0;
                break;

            case GameplayJournalPointerTargetType::ProgressFilter:
                journalScreen.progressFilter = uint8_t(target.noteId);
                journalScreen.progressScroll = 0;
                break;

            case GameplayJournalPointerTargetType::ProgressGuide:
                if (!view.rulesetGuideUrl().empty())
                {
                    SDL_OpenURL(view.rulesetGuideUrl().c_str());
                }

                break;

            case GameplayJournalPointerTargetType::ProgressMap:
            {
                const std::vector<const RulesetProgressMap *> maps = journalProgressMaps(journalScreen);

                if (target.noteId < maps.size())
                {
                    journalScreen.progressSelectedMap = maps[target.noteId]->fileName;
                }

                break;
            }

            case GameplayJournalPointerTargetType::ProgressScrollBar:
                // Dragged from the press, not activated on release.
                break;

            case GameplayJournalPointerTargetType::PrevPageButton:
                adjustPage(-1);
                break;

            case GameplayJournalPointerTargetType::NextPageButton:
                adjustPage(1);
                break;

            case GameplayJournalPointerTargetType::NotesPotionButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Potion;
                journalScreen.notesContinent = 0;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesFountainButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Fountain;
                journalScreen.notesContinent = 0;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesObeliskButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Obelisk;
                journalScreen.notesContinent = 0;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesSeerButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Seer;
                journalScreen.notesContinent = 0;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesMiscButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Misc;
                journalScreen.notesContinent = 0;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesTrainerButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Trainer;
                journalScreen.notesPage = 0;
                openJournalTrainers(view, journalScreen);
                break;

            case GameplayJournalPointerTargetType::NotesArcomageButton:
                journalScreen.view = GameplayUiController::JournalView::Notes;
                journalScreen.notesCategory = GameplayUiController::JournalNotesCategory::Arcomage;
                journalScreen.notesPage = 0;
                break;

            case GameplayJournalPointerTargetType::NotesSearchField:
                journalScreen.notesSearchActive = true;
                break;

            case GameplayJournalPointerTargetType::MapZoomInButton:
            case GameplayJournalPointerTargetType::MapZoomOutButton:
            {
                const int delta = target.type == GameplayJournalPointerTargetType::MapZoomInButton ? 1 : -1;
                if (journalTrainerMapShown(journalScreen))
                {
                    zoomJournalTrainerMap(journalScreen, delta);
                    break;
                }

                journalScreen.view = GameplayUiController::JournalView::Map;

                if (view.worldRuntime() != nullptr)
                {
                    journalScreen.mapCenterX = view.worldRuntime()->partyX();
                    journalScreen.mapCenterY = view.worldRuntime()->partyY();
                }

                zoomMap(delta);
                break;
            }

            case GameplayJournalPointerTargetType::MapNote:
                journalScreen.view = GameplayUiController::JournalView::Map;
                journalScreen.selectedMapNoteId = target.noteId;
                journalScreen.hoveredMapNoteId = target.noteId;
                break;

            case GameplayJournalPointerTargetType::CloseButton:
                view.closeJournalOverlay();
                break;

            case GameplayJournalPointerTargetType::None:
                break;
            }
        };

    const auto isImmediateJournalMapTarget =
        [](const GameplayJournalPointerTarget &target) -> bool
        {
            switch (target.type)
            {
            case GameplayJournalPointerTargetType::MapZoomInButton:
            case GameplayJournalPointerTargetType::MapZoomOutButton:
                return true;

            case GameplayJournalPointerTargetType::None:
            case GameplayJournalPointerTargetType::MainMapView:
            case GameplayJournalPointerTargetType::MainQuestsView:
            case GameplayJournalPointerTargetType::MainStoryView:
            case GameplayJournalPointerTargetType::MainNotesView:
            case GameplayJournalPointerTargetType::PrevPageButton:
            case GameplayJournalPointerTargetType::NextPageButton:
            case GameplayJournalPointerTargetType::NotesPotionButton:
            case GameplayJournalPointerTargetType::NotesFountainButton:
            case GameplayJournalPointerTargetType::NotesObeliskButton:
            case GameplayJournalPointerTargetType::NotesSeerButton:
            case GameplayJournalPointerTargetType::NotesMiscButton:
            case GameplayJournalPointerTargetType::NotesTrainerButton:
            case GameplayJournalPointerTargetType::NotesArcomageButton:
            case GameplayJournalPointerTargetType::NotesSearchField:
            case GameplayJournalPointerTargetType::MapNote:
            case GameplayJournalPointerTargetType::CloseButton:
            case GameplayJournalPointerTargetType::TrainerFinder:
            case GameplayJournalPointerTargetType::QuestPage:
                return false;
            }

            return false;
        };

    if (journalScreen.view == GameplayUiController::JournalView::Map)
    {
        Party *pNotesParty = view.party();
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapViewport = resolveJournalViewport();
        const bool overMap = mapViewport.has_value()
            && view.isPointerInsideResolvedElement(*mapViewport, journalPointerState.x, journalPointerState.y);

        // A click anywhere keeps the note being written; a right click on the map adds a note or edits the
        // player's own.
        if (journalScreen.mapNoteEditing && (input.leftMouseButton.pressed || input.rightMouseButton.pressed))
        {
            finishJournalMapNoteEdit(view, journalScreen, true);
        }

        if (pNotesParty != nullptr && overMap && input.rightMouseButton.pressed)
        {
            const uint32_t noteId = findJournalMapNoteAtPointer(journalMapPins, journalScreen, *mapViewport,
                journalPointerState.x, journalPointerState.y, pJournalMinimapState);
            const GameplayJournalMapPin *pPin = findGameplayJournalMapPin(journalMapPins, noteId);
            const JournalMapNote *pNote = pPin != nullptr && pPin->personal
                ? pNotesParty->campaign().findJournalMapNote(normalizedCurrentMapFileName, noteId)
                : nullptr;

            if (pNote != nullptr)
            {
                beginJournalMapNoteEdit(journalScreen, *pNote, false);
            }
            else if (pPin != nullptr)
            {
                journalScreen.selectedMapNoteId = noteId;
            }
            else
            {
                const GameplayJournalMapPoint world = gameplayJournalScreenToWorld(journalPointerState.x,
                    journalPointerState.y, mapViewport->x, mapViewport->y, mapViewport->width, mapViewport->height,
                    journalScreen, pJournalMinimapState);
                JournalMapNote note;
                note.id = nextPersonalJournalMapNoteId(*pNotesParty, normalizedCurrentMapFileName);
                note.x = int32_t(std::lround(world.x));
                note.y = int32_t(std::lround(world.y));
                note.mapFileName = normalizedCurrentMapFileName;
                note.personal = true;
                pNotesParty->campaign().setJournalMapNote(note);
                beginJournalMapNoteEdit(journalScreen, note, true);
            }

            return true;
        }

        // Delete removes the personal note under the pointer, else the selected one.
        if (pNotesParty != nullptr && !journalScreen.mapNoteEditing
            && input.scancodePressCount(SDL_SCANCODE_DELETE) > 0)
        {
            const uint32_t noteId =
                journalScreen.hoveredMapNoteId != 0 ? journalScreen.hoveredMapNoteId : journalScreen.selectedMapNoteId;
            const JournalMapNote *pNote =
                pNotesParty->campaign().findJournalMapNote(normalizedCurrentMapFileName, noteId);

            if (pNote != nullptr && pNote->personal)
            {
                pNotesParty->campaign().removeJournalMapNote(normalizedCurrentMapFileName, noteId);
                journalScreen.selectedMapNoteId = 0;
                journalScreen.hoveredMapNoteId = 0;
            }
        }
    }

    const auto resolveProgressPage =
        [&view, screenWidth, screenHeight]() -> std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement>
        {
            const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement("JournalProgressPage");
            return pLayout != nullptr
                ? view.resolveHudLayoutElement("JournalProgressPage", screenWidth, screenHeight, pLayout->width,
                    pLayout->height)
                : std::nullopt;
        };

    // The Progress list's scroll bar follows the held pointer (OY-646).
    if (journalScreen.progressScrollDragging)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveProgressPage();

        if (journalPointerState.leftButtonPressed && page
            && journalScreen.view == GameplayUiController::JournalView::Progress)
        {
            journalScreen.progressScroll = journalProgressScrollAt(journalScreen, *page, journalPointerState.y);
        }
        else
        {
            journalScreen.progressScrollDragging = false;
            view.interactionState().journalClickLatch = false;
            view.interactionState().journalPressedTarget = noneJournalTarget;
        }

        return true;
    }

    // The quest page's scroll bars and unfolded map follow the held pointer.
    if (journalScreen.quests.drag != GameplayUiController::JournalQuestPageState::Drag::None)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveQuestPage();

        if (journalPointerState.leftButtonPressed && page)
        {
            continueJournalQuestDrag(view, journalScreen, *page, journalPointerState.x, journalPointerState.y);
        }
        else
        {
            journalScreen.quests.drag = GameplayUiController::JournalQuestPageState::Drag::None;
            view.interactionState().journalClickLatch = false;
            view.interactionState().journalPressedTarget = noneJournalTarget;
        }

        return true;
    }

    if (journalScreen.mapDragActive && journalTrainerMapShown(journalScreen))
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveTrainerPage();

        if (journalPointerState.leftButtonPressed && page)
        {
            dragJournalTrainerMap(journalScreen, *page, journalScreen.mapDragStartCenterX,
                journalScreen.mapDragStartCenterY, journalPointerState.x - journalScreen.mapDragStartMouseX,
                journalPointerState.y - journalScreen.mapDragStartMouseY);
        }
        else
        {
            journalScreen.mapDragActive = false;
            view.interactionState().journalClickLatch = false;
            view.interactionState().journalPressedTarget = noneJournalTarget;
        }

        return true;
    }

    if (journalScreen.mapDragActive)
    {
        if (journalPointerState.leftButtonPressed)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapViewport = resolveJournalViewport();
            const float viewportWidth = mapViewport.has_value() ? mapViewport->width : 336.0f;
            const float viewportHeight = mapViewport.has_value() ? mapViewport->height : 336.0f;
            const float deltaX = journalPointerState.x - journalScreen.mapDragStartMouseX;
            const float deltaY = journalPointerState.y - journalScreen.mapDragStartMouseY;
            const float previousCenterX = journalScreen.mapCenterX;
            const float previousCenterY = journalScreen.mapCenterY;
            GameplayUiController::JournalScreenState dragStartScreen = journalScreen;
            dragStartScreen.mapCenterX = journalScreen.mapDragStartCenterX;
            dragStartScreen.mapCenterY = journalScreen.mapDragStartCenterY;
            const GameplayJournalMapTransform dragTransform = gameplayJournalMapTransform(
                dragStartScreen,
                pJournalMinimapState,
                viewportWidth,
                viewportHeight);
            const float centerU = dragTransform.uOrigin + dragTransform.uSpan * 0.5f
                - deltaX * dragTransform.uSpan / std::max(1.0f, viewportWidth);
            const float centerV = dragTransform.vOrigin + dragTransform.vSpan * 0.5f
                - deltaY * dragTransform.vSpan / std::max(1.0f, viewportHeight);
            GameplayJournalMapPoint draggedCenter = {
                centerU * (GameplayJournalMapWorldHalfExtent * 2.0f) - GameplayJournalMapWorldHalfExtent,
                GameplayJournalMapWorldHalfExtent - centerV * (GameplayJournalMapWorldHalfExtent * 2.0f)};

            if (pJournalMinimapState != nullptr)
            {
                const GameplayMinimapPoint worldCenter = gameplayMinimapUvToWorld(
                    *pJournalMinimapState,
                    centerU,
                    centerV);
                draggedCenter = {worldCenter.x, worldCenter.y};
            }

            journalScreen.mapCenterX = draggedCenter.x;
            journalScreen.mapCenterY = draggedCenter.y;
            clampGameplayJournalMapState(journalScreen, pJournalMinimapState);

            if (std::abs(journalScreen.mapCenterX - previousCenterX) > 0.01f
                || std::abs(journalScreen.mapCenterY - previousCenterY) > 0.01f)
            {
                journalScreen.cachedMapValid = false;
            }
        }
        else
        {
            journalScreen.mapDragActive = false;
            view.interactionState().journalClickLatch = false;
            view.interactionState().journalPressedTarget = noneJournalTarget;
        }

        return true;
    }

    if (journalPointerState.leftButtonPressed && !view.interactionState().journalClickLatch)
    {
        const GameplayJournalPointerTarget pressedTarget =
            findJournalPointerTarget(journalPointerState.x, journalPointerState.y);

        if (pressedTarget.type != GameplayJournalPointerTargetType::NotesSearchField)
        {
            journalScreen.notesSearchActive = false;
        }

        if (isImmediateJournalMapTarget(pressedTarget))
        {
            activateJournalTarget(pressedTarget);
            view.interactionState().journalClickLatch = true;
            view.interactionState().journalPressedTarget = noneJournalTarget;
            return true;
        }

        // A press on the quest page's scroll bars or unfolded map holds it.
        if (pressedTarget.type == GameplayJournalPointerTargetType::QuestPage)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveQuestPage();

            if (page
                && beginJournalQuestDrag(view, journalScreen, *page, unpackJournalQuestTarget(pressedTarget.noteId),
                    journalPointerState.x, journalPointerState.y))
            {
                view.interactionState().journalClickLatch = true;
                view.interactionState().journalPressedTarget = noneJournalTarget;
                return true;
            }
        }

        // A press on the Progress list's scroll bar drags its thumb.
        if (pressedTarget.type == GameplayJournalPointerTargetType::ProgressScrollBar)
        {
            if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> page = resolveProgressPage())
            {
                journalScreen.progressScrollDragging = true;
                journalScreen.progressScroll = journalProgressScrollAt(journalScreen, *page, journalPointerState.y);
                view.interactionState().journalClickLatch = true;
                view.interactionState().journalPressedTarget = noneJournalTarget;
                return true;
            }
        }

        // A press on a trainer's map drags it.
        if (pressedTarget.type == GameplayJournalPointerTargetType::TrainerFinder
            && unpackJournalTrainerTarget(pressedTarget.noteId).kind == JournalTrainerTargetKind::Map)
        {
            journalScreen.mapDragActive = true;
            journalScreen.mapDragStartMouseX = journalPointerState.x;
            journalScreen.mapDragStartMouseY = journalPointerState.y;
            journalScreen.mapDragStartCenterX = journalScreen.trainerMapCenterX;
            journalScreen.mapDragStartCenterY = journalScreen.trainerMapCenterY;
            view.interactionState().journalClickLatch = true;
            view.interactionState().journalPressedTarget = noneJournalTarget;
            return true;
        }

        if (journalScreen.view == GameplayUiController::JournalView::Map && pressedTarget == noneJournalTarget)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> mapViewport = resolveJournalViewport();

            if (mapViewport.has_value()
                && view.isPointerInsideResolvedElement(*mapViewport, journalPointerState.x, journalPointerState.y))
            {
                journalScreen.selectedMapNoteId = 0;
                journalScreen.mapDragActive = true;
                journalScreen.mapDragStartMouseX = journalPointerState.x;
                journalScreen.mapDragStartMouseY = journalPointerState.y;
                journalScreen.mapDragStartCenterX = journalScreen.mapCenterX;
                journalScreen.mapDragStartCenterY = journalScreen.mapCenterY;
                view.interactionState().journalClickLatch = true;
                view.interactionState().journalPressedTarget = noneJournalTarget;
                return true;
            }
        }
    }

    handlePointerClickRelease(
        journalPointerState,
        view.interactionState().journalClickLatch,
        view.interactionState().journalPressedTarget,
        noneJournalTarget,
        findJournalPointerTarget,
        activateJournalTarget);

    return true;
}

namespace
{
// The MM9 conversation bar's keys: Up and Down (and the wheel) move through its rows in their shown order, the exit
// row last; 1-9 and 0 choose a row at once.
void handleMm9TalkKeys(GameplayScreenRuntime &view, const GameplayInputFrame &input)
{
    const bool *pKeyboardState = input.keyboardState();
    GameplayOverlayInteractionState &state = view.interactionState();
    const std::vector<size_t> order = GameplayMm9TalkBar::displayOrder(view.activeEventDialog());
    size_t &selection = view.eventDialogSelectionIndex();
    const auto position = std::find(order.begin(), order.end(), selection);
    const size_t at = position == order.end() ? 0 : size_t(position - order.begin());
    const bool up = pKeyboardState[SDL_SCANCODE_UP];
    const bool down = pKeyboardState[SDL_SCANCODE_DOWN];

    if (up && !state.eventDialogSelectUpLatch)
    {
        selection = order[at == 0 ? order.size() - 1 : at - 1];
    }
    else if (down && !state.eventDialogSelectDownLatch)
    {
        selection = order[(at + 1) % order.size()];
    }
    else if (input.mouseWheelDelta > 0.0f && at > 0)
    {
        selection = order[at - 1];
    }
    else if (input.mouseWheelDelta < 0.0f && at + 1 < order.size())
    {
        selection = order[at + 1];
    }

    state.eventDialogSelectUpLatch = up;
    state.eventDialogSelectDownLatch = down;

    static constexpr SDL_Scancode NumberScancodes[10] = {
        SDL_SCANCODE_0, SDL_SCANCODE_1, SDL_SCANCODE_2, SDL_SCANCODE_3, SDL_SCANCODE_4,
        SDL_SCANCODE_5, SDL_SCANCODE_6, SDL_SCANCODE_7, SDL_SCANCODE_8, SDL_SCANCODE_9,
    };
    static constexpr SDL_Scancode KeypadScancodes[10] = {
        SDL_SCANCODE_KP_0, SDL_SCANCODE_KP_1, SDL_SCANCODE_KP_2, SDL_SCANCODE_KP_3, SDL_SCANCODE_KP_4,
        SDL_SCANCODE_KP_5, SDL_SCANCODE_KP_6, SDL_SCANCODE_KP_7, SDL_SCANCODE_KP_8, SDL_SCANCODE_KP_9,
    };

    for (size_t digit = 0; digit < 10; ++digit)
    {
        const bool pressed = pKeyboardState[NumberScancodes[digit]] || pKeyboardState[KeypadScancodes[digit]];

        if (pressed && !state.eventDialogNumberLatches[digit])
        {
            state.eventDialogNumberLatches[digit] = true;
            const std::optional<size_t> action =
                GameplayMm9TalkBar::actionForNumberKey(view.activeEventDialog(), digit == 0 ? 10 : digit);

            if (action)
            {
                selection = *action;
                view.executeActiveDialogAction();
                return;
            }
        }

        state.eventDialogNumberLatches[digit] = pressed;
    }
}
}

void GameplayOverlayInputController::handleDialogueOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input,
    bool isResidentSelectionMode)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;
    // The MM9 conversation bar takes the number keys for its choices; a talk hides the party, and a trainer lists its
    // lessons per member.
    const bool mm9Talk = view.activeEventDialog().presentation == EventDialogPresentation::Mm9Rude;

    if (view.partyReadOnly() != nullptr && !mm9Talk)
    {
        static constexpr SDL_Scancode PartySelectScancodes[Party::MaxMembers] = {
            SDL_SCANCODE_1,
            SDL_SCANCODE_2,
            SDL_SCANCODE_3,
            SDL_SCANCODE_4,
            SDL_SCANCODE_5,
            SDL_SCANCODE_6,
        };
        // A shop's party inventory: a held bag key (by default 1-4, with Shift as bag_number_keys says) opens its bag
        // and selects no member.
        const bool shiftHeld = pKeyboardState[SDL_SCANCODE_LSHIFT] || pKeyboardState[SDL_SCANCODE_RSHIFT];
        const bool bagKeysEnabled = shiftHeld == GameplayPartyOverlayInputController::bagKeysNeedShift(view);
        bool bagKeyHeld = false;

        for (int bag = 0; bag < 4 && bagKeysEnabled; ++bag)
        {
            bagKeyHeld = bagKeyHeld || input.action(KeyboardAction(size_t(KeyboardAction::Bag1) + size_t(bag))).held;
        }

        bagKeyHeld = bagKeyHeld && GameplayPartyOverlayInputController::bagKeysActive(view);

        for (size_t memberIndex = 0; memberIndex < std::size(PartySelectScancodes); ++memberIndex)
        {
            if (pKeyboardState[PartySelectScancodes[memberIndex]])
            {
                if (bagKeyHeld)
                {
                    view.interactionState().eventDialogPartySelectLatches[memberIndex] = true;
                }
                else if (!view.interactionState().eventDialogPartySelectLatches[memberIndex])
                {
                    view.trySelectPartyMember(memberIndex, false);
                    view.interactionState().eventDialogPartySelectLatches[memberIndex] = true;
                }
            }
            else
            {
                view.interactionState().eventDialogPartySelectLatches[memberIndex] = false;
            }
        }
    }
    else
    {
        view.interactionState().eventDialogPartySelectLatches.fill(false);
    }

    if (GameplayTransportSchedule::isOpen(view))
    {
        GameplayTransportSchedule::handleInput(view, input);
        return;
    }

    if (view.houseBankState().inputActive())
    {
        appendDigitTextInput(view.houseBankState().inputText, input.textInput, 10);

        static constexpr SDL_Scancode DigitScancodes[10] = {
            SDL_SCANCODE_0,
            SDL_SCANCODE_1,
            SDL_SCANCODE_2,
            SDL_SCANCODE_3,
            SDL_SCANCODE_4,
            SDL_SCANCODE_5,
            SDL_SCANCODE_6,
            SDL_SCANCODE_7,
            SDL_SCANCODE_8,
            SDL_SCANCODE_9,
        };
        static constexpr SDL_Scancode KeypadDigitScancodes[10] = {
            SDL_SCANCODE_KP_0,
            SDL_SCANCODE_KP_1,
            SDL_SCANCODE_KP_2,
            SDL_SCANCODE_KP_3,
            SDL_SCANCODE_KP_4,
            SDL_SCANCODE_KP_5,
            SDL_SCANCODE_KP_6,
            SDL_SCANCODE_KP_7,
            SDL_SCANCODE_KP_8,
            SDL_SCANCODE_KP_9,
        };

        // Keys are read by their presses, not as held: a phone's on-screen keyboard sends Enter's and Backspace's press
        // and release together, between two frames (issue 129).
        std::string &amountText = view.houseBankState().inputText;

        for (size_t digit = 0; digit < std::size(DigitScancodes); ++digit)
        {
            if (!input.textInput.empty())
            {
                break;
            }

            const uint16_t pressCount = input.scancodePressCount(DigitScancodes[digit])
                + input.scancodePressCount(KeypadDigitScancodes[digit]);

            for (uint16_t press = 0; press < pressCount && amountText.size() < 10; ++press)
            {
                amountText.push_back(static_cast<char>('0' + digit));
            }
        }

        const uint16_t backspaceCount = input.scancodePressCount(SDL_SCANCODE_BACKSPACE);

        for (uint16_t press = 0; press < backspaceCount && !amountText.empty(); ++press)
        {
            amountText.pop_back();
        }

        if (input.scancodePressCount(SDL_SCANCODE_RETURN) > 0 || input.scancodePressCount(SDL_SCANCODE_KP_ENTER) > 0)
        {
            view.confirmHouseBankInput();
        }

        // A gamepad has no digits: the left stick (the wheel on a screen) adds or takes 100, X puts in the whole sum
        // (the party's gold to deposit, the bank's to withdraw) and A, off Goodbye, confirms.
        const bool padAmount = input.gamepadPointerActive && view.party() != nullptr;

        if (padAmount && (input.mouseWheelDelta != 0.0f || input.rightMouseButton.pressed))
        {
            const Party &party = *view.party();
            const int64_t most = std::max<int64_t>(0,
                view.houseBankState().inputMode == GameplayUiController::HouseBankInputMode::Withdraw
                    ? party.bankGold()
                    : party.gold());
            const std::string &text = view.houseBankState().inputText;
            int64_t amount = text.empty() ? 0 : std::atoll(text.c_str());

            if (input.rightMouseButton.pressed)
            {
                amount = most;
            }
            else
            {
                amount += input.mouseWheelDelta > 0.0f ? 100 : -100;
            }

            amount = std::clamp<int64_t>(amount, 0, most);
            view.houseBankState().inputText = amount > 0 ? std::to_string(amount) : std::string();
        }

        view.refreshHouseBankInputDialog();

        const HudPointerState pointerState = pointerStateFromInput(input);
        const GameplayDialoguePointerTarget noneDialogueTarget = {};
        const auto findDialogueCloseTarget =
            [&view, screenWidth, screenHeight](float mouseX, float mouseY) -> GameplayDialoguePointerTarget
            {
                return dialogueCloseTargetAt(view, screenWidth, screenHeight, mouseX, mouseY);
            };

        if (padAmount && input.leftMouseButton.pressed && !view.houseBankState().inputText.empty()
            && findDialogueCloseTarget(input.pointerX, input.pointerY).type == GameplayDialoguePointerTargetType::None)
        {
            view.confirmHouseBankInput();
            view.refreshHouseBankInputDialog();
            view.interactionState().dialogueClickLatch = true;
            return;
        }

        handlePointerClickRelease(
            pointerState,
            view.interactionState().dialogueClickLatch,
            view.interactionState().dialoguePressedTarget,
            noneDialogueTarget,
            findDialogueCloseTarget,
            [&view](const GameplayDialoguePointerTarget &target)
            {
                if (target.type == GameplayDialoguePointerTargetType::CloseButton)
                {
                    view.handleDialogueCloseRequest();
                    latchGameplayMenuEscape(view);
                }
            });

        const bool closePressed = pKeyboardState[SDL_SCANCODE_ESCAPE];

        if (closePressed)
        {
            if (!view.interactionState().closeOverlayLatch
                && !GameplayPartyOverlayInputController::closeNestedPouchFromEscape(view))
            {
                view.handleDialogueCloseRequest();
                latchGameplayMenuEscape(view);
                view.interactionState().closeOverlayLatch = true;
            }
        }
        else
        {
            view.interactionState().closeOverlayLatch = false;
        }

        return;
    }

    // Of the keys, Space, Enter and Esc press the reset popup's Cancel and none its Reset: an accidental press never
    // refills a cleared dungeon (OY-1151).
    const bool resetPopupOpen = transitionResetPopupOpen(view.activeEventDialog());

    if (mm9Talk && !view.activeEventDialog().actions.empty())
    {
        handleMm9TalkKeys(view, input);
    }
    else if (!view.activeEventDialog().actions.empty() && !isResidentSelectionMode && !resetPopupOpen)
    {
        if (pKeyboardState[SDL_SCANCODE_UP])
        {
            if (!view.interactionState().eventDialogSelectUpLatch)
            {
                view.eventDialogSelectionIndex() = view.eventDialogSelectionIndex() == 0
                    ? (view.activeEventDialog().actions.size() - 1)
                    : (view.eventDialogSelectionIndex() - 1);
                view.interactionState().eventDialogSelectUpLatch = true;
            }
        }
        else
        {
            view.interactionState().eventDialogSelectUpLatch = false;
        }

        if (pKeyboardState[SDL_SCANCODE_DOWN])
        {
            if (!view.interactionState().eventDialogSelectDownLatch)
            {
                view.eventDialogSelectionIndex() =
                    (view.eventDialogSelectionIndex() + 1) % view.activeEventDialog().actions.size();
                view.interactionState().eventDialogSelectDownLatch = true;
            }
        }
        else
        {
            view.interactionState().eventDialogSelectDownLatch = false;
        }
    }
    else
    {
        view.interactionState().eventDialogSelectUpLatch = false;
        view.interactionState().eventDialogSelectDownLatch = false;
    }

    if (hasPendingInputPrompt(view))
    {
        view.interactionState().eventDialogAcceptLatch = true;
        handleInputPromptClose(view, input);
        return;
    }

    const bool acceptPressed = pKeyboardState[SDL_SCANCODE_RETURN] || pKeyboardState[SDL_SCANCODE_SPACE];

    if (acceptPressed && !isResidentSelectionMode)
    {
        if (!view.interactionState().eventDialogAcceptLatch)
        {
            if (resetPopupOpen)
            {
                cancelTransitionResetPopup(view);
            }
            else if (view.activeEventDialog().actions.empty())
            {
                view.handleDialogueCloseRequest();
            }
            else
            {
                view.executeActiveDialogAction();
            }

            view.interactionState().eventDialogAcceptLatch = true;
        }
    }
    else
    {
        view.interactionState().eventDialogAcceptLatch = false;
    }

    const float dialogMouseX = input.pointerX;
    const float dialogMouseY = input.pointerY;
    const bool isLeftMousePressed = input.leftMouseButton.held;
    const EventRuntimeState *pDialogueEventRuntimeState =
        view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr;
    const HouseEntry *pDialogueHouseEntry =
        (currentDialogueHostHouseId(pDialogueEventRuntimeState) != 0 && view.houseTable() != nullptr)
        ? view.houseTable()->get(currentDialogueHostHouseId(pDialogueEventRuntimeState))
        : nullptr;

    if (view.houseShopOverlay().active
        && pDialogueHouseEntry != nullptr
        && view.party() != nullptr
        && view.worldRuntime() != nullptr
        && view.itemTable() != nullptr)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedFrame =
            view.resolveHouseShopOverlayFrame(screenWidth, screenHeight);
        std::optional<HouseStockMode> stockMode;

        switch (view.houseShopOverlay().mode)
        {
            case GameplayUiController::HouseShopMode::BuyStandard:
                stockMode = HouseStockMode::ShopStandard;
                break;

            case GameplayUiController::HouseShopMode::BuySpecial:
                stockMode = HouseStockMode::ShopSpecial;
                break;

            case GameplayUiController::HouseShopMode::BuySpellbooks:
                stockMode = HouseStockMode::GuildSpellbooks;
                break;

            case GameplayUiController::HouseShopMode::None:
            default:
                break;
        }

        if (resolvedFrame && stockMode)
        {
            Party &party = *view.party();
            const std::vector<InventoryItem> &stock = HouseServiceRuntime::ensureStock(
                party,
                *view.itemTable(),
                *view.standardItemEnchantTable(),
                *view.specialItemEnchantTable(),
                *pDialogueHouseEntry,
                view.worldRuntime()->gameMinutes(),
                *stockMode);
            const size_t slotCount = HouseServiceRuntime::slotCountForStockMode(*pDialogueHouseEntry, *stockMode);
            // A guild's open spellbook shelf; other stocks have one shelf.
            const size_t shelfStart = size_t(view.houseShopOverlay().spellbookShelf) * slotCount;
            const HouseShopVisualLayout overlayLayout = buildHouseShopVisualLayout(
                *pDialogueHouseEntry,
                view.houseShopOverlay().mode == GameplayUiController::HouseShopMode::BuySpellbooks);
            // The stock reroll button (a ruleset's, MAW) takes a slot index of its own, and a Ledger shop's
            // merchant tabs a range of their own; other targets are stock indices.
            constexpr size_t RerollSlotIndex = std::numeric_limits<size_t>::max() - 1;
            constexpr size_t LedgerChipIndexBase = std::numeric_limits<size_t>::max() - 32;
            // A Ledger shop's sorting column headings, by HouseShopLedgerSortKey.
            constexpr size_t LedgerColumnIndexBase = LedgerChipIndexBase - 8;
            const bool canReroll = *stockMode != HouseStockMode::GuildSpellbooks
                && gameRulesFor(&party).items.shopRerollCost(party, *pDialogueHouseEntry).has_value();
            const std::optional<GameplayHouseShopLedgerView> ledger =
                GameplayHouseShopLedgerRenderer::resolve(view, screenWidth, screenHeight);

            if (ledger)
            {
                scrollHouseShopLedger(view, *ledger, input);
            }

            const auto resolveHoveredSlotIndex =
                [&view, &stock, slotCount, shelfStart, resolvedFrame, &overlayLayout, canReroll, screenWidth,
                    screenHeight, &ledger](
                    float mouseX, float mouseY) -> size_t
                {
                    if (canReroll)
                    {
                        const std::optional<GameplayResolvedHudLayoutElement> rerollRect =
                            view.resolveHudLayoutElement("DialogueShopRerollButton", screenWidth, screenHeight, 0, 0);

                        if (rerollRect && view.isPointerInsideResolvedElement(*rerollRect, mouseX, mouseY))
                        {
                            return RerollSlotIndex;
                        }
                    }

                    if (ledger)
                    {
                        if (const std::optional<size_t> chip =
                                houseShopLedgerChipAt(ledger->layout, ledger->model.chips.size(), mouseX, mouseY))
                        {
                            return LedgerChipIndexBase + *chip;
                        }

                        if (const std::optional<HouseShopLedgerSortKey> column =
                                houseShopLedgerColumnAt(ledger->layout, mouseX, mouseY))
                        {
                            return LedgerColumnIndexBase + size_t(*column);
                        }

                        GameplayHouseShopLedgerView scrolled = *ledger;
                        scrolled.firstRow = view.houseShopOverlay().ledgerFirstRow;
                        return GameplayHouseShopLedgerRenderer::stockIndexAt(scrolled, mouseX, mouseY)
                            .value_or(std::numeric_limits<size_t>::max());
                    }

                    for (size_t slotIndex = 0;
                         slotIndex < slotCount && shelfStart + slotIndex < stock.size()
                         && slotIndex < overlayLayout.slots.size();
                         ++slotIndex)
                    {
                        const InventoryItem &item = stock[shelfStart + slotIndex];

                        if (item.objectDescriptionId == 0 || view.itemTable() == nullptr)
                        {
                            continue;
                        }

                        const ItemDefinition *pItemDefinition = view.itemTable()->get(item.objectDescriptionId);

                        if (pItemDefinition == nullptr || pItemDefinition->iconName.empty())
                        {
                            continue;
                        }

                        const std::optional<GameplayScreenRuntime::HudTextureHandle> itemTexture =
                            view.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                        if (!itemTexture)
                        {
                            continue;
                        }

                        int opaqueTextureWidth = itemTexture->width;
                        int opaqueTextureHeight = itemTexture->height;
                        int opaqueMinX = 0;
                        int opaqueMinY = 0;
                        int opaqueMaxX = itemTexture->width - 1;
                        int opaqueMaxY = itemTexture->height - 1;
                        view.gameplayUiRuntime().tryGetOpaqueHudTextureBounds(
                            pItemDefinition->iconName,
                            opaqueTextureWidth,
                            opaqueTextureHeight,
                            opaqueMinX,
                            opaqueMinY,
                            opaqueMaxX,
                            opaqueMaxY);
                        const HouseShopItemDrawRect drawRect = resolveHouseShopItemDrawRect(
                            resolvedFrame->x,
                            resolvedFrame->y,
                            static_cast<float>(resolvedFrame->width),
                            static_cast<float>(resolvedFrame->height),
                            resolvedFrame->scale,
                            overlayLayout.slots[slotIndex],
                            slotIndex,
                            itemTexture->width,
                            itemTexture->height,
                            opaqueMinY,
                            opaqueMaxY);

                        if (mouseX >= drawRect.x
                            && mouseX < drawRect.x + drawRect.width
                            && mouseY >= drawRect.y
                            && mouseY < drawRect.y + drawRect.height)
                        {
                            return shelfStart + slotIndex;
                        }
                    }

                    return std::numeric_limits<size_t>::max();
                };
            const HudPointerState houseShopPointerState = {
                dialogMouseX,
                dialogMouseY,
                isLeftMousePressed
            };

            handlePointerClickRelease(
                houseShopPointerState,
                view.interactionState().houseShopClickLatch,
                view.interactionState().houseShopPressedSlotIndex,
                std::numeric_limits<size_t>::max(),
                resolveHoveredSlotIndex,
                [&view, pDialogueHouseEntry, stockMode, &input, &ledger](size_t slotIndex)
                {
                    if (ledger && slotIndex >= LedgerColumnIndexBase && slotIndex < LedgerChipIndexBase)
                    {
                        GameplayUiController::HouseShopOverlayState &overlay = view.houseShopOverlay();
                        overlay.ledgerSort = nextHouseShopLedgerSort(
                            overlay.ledgerSort, HouseShopLedgerSortKey(slotIndex - LedgerColumnIndexBase));
                        overlay.ledgerFirstRow = 0;
                        return;
                    }

                    if (ledger && slotIndex >= LedgerChipIndexBase && slotIndex < RerollSlotIndex)
                    {
                        const size_t chip = slotIndex - LedgerChipIndexBase;

                        if (chip < ledger->model.chips.size())
                        {
                            view.houseShopOverlay().ledgerFilter = ledger->model.chips[chip].category;
                            view.houseShopOverlay().ledgerFirstRow = 0;
                        }

                        return;
                    }

                    if (slotIndex == std::numeric_limits<size_t>::max()
                        || view.party() == nullptr
                        || view.itemTable() == nullptr
                        || view.worldRuntime() == nullptr
                        || !stockMode)
                    {
                        return;
                    }

                    const bool stealRequested = input.isScancodeHeld(SDL_SCANCODE_LCTRL)
                        || input.isScancodeHeld(SDL_SCANCODE_RCTRL);
                    const HouseStockAction action = slotIndex == RerollSlotIndex ? HouseStockAction::Reroll
                        : stealRequested ? HouseStockAction::Steal : HouseStockAction::Buy;

                    // A co-op guest's game: the stock is the host's, so the host does it for this player.
                    if (IPlayerCommandRemote *pRemote = view.playerCommands().remote(); pRemote != nullptr)
                    {
                        pRemote->houseStockAction(action, *stockMode, slotIndex);
                        return;
                    }

                    performHouseStockAction(view, *pDialogueHouseEntry, *stockMode, slotIndex, action);
                });
        }
    }

    if (view.inventoryNestedOverlay().active
        && (view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell
            || view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopIdentify
            || view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopRepair)
        && pDialogueHouseEntry != nullptr
        && view.party() != nullptr)
    {
        // The cell on the open bag's grid, or on any bag of the overview: the service runs with that bag open.
        const std::optional<GameplayHudOverlaySupport::InventoryCell> cell =
            GameplayHudOverlaySupport::nestedInventoryCellAt(view, screenWidth, screenHeight, dialogMouseX,
                dialogMouseY);

        // Until the host has answered about the shared pouch the shop does nothing for a guest: a sale in this moment
        // would be told and then undone.
        const IPlayerCommandRemote *pRemote = view.playerCommands().remote();
        const bool clickStarted = isLeftMousePressed && !view.interactionState().inventoryNestedOverlayItemClickLatch
            && (pRemote == nullptr || !pRemote->sharedPouchWaits());

        if (clickStarted
            && view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell
            && handleSellTrashClick(view, *pDialogueHouseEntry, cell, screenWidth, screenHeight, dialogMouseX,
                dialogMouseY))
        {
            view.interactionState().inventoryNestedOverlayItemClickLatch = true;
        }
        else if (cell && clickStarted && cell->bag == InventoryBags::SharedPouchBag)
        {
            // The shared pouch is sold from in the game that runs the world; a shop's other services are for what a
            // player carries.
            const InventoryItem *pItem = InventoryBags::itemInBagAt(
                *view.party(), view.party()->activeMemberIndex(), cell->bag, cell->gridX, cell->gridY);

            if (pItem != nullptr
                && view.inventoryNestedOverlay().mode != GameplayUiController::InventoryNestedOverlayMode::ShopSell)
            {
                view.setStatusBarEvent(Engine::tr("Take it from the shared pouch into your bags first"));
            }
            else if (pItem != nullptr
                && !HouseServiceRuntime::canSellTrashItem(
                    *view.party(), *view.itemTable(), *pDialogueHouseEntry, *pItem))
            {
                view.setStatusBarEvent(Engine::tr("That item cannot be sold here."));
            }
            else if (pItem != nullptr)
            {
                view.playerCommands().sharedPouch(LocalPlayer, {SharedPouch::Operation::Sell, {*pItem}});
            }

            view.interactionState().inventoryNestedOverlayItemClickLatch = true;
        }
        else if (cell && clickStarted)
        {
            const uint8_t gridX = cell->gridX;
            const uint8_t gridY = cell->gridY;
            std::string statusText;
            HouseServiceRuntime::ShopItemServiceResult serviceResult =
                HouseServiceRuntime::ShopItemServiceResult::None;
            Party &party = *view.party();
            const int bagCount = gameRulesFor(&party).items.bagCount(party);
            InventoryBags::withBagOpen(party, party.activeMemberIndex(), cell->bag, bagCount,
                [&]()
                {
                    if (view.inventoryNestedOverlay().mode
                        == GameplayUiController::InventoryNestedOverlayMode::ShopSell)
                    {
                        HouseServiceRuntime::trySellInventoryItem(
                            *view.party(),
                            *view.itemTable(),
                            *view.standardItemEnchantTable(),
                            *view.specialItemEnchantTable(),
                            *pDialogueHouseEntry,
                            view.partyReadOnly()->activeMemberIndex(),
                            gridX,
                            gridY,
                            statusText,
                            &serviceResult,
                            effectiveReputationForView(view));
                    }
                    else if (view.inventoryNestedOverlay().mode
                        == GameplayUiController::InventoryNestedOverlayMode::ShopIdentify)
                    {
                        HouseServiceRuntime::tryIdentifyInventoryItem(
                            *view.party(),
                            *view.itemTable(),
                            *view.standardItemEnchantTable(),
                            *view.specialItemEnchantTable(),
                            *pDialogueHouseEntry,
                            view.partyReadOnly()->activeMemberIndex(),
                            gridX,
                            gridY,
                            statusText,
                            &serviceResult,
                            effectiveReputationForView(view),
                            view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr);
                    }
                    else if (view.inventoryNestedOverlay().mode
                        == GameplayUiController::InventoryNestedOverlayMode::ShopRepair)
                    {
                        HouseServiceRuntime::tryRepairInventoryItem(
                            *view.party(),
                            *view.itemTable(),
                            *view.standardItemEnchantTable(),
                            *view.specialItemEnchantTable(),
                            *pDialogueHouseEntry,
                            view.partyReadOnly()->activeMemberIndex(),
                            gridX,
                            gridY,
                            statusText,
                            &serviceResult,
                            effectiveReputationForView(view),
                            view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr);
                    }

                    return true;
                });

            const size_t activeMemberIndex = view.partyReadOnly()->activeMemberIndex();

            if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::WrongShop)
            {
                if (view.audioSystem() != nullptr)
                {
                    view.audioSystem()->playCommonSound(
                        SoundId::Error,
                        GameAudioSystem::PlaybackGroup::Ui);
                }

                view.playSpeechReaction(activeMemberIndex, SpeechId::WrongShop, true);
            }
            else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::AlreadyIdentified
                || serviceResult == HouseServiceRuntime::ShopItemServiceResult::NothingToRepair)
            {
                view.playSpeechReaction(activeMemberIndex, SpeechId::AlreadyIdentified, true);
            }
            else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::NotEnoughGold)
            {
                if (view.audioSystem() != nullptr)
                {
                    const std::optional<uint32_t> soundId =
                        deriveHouseSoundId(*pDialogueHouseEntry, HouseSoundType::GeneralNotEnoughGold);

                    if (soundId.has_value())
                    {
                        view.audioSystem()->playSound(
                            worldSound(*soundId),
                            GameAudioSystem::PlaybackGroup::HouseSpeech);
                    }
                }

                view.playSpeechReaction(activeMemberIndex, SpeechId::NotEnoughGold, true);
            }
            else if (serviceResult == HouseServiceRuntime::ShopItemServiceResult::Success)
            {
                view.markHouseShopTransactionPerformed(pDialogueHouseEntry->id);

                if (view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell)
                {
                    view.playSpeechReaction(activeMemberIndex, SpeechId::ItemSold, true);
                }
                else if (view.inventoryNestedOverlay().mode
                    == GameplayUiController::InventoryNestedOverlayMode::ShopIdentify)
                {
                    view.playSpeechReaction(activeMemberIndex, SpeechId::ShopIdentify, true);
                }
                else if (view.inventoryNestedOverlay().mode
                    == GameplayUiController::InventoryNestedOverlayMode::ShopRepair)
                {
                    view.playSpeechReaction(activeMemberIndex, SpeechId::ShopRepair, true);
                }
            }

            if (!statusText.empty())
            {
                view.setStatusBarEvent(statusText);
            }

            view.interactionState().inventoryNestedOverlayItemClickLatch = true;
        }
        else if (!isLeftMousePressed)
        {
            view.interactionState().inventoryNestedOverlayItemClickLatch = false;
        }
    }

    // Set while the hit test runs only to list the screen's buttons for a gamepad's D-pad.
    bool listGamepadTargets = false;
    const auto findDialoguePointerTarget =
        [&view, &input, &listGamepadTargets, isResidentSelectionMode, screenWidth, screenHeight](
            float mouseX,
            float mouseY) -> GameplayDialoguePointerTarget
        {
            if (screenWidth <= 0 || screenHeight <= 0)
            {
                return {};
            }

            // The reset popup is modal: only its Reset and Cancel answer.
            if (transitionResetPopupOpen(view.activeEventDialog()))
            {
                const std::vector<EventDialogAction> &actions = view.activeEventDialog().actions;
                const auto resetAction = std::find_if(actions.begin(), actions.end(),
                    [](const EventDialogAction &action)
                    {
                        return action.kind == EventDialogActionKind::MapTransitionReset;
                    });
                const auto inside = [&](const char *pLayoutId)
                {
                    const std::optional<GameplayResolvedHudLayoutElement> rect =
                        view.resolveHudLayoutElement(pLayoutId, screenWidth, screenHeight, 0, 0);
                    if (rect && listGamepadTargets)
                    {
                        input.addGamepadTarget(rect->x, rect->y, rect->width, rect->height);
                    }
                    return rect && view.isPointerInsideResolvedElement(*rect, mouseX, mouseY);
                };

                if (resetAction != actions.end() && inside("DialogueResetPopupResetButton"))
                {
                    return {GameplayDialoguePointerTargetType::Action,
                        size_t(std::distance(actions.begin(), resetAction))};
                }

                if (inside("DialogueResetPopupCancelButton"))
                {
                    return {GameplayDialoguePointerTargetType::ResetPopupCancel, 0};
                }

                return {};
            }

            if (view.activeEventDialog().presentation == EventDialogPresentation::Mm9Rude)
            {
                if (listGamepadTargets)
                {
                    GameplayMm9TalkBar::addGamepadTargets(view, input, screenWidth, screenHeight);
                }

                const int scroll =
                    GameplayMm9TalkBar::scrollButtonAtPoint(view, screenWidth, screenHeight, mouseX, mouseY);

                if (scroll != 0)
                {
                    return {GameplayDialoguePointerTargetType::Mm9TalkScroll, scroll < 0 ? size_t(0) : size_t(1)};
                }

                const std::optional<size_t> action =
                    GameplayMm9TalkBar::actionAtPoint(view, screenWidth, screenHeight, mouseX, mouseY);
                return action ? GameplayDialoguePointerTarget{GameplayDialoguePointerTargetType::Action, *action}
                              : GameplayDialoguePointerTarget{};
            }

            const EventRuntimeState *pEventRuntimeState =
                view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr;
            const HouseEntry *pHostHouseEntry =
                (currentDialogueHostHouseId(pEventRuntimeState) != 0 && view.houseTable() != nullptr)
                ? view.houseTable()->get(currentDialogueHostHouseId(pEventRuntimeState))
                : nullptr;
            const bool serviceInventoryOverlayActive =
                view.inventoryNestedOverlay().active
                && (view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell
                    || view.inventoryNestedOverlay().mode
                        == GameplayUiController::InventoryNestedOverlayMode::ShopIdentify
                    || view.inventoryNestedOverlay().mode
                        == GameplayUiController::InventoryNestedOverlayMode::ShopRepair);
            const bool overlayBlocksServiceTopics = view.houseShopOverlay().active || serviceInventoryOverlayActive;

            if (overlayBlocksServiceTopics)
            {
                if (serviceInventoryOverlayActive
                    && view.resolvePartyPortraitIndexAtPoint(screenWidth, screenHeight, mouseX, mouseY).has_value())
                {
                    return {};
                }

                const GameplayScreenRuntime::HudLayoutElement *pGoodbyeLayout =
                    view.findHudLayoutElement("DialogueGoodbyeButton");
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedGoodbye =
                    pGoodbyeLayout != nullptr
                    ? view.resolveHudLayoutElement(
                        "DialogueGoodbyeButton",
                        screenWidth,
                        screenHeight,
                        pGoodbyeLayout->width,
                        pGoodbyeLayout->height)
                    : std::nullopt;

                if (resolvedGoodbye && listGamepadTargets)
                {
                    input.addGamepadTarget(
                        resolvedGoodbye->x, resolvedGoodbye->y, resolvedGoodbye->width, resolvedGoodbye->height);
                }

                if (resolvedGoodbye
                    && mouseX >= resolvedGoodbye->x
                    && mouseX < resolvedGoodbye->x + resolvedGoodbye->width
                    && mouseY >= resolvedGoodbye->y
                    && mouseY < resolvedGoodbye->y + resolvedGoodbye->height)
                {
                    return {GameplayDialoguePointerTargetType::CloseButton, 0};
                }

                return {};
            }

            const bool showEventDialogPanel =
                isResidentSelectionMode || !view.activeEventDialog().actions.empty() || pHostHouseEntry != nullptr;

            if (isResidentSelectionMode)
            {
                const std::vector<EventDialogPortraitRect> portraits =
                    GameplayDialogueRenderer::residentPortraits(view, screenWidth, screenHeight, pHostHouseEntry);

                for (size_t actionIndex = 0; actionIndex < portraits.size(); ++actionIndex)
                {
                    const EventDialogPortraitRect &portrait = portraits[actionIndex];

                    if (listGamepadTargets)
                    {
                        input.addGamepadTarget(portrait.x, portrait.y, portrait.width, portrait.height);
                    }

                    if (mouseX >= portrait.x
                        && mouseX < portrait.x + portrait.width
                        && mouseY >= portrait.y
                        && mouseY < portrait.y + portrait.height)
                    {
                        return {GameplayDialoguePointerTargetType::Action, actionIndex};
                    }
                }
            }
            else
            {
                const GameplayScreenRuntime::HudLayoutElement *pEventDialogLayout =
                    view.findHudLayoutElement("DialogueEventDialog");
                const GameplayScreenRuntime::HudLayoutElement *pTopicRowLayout =
                    view.findHudLayoutElement("DialogueTopicRow_1");
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedTopicRowTemplate =
                    pTopicRowLayout != nullptr
                    ? view.resolveHudLayoutElement(
                        "DialogueTopicRow_1",
                        screenWidth,
                        screenHeight,
                        pTopicRowLayout->width,
                        pTopicRowLayout->height)
                    : std::nullopt;
                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedEventDialog =
                    (showEventDialogPanel && pEventDialogLayout != nullptr && pTopicRowLayout != nullptr)
                    ? view.resolveHudLayoutElement(
                        "DialogueEventDialog",
                        screenWidth,
                        screenHeight,
                        pEventDialogLayout->width,
                        pEventDialogLayout->height)
                    : std::nullopt;

                if (resolvedEventDialog && pTopicRowLayout != nullptr)
                {
                    const bool isTransitionDialog =
                        view.activeEventDialog().presentation == EventDialogPresentation::Transition;

                    if (isTransitionDialog)
                    {
                        const GameplayScreenRuntime::HudLayoutElement *pOkLayout =
                            view.findHudLayoutElement("DialogueOkButton");
                        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedOk =
                            pOkLayout != nullptr
                            ? view.resolveHudLayoutElement(
                                "DialogueOkButton",
                                screenWidth,
                                screenHeight,
                                pOkLayout->width,
                                pOkLayout->height)
                            : std::nullopt;

                        if (resolvedOk && !view.activeEventDialog().actions.empty() && listGamepadTargets)
                        {
                            input.addGamepadTarget(resolvedOk->x, resolvedOk->y, resolvedOk->width, resolvedOk->height);
                        }

                        if (resolvedOk
                            && !view.activeEventDialog().actions.empty()
                            && mouseX >= resolvedOk->x
                            && mouseX < resolvedOk->x + resolvedOk->width
                            && mouseY >= resolvedOk->y
                            && mouseY < resolvedOk->y + resolvedOk->height)
                        {
                            return {GameplayDialoguePointerTargetType::Action, 0};
                        }
                    }

                    const float panelScale = resolvedEventDialog->scale;
                    const float panelPaddingX = 10.0f * panelScale;
                    const float panelPaddingY = 10.0f * panelScale;
                    const float panelInnerX = resolvedEventDialog->x + panelPaddingX;
                    const float panelInnerY = resolvedEventDialog->y + panelPaddingY;
                    const float panelInnerWidth = resolvedEventDialog->width - panelPaddingX * 2.0f;
                    const float sectionGap = 8.0f * panelScale;
                    const float houseTitleToPortraitGap = 2.0f * panelScale;
                    const GameplayScreenRuntime::HudLayoutElement *pNpcPortraitLayout =
                        view.findHudLayoutElement("DialogueNpcPortrait");
                    const GameplayScreenRuntime::HudLayoutElement *pHouseTitleLayout =
                        view.findHudLayoutElement("DialogueHouseTitle");
                    const GameplayScreenRuntime::HudLayoutElement *pNpcNameLayout =
                        view.findHudLayoutElement("DialogueNpcName");
                    const GameplayScreenRuntime::HudLayoutElement *pEffectiveHouseTitleLayout =
                        pHouseTitleLayout != nullptr ? pHouseTitleLayout : pNpcNameLayout;
                    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedPortraitTemplate =
                        pNpcPortraitLayout != nullptr
                        ? view.resolveHudLayoutElement(
                            "DialogueNpcPortrait",
                            screenWidth,
                            screenHeight,
                            pNpcPortraitLayout->width,
                            pNpcPortraitLayout->height)
                        : std::nullopt;
                    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedNpcNameTemplate =
                        pNpcNameLayout != nullptr
                        ? view.resolveHudLayoutElement(
                            "DialogueNpcName",
                            screenWidth,
                            screenHeight,
                            pNpcNameLayout->width,
                            pNpcNameLayout->height)
                        : std::nullopt;
                    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedHouseTitleTemplate =
                        pEffectiveHouseTitleLayout != nullptr
                        ? view.resolveHudLayoutElement(
                            pEffectiveHouseTitleLayout->id,
                            screenWidth,
                            screenHeight,
                            pEffectiveHouseTitleLayout->width,
                            pEffectiveHouseTitleLayout->height)
                        : std::nullopt;
                    const float portraitAreaHeight =
                        resolvedPortraitTemplate ? resolvedPortraitTemplate->height : 80.0f * panelScale;
                    const float portraitBaseY =
                        resolvedPortraitTemplate ? resolvedPortraitTemplate->y : panelInnerY;
                    const float nameHeight =
                        resolvedNpcNameTemplate ? resolvedNpcNameTemplate->height : 20.0f * panelScale;
                    const float nameOffsetY = resolvedNpcNameTemplate && resolvedPortraitTemplate
                        ? (resolvedNpcNameTemplate->y - resolvedPortraitTemplate->y)
                        : portraitAreaHeight + 2.0f * panelScale;
                    float contentY = panelInnerY;

                    if ((pHostHouseEntry != nullptr || isTransitionDialog
                            || !view.activeEventDialog().houseTitle.empty())
                        && pEffectiveHouseTitleLayout != nullptr)
                    {
                        contentY += GameplayDialogueRenderer::eventPanelTitleHeight(
                            view,
                            pEffectiveHouseTitleLayout->id,
                            panelInnerWidth,
                            resolvedHouseTitleTemplate ? resolvedHouseTitleTemplate->height : 20.0f * panelScale,
                            resolvedHouseTitleTemplate ? resolvedHouseTitleTemplate->scale : panelScale,
                            GameplayDialogueRenderer::eventPanelHeading(view.activeEventDialog(), pHostHouseEntry))
                            + houseTitleToPortraitGap;
                    }

                    contentY = std::max(contentY, portraitBaseY);

                    const float portraitY = std::round(contentY);
                    float nextContentY = portraitY + portraitAreaHeight;

                    if (!isTransitionDialog
                        && pNpcNameLayout != nullptr
                        && !view.activeEventDialog().title.empty())
                    {
                        nextContentY = portraitY + nameOffsetY
                            + GameplayDialogueRenderer::eventPanelTitleHeight(
                                view,
                                pNpcNameLayout->id,
                                panelInnerWidth,
                                nameHeight,
                                resolvedNpcNameTemplate ? resolvedNpcNameTemplate->scale : panelScale,
                                Engine::localizeKnown(view.activeEventDialog().title));
                    }

                    contentY = nextContentY + (isTransitionDialog ? 15.0f * panelScale : sectionGap);
                    const float availableHeight =
                        resolvedEventDialog->y + resolvedEventDialog->height - panelPaddingY - contentY;

                    const EventDialogTopicRows &topicRows =
                        GameplayDialogueRenderer::layoutEventTopicRows(
                            view,
                            screenWidth,
                            screenHeight,
                            panelScale,
                            panelInnerWidth,
                            GameplayDialogueRenderer::eventTopicLabels(view.activeEventDialog()),
                            availableHeight,
                            view.eventDialogSelectionIndex());
                    float rowY = contentY + topicRows.top;

                    for (size_t rowIndex = 0; rowIndex < topicRows.rowHeights.size(); ++rowIndex)
                    {
                        const float rowX = resolvedTopicRowTemplate ? resolvedTopicRowTemplate->x : panelInnerX;
                        const float rowWidth = resolvedTopicRowTemplate
                            ? resolvedTopicRowTemplate->width
                            : panelInnerWidth;
                        const float rowHeight = topicRows.rowHeights[rowIndex];
                        const float pressAreaInsetY = 2.0f * panelScale;
                        const float pressAreaHeight = std::min(
                            rowHeight,
                            std::max(topicRows.lineHeight, topicRows.textHeights[rowIndex]) + pressAreaInsetY * 2.0f);
                        const float pressAreaY = rowY + (rowHeight - pressAreaHeight) * 0.5f;

                        if (listGamepadTargets)
                        {
                            input.addGamepadTarget(rowX, pressAreaY, rowWidth, pressAreaHeight);
                        }

                        if (mouseX >= rowX
                            && mouseX < rowX + rowWidth
                            && mouseY >= pressAreaY
                            && mouseY < pressAreaY + pressAreaHeight)
                        {
                            if (topicRows.nextPageAction && rowIndex + 1 == topicRows.rowHeights.size())
                            {
                                return {GameplayDialoguePointerTargetType::NextTopicPage, *topicRows.nextPageAction};
                            }

                            return {GameplayDialoguePointerTargetType::Action, topicRows.firstAction + rowIndex};
                        }

                        rowY += rowHeight + topicRows.rowGap;
                    }
                }
            }

            const GameplayScreenRuntime::HudLayoutElement *pGoodbyeLayout =
                view.findHudLayoutElement("DialogueGoodbyeButton");
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedGoodbye =
                pGoodbyeLayout != nullptr
                ? view.resolveHudLayoutElement(
                    "DialogueGoodbyeButton",
                    screenWidth,
                    screenHeight,
                    pGoodbyeLayout->width,
                    pGoodbyeLayout->height)
                : std::nullopt;

            if (resolvedGoodbye && listGamepadTargets)
            {
                input.addGamepadTarget(
                    resolvedGoodbye->x, resolvedGoodbye->y, resolvedGoodbye->width, resolvedGoodbye->height);
            }

            if (resolvedGoodbye
                && mouseX >= resolvedGoodbye->x
                && mouseX < resolvedGoodbye->x + resolvedGoodbye->width
                && mouseY >= resolvedGoodbye->y
                && mouseY < resolvedGoodbye->y + resolvedGoodbye->height)
            {
                return {GameplayDialoguePointerTargetType::CloseButton, 0};
            }

            return {};
        };

    // A pointer far off the screen hits nothing, so the hit test walks every topic and lists it.
    if (input.pGamepadTargets != nullptr)
    {
        listGamepadTargets = true;
        findDialoguePointerTarget(-1.0e9f, -1.0e9f);
        listGamepadTargets = false;
    }

    const HudPointerState pointerState = {
        dialogMouseX,
        dialogMouseY,
        isLeftMousePressed
    };
    const GameplayDialoguePointerTarget noneDialogueTarget = {};
    handlePointerClickRelease(
        pointerState,
        view.interactionState().dialogueClickLatch,
        view.interactionState().dialoguePressedTarget,
        noneDialogueTarget,
        findDialoguePointerTarget,
        [&view, screenWidth, screenHeight](const GameplayDialoguePointerTarget &target)
        {
            if (target.type == GameplayDialoguePointerTargetType::Action
                && target.index < view.activeEventDialog().actions.size())
            {
                view.eventDialogSelectionIndex() = target.index;
                view.executeActiveDialogAction();
            }
            else if (target.type == GameplayDialoguePointerTargetType::NextTopicPage)
            {
                view.eventDialogSelectionIndex() = target.index;
            }
            else if (target.type == GameplayDialoguePointerTargetType::Mm9TalkScroll)
            {
                GameplayMm9TalkBar::scroll(view, screenWidth, screenHeight, target.index == 0 ? -1 : 1);
            }
            else if (target.type == GameplayDialoguePointerTargetType::CloseButton)
            {
                view.handleDialogueCloseRequest();
                latchGameplayMenuEscape(view);
            }
            else if (target.type == GameplayDialoguePointerTargetType::ResetPopupCancel)
            {
                cancelTransitionResetPopup(view);
            }
        });

    const bool closePressed = pKeyboardState[SDL_SCANCODE_ESCAPE];

    if (closePressed)
    {
        if (!view.interactionState().closeOverlayLatch
            && !GameplayPartyOverlayInputController::closeNestedPouchFromEscape(view))
        {
            // The conversation bar's Esc takes its exit row (the talk's goodbye, or Back), as a click on it would.
            const std::optional<size_t> exitAction =
                mm9Talk ? GameplayMm9TalkBar::exitAction(view.activeEventDialog()) : std::nullopt;

            if (transitionResetPopupOpen(view.activeEventDialog()))
            {
                cancelTransitionResetPopup(view);
            }
            else if (exitAction)
            {
                view.eventDialogSelectionIndex() = *exitAction;
                view.executeActiveDialogAction();
            }
            else
            {
                view.handleDialogueCloseRequest();
            }

            latchGameplayMenuEscape(view);
            view.interactionState().closeOverlayLatch = true;
        }
    }
    else
    {
        view.interactionState().closeOverlayLatch = false;
    }
}

void GameplayOverlayInputController::handleLootOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input,
    bool hasActiveLootView)
{
    const bool *pKeyboardState = input.keyboardState();
    const int screenWidth = input.screenWidth;
    const int screenHeight = input.screenHeight;

    if (!hasActiveLootView)
    {
        view.resetLootOverlayInteractionState();
        return;
    }

    // An event's window drawn over the loot view (a chest whose event also says something) takes the input; the
    // chest waits open under it, its clicks latched so the press that closes the window does not reach it.
    if (view.activeEventDialog().isActive)
    {
        view.interactionState().chestClickLatch = true;
        view.interactionState().chestPressedTarget = {};
        view.interactionState().chestItemClickLatch = true;
        view.interactionState().lootChestItemLatch = true;
        return;
    }

    // A letter opened by a click in the look-only pouch beside the chest: the next click closes it and takes nothing.
    if (view.itemService().keepScrollUntilClick(input.leftMouseButton.held || input.rightMouseButton.held))
    {
        return;
    }

    const GameplayChestViewState *pChestView =
        view.worldRuntime() != nullptr ? view.worldRuntime()->activeChestView() : nullptr;
    const GameplayCorpseViewState *pCorpseView =
        view.worldRuntime() != nullptr ? view.worldRuntime()->activeCorpseView() : nullptr;
    const size_t itemCount =
        pChestView != nullptr ? pChestView->items.size() : (pCorpseView != nullptr ? pCorpseView->items.size() : 0);

    if (pChestView != nullptr && screenWidth > 0 && screenHeight > 0)
    {
        const float chestMouseX = input.pointerX;
        const float chestMouseY = input.pointerY;
        const bool isChestLeftMousePressed = input.leftMouseButton.held;
        const HudPointerState chestPointerState = {
            chestMouseX,
            chestMouseY,
            isChestLeftMousePressed
        };
        const auto setHeldItem =
            [&view](const InventoryItem &item)
            {
                view.heldInventoryItem().active = true;
                view.heldInventoryItem().item = item;
                view.heldInventoryItem().grabCellOffsetX = 0;
                view.heldInventoryItem().grabCellOffsetY = 0;
                view.heldInventoryItem().grabOffsetX = 0.0f;
                view.heldInventoryItem().grabOffsetY = 0.0f;
            };
        const auto findChestPointerTarget =
            [&view, screenWidth, screenHeight](float mouseX, float mouseY) -> GameplayChestPointerTarget
            {
                static constexpr std::array<std::pair<const char *, GameplayChestPointerTargetType>, 4> Buttons = {{
                    {"ChestTakeAllButton", GameplayChestPointerTargetType::TakeAllButton},
                    {"ChestTakeGoldButton", GameplayChestPointerTargetType::TakeGoldButton},
                    {"ChestInventoryButton", GameplayChestPointerTargetType::InventoryButton},
                    {"ChestCloseButton", GameplayChestPointerTargetType::CloseButton},
                }};

                for (const auto &[pId, type] : Buttons)
                {
                    const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(pId);

                    if (pLayout == nullptr)
                    {
                        continue;
                    }

                    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                        view.resolveHudLayoutElement(pId, screenWidth, screenHeight, pLayout->width, pLayout->height);

                    if (resolved
                        && mouseX >= resolved->x
                        && mouseX < resolved->x + resolved->width
                        && mouseY >= resolved->y
                        && mouseY < resolved->y + resolved->height)
                    {
                        return {type};
                    }
                }

                return {};
            };
        const bool inventoryNestedOverlayActive =
            view.inventoryNestedOverlay().active
            && view.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ChestTransfer
            && view.party() != nullptr;

        // A gamepad's D-pad: with an item in hand, every cell it can go to (the chest's, or the party's inventory
        // shown over it). The items and buttons drawn are listed already (addRenderedGamepadTargets).
        if (input.pGamepadTargets != nullptr && view.heldInventoryItem().active)
        {
            if (inventoryNestedOverlayActive)
            {
                GameplayHudOverlaySupport::addNestedInventoryGamepadCells(view, input, screenWidth, screenHeight);
            }
            else if (const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> chestGrid =
                         view.resolveChestGridArea(screenWidth, screenHeight))
            {
                GameplayHudOverlaySupport::addGamepadCellTargets(input, chestGrid->x, chestGrid->y, chestGrid->width,
                    chestGrid->height, int(pChestView->gridWidth), int(pChestView->gridHeight));
            }
        }

        if (inventoryNestedOverlayActive && view.inventoryNestedOverlay().active)
        {
            const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedInventoryGrid =
                view.resolveInventoryNestedOverlayGridArea(screenWidth, screenHeight);
            const bool activateNestedInventoryItem =
                (isChestLeftMousePressed && !view.interactionState().inventoryNestedOverlayItemClickLatch)
                || (input.mobileTouchDragReleased && view.heldInventoryItem().active);

            if (resolvedInventoryGrid
                && activateNestedInventoryItem
                && GameplayHudOverlaySupport::nestedPouchShown(view)
                && chestMouseX >= resolvedInventoryGrid->x
                && chestMouseX < resolvedInventoryGrid->x + resolvedInventoryGrid->width
                && chestMouseY >= resolvedInventoryGrid->y
                && chestMouseY < resolvedInventoryGrid->y + resolvedInventoryGrid->height)
            {
                // A pouch's tab: the held item goes to the cell under the pointer (on an item, the two swap), or the
                // item there is taken.
                Party &party = *view.party();
                const size_t memberIndex = party.activeMemberIndex();
                const int bagCount = gameRulesFor(&party).items.bagCount(party);
                const std::optional<GameplayHudOverlaySupport::InventoryCell> cell =
                    GameplayHudOverlaySupport::nestedInventoryCellAt(view, screenWidth, screenHeight, chestMouseX,
                        chestMouseY);
                const InventoryItem *pItem = cell
                    ? InventoryBags::itemInBagAt(party, memberIndex, cell->bag, cell->gridX, cell->gridY)
                    : nullptr;

                if (cell && cell->bag == InventoryBags::SharedPouchBag)
                {
                    GameplayPartyOverlayInputController::clickSharedPouch(view, pItem);
                }
                else if (cell && view.heldInventoryItem().active)
                {
                    std::optional<InventoryItem> replacedItem;

                    if (InventoryBags::placeInBag(party, memberIndex, cell->bag, bagCount, view.heldInventoryItem().item,
                            pItem != nullptr ? pItem->gridX : cell->gridX, pItem != nullptr ? pItem->gridY : cell->gridY,
                            replacedItem))
                    {
                        if (replacedItem)
                        {
                            setHeldItem(*replacedItem);
                        }
                        else
                        {
                            view.heldInventoryItem() = {};
                            party.clearHeldItemForQueries();
                        }
                    }
                    else if (!party.lastStatus().empty() && party.lastStatus() != "inventory full")
                    {
                        view.setStatusBarEvent(party.lastStatus());
                    }
                }
                else if (pItem != nullptr)
                {
                    InventoryItem heldItem = {};

                    if (InventoryBags::takeFromBag(party, memberIndex, cell->bag, bagCount, pItem->gridX, pItem->gridY,
                            heldItem))
                    {
                        setHeldItem(heldItem);
                    }
                    else if (const std::optional<std::string> refusal = InventoryBags::lookOnlyText(party, cell->bag))
                    {
                        // A pouch this game only shows says why its item stays; a letter opens to read there.
                        if (!view.itemService().readLetterInPlace(view, memberIndex, *pItem))
                        {
                            view.setStatusBarEvent(*refusal);
                        }
                    }
                }

                view.interactionState().inventoryNestedOverlayItemClickLatch = true;
            }
            else if (resolvedInventoryGrid
                && activateNestedInventoryItem
                && chestMouseX >= resolvedInventoryGrid->x
                && chestMouseX < resolvedInventoryGrid->x + resolvedInventoryGrid->width
                && chestMouseY >= resolvedInventoryGrid->y
                && chestMouseY < resolvedInventoryGrid->y + resolvedInventoryGrid->height)
            {
                Party &party = *view.party();
                const Character *pCharacter = party.activeMember();
                const InventoryGridMetrics gridMetrics = computeInventoryGridMetrics(
                    resolvedInventoryGrid->x,
                    resolvedInventoryGrid->y,
                    resolvedInventoryGrid->width,
                    resolvedInventoryGrid->height,
                    resolvedInventoryGrid->scale);
                const uint8_t gridX = static_cast<uint8_t>(std::clamp(
                    static_cast<int>((chestMouseX - resolvedInventoryGrid->x) / gridMetrics.cellWidth),
                    0,
                    Character::InventoryWidth - 1));
                const uint8_t gridY = static_cast<uint8_t>(std::clamp(
                    static_cast<int>((chestMouseY - resolvedInventoryGrid->y) / gridMetrics.cellHeight),
                    0,
                    Character::InventoryHeight - 1));

                if (view.heldInventoryItem().active)
                {
                    const ItemDefinition *pItemDefinition =
                        view.itemTable() != nullptr
                        ? view.itemTable()->get(view.heldInventoryItem().item.objectDescriptionId)
                        : nullptr;

                    if (pItemDefinition != nullptr && !pItemDefinition->iconName.empty())
                    {
                        const std::optional<GameplayScreenRuntime::HudTextureHandle> pItemTexture =
                            view.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                        if (pItemTexture)
                        {
                            const float itemWidth =
                                static_cast<float>(pItemTexture->width) * gridMetrics.scale
                                    * pItemDefinition->inventoryDrawScale;
                            const float itemHeight =
                                static_cast<float>(pItemTexture->height) * gridMetrics.scale
                                    * pItemDefinition->inventoryDrawScale;
                            const float drawX = chestMouseX - view.heldInventoryItem().grabOffsetX;
                            const float drawY = chestMouseY - view.heldInventoryItem().grabOffsetY;
                            const std::optional<std::pair<int, int>> placement = computeHeldInventoryPlacement(
                                gridMetrics,
                                view.heldInventoryItem().item.width,
                                view.heldInventoryItem().item.height,
                                itemWidth,
                                itemHeight,
                                drawX,
                                drawY);

                            if (placement
                                && placement->first >= 0
                                && placement->second >= 0
                                && placement->first < Character::InventoryWidth
                                && placement->second < Character::InventoryHeight)
                            {
                                std::optional<InventoryItem> replacedItem;

                                if (party.tryPlaceItemInMemberInventoryCell(
                                        party.activeMemberIndex(),
                                        view.heldInventoryItem().item,
                                        static_cast<uint8_t>(placement->first),
                                        static_cast<uint8_t>(placement->second),
                                        replacedItem))
                                {
                                    // An item with a pouch went there, not to the cell: the status says where.
                                    if (party.pouchFor(view.heldInventoryItem().item))
                                    {
                                        view.setStatusBarEvent(party.lastStatus());
                                    }

                                    if (replacedItem)
                                    {
                                        view.heldInventoryItem().item = *replacedItem;
                                        view.heldInventoryItem().grabCellOffsetX = 0;
                                        view.heldInventoryItem().grabCellOffsetY = 0;
                                        view.heldInventoryItem().grabOffsetX = 0.0f;
                                        view.heldInventoryItem().grabOffsetY = 0.0f;
                                        party.setHeldItemForQueries(*replacedItem);
                                    }
                                    else
                                    {
                                        view.heldInventoryItem() = {};
                                        party.clearHeldItemForQueries();
                                    }
                                }
                            }
                        }
                    }
                }
                else if (pCharacter != nullptr)
                {
                    const InventoryItem *pItem = pCharacter->inventoryItemAt(gridX, gridY);
                    InventoryItem heldItem = {};

                    if (pItem != nullptr
                        && party.takeItemFromMemberInventoryCell(
                            party.activeMemberIndex(),
                            pItem->gridX,
                            pItem->gridY,
                            heldItem))
                    {
                        setHeldItem(heldItem);
                        const ItemDefinition *pItemDefinition =
                            view.itemTable() != nullptr ? view.itemTable()->get(heldItem.objectDescriptionId) : nullptr;

                        if (pItemDefinition != nullptr && !pItemDefinition->iconName.empty())
                        {
                            const std::optional<GameplayScreenRuntime::HudTextureHandle> pItemTexture =
                                view.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                            if (pItemTexture)
                            {
                                const float itemWidth =
                                    static_cast<float>(pItemTexture->width) * gridMetrics.scale
                                        * pItemDefinition->inventoryDrawScale;
                                const float itemHeight =
                                    static_cast<float>(pItemTexture->height) * gridMetrics.scale
                                        * pItemDefinition->inventoryDrawScale;
                                const InventoryItemScreenRect itemRect =
                                    computeInventoryItemScreenRect(gridMetrics, heldItem, itemWidth, itemHeight);
                                view.heldInventoryItem().grabOffsetX = chestMouseX - itemRect.x;
                                view.heldInventoryItem().grabOffsetY = chestMouseY - itemRect.y;
                            }
                        }
                    }
                }

                view.interactionState().inventoryNestedOverlayItemClickLatch = true;
            }
            else if (!isChestLeftMousePressed)
            {
                view.interactionState().inventoryNestedOverlayItemClickLatch = false;
            }
        }

        const GameplayChestPointerTarget noneChestTarget = {};
        handlePointerClickRelease(
            chestPointerState,
            view.interactionState().chestClickLatch,
            view.interactionState().chestPressedTarget,
            noneChestTarget,
            findChestPointerTarget,
            [&view](const GameplayChestPointerTarget &target)
            {
                if (target.type == GameplayChestPointerTargetType::TakeAllButton
                    || target.type == GameplayChestPointerTargetType::TakeGoldButton)
                {
                    takeAllActiveChestItems(view, target.type == GameplayChestPointerTargetType::TakeGoldButton);
                    return;
                }

                // Switches between the chest and the party's packs, as the inventory key does.
                if (target.type == GameplayChestPointerTargetType::InventoryButton)
                {
                    if (view.inventoryNestedOverlay().active)
                    {
                        view.closeInventoryNestedOverlay();
                    }
                    else
                    {
                        view.openChestTransferInventoryOverlay();
                    }

                    return;
                }

                if (target.type != GameplayChestPointerTargetType::CloseButton)
                {
                    return;
                }

                if (view.inventoryNestedOverlay().active)
                {
                    view.closeInventoryNestedOverlay();
                    return;
                }

                if (view.worldRuntime() != nullptr)
                {
                    view.worldRuntime()->closeActiveChestView();
                    view.worldRuntime()->closeActiveCorpseView();
                    view.closeInventoryNestedOverlay();
                    view.interactionState().activateInspectLatch = true;
                    view.interactionState().chestSelectionIndex = 0;
                }
            });

        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolvedChestGrid =
            view.resolveChestGridArea(screenWidth, screenHeight);
        const GameplayChestPointerTarget hoveredChestTarget =
            findChestPointerTarget(chestMouseX, chestMouseY);
        const bool activateChestItem =
            (isChestLeftMousePressed && !view.interactionState().chestItemClickLatch)
            || (input.mobileTouchDragReleased && view.heldInventoryItem().active);

        if (!inventoryNestedOverlayActive
            && resolvedChestGrid
            && activateChestItem
            && hoveredChestTarget.type == GameplayChestPointerTargetType::None
            && chestMouseX >= resolvedChestGrid->x
            && chestMouseX < resolvedChestGrid->x + resolvedChestGrid->width
            && chestMouseY >= resolvedChestGrid->y
            && chestMouseY < resolvedChestGrid->y + resolvedChestGrid->height)
        {
            const InventoryGridMetrics chestGridMetrics = computeInventoryGridMetrics(
                resolvedChestGrid->x,
                resolvedChestGrid->y,
                resolvedChestGrid->width,
                resolvedChestGrid->height,
                resolvedChestGrid->scale,
                pChestView->gridWidth,
                pChestView->gridHeight);
            const uint8_t gridX = static_cast<uint8_t>(std::clamp(
                static_cast<int>((chestMouseX - resolvedChestGrid->x) / chestGridMetrics.cellWidth),
                0,
                static_cast<int>(pChestView->gridWidth) - 1));
            const uint8_t gridY = static_cast<uint8_t>(std::clamp(
                static_cast<int>((chestMouseY - resolvedChestGrid->y) / chestGridMetrics.cellHeight),
                0,
                static_cast<int>(pChestView->gridHeight) - 1));

            if (view.heldInventoryItem().active)
            {
                GameplayChestItemState chestItem = {};
                chestItem.item = view.heldInventoryItem().item;
                chestItem.itemId = view.heldInventoryItem().item.objectDescriptionId;
                chestItem.quantity = view.heldInventoryItem().item.quantity;
                chestItem.width = view.heldInventoryItem().item.width;
                chestItem.height = view.heldInventoryItem().item.height;
                const ItemDefinition *pItemDefinition =
                    view.itemTable() != nullptr ? view.itemTable()->get(view.heldInventoryItem().item.objectDescriptionId) : nullptr;

                if (pItemDefinition != nullptr)
                {
                    const std::optional<GameplayScreenRuntime::HudTextureHandle> pItemTexture =
                        view.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                    if (pItemTexture)
                    {
                        const float itemWidth =
                            static_cast<float>(pItemTexture->width) * chestGridMetrics.scale
                                * pItemDefinition->inventoryDrawScale;
                        const float itemHeight =
                            static_cast<float>(pItemTexture->height) * chestGridMetrics.scale
                                * pItemDefinition->inventoryDrawScale;
                        const float drawX = chestMouseX - view.heldInventoryItem().grabOffsetX;
                        const float drawY = chestMouseY - view.heldInventoryItem().grabOffsetY;
                        const std::optional<std::pair<int, int>> placement = computeHeldInventoryPlacement(
                            chestGridMetrics,
                            chestItem.width,
                            chestItem.height,
                            itemWidth,
                            itemHeight,
                            drawX,
                            drawY);

                        if (placement
                            && placement->first >= 0
                            && placement->second >= 0
                            && placement->first < pChestView->gridWidth
                            && placement->second < pChestView->gridHeight
                            && view.worldRuntime()->tryPlaceActiveChestItemAt(
                                chestItem,
                                static_cast<uint8_t>(placement->first),
                                static_cast<uint8_t>(placement->second)))
                        {
                            view.heldInventoryItem() = {};
                            if (view.party() != nullptr)
                            {
                                view.party()->clearHeldItemForQueries();
                            }
                        }
                    }
                }
            }
            else if (view.worldRuntime() != nullptr && view.party() != nullptr)
            {
                GameplayChestItemState takenItem = {};

                if (view.worldRuntime()->takeActiveChestItemAt(gridX, gridY, takenItem))
                {
                    if (takenItem.isGold)
                    {
                        const FoundGold foundGold = resolveFoundGold(
                            takenItem.goldAmount,
                            view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr,
                            view.party());
                        creditFoundGold(
                            *view.party(),
                            static_cast<int>(foundGold.partyAmount),
                            GoldReason::LootChest,
                            view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr);
                        view.setStatusBarEvent(foundGoldStatusText(foundGold));
                    }
                    else
                    {
                        view.heldInventoryItem().active = true;
                        view.heldInventoryItem().item = takenItem.item;
                        view.heldInventoryItem().item.objectDescriptionId =
                            takenItem.item.objectDescriptionId != 0 ? takenItem.item.objectDescriptionId : takenItem.itemId;
                        view.heldInventoryItem().item.quantity = takenItem.quantity;
                        view.heldInventoryItem().item.width = takenItem.width;
                        view.heldInventoryItem().item.height = takenItem.height;
                        view.heldInventoryItem().item.gridX = takenItem.gridX;
                        view.heldInventoryItem().item.gridY = takenItem.gridY;
                        view.heldInventoryItem().grabCellOffsetX = 0;
                        view.heldInventoryItem().grabCellOffsetY = 0;
                        view.heldInventoryItem().grabOffsetX = 0.0f;
                        view.heldInventoryItem().grabOffsetY = 0.0f;
                        view.party()->setHeldItemForQueries(view.heldInventoryItem().item);
                        GAMEPLAY_DEBUG_TRACE(
                            "item_received destination=held source=chest item_id="
                            + std::to_string(view.heldInventoryItem().item.objectDescriptionId)
                            + gameplayDebugTraceItemSummary(
                                view.heldInventoryItem().item.objectDescriptionId,
                                view.itemTable())
                            + " grid=(" + std::to_string(gridX) + "," + std::to_string(gridY) + ")");

                        const ItemDefinition *pItemDefinition =
                            view.itemTable() != nullptr ? view.itemTable()->get(takenItem.itemId) : nullptr;

                        if (pItemDefinition != nullptr && !pItemDefinition->iconName.empty())
                        {
                            const std::optional<GameplayScreenRuntime::HudTextureHandle> pItemTexture =
                                view.gameplayUiRuntime().ensureItemIconTextureLoaded(pItemDefinition->iconName);

                            if (pItemTexture)
                            {
                                const float itemWidth =
                                    static_cast<float>(pItemTexture->width) * chestGridMetrics.scale
                                        * pItemDefinition->inventoryDrawScale;
                                const float itemHeight =
                                    static_cast<float>(pItemTexture->height) * chestGridMetrics.scale
                                        * pItemDefinition->inventoryDrawScale;
                                const InventoryItemScreenRect itemRect = computeInventoryItemScreenRect(
                                    chestGridMetrics,
                                    view.heldInventoryItem().item,
                                    itemWidth,
                                    itemHeight);
                                view.heldInventoryItem().grabOffsetX = chestMouseX - itemRect.x;
                                view.heldInventoryItem().grabOffsetY = chestMouseY - itemRect.y;
                            }
                        }
                    }
                }
            }

            view.interactionState().chestItemClickLatch = true;
        }
        else if (!isChestLeftMousePressed)
        {
            view.interactionState().chestItemClickLatch = false;
        }
    }
    else
    {
        view.interactionState().chestClickLatch = false;
        view.interactionState().chestItemClickLatch = false;
        view.interactionState().chestPressedTarget = {};
        view.resetInventoryNestedOverlayInteractionState();
    }

    if (itemCount == 0)
    {
        view.interactionState().chestSelectionIndex = 0;
    }
    else if (view.interactionState().chestSelectionIndex >= itemCount)
    {
        view.interactionState().chestSelectionIndex = itemCount - 1;
    }

    if (pKeyboardState[SDL_SCANCODE_UP])
    {
        if (!view.interactionState().chestSelectUpLatch && itemCount > 0)
        {
            view.interactionState().chestSelectionIndex =
                (view.interactionState().chestSelectionIndex == 0) ? (itemCount - 1) : (view.interactionState().chestSelectionIndex - 1);
            view.interactionState().chestSelectUpLatch = true;
        }
    }
    else
    {
        view.interactionState().chestSelectUpLatch = false;
    }

    if (pKeyboardState[SDL_SCANCODE_DOWN])
    {
        if (!view.interactionState().chestSelectDownLatch && itemCount > 0)
        {
            view.interactionState().chestSelectionIndex = (view.interactionState().chestSelectionIndex + 1) % itemCount;
            view.interactionState().chestSelectDownLatch = true;
        }
    }
    else
    {
        view.interactionState().chestSelectDownLatch = false;
    }

    const bool lootPressed = pKeyboardState[SDL_SCANCODE_RETURN];

    if (lootPressed)
    {
        if (!view.interactionState().lootChestItemLatch
            && !view.inventoryNestedOverlay().active
            && itemCount > 0
            && view.party() != nullptr)
        {
            const GameplayChestViewState *pCurrentChestView =
                view.worldRuntime()->activeChestView();
            const GameplayCorpseViewState *pCurrentCorpseView =
                view.worldRuntime()->activeCorpseView();
            const std::vector<GameplayChestItemState> *pItems = nullptr;

            if (pCurrentChestView != nullptr)
            {
                pItems = &pCurrentChestView->items;
            }
            else if (pCurrentCorpseView != nullptr)
            {
                pItems = &pCurrentCorpseView->items;
            }

            if (pItems != nullptr && view.interactionState().chestSelectionIndex < pItems->size())
            {
                GameplayChestItemState item = (*pItems)[view.interactionState().chestSelectionIndex];
                item.item.rulesetFields.lootFiltered = 0;
                bool canLoot = true;
                size_t recipientMemberIndex = 0;

                if (!item.isGold)
                {
                    const std::optional<StoredPickup> stored =
                        storePickedUpItem(*view.party(), item.item, view.itemTable());
                    canLoot = stored.has_value();
                    recipientMemberIndex = stored ? stored->memberIndex : 0;
                }

                if (canLoot)
                {
                    GameplayChestItemState removedItem = {};
                    const bool removed = pCurrentChestView != nullptr
                        ? view.worldRuntime()->takeActiveChestItem(view.interactionState().chestSelectionIndex, removedItem)
                        : view.worldRuntime()->takeActiveCorpseItem(view.interactionState().chestSelectionIndex, removedItem);

                    if (removed)
                    {
                        if (removedItem.isGold)
                        {
                            const FoundGold foundGold = resolveFoundGold(
                                removedItem.goldAmount,
                                view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr,
                                view.party());
                            creditFoundGold(
                                *view.party(),
                                static_cast<int>(foundGold.partyAmount),
                                GoldReason::LootChest,
                                view.worldRuntime() != nullptr ? view.worldRuntime()->eventRuntimeState() : nullptr);
                            view.setStatusBarEvent(foundGoldStatusText(foundGold));
                        }
                        else
                        {
                            GAMEPLAY_DEBUG_TRACE(
                                "item_received destination=inventory source="
                                + std::string(pCurrentChestView != nullptr ? "chest" : "corpse")
                                + " item_id=" + std::to_string(removedItem.item.objectDescriptionId)
                                + gameplayDebugTraceItemSummary(
                                    removedItem.item.objectDescriptionId,
                                    view.itemTable())
                                + " loot_item_index="
                                + std::to_string(view.interactionState().chestSelectionIndex)
                                + " member_index=" + std::to_string(recipientMemberIndex));
                        }

                        const GameplayChestViewState *pUpdatedChestView =
                            view.worldRuntime()->activeChestView();
                        const GameplayCorpseViewState *pUpdatedCorpseView =
                            view.worldRuntime()->activeCorpseView();
                        const std::vector<GameplayChestItemState> *pUpdatedItems = nullptr;

                        if (pUpdatedChestView != nullptr)
                        {
                            pUpdatedItems = &pUpdatedChestView->items;
                        }
                        else if (pUpdatedCorpseView != nullptr)
                        {
                            pUpdatedItems = &pUpdatedCorpseView->items;
                        }

                        if (pUpdatedItems != nullptr
                            && !pUpdatedItems->empty()
                            && view.interactionState().chestSelectionIndex >= pUpdatedItems->size())
                        {
                            view.interactionState().chestSelectionIndex = pUpdatedItems->size() - 1;
                        }
                    }
                }
            }

            view.interactionState().lootChestItemLatch = true;
        }
    }
    else
    {
        view.interactionState().lootChestItemLatch = false;
    }

    const bool closePressed = pKeyboardState[SDL_SCANCODE_ESCAPE];

    if (closePressed)
    {
        if (!view.interactionState().closeOverlayLatch
            && !GameplayPartyOverlayInputController::closeNestedPouchFromEscape(view))
        {
            if (view.inventoryNestedOverlay().active)
            {
                view.closeInventoryNestedOverlay();
            }
            else if (view.worldRuntime() != nullptr)
            {
                view.worldRuntime()->closeActiveChestView();
                view.worldRuntime()->closeActiveCorpseView();
                view.interactionState().activateInspectLatch = true;
                view.interactionState().chestSelectionIndex = 0;
            }

            latchGameplayMenuEscape(view);
            view.interactionState().closeOverlayLatch = true;
        }
    }
    else
    {
        view.interactionState().closeOverlayLatch = false;
    }
}

bool GameplayOverlayInputController::handleQuickReferenceOverlayInput(
    GameplayScreenRuntime &view,
    const GameplayInputFrame &input)
{
    if (!view.quickReferenceScreenStateReadOnly().active)
    {
        view.interactionState().quickReferenceClickLatch = false;
        view.interactionState().quickReferencePressedTarget = {};
        return false;
    }

    const bool *pKeyboardState = input.keyboardState();

    if (pKeyboardState != nullptr && pKeyboardState[SDL_SCANCODE_ESCAPE])
    {
        if (!view.interactionState().closeOverlayLatch)
        {
            view.closeQuickReferenceOverlay();
            latchGameplayMenuEscape(view);
            view.interactionState().closeOverlayLatch = true;
            return true;
        }
    }
    else
    {
        view.interactionState().closeOverlayLatch = false;
    }

    if (input.screenWidth <= 0 || input.screenHeight <= 0)
    {
        return false;
    }

    if (view.quickReferenceScreenStateReadOnly().page == GameplayUiController::QuickReferencePage::HiveMind)
    {
        return GameplayHiveMind::handleInput(view, input);
    }

    // The Party page has Exit; the Statistics page its two tabs and Exit (statistics.yml).
    const bool statisticsPage =
        view.quickReferenceScreenStateReadOnly().page == GameplayUiController::QuickReferencePage::Statistics;
    const auto findQuickReferencePointerTarget =
        [&view, &input, statisticsPage](float pointerX, float pointerY) -> GameplayQuickReferencePointerTarget
        {
            using TargetType = GameplayQuickReferencePointerTargetType;
            const std::array<std::pair<const char *, TargetType>, 3> statisticsButtons = {{
                {"StatisticsOverviewButton", TargetType::StatisticsOverviewTab},
                {"StatisticsPartyButton", TargetType::StatisticsPartyTab},
                {"StatisticsExitButton", TargetType::ExitButton},
            }};
            const std::array<std::pair<const char *, TargetType>, 1> partyButtons = {{
                {"QuickReferenceExitButton", TargetType::ExitButton},
            }};
            const std::span<const std::pair<const char *, TargetType>> buttons = statisticsPage
                ? std::span<const std::pair<const char *, TargetType>>(statisticsButtons)
                : std::span<const std::pair<const char *, TargetType>>(partyButtons);

            for (const auto &[layoutId, targetType] : buttons)
            {
                const GameplayScreenRuntime::HudLayoutElement *pLayout = view.findHudLayoutElement(layoutId);

                if (pLayout == nullptr)
                {
                    continue;
                }

                const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> resolved =
                    view.resolveHudLayoutElement(
                        layoutId,
                        input.screenWidth,
                        input.screenHeight,
                        pLayout->width,
                        pLayout->height);

                if (resolved
                    && pointerX >= resolved->x
                    && pointerX < resolved->x + resolved->width
                    && pointerY >= resolved->y
                    && pointerY < resolved->y + resolved->height)
                {
                    return {targetType};
                }
            }

            return {};
        };

    const HudPointerState pointerState = {
        input.pointerX,
        input.pointerY,
        input.leftMouseButton.held
    };

    bool activated = false;
    handlePointerClickRelease(
        pointerState,
        view.interactionState().quickReferenceClickLatch,
        view.interactionState().quickReferencePressedTarget,
        GameplayQuickReferencePointerTarget{},
        findQuickReferencePointerTarget,
        [&view, &activated](const GameplayQuickReferencePointerTarget &target)
        {
            if (target.type == GameplayQuickReferencePointerTargetType::ExitButton)
            {
                view.closeQuickReferenceOverlay();
                activated = true;
            }
            else if (target.type == GameplayQuickReferencePointerTargetType::StatisticsOverviewTab
                || target.type == GameplayQuickReferencePointerTargetType::StatisticsPartyTab)
            {
                view.quickReferenceScreenState().statisticsPartyTab =
                    target.type == GameplayQuickReferencePointerTargetType::StatisticsPartyTab;
                activated = true;
            }
        });

    return activated;
}
} // namespace OpenYAMM::Game
