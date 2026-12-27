#include "game/ui/GameplayMapProgressBar.h"
#include "engine/Localization.h"

#include "game/app/KeyboardBindings.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/ui/GameplayHudCommon.h"
#include "game/ui/GameplayUiRuntime.h"
#include "game/ui/TouchHudLayout.h"

#include <SDL3/SDL.h>

#include <algorithm>
#include <limits>
#include <array>
#include <cmath>
#include <cstdio>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// The study's colours (maw_map_progress_20261025 index.html), as RGB.
struct Stop
{
    float at = 0;
    uint32_t rgb = 0;
};

using Gradient = std::array<Stop, 4>;

constexpr Gradient Violet = {{{0.0f, 0xd9c0ff}, {0.35f, 0x9b6cec}, {0.75f, 0x6a3fc0}, {1.0f, 0x3b2175}}};
constexpr Gradient GoldFill = {{{0.0f, 0xfff0bf}, {0.35f, 0xe6bf6a}, {0.75f, 0xb98a35}, {1.0f, 0x6e4f18}}};
constexpr Gradient Dimension = {{{0.0f, 0xbff4ee}, {0.35f, 0x7f8ff0}, {0.75f, 0x5a3fc4}, {1.0f, 0x2a1f6e}}};
constexpr uint32_t ChannelTrack = 0x050a0a;
constexpr uint32_t TabFill = 0x0b1413;
constexpr uint32_t RimLight = 0xe0c890;
constexpr uint32_t RimMid = 0xa8925f;
constexpr uint32_t Ivory = 0xefe0bc;
constexpr uint32_t GoldText = 0xf2d27a;
constexpr uint32_t DimensionText = 0xbff4ee;
constexpr uint32_t RevivalRed = 0xe0604f;
constexpr uint32_t Black = 0x000000;

constexpr char TabFont[] = "alegreya_semibold";

// The tab geometry in HUD units, from the study at scale 1.875: the right tab ends 52 px right of the channel, rises
// from the frame's top edge (2 px above the channel) to 25 px above the channel, 17 px text (the font's 24-unit line
// holds leading, so its line is 21 px) with 11 px padding.
constexpr float TabOverhang = 27.733333f;
constexpr float TabTop = 13.333333f;
constexpr float TabBottom = 1.066667f;
constexpr float TabTextHeight = 11.2f;
constexpr float TabPadding = 5.866667f;
constexpr float TabRim = 0.75f;
// A solo HUD's tab under the channel: the gap clears the unit frame's bottom border.
constexpr float SoloTabGap = 3.6f;

constexpr uint32_t abgr(uint32_t rgb, uint32_t alpha = 0xff)
{
    return alpha << 24 | (rgb & 0xffu) << 16 | (rgb & 0xff00u) | (rgb >> 16 & 0xffu);
}

uint32_t sample(const Gradient &gradient, float t)
{
    size_t index = 1;

    while (index + 1 < gradient.size() && t > gradient[index].at)
    {
        ++index;
    }

    const Stop &from = gradient[index - 1];
    const Stop &to = gradient[index];
    const float mix = std::clamp((t - from.at) / std::max(0.0001f, to.at - from.at), 0.0f, 1.0f);
    uint32_t rgb = 0;

    for (int shift : {0, 8, 16})
    {
        const float a = float(from.rgb >> shift & 0xffu);
        const float b = float(to.rgb >> shift & 0xffu);
        rgb |= uint32_t(std::lround(a + (b - a) * mix)) << shift;
    }

    return rgb;
}

struct Rect
{
    float x = 0;
    float y = 0;
    float width = 0;
    float height = 0;

    bool contains(float pointX, float pointY) const
    {
        return pointX >= x && pointX < x + width && pointY >= y && pointY < y + height;
    }
};

struct Tab
{
    Rect box;
    std::string text;
    uint32_t colour = Ivory;
    // Hangs under the channel (a solo HUD) with a rim all round, instead of rising from the frame open at the bottom.
    bool hanging = false;
};

struct Layout
{
    Rect channel;
    float unit = 1;
    std::optional<Tab> right;
    std::optional<Tab> left;
    // The tab is a button only: no channel is drawn.
    bool tabOnly = false;
};

float fontScale(GameplayScreenRuntime &context, float height)
{
    const float wanted = height / float(std::max(1, context.hudFontHeight(TabFont)));
    return wanted >= 1.0f ? GameplayHudCommon::snappedHudFontScale(wanted) : std::max(0.5f, wanted);
}

float textWidth(GameplayScreenRuntime &context, float height, const std::string &text)
{
    return context.measureHudTextWidth(TabFont, text) * fontScale(context, height);
}

