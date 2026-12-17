# Summoner HUD mockups (2026-12-10)

These mockups show how the Summoner's pets appear in the party HUD, the solo HUD, on Android and on a gamepad. Each
surface has three proposals, followed by a recommendation. The brief is
`devdocs/plans/summoner_implementation/MOCKUPS_BRIEF.md`, and the design behind it is `devdocs/hotn/CLASSES.md` ("The
Summoner") and `devdocs/plans/SUMMONER_IMPLEMENTATION.md`. This is a design study only: no game code was changed.

The user has since decided (10 December): the party HUD uses proposal A's pet badges, and pet orders are global, one
set for all of the party's pets. That work is in [Global pet bar](#global-pet-bar) below; its proposal G4 builds
the orders into the basebar itself. The user then chose G4 (10 December): the compass by default and the grid as the
alternative, a setting in Settings, Interface. The native build is `devdocs/plans/summoner_implementation/PHASE5_HUD.md`;
its fixes to the art (distinct order pictures, the compartment's rims level with the bar's edges) are done here. The first proposals stay
for the record, and the gamepad note now describes the global orders.

- **`viewer.html`** shows every mockup live, scaled to fit, with switches for view, state, width, party or solo, and
  menu open or closed. It has a link to full size, says what each view shows, and has the gallery of captures. It
  works as a static page from this folder.
- **`index.html`** is the mockup page itself (`app.js`, `icons.js`, `style.css`). Its URL takes
  `?view=party_a|party_b|party_c|solo_s1|solo_s2|solo_s3|touch_t1|touch_t2|touch_t3|global_g1|global_g2|global_g3|`
  `solo_sg|touch_tg|global_g4|global_g4g|touch_tb|gamepad|icons`, plus `&state=`,
  `&aspect=16x9|4x3|21x9|2x1|20x9`, `&mode=party|solo`, `&open=1`, `&zoom=1` (party and G4, 2×) and `&export=1` (the
  bare stage).
- **`captures/`** holds 118 JPEGs written by `shoot.sh`, and `manifest.js`, which the viewer's gallery reads.

All geometry is in HUD units of 1/480 of the screen height, taken from the game's own layout code:

| Element | Source |
|---|---|
| Basebar slots, arcs, aggro diamond and buff medallion | `OutdoorGameplayBasebar` |
| Minimap cluster and command studs | `OutdoorMinimapFrame` |
| Hireling rail | `Mm9HirelingRail`, the `mm9_hirelings_20261106` proportions |
| Unit frame, action column and rage arc | `SoloHudLayout.h`, `GameplaySoloHud` |
| Touch groups | `touch_controls.yml` |
| Ring | `GameplayMenuRing` (radius 150, buttons 78) |

The art comes from three places:

- **Obsidian pieces:** shipped ones from `assets_source/engine/icons_x2`, through `prepare_art.py`.
- **Pet faces:** cut from the HD masters of the installed pets. These are the Dire Wolf (`mm8_wolf`), Imp (`mm6_wdm`),
  Griffin (`mm7_m258`), Pit Fiend (`mm7_m178`) and Earth Elemental (`mm8_m504`).
- **Command, stance and spell icons:** glyph-free SVG illustrations in `icons.js`, shown on their own under the Icons
  view.
- **G4's compartment:** painted by Codex image generation (`art/g4/`, see [G4](#g4--built-into-the-basebar)).

All values are simulated.

## Party HUD

The split-arc basebar keeps its size and rules in every proposal. Each proposal shows the same four states:

- one Summoner with one pet;
- a Grandmaster Summoner with two pets;
- three Summoners with five pets: a dead pet with its summon cooldown, a pet at 22 % HP, a pet under attack, and all
  three stances;
- MM9 with two hirelings on the rail.

They are shown at 16:9, and the three-Summoner state also at 4:3 and 21:9, plus a 2× zoom. The pet bar has Attack,
Assist, Hold, Passive, Recall and the Summoner's summon spells. It belongs to the selected member when that member is a
Summoner. The combat log plate (the status plate) moves up to clear it.

| | What it shows | For | Against |
|---|---|---|---|
| **A · Medallions in the frame** | Up to two round pet medallions (12.4 units) in the gap beside the Summoner's portrait, inside the basebar. Each has an HP ring, a stance chip, the aggro ring, and a cooldown disc when the pet is dead. The pet bar is a crest of studs over the selected Summoner's portrait. | Needs no screen space at all. Each pet sits next to its owner. Widths, the minimap cluster, the hireling rail and touch layouts are unaffected. | The faces are small with five members, and the gap only holds two pets per Summoner. That covers the lasting pets (two at Grandmaster, or with Twin Bond), but not the timed Swarm or Champion, which are not drawn in the party views; in A they would need a timer pip on the owner's portrait. The crest covers a strip of the world above the portraits. |
| **B · Pet tabs over the portrait** | A small Obsidian tab rises over each Summoner's portrait, with its pets at hireling scale (20 × 27). The pet bar is a two-column grid in the bottom-right corner, headed by the owner's face. | The faces read better than A's, and pets stay with their owner. | The tabs add a band above the basebar, and the status plate climbs higher. The corner grid is far from the portrait and meets the right-hand touch group on Android. |
| **C · One pet rail** | All pets on one rail down the free left edge (the hireling rail mirrored, 34 × 46 faces), each tagged with its owner's face. The pet bar is a column of studs beside the owner's pets. | The largest faces. Scales to any number of pets. | Pets are far from their owners, so the owner tags are needed. With five pets the rail runs long. On Android it collides with the left button column, so the rail would have to move. |

**Recommendation: A.** It is the only proposal that adds nothing to the screen. It keeps the pet beside the person who
commands it, and the same medallions work unchanged on Android (T1 to T3 use them). Pet faces at 12 units are enough
for what they show: HP, a stance and a warning. The zoomed views show they still read at 16:9. The crest pet bar shows
only while a Summoner is selected. If the faces prove too small in play, B's tabs are the fallback.

## Solo HUD

These follow WoW's pet frame and pet bar, in the unit frame's language: medallion ring, coins and gems. The states are:

- one pet;
- two pets (Grandmaster, or Twin Bond from Master);
- a dead pet with its summon cooldown;
- Hold stance;
- the Command path's bond meter filling, and full (Feeding Frenzy ready);
- a timed Swarm and a Champion, with their timers.

| | What it shows | For | Against |
|---|---|---|---|
| **S1 · WoW pet frame** | A pet frame under the unit frame, right of the action column: face medallion with HP ring, name, HP bar, stance chip, and a timer bar for timed summons. A row of pet bar studs sits under the frames. The bond meter takes the rage arc's place round the hero's medallion and turns gold when Feeding Frenzy is ready. | It is what WoW players expect. It has room for name, numbers and timers, and the bond meter reuses an approved element. It moves right on Android to clear the Menu button. | Takes a strip of the upper left. Three frames (pet, Swarm, Champion) reach about a third of the way down the screen. |
| **S2 · Pet moons** | Small round medallions hang under the unit frame's box. The pet commands are keys 7 to 0 of the action column, and the bond meter is drawn round the first pet. | The smallest footprint, and no new bar. | Takes four of the ten action keys from spells. No names, numbers or timers. The bond meter on the pet is easy to miss. |
| **S3 · Bottom-centre pet panel** | Pet frames and the pet bar at the bottom centre, which a solo run leaves free, with the bond meter as a bar over the pet bar. | Close to the crosshair's line of sight, so the pet is visible while aiming. | Sits where the touch bar and the party basebar sit, so it cannot carry over to Android. It also covers the ground in front of the hero. |

**Recommendation: S1.** It is the frame the user pointed to, carries every state the design needs (timers, cooldown,
stance and aggro), and puts the bond meter in the rage arc's approved slot. It also carries over to Android with one
offset.

## Android

All three proposals keep the game's own touch layout: the left column (Menu, Inspect, Inventory, Turn Mode), Attack,
Spell and Quick Cast, and the menu ring's language. The command studs are hidden, as on touch screens. The party view
uses A's medallions, and the solo view uses S1's frames and the 2 × 5 solo touch bar. Each is shown at 2:1 and 20:9,
closed and open.

| | What it shows | For | Against |
|---|---|---|---|
| **T1 · Pet button and thumb fan** | An 80-unit Pet button above Spell. A tap sends the pets at the target. Holding it opens a fan of six 64-unit buttons under the thumb (stances inside; Recall and the summons outside), and the player slides to one and lets go. The game does not pause. | Fast, one thumb. Suits real-time fights. | Small targets (64 units) on a slide. No room for Mend Ally or per-pet choice. On 20:9 the outer arc nears the minimap. |
| **T2 · Pet button and pet ring** | The same Pet button, and the same tap. A long press pauses and opens the pet ring in the middle of the screen, like the menu ring: the pets' faces in the centre (tap one to command it alone), with eight 78-unit commands round them and Close below. | Large targets. It reuses the approved menu ring, and has room for every command, Mend Ally, both summons and per-pet orders. Pausing suits a touch player. | Two steps for a stance change, and the ring hides the view while open. |
| **T3 · Pet plates on the thumb** | No new button: the selected Summoner's two pets sit as plates over Attack and Spell. A tap cycles the stance and a long press opens T2's ring. | The pet frame and its control are one thing. Stance changes take a single tap. | Cycling stances blind is error-prone. The plates hold only two pets (no room for a timed Swarm or Champion) and crowd the Attack and Spell pair. Attack on a target needs the ring. |

**Recommendation: T2.** One new 80-unit button, a tap for the common order (attack my target), and a ring for
everything else at the menu ring's size and style. It works the same for party and solo, and for one pet or several
Summoners: the party ring commands the selected Summoner's pets, with the owner's face shown. T1's fan could be added
later as an option for players who want commands without pausing.

## Global pet bar

The user's decision, with the rules in `devdocs/hotn/CLASSES.md` ("How the pet behaves"): orders are global. One order
covers all of the party's pets, whoever summoned them, so there is no bar that moves with the selected member. The
five orders are:

| Order | Kind | On the bar |
|---|---|---|
| **Attack** | one-shot command: all pets attack the party's target | a plain button |
| **Defend** | mode, the default: pets fight threats only | lit while active |
| **Stay** | mode: pets stop where they are | lit while active |
| **Follow** | mode: pets follow and never attack | lit while active |
| **Recall** | free, 15 s cooldown: all pets jump back to their summoners | the cooldown as a dark wedge and seconds |

The party views keep A's pet badges without their stance chips, because the mode is now shown once, on the bar. The
bar shows only while the party has a pet. Each placement is shown with three Summoners and five pets (Defend lit,
Recall at 9 s) at 16:9, 4:3 and 21:9, and in the MM9 state with the hireling rail (Stay lit). The status plate shows
a long two-line message. In the game the plate is centred and at most 330.67 units wide, and the bar is checked
against that widest extent.

| | Where | Collisions checked | For | Against |
|---|---|---|---|---|
| **G1 · Docked on the basebar, left end** | A row of five 16-unit studs (102 × 26) standing on the basebar's top edge at its left end. Its right edge is 3 units left of the plate's widest extent, and its left edge lines up with the outer edge of the left end ornament. | Status plate: clear at its widest, at every width. Scroll socket: clear (the socket sits in the ornament's middle; the bar is above it). Minimap cluster and hireling rail: far away. Android: hidden on touch, and the left column ends before it anyway. | Right next to the pet badges, read left to right in order. One fixed spot for every party size and width. | Covers a 102 × 26 strip of the world above the left ornament. |
| **G2 · Column under the minimap cluster** | A column of the studs (26 × 102) under the minimap disc, left of the follower toggle and formation button. | Hireling rail: 3 units clear, which is why it cannot sit right under the two buttons, where the rail starts. Minimap and zoom buttons: clear. Status plate: far away. | Joins the other top-right controls (studs, follower and formation buttons). | Far from the pet badges at the bottom. It takes the right edge the hireling rail also needs, and in combat the eyes are on the party. |
| **G3 · Column on the right end ornament** | A column standing on the basebar's right end ornament. | Potion socket: clear (the column stands above the ornament's top). Status plate: clear. | Attached to the party frame, mirroring the scroll side. | A 102-unit-tall column over the lower right of the world. On a 2:1 phone the same place meets the Attack group, so it would not carry over if the bar were ever shown on touch. |

Of these three, G1 is the best: it sits beside the badges of the pets it commands, keeps one fixed place at every
width and clears the status plate at its widest, both sockets, the minimap cluster and the hireling rail. But like G2
and G3 it takes space above the party HUD, which the user does not want; G4 below does not.

### G4 · Built into the basebar (the user's pick)

**The user chose G4 (10 December):** the compass is the default, and the grid is its alternative, switched in Settings,
Interface. Both go native (`devdocs/plans/summoner_implementation/PHASE5_HUD.md`).

While the party has a pet, the basebar grows a carved compartment at its right end, between the last portrait and the
frame's right border, inside the frame's full height. Nothing stands above the bar. From the last portrait it holds:

- 10 units of the frame's interior, so A's pet badges beside the last portrait stay clear;
- a 10-unit divider pillar like the frame's borders, with brass capitals;
- a recessed stone panel (90 × 91) carrying the orders;
- 3 units to the right border.

Two layouts (views `global_g4` and `global_g4g`). The 47.52-unit portrait face is the scale reference:

| | The orders | Button size | Bar growth |
|---|---|---|---|
| **Compass** (default) | A brass medallion (86 units) with five wells: Attack in the centre, Defend top, Stay right, Follow bottom, Recall left. | Attack 29 units (0.61 of a face's width; 55 px at 900 p, 66 px at 1080 p). The four others 19.4 units (0.41 of a face; 36 and 44 px). G1's studs are 16. | 100 units |
| **2 × 3 grid** (the setting's alternative) | A plate of six square wells: Attack and Recall, Defend and Stay, Follow and a mode gem lit in the mode's colour. | All five 20 units (0.42 of a face; 37 and 45 px). | 69 units |

The states are the ones asked for:

- one member;
- three members, with Stay lit and Attack shown pressed;
- five members with three Summoners, with Defend lit and Recall at 9 s (and the same party on Follow);
- no pet, where the compartment is absent and the bar is today's.

Each state is shown at 16:9 with a long two-line status message, the three-Summoner state also at 4:3 and 21:9, and two
2× zooms of each layout. The lit button is the mode: a gold rim and the mode's colour behind the picture. Pressed is a
darker, sunken rim. Recall's cooldown is a dark sweep with the seconds left.

**What was checked:**

- **Status plate:** clear. It keeps its place 6 units above the bar at its widest of 330.67 units, and nothing of G4
  is above the bar.
- **Potion socket:** stays on the right ornament, which moves out with the bar. With five members the compass bar is
  546 units, 624 with the ornaments, so at 4:3 (640) each ornament has 8 units to the screen edge. The grid bar is
  593 with the ornaments.
- **Scroll socket, minimap cluster, hireling rail:** untouched.
- **Android:** on a 2:1 phone today's bar already ends where Attack and Spell begin, so a compartment at the right
  end would run into them. On touch (view `touch_tb`) it moves to the left end and the portraits stay where they are.
  The left ornament keeps 14 units from the left button column at 2:1, and 67 at 20:9.
  - The whole compartment (117 × 92 units) is one tap target. It shows the mode lit and Recall's cooldown, and a tap
    pauses and opens T2's ring with Defend, Stay, Follow and Recall.
  - Attack is a tap on the Pet button over Spell, which now always shows the claws. Attack takes one tap, with no long
    press.

**The art.** `art/g4/CODEX_BRIEF.md` and `art.json` asked Codex (`codex exec` through
`level_generation/creatures/claude_shared/codex_slot.sh`, `run_codex.sh`, five parallel workers) for these pieces, with
two reference sheets made by `make_refs.py` from the shipped Obsidian art (the basebar capture, its right end, the
socket ornament, the sockets, the frame pieces, the studs and touch plates, the action pictures):

- the compartment panel;
- the divider pillar;
- the compass medallion with empty wells;
- the grid plate;
- the button rims (normal, lit, pressed);
- five command pictures with no text.

Every selected piece has true alpha. Three had one second generation, as the brief allows: Stay (a corner of the
first was not fully transparent), the grid plate and the rims. The other versions are kept as `raw/*_alt.png`.

**The order pictures, second round.** In the first round Defend, Stay and Follow were three paw prints, the same
shape at the real size. `CODEX_BRIEF_GLYPHS.md` and `glyphs2.json` (`run_codex_glyphs.sh`, four workers, with the
first round as a third reference sheet) asked for two candidates each of a new Defend, Stay, Follow and Recall, as
bold outlines that read at 24 px. `compare_glyphs.py` draws them in a well under the rim, as the compass does, at 19.4
and 29 units on 1080p (2.25 px per unit) and on a 720p 4:3 screen (1.5), side by side with the first round:
`glyph_compare.png`. The picks:

| Order | Picture | Why this one |
|---|---|---|
| Attack | three claw gashes (first round, kept) | already distinct |
| Defend | an upright shield with an ivory cross (candidate b) | candidate a's dark shield face sinks into the dark well |
| Stay | an anchor (candidate a) | the planted banner is a small dark mark at 720p |
| Follow | an arrow with a trail of dots behind it (candidate b) | the paw trail reads as three blobs at 720p |
| Recall | an arrow curving back round a point (candidate a) | the boomerang path reads as a hook |

The touch ring (`touch_tg`, `touch_tb`) and the Pet button use the same pictures.

**The order pictures, third round (2026-12-12): Aggressive.** Defend became a two-state stance on the same button
(Defend and Aggressive; the user's request, a decider's ruling), so Aggressive needs a picture of its own:
the Defend shield made offensive. `CODEX_BRIEF_GLYPH_AGGRESSIVE.md` and `glyphs3.json`
(`run_codex_glyph_aggressive.sh`, three workers, the installed Defend and Attack pictures as references) asked for
three candidates. `compare_glyphs.py` adds them as its last row, after the installed Defend. The pick: candidate a,
three ivory claws with ember-red edges bursting from the shield's upper right edge. It reads as the Defend shield and
as an attack at 720p. Candidate b's single blade is a thin sliver there, and c's claws are too small. `make_masters.py`
makes `art/g4/glyph_aggressive.png`, `native/install_art.py` installs it as `obsidian_pet_glyph_aggressive`, and
`generation_runs.json` has the round's prompts and records. In Aggressive the button's light is ember red (0xc4553a)
instead of Defend's blue.

`make_masters.py` crops and scales the raws to 4.5 px per HUD unit (2× of 1080 p) as `art/g4/*.png`, and measures
the wells the buttons sit on into `masters.json`. Its `GLYPHS` table says which raw each order picture comes from.
`generation_runs.json` has both rounds' prompts and records, the installed pictures and why they were picked. No
piece was composited by hand.

**The bar's frame in the mockup** is cut from the capture of today's bar: the ornaments and borders, and one crop per
portrait. Under the compartment, the frame's top and bottom bands are copied unstretched from a portrait-free run of
the same bar, so they meet the bar's own bands with no step. Only the plain interior between them is stretched. The
pillar and the panel stand on the frame's inner edge, between its gold rails, 6.4 units in from the top and the
bottom, in both layouts.

**Recommendation: G4 with the compass, now the user's pick.** It needs no space above the party HUD. It is part of
the frame's own art, it shows only while there is a pet, and its buttons are larger than any of G1 to G3's (Attack
nearly twice a stud). The grid is the setting's alternative for a narrower bar: 31 units less, with equal 20-unit
buttons but no large Attack. Of the separate bars, G1 remains the best.

**Files for the native build** (all in `art/g4/`, true alpha, 4.5 px per HUD unit):

| File | HUD size (units) | Use |
|---|---|---|
| `panel.png` | 90 × 91.2 | the recessed panel, on the frame's inner edge |
| `pillar.png` | 10 × 91.2 | the divider pillar |
| `compass.png` | 86 × 86 | the compass medallion; wells in `masters.json` |
| `grid.png` | 59 × 86 | the grid plate; wells and gem in `masters.json` |
| `rim_normal.png`, `rim_lit.png`, `rim_pressed.png` | well ÷ hole (`masters.json`: 0.79, 0.68, 0.77) | the round buttons' rims |
| `glyph_attack.png`, `glyph_defend.png`, `glyph_stay.png`, `glyph_follow.png`, `glyph_recall.png`, `glyph_aggressive.png` | 0.74 of the well | the order pictures (Aggressive: the Defend button in its other stance) |

**Solo:** S1 with the same five orders as its pet bar row (view `solo_sg`). The pet frames lose their stance chips.
Summon Beast, Summon Fiend and Feeding Frenzy are spells and abilities, so they sit on keys 1 to 3 of the action column.
The bond meter stays in the rage arc's place.

**Android:** T2 updated (view `touch_tg`), with no desktop bar on touch (with G4, see above: view `touch_tb`):

- The 80-unit Pet button over Spell shows the current mode's icon, with a small claws pip.
- A tap is Attack.
- A long press pauses and opens the ring: Defend, Stay, Follow and Recall on its diagonals, each 78 units. Recall
  shows its cooldown on its button. All the party's pets are shown in the middle, with Close below.

It is shown for party and solo, at 2:1 and 20:9, closed and open.

## Gamepad

The Back layer (`devdocs/GAMEPAD.md`) is full today, so the proposal takes over two D-pad slots:

- **Back + D-pad right:** a tap is Attack (all pets attack the party's target), and a hold is Recall (15 s cooldown).
  This slot was Always Run, which stays a setting and a rebindable action.
- **Back + D-pad left:** a tap cycles the mode (Defend, Stay, Follow). A hold opens the pet ring with the four
  orders: the right stick points and A chooses, as in the quick item ring. This slot was Land: holding Fly Down
  lands, as on touch.

The summon spells go on the Back + A, B, X, Y quick spells. Orders are global, so there is no member to select first.

## What is not shown

- **No new game captures.** `tools/heavy.sh` never started a game during this session, because swap stayed more than
  half used (71 of 134 GB). The backdrops are composited by `make_backdrops.py` from earlier native captures of the
  same camera:
  - the HUD-less world from the solo study;
  - the five-member basebar, the minimap cluster and the solo unit frame from `compact_status_20261207`.

  As a result, the pets are not standing in the world. MM9 hirelings are drawn from the hireling study's proportions
  over the MM6 town, not captured in Sturmford. The 21:9, 2:1 and 20:9 worlds are the 16:9 capture scaled up.
  `tours/run_captures.sh` with `tours/*.yml` will take the real captures (party, solo, MM9; HUD on and off, each
  through `heavy.sh 6`) once the machine has room.
- Timed summons (Swarm, Champion) in the party views: only the solo views show them.
- G4's bar is cut and stretched from the capture of today's five-member bar, not drawn by the game: the seams
  between portrait crops and the stretched strip under the compartment show if you look closely. The slot crops
  of the one- and three-member bars come from the capture's first portraits.
- The pet's world-space nameplate, target ring and any Summoner-specific spellbook page are out of scope.

## Scripts

```
python3 level_generation/ui/summoner_hud_20261210/prepare_art.py      # art/ from the shipped pieces and HD masters
python3 level_generation/ui/summoner_hud_20261210/make_backdrops.py   # bg/ from earlier native captures
python3 level_generation/ui/summoner_hud_20261210/art/g4/make_refs.py # G4: the Codex reference sheets
bash level_generation/ui/summoner_hud_20261210/art/g4/run_codex.sh    # G4: the Codex image workers (raw/)
python3 level_generation/ui/summoner_hud_20261210/art/g4/make_masters.py  # G4: masters, wells, generation_runs.json
bash level_generation/ui/summoner_hud_20261210/shoot.sh               # captures/ and captures/manifest.js
node level_generation/ui/summoner_hud_20261210/check_viewer.mjs       # headless check: viewer.html and every view
bash level_generation/ui/summoner_hud_20261210/tours/run_captures.sh party:1600x900 solo:1600x900 ...  # real backdrops
```

`check_viewer.mjs` loads `viewer.html` in headless Chrome. It clicks every view, state, width, mode and menu switch,
loads every capture in the gallery and every `index.html` view in the manifest, and fails on any console error,
exception or failed load. The last run passed: 19 views, 113 switches, 118 captures, 118 views and 0 errors.
