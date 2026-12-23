#include "doctest/doctest.h"

#include "game/app/GameSettings.h"
#include "game/app/GamepadBindings.h"
#include "game/app/GamepadMapper.h"
#include "game/app/GamepadNavigation.h"

#include <algorithm>
#include <set>

using namespace OpenYAMM::Game;

namespace
{
class GamepadDriver
{
public:
    GamepadFrameOutput frame(bool inPlay = true, float deltaSeconds = 1.0f / 60.0f)
    {
        GamepadMapperInput input;
        input.pState = &state;
        input.pBindings = &bindings;
        input.inPlay = inPlay;
        input.targeting = targeting;
        input.buttonsCaptured = captured;
        input.screenWidth = 1600;
        input.screenHeight = 900;
        input.mousePointerX = 400.0f;
        input.mousePointerY = 300.0f;
        input.deltaSeconds = deltaSeconds;
        return mapper.update(input, settings);
    }

    void press(GamepadButton button)
    {
        state.buttons[gamepadButtonIndex(button)] = true;
    }

    void release(GamepadButton button)
    {
        state.buttons[gamepadButtonIndex(button)] = false;
    }

    GamepadState state;
    GamepadBindings bindings = createDefaultGamepadBindings();
    GamepadMapperSettings settings;
    GamepadMapper mapper;
    bool captured = false;
    bool targeting = false;
};

bool held(const GamepadFrameOutput &output, KeyboardAction action)
{
    return output.actionHeld[keyboardActionIndex(action)];
}
} // namespace

TEST_CASE("gamepad default bindings are unique and allowed")
{
    const GamepadBindings bindings = createDefaultGamepadBindings();
    std::set<std::pair<int, bool>> used;

    for (const GamepadBinding &binding : bindings)
    {
        if (!binding.bound())
        {
            continue;
        }

        CHECK(gamepadBindingAllowed(binding));
        CHECK(used.insert({static_cast<int>(binding.button), binding.layer}).second);
    }

    CHECK(bindings[keyboardActionIndex(KeyboardAction::Attack)] == GamepadBinding{GamepadButton::X, false});
    CHECK(bindings[keyboardActionIndex(KeyboardAction::QuickSave)]
        == GamepadBinding{GamepadButton::RightShoulder, true});
}

TEST_CASE("gamepad binding names read back and refuse the menu button")
{
    for (const GamepadBinding &binding : createDefaultGamepadBindings())
    {
        const std::optional<GamepadBinding> parsed = parseGamepadBindingName(gamepadBindingName(binding));
        REQUIRE(parsed.has_value());
        CHECK(*parsed == binding);
    }

    CHECK(parseGamepadBindingName("Back + RB") == GamepadBinding{GamepadButton::RightShoulder, true});
    CHECK(parseGamepadBindingName("unbound") == GamepadBinding{});
    CHECK_FALSE(parseGamepadBindingName("start").has_value());
    CHECK(parseGamepadBindingName("back+start") == GamepadBinding{GamepadButton::Start, true});
    CHECK_FALSE(parseGamepadBindingName("back+back").has_value());
    CHECK_FALSE(parseGamepadBindingName("turbo").has_value());
    CHECK(gamepadBindingDisplayName({GamepadButton::RightShoulder, true}, GamepadStyle::PlayStation) == "Share + R1");
    CHECK(gamepadBindingDisplayName({GamepadButton::A, false}, GamepadStyle::Nintendo) == "B");
}

