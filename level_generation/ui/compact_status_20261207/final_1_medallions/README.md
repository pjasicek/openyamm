# Final 1: Medallions (issue #94, the conservative combination)

Mockup: `index.html` (serve the study folder, open `final_1_medallions/index.html`). It keeps today's approved art:
the armour doll and the skull still show every party buff as a layer, only smaller and beside the minimap.

## What it combines

| Part | Taken from | Changes here |
| --- | --- | --- |
| Party buffs: two 90 px brass medallions (skull, armour doll) on the minimap's left rim, Fly and Water Walk as 60 px chips near the clock; hover flyout with both full panels and every buff, soonest first; click pins | Proposal D (code and art copied, adapted) | Colour-sense resistance gems (below); a pointer on the hovered medallion |
| Expiry on party buffs: amber rim and a "4m" tag on the clock-plate art; the Wizard Eye layer and the Fly chip blink as today | Proposal D | none |
| Per-member buffs: C's "rosary" beads (10 units, 30 px at 1440p) on the outside of the mana arc, the first bead on today's star seat, climbing | Proposal C (bead, orbit walk and thread code) | Capped at 3; with 4 or more: 2 beads and a "+N" bead (as B and E) |
| Expiry on a bead: the same amber rim as the medallions (blinks in game); a "+N" bead turns amber when one of the buffs behind it expires | new, matches D | C's draining ember ring dropped for one rule everywhere |
| Member popup: every personal buff with its time, "potion" marked, the rows behind "+N" set off by a dashed rule and a light band | Proposal C (content) | Drawn in D's Carved Obsidian popup box (reading surface, brass rails, frame corners), so both popups match |
| Top bar: slim strip at (0, 0), 588 x 51 (default) | Proposal D | none |
| Top bar option `?menu=bottom`: flush bottom-left; one row beside a narrow frame, two rows otherwise; the turn dock and the combat log stack on top | Proposal D | none |

## States

Buttons, or URL parameters:

- `state=none|typical|all|expiring|hover-party|hover-member`. `typical`: Torch Light, Wizard Eye, Fly, Fire
  Resistance, Shield, Heroism; Bless on two members. `all`: every party buff; members with 3 buffs (Fate expiring),
  6 buffs ("+4") and 2 buffs. `expiring`: `typical` with Fly 7m, Wizard Eye 4m and one Bless at 6m.
  `hover-party`: the flyout over `typical`; `hover-member`: the 6-buff member's popup over `all`.
