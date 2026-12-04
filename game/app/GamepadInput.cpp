#include "game/app/GamepadInput.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr const char *GamepadConfigPath = "gamepad.ini";
constexpr float AxisScale = 1.0f / 32767.0f;
// An analog control (a trigger, a direction of the left stick) releases a little below where it pressed, so it does not
// flicker at the threshold.
constexpr float AnalogReleaseRatio = 0.75f;
constexpr uint64_t WheelRepeatDelayNanoseconds = 350'000'000ULL;
constexpr uint64_t WheelRepeatNanoseconds = 110'000'000ULL;
// Pushed key events carry this keyboard id, a value SDL does not hand out to devices, so anyone can tell them apart.
constexpr SDL_KeyboardID GamepadKeyboardId = 0x6A0D0001u;

struct ControlName
{
    GamepadInput::Control control;
    const char *pName;
};

constexpr std::array<ControlName, GamepadInput::ControlCount> ControlNames = {{
    {GamepadInput::Control::A, "a"},
    {GamepadInput::Control::B, "b"},
    {GamepadInput::Control::X, "x"},
    {GamepadInput::Control::Y, "y"},
    {GamepadInput::Control::LeftShoulder, "lb"},
    {GamepadInput::Control::RightShoulder, "rb"},
    {GamepadInput::Control::LeftTrigger, "lt"},
    {GamepadInput::Control::RightTrigger, "rt"},
    {GamepadInput::Control::Back, "back"},
    {GamepadInput::Control::Start, "start"},
    {GamepadInput::Control::LeftStickClick, "ls_click"},
    {GamepadInput::Control::RightStickClick, "rs_click"},
    {GamepadInput::Control::DpadUp, "dpad_up"},
    {GamepadInput::Control::DpadDown, "dpad_down"},
    {GamepadInput::Control::DpadLeft, "dpad_left"},
    {GamepadInput::Control::DpadRight, "dpad_right"},
    {GamepadInput::Control::LeftStickUp, "ls_up"},
    {GamepadInput::Control::LeftStickDown, "ls_down"},
    {GamepadInput::Control::LeftStickLeft, "ls_left"},
    {GamepadInput::Control::LeftStickRight, "ls_right"},
}};

size_t controlIndex(GamepadInput::Control control)
{
    return static_cast<size_t>(control);
}

bool controlFromName(const std::string &name, GamepadInput::Control &control)
{
    for (const ControlName &entry : ControlNames)
    {
        if (name == entry.pName)
        {
            control = entry.control;
            return true;
        }
    }

    return false;
}

bool buttonControl(uint8_t button, GamepadInput::Control &control)
{
    switch (static_cast<SDL_GamepadButton>(button))
    {
        case SDL_GAMEPAD_BUTTON_SOUTH: control = GamepadInput::Control::A; return true;
        case SDL_GAMEPAD_BUTTON_EAST: control = GamepadInput::Control::B; return true;
        case SDL_GAMEPAD_BUTTON_WEST: control = GamepadInput::Control::X; return true;
        case SDL_GAMEPAD_BUTTON_NORTH: control = GamepadInput::Control::Y; return true;
        case SDL_GAMEPAD_BUTTON_LEFT_SHOULDER: control = GamepadInput::Control::LeftShoulder; return true;
        case SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER: control = GamepadInput::Control::RightShoulder; return true;
        case SDL_GAMEPAD_BUTTON_BACK: control = GamepadInput::Control::Back; return true;
        case SDL_GAMEPAD_BUTTON_START: control = GamepadInput::Control::Start; return true;
        case SDL_GAMEPAD_BUTTON_LEFT_STICK: control = GamepadInput::Control::LeftStickClick; return true;
        case SDL_GAMEPAD_BUTTON_RIGHT_STICK: control = GamepadInput::Control::RightStickClick; return true;
        case SDL_GAMEPAD_BUTTON_DPAD_UP: control = GamepadInput::Control::DpadUp; return true;
        case SDL_GAMEPAD_BUTTON_DPAD_DOWN: control = GamepadInput::Control::DpadDown; return true;
        case SDL_GAMEPAD_BUTTON_DPAD_LEFT: control = GamepadInput::Control::DpadLeft; return true;
        case SDL_GAMEPAD_BUTTON_DPAD_RIGHT: control = GamepadInput::Control::DpadRight; return true;
        default: return false;
    }
}

std::string trim(const std::string &text)
{
    size_t begin = 0;
    size_t end = text.size();

    while (begin < end && std::isspace(static_cast<unsigned char>(text[begin])))
    {
        ++begin;
    }

    while (end > begin && std::isspace(static_cast<unsigned char>(text[end - 1])))
    {
        --end;
    }

    return text.substr(begin, end - begin);
}