// A tab of the texts that fits between `edge` and `limit`, the first that fits; `fromRight` ends it at `edge`.
std::optional<Tab> fitTab(GameplayScreenRuntime &context, const Layout &layout, float edge, float limit,
    bool fromRight, const std::vector<std::string> &texts, uint32_t colour)
{
    const float u = layout.unit;
    const float room = fromRight ? edge - limit : limit - edge;

    for (const std::string &text : texts)
    {
        const float width = std::ceil(textWidth(context, TabTextHeight * u, text) + 2 * TabPadding * u);

        if (width <= room)
        {
            Tab tab;
            tab.box = {fromRight ? edge - width : edge, layout.channel.y - TabTop * u, width,
                (TabTop - TabBottom) * u};
            tab.text = text;
            tab.colour = colour;
            return tab;
        }
    }

    return std::nullopt;
}

// Whether a touch screen too narrow for the thumb buttons beside the party bar (4:3 to 16:9 with five members) has them
// above it (GameplayHudCommon::touchPanelVerticalOffset): the right tab would lie under Attack, where the thumb keeps
// hitting it.
bool thumbButtonsAboveBar(GameplayScreenRuntime &context, int width, int height)
{
    if (!touchHudLayout() || context.soloHud())
    {
        return false;
    }

    const std::optional<GameplayResolvedHudLayoutElement> buttons =
        context.resolveHudLayoutElement("OutdoorMobileActionPanel", width, height, 0, 0);
    const std::optional<GameplayResolvedHudLayoutElement> bar =
        context.resolveHudLayoutElement("OutdoorGameplayBasebar", width, height, 0, 0);
    return buttons && bar && buttons->y + buttons->height <= bar->y;
}

// Whether the gather key loots everything now (GameplayActionController::gatherLoot): a cleared map with satchels or
// spotted ground items left.
bool lootAllWaits(GameplayScreenRuntime &context, const RulesetMapProgress &progress)
{
    const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    return progress.complete && progress.kind != RulesetMapProgress::Kind::Arena && context.partyReadOnly() != nullptr
        && pWorldRuntime != nullptr
        && (!pWorldRuntime->lootableCorpseActorIndices().empty() || pWorldRuntime->hasSpottedWorldItems());
}

// Whether the gather key brings kills and crafting items to the party at any time (MAW). A guest's game gathers
// nothing.
bool gathersAnytime(GameplayScreenRuntime &context)
{
    const Party *pParty = context.partyReadOnly();
    const IGameplayWorldRuntime *pWorldRuntime = context.worldRuntime();
    return pParty != nullptr && pWorldRuntime != nullptr && pParty->rules().items.lootGathering().has_value()
        && !pWorldRuntime->replica();
}

// "G: loot all" with the key it is bound to while that waits; empty otherwise.
std::string lootAllHint(GameplayScreenRuntime &context, const RulesetMapProgress &progress)
{
    if (!lootAllWaits(context, progress))
    {
        return {};
    }

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    // A touch screen has no key for it: the tab itself is the button.
    return Engine::tr("tap: loot all");
#else
    const InputBinding &binding =
        context.settingsSnapshot().keyboard.bindings[keyboardActionIndex(KeyboardAction::GatherLoot)];
    return binding.kind == InputBindingKind::None
        ? std::string()
        : Engine::tr("{key}: loot all", {{"key", inputBindingDisplayName(binding)}});
#endif
}

