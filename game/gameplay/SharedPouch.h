#pragma once

#include "game/party/InventoryItem.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class Party;
struct HouseEntry;

// The players' shared pouch of a co-op world (CampaignState::sharedPouch). Its items move here and nowhere else, in the
// game that runs the world alone (PlayerCommands::sharedPouch): each function takes an item out of one place that
// game holds and puts it into another in one step, so that whatever a slow line drops or repeats, an item is never in
// both and never in neither. A guest's game only asks, naming the item it means.
namespace SharedPouch
{
enum class Operation : uint8_t
{
    // The item in the player's hand goes in.
    Put = 0,
    // All of the player's new loot pouch that may go in does.
    PutNewLoot,
    // An item comes out into the player's bags, or its empty hand when they are full.
    Take,
    // Items are sold to the shop whose Sell screen the player has open; the gold is every player's.
    Sell,
    // An item in the pouch is identified and repaired where it lies, by the player's party.
    LookOver,
};
constexpr uint8_t OperationCount = 5;
// The most items a request may name: more than a player can pick in one go, less than would hold the host up.
constexpr size_t MaxRequestItems = 1024;

struct Request
{
    Operation operation = Operation::Put;
    // What the player means: the item in its hand, the item to take or to look over, the items to sell.
    std::vector<InventoryItem> items;
};

struct Result
{
    // How many items moved or were sold.
    size_t count = 0;
    // The name of the last of them.
    std::string itemName;
    // The gold each player got for a sale; the seller has goldLeftOver more.
    int goldEach = 0;
    int goldLeftOver = 0;
    // What the player is told: what was done, or why nothing was.
    std::string status;
};

// Whether the two are the same thing wherever they lie.
bool sameItem(const InventoryItem &left, const InventoryItem &right);
// Why the item may not go in, in the player's language; nothing when it may. Quest items are the world's already, and
// what may not be dropped may not be passed on either.
std::optional<std::string> putRefusal(const Party &party, const InventoryItem &item);
// The hand's item goes in, if it is the one the player means. The party's own skills identify and repair it on the
// way, as a look at it in the bags would.
Result put(Party &party, std::optional<InventoryItem> &hand, const InventoryItem &meant);
Result putNewLoot(Party &party);
// An item like the one meant is handed to `give`, which says whether the player had room for it; without room it stays.
// Of two players who want one item the first gets it.
using Give = std::function<bool(const InventoryItem &)>;
Result take(Party &party, const InventoryItem &meant, const Give &give);
// Whether a look at the item could still change it: it is unidentified or broken.
bool needsLook(const Party &party, const InventoryItem &item);
// Whether the party's own and lent skills, or its hirelings, would identify or repair it.
bool canLookOver(const Party &party, const InventoryItem &item);
// The party looks over an item in the pouch, as a right click does one in its bags: another player's skill may be what
// the one who put it in lacked.
Result lookOver(Party &party, const InventoryItem &meant);
// Sells what is still there of the items meant, at the prices the seller gets, and splits the gold evenly between
// `parties` (the seller's among them); the coins left over are the seller's.
Result sell(
    Party &seller,
    const std::vector<Party *> &parties,
    const HouseEntry &houseEntry,
    int effectiveReputation,
    const std::vector<InventoryItem> &meant);
}
}
