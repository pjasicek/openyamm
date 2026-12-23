#include "game/gameplay/GameplayScreenController.h"
#include "engine/Localization.h"
#include "game/ui/GameplayHiveMind.h"
#include "game/ui/GameplayBuffHud.h"
#include "game/ui/GameplayFormationBuilder.h"
#include "game/ui/GameplayMenuRing.h"
#include "game/ui/GameplayModalOverlays.h"
#include "game/ui/GameplayPetHud.h"
#include "game/ui/GameplayLootSummaryRenderer.h"

#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayFxService.h"
#include "game/gameplay/GameplayInputController.h"
#include "game/gameplay/GameplayItemService.h"
#include "game/gameplay/GameplayPartyOverlayInputController.h"
#include "game/gameplay/PlayerCommands.h"
#include "game/gameplay/SharedPouch.h"
#include "game/items/InventoryBags.h"
#include "game/ui/InventoryBagOverview.h"
#include "game/items/ItemRuntime.h"
#include "game/rules/GameRules.h"
#include "game/ui/GameplayHudOverlaySupport.h"
#include "game/ui/GameplayHudOverlayRenderer.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/ui/GameplayJournalProgress.h"
#include "game/ui/GameplayQuickItems.h"
#include "game/ui/GameplaySoloBarSelector.h"
#include "game/ui/GameplaySoloHud.h"
#include "game/ui/GameplayPartyOverlayRenderer.h"
#include "game/ui/GameplayUiRenderer.h"
#include "game/ui/RestHourglassAnimation.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
std::string expiringPotionEffectName(
    const Party &party, const Party::ExpiringPotionEffect &expiring, const SpellTable *pSpellTable)
{
    switch (expiring.kind)
    {
        case Party::ExpiringPotionEffect::Kind::PartyBuff:
            return Engine::localize(GameplayBuffHudDefinitions[size_t(expiring.partyBuff)].pName, "spell");
        case Party::ExpiringPotionEffect::Kind::CharacterBuff:
            return Engine::localize(GameplayPersonalBuffNames[size_t(expiring.characterBuff)], "spell");
        case Party::ExpiringPotionEffect::Kind::RulesetEffect:
        {
            const Character *pMember = party.member(expiring.memberIndex);

            if (pMember == nullptr)
            {
                return {};
            }

            // The buff list's own line for it (immunities share one line, named by their first condition).
            for (const GameplayPotionEffectLine &line : gameplayPotionEffectLines(*pMember, pSpellTable))
            {
                if (line.kind == expiring.rulesetEffect
                    && (line.kind == TimedPotionEffect::Kind::Immunity || line.key == expiring.rulesetEffectKey))
                {
                    return line.name;
                }
            }

            return {};
        }
    }

    return {};
}

// Potions' effects that entered their last ten game minutes (Party::ExpiringPotionEffect) are named on one status
// line, each with its drinker, when the setting asks. Nothing to do on most frames: the party's list is empty.
void announceExpiringPotionEffects(GameplayScreenRuntime &context)
{
    Party *pParty = context.party();

    if (pParty == nullptr || pParty->expiringPotionEffects().empty())
    {
        return;
    }

    if (context.settingsSnapshot().potionExpiryWarnings)
    {
        std::vector<std::string> names;

        for (const Party::ExpiringPotionEffect &expiring : pParty->expiringPotionEffects())
        {
            std::string name = expiringPotionEffectName(*pParty, expiring, context.spellTable());
            const Character *pDrinker = expiring.kind == Party::ExpiringPotionEffect::Kind::CharacterBuff
                ? pParty->combatant(expiring.memberIndex)
                : expiring.kind == Party::ExpiringPotionEffect::Kind::RulesetEffect
                ? pParty->member(expiring.memberIndex)
                : nullptr;

            if (name.empty())
            {
                continue;
            }

            if (pDrinker != nullptr && pParty->members().size() > 1)
            {
                name = Engine::tr("{effect} ({name})", {{"effect", name}, {"name", pDrinker->name}});
            }

            if (std::find(names.begin(), names.end(), name) == names.end())
            {
                names.push_back(std::move(name));
            }
        }

        if (!names.empty())
        {
            std::string list;

            for (const std::string &name : names)
            {
                list += (list.empty() ? "" : Engine::tr(", ")) + name;
            }

            context.setStatusBarEvent(Engine::tr("Wearing off soon: {effects}", {{"effects", list}}), 4.0f);
        }
    }

    pParty->clearExpiringPotionEffects();
}

// What a save from when the ruleset had more bags could not fit into the members' bags (InventoryBags::
// fitIntoBagCount) falls at the party's feet once the world runs; an item the world refuses waits for the next frame.
// A member whose open bag is past the bags there are now (a party of one's other tabs once another member joins)
// opens the first; the other tabs keep their items for when the member is alone again.
void dropBagOverflow(GameplayScreenRuntime &context)
{
    Party *pParty = context.party();
    IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return;
    }

    const int bagCount = pParty->rules().items.bagCount(*pParty);
    size_t dropped = 0;

    for (size_t memberIndex = 0; memberIndex < pParty->members().size(); ++memberIndex)
    {
        Character &member = *pParty->member(memberIndex);

        if (member.rulesetState.currentBag >= bagCount)
        {
            InventoryBags::openBag(member, 0, bagCount);
        }

        for (const InventoryItem &item : InventoryBags::takeOverflow(member))
        {
            GameplayHeldItemDropRequest request;
            request.item = item;
            request.sourceX = pWorldRuntime->partyX();
            request.sourceY = pWorldRuntime->partyY();
            request.sourceZ = pWorldRuntime->partyFootZ() + 40.0f;

            if (pWorldRuntime->dropHeldItemToWorld(request))
            {
                ++dropped;
            }
            else
            {
                member.rulesetState.storedBags[InventoryBags::OverflowBag].push_back(item);
            }
        }
    }

    if (dropped > 0)
    {
        context.setStatusBarEvent(Engine::trn("{count} item from the old bags did not fit and lie at your feet", "{count} items from the old bags did not fit and lie at your feet", uint64_t(int64_t(dropped)), {{"count", int64_t(dropped)}}));
    }
}

// Whether the pointer is over the layout element id.
bool pointerOverLayout(GameplayScreenRuntime &context, const GameplayInputFrame &input, const std::string &id)
{
    const GameplayScreenRuntime::HudLayoutElement *pLayout = context.findHudLayoutElement(id);
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> button = pLayout != nullptr
        ? context.resolveHudLayoutElement(id, input.screenWidth, input.screenHeight, pLayout->width, pLayout->height)
        : std::nullopt;
    return button && input.pointerX >= button->x && input.pointerX < button->x + button->width
        && input.pointerY >= button->y && input.pointerY < button->y + button->height;
}

// The bag buttons on a chest and over a shop's or chest's party inventory (rulesets with several bags): a click opens
// that bag of the active member (GameplayPartyOverlayInputController::openNestedInventoryBag).
void handleNestedInventoryBagButtons(GameplayScreenRuntime &context, const GameplayInputFrame &input)
{
    Party *pParty = context.party();

    if (!input.leftMouseButton.pressed || !GameplayPartyOverlayInputController::partyBagButtonsShown(context)
        || pParty == nullptr || pParty->activeMember() == nullptr)
    {
        return;
    }

    const int bagCount = pParty->rules().items.bagCount(*pParty);
    // The buttons name the bags of the open bag's tab.
    const int firstBag = InventoryBagOverview::firstBag(*pParty->activeMember());
    for (int bag = firstBag; bagCount > 1 && bag < std::min(bagCount, firstBag + InventoryBagOverview::Bags); ++bag)
    {
        if (pointerOverLayout(context, input, "ChestInventoryBag" + std::to_string(bag - firstBag + 1)))
        {
            GameplayPartyOverlayInputController::openNestedInventoryBag(context, bag);
            return;
        }
    }

    // A party of one's tabs, over a party inventory (shops and a chest's party view): as the inventory page's tabs.
    for (int tab = 0; GameplayHudOverlaySupport::nestedInventoryTabsShown(context)
             && tab < InventoryBags::tabCount(bagCount); ++tab)
    {
        if (pointerOverLayout(context, input, "ChestInventoryBagTab" + std::to_string(tab + 1)))
        {
            GameplayPartyOverlayInputController::openBagTab(context, tab);
            return;
        }
    }

    // The party's pouches, over a party inventory: the pouch's tab in the bags' place, its button again the bags.
    GameplayUiController::InventoryNestedOverlayState &overlay = context.inventoryNestedOverlay();

    const auto slots = GameplayHudOverlaySupport::pouchButtons(*pParty);

    for (size_t slot = 0; slot < slots.size(); ++slot)
    {
        const std::optional<ItemPouch> pouch = slots[slot];

        if (overlay.active && pouch
            && pointerOverLayout(context, input, "ChestInventoryPouch" + std::to_string(slot + 1)))
        {
            GameplayPartyOverlayInputController::togglePouchTab(context, *pouch);
            return;
        }
    }
}

