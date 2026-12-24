#include "game/app/KeyboardBindings.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cstdlib>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
struct KeyboardScancodeName
{
    SDL_Scancode scancode = SDL_SCANCODE_UNKNOWN;
    const char *pName = "";
};

const std::array<KeyboardBindingDefinition, KeyboardActionCount> KeyboardBindings = {{
    {KeyboardAction::Forward, "forward", Engine::trNoop("Forward"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 0,
        {InputBindingKind::Keyboard, SDL_SCANCODE_W, 0}, true},
    {KeyboardAction::Backward, "backward", Engine::trNoop("Backward"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 1,
        {InputBindingKind::Keyboard, SDL_SCANCODE_S, 0}, true},
    {KeyboardAction::Left, "left", Engine::trNoop("Left"), KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 2,
        {InputBindingKind::Keyboard, SDL_SCANCODE_A, 0}, true},
    {KeyboardAction::Right, "right", Engine::trNoop("Right"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 3,
        {InputBindingKind::Keyboard, SDL_SCANCODE_D, 0}, true},
    {KeyboardAction::Yell, "yell", Engine::trNoop("Yell"), KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 4,
        {InputBindingKind::Keyboard, SDL_SCANCODE_Y, 0}, true},
    {KeyboardAction::Jump, "jump", Engine::trNoop("Jump"), KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 5,
        {InputBindingKind::Keyboard, SDL_SCANCODE_X, 0}, true},
    {KeyboardAction::Combat, "combat", Engine::trNoop("Combat"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Left, 6,
        {InputBindingKind::Keyboard, SDL_SCANCODE_RETURN, 0}, true},
    {KeyboardAction::CastReady, "cast_ready", Engine::trNoop("Cast Ready"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 0,
        {InputBindingKind::Keyboard, SDL_SCANCODE_Q, 0}, true},
    {KeyboardAction::Attack, "attack", Engine::trNoop("Attack"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 1,
        {InputBindingKind::Keyboard, SDL_SCANCODE_F, 0}, true},
    {KeyboardAction::Trigger, "trigger", Engine::trNoop("Trigger"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 2,
        {InputBindingKind::Keyboard, SDL_SCANCODE_SPACE, 0}, true},
    {KeyboardAction::Cast, "cast", Engine::trNoop("Cast"), KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 4,
        {InputBindingKind::Keyboard, SDL_SCANCODE_C, 0}, true},
    {KeyboardAction::Pass, "pass", Engine::trNoop("Pass"), KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 3,
        {InputBindingKind::Keyboard, SDL_SCANCODE_B, 0}, true},
    {KeyboardAction::CharCycle, "char_cycle", Engine::trNoop("Char Cycle"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 5,
        {InputBindingKind::Keyboard, SDL_SCANCODE_TAB, 0}, true},
    {KeyboardAction::Inventory, "quest", Engine::trNoop("Inventory"),
        KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 6,
        {InputBindingKind::Keyboard, SDL_SCANCODE_I, 0}, true},
    {KeyboardAction::QuickRef, "quick_ref", Engine::trNoop("Quick Ref"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 0,
        {InputBindingKind::Keyboard, SDL_SCANCODE_Z, 0}, true},
    {KeyboardAction::Rest, "rest", Engine::trNoop("Rest"), KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 1,
        {InputBindingKind::Keyboard, SDL_SCANCODE_R, 0}, true},
    {KeyboardAction::History, "history", Engine::trNoop("History"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 2,
        {InputBindingKind::Keyboard, SDL_SCANCODE_H, 0}, true},
    {KeyboardAction::Use, "use", Engine::trNoop("Use"), KeyboardBindingPage::Page1, KeyboardBindingColumn::Right, 3,
        {InputBindingKind::Keyboard, SDL_SCANCODE_E, 0}, true},
    {KeyboardAction::MapBook, "map_book", Engine::trNoop("Map Book"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 4,
        {InputBindingKind::Keyboard, SDL_SCANCODE_M, 0}, true},
    {KeyboardAction::AlwaysRun, "always_run_toggle", Engine::trNoop("Always Run"), KeyboardBindingPage::Page2,
        KeyboardBindingColumn::Left, 5, {InputBindingKind::Keyboard, SDL_SCANCODE_U, 0}, true},
    {KeyboardAction::LookUp, "look_up", Engine::trNoop("Look Up"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Left, 6,
        {InputBindingKind::Keyboard, SDL_SCANCODE_PAGEDOWN, 0}, true},
    {KeyboardAction::LookDown, "look_down", Engine::trNoop("Look Down"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 0,
        {InputBindingKind::Keyboard, SDL_SCANCODE_DELETE, 0}, true},
    {KeyboardAction::CenterView, "center_view", Engine::trNoop("Ctr. View"), KeyboardBindingPage::Page2,
        KeyboardBindingColumn::Right, 1, {InputBindingKind::Keyboard, SDL_SCANCODE_END, 0}, true},
    {KeyboardAction::ZoomIn, "zoom_in", Engine::trNoop("Zoom In"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 2,
        {InputBindingKind::Keyboard, SDL_SCANCODE_KP_PLUS, 0}, true},
    {KeyboardAction::ZoomOut, "zoom_out", Engine::trNoop("Zoom Out"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 3,
        {InputBindingKind::Keyboard, SDL_SCANCODE_KP_MINUS, 0}, true},
    {KeyboardAction::FlyUp, "fly_up", Engine::trNoop("Fly Up"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 4,
        {InputBindingKind::Keyboard, SDL_SCANCODE_J, 0}, true},
    {KeyboardAction::FlyDown, "fly_down", Engine::trNoop("Fly Down"),
        KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 5,
        {InputBindingKind::Keyboard, SDL_SCANCODE_K, 0}, true},
    {KeyboardAction::Land, "land", Engine::trNoop("Land"), KeyboardBindingPage::Page2, KeyboardBindingColumn::Right, 6,
        {InputBindingKind::Keyboard, SDL_SCANCODE_HOME, 0}, true},
    {KeyboardAction::DoubleSpeed, "double_speed", Engine::trNoop("Fast Mode"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F2, 0}, true},
    {KeyboardAction::Unstuck, "unstuck", Engine::trNoop("Unstuck"),
        KeyboardBindingPage::Hidden, KeyboardBindingColumn::Left, 0,
        {}, true},
    {KeyboardAction::OpenWorkbench, "open_workbench", Engine::trNoop("Open Workbench"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::GatherLoot, "gather_loot", Engine::trNoop("Gather Loot"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_G, 0}, true},
    {KeyboardAction::SkillCover, "skill_cover", Engine::trNoop("Cover Switch"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_P, 0}, true},
    {KeyboardAction::SkillManaShield, "skill_mana_shield", Engine::trNoop("Mana Shield Switch"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_M, 0}, true},
    {KeyboardAction::SkillRotation, "skill_rotation", Engine::trNoop("Rotation Switch"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_R, 0}, true},
    {KeyboardAction::HoldBackMasteries, "hold_back_masteries", Engine::trNoop("Hold Back Masteries"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_H, 0}, true},
    {KeyboardAction::KnightCharge, "knight_charge", Engine::trNoop("Knight Charge"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::ShowItemRarity, "show_item_rarity", Engine::trNoop("Show Item Rarity"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_LALT, 0}, true},
    {KeyboardAction::ShowCraftableStats, "show_craftable_stats", Engine::trNoop("Show Craftable Stats"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_LALT, 0}, true},
    {KeyboardAction::ShowItemStates, "show_item_states", Engine::trNoop("Show Unidentified Items"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_LSHIFT, 0}, true},
    {KeyboardAction::QuickSpell1, "quick_spell_1", Engine::trNoop("Quick Spell 1"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F5, 0}, true},
    {KeyboardAction::QuickSpell2, "quick_spell_2", Engine::trNoop("Quick Spell 2"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F6, 0}, true},
    {KeyboardAction::QuickSpell3, "quick_spell_3", Engine::trNoop("Quick Spell 3"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F7, 0}, true},
    {KeyboardAction::QuickSpell4, "quick_spell_4", Engine::trNoop("Quick Spell 4"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F8, 0}, true},
    {KeyboardAction::FollowerPanel, "follower_panel", Engine::trNoop("Follower Panel"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_0, 0}, true},
    {KeyboardAction::Follower1, "follower_1", Engine::trNoop("Follower 1"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_6, 0}, true},
    {KeyboardAction::Follower2, "follower_2", Engine::trNoop("Follower 2"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_7, 0}, true},
    {KeyboardAction::Follower3, "follower_3", Engine::trNoop("Follower 3"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_8, 0}, true},
    {KeyboardAction::Follower4, "follower_4", Engine::trNoop("Follower 4"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_9, 0}, true},
    {KeyboardAction::Bag1, "bag_1", Engine::trNoop("Bag 1"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_1, 0}, true},
    {KeyboardAction::Bag2, "bag_2", Engine::trNoop("Bag 2"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_2, 0}, true},
    {KeyboardAction::Bag3, "bag_3", Engine::trNoop("Bag 3"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_3, 0}, true},
    {KeyboardAction::Bag4, "bag_4", Engine::trNoop("Bag 4"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_4, 0}, true},
    {KeyboardAction::CraftingBag, "crafting_bag", Engine::trNoop("Crafting Bag"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_B, 0}, true},
    {KeyboardAction::OpenProgress, "open_progress", Engine::trNoop("Open Progress"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::OpenAuras, "open_auras", Engine::trNoop("Open Auras"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickItemWheel, "quick_item_wheel", Engine::trNoop("Potions"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_V, 0}, true},
    {KeyboardAction::ScrollPopup, "scroll_popup", Engine::trNoop("Scrolls"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_T, 0}, true},
    {KeyboardAction::PotionPopup, "potion_popup", Engine::trNoop("Potion List"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    // One quick-use key for the active member's first slot; the other slots are bound on demand (user, 2026-10-25).
    {KeyboardAction::QuickItem1, "quick_item_1", Engine::trNoop("Quick Potion (Slot 1)"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_N, 0}, true},
    {KeyboardAction::QuickItem2, "quick_item_2", Engine::trNoop("Potion Slot 2"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickItem3, "quick_item_3", Engine::trNoop("Potion Slot 3"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickItem4, "quick_item_4", Engine::trNoop("Potion Slot 4"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickItem5, "quick_item_5", Engine::trNoop("Potion Slot 5"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickItem6, "quick_item_6", Engine::trNoop("Potion Slot 6"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::QuickSave, "quick_save", Engine::trNoop("Quick Save"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F9, 0}, true},
    {KeyboardAction::QuickLoad, "quick_load", Engine::trNoop("Quick Load"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F10, 0}, true},
    {KeyboardAction::PartyFormation, "party_formation", Engine::trNoop("Party Formation"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_O, 0}, true},
    {KeyboardAction::Statistics, "statistics", Engine::trNoop("Statistics"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F1, 0}, true},
    {KeyboardAction::BattleOrders, "battle_orders", Engine::trNoop("Battle Orders"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::Upkeep, "upkeep", Engine::trNoop("Upkeep"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_F11, 0}, true},
    {KeyboardAction::QuestBook, "quest_book", Engine::trNoop("Quest Book"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::NextWeapon, "next_weapon", Engine::trNoop("Next Weapon"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::MouseWheelDown, SDL_SCANCODE_UNKNOWN, 0}, true},
    {KeyboardAction::AutoWalk, "auto_walk", Engine::trNoop("Auto Walk"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_NUMLOCKCLEAR, 0}, true},
    // The middle button, as in GrayFace's patch.
    {KeyboardAction::CursorMode, "cursor_mode", Engine::trNoop("Free Cursor"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::MouseButton, SDL_SCANCODE_UNKNOWN, SDL_BUTTON_MIDDLE}, true},
    {KeyboardAction::PreviousWeapon, "previous_weapon", Engine::trNoop("Previous Weapon"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::MouseWheelUp, SDL_SCANCODE_UNKNOWN, 0}, true},
    {KeyboardAction::ActionBar1, "action_bar_1", Engine::trNoop("Action Bar 1"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_1, 0}, true},
    {KeyboardAction::ActionBar2, "action_bar_2", Engine::trNoop("Action Bar 2"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_2, 0}, true},
    {KeyboardAction::ActionBar3, "action_bar_3", Engine::trNoop("Action Bar 3"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_3, 0}, true},
    {KeyboardAction::ActionBar4, "action_bar_4", Engine::trNoop("Action Bar 4"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_4, 0}, true},
    {KeyboardAction::ActionBar5, "action_bar_5", Engine::trNoop("Action Bar 5"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_5, 0}, true},
    {KeyboardAction::ActionBar6, "action_bar_6", Engine::trNoop("Action Bar 6"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_6, 0}, true},
    {KeyboardAction::ActionBar7, "action_bar_7", Engine::trNoop("Action Bar 7"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_7, 0}, true},
    {KeyboardAction::ActionBar8, "action_bar_8", Engine::trNoop("Action Bar 8"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_8, 0}, true},
    {KeyboardAction::ActionBar9, "action_bar_9", Engine::trNoop("Action Bar 9"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_9, 0}, true},
    {KeyboardAction::ActionBar10, "action_bar_10", Engine::trNoop("Action Bar 10"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_0, 0}, true},
    {KeyboardAction::CoopChat, "coop_chat", Engine::trNoop("Chat"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_SLASH, 0}, true},
    {KeyboardAction::CoopPing, "coop_ping", Engine::trNoop("Point at a place"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_BACKSLASH, 0}, true},
    {KeyboardAction::CycleSpeed, "cycle_speed", Engine::trNoop("Cycle Speed"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::HeldItemToPouch, "held_item_to_pouch", Engine::trNoop("Held Item to Pouch"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_T, 0}, true},
    {KeyboardAction::LootPouch, "loot_pouch", Engine::trNoop("Loot Pouch"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_G, 0}, true},
    {KeyboardAction::Inspect, "inspect", Engine::trNoop("Inspect"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::PetAttack, "pet_attack", Engine::trNoop("Pets: Attack"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_COMMA, 0}, true},
    {KeyboardAction::PetDefend, "pet_defend", Engine::trNoop("Pets: Defend"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_PERIOD, 0}, true},
    {KeyboardAction::PetStay, "pet_stay", Engine::trNoop("Pets: Stay"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_SEMICOLON, 0}, true},
    {KeyboardAction::PetFollow, "pet_follow", Engine::trNoop("Pets: Follow"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_APOSTROPHE, 0}, true},
    {KeyboardAction::PetRecall, "pet_recall", Engine::trNoop("Pets: Recall"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_LEFTBRACKET, 0}, true},
    {KeyboardAction::PetPadOrder, "pet_pad_order", Engine::trNoop("Pets: Attack (tap), Recall (hold)"),
        KeyboardBindingPage::Hidden, KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::PetPadMode, "pet_pad_mode", Engine::trNoop("Pets: Next Order (tap), Orders Ring (hold)"),
        KeyboardBindingPage::Hidden, KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::PetAggressive, "pet_aggressive", Engine::trNoop("Pets: Aggressive"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::PetMove, "pet_move", Engine::trNoop("Pets: Move To"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {}, true},
    {KeyboardAction::HiveMind, "hive_mind", Engine::trNoop("Hive Mind"), KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_H, 0}, true},
    {KeyboardAction::AdventurersInn, "adventurers_inn", Engine::trNoop("Adventurer's Inn"),
        KeyboardBindingPage::Hidden,
        KeyboardBindingColumn::Left, 0, {InputBindingKind::Keyboard, SDL_SCANCODE_P, 0}, true},
}};

const std::array<KeyboardScancodeName, 98> KeyboardScancodeNames = {{
    {SDL_SCANCODE_A, "A"},
    {SDL_SCANCODE_B, "B"},
    {SDL_SCANCODE_C, "C"},
    {SDL_SCANCODE_D, "D"},
    {SDL_SCANCODE_E, "E"},
    {SDL_SCANCODE_F, "F"},
    {SDL_SCANCODE_G, "G"},
    {SDL_SCANCODE_H, "H"},
    {SDL_SCANCODE_I, "I"},
    {SDL_SCANCODE_J, "J"},
    {SDL_SCANCODE_K, "K"},
    {SDL_SCANCODE_L, "L"},
    {SDL_SCANCODE_M, "M"},
    {SDL_SCANCODE_N, "N"},
    {SDL_SCANCODE_O, "O"},
    {SDL_SCANCODE_P, "P"},
    {SDL_SCANCODE_Q, "Q"},
    {SDL_SCANCODE_R, "R"},
    {SDL_SCANCODE_S, "S"},
    {SDL_SCANCODE_T, "T"},
    {SDL_SCANCODE_U, "U"},
    {SDL_SCANCODE_V, "V"},
    {SDL_SCANCODE_W, "W"},
    {SDL_SCANCODE_X, "X"},
    {SDL_SCANCODE_Y, "Y"},
    {SDL_SCANCODE_Z, "Z"},
    {SDL_SCANCODE_0, "0"},
    {SDL_SCANCODE_1, "1"},
    {SDL_SCANCODE_2, "2"},
    {SDL_SCANCODE_3, "3"},
    {SDL_SCANCODE_4, "4"},
    {SDL_SCANCODE_5, "5"},
    {SDL_SCANCODE_6, "6"},
    {SDL_SCANCODE_7, "7"},
    {SDL_SCANCODE_8, "8"},
    {SDL_SCANCODE_9, "9"},
    {SDL_SCANCODE_SPACE, "Space"},
    {SDL_SCANCODE_RETURN, "Return"},
    {SDL_SCANCODE_TAB, "Tab"},
    {SDL_SCANCODE_ESCAPE, "Escape"},
    {SDL_SCANCODE_DELETE, "Delete"},
    {SDL_SCANCODE_HOME, "Home"},
    {SDL_SCANCODE_END, "End"},
    {SDL_SCANCODE_PAGEUP, "Page_Up"},
    {SDL_SCANCODE_PAGEDOWN, "Page_Down"},
    {SDL_SCANCODE_INSERT, "Insert"},
    {SDL_SCANCODE_UP, "Up"},
    {SDL_SCANCODE_DOWN, "Down"},
    {SDL_SCANCODE_LEFT, "Left"},
    {SDL_SCANCODE_RIGHT, "Right"},
    {SDL_SCANCODE_KP_PLUS, "Add"},
    {SDL_SCANCODE_KP_1, "Num 1"},
    {SDL_SCANCODE_KP_2, "Num 2"},
    {SDL_SCANCODE_KP_3, "Num 3"},
    {SDL_SCANCODE_KP_4, "Num 4"},
    {SDL_SCANCODE_KP_5, "Num 5"},
    {SDL_SCANCODE_KP_6, "Num 6"},
    {SDL_SCANCODE_KP_7, "Num 7"},
    {SDL_SCANCODE_KP_8, "Num 8"},
    {SDL_SCANCODE_KP_9, "Num 9"},
    {SDL_SCANCODE_KP_0, "Num 0"},
    {SDL_SCANCODE_KP_MULTIPLY, "Multiply"},
    {SDL_SCANCODE_KP_DIVIDE, "Divide"},
    {SDL_SCANCODE_KP_PERIOD, "Decimal"},
    {SDL_SCANCODE_KP_ENTER, "Num Enter"},
    {SDL_SCANCODE_KP_MINUS, "Subtract"},
    {SDL_SCANCODE_NUMLOCKCLEAR, "Num_Lock"},
    {SDL_SCANCODE_BACKSPACE, "Backspace"},
    {SDL_SCANCODE_CAPSLOCK, "Caps_Lock"},
    {SDL_SCANCODE_GRAVE, "Grave"},
    {SDL_SCANCODE_MINUS, "Minus"},
    {SDL_SCANCODE_EQUALS, "Equals"},
    {SDL_SCANCODE_LEFTBRACKET, "Left_Bracket"},
    {SDL_SCANCODE_RIGHTBRACKET, "Right_Bracket"},
    {SDL_SCANCODE_BACKSLASH, "Backslash"},
    {SDL_SCANCODE_SEMICOLON, "Semicolon"},
    {SDL_SCANCODE_APOSTROPHE, "Apostrophe"},
    {SDL_SCANCODE_COMMA, "Comma"},
    {SDL_SCANCODE_PERIOD, "Period"},
    {SDL_SCANCODE_SLASH, "Slash"},
    {SDL_SCANCODE_F1, "F1"},
    {SDL_SCANCODE_F2, "F2"},
    {SDL_SCANCODE_F3, "F3"},
    {SDL_SCANCODE_F4, "F4"},
    {SDL_SCANCODE_F5, "F5"},
    {SDL_SCANCODE_F6, "F6"},
    {SDL_SCANCODE_F7, "F7"},
    {SDL_SCANCODE_F8, "F8"},
    {SDL_SCANCODE_F9, "F9"},
    {SDL_SCANCODE_F10, "F10"},
    {SDL_SCANCODE_F11, "F11"},
    {SDL_SCANCODE_F12, "F12"},
    {SDL_SCANCODE_LALT, "Left_Alt"},
    {SDL_SCANCODE_RALT, "Right_Alt"},
    {SDL_SCANCODE_LCTRL, "Left_Ctrl"},
    {SDL_SCANCODE_RCTRL, "Right_Ctrl"},
    {SDL_SCANCODE_LSHIFT, "Left_Shift"},
    {SDL_SCANCODE_RSHIFT, "Right_Shift"},
}};

std::string normalizeBindingName(const std::string &value)
{
    std::string result;
    result.reserve(value.size());

    for (char character : value)
    {
        if (character == ' ' || character == '-' || character == '_')
        {
            continue;
        }

        result.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(character))));
    }

    return result;
}

// Parses "<prefix><number>" (e.g. "mousebutton5" or "mouse5") into an SDL mouse button index, or 0 when invalid.
uint8_t parseMouseButtonNumber(const std::string &normalized, std::string_view prefix)
{
    if (normalized.size() <= prefix.size() || normalized.compare(0, prefix.size(), prefix) != 0)
    {
        return 0;
    }

    const std::string numeric = normalized.substr(prefix.size());
    char *pEnd = nullptr;
    const long parsed = std::strtol(numeric.c_str(), &pEnd, 10);

    if (pEnd == nullptr || *pEnd != '\0' || parsed < 1 || parsed > MaxBindableMouseButton)
    {
        return 0;
    }

    return static_cast<uint8_t>(parsed);
}
}

size_t keyboardActionIndex(KeyboardAction action)
{
    return static_cast<size_t>(action);
}

const std::array<KeyboardBindingDefinition, KeyboardActionCount> &keyboardBindingDefinitions()
{
    return KeyboardBindings;
}

const KeyboardBindingDefinition &keyboardBindingDefinition(KeyboardAction action)
{
    return KeyboardBindings[keyboardActionIndex(action)];
}

InputBinding keyboardInputBinding(SDL_Scancode scancode)
{
    if (scancode == SDL_SCANCODE_UNKNOWN)
    {
        return {};
    }

    return InputBinding{InputBindingKind::Keyboard, scancode, 0};
}

InputBinding mouseButtonInputBinding(uint8_t button)
{
    return InputBinding{InputBindingKind::MouseButton, SDL_SCANCODE_UNKNOWN, button};
}

bool mouseButtonHeldInFlags(SDL_MouseButtonFlags flags, uint8_t button)
{
    return button >= 1 && button <= MaxBindableMouseButton && (flags & SDL_BUTTON_MASK(button)) != 0;
}

InputBinding mouseWheelInputBinding(float delta)
{
    if (delta > 0.0f)
    {
        return InputBinding{InputBindingKind::MouseWheelUp};
    }
    if (delta < 0.0f)
    {
        return InputBinding{InputBindingKind::MouseWheelDown};
    }
    return {};
}

std::array<InputBinding, KeyboardActionCount> createDefaultKeyboardBindings()
{
    std::array<InputBinding, KeyboardActionCount> bindings = {};

    for (const KeyboardBindingDefinition &definition : KeyboardBindings)
    {
        bindings[keyboardActionIndex(definition.action)] = definition.defaultBinding;
    }

    return bindings;
}

SDL_Scancode parseKeyboardBindingName(const std::string &name)
{
    if (name.empty())
    {
        return SDL_SCANCODE_UNKNOWN;
    }

    const std::string normalized = normalizeBindingName(name);

    for (const KeyboardScancodeName &entry : KeyboardScancodeNames)
    {
        if (normalizeBindingName(entry.pName) == normalized)
        {
            return entry.scancode;
        }
    }

    if (normalized.rfind("scancode", 0) == 0 && normalized.size() > 8)
    {
        const std::string numeric = normalized.substr(8);
        char *pEnd = nullptr;
        const long parsed = std::strtol(numeric.c_str(), &pEnd, 10);

        if (pEnd != nullptr && *pEnd == '\0' && parsed >= 0 && parsed < SDL_SCANCODE_COUNT)
        {
            return static_cast<SDL_Scancode>(parsed);
        }
    }

    return SDL_SCANCODE_UNKNOWN;
}

InputBinding parseInputBindingName(const std::string &name)
{
    if (name.empty())
    {
        return {};
    }

    const std::string normalized = normalizeBindingName(name);

    if (normalized == "mouseleft" || normalized == "leftmouse" || normalized == "lmb")
    {
        return mouseButtonInputBinding(SDL_BUTTON_LEFT);
    }
    if (normalized == "mouseright" || normalized == "rightmouse" || normalized == "rmb")
    {
        return mouseButtonInputBinding(SDL_BUTTON_RIGHT);
    }
    if (normalized == "mousemiddle" || normalized == "middlemouse" || normalized == "mmb")
    {
        return mouseButtonInputBinding(SDL_BUTTON_MIDDLE);
    }

    if (normalized == "mousewheelup" || normalized == "wheelup")
    {
        return mouseWheelInputBinding(1.0f);
    }
    if (normalized == "mousewheeldown" || normalized == "wheeldown")
    {
        return mouseWheelInputBinding(-1.0f);
    }

    // "MouseButton_N" is the saved form; "Mouse N" is the display form.
    uint8_t mouseButton = parseMouseButtonNumber(normalized, "mousebutton");

    if (mouseButton == 0)
    {
        mouseButton = parseMouseButtonNumber(normalized, "mouse");
    }

    if (mouseButton != 0)
    {
        return mouseButtonInputBinding(mouseButton);
    }

    const SDL_Scancode scancode = parseKeyboardBindingName(name);

    if (scancode != SDL_SCANCODE_UNKNOWN)
    {
        return keyboardInputBinding(scancode);
    }

    return {};
}

std::string keyboardBindingName(SDL_Scancode scancode)
{
    for (const KeyboardScancodeName &entry : KeyboardScancodeNames)
    {
        if (entry.scancode == scancode)
        {
            return entry.pName;
        }
    }

    if (scancode == SDL_SCANCODE_UNKNOWN)
    {
        return "Unbound";
    }

    return "Scancode_" + std::to_string(static_cast<int>(scancode));
}

namespace
{
// The saved names' own words for signs ("Comma"), by the character: the US layout.
constexpr std::array<std::pair<SDL_Scancode, char>, 11> SignKeys = {{
    {SDL_SCANCODE_GRAVE, '`'}, {SDL_SCANCODE_MINUS, '-'}, {SDL_SCANCODE_EQUALS, '='},
    {SDL_SCANCODE_LEFTBRACKET, '['}, {SDL_SCANCODE_RIGHTBRACKET, ']'}, {SDL_SCANCODE_BACKSLASH, '\\'},
    {SDL_SCANCODE_SEMICOLON, ';'}, {SDL_SCANCODE_APOSTROPHE, '\''}, {SDL_SCANCODE_COMMA, ','},
    {SDL_SCANCODE_PERIOD, '.'}, {SDL_SCANCODE_SLASH, '/'}}};
} // namespace

std::array<std::string, SDL_SCANCODE_COUNT> keyboardDisplayNames(
    const std::function<uint32_t(SDL_Scancode)> &layoutCharacter,
    const std::function<bool(uint32_t)> &fontDraws)
{
    std::array<std::string, SDL_SCANCODE_COUNT> names = {};

    for (size_t index = 0; index < names.size(); ++index)
    {
        names[index] = keyboardBindingName(static_cast<SDL_Scancode>(index));
    }

    std::vector<SDL_Scancode> layoutKeys;
    bool latinLayout = false;

    for (int scancode = SDL_SCANCODE_A; scancode <= SDL_SCANCODE_Z; ++scancode)
    {
        const uint32_t point = Engine::Utf8::upper(layoutCharacter(static_cast<SDL_Scancode>(scancode)));
        latinLayout = latinLayout || (point >= 'A' && point <= 'Z');
        layoutKeys.push_back(static_cast<SDL_Scancode>(scancode));
    }

    if (!latinLayout)
    {
        return names;
    }

    for (const auto &[scancode, sign] : SignKeys)
    {
        layoutKeys.push_back(scancode);
    }

    // The name of what a key prints, empty where the fonts have no such letter or sign, for a dead accent (no
    // character) and for a digit, which the digit row's names hold.
    const auto printedName = [&layoutCharacter, &fontDraws](SDL_Scancode scancode) -> std::string
    {
        const uint32_t point = Engine::Utf8::upper(layoutCharacter(scancode));
        const auto signKey = std::find_if(SignKeys.begin(), SignKeys.end(),
            [point](const std::pair<SDL_Scancode, char> &key) { return uint32_t(key.second) == point; });

        if (signKey != SignKeys.end())
        {
            return keyboardBindingName(signKey->first);
        }

        const bool ascii = point > ' ' && point < 0x7f && !(point >= '0' && point <= '9');
        const bool latin = point > 0xa0 && point < 0x250 && point != 0xad;
        std::string name;

        if (ascii || (latin && fontDraws(point)))
        {
            Engine::Utf8::append(name, point);
        }

        return name;
    };

    // A key that prints something showable always has its name. Of two keys that print the same, the one whose saved
    // name it is has it. Every other key is marked by its place on the US keyboard, so that it never reads like the
    // key that prints that sign (Czech: Ů on Semicolon, the sign ; on Grave).
    std::stable_partition(layoutKeys.begin(), layoutKeys.end(),
        [&printedName](SDL_Scancode scancode) { return printedName(scancode) == keyboardBindingName(scancode); });
    std::set<std::string> given;

    for (const SDL_Scancode scancode : layoutKeys)
    {
        const std::string name = printedName(scancode);
        names[scancode] = !name.empty() && given.insert(name).second
            ? name
            : Engine::tr("{key} (US)", {{"key", keyboardBindingName(scancode)}});
    }

    return names;
}

namespace
{
struct DisplayNameCache
{
    std::array<std::string, SDL_SCANCODE_COUNT> names;
    std::string languageId;
    bool current = false;
};

DisplayNameCache &displayNameCache()
{
    static DisplayNameCache cache;
    return cache;
}
} // namespace

void refreshKeyboardDisplayNames()
{
    displayNameCache().current = false;
}

std::string keyboardBindingDisplayName(SDL_Scancode scancode)
{
    if (scancode < 0 || scancode >= SDL_SCANCODE_COUNT)
    {
        return keyboardBindingName(scancode);
    }

    DisplayNameCache &cache = displayNameCache();

    if (!cache.current || cache.languageId != Engine::activeLanguageId())
    {
        cache.languageId = Engine::activeLanguageId();
        cache.current = true;
        // The letters and signs every font of the game and of the language packs has: Windows-1252's, except that the
        // Korean pack's fonts hold no accented ones (languages/ko/engine/fonts/truetype/korean.charset.txt).
        const bool accentsDrawn = cache.languageId != "ko";
        cache.names = keyboardDisplayNames(
            [](SDL_Scancode key) -> uint32_t
            {
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
                // A phone's on-screen keyboard has no layout to follow.
                return 0;
#else
                return SDL_GetKeyFromScancode(key, SDL_KMOD_NONE, false);
#endif
            },
            [accentsDrawn](uint32_t point) { return accentsDrawn && Engine::Utf8::toCp1252(point).has_value(); });
    }

    return cache.names[static_cast<size_t>(scancode)];
}

std::string shortKeyName(std::string name, size_t longest)
{
    if (name.size() <= longest)
    {
        return name;
    }

    for (const auto &[scancode, sign] : SignKeys)
    {
        const std::string word = keyboardBindingName(scancode);
        const size_t place = name.find(word);

        if (place != std::string::npos)
        {
            return name.replace(place, word.size(), 1, sign);
        }
    }

    return name;
}

std::string inputBindingName(const InputBinding &binding)
{
    switch (binding.kind)
    {
    case InputBindingKind::Keyboard:
        return keyboardBindingName(binding.scancode);

    case InputBindingKind::MouseWheelUp:
        return "MouseWheelUp";

    case InputBindingKind::MouseWheelDown:
        return "MouseWheelDown";

    case InputBindingKind::MouseButton:
        if (binding.mouseButton == SDL_BUTTON_LEFT)
        {
            return "MouseLeft";
        }
        return "MouseButton_" + std::to_string(static_cast<int>(binding.mouseButton));

    case InputBindingKind::None:
    default:
        return "Unbound";
    }
}

// Key names stay as the keyboard has them; the mouse's and Unbound show in the interface language.
std::string inputBindingDisplayName(const InputBinding &binding)
{
    switch (binding.kind)
    {
    case InputBindingKind::Keyboard:
        return binding.scancode == SDL_SCANCODE_UNKNOWN ? Engine::tr("Unbound")
                                                        : keyboardBindingDisplayName(binding.scancode);

    case InputBindingKind::MouseWheelUp:
        return Engine::tr("Wheel Up");

    case InputBindingKind::MouseWheelDown:
        return Engine::tr("Wheel Down");

    case InputBindingKind::MouseButton:
        if (binding.mouseButton == SDL_BUTTON_LEFT)
        {
            return Engine::tr("LMB");
        }
        if (binding.mouseButton == SDL_BUTTON_RIGHT)
        {
            return Engine::tr("RMB");
        }
        if (binding.mouseButton == SDL_BUTTON_MIDDLE)
        {
            return Engine::tr("MMB");
        }
        return Engine::tr("Mouse {button}", {{"button", static_cast<int>(binding.mouseButton)}});

    case InputBindingKind::None:
    default:
        return Engine::tr("Unbound");
    }
}
}