TEST_CASE("gamepad settings are written only when changed and read back")
{
    GameSettings settings = GameSettings::createDefault();
    const auto hasSection = [](const std::vector<SettingsEntry> &entries, const std::string &section)
    {
        return std::any_of(entries.begin(), entries.end(),
            [&section](const SettingsEntry &entry) { return entry.section == section; });
    };
    CHECK_FALSE(hasSection(settingsEntriesToSave(settings), "gamepad"));
    CHECK_FALSE(hasSection(settingsEntriesToSave(settings), "gamepad_input"));

    settings.gamepad.lookSpeed = 70;
    settings.gamepad.invertLookY = true;
    settings.gamepad.swapAb = true;
    settings.gamepad.prompts = "playstation";
    settings.gamepad.setBinding(KeyboardAction::Attack, {GamepadButton::RightTrigger, false});
    settings.gamepad.setBinding(KeyboardAction::CastReady, {});
    const std::vector<SettingsEntry> entries = settingsEntriesToSave(settings);
    CHECK(hasSection(entries, "gamepad"));

    std::string text;
    std::string section;

    for (const SettingsEntry &entry : entries)
    {
        if (entry.section != section)
        {
            section = entry.section;
            text += "[" + section + "]\n";
        }

        text += entry.key + " = " + entry.value + "\n";
    }

    std::string error;
    const std::optional<GameSettings> loaded = loadGameSettingsFromText(text, error);
    REQUIRE(loaded.has_value());
    CHECK(loaded->gamepad.lookSpeed == 70);
    CHECK(loaded->gamepad.prompts == "playstation");
    CHECK(loaded->gamepad.invertLookY);
    CHECK(loaded->gamepad.swapAb);
    CHECK(loaded->gamepad.binding(KeyboardAction::Attack) == GamepadBinding{GamepadButton::RightTrigger, false});
    CHECK_FALSE(loaded->gamepad.binding(KeyboardAction::CastReady).bound());
    CHECK(loaded->gamepad.binding(KeyboardAction::Jump) == GamepadBinding{GamepadButton::B, false});
}

TEST_CASE("gamepad A/B swap trades the south and east buttons and the names follow")
{
    CHECK(swapFaceButtons(GamepadButton::A, false) == GamepadButton::A);
    CHECK(swapFaceButtons(GamepadButton::A, true) == GamepadButton::B);
    CHECK(swapFaceButtons(GamepadButton::B, true) == GamepadButton::A);
    CHECK(swapFaceButtons(GamepadButton::X, true) == GamepadButton::X);
    CHECK(swapFaceButtons(GamepadButton::LeftTrigger, true) == GamepadButton::LeftTrigger);

    CHECK_FALSE(GameSettings::createDefault().gamepad.swapAb);
    CHECK(gamepadButtonDisplayName(GamepadButton::A, GamepadStyle::Xbox) == "A");
    CHECK(gamepadButtonDisplayName(GamepadButton::A, GamepadStyle::Xbox, true) == "B");
    CHECK(gamepadButtonDisplayName(GamepadButton::B, GamepadStyle::Xbox, true) == "A");
    CHECK(gamepadButtonDisplayName(GamepadButton::X, GamepadStyle::Xbox, true) == "X");
    CHECK(gamepadButtonDisplayName(GamepadButton::A, GamepadStyle::Nintendo, true) == "A");
    CHECK(gamepadBindingDisplayName({GamepadButton::B, true}, GamepadStyle::Xbox, true) == "Back + A");
}

TEST_CASE("gamepad Button names setting picks a pad family or follows the pad")
{
    CHECK_FALSE(gamepadPromptStyle("auto").has_value());
    CHECK(gamepadPromptStyle("playstation") == GamepadStyle::PlayStation);
    CHECK(gamepadPromptStyle("nintendo") == GamepadStyle::Nintendo);
    CHECK(gamepadPromptStyle("xbox") == GamepadStyle::Xbox);
    CHECK(validGamepadPromptsValue("auto"));
    CHECK_FALSE(validGamepadPromptsValue("steam"));
    std::string error;
    const std::optional<GameSettings> loaded = loadGameSettingsFromText("[gamepad]\nprompts = steam\n", error);
    REQUIRE(loaded.has_value());
    CHECK(loaded->gamepad.prompts == "auto");
}

