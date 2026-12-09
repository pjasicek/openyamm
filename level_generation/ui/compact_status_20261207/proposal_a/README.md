# Proposal A: around the minimap

Party-wide buffs leave the top left and gather round the minimap, which already reads as "the party's
state in the world". Each kind of buff gets a place that suits it:

- **Six resistance gems set into the minimap rim**, on its lower arc between the zoom buttons, as in MM6's
  stained-glass frames. Each element always sits in the same place, so you learn the positions as you learn the gem colours.
  Empty sockets are small dark recesses in the rim.
- **Wizard Eye is an eye hanging from the rim under the clock**, so it marks the minimap, the thing it changes.
  The monster markers it turns on appear on the map as today.
- **Every other party spell is a round medallion in a crescent outside the rim's left arc**, filling from
  the clock downwards in a fixed order: Torch Light, Detect Life, Feather Fall, Stoneskin, Day of the
  Gods, Protection from Magic, Shield, Heroism, Haste, Immolation, Glamour. There are 11 slots, one for each of these spells.
- **Movement indicators (Fly, Levitate, Water Walk, Fleet Foot, Lava Walk) stay animated** in the empty
  corner right of the clock: two side by side, a third below the second.
- **A slimmer top bar** in the top left: 176 x 17 logical instead of 298 x 26.
- **Per-character buffs keep today's star.** It now shows a count when a member has two or more buffs,
  and an ember glow when one of them has less than ten minutes left.

