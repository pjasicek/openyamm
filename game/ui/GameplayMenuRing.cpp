#include "game/ui/GameplayMenuRing.h"

#include "engine/Localization.h"
#include "game/app/GameSettings.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/rules/GameRules.h"
#include "game/ui/GameplayHiveMind.h"
#include "game/ui/GameplayObsidianPainter.h"
#include "game/ui/GameplayPetHud.h"
#include "game/ui/GameplayUiSkin.h"


#include <algorithm>
#include <cmath>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using GameplayObsidianColors::abgr;
using GameplayObsidianColors::Gold;
using GameplayObsidianColors::Ivory;
using GameplayObsidianColors::Label;

constexpr char TextFont[] = "alegreya_semibold";

// The ring in its own layout units, centred on the screen and scaled to fit its shorter side: the entries' centres
// on a circle, each a round touch plate, the icon entries named under their plate; Close in the middle.
constexpr float RingRadius = 150.0f;
constexpr float ButtonSize = 78.0f;
constexpr float CloseSize = 58.0f;
constexpr float CaptionHeight = 12.0f;
constexpr float CaptionGap = 3.0f;
constexpr float InsideTextHeight = 14.0f;
constexpr float PageHalf = RingRadius + ButtonSize / 2 + CaptionGap + CaptionHeight + 4.0f;
constexpr float ScreenMargin = 12.0f;
// The share of the screen's shorter side the ring takes: the HUD's top and bottom edges stay clear.
constexpr float PageShare = 0.84f;
constexpr uint32_t Dim = abgr(0x000000, 0xa8);

enum class Command
{
    Books,
    QuickReference,
    Statistics,
    Rest,
    Options,
    QuickSave,
    QuickLoad,
    GameSpeed,
    Unstuck,
    // The hive mind, in a game that has one (GameplayHiveMind).
    HiveMind,
    // The pet orders' page (openPetOrders).
    PetDefend,
    PetStay,
    PetFollow,
    PetRecall
};

// The pet page's Close sits under the pets, smaller: the middle shows the pets.
constexpr float PetCloseSize = 40.0f;
constexpr float PetCloseOffset = 74.0f;

struct Entry
{
    Command command;
    // The plate's icon (the minimap studs' art), or empty for a text plate.
    const char *pIcon;
};

GameplayMenuRingState &state(GameplayScreenRuntime &context)
{
    return context.interactionState().menuRing;
}

// What the ring holds in this game: Unstuck only under rules that have it; on the pet page the four orders (Defend's
// entry shows the stance: Defend or Aggressive).
std::vector<Entry> entries(const GameplayScreenRuntime &context)
{
    if (context.interactionState().menuRing.petOrders)
    {
        const bool aggressive = GameplayPetHud::aggressiveStance(context.partyReadOnly());
        return {{Command::PetDefend, GameplayPetHud::orderGlyph(PetHud::DefendOrder, aggressive)},
            {Command::PetStay, "obsidian_pet_glyph_stay"}, {Command::PetFollow, "obsidian_pet_glyph_follow"},
            {Command::PetRecall, "obsidian_pet_glyph_recall"}};
    }

    std::vector<Entry> result = {{Command::Books, "obsidian_books"},
        {Command::QuickReference, "obsidian_party"},
        {Command::Statistics, "obsidian_statistics"},
        {Command::Rest, "obsidian_rest"},
        {Command::Options, "obsidian_options"},
        {Command::QuickSave, ""},
        {Command::QuickLoad, ""},
        {Command::GameSpeed, ""}};
    const Party *pParty = context.partyReadOnly();

    if (pParty != nullptr && pParty->rules().classes.hasUnstuck())
    {
        result.push_back({Command::Unstuck, ""});
    }

    if (GameplayHiveMind::available(context))
    {
        result.push_back({Command::HiveMind, ""});
    }

    return result;
}

std::string caption(Command command, bool aggressive)
{
    switch (command)
    {
        case Command::Books:
            return Engine::tr("Books");
        case Command::QuickReference:
            return Engine::tr("Quick Reference");
        case Command::Statistics:
            return Engine::tr("Statistics");
        case Command::Rest:
            return Engine::tr("Rest");
        case Command::Options:
            return Engine::tr("Options");
        case Command::QuickSave:
            return Engine::tr("Quick Save");
        case Command::QuickLoad:
            return Engine::tr("Quick Load");
        case Command::GameSpeed:
            return Engine::tr("Game Speed");
        case Command::Unstuck:
            return Engine::tr("Unstuck");
        case Command::HiveMind:
            return Engine::tr("Hive Mind");
        case Command::PetDefend:
        case Command::PetStay:
        case Command::PetFollow:
        case Command::PetRecall:
            return GameplayPetHud::orderName(size_t(command) - size_t(Command::PetDefend) + 1, aggressive);
    }

    return {};
}

