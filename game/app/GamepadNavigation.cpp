#include "game/app/GamepadNavigation.h"

#include "game/app/GamepadMapper.h"

#include <cmath>

namespace OpenYAMM::Game
{
std::optional<std::array<float, 2>> gamepadNavigationStep(
    const std::vector<GamepadNavigationTarget> &targets,
    float pointerX,
    float pointerY,
    uint8_t direction)
{
    if (targets.empty())
    {
        return std::nullopt;
    }

    const auto centerX = [](const GamepadNavigationTarget &target) { return target.x + target.width * 0.5f; };
    const auto centerY = [](const GamepadNavigationTarget &target) { return target.y + target.height * 0.5f; };
    std::optional<size_t> current;

    // The smallest target under the pointer is the one it is on: an item in a bag before the bag's grid.
    for (size_t index = 0; index < targets.size(); ++index)
    {
        if (targets[index].contains(pointerX, pointerY)
            && (!current
                || targets[index].width * targets[index].height
                    < targets[*current].width * targets[*current].height))
        {
            current = index;
        }
    }

    const float fromX = current ? centerX(targets[*current]) : pointerX;
    const float fromY = current ? centerY(targets[*current]) : pointerY;
    std::optional<size_t> best;
    float bestScore = 0.0f;
    std::optional<size_t> nearest;
    float nearestDistance = 0.0f;

    for (size_t index = 0; index < targets.size(); ++index)
    {
        if (current && index == *current)
        {
            continue;
        }

        const float dx = centerX(targets[index]) - fromX;
        const float dy = centerY(targets[index]) - fromY;
        float along = dx;
        float across = dy;

        if (direction == GamepadNavigateUp)
        {
            along = -dy;
            across = dx;
        }
        else if (direction == GamepadNavigateDown)
        {
            along = dy;
            across = dx;
        }
        else if (direction == GamepadNavigateLeft)
        {
            along = -dx;
        }

        // Ahead by more than a pixel; sideways distance costs double, so the next button in line wins over a nearer
        // one off to the side.
        if (along > 1.0f)
        {
            const float score = along + 2.0f * std::fabs(across);

            if (!best || score < bestScore)
            {
                best = index;
                bestScore = score;
            }
        }

        const float distance = dx * dx + dy * dy;

        if (!nearest || distance < nearestDistance)
        {
            nearest = index;
            nearestDistance = distance;
        }
    }

    if (!best && !current)
    {
        best = nearest;
    }

    if (!best)
    {
        return std::nullopt;
    }

    return std::array<float, 2>{centerX(targets[*best]), centerY(targets[*best])};
}
} // namespace OpenYAMM::Game