Open `index.html` (served, see the brief). Buttons and `?state=` switch between `none`, `typical`, `all`,
`expiring`, `hover` (the party buff list) and `hover_member` (one member's buffs). `?w=1600&h=900` shows
the 1600 x 900 screen with a one-member party. `?ghost=1` outlines today's top-left footprint in red.
Hovering any medallion, gem, the eye, a movement icon or a star in the browser opens its popup.

## Before and after

| Thing | Today | Proposal A |
| --- | --- | --- |
| Gold, food, 5 menu buttons | top-left bar 298 x 26 logical (894 x 78 px at 2560 x 1440) | same place, 176 x 17 logical (528 x 51 px). Buttons 17 x 16 with 14-unit icons, 8.4-unit digits |
| Resistances (6) | gems round the armour doll (hero panel, top left) | gems set into the minimap rim's lower arc, fixed places |
| Shield, Heroism, Haste, Immolation, Glamour | layers on the armour doll | medallions in the crescent |
| Torch Light, Feather Fall, Detect Life, Stoneskin, Day of the Gods, Protection from Magic | layers on the skull panel | medallions in the crescent (Torch Light also adds a faint warm haze on the rim) |
| Wizard Eye | eye in the skull's socket | eye on the rim under the clock |
| Invisibility | portraits | portraits (unchanged), and listed in the party popup |
| Fly, Levitate, Water Walk, Fleet Foot, Lava Walk | 48-unit animated icons beside the skull, top left | 20-unit animated icons right of the clock |
| Personal buffs | star at the portrait's lower right | same star, with a count badge and an ember glow when one is expiring |
| Hover | each panel opens its own list | any party mark opens one "Party buffs" list, shortest first, left of the crescent; the star opens the member's list above the party frame |

## Screen area freed at 2560 x 1440 (HUD size 100 %, scale 3)

Measured from the reference screenshots and the layout (`gameplay.yml`). "Today" counts the pixels of the 3D
view covered by the HUD pieces that change. "New" counts what the proposal draws over the 3D view. The gems sit
on the minimap ring, the count badges on the party frame, and neither covers any of the 3D view.

| State | Today | New | Freed |
| --- | --- | --- | --- |
| none | bar 69,732 + two panels 2 x 157 x 157 = 49,298 → **119,030 px** | bar 26,928 → **26,928 px** | **92,102 px (77 %)** |
| typical (3 medallions, eye, Fly, Fire gem) | 119,030 + Fly 144 x 144 = 20,736 → **139,766 px** | bar 26,928 + 3 medallions 5,095 + eye 2,907 + Fly 60 x 60 = 3,600 → **38,530 px** | **101,236 px (72 %)** |
| all (11 medallions, Fly + Levitate + Water Walk) | 119,030 + 3 x 20,736 → **181,238 px** | 26,928 + 11 medallions 18,680 + eye 2,907 + 3 x 3,600 → **59,315 px** | **121,923 px (67 %)** |

In the top left alone, today's HUD reaches down to y = 254 (the panels) and across to x = 894 (the bar). It now
ends at y = 51 and x = 528: the whole top-left corner below the slim bar is 3D view again, whatever buffs are on.
The minimap cluster grows by 62 px to the left (the crescent's outer edge at x ≈ 2070 instead of the rim at
2132) when 6 or more medallions are lit. With 0-3 medallions it grows only along the upper-left arc.
The top-right corner beside the clock (126 x 126 px) is used by movement icons only while one is active.

## How it reads with 0, 3 and 20 buffs

- **0**: the minimap looks as it does today, plus six small dark sockets on its lower rim, and a slim bar in the top left.
- **3**: a short arc of 2-3 medallions next to the clock, one lit gem, the eye. Visible from the corner of the eye,
  as the minimap is checked often anyway.
- **20+** (`all`): the crescent closes down to the lower-left, all gems are lit. The cluster is
  busy but stays inside the corner. The medallions are only 15.5 logical (46 px, 29 px at 1600 x 900), so the
  spell art reads by colour and silhouette more than by detail. The hover list gives the names and times.
- **Overflow**: the 11 slots fit every crescent spell that exists today. If a world or mod adds a "Special"
  buff, the 11th slot becomes a `+N` plate (`obsidian_hud_buff_overflow`) that opens the full list (not mocked).

## Expiry

- Any party buff in its last ten game minutes gets an **ember ring** (medallions), an **ember glow** (movement icons,
  star) and a small **minute tag** ("7m"). Today only Fly and Wizard Eye warn. This proposal warns for every party buff.
- **Fly and Wizard Eye still blink** (OY-508, `gameplayBuffIndicatorLit`), so the dangerous ones stand out from the
  merely low ones. In the mock the blink runs live in the browser and is frozen "on" in the captures.
- Gems blink as well in their last ten minutes (they are too small for an ember ring).

## Native work

Layout (`assets_dev/engine/ui/gameplay/gameplay.yml`):
- `OutdoorTopBar` and its children: 298 x 26 → 176 x 17. Gold/food icons 15 x 10.6, labels 30 and 14 wide,
  `OutdoorOptionsBar` at x 87 with 17 x 16 buttons (pitch 17.6) and 14 x 13.4 icons. The gold label should be
  content-sized (7-digit gold needs about 36 units). A divider before the buttons (`obsidian_value_divider`).
- New children of `OutdoorMinimapFrame` (scale group `minimap`, so HUD size scales them with the map):
  `ObsidianMinimapBuffSlot1..11` (precomputed centres on a 79-unit arc, 236° down to 113° in 12.3° steps,
  15.5 units), `ObsidianMinimapResistGem1..6` (on the 57-unit ring at 122.5° → 57.5°, sockets 7 and gems 12
  units), `ObsidianMinimapWizardEye` (19 x 17 at the ring's top), `ObsidianMinimapMovement1..3`. Precomputed
  offsets mean the code needs no trigonometry and the layout stays editable.
- Remove `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel`. `Outdoor*BuffIcon` keep their assets but resolve to the
  `ObsidianMinimapMovement*` slots (48 → 20 units).
- `ObsidianOverlayPc1..5PersonalBuffs`: add a `...PersonalBuffCount` text child (Lucida, about 5.5 units).

Code:
- `game/ui/GameplayBuffHud.h`: replace the Hero/Skull presentations with `Crescent`, `RimGem`, `RimEye` (Movement
  stays). The gem and eye layers reuse today's atlas UVs (`GameplayBuffHudFireResistance` ... and `GameplayBuffHudNearEye`)
  with new placements. `gameplayBuffPanelLayoutId` and the hero/skull layer passes go away.
- `game/ui/GameplayBuffHud.cpp`: `gameplayBuffHudEntries` fills the crescent slots in the fixed order and the gems
  by element. `gameplayBuffHudTarget` hit-tests slots, gems, eye and movement icons. The popup is one list sorted
  by time (today's `sortedGameplayBuffs`) anchored left of the crescent. A "low" flag (≤ 600 s) for every buff
  beside the existing blink rule.
- `game/gameplay/GameplayScreenRuntime.cpp` (`resolveHudLayoutElement`): drop the hero/skull anchoring below the top
  bar. The movement icons line up in the minimap slots. The touch-control list (line ~794) replaces the two panels
  with `OutdoorMinimapFrame` children.
- `game/ui/GameplayUiRenderer.cpp` (minimap drawing): draw order map → torch haze → rim → gem sockets/gems →
  eye → medallions → movement icons → tags. The star count and its ember glow go in the party overlay renderer.
- Art: one medallion ring and one ember ring (small PNGs in the Obsidian brass, like `obsidian_hud_zoom_normal`),
  round-cropped copies of the 24 `obsidian_buff_sb*` icons (offline, a script) so no shader mask is needed,
  and a gem-socket sprite. No new paintings.

Size: medium. The rendering is simple sprites, and the work is mostly moving entries and hit-testing. It touches the
buff HUD, the top bar layout, the touch list and the solo path.

## Risks and open questions

- **Gem colours.** The mock uses colour sense: Fire red, Water cyan, Air amber, Earth green, Mind violet, Body deep
  blue. Today's hero panel maps the same six gems differently (Fire purple, Earth red, Air dark blue, Mind amber, Body
  green). Was that deliberate? Whichever mapping wins, it should be the same everywhere.
- **Small medallions.** At 1600 x 900 they are 29 px. Glamour (a mouth) and Stoneskin read poorly. A bigger slot (17-18
  units) still fits if the crescent moves out to an 82-unit arc, at the cost of about 9 more pixels of width.
- **Crowded lower-left at 20 buffs.** The last crescent slots come close to the gem arc and the zoom-out button
  (clearance 4 units). The death-timer plate under the map (MAW's Beyond Madness) clears the last slot by 1 unit.
- **The clock corner.** The Wizard Eye mark touches the clock plate's lower edge on purpose. If the clock grows (a
  longer localized time format), the eye needs to move down 2-3 units.
- **Solo HUD.** It moves the top bar to the top right and the minimap below it. The crescent and gems follow the
  minimap there, but the movement icons would need to stay beside the unit frame as today (solo already has
  its own buff rows), or move under the relocated clock. Not mocked.
- **Turn-based dock, combat log, MAW progress tab, Android touch groups:** nothing in this proposal is near them. The
  follower panel and MM9's hireling rail open under the tabs at the right edge, clear of the crescent (which stays
  left of x = cx - 18 units).
- **Readability trade-off:** today's armour doll and skull show *which* buffs at a glance through illustration. The
  crescent is a list of icons, more compact but less characterful. Combining with another proposal's portrait
  ideas for personal buffs is natural: the star could become a short pip row if that proposal wins.

## Files

- `index.html`: the mockup. `art/`: copies and crops of the real art (no edits to originals). `backdrops/`: the
  reference screenshots with the old top bar and panels painted out from neighbouring sky.
- `previews/a_2560_*.png` (none, typical, all, expiring, hover, hover_member, footprint) and `previews/a_1600_*.png`
  (typical, all, hover).
- `work/prep.py` (backdrops and crops), `work/capture.sh` (headless Chrome captures).
