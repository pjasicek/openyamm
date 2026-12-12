#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <optional>
#include <string_view>

namespace OpenYAMM::Game
{
// The Summoner's pet HUD (devdocs/plans/summoner_implementation/PHASE5_HUD.md; the user's picks of 2026-12-10 in
// level_generation/ui/summoner_hud_20261210, views global_g4, global_g4g, solo_sg and touch_tb): geometry in HUD layout
// units of the 480-high reference. Pure: GameplayPetHud places it on resolved layout elements, the tests check it.
namespace PetHud
{
// Settings, Interface, "Pet orders": the compass (Attack in the middle, the four others round it), the 2 x 3 grid, or
// hidden: no compartment on the basebar and no order row under the solo pet frames, for a player who gives the orders
// with keys (user, 2026-12-10). The portraits' pet badges, the solo frames and the touch screens' Pet button stay.
enum class BarStyle
{
    Compass,
    Grid,
    Hidden
};

// The setting's word in settings.ini and the settings catalog.
inline std::string_view barStyleName(BarStyle style)
{
    return style == BarStyle::Grid ? "grid" : style == BarStyle::Hidden ? "hidden" : "compass";
}

inline std::optional<BarStyle> parseBarStyle(std::string_view name)
{
    for (const BarStyle style : {BarStyle::Compass, BarStyle::Grid, BarStyle::Hidden})
    {
        if (barStyleName(style) == name)
        {
            return style;
        }
    }

    return std::nullopt;
}

// Whether the style puts the orders on the HUD (the basebar's compartment, the solo frames' row).
inline bool barShown(BarStyle style)
{
    return style != BarStyle::Hidden;
}

// The five orders in the order of PetCommand (SummonerPetRuntime.h): Attack, Defend, Stay, Follow, Recall.
inline constexpr size_t OrderCount = 5;
inline constexpr size_t AttackOrder = 0;
// Defend's button also shows its other stance, Aggressive (it toggles them).
inline constexpr size_t DefendOrder = 1;
inline constexpr size_t RecallOrder = 4;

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

    float centerX() const
    {
        return x + width / 2;
    }

