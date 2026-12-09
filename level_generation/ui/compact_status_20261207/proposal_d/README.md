# Proposal D: keep the emblems, make them small, plus the menu bar option

Issue #94 (2560 x 1440). Mockup: `index.html` (serve the study folder, open `proposal_d/index.html`). Buttons and URL
parameters: `state=none|typical|all|expiring|hover|hovermember`, `menu=top|slim|bottom`, `tb=1` (turn-based),
`log=1` (combat log), `flyout=1` (flyout over any state), `ghost=1` (today's footprint as dashed boxes),
`w=1600&h=900` (1600 x 900, one-member party), `capture=1` (no controls, for captures).

## The idea

Keep today's approved layered art: the armour doll and the skull still show every party buff as a layer (gems, sword,
shield, wings, flames; torch glow, eye, clouds, stone, halo, garland). Shrink each panel to a **90 px medallion**
(30 units) in a brass ring and move both to the **left rim of the minimap**, with Fly and Water Walk as **60 px
chips** (20 units) on the same arc near the clock. The top left then holds only the menu bar. Hovering a medallion
opens a **flyout** with both panels at today's full size and every party buff with its time left. Clicking the
medallion pins the flyout. Anything in its last ten minutes turns its medallion rim amber and adds a small time tag.

The reporter's second request becomes an Interface option, **Menu bar: Top (default) / Slim / Bottom left**:

- *Slim* keeps the bar at (0, 0) but makes it 17 units tall instead of 26, with the commands at a 19.5-unit pitch.
- *Bottom left* puts the bar flush in the bottom-left corner, as today's bar is flush with (0, 0). It is one row when
  the row fits beside the party frame (1 member, wide screens) and two rows otherwise (gold and food over the five
  commands, 152 x 50 units). The turn dock and the combat log stack on top of it.

## What moves where

| Element | Today | Proposal D |
| --- | --- | --- |
| Hero (armour doll) panel | 159 px square under the top bar, x 9 | 90 px medallion at the minimap's left rim (centre 2115, 306) |
| Skull panel | 159 px square beside it | 90 px medallion above it (centre 2110, 193) |
| Fly, Water Walk, Levitate, Fleet Foot, Lava Walk | 127 px animated icons in a row right of the skull | 60 px chips on the rim, near the clock (centres 2206, 75 and 2159, 125) |
| Buff times | hover popup | hover flyout (both panels at full size, all buffs with times, soonest first); click to pin |
| Expiry (Fly, Wizard Eye, last 10 min) | layer/icon blinks | layer/chip blinks as today, plus amber rim and a time tag ("4m") under the medallion |
| Personal buffs | star at the portrait, hover popup | unchanged |
| Menu bar | 894 x 78 at (0, 0) | option: same (default), slim 588 x 51 at (0, 0), or bottom left (456 x 150, or 894 x 78 when one row fits) |
| Turn dock | bottom left | unchanged; with the menu bar at the bottom left it sits on top of the bar |
| Combat log | bottom left, above the turn dock in turn-based mode | unchanged; with the menu bar at the bottom left it goes above the bar (and the dock) |

## Screen area at 2560 x 1440 (100 % HUD size)

Measured from the layout (`work/area.py`): today's panels use the `reference_width: 965` scale (2.653), the top bar
and minimap scale 3.

| | Today | Proposal D | Freed |
| --- | --- | --- | --- |
| Party buffs, `all` (hero, skull, Fly, Water Walk) | 83,100 px² | 23,400 px² (two 90 px + two 60 px boxes) | **59,700 px² (72 %)** |
| Party buffs, `typical` (hero, skull, Fly) | 66,885 px² | 19,800 px² | 47,085 px² (70 %) |
| Menu bar, slim | 69,732 px² | 29,988 px² | 39,744 px² (57 %) |
| Menu bar, bottom left | 69,732 px² at the top | 68,400 px² at the bottom left | moved, not shrunk |

- The whole band under the top bar (x 9..630, y 96..255, about 99,000 px²) is empty in every state. With the menu bar
  at the bottom left, **nothing at all is drawn in the top-left quarter**.
- All buffs plus the menu bar: today 152,832 px²; D with the default bar 93,132 (59,700 freed), slim 53,388
  (99,444 freed), bottom left 91,800 (61,032 freed, and the top left is free).
- The medallions take a crescent left of the minimap (x 2065..2236, y 45..351), mostly beside the minimap rim
  where the circle already blocks the view.

## Hover, expiry and too many buffs

- **Hover**: the hovered medallion gets a light ring; the flyout opens to its left under the clock line. The two
  panels are drawn at today's full size (the same layer code), then the movement indicators, then one row per party
  buff (icon, name, time), soonest first, as `sortedGameplayBuffs`. Up to six rows make one column; more make two
  (21 buffs: 11 rows, 693 px tall). Clicking a medallion pins the flyout; clicking it again or Escape closes it.
- **Expiry**: Fly and Wizard Eye keep today's rule (`gameplayBuffIndicatorLit`, last 600 game seconds): the eye
  layer and the Fly chip blink. In addition the medallion or chip rim turns amber and a clock-plate tag under it shows
  the shortest time left with that buff's icon ("4m", "7m"). In the flyout those rows are amber. The tag rule could
  extend to every party buff (open question).
- **Too many**: the emblem idea does not grow. Twenty-one party buffs are still two medallions; only the movement
  chips count. Two chip seats exist (Fly or Levitate, then Water Walk, Fleet Foot or Lava Walk). A third movement
  buff (Hesper: Fly, Water Walk and Lava Walk) would show as a "+1" mark on the second chip and is listed in the
  flyout. Invisibility stays on the portraits and is listed in the flyout.
- **None**: medallions and chips show only while something on them is active, as today's panels.