TEST_CASE("gamepad buttons hold their actions while held")
{
    GamepadDriver pad;
    pad.press(GamepadButton::X);
    CHECK(held(pad.frame(), KeyboardAction::Attack));
    CHECK(held(pad.frame(), KeyboardAction::Attack));
    pad.release(GamepadButton::X);
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Attack));
}

TEST_CASE("gamepad Back tapped alone is its own action for one frame, held it is the second layer")
{
    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Inventory));
    pad.release(GamepadButton::Back);
    CHECK(held(pad.frame(), KeyboardAction::Inventory));
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Inventory));

    pad.press(GamepadButton::Back);
    pad.frame();
    pad.press(GamepadButton::RightShoulder);
    GamepadFrameOutput output = pad.frame();
    CHECK(held(output, KeyboardAction::QuickSave));
    CHECK_FALSE(held(output, KeyboardAction::CharCycle));
    pad.release(GamepadButton::RightShoulder);
    pad.release(GamepadButton::Back);
    output = pad.frame();
    // Back served as the layer: its release is no tap.
    CHECK_FALSE(held(output, KeyboardAction::Inventory));
    CHECK_FALSE(held(output, KeyboardAction::QuickSave));
}

TEST_CASE("a gamepad press keeps what it resolved to until released")
{
    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    pad.frame();
    pad.press(GamepadButton::RightShoulder);
    pad.frame();
    // Back lets go first: RB still holds the second-layer action it pressed.
    pad.release(GamepadButton::Back);
    GamepadFrameOutput output = pad.frame();
    CHECK(held(output, KeyboardAction::QuickSave));
    CHECK_FALSE(held(output, KeyboardAction::CharCycle));

    // A held B that jumped in play stays the jump when a screen opens.
    pad.release(GamepadButton::RightShoulder);
    pad.frame();
    pad.press(GamepadButton::B);
    pad.frame(true);
    output = pad.frame(false);
    CHECK(held(output, KeyboardAction::Jump));
    CHECK_FALSE(output.escapeHeld);
}

TEST_CASE("gamepad triggers press past a threshold and release below a lower one")
{
    GamepadDriver pad;
    pad.state.rightTrigger = 0.45f;
    CHECK_FALSE(held(pad.frame(), KeyboardAction::CastReady));
    pad.state.rightTrigger = 0.6f;
    CHECK(held(pad.frame(), KeyboardAction::CastReady));
    pad.state.rightTrigger = 0.4f;
    CHECK(held(pad.frame(), KeyboardAction::CastReady));
    pad.state.rightTrigger = 0.3f;
    CHECK_FALSE(held(pad.frame(), KeyboardAction::CastReady));
}

TEST_CASE("gamepad left stick walks at its share of full speed")
{
    GamepadDriver pad;
    pad.state.leftY = -0.1f;
    GamepadFrameOutput output = pad.frame();
    CHECK_FALSE(output.movementSpeedScale.has_value());
    CHECK_FALSE(held(output, KeyboardAction::Forward));

    pad.state.leftY = -1.0f;
    output = pad.frame();
    CHECK(held(output, KeyboardAction::Forward));
    REQUIRE(output.movementSpeedScale.has_value());
    CHECK(*output.movementSpeedScale == doctest::Approx(1.0f));

    pad.state.leftY = -0.55f;
    output = pad.frame();
    REQUIRE(output.movementSpeedScale.has_value());
    CHECK(*output.movementSpeedScale == doctest::Approx(0.5f));

    pad.state.leftX = 0.7f;
    pad.state.leftY = 0.7f;
    output = pad.frame();
    CHECK(held(output, KeyboardAction::Backward));
    CHECK(held(output, KeyboardAction::Right));
}

