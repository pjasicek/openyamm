#pragma once

#include "game/app/GamepadMapper.h"

#include <SDL3/SDL.h>

#include <optional>
#include <vector>

namespace OpenYAMM::Game
{
// The pad button an SDL gamepad button is, if it is one the game uses.
std::optional<GamepadButton> gamepadButtonFromSdl(uint8_t sdlButton);

// The connected gamepads through SDL. SDL's gamepad subsystem runs only while the gamepad setting is on; with several
// pads, their buttons add up and the most deflected stick counts.
class GamepadDevices
{
public:
    GamepadDevices() = default;
    GamepadDevices(const GamepadDevices &) = delete;
    GamepadDevices &operator=(const GamepadDevices &) = delete;
    ~GamepadDevices();

    // Starts or stops SDL's gamepad subsystem.
    void setEnabled(bool enabled);
    void handleSdlEvent(const SDL_Event &event);

    bool connected() const
    {
        return !m_pads.empty();
    }

    GamepadState poll() const;
    // Shakes every pad that can: both motors 0..1, for this many milliseconds. A pad without rumble does nothing.
    void rumble(float lowFrequency, float highFrequency, uint32_t milliseconds) const;
    // The family of the pad connected last, for button names.
    GamepadStyle style() const;

private:
    struct OpenPad
    {
        SDL_JoystickID id = 0;
        SDL_Gamepad *pGamepad = nullptr;
    };

    void open(SDL_JoystickID id);
    void close(SDL_JoystickID id);

    bool m_enabled = false;
    // SDL could not start its gamepad support: not tried again until the setting is switched off and on.
    bool m_startFailed = false;
    std::vector<OpenPad> m_pads;
};
} // namespace OpenYAMM::Game
