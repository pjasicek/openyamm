#include "game/app/GamepadBindings.h"

#include "engine/Localization.h"

#include <algorithm>
#include <cctype>

namespace OpenYAMM::Game
{
namespace
{
struct ButtonNames
{
    GamepadButton button;
    const char *pSettingsName;
    // As Xbox, PlayStation and Nintendo pads print them; names that are words are translated where shown, and the
    // D-pad's are translated texts. Empty: none.
    std::string_view xbox;
    std::string_view playStation;
    std::string_view nintendo;
};

constexpr std::array<ButtonNames, GamepadButtonCount - 1> Buttons = {{
    {GamepadButton::A, "a", "A", Engine::trcNoop("gamepad button", "Cross"), "B"},
    {GamepadButton::B, "b", "B", Engine::trcNoop("gamepad button", "Circle"), "A"},
    {GamepadButton::X, "x", "X", Engine::trcNoop("gamepad button", "Square"), "Y"},
    {GamepadButton::Y, "y", "Y", Engine::trcNoop("gamepad button", "Triangle"), "X"},
    {GamepadButton::LeftShoulder, "lb", "LB", "L1", "L"},
    {GamepadButton::RightShoulder, "rb", "RB", "R1", "R"},
    {GamepadButton::LeftTrigger, "lt", "LT", "L2", "ZL"},
    {GamepadButton::RightTrigger, "rt", "RT", "R2", "ZR"},
    {GamepadButton::Back, "back", Engine::trcNoop("gamepad button", "Back"), Engine::trcNoop("gamepad button", "Share"), "-"},
    {GamepadButton::Start, "start", Engine::trcNoop("gamepad button", "Start"), Engine::trcNoop("gamepad button", "Options"), "+"},
    {GamepadButton::LeftStick, "ls", "LS", "L3", "LS"},
    {GamepadButton::RightStick, "rs", "RS", "R3", "RS"},
    {GamepadButton::DpadUp, "dpad_up", "", "", ""},
    {GamepadButton::DpadDown, "dpad_down", "", "", ""},
    {GamepadButton::DpadLeft, "dpad_left", "", "", ""},
    {GamepadButton::DpadRight, "dpad_right", "", "", ""},
}};

const ButtonNames *buttonNames(GamepadButton button)
{
    for (const ButtonNames &names : Buttons)
    {
        if (names.button == button)
        {
            return &names;
        }
    }

    return nullptr;
}

std::optional<GamepadButton> buttonFromSettingsName(std::string_view name)
{
    for (const ButtonNames &names : Buttons)
    {
        if (name == names.pSettingsName)
        {
            return names.button;
        }
    }

    return std::nullopt;
}

std::string lowerTrimmed(std::string_view text)
{
    std::string result;

    for (const char character : text)
    {
        if (!std::isspace(static_cast<unsigned char>(character)))
        {
            result.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(character))));
        }
    }

    return result;
}
} // namespace

GamepadButton swapFaceButtons(GamepadButton button, bool swapped)
{
    if (!swapped)
    {
        return button;
    }

    return button == GamepadButton::A ? GamepadButton::B : button == GamepadButton::B ? GamepadButton::A : button;
}

GamepadBindings createDefaultGamepadBindings()
{
    GamepadBindings bindings = {};
    const auto bind = [&bindings](KeyboardAction action, GamepadButton button, bool layer = false)
    {
        bindings[keyboardActionIndex(action)] = {button, layer};
    };

    // Play: the left stick walks and the right stick looks (fixed); Start opens the menu (fixed).
    bind(KeyboardAction::Trigger, GamepadButton::A);
    bind(KeyboardAction::Jump, GamepadButton::B);
    bind(KeyboardAction::Attack, GamepadButton::X);
    bind(KeyboardAction::Cast, GamepadButton::Y);
    bind(KeyboardAction::CastReady, GamepadButton::RightTrigger);
    bind(KeyboardAction::Use, GamepadButton::LeftTrigger);
    bind(KeyboardAction::Combat, GamepadButton::LeftShoulder);
    bind(KeyboardAction::CharCycle, GamepadButton::RightShoulder);
    bind(KeyboardAction::Rest, GamepadButton::LeftStick);
    // Inspect is a held right mouse button: the monster's level and stats, a ground item's identification.
    bind(KeyboardAction::Inspect, GamepadButton::RightStick);
    bind(KeyboardAction::QuickItem1, GamepadButton::DpadUp);
    bind(KeyboardAction::QuickItemWheel, GamepadButton::DpadDown);
    bind(KeyboardAction::ScrollPopup, GamepadButton::DpadLeft);
    bind(KeyboardAction::MapBook, GamepadButton::DpadRight);
    bind(KeyboardAction::Inventory, GamepadButton::Back);

    // The second layer, with Back held.
    // The four quick spells (MMMerge's extra quick spells; the keyboard's F5-F8) on the face buttons. Quick reference,
    // History, Yell and Auto walk have no pad button by default; the Keyboard tab binds them again.
    bind(KeyboardAction::QuickSpell1, GamepadButton::A, true);
    bind(KeyboardAction::QuickSpell2, GamepadButton::B, true);
    bind(KeyboardAction::QuickSpell3, GamepadButton::X, true);
    bind(KeyboardAction::QuickSpell4, GamepadButton::Y, true);
    bind(KeyboardAction::QuickLoad, GamepadButton::LeftShoulder, true);
    bind(KeyboardAction::QuickSave, GamepadButton::RightShoulder, true);
    bind(KeyboardAction::QuestBook, GamepadButton::LeftTrigger, true);
    bind(KeyboardAction::DoubleSpeed, GamepadButton::RightTrigger, true);
    bind(KeyboardAction::FlyUp, GamepadButton::DpadUp, true);
    bind(KeyboardAction::FlyDown, GamepadButton::DpadDown, true);
    // The Summoner's pets (2026-12-10, phase 5): Back + D-pad right taps Attack and holds Recall, Back + D-pad left
    // taps to the next order and holds the orders' ring. Land and Always Run, which had these, have no pad button by
    // default (Land: fly down to the ground; Always Run: the left stick's deflection; the Keyboard tab binds them).
    bind(KeyboardAction::PetPadMode, GamepadButton::DpadLeft, true);
    bind(KeyboardAction::PetPadOrder, GamepadButton::DpadRight, true);
    bind(KeyboardAction::GatherLoot, GamepadButton::LeftStick, true);
    bind(KeyboardAction::Pass, GamepadButton::RightStick, true);
    bind(KeyboardAction::Statistics, GamepadButton::Start, true);
    return bindings;
}

