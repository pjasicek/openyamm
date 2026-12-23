#include "game/gameplay/SharedPouch.h"

#include "engine/Localization.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/items/ItemRuntime.h"
#include "game/party/CampaignState.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/tables/ItemTable.h"

#include <algorithm>
#include <limits>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
const ItemDefinition *definitionOf(const Party &party, const InventoryItem &item)
{
    return party.itemTable() != nullptr ? party.itemTable()->get(item.objectDescriptionId) : nullptr;
}

std::string nameOf(const Party &party, const InventoryItem &item)
{
    const ItemDefinition *pDefinition = definitionOf(party, item);
    return pDefinition != nullptr
        ? ItemRuntime::displayName(
              item, *pDefinition, party.standardItemEnchantTable(), party.specialItemEnchantTable())
        : Engine::tr("Unknown item");
}

// As a look at the item in the bags does (ItemRules::skillClicksRepairAndIdentify and the hirelings included).
void identifyAndRepair(const Party &party, InventoryItem &item)
{
    const ItemDefinition *pDefinition = definitionOf(party, item);

    if (pDefinition == nullptr)
    {
        return;
    }

    if (item.broken && party.canRepairItem(*pDefinition))
    {
        item.broken = false;
        item.identified = true;
    }

    if (!item.identified && (!ItemRuntime::requiresIdentification(*pDefinition) || party.canIdentifyItem(*pDefinition)))
    {
        item.identified = true;
    }
}

// The item of the pouch the player means: the one at the place it was seen, else any like it.
std::vector<InventoryItem>::iterator findMeant(std::vector<InventoryItem> &pouch, const InventoryItem &meant)
{
    const auto same = std::find(pouch.begin(), pouch.end(), meant);
    return same != pouch.end() ? same
        : std::find_if(pouch.begin(), pouch.end(),
              [&meant](const InventoryItem &item) { return SharedPouch::sameItem(item, meant); });
}
}

