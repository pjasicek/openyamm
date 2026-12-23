#include "game/app/GamepadMapper.h"

#include "game/app/MobileJoystickDirection.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
namespace
{
// The walking speed is full from this far out; the rest of the travel is margin for worn sticks.
constexpr float MovementFullSpeedRadius = 0.9f;

// A stick out of its dead zone: its direction and a squared response (fine control near the centre, full speed at the
// rim).
struct StickResponse
{
    float directionX = 0.0f;
    float directionY = 0.0f;
    float response = 0.0f;
};

std::optional<StickResponse> stickResponse(float x, float y, float deadZone)
{
    const float magnitude = std::min(1.0f, std::sqrt(x * x + y * y));

    if (magnitude <= deadZone || deadZone >= 1.0f)
    {
        return std::nullopt;
    }

    const float scaled = (magnitude - deadZone) / (1.0f - deadZone);
    const float length = std::sqrt(x * x + y * y);
    return StickResponse{x / length, y / length, scaled * scaled};
}

uint8_t navigationBit(GamepadButton button)
{
    switch (button)
    {
    case GamepadButton::DpadUp:
        return GamepadNavigateUp;
    case GamepadButton::DpadDown:
        return GamepadNavigateDown;
    case GamepadButton::DpadLeft:
        return GamepadNavigateLeft;
    case GamepadButton::DpadRight:
        return GamepadNavigateRight;
    default:
        return 0;
    }
}
} // namespace

bool GamepadMapper::anyActionBound(const GamepadBindings &bindings, GamepadBinding binding)
{
    return std::find(bindings.begin(), bindings.end(), binding) != bindings.end();
}

GamepadMapper::Target GamepadMapper::resolvePress(
    GamepadButton button,
    bool layerHeld,
    const GamepadMapperInput &input) const
{
    Target target;

    if (layerHeld && button != GamepadLayerButton)
    {
        // A second-layer press is its binding or nothing; it never falls back to the button's own.
        if (anyActionBound(*input.pBindings, {button, true}))
        {
            target.kind = TargetKind::Action;
            target.binding = {button, true};
        }

        return target;
    }

    if (button == GamepadButton::Start)
    {
        target.kind = TargetKind::Escape;
        return target;
    }

    if (input.pointerDriven())
    {
        switch (button)
        {
        case GamepadButton::A:
            target.kind = TargetKind::LeftClick;
            return target;
        case GamepadButton::X:
            target.kind = TargetKind::RightClick;
            return target;
        case GamepadButton::B:
            target.kind = TargetKind::Escape;
            return target;
        default:
            break;
        }

        if (const uint8_t bit = navigationBit(button); bit != 0)
        {
            target.kind = TargetKind::Navigate;
            target.navigation = bit;
            return target;
        }
    }

    if (anyActionBound(*input.pBindings, {button, false}))
    {
        target.kind = TargetKind::Action;
        target.binding = {button, false};
    }

    return target;
}

