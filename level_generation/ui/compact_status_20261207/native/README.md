# Final 3 in the game: the minimap cluster

Built on 7 December 2026 from the user's pick (`../final_3_minimap`, `party=composite&personal=star`), replacing the
top bar and the two buff panels under it. The user then asked for the plate and studs in solo play too ("it would
unclutter a lot"), and for the solo HUD's alert glow round the minimap in party play.

## What the game draws

| Part | Party play | Solo run |
| --- | --- | --- |
| Gold · time · food plate over the minimap (150 × 14 units) | yes | yes |
| Five command studs on the minimap's right rim (Books, Quick Reference, Statistics, Rest, Options) | yes | yes |
| Skull and armour-doll medallions on the left rim (33 units, rim 5 %, shown while a buff of their own is active) | yes | no: the unit frame's rows |
| Movement indicators (Fly, Levitate, Water Walk, Fleet Foot, Lava Walk) | 20 units, left of the plate | beside the unit frame, as before |
| Per-character buffs | today's star by each portrait | the unit frame's rows |
| Alert glow round the minimap (green, yellow, red, blue in turn-based; unlit when nobody can act) | the active member, else the first who can act | the member, as before |

Gold and food too wide for their part of the plate shrink to three quarters of their size, then shorten, rounded
down ("1.20M", "150M", "99.9k"); `gold_tour.yml` checks it (`captures/gold_*`).

Expiry: in a buff's last ten game minutes its medallion's rim turns amber and a tag under it shows the soonest such
buff's icon and time; Wizard Eye's layer and Fly's icon still blink (OY-508). A held aura (MAW) never warns. A
right-click on a medallion opens today's "Active Party Buffs" popup; MAW's click still opens the aura panel.

## Code

- `game/ui/MinimapClusterLayout.h`: the geometry, in `OutdoorMinimapFrame` units (the `minimap` HUD size group),
  checked by `tests/GameplayHudGeometryTests.cpp` ("The minimap cluster's plate, studs...").
- `GameplayScreenRuntime::minimapClusterRect`: the top bar's elements (ids, input, tooltips and touch regions
  unchanged) resolve onto the plate and the studs, the clock label into the plate's middle at 0.85 of its size, and off
  a solo run the buff panels onto the medallions and the movement icons beside the plate. The solo top-right bar, the
  minimap's 16-unit drop and the lower-rim clock plate are gone.
- `GameplayUiRenderer`: `renderMinimapAlertGlow` (was the solo-only glow) and `renderMinimapCluster` (plate, gold,
  food, studs); the layout pass skips the top bar (`GameplayHudLayoutEntry::topBar`) and the clock plate.
- `GameplayBuffHud`: `renderBuffMedallion` draws today's layers in today's order, each clipped to the round well with
  `GameplayUiRuntime::submitHudTexturedEllipseCropped` (the minimap's ellipse fan with a UV crop box), then the rim.
- Art: `make_art.py` paints `obsidian_hud_{stud,stud_hover,medallion,medallion_rim,medallion_rim_warn,ledger_plate}`
  from the mockup's CSS into `assets_source/engine/icons_x2`; `tools/cook_ui_textures.py` cooked the desktop set
  (Android not cooked: only on request).

## Checks

`run_tours.sh` (isolated 1600 × 900 runs, `party_tour.yml`, `solo_tour.yml`) and `click_tour.yml` (classic controls,
so the tour's click reaches the HUD) wrote `captures/`: no buffs, buffs ending soon, every buff, a stud under the
pointer, the medallion popup, a click on the Rest stud opening the rest screen, and solo with buffs and a hovered
stud. Not changed: the resistance gems keep today's colours (Fire purple, Earth red); the mockup's shared-buff chips
are not built (per-character buffs stay today's star).