std::optional<Layout> resolveLayout(GameplayScreenRuntime &context, int width, int height,
    const RulesetMapProgress &progress)
{
    const std::optional<GameplayResolvedHudLayoutElement> channel =
        context.resolveHudLayoutElement("MapProgressChannel", width, height, 0, 0);

    if (!channel || channel->width <= 0 || channel->height <= 0)
    {
        return std::nullopt;
    }

    Layout layout;
    layout.channel = {std::round(channel->x), std::round(channel->y), std::round(channel->width),
        std::max(1.0f, std::round(channel->height))};
    layout.unit = channel->scale;
    const float u = layout.unit;
    const uint32_t colour = progress.complete && progress.kind != RulesetMapProgress::Kind::Arena ? GoldText : Ivory;
    std::vector<std::string> texts = {GameplayMapProgressBar::tabText(progress, false)};

    if (const std::string hint = lootAllHint(context, progress); !hint.empty())
    {
        texts.insert(texts.begin(), texts.front() + " \xB7 " + hint);
    }

    // The Arena keeps its level on a narrower tab ("Arena L5 \xB7 60 %"), as the study's short form.
    if (progress.kind == RulesetMapProgress::Kind::Arena)
    {
        texts.push_back(Engine::tr("Arena L{level}", {{"level", int64_t(progress.arenaLevel)}}) + " \xB7 "
            + GameplayMapProgressBar::percentText(progress.percent));
    }

    texts.push_back(GameplayMapProgressBar::tabText(progress, true));
    if (context.soloHud())
    {
        // A solo HUD sets the channel into the unit frame's bottom band: the tab hangs under the box, at the channel's
        // left end, with its whole text; the buff rows move down under it (GameplaySoloHud).
        Tab tab;
        tab.text = texts.front();
        tab.colour = colour;
        tab.hanging = true;
        const float tabHeight = (TabTop - TabBottom) * u;
        tab.box = {layout.channel.x, std::round(layout.channel.y + layout.channel.height + SoloTabGap * u),
            std::ceil(textWidth(context, TabTextHeight * u, tab.text) + 2 * TabPadding * u), std::round(tabHeight)};
        layout.right = tab;
        return layout;
    }
    const float middle = layout.channel.x + layout.channel.width / 2;
    const float leftEdge = layout.channel.x - TabOverhang * u;
    const float rightEdge = layout.channel.x + layout.channel.width + TabOverhang * u;

    // Only a tab to tap shows here (currentProgress), at the left end, away from Attack: a cleared map's loot-all, or
    // MAW's gathering.
    if (thumbButtonsAboveBar(context, width, height))
    {
        layout.tabOnly = !lootAllWaits(context, progress);
        layout.left = layout.tabOnly
            ? fitTab(context, layout, leftEdge, rightEdge, false, {Engine::tr("Gather Loot")}, Ivory)
            : fitTab(context, layout, leftEdge, rightEdge, false, texts, colour);
        return layout;
    }

    if (progress.kind == RulesetMapProgress::Kind::DimensionRun)
    {
        const std::string power = Engine::tr("Power {power}", {{"power", int64_t(progress.dimensionPower)}});
        layout.left = fitTab(context, layout, leftEdge, middle, false,
            {Engine::tr("Dimension") + " \xB7 " + power, power}, DimensionText);
    }

    // The right tab keeps to the frame's right half; on a frame too narrow for the counts there (a party of one) it
    // reaches past the middle, up to the left tab or the frame's left corner, before it falls back to the percent.
    const std::vector<std::string> counted(texts.begin(), texts.end() - 1);
    layout.right = fitTab(context, layout, rightEdge, middle, true, counted, colour);

    if (!layout.right)
    {
        const float limit = layout.left ? layout.left->box.x + layout.left->box.width + 2 * TabPadding * u : leftEdge;
        layout.right = fitTab(context, layout, rightEdge, limit, true, counted, colour);
    }

    if (!layout.right)
    {
        layout.right = fitTab(context, layout, rightEdge, middle, true, {texts.back()}, colour);
    }

    return layout;
}

class Batch
{
public:
    explicit Batch(GameplayScreenRuntime &context)
        : m_context(context)
    {
    }

    void fill(const Rect &rect, uint32_t rgb, uint32_t alpha = 0xff)
    {
        if (rect.width <= 0 || rect.height <= 0)
        {
            return;
        }

        if (const std::optional<GameplayHudPaletteColor> colour =
                m_context.gameplayUiRuntime().ensureHudPaletteColor(abgr(rgb, alpha)))
        {
            m_quads.push_back(gameplayHudPaletteQuad(*colour, rect.x, rect.y, rect.width, rect.height));
        }
    }

    // A gradient top to bottom, one strip per pixel row.
    void gradient(const Rect &rect, const Gradient &gradient)
    {
        const int rows = std::max(1, int(std::lround(rect.height)));
        const float rowHeight = rect.height / rows;

        for (int row = 0; row < rows; ++row)
        {
            fill({rect.x, rect.y + row * rowHeight, rect.width, rowHeight}, sample(gradient, (row + 0.5f) / rows));
        }
    }

    // A diamond of a radius around a centre, row by row.
    void diamond(float centreX, float centreY, float radius, uint32_t rgb)
    {
        const int rows = std::max(1, int(std::lround(2 * radius)));
        const float rowHeight = 2 * radius / rows;

        for (int row = 0; row < rows; ++row)
        {
            const float middle = -radius + (row + 0.5f) * rowHeight;
            const float half = radius - std::abs(middle);
            fill({centreX - half, centreY - radius + row * rowHeight, 2 * half, rowHeight}, rgb);
        }
    }

    void submit()
    {
        if (!m_quads.empty())
        {
            m_context.submitHudQuadBatch(m_quads);
            m_quads.clear();
        }
    }

private:
    GameplayScreenRuntime &m_context;
    std::vector<GameplayHudBatchQuad> m_quads;
};

