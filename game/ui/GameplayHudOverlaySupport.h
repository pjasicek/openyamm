#pragma once

#include "game/items/ItemSearch.h"

#include <array>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayInputFrame;
class Party;
struct Character;
struct InventoryItem;
struct ItemDefinition;
enum class ItemPouch : uint8_t;
struct GameplayHudBatchQuad;
struct GameplayHudTextureHandle;
struct GameplayResolvedHudLayoutElement;
struct InventoryPouchViewState;

namespace InventoryBagOverview
{
struct Slot;
}

class GameplayHudOverlaySupport
{
public:
    // Time left on a buff or effect for popups: "1h 5m", "3m 20s", "45s", or "Constant".
    static std::string formatRemainingDuration(float remainingSeconds);

    // The topmost rendered item whose picture is opaque under the pointer (wholeAreaHits: its whole rect).
    static bool tryPopulateItemInspectOverlayFromRenderedHudItems(GameplayScreenRuntime &context, int width, int height);
    // A solo run's bar key under the held right button that holds a potion or scroll (the one it would use) or a
    // weapon (the equipped one it attacks with or swaps to).
    static bool tryPopulateItemInspectOverlayFromSoloBar(GameplayScreenRuntime &context, int width, int height);
    // Whose level, set pieces and comparison the item popup shows: the owner of an item in a bag or worn (also at the
    // Adventurers' Inn, where memberIndex is empty), else the member the open screen shows, which is the active one in
    // a shop, a chest and the world.
    struct ItemInspectViewer
    {
        const Character *pCharacter = nullptr;
        std::optional<size_t> memberIndex;
    };
    static ItemInspectViewer itemInspectViewer(const GameplayScreenRuntime &context);