namespace SharedPouch
{
bool sameItem(const InventoryItem &left, const InventoryItem &right)
{
    InventoryItem placed = left;
    placed.gridX = right.gridX;
    placed.gridY = right.gridY;
    // The pouch gives an item the size its row says (Party::addToPouch), which one made without the table lacks.
    placed.width = right.width;
    placed.height = right.height;
    // A temporary enchantment's time runs on in the host's game between a guest's looks at it (CO-212).
    placed.temporaryBonusRemainingSeconds = right.temporaryBonusRemainingSeconds;
    // Another player's look may have identified or repaired it since this one saw it.
    placed.identified = right.identified;
    placed.broken = right.broken;
    return placed == right;
}

std::optional<std::string> putRefusal(const Party &party, const InventoryItem &item)
{
    const ItemDefinition *pDefinition = definitionOf(party, item);

    if (!party.campaign().sharedPouchOpen())
    {
        return Engine::tr("The shared pouch is closed: things can only be taken out");
    }

    if (party.pouchFor(item) == ItemPouch::Quest)
    {
        return Engine::tr("Quest items are every player's already");
    }

    if (pDefinition == nullptr || !party.rules().items.canDropToWorld(item, *pDefinition))
    {
        return Engine::tr("This cannot be given to another player");
    }

    return std::nullopt;
}

Result put(Party &party, std::optional<InventoryItem> &hand, const InventoryItem &meant)
{
    Result result;

    if (!hand || !sameItem(*hand, meant))
    {
        result.status = Engine::tr("That is no longer in hand");
        return result;
    }

    if (std::optional<std::string> refusal = putRefusal(party, *hand))
    {
        result.status = std::move(*refusal);
        return result;
    }

    InventoryItem item = *hand;
    identifyAndRepair(party, item);

    if (!party.addToPouch(ItemPouch::Shared, item))
    {
        result.status = Engine::tr("The shared pouch is full");
        return result;
    }

    hand.reset();
    result.count = 1;
    result.itemName = nameOf(party, item);
    result.status = Engine::tr("{item} is in the shared pouch now", {{"item", result.itemName}});
    return result;
}

Result putNewLoot(Party &party)
{
    Result result;

    if (!party.campaign().sharedPouchOpen())
    {
        result.status = Engine::tr("The shared pouch is closed: things can only be taken out");
        return result;
    }

    std::vector<InventoryItem> &loot = party.pouchItemsMutable(ItemPouch::Loot);
    const size_t before = loot.size();
    std::erase_if(loot,
        [&party, &result](const InventoryItem &item)
        {
            InventoryItem moved = item;
            identifyAndRepair(party, moved);

            if (putRefusal(party, item) || !party.addToPouch(ItemPouch::Shared, moved))
            {
                return false;
            }

            ++result.count;
            result.itemName = nameOf(party, moved);
            return true;
        });
    result.status = before == 0 ? Engine::tr("The new loot pouch is empty")
        : result.count == 0     ? Engine::tr("Nothing of the new loot could go into the shared pouch")
                                : Engine::trn("{count} item of the new loot is in the shared pouch now",
                                      "{count} items of the new loot are in the shared pouch now", int(result.count),
                                      {{"count", int(result.count)}});
    return result;
}

Result take(Party &party, const InventoryItem &meant, const Give &give)
{
    Result result;
    std::vector<InventoryItem> &pouch = party.campaign().sharedPouch();
    const auto found = findMeant(pouch, meant);

    if (found == pouch.end())
    {
        result.status = Engine::tr("Another player was quicker: it is gone");
        return result;
    }

    const InventoryItem item = *found;

    if (!give(item))
    {
        result.status = Engine::tr("Pack is Full!");
        return result;
    }

    // Giving touches the player's own bags alone, so the pouch is as it was.
    pouch.erase(found);
    result.count = 1;
    result.itemName = nameOf(party, item);
    result.status = Engine::tr("You took {item} from the shared pouch", {{"item", result.itemName}});
    return result;
}

bool needsLook(const Party &party, const InventoryItem &item)
{
    return definitionOf(party, item) != nullptr && (item.broken || !item.identified);
}

bool canLookOver(const Party &party, const InventoryItem &item)
{
    InventoryItem seen = item;
    identifyAndRepair(party, seen);
    return seen.identified != item.identified || seen.broken != item.broken;
}

Result lookOver(Party &party, const InventoryItem &meant)
{
    Result result;
    std::vector<InventoryItem> &pouch = party.campaign().sharedPouch();
    const auto found = findMeant(pouch, meant);

    if (found == pouch.end())
    {
        result.status = Engine::tr("Another player was quicker: it is gone");
        return result;
    }

    if (!needsLook(party, *found))
    {
        return result;
    }

    if (!canLookOver(party, *found))
    {
        result.status = Engine::tr("Your party lacks the skill for this item: another player may have it");
        return result;
    }

    const bool wasBroken = found->broken;
    identifyAndRepair(party, *found);
    result.count = 1;
    result.itemName = nameOf(party, *found);
    result.status = wasBroken && !found->broken ? Engine::tr("Repaired {item}.", {{"item", result.itemName}})
        : Engine::tr("Identified {item}.", {{"item", result.itemName}});
    return result;
}

Result sell(
    Party &seller,
    const std::vector<Party *> &parties,
    const HouseEntry &houseEntry,
    int effectiveReputation,
    const std::vector<InventoryItem> &meant)
{
    Result result;
    const ItemTable *pItemTable = seller.itemTable();
    const StandardItemEnchantTable *pStandardEnchants = seller.standardItemEnchantTable();
    const SpecialItemEnchantTable *pSpecialEnchants = seller.specialItemEnchantTable();

    if (pItemTable == nullptr || pStandardEnchants == nullptr || pSpecialEnchants == nullptr)
    {
        return result;
    }

    std::vector<InventoryItem> &pouch = seller.campaign().sharedPouch();
    int64_t total = 0;

    for (const InventoryItem &wanted : meant)
    {
        // Only the very one that was picked: another like it at another place may be one the players keep.
        const auto found = std::find_if(pouch.begin(), pouch.end(),
            [&wanted](const InventoryItem &item)
            { return item.gridX == wanted.gridX && item.gridY == wanted.gridY && sameItem(item, wanted); });

        // Asked for each: the rules buy some things once, so the first sale can refuse the second.
        if (found == pouch.end() || !HouseServiceRuntime::canSellTrashItem(seller, *pItemTable, houseEntry, *found))
        {
            continue;
        }

        const InventoryItem item = *found;
        total += HouseServiceRuntime::sellPrice(
            seller, *pItemTable, *pStandardEnchants, *pSpecialEnchants, houseEntry, item, effectiveReputation);
        pouch.erase(found);
        seller.rules().items.itemSold(seller, item);
        result.itemName = nameOf(seller, item);
        ++result.count;
    }

    if (result.count == 0)
    {
        result.status = Engine::tr("Nothing of it could be sold here");
        return result;
    }

    const int64_t shares = std::max<int64_t>(1, int64_t(parties.size()));
    total = std::min<int64_t>(total, std::numeric_limits<int>::max());
    result.goldEach = int(total / shares);
    result.goldLeftOver = int(total % shares);

    for (Party *pParty : parties)
    {
        if (pParty != nullptr && pParty != &seller)
        {
            pParty->addGold(result.goldEach, GoldReason::Sold);
        }
    }

    seller.addGold(result.goldEach + result.goldLeftOver, GoldReason::Sold);
    result.status = shares == 1
        ? Engine::trn("Sold {count} shared item for {gold} gold.", "Sold {count} shared items for {gold} gold.",
              int(result.count), {{"count", int(result.count)}, {"gold", result.goldEach}})
        : Engine::trn("Sold {count} shared item: {gold} gold for each player.",
              "Sold {count} shared items: {gold} gold for each player.", int(result.count),
              {{"count", int(result.count)}, {"gold", result.goldEach}});
    return result;
}
}
}
