#include "game/app/GamepadDevices.h"

#include <algorithm>
#include <cmath>
#include <iostream>

namespace OpenYAMM::Game
{
namespace
{
constexpr float AxisScale = 1.0f / 32767.0f;

struct ButtonMapping
{
    SDL_GamepadButton sdlButton;
    GamepadButton button;
};

constexpr std::array<ButtonMapping, 14> ButtonMappings = {{
    {SDL_GAMEPAD_BUTTON_SOUTH, GamepadButton::A},
    {SDL_GAMEPAD_BUTTON_EAST, GamepadButton::B},
    {SDL_GAMEPAD_BUTTON_WEST, GamepadButton::X},
    {SDL_GAMEPAD_BUTTON_NORTH, GamepadButton::Y},
    {SDL_GAMEPAD_BUTTON_LEFT_SHOULDER, GamepadButton::LeftShoulder},
    {SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER, GamepadButton::RightShoulder},
    {SDL_GAMEPAD_BUTTON_BACK, GamepadButton::Back},
    {SDL_GAMEPAD_BUTTON_START, GamepadButton::Start},
    {SDL_GAMEPAD_BUTTON_LEFT_STICK, GamepadButton::LeftStick},
    {SDL_GAMEPAD_BUTTON_RIGHT_STICK, GamepadButton::RightStick},
    {SDL_GAMEPAD_BUTTON_DPAD_UP, GamepadButton::DpadUp},
    {SDL_GAMEPAD_BUTTON_DPAD_DOWN, GamepadButton::DpadDown},
    {SDL_GAMEPAD_BUTTON_DPAD_LEFT, GamepadButton::DpadLeft},
    {SDL_GAMEPAD_BUTTON_DPAD_RIGHT, GamepadButton::DpadRight},
}};

float axis(SDL_Gamepad *pGamepad, SDL_GamepadAxis which)
{
    return std::clamp(static_cast<float>(SDL_GetGamepadAxis(pGamepad, which)) * AxisScale, -1.0f, 1.0f);
}
} // namespace

std::optional<GamepadButton> gamepadButtonFromSdl(uint8_t sdlButton)
{
    for (const ButtonMapping &mapping : ButtonMappings)
    {
        if (mapping.sdlButton == static_cast<SDL_GamepadButton>(sdlButton))
        {
            return mapping.button;
        }
    }

    return std::nullopt;
}

GamepadDevices::~GamepadDevices()
{
    setEnabled(false);
}

void GamepadDevices::setEnabled(bool enabled)
{
    if (enabled == m_enabled || (enabled && m_startFailed))
    {
        return;
    }

    m_startFailed = false;

    if (!enabled)
    {
        for (const OpenPad &pad : m_pads)
        {
            SDL_CloseGamepad(pad.pGamepad);
        }

        m_pads.clear();
        SDL_QuitSubSystem(SDL_INIT_GAMEPAD);
        m_enabled = false;
        return;
    }

    if (!SDL_InitSubSystem(SDL_INIT_GAMEPAD))
    {
        std::cerr << "Gamepad support is unavailable: " << SDL_GetError() << '\n';
        m_startFailed = true;
        return;
    }

    m_enabled = true;
    int count = 0;
    SDL_JoystickID *pIds = SDL_GetGamepads(&count);

    if (pIds != nullptr)
    {
        for (int index = 0; index < count; ++index)
        {
            open(pIds[index]);
        }

        SDL_free(pIds);
    }
}

void GamepadDevices::handleSdlEvent(const SDL_Event &event)
{
    if (!m_enabled)
    {
        return;
    }

    if (event.type == SDL_EVENT_GAMEPAD_ADDED)
    {
        open(event.gdevice.which);
    }
    else if (event.type == SDL_EVENT_GAMEPAD_REMOVED)
    {
        close(event.gdevice.which);
    }
}

void GamepadDevices::open(SDL_JoystickID id)
{
    if (std::any_of(m_pads.begin(), m_pads.end(), [id](const OpenPad &pad) { return pad.id == id; }))
    {
        return;
    }

    SDL_Gamepad *pGamepad = SDL_OpenGamepad(id);

    if (pGamepad == nullptr)
    {
        std::cerr << "Gamepad could not be opened: " << SDL_GetError() << '\n';
        return;
    }

    const char *pName = SDL_GetGamepadName(pGamepad);
    std::cout << "Gamepad connected: " << (pName != nullptr ? pName : "unnamed") << '\n';
    m_pads.push_back({id, pGamepad});
}

void GamepadDevices::close(SDL_JoystickID id)
{
    const auto pad = std::find_if(m_pads.begin(), m_pads.end(), [id](const OpenPad &open) { return open.id == id; });

    if (pad != m_pads.end())
    {
        SDL_CloseGamepad(pad->pGamepad);
        m_pads.erase(pad);
    }
}

GamepadState GamepadDevices::poll() const
{
    GamepadState state;
    float leftMagnitude = 0.0f;
    float rightMagnitude = 0.0f;

    for (const OpenPad &pad : m_pads)
    {
        for (const ButtonMapping &mapping : ButtonMappings)
        {
            if (SDL_GetGamepadButton(pad.pGamepad, mapping.sdlButton))
            {
                state.buttons[gamepadButtonIndex(mapping.button)] = true;
            }
        }

        const float leftX = axis(pad.pGamepad, SDL_GAMEPAD_AXIS_LEFTX);
        const float leftY = axis(pad.pGamepad, SDL_GAMEPAD_AXIS_LEFTY);
        const float rightX = axis(pad.pGamepad, SDL_GAMEPAD_AXIS_RIGHTX);
        const float rightY = axis(pad.pGamepad, SDL_GAMEPAD_AXIS_RIGHTY);

        if (leftX * leftX + leftY * leftY > leftMagnitude)
        {
            leftMagnitude = leftX * leftX + leftY * leftY;
            state.leftX = leftX;
            state.leftY = leftY;
        }

        if (rightX * rightX + rightY * rightY > rightMagnitude)
        {
            rightMagnitude = rightX * rightX + rightY * rightY;
            state.rightX = rightX;
            state.rightY = rightY;
        }

        state.leftTrigger = std::max(state.leftTrigger, axis(pad.pGamepad, SDL_GAMEPAD_AXIS_LEFT_TRIGGER));
        state.rightTrigger = std::max(state.rightTrigger, axis(pad.pGamepad, SDL_GAMEPAD_AXIS_RIGHT_TRIGGER));
    }

    return state;
}

void GamepadDevices::rumble(float lowFrequency, float highFrequency, uint32_t milliseconds) const
{
    const auto motor = [](float strength)
    { return static_cast<uint16_t>(std::clamp(strength, 0.0f, 1.0f) * 65535.0f); };

    for (const OpenPad &pad : m_pads)
    {
        SDL_RumbleGamepad(pad.pGamepad, motor(lowFrequency), motor(highFrequency), milliseconds);
    }
}

GamepadStyle GamepadDevices::style() const
{
    if (m_pads.empty())
    {
        return GamepadStyle::Xbox;
    }

    switch (SDL_GetGamepadType(m_pads.back().pGamepad))
    {
    case SDL_GAMEPAD_TYPE_PS3:
    case SDL_GAMEPAD_TYPE_PS4:
    case SDL_GAMEPAD_TYPE_PS5:
        return GamepadStyle::PlayStation;
    case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_PRO:
    case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_LEFT:
    case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_RIGHT:
    case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_PAIR:
        return GamepadStyle::Nintendo;
    default:
        return GamepadStyle::Xbox;
    }
}
} // namespace OpenYAMM::Game
