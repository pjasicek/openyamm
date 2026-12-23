#include "game/app/GameInputSystem.h"

#include "game/app/MobileJoystickDirection.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <cmath>
#include <cstring>
#include <limits>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr float MobileLogicalHeight = 480.0f;
constexpr float MobileMovementZoneX = 0.0f;
constexpr float MobileMovementZoneY = 160.0f;
constexpr float MobileMovementZoneWidth = 300.0f;
constexpr float MobileMovementZoneHeight = 320.0f;
constexpr float MobileCameraZoneX = 300.0f;
constexpr float MobileJoystickRadius = 64.0f;
constexpr float MobileJoystickDeadZone = 10.0f;
constexpr float MobileJoystickFullSpeedRadius = MobileJoystickRadius * 0.7f;
constexpr float MobileGameplayTapMaxNormalizedDistanceSquared = 0.000225f;
constexpr float MobileDebugConsoleGestureTopEdgeNormalized = 0.055f;
constexpr float MobileDebugConsoleGestureMinDragNormalized = 0.14f;
constexpr float MobileDebugConsoleGestureMaxHorizontalNormalized = 0.09f;
constexpr uint64_t MobileLongPressInspectNanoseconds = 400'000'000ULL;

GameplayButtonInputState buildButtonState(bool held, bool previousHeld)
{
    GameplayButtonInputState state = {};
    state.held = held;
    state.pressed = held && !previousHeld;
    state.released = !held && previousHeld;
    return state;
}

float mobileLogicalScale(int screenHeight)
{
    return screenHeight > 0 ? static_cast<float>(screenHeight) / MobileLogicalHeight : 1.0f;
}

bool pointInsideRect(float x, float y, float rectX, float rectY, float rectWidth, float rectHeight)
{
    return x >= rectX && y >= rectY && x <= rectX + rectWidth && y <= rectY + rectHeight;
}

void suppressButtonWhileHeld(bool physicalHeld, bool &logicalHeld, bool &suppressUntilReleased)
{
    if (!suppressUntilReleased)
    {
        return;
    }

    if (physicalHeld)
    {
        logicalHeld = false;
        return;
    }

    suppressUntilReleased = false;
}

// The gamepad settings as the mapper takes them: 50 % turns the view about 230 degrees a second and moves the pointer
// 1.1 screen heights a second at full deflection.
GamepadMapperSettings gamepadMapperSettings(const GameSettings::GamepadSettings &gamepad)
{
    GamepadMapperSettings result;
    result.deadZone = static_cast<float>(std::clamp(gamepad.deadZone, 5, 50)) / 100.0f;
    result.lookPixelsPerSecond = 1800.0f * static_cast<float>(std::clamp(gamepad.lookSpeed, 0, 100)) / 100.0f;
    result.pointerHeightsPerSecond = 2.2f * static_cast<float>(std::clamp(gamepad.pointerSpeed, 5, 100)) / 100.0f;
    result.invertLook = gamepad.invertLookY;
    return result;
}
} // namespace

void GameInputSystem::handleSdlEvent(const SDL_Event &event)
{
    // Pads work on every platform: Android handhelds (Odin, Retroid, AYN) have one built in (issue #192).
    m_gamepadDevices.handleSdlEvent(event);

    if (event.type == SDL_EVENT_KEYMAP_CHANGED)
    {
        refreshKeyboardDisplayNames();
    }

    if (event.type == SDL_EVENT_GAMEPAD_REMOVED)
    {
        m_gamepadMapper.padRemoved();
    }

#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    if ((event.type == SDL_EVENT_MOUSE_BUTTON_DOWN || event.type == SDL_EVENT_MOUSE_BUTTON_UP)
        && event.button.button >= SDL_BUTTON_LEFT && event.button.button <= SDL_BUTTON_RIGHT)
    {
        if (event.type == SDL_EVENT_MOUSE_BUTTON_DOWN)
        {
            m_lastMouseButtonDownNanoseconds = event.button.timestamp;
            m_gamepadMapper.mouseUsed();
        }

        m_pendingMouseButtonEvents[event.button.button - SDL_BUTTON_LEFT].push_back(event.button);
        return;
    }

    if (event.type == SDL_EVENT_MOUSE_MOTION)
    {
        m_pendingRelativeMouseX += event.motion.xrel;
        m_pendingRelativeMouseY += event.motion.yrel;

        // The mouse moved: the pointer is the mouse's again (the pad's pointer is the game's own, never warped, so
        // every motion event is the mouse's).
        if (event.motion.xrel != 0.0f || event.motion.yrel != 0.0f)
        {
            m_gamepadMapper.mouseUsed();
        }
    }