- `menu=slim` (default), `menu=bottom`, `menu=classic` (today's bar, for comparison).
- Extras: `tb=1` turn-based dock, `log=1` combat log, `maw=1` MAW map progress tab, `status=1` status text plate,
  `ghost=1` today's footprint as dashed boxes, `flyout=1` / `pop=<member>` open a popup over any state.
- Screens: `w=1600&h=900&members=1` and `members=2`. The 2-member backdrop is stitched from the 5-member shot (same
  camera) with the game's own end-ornament sprite as the mask (`work/prep.py`).
- `capture=1`: no controls, for the previews.

## Before and after

| Element | Today | Final 1 |
| --- | --- | --- |
| Armour-doll panel (resistances, Shield, Heroism, Haste, Immolation, Glamour) | 159 px square, top left under the bar | 90 px medallion at the minimap's left rim (centre 2115, 306) |
| Skull panel (Torch, Wizard Eye, Feather Fall, Detect Life, Stoneskin, DoG, PfM) | 159 px square beside it | 90 px medallion above it (centre 2110, 193) |
| Fly, Water Walk (Levitate, Fleet Foot, Lava Walk) | 127 px animated icons beside the skull | 60 px animated chips on the rim near the clock (2206, 75 and 2159, 125) |
| Party buff times | hover popup per panel | hover flyout: both panels full size, movement indicators, every buff soonest first; click pins |
| Personal-buff star | one 46 px star at the oval's lower right | up to 3 beads from the star's seat up the mana arc; "+N" from the 4th buff |
| Personal buff times | hover the star | hover any bead: the member's whole list |
| Resistance gems | Fire purple, Water cyan, Air dark orb, Earth red, Mind gold, Body green | Fire red, Water cyan, Air gold, Earth green, Mind violet, Body dark orb |
| Top bar (gold, food, five commands) | 894 x 78 at (0, 0) | slim 588 x 51 at (0, 0); option: bottom left |

## Screen area at 2560 x 1440 (100 % HUD)

From `work/area.py` (today's panels at the `reference_width: 965` scale, 2.653; bar, minimap and frame at 3):

| | Today | Final 1 | Freed |
| --- | --- | --- | --- |
| Party buffs, `typical` | 66,885 px² | 19,800 px² | **47,085 (70 %)** |
| Party buffs, `all` | 83,100 px² | 23,400 px² | **59,700 (72 %)** |
| Party buffs, `expiring` (with two tags) | 66,885 px² | 23,625 px² | 43,260 (65 %) |
| Top bar | 69,732 px² | 29,988 px² (slim) | 39,744 (57 %) |
| **Buffs + bar, `typical`** | 136,617 px² | 49,788 px² | **86,829 (64 %)** |
| **Buffs + bar, `all`** | 152,832 px² | 53,388 px² | **99,444 (65 %)** |
| Buffs + bar, `all`, bar at the bottom left | 152,832 px² | 91,800 px² | 61,032; the top left is empty |
| Personal buffs | star inside the frame | beads inside the frame | 0 px² of 3D view either way |

Today's top-left block is 894 x 255 (228,123 px²) whenever both panels show; after the change the top left holds only
the 588 x 51 strip, or nothing with the bar at the bottom left. The medallions use a crescent beside the round minimap
(x 2065..2236, y 45..351) that the circle's corner already half blocks.

## Decision for the owner: resistance gem colours

Today's atlas (`obsidian_buff_resistances.png`) is mapped by slot order, which gives Fire the purple gem, Earth the
red one, Mind gold and Body green. Final 1 maps by colour sense: **Fire red, Water cyan, Air the gold orb (the
palest and the only yellow cell), Earth green, Mind violet, Body the dark slate orb** (the only cell left). The six
seats around the doll keep their shapes: the two tall seats take the two tall gems (Water cyan at the left, Fire red at
the top right, where Earth sits today), the four round seats take the round ones. Only the UV table changes in
`GameplayBuffHud.h`; no art changes. If the dark orb reads too dull for Body on the dark well, the one atlas cell
could be lightened into a pearl (a small art edit). The flyout rows keep the spell icons (`sbf03a` ...).

## Native work

Layout (`assets_dev/engine/ui/gameplay/gameplay.yml`):

- `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel`: 30 x 30, `scale_group: minimap`, seated on the minimap rim; a new
  ring/well asset (brass ring, dark well), or drawn by code like the meter arcs.
- `OutdoorFlyBuffIcon`, `OutdoorLevitateBuffIcon`, `OutdoorWaterWalkBuffIcon`, `OutdoorFleetFootBuffIcon`,
  `OutdoorLavaWalkBuffIcon`: 20 x 20 chips with the same ring; two seats, a "+1" mark for a third.
- `ObsidianPartyBuffPopup` becomes the flyout (content sized, placed left of the medallions). New
  `ObsidianBuffExpiryTag` (clock plate art, SMALLNUM).
- `ObsidianPc1..5PersonalBuffs` (and the overlay copies `ObsidianOverlayPc1..5PersonalBuffs`): from one star medallion
  to an orbit: bead 10 units, pitch 11, start 54° below 3 o'clock, cap 3, "+N" bead.
- `OutdoorTopBar`: a slim arrangement (children at 0.66, 19.5-unit command pitch) and the bottom-left arrangement
  (one or two rows), chosen by a new setting "Menu bar: Slim / Bottom left / Classic" in `settings_catalog.yml` and
  `settings_interface.yml` (desktop only; the solo HUD keeps its top-right bar).

Code:

- `game/ui/GameplayBuffHud.*`: `renderBuffPanel` draws into the well (content scaled about 0.4) with the ring on top;
  circle hit tests; the flyout reuses `renderBuffPanel` at full size and `sortedGameplayBuffs` for the rows; the
  expiry tag; the resistance UV table swap. The bead renderer (disc, icon, gold or pewter rim, amber when under
  `GameplayBuffExpiryWarningSeconds`), the orbit walk (about 40 lines) and the member popup list (the current
  personal-buff popup lines, including `gameplayPotionEffectLines`).
- `GameplayUiRenderer.cpp` (portrait pass): beads after the arcs, before the selection diamond; their hit test before
  portrait selection, as the star's is today. Move `characterBuffIcon()` from `GameplaySoloHud.cpp` to shared code.
- `GameplayScreenRuntime::resolveHudLayoutElement`: rim seats from `OutdoorMinimapFrame` instead of "below
  `OutdoorTopBar`"; the slim and bottom-left bar arrangements.
- `GameplayCombatLogPanel.cpp` and the turn dock: "above whatever stands in the bottom-left corner" (bar, then dock).

Estimate: medium. Every piece reuses existing drawing (layer panels, meter arcs, popups); the new parts are the ring,
circle hit tests, the bead orbit and the bar arrangements.

## Collisions checked

- Clock plate: the Fly chip clears it (D's 7 px); hero medallion clears the zoom "-" by about 19 px; tabs, follower
  panel and MM9's hireling rail are below y 438 and untouched (`15`, `16`: combat log tab shown).
- The flyout opens left of the medallions under the clock line; with all 21 buffs it is two columns, 2048 px right
  edge, 750 px bottom (`07`). At 1600 x 900 it stays on screen (`24`).
- MAW's map progress tab, above the frame's right corner, and the status plate (centre) never meet a bead: beads stay
  inside the frame (`03`, `02`, `13`, `22`, `32`). A member popup covers the status plate while hovered, as today's.
- Bottom left: two-row block 456 x 150 ends about 38 px before the five-member ornament; the turn dock and the combat log
  stack above it (`14`, `15`, `16`, `35`); one row fits beside a one-member frame at 1600 x 900 (`25`).
- Beads: the third bead ends about 15 px from the neighbour's HP arc (C's eighth bead came within 12 px of it at
  3 o'clock); the first bead clears the frame's bottom band.

## Weaknesses and open questions

- **Small at 1600 x 900.** Medallions are 56 px, gems about 10 px, beads 19 px and the tag digits about 10 px. You can
  see that something is on and what is about to run out, not which resistance; the flyout and popup carry the detail.
- **The top right gets busier**: minimap, clock, two medallions, up to two chips, the tabs. It reads as one cluster.
- **Times are not on screen** except the expiry tag; a player who wants them all pins the flyout.
- **Beads show the first buffs in CharacterBuffId order**, not the most urgent; an expiring buff behind "+N" only
  turns the "+N" bead amber. Should an expiring buff be promoted into a visible bead instead?
- **Icons shared by several buffs** (`sbdk07a` for Hammerhands, Pain Reflection and Vampiric Weapon; `sbl09a` for all
  stat boosts) look alike as beads; the popup names them. New icons would help (C's open point).
- **Body's dark orb** is the weakest gem on the dark well (see the decision above).
- The bottom-left bar only moves area (68,400 px²); slim is the space saver. Android keeps its own layout.
- Open: amber tag for every party buff or only Fly and Wizard Eye (today's blink rule)? A setting for players who
  keep the minimap hidden (medallions at the slim bar's right end)?

## Files

- `index.html`: the mockup (states, menu options, extras, three screens).
- `art/`: JPEG backdrops (`backdrop_2560.jpg` and `backdrop_1600_m1.jpg` from proposal D's cleaned shots,
  `backdrop_1600_m2.jpg` stitched), half-size panel atlases, 64 px spell icons, HUD pieces copied from proposal D.
- `previews/` (JPEG): `01_none`, `02_typical` (status plate), `03_all` (MAW tab), `04_expiring`, `05_hover_party`,
  `06_hover_member`, `07_hover_party_all`; bottom-left bar: `11_bottom_none`, `12_bottom_typical`, `13_bottom_all_maw`,
  `14_bottom_expiring_turnbased`, `15_bottom_hover_party_turnbased_log`, `16_bottom_hover_member_log`; slim with dock
  and log: `17_slim_turnbased_log`; `18_footprint_compare` (today's boxes dashed); 1600 x 900 one member:
  `21_1600_m1_typical`, `22_1600_m1_all`, `23_1600_m1_hover_member`, `24_1600_m1_hover_party`,
  `25_1600_m1_bottom_turnbased`; two members: `31_1600_m2_typical`, `32_1600_m2_all`, `33_1600_m2_expiring`,
  `34_1600_m2_hover_member`, `35_1600_m2_bottom_turnbased_log`.
- `work/`: `prep.py` (backdrops and art), `capture.sh` + `to_jpeg.py` (headless Chrome captures on port 8941),
  `area.py` (the numbers above), `crop.py` (close-up crops for checking).
