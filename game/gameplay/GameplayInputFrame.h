#pragma once

#include "game/app/GamepadBindings.h"
#include "game/app/GamepadNavigation.h"
#include "game/app/KeyboardBindings.h"

#include <SDL3/SDL.h>

#include <array>
#include <cstdint>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
struct GameplayButtonInputState
{
    bool held = false;
    bool pressed = false;
    bool released = false;
};

struct GameplayInputFrame
{
    int screenWidth = 0;
    int screenHeight = 0;
    float mouseWheelDelta = 0.0f;
    float pointerX = 0.0f;
    float pointerY = 0.0f;
    float relativeMouseX = 0.0f;
    float relativeMouseY = 0.0f;
    std::string textInput;
    bool mobileJoystickActive = false;
    // Simulation-only steps have no pointer to inspect the world or display a context action for.
    bool refreshWorldHover = true;
    // A frame of a co-op session's world while this game shows a full screen over it or is not drawn at all
    // (GameApplication::advanceWorldBehindScreens): nothing is held, the world takes no input from it and the mouse
    // stays a cursor.
    bool localInputHeld = false;
    bool turnBasedMovementStep = false;
    bool turnBasedPhysicsStep = false;
    // Real frame time for keyboard turning and looking, which the original allows even while turn-based movement
    // time is frozen. Unset means the world movement delta.
    std::optional<float> cameraDeltaSeconds;
    float movementSpeedScale = 1.0f;
    bool turboMovementEnabled = true;
    float mobileJoystickBaseX = 0.0f;
    float mobileJoystickBaseY = 0.0f;
    float mobileJoystickKnobX = 0.0f;
    float mobileJoystickKnobY = 0.0f;
    bool mobileTouchDragStarted = false;
    bool mobileTouchDragActive = false;
    bool mobileTouchDragReleased = false;
    float mobileTouchDragStartX = 0.0f;
    float mobileTouchDragStartY = 0.0f;
    // The left button is a finger on the HUD (held there, or a tap let go): the pointer is that finger even while play
    // looks with the camera (Modern controls), where a mouse's clicks over the HUD need the free cursor.
    bool mobileHudTouch = false;
    // The right button is a finger held still (a long press on the solo bar's keys or on a screen), not the Inspect
    // button and a tap.
    bool mobileLongPress = false;
    // Right-stick look from a gamepad in play, in mouse pixels: the camera turns by it under either control preset.
    float gamepadLookX = 0.0f;
    float gamepadLookY = 0.0f;
    // Set while a gamepad is connected: a screen adds what can be clicked, for the D-pad.
    GamepadNavigationTargets *pGamepadTargets = nullptr;
    bool gamepadConnected = false;
    // A gamepad drives the pointer (pointerX, pointerY): the game draws it and hides the system's cursor.
    bool gamepadPointerActive = false;
    GamepadStyle gamepadStyle = GamepadStyle::Xbox;
    GameplayButtonInputState leftMouseButton = {};
    GameplayButtonInputState rightMouseButton = {};
    GameplayButtonInputState middleMouseButton = {};
    std::array<bool, SDL_SCANCODE_COUNT> keyboardHeld = {};
    std::array<uint16_t, SDL_SCANCODE_COUNT> keyboardPressCounts = {};
    std::array<GameplayButtonInputState, KeyboardActionCount> actions = {};
    // The pad's own actions (GamepadMapper), apart from the keyboard's and the mouse's: where a screen reads a key by
    // its scancode (the Use key over a pack item), the pad's button for that action counts as well.
    std::array<GameplayButtonInputState, KeyboardActionCount> gamepadActions = {};

    const bool *keyboardState() const
    {
        return keyboardHeld.data();
    }

    bool isScancodeHeld(SDL_Scancode scancode) const
    {
        return scancode > SDL_SCANCODE_UNKNOWN
            && scancode < SDL_SCANCODE_COUNT
            && keyboardHeld[scancode];
    }

    bool altHeld() const
    {
        return isScancodeHeld(SDL_SCANCODE_LALT) || isScancodeHeld(SDL_SCANCODE_RALT);
    }

    bool turboMovementHeld() const
    {
        return turboMovementEnabled
            && (isScancodeHeld(SDL_SCANCODE_LCTRL) || isScancodeHeld(SDL_SCANCODE_RCTRL));
    }

    uint16_t scancodePressCount(SDL_Scancode scancode) const
    {
        return scancode > SDL_SCANCODE_UNKNOWN && scancode < SDL_SCANCODE_COUNT
            ? keyboardPressCounts[scancode]
            : 0;
    }

    void addGamepadTarget(float x, float y, float width, float height, bool adjustable = false) const
    {
        if (pGamepadTargets != nullptr)
        {
            pGamepadTargets->add(x, y, width, height, adjustable);
        }
    }

    const GameplayButtonInputState &action(KeyboardAction keyboardAction) const
    {
        return actions[keyboardActionIndex(keyboardAction)];
    }
};
} // namespace OpenYAMM::Game
