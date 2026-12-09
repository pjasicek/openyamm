# Proposal C: Rosary and Astrolabe (buffs on the portrait ovals)

Issue #94 study, 7 December 2026. Mockup: `index.html` (serve the study folder, see the brief).

## The idea

Every buff orbits its owner.

- **Rosary (per member).** A member's personal buffs are small brass-rimmed beads (30 px at 1440p) strung along
  the outside of the **mana arc**, on an orbit concentric with the oval. The first bead sits exactly where today's
  blue-white star sits (lower right), and further beads climb up the right side towards 1 o'clock. Up to 8 beads;
  with 9 or more, 7 beads and a "+N" bead. They live entirely **inside the existing party frame**: they cost no 3D
  view at all.
- **Astrolabe (party).** Party-wide buffs are 40-px beads on a brass track around the **left side of the minimap**,
  from just under the clock (11 o'clock) down to just above the zoom "−" button (8 o'clock). A second, outer ring
  takes over when the first is full (the `all` case). The top left under the menu bar is left empty.

Same bead, two sizes, one rule: what belongs to a member hangs on that member's oval; what belongs to the party
hangs on the party's map.

Details that keep the count down:
- The six resistances fold into **one bead**: one resistance shows its gem large, two or three show the lit gems
  side by side, four or more show the six-gem rosette (unlit gems dark). The gems are crops of today's
  `obsidian_buff_resistances.png` atlas.
- Temporary stat boosts (Might … Luck) fold into one **brass chevron** bead; the popup lists which stats.
- Spell buffs have a **gold** rim, potion buffs a **pewter** rim.

## States in the mockup

`?state=` `none`, `typical`, `all`, `expiring`, `hover` (a member's list), `hoverparty` (the resistance bead),
`before` (today's screenshot). `&w=1600&h=900` switches to the 1600 × 900, one-member backdrop. `&ghost=1` outlines
today's panel area and the new bead area with their pixel counts. `&capture=1` hides the toolbar and shows the stage
at 1:1 (used for the previews).

## Before / after

| Element | Today | Proposal C |
| --- | --- | --- |
| Hero panel (resistances, Shield, Heroism, Haste, Immolation, Glamour) | 159 px square, top left | one bead each, Astrolabe; six resistances → one bead |
| Skull panel (Torch, Wizard Eye, Feather Fall, Detect Life, Stoneskin, DoG, PfM) | 159 px square, top left | one bead each, Astrolabe |
| Fly, Water Walk, Levitate, Fleet Foot, Lava Walk indicators | 127 px animated icons beside the skull | first beads of the Astrolabe (nearest the clock); the animation can keep playing inside the bead |
| Personal-buff star (lower right of each oval) | one 46-px medallion, hover lists all | replaced by the Rosary; its first bead takes the star's place |
| Recovery gem, selection diamond, HP/mana arcs, MAW counter gems | unchanged | unchanged (beads stay on the mana side, outside the arcs) |
| Top bar (gold, food, menu) | top left | unchanged (combinable with any top-bar proposal) |

## Screen area at 2560 × 1440 (100 % HUD)

Measured on `refs/current_5members_allbuffs_2560x1440.png` and the mockup's own numbers (`index.html` writes them to
`<pre id="measure">`; read them with `--dump-dom`).

| Case | Today | Proposal C | Freed |
| --- | --- | --- | --- |
| **all** party buffs, drawn elements | 2 × 159² + 2 × 127² = **82,820 px²** | 15 beads × 40² = **24,000 px²** | **58,820 px² (71 %)** |
| all, bounding box | 8–640 × 95–256 = 632 × 161 = **101,752 px²**, top left | 2072–2250 × 23–334 = 178 × 311 = 55,358 px², beside the minimap | 46,394 px² (46 %) |
| **typical** (Torch, Eye, Fly, Fire Res, Shield, Heroism), drawn | 2 × 159² + 127² = **66,691 px²** | 6 beads × 40² = **9,600 px²** | **57,091 px² (86 %)** |
| typical, bounding box | 8–492 × 95–256 = 77,924 px² | 2117–2250 × 54–280 = 30,058 px² | 47,866 px² (61 %) |
| Top left under the menu bar | up to 101,752 px² | **0 px²** | all of it |
| Personal buffs | 46 × 46 star inside the frame | beads inside the frame | 0 px² of 3D view either way |

Bead footprints are counted as full squares (the round beads cover about 79 % of that). The bounding boxes overstate
the cost of the Astrolabe: most of that box is the empty corner beside the round minimap, which is already HUD
territory.

## How it works

- **At a glance.** Beads are the spell icons, cropped round, at 30 px (members) and 40 px (party); the order is
  fixed (party: movement → senses → defence → offence; members: the `CharacterBuffId` order), so a bead never jumps
  when another one starts or ends. Zero buffs draw nothing; 3 buffs are 3 beads; 20 party buffs are 15 beads in two
  rings.
- **Hover.** Hovering any bead of a member opens one Obsidian popup above that portrait listing **every** personal
  buff with time left and source (potion), including those behind "+N"; the hovered bead's row is highlighted and the
  rows hidden behind "+N" start after a dashed rule. Hovering a party bead opens a popup to the left of the orbit;
  the resistance bead lists all six. A click on a bead behaves like today's star (consumed before portrait
  selection).