// The ring's page: a square round the screen's middle in its layout units.
GameplayResolvedHudLayoutElement page(int width, int height)
{
    const float side = float(std::min(width, height));
    const float scale = std::max(0.1f, (side * PageShare - 2 * ScreenMargin) / (2 * PageHalf));
    const float pixels = 2 * PageHalf * scale;
    return {(float(width) - pixels) / 2, (float(height) - pixels) / 2, pixels, pixels, scale};
}

// An entry's plate in page units: clockwise from the top; the pet page's on the diagonals.
GameplayObsidianRect plateRect(size_t index, size_t count, bool petOrders)
{
    const float degrees = petOrders && index < PetHud::RingAngles.size() ? PetHud::RingAngles[index]
        : -90.0f + 360.0f * float(index) / float(std::max<size_t>(1, count));
    const float angle = degrees * 3.14159265f / 180.0f;
    return {PageHalf + std::cos(angle) * RingRadius - ButtonSize / 2,
        PageHalf + std::sin(angle) * RingRadius - ButtonSize / 2, ButtonSize, ButtonSize};
}

GameplayObsidianRect closeRect(bool petOrders)
{
    if (petOrders)
    {
        return {PageHalf - PetCloseSize / 2, PageHalf + PetCloseOffset - PetCloseSize / 2, PetCloseSize,
            PetCloseSize};
    }

    return {PageHalf - CloseSize / 2, PageHalf - CloseSize / 2, CloseSize, CloseSize};
}

// A round plate holds a point within its circle.
bool insideCircle(const GameplayObsidianRect &plate, float x, float y)
{
    const float dx = x - (plate.x + plate.width / 2);
    const float dy = y - (plate.y + plate.height / 2);
    const float radius = plate.width / 2;
    return dx * dx + dy * dy <= radius * radius;
}

std::optional<size_t> entryAt(const GameplayResolvedHudLayoutElement &frame, size_t count, bool petOrders, float x,
    float y)
{
    const float unitX = (x - frame.x) / frame.scale;
    const float unitY = (y - frame.y) / frame.scale;

    for (size_t index = 0; index < count; ++index)
    {
        if (insideCircle(plateRect(index, count, petOrders), unitX, unitY))
        {
            return index;
        }
    }

    return std::nullopt;
}

GameplayResolvedHudLayoutElement onScreen(const GameplayResolvedHudLayoutElement &frame,
    const GameplayObsidianRect &unit)
{
    return {frame.x + unit.x * frame.scale, frame.y + unit.y * frame.scale, unit.width * frame.scale,
        unit.height * frame.scale, frame.scale};
}

void act(GameplayScreenRuntime &context, Command command)
{
    // Game Speed steps through the speeds and stays open, so the next tap goes on.
    if (command == Command::GameSpeed)
    {
        context.interactionState().pulsedAction = KeyboardAction::CycleSpeed;
        return;
    }

    GameplayMenuRing::close(context);

    switch (command)
    {
        case Command::Books:
            context.openJournalOverlay();
            break;
        case Command::QuickReference:
            context.openQuickReferenceOverlay();
            break;
        case Command::Statistics:
            context.openQuickReferenceOverlay(GameplayUiController::QuickReferencePage::Statistics);
            break;
        case Command::Rest:
            context.openRestOverlay();
            break;
        case Command::Options:
            context.openMenuOverlay();
            break;
        case Command::QuickSave:
            context.interactionState().pulsedAction = KeyboardAction::QuickSave;
            break;
        case Command::QuickLoad:
            context.interactionState().pulsedAction = KeyboardAction::QuickLoad;
            break;
        case Command::Unstuck:
            context.interactionState().pulsedAction = KeyboardAction::Unstuck;
            break;
        case Command::HiveMind:
            GameplayHiveMind::toggle(context);
            break;
        case Command::PetDefend:
        case Command::PetStay:
        case Command::PetFollow:
        case Command::PetRecall:
            GameplayPetHud::issueOrder(context, size_t(command) - size_t(Command::PetDefend) + 1);
            break;
        case Command::GameSpeed:
            break;
    }
}
}

