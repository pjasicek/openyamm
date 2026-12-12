#include "game/party/SpellCooldowns.h"

#include "game/party/Party.h"

#include <algorithm>

namespace OpenYAMM::Game
{
float spellCooldownRemaining(const Character &character, uint32_t spellId)
{
    for (const SpellCooldown &cooldown : character.spellCooldowns)
    {
        if (cooldown.spellId == spellId)
        {
            return cooldown.remainingSeconds;
        }
    }

    return 0.0f;
}

void startSpellCooldown(Character &character, uint32_t spellId, float seconds)
{
    if (seconds <= 0.0f)
    {
        return;
    }

    for (SpellCooldown &cooldown : character.spellCooldowns)
    {
        if (cooldown.spellId == spellId)
        {
            cooldown.remainingSeconds = seconds;
            return;
        }
    }

    character.spellCooldowns.push_back({spellId, seconds});
}

void clearSpellCooldown(Character &character, uint32_t spellId)
{
    std::erase_if(character.spellCooldowns,
        [spellId](const SpellCooldown &cooldown)
        {
            return cooldown.spellId == spellId;
        });
}

void advanceSpellCooldowns(Character &character, float seconds)
{
    if (seconds <= 0.0f || character.spellCooldowns.empty())
    {
        return;
    }

    for (SpellCooldown &cooldown : character.spellCooldowns)
    {
        cooldown.remainingSeconds -= seconds;
    }

    std::erase_if(character.spellCooldowns,
        [](const SpellCooldown &cooldown)
        {
            return cooldown.remainingSeconds <= 0.0f;
        });
}
}
