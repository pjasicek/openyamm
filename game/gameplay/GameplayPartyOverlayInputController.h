#pragma once

#include "game/app/KeyboardBindings.h"

#include <SDL3/SDL_scancode.h>

#include <cstddef>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
struct GameplayInputFrame;
enum class ItemPouch : uint8_t;
struct InventoryItem;
struct GameplayTownPortalDestination;
struct PartySpellCastRequest;
class GameplayScreenRuntime;
class Party;

class GameplayPartyOverlayInputController
{
public:
    static void handleUtilitySpellOverlayInput(
        GameplayScreenRuntime &context,
        const GameplayInputFrame &input);
    // The cast that takes the party through a Dimension Door: free, to the door's landing for this party.
    static void applyDimensionDoor(
        PartySpellCastRequest &request,
        const Party *pParty,
        const GameplayTownPortalDestination &door);
    static bool isDimensionDoorRequest(const PartySpellCastRequest &request);
    static void handleSpellbookOverlayInput(
        GameplayScreenRuntime &context,
        const GameplayInputFrame &input);
    static void handleCharacterOverlayInput(
        GameplayScreenRuntime &context,
        const GameplayInputFrame &input);
    // The skill the action switches on or off on the open skills page (MAW's Cover, P, and Mana Shield, M) when the
    // party member shown has it; while it does, its key's other uses (Adventurer's Inn, map) wait.
    static std::optional<std::string> skillSwitchForAction(GameplayScreenRuntime &context, KeyboardAction action);
    // Flips the shown character's skill switch (MAW's Cover and Mana Shield) or Elementalist rotation, with a status
    // line; false when there is none to flip.
    static bool toggleSkillSwitch(GameplayScreenRuntime &context, const std::string &skill);
    static bool toggleSkillRotation(GameplayScreenRuntime &context);
    // Whether the hold-back key (MAW's Austerity: H holds back the Spellstrike divisor masteries) works now: the
    // character screen open on its stats or skills page, a party member shown, rules with the key. While it does,
    // the key's other uses (History) wait.
    static bool masteryHoldBackActive(GameplayScreenRuntime &context);
    // Opens the Workbench (alchemy and crafting) on the open inventory, as its button does; false while an item is
    // held, which it says.
    static bool openWorkbench(GameplayScreenRuntime &context);
    // MAW's multibag keys (the Bag 1-4 actions, zzMaw-MultiBag.lua:38-67) for bag `bag` (0-3) of the open bag's tab: on
    // the inventory page the bag zooms (again, back to the overview); in a shop's or chest's inventory as
    // openNestedInventoryBag. True when the key acted there, so it does not also select a party member.
    static bool openBagForKey(GameplayScreenRuntime &context, int bag);
    // Whether the inventory page, a chest or a shop's or chest's party inventory has tabs now (a party of one with more
    // than four bags, InventoryBags::TabBags): their buttons and Shift+1-5.
    static bool bagTabsShown(const GameplayScreenRuntime &context);
    // A tab's button or Shift and its number (zzMaw-MultiBag.lua:11-14): the same bag of tab `tab` (0-based) opens.
    // True when it acted.
    static bool openBagTab(GameplayScreenRuntime &context, int tab);
    // A bag's button or key over a chest's or shop's party inventory: the active member's bag opens. A shop zooms it
    // from its bag overview, and the zoomed bag's button or key goes back to the overview.
    static void openNestedInventoryBag(GameplayScreenRuntime &context, int bag);
    // While a bag overview shows (the inventory page's or a shop's), every member's first bag of the open tab is the
    // open one, so what is put into a member fills the bags in order.
    static void openFirstBagsInOverview(GameplayScreenRuntime &context);
    // Whether a chest or a shop's or chest's party inventory shows the bag buttons (ChestInventoryBag1-4) now.
    static bool partyBagButtonsShown(const GameplayScreenRuntime &context);
    // Whether the bag keys act now: several bags, and a chest, a shop's or chest's inventory or the inventory page.
    static bool bagKeysActive(const GameplayScreenRuntime &context);
    // Whether the bag keys act only with Shift held, so that the numbers alone select a member: MAW's way and the
    // default of the bag_number_keys setting, in a party of more than one (zzMaw-MultiBag.lua:3-25).
    static bool bagKeysNeedShift(const GameplayScreenRuntime &context);
    // Shows one of the party's pouches on the inventory page or a shop's or chest's party inventory in the bags' place
    // (its endless tab), or the bags again when it shows already. False, with nothing changed, elsewhere or under rules
    // without pouches.
    static bool togglePouchTab(GameplayScreenRuntime &context, ItemPouch pouch);
    // Escape over a shop's or chest's party inventory showing a pouch: back to the bags. False, with nothing changed,
    // when none shows or an event's window covers the chest (the window takes the Escape).
    static bool closeNestedPouchFromEscape(GameplayScreenRuntime &context);
    // The Adventurers' Inn roster's first member after a wheel step: a notch is a row of two, down for a negative
    // delta, starting at a row's first member except at an odd list's end.
    static size_t adventurersInnScrollAfterWheel(size_t offset, size_t memberCount, float wheelDelta);
    // The Held Item to Pouch key (T by default) on the inventory page or a shop's or chest's party inventory, while the
    // party has the loot pouch (the Gameplay setting New loot pouch, or a ruleset with pouches): the held item goes to
    // the loot pouch, or to its own pouch when it has one (Party::pouchFor: potions, reagents, quest items). True
    // when it acted, with a status line saying where the item went or that the pouch is full. On the shared pouch's tab
    // it is for that pouch: the held item, or with an empty hand all new loot.
    static bool putHeldItemInPouch(GameplayScreenRuntime &context);
    // A click on the players' shared pouch, over one of its items or none: the held item goes in, or the item comes
    // out into the bags. The game that runs the world does it (PlayerCommands::sharedPouch).
    static void clickSharedPouch(GameplayScreenRuntime &context, const InventoryItem *pItem);
};
} // namespace OpenYAMM::Game