bool GameplayMenuRing::isOpen(const GameplayScreenRuntime &context)
{
    return context.interactionState().menuRing.open;
}

void GameplayMenuRing::open(GameplayScreenRuntime &context)
{
    GameplayMenuRingState &ring = state(context);
    ring.open = true;
    ring.petOrders = false;
    ring.pressed.reset();
    ring.pressActive = false;
    ring.pressEntry.reset();
    // The tap that opened it is let go before the ring sees a press.
    ring.pointerLatch = true;
}

void GameplayMenuRing::openPetOrders(GameplayScreenRuntime &context)
{
    open(context);
    state(context).petOrders = true;
}

void GameplayMenuRing::close(GameplayScreenRuntime &context)
{
    GameplayMenuRingState &ring = state(context);
    ring.open = false;
    ring.petOrders = false;
    ring.pressed.reset();
    ring.pressActive = false;
    ring.pressEntry.reset();
}

void GameplayMenuRing::handleInput(GameplayScreenRuntime &context, const GameplayInputFrame &input, int width,
    int height)
{
    GameplayMenuRingState &ring = state(context);

    if (!ring.open || width <= 0 || height <= 0)
    {
        return;
    }

    if (ring.pointerLatch)
    {
        ring.pointerLatch = input.leftMouseButton.held;
        return;
    }

    const std::vector<Entry> shown = entries(context);
    const GameplayResolvedHudLayoutElement frame = page(width, height);
    const std::optional<size_t> under = entryAt(frame, shown.size(), ring.petOrders, input.pointerX, input.pointerY);

    // A pad's D-pad steps among the plates and Close.
    for (size_t index = 0; index < shown.size(); ++index)
    {
        const GameplayResolvedHudLayoutElement plate =
            onScreen(frame, plateRect(index, shown.size(), ring.petOrders));
        input.addGamepadTarget(plate.x, plate.y, plate.width, plate.height);
    }

    const GameplayResolvedHudLayoutElement closePlate = onScreen(frame, closeRect(ring.petOrders));
    input.addGamepadTarget(closePlate.x, closePlate.y, closePlate.width, closePlate.height);

    // As every button: a press marks its entry, the release over the same entry acts (slide off to cancel).
    if (input.leftMouseButton.pressed)
    {
        ring.pressActive = true;
        ring.pressEntry = under;
    }

    ring.pressed = ring.pressActive && input.leftMouseButton.held && under && under == ring.pressEntry
        ? under : std::nullopt;

    if (!input.leftMouseButton.released || !ring.pressActive)
    {
        return;
    }

    ring.pressActive = false;
    ring.pressed.reset();

    if (ring.pressEntry && under == ring.pressEntry)
    {
        act(context, shown[*under].command);
    }
    else if (!ring.pressEntry && !under)
    {
        // Close in the middle, or a tap anywhere off the entries.
        close(context);
    }
}