bool gamepadBindingAllowed(GamepadBinding binding)
{
    if (!binding.bound())
    {
        return true;
    }

    if (binding.button == GamepadButton::Start && !binding.layer)
    {
        return false;
    }

    return !(binding.button == GamepadLayerButton && binding.layer);
}

std::string gamepadBindingName(GamepadBinding binding)
{
    const ButtonNames *pNames = buttonNames(binding.button);

    if (pNames == nullptr)
    {
        return "unbound";
    }

    return binding.layer ? std::string("back+") + pNames->pSettingsName : std::string(pNames->pSettingsName);
}

std::optional<GamepadBinding> parseGamepadBindingName(std::string_view name)
{
    const std::string text = lowerTrimmed(name);

    if (text == "unbound" || text.empty())
    {
        return GamepadBinding{};
    }

    GamepadBinding binding;
    std::string_view buttonName = text;

    if (buttonName.starts_with("back+"))
    {
        binding.layer = true;
        buttonName.remove_prefix(5);
    }

    const std::optional<GamepadButton> button = buttonFromSettingsName(buttonName);

    if (!button)
    {
        return std::nullopt;
    }

    binding.button = *button;

    if (!gamepadBindingAllowed(binding))
    {
        return std::nullopt;
    }

    return binding;
}

std::optional<GamepadStyle> gamepadPromptStyle(std::string_view value)
{
    if (value == "xbox")
    {
        return GamepadStyle::Xbox;
    }

    if (value == "playstation")
    {
        return GamepadStyle::PlayStation;
    }

    if (value == "nintendo")
    {
        return GamepadStyle::Nintendo;
    }

    return std::nullopt;
}

bool validGamepadPromptsValue(std::string_view value)
{
    return value == "auto" || gamepadPromptStyle(value).has_value();
}

std::optional<GamepadButton> parseGamepadButtonName(std::string_view name)
{
    return buttonFromSettingsName(lowerTrimmed(name));
}

std::string gamepadButtonDisplayName(GamepadButton button, GamepadStyle style, bool swapAb)
{
    // A button that sits where the other face button is printed shows that button's name.
    button = swapFaceButtons(button, swapAb);

    switch (button)
    {
    case GamepadButton::DpadUp:
        return Engine::tr("D-pad Up");
    case GamepadButton::DpadDown:
        return Engine::tr("D-pad Down");
    case GamepadButton::DpadLeft:
        return Engine::tr("D-pad Left");
    case GamepadButton::DpadRight:
        return Engine::tr("D-pad Right");
    default:
        break;
    }

    const ButtonNames *pNames = buttonNames(button);

    if (pNames == nullptr)
    {
        return Engine::tr("Unbound");
    }

    const std::string_view name = style == GamepadStyle::PlayStation ? pNames->playStation
        : style == GamepadStyle::Nintendo                             ? pNames->nintendo
                                                                      : pNames->xbox;
    // Letters and symbols ("A", "R1", "+") are as printed; words are translated.
    return name.size() > 3 ? Engine::trc("gamepad button", name) : std::string(name);
}

std::string gamepadBindingDisplayName(GamepadBinding binding, GamepadStyle style, bool swapAb)
{
    if (!binding.bound())
    {
        return Engine::tr("Unbound");
    }

    const std::string button = gamepadButtonDisplayName(binding.button, style, swapAb);
    return binding.layer ? gamepadButtonDisplayName(GamepadLayerButton, style) + " + " + button : button;
}
} // namespace OpenYAMM::Game
