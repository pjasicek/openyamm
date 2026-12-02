#pragma once

#include <SDL3/SDL.h>

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace OpenYAMM::Game::GamepadSnap
{
// The gamepad D-pad snaps the cursor to the clickable things of an open screen. A screen's pointer hit test adds the
// rectangle of each thing it can click (window pixels, the pointer's space); handle() then moves the cursor to the
// nearest one in the pressed direction and forgets them.
struct Rect
{
    float x = 0.0f;
    float y = 0.0f;
    float width = 0.0f;
    float height = 0.0f;
};

inline std::vector<Rect> &rects()
{
    static std::vector<Rect> s_rects;
    return s_rects;
}

inline void clear()
{
    rects().clear();
}

inline void add(float x, float y, float width, float height)
{
    if (width > 0.0f && height > 0.0f && rects().size() < 512)
    {
        rects().push_back({x, y, width, height});
    }
}

// mask: bit 0 up, 1 down, 2 left, 3 right (GameplayInputFrame::gamepadDpadPressed); only the directions in `allowed`
// move. Returns true when the cursor moved.
inline bool handle(uint8_t mask, float pointerX, float pointerY, uint8_t allowed = 15)
{
    std::vector<Rect> candidates;
    candidates.swap(rects());
    mask = uint8_t(mask & allowed);

    if (mask == 0 || candidates.empty())
    {
        return false;
    }

    const auto centerX = [](const Rect &rect) { return rect.x + rect.width * 0.5f; };
    const auto centerY = [](const Rect &rect) { return rect.y + rect.height * 0.5f; };
    int current = -1;

    for (size_t index = 0; index < candidates.size(); ++index)
    {
        const Rect &rect = candidates[index];

        if (pointerX >= rect.x && pointerX < rect.x + rect.width && pointerY >= rect.y
            && pointerY < rect.y + rect.height)
        {
            current = int(index);
            break;
        }
    }

    int best = -1;
    float bestScore = 0.0f;
    int fallback = -1;
    float fallbackScore = 0.0f;

    for (size_t index = 0; index < candidates.size(); ++index)
    {
        if (int(index) == current)
        {
            continue;
        }

        const float fromX = current >= 0 ? centerX(candidates[current]) : pointerX;
        const float fromY = current >= 0 ? centerY(candidates[current]) : pointerY;
        const float dx = centerX(candidates[index]) - fromX;
        const float dy = centerY(candidates[index]) - fromY;
        float along = 0.0f;
        float across = 0.0f;

        if ((mask & 1) != 0)
        {
            along = -dy;
            across = dx;
        }
        else if ((mask & 2) != 0)
        {
            along = dy;
            across = dx;
        }
        else if ((mask & 4) != 0)
        {
            along = -dx;
            across = dy;
        }
        else
        {
            along = dx;
            across = dy;
        }

        if (along > 1.0f)
        {
            const float score = along + 2.0f * std::fabs(across);

            if (best < 0 || score < bestScore)
            {
                best = int(index);
                bestScore = score;
            }
        }
        else if (current < 0)
        {
            // Nothing under the cursor and nothing that way: the nearest one, whichever side it is on.
            const float score = dx * dx + dy * dy;

            if (fallback < 0 || score < fallbackScore)
            {
                fallback = int(index);
                fallbackScore = score;
            }
        }
    }

    if (best < 0)
    {
        best = fallback;
    }

    if (best < 0)
    {
        return false;
    }

    SDL_Window *pWindow = SDL_GetKeyboardFocus();

    if (pWindow == nullptr)
    {
        pWindow = SDL_GetMouseFocus();
    }

    if (pWindow == nullptr)
    {
        return false;
    }

    SDL_WarpMouseInWindow(pWindow, centerX(candidates[best]), centerY(candidates[best]));
    return true;
}
} // namespace OpenYAMM::Game::GamepadSnap
