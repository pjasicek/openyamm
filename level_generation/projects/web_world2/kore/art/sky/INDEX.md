# Kore skies (lane T)

[`sky.yml`](sky.yml) holds Kore's presets and themes; lane W's build installs it as
`worlds/kore/rendering/sky/sky.yml` with each map's entry in `maps` (from `baseline/world/outdoor.yml`; lane T never
writes `maps`). First version 2026-12-05 (T0-2): plain colours from the intended views and the paintings s01 to s06,
no textures of Kore's own. Check offline with `art/tools/kr_sky_check.py` (the game disables the whole sky for every
world on one bad key), then in the game (`sky preset <name>`, the run log has no `kind=sky_presets` line).

A map entry needs only its theme: each theme pins its own preset. The held presets have one key (every value
constant), so the sky keeps its hour even before W-1 holds the clock; the lamp never moves (`sun_direction` fixed,
azimuth from east toward north as the bakes take it).

| Name | Kind | Look | Lamp (`sun_direction`) | Used by |
| --- | --- | --- | --- | --- |
| `kr_rind` | preset and theme | black (the views' sky about 7), hard stars, Kore's own star map `kr_rind_stars` (the galaxy arching overhead, never in a view's frame), aurora curtains on the ring `kr_ring_aurora` in the north and a soft green `rim_glow` under them, stars below the horizon | none | `kr_rind.blv`, `kr_p0.blv`, D01's and D03's sunless rooms, D03's Fin crown |
| `kr_first_morning` | preset and theme | pale blue vault, held 08:30 | due east, 40 degrees up, disc 2.4 degrees: [0.766044, 0, 0.642788] | `kr_firstleaf.odm`, `kr_p1.odm`, D01's window, D04's and D07's glass |
| `kr_last_afternoon` | preset and theme | peach-gold vault from the intended views (last_v1, v2, v6; wave 2), cream ribs paler than the vault (`cloud_shadow` [0.62, 0.36, 0.2], `cloud_lit` [0.95, 0.76, 0.54]), held 17:00; offline preview `output/kore/review/T/sky_last_preview_r2.jpg` | due west, 30 degrees up: [-0.866025, 0, 0.5] | `kr_lastleaf.odm` |
| `kr_first_crown` | preset and theme | `kr_first_morning` | due east, 4 degrees up: [0.997564, 0, 0.069756] | D06's crown |
| `kr_last_cab` | preset and theme | `kr_last_afternoon` | due east in the map, 30 degrees up: [0.866025, 0, 0.5] | D12's windows |
| `kr_sun_rail` | preset and theme | black, stars above and below (`kr_rind_stars`), no aurora (ring opacity 0), held noon | due east, 15 degrees up: [0.965926, 0, 0.258819] | D13 |
| `kr_midsummer` | preset and theme | black, stars above and below (`kr_rind_stars`), no aurora (ring opacity 0), no sun | none | D14 |
| `kr_first_summer` | preset and theme (`when_qbit` 121060) | base's day, dusk and dawn with a moving lamp; its own night (wave 4): s04's deep blue, stars through the cracked ice (`kr_night_ice`), the Skylight as the moon (`kr_moon_skylight`, 9 degrees) | as `kr_first_morning` | Firstleaf after the ending |
| `kr_last_winter` | preset and theme (`when_qbit` 121060) | as `kr_first_summer`, under the theme's pale grey winter grade (saturation 0.6, haze 0.15) | as `kr_last_afternoon` | Lastleaf after the ending |

The built sky's textures (`art/tools/kr_sky.py draw`, `cook`; lane W's deliveries row copies
`work/cooked/engine/rendering/sky/` into `worlds/kore/rendering/sky/`):

- `kr_sky_seams`: the panel-seam grid, a colour cloud layer (`mode: color`, speed 0) on the deck presets: four panels
  a repeat, a darker recess and a faint lit edge.
- `kr_ring_ribs` (Firstleaf; the lamp's rail at 40 degrees round the east) and `kr_ring_ribs_w` (Lastleaf; 30
  degrees round the west): the horizon ring, 4096 x 1024, up to 76 degrees. Round 2 (2026-12-05): the hull ribs are
  the hoops of a barrel vault over the deck, its axis north to south, seen from the deck's centre: circular segments
  springing from the east and west walls' tops (2,600 over the eye; crown 16,000 over them), hoops 6,400, 19,200 and 32,000 north and
  south of the centre (the last on the end walls). Their legs lean and curve toward the north or south as they climb;
  looking north or south shows nested arches. 3.0 degrees wide at the foot, 1.8 at 70 degrees; body grey 0.3 at half
  cover over the preset's `cloud_shadow` (a darker vault blue on Firstleaf, amber on Lastleaf, so the body reads close
  to the vault), one lit edge toward the deck's middle (grey 0.85 at 0.75, `cloud_lit`), a faint shaded edge. Round 3:
  the ring's foot is the far hull wall painted as seen from the centre (its top at the wall's true elevation per
  bearing from the deck's centre with the wall's top 2,600 over the eye, so it meets the real walls' tops seen from
  the terrace: 4.6 degrees at a wall's middle, 3.3 at the corners; pilasters every 6,400 with the hoops springing from
  every other one; joints and a coping line; faces lit by how they turn to the lamp), so where the real wall fades
  past the view distance the painted one takes over; the lamp's rail is a straight beam across the deck through the
  lamp, north to south (a great circle, straight in every view). `kr_sky.py preview <view>...` sets a view's painting
  beside the sky alone from its camera.