## Collisions checked

- **Minimap**: the clock plate (the first chip clears it by 7 px), the zoom buttons (the hero medallion clears the
  minus button by 19 px), the tabs under the minimap, the follower panel, MM9's hireling rail (both below y 438) and
  MAW's death timer (under the circle). None overlap.
- **Bottom left, menu at the bottom**: the two-row block ends at x 456 and the five-member frame's ornament starts at
  x 497. Turn-based: the dock (and Pass) sit 4 units above the block (`09`, `16`). Combat log: placed above the block,
  or above the dock in turn-based mode, and narrowed to end before the frame as today (`10`, `11`). Without the
  bottom menu bar these work exactly as today (`13`).
- **4:3 with five members**: no room beside the frame (59 units); the block lifts onto the frame's left ornament,
  like the combat log does today. Not drawn here.
- **Solo HUD**: unchanged. Its unit frame already has buff rows, and its top bar is at the top right; the menu
  option does not apply there (the action bar is down the left edge).
- **Android**: the bottom-left option is not offered on touch layouts (the left touch column lives there); the
  medallions move to the minimap there as well, 7 % larger like today's panels. They stay clear of the flight arrows.
- **MAW map progress tab, status plate**: untouched (frame's right corner and centre).

## Native work

Layout (`assets_dev/engine/ui/gameplay/gameplay.yml`):

- `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel`: 30 x 30, `scale_group: minimap`, new ring asset; notes.
- `OutdoorFlyBuffIcon`, `OutdoorLevitateBuffIcon`, `OutdoorWaterWalkBuffIcon`, `OutdoorFleetFootBuffIcon`,
  `OutdoorLavaWalkBuffIcon`: 20 x 20, `scale_group: minimap`, the same ring.
- `ObsidianPartyBuffPopup`: becomes the flyout (content-sized; placed by code left of the medallions).
- New: `ObsidianBuffExpiryTag` (the clock plate asset, SMALLNUM text).
- `OutdoorTopBar`: a slim variant (children at 0.66 size) and a two-row arrangement, chosen by the new setting;
  `settings_catalog.yml` / `settings_interface.yml`: "Menu bar: Top / Slim / Bottom left" (desktop only).
- One new art piece: the brass medallion ring with its dark well (could be cropped from `obsidian_personal_buffs`'s
  ring or drawn once); the rest is existing art.

Code:

- `GameplayScreenRuntime::resolveHudLayoutElement`: the panels and movement indicators get seats on the minimap rim
  (angle and distance from `OutdoorMinimapFrame`) instead of "below `OutdoorTopBar`"; `OutdoorTopBar` and its
  children move or rearrange for the slim and bottom options, as the solo HUD already moves the bar to the top right.
- `game/ui/GameplayBuffHud.cpp`: `renderBuffPanel` draws into the well and the ring over it; content scaled to the
  well so the layers stay inside the circle (the flames' and fire gem's corners need a slightly smaller placement or
  the minimap's circular clip). Hit tests become circles. The flyout replaces the list popup (it reuses
  `renderBuffPanel` at full size). The expiry tag.
- `GameplayUiRenderer.cpp` / `GameplayHudRenderer.cpp`: draw order for the flyout over the minimap tabs; turn dock
  placement above the bottom menu bar.
- `GameplayCombatLogPanel.cpp`: treat the bottom menu bar as one more thing in the corner (the log already goes
  above the turn dock; generalise to "above whatever stands in the bottom-left corner").
- `GameplayHudInputController.cpp`: nothing new if every hit test resolves through the layout resolver.

## Risks and open questions

- **Readability at small size**: the doll at 90 px keeps its gems (about 16 px) and layers readable at 2560; at
  1600 x 900 the medallion is 56 px and the gems about 10 px. You can see which buffs are on, but you need the flyout
  to tell the resistances apart. Today's panels have the same problem, at a larger size.
- **Top right gets busier**: minimap, clock, two medallions, up to two chips, the tabs. It reads as one cluster
  with the minimap, but players who watch the minimap see more next to it.
- **Times are not visible at a glance** (only the expiry tag). A player who wants all times on screen must pin the
  flyout.
- **Bottom left is a column** in turn-based mode with the log open: log, dock, menu bar (`10`). The log sits about
  150 px higher than today.
- **The two-row bottom block saves no area**; it only moves the bar. Slim is the space saver.
- **Circular clip** in the renderer is new for these panels (the minimap has one); scaling the content to fit the well
  avoids it at the cost of slightly smaller art.
- Localisation: a longer clock string widens the clock plate towards the first chip (7 px of room); move the first
  seat down a few degrees if needed.
- Open: should the amber tag apply to every party buff, not only Fly and Wizard Eye? Should the medallions also be
  offered at the top bar's right end (an alternative seat), for players who keep the minimap off?

## Files

- `index.html`: the mockup (all states, both screen sizes, controls at the top).
- `previews/`: `01_none`, `02_typical`, `03_all`, `04_expiring`, `05_hover`, `05b_hover_expiring`, `06_hover_all`,
  `07_hover_member`, `08_menu_bottom`, `09_menu_bottom_turnbased`, `10_menu_bottom_turnbased_log`,
  `11_menu_bottom_log`, `12_menu_slim`, `13_default_turnbased_log`, `14_footprint_compare` (today's footprint as
  dashed red boxes), `15_1600_typical`, `16_1600_bottom_turnbased` (one row fits beside a one-member frame).
- `art/`: copies of the HUD art used (originals untouched) and two clean backdrops (today's bar and empty panels
  removed by `work/clean_backdrop.py`, so the mockup draws the bar itself).
- `work/`: `clean_backdrop.py`, `prep_art.py`, `capture.sh` (headless Chrome captures), `area.py` (the numbers above).
