#include "game/gameplay/GameplayMouseLookPointer.h"

#include <SDL3/SDL.h>

#include <algorithm>

namespace OpenYAMM::Game
{
void rememberPointerOverScreen(GameplayMouseLookPointer &pointer, SDL_Window *pWindow)
{
    int width = 0;
    int height = 0;

    if (!SDL_GetWindowSize(pWindow, &width, &height) || width <= 0 || height <= 0)
    {
        return;
    }

    float x = 0.0f;
    float y = 0.0f;
    SDL_GetMouseState(&x, &y);
    pointer.overScreen(
        {std::clamp(x / static_cast<float>(width), 0.0f, 1.0f), std::clamp(y / static_cast<float>(height), 0.0f, 1.0f)},
        SDL_GetTicks());
}

void placePointerAfterMouseLook(GameplayMouseLookPointer &pointer, SDL_Window *pWindow, bool screenOpen)
{
    const GameplayMouseLookPointer::Share share = pointer.mouseLookEnded(screenOpen, SDL_GetTicks());
    int width = 0;
    int height = 0;

    if (SDL_GetWindowSize(pWindow, &width, &height) && width > 0 && height > 0)
    {
        SDL_WarpMouseInWindow(pWindow, share[0] * static_cast<float>(width), share[1] * static_cast<float>(height));
    }
}
} // namespace OpenYAMM::Game