- **Expiry.** In its last ten game minutes a bead's rim becomes an **ember ring that drains** clockwise (the arc
  length is the time left out of ten minutes, so no total duration is needed) and the bead blinks, as Fly and Wizard
  Eye do today. Party beads also get a small time tag ("7m") outside the ring; member beads rely on the ring and the
  popup (no room for a tag between ovals). Shown for Fly (7m), Wizard Eye (3m) in `expiring` and for Fate in `all`.
- **Too many.** Members: up to 8 beads fit between the old star's place and 1 o'clock (9 slots exist, the top one is
  kept free near the selection diamond); 9+ → 7 beads + "+N". Party: ring 1 holds 7, ring 2 holds 8: 15 beads, which is
  exactly every party buff an MM6–MM8 party can have at once (20 kinds, the six resistances folded into one). The
  world-specific movement buffs (Levitate, MM9 Fleet Foot, Hesper Lava Walk) would overflow; then the last bead
  becomes "+N" as on the portraits, or the movement beads share one slot (only one movement mode is active at a time
  in practice).
- **1600 × 900 and small parties.** Everything scales with the party-bar and minimap scales; the one-member frame
  shows a 12-buff member (7 + "+5") without touching the end ornaments. Member beads are 19 px there.

## Native work

`assets_dev/engine/ui/gameplay/gameplay.yml`
- Replace `ObsidianPc1..5PersonalBuffs` (15.4-unit medallion) with an orbit description, for example one
  `ObsidianPcBuffOrbit` child per slot: bead 10 units, pitch 11 units, start 54° (below 3 o'clock), end −74°,
  1-unit gap outside the arc, cap 8. The same change for `ObsidianOverlayPc1..5PersonalBuffs` on the full-screen
  overlays (inventory, house dialogue), which share the split arcs.
- Retire `ObsidianHeroBuffPanel`, `ObsidianSkullBuffPanel` and the five `Outdoor*BuffIcon` elements from the
  gameplay layout; add `ObsidianPartyBuffOrbit` anchored to the minimap (its scale group): bead 40, pitch 44, ring 1
  radius = rim + 4 + 20, ring 2 = ring 1 + 44, angles 329°→247° and 326°→243° (clockwise from 12 o'clock).
  `ObsidianPartyBuffStrip` (the reserved timed strip) is unaffected.

`game/ui/GameplayBuffHud.*`
- A bead renderer: disc + icon + rim; rim = the existing `meter_arc` drawing with a 360° sweep (gold/pewter), or a
  partial sweep in ember for the drain. The resistance bead reuses the six `GameplayBuffHud*Resistance` atlas UVs.
- Orbit layout (walk the arc by arc length; a 40-line function) and hit testing per bead (circle test), feeding the
  existing popup code with a list instead of a panel.
- Keep the Fly / Wizard Eye blink rule; extend it to every bead (last ten minutes).

`GameplayUiRenderer.cpp` (portrait pass)
- Draw the member beads after the arcs and before the selection diamond; hit-test them before portrait selection,
  exactly as the star is today.
- Move `characterBuffIcon()` from `GameplaySoloHud.cpp` to shared code; the Rosary and the solo HUD then use one map.

New art (small): a glyph-free stat-boost chevron; better icons for buffs that today share one picture
(`sbdk07a` stands for Hammerhands, Pain Reflection and Vampiric Weapon; `sbb07a` for Regeneration; `sbl09a` for every
stat boost). Everything else is existing art.

Estimate: medium. No new screens, no new input mode; the risk is concentrated in hit testing beside the portrait
and in the overlay screens' copy of the portrait elements.

## Fit with the other HUD parts

- Party frame, end ornaments, recovery gem, selection diamond, MAW class-counter gems (left side): untouched.
- MAW map-progress tab (above the frame's right corner), status plate (centre above the frame): untouched, the beads
  stay inside the frame.
- Minimap tabs (combat log, formation, followers), follower panel, MM9 hireling rail: all below the minimap; the
  orbit stops above the "−" button.
- Turn-based dock and combat log (bottom left), Android touch groups (lower sides): untouched.
- Solo HUD: the top bar moves top right there, over the orbit's top beads; the solo unit frame already has its own
  buff rows, so the orbit is simply not drawn in a solo run.

## Weaknesses and open questions

- **Ownership at 3 o'clock.** A member's bead is 2 px from its own mana arc but only about 12 px from the
  neighbour's HP arc. The curve of the string and the fixed "always on the right" rule carry it, but a new player may
  hesitate. A thin brass thread joins the beads to help; a stronger cue (a faint tint of the oval's own rim) is
  possible.
- **Small icons.** 30 px beads (19 px at 1600 × 900) show colour and silhouette, not detail; several MM icons are
  busy paintings. The popup is the real reading surface. The HUD-size slider helps players who want them larger.
- **Busy corner in the `all` case.** Two rings of 15 beads beside the minimap read as a dense fan; the order is
  learnable, but it is denser than two panels. Typical play uses one ring.
- **Lost spectacle.** The big animated Fly and Water Walk indicators become beads; playing their animation inside
  the bead keeps some of it.
- **Resistance gem colours.** Today's hero panel puts Fire on the purple gem, Earth on red, Mind on gold and Body on
  green (`GameplayBuffHud.h` layer UVs vs positions). This mockup uses red Fire, cyan Water, blue Air, green Earth,
  purple Mind, gold Body. Which mapping is intended?
- Fixed order versus "soonest to expire first": fixed was chosen so beads never jump; the ember ring marks urgency.
- Touch (Android): a 30-px bead is a small target; tapping anywhere on a member's string should open the whole list.
- The mockup's backdrop hides today's panels by mirroring the sky next to them; the mirrored cloud is a mockup
  artefact.

## Files

- `index.html` – the mockup (states, sizes, freed-area overlay, measurements).
- `art/backdrop_2560.png`, `art/backdrop_1600_1member.png` – the reference shots with today's empty panels removed.
- `art/gem_*.png` – the six resistance gems cropped from `shared/art/obsidian_buff_resistances.png`.
- `previews/c_<state>_2560x1440.png` for every state, `c_all_ghost_2560x1440.png` and `c_typical_ghost_2560x1440.png`
  (freed area marked), `c_all_1600x900_1member.png`, `c_expiring_1600x900_1member.png`,
  `c_hover_1600x900_1member.png`.