std::string lower(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return text;
}

// The file the game writes on the first start. Its comments are the players' documentation.
constexpr const char *DefaultConfigText = R"(# OpenYAMM 手柄键位 (gamepad bindings) - 改完重启游戏生效 / restart the game after editing.
# 写法 / syntax:  按键 = 目标   control = target
#   按键 / controls: a b x y lb rb lt rt back start ls_click rs_click
#                    dpad_up dpad_down dpad_left dpad_right ls_up ls_down ls_left ls_right
#   目标 / targets:  键盘动作名（跟随 settings.ini 里的键位）keyboard action, e.g. attack, cast, jump, trigger
#                    key:按键名 a raw key, e.g. key:Escape  key:F5  key:1
#                    mouse_left  mouse_right  mouse_middle  wheel_up  wheel_down
#                    slow_cursor（按住光标变慢 / hold for a slow cursor）  none
# 键盘动作名 / action names: forward backward left right yell jump combat cast_ready attack trigger cast pass
#   char_cycle inventory quick_ref rest history use map_book always_run_toggle look_up look_down center_view
#   zoom_in zoom_out fly_up fly_down land double_speed gather_loot quick_item_wheel scroll_popup quick_item_1
#   (to quick_item_6) quick_save quick_load statistics cursor_mode auto_walk quest_book party_formation
#   quick_spell_1 (to 4) follower_panel bag_1 (to 4) next_weapon previous_weapon ... (见 settings.ini [keyboard])

[options]
enabled = on
# 按住它进入第二层 [layer]；单按一下做它自己在 [play]/[cursor] 的动作 / hold for [layer], tap for its own entry
layer_button = back
# 摇杆死区、移动阈值、扳机阈值 (0-1) / stick deadzone, move and trigger thresholds
deadzone = 0.20
move_threshold = 0.45
trigger_threshold = 0.40
# 右摇杆转视角速度（再乘游戏里的鼠标灵敏度）/ look speed, scaled by the mouse sensitivity
look_speed = 900
# 光标速度：每秒移动几个窗口高度 / cursor speed in window heights per second
cursor_speed = 1.1
# slow_cursor 按住时的倍率 / slow cursor factor
slow_factor = 0.3

# 走路（视角模式）/ walking about with mouse look
[play]
ls_up = forward
ls_down = backward
ls_left = left
ls_right = right
a = trigger
b = jump
x = attack
y = cast
rt = cast_ready
lt = use
lb = combat
rb = char_cycle
ls_click = rest
rs_click = pass
dpad_up = quick_item_1
dpad_down = quick_item_wheel
dpad_left = scroll_popup
dpad_right = map_book
start = key:Escape
back = inventory

# 有光标时（菜单、背包、商店、对话、经典操作、自由光标）；没写的按键沿用 [play]
# with a free cursor; a control not listed here keeps its [play] target
[cursor]
a = mouse_left
b = mouse_right
lt = slow_cursor
# 十字键让光标跳到按钮/选项上；滚动列表、拉近拉远地图用左摇杆上下 / the D-pad snaps the cursor to buttons and
# options; the left stick scrolls lists and zooms the map
# off = 什么都不做（不沿用 [play] 的）/ off = do nothing, do not fall back to [play]
dpad_up = off
dpad_down = off
dpad_left = off
dpad_right = off
ls_up = wheel_up
ls_down = wheel_down

# 按住 layer_button（Back）时 / while the layer button is held
[layer]
a = quick_ref
b = history
x = gather_loot
y = yell
lb = quick_load
rb = quick_save
lt = cursor_mode
rt = double_speed
dpad_up = fly_up
dpad_down = fly_down
dpad_left = land
dpad_right = always_run_toggle
ls_click = auto_walk
rs_click = center_view
start = statistics
# 整合版额外的快速施法栏位 1-4 / MMMerge extra quick spells
ls_up = quick_spell_1
ls_right = quick_spell_2
ls_down = quick_spell_3
ls_left = quick_spell_4
)";
} // namespace

std::array<GamepadInput::Target, GamepadInput::ControlCount> &GamepadInput::table(Table which)
{
    return which == Table::Play ? m_playTargets : which == Table::Cursor ? m_cursorTargets : m_layerTargets;
}

