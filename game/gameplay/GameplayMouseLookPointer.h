#pragma once

#include <array>
#include <cstdint>
#include <optional>

struct SDL_Window;

namespace OpenYAMM::Game
{
// Where the pointer goes when a screen ends mouse look (OY-677): a screen opened again within ten seconds of the last
// one finds the pointer where the player left it, as with GrayFace's mouse look; else it starts in the middle.
// Everything over play itself (holding the right button, a spell's target, the potion ring) starts at the crosshair.
struct GameplayMouseLookPointer
{
    static constexpr uint64_t RememberMilliseconds = 10'000;
    // Shares of the window, so that a resized window keeps the place.
    using Share = std::array<float, 2>;
    static constexpr Share Middle = {0.5f, 0.5f};

    // A frame in which a screen (not play itself) has the pointer. Told every such frame: on the frame a screen
    // closes play is back while mouse look is still off, so its start could not tell whose pointer it takes away.
    void overScreen(Share share, uint64_t tickMilliseconds)
    {
        m_share = share;
        m_lastOverScreenMilliseconds = tickMilliseconds;
    }

    // Mouse look ends: where the pointer appears.
    Share mouseLookEnded(bool screenOpen, uint64_t tickMilliseconds) const
    {
        return screenOpen && m_share && tickMilliseconds - m_lastOverScreenMilliseconds <= RememberMilliseconds
            ? *m_share
            : Middle;
    }

private:
    std::optional<Share> m_share;
    uint64_t m_lastOverScreenMilliseconds = 0;
};

// Both views tell the pointer's place through these: the first on every frame a screen has it, the second when mouse
// look ends, before the window's relative mode changes.
void rememberPointerOverScreen(GameplayMouseLookPointer &pointer, SDL_Window *pWindow);
void placePointerAfterMouseLook(GameplayMouseLookPointer &pointer, SDL_Window *pWindow, bool screenOpen);
} // namespace OpenYAMM::Game
