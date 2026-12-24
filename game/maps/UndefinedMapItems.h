#pragma once

#include "game/maps/MapDeltaData.h"
#include "game/maps/MapItemSourceData.h"

#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// A place in a map that names an item no items table defines (a mod's map whose item was renumbered or never added).
struct UndefinedMapItem
{
    // Who holds it, for a message: "monster 3 (Goblin) carries", "ground item 5 is".
    std::string holder;
    uint32_t itemId = 0;
};

using ItemDefinedCheck = std::function<bool(uint32_t itemId)>;

// Takes the undefined items off a map's monsters and off its floor, and returns them. The game cannot give such an item
// to the party, and a save that kept its number would not load. An item the party dropped itself is left alone: the
// save's own check answers for the party's belongings.
std::vector<UndefinedMapItem> dropUndefinedMapItems(
    std::vector<MapDeltaActor> &actors,
    std::vector<MapDeltaSpriteObject> &spriteObjects,
    const ItemDefinedCheck &isDefined);

// Every undefined item a map's authored state names: its monsters' and floor items, its chests' records, its placed
// world items and its loot containers (oymap mod check).
std::vector<UndefinedMapItem> undefinedAuthoredMapItems(
    const std::vector<MapDeltaActor> &actors,
    const std::vector<MapDeltaSpriteObject> &spriteObjects,
    const std::vector<MapDeltaChest> &chests,
    const MapItemSourceData &itemSources,
    const ItemDefinedCheck &isDefined);
}
