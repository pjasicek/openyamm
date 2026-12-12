#include "game/gameplay/ClassAbilityLooks.h"

#include "game/party/Party.h"
#include "game/rules/ClassAbilities.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
namespace ClassAbilityLooks
{
namespace
{
// The colours of tools/fx/generate_projectile_effects.py's advanced_class_effects(): RAGE_RED, STORM_BLUE.
constexpr std::array<float, 3> FrenzyColor = {0.95f, 0.24f, 0.16f};
constexpr std::array<float, 3> ThunderRuneColor = {0.55f, 0.78f, 1.0f};
}

float knockbackScale(float actorHeight)
{
    return std::clamp(actorHeight / KnockbackReferenceHeight, KnockbackMinScale, KnockbackMaxScale);
}

ElementalDamageBonuses runeAccents(const Character &attacker, const CharacterAttackResult &attack)
{
    ElementalDamageBonuses accents;
    const float thunderShare = ClassAbilities::thunderRuneShare(attacker);

    if (thunderShare > 0.0f && attack.mode == CharacterAttackMode::Melee)
    {
        accents.air = std::max(1, int(std::lround(float(std::max(0, attack.damage)) * thunderShare)));
    }

    return accents;
}

WeaponGlow weaponGlow(const Character &character)
{
    WeaponGlow glow;
    const ClassAbilityState &abilities = character.classAbilities;

    for (const auto &[running, color] : {std::pair{ClassAbilities::frenzyRunning(character), FrenzyColor},
             std::pair{abilities.thunderRuneSeconds > 0.0f, ThunderRuneColor}})
    {
        if (running)
        {
            glow.colors[glow.count++] = color;
        }
    }

    return glow;
}
}
}
