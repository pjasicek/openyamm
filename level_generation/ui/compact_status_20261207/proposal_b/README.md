# Proposal B: party buffs inside the party frame

The issue reporter's own idea, worked out. The hero and skull panels and the movement indicators leave the top left.
The party frame grows **wings**: a compartment at each end, between the end ornament and the portraits, behind a slim
brass pilaster like the ornaments' rails.

- **Left wing, travel and senses**: Fly, Levitate, Water Walk, Wizard Eye, Torch Light, Detect Life, Feather Fall
  (plus MM9's Fleet Foot and Hesper's Lava Walk).
- **Right wing, protection**: Shield, Stoneskin, Heroism, Haste, Day of the Gods, Protection from Magic, Immolation,
  Glamour.
- **Resistances** are six gems set into the right ornament's rail, which runs beside the potion socket. A gem is lit
  while its resistance is active and is a dull stud otherwise, so each school keeps a fixed place, as the six gems
  under MM6's map did. The gems use the hero panel's own atlas.
- **Personal buffs** stay at their portrait. The approved star medallion stays where it is, and up to three small
  round **beads** rise from it along the outside of the mana arc. With four or more effects, the third bead shows "+N".

A wing grows by whole columns of four cells and only while it has something to show. With no buffs the frame is
exactly today's approved frame. A typical set of buffs adds one thin column (35 px per side at 2560 x 1440), and
everything at once adds two (84 px per side). The portraits never move, because the frame stays centred.