GamepadFrameOutput GamepadMapper::update(const GamepadMapperInput &input, const GamepadMapperSettings &settings)
{
    GamepadFrameOutput output;

    if (input.pState == nullptr || input.pBindings == nullptr)
    {
        reset();
        return output;
    }

    const GamepadState &state = *input.pState;
    const bool captured = input.buttonsCaptured || m_wasCaptured;
    m_wasCaptured = input.buttonsCaptured;
    std::array<bool, GamepadButtonCount> down = state.buttons;
    m_leftTriggerDown = state.leftTrigger > (m_leftTriggerDown ? TriggerReleaseThreshold : TriggerPressThreshold);
    m_rightTriggerDown = state.rightTrigger > (m_rightTriggerDown ? TriggerReleaseThreshold : TriggerPressThreshold);
    down[gamepadButtonIndex(GamepadButton::LeftTrigger)] =
        down[gamepadButtonIndex(GamepadButton::LeftTrigger)] || m_leftTriggerDown;
    down[gamepadButtonIndex(GamepadButton::RightTrigger)] =
        down[gamepadButtonIndex(GamepadButton::RightTrigger)] || m_rightTriggerDown;
    down[gamepadButtonIndex(GamepadButton::None)] = false;

    const bool layerHeld = down[gamepadButtonIndex(GamepadLayerButton)];
    std::optional<Target> layerTap;
    bool pressed = false;

    // Back goes first: a button pressed in the same frame as Back is its second-layer press and spoils Back's tap.
    if (layerHeld && !m_down[gamepadButtonIndex(GamepadLayerButton)])
    {
        m_layerTapPending = !captured;
    }

    for (size_t index = 1; index < GamepadButtonCount; ++index)
    {
        const GamepadButton button = static_cast<GamepadButton>(index);

        if (down[index] == m_down[index])
        {
            continue;
        }

        if (down[index])
        {
            pressed = true;

            if (button == GamepadLayerButton)
            {
                m_targets[index] = {};
                continue;
            }

            if (layerHeld)
            {
                m_layerTapPending = false;
            }

            m_targets[index] = captured ? Target{} : resolvePress(button, layerHeld, input);
            output.escapePressed = output.escapePressed || m_targets[index].kind == TargetKind::Escape;
            output.navigation |= m_targets[index].navigation;
            continue;
        }

        if (button == GamepadLayerButton && m_layerTapPending)
        {
            // Back tapped alone: its own binding, held for this one frame.
            m_layerTapPending = false;

            if (!captured)
            {
                layerTap = resolvePress(button, false, input);
            }
        }

        m_targets[index] = {};
    }

    m_down = down;

    // While captured (a binding being assigned, the console or the chat line), what a held button pressed lets go,
    // and it stays nothing until released, as a held key does.
    if (input.buttonsCaptured)
    {
        m_targets = {};
        m_layerTapPending = false;
    }

    // A screen that opens while the left stick is pushed (walking into a door) waits for it to come back to the
    // middle before scrolling.
    if (m_wasInPlay && !input.inPlay)
    {
        m_leftStickArmed = false;
    }

    m_wasInPlay = input.inPlay;

    // The D-pad held on a screen steps again and again, faster the longer it is held.
    uint8_t heldNavigation = 0;

    for (size_t index = 1; index < GamepadButtonCount; ++index)
    {
        if (down[index] && m_targets[index].kind == TargetKind::Navigate)
        {
            heldNavigation |= m_targets[index].navigation;
        }
    }

    if (heldNavigation == 0 || heldNavigation != m_navigationHeld)
    {
        m_navigationHeld = heldNavigation;
        m_navigationHeldSeconds = 0.0f;
        m_navigationRepeatSeconds = NavigationRepeatDelaySeconds;
    }
    else
    {
        m_navigationHeldSeconds += input.deltaSeconds;
        m_navigationRepeatSeconds -= input.deltaSeconds;

        if (m_navigationRepeatSeconds <= 0.0f)
        {
            output.navigation |= heldNavigation;
            m_navigationRepeatSeconds = m_navigationHeldSeconds >= NavigationFastAfterSeconds
                ? NavigationFastRepeatSeconds
                : NavigationRepeatSeconds;
        }
    }

    const GamepadBindings &bindings = *input.pBindings;
    const auto apply = [&output, &bindings](const Target &target)
    {
        switch (target.kind)
        {
        case TargetKind::Action:
            for (size_t action = 0; action < bindings.size(); ++action)
            {
                output.actionHeld[action] = output.actionHeld[action] || bindings[action] == target.binding;
            }
            break;
        case TargetKind::Escape:
            output.escapeHeld = true;
            break;
        case TargetKind::LeftClick:
            output.leftClickHeld = true;
            break;
        case TargetKind::RightClick:
            output.rightClickHeld = true;
            break;
        default:
            break;
        }
    };

    for (size_t index = 1; index < GamepadButtonCount; ++index)
    {
        if (down[index])
        {
            apply(m_targets[index]);
        }
    }

    if (layerTap)
    {
        apply(*layerTap);
        output.escapePressed = output.escapePressed || layerTap->kind == TargetKind::Escape;
    }

    std::optional<StickResponse> leftStick = stickResponse(state.leftX, state.leftY, settings.deadZone);
    std::optional<StickResponse> rightStick = stickResponse(state.rightX, state.rightY, settings.deadZone);
    m_leftStickArmed = m_leftStickArmed || !leftStick;
    m_rightStickArmed = m_rightStickArmed || !rightStick;

    if (!m_leftStickArmed)
    {
        leftStick.reset();
    }

    if (!m_rightStickArmed)
    {
        rightStick.reset();
    }

    if (pressed || (leftStick && !m_leftStickActive) || (rightStick && !m_rightStickActive))
    {
        m_padUsed = true;
    }

    m_leftStickActive = leftStick.has_value();
    m_rightStickActive = rightStick.has_value();

    if (captured)
    {
        m_wheelDirection = 0;
    }
    else if (input.inPlay)
    {
        m_wheelDirection = 0;

        if (leftStick)
        {
            const auto hold = [&output](KeyboardAction action)
            {
                output.actionHeld[keyboardActionIndex(action)] = true;
            };

            switch (quantizeMobileJoystickDirection(state.leftX, state.leftY, settings.deadZone))
            {
            case MobileJoystickDirection::North:
                hold(KeyboardAction::Forward);
                break;
            case MobileJoystickDirection::NorthEast:
                hold(KeyboardAction::Forward);
                hold(KeyboardAction::Right);
                break;
            case MobileJoystickDirection::East:
                hold(KeyboardAction::Right);
                break;
            case MobileJoystickDirection::SouthEast:
                hold(KeyboardAction::Backward);
                hold(KeyboardAction::Right);
                break;
            case MobileJoystickDirection::South:
                hold(KeyboardAction::Backward);
                break;
            case MobileJoystickDirection::SouthWest:
                hold(KeyboardAction::Backward);
                hold(KeyboardAction::Left);
                break;
            case MobileJoystickDirection::West:
                hold(KeyboardAction::Left);
                break;
            case MobileJoystickDirection::NorthWest:
                hold(KeyboardAction::Forward);
                hold(KeyboardAction::Left);
                break;
            case MobileJoystickDirection::Neutral:
                break;
            }

            output.movementSpeedScale = mobileJoystickMovementSpeedScale(
                state.leftX, state.leftY, settings.deadZone, MovementFullSpeedRadius);
        }

        if (rightStick && !input.targeting)
        {
            const float pixels = rightStick->response * settings.lookPixelsPerSecond * input.deltaSeconds;
            output.lookX = rightStick->directionX * pixels;
            output.lookY = rightStick->directionY * pixels * (settings.invertLook ? -1.0f : 1.0f);
        }
    }
    else
    {
        // The left stick scrolls lists like a wheel: a step as it tips, then repeats while it stays tipped.
        const int wheelDirection = !m_leftStickArmed            ? 0
            : state.leftY < -WheelStickThreshold ? 1
            : state.leftY > WheelStickThreshold  ? -1
                                                 : 0;

        if (wheelDirection != m_wheelDirection)
        {
            m_wheelDirection = wheelDirection;
            m_wheelRepeatSeconds = WheelRepeatDelaySeconds;
            output.wheelDelta = static_cast<float>(wheelDirection);
        }
        else if (wheelDirection != 0)
        {
            m_wheelRepeatSeconds -= input.deltaSeconds;

            if (m_wheelRepeatSeconds <= 0.0f)
            {
                m_wheelRepeatSeconds += WheelRepeatSeconds;
                output.wheelDelta = static_cast<float>(wheelDirection);
            }
        }
    }

    if (!input.pointerDriven())
    {
        m_pointerActive = false;
        return output;
    }

    if (m_padUsed && !m_pointerActive)
    {
        m_pointerActive = true;
        m_pointerX = input.mousePointerX;
        m_pointerY = input.mousePointerY;
    }

    if (!m_pointerActive)
    {
        return output;
    }

    if (rightStick && input.screenHeight > 0)
    {
        const float distance = rightStick->response * settings.pointerHeightsPerSecond
            * static_cast<float>(input.screenHeight) * input.deltaSeconds;
        m_pointerX += rightStick->directionX * distance;
        m_pointerY += rightStick->directionY * distance;
    }

    if (input.screenWidth > 0 && input.screenHeight > 0)
    {
        m_pointerX = std::clamp(m_pointerX, 0.0f, static_cast<float>(input.screenWidth - 1));
        m_pointerY = std::clamp(m_pointerY, 0.0f, static_cast<float>(input.screenHeight - 1));
    }

    output.pointer = std::array<float, 2>{m_pointerX, m_pointerY};
    return output;
}

void GamepadMapper::mouseUsed()
{
    m_padUsed = false;
    m_pointerActive = false;
}

void GamepadMapper::setPointer(float x, float y)
{
    m_padUsed = true;
    m_pointerActive = true;
    m_pointerX = x;
    m_pointerY = y;
}

void GamepadMapper::reset()
{
    *this = GamepadMapper();
}

void GamepadMapper::padRemoved()
{
    *this = GamepadMapper();
    m_wasCaptured = true;
}
} // namespace OpenYAMM::Game