bool GamepadInput::parseTarget(const std::string &rawValue, Target &target) const
{
    const std::string value = trim(rawValue);
    const std::string name = lower(value);
    target = {};

    if (name.empty() || name == "none")
    {
        return true;
    }

    if (name == "off")
    {
        target.kind = TargetKind::Nothing;
        return true;
    }

    if (name.rfind("key:", 0) == 0)
    {
        const SDL_Scancode scancode = parseKeyboardBindingName(trim(value.substr(4)));

        if (scancode == SDL_SCANCODE_UNKNOWN)
        {
            return false;
        }

        target.kind = TargetKind::Key;
        target.scancode = scancode;
        return true;
    }

    static constexpr std::array<std::pair<const char *, TargetKind>, 6> Specials = {{
        {"mouse_left", TargetKind::MouseLeft},
        {"mouse_middle", TargetKind::MouseMiddle},
        {"mouse_right", TargetKind::MouseRight},
        {"wheel_up", TargetKind::WheelUp},
        {"wheel_down", TargetKind::WheelDown},
        {"slow_cursor", TargetKind::SlowCursor},
    }};

    for (const auto &[pName, kind] : Specials)
    {
        if (name == pName)
        {
            target.kind = kind;
            return true;
        }
    }

    // "inventory" is the Inventory action, whose settings key stays "quest" (KeyboardBindings.h).
    const std::string actionKey = name == "inventory" ? std::string("quest") : name;

    for (const KeyboardBindingDefinition &definition : keyboardBindingDefinitions())
    {
        if (definition.iniKey == actionKey)
        {
            target.kind = TargetKind::Action;
            target.action = definition.action;
            return true;
        }
    }

    return false;
}

void GamepadInput::setDefaults()
{
    m_playTargets = {};
    m_cursorTargets = {};
    m_layerTargets = {};
    std::istringstream stream(DefaultConfigText);
    std::string line;
    Table current = Table::Play;

    while (std::getline(stream, line))
    {
        line = trim(line);

        if (line == "[play]")
        {
            current = Table::Play;
        }
        else if (line == "[cursor]")
        {
            current = Table::Cursor;
        }
        else if (line == "[layer]")
        {
            current = Table::Layer;
        }
        else if (!line.empty() && line[0] != '#' && line[0] != '[')
        {
            const size_t equals = line.find('=');
            Control control = Control::A;

            if (equals != std::string::npos && controlFromName(lower(trim(line.substr(0, equals))), control))
            {
                parseTarget(line.substr(equals + 1), table(current)[controlIndex(control)]);
            }
        }
    }
}

void GamepadInput::loadConfig()
{
    setDefaults();
    std::ifstream file(GamepadConfigPath, std::ios::binary);

    if (!file)
    {
        std::ofstream out(GamepadConfigPath, std::ios::binary);

        if (out)
        {
            out << DefaultConfigText;
            std::cerr << "Gamepad: wrote the default " << GamepadConfigPath << '\n';
        }

        return;
    }

    // A file read replaces the defaults section by section: a section in the file holds all of its controls.
    std::string line;
    std::string section;
    std::array<bool, 3> sectionCleared = {};
    int lineNumber = 0;

    while (std::getline(file, line))
    {
        ++lineNumber;

        if (lineNumber == 1 && line.size() >= 3 && static_cast<unsigned char>(line[0]) == 0xEF
            && static_cast<unsigned char>(line[1]) == 0xBB && static_cast<unsigned char>(line[2]) == 0xBF)
        {
            line.erase(0, 3);
        }

        const size_t comment = line.find_first_of("#;");

        if (comment != std::string::npos)
        {
            line.erase(comment);
        }

        line = trim(line);

        if (line.empty())
        {
            continue;
        }

        if (line.front() == '[' && line.back() == ']')
        {
            section = lower(trim(line.substr(1, line.size() - 2)));
            continue;
        }

        const size_t equals = line.find('=');

        if (equals == std::string::npos)
        {
            continue;
        }

        const std::string key = lower(trim(line.substr(0, equals)));
        const std::string value = trim(line.substr(equals + 1));

        if (section == "options")
        {
            const auto number = [&value](float &out, float minimum, float maximum)
            {
                char *pEnd = nullptr;
                const float parsed = std::strtof(value.c_str(), &pEnd);

                if (pEnd != value.c_str())
                {
                    out = std::clamp(parsed, minimum, maximum);
                }
            };

            if (key == "enabled")
            {
                const std::string flag = lower(value);
                m_enabled = !(flag == "off" || flag == "false" || flag == "0" || flag == "no");
            }
            else if (key == "layer_button")
            {
                Control control = Control::Back;
                m_layerEnabled = controlFromName(lower(value), control);
                m_layerButton = control;
            }
            else if (key == "deadzone")
            {
                number(m_stickDeadzone, 0.0f, 0.9f);
            }
            else if (key == "move_threshold")
            {
                number(m_moveThreshold, 0.1f, 0.95f);
            }
            else if (key == "trigger_threshold")
            {
                number(m_triggerThreshold, 0.05f, 0.95f);
            }
            else if (key == "look_speed")
            {
                number(m_lookSpeed, 0.0f, 20000.0f);
            }
            else if (key == "cursor_speed")
            {
                number(m_cursorSpeed, 0.05f, 10.0f);
            }
            else if (key == "slow_factor")
            {
                number(m_slowFactor, 0.05f, 1.0f);
            }

            continue;
        }

        Table which = Table::Play;

        if (section == "play")
        {
            which = Table::Play;
        }
        else if (section == "cursor")
        {
            which = Table::Cursor;
        }
        else if (section == "layer")
        {
            which = Table::Layer;
        }
        else
        {
            continue;
        }

        if (!sectionCleared[static_cast<size_t>(which)])
        {
            table(which) = {};
            sectionCleared[static_cast<size_t>(which)] = true;
        }

        Control control = Control::A;

        if (!controlFromName(key, control))
        {
            std::cerr << "Gamepad: " << GamepadConfigPath << ':' << lineNumber << ": unknown control '" << key
                      << "'\n";
            continue;
        }

        Target target;

        if (!parseTarget(value, target))
        {
            std::cerr << "Gamepad: " << GamepadConfigPath << ':' << lineNumber << ": unknown target '" << value
                      << "'\n";
            continue;
        }

        table(which)[controlIndex(control)] = target;
    }
}