void drawTab(Batch &batch, const Tab &tab, float u)
{
    const Rect &box = tab.box;
    const float rim = std::max(1.0f, std::round(TabRim * u));
    // Its drop shadow, then the dark plate with a brass rim that is lit on top; open at the bottom on the frame, or
    // closed there too when it hangs free.
    batch.fill({box.x - rim, box.y + rim, box.width + 2 * rim, box.height}, Black, 0x90);
    batch.fill(box, TabFill);
    batch.fill({box.x + rim, box.y, box.width - 2 * rim, rim}, RimLight);
    batch.fill({box.x, box.y + rim, rim, box.height - rim}, RimMid);
    batch.fill({box.x + box.width - rim, box.y + rim, rim, box.height - rim}, RimMid);
    if (tab.hanging)
    {
        batch.fill({box.x + rim, box.y + box.height - rim, box.width - 2 * rim, rim}, RimMid);
    }
}

// The progress to show, if any. Under raised thumb buttons it shows only for a tap that does something: a cleared map's
// loot-all (user, 2026-12-24), and MAW's gathering at any time (user, 2026-12-25).
std::optional<RulesetMapProgress> currentProgress(GameplayScreenRuntime &context, int width, int height)
{
    const Party *pParty = context.partyReadOnly();

    if (pParty == nullptr || context.worldRuntime() == nullptr
        || context.currentHudScreenState() != GameplayHudScreenState::Gameplay || !context.mapProgressBarShown())
    {
        return std::nullopt;
    }

    // At most a tenth of a second old: the numbers change only when something dies or the map does.
    constexpr uint64_t MaxAgeMilliseconds = 100;
    const IGameplayWorldRuntime *pWorld = context.worldRuntime();
    const std::optional<RulesetMapProgress> progress = context.interactionState().mapProgress.get(pWorld,
        SDL_GetTicks(), MaxAgeMilliseconds,
        [pParty, pWorld]() { return pParty->rules().monsters.mapProgress(*pWorld); });

    if (progress && thumbButtonsAboveBar(context, width, height) && !lootAllWaits(context, *progress)
        && !gathersAnytime(context))
    {
        return std::nullopt;
    }

    return progress;
}
}

std::optional<std::array<float, 4>> GameplayMapProgressBar::tabBounds(GameplayScreenRuntime &context, int width,
    int height)
{
    const std::optional<RulesetMapProgress> progress = currentProgress(context, width, height);
    const std::optional<Layout> layout = progress ? resolveLayout(context, width, height, *progress) : std::nullopt;

    if (!layout || (!layout->right && !layout->left))
    {
        return std::nullopt;
    }

    std::array<float, 4> bounds = {std::numeric_limits<float>::max(), std::numeric_limits<float>::max(),
        std::numeric_limits<float>::lowest(), std::numeric_limits<float>::lowest()};

    for (const std::optional<Tab> &tab : {layout->right, layout->left})
    {
        if (tab)
        {
            bounds[0] = std::min(bounds[0], tab->box.x);
            bounds[1] = std::min(bounds[1], tab->box.y);
            bounds[2] = std::max(bounds[2], tab->box.x + tab->box.width);
            bounds[3] = std::max(bounds[3], tab->box.y + tab->box.height);
        }
    }

    return bounds;
}

bool GameplayMapProgressBar::gathersOnTap(const GameplayScreenRuntime &context)
{
    // Every ruleset's gather key does something: MAW gathers, and a cleared map loots everything.
    return context.partyReadOnly() != nullptr;
}

bool GameplayMapProgressBar::gatherTabAt(GameplayScreenRuntime &context, int width, int height, float x, float y)
{
    if (!gathersOnTap(context))
    {
        return false;
    }

    const std::optional<std::array<float, 4>> bounds = tabBounds(context, width, height);
    return bounds && x >= (*bounds)[0] && x < (*bounds)[2] && y >= (*bounds)[1] && y < (*bounds)[3];
}