TEST_CASE("gamepad right stick looks in play and moves the pointer on screens")
{
    GamepadDriver pad;
    pad.frame();
    pad.state.rightX = 1.0f;
    GamepadFrameOutput output = pad.frame(true, 0.5f);
    CHECK(output.lookX == doctest::Approx(450.0f));
    CHECK(output.lookY == doctest::Approx(0.0f));
    CHECK_FALSE(output.pointer.has_value());

    pad.settings.invertLook = true;
    pad.state.rightX = 0.0f;
    pad.state.rightY = -1.0f;
    output = pad.frame(true, 0.5f);
    CHECK(output.lookY == doctest::Approx(450.0f));

    // On a screen the pointer starts at the mouse's and moves 1.1 screen heights a second at full deflection.
    pad.state.rightY = 0.0f;
    pad.state.rightX = 1.0f;
    output = pad.frame(false, 0.1f);
    REQUIRE(output.pointer.has_value());
    CHECK((*output.pointer)[0] == doctest::Approx(400.0f + 99.0f));
    CHECK((*output.pointer)[1] == doctest::Approx(300.0f));
    CHECK(output.lookX == 0.0f);

    pad.mapper.mouseUsed();
    pad.state.rightX = 0.0f;
    CHECK_FALSE(pad.frame(false).pointer.has_value());
}

TEST_CASE("gamepad on screens clicks, right-clicks, closes and navigates")
{
    GamepadDriver pad;
    pad.press(GamepadButton::A);
    GamepadFrameOutput output = pad.frame(false);
    CHECK(output.leftClickHeld);
    CHECK_FALSE(held(output, KeyboardAction::Trigger));
    CHECK(output.pointer.has_value());
    pad.release(GamepadButton::A);
    pad.press(GamepadButton::B);
    output = pad.frame(false);
    CHECK(output.escapePressed);
    CHECK(output.escapeHeld);
    CHECK_FALSE(held(output, KeyboardAction::Jump));
    output = pad.frame(false);
    CHECK_FALSE(output.escapePressed);
    pad.release(GamepadButton::B);
    pad.press(GamepadButton::DpadDown);
    output = pad.frame(false);
    CHECK(output.navigation == GamepadNavigateDown);
    CHECK_FALSE(held(output, KeyboardAction::QuickItemWheel));
    // A shoulder keeps its binding on a screen (the next character on the inventory page).
    pad.press(GamepadButton::RightShoulder);
    CHECK(held(pad.frame(false), KeyboardAction::CharCycle));
}

TEST_CASE("gamepad Start is Escape everywhere")
{
    GamepadDriver pad;
    pad.press(GamepadButton::Start);
    CHECK(pad.frame(true).escapePressed);
}

TEST_CASE("gamepad presses do nothing while a screen captures its buttons")
{
    GamepadDriver pad;
    pad.captured = true;
    pad.press(GamepadButton::A);
    GamepadFrameOutput output = pad.frame(false);
    CHECK_FALSE(output.leftClickHeld);
    // The press stays nothing after the capture ends, until it is let go.
    pad.captured = false;
    CHECK_FALSE(pad.frame(false).leftClickHeld);
    pad.release(GamepadButton::A);
    pad.frame(false);
    pad.press(GamepadButton::A);
    CHECK(pad.frame(false).leftClickHeld);
}

TEST_CASE("the gamepad press that ends a capture does nothing on the screen")
{
    // The game's order: the capture is on for a frame with nothing pressed; the button's event ends the capture
    // before the frame that first sees the press.
    for (const GamepadButton button : {GamepadButton::A, GamepadButton::B, GamepadButton::Start})
    {
        GamepadDriver pad;
        pad.captured = true;
        pad.frame(false);
        pad.captured = false;
        pad.press(button);
        GamepadFrameOutput output = pad.frame(false);
        CHECK_FALSE(output.leftClickHeld);
        CHECK_FALSE(output.escapePressed);
        CHECK_FALSE(output.escapeHeld);
        CHECK_FALSE(pad.frame(false).leftClickHeld);
        pad.release(button);
        pad.frame(false);
        pad.press(button);
        output = pad.frame(false);
        CHECK((output.leftClickHeld || output.escapePressed));
    }

    // Back released alone ends a capture (it binds Back): no inventory tap.
    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    pad.captured = true;
    pad.frame();
    pad.captured = false;
    pad.release(GamepadButton::Back);
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Inventory));
}