#endif

    if (event.type == SDL_EVENT_TEXT_INPUT)
    {
        if (event.text.text != nullptr)
        {
            m_pendingTextInput.append(event.text.text, std::strlen(event.text.text));
        }

        return;
    }

    if (event.type == SDL_EVENT_KEY_DOWN
        && !event.key.repeat
        && event.key.scancode > SDL_SCANCODE_UNKNOWN
        && event.key.scancode < SDL_SCANCODE_COUNT)
    {
        uint16_t &pressCount = m_pendingKeyboardPressCounts[event.key.scancode];

        if (pressCount < std::numeric_limits<uint16_t>::max())
        {
            ++pressCount;
        }
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    if (event.type == SDL_EVENT_MOUSE_MOTION && event.motion.which != SDL_TOUCH_MOUSEID)
    {
        m_mobilePointerPosition.reset();
    }

    const auto findTouch =
        [this](SDL_FingerID fingerId) -> MobileTouchPoint *
        {
            for (MobileTouchPoint &touch : m_mobileTouches)
            {
                if (touch.active && touch.fingerId == fingerId)
                {
                    return &touch;
                }
            }

            return nullptr;
        };

    if (event.type == SDL_EVENT_FINGER_DOWN)
    {
        // A finger takes the pointer back from the pad, as the mouse does on the desktop.
        m_gamepadMapper.mouseUsed();
        MobileTouchPoint *pTouch = findTouch(event.tfinger.fingerID);

        if (pTouch == nullptr)
        {
            for (MobileTouchPoint &candidate : m_mobileTouches)
            {
                if (!candidate.active)
                {
                    pTouch = &candidate;
                    break;
                }
            }
        }

        if (pTouch == nullptr)
        {
            return;
        }

        *pTouch = {};
        pTouch->active = true;
        pTouch->fingerId = event.tfinger.fingerID;
        pTouch->startX = event.tfinger.x;
        pTouch->startY = event.tfinger.y;
        pTouch->startTimestampNanoseconds = event.tfinger.timestamp;
        pTouch->x = event.tfinger.x;
        pTouch->y = event.tfinger.y;
        pTouch->debugConsoleGestureCandidate =
            event.tfinger.y >= 0.0f && event.tfinger.y <= MobileDebugConsoleGestureTopEdgeNormalized;
        return;
    }

    if (event.type == SDL_EVENT_FINGER_MOTION)
    {
        MobileTouchPoint *pTouch = findTouch(event.tfinger.fingerID);

        if (pTouch == nullptr)
        {
            return;
        }

        pTouch->deltaX += event.tfinger.x - pTouch->x;
        pTouch->deltaY += event.tfinger.y - pTouch->y;
        pTouch->x = event.tfinger.x;
        pTouch->y = event.tfinger.y;

        const float touchDragX = pTouch->x - pTouch->startX;
        const float touchDragY = pTouch->y - pTouch->startY;
        pTouch->dragThresholdExceeded =
            pTouch->dragThresholdExceeded
            || touchDragX * touchDragX + touchDragY * touchDragY
                > MobileGameplayTapMaxNormalizedDistanceSquared;

        if (pTouch->debugConsoleGestureCandidate && !pTouch->debugConsoleGestureTriggered)
        {
            const float dragX = event.tfinger.x - pTouch->startX;
            const float dragY = event.tfinger.y - pTouch->startY;

            if (dragY >= MobileDebugConsoleGestureMinDragNormalized
                && std::abs(dragX) <= MobileDebugConsoleGestureMaxHorizontalNormalized)
            {
                pTouch->role = MobileTouchRole::DebugConsoleGesture;
                pTouch->debugConsoleGestureTriggered = true;
                pTouch->dragThresholdExceeded = false;
                m_mobilePendingHudTap = false;
                m_mobilePendingHudRelease = false;
                m_mobilePendingCameraTap = false;
                m_mobileJumpDoubleTapGesture.cancel();
                m_mobileDebugConsoleToggleRequested = true;
            }
        }

        return;
    }

    if (event.type == SDL_EVENT_FINGER_UP || event.type == SDL_EVENT_FINGER_CANCELED)
    {
        MobileTouchPoint *pTouch = findTouch(event.tfinger.fingerID);

        if (pTouch != nullptr)
        {
            const bool completedHudDrag =
                event.type == SDL_EVENT_FINGER_UP
                && pTouch->dragThresholdExceeded
                && (pTouch->role == MobileTouchRole::Hud || pTouch->role == MobileTouchRole::None);

            if (completedHudDrag)
            {
                m_mobilePendingHudDragRelease = true;
                m_mobilePendingHudDragStartDelivered = pTouch->dragStartDelivered;
                m_mobilePendingHudDragStartX = pTouch->startX;
                m_mobilePendingHudDragStartY = pTouch->startY;
                m_mobilePendingHudDragReleaseX = event.tfinger.x;
                m_mobilePendingHudDragReleaseY = event.tfinger.y;
                m_mobilePendingHudRelease = false;
                m_mobilePendingHudTap = false;
            }
            else if (pTouch->role == MobileTouchRole::Hud
                && pTouch->longPressCandidate
                && event.type == SDL_EVENT_FINGER_UP)
            {
                // A short tap on a long-press screen clicks only now that it has been released.
                m_mobilePendingHudTap = true;
                m_mobilePendingHudTapStartX = pTouch->startX;
                m_mobilePendingHudTapStartY = pTouch->startY;
                m_mobilePendingHudTapX = event.tfinger.x;
                m_mobilePendingHudTapY = event.tfinger.y;
            }
            else if (pTouch->role == MobileTouchRole::Hud)
            {
                m_mobilePendingHudRelease = true;
                m_mobilePendingHudReleaseX = event.tfinger.x;
                m_mobilePendingHudReleaseY = event.tfinger.y;
            }
            else if (pTouch->role == MobileTouchRole::Camera)
            {
                const float deltaX = event.tfinger.x - pTouch->startX;
                const float deltaY = event.tfinger.y - pTouch->startY;
                const float distanceSquared = deltaX * deltaX + deltaY * deltaY;

                if (event.type == SDL_EVENT_FINGER_UP
                    && !pTouch->dragThresholdExceeded
                    && distanceSquared <= MobileGameplayTapMaxNormalizedDistanceSquared)
                {
                    m_mobilePendingCameraTap = true;
                    m_mobilePendingCameraTapTimestampNanoseconds = event.tfinger.timestamp;
                    m_mobilePendingCameraTapX = event.tfinger.x;
                    m_mobilePendingCameraTapY = event.tfinger.y;
                }
            }
            else if (pTouch->role == MobileTouchRole::None)
            {
                m_mobilePendingHudTap = true;
                m_mobilePendingHudTapStartX = pTouch->startX;
                m_mobilePendingHudTapStartY = pTouch->startY;
                m_mobilePendingHudTapX = event.tfinger.x;
                m_mobilePendingHudTapY = event.tfinger.y;
            }

            *pTouch = {};
        }
    }
#else
    (void)event;
#endif
}

bool GameInputSystem::consumeMobileDebugConsoleToggleRequested()
{
    const bool requested = m_mobileDebugConsoleToggleRequested;
    m_mobileDebugConsoleToggleRequested = false;
    return requested;
}

