#pragma once

#include "game/app/KeyboardBindings.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>

namespace OpenYAMM::Game
{
// The buttons of a gamepad by position, named as on an Xbox pad (SDL's south, east, west and north buttons are A, B, X
// and Y whatever the pad prints on them). The triggers count as buttons once pressed past their threshold.
enum class GamepadButton : uint8_t
{
    None = 0,
    A,
    B,
    X,
    Y,
    LeftShoulder,
    RightShoulder,
    LeftTrigger,
    RightTrigger,
    Back,
    Start,
    LeftStick,
    RightStick,
    DpadUp,
    DpadDown,
    DpadLeft,
    DpadRight,
    Count
};

constexpr size_t GamepadButtonCount = static_cast<size_t>(GamepadButton::Count);

constexpr size_t gamepadButtonIndex(GamepadButton button)
{
    return static_cast<size_t>(button);
}

// The A/B swap setting ([gamepad] swap_ab): the pad's south and east buttons trade places, for a pad whose A and B are
// where the other layout has them. The input and the button names both follow it.
GamepadButton swapFaceButtons(GamepadButton button, bool swapped);
// Whether the names players see take the swap into account; set from the setting wherever buttons are shown.
void setGamepadFaceButtonsSwapped(bool swapped);
bool gamepadFaceButtonsSwapped();

// The pad's family, for the names of its buttons.
enum class GamepadStyle : uint8_t
{
    Xbox = 0,
    PlayStation,
    Nintendo
};

// Back is the layer button: a button pressed while Back is held is a second-layer press ("Back + RB"), and Back tapped
// alone is a press of its own.
constexpr GamepadButton GamepadLayerButton = GamepadButton::Back;

// What an action is bound to on the pad: a button, alone or with Back held.
struct GamepadBinding
{
    GamepadButton button = GamepadButton::None;
    bool layer = false;

    bool operator==(const GamepadBinding &other) const = default;

    bool bound() const
    {
        return button != GamepadButton::None;
    }
};

using GamepadBindings = std::array<GamepadBinding, KeyboardActionCount>;

GamepadBindings createDefaultGamepadBindings();

// Whether an action may be bound to this: Start is the menu's, and Back cannot be its own layer.
bool gamepadBindingAllowed(GamepadBinding binding);

// The settings.ini form: "x", "back+rb", "unbound".
std::string gamepadBindingName(GamepadBinding binding);
// Unset when the name cannot be read; "unbound" gives an unbound binding.
std::optional<GamepadBinding> parseGamepadBindingName(std::string_view name);

// A button by its settings name ("rb", "dpad_up", "start").
std::optional<GamepadButton> parseGamepadButtonName(std::string_view name);

// The Button names setting ([gamepad] prompts): "auto" (the connected pad's family), "xbox", "playstation" or
// "nintendo". The family it names, or nothing for "auto" and unknown values.
std::optional<GamepadStyle> gamepadPromptStyle(std::string_view value);
bool validGamepadPromptsValue(std::string_view value);

// The names players see, as the pad of that family prints them ("RB", "R1", "R").
std::string gamepadButtonDisplayName(GamepadButton button, GamepadStyle style);
std::string gamepadBindingDisplayName(GamepadBinding binding, GamepadStyle style);
} // namespace OpenYAMM::Game