// A hovered pouch button over a shop's or chest's party inventory names its pouch on the status bar, as on the
// inventory page; the text goes when the pointer leaves the buttons.
void handleNestedPouchHover(GameplayScreenRuntime &context, const GameplayInputFrame &input)
{
    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr || !context.inventoryNestedOverlay().active)
    {
        return;
    }

    const auto slots = GameplayHudOverlaySupport::pouchButtons(*pParty);
    std::string hoverText;

    for (size_t slot = 0; slot < slots.size() && hoverText.empty(); ++slot)
    {
        if (slots[slot] && pointerOverLayout(context, input, "ChestInventoryPouch" + std::to_string(slot + 1)))
        {
            hoverText = GameplayHudOverlaySupport::pouchHoverText(*pParty, *slots[slot]);
        }
    }

    context.setStatusBarHoverText(hoverText);
}

// A pouch's tab over a shop's or chest's party inventory scrolls by rows: the wheel over the grid and its scrollbar.
// True while the pointer drives the scrollbar, so the press does nothing else.
bool handleNestedPouchScroll(GameplayScreenRuntime &context, const GameplayInputFrame &input)
{
    GameplayUiController::InventoryNestedOverlayState &overlay = context.inventoryNestedOverlay();
    const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> grid =
        GameplayHudOverlaySupport::nestedPouchShown(context)
            ? context.resolveInventoryNestedOverlayGridArea(input.screenWidth, input.screenHeight)
            : std::nullopt;

    if (!grid)
    {
        overlay.pouch.thumbDragOffset.reset();
        return false;
    }

    if (input.mouseWheelDelta != 0.0f && input.pointerX >= grid->x && input.pointerX < grid->x + grid->width
        && input.pointerY >= grid->y && input.pointerY < grid->y + grid->height)
    {
        const int rows = int(std::lround(-input.mouseWheelDelta * 2.0f));
        GameplayHudOverlaySupport::scrollPouchView(context, overlay.pouch,
            rows != 0 ? rows : input.mouseWheelDelta > 0.0f ? -1 : 1);
    }

    return GameplayHudOverlaySupport::dragPouchScrollbar(context, overlay.pouch, *grid, input.pointerX,
        input.pointerY, input.leftMouseButton.held, input.leftMouseButton.pressed);
}

constexpr std::array<SDL_Scancode, 9> NumberHotkeyScancodes = {{
    SDL_SCANCODE_1,
    SDL_SCANCODE_2,
    SDL_SCANCODE_3,
    SDL_SCANCODE_4,
    SDL_SCANCODE_5,
    SDL_SCANCODE_6,
    SDL_SCANCODE_7,
    SDL_SCANCODE_8,
    SDL_SCANCODE_9
}};

constexpr std::array<SDL_Scancode, 9> KeypadNumberHotkeyScancodes = {{
    SDL_SCANCODE_KP_1,
    SDL_SCANCODE_KP_2,
    SDL_SCANCODE_KP_3,
    SDL_SCANCODE_KP_4,
    SDL_SCANCODE_KP_5,
    SDL_SCANCODE_KP_6,
    SDL_SCANCODE_KP_7,
    SDL_SCANCODE_KP_8,
    SDL_SCANCODE_KP_9
}};

bool isScancodeNewlyPressed(
    const GameplayInputFrame &input,
    const std::array<uint8_t, SDL_SCANCODE_COUNT> &previousKeyboardState,
    SDL_Scancode scancode)
{
    return scancode > SDL_SCANCODE_UNKNOWN
        && scancode < SDL_SCANCODE_COUNT
        && input.keyboardHeld[scancode]
        && previousKeyboardState[scancode] == 0;
}

bool isNumberHotkeyNewlyPressed(
    const GameplayInputFrame &input,
    const std::array<uint8_t, SDL_SCANCODE_COUNT> &previousKeyboardState,
    size_t numberIndex)
{
    if (numberIndex >= NumberHotkeyScancodes.size())
    {
        return false;
    }

    return isScancodeNewlyPressed(input, previousKeyboardState, NumberHotkeyScancodes[numberIndex])
        || isScancodeNewlyPressed(input, previousKeyboardState, KeypadNumberHotkeyScancodes[numberIndex]);
}

bool isHouseOccupantSelectionMode(const EventDialogContent &dialog)
{
    return !dialog.actions.empty()
        && std::all_of(
            dialog.actions.begin(),
            dialog.actions.end(),
            [](const EventDialogAction &action)
            {
                return action.kind == EventDialogActionKind::HouseProprietor
                    || action.kind == EventDialogActionKind::HouseExtraExit
                    || action.kind == EventDialogActionKind::HouseResident;
            });
}

const char *itemInspectSourceTypeName(GameplayUiController::ItemInspectSourceType sourceType)
{
    switch (sourceType)
    {
        case GameplayUiController::ItemInspectSourceType::None:
            return "none";
        case GameplayUiController::ItemInspectSourceType::Inventory:
            return "inventory";
        case GameplayUiController::ItemInspectSourceType::Equipment:
            return "equipment";
        case GameplayUiController::ItemInspectSourceType::WorldItem:
            return "world_item";
        case GameplayUiController::ItemInspectSourceType::Chest:
            return "chest";
        case GameplayUiController::ItemInspectSourceType::Corpse:
            return "corpse";
    }

    return "unknown";
}
} // namespace

void GameplayScreenController::updateSharedFrameState(
    GameplayScreenRuntime &context,
    int width,
    int height,
    float deltaSeconds,
    const GameplayScreenFrameUpdateConfig &config)
{
    context.fxService().syncProjectilePresentation();
    context.fxService().advanceGameplayScreenOverlay(deltaSeconds);
    dropBagOverflow(context);
    context.updatePartyPortraitAnimations(deltaSeconds);
    context.updateDelayedSpeechReactions(deltaSeconds);
    context.consumePendingPartyAudioRequests();
    announceExpiringPotionEffects(context);

    GameplayUiController::JournalScreenState &journalScreen = context.journalScreenState();

    if (journalScreen.active)
    {
        journalScreen.hoverAnimationElapsedSeconds += std::max(0.0f, deltaSeconds);
    }

    context.updateStatusBarEvent(deltaSeconds);

    updateRestOverlayProgress(context, deltaSeconds);

    const GameplayUiController::CharacterScreenState &characterScreen = context.characterScreenReadOnly();
    const bool characterInventoryVisible =
        characterScreen.open && characterScreen.page == GameplayUiController::CharacterPage::Inventory;
    if (!characterInventoryVisible)
    {
        context.interactionState().inventoryOpenHookExecuted = false;
    }
    else if (!context.interactionState().inventoryOpenHookExecuted)
    {
        IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
        EventRuntimeState *pEventRuntimeState = pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

        if (pWorldRuntime != nullptr && pEventRuntimeState != nullptr)
        {
            const std::optional<EventRuntimeState::ActiveHookContext> previousHookContext =
                pEventRuntimeState->activeHookContext;
            EventRuntimeState::ActiveHookContext hookContext = {};
            hookContext.kind = EventRuntimeHookKind::InventoryOpen;
            hookContext.inventorySource = static_cast<uint32_t>(characterScreen.source);
            hookContext.inventorySourceIndex = static_cast<uint32_t>(characterScreen.sourceIndex);
            hookContext.inventoryPage = static_cast<uint32_t>(characterScreen.page);
            pEventRuntimeState->activeHookContext = std::move(hookContext);
            pWorldRuntime->executeEventHooks(EventRuntimeHookKind::InventoryOpen);
            pEventRuntimeState->activeHookContext = previousHookContext;
        }

        context.interactionState().inventoryOpenHookExecuted = true;
    }

    GameplayHudOverlaySupport::updateCharacterInspectOverlay(context, width, height);
    GameplayHudOverlaySupport::updateCharacterDetailOverlay(context, width, height);
    GameplayHudOverlaySupport::updateSpellInspectOverlay(context, width, height);

    if (config.updateBuffInspectOverlay)
    {
        GameplayHudOverlaySupport::updateBuffInspectOverlay(context, width, height, true);
    }
    else
    {
        context.buffInspectOverlay() = {};
    }
}