    static void updateCharacterInspectOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height);

    static void updateBuffInspectOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height,
        bool showGameplayHud);

    static void updateCharacterDetailOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height);

    static void updateSpellInspectOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height);

    // Inventory and chests always show broken items. Holding inspect or Show Unidentified Items adds blue.
    static bool showsUnidentifiedItems(const GameplayScreenRuntime &context);
    static uint32_t itemStateTint(
        const InventoryItem *pItem,
        const ItemDefinition *pDefinition,
        bool showUnidentified);
    static void submitItemTintOverlay(
        GameplayScreenRuntime &context,
        const GameplayHudTextureHandle &texture,
        float x,
        float y,
        float width,
        float height,
        bool rotatedCounterClockwise,
        uint32_t colorAbgr,
        const GameplayResolvedHudLayoutElement *pClip = nullptr);

    // A glow around an item's icon in the colour the rules give its name (MAW's rarities, none for Common), else teal for
    // an artifact, relic or special item, drawn just before the icon: its silhouette in that colour in two rings around
    // it, clipped to pClip when given. GameplayScreenRuntime::itemRarityGlowShown applies the setting.
    // showsCraftPreview: whether item popups add, in grey, what crafting would add to the item next (rules with
    // crafting: MAW). The craft_preview setting: always, while the Show Craftable Stats key is held, or never.
    static bool showsCraftPreview(GameplayScreenRuntime &context);
    static void renderContrabandMark(GameplayScreenRuntime &context, float right, float top, float cellSize);
    static void renderItemRarityGlow(
        GameplayScreenRuntime &context,
        const InventoryItem &item,
        const GameplayHudTextureHandle &icon,
        float x,
        float y,
        float width,
        float height,
        float scale,
        const GameplayResolvedHudLayoutElement *pClip = nullptr);

    // The inventory page shows the bag overview (InventoryBagOverview): a ruleset with several bags, desktop, a party
    // member (not the Adventurers' Inn roster) and no bag zoomed; a spell picking an inventory item shows the open bag
    // at full size.
    static bool bagOverviewActive(const GameplayScreenRuntime &context);
    // A shop's party inventory (display, sell, identify, repair) shows the bag overview too: several bags, desktop and
    // no bag zoomed with its button.
    static bool shopBagOverviewActive(const GameplayScreenRuntime &context);
    // A shop's or chest's party inventory shows the tab buttons (ChestInventoryBagTab1-5): a party of one with more
    // than four bags, as the inventory page's CharacterInventoryTab1-5.
    static bool nestedInventoryTabsShown(const GameplayScreenRuntime &context);
    // The inventory page shows the tab buttons (CharacterInventoryTab1-5): a party of one with more than four bags
    // (InventoryBags::TabBags) and not the Adventurers' Inn roster.
    static bool inventoryTabsShown(const GameplayScreenRuntime &context);
    // The item search's box (CharacterInventorySearch), starting after the tab buttons while they show and ending
    // before the shared pouch's button while that shows.
    static std::optional<GameplayResolvedHudLayoutElement> inventorySearchBox(
        const GameplayScreenRuntime &context,
        int width,
        int height);
    // The party's pouch the inventory page shows in the bags' place (the hammer and potion buttons; rulesets with
    // pouches, not the Adventurers' Inn roster nor while a spell picks its item), or none.
    static std::optional<ItemPouch> inventoryPouchShown(const GameplayScreenRuntime &context);
    // The same for a chest's or shop's party inventory.
    static std::optional<ItemPouch> nestedPouchShown(const GameplayScreenRuntime &context);
    // The row a pouch's view starts at, kept inside what its items allow (InventoryBagOverview::pouchMaximumFirstRow;
    // a page further while an item is held, to reach free rows).
    static int pouchFirstRow(
        const GameplayScreenRuntime &context,
        const InventoryPouchViewState &view,
        ItemPouch pouch);
    static int pouchMaximumFirstRow(const GameplayScreenRuntime &context, ItemPouch pouch);
    // The slot of the pouch `view` shows inside `grid`, at its scroll position.
    static InventoryBagOverview::Slot pouchSlot(
        const GameplayScreenRuntime &context,
        const InventoryPouchViewState &view,
        ItemPouch pouch,
        const GameplayResolvedHudLayoutElement &grid);
    // A pouch tab's frame inside `grid`: the backdrop, the cells' surface without dividers and the scrollbar.
    static void renderPouchFrame(
        GameplayScreenRuntime &context,
        const GameplayResolvedHudLayoutElement &grid,
        const InventoryBagOverview::Slot &slot,
        int maximumFirstRow);
    // Scrolls the pouch `view` shows by rows; and drags its scrollbar's thumb while the button is held (a press on
    // the track starts it). True while the pointer drives the scrollbar.
    static void scrollPouchView(
        const GameplayScreenRuntime &context,
        InventoryPouchViewState &view,
        int rows);
    static bool dragPouchScrollbar(
        const GameplayScreenRuntime &context,
        InventoryPouchViewState &view,
        const GameplayResolvedHudLayoutElement &grid,
        float pointerX,
        float pointerY,
        bool buttonHeld,
        bool buttonPressed);
    // The bag overview's frame (InventoryBagOverview) inside `grid`: the four bags' surfaces and edges, a bronze
    // divider between them; renderBag draws each bag's items on its slot.
    static void renderBagOverview(
        GameplayScreenRuntime &context,
        const GameplayResolvedHudLayoutElement &grid,
        const Character &character,
        const std::function<void(const InventoryBagOverview::Slot &, uint8_t)> &renderBag);

    struct InventoryCell
    {
        uint8_t bag = 0;
        uint8_t gridX = 0;
        uint8_t gridY = 0;
    };

    // The active member's bag and cell under the point in a chest's or shop's party inventory: on one of the four bags
    // of the shop's overview, else on the open bag's full-size grid; none off the grids.
    static std::optional<InventoryCell> nestedInventoryCellAt(
        const GameplayScreenRuntime &context,
        int width,
        int height,
        float x,
        float y);
    // For a gamepad's D-pad (GameplayInputFrame::addGamepadTarget): the buttons and items the screens drew last frame,
    // not those of the gameplay HUD under them. An item's target is the opaque pixel of its picture nearest its middle
    // that no item drawn over it covers, where a click or the X button's inspection finds it.
    static void addRenderedGamepadTargets(const GameplayScreenRuntime &context, const GameplayInputFrame &input);
    // Every cell of a grid as a D-pad target, for an item in hand to go to any of them.
    static void addGamepadCellTargets(const GameplayInputFrame &input, float x, float y, float width, float height,
        int columns, int rows);
    static void addGamepadCellTargets(const GameplayInputFrame &input, const InventoryBagOverview::Slot &slot);
    // The cells of the party's inventory beside a chest or in a shop, as nestedInventoryCellAt finds them.
    static void addNestedInventoryGamepadCells(
        const GameplayScreenRuntime &context, const GameplayInputFrame &input, int width, int height);
    // The inventory's item search while it filters (the inventory page, something typed), parsed; none otherwise.
    static std::optional<ItemSearch::Query> inventorySearchQuery(const GameplayScreenRuntime &context);
    // What the item search looks through, in lower case: the item's name, type and rarity, its enchantments and the
    // rules' popup lines (MAW's stats and affixes) as `pViewer` reads them; only the name and type while it is not
    // identified.
    static std::string itemSearchText(
        const GameplayScreenRuntime &context,
        const InventoryItem &item,
        const Character *pViewer);
    // Draws an inventory icon faded, for an item the search leaves out, clipped to pClip when given.
    static void renderSearchDimmedItem(
        GameplayScreenRuntime &context,
        const GameplayHudTextureHandle &icon,
        float x,
        float y,
        float width,
        float height,
        const GameplayResolvedHudLayoutElement *pClip = nullptr);
    // Cuts the quad to pClip on screen (a scissor); nothing when pClip is null.
    static void clipHudQuad(GameplayHudBatchQuad &quad, const GameplayResolvedHudLayoutElement *pClip);
    // A pouch's icon (the crafting pouch's hammer, the alchemy pouch's potion, the quest pouch's key, the loot pouch's
    // leather pouch) in the square at x, y.
    static void renderPouchIcon(GameplayScreenRuntime &context, ItemPouch pouch, float x, float y, float size);
    // The pouch each of the inventory's pouch slots shows (CharacterInventoryPouch1-5, ChestInventoryPouch1-5), left to
    // right: new loot, crafting, alchemy, quest (user, 2026-11-24). The pouches the party has fill the last of these
    // four slots, so a missing one (Standard's crafting pouch) leaves no gap. The fifth is the players' shared pouch.
    static constexpr size_t PouchButtonCount = 5;
    static std::array<std::optional<ItemPouch>, PouchButtonCount> pouchButtons(const Party &party);
    // What a pouch's button shows on the status bar while hovered (the inventory page's and a chest's or shop's).
    static std::string pouchHoverText(const Party &party, ItemPouch pouch);
    // A pouch slot's button: selected while its pouch shows, with the pouch's icon.
    static void renderPouchButton(
        GameplayScreenRuntime &context,
        const std::string &id,
        int width,
        int height,
        ItemPouch pouch,
        bool selected);

    // The on/off switch of a skills page row (MAW's Cover and Mana Shield) and of the Magic heading (an Elementalist's
    // rotation), in logical pixels. A switch row's gem sits at the list's left edge and its name starts
    // SkillSwitchIndent right of it (so do the other names of its group). A click from SkillSwitchReach left of the
    // gem to its right edge flips the switch; the strip from the gem to the indent takes no clicks, so a slightly
    // missed click neither flips the switch nor raises the skill. Touch reaches further into the column gap.
    static constexpr float SkillSwitchGemWidth = 13.0f;
    static constexpr float SkillSwitchIndent = 18.0f;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    static constexpr float SkillSwitchReach = 10.0f;
#else
    static constexpr float SkillSwitchReach = 6.0f;
#endif
    static constexpr float SkillRotationLabelScale = 0.8f;
    // The Magic heading's rotation switch: its "Rotation" label from labelLeft, then the gem at gemX, right-aligned
    // with the magic levels. The label and the gem take clicks alike (a heading raises nothing).
    struct SkillRotationSwitchRect
    {
        float labelLeft = 0;
        float gemX = 0;
        float right = 0;
        float y = 0;
        float height = 0;
        float scale = 1;
    };
    static std::optional<SkillRotationSwitchRect> skillRotationSwitchRect(
        GameplayScreenRuntime &context,
        int width,
        int height);
    // The lit or unlit gem with its left edge at x, centred on centerY, clipped to pClip when given.
    static void renderSkillSwitchGem(
        GameplayScreenRuntime &context,
        bool on,
        float x,
        float centerY,
        float scale,
        const GameplayResolvedHudLayoutElement *pClip);

    static void renderGameplayMouseLookOverlay(
        GameplayScreenRuntime &context,
        int width,
        int height,
        bool active);
};
} // namespace OpenYAMM::Game
