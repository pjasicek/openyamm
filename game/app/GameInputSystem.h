#pragma once

#include "game/app/GameSettings.h"
#include "game/app/GamepadDevices.h"
#include "game/app/GamepadMapper.h"
#include "game/app/GamepadNavigation.h"
#include "game/app/MobileJumpDoubleTapGesture.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayTouchControl.h"

#include <array>
#include <cstdint>
#include <deque>
#include <optional>
#include <span>
#include <string>

namespace OpenYAMM::Game
{
class GameInputSystem
{
public:
    void handleSdlEvent(const SDL_Event &event);

    void updateFromEngineInput(
        int screenWidth,
        int screenHeight,
        float mouseWheelDelta,
        const GameSettings &settings,
        bool blockGameplayInput = false,
        bool mobileGameplayTouchControlsEnabled = true,
        bool mobileJumpGestureEnabled = true,
        bool mobileFlightControlsEnabled = false,
        bool mobileInspectControlEnabled = true,
        bool mobileLongPressInspectEnabled = false,
        std::span<const GameplayTouchControl> touchControls = {});

    // Whether the next frames are of play itself (no screen over it): there a right button bound to an action is that
    // action's and the Inspect key inspects (issue #85). Screens keep the right button's right clicks.
    void setRightButtonInPlay(bool inPlay);
    // Whether a spell waits for its target in play. Of the gamepad only: it chooses the target as on a screen
    // (GamepadMapperInput::targeting); the mouse has its own way.
    void setGamepadTargeting(bool targeting);
    void applyPetMoveShortcut(bool available);
    // Holds an action for the next frame only, so it reads as pressed there: an on-screen command for a key (the
    // touch menu ring's Quick Save, Game Speed, Unstuck).
    void pulseAction(KeyboardAction action);
    // Starts or stops gamepad support (desktop builds; the gamepad setting). Off, no gamepad subsystem runs.
    void setGamepadEnabled(bool enabled);
    // A screen reads the pad's buttons itself (the settings page assigning one): they press nothing meanwhile.
    void setGamepadButtonsCaptured(bool captured);
    // Where the pad's pointer is while it drives one on a screen, for drawing it.
    std::optional<std::array<float, 2>> gamepadPointer() const;
    // Whether a gamepad is connected (desktop builds), and shaking it (both motors 0..1).
    bool gamepadConnected() const;
    void rumbleGamepad(float lowFrequency, float highFrequency, uint32_t milliseconds) const;
    const GameplayInputFrame &frame() const;
    GameplayInputFrame &frame();
    bool consumeMobileDebugConsoleToggleRequested();
    void resetRelativeMouseMotion();
    void suppressMouseButtonsUntilReleased();
    // A window opened from play under a mouse click (a pedestal, an NPC, a house, a chest): the button that opened it
    // counts only once released, and a press in the next WindowClickGuardNanoseconds is dropped with its release, so
    // the second click of a quick double click does not land in the new window. Keys are never held back, and a
    // window opened with no click in the last ClickOpenedWindowNanoseconds is not guarded.
    void guardClicksAfterWindowOpened();

    static constexpr uint64_t WindowClickGuardNanoseconds = 250'000'000ULL;
    static constexpr uint64_t ClickOpenedWindowNanoseconds = 500'000'000ULL;

private:
    GamepadFrameOutput updateGamepad(
        int screenWidth,
        int screenHeight,
        float mouseX,
        float mouseY,
        const GameSettings &settings,
        bool blockGameplayInput);

    enum class MobileTouchRole
    {
        None,
        Movement,
        Camera,
        FlyUp,
        FlyDown,
        InspectModifier,
        InspectTarget,
        LongPressInspect,
        Hud,
        DebugConsoleGesture
    };

    struct MobileTouchPoint
    {
        bool active = false;
        SDL_FingerID fingerId = 0;
        MobileTouchRole role = MobileTouchRole::None;
        float startX = 0.0f;
        float startY = 0.0f;
        uint64_t startTimestampNanoseconds = 0;
        float x = 0.0f;
        float y = 0.0f;
        float deltaX = 0.0f;
        float deltaY = 0.0f;
        bool dragThresholdExceeded = false;
        bool dragStartDelivered = false;
        bool longPressCandidate = false;
        bool debugConsoleGestureCandidate = false;
        bool debugConsoleGestureTriggered = false;
    };