void GamepadInput::ensureInitialized()
{
    if (m_initialized)
    {
        return;
    }

    m_initialized = true;
    loadConfig();

    if (!m_enabled)
    {
        std::cerr << "Gamepad: off in " << GamepadConfigPath << '\n';
        return;
    }

    if (!SDL_InitSubSystem(SDL_INIT_GAMEPAD))
    {
        std::cerr << "Gamepad: SDL_InitSubSystem(SDL_INIT_GAMEPAD) failed: " << SDL_GetError() << '\n';
        m_enabled = false;
        return;
    }

    int count = 0;
    SDL_JoystickID *pIds = SDL_GetGamepads(&count);

    if (pIds != nullptr)
    {
        for (int index = 0; index < count; ++index)
        {
            openGamepad(pIds[index]);
        }

        SDL_free(pIds);
    }
}

void GamepadInput::openGamepad(SDL_JoystickID id)
{
    for (const OpenGamepad &open : m_gamepads)
    {
        if (open.id == id)
        {
            return;
        }
    }

    SDL_Gamepad *pGamepad = SDL_OpenGamepad(id);

    if (pGamepad == nullptr)
    {
        std::cerr << "Gamepad: cannot open gamepad " << id << ": " << SDL_GetError() << '\n';
        return;
    }

    const char *pName = SDL_GetGamepadName(pGamepad);
    std::cerr << "Gamepad: connected " << (pName != nullptr ? pName : "(unnamed)") << '\n';
    m_gamepads.push_back({id, pGamepad});
}

void GamepadInput::closeGamepad(SDL_JoystickID id)
{
    for (auto it = m_gamepads.begin(); it != m_gamepads.end(); ++it)
    {
        if (it->id == id)
        {
            SDL_CloseGamepad(it->pGamepad);
            m_gamepads.erase(it);
            std::cerr << "Gamepad: disconnected\n";
            break;
        }
    }

    if (m_gamepads.empty())
    {
        releaseAll();
    }
}

void GamepadInput::releaseAll()
{
    for (size_t index = 0; index < ControlCount; ++index)
    {
        ControlState &state = m_controls[index];

        if (state.down || state.releaseDeferred)
        {
            apply(state.resolved, false);
        }

        state = {};
    }
}