bool GameplayScreenController::updateRenderedHudItemInspectOverlay(GameplayScreenRuntime &context, int width, int height)
{
    return GameplayHudOverlaySupport::tryPopulateItemInspectOverlayFromRenderedHudItems(context, width, height);
}

bool GameplayScreenController::canUpdateStandardHudItemInspectOverlayFromMouse(
    GameplayScreenRuntime &context,
    int width,
    int height,
    bool additionalBlock)
{
    if (width <= 0
        || height <= 0
        || additionalBlock
        || context.spellbookReadOnly().active
        || context.controlsScreenState().active
        || context.keyboardScreenState().active
        || context.menuScreenState().active
        || context.saveGameScreenState().active
        || context.loadGameScreenState().active)
    {
        return false;
    }

    return true;
}

bool GameplayScreenController::canUpdateStandardWorldInspectOverlayFromMouse(
    GameplayScreenRuntime &context,
    const GameplayStandardWorldInspectOverlayConfig &config)
{
    if (config.width <= 0
        || config.height <= 0
        || !config.worldReady
        || config.hasHeldItem
        || config.hasPendingSpellTarget
        || config.hasActiveLootView
        || GameplayModalOverlays::anyOpen(context)
        || context.activeEventDialog().isActive
        || context.characterScreenReadOnly().open
        || context.spellbookReadOnly().active
        || context.controlsScreenState().active
        || context.keyboardScreenState().active
        || context.menuScreenState().active
        || context.saveGameScreenState().active
        || context.loadGameScreenState().active)
    {
        return false;
    }

    // A solo run's bar key under the pointer shows its own popup.
    const GameplayInputFrame *pInput = context.currentGameplayInputFrame();

    if (pInput != nullptr && context.soloHud()
        && GameplaySoloHud::barSlotAt(context, config.width, config.height, pInput->pointerX, pInput->pointerY))
    {
        return false;
    }

    return true;
}

bool GameplayScreenController::canRunStandardGameplayAction(
    GameplayScreenRuntime &context,
    const GameplayStandardGameplayActionGateConfig &config)
{
    if (config.hasActiveLootView
        || config.hasPendingSpellCast
        || GameplayModalOverlays::anyOpen(context)
        || GameplaySoloBarSelector::armed(context)
        || context.activeEventDialog().isActive
        || context.spellbookReadOnly().active
        || context.restScreenState().active
        || context.menuScreenState().active
        || context.controlsScreenState().active
        || context.keyboardScreenState().active
        || context.saveGameScreenState().active
        || context.loadGameScreenState().active
        || context.journalScreenState().active)
    {
        return false;
    }

    if (config.blockOnCharacterScreen && context.characterScreenReadOnly().open)
    {
        return false;
    }

    if (config.blockOnHeldItem && config.hasHeldItem)
    {
        return false;
    }

    return true;
}

bool GameplayScreenController::canEnableGameplayMouseLook(
    GameplayScreenRuntime &context,
    const GameplayMouseLookEnableConfig &config)
{
    if (context.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return false;
    }

    if (config.hasPendingSpellTarget)
    {
        return false;
    }

    // The quick item ring or popup and the loot summary need the cursor.
    if (GameplayQuickItems::needsCursor(context) || GameplayModalOverlays::anyOpen(context)
        || GameplaySoloBarSelector::armed(context))
    {
        return false;
    }

    if (config.blockOnReadableScrollOverlay && context.readableScrollOverlayReadOnly().active)
    {
        return false;
    }

    if (config.blockOnUtilitySpellOverlay && context.utilitySpellOverlayReadOnly().active)
    {
        const bool inventoryTargetMode =
            context.utilitySpellOverlayReadOnly().mode
            == GameplayUiController::UtilitySpellOverlayMode::InventoryTarget;

        if (!inventoryTargetMode || !config.utilitySpellInventoryTargetKeepsMouseLook)
        {
            return false;
        }
    }

    return true;
}

void GameplayScreenController::updateStandardHudItemInspectOverlayFromMouse(
    GameplayScreenRuntime &context,
    const GameplayInputFrame &input,
    int width,
    int height,
    bool enabled)
{
    GameplayUiController::ItemInspectOverlayState &overlay = context.itemInspectOverlay();
    overlay = {};

    if (!enabled || width <= 0 || height <= 0)
    {
        return;
    }

    if (!input.rightMouseButton.held)
    {
        context.interactionState().itemInspectInteractionLatch = false;
        context.interactionState().itemInspectInteractionKey = 0;
        return;
    }

    if (updateRenderedHudItemInspectOverlay(context, width, height)
        || GameplayHudOverlaySupport::tryPopulateItemInspectOverlayFromSoloBar(context, width, height))
    {
        applySharedItemInspectSkillInteraction(context);
    }
}