TEST_CASE("gamepad Back pressed in the same frame as a button is that button's second layer, with no tap")
{
    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    pad.press(GamepadButton::RightShoulder);
    GamepadFrameOutput output = pad.frame();
    CHECK(held(output, KeyboardAction::QuickSave));
    CHECK_FALSE(held(output, KeyboardAction::CharCycle));
    pad.release(GamepadButton::RightShoulder);
    pad.release(GamepadButton::Back);
    output = pad.frame();
    CHECK_FALSE(held(output, KeyboardAction::Inventory));
}

TEST_CASE("a held gamepad button lets go when its buttons are captured (console, chat) and stays let go")
{
    GamepadDriver pad;
    pad.press(GamepadButton::X);
    CHECK(held(pad.frame(), KeyboardAction::Attack));
    pad.captured = true;
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Attack));
    pad.captured = false;
    pad.frame();
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Attack));
    pad.release(GamepadButton::X);
    pad.frame();
    pad.press(GamepadButton::X);
    CHECK(held(pad.frame(), KeyboardAction::Attack));
}

TEST_CASE("a screen that opens with the gamepad left stick pushed waits for it to come back before scrolling")
{
    GamepadDriver pad;
    pad.frame();
    pad.state.leftY = -1.0f;
    CHECK(held(pad.frame(true), KeyboardAction::Forward));
    CHECK(pad.frame(false).wheelDelta == 0.0f);
    CHECK(pad.frame(false, 0.5f).wheelDelta == 0.0f);
    pad.state.leftY = 0.0f;
    pad.frame(false);
    pad.state.leftY = -1.0f;
    CHECK(pad.frame(false).wheelDelta == 1.0f);
}

TEST_CASE("gamepad buttons held on a pad that goes away do nothing as they vanish")
{
    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    pad.frame();
    pad.mapper.padRemoved();
    pad.release(GamepadButton::Back);
    CHECK_FALSE(held(pad.frame(), KeyboardAction::Inventory));
    // A button still held on another pad counts after it is released.
    pad.press(GamepadButton::A);
    pad.mapper.padRemoved();
    CHECK_FALSE(pad.frame(false).leftClickHeld);
    pad.release(GamepadButton::A);
    pad.frame(false);
    pad.press(GamepadButton::A);
    CHECK(pad.frame(false).leftClickHeld);
}

TEST_CASE("a gamepad button bound to two actions holds both, as a key does")
{
    GamepadDriver pad;
    pad.bindings[keyboardActionIndex(KeyboardAction::QuickRef)] = {GamepadButton::X, false};
    pad.press(GamepadButton::X);
    const GamepadFrameOutput output = pad.frame();
    CHECK(held(output, KeyboardAction::Attack));
    CHECK(held(output, KeyboardAction::QuickRef));
}

TEST_CASE("a gamepad stick resting off centre does nothing until it has been centred")
{
    GamepadDriver pad;
    pad.state.leftY = -1.0f;
    pad.state.rightX = 0.6f;
    GamepadFrameOutput output = pad.frame();
    CHECK_FALSE(held(output, KeyboardAction::Forward));
    CHECK(output.lookX == 0.0f);
    CHECK_FALSE(pad.frame(false).pointer.has_value());
    CHECK(pad.frame(false).wheelDelta == 0.0f);
    pad.state.leftY = 0.0f;
    pad.frame();
    pad.state.leftY = -1.0f;
    CHECK(held(pad.frame(), KeyboardAction::Forward));
}

TEST_CASE("a drifting gamepad stick does not take the pointer back from the mouse")
{
    GamepadDriver pad;
    pad.frame(false);
    pad.state.rightX = 0.3f;
    REQUIRE(pad.frame(false).pointer.has_value());
    pad.mapper.mouseUsed();
    // Still tipped past the dead zone: the mouse keeps the pointer until the stick moves out again.
    CHECK_FALSE(pad.frame(false).pointer.has_value());
    pad.state.rightX = 0.0f;
    pad.frame(false);
    pad.state.rightX = 0.5f;
    CHECK(pad.frame(false).pointer.has_value());
}