void GameplayMenuRing::render(GameplayScreenRuntime &context, int width, int height)
{
    const GameplayMenuRingState &ring = state(context);

    if (!ring.open || width <= 0 || height <= 0)
    {
        return;
    }

    const GameplayObsidianPainter screen(context, {0, 0, float(width), float(height), 1.0f});
    screen.fill({0, 0, float(width), float(height)}, Dim);

    const GameplayResolvedHudLayoutElement frame = page(width, height);
    const GameplayObsidianPainter painter(context, frame);
    const std::vector<Entry> shown = entries(context);

    const Party *pParty = context.partyReadOnly();

    for (size_t index = 0; index < shown.size(); ++index)
    {
        const Entry &entry = shown[index];
        const GameplayObsidianRect plate = plateRect(index, shown.size(), ring.petOrders);
        const bool pressed = ring.pressed == index;
        // The pet page lights the mode's plate gold.
        const size_t order = size_t(entry.command) - size_t(Command::PetDefend) + 1;
        const bool lit = ring.petOrders && pParty != nullptr && GameplayPetHud::orderLit(*pParty, order);

        if (lit && !pressed)
        {
            const GameplayResolvedHudLayoutElement onPage = onScreen(frame, plate);
            GameplayPetHud::renderLitHalo(context, {onPage.x, onPage.y, onPage.width, onPage.height});
        }

        GameplayUiSkin::renderTexture(context, pressed ? "obsidian_touch_pressed"
                : lit ? "obsidian_touch_active" : "obsidian_touch_normal",
            onScreen(frame, plate));
        const float centreX = plate.x + plate.width / 2;
        const float centreY = plate.y + plate.height / 2 + (pressed ? 1.0f : 0.0f);
        const std::string name = caption(entry.command, GameplayPetHud::aggressiveStance(pParty));

        if (entry.pIcon[0] != '\0')
        {
            const float inset = plate.width * (ring.petOrders ? 0.18f : 0.17f);
            GameplayUiSkin::renderTexture(context, entry.pIcon,
                onScreen(frame, {plate.x + inset, plate.y + inset + (pressed ? 1.0f : 0.0f), plate.width - 2 * inset,
                    plate.height - 2 * inset}));

            // Recall's cooldown on its plate.
            if (entry.command == Command::PetRecall && pParty != nullptr && pParty->petRecallCooldownSeconds() > 0)
            {
                const float left = pParty->petRecallCooldownSeconds();
                const float total = pParty->summonerPetTable() != nullptr
                    ? pParty->summonerPetTable()->recallCooldownSeconds : left;
                const GameplayResolvedHudLayoutElement onPlate = onScreen(frame, plate);
                GameplayPetHud::renderCooldownSweep(context, onPlate.x + onPlate.width / 2,
                    onPlate.y + onPlate.height / 2, onPlate.width * 0.42f,
                    PetHud::cooldownShare(left, std::max(total, left)), left, frame.scale);
            }

            painter.text(TextFont, CaptionHeight, lit ? Gold : Label, name, centreX,
                plate.y + plate.height + CaptionGap, 1);
            continue;
        }

        // A text plate: its name inside, Game Speed with the speed now under it.
        const std::vector<std::string> lines = painter.wrapped(TextFont, InsideTextHeight, name, plate.width * 0.78f);
        const bool speed = entry.command == Command::GameSpeed;
        const size_t lineCount = lines.size() + (speed ? 1 : 0);
        float y = centreY - float(lineCount) * InsideTextHeight * 0.55f;

        for (const std::string &line : lines)
        {
            painter.text(TextFont, InsideTextHeight, Ivory, line, centreX, y, 1);
            y += InsideTextHeight * 1.1f;
        }

        if (speed)
        {
            painter.text(TextFont, InsideTextHeight, Gold, (ring.gameSpeed > 1.0f ? fastModeSpeedValue(ring.gameSpeed) : std::string("1")) + "x", centreX, y, 1);
        }
    }

    const GameplayObsidianRect close = closeRect(ring.petOrders);
    GameplayUiSkin::renderTexture(context, "obsidian_touch_normal", onScreen(frame, close));
    const float closeText = ring.petOrders ? InsideTextHeight * 0.8f : InsideTextHeight;
    painter.text(TextFont, closeText, Ivory, Engine::tr("Close"), close.x + close.width / 2,
        close.y + close.height / 2 - closeText * 0.55f, 1);

    if (!ring.petOrders || pParty == nullptr)
    {
        return;
    }

    // The party's pets in the middle (the orders go to all of them), and the caption under them.
    std::vector<GameplayPetHud::PetView> pets;

    for (size_t member = 0; member < pParty->members().size(); ++member)
    {
        for (GameplayPetHud::PetView &pet : GameplayPetHud::memberPets(context, member, true))
        {
            if (!pet.dead)
            {
                pets.push_back(std::move(pet));
            }
        }
    }

    const bool many = pets.size() > 2;
    const float step = many ? std::min(52.0f, 2 * (RingRadius - ButtonSize / 2 - 30.0f) / float(pets.size())) : 74.0f;
    const float diameter = many ? std::min(44.0f, step * 0.85f) : 62.0f;

    for (size_t index = 0; index < pets.size(); ++index)
    {
        const float offset = (float(index) - float(pets.size() - 1) / 2) * step;
        const GameplayResolvedHudLayoutElement face = onScreen(frame, {PageHalf + offset - diameter / 2,
            PageHalf - 8 - diameter / 2, diameter, diameter});
        GameplayPetHud::renderPetFace(context, pets[index], {face.x, face.y, face.width, face.height}, 1.4f,
            many ? 3.2f : 4.0f, frame.scale);
    }

    painter.text(TextFont, 11.0f, Label, Engine::tr("Orders go to all the party's pets"), PageHalf,
        PageHalf + (many ? 32.0f : 44.0f) - 6.0f, 1);
}
}