void GameplayScreenController::applySharedItemInspectSkillInteraction(
    GameplayScreenRuntime &context)
{
    GameplayUiController::ItemInspectOverlayState &overlay = context.itemInspectOverlay();
    Party *pParty = context.party();
    const ItemTable *pItemTable = context.itemTable();

    if (!overlay.active
        || !overlay.hasItemState
        || pParty == nullptr
        || pItemTable == nullptr
        || overlay.sourceType == GameplayUiController::ItemInspectSourceType::None)
    {
        return;
    }

    const uint64_t interactionKey = itemInspectInteractionKey(overlay);

    if (context.interactionState().itemInspectInteractionLatch
        && context.interactionState().itemInspectInteractionKey == interactionKey)
    {
        return;
    }

    context.interactionState().itemInspectInteractionLatch = true;
    context.interactionState().itemInspectInteractionKey = interactionKey;

    std::string worldContext;
    const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();

    if (pWorldRuntime != nullptr)
    {
        const std::string sceneKind = pWorldRuntime->isIndoorMap() ? "indoor" : "outdoor";
        worldContext =
            " map=\"" + pWorldRuntime->mapName() + "\""
            + " scene_kind=" + sceneKind
            + " party=(" + std::to_string(pWorldRuntime->partyX())
            + "," + std::to_string(pWorldRuntime->partyY())
            + "," + std::to_string(pWorldRuntime->partyFootZ()) + ")"
            + " yaw=" + std::to_string(pWorldRuntime->gameplayCameraYawRadians())
            + " pitch=" + std::to_string(pWorldRuntime->gameplayCameraPitchRadians());
    }

    GAMEPLAY_DEBUG_TRACE(
        "item_inspect item_id=" + std::to_string(overlay.objectDescriptionId)
        + gameplayDebugTraceItemSummary(overlay.objectDescriptionId, pItemTable)
        + " source=" + itemInspectSourceTypeName(overlay.sourceType)
        + worldContext
        + " member_index=" + std::to_string(overlay.sourceMemberIndex)
        + " grid=(" + std::to_string(overlay.sourceGridX) + "," + std::to_string(overlay.sourceGridY) + ")"
        + " equipment_slot=" + std::to_string(static_cast<uint32_t>(overlay.sourceEquipmentSlot))
        + " world_item_index=" + std::to_string(overlay.sourceWorldItemIndex)
        + " loot_item_index=" + std::to_string(overlay.sourceLootItemIndex));

    const Character *pActiveMember = pParty->activeMember();
    const ItemDefinition *pItemDefinition = pItemTable->get(overlay.objectDescriptionId);

    if (pActiveMember == nullptr || pItemDefinition == nullptr)
    {
        return;
    }

    if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Inventory
        || overlay.sourceType == GameplayUiController::ItemInspectSourceType::Equipment)
    {
        const Character *pSourceMember = pParty->member(overlay.sourceMemberIndex);

        if (pSourceMember == nullptr || !GameMechanics::canAct(*pSourceMember))
        {
            return;
        }
    }

    const size_t activeMemberIndex = pParty->activeMemberIndex();
    bool reactionPlayed = false;
    const auto playSingleReaction =
        [&context, activeMemberIndex, &reactionPlayed](SpeechId speechId)
        {
            if (reactionPlayed)
            {
                return;
            }

            context.playSpeechReaction(activeMemberIndex, speechId, true);
            reactionPlayed = true;
        };

    const auto refreshOverlayItemState =
        [&context, pParty, &overlay]()
        {
            if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Inventory)
            {
                const Character *pSourceMember = pParty->member(overlay.sourceMemberIndex);

                if (pSourceMember == nullptr)
                {
                    return;
                }

                const InventoryItem *pItem = InventoryBags::itemInBagAt(*pParty, overlay.sourceMemberIndex,
                    overlay.sourceBag, overlay.sourceGridX, overlay.sourceGridY);

                if (pItem != nullptr)
                {
                    overlay.itemState = *pItem;
                }
            }
            else if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Equipment)
            {
                const std::optional<InventoryItem> item =
                    pParty->equippedItem(overlay.sourceMemberIndex, overlay.sourceEquipmentSlot);

                if (item.has_value())
                {
                    overlay.itemState = *item;
                }
            }
            else if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Chest)
            {
                IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
                const GameplayChestViewState *pChestView =
                    pWorldRuntime != nullptr ? pWorldRuntime->activeChestView() : nullptr;

                if (pChestView != nullptr && overlay.sourceLootItemIndex < pChestView->items.size())
                {
                    overlay.itemState = pChestView->items[overlay.sourceLootItemIndex].item;
                }
            }
            else if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Corpse)
            {
                IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
                const GameplayCorpseViewState *pCorpseView =
                    pWorldRuntime != nullptr ? pWorldRuntime->activeCorpseView() : nullptr;

                if (pCorpseView != nullptr && overlay.sourceLootItemIndex < pCorpseView->items.size())
                {
                    overlay.itemState = pCorpseView->items[overlay.sourceLootItemIndex].item;
                }
            }
            else if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::WorldItem)
            {
                IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
                GameplayWorldItemInspectState worldItemState = {};

                if (pWorldRuntime != nullptr
                    && pWorldRuntime->worldItemInspectState(overlay.sourceWorldItemIndex, worldItemState)
                    && !worldItemState.isGold)
                {
                    overlay.itemState = worldItemState.item;
                }
            }
        };

    const auto forceIdentifyWithoutReaction =
        [&context, &overlay](std::string &statusText) -> bool
        {
            return context.itemService().identifyInspectedItem(overlay, statusText);
        };

    const auto tryIdentifyWithSkill =
        [&context, activeMemberIndex, &overlay](std::string &statusText) -> bool
        {
            return context.itemService().tryIdentifyInspectedItem(overlay, activeMemberIndex, statusText);
        };

    const auto tryRepairWithSkill =
        [&context, activeMemberIndex, &overlay](std::string &statusText) -> bool
        {
            return context.itemService().tryRepairInspectedItem(overlay, activeMemberIndex, statusText);
        };

    // What lies in the players' shared pouch is the running world's: the game that runs it does what the look would.
    if (overlay.sourceType == GameplayUiController::ItemInspectSourceType::Inventory
        && overlay.sourceBag == InventoryBags::SharedPouchBag)
    {
        if (SharedPouch::needsLook(*pParty, overlay.itemState))
        {
            const bool able = SharedPouch::canLookOver(*pParty, overlay.itemState);
            playSingleReaction(overlay.itemState.broken ? (able ? SpeechId::RepairSuccess : SpeechId::RepairFail)
                    : able ? SpeechId::IdentifyWeakItem : SpeechId::IdentifyFailItem);
            context.playerCommands().sharedPouch(
                LocalPlayer, {SharedPouch::Operation::LookOver, {overlay.itemState}});
            refreshOverlayItemState();
        }

        return;
    }

    // A sealed spellbook (MAW) opens for an inspector with the mastery its book asks.
    if (context.itemService().tryOpenInspectedItem(overlay, activeMemberIndex))
    {
        refreshOverlayItemState();
        overlay.objectDescriptionId = overlay.itemState.objectDescriptionId;
        pItemDefinition = pItemTable->get(overlay.objectDescriptionId);

        if (pItemDefinition == nullptr)
        {
            return;
        }
    }

    if (!overlay.itemState.identified)
    {
        std::string statusText;

        if (!ItemRuntime::requiresIdentification(*pItemDefinition))
        {
            if (forceIdentifyWithoutReaction(statusText))
            {
                refreshOverlayItemState();
            }
        }
        else if (tryIdentifyWithSkill(statusText))
        {
            refreshOverlayItemState();
            const SpeechId speechId =
                pItemDefinition->value < 100 * (int(pActiveMember->level) + 5)
                    ? SpeechId::IdentifyWeakItem
                    : SpeechId::IdentifyGreatItem;
            playSingleReaction(speechId);
        }
        else if (!statusText.empty())
        {
            // "Identify Failed", or the rules' word on a failed try outside the bags (MAW's Austerity).
            context.setStatusBarEvent(statusText);
            playSingleReaction(SpeechId::IdentifyFailItem);
        }
    }

    if (overlay.itemState.broken)
    {
        std::string statusText;

        if (tryRepairWithSkill(statusText))
        {
            refreshOverlayItemState();
            playSingleReaction(SpeechId::RepairSuccess);
        }
        else if (statusText == Engine::tr("Repair Failed"))
        {
            context.setStatusBarEvent(statusText);
            playSingleReaction(SpeechId::RepairFail);
        }
    }
}

uint64_t GameplayScreenController::itemInspectInteractionKey(
    const GameplayUiController::ItemInspectOverlayState &overlay)
{
    uint64_t interactionKey = uint64_t(overlay.objectDescriptionId);
    interactionKey ^= uint64_t(overlay.sourceMemberIndex + 1) << 16;
    interactionKey ^= uint64_t(overlay.sourceGridX) << 24;
    interactionKey ^= uint64_t(overlay.sourceGridY) << 32;
    interactionKey ^= uint64_t(overlay.sourceEquipmentSlot) << 40;
    interactionKey ^= uint64_t(overlay.sourceWorldItemIndex) << 44;
    interactionKey ^= uint64_t(overlay.sourceLootItemIndex) << 48;
    interactionKey ^= uint64_t(overlay.sourceType) << 56;
    // The same cell of another bag in MAW's bag overview is another item.
    interactionKey ^= uint64_t(overlay.sourceBag) << 60;
    return interactionKey;
}