void GameInputSystem::updateFromEngineInput(
    int screenWidth,
    int screenHeight,
    float mouseWheelDelta,
    const GameSettings &settings,
    bool blockGameplayInput,
    bool mobileGameplayTouchControlsEnabled,
    bool mobileJumpGestureEnabled,
    bool mobileFlightControlsEnabled,
    bool mobileInspectControlEnabled,
    bool mobileLongPressInspectEnabled,
    std::span<const GameplayTouchControl> touchControls)
{
    m_frame = {};
    m_frame.turboMovementEnabled = settings.turboMovementEnabled;
    m_frame.screenWidth = screenWidth;
    m_frame.screenHeight = screenHeight;
    m_frame.mouseWheelDelta = blockGameplayInput ? 0.0f : mouseWheelDelta;
    m_frame.textInput = blockGameplayInput ? std::string() : std::move(m_pendingTextInput);
    m_pendingTextInput.clear();

    if (!blockGameplayInput)
    {
        m_frame.keyboardPressCounts = m_pendingKeyboardPressCounts;
    }

    m_pendingKeyboardPressCounts.fill(0);

    int keyboardStateCount = 0;
    const bool *pKeyboardState = SDL_GetKeyboardState(&keyboardStateCount);

    if (pKeyboardState != nullptr)
    {
        // A key held while gameplay input was blocked (the debug console, the chat line) stays ignored until it is
        // released: the Enter that ran a console command which closed the console must not toggle turn-based combat.
        for (int scancode = 0; scancode < keyboardStateCount && scancode < SDL_SCANCODE_COUNT; ++scancode)
        {
            const bool physicallyHeld = pKeyboardState[scancode];

            if (blockGameplayInput)
            {
                m_suppressKeyUntilReleased[scancode] = physicallyHeld;
            }
            else if (!physicallyHeld)
            {
                m_suppressKeyUntilReleased[scancode] = false;
            }

            m_frame.keyboardHeld[scancode] = physicallyHeld && !m_suppressKeyUntilReleased[scancode];
        }
    }

    float pointerX = 0.0f;
    float pointerY = 0.0f;
    const SDL_MouseButtonFlags mouseButtons = SDL_GetMouseState(&pointerX, &pointerY);
    m_frame.pointerX = pointerX;
    m_frame.pointerY = pointerY;

    const GamepadFrameOutput gamepad =
        updateGamepad(screenWidth, screenHeight, pointerX, pointerY, settings, blockGameplayInput);

    if (!blockGameplayInput)
    {
        // Start, and B on a screen, are Escape.
        if (gamepad.escapeHeld)
        {
            m_frame.keyboardHeld[SDL_SCANCODE_ESCAPE] = true;
        }

        if (gamepad.escapePressed)
        {
            ++m_frame.keyboardPressCounts[SDL_SCANCODE_ESCAPE];
        }

        m_frame.mouseWheelDelta += gamepad.wheelDelta;
    }

    // The pad's A and X on a screen are the left and right buttons.
    const bool physicalLeftMouseButtonHeld = (mouseButtons & SDL_BUTTON_LMASK) != 0 || gamepad.leftClickHeld;
    const bool physicalRightMouseButtonHeld = (mouseButtons & SDL_BUTTON_RMASK) != 0 || gamepad.rightClickHeld;
    const bool physicalMiddleMouseButtonHeld = (mouseButtons & SDL_BUTTON_MMASK) != 0;
    bool leftMouseButtonHeld = !blockGameplayInput && physicalLeftMouseButtonHeld;
    bool rightMouseButtonHeld = !blockGameplayInput && physicalRightMouseButtonHeld;
    bool middleMouseButtonHeld = !blockGameplayInput && physicalMiddleMouseButtonHeld;

    // The click guard after a window opened (guardClicksAfterWindowOpened): a press while it lasts, held or queued,
    // is dropped with its release.
    if (m_clickGuardUntilNanoseconds != 0)
    {
        const uint64_t now = SDL_GetTicksNS();
        const std::array<bool, 3> physicalHeld = {
            physicalLeftMouseButtonHeld, physicalMiddleMouseButtonHeld, physicalRightMouseButtonHeld};
        const std::array<bool *, 3> suppress = {&m_suppressLeftMouseButtonUntilReleased,
            &m_suppressMiddleMouseButtonUntilReleased, &m_suppressRightMouseButtonUntilReleased};

        for (size_t button = 0; button < suppress.size(); ++button)
        {
            const std::deque<SDL_MouseButtonEvent> &events = m_pendingMouseButtonEvents[button];
            const bool pressedInGuard = (physicalHeld[button] && now < m_clickGuardUntilNanoseconds)
                || std::any_of(events.begin(), events.end(),
                    [this](const SDL_MouseButtonEvent &event)
                    {
                        return event.type == SDL_EVENT_MOUSE_BUTTON_DOWN
                            && event.timestamp < m_clickGuardUntilNanoseconds;
                    });

            if (pressedInGuard)
            {
                *suppress[button] = true;
            }
        }

        if (now >= m_clickGuardUntilNanoseconds)
        {
            m_clickGuardUntilNanoseconds = 0;
        }
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    if (m_mobilePointerPosition)
    {
        m_frame.pointerX = (*m_mobilePointerPosition)[0] * static_cast<float>(screenWidth);
        m_frame.pointerY = (*m_mobilePointerPosition)[1] * static_cast<float>(screenHeight);
    }
#endif

#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    // A quick click, such as a trackpad tap, can press and release between two frames, and the polled state then
    // misses it. Apply queued button events one per frame at their own positions: the UI derives clicks and drags
    // from the held state of consecutive frames.
    const auto applyPendingMouseButton =
        [this, blockGameplayInput](size_t buttonIndex, bool suppressed, bool &held)
        {
            std::deque<SDL_MouseButtonEvent> &events = m_pendingMouseButtonEvents[buttonIndex];

            if (blockGameplayInput || suppressed)
            {
                events.clear();
                return;
            }

            if (!events.empty())
            {
                const SDL_MouseButtonEvent event = events.front();
                events.pop_front();
                held = event.type == SDL_EVENT_MOUSE_BUTTON_DOWN;
                m_frame.pointerX = event.x;
                m_frame.pointerY = event.y;
            }
        };

    applyPendingMouseButton(0, m_suppressLeftMouseButtonUntilReleased, leftMouseButtonHeld);
    applyPendingMouseButton(1, m_suppressMiddleMouseButtonUntilReleased, middleMouseButtonHeld);
    applyPendingMouseButton(2, m_suppressRightMouseButtonUntilReleased, rightMouseButtonHeld);

    SDL_Window *pMouseLookWindow = SDL_GetMouseFocus();

    if (pMouseLookWindow == nullptr)
    {
        pMouseLookWindow = SDL_GetKeyboardFocus();
    }

    if (settings.controlScheme == ControlScheme::Modern
        && pMouseLookWindow != nullptr
        && SDL_GetWindowRelativeMouseMode(pMouseLookWindow)
        && screenWidth > 0
        && screenHeight > 0)
    {
        m_frame.pointerX = static_cast<float>(screenWidth) * 0.5f;
        m_frame.pointerY = static_cast<float>(screenHeight) * 0.5f;
    }
#endif

    if (gamepad.pointer)
    {
        m_frame.pointerX = (*gamepad.pointer)[0];
        m_frame.pointerY = (*gamepad.pointer)[1];
    }

    // The pad's Inspect in play has no pointer to aim with: it looks at the middle of the view, under either control
    // preset (in Classic the mouse pointer may rest anywhere).
    if (m_rightButtonInPlay
        && gamepad.actionHeld[keyboardActionIndex(KeyboardAction::Inspect)]
        && screenWidth > 0
        && screenHeight > 0)
    {
        m_frame.pointerX = static_cast<float>(screenWidth) * 0.5f;
        m_frame.pointerY = static_cast<float>(screenHeight) * 0.5f;
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    m_frame.relativeMouseX = 0.0f;
    m_frame.relativeMouseY = 0.0f;
#else
    const float relativeMouseX = m_pendingRelativeMouseX;
    const float relativeMouseY = m_pendingRelativeMouseY;
    m_pendingRelativeMouseX = 0.0f;
    m_pendingRelativeMouseY = 0.0f;
    const float mouseSensitivityScale = static_cast<float>(std::clamp(settings.mouseSensitivity, 0, 100)) / 100.0f;
    m_frame.relativeMouseX = blockGameplayInput ? 0.0f : relativeMouseX * mouseSensitivityScale;
    m_frame.relativeMouseY = blockGameplayInput ? 0.0f
        : (settings.invertMouseY ? -relativeMouseY : relativeMouseY) * mouseSensitivityScale;
#endif

    suppressButtonWhileHeld(
        physicalLeftMouseButtonHeld,
        leftMouseButtonHeld,
        m_suppressLeftMouseButtonUntilReleased);
    suppressButtonWhileHeld(
        physicalRightMouseButtonHeld,
        rightMouseButtonHeld,
        m_suppressRightMouseButtonUntilReleased);
    suppressButtonWhileHeld(
        physicalMiddleMouseButtonHeld,
        middleMouseButtonHeld,
        m_suppressMiddleMouseButtonUntilReleased);

    std::array<bool, KeyboardActionCount> actionHeld = {};

    for (const KeyboardBindingDefinition &definition : keyboardBindingDefinitions())
    {
        const InputBinding binding = settings.keyboard.binding(definition.action);
        bool held = false;

        if (binding.kind == InputBindingKind::Keyboard)
        {
            held =
                binding.scancode > SDL_SCANCODE_UNKNOWN
                && binding.scancode < SDL_SCANCODE_COUNT
                && m_frame.keyboardHeld[binding.scancode];
        }
        else if (binding.kind == InputBindingKind::MouseButton)
        {
            if (binding.mouseButton == SDL_BUTTON_LEFT)
            {
                held = leftMouseButtonHeld;
            }
            else if (binding.mouseButton == SDL_BUTTON_RIGHT)
            {
                held = rightMouseButtonHeld;
            }
            else if (binding.mouseButton == SDL_BUTTON_MIDDLE)
            {
                held = middleMouseButtonHeld;
            }
            else
            {
                held = !blockGameplayInput && mouseButtonHeldInFlags(mouseButtons, binding.mouseButton);
            }
        }
        else if (binding.kind == InputBindingKind::MouseWheelUp)
        {
            held = m_frame.mouseWheelDelta > 0.0f;
        }
        else if (binding.kind == InputBindingKind::MouseWheelDown)
        {
            held = m_frame.mouseWheelDelta < 0.0f;
        }

        actionHeld[keyboardActionIndex(definition.action)] = held;
    }

    // The pad's actions add to the keyboard's. Its stick walks at its own speed unless a movement key also walks.
    const bool keyboardWalks = actionHeld[keyboardActionIndex(KeyboardAction::Forward)]
        || actionHeld[keyboardActionIndex(KeyboardAction::Backward)]
        || actionHeld[keyboardActionIndex(KeyboardAction::Left)]
        || actionHeld[keyboardActionIndex(KeyboardAction::Right)];

    for (size_t actionIndex = 0; actionIndex < actionHeld.size(); ++actionIndex)
    {
        actionHeld[actionIndex] = actionHeld[actionIndex] || gamepad.actionHeld[actionIndex];
    }

    if (gamepad.movementSpeedScale && !keyboardWalks)
    {
        m_frame.movementSpeedScale = *gamepad.movementSpeedScale;
    }

    m_frame.gamepadLookX = gamepad.lookX;
    m_frame.gamepadLookY = gamepad.lookY;

    // A right button bound to an action (a player who walks with the mouse, issue #85) is that action's in play: it
    // neither inspects, frees the cursor nor pauses the world there, and the Inspect key inspects instead. Screens keep
    // its right clicks, but a press begun in play stays the action's until let go.
    const bool rightButtonBound = std::any_of(keyboardBindingDefinitions().begin(),
        keyboardBindingDefinitions().end(), [&settings](const KeyboardBindingDefinition &definition)
        {
            const InputBinding binding = settings.keyboard.binding(definition.action);
            return definition.action != KeyboardAction::Inspect && binding.kind == InputBindingKind::MouseButton
                && binding.mouseButton == SDL_BUTTON_RIGHT;
        });

    if (!physicalRightMouseButtonHeld && !rightMouseButtonHeld)
    {
        m_rightButtonHeldAsAction = false;
    }

    if (rightButtonBound && m_rightButtonInPlay && rightMouseButtonHeld)
    {
        m_rightButtonHeldAsAction = true;
    }

    if (m_rightButtonHeldAsAction)
    {
        rightMouseButtonHeld = false;
    }

    if (m_rightButtonInPlay && actionHeld[keyboardActionIndex(KeyboardAction::Inspect)])
    {
        rightMouseButtonHeld = true;
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    const bool useMobileGameplayTouchControls = mobileGameplayTouchControlsEnabled && !blockGameplayInput;
    const bool useMobileJumpGesture = useMobileGameplayTouchControls && mobileJumpGestureEnabled;
    const auto setMobileActionHeld =
        [&settings, &actionHeld, this](KeyboardAction action)
        {
            actionHeld[keyboardActionIndex(action)] = true;

            const SDL_Scancode scancode = settings.keyboard.keyboardBinding(action);
            if (scancode > SDL_SCANCODE_UNKNOWN && scancode < SDL_SCANCODE_COUNT)
            {
                m_frame.keyboardHeld[scancode] = true;
            }
        };
    for (MobileTouchPoint &touch : m_mobileTouches)
    {
        if (!mobileFlightControlsEnabled
            && (touch.role == MobileTouchRole::FlyUp || touch.role == MobileTouchRole::FlyDown))
        {
            touch.role = MobileTouchRole::None;
            touch.startX = touch.x;
            touch.startY = touch.y;
            touch.deltaX = 0.0f;
            touch.deltaY = 0.0f;
        }

    }

    const float touchScale = mobileLogicalScale(screenHeight);
    const auto touchLogicalX =
        [screenWidth, touchScale](float normalizedX) -> float
        {
            return touchScale > 0.0f ? normalizedX * static_cast<float>(screenWidth) / touchScale : 0.0f;
        };
    const auto touchLogicalY =
        [screenHeight, touchScale](float normalizedY) -> float
        {
            return touchScale > 0.0f ? normalizedY * static_cast<float>(screenHeight) / touchScale : 0.0f;
        };
    // Drawing and touch capture use the same resolved YAML rectangles, including runtime party width.
    const auto controlAt = [touchControls, touchScale](float logicalX, float logicalY, GameplayTouchRole role)
    {
        return std::any_of(touchControls.begin(), touchControls.end(), [&](const GameplayTouchControl &control)
        {
            return control.role == role && control.contains(logicalX * touchScale, logicalY * touchScale);
        });
    };
    const auto touchStartsInLongPressZone =
        [&controlAt, &touchLogicalX, &touchLogicalY](float normalizedX, float normalizedY)
        {
            return controlAt(touchLogicalX(normalizedX), touchLogicalY(normalizedY), GameplayTouchRole::HudLongPress);
        };
    const auto touchStartsInHudZone =
        [&controlAt, &touchLogicalX, &touchLogicalY, &touchStartsInLongPressZone](float normalizedX, float normalizedY)
        {
            return controlAt(touchLogicalX(normalizedX), touchLogicalY(normalizedY), GameplayTouchRole::Hud)
                || touchStartsInLongPressZone(normalizedX, normalizedY);
        };
    const auto mobileInspectButtonAt = [&controlAt](float logicalX, float logicalY)
    {
        return controlAt(logicalX, logicalY, GameplayTouchRole::Inspect);
    };
    const auto mobileFlightControlAt =
        [&controlAt, mobileFlightControlsEnabled](float logicalX, float logicalY) -> MobileTouchRole
        {
            if (mobileFlightControlsEnabled)
            {
                if (controlAt(logicalX, logicalY, GameplayTouchRole::FlyUp))
                {
                    return MobileTouchRole::FlyUp;
                }
                if (controlAt(logicalX, logicalY, GameplayTouchRole::FlyDown))
                {
                    return MobileTouchRole::FlyDown;
                }
            }
            return MobileTouchRole::None;
        };

    bool inspectModifierHeld = false;
    bool longPressInspectHeld = false;
    bool inspectTargetPressed = false;
    float inspectTargetPressX = 0.0f;
    float inspectTargetPressY = 0.0f;
    const uint64_t nowNanoseconds = SDL_GetTicksNS();

    for (MobileTouchPoint &touch : m_mobileTouches)
    {
        if (!touch.active)
        {
            continue;
        }

        // A still finger held on an inspectable overlay, or on a long-press control in play, becomes the right button
        // at that finger.
        if (!blockGameplayInput
            && (mobileLongPressInspectEnabled || useMobileGameplayTouchControls)
            && touch.role == MobileTouchRole::Hud
            && touch.longPressCandidate
            && !touch.dragThresholdExceeded
            && nowNanoseconds >= touch.startTimestampNanoseconds
            && nowNanoseconds - touch.startTimestampNanoseconds >= MobileLongPressInspectNanoseconds)
        {
            touch.role = MobileTouchRole::LongPressInspect;
        }

        if (touch.role == MobileTouchRole::LongPressInspect)
        {
            longPressInspectHeld = true;
        }

        if (!blockGameplayInput
            && mobileInspectControlEnabled
            && touch.role == MobileTouchRole::None
            && mobileInspectButtonAt(touchLogicalX(touch.startX), touchLogicalY(touch.startY)))
        {
            touch.role = MobileTouchRole::InspectModifier;
        }

        if (!blockGameplayInput
            && mobileInspectControlEnabled
            && touch.role == MobileTouchRole::InspectModifier)
        {
            inspectModifierHeld = true;
        }
    }

    if (inspectModifierHeld && m_mobilePendingHudTap)
    {
        inspectTargetPressed = true;
        inspectTargetPressX = m_mobilePendingHudTapX * static_cast<float>(screenWidth);
        inspectTargetPressY = m_mobilePendingHudTapY * static_cast<float>(screenHeight);
        m_mobilePendingHudTap = false;
        m_mobilePendingHudRelease = false;
    }

    if (inspectModifierHeld)
    {
        for (MobileTouchPoint &touch : m_mobileTouches)
        {
            if (touch.active
                && touch.role != MobileTouchRole::InspectModifier
                && touch.role != MobileTouchRole::DebugConsoleGesture)
            {
                if (!inspectTargetPressed && touch.role != MobileTouchRole::InspectTarget)
                {
                    inspectTargetPressed = true;
                    inspectTargetPressX = touch.x * static_cast<float>(screenWidth);
                    inspectTargetPressY = touch.y * static_cast<float>(screenHeight);
                }

                touch.role = MobileTouchRole::InspectTarget;
            }
        }

        m_mobilePendingHudTap = false;
        m_mobilePendingHudRelease = false;
        m_mobilePendingHudDragRelease = false;
        m_mobilePendingCameraTap = false;
        m_mobileJumpDoubleTapGesture.cancel();
    }

    bool hasMovementTouch = false;
    bool hasCameraTouch = false;

    for (const MobileTouchPoint &touch : m_mobileTouches)
    {
        if (touch.active && touch.role == MobileTouchRole::Movement)
        {
            hasMovementTouch = true;
        }
        else if (touch.active && touch.role == MobileTouchRole::Camera)
        {
            hasCameraTouch = true;
        }
    }

    for (MobileTouchPoint &touch : m_mobileTouches)
    {
        if (!touch.active || touch.role != MobileTouchRole::None)
        {
            continue;
        }

        const float startLogicalX = touchLogicalX(touch.startX);
        const float startLogicalY = touchLogicalY(touch.startY);
        const bool startsInMovementZone = pointInsideRect(
            startLogicalX,
            startLogicalY,
            MobileMovementZoneX,
            MobileMovementZoneY,
            MobileMovementZoneWidth,
            MobileMovementZoneHeight);
        const bool startsInHudZone = touchStartsInHudZone(touch.startX, touch.startY);
        const bool startsInCameraZone = startLogicalX >= MobileCameraZoneX;
        const MobileTouchRole flightControl = mobileFlightControlAt(startLogicalX, startLogicalY);

        if (!useMobileGameplayTouchControls)
        {
            touch.role = MobileTouchRole::Hud;
            touch.longPressCandidate = mobileLongPressInspectEnabled && !blockGameplayInput;
        }
        else if (flightControl != MobileTouchRole::None)
        {
            touch.role = flightControl;
        }
        else if (startsInHudZone)
        {
            touch.role = MobileTouchRole::Hud;
            // A solo bar key waits for the finger: let go soon it clicks, held still it is a long press.
            touch.longPressCandidate = touchStartsInLongPressZone(touch.startX, touch.startY);
        }
        else if (startsInMovementZone && !hasMovementTouch)
        {
            touch.role = MobileTouchRole::Movement;
            hasMovementTouch = true;
        }
        else if (startsInCameraZone && !hasCameraTouch)
        {
            touch.role = MobileTouchRole::Camera;
            hasCameraTouch = true;
        }
        else
        {
            touch.role = MobileTouchRole::Hud;
        }

    }

    bool hasNonHudMobileTouch = false;
    bool hasHudTouch = false;
    bool hasDeferredHudTouch = false;
    bool hasInspectTargetTouch = false;
    float hudTouchX = 0.0f;
    float hudTouchY = 0.0f;
    float deferredHudTouchX = 0.0f;
    float deferredHudTouchY = 0.0f;
    float inspectTargetX = 0.0f;
    float inspectTargetY = 0.0f;

    for (MobileTouchPoint &touch : m_mobileTouches)
    {
        if (!touch.active)
        {
            continue;
        }

        if (touch.role == MobileTouchRole::FlyUp || touch.role == MobileTouchRole::FlyDown)
        {
            hasNonHudMobileTouch = true;

            if (useMobileGameplayTouchControls && mobileFlightControlsEnabled)
            {
                setMobileActionHeld(
                    touch.role == MobileTouchRole::FlyUp ? KeyboardAction::FlyUp : KeyboardAction::FlyDown);
            }
        }
        else if (touch.role == MobileTouchRole::Movement)
        {
            hasNonHudMobileTouch = true;
            const float startX = touch.startX * static_cast<float>(screenWidth);
            const float startY = touch.startY * static_cast<float>(screenHeight);
            const float deltaLogicalX = touchLogicalX(touch.x) - touchLogicalX(touch.startX);
            const float deltaLogicalY = touchLogicalY(touch.y) - touchLogicalY(touch.startY);
            const float distance = std::sqrt(deltaLogicalX * deltaLogicalX + deltaLogicalY * deltaLogicalY);
            const float clampedDistance = std::min(distance, MobileJoystickRadius);
            float clampedLogicalX = 0.0f;
            float clampedLogicalY = 0.0f;

            if (distance > 0.001f)
            {
                clampedLogicalX = deltaLogicalX * clampedDistance / distance;
                clampedLogicalY = deltaLogicalY * clampedDistance / distance;
            }

            m_frame.mobileJoystickActive = true;
            m_frame.mobileJoystickBaseX = startX;
            m_frame.mobileJoystickBaseY = startY;
            m_frame.mobileJoystickKnobX = startX + clampedLogicalX * touchScale;
            m_frame.mobileJoystickKnobY = startY + clampedLogicalY * touchScale;
            m_frame.movementSpeedScale = mobileJoystickMovementSpeedScale(
                deltaLogicalX,
                deltaLogicalY,
                MobileJoystickDeadZone,
                MobileJoystickFullSpeedRadius);

            const MobileJoystickDirection joystickDirection = quantizeMobileJoystickDirection(
                deltaLogicalX,
                deltaLogicalY,
                MobileJoystickDeadZone);

            switch (joystickDirection)
            {
                case MobileJoystickDirection::North:
                    setMobileActionHeld(KeyboardAction::Forward);
                    break;
                case MobileJoystickDirection::NorthEast:
                    setMobileActionHeld(KeyboardAction::Forward);
                    setMobileActionHeld(KeyboardAction::Right);
                    break;
                case MobileJoystickDirection::East:
                    setMobileActionHeld(KeyboardAction::Right);
                    break;
                case MobileJoystickDirection::SouthEast:
                    setMobileActionHeld(KeyboardAction::Backward);
                    setMobileActionHeld(KeyboardAction::Right);
                    break;
                case MobileJoystickDirection::South:
                    setMobileActionHeld(KeyboardAction::Backward);
                    break;
                case MobileJoystickDirection::SouthWest:
                    setMobileActionHeld(KeyboardAction::Backward);
                    setMobileActionHeld(KeyboardAction::Left);
                    break;
                case MobileJoystickDirection::West:
                    setMobileActionHeld(KeyboardAction::Left);
                    break;
                case MobileJoystickDirection::NorthWest:
                    setMobileActionHeld(KeyboardAction::Forward);
                    setMobileActionHeld(KeyboardAction::Left);
                    break;
                case MobileJoystickDirection::Neutral:
                    break;
            }
        }
        else if (touch.role == MobileTouchRole::Camera)
        {
            hasNonHudMobileTouch = true;
            m_frame.relativeMouseX += touch.deltaX * static_cast<float>(screenWidth);
            m_frame.relativeMouseY += touch.deltaY * static_cast<float>(screenHeight);

            if (touch.dragThresholdExceeded)
            {
                m_mobileJumpDoubleTapGesture.cancel();
            }
        }
        else if (touch.role == MobileTouchRole::InspectModifier)
        {
            hasNonHudMobileTouch = true;
        }
        else if ((touch.role == MobileTouchRole::InspectTarget || touch.role == MobileTouchRole::LongPressInspect)
            && !hasInspectTargetTouch)
        {
            hasNonHudMobileTouch = true;
            hasInspectTargetTouch = true;
            inspectTargetX = touch.x * static_cast<float>(screenWidth);
            inspectTargetY = touch.y * static_cast<float>(screenHeight);
        }
        else if (touch.role == MobileTouchRole::Hud
            && touch.longPressCandidate
            && !touch.dragThresholdExceeded
            && !hasHudTouch
            && !hasDeferredHudTouch)
        {
            // Undecided between a tap (clicks on release) and a long press (inspects); only the pointer follows.
            hasDeferredHudTouch = true;
            deferredHudTouchX = touch.x * static_cast<float>(screenWidth);
            deferredHudTouchY = touch.y * static_cast<float>(screenHeight);
        }
        else if (touch.role == MobileTouchRole::Hud && !hasHudTouch)
        {
            hasHudTouch = true;
            // A deferred press reaches the item under the finger's start when its drag begins.
            const bool pressAtStart = touch.longPressCandidate && !touch.dragStartDelivered;
            hudTouchX = (pressAtStart ? touch.startX : touch.x) * static_cast<float>(screenWidth);
            hudTouchY = (pressAtStart ? touch.startY : touch.y) * static_cast<float>(screenHeight);

            if (touch.dragThresholdExceeded)
            {
                m_frame.mobileTouchDragActive = true;
                m_frame.mobileTouchDragStartX = touch.startX * static_cast<float>(screenWidth);
                m_frame.mobileTouchDragStartY = touch.startY * static_cast<float>(screenHeight);

                if (!touch.dragStartDelivered)
                {
                    m_frame.mobileTouchDragStarted = true;
                    touch.dragStartDelivered = true;
                }
            }
        }
        else if (touch.role == MobileTouchRole::DebugConsoleGesture)
        {
            hasNonHudMobileTouch = true;
        }

        touch.deltaX = 0.0f;
        touch.deltaY = 0.0f;
    }

    const bool pendingHudDragIsUiGesture =
        m_mobilePendingHudDragRelease
        && (!useMobileGameplayTouchControls
            || touchStartsInHudZone(m_mobilePendingHudDragStartX, m_mobilePendingHudDragStartY));
    bool hudTapDelivered = false;
    const bool hasMobilePointerInput = inspectModifierHeld || longPressInspectHeld || hasHudTouch
        || hasDeferredHudTouch || pendingHudDragIsUiGesture || m_mobilePendingHudTap || m_mobilePendingHudRelease;

    if (inspectModifierHeld || longPressInspectHeld)
    {
        if (inspectTargetPressed)
        {
            m_frame.pointerX = inspectTargetPressX;
            m_frame.pointerY = inspectTargetPressY;
        }
        else if (hasInspectTargetTouch)
        {
            m_frame.pointerX = inspectTargetX;
            m_frame.pointerY = inspectTargetY;
        }

        leftMouseButtonHeld = false;
        rightMouseButtonHeld = true;
        m_frame.mobileLongPress = longPressInspectHeld && !inspectModifierHeld;
    }
    else if (pendingHudDragIsUiGesture)
    {
        m_frame.mobileTouchDragStartX = m_mobilePendingHudDragStartX * static_cast<float>(screenWidth);
        m_frame.mobileTouchDragStartY = m_mobilePendingHudDragStartY * static_cast<float>(screenHeight);
        if (!m_mobilePendingHudDragStartDelivered)
        {
            // Deliver the pickup before the drop even when the whole gesture fits between frames.
            m_frame.pointerX = m_frame.mobileTouchDragStartX;
            m_frame.pointerY = m_frame.mobileTouchDragStartY;
            m_frame.mobileTouchDragStarted = true;
            m_frame.mobileTouchDragActive = true;
            leftMouseButtonHeld = true;
            m_frame.mobileHudTouch = true;
            m_mobilePendingHudDragStartDelivered = true;
        }
        else
        {
            m_frame.pointerX = m_mobilePendingHudDragReleaseX * static_cast<float>(screenWidth);
            m_frame.pointerY = m_mobilePendingHudDragReleaseY * static_cast<float>(screenHeight);
            m_frame.mobileTouchDragReleased = true;
            leftMouseButtonHeld = false;
            m_mobilePendingHudDragRelease = false;
        }
    }
    else if (m_mobilePendingHudDragRelease)
    {
        m_mobilePendingHudDragRelease = false;
    }
    else if (hasHudTouch)
    {
        m_frame.pointerX = hudTouchX;
        m_frame.pointerY = hudTouchY;
        leftMouseButtonHeld = true;
        m_frame.mobileHudTouch = true;
        m_mobilePendingHudRelease = false;
    }
    else if (m_mobilePendingHudTap)
    {
        if (!useMobileGameplayTouchControls
            || touchStartsInHudZone(m_mobilePendingHudTapStartX, m_mobilePendingHudTapStartY))
        {
            m_frame.pointerX = m_mobilePendingHudTapX * static_cast<float>(screenWidth);
            m_frame.pointerY = m_mobilePendingHudTapY * static_cast<float>(screenHeight);
            leftMouseButtonHeld = true;
            m_frame.mobileHudTouch = true;
            hudTapDelivered = true;
            m_mobilePendingHudRelease = true;
            m_mobilePendingHudReleaseX = m_mobilePendingHudTapX;
            m_mobilePendingHudReleaseY = m_mobilePendingHudTapY;
        }

        m_mobilePendingHudTap = false;
    }
    else if (m_mobilePendingHudRelease)
    {
        m_frame.pointerX = m_mobilePendingHudReleaseX * static_cast<float>(screenWidth);
        m_frame.pointerY = m_mobilePendingHudReleaseY * static_cast<float>(screenHeight);
        leftMouseButtonHeld = false;
        m_mobilePendingHudRelease = false;
    }
    else if (hasDeferredHudTouch)
    {
        m_frame.pointerX = deferredHudTouchX;
        m_frame.pointerY = deferredHudTouchY;
        leftMouseButtonHeld = false;
    }
    else if (m_mobilePendingCameraTap)
    {
        if (useMobileJumpGesture)
        {
            const float logicalX = touchLogicalX(m_mobilePendingCameraTapX);
            const float logicalY = touchLogicalY(m_mobilePendingCameraTapY);

            if (m_mobileJumpDoubleTapGesture.registerCameraTap(
                    m_mobilePendingCameraTapTimestampNanoseconds,
                    logicalX,
                    logicalY))
            {
                setMobileActionHeld(KeyboardAction::Jump);
            }
        }

        m_mobilePendingCameraTap = false;
    }

    if (!useMobileJumpGesture)
    {
        m_mobilePendingCameraTap = false;
        m_mobileJumpDoubleTapGesture.cancel();
    }

    // A tap let go on the HUD (a solo bar key) clicks even while another finger moves or turns the party.
    if (hasNonHudMobileTouch && !hasHudTouch && !hudTapDelivered)
    {
        leftMouseButtonHeld = false;
        m_frame.mobileHudTouch = false;
    }

    if (hasMobilePointerInput && screenWidth > 0 && screenHeight > 0)
    {
        m_mobilePointerPosition = std::array<float, 2>{
            m_frame.pointerX / static_cast<float>(screenWidth),
            m_frame.pointerY / static_cast<float>(screenHeight)};
    }
#else
    static_cast<void>(mobileGameplayTouchControlsEnabled);
    static_cast<void>(mobileJumpGestureEnabled);
    static_cast<void>(mobileFlightControlsEnabled);
    static_cast<void>(mobileInspectControlEnabled);
    static_cast<void>(mobileLongPressInspectEnabled);
    static_cast<void>(touchControls);
#endif

    m_frame.leftMouseButton = buildButtonState(leftMouseButtonHeld, m_previousLeftMouseButtonHeld);
    m_frame.rightMouseButton = buildButtonState(rightMouseButtonHeld, m_previousRightMouseButtonHeld);
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    if (inspectTargetPressed && rightMouseButtonHeld)
    {
        // A new target touch is a new right-click even while the magnifier keeps the button logically held.
        m_frame.rightMouseButton.pressed = true;
    }
#endif
    m_frame.middleMouseButton = buildButtonState(middleMouseButtonHeld, m_previousMiddleMouseButtonHeld);

    for (size_t actionIndex = 0; actionIndex < actionHeld.size(); ++actionIndex)
    {
        actionHeld[actionIndex] = actionHeld[actionIndex] || std::exchange(m_pulsedActions[actionIndex], false);
        m_frame.actions[actionIndex] = buildButtonState(actionHeld[actionIndex], m_previousActionHeld[actionIndex]);
        const InputBindingKind kind = settings.keyboard.bindings[actionIndex].kind;
        if (kind == InputBindingKind::MouseWheelUp || kind == InputBindingKind::MouseWheelDown)
        {
            m_frame.actions[actionIndex].pressed = actionHeld[actionIndex];
        }
    }

    for (size_t actionIndex = 0; actionIndex < gamepad.actionHeld.size(); ++actionIndex)
    {
        m_frame.gamepadActions[actionIndex] =
            buildButtonState(gamepad.actionHeld[actionIndex], m_previousGamepadActionHeld[actionIndex]);
    }

    m_previousGamepadActionHeld = gamepad.actionHeld;
    m_previousKeyboardHeld = m_frame.keyboardHeld;
    m_previousActionHeld = actionHeld;
    m_previousLeftMouseButtonHeld = leftMouseButtonHeld;
    m_previousRightMouseButtonHeld = rightMouseButtonHeld;
    m_previousMiddleMouseButtonHeld = middleMouseButtonHeld;
}

void GameInputSystem::pulseAction(KeyboardAction action)
{
    m_pulsedActions[keyboardActionIndex(action)] = true;
}

void GameInputSystem::setRightButtonInPlay(bool inPlay)
{
    m_rightButtonInPlay = inPlay;
}

void GameInputSystem::setGamepadTargeting(bool targeting)
{
    m_gamepadTargeting = targeting;
}

void GameInputSystem::applyPetMoveShortcut(bool available)
{
    if (m_frame.rightMouseButton.pressed && m_rightButtonInPlay && available
        && (m_frame.isScancodeHeld(SDL_SCANCODE_LSHIFT) || m_frame.isScancodeHeld(SDL_SCANCODE_RSHIFT)))
    {
        m_petMoveHeld = true;
        m_frame.actions[keyboardActionIndex(KeyboardAction::PetMove)] = {true, true, false};
    }

    // Releasing Shift first must not open Inspect or pause the world.
    if (m_petMoveHeld)
    {
        m_petMoveHeld = m_frame.rightMouseButton.held;
        m_frame.rightMouseButton = {};
        m_frame.actions[keyboardActionIndex(KeyboardAction::Inspect)] = {};
    }
}

void GameInputSystem::setGamepadEnabled(bool enabled)
{
    m_gamepadDevices.setEnabled(enabled);

    if (!m_gamepadDevices.connected())
    {
        m_gamepadMapper.reset();
    }
}

void GameInputSystem::setGamepadButtonsCaptured(bool captured)
{
    m_gamepadButtonsCaptured = captured;
}

std::optional<std::array<float, 2>> GameInputSystem::gamepadPointer() const
{
    return m_gamepadPointer;
}

bool GameInputSystem::gamepadConnected() const
{
    return m_gamepadDevices.connected();
}

void GameInputSystem::rumbleGamepad(float lowFrequency, float highFrequency, uint32_t milliseconds) const
{
    m_gamepadDevices.rumble(lowFrequency, highFrequency, milliseconds);
}

GamepadFrameOutput GameInputSystem::updateGamepad(
    int screenWidth,
    int screenHeight,
    float mouseX,
    float mouseY,
    const GameSettings &settings,
    bool blockGameplayInput)
{
    const uint64_t now = SDL_GetTicksNS();
    const float deltaSeconds = m_lastGamepadFrameNanoseconds == 0 || now < m_lastGamepadFrameNanoseconds
        ? 0.0f
        : std::min(0.1f, static_cast<float>(static_cast<double>(now - m_lastGamepadFrameNanoseconds) * 1.0e-9));
    m_lastGamepadFrameNanoseconds = now;
    m_gamepadPointer.reset();

    if (!m_gamepadDevices.connected())
    {
        m_gamepadTargets.clear();
        return {};
    }

    GamepadState state = m_gamepadDevices.poll();

    if (settings.gamepad.swapAb)
    {
        const bool south = state.buttons[gamepadButtonIndex(GamepadButton::A)];
        state.buttons[gamepadButtonIndex(GamepadButton::A)] = state.buttons[gamepadButtonIndex(GamepadButton::B)];
        state.buttons[gamepadButtonIndex(GamepadButton::B)] = south;
    }

    GamepadMapperInput input;
    input.pState = &state;
    input.pBindings = &settings.gamepad.bindings;
    input.inPlay = m_rightButtonInPlay;
    input.targeting = m_gamepadTargeting;
    input.buttonsCaptured = m_gamepadButtonsCaptured || blockGameplayInput;
    input.screenWidth = screenWidth;
    input.screenHeight = screenHeight;
    input.mousePointerX = mouseX;
    input.mousePointerY = mouseY;
    input.deltaSeconds = deltaSeconds;
    GamepadFrameOutput output = m_gamepadMapper.update(input, gamepadMapperSettings(settings.gamepad));

    // The D-pad moves the pointer to the nearest button that way, among what the screen showed last frame.
    if (output.pointer && output.navigation != 0)
    {
        for (const uint8_t direction :
            {GamepadNavigateUp, GamepadNavigateDown, GamepadNavigateLeft, GamepadNavigateRight})
        {
            if ((output.navigation & direction) == 0)
            {
                continue;
            }

            // On a slider, left and right change its value: they are the arrow keys there.
            if ((direction == GamepadNavigateLeft || direction == GamepadNavigateRight)
                && m_gamepadTargets.adjustableAt((*output.pointer)[0], (*output.pointer)[1]))
            {
                if (!blockGameplayInput)
                {
                    ++m_frame.keyboardPressCounts[direction == GamepadNavigateLeft ? SDL_SCANCODE_LEFT
                                                                                   : SDL_SCANCODE_RIGHT];
                }

                continue;
            }

            if (const std::optional<std::array<float, 2>> step = gamepadNavigationStep(
                    m_gamepadTargets.targets(), (*output.pointer)[0], (*output.pointer)[1], direction))
            {
                m_gamepadMapper.setPointer((*step)[0], (*step)[1]);
                output.pointer = step;
            }
        }
    }

    // Screens list their buttons whenever a pad is connected, so the first D-pad press already has somewhere to go.
    m_gamepadTargets.clear();
    m_frame.pGamepadTargets = &m_gamepadTargets;

    if (output.pointer)
    {
        m_gamepadPointer = output.pointer;
        m_frame.gamepadPointerActive = true;
    }

    m_frame.gamepadConnected = true;
    m_frame.gamepadStyle = m_gamepadDevices.style();
    return output;
}

const GameplayInputFrame &GameInputSystem::frame() const
{
    return m_frame;
}

GameplayInputFrame &GameInputSystem::frame()
{
    return m_frame;
}

void GameInputSystem::resetRelativeMouseMotion()
{
    m_pendingRelativeMouseX = 0.0f;
    m_pendingRelativeMouseY = 0.0f;
    m_frame.relativeMouseX = 0.0f;
    m_frame.relativeMouseY = 0.0f;
}

void GameInputSystem::suppressMouseButtonsUntilReleased()
{
    m_suppressLeftMouseButtonUntilReleased = true;
    m_suppressRightMouseButtonUntilReleased = true;
    m_suppressMiddleMouseButtonUntilReleased = true;
    m_previousLeftMouseButtonHeld = false;
    m_previousRightMouseButtonHeld = false;
    m_previousMiddleMouseButtonHeld = false;
}

void GameInputSystem::guardClicksAfterWindowOpened()
{
    const uint64_t now = SDL_GetTicksNS();
    const bool buttonHeld = SDL_GetMouseState(nullptr, nullptr) != 0;
    const bool recentClick = m_lastMouseButtonDownNanoseconds != 0
        && now - std::min(now, m_lastMouseButtonDownNanoseconds) <= ClickOpenedWindowNanoseconds;

    if (!buttonHeld && !recentClick)
    {
        return;
    }

    suppressMouseButtonsUntilReleased();
    m_clickGuardUntilNanoseconds = now + WindowClickGuardNanoseconds;
}
} // namespace OpenYAMM::Game