void GamepadInput::handleSdlEvent(const SDL_Event &event)
{
    if ((event.type == SDL_EVENT_KEY_DOWN || event.type == SDL_EVENT_KEY_UP) && event.key.which == GamepadKeyboardId
        && event.key.scancode > SDL_SCANCODE_UNKNOWN && event.key.scancode < SDL_SCANCODE_COUNT)
    {
        const SDL_Scancode scancode = event.key.scancode;

        if (event.type == SDL_EVENT_KEY_DOWN)
        {
            m_keyEventDown[scancode] = true;
            m_keyEventDownThisFrame[scancode] = true;
            m_keyEventClearAtEnd[scancode] = false;
        }
        else if (m_keyEventDownThisFrame[scancode])
        {
            // Pressed and released within the frame: the frame still sees it held, then it lets go.
            m_keyEventClearAtEnd[scancode] = true;
        }
        else
        {
            m_keyEventDown[scancode] = false;
        }
    }

    if (!m_initialized || !m_enabled)
    {
        return;
    }

    switch (event.type)
    {
        case SDL_EVENT_GAMEPAD_ADDED:
            openGamepad(event.gdevice.which);
            break;

        case SDL_EVENT_GAMEPAD_REMOVED:
            closeGamepad(event.gdevice.which);
            break;

        case SDL_EVENT_GAMEPAD_BUTTON_DOWN:
        case SDL_EVENT_GAMEPAD_BUTTON_UP:
        {
            Control control = Control::A;

            if (buttonControl(event.gbutton.button, control))
            {
                setControl(control, event.gbutton.down);
            }

            break;
        }

        case SDL_EVENT_GAMEPAD_AXIS_MOTION:
        {
            const float value = static_cast<float>(event.gaxis.value) * AxisScale;

            switch (static_cast<SDL_GamepadAxis>(event.gaxis.axis))
            {
                case SDL_GAMEPAD_AXIS_LEFT_TRIGGER:
                    updateAnalogControl(Control::LeftTrigger, value);
                    break;
                case SDL_GAMEPAD_AXIS_RIGHT_TRIGGER:
                    updateAnalogControl(Control::RightTrigger, value);
                    break;
                case SDL_GAMEPAD_AXIS_LEFTX:
                    updateAnalogControl(Control::LeftStickLeft, -value);
                    updateAnalogControl(Control::LeftStickRight, value);
                    break;
                case SDL_GAMEPAD_AXIS_LEFTY:
                    updateAnalogControl(Control::LeftStickUp, -value);
                    updateAnalogControl(Control::LeftStickDown, value);
                    break;
                default:
                    break;
            }

            break;
        }

        default:
            break;
    }
}

void GamepadInput::updateAnalogControl(Control control, float value)
{
    const bool trigger = control == Control::LeftTrigger || control == Control::RightTrigger;
    const float threshold = trigger ? m_triggerThreshold : m_moveThreshold;
    const bool down = m_controls[controlIndex(control)].down;
    setControl(control, down ? value > threshold * AnalogReleaseRatio : value > threshold);
}

bool GamepadInput::polledControlDown(Control control) const
{
    const auto axis = [this](SDL_GamepadAxis which)
    {
        float strongest = 0.0f;

        for (const OpenGamepad &open : m_gamepads)
        {
            const float value = static_cast<float>(SDL_GetGamepadAxis(open.pGamepad, which)) * AxisScale;

            if (std::fabs(value) > std::fabs(strongest))
            {
                strongest = value;
            }
        }

        return strongest;
    };
    const auto button = [this](SDL_GamepadButton which)
    {
        return std::any_of(m_gamepads.begin(), m_gamepads.end(),
            [which](const OpenGamepad &open) { return SDL_GetGamepadButton(open.pGamepad, which); });
    };
    const bool down = m_controls[controlIndex(control)].down;
    const auto analog = [down](float value, float threshold)
    {
        return down ? value > threshold * AnalogReleaseRatio : value > threshold;
    };

    switch (control)
    {
        case Control::A: return button(SDL_GAMEPAD_BUTTON_SOUTH);
        case Control::B: return button(SDL_GAMEPAD_BUTTON_EAST);
        case Control::X: return button(SDL_GAMEPAD_BUTTON_WEST);
        case Control::Y: return button(SDL_GAMEPAD_BUTTON_NORTH);
        case Control::LeftShoulder: return button(SDL_GAMEPAD_BUTTON_LEFT_SHOULDER);
        case Control::RightShoulder: return button(SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER);
        case Control::Back: return button(SDL_GAMEPAD_BUTTON_BACK);
        case Control::Start: return button(SDL_GAMEPAD_BUTTON_START);
        case Control::LeftStickClick: return button(SDL_GAMEPAD_BUTTON_LEFT_STICK);
        case Control::RightStickClick: return button(SDL_GAMEPAD_BUTTON_RIGHT_STICK);
        case Control::DpadUp: return button(SDL_GAMEPAD_BUTTON_DPAD_UP);
        case Control::DpadDown: return button(SDL_GAMEPAD_BUTTON_DPAD_DOWN);
        case Control::DpadLeft: return button(SDL_GAMEPAD_BUTTON_DPAD_LEFT);
        case Control::DpadRight: return button(SDL_GAMEPAD_BUTTON_DPAD_RIGHT);
        case Control::LeftTrigger: return analog(axis(SDL_GAMEPAD_AXIS_LEFT_TRIGGER), m_triggerThreshold);
        case Control::RightTrigger: return analog(axis(SDL_GAMEPAD_AXIS_RIGHT_TRIGGER), m_triggerThreshold);
        case Control::LeftStickUp: return analog(-axis(SDL_GAMEPAD_AXIS_LEFTY), m_moveThreshold);
        case Control::LeftStickDown: return analog(axis(SDL_GAMEPAD_AXIS_LEFTY), m_moveThreshold);
        case Control::LeftStickLeft: return analog(-axis(SDL_GAMEPAD_AXIS_LEFTX), m_moveThreshold);
        case Control::LeftStickRight: return analog(axis(SDL_GAMEPAD_AXIS_LEFTX), m_moveThreshold);
        default: return false;
    }
}