void GameplayMapProgressBar::renderHud(GameplayScreenRuntime &context, int width, int height)
{
    const std::optional<RulesetMapProgress> progress = currentProgress(context, width, height);

    if (!progress)
    {
        return;
    }

    const std::optional<Layout> layout = resolveLayout(context, width, height, *progress);

    if (!layout)
    {
        return;
    }

    const Rect &channel = layout->channel;
    const float u = layout->unit;
    const Gradient &fill = progress->complete && progress->kind != RulesetMapProgress::Kind::Arena ? GoldFill
        : progress->kind == RulesetMapProgress::Kind::DimensionRun ? Dimension : Violet;
    const float filled = std::round(channel.width * float(std::clamp(progress->percent / 100, 0.0, 1.0)));
    Batch batch(context);

    if (!layout->tabOnly)
    {
        batch.fill(channel, ChannelTrack);
    }

    if (filled > 0 && !layout->tabOnly)
    {
        // A soft glow a pixel around the fill, then the fill itself.
        const float glow = std::max(1.0f, std::round(0.6f * u));
        batch.fill({channel.x, channel.y - glow, filled, channel.height + 2 * glow}, sample(fill, 0.45f), 0x50);
        batch.gradient({channel.x, channel.y, filled, channel.height}, fill);
    }

    // The revival mark: a line through the channel with a diamond above it, red until passed, then ivory.
    if (progress->revival && !layout->tabOnly)
    {
        const uint32_t colour = progress->revivalPassed ? Ivory : RevivalRed;
        const float x = std::round(channel.x + channel.width * progress->revivalPosition);
        const float top = channel.y - 1.6f * u;
        const float bottom = channel.y + channel.height + 0.533333f * u;
        const float line = std::max(1.0f, std::round(0.96f * u));
        const float outline = std::max(1.0f, std::round(0.5f * u));
        const float radius = 2.4f * u;
        batch.fill({x - line / 2 - outline, top, line + 2 * outline, bottom - top}, Black, 0xd0);
        batch.fill({x - line / 2, top, line, bottom - top}, colour);
        batch.diamond(x, top - radius + 0.5f * u, radius + outline, Black);
        batch.diamond(x, top - radius + 0.5f * u, radius, colour);
    }

    for (const std::optional<Tab> &tab : {layout->right, layout->left})
    {
        if (tab)
        {
            drawTab(batch, *tab, u);
        }
    }

    batch.submit();

    for (const std::optional<Tab> &tab : {layout->right, layout->left})
    {
        if (!tab)
        {
            continue;
        }

        const float scale = fontScale(context, TabTextHeight * u);
        const float textX = tab->box.x + (tab->box.width - context.measureHudTextWidth(TabFont, tab->text) * scale) / 2;
        const float textY = tab->box.y + (tab->box.height - TabTextHeight * u) / 2 + 0.25f * u;
        context.renderHudTextLine(TabFont, abgr(tab->colour), tab->text, std::round(textX), std::round(textY), scale);
    }
}

std::optional<GameplayMapProgressBar::Popup> GameplayMapProgressBar::popupAt(
    GameplayScreenRuntime &context, int width, int height, float pointerX, float pointerY)
{
    // Cheap first: only a pointer near the channel's row reads the map's progress.
    const std::optional<GameplayResolvedHudLayoutElement> channel =
        context.resolveHudLayoutElement("MapProgressChannel", width, height, 0, 0);

    // A solo HUD's tab hangs under the channel.
    if (!channel || pointerY < channel->y - TabTop * channel->scale
        || pointerY > channel->y + channel->height + (context.soloHud() ? SoloTabGap + TabTop : 3) * channel->scale
        || thumbButtonsAboveBar(context, width, height))
    {
        return std::nullopt;
    }

    const std::optional<RulesetMapProgress> progress = currentProgress(context, width, height);
    const std::optional<Layout> layout = progress ? resolveLayout(context, width, height, *progress) : std::nullopt;

    if (!layout)
    {
        return std::nullopt;
    }

    const float u = layout->unit;
    const Rect band = {layout->channel.x, layout->channel.y - 2 * u, layout->channel.width,
        layout->channel.height + 5 * u};
    const bool hovered = band.contains(pointerX, pointerY)
        || (layout->right && layout->right->box.contains(pointerX, pointerY))
        || (layout->left && layout->left->box.contains(pointerX, pointerY));

    if (!hovered)
    {
        return std::nullopt;
    }

    // It rises above the bar, its right edge at the channel's; in a solo HUD (the channel at the top of the screen)
    // it hangs below.
    Popup popup;
    popup.above = !context.soloHud();
    popup.title = progress->kind == RulesetMapProgress::Kind::Arena ? Engine::tr("Endless Arena")
                                                                     : Engine::tr("Map progress");
    popup.body = popupBody(*progress);
    popup.x = layout->channel.x;
    popup.y = layout->channel.y - TabTop * u;
    popup.width = layout->channel.width;
    popup.height = TabTop * u;

    // Hanging below, it clears the solo HUD's tab under the channel.
    if (!popup.above && layout->right)
    {
        popup.y = layout->channel.y;
        popup.height = layout->right->box.y + layout->right->box.height - popup.y;
    }

    return popup;
}
}