void GameplayScreenController::updateRestOverlayProgress(
    GameplayScreenRuntime &context,
    float deltaSeconds)
{
    GameplayUiController::RestScreenState &restScreen = context.restScreenState();

    if (!restScreen.active)
    {
        return;
    }

    const float safeDeltaSeconds = std::max(0.0f, deltaSeconds);
    restScreen.hourglassElapsedSeconds = std::fmod(
        restScreen.hourglassElapsedSeconds + safeDeltaSeconds, RestHourglassCycleSeconds);

    if (restScreen.mode == GameplayUiController::RestMode::None || context.worldRuntime() == nullptr)
    {
        return;
    }

    constexpr float ShortestRestAnimationSeconds = 0.25f;
    constexpr float LongestRestAnimationSeconds = 2.0f;
    constexpr float RestMinutesPerAnimationSecond = 360.0f;
    const float animationDurationSeconds = std::clamp(
        restScreen.totalMinutes / RestMinutesPerAnimationSecond,
        ShortestRestAnimationSeconds,
        LongestRestAnimationSeconds);
    const float gameMinutesPerSecond = animationDurationSeconds > 0.0f
        ? restScreen.totalMinutes / animationDurationSeconds
        : restScreen.totalMinutes;
    float advancedMinutes = std::min(
        restScreen.remainingMinutes,
        gameMinutesPerSecond * safeDeltaSeconds);
    const std::optional<float> minutesToAlarm = context.minutesToRestAlarm(advancedMinutes);
    if (minutesToAlarm)
    {
        advancedMinutes = *minutesToAlarm;
    }

    if (advancedMinutes > 0.0f)
    {
        IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
        pWorldRuntime->advanceGameMinutes(advancedMinutes);
        Party *pParty = context.party();
        if (pParty != nullptr)
        {
            pParty->advanceTimedStates(advancedMinutes * 60.0f);
        }
        restScreen.remainingMinutes = std::max(0.0f, restScreen.remainingMinutes - advancedMinutes);
    }

    if (minutesToAlarm)
    {
        context.interruptRestAction();
        return;
    }

    if (restScreen.remainingMinutes > 0.0f)
    {
        return;
    }

    context.completeRestAction(false);
}

void GameplayScreenController::handlePartyPortraitInput(
    GameplayScreenRuntime &context,
    const GameplayPartyPortraitInputConfig &config)
{
    GameplayHudInputController::handlePartyPortraitInput(context, config);
}

void GameplayScreenController::handleGameplayHudButtonInput(
    GameplayScreenRuntime &context,
    const GameplayHudButtonInputConfig &config)
{
    GameplayHudInputController::handleGameplayHudButtonInput(context, config);
}

GameplayUiOverlayInputResult GameplayScreenController::handleSharedOverlayInput(
    GameplayScreenRuntime &context,
    const GameplayInputFrame &input,
    const GameplayUiOverlayInputConfig &config)
{
    GameplayPartyOverlayInputController::openFirstBagsInOverview(context);
    handleNestedInventoryBagButtons(context, input);
    handleNestedPouchHover(context, input);
    handleNestedPouchScroll(context, input);
    GameplayUiOverlayInputResult result = GameplayUiOverlayOrchestrator::handleStandardOverlayInput(
        context,
        input,
        config);

    if (result.journalInputConsumed && !config.activeEventDialog)
    {
        context.resetDialogueOverlayInteractionState();
    }

    return result;
}

GameplayUiOverlayInputResult GameplayScreenController::handleStandardUiInput(
    GameplayScreenRuntime &context,
    const GameplayStandardUiInputConfig &config)
{
    GameplayInputFrame fallbackInput = {};

    if (config.pInputFrame == nullptr)
    {
        fallbackInput.screenWidth = config.width;
        fallbackInput.screenHeight = config.height;
        fallbackInput.pointerX = config.pointerX;
        fallbackInput.pointerY = config.pointerY;
        fallbackInput.mouseWheelDelta = config.mouseWheelDelta;
        fallbackInput.leftMouseButton.held = config.leftButtonPressed;
        fallbackInput.rightMouseButton.held = config.rightButtonPressed;

        if (config.pKeyboardState != nullptr)
        {
            for (int scancode = 0; scancode < SDL_SCANCODE_COUNT; ++scancode)
            {
                fallbackInput.keyboardHeld[scancode] = config.pKeyboardState[scancode];
            }
        }
    }

    const GameplayInputFrame &input =
        config.pInputFrame != nullptr ? *config.pInputFrame : fallbackInput;
    // A gamepad's D-pad steps over every button and item the open screen drew; the screens add what else they click.
    GameplayHudOverlaySupport::addRenderedGamepadTargets(context, input);
    const bool *pKeyboardState = input.keyboardState();
    IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    const bool hasActiveLootView =
        pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr);
    const bool activeEventDialog = context.activeEventDialog().isActive;
    const bool residentSelectionMode = isHouseOccupantSelectionMode(context.activeEventDialog());
    const bool spellbookActive = context.spellbookReadOnly().active;
    const bool characterScreenOpen = context.characterScreenReadOnly().open;
    const bool restActive = context.restScreenState().active;
    const bool menuActive = context.menuScreenState().active;
    const bool controlsActive = context.controlsScreenState().active;
    const bool keyboardActive = context.keyboardScreenState().active;
    const bool videoOptionsActive = context.videoOptionsScreenState().active;
    const bool saveGameActive = context.saveGameScreenState().active;
    const bool loadGameActive = context.loadGameScreenState().active;
    const bool journalActive = context.journalScreenState().active;
    const bool quickReferenceActive = context.quickReferenceScreenState().active;
    const bool houseShopActive = context.houseShopOverlay().active;
    const bool houseBankInputActive = context.houseBankState().inputActive();

    const bool requirePortraitGameplayReady =
        config.requireGameplayReadyForPortraitSelection
        && !activeEventDialog
        && !hasActiveLootView
        && !houseShopActive;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    const bool allowPortraitPointerInput =
        config.allowGameplayPointerInput
        || input.leftMouseButton.held
        || input.mobileTouchDragReleased
        || context.interactionState().partyPortraitClickLatch;
#else
    const bool allowPortraitPointerInput = config.allowGameplayPointerInput;