SDL_Window *GamepadInput::focusWindow()
{
    SDL_Window *pWindow = SDL_GetKeyboardFocus();
    return pWindow != nullptr ? pWindow : SDL_GetMouseFocus();
}

bool GamepadInput::cursorModeNow()
{
    SDL_Window *pWindow = focusWindow();
    return pWindow == nullptr || !SDL_GetWindowRelativeMouseMode(pWindow);
}

GamepadInput::Resolved GamepadInput::resolveTarget(const Target &target) const
{
    Resolved resolved;

    switch (target.kind)
    {
        case TargetKind::Action:
        {
            // The action's own PC binding, as the settings have it now.
            const InputBinding &binding = m_bindings[keyboardActionIndex(target.action)];

            if (binding.kind == InputBindingKind::Keyboard && binding.scancode > SDL_SCANCODE_UNKNOWN
                && binding.scancode < SDL_SCANCODE_COUNT)
            {
                resolved.kind = TargetKind::Key;
                resolved.scancode = binding.scancode;
            }
            else if (binding.kind == InputBindingKind::MouseButton)
            {
                resolved.kind = binding.mouseButton == SDL_BUTTON_LEFT ? TargetKind::MouseLeft
                    : binding.mouseButton == SDL_BUTTON_RIGHT          ? TargetKind::MouseRight
                    : binding.mouseButton == SDL_BUTTON_MIDDLE         ? TargetKind::MouseMiddle
                                                                       : TargetKind::None;
            }
            else if (binding.kind == InputBindingKind::MouseWheelUp)
            {
                resolved.kind = TargetKind::WheelUp;
            }
            else if (binding.kind == InputBindingKind::MouseWheelDown)
            {
                resolved.kind = TargetKind::WheelDown;
            }

            break;
        }

        case TargetKind::Key:
            resolved.kind = TargetKind::Key;
            resolved.scancode = target.scancode;
            break;

        default:
            resolved.kind = target.kind;
            break;
    }

    return resolved;
}

GamepadInput::Resolved GamepadInput::resolve(Control control) const
{
    const size_t index = controlIndex(control);

    if (m_layerEnabled && control != m_layerButton && m_controls[controlIndex(m_layerButton)].down
        && m_layerTargets[index].kind != TargetKind::None)
    {
        return resolveTarget(m_layerTargets[index]);
    }

    if (cursorModeNow() && (control == Control::DpadUp || control == Control::DpadDown || control == Control::DpadLeft
                               || control == Control::DpadRight))
    {
        // With a free cursor the screens take the D-pad themselves (it snaps the cursor to buttons and options).
        return {};
    }

    if (cursorModeNow() && m_cursorTargets[index].kind != TargetKind::None)
    {
        return resolveTarget(m_cursorTargets[index]);
    }

    return resolveTarget(m_playTargets[index]);
}

void GamepadInput::pushKeyEvent(SDL_Scancode scancode, bool down) const
{
    SDL_Event event;
    std::memset(&event, 0, sizeof(event));
    event.type = down ? SDL_EVENT_KEY_DOWN : SDL_EVENT_KEY_UP;
    event.key.timestamp = SDL_GetTicksNS();
    SDL_Window *pWindow = focusWindow();
    event.key.windowID = pWindow != nullptr ? SDL_GetWindowID(pWindow) : 0;
    event.key.which = GamepadKeyboardId;
    event.key.scancode = scancode;
    event.key.key = SDL_GetKeyFromScancode(scancode, SDL_KMOD_NONE, false);
    event.key.mod = SDL_GetModState();
    event.key.down = down;
    event.key.repeat = false;
    SDL_PushEvent(&event);
}

void GamepadInput::pushWheelEvent(float delta) const
{
    SDL_Event event;
    std::memset(&event, 0, sizeof(event));
    event.type = SDL_EVENT_MOUSE_WHEEL;
    event.wheel.timestamp = SDL_GetTicksNS();
    SDL_Window *pWindow = focusWindow();
    event.wheel.windowID = pWindow != nullptr ? SDL_GetWindowID(pWindow) : 0;
    event.wheel.y = delta;
    event.wheel.direction = SDL_MOUSEWHEEL_NORMAL;
    float x = 0.0f;
    float y = 0.0f;
    SDL_GetMouseState(&x, &y);
    event.wheel.mouse_x = x;
    event.wheel.mouse_y = y;
    SDL_PushEvent(&event);
}

