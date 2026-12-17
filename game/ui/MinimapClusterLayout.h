#pragma once

#include <cmath>
#include <cstddef>

namespace OpenYAMM::Game
{
// The party HUD's status cluster round the minimap (issue #94, the user's pick of 2026-12-07:
// level_generation/ui/compact_status_20261207/final_3_minimap). It replaces the top bar and the two buff panels under
// it in every play mode but a solo run's: gold · time · food on one plate over the map, the five commands as studs on
// the map's right rim, the skull and armour-doll buff panels as two medallions high on its left rim, and the movement
// indicators left of the plate.
//
// Units are layout units of the OutdoorMinimapFrame element (the `minimap` HUD size group), origin at its top left;
// the map circle is centred at (62.72, 56) with a radius of 56. Angles: 0 at 3 o'clock, positive downward. Pure: the
// resolver (GameplayScreenRuntime::resolveHudLayoutElement) places it on the frame, the tests check it alone.
namespace MinimapCluster
{
struct Rect
{
    float x = 0;
    float y = 0;
    float width = 0;
    float height = 0;

    float centerX() const
    {
        return x + width * 0.5f;
    }

    float centerY() const
    {
        return y + height * 0.5f;
    }
};

inline constexpr float CenterX = 62.72f;
inline constexpr float CenterY = 56.0f;
inline constexpr float MapRadius = 56.0f;

// A circle of `diameter` centred `radius` from the map's centre at `degrees`.
inline Rect onRim(float degrees, float radius, float diameter)
{
    const float angle = degrees * 3.14159265f / 180.0f;
    return {CenterX + std::cos(angle) * radius - diameter * 0.5f, CenterY + std::sin(angle) * radius - diameter * 0.5f,
        diameter, diameter};
}

// The plate: today's clock plate widened to 150 x 14, 5 units under the screen's top edge (the frame's own top is 24
// down), the time centred over the map. Gold left of the time, food right of it, a diamond between each. Its right end
// reaches past the frame towards the screen's corner, which a phone's rounded display cuts off: there the whole plate
// sits this much further left, the food clear of the curve.
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
inline constexpr float LedgerShiftX = -12.0f;
#else
inline constexpr float LedgerShiftX = 0.0f;
#endif

inline Rect ledger()
{
    return {CenterX + LedgerShiftX - 80, -19, 150, 14};
}

inline Rect goldSegment()
{
    return {CenterX + LedgerShiftX - 79, -19, 49, 14};
}

// The time (the ObsidianMinimapClock label) between the diamonds, its text at this much of the label's own size so
// "10:45 pm" clears them.
inline Rect timeSegment()
{
    return {CenterX + LedgerShiftX - 25, -19, 50, 14};
}

inline constexpr float LedgerTimeTextScale = 0.85f;

inline Rect foodSegment()
{
    return {CenterX + LedgerShiftX + 30, -19, 38, 14};
}

inline constexpr float LedgerDividerOffset = 27.5f;
inline constexpr float LedgerDividerSize = 5.0f;
// The gold and food icons (scorebg_gold, scorebg_food: 90 x 46) and their gap to the number.
inline constexpr float LedgerIconWidth = 15.0f;
inline constexpr float LedgerIconHeight = 7.7f;
inline constexpr float LedgerIconGap = 2.5f;
// The plate's art (obsidian_hud_ledger_plate) carries its shadow in this margin on each side.
inline constexpr float LedgerArtMargin = 2.0f;

// The five commands (Books, Quick Reference, Statistics, Rest, Options) top to bottom on the right rim, from just
// under the plate's right end to above the "+" zoom button. Too small for a thumb: a touch screen shows none and opens
// the commands from its menu ring (GameplayMenuRing) instead.
inline constexpr size_t CommandCount = 5;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
inline constexpr bool CommandStudsShown = false;
#else
inline constexpr bool CommandStudsShown = true;
#endif
inline constexpr float StudDiameter = 16.0f;
inline constexpr float StudIconSize = 11.8f;
// The stud art's canvas against the stud (its shadow and hover glow); level_generation/.../native/make_art.py.
inline constexpr float StudArtCanvas = 1.25f;

inline Rect commandStud(size_t index)
{
    return onRim(-50.0f + 15.2f * float(index), 66.0f, StudDiameter);
}

// The hive mind's stud (game/ui/GameplayHiveMind.h), only in a game that has one: under the five, a little larger,
// clear of the "+" zoom button.
inline Rect hiveMindStud()
{
    return onRim(27.0f, 68.0f, 18.0f);
}

inline Rect commandIcon(size_t index)
{
    const Rect stud = commandStud(index);
    return {stud.centerX() - StudIconSize * 0.5f, stud.centerY() - StudIconSize * 0.5f, StudIconSize, StudIconSize};
}

// Followers, formation and combat log, right to left between the zoom buttons. Centre the visible set at six o'clock.
inline Rect lowerButton(size_t slot, size_t count, float diameter)
{
    const float angle = 90.0f + 30.0f * (float(slot) - (float(count) - 1.0f) * 0.5f);
    return onRim(angle, MapRadius + diameter * 0.5f + 1.0f, diameter);
}

// Today's skull and armour-doll panels, each in a 33-unit brass medallion on the left rim (the user asked for bigger
// icons and a thinner rim than the mockup's 30 units at 7.5 %): the skull high up, its top 2.5 units under the plate's
// left end, the doll under it, both clear of the "-" zoom button. Each shows while a buff of its own is active.
inline constexpr float MedallionDiameter = 33.0f;
// The brass ring's width against the diameter; the panel's 128-unit box fills the well inside it, 4 % over.
inline constexpr float MedallionRing = 0.05f;
inline constexpr float MedallionPanelOverscan = 1.04f;
inline constexpr float MedallionArtCanvas = 1.25f;

inline Rect skullMedallion()
{
    return onRim(214.0f, 75.0f, MedallionDiameter);
}

inline Rect heroMedallion()
{
    return onRim(182.0f, 75.0f, MedallionDiameter);
}

// The expiry tag under a medallion (its soonest buff's icon and time): from the medallion's centre.
inline Rect medallionTag(const Rect &medallion)
{
    return {medallion.centerX() - 11.0f, medallion.centerY() + MedallionDiameter * 0.5f - 3.0f, 22.0f, 7.5f};
}

// The indicator row starts 3 units left of the plate. Slot 0 is the rightmost.
inline constexpr float MovementIconSize = 20.0f;

inline Rect movementIndicator(size_t slot)
{
    const Rect plate = ledger();
    return {plate.x - 3.0f - MovementIconSize - float(slot) * (MovementIconSize + 2.0f),
        plate.centerY() - MovementIconSize * 0.5f, MovementIconSize, MovementIconSize};
}
}
}