#endif

    const bool gameplayReadyForPortraitClicks =
        allowPortraitPointerInput
        && config.width > 0
        && config.height > 0
        && !config.blockPortraitInput
        && !spellbookActive
        && !restActive
        && !menuActive
        && !controlsActive
        && !keyboardActive
        && !videoOptionsActive
        && !saveGameActive
        && !loadGameActive
        && !journalActive
        && !quickReferenceActive
        && !houseBankInputActive;

    const GameplayPartyPortraitInputConfig portraitInputConfig{
        .screenWidth = config.width,
        .screenHeight = config.height,
        .pointerX = config.pointerX,
        .pointerY = config.pointerY,
        .leftButtonPressed = config.leftButtonPressed,
        .rightButtonPressed = input.rightMouseButton.held,
        .rightPressUsesHeldItem = config.rightPressUsesHeldItem,
        .touchItemReleased = input.mobileTouchDragReleased,
        .allowInput = gameplayReadyForPortraitClicks,
        .requireGameplayReady = requirePortraitGameplayReady,
        .hasActiveLootView = hasActiveLootView,
        .onPortraitActivated = config.onPortraitActivated,
    };

    // The quick item buttons and ring (the potion radial) take their clicks before the portraits and the HUD.
    const bool quickItemsAllowed = config.width > 0 && config.height > 0
        && !activeEventDialog && !characterScreenOpen && !spellbookActive && !hasActiveLootView && !restActive
        && !menuActive && !controlsActive && !keyboardActive && !videoOptionsActive && !saveGameActive
        && !loadGameActive && !journalActive && !quickReferenceActive && !houseShopActive && !houseBankInputActive
        && !GameplayModalOverlays::anyOpen(context)
        && context.currentHudScreenState() == GameplayHudScreenState::Gameplay;
    // A solo run's bar opens its slot selector on Ctrl and a key or a Ctrl click (not over an open potion popup).
    const bool soloBarClick = GameplaySoloBarSelector::handleBarInput(context, input, config.width, config.height,
        quickItemsAllowed && !GameplayQuickItems::needsCursor(context), config.allowGameplayPointerInput);
    // A long press on the touch Pet button opens the pets' orders ring (its tap is Attack, a HUD click).
    const bool petRingOpened = quickItemsAllowed
        && GameplayPetHud::handleLongPress(context, input, config.width, config.height);
    const bool quickItemClick = soloBarClick || petRingOpened
        || GameplayQuickItems::handleHudInput(context, input, config.width, config.height,
            quickItemsAllowed && !GameplaySoloBarSelector::isOpen(context), config.allowGameplayPointerInput);

    if (!input.mobileTouchDragReleased && !quickItemClick)
    {
        handlePartyPortraitInput(context, portraitInputConfig);
    }

    const bool canUsePartyNumberHotkeys =
        !config.blockPortraitInput
        && !GameplayUiController::characterScreenSearchActive(context.characterScreenReadOnly())
        && !GameplaySoloBarSelector::isOpen(context)
        && !spellbookActive
        && !restActive
        && !menuActive
        && !controlsActive
        && !keyboardActive
        && !videoOptionsActive
        && !saveGameActive
        && !loadGameActive
        && !journalActive
        && !quickReferenceActive
        && !houseBankInputActive;

    if (canUsePartyNumberHotkeys)
    {
        const GameplayPartyPortraitInputConfig portraitHotkeyConfig{
            .screenWidth = config.width,
            .screenHeight = config.height,
            .pointerX = config.pointerX,
            .pointerY = config.pointerY,
            .leftButtonPressed = false,
            .rightButtonPressed = false,
            .allowInput = true,
            .requireGameplayReady = requirePortraitGameplayReady,
            .hasActiveLootView = hasActiveLootView,
            .onPortraitActivated = config.onPortraitActivated,
        };

        const bool shiftHeld =
            input.isScancodeHeld(SDL_SCANCODE_LSHIFT) || input.isScancodeHeld(SDL_SCANCODE_RSHIFT);
        // The bag keys (by default 1-4) act on the inventory pages, with Shift or without it as the bag_number_keys
        // setting says; the numbers otherwise select a member. A held bag key that acts there keeps its number from
        // selecting a member on any frame of the press.
        const bool bagKeysEnabled = shiftHeld == GameplayPartyOverlayInputController::bagKeysNeedShift(context);
        bool bagKeyTaken = false;

        for (int bag = 0; bag < 4 && bagKeysEnabled; ++bag)
        {
            const GameplayButtonInputState &bagKey =
                input.action(KeyboardAction(size_t(KeyboardAction::Bag1) + size_t(bag)));

            if (bagKey.pressed)
            {
                bagKeyTaken = GameplayPartyOverlayInputController::openBagForKey(context, bag) || bagKeyTaken;
            }
            else if (bagKey.held && GameplayPartyOverlayInputController::bagKeysActive(context))
            {
                bagKeyTaken = true;
            }
        }

        // A party of one's tabs: Shift and 1-5 (zzMaw-MultiBag.lua:11-14); its bags need no Shift.
        if (shiftHeld && GameplayPartyOverlayInputController::bagTabsShown(context))
        {
            for (size_t tab = 0; tab < 5; ++tab)
            {
                if (isNumberHotkeyNewlyPressed(input, context.previousKeyboardState(), tab))
                {
                    GameplayPartyOverlayInputController::openBagTab(context, int(tab));
                }

                bagKeyTaken = bagKeyTaken || input.isScancodeHeld(NumberHotkeyScancodes[tab]);
            }
        }

        // MAW's crafting bag key (Shift+B by default, zzzMaw_CraftingBag.lua:49-55) on the inventory page: the
        // party's crafting pouch.
        if (shiftHeld && input.action(KeyboardAction::CraftingBag).pressed)
        {
            GameplayPartyOverlayInputController::togglePouchTab(context, ItemPouch::Crafting);
        }

        // The loot pouch's tab and the bags (G by default).
        if (input.action(KeyboardAction::LootPouch).pressed)
        {
            GameplayPartyOverlayInputController::togglePouchTab(context, ItemPouch::Loot);
        }

        // The held item to the loot pouch, or to its own pouch (T by default): trash out of the way.
        if (input.action(KeyboardAction::HeldItemToPouch).pressed)
        {
            GameplayPartyOverlayInputController::putHeldItemInPouch(context);
        }

        // A solo run's number keys drive its action bar (GameplayInputController), not the member selection.
        for (size_t memberIndex = 0; memberIndex < Party::MaxMembers && !context.soloHud(); ++memberIndex)
        {
            if (isNumberHotkeyNewlyPressed(input, context.previousKeyboardState(), memberIndex) && !bagKeyTaken)
            {
                GameplayHudInputController::activatePartyPortrait(context, memberIndex, portraitHotkeyConfig);
            }
        }
    }

    const bool allowGameplayHudPointerInput =
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        config.allowGameplayPointerInput
        || input.leftMouseButton.held
        || context.interactionState().gameplayHudClickLatch;
#else
        config.allowGameplayPointerInput;
#endif

    const bool canClickGameplayHudButtons =
        config.width > 0
        && config.height > 0
        && allowGameplayHudPointerInput
        && !config.blockHudButtonInput
        && !activeEventDialog
        && !characterScreenOpen
        && !spellbookActive
        && !hasActiveLootView
        && !restActive
        && !menuActive
        && !controlsActive
        && !keyboardActive
        && !videoOptionsActive
        && !saveGameActive
        && !loadGameActive
        && !journalActive
        && !quickReferenceActive
        && !houseShopActive
        && !houseBankInputActive
        && !quickItemClick;

    handleGameplayHudButtonInput(
        context,
        GameplayHudButtonInputConfig{
            .screenWidth = config.width,
            .screenHeight = config.height,
            .pointerX = config.pointerX,
            .pointerY = config.pointerY,
            .leftButtonPressed = config.leftButtonPressed,
            .allowInput = canClickGameplayHudButtons,
        });

    const bool canUseFollowerNumberHotkeys =
        !activeEventDialog
        && !characterScreenOpen
        && !spellbookActive
        && !hasActiveLootView
        && !restActive
        && !menuActive
        && !controlsActive
        && !keyboardActive
        && !videoOptionsActive
        && !saveGameActive
        && !loadGameActive
        && !journalActive
        && !quickReferenceActive
        && !houseShopActive
        && !houseBankInputActive
        && !context.inventoryNestedOverlay().active
        && !context.readableScrollOverlayReadOnly().active
        && !GameplayModalOverlays::anyOpen(context)
        && !context.utilitySpellOverlayReadOnly().active
        && !context.pendingSpellTargetActive();

    // Solo uses 6-9 for the action bar. A sixth member takes 6, shifting the first three followers to 7-9.
    const Party *pParty = context.partyReadOnly();
    if (canUseFollowerNumberHotkeys && !context.soloHud() && pParty != nullptr && pParty->npcFollowersActive())
    {
        constexpr std::array<KeyboardAction, 4> FollowerActions = {KeyboardAction::Follower1,
            KeyboardAction::Follower2, KeyboardAction::Follower3, KeyboardAction::Follower4};
        const size_t shift = pParty->memberCount() > 5 ? 1 : 0;
        for (size_t slot = 0; slot < FollowerActions.size(); ++slot)
        {
            const size_t numberIndex = slot + 5;
            const KeyboardAction action = FollowerActions[slot];
            const bool numberPressed = isNumberHotkeyNewlyPressed(input, context.previousKeyboardState(), numberIndex);
            if (!numberPressed && !input.action(action).pressed)
            {
                continue;
            }

            // Only the number shortcuts shift. A custom binding still addresses its named follower.
            const SDL_Scancode key = context.settingsSnapshot().keyboard.keyboardBinding(action);
            const bool numbered = numberPressed || key == NumberHotkeyScancodes[numberIndex]
                || key == KeypadNumberHotkeyScancodes[numberIndex];
            if (numbered && slot >= shift)
            {
                context.openFollowerNpcDialogueByIndex(slot - shift);
            }
            else if (!numbered && (shift == 0 || (key != SDL_SCANCODE_6 && key != SDL_SCANCODE_KP_6)))
            {
                context.openFollowerNpcDialogueByIndex(slot);
            }
            break;
        }
    }

    const bool canToggleJournal =
        !activeEventDialog
        && !hasActiveLootView
        && !restActive
        && !menuActive
        && !controlsActive
        && !keyboardActive
        && !videoOptionsActive
        && !saveGameActive
        && !loadGameActive
        && !context.inventoryNestedOverlay().active
        && !quickReferenceActive
        && !houseShopActive
        && !houseBankInputActive
        && !config.blockJournalToggle;

    // Keys typed into the journal or inventory search are text, not journal shortcuts.
    const bool journalTyping = GameplayUiController::journalSearchActive(context.journalScreenStateReadOnly())
        || GameplayUiController::characterScreenSearchActive(context.characterScreenReadOnly())
        || GameplayUiController::spellbookSearchActive(context.spellbookReadOnly())
        || GameplaySoloBarSelector::isOpen(context);
    const bool mapShortcutPressed = !journalTyping
        && (input.isScancodeHeld(SDL_SCANCODE_M) || input.action(KeyboardAction::MapBook).held)
        && !(input.action(KeyboardAction::SkillManaShield).held
            && GameplayPartyOverlayInputController::skillSwitchForAction(context, KeyboardAction::SkillManaShield));
    const bool storyShortcutPressed = !journalTyping && input.action(KeyboardAction::History).held
        && !(input.action(KeyboardAction::HoldBackMasteries).held
            && GameplayPartyOverlayInputController::masteryHoldBackActive(context))
        && !(input.action(KeyboardAction::HiveMind).held && GameplayHiveMind::available(context));
    const bool questsShortcutPressed = !journalTyping && input.action(KeyboardAction::QuestBook).held;
    const bool progressShortcutPressed =
        !journalTyping && input.action(KeyboardAction::OpenProgress).held && journalHasProgressTab(context);
    const bool zoomInPressed = !journalTyping && input.action(KeyboardAction::ZoomIn).held;
    const bool zoomOutPressed = !journalTyping && input.action(KeyboardAction::ZoomOut).held;

    const GameplayUiOverlayInputResult result = handleSharedOverlayInput(
        context,
        input,
        GameplayUiOverlayInputConfig{
            .hasActiveLootView = hasActiveLootView,
            .canToggleJournal = canToggleJournal,
            .mapShortcutPressed = mapShortcutPressed,
            .storyShortcutPressed = storyShortcutPressed,
            .questsShortcutPressed = questsShortcutPressed,
            .progressShortcutPressed = progressShortcutPressed,
            .zoomInPressed = zoomInPressed,
            .zoomOutPressed = zoomOutPressed,
            .mouseWheelDelta = input.mouseWheelDelta,
            .activeEventDialog = activeEventDialog,
            .residentSelectionMode = residentSelectionMode,
            .restActive = restActive,
            .menuActive = menuActive,
            .controlsActive = controlsActive,
            .keyboardActive = keyboardActive,
            .videoOptionsActive = videoOptionsActive,
            .saveGameActive = saveGameActive,
            .quickReferenceActive = quickReferenceActive,
            .spellbookActive = spellbookActive,
            .characterScreenOpen = characterScreenOpen,
        });

    if (input.mobileTouchDragReleased)
    {
        handlePartyPortraitInput(context, portraitInputConfig);
    }

    return result;
}