    float centerY() const
    {
        return y + height / 2;
    }
};

// A round button holds a point within its circle; a square one (the grid's) within its square.
inline bool buttonContains(const Rect &button, bool round, float x, float y)
{
    if (!round)
    {
        return button.contains(x, y);
    }

    const float dx = x - button.centerX();
    const float dy = y - button.centerY();
    const float radius = button.width / 2;
    return dx * dx + dy * dy <= radius * radius;
}

// The basebar (OutdoorGameplayBasebar): 104 high, 46 + 80 n wide for n portraits, each slot 80 apart from x 24.
// While the party has a pet it grows a compartment at one end, inside the frame's full height: from the portraits, a
// gap clear of the pet badges, the divider pillar, a gap, the recessed panel with the orders, a gap to the frame's
// border (7). It replaces the 17 units between the last slot and the border, so the bar grows by the span less 17.
inline constexpr float BarHeight = 104.0f;
inline constexpr float SlotStart = 24.0f;
inline constexpr float SlotPitch = 80.0f;
inline constexpr float SlotWidth = 78.0f;
inline constexpr float BorderWidth = 7.0f;
inline constexpr float GapBadges = 10.0f;
inline constexpr float PillarWidth = 10.0f;
inline constexpr float GapPillar = 4.0f;
inline constexpr float GapBorder = 3.0f;
// The pillar and the panel stand on the frame's inner edge, between its gold rails.
inline constexpr float Inset = 6.4f;
inline constexpr float InnerHeight = BarHeight - 2 * Inset;
inline constexpr float CompassPanelWidth = 90.0f;
inline constexpr float GridPanelWidth = 59.0f;
// The compass medallion (obsidian_pet_compass) and the grid plate (obsidian_pet_grid), centred on the panel.
inline constexpr float CompassSize = 86.0f;
inline constexpr float GridWidth = 59.0f;
inline constexpr float GridHeight = 86.0f;

inline float panelWidth(BarStyle style)
{
    return style == BarStyle::Compass ? CompassPanelWidth : GridPanelWidth;
}

inline float compartmentSpan(BarStyle style)
{
    return GapBadges + PillarWidth + GapPillar + panelWidth(style) + GapBorder;
}

// How much wider the bar is with the compartment: 100 units with the compass, 69 with the grid, none hidden.
inline float barGrowth(BarStyle style)
{
    if (!barShown(style))
    {
        return 0.0f;
    }

    const float lastSlotEnd = SlotStart + SlotWidth - SlotPitch;
    const float innerEnd = 46.0f - BorderWidth;
    return compartmentSpan(style) - (innerEnd - lastSlotEnd);
}

inline float basebarWidth(size_t portraits, bool compartment, BarStyle style)
{
    return 46.0f + SlotPitch * float(portraits) + (compartment ? barGrowth(style) : 0.0f);
}

// The wells the orders sit in, as fractions of the art's size (measured on the masters by
// level_generation/ui/summoner_hud_20261210/art/g4/make_masters.py: masters.json), in PetCommand order: the centre
// and, for the compass, the diameter.
inline constexpr std::array<std::array<float, 3>, OrderCount> CompassWells = {{
    {0.4986f, 0.4907f, 0.34f},
    {0.5005f, 0.1716f, 0.225f},
    {0.8119f, 0.4869f, 0.225f},
    {0.4995f, 0.7999f, 0.225f},
    {0.1849f, 0.4860f, 0.225f},
}};
inline constexpr std::array<std::array<float, 2>, OrderCount> GridWells = {{
    {0.2854f, 0.2305f},
    {0.2858f, 0.5019f},
    {0.7122f, 0.5019f},
    {0.2858f, 0.7723f},
    {0.7121f, 0.2304f},
}};
inline constexpr std::array<float, 2> GridGem = {0.7105f, 0.7764f};
inline constexpr float GridWellWidth = 0.355f;
inline constexpr float GridWellHeight = 0.23f;
// The rims' art is the well's size over the hole's share of the rim (masters.json); the order's picture is 0.74 of
// the well.
inline constexpr float RimHoleNormal = 0.79f;
inline constexpr float RimHoleLit = 0.6825f;
inline constexpr float RimHolePressed = 0.7717f;
inline constexpr float GlyphShare = 0.74f;

struct Compartment
{
    // The whole compartment, from the pillar's gap to the border (the touch screen's one tap target).
    Rect area;
    Rect pillar;
    Rect panel;
    // The compass medallion or the grid plate.
    Rect plate;
    // The orders' buttons in PetCommand order: round in the compass, square in the grid.
    std::array<Rect, OrderCount> buttons;
    bool round = true;
    // The grid's mode gem (empty in the compass).
    Rect gem;
};

// The compartment in the bar's own units (its top left the origin; the bar as basebarWidth with the compartment):
// at the right end after `portraits` slots (desktop), or at the left end before them (touch screens: the slots then
// start the growth further right, so they stay where they were on the screen).
inline Compartment compartment(BarStyle style, size_t portraits, bool leftEnd)
{
    Compartment result;
    const float panel = panelWidth(style);
    const float span = compartmentSpan(style);

    if (leftEnd)
    {
        result.area = {BorderWidth, Inset, span - GapBadges, InnerHeight};
        result.panel = {BorderWidth + GapBorder, Inset, panel, InnerHeight};
        result.pillar = {result.panel.x + panel + GapPillar, Inset, PillarWidth, InnerHeight};
    }
    else
    {
        const float start = SlotStart + SlotPitch * float(portraits) - 2.0f;
        result.pillar = {start + GapBadges, Inset, PillarWidth, InnerHeight};
        result.panel = {result.pillar.x + PillarWidth + GapPillar, Inset, panel, InnerHeight};
        result.area = {result.pillar.x, Inset, span - GapBadges, InnerHeight};
    }

    const float centerX = result.panel.centerX();
    const float centerY = BarHeight / 2;

    if (style == BarStyle::Compass)
    {
        result.plate = {centerX - CompassSize / 2, centerY - CompassSize / 2, CompassSize, CompassSize};

        for (size_t order = 0; order < OrderCount; ++order)
        {
            const std::array<float, 3> &well = CompassWells[order];
            const float diameter = well[2] * CompassSize;
            result.buttons[order] = {result.plate.x + well[0] * CompassSize - diameter / 2,
                result.plate.y + well[1] * CompassSize - diameter / 2, diameter, diameter};
        }

        return result;
    }

    result.round = false;
    result.plate = {centerX - GridWidth / 2, centerY - GridHeight / 2, GridWidth, GridHeight};
    const float side = std::min(GridWellWidth * GridWidth, GridWellHeight * GridHeight);

    for (size_t order = 0; order < OrderCount; ++order)
    {
        const std::array<float, 2> &well = GridWells[order];
        result.buttons[order] = {result.plate.x + well[0] * GridWidth - side / 2,
            result.plate.y + well[1] * GridHeight - side / 2, side, side};
    }

    const float gem = 0.42f * GridWellWidth * GridWidth;
    result.gem = {result.plate.x + GridGem[0] * GridWidth - gem / 2, result.plate.y + GridGem[1] * GridHeight - gem / 2,
        gem, gem};
    return result;
}

// The order under a point in the bar's units, if any.
inline std::optional<size_t> orderAt(const Compartment &compartment, float x, float y)
{
    for (size_t order = 0; order < OrderCount; ++order)
    {
        if (buttonContains(compartment.buttons[order], compartment.round, x, y))
        {
            return order;
        }
    }

    return std::nullopt;
}

// A pet badge on a Summoner's portrait (proposal A without its stance chip): up to two round faces in the gap right of
// the portrait's slot, one above the other; in the slot's units (ObsidianPc<n>, 78 x 88), the centre and diameter.
inline constexpr size_t BadgesPerSummoner = 2;
inline constexpr float BadgeDiameter = 12.4f;
inline constexpr float BadgeRingGap = 0.9f;
inline constexpr float BadgeRingWidth = 1.7f;

inline Rect badge(size_t index)
{
    const float centerX = 79.0f;
    const float centerY = 13.0f + 23.0f * float(index);
    return {centerX - BadgeDiameter / 2, centerY - BadgeDiameter / 2, BadgeDiameter, BadgeDiameter};
}

// The solo run's pet frames (S1, WoW's pet frame) under the unit frame, right of the action column, one under the
// other; and the five orders as a row under them. In the unit frame's units (SoloUnitFrame's top left the origin).
inline constexpr float SoloFrameX = 56.5f;
// On a touch screen right of the left button column (OutdoorMobileSystemPanel), without the orders' row.
inline constexpr float SoloTouchFrameX = 106.5f;
inline constexpr float SoloFrameY = 97.6f;
inline constexpr float SoloFramePitch = 34.0f;
inline constexpr float SoloFaceDiameter = 26.0f;
inline constexpr float SoloRowButton = 19.0f;
inline constexpr float SoloRowGap = 2.2f;
inline constexpr float SoloRowSeparator = 3.0f;

struct SoloPetFrame
{
    // The round face, and the box with the name, the HP bar and the timer.
    Rect face;
    Rect box;
    Rect name;
    Rect health;
    Rect timer;
    // The whole frame (face and box), for the pointer.
    Rect whole;
};

// The frame of the index-th pet, `top` the first frame's top (SoloFrameY, or lower when the buff rows reach under it),
// `x` its left (SoloFrameX, SoloTouchFrameX).
inline SoloPetFrame soloPetFrame(size_t index, float top, float x = SoloFrameX)
{
    SoloPetFrame frame;
    const float y = top + SoloFramePitch * float(index);
    frame.box = {x + 15, y + 4, 118, 26};
    frame.face = {x + 1, y + 4, SoloFaceDiameter, SoloFaceDiameter};
    // Clear of the face's ring and its bond arc, which reach past the face's own square.
    const float innerX = frame.box.x + 18;
    const float innerWidth = frame.box.width - 18 - 13;
    frame.name = {innerX, frame.box.y + 2.4f, innerWidth, 8.4f};
    frame.health = {innerX, frame.box.y + 12.5f, innerWidth, 9.5f};
    frame.timer = {innerX, frame.box.y + frame.box.height - 2.6f, innerWidth, 1.6f};
    frame.whole = {x, y + 3, frame.box.x + frame.box.width - x, SoloFaceDiameter + 2};
    return frame;
}

// The orders' row under `frames` frames: Attack | Defend Stay Follow | Recall.
inline std::array<Rect, OrderCount> soloOrderRow(size_t frames, float top)
{
    std::array<Rect, OrderCount> row;
    const float y = top + SoloFramePitch * float(frames) + 2;
    float x = SoloFrameX + 15;

    for (size_t order = 0; order < OrderCount; ++order)
    {
        row[order] = {x, y, SoloRowButton, SoloRowButton};
        x += SoloRowButton + SoloRowGap + (order == 0 || order == 3 ? SoloRowSeparator : 0.0f);
    }

    return row;
}

// The orders' ring on a touch screen or a pad (T2, the menu ring's page): Defend, Stay, Follow and Recall on its
// diagonals (Defend top left, Stay top right, Follow bottom right, Recall bottom left): orders and angles.
inline constexpr std::array<size_t, 4> RingOrders = {1, 2, 3, 4};
inline constexpr std::array<float, 4> RingAngles = {-135.0f, -45.0f, 45.0f, 135.0f};

// A cooldown's dark sweep: the share of the circle still to run.
inline float cooldownShare(float remainingSeconds, float totalSeconds)
{
    if (remainingSeconds <= 0 || totalSeconds <= 0)
    {
        return 0;
    }

    return std::clamp(remainingSeconds / totalSeconds, 0.0f, 1.0f);
}
}
}
