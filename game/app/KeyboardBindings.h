#pragma once

#include <SDL3/SDL.h>

#include <array>
#include <functional>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>

namespace OpenYAMM::Game
{
enum class KeyboardBindingPage : uint8_t
{
    Hidden = 0,
    Page1 = 1,
    Page2 = 2
};

enum class KeyboardBindingColumn : uint8_t
{
    Left = 0,
    Right = 1
};

enum class KeyboardAction : uint8_t
{
    Forward = 0,
    Backward,
    Left,
    Right,
    Yell,
    Jump,
    Combat,
    CastReady,
    Attack,
    Trigger,
    Cast,
    Pass,
    CharCycle,
    // Opens the inventory. Its settings key stays "quest", the name these settings had when the action was called
    // Quest, so existing bindings keep working (OY-481).
    Inventory,
    QuickRef,
    Rest,
    History,
    Use,
    MapBook,
    AlwaysRun,
    LookUp,
    LookDown,
    CenterView,
    ZoomIn,
    ZoomOut,
    FlyUp,
    FlyDown,
    Land,
    DoubleSpeed,
    // MAW's keys (docs/maw/GAPS.md §11 D.18), listed only in a MAW game: lift a stuck party, open the Workbench,
    // gather corpses and crafting items, the skills page's switches; a lone Knight's charge at the monster under the
    // cursor.
    Unstuck,
    OpenWorkbench,
    GatherLoot,
    SkillCover,
    SkillManaShield,
    SkillRotation,
    // Austerity: on the stats or skills page, auto-mastery holds back the masteries that raise the Spellstrike divisor.
    HoldBackMasteries,
    KnightCharge,
    // Held: items glow in their rarity colour (the gameplay.rarity_glow setting "hold").
    ShowItemRarity,
    // Held: item popups show what crafting would add (the gameplay.craft_preview setting "hold").
    ShowCraftableStats,
    // Held on the character screen: unidentified items tinted blue (broken ones are red always; user, 2026-11-24).
    ShowItemStates,
    // MMMerge's four extra quick spells (ExtraQuickSpells.lua): cast the active member's slot, else attack.
    QuickSpell1,
    QuickSpell2,
    QuickSpell3,
    QuickSpell4,
    // MMMerge's follower keys (NPCFollowers.lua:345-351): toggle the follower panel, speak with follower 1-4.
    FollowerPanel,
    Follower1,
    Follower2,
    Follower3,
    Follower4,
    // MAW's multibag on the inventory page and a shop's or chest's inventory: open (and zoom) bag 1-4
    // (zzMaw-MultiBag.lua:38-67); with Shift the number keys still select party members.
    Bag1,
    Bag2,
    Bag3,
    Bag4,
    // MAW's crafting bag key (zzzMaw_CraftingBag.lua:49-55): with Shift, shows the party's crafting pouch on the
    // inventory page (and the bags again).
    CraftingBag,
    // MAW: opens the Journal on its Progress tab (unbound by default).
    OpenProgress,
    // MAW: opens the aura panel (unbound by default).
    OpenAuras,
    // The potion radial (GAPS.md H.6): the active member's ring (with the quick item rings on; else the basebar's potion
    // popup), the basebar's scroll popup, and each of the six quick slots.
    QuickItemWheel,
    ScrollPopup,
    // The basebar's potion popup also with the quick item rings on (issue #193); unbound by default, as every letter is
    // taken.
    PotionPopup,
    QuickItem1,
    QuickItem2,
    QuickItem3,
    QuickItem4,
    QuickItem5,
    QuickItem6,
    QuickSave,
    QuickLoad,
    // MM9's formation screen (the MM9 world, world.yml formations). MM9 opens it with F, OpenYAMM's Attack key, so it
    // defaults to O (PARTYORDER, MM9's art for the screen).
    PartyFormation,
    // The playthrough statistics (the Quick Reference overlay's Statistics page). Every letter is taken: F1.
    Statistics,
    // The Battle Orders window over the spellbook (game/ui/GameplayBattleOrders.h); unbound by default.
    BattleOrders,
    // Upkeep (docs/BATTLE_ORDERS.md): a ready member casts the first due spell of their upkeep list.
    Upkeep,
    // The Journal on its Quests page, as MM7's Quest key opens the quest book (OY-481); unbound by default.
    QuestBook,
    // A solo run's weapon cycling (docs/solo_action/WEAPONS.md "Bow swap"): the next weapon of the melee weapon
    // and the bow; with the bow drawn, Attack shoots even at melee range. The wheel, down for the next one
    // (PreviousWeapon is wheel up).
    NextWeapon,
    // Auto-walk (OY-628): toggles walking forward as if Forward were held, as in the Elder Scrolls games. Num Lock, the
    // usual auto-run key elsewhere, is free in both control schemes.
    AutoWalk,
    // The free cursor of the modern controls (OY-637), as GrayFace's patch gives the middle button: mouse look off and
    // the cursor free while the world keeps running, until pressed again.
    CursorMode,
    // A solo run's weapon cycling the other way (see NextWeapon).
    PreviousWeapon,
    // A solo run's action bar (docs/solo_action/HUD.md): use slot 1-10, by default the number keys 1-0. In a solo
    // run they win over the party's number keys, the bags' and the followers'.
    ActionBar1,
    ActionBar2,
    ActionBar3,
    ActionBar4,
    ActionBar5,
    ActionBar6,
    ActionBar7,
    ActionBar8,
    ActionBar9,
    ActionBar10,
    // A co-op session: opens the line a player types to the others, and points them at the place looked at.
    CoopChat,
    CoopPing,
    // Steps the game speed up through 1x and the fast mode speeds, back to 1x after the fastest (unbound by default).
    CycleSpeed,
    // On the inventory page and a shop's or chest's party inventory, while the loot pouch is there: the held item goes
    // to the loot pouch (trash out of the way), or to its own pouch when it has one (potions, reagents, quest items).
    HeldItemToPouch,
    // On the inventory page and a shop's or chest's party inventory: the loot pouch's tab in the bags' place, or the
    // bags again (a player's request on Discord, 2026-11-26). G by default: the gather key acts only in play.
    LootPouch,
    // Held in play: inspects as the right button does (the popups, their pause, the cursor under mouse look), for a
    // player whose right button is bound to another action, which then has it in play (issue #85). Unbound by default.
    Inspect,
    // The party's pets (SummonerPetRuntime.h applyPetCommand): attack the target, Defend (which toggles Defend and
    // Aggressive: resolvePetCommand), Stay, Follow, Recall. Comma, period, semicolon, apostrophe and left bracket by
    // default: every letter is taken.
    PetAttack,
    PetDefend,
    PetStay,
    PetFollow,
    PetRecall,
    // The pad's two pet buttons (Back with the D-pad's right and left; no key by default): a tap is Attack or the next
    // mode (Defend, Stay, Follow), a hold Recall or the orders' ring (GameplayInteractionController, GAMEPAD.md).
    PetPadOrder,
    PetPadMode,
    // The pets' Aggressive stance at once (pet_defend toggles to it; no key by default).
    PetAggressive,
    PetMove,
    // The hive mind (game/ui/GameplayHiveMind.h): only in a game whose layer has one, where H opens it in place of
    // History.
    HiveMind,
    // Opens and closes the roster of the characters who wait at the Adventurer's Inn.
    AdventurersInn,
    Count
};

constexpr size_t KeyboardActionCount = static_cast<size_t>(KeyboardAction::Count);

// SDL reports mouse button state as a 32-bit mask, so button indices 1..32 can be bound.
constexpr uint8_t MaxBindableMouseButton = 32;

enum class InputBindingKind : uint8_t
{
    None = 0,
    Keyboard,
    MouseButton,
    MouseWheelUp,
    MouseWheelDown
};

struct InputBinding
{
    InputBindingKind kind = InputBindingKind::None;
    SDL_Scancode scancode = SDL_SCANCODE_UNKNOWN;
    uint8_t mouseButton = 0;
};

struct KeyboardBindingDefinition
{
    KeyboardAction action = KeyboardAction::Forward;
    std::string_view iniKey;
    std::string_view label;
    KeyboardBindingPage page = KeyboardBindingPage::Page1;
    KeyboardBindingColumn column = KeyboardBindingColumn::Left;
    size_t row = 0;
    InputBinding defaultBinding = {};
    bool implemented = false;
};

size_t keyboardActionIndex(KeyboardAction action);
const std::array<KeyboardBindingDefinition, KeyboardActionCount> &keyboardBindingDefinitions();
const KeyboardBindingDefinition &keyboardBindingDefinition(KeyboardAction action);
InputBinding keyboardInputBinding(SDL_Scancode scancode);
InputBinding mouseButtonInputBinding(uint8_t button);
// True when the SDL mouse button state flags report the given button (1-based SDL index, including X1/X2) held.
bool mouseButtonHeldInFlags(SDL_MouseButtonFlags flags, uint8_t button);
InputBinding mouseWheelInputBinding(float delta);
std::array<InputBinding, KeyboardActionCount> createDefaultKeyboardBindings();
SDL_Scancode parseKeyboardBindingName(const std::string &name);
InputBinding parseInputBindingName(const std::string &name);
std::string keyboardBindingName(SDL_Scancode scancode);
// The name shown for a key: the letter or sign the player's keyboard layout prints on it, else its saved name.
std::string keyboardBindingDisplayName(SDL_Scancode scancode);
// The keyboard layout changed (SDL_EVENT_KEYMAP_CHANGED): the shown names are read again.
void refreshKeyboardDisplayNames();
// The shown names for a layout. layoutCharacter gives the character a key types without modifiers (0 for none);
// fontDraws says whether the interface's fonts have a letter or sign beyond ASCII. Letter and punctuation keys take the
// layout's Latin letter or sign; one that prints a dead accent or a letter the fonts lack is named by its US place,
// "Equals (US)". Digits, named keys and every key of a layout without Latin letters (Russian, Greek) keep the saved
// name. No two keys read the same.
std::array<std::string, SDL_SCANCODE_COUNT> keyboardDisplayNames(
    const std::function<uint32_t(SDL_Scancode)> &layoutCharacter,
    const std::function<bool(uint32_t)> &fontDraws);
// A shown name for a narrow place: one longer than `longest` has the sign itself for the sign's word, "[" for
// "Left_Bracket" and "; (US)" for "Semicolon (US)".
std::string shortKeyName(std::string name, size_t longest);
std::string inputBindingName(const InputBinding &binding);
std::string inputBindingDisplayName(const InputBinding &binding);
}