GameplayStandardWorldInputGateResult GameplayScreenController::gateStandardWorldInput(
    GameplayScreenRuntime &context,
    const GameplayStandardWorldInputGateConfig &config)
{
    // A window over play (the loot summary, the menu ring, the formation builder, the solo bar's slot selector)
    // pauses the game and takes the pointer.
    if (const GameplayModalOverlays::Overlay *pOverlay = GameplayModalOverlays::open(context))
    {
        if (config.pInputFrame != nullptr)
        {
            pOverlay->handleInput(
                context, *config.pInputFrame, config.pInputFrame->screenWidth, config.pInputFrame->screenHeight);
        }

        return {.blocked = true};
    }

    // Held Ctrl over the solo bar pauses the game while the player picks a key; letting go resumes it.
    if (GameplaySoloBarSelector::armed(context))
    {
        const GameplayInputFrame *pInput = config.pInputFrame;

        if (pInput != nullptr
            && (pInput->isScancodeHeld(SDL_SCANCODE_LCTRL) || pInput->isScancodeHeld(SDL_SCANCODE_RCTRL)))
        {
            return {.blocked = true};
        }

        GameplaySoloBarSelector::disarm(context);
    }

    if (config.blockOnDialogue && context.activeEventDialog().isActive)
    {
        return {.blocked = true};
    }

    if (config.blockOnRest && context.restScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnSpellbook && context.spellbookReadOnly().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnUtilitySpellOverlay && context.utilitySpellOverlayReadOnly().active)
    {
        const bool inventoryTargetMode =
            context.utilitySpellOverlayReadOnly().mode
            == GameplayUiController::UtilitySpellOverlayMode::InventoryTarget;

        if (!inventoryTargetMode || !config.utilitySpellInventoryTargetKeepsWorldInput)
        {
            if (!inventoryTargetMode && config.pInputFrame != nullptr)
            {
                handleUtilitySpellOverlayInput(
                    context,
                    *config.pInputFrame);

                return {.blocked = true, .utilitySpellOverlayHandled = true};
            }

            return {.blocked = true};
        }
    }

    if (config.blockOnSaveGame && context.saveGameScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnLoadGame && context.loadGameScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnControls && context.controlsScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnKeyboard && context.keyboardScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnVideoOptions && context.videoOptionsScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnMenu && context.menuScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnCharacterScreen && context.characterScreenReadOnly().open)
    {
        return {.blocked = true};
    }

    if (config.blockOnJournal && context.journalScreenState().active)
    {
        return {.blocked = true};
    }

    if (config.blockOnQuickReference && context.quickReferenceScreenState().active)
    {
        return {.blocked = true};
    }

    // The basebar's potion or scroll popup pauses the game, as the inventory does.
    if (GameplayQuickItems::popupOpen(context))
    {
        return {.blocked = true};
    }

    // A scroll left open until a click keeps the world paused; the click (press and release) only closes it.
    if (context.itemService().keepScrollUntilClick(config.pInputFrame != nullptr
            && (config.pInputFrame->leftMouseButton.held || config.pInputFrame->rightMouseButton.held)))
    {
        return {.blocked = true};
    }

    if (config.clearCharacterOverlayInputState)
    {
        context.resetCharacterOverlayInteractionState();
    }

    if (config.closeReadableScrollOverlay
        && !context.itemService().readableScrollOverlayHeldByRightButton(
            config.pInputFrame != nullptr && config.pInputFrame->rightMouseButton.held))
    {
        context.itemService().closeReadableScrollOverlay();
    }

    return {};
}

GameplayStandardWorldInteractionFrameState GameplayScreenController::captureStandardWorldInteractionFrameState(
    GameplayScreenRuntime &context)
{
    return GameplayStandardWorldInteractionFrameState{
        .restActiveBeforeInput = context.restScreenState().active,
        .menuActiveBeforeInput = context.menuScreenState().active,
        .controlsActiveBeforeInput = context.controlsScreenState().active,
        .keyboardActiveBeforeInput = context.keyboardScreenState().active,
        .videoOptionsActiveBeforeInput = context.videoOptionsScreenState().active,
        .saveGameActiveBeforeInput = context.saveGameScreenState().active,
        .loadGameActiveBeforeInput = context.loadGameScreenState().active,
        .journalActiveBeforeInput = context.journalScreenState().active,
        .quickReferenceActiveBeforeInput = context.quickReferenceScreenState().active,
    };
}