- `kr_rind_stars` (2026-12-05, after the Rind r4 G1 sheet): the Rind's star map, 4096 x 2048, no mips. At a held hour
  the stars' rotation is fixed (0 at 00:00), so the texture's own pole is the zenith whatever `pole_elevation_deg`
  says; base's `night_sky`, whose broad Milky Way circles its equator, therefore drew a milky haze along the horizon
  in every Rind view. This map keeps the band's knots and dust lanes without its broad glow, narrows it, and turns it
  to arch 75 degrees up, meeting the horizon at 137 and 317 degrees (between the views' frames), faded below 35
  degrees. Looking up from the Dock shows the galaxy overhead.
- `kr_ring_aurora`: the Rind's horizon ring (height 0.6, 37 degrees): three folded curtain ribbons of vertical rays
  with a wavy lower edge, gaps of dark sky between, strongest in the north. Its grey is the share of `cloud_lit`
  (green) against `cloud_shadow` (violet), its alpha the curtains' strength; the Rind has no clouds, so those colours
  are the ring's alone. They carry 1 / 0.3 (`AURORA_GREEN` [0.32, 2.9, 1.15]): the engine multiplies cloud colours
  by 0.3 on a moonless night (`SkyState.cpp` `MoonlessCloudLight`). Seen in the game:
  `output/kore/review/T/g1_rind_sky_r2.jpg`.

- `kr_night_ice` (wave 4, 2026-12-05): the after-ending star map, 4096 x 2048, no mips: base's point stars without
  their band, faint deep blue ice veils and warped crack lines built on the sphere (no pinching at the poles), even
  everywhere because the stars turn once a game day (their drift does not read). The two presets take base's
  zenith, horizon and fog tracks with s04's deep blue at 22:00 and 02:00 (`kr_sky.py night_tracks`; a child's keyed
  value replaces its parent's whole track). Seen in the game on kr_p1 after `reload map` with QBit 121060:
  `output/kore/review/T/w4_night_r1.jpg` (02:30 saturation 0.36, 23:30 0.50 and inside the look lock; was 0.20).
- `kr_moon_skylight`: the Great Skylight seen from the deck at night as the moon: an icy window disc, a thin alloy
  rim and eight wedge bars, cracks in the ice. The engine lights a moon disc by its phase (`fs_sky.sc` `moonDisc`), so
  the Skylight waxes and wanes like a moon (it drew as a crescent at 23:30); holding it full needs an engine key.
The after-ending presets (`kr_first_summer`, `kr_last_winter`) inherit `base`, so their ribs take base's cloud
colours until wave 4 gives them their own. The broken sky panel over the Fall is lane P's structure (plan 10.11),
not part of the tiling seam layer.

A map's entry (lane W writes it): `kr_firstleaf.odm: {theme: kr_first_morning, when_qbit: [{qbit: 121060, theme:
kr_first_summer}]}`; an open-sky BLV room may name its preset in its scene (`devdocs/INDOOR_OPEN_SKY.md`).
