#pragma once

#include "game/rules/maw/MawItemData.h"

#include <array>
#include <cstdint>
#include <functional>
#include <optional>
#include <set>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct ContentModManifest;

// A content mod's items and maps under the MAW ruleset (devdocs/modding/RULESETS_MAW.md, devdocs/NAMED_MODS.md
// "Rulesets (MAW)"). MAW keeps data of its own per item (a base: rung, dice, armour; or an artifact's budget) and per
// map (a level band). A mod gives them in its bindings maw_items (rulesets/maw/items.yml, a world's item_bases.yml
// format) and maw_balance (rulesets/maw/balance.yml, a world's balance.yml format), for its own items, maps and
// monsters only; what it leaves out is derived here. Shared by the game (GameDataLoader::applyContentModMaw) and Map
// Studio's `oymap mod check`, which reports what is explicit and what is derived.

// What the derivation reads of an item row (items.txt; ItemDefinition in the game).
struct ContentModMawItem
{
    uint32_t itemId = 0;
    std::string name;
    std::string equipStat;
    std::string skillGroup;
    std::string mod1;
    std::string mod2;
    int value = 0;
    // The row's material artifact or relic (ItemRarity): one of MAW's artifacts, whose bonuses follow the party's
    // level. MAW has no rule of its own for relics: their drawbacks are an artifact's negative budget.
    bool artifact = false;
    bool relic = false;
};

// An items.txt row (as the mods' items compose into it).
ContentModMawItem contentModMawItemFromRow(const std::vector<std::string> &row);

// One Standard bonus of an item (its item_effects row): a stat of MAW's artifact budget (Might ... Luck, HP, SP,
// ArmorClass, FireResistance ... BodyResistance; SpiritResistance, which MAW lacks) or a skill.
struct ContentModMawBonus
{
    std::string name;
    int amount = 0;
    bool skill = false;
};

// The budget bonuses of a composed item_effects row (ContentModTableCatalog's columns); attack, damage and recovery
// columns are left out: MAW keeps them as they are on an artifact.
std::vector<ContentModMawBonus> contentModMawBonusesFromEffectRow(const std::vector<std::string> &row);

enum class ContentModMawItemOrigin
{
    // Not equipment MAW scales: it plays as its Standard row.
    None,
    // The mod's maw_items file gives it.
    Explicit,
    // The base of the nearest shipped item of its kind (borrowedItemId).
    Borrowed,
    // An artifact or relic: a top-rung item of its kind at the party's level, its Standard bonuses as a budget.
    DerivedArtifact,
};

struct ContentModMawItemDerivation
{
    ContentModMawItemOrigin origin = ContentModMawItemOrigin::None;
    uint32_t borrowedItemId = 0;
    MawArtifact artifact;
    // Why MAW cannot play the item as derived (the mod is refused under MAW); empty when it can.
    std::string problem;
};

// A whole artifact's budget, in units of one perfect Epic enchant (MAW's Artifacts.Slots; most of its artifacts sum
// their positive coefficients to 3).
inline constexpr double ContentModMawArtifactBudget = 3.0;
// What one skill point weighs against one stat point in a derived budget: MAW's skill unit against its stat unit in
// the middle of the game (level 60: 19 stat points, 5 skill points a unit).
inline constexpr double ContentModMawSkillPointWeight = 4.0;

// The shipped item whose MAW base a mod item borrows: among `bases` (shipped items MAW gives a base), the same equip
// stat and skill (a weapon of the skill in another slot when its slot has none), nearest by Standard average damage
// (weapons: dice and bonus, ties by dice count) or armour class (mod1 + mod2, ties by value); rings and amulets by
// value. Ties go to the lower id. Nullopt for anything else or without a peer.
std::optional<uint32_t> contentModMawBorrowedItem(const ContentModMawItem &item,
    const std::vector<ContentModMawItem> &bases);

// What MAW makes of a mod item without an explicit entry. An artifact or relic: base weapon (rung 6, its dice count,
// two-handed for Weapon2), armor (printed and reference armour class mod1 + mod2) or flat (jewellery, no armour); the
// slot multiplier of its slot; drop 0; its bonuses split a budget of ContentModMawArtifactBudget units in proportion
// to their size (skills ContentModMawSkillPointWeight per point), drawbacks negative on the same scale; refused with
// a reason when MAW cannot hold a bonus (Spirit resistance) or it has drawbacks and nothing to scale them by. Other
// equipment borrows a base (contentModMawBorrowedItem).
ContentModMawItemDerivation deriveContentModMawItem(const ContentModMawItem &item,
    const std::vector<ContentModMawBonus> &bonuses, const std::vector<ContentModMawItem> &bases);

// The ids a maw_items file gives (its bases and artifacts), checked for keys MAW reads from a mod: `bases` and
// `artifacts` only. Nullopt with the reason when it does not parse.
std::optional<std::vector<uint32_t>> contentModMawItemFileIds(const std::string &text, std::string &errorMessage);

// The maps a maw_balance file lists, lower case, checked for what a mod may give: `maps` (its own new maps, each with
// its band), `bosses` and `madness_map_level_exclusions` (its own monsters), `version` and `changelog` (ignored);
// never `band_overrides`, `implants` or the top-level `density` and `completion_exclude`, which change maps and
// monsters not its own. Its own monsters are the ones it adds (`ownMonsters`, monster_stats records), not every number
// of its range. The problems name the file's path.
std::vector<std::string> contentModMawBalanceProblems(const ContentModManifest &mod, const std::string &path,
    const std::string &text, const std::set<uint32_t> &ownMonsters, std::vector<std::string> &maps);

// The problems of a maw_items file: an id that is not one of the mod's own items (`ownItems`).
std::vector<std::string> contentModMawItemProblems(const std::string &path, const std::string &text,
    const std::set<uint32_t> &ownItems, std::vector<uint32_t> &ids);

// A map's MAW level band (low, mid, high B levels) and its Beyond Madness level (0: none).
struct ContentModMawMapLevel
{
    std::array<double, 3> band = {1, 1, 1};
    int madnessLevel = 0;
};

// A way onto a map: a boat or stable route, a house's exit, a map addition's entrance, a map script's MoveToMap.
struct ContentModMawArrival
{
    std::string from;
    std::string to;
};

// The maps a map script moves the party to (`MoveToMap(..., "file")`), lower case.
std::vector<std::string> contentModScriptMapMoves(const std::string &script);

struct ContentModMawMapDerivation
{
    std::string map;
    ContentModMawMapLevel level;
    // The map it is reached from whose level it takes; empty when nothing leads to it (the world's start map's).
    std::string from;
    std::string starterMap;
};

// The levels of a mod's new maps that MAW does not list: the lowest band (by its sum) of the maps that lead to it,
// through the mod's other new maps too, with that map's Beyond Madness level; without a way in, the band of
// `starterMap` (the world's start map). `listed` answers for the maps MAW lists.
std::vector<ContentModMawMapDerivation> deriveContentModMawMaps(const std::vector<std::string> &maps,
    const std::function<std::optional<ContentModMawMapLevel>(const std::string &)> &listed,
    const std::vector<ContentModMawArrival> &arrivals, const std::string &starterMap);

// The check's line for an item and for a map: "MAW: explicit", "MAW: derived from 11 (Iron Broadsword)",
// "MAW: derived artifact (...)", "MAW: plays its Standard row", "MAW: derived from out09.odm (24/27/30)".
std::string contentModMawItemText(const ContentModMawItemDerivation &derivation, const std::string &borrowedName);
std::string contentModMawMapText(const ContentModMawMapDerivation &derivation);
}