Open `index.html` (served; see below) for the states `none`, `typical`, `all`, `expiring`, `hover` (a wing popup)
and `hoverpc` (a member's popup). `?w=1600&h=900` shows the one-member frame at 1600 x 900. The toggles are `maw=1`
(MAW's progress tab and channel), `guides=1` (neighbours, the freed area and the added area, measured) and `before=1`
(today's HUD for comparison).

## Before and after

| Today | Proposal B |
| --- | --- |
| Hero panel (armour doll, 159 x 159 px at 1440p, **always drawn**, even with no buffs): six resistance gems, Shield, Heroism, Haste, Immolation, Glamour | Shield, Heroism, Haste, Immolation and Glamour get cells in the right wing. The six resistance gems move to the right ornament's rail. |
| Skull panel (159 x 159 px, always drawn): Torch Light, Wizard Eye, Feather Fall, Detect Life, Stoneskin, Day of the Gods, Protection from Magic | Torch Light, Wizard Eye, Feather Fall and Detect Life go to the left wing. Stoneskin, Day of the Gods and Protection from Magic go to the right wing. |
| Movement indicators beside the skull (127 x 127 px each, animated): Fly, Levitate, Water Walk, Fleet Foot, Lava Walk | Left wing cells, at the top of the fill order |
| Invisibility on the portraits | unchanged |
| Expiry: only Fly and Wizard Eye blink, in their last 10 minutes | Any party buff in its last 10 minutes gets an amber rim and a minutes badge ("7m"). Fly and Wizard Eye also keep their blink (OY-508). |
| Hover: one popup for a whole panel, under the top-left panels | A popup for one wing, opening above that wing and listing each buff with its time left. The hovered line is lit. |
| Personal buffs: one star at the lower right of the oval; hovering it lists them | The star stays and up to 3 beads rise from it along the mana arc. Hovering the star or a bead opens that member's popup above the portrait. |
| Party frame width `46 + 80n` units | `46 + 80n + 2Δ`, where Δ = 0, 11.5 or 28 units for 0, 1 or 2 wing columns |
| Solo HUD: buffs in the unit frame's rows | unchanged (a solo run has no party frame) |

## Screen area freed at 2560 x 1440 (100 % HUD size)

Today's panels are placed by `GameplayScreenRuntime::resolveHudLayoutElement`: 60 x 60 units at 2560 / 965 =
2.653 px per unit = 159.2 px; movement icons 48 units = 127.3 px. The frame uses 3 px per unit and is 312 px tall.

| State | Today, top left (area of the panels and icons) | Today, bounding box under the top bar | B adds at the bottom (2 x Δ x 312 px) | **Net freed** |
| --- | --- | --- | --- | --- |
| none | 2 panels = **50,690 px²** | 337 x 159 = 53,630 px² | 0 | **50,690 px²** (1.4 % of the screen) |
| typical (+ Fly) | 66,900 px² | 483 x 159 = 76,860 px² | 2 x 34.5 x 312 = 21,530 px² | **45,370 px²** |
| all (+ Fly, Water Walk) | 83,110 px² | 621 x 159 = 98,820 px² | 2 x 84 x 312 = 52,420 px² | **30,690 px²** |

The net numbers understate the gain. All of the freed area is in the **top left**, where the sky, the horizon and
distant enemies are: a block of up to 621 x 159 px directly under the top bar. All of the added area is ground
beside the frame's ends, at the bottom corners, which you mostly look past. With the top bar alone left there, the
top left is clear from y = 78 down. At 1600 x 900 the same numbers scale by 0.39: 19,800 px² freed with no buffs and
20,470 px² added with both wings full.

Measured in `previews/b_all_guides_2560.png` (freed box green, added strips hatched) and
`previews/b_today_guides_2560.png` (today's panels outlined).

## Sizes and readability

| Element | Units | 2560 x 1440 | 1600 x 900 |
| --- | --- | --- | --- |
| Wing cell (icon socket) | 15 | 45 px | 28 px |
| Resistance gem | 8.5 | 25 px | 16 px |
| Personal bead | 10 | 30 px | 19 px |

- **0 buffs**: nothing new is drawn. The rail shows six dull studs, which is barely visible (`b_none_2560.png`).
- **3 to 6 buffs**: one column per side. The buffs read at a glance because they always sit in the same order
  (inner column first, top to bottom; Fly and Wizard Eye at the top).
- **20 buffs**: 7 + 8 cells and 6 lit gems. In MM6-MM8 every party buff fits without overflow, since Invisibility
  stays on the portraits. Only MM9's Fleet Foot or Hesper's Lava Walk on top of all seven travel buffs would overflow
  the left wing. The last cell then becomes "+N", and the popup lists everything.
- **Expiry**: amber rim, a warm glow inside the cell and the minutes left in SmallNum at the cell's foot. It reads well
  at 1440p (`b_expiring_2560.png`). At 900p the badge is only about 10 px tall.
- **Hover**: the wing popup reuses the Obsidian popup look (frame pieces, Fondamento heading, Lucida lines,
  right-aligned times). The left popup opens above the left wing. The right one opens above the MAW tab, which sits on
  the right corner. The centre status plate stays free.

## Is the bottom too busy? (honest answer)

Partly. With no buffs or the typical set, the frame looks calmer than today's HUD as a whole: two thin columns at the
ends, a lit gem, and a bead or two. With everything on (`b_all_2560.png`), the bottom carries about 40 small marks:
15 cells, 6 gems, 8 beads, 3 stars, plus the arcs and gems that are already there. The wings hold up because each
sits behind its own pilaster and reads as its own compartment. **The beads are the weak part.** At 30 px (19 px at
900p) their painted icons cannot be told apart; they work as "this member has 1-3 effects", much like MM6's pips, and
the popup does the naming. If the owner finds them noisy, the cheapest fallback is the star alone with a small count
and an amber state for expiry. The beads could also show only while the pointer is over the party frame.

## Fit with the rest of the HUD

- **Portraits, arcs, selection diamond, recovery gem, star**: untouched and unmoved. In the mockup they are the
  backdrop's own pixels.
- **Scroll and potion sockets**: they ride on the ornaments, which move out by Δ.
- **Status plate**: stays above the frame's centre and is never covered. Wing popups sit beside it.
- **MAW progress**: the channel already follows the frame's width, and the tab stays at the right corner (`maw=1`,
  `b_all_maw_2560.png`).
- **Turn-based dock**: at 16:9 with 5 members and **both wings at two columns**, the left ornament's widest point (the
  socket) reaches the dock's Pass button with **0 units to spare**. One of these is needed: the dock steps up above the
  frame's top line when the frame's left end is within 4 units, or the cells shrink to 14 units (Δ = 26.5).
- **Combat log**: it keeps at least 150 units beside the frame. With two-column wings and 5 members, 136 units are
  left, so it would lift above the frame. Lowering `MinimumWidth` to 130 keeps it beside the frame.
- **1 member** (`b_typical_1600.png`, `b_all_1600.png`, `b_hover_1600.png`): the wings make the narrow frame a small
  triptych of about 2.5 members' width, and the cells stay full size. This case looks good.
- **Solo**: unchanged. The solo HUD keeps its unit frame rows.
- **Android**: the touch groups already lift above the frame. A wider frame narrows the space beside it, so the compact
  Android layout needs a check (an open question below).

## Native work

`assets_dev/engine/ui/gameplay/gameplay.yml`
- Retire `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel` and the five `Outdoor*BuffIcon` placements. The Android
  `ObsidianPartyBuffStrip` can stay or go the same way.
- Under `OutdoorGameplayBasebar`, add `ObsidianWingCell` (15 x 15; its right and below siblings give the gaps, as
  `SoloActionSlot*` do), `ObsidianWingDivider` (5 wide), `ObsidianResistanceGem` (8.5) and `ObsidianPc1BuffBead`
  (10; the angles 22°, 0° and -22° live in code).
- Add `ObsidianWingPopup` (the `ObsidianPartyBuffPopup` style). `ObsidianPersonalBuffPopup` becomes anchored to its
  slot instead of the screen centre.

`game/gameplay/GameplayScreenRuntime.cpp` (`resolveHudLayoutElement`)
- The basebar width rule gains `+ 2Δ`, where Δ comes from the wing column count. The `ObsidianPc*` slots shift by Δ
  inside the frame, so they stay where they are on screen.
- `MapProgressChannel` already takes the frame's width, so it needs nothing. The hero, skull and movement branches go.

`game/ui/GameplayUiSkin.cpp`
- `renderPartyBasebar` draws the two dividers when the wings are open. `partyBasebarLeft` and `partyBasebarSocket`
  already follow the rect. The rail gems draw after the ornaments.

`game/ui/GameplayBuffHud.h/.cpp`
- `GameplayBuffPresentation` becomes `WingLeft`, `WingRight` and `Rail`, and each definition gets a fill order. The
  layered `GameplayBuffHudLayer` art is dropped, except that the resistance UVs are kept for the gems.
- `renderGameplayBuffHud` draws cells, gems and the overflow cell, and `gameplayBuffHudTarget` hit-tests them.
- The amber expiry state is a new rule: any buff under `GameplayBuffExpiryWarningSeconds`. The blink stays as
  `gameplayBuffIndicatorLit`.
- A new helper, `gameplayPartyWingColumns(party)`, is shared by the layout resolver and the renderer.

`game/ui/GameplayUiRenderer.cpp`
- Beads next to the existing star (same data as the star: `gameplayPotionEffectLines` and the aura lines), with hover
  targets on the beads.

`game/ui/GameplayCombatLogPanel.cpp` and the turn dock
- The minimum width and the dock's lift rule, as described under "Fit".

**Cost**: medium. It is all drawing and layout in about six files. No new art is needed, since the cells, divider and
beads are frame pieces plus brass rims. The riskiest part is the frame width now changing with buffs: everything
anchored to the frame must follow it within the same frame. Those are the ornaments, sockets, MAW tab, combat log
and Android groups.

## Risks and open questions

1. **The frame width changes with buffs**: the ends jump out when a side gets its first or fifth buff. A 150 ms slide
   softens this. The alternative is to keep two columns open while any buff is up, which is stable but always costs
   84 px per side.
2. **Gem colours**: the game's current UVs make Fire a purple gem and Earth a red one. On the hero doll that never
   mattered. On a rail, where a gem is read by colour alone, it does. Should Fire become red, Water cyan, Earth green,
   and so on?
3. **900p sizes**: 28 px cells are fine, but 16 px gems and 19 px beads are at the limit. A HUD size above 100 %
   helps, but the brief says not to count on that.
4. **Animated movement indicators** (Fly's flapping boot, Water Walk's ripple) become static spell icons. A cell could
   play the animation at 15 units, but that adds motion to the bottom of the screen.
5. **Combining with other proposals**: a menu bar moved to the bottom left would compete with the left wing and the
   turn dock for the same corner. Wizard Eye at the minimap (the reporter's MM6 idea) combines well: it would leave
   the left wing one cell lighter.

## Files

- `index.html`: the mockup. Serve the study folder with
  `python3 -m http.server 8932 --bind 127.0.0.1 --directory .../compact_status_20261207`. `capture=1` hides the
  tool bar; the H key hides it interactively.
- `previews/`: `b_{none,typical,all,expiring,hover,hoverpc}_2560.png`, `b_all_maw_2560.png`,
  `b_all_guides_2560.png`, `b_today_guides_2560.png` and `b_{typical,all,hover}_1600.png`.
- `art/`: copies of the frame pieces, ornaments, buff icons and gems from `assets_source/engine/icons_x2/` and
  `shared/art/` (originals untouched), plus the two clean backdrops. Today's panels were removed by mirroring the sky
  beside them; for the 1600 shot this was done through the 2560 one, which uses the same camera.
- `tools/`: `capture.sh` (all previews), `clean_backdrops.py`, `copy_art.sh`, `align_check.py` (the rebuilt frame
  against the backdrop in the `none` state: mean difference about 1.8 / 255) and small inspection helpers.