void GamepadInput::apply(const Resolved &resolved, bool down)
{
    const auto count = [down](uint8_t &held) -> bool
    {
        // True when the held count crossed between 0 and 1.
        if (down)
        {
            return held++ == 0;
        }

        if (held == 0)
        {
            return false;
        }

        return --held == 0;
    };

    switch (resolved.kind)
    {
        case TargetKind::Key:
            if (count(m_keyHeldCounts[resolved.scancode]))
            {
                // The event reaches whatever reads key events (prompts, the chat line, menus' key capture) and counts
                // the press in the frame; keyHeld() gives the polled state.
                pushKeyEvent(resolved.scancode, down);
            }
            break;

        case TargetKind::MouseLeft:
            count(m_mouseHeldCounts[0]);
            break;

        case TargetKind::MouseMiddle:
            count(m_mouseHeldCounts[1]);
            break;

        case TargetKind::MouseRight:
            count(m_mouseHeldCounts[2]);
            break;

        case TargetKind::WheelUp:
            if (down)
            {
                pushWheelEvent(1.0f);
            }
            break;

        case TargetKind::WheelDown:
            if (down)
            {
                pushWheelEvent(-1.0f);
            }
            break;

        default:
            break;
    }
}

void GamepadInput::press(Control control, const Resolved &resolved)
{
    ControlState &state = m_controls[controlIndex(control)];
    state.resolved = resolved;
    state.pressedThisFrame = true;
    state.repeatAtNanoseconds = SDL_GetTicksNS() + WheelRepeatDelayNanoseconds;
    apply(resolved, true);
}

void GamepadInput::setControl(Control control, bool down)
{
    ControlState &state = m_controls[controlIndex(control)];

    if (state.down == down)
    {
        return;
    }

    const bool isLayerButton = m_layerEnabled && control == m_layerButton;

    if (down)
    {
        state.down = true;

        if (state.releaseDeferred)
        {
            // Pressed again before the frame saw the last release: it simply stays held.
            state.releaseDeferred = false;
            return;
        }

        if (isLayerButton)
        {
            state.layerPending = true;
            state.resolved = {};
            return;
        }

        m_controls[controlIndex(m_layerButton)].layerPending = false;
        press(control, resolve(control));
        return;
    }

    state.down = false;

    if (isLayerButton && state.layerPending)
    {
        // A tap of the layer button alone: its own [cursor]/[play] entry, held for one frame.
        state.layerPending = false;
        const size_t index = controlIndex(control);
        const Target &target = cursorModeNow() && m_cursorTargets[index].kind != TargetKind::None
            ? m_cursorTargets[index]
            : m_playTargets[index];
        press(control, resolveTarget(target));
        state.releaseDeferred = true;
        return;
    }

    if (state.pressedThisFrame)
    {
        state.releaseDeferred = true;
        return;
    }

    apply(state.resolved, false);
    state.resolved = {};
}

void GamepadInput::endFrame()
{
    for (size_t scancode = 0; scancode < m_keyEventDown.size(); ++scancode)
    {
        m_keyEventDownThisFrame[scancode] = false;

        if (m_keyEventClearAtEnd[scancode])
        {
            m_keyEventClearAtEnd[scancode] = false;
            m_keyEventDown[scancode] = false;
        }
    }

    for (ControlState &state : m_controls)
    {
        state.pressedThisFrame = false;

        if (state.releaseDeferred)
        {
            state.releaseDeferred = false;
            apply(state.resolved, false);
            state.resolved = {};
        }
    }
}

bool GamepadInput::slowCursorHeld() const
{
    return std::any_of(m_controls.begin(), m_controls.end(),
        [](const ControlState &state) { return state.down && state.resolved.kind == TargetKind::SlowCursor; });
}

