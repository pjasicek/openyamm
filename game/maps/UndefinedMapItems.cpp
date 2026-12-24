#include "game/maps/UndefinedMapItems.h"

#include "game/SpriteObjectDefs.h"

#include <cstring>

namespace OpenYAMM::Game
{
namespace
{
// A chest's records are laid out as a floor item's.
constexpr size_t ChestItemRecordSize = SpriteObjectContainingItemSize;

std::string actorHolder(const MapDeltaActor &actor, size_t index)
{
    return "monster " + std::to_string(index) + (actor.name.empty() ? "" : " (" + actor.name + ")") + " carries";
}

std::string groundHolder(size_t index)
{
    return "ground item " + std::to_string(index) + " is";
}

// The item a floor object holds, 0 for an object that holds none for the party (a taken one, a missile, a loot bag,
// whose items are its container's).
uint32_t groundItemId(const MapDeltaSpriteObject &object)
{
    if (object.semanticLootContainer || (object.attributes & (SpriteAttrRemoved | SpriteAttrMissile)) != 0)
    {
        return 0;
    }

    return object.heldItem ? object.heldItem->objectDescriptionId
                           : spriteObjectContainedItemId(object.rawContainingItem);
}
}

std::vector<UndefinedMapItem> dropUndefinedMapItems(
    std::vector<MapDeltaActor> &actors,
    std::vector<MapDeltaSpriteObject> &spriteObjects,
    const ItemDefinedCheck &isDefined)
{
    std::vector<UndefinedMapItem> dropped;

    for (size_t index = 0; index < actors.size(); ++index)
    {
        MapDeltaActor &actor = actors[index];

        if (actor.carriedItemId != 0 && !isDefined(actor.carriedItemId))
        {
            dropped.push_back({actorHolder(actor, index), actor.carriedItemId});
            actor.carriedItemId = 0;
        }
    }

    for (size_t index = 0; index < spriteObjects.size(); ++index)
    {
        MapDeltaSpriteObject &object = spriteObjects[index];
        const uint32_t itemId = groundItemId(object);

        if (itemId != 0 && (object.attributes & SpriteAttrDroppedByPlayer) == 0 && !isDefined(itemId))
        {
            // Removed as a taken item is, so the objects after it keep their places.
            dropped.push_back({groundHolder(index), itemId});
            object.attributes |= SpriteAttrRemoved;
        }
    }

    return dropped;
}

std::vector<UndefinedMapItem> undefinedAuthoredMapItems(
    const std::vector<MapDeltaActor> &actors,
    const std::vector<MapDeltaSpriteObject> &spriteObjects,
    const std::vector<MapDeltaChest> &chests,
    const MapItemSourceData &itemSources,
    const ItemDefinedCheck &isDefined)
{
    std::vector<UndefinedMapItem> undefined;
    const auto check = [&undefined, &isDefined](const std::string &holder, uint32_t itemId)
    {
        if (itemId != 0 && !isDefined(itemId))
        {
            undefined.push_back({holder, itemId});
        }
    };

    for (size_t index = 0; index < actors.size(); ++index)
    {
        check(actorHolder(actors[index], index), actors[index].carriedItemId);
    }

    for (size_t index = 0; index < spriteObjects.size(); ++index)
    {
        check(groundHolder(index), groundItemId(spriteObjects[index]));
    }

    for (size_t index = 0; index < chests.size(); ++index)
    {
        const std::vector<uint8_t> &records = chests[index].rawItems;

        for (size_t offset = 0; offset + ChestItemRecordSize <= records.size(); offset += ChestItemRecordSize)
        {
            int32_t itemId = 0;
            std::memcpy(&itemId, records.data() + offset, sizeof(itemId));

            // A negative number is a random item of a treasure level.
            if (itemId > 0)
            {
                check("chest " + std::to_string(index) + " holds", uint32_t(itemId));
            }
        }
    }

    for (const MapWorldItemSource &source : itemSources.worldItems)
    {
        const std::string holder = "world item " + source.sourceId + " is";
        check(holder, source.itemId);

        for (const uint32_t itemId : source.randomItemPool)
        {
            check(holder, itemId);
        }
    }

    for (const MapLootContainerSource &source : itemSources.lootContainers)
    {
        const std::string holder = "loot container " + source.sourceId + " holds";

        for (const MapFixedContainerItem &item : source.fixedItems)
        {
            check(holder, item.itemId);
        }

        for (const uint32_t itemId : source.randomItemPool)
        {
            check(holder, itemId);
        }
    }

    return undefined;
}
}
