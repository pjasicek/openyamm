#pragma once

#include <cstdint>

namespace OpenYAMM::Game
{
// What a ruleset notes at the cast for a party's own area spell that catches a party (CombatRules::partyBlastFacts):
// the caster's dice per roll, the flat damage, the number of rolls and the caster's base level. The cast request
// carries it to the missile and the missile to the hit, so a blast that lands frames later, or on a co-op host's game
// for a guest's cast, is still sized by its caster and by nothing of the map. Not saved: a missile in flight across
// a load deals its own damage.
struct PartyBlastFacts
{
    int diceMin = 0;
    int diceMax = 0;
    int add = 0;
    uint32_t rolls = 0;
    int casterBaseLevel = 0;
};
}
