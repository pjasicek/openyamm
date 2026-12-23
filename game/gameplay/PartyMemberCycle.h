#pragma once

#include "game/app/KeyboardBindings.h"

#include <cstddef>
#include <functional>
#include <optional>

namespace OpenYAMM::Game
{
// The Char Cycle key steps to the next member, and with Shift held to the previous one (OY-862). Shift is also the
// walk/run key, so while the party walks in play the key keeps stepping forward. A Char Cycle bound to a Shift key
// steps forward: the other Shift turns it round.
inline bool partyCycleGoesBackward(
    bool leftShiftHeld,
    bool rightShiftHeld,
    const InputBinding &cycleBinding,
    bool partyWalksInPlay)
{
    const auto isCycleKey = [&cycleBinding](SDL_Scancode scancode)
    {
        return cycleBinding.kind == InputBindingKind::Keyboard && cycleBinding.scancode == scancode;
    };

    return !partyWalksInPlay
        && ((leftShiftHeld && !isCycleKey(SDL_SCANCODE_LSHIFT))
            || (rightShiftHeld && !isCycleKey(SDL_SCANCODE_RSHIFT)));
}

// The nearest member that way for which canSelect holds, the current one last; none when there is none.
inline std::optional<size_t> stepPartyMember(
    size_t currentIndex,
    size_t memberCount,
    bool backward,
    const std::function<bool(size_t)> &canSelect)
{
    for (size_t offset = 1; offset <= memberCount; ++offset)
    {
        const size_t step = backward ? memberCount - offset : offset;
        const size_t memberIndex = (currentIndex % memberCount + step) % memberCount;

        if (canSelect(memberIndex))
        {
            return memberIndex;
        }
    }

    return std::nullopt;
}
} // namespace OpenYAMM::Game
