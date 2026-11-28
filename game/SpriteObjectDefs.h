#pragma once

#include <cstddef>
#include <cstdint>
#include <cstring>
#include <vector>

namespace OpenYAMM::Game
{
constexpr size_t SpriteObjectContainingItemSize = 0x24;
constexpr uint16_t ObjectDescNoSprite = 0x0001;
constexpr uint16_t ObjectDescNoCollision = 0x0002;
constexpr uint16_t ObjectDescTemporary = 0x0004;
constexpr uint16_t ObjectDescSftLifetime = 0x0008;
constexpr uint16_t ObjectDescUnpickable = 0x0010;
constexpr uint16_t ObjectDescNoGravity = 0x0020;
constexpr uint16_t ObjectDescInteractable = 0x0040;
constexpr uint16_t ObjectDescBounce = 0x0080;
constexpr uint16_t ObjectDescTrailParticle = 0x0100;
constexpr uint16_t ObjectDescTrailFire = 0x0200;
constexpr uint16_t ObjectDescTrailLine = 0x0400;
// OpenYAMM's own: the object's area burst never harms a party (any player's, the shooter's own included); monsters
// take it as before (GameplayProjectileService::buildProjectileAreaImpact). Hesper's Blaster Cannon orb.
constexpr uint16_t ObjectDescSparesParty = 0x4000;

constexpr uint16_t SpriteAttrTemporary = 0x0002;
constexpr uint16_t SpriteAttrMissile = 0x0100;
constexpr uint16_t SpriteAttrRemoved = 0x0200;
constexpr uint16_t SpriteAttrDroppedByPlayer = 0x0400;
// A ground item the party has spotted (WorldItemSpotter): saved with the item and never cleared. The original formats
// use no bit above 0x0200.
constexpr uint16_t SpriteAttrSpotted = 0x0800;

inline bool hasContainingItemPayload(const std::vector<uint8_t> &rawContainingItem)
{
    for (uint8_t value : rawContainingItem)
    {
        if (value != 0)
        {
            return true;
        }
    }

    return false;
}

inline uint32_t spriteObjectContainedItemId(const std::vector<uint8_t> &rawContainingItem)
{
    uint32_t itemId = 0;

    if (rawContainingItem.size() >= sizeof(itemId))
    {
        std::memcpy(&itemId, rawContainingItem.data(), sizeof(itemId));
    }

    return itemId;
}

inline void writeSpriteObjectContainedItemPayload(std::vector<uint8_t> &rawContainingItem, uint32_t itemId)
{
    rawContainingItem.assign(SpriteObjectContainingItemSize, 0);

    if (itemId == 0)
    {
        return;
    }

    constexpr uint32_t DefaultQuantity = 1;
    std::memcpy(rawContainingItem.data(), &itemId, sizeof(itemId));
    std::memcpy(rawContainingItem.data() + 0x04, &DefaultQuantity, sizeof(DefaultQuantity));
}
}
