#pragma once

#include "game/party/CharacterState.h"

#include <optional>
#include <string_view>

namespace OpenYAMM::Game::CharacterDollLayout
{
struct Slot
{
    const char *pLayoutId;
    EquipmentSlot slot;
    const char *pLayoutWithHelmet = nullptr;

    constexpr const char *layoutId(bool hideHelmets) const
    {
        return hideHelmets && pLayoutWithHelmet != nullptr ? pLayoutWithHelmet : pLayoutId;
    }
};

// Normalized layout ids for both drawing and hit testing.
inline constexpr Slot Slots[] = {
    {"characterdollbowslot", EquipmentSlot::Bow},
    {"characterdollrighthandslot", EquipmentSlot::MainHand},
    {"characterdolllefthandslot", EquipmentSlot::OffHand},
    {"characterdollarmorslot", EquipmentSlot::Armor},
    {"characterdollhelmetslot", EquipmentSlot::Helm, "characterdolljewelryhelmetslot"},
    {"characterdollbeltslot", EquipmentSlot::Belt},
    {"characterdollcloakslot", EquipmentSlot::Cloak},
    {"characterdollbootsslot", EquipmentSlot::Boots},
    {"characterdollamuletslot", EquipmentSlot::Amulet, "characterdollamuletwithhelmetslot"},
    {"characterdollgauntletsslot", EquipmentSlot::Gauntlets, "characterdollgauntletswithhelmetslot"},
    {"characterdollring1slot", EquipmentSlot::Ring1},
    {"characterdollring2slot", EquipmentSlot::Ring2},
    {"characterdollring3slot", EquipmentSlot::Ring3},
    {"characterdollring4slot", EquipmentSlot::Ring4},
    {"characterdollring5slot", EquipmentSlot::Ring5},
    {"characterdollring6slot", EquipmentSlot::Ring6},
};

constexpr bool inJewelryView(EquipmentSlot slot, bool hideHelmets)
{
    return (slot == EquipmentSlot::Helm && hideHelmets) || slot == EquipmentSlot::Gauntlets
        || slot == EquipmentSlot::Amulet || (slot >= EquipmentSlot::Ring1 && slot <= EquipmentSlot::Ring6);
}

constexpr std::optional<EquipmentSlot> visibleSlot(std::string_view normalizedId, bool jewelryOpen, bool hideHelmets)
{
    if (normalizedId.starts_with("characterdoll"))
    {
        for (const Slot &target : Slots)
        {
            if (normalizedId == target.layoutId(hideHelmets)
                && (jewelryOpen || !inJewelryView(target.slot, hideHelmets)))
            {
                return target.slot;
            }
        }
    }
    return std::nullopt;
}
}
