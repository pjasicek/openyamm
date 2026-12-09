# Final 2: Timed tray

Issue #94 study, final combination 2 of 2 (7 December 2026): the readable, modern option. Every party buff shows its
time left at a glance, personal buffs hang on their owner's oval, and the top left of the 3D view keeps only a slim
command bar (or nothing, with the studs option).

Open `index.html` served from the study folder
(`python3 -m http.server 8942 --bind 127.0.0.1 --directory level_generation/ui/compact_status_20261207`, then
`http://127.0.0.1:8942/final_2_tray/index.html`). Buttons and URL parameters:

- `state=none|typical|all|expiring|hoverparty|hovermember|shared`
- `menu=slim` (default) or `menu=studs`
- `w=1600&members=1` or `w=1600&members=2` (1600 x 900 with a one- or two-member party)
- `ghost=1` (today's footprint in red, this design's pieces in green, with the measured areas), `capture=1` (bare
  1:1 frame, used for the previews)

## What it combines

| Piece | From | What changed in the combination |
| --- | --- | --- |
| Party buff tray: square slots with the time under each, grouped Travel, Wards, Battle, Senses with thin brass dividers, left of the clock plate; 8 per row | E | Code and art reused as they were. Gems recoloured (below). |
| Six resistances folded into one six-gem slot (one ward shows its gem large) | E | Colour-sense gems |
| Wizard Eye as an eye jewel on top of the minimap rim | E (the reporter's MM6 idea) | none |
| Grouped hover popup with every party buff and its exact time; the hovered entry is lit | E | With the studs, the popup keeps 8 units clear of them |
| Expiry: amber rim and glow, draining sweep over the last ten minutes, blink (Fly, Wizard Eye) | E | none |
| Gold and food on the clock plate: `gold · time · food` | E | none |
| Five command studs on the minimap's left rim (`menu=studs`) | E | Now an option, not the default |
| Slim command bar in the top left (`menu=slim`, default) | A's 17-unit bar (buttons 17 x 16, pitch 17.6, 14-unit icons) and D's slim option | Holds only the five commands, since gold and food moved: 91 x 17 units (273 x 51 px) instead of A's 176 x 17 |
| Personal buffs as beads along the outside of the mana arc, from today's star upward, with a thin brass thread; gold rim for spells, pewter rim for potions; stat boosts as a brass chevron | C (rosary) | Capped at 3 beads; 4 or more show 2 beads and a "+N" bead. Bead 1 sits on today's star (45° on the orbit, within 3 units of `ObsidianPcNPersonalBuffs`' centre; C started at 54°, about 6 units off). Anything in its last ten minutes sorts first, so it is never hidden behind "+N". |
| Member popup: name, class, count, every personal buff with time and source; rows behind "+N" after a dashed rule | C | E's popup stone; buffs folded into the tray are listed too ("whole party") |
| Fold rule: a personal buff every member has becomes one tray slot with a party pip | E | Kept; it reads well (see `shared` and the two-member 1600 views) |

## Before and after

| Today | Final 2 |
| --- | --- |
| Top bar, top left, 894 x 78 px: gold, food, five commands | `slim`: five commands only, 273 x 51 px at (0, 0). `studs`: five round studs on the minimap's left rim. Gold and food on the clock plate either way |
| Clock plate, 58 x 14 units | Ledger plate 150 x 14 units: gold · time · food, the time still centred over the map |
| Armour-doll panel 159 px (resistances, Shield, Heroism, Haste, Immolation, Glamour) | One six-gem Wards slot, then Battle slots in the tray |
| Skull panel 159 px (Torch, Wizard Eye, Feather Fall, Detect Life, Stoneskin, Day of the Gods, Protection from Magic) | Senses and Battle slots; Feather Fall in Travel; Wizard Eye as the eye jewel on the map |
| Fly, Levitate, Water Walk, Fleet Foot, Lava Walk: 127 px animated icons beside the skull | First Travel slots, nearest the map, still animated |
| Panel hover popup (one panel's buffs) | One grouped popup with every party buff and its time |
| One personal-buff star at the oval's lower right | Up to 3 beads climbing the mana arc from the star's spot, "+N" beyond; hover lists them all |
| Minimap tabs, follower panel, MM9 hireling rail, status plate, MAW progress tab, turn-based dock, combat log | Unchanged and not touched (checked below) |

## Screen area freed at 2560 x 1440 (HUD size 100 %)

Measured by the page itself (hidden `#audit` block, `work/audit.sh`). Today's rectangles come from `gameplay.yml` and
the resolver (top bar 298 x 26 units at scale 3; panels and movement icons at the 965-wide reference scale), as in E.
Only the ledger's widening counts, because today's clock plate is already there. Beads sit inside the party frame and
cost the 3D view nothing.

| State | Today | Final 2, `slim` | Freed | Final 2, `studs` | Freed |
| --- | --- | --- | --- | --- | --- |
| none | 69.7k px² (top bar) | 25.5k (bar 13.9k + ledger 11.6k) | **44.2k (63 %)** | 24.6k (studs 13.0k + ledger) | 45.1k (65 %) |
| typical | 136.6k (bar, two panels, Fly) | 43.1k (+ 5 slots, eye jewel) | **93.5k (68 %)** | 42.2k | 94.5k (69 %) |
| all | 152.8k (bar, panels, Fly, Water Walk) | 71.0k (+ 14 slots in two rows) | **81.8k (54 %)** | 70.1k | 82.7k (54 %) |
| shared (Bless on all five) | 136.6k | 46.2k (6 slots, no beads) | 90.4k (66 %) | 45.3k | 91.4k (67 %) |

- **Top left:** today's HUD fills an 894 x 255 box (228k px²) there. Final 2 leaves a 273 x 51 bar (`slim`) or nothing
  (`studs`), in every buff state.
- If the game really draws the empty panels with no buffs (as `refs/current_5members_nobuffs` shows), today's `none`
  is 120.3k and `slim` frees 94.8k (79 %).
- The tray's bounding box is 315 x 61 (`typical`) and 474 x 129 (`all`), beside the minimap, mostly over sky.
- 1600 x 900 (studs; slim is within 0.4k): typical 53.4k → 16.5k, all 59.7k → 27.4k.

## Hover, expiry and many buffs

- **0 buffs:** no tray, no beads, no eye; the ledger and the command bar (or studs) remain.
- **3 buffs:** three slots, about 180 x 61 px. **20 buffs:** the six wards take one slot and Wizard Eye goes to the
  map, so every MM6-MM8 party buff fits in 14 slots, two rows of 8. A third row starts if a world adds more; past three
  rows the last slot becomes the existing `obsidian_hud_buff_overflow` "+N" (rule only, not mocked).
- **Personal:** 1-3 buffs are 1-3 beads; 4 or more are 2 beads and "+N". The "+N" bead turns amber if anything behind
  it expires (only possible with three or more expiring buffs, because expiring ones sort first).
- **Expiry (last ten game minutes):** tray slot gets an amber rim and glow, amber time and a dark sweep that drains
  the icon. Fly and Wizard Eye blink, as today. The eye jewel gets a draining amber ring. A bead's rim becomes an amber
  ring that drains. A folded personal buff expires like any tray slot (two-member `expiring` view). The captures freeze
  the blink on its lit frame.
- **Hover:** any tray slot opens the grouped party popup under the tray (Wizard Eye listed "(on the map)", folded
  buffs "(all N)"). Any bead of a member opens that member's popup above the frame, centred on the portrait and kept
  on screen.

## Fit and collisions (checked from the page's measurements and every capture)

- **Beads vs the next portrait:** the closest bead edge stays 21 px from the next portrait's HP arc at 2560 (3 beads,
  `all`) and 29 px at 1600 two-member. C's 8 beads came to about 12 px; the cap removes that problem.
- **Tray vs studs (`menu=studs`):** 56 px apart in `typical`, 29 px in `all` (the second tray row against the top
  stud) at 2560; 35 px and 18 px at 1600. No overlap. The grouped popup ends 24 px left of the studs.
- **Studs vs minimap tabs:** the lowest stud (Options) ends at y 339; the tabs start at y 445. No overlap. The tray
  and the slim bar are nowhere near the tabs, the follower panel or MM9's hireling rail.
- **Party frame side:** beads and the member popup stay inside or above the frame. The popup sits where the status
  plate is, as today's star popup does while hovered. Nothing of this design reaches the MAW progress tab, the
  turn-based dock or the combat log (bottom left).
- **Popups:** every popup in every capture is fully on screen (`inside: true` in the audit).
- **Honest note on density with `menu=studs`:** the top right then holds the tray, the ledger, the eye jewel, five
  studs, the map, its zoom buttons and the tabs. Nothing collides, and at 2560 it reads as one cluster, but in `all`
  it is the densest corner of the screen and the studs read as part of the buff display at a glance. At 1600 x 900
  the tray's second row comes within 18 px of the top stud. This is why `slim` is the default: the commands stay at
  the screen edge where players already look for them, and the top right holds only status.

## Resistance gem colours (decision for the owner)

Today's atlas mapping in `GameplayBuffHud.h` puts Fire on the purple gem, Earth on the red one, Air on the dark orb,
Mind on the gold orb and Body on the green gem. This mockup uses colour sense with the same six atlas crops:

| Element | Gem used here | Today |
| --- | --- | --- |
| Fire | red drop | purple rectangle |
| Water | cyan drop | cyan drop |
| Air | gold orb, paled towards ivory (pale yellow) | dark pearl orb |
| Earth | green rectangle | red drop |
| Mind | violet rectangle | gold orb |
| Body | dark pearl orb (the only one left; reads as "flesh-and-blood moonstone", acceptable but the weakest) | green rectangle |

The paled Air gem is a colour filter on the gold orb (done offline in `work/prep_art.py`); in the game it would be a
tinted draw or a recoloured copy of that atlas cell. Whatever mapping wins should be used everywhere (tray, popup
icons, any classic panel option).

## Native work

`assets_dev/engine/ui/gameplay/gameplay.yml`
- `OutdoorTopBar`: a slim variant, 91 x 17 units, with only `OutdoorOptionsBar` and the five `OutdoorButton*` children
  (17 x 16, pitch 17.6, 14-unit icons). `OutdoorGoldBar` and its children leave the bar.
- `ObsidianMinimapClockPlate` / `ObsidianMinimapClock` → `ObsidianLedgerPlate` (150 x 14, offset −46) with gold, time
  and food children (reusing `OutdoorGoldIcon/Label`, `OutdoorFoodIcon/Label` art and fonts).
- Studs option: `ObsidianCommandStud1..5` children of `OutdoorMinimapFrame` (17 units on a 72-unit radius at
  140°-200°), same actions as the `OutdoorButton*` elements, rim like `obsidian_hud_zoom_normal`.
- A setting "Commands: Slim bar / Minimap studs" in `settings_catalog.yml` and `settings_interface.yml` (desktop; the
  compact Android layout keeps its own command group).
- Retire `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel` and the five `Outdoor*BuffIcon` placements. Move and enlarge
  `ObsidianPartyBuffStrip` (it already has slot, art, timer and overflow children) to anchor left of the ledger, 8
  slots per row, 17 x 20.3-unit slots. Add `ObsidianMinimapWizardEye` (15 units) under the ledger.
- `ObsidianPc1..5PersonalBuffs` and `ObsidianOverlayPc1..5PersonalBuffs`: become bead 1 (10 units, centre at 45° on
  the orbit: oval rx 32.5 + 1.5 + 5, ry 40.7 + 1.5 + 5 units). Add bead 2 and 3 children at 11-unit arc pitch
  (precomputed offsets, so the code needs no trigonometry).

`game/ui/GameplayBuffHud.*`
- A `group` (Travel, Wards, Battle, Senses) on `GameplayBuffHudDefinition`; tray entries from every party buff with
  the six resistances merged; dividers; the six-gem slot reusing the `GameplayBuffHud*Resistance` UVs with the new
  colour mapping; expiry rim, sweep and amber text (the strip already has timers and expiry art).
- Movement indicators become the first Travel slots with their animated frames (`gameplayMovementIndicators` order).
- Wizard Eye jewel reuses `GameplayBuffHudNearEye`; `gameplayBuffIndicatorLit` drives its blink.
- One grouped party popup instead of per-panel popups.
- Bead renderer: disc + icon + rim (`meter_arc` with a 360° sweep in gold or pewter, a partial amber sweep for the
  drain), "+N" bead, stat chevron (new small art, or `sbl09a` as today's fallback).
- Fold rule (a `CharacterBuffId` every living member has, party of 2+) and the member popup reusing today's
  personal-buff lines (`gameplayPotionEffectLines`), with a divider before the rows hidden behind "+N".
- Move `characterBuffIcon()` from `GameplaySoloHud.cpp` to shared code so the beads and the solo HUD use one map.
- Retire `renderBuffPanel` and the layered panel art, or keep them behind a "Classic buff panels" option.

`game/ui/GameplayUiRenderer.cpp`: draw the ledger labels, the studs (option) and the beads after the arcs and before
the selection diamond; bead hit tests before portrait selection, as the star's today.
`game/gameplay/GameplayScreenRuntime.cpp`: drop the "below `OutdoorTopBar`" and "beside the skull" resolver cases;
the solo HUD no longer needs `SoloTopRightDrop` for the command bar in studs mode.

Estimate: medium. Most pieces exist (strip, timers, popups, expiry rule, star hit test). The risks are hit testing
on round studs and beads beside the portrait, and keeping the overlay screens' portrait copies in step.

## Weaknesses and open questions

- **Small art at 1600 x 900.** Tray timers are about 10 px tall, beads 19 px, the "+N" and fold pip digits very small.
  Readable as colour and count; the popups carry the detail. The HUD-size slider helps.
- **Beads read by colour.** 30 px beads (2560) show colour and silhouette, not detail; Hammerhands, Pain Reflection
  and Vampiric Weapon share one icon today.
- **Sorting.** Personal beads put expiring buffs first, then the fixed `CharacterBuffId` order, so a bead can move
  when something enters its last ten minutes. The tray keeps a fixed order inside each group.
- **Top-right density with studs** (see above). With `slim` the corner holds status only.
- **Fold rule edge cases:** a member who joins without the shared buff splits the slot back into beads; dead or
  stoned members probably should not block the fold.
- **Timers:** the page floors ("2h" for 2h 40m); the game's strip rounds up. Pick one.
- **Eye jewel** covers about 8 units of the map's north edge.
- **Solo HUD:** the unit frame keeps its own buff rows; should solo use the tray for one look?
- **Mockup artefacts:** the two-member 1600 backdrop is a composite (the one-member shot widened by one slot taken
  from the 2560 shot); a faint dirt seam shows just left of the left ornament. The 2560 backdrop's top bar and empty
  panels were painted out by E's script.

## Files

- `index.html`: the mockup (all states, both menus, three screen setups, footprint overlay, measurements).
- `art/`: only the images the page uses: spell icons and HUD pieces copied from `shared/art` and `proposal_e/art`,
  the six recoloured gem crops, `obsidian_hud_topbar_flat.png` (A's copy), and the JPEG backdrops
  (`backdrop_2560.jpg`, `backdrop_1600_1member.jpg` from E; `backdrop_1600_2members.jpg` built here).
- `previews/` (JPEG, quality 88):
  - 2560 x 1440: `f2_2560_{slim,studs}_{none,typical,all,expiring,hoverparty,hovermember,shared}.jpg`,
    `f2_2560_slim_all_ghost.jpg`, `f2_2560_studs_typical_ghost.jpg`;
  - 1600 x 900: `f2_1600_{1m,2m}_slim_{typical,all,expiring,hoverparty,hovermember}.jpg`,
    `f2_1600_{1m,2m}_studs_all.jpg`.
- `work/`: `prep_art.py` (art copies, gem remap, two-member backdrop), `capture.sh`, `audit.sh`, `crop.py`, `sheet.py`,
  `unused_art.py` (checks that `art/` holds nothing the page does not use).
