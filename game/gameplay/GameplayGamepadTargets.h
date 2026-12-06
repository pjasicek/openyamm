#pragma once

#include "game/gameplay/GameplayInputFrame.h"

#include <initializer_list>
#include <optional>

namespace OpenYAMM::Game
{
// Adds HUD layout elements as targets for a gamepad's D-pad (GamepadNavigation.h) while a pad is connected.
// Context is anything with findHudLayoutElement and resolveHudLayoutElement (the screen runtime, an overlay context).
template <typename Context>
void addHudGamepadTargets(
    Context &context, const GameplayInputFrame &input, std::initializer_list<const char *> layoutIds)
{
    if (input.pGamepadTargets == nullptr)
    {
        return;
    }

    for (const char *pLayoutId : layoutIds)
    {
        const auto *pLayout = context.findHudLayoutElement(pLayoutId);

        if (pLayout == nullptr)
        {
            continue;
        }

        const auto resolved = context.resolveHudLayoutElement(
            pLayoutId, input.screenWidth, input.screenHeight, pLayout->width, pLayout->height);

        if (resolved)
        {
            input.addGamepadTarget(resolved->x, resolved->y, resolved->width, resolved->height);
        }
    }
}
} // namespace OpenYAMM::Game
