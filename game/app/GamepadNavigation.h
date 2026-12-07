#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <vector>

namespace OpenYAMM::Game
{
// The clickable things of the open screen, in pointer pixels, for the pad's D-pad. A screen adds them while it draws
// or hit-tests a frame (GameplayInputFrame::pGamepadTargets is set only while a pad drives the pointer); the next
// frame's D-pad press moves the pointer to the nearest one in its direction.
struct GamepadNavigationTarget
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
    // A slider: with the pointer on it, the D-pad's left and right change its value (as the arrow keys) instead of
    // moving to the next target.
    bool adjustable = false;

    bool contains(float pointX, float pointY) const
    {
        return pointX >= x && pointX < x + width && pointY >= y && pointY < y + height;
    }
};

class GamepadNavigationTargets
{
public:
    void add(float x, float y, float width, float height, bool adjustable = false)
    {
        if (width > 0.0f && height > 0.0f && m_targets.size() < MaxTargets)
        {
            m_targets.push_back({x, y, width, height, adjustable});
        }
    }

    bool adjustableAt(float pointX, float pointY) const
    {
        for (const GamepadNavigationTarget &target : m_targets)
        {
            if (target.adjustable && target.contains(pointX, pointY))
            {
                return true;
            }
        }

        return false;
    }

    void clear()
    {
        m_targets.clear();
    }

    const std::vector<GamepadNavigationTarget> &targets() const
    {
        return m_targets;
    }

    // A bag overview's four grids under a held item are 504 cells by themselves.
    static constexpr size_t MaxTargets = 1024;

private:
    std::vector<GamepadNavigationTarget> m_targets;
};

// The centre of the target the D-pad moves to from the pointer, or unset when nothing lies that way. direction is one
// of GamepadNavigateUp/Down/Left/Right (GamepadMapper.h). From the target under the pointer it takes the nearest one in
// the direction, favouring targets in line; with nothing under the pointer it takes the nearest one that way, or the
// nearest of all when nothing lies that way.
std::optional<std::array<float, 2>> gamepadNavigationStep(
    const std::vector<GamepadNavigationTarget> &targets,
    float pointerX,
    float pointerY,
    uint8_t direction);
} // namespace OpenYAMM::Game
