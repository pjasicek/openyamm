#pragma once

#include "engine/Localization.h"
#include "game/content/RulesetOptions.h"

#include <array>

namespace OpenYAMM::Game
{
inline constexpr std::array<std::string_view, LootItemTypeCount> LootItemTypeNames = {Engine::trNoop("Sword"),
        Engine::trNoop("Dagger"), Engine::trNoop("Axe"), Engine::trNoop("Spear"), Engine::trNoop("Mace"),
        Engine::trNoop("Club"), Engine::trNoop("Staff"), Engine::trNoop("Bow"), Engine::trNoop("Throwing"),
        Engine::trNoop("Leather"), Engine::trNoop("Chain"), Engine::trNoop("Plate"), Engine::trNoop("Shield"),
        Engine::trNoop("Helm"), Engine::trNoop("Belt"), Engine::trNoop("Cloak"), Engine::trNoop("Gauntlets"),
        Engine::trNoop("Boots"), Engine::trNoop("Ring"), Engine::trNoop("Amulet"), Engine::trNoop("Wands"),
        Engine::trNoop("Scrolls"), Engine::trNoop("Potions"), Engine::trNoop("Reagents"), Engine::trNoop("Gems")};
}
