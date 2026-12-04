#pragma once

#include "game/app/KeyboardBindings.h"

#include <SDL3/SDL.h>

#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// An Xbox-style gamepad (OY gamepad patch). Its controls press the PC controls: a keyboard action (the action's key
// from settings.ini, so the gamepad does what that key does, rebinding included), a raw key, a mouse button or the
// mouse wheel. Three tables, all in gamepad.ini next to settings.ini (written with the defaults on the first start):
//   [play]    walking about, the mouse in relative mode (the modern controls' mouse look): the right stick turns the
//             view as the mouse does;
//   [cursor]  anything with a free cursor (menus, the inventory, shops, dialogs, the classic controls, the free cursor):
//             the right stick moves the cursor; a control without a [cursor] entry keeps its [play] one;
//   [layer]   while the layer button (Back by default) is held; a tap of the layer button alone does its own entry.
class GamepadInput
{
public:
    enum class Control : uint8_t
    {
        A = 0,
        B,
        X,
        Y,
        LeftShoulder,
        RightShoulder,
        LeftTrigger,
        RightTrigger,
        Back,
        Start,
        LeftStickClick,
        RightStickClick,
        DpadUp,
        DpadDown,
        DpadLeft,
        DpadRight,
        LeftStickUp,
        LeftStickDown,
        LeftStickLeft,
        LeftStickRight,
        Count
    };

    static constexpr size_t ControlCount = static_cast<size_t>(Control::Count);

    // Called for every SDL event; reacts to gamepad events only.
    void handleSdlEvent(const SDL_Event &event);

    // Start of a frame, before the mouse is read: opens the gamepad subsystem on first use, takes the keyboard
    // bindings, reconciles the controls with the polled state, repeats held wheel controls, and turns the view or moves
    // the cursor with the right stick. Look motion is added to the pending relative mouse motion, so the mouse
    // sensitivity and the inverted mouse setting apply to it as to the mouse.
    void beginFrame(const std::array<InputBinding, KeyboardActionCount> &bindings,
        float &pendingRelativeMouseX,
        float &pendingRelativeMouseY);

    // After the frame took its input: a control pressed and released within one frame is released now, so the frame
    // saw it held.
    void endFrame();

    bool keyHeld(SDL_Scancode scancode) const;
    // The D-pad directions pressed since the last frame ended: bit 0 up, 1 down, 2 left, 3 right. Screens use them for
    // moving between buttons and tabs, whatever the controls are bound to.
    uint8_t dpadPressedMask() const;
    // 0 left, 1 middle, 2 right.
    bool mouseButtonHeld(size_t buttonIndex) const;

private:
    enum class TargetKind : uint8_t
    {
        None = 0,
        Action,
        Key,
        MouseLeft,
        MouseMiddle,
        MouseRight,
        WheelUp,
        WheelDown,
        // Held: the right stick moves the cursor (and the view) slowly, for small buttons and items.
        SlowCursor,
        // Explicitly nothing: in [cursor], a control that must not fall back to its [play] entry.
        Nothing
    };

    struct Target
    {
        TargetKind kind = TargetKind::None;
        KeyboardAction action = KeyboardAction::Forward;
        SDL_Scancode scancode = SDL_SCANCODE_UNKNOWN;
    };

    // What a press resolved to, kept until its release so a mode change in between releases the same thing.
    struct Resolved
    {
        TargetKind kind = TargetKind::None;
        SDL_Scancode scancode = SDL_SCANCODE_UNKNOWN;
    };

    struct ControlState
    {
        bool down = false;
        bool pressedThisFrame = false;
        bool releaseDeferred = false;
        // The layer button: held without another press yet, so its release is a tap.
        bool layerPending = false;
        uint64_t repeatAtNanoseconds = 0;
        Resolved resolved = {};
    };

    struct OpenGamepad
    {
        SDL_JoystickID id = 0;
        SDL_Gamepad *pGamepad = nullptr;
    };

    enum class Table : uint8_t
    {
        Play = 0,
        Cursor,
        Layer
    };

    void ensureInitialized();
    void setDefaults();
    void loadConfig();
    bool parseTarget(const std::string &value, Target &target) const;
    void openGamepad(SDL_JoystickID id);
    void closeGamepad(SDL_JoystickID id);
    void releaseAll();
    void setControl(Control control, bool down);
    void press(Control control, const Resolved &resolved);
    Resolved resolveTarget(const Target &target) const;
    Resolved resolve(Control control) const;
    void apply(const Resolved &resolved, bool down);
    void pushKeyEvent(SDL_Scancode scancode, bool down) const;
    void pushWheelEvent(float delta) const;
    bool polledControlDown(Control control) const;
    void updateAnalogControl(Control control, float value);
    bool slowCursorHeld() const;
    static bool cursorModeNow();
    static SDL_Window *focusWindow();

    std::array<Target, ControlCount> &table(Table which);

    bool m_initialized = false;
    bool m_enabled = true;
    std::array<Target, ControlCount> m_playTargets = {};
    std::array<Target, ControlCount> m_cursorTargets = {};
    std::array<Target, ControlCount> m_layerTargets = {};
    Control m_layerButton = Control::Back;
    bool m_layerEnabled = true;
    std::array<ControlState, ControlCount> m_controls = {};
    std::array<InputBinding, KeyboardActionCount> m_bindings = createDefaultKeyboardBindings();
    std::array<uint8_t, SDL_SCANCODE_COUNT> m_keyHeldCounts = {};
    // The key's pushed press event has come back through the event queue (see keyHeld).
    std::array<bool, SDL_SCANCODE_COUNT> m_keyEventDown = {};
    // A press and its release came back in the same frame (a tap of the layer button): held for that frame still.
    std::array<bool, SDL_SCANCODE_COUNT> m_keyEventDownThisFrame = {};
    std::array<bool, SDL_SCANCODE_COUNT> m_keyEventClearAtEnd = {};
    std::array<uint8_t, 3> m_mouseHeldCounts = {};
    std::vector<OpenGamepad> m_gamepads;
    float m_stickDeadzone = 0.20f;
    float m_moveThreshold = 0.45f;
    float m_triggerThreshold = 0.40f;
    // Mouse-look pixels per second at full deflection (the mouse sensitivity setting scales it further).
    float m_lookSpeed = 900.0f;
    // Cursor speed at full deflection, in window heights per second.
    float m_cursorSpeed = 1.1f;
    float m_slowFactor = 0.3f;
    float m_cursorRemainderX = 0.0f;
    float m_cursorRemainderY = 0.0f;
    uint64_t m_lastFrameNanoseconds = 0;
};
} // namespace OpenYAMM::Game
