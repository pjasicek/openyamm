#pragma once

#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/maps/MapDeltaData.h"
#include "game/tables/MapStats.h"

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class ChestTable;
struct EventRuntimeState;
class ItemTable;
class Party;
class StandardItemEnchantTable;
class SpecialItemEnchantTable;

struct ChestTrapOpenContext
{
    float trapX = 0.0f;
    float trapY = 0.0f;
    float trapZ = 0.0f;
    float partyX = 0.0f;
    float partyY = 0.0f;
    float partyZ = 0.0f;
    uint32_t seed = 0;
    bool openedByTelekinesis = false;
};

struct ChestTrapMemberResult
{
    size_t memberIndex = 0;
    bool avoided = false;
    int damage = 0;
};

struct ChestTrapOpenResult
{
    bool shouldOpenChest = true;
    // Why the rules keep the chest shut before any trap (MAW's Doom chests); empty when they do not.
    std::string refusal;
    bool trapWasPresent = false;
    bool trapDisarmed = false;
    bool trapDischarged = false;
    bool openedByTelekinesis = false;
    uint16_t trapObjectId = 0;
    CombatDamageType damageType = CombatDamageType::Physical;
    int trapDamage = 0;
    std::vector<ChestTrapMemberResult> memberResults;
};

GameplayChestViewState buildMaterializedChestView(
    uint32_t chestId,
    const MapDeltaChest &chest,
    int mapTreasureLevel,
    int mapId,
    uint32_t sessionChestSeed,
    const ChestTable *pChestTable,
    const ItemTable *pItemTable,
    Party *pParty,
    const std::string &worldId);

bool takeChestItem(GameplayChestViewState &view, size_t itemIndex, GameplayChestItemState &item);
bool takeChestItemAt(GameplayChestViewState &view, uint8_t gridX, uint8_t gridY, GameplayChestItemState &item);
bool tryPlaceChestItemAt(
    GameplayChestViewState &view,
    const GameplayChestItemState &item,
    uint8_t gridX,
    uint8_t gridY);

// evt.EnsureChestItem: puts the item into the chest unless it is there already, at the cell, else the first free place,
// else hidden until there is room.
void ensureChestItem(
    GameplayChestViewState &view,
    uint32_t itemId,
    uint8_t gridX,
    uint8_t gridY,
    const ItemTable *pItemTable);

ChestTrapOpenResult resolveChestTrapOpen(
    const Party &party,
    const MapStatsEntry &map,
    uint16_t chestFlags,
    const ChestTrapOpenContext &context,
    const ItemTable *pItemTable,
    const StandardItemEnchantTable *pStandardItemEnchantTable,
    const SpecialItemEnchantTable *pSpecialItemEnchantTable);

void applyChestTrapOpenResultToParty(Party &party, const ChestTrapOpenResult &result);

// Whether opening a chest with these flags shows its loot: false when the rules refuse it or a trap the party cannot
// disarm goes off instead. The original ends the opening event there (a one-time quest chest's bit stays clear).
bool chestOpensForParty(const Party &party, const MapStatsEntry &map, uint16_t chestFlags);

// A chest's flags with the bits evt.SetChestBit queued in this event, which the world applies after it.
uint16_t chestFlagsWithEventBits(uint16_t chestFlags, const EventRuntimeState *pEventRuntimeState, uint32_t chestId);

// Value of one chest or corpse entry: its gold, or the item's value with enchantments times its quantity.
int chestItemValue(
    const GameplayChestItemState &item,
    const ItemTable *pItemTable,
    const StandardItemEnchantTable *pStandardItemEnchantTable,
    const SpecialItemEnchantTable *pSpecialItemEnchantTable);
}