TEST_CASE("gamepad left stick scrolls a screen like a wheel and repeats")
{
    GamepadDriver pad;
    pad.frame(false);
    pad.state.leftY = -0.8f;
    CHECK(pad.frame(false, 0.1f).wheelDelta == 1.0f);
    CHECK(pad.frame(false, 0.1f).wheelDelta == 0.0f);
    CHECK(pad.frame(false, 0.1f).wheelDelta == 0.0f);
    CHECK(pad.frame(false, 0.2f).wheelDelta == 1.0f);
    pad.state.leftY = 0.8f;
    CHECK(pad.frame(false, 0.1f).wheelDelta == -1.0f);
}

TEST_CASE("gamepad D-pad steps to the nearest target in its direction")
{
    const std::vector<GamepadNavigationTarget> column = {
        {100, 100, 80, 20}, {100, 140, 80, 20}, {100, 180, 80, 20}, {300, 140, 80, 20}};
    std::optional<std::array<float, 2>> step = gamepadNavigationStep(column, 140, 110, GamepadNavigateDown);
    REQUIRE(step.has_value());
    CHECK((*step)[1] == doctest::Approx(150.0f));
    step = gamepadNavigationStep(column, 140, 150, GamepadNavigateRight);
    REQUIRE(step.has_value());
    CHECK((*step)[0] == doctest::Approx(340.0f));
    // Nothing above the top button: the pointer stays.
    CHECK_FALSE(gamepadNavigationStep(column, 140, 110, GamepadNavigateUp).has_value());
    // Off every target with nothing that way, the nearest one.
    step = gamepadNavigationStep(column, 10, 10, GamepadNavigateLeft);
    REQUIRE(step.has_value());
    CHECK((*step)[0] == doctest::Approx(140.0f));
    CHECK((*step)[1] == doctest::Approx(110.0f));
    // A button in line beats a nearer one off to the side.
    const std::vector<GamepadNavigationTarget> row = {{0, 0, 20, 20}, {100, 0, 20, 20}, {40, 60, 20, 20}};
    step = gamepadNavigationStep(row, 10, 10, GamepadNavigateRight);
    REQUIRE(step.has_value());
    CHECK((*step)[0] == doctest::Approx(110.0f));
}

TEST_CASE("gamepad D-pad starts from the smallest target under the pointer")
{
    // An item's point inside its bag's grid: the pointer is on the item, so right goes to the next item, not from the
    // grid's middle.
    const std::vector<GamepadNavigationTarget> bag =
        {{0, 0, 400, 200}, {49, 49, 2, 2}, {149, 49, 2, 2}, {349, 149, 2, 2}};
    const std::optional<std::array<float, 2>> step = gamepadNavigationStep(bag, 50, 50, GamepadNavigateRight);
    REQUIRE(step.has_value());
    CHECK((*step)[0] == doctest::Approx(150.0f));
    CHECK((*step)[1] == doctest::Approx(50.0f));
}

TEST_CASE("gamepad sliders take the D-pad's left and right")
{
    GamepadNavigationTargets targets;
    targets.add(0, 0, 100, 20);
    targets.add(0, 40, 100, 20, true);
    CHECK_FALSE(targets.adjustableAt(50, 10));
    CHECK(targets.adjustableAt(50, 50));
}

TEST_CASE("gamepad right stick inspects and Pass moves to Back with it")
{
    const GamepadBindings bindings = createDefaultGamepadBindings();

    CHECK(bindings[keyboardActionIndex(KeyboardAction::Inspect)] == GamepadBinding{GamepadButton::RightStick, false});
    CHECK(bindings[keyboardActionIndex(KeyboardAction::Pass)] == GamepadBinding{GamepadButton::RightStick, true});
    CHECK_FALSE(bindings[keyboardActionIndex(KeyboardAction::CenterView)].bound());
}