void GamepadInput::beginFrame(const std::array<InputBinding, KeyboardActionCount> &bindings,
    float &pendingRelativeMouseX,
    float &pendingRelativeMouseY)
{
    ensureInitialized();
    m_bindings = bindings;
    const uint64_t now = SDL_GetTicksNS();
    const float deltaSeconds = m_lastFrameNanoseconds == 0
        ? 0.0f
        : std::min(0.1f, static_cast<float>(static_cast<double>(now - m_lastFrameNanoseconds) * 1.0e-9));
    m_lastFrameNanoseconds = now;

    if (!m_enabled || m_gamepads.empty())
    {
        return;
    }

    // Events can be lost to whoever took them first (an open input prompt): the polled state settles every control.
    for (size_t index = 0; index < ControlCount; ++index)
    {
        const Control control = static_cast<Control>(index);
        setControl(control, polledControlDown(control));
    }

    // Held wheel controls scroll on, as a mouse wheel turned steadily.
    for (ControlState &state : m_controls)
    {
        if (state.down && (state.resolved.kind == TargetKind::WheelUp || state.resolved.kind == TargetKind::WheelDown)
            && now >= state.repeatAtNanoseconds)
        {
            pushWheelEvent(state.resolved.kind == TargetKind::WheelUp ? 1.0f : -1.0f);
            state.repeatAtNanoseconds = now + WheelRepeatNanoseconds;
        }
    }

    float stickX = 0.0f;
    float stickY = 0.0f;

    for (const OpenGamepad &open : m_gamepads)
    {
        const float x = static_cast<float>(SDL_GetGamepadAxis(open.pGamepad, SDL_GAMEPAD_AXIS_RIGHTX)) * AxisScale;
        const float y = static_cast<float>(SDL_GetGamepadAxis(open.pGamepad, SDL_GAMEPAD_AXIS_RIGHTY)) * AxisScale;

        if (x * x + y * y > stickX * stickX + stickY * stickY)
        {
            stickX = x;
            stickY = y;
        }
    }

    const float magnitude = std::min(1.0f, std::sqrt(stickX * stickX + stickY * stickY));

    if (magnitude <= m_stickDeadzone || deltaSeconds <= 0.0f)
    {
        m_cursorRemainderX = 0.0f;
        m_cursorRemainderY = 0.0f;
        return;
    }

    // A radial deadzone and a squared response: fine control near the centre, full speed at the rim.
    const float scaled = (magnitude - m_stickDeadzone) / (1.0f - m_stickDeadzone);
    const float response = scaled * scaled * (slowCursorHeld() ? m_slowFactor : 1.0f);
    const float directionX = stickX / magnitude;
    const float directionY = stickY / magnitude;
    SDL_Window *pWindow = focusWindow();

    if (pWindow == nullptr)
    {
        return;
    }

    if (SDL_GetWindowRelativeMouseMode(pWindow))
    {
        pendingRelativeMouseX += directionX * response * m_lookSpeed * deltaSeconds;
        pendingRelativeMouseY += directionY * response * m_lookSpeed * deltaSeconds;
        return;
    }

    int width = 0;
    int height = 0;
    SDL_GetWindowSize(pWindow, &width, &height);

    if (width <= 0 || height <= 0)
    {
        return;
    }

    float cursorX = static_cast<float>(width) * 0.5f;
    float cursorY = static_cast<float>(height) * 0.5f;

    if (SDL_GetMouseFocus() == pWindow)
    {
        SDL_GetMouseState(&cursorX, &cursorY);
    }

    const float speed = m_cursorSpeed * static_cast<float>(height) * response * deltaSeconds;
    m_cursorRemainderX += directionX * speed;
    m_cursorRemainderY += directionY * speed;
    const float stepX = std::trunc(m_cursorRemainderX);
    const float stepY = std::trunc(m_cursorRemainderY);
    m_cursorRemainderX -= stepX;
    m_cursorRemainderY -= stepY;

    if (stepX == 0.0f && stepY == 0.0f)
    {
        return;
    }

    SDL_WarpMouseInWindow(pWindow,
        std::clamp(cursorX + stepX, 0.0f, static_cast<float>(width - 1)),
        std::clamp(cursorY + stepY, 0.0f, static_cast<float>(height - 1)));
}

uint8_t GamepadInput::dpadPressedMask() const
{
    uint8_t mask = 0;
    mask |= m_controls[controlIndex(Control::DpadUp)].pressedThisFrame ? 1 : 0;
    mask |= m_controls[controlIndex(Control::DpadDown)].pressedThisFrame ? 2 : 0;
    mask |= m_controls[controlIndex(Control::DpadLeft)].pressedThisFrame ? 4 : 0;
    mask |= m_controls[controlIndex(Control::DpadRight)].pressedThisFrame ? 8 : 0;
    return mask;
}

bool GamepadInput::keyHeld(SDL_Scancode scancode) const
{
    // Held only once the press event has come back through the queue: the frame then sees the held state and the
    // press count together, as with a keyboard. Reporting it a frame earlier let a menu opened by the held edge see
    // the press count of the same Start a frame later and close again.
    return scancode > SDL_SCANCODE_UNKNOWN && scancode < SDL_SCANCODE_COUNT && m_keyEventDown[scancode]
        && (m_keyHeldCounts[scancode] != 0 || m_keyEventClearAtEnd[scancode]);
}

bool GamepadInput::mouseButtonHeld(size_t buttonIndex) const
{
    return buttonIndex < m_mouseHeldCounts.size() && m_mouseHeldCounts[buttonIndex] != 0;
}
} // namespace OpenYAMM::Game