    GameplayInputFrame m_frame = {};
    GamepadDevices m_gamepadDevices;
    GamepadMapper m_gamepadMapper;
    // What the open screen can click, collected during the last frame for this frame's D-pad.
    GamepadNavigationTargets m_gamepadTargets;
    bool m_gamepadButtonsCaptured = false;
    bool m_gamepadTargeting = false;
    std::optional<std::array<float, 2>> m_gamepadPointer;
    std::array<bool, KeyboardActionCount> m_previousGamepadActionHeld = {};
    uint64_t m_lastGamepadFrameNanoseconds = 0;
    std::optional<std::array<float, 2>> m_mobilePointerPosition;
    std::string m_pendingTextInput;
    std::array<uint16_t, SDL_SCANCODE_COUNT> m_pendingKeyboardPressCounts = {};
    std::array<bool, SDL_SCANCODE_COUNT> m_previousKeyboardHeld = {};
    // Keys held while gameplay input was blocked, ignored until released.
    std::array<bool, SDL_SCANCODE_COUNT> m_suppressKeyUntilReleased = {};
    // Left, middle and right button events not yet applied to a frame.
    std::array<std::deque<SDL_MouseButtonEvent>, 3> m_pendingMouseButtonEvents = {};
    // Mouse motion not yet applied to a frame, summed from motion events. SDL's own relative state also counts the
    // pointer position a compositor reports after a warp it did not make (Wayland), which turned the camera.
    float m_pendingRelativeMouseX = 0.0f;
    float m_pendingRelativeMouseY = 0.0f;
    std::array<bool, KeyboardActionCount> m_previousActionHeld = {};
    std::array<bool, KeyboardActionCount> m_pulsedActions = {};
    std::array<MobileTouchPoint, 8> m_mobileTouches = {};
    bool m_mobilePendingHudTap = false;
    float m_mobilePendingHudTapStartX = 0.0f;
    float m_mobilePendingHudTapStartY = 0.0f;
    float m_mobilePendingHudTapX = 0.0f;
    float m_mobilePendingHudTapY = 0.0f;
    bool m_mobilePendingHudRelease = false;
    float m_mobilePendingHudReleaseX = 0.0f;
    float m_mobilePendingHudReleaseY = 0.0f;
    bool m_mobilePendingHudDragRelease = false;
    bool m_mobilePendingHudDragStartDelivered = false;
    float m_mobilePendingHudDragStartX = 0.0f;
    float m_mobilePendingHudDragStartY = 0.0f;
    float m_mobilePendingHudDragReleaseX = 0.0f;
    float m_mobilePendingHudDragReleaseY = 0.0f;
    bool m_mobilePendingCameraTap = false;
    uint64_t m_mobilePendingCameraTapTimestampNanoseconds = 0;
    float m_mobilePendingCameraTapX = 0.0f;
    float m_mobilePendingCameraTapY = 0.0f;
    MobileJumpDoubleTapGesture m_mobileJumpDoubleTapGesture;
    bool m_mobileDebugConsoleToggleRequested = false;
    bool m_previousLeftMouseButtonHeld = false;
    bool m_previousRightMouseButtonHeld = false;
    bool m_rightButtonInPlay = false;
    // The right button went down in play while an action has it: it stays that action's until let go.
    bool m_rightButtonHeldAsAction = false;
    bool m_petMoveHeld = false;
    bool m_previousMiddleMouseButtonHeld = false;
    bool m_suppressLeftMouseButtonUntilReleased = false;
    bool m_suppressRightMouseButtonUntilReleased = false;
    bool m_suppressMiddleMouseButtonUntilReleased = false;
    // The last mouse button press (SDL ticks), and the end of the click guard (0 when none).
    uint64_t m_lastMouseButtonDownNanoseconds = 0;
    uint64_t m_clickGuardUntilNanoseconds = 0;
};
} // namespace OpenYAMM::Game