bool GameplayScreenController::isStandardWorldInteractionBlockedForFrame(
    GameplayScreenRuntime &context,
    const GameplayStandardWorldInteractionFrameGateConfig &config)
{
    return config.hasActiveLootView
        || context.activeEventDialog().isActive
        || context.characterScreenReadOnly().open
        || context.spellbookReadOnly().active
        || config.state.restActiveBeforeInput
        || context.restScreenState().active
        || config.state.menuActiveBeforeInput
        || context.menuScreenState().active
        || config.state.controlsActiveBeforeInput
        || context.controlsScreenState().active
        || config.state.keyboardActiveBeforeInput
        || context.keyboardScreenState().active
        || config.state.videoOptionsActiveBeforeInput
        || context.videoOptionsScreenState().active
        || config.state.saveGameActiveBeforeInput
        || context.saveGameScreenState().active
        || config.state.loadGameActiveBeforeInput
        || context.loadGameScreenState().active
        || config.state.journalActiveBeforeInput
        || context.journalScreenState().active
        || config.state.quickReferenceActiveBeforeInput
        || context.quickReferenceScreenState().active;
}

void GameplayScreenController::renderStandardUi(
    GameplayScreenRuntime &context,
    int width,
    int height,
    const GameplayStandardUiRenderConfig &config)
{
    if (!config.renderGameplayHud)
    {
        return;
    }

    IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    const bool hasActiveLootView =
        pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr);
    const bool renderChestUi =
        hasActiveLootView && pWorldRuntime != nullptr && pWorldRuntime->activeChestView() != nullptr;
    const bool deferDialogueShopInventoryOverlay =
        context.inventoryNestedOverlay().active
        && (context.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopDisplay
            || context.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell
            || context.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopIdentify
            || context.inventoryNestedOverlay().mode == GameplayUiController::InventoryNestedOverlayMode::ShopRepair)
        && context.currentHudScreenState() == GameplayHudScreenState::Dialogue;
    renderSharedOverlays(
        context,
        width,
        height,
        GameplayScreenRenderConfig{
            .base =
                GameplayUiOverlayRenderConfig{
                    .canRenderHudOverlays = config.canRenderHudOverlays,
                    .hasActiveLootView = hasActiveLootView,
                    .activeEventDialog = context.activeEventDialog().isActive,
                    .renderGameplayMouseLookOverlay = config.renderGameplayMouseLookOverlay,
                    .renderChestBelowHud = renderChestUi,
                    .renderChestAboveHud = renderChestUi,
                    .renderInventoryBelowHud = !deferDialogueShopInventoryOverlay,
                    .renderInventoryAboveHud = renderChestUi,
                    .renderDialogueBelowHud = true,
                    .renderDialogueAboveHud = true,
                    .renderCharacterBelowHud = true,
                    .renderCharacterAboveHud = true,
                    .renderItemInspectOverlay = !deferDialogueShopInventoryOverlay,
                    .renderDebugDialogueFallback = config.renderDebugFallbacks,
                },
            .renderDeferredInventoryOverlay = deferDialogueShopInventoryOverlay,
            .renderActorInspectOverlay = config.renderActorInspectOverlay,
        });

}

void GameplayScreenController::processStandardUiFrame(
    GameplayScreenRuntime &context,
    int width,
    int height,
    float deltaSeconds,
    const GameplayStandardUiFrameConfig &config)
{
    updateSharedFrameState(context, width, height, deltaSeconds, config.frame);
    const bool updateHudItemInspectOverlay =
        config.updateHudItemInspectOverlayFromMouse
        && canUpdateStandardHudItemInspectOverlayFromMouse(
            context,
            width,
            height,
            config.blockHudItemInspectOverlayFromMouseUpdate);
    updateStandardHudItemInspectOverlayFromMouse(
        context,
        config.input.pInputFrame != nullptr ? *config.input.pInputFrame : GameplayInputFrame{},
        width,
        height,
        updateHudItemInspectOverlay);
    GameplayInputController::handleStandardUiHotkeys(context, config.hotkeys);
    handleStandardUiInput(context, config.input);
    renderStandardUi(context, width, height, config.render);

    const bool *pKeyboardState = config.hotkeys.pKeyboardState != nullptr
        ? config.hotkeys.pKeyboardState
        : config.input.pKeyboardState;
    context.updatePreviousKeyboardStateSnapshot(pKeyboardState);
}

GameplayUiOverlayInputResult GameplayScreenController::processStandardUiInputFrame(
    GameplayScreenRuntime &context,
    const GameplayStandardUiInputFrameConfig &config)
{
    GameplayInputController::handleStandardUiHotkeys(context, config.hotkeys);
    const GameplayUiOverlayInputResult result = handleStandardUiInput(context, config.input);
    const bool *pKeyboardState = config.hotkeys.pKeyboardState != nullptr
        ? config.hotkeys.pKeyboardState
        : config.input.pKeyboardState;
    context.updatePreviousKeyboardStateSnapshot(pKeyboardState);
    return result;
}

void GameplayScreenController::handleUtilitySpellOverlayInput(
    GameplayScreenRuntime &context,
    const GameplayInputFrame &input)
{
    GameplayPartyOverlayInputController::handleUtilitySpellOverlayInput(
        context,
        input);
}

void GameplayScreenController::renderSharedOverlays(
    GameplayScreenRuntime &context,
    int width,
    int height,
    const GameplayScreenRenderConfig &config)
{
    const bool collectPerformanceDiagnostics = context.settingsSnapshot().performanceTrace;
    const uint64_t totalBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    std::optional<GameplayUiOverlayFramePerformanceDiagnostics> diagnostics;

    if (collectPerformanceDiagnostics)
    {
        diagnostics.emplace();
    }

    GameplayUiOverlayOrchestrator::renderStandardOverlays(
        context,
        width,
        height,
        config.base,
        diagnostics.has_value() ? &*diagnostics : nullptr);
    uint64_t stageBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    const auto recordStage =
        [&](uint64_t GameplayUiOverlayFramePerformanceDiagnostics::*pField)
        {
            if (!diagnostics.has_value())
            {
                return;
            }

            const uint64_t nowTickCount = SDL_GetTicksNS();
            diagnostics.value().*pField += nowTickCount - stageBeginTickCount;
            stageBeginTickCount = nowTickCount;
        };
    const auto finishDiagnostics =
        [&]()
        {
            if (diagnostics.has_value())
            {
                diagnostics->collected = true;
                diagnostics->totalNanoseconds = SDL_GetTicksNS() - totalBeginTickCount;
                context.gameplayUiRuntime().setLastOverlayFramePerformanceDiagnostics(*diagnostics);
            }
        };

    if (!config.base.canRenderHudOverlays)
    {
        finishDiagnostics();
        return;
    }

    if (config.renderDeferredInventoryOverlay)
    {
        GameplayHudOverlayRenderer::renderInventoryNestedOverlay(context, width, height, false);
        GameplayUiRenderer::renderMobileInspectButton(context, width, height);
        GameplayPartyOverlayRenderer::renderItemInspectOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::deferredInventoryNanoseconds);

    if (config.renderUtilitySpellOverlay)
    {
        GameplayPartyOverlayRenderer::renderUtilitySpellOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::utilitySpellNanoseconds);

    if (config.renderCharacterInspectOverlay)
    {
        GameplayPartyOverlayRenderer::renderCharacterInspectOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::characterInspectNanoseconds);

    if (config.renderBuffInspectOverlay)
    {
        GameplayPartyOverlayRenderer::renderBuffInspectOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::buffInspectNanoseconds);

    if (config.renderCharacterDetailOverlay)
    {
        GameplayPartyOverlayRenderer::renderCharacterDetailOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::characterDetailNanoseconds);

    if (config.renderActorInspectOverlay)
    {
        GameplayPartyOverlayRenderer::renderActorInspectOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::actorInspectNanoseconds);

    if (config.renderSpellInspectOverlay)
    {
        GameplayPartyOverlayRenderer::renderSpellInspectOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::spellInspectNanoseconds);

    if (config.renderReadableScrollOverlay)
    {
        GameplayPartyOverlayRenderer::renderReadableScrollOverlay(context, width, height);
    }
    recordStage(&GameplayUiOverlayFramePerformanceDiagnostics::readableScrollNanoseconds);

    finishDiagnostics();
}
} // namespace OpenYAMM::Game
