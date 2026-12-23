#pragma once

#include "game/app/GamepadBindings.h"

#include <array>
#include <cstdint>
#include <optional>

namespace OpenYAMM::Game
{
// One frame of the pads, read from SDL (GamepadDevices) or made up by a scenario. Sticks run -1..1 with y down
// positive, triggers 0..1. The trigger buttons are left to GamepadMapper, which presses them past a threshold.
struct GamepadState
{
    std::array<bool, GamepadButtonCount> buttons = {};
    float leftX = 0.0f;
    float leftY = 0.0f;
    float rightX = 0.0f;
    float rightY = 0.0f;
    float leftTrigger = 0.0f;
    float rightTrigger = 0.0f;

    bool held(GamepadButton button) const
    {
        return buttons[gamepadButtonIndex(button)];
    }
};

struct GamepadMapperSettings
{
    // Of the stick's travel, 0..1.
    float deadZone = 0.2f;
    // View turning at full deflection, in mouse pixels per second (the camera turns 0.0045 radians per pixel).
    float lookPixelsPerSecond = 900.0f;
    // Pointer speed at full deflection, in screen heights per second.
    float pointerHeightsPerSecond = 1.1f;
    bool invertLook = false;
};

struct GamepadMapperInput
{
    const GamepadState *pState = nullptr;
    const GamepadBindings *pBindings = nullptr;
    // Play itself with no screen over it: the sticks walk and look, and every button does its binding. Elsewhere the
    // right stick moves a pointer, A clicks, X right-clicks, B closes and the D-pad moves between buttons.
    bool inPlay = false;
    // Play with a spell waiting for its target: the buttons, the D-pad and the right stick are a screen's, to choose
    // it (A casts, B cancels). The party stands still meanwhile, as with the movement keys (OY-1150).
    bool targeting = false;
    // A screen takes the pad's buttons itself (the settings page assigning one): nothing is pressed.
    bool buttonsCaptured = false;
    int screenWidth = 0;
    int screenHeight = 0;
    // Where the mouse's pointer is: the pad's pointer starts there.
    float mousePointerX = 0.0f;
    float mousePointerY = 0.0f;
    float deltaSeconds = 0.0f;

    bool pointerDriven() const
    {
        return !inPlay || targeting;
    }
};

// What the pads did this frame, in the terms of the keyboard and mouse.
struct GamepadFrameOutput
{
    std::array<bool, KeyboardActionCount> actionHeld = {};
    // The left stick walking: the share of full speed, 0..1, while it is out of its dead zone.
    std::optional<float> movementSpeedScale;
    // Right-stick look in play, in mouse pixels this frame (the camera applies it under any control preset).
    float lookX = 0.0f;
    float lookY = 0.0f;
    bool escapeHeld = false;
    bool escapePressed = false;
    bool leftClickHeld = false;
    bool rightClickHeld = false;
    float wheelDelta = 0.0f;
    // The pad's pointer, while it drives one (screens only).
    std::optional<std::array<float, 2>> pointer;
    // D-pad presses on screens: bit 0 up, 1 down, 2 left, 3 right.
    uint8_t navigation = 0;
};

constexpr uint8_t GamepadNavigateUp = 1;
constexpr uint8_t GamepadNavigateDown = 2;
constexpr uint8_t GamepadNavigateLeft = 4;
constexpr uint8_t GamepadNavigateRight = 8;

// Turns the pads' buttons and sticks into actions, keys and a pointer. Pure: no SDL, no files.
class GamepadMapper
{
public:
    GamepadFrameOutput update(const GamepadMapperInput &input, const GamepadMapperSettings &settings);

    // The mouse moved or clicked: the pointer is the mouse's again until the pad is used.
    void mouseUsed();
    // D-pad navigation put the pointer on a button.
    void setPointer(float x, float y);
    // The pads went away: everything they held lets go.
    void reset();
    // One of the pads went away: what was held lets go without acting (no Back tap, no click on release), and the
    // remaining pads' held buttons count only after they are released.
    void padRemoved();

    static constexpr float TriggerPressThreshold = 0.5f;
    static constexpr float TriggerReleaseThreshold = 0.35f;
    // The left stick on screens scrolls like a wheel, repeating while held.
    static constexpr float WheelStickThreshold = 0.5f;
    static constexpr float WheelRepeatDelaySeconds = 0.35f;
    static constexpr float WheelRepeatSeconds = 0.11f;
    // The D-pad held on a screen repeats its step: after the delay, at the first interval, and at the faster one once
    // it has been held for a while.
    static constexpr float NavigationRepeatDelaySeconds = 0.4f;
    static constexpr float NavigationRepeatSeconds = 0.14f;
    static constexpr float NavigationFastAfterSeconds = 1.2f;
    static constexpr float NavigationFastRepeatSeconds = 0.06f;

private:
    enum class TargetKind : uint8_t
    {
        None = 0,
        Action,
        Escape,
        LeftClick,
        RightClick,
        Navigate
    };

    // What a press resolved to, kept until its release so that a screen opening in between releases the same thing.
    struct Target
    {
        TargetKind kind = TargetKind::None;
        // An action press holds every action bound to this, as a key holds every action bound to it.
        GamepadBinding binding;
        uint8_t navigation = 0;
    };

    Target resolvePress(GamepadButton button, bool layerHeld, const GamepadMapperInput &input) const;
    static bool anyActionBound(const GamepadBindings &bindings, GamepadBinding binding);

    std::array<bool, GamepadButtonCount> m_down = {};
    std::array<Target, GamepadButtonCount> m_targets = {};
    // Back is down and nothing was pressed with it yet: its release is a tap.
    bool m_layerTapPending = false;
    // The buttons were captured last frame: a press first seen as the capture ends (the press that ended it) stays
    // nothing until released.
    bool m_wasCaptured = false;
    bool m_wasInPlay = false;
    // A stick counts once it has rested inside its dead zone (a stick resting off centre when the pad connects does
    // nothing), and it marks the pad as used only as it leaves the dead zone, so a drifting stick does not take the
    // pointer back from the mouse.
    bool m_leftStickArmed = false;
    bool m_rightStickArmed = false;
    bool m_leftStickActive = false;
    bool m_rightStickActive = false;
    bool m_leftTriggerDown = false;
    bool m_rightTriggerDown = false;
    int m_wheelDirection = 0;
    uint8_t m_navigationHeld = 0;
    float m_navigationHeldSeconds = 0.0f;
    float m_navigationRepeatSeconds = 0.0f;
    float m_wheelRepeatSeconds = 0.0f;
    // The pad was the last thing used (not the mouse): on a screen, its pointer shows.
    bool m_padUsed = false;
    bool m_pointerActive = false;
    float m_pointerX = 0.0f;
    float m_pointerY = 0.0f;
};
} // namespace OpenYAMM::Game