TEST_CASE("gamepad quick spells are on Back with the face buttons")
{
    const GamepadBindings bindings = createDefaultGamepadBindings();

    CHECK(bindings[keyboardActionIndex(KeyboardAction::QuickSpell1)] == GamepadBinding{GamepadButton::A, true});
    CHECK(bindings[keyboardActionIndex(KeyboardAction::QuickSpell2)] == GamepadBinding{GamepadButton::B, true});
    CHECK(bindings[keyboardActionIndex(KeyboardAction::QuickSpell3)] == GamepadBinding{GamepadButton::X, true});
    CHECK(bindings[keyboardActionIndex(KeyboardAction::QuickSpell4)] == GamepadBinding{GamepadButton::Y, true});

    GamepadDriver pad;
    pad.press(GamepadButton::Back);
    pad.frame();
    pad.press(GamepadButton::Y);
    const GamepadFrameOutput output = pad.frame();

    CHECK(held(output, KeyboardAction::QuickSpell4));
    CHECK_FALSE(held(output, KeyboardAction::Cast));
}

TEST_CASE("gamepad D-pad held on a screen steps again after a delay")
{
    GamepadDriver pad;
    pad.press(GamepadButton::DpadDown);
    CHECK(pad.frame(false).navigation == GamepadNavigateDown);

    // Held just under the delay: no second step.
    CHECK(pad.frame(false, 0.3f).navigation == 0);
    // Past it: a step, then quiet until the interval has passed.
    CHECK(pad.frame(false, 0.15f).navigation == GamepadNavigateDown);
    CHECK(pad.frame(false, 0.05f).navigation == 0);
    CHECK(pad.frame(false, 0.2f).navigation == GamepadNavigateDown);

    // Let go and press again: one step at once, as before.
    pad.release(GamepadButton::DpadDown);
    pad.frame(false);
    pad.press(GamepadButton::DpadDown);
    CHECK(pad.frame(false).navigation == GamepadNavigateDown);
}

TEST_CASE("gamepad chooses a spell's target as on a screen (OY-1150)")
{
    GamepadDriver pad;
    pad.frame();
    pad.targeting = true;
    pad.frame();
    pad.press(GamepadButton::DpadDown);
    GamepadFrameOutput output = pad.frame();
    CHECK(output.navigation == GamepadNavigateDown);
    CHECK(output.pointer.has_value());
    pad.release(GamepadButton::DpadDown);

    pad.press(GamepadButton::A);
    output = pad.frame();
    CHECK(output.leftClickHeld);
    CHECK_FALSE(held(output, KeyboardAction::Use));

    // The spell is cast: the button still down is the same click, not Use.
    pad.targeting = false;
    output = pad.frame();
    CHECK(output.leftClickHeld);
    CHECK_FALSE(held(output, KeyboardAction::Use));
    pad.release(GamepadButton::A);
    CHECK_FALSE(pad.frame().leftClickHeld);

    pad.targeting = true;
    pad.press(GamepadButton::B);
    CHECK(pad.frame().escapeHeld);
    pad.release(GamepadButton::B);

    pad.state.leftY = -1.0f;
    pad.state.rightX = 1.0f;
    const std::optional<std::array<float, 2>> before = pad.frame().pointer;
    output = pad.frame();
    CHECK(held(output, KeyboardAction::Forward));
    CHECK(output.wheelDelta == 0.0f);
    CHECK(output.lookX == 0.0f);
    REQUIRE(before);
    REQUIRE(output.pointer);
    CHECK((*output.pointer)[0] > (*before)[0]);

    // Without a spell waiting the right stick looks round again.
    pad.targeting = false;
    output = pad.frame();
    CHECK(output.lookX > 0.0f);
    CHECK_FALSE(output.pointer.has_value());
}
