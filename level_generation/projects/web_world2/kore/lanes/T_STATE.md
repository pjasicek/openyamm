# Lane T state (Kore's look)

Kept by lane T's worker at every step (plan rule 20, `T.md` section 9). A new worker can take over from this file.

## State

**Stint 7 stopped at a clean point, 19:25** (nothing running; every delivery recorded; requests below). **Stint 7** (session openyamm-37, from 2026-12-05 18:40): (1) Firstleaf round 1's G1 sheet (lane O's install, captures
of 17:59 on round 1e) with my look numbers, and K-36's far-wall check on `first_v1`; (2) Firstleaf's grounds (meadow,
loam, gravel still stock), plants and mist in the game against the views; (3) paint-overs of the west third's views;
(4) the G1 sheets of lane D's latest rounds (rind r6/r7, d02 r3 and on) as they land.

- 18:43 **G1 sheet of Firstleaf r1** (lane O's captures `output/kore/O/firstleaf/views/r1/`, copied to
  `output/kore/T/g1/firstleaf_r1/`; sheet `output/kore/review/T/g1_first_r1.jpg`): v1, v3, v5, v6, v8, v10, v12 pass
  the numbers; v2 and v7 miss on saturation (0.29 and 0.18 against 0.44 and 0.40), v4 on mean (108 against 139), v9 on
  bright share, v11 on mean (139 against 110: the maze's hedges are not built). The numbers hide what the eye sees:
  (a) **the deck's walls draw flat grey** (`first_v2`'s wall median [122, 119, 115], saturation 0.07, from an albedo
  of [160, 148, 134]; the painting's lit wall [198, 182, 158], 0.21): the east-facing west wall should take the lamp
  (40 degrees due east) and draws as if lit by the sky alone. Read in the engine: a decoration model's light is one
  probe sampled from its bounds' centre with a line of sight to the probe grid (`OutdoorRenderer::updateDecorationModels`);
  with no visible probe within 2,048 it gets a quarter of the sky light and no sun. The hull wall module's centre is
  inside its body, with the land behind the wall raised to 32 under its top: very likely no probe sees it. Testing in
  the game (sun strength 0 and 2 on v2). (b) **v1's valley is washed pale**: the far clip is 3 (Studio's cap, lane
  O's stand-in), so the hill at about 30,000 is already in the last fog band (from 55 % of 48,576), and the mist layer
  (`maps/firstleaf/atmosphere.yml`: near-white [236, 244, 240], visibility 7,000 at 1,024, the valley floor's height)
  whitens every long ray over the floor. (c) The lawn ground draws [97, 107, 56] against the painting's [140, 141, 53].
- 18:46 **Firstleaf at K-36's 4 queued** (heavy slot PID 1828272, script `output/kore/T/g1first/run.sh`, log
  `output/kore/T/logs/g1first_run.log`): the 12 views at 4 (`video.view_distance` 21,589 = 16,192 x 4 / 3, as lane O's
  measure.py sets it), v1 at 4.4, v1, v2, v3, v8, v12 at 4 with mist off; diagnostics: v2 with the baked sun at 0 and
  2, v1, v2, v3, v12 with plants off. Captures `output/kore/T/g1first/{vd4,vd44,vd4nomist}/`.
- 19:10 **What washes and flattens Firstleaf (read in the game and the engine; runs 1 and 2, `run2.sh`)**: the `sky`
  line reads `foggy=1 fog=12452..24712 cloud_cover=0.74`. (1) **The petals are an `always: ash` spell, and an ash
  spell carries cloud cover 0.6 + 0.4 x peak = 0.74** (`WeatherModel.cpp` `spellCloudCover`; Lastleaf's leaves 0.72),
  whatever its look's `haze: none`. (2) **Clouds dim the bake**: `applyOutdoorWeatherLighting` scales the baked sun
  by 1 - 0.7 x 0.74 = 0.48 and the sky by 0.815: hence the flat grey light (v2's wall [122, 119, 115] in the bake's
  "sun"; the sun term measured with `config set baked_sun_strength` 0/1/2: wall 92/122/143, lawn 91/107/119 green).
  (3) **The one-entry ladder fogs on any cloudy day**: `weatherLadderFog`'s threshold is `stateCount / 3` in integers,
  0 for continent 9's one entry (`skies: [kr_first_morning]`, my stint-2 advice, proven then on a clear day only), so
  position 0.74 gives fog 12,452 to 24,712: everything past 12,000 washes to the sky colour (`sky fog 60000 64000`
  clears the valley at once: `output/kore/T/g1first/diag2/02-v1_fogfar.png`). Not mist (mist off changes little,
  `vd4nomist/`), not the far clip. (4) My neutral sky fill (`ambient_tint` [1.2, 1.08, 0.96], overlay
  `output/kore/T/overlay_s7_sky/`) changes nothing measurable: not adopted.
- 19:12 **K-36's far wall on `first_v1`**: at 4 the Season Lock wall is 63,700 from the camera, 98 % of the far clip
  (64,768): the steep fade (`skyFogRatio`, from 55 %) draws it 99.6 % sky colour; **it is lost in the last fog band**
  even with the ladder fog removed (`output/kore/T/g1first/farwall_fogfar.jpg`, contrast-stretched: a faint panel grid
  only). At 4.4 it would still be 86 % fogged (`vd44/`), at 5 about 54 % (a pale band), at 5.5 about 31 %. The
  horizon ring's painted far wall shows only where the wall lies past the far clip. Fallback 4.4 does not rescue it.
- 19:13 Run 3 queued (`output/kore/T/g1first/run3.sh`, log `output/kore/T/logs/g1first_run3.log`): all 12 views at 4
  as they would draw without the petals' clouds (baked sun x2.07, sky 2.45, ladder fog pushed past the clip), v1 at 5.
- 19:20 **Run 3 read** (sheet `output/kore/review/T/g1_first_r1_clear.jpg`; captures `output/kore/T/g1first/clear4/`):
  without the clouds the valley is clear and green and the light has a direction, but **no decoration model loaded**
  (lane P's `kr_planter_urn_broken.glb`, Requests), so its v1, v2, v6 lack trees, rail and pylons. Measured with the
  clouds off against the paintings: v2's wall [144, 138, 129] sat 0.12 (painting [198, 182, 158] 0.21), lawn
  [113, 125, 63] ([140, 141, 53]); v12's frost [163, 172, 182] ([187, 191, 202]); v3's loam [67, 53, 40] ([82, 67, 51]);
  v1's flagstones [173, 161, 145] ([161, 143, 123]: now bright enough). So after the cloud fix my grounds and the
  hull wall still read a fifth dark and the wall grey.
- 19:25 **My fixes from it** (all mine): (1) **Grounds** (`art/tools/kr_terrain.py`, `art/terrain/world.yml`
  rewritten): meadow and clover (124/128, 138/136, 54) -> (148, 150, 48); loam (100, 80, 60) -> (120, 100, 74); frost
  the row's own -> (230, 234, 242). (2) **Frost grass** whitened (`art/tools/kr_plants.py` `rime`: cell 10 of
  `art/plants/kr_plants.png` from [170, 162, 150] with pink stems to [206, 211, 217]; the other 15 cells
  byte-identical). (3) **The hull wall** (`kr_hullpn`, `kr_hullms` v2; specs in `art/textures/specs.yml`, refs
  cropped from first_v2 and first_v3, `pics/st_cream_v2`, `st_cream_v3`, `st_moss_v2`, `st_moss_v12`): v1's 2 x 2
  rounded bevelled panels drew as a grey grid of tiles and v1's moss as a band of ivy rosettes (wallpaper); v2 is
  big smooth warm-cream ashlar slabs in two staggered courses, thin joints with moss (tone luma 170), and the moss
  face the same slabs with moss drifts and damp streaks (luma 140). Main passes accepted (Codex 2); seam passes
  running (log `output/kore/T/logs/s7_hull_seam.log`).
- 19:27 **Paint-overs of the west third** (Codex 4; over `diag2/02-v1_fogfar.png` (models, no ladder fog),
  `diag2/04-v2_sun16.png`, `05-v3_sun16.png`, `06-v12_sun16.png`): **`first_v1`, `first_v2`, `first_v3` accepted**
  (`art/look/paintovers/first_v*_paint.png`; the obelisk and floating slab painted as the First Tree, the far wall a
  pale band; the wall cream with moss and ivy; green saplings for the pink stand-ins, dark loam). `first_v12` round 1
  kept v1's lattice band on the walls' lower third (the fault being fixed): round 2 running (log
  `output/kore/T/logs/paintover_first_v12_r2.log`; round 1 kept in `output/kore/T/paintovers/first_v12_the_fall_r1/`).
- 19:40 **`first_v12` round 2 accepted** (no lattice; bright frost with a frosted fringe, the snow column, cream walls
  with ivy): all four west-third paint-overs are targets now (`art/look/paintovers/first_v{1,2,3,12}_*_paint.png`;
  lane O's `sheet.py` puts them in the middle column). **`kr_hullpn` and `kr_hullms` v2 finished and installed**
  (seam passes, depth passes registered, classes `bright_metal`; luma 170 and 140, mean [184, 168, 147] and
  [153, 138, 116]; repeats `output/kore/review/T/repeat_kr_hullpn.jpg`, `repeat_kr_hullms.jpg`: staggered ashlar, no
  grid of squares). Lane W's sync took them, the grounds, the frost grass and the aurora into the root at 19:01 to
  19:09 (checked by md5).
- 19:45 **G1 sheets of lane D's latest rounds** (captures copied to `output/kore/T/g1/<map>_r<n>/`):
  `output/kore/review/T/g1_rind_r10.jpg` (v4, v5 pass; v2 the aurora over a third of the frame, v6 dark 30 % with the
  curtains at one side, v7 saturation 0.43; v1 the Dock's plate a tan slab where the painting's deck is cyan-lit ice;
  v3 the miniature a block-out), `g1_d02_r5.jpg` (all four pass; **my drawers draw two to three times too small**:
  d02_v4's stacks show about 8 rows a storey, ours about 25), `g1_d04_r3.jpg` (v1, v4 pass; the dado now one even
  green; v2 the palms lime (lane P), v3 bright share), `g1_d01_r5.jpg` (v1, v2 pass; v3 the miniature a flat block-out
  under haze).
- 19:47 **Lane D's requests of 19:00 taken**: (1) four floor keys for the Rind's ground layers, **`kr_rgice`,
  `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack`** (new set `rind_ground` in `art/textures/faces.yml`, role floor, never on a
  wall; placeholders in both tiers and masters in `assets_source` carry each layer's mean colour; `INDEX.md`
  rewritten). (2) The heated track: keep your tint 0.5 (it is a layer multiplier in your file; the painting's track is
  a dark wet plate). (3) The verdigris girder face: not made yet (Next). (4) The aurora: **raised** (`kr_sky.py`
  `AURORA_HEIGHT` 0.6 -> 0.82, curtains based 19 to 31 degrees up instead of 9 to 19, the envelope's peak at bearing
  65 degrees, between north and north-east, where rind_v2's and rind_v6's paintings put it); drawn, written, cooked;
  in-game check queued (`output/kore/T/g1rind/run.sh`, overlay `output/kore/T/overlay_s7_rind/`, captures
  `output/kore/T/g1rind/aurora/`). **D02's drawers v3** (2 x 4 a tile, each drawer 128 x 64; `kr_radrred` from it)
  generating (`output/kore/T/g1first/drawer_chain.sh`, log `output/kore/T/logs/s7_drawer_chain.log`).
- 19:10 to 19:25 **Checked in the game and closed**: (1) the hull v2 in Firstleaf (`output/kore/T/g1first/fix1/`,
  `fix1_quad.jpg`): warm cream ashlar, the moss band calm, no wallpaper; v2's wall [159, 153, 140] (clouds off) where
  v1 drew [144, 138, 129]. (2) My ground targets do not reach the game until lane O reruns its materials step (its
  `kr_firstleaf.yml` carries the tints); previewed with that file's tints scaled (`output/kore/T/overlay_s7_terrain/`,
  `fix2/`, sheet `output/kore/review/T/g1_first_s7_fix2.jpg`): lawn [126, 134, 59] against [140, 141, 53]; frost
  [197, 207, 221], a little bright and blue, so frost's target toned to (222, 220, 222) and `world.yml` rewritten; the
  Nursery's brown ground did not move (not the loam layer: lane O). (3) The Rind's aurora round 2 (rim glow faint:
  width 110, height 9, colour [0.015, 0.11, 0.05]; `output/kore/review/T/g1_rind_aurora4.jpg`): v2's middle black, v6
  passes; accepted. (4) `kr_radrawr`, `kr_radrred` v3 and `kr_ragird` finished and installed (repeats in
  `output/kore/review/T/`). (5) The orchestrator's 19:55 note on the root's real folders: my tools write only into
  `art/`, `assets_source/` and my own overlay folders (real copies); `kr_terrain.py write --root` only reads the root.

**Stint 6 stopped at a clean point, 18:20** (nothing running; every delivery recorded; requests below). **Stint 6** (session openyamm-37, from 2026-12-05 17:24): (1) G1 sheets and paint-overs as captures land (lane D's
rind r4, d01 r3, D02, D04; lane O's Firstleaf west third), K-36's far-wall check on `first_v1` once Firstleaf is
installed; (2) wave 4's Sunworks set to finished; `kr_load_sunworks`, the remaining loading pages, the certificate;
(3) Lastleaf's leaves, grain and grounds once lane O builds it; (4) the icons' second pass for bosses lane C has
accepted.

- 17:27 **G1 sheet of the Rind r4** (lane D's captures of 17:21, copied to `output/kore/T/g1/rind_r4/`; sheet
  `output/kore/review/T/g1_rind_r4.jpg`): v4 and v7 pass. **My fault found**: base's `night_sky` drew a milky
  purple-grey haze over every view (sky median 59 to 71 against the paintings' 7 to 44): at the Rind's held 00:00 the
  stars' rotation is 0, so the texture's own pole is the zenith whatever `pole_elevation_deg` says, and its broad
  Milky Way circles the horizon where every view looks; the gradient's "black" (linear 0.004 to 0.02) also drew as
  25 to 32. None of the seven intended views paints a band (only `s01` and my v1 paint-over do). Lane D's points: v1
  a raised slab of near-white plates fills the frame's lower third (mean about 200; the painting's plates are dark
  and cyan-lit); v2, v5, v6 the ice ground and walls are flat mid blue where the paintings' are bright snow and ice
  (with the sky right, v4 to v6 now fall short of their paintings' mean: 71, 73, 61 against 99, 104, 106); v3 the
  miniature is a block-out; v6 the fins carry no lit cyan edge (lane P's model).
- 17:30 **Sunworks round A** (9, Codex): `kr_swgold`, `kr_swmirr`, `kr_swcomb`, `kr_swgril` (seven slots, reads
  right), `kr_swdeck` (twelve holes a side), `kr_swring` (stack of four), `kr_swshut`, `kr_swdoor`, `kr_swgate`: all
  accepted; family words and 11 specs in `art/textures/specs.yml` (tones from LOOK.md section 5; refs cropped from
  board t07 and views d14_v2, d14_v3, d13_v2: `pics/sw_*`). Seam passes of the 7 tiles accepted; all 9 finished (deck
  gain 0.48 to reach 115).
- 17:39 **The Rind's night rebuilt** (`art/tools/kr_sky.py`: `draw_rind_stars`, `draw_aurora`): `kr_rind_stars`
  (base's night sky with its broad glow subtracted, the band narrowed round its middle, re-projected to arch 75
  degrees up and meet the horizon at 137 and 317 degrees, between the views' frames, faded below 35 degrees);
  `kr_ring_aurora` (a horizon ring of three folded curtain ribbons, rays, a wavy lower edge, gaps of dark sky,
  strongest in the north; grey = share of `cloud_lit` green against `cloud_shadow` violet, the Rind having no
  clouds); the black darkened (zenith 0.0006 to 0.0013, horizon 0.002 to 0.0036; `fog` kept); `kr_sun_rail` and
  `kr_midsummer` keep the stars without aurora (ring opacity 0); the cook draws star maps, rings and moons without
  mips. Modelled offline first (scratch `night_model.py`, matched to the r4 capture's sky).
- 17:45 **Rind sky round 1 in the game** (overlay `output/kore/T/overlay_w4_rind/`, tour
  `output/kore/T/w4/rind_sky.tour.yml`, sheet `output/kore/review/T/g1_rind_sky_r1.jpg`, no sky warning): black sky
  with folded green curtains in the north and no haze (darkest cell 11 to 14, paintings 7 to 24). The curtains drew
  at a third of the views' green (median 57 against 78 to 109): the engine multiplies `cloud_lit` and `cloud_shadow`
  by 0.3 on a moonless night (`SkyState.cpp` `MoonlessCloudLight`). Round 2: colours carry 1/0.3
  (`AURORA_GREEN` [0.32, 2.9, 1.15], `AURORA_VIOLET` [0.5, 0.17, 0.87]; the loader allows 4), alpha x1.2, the fast
  wobble of the lower edge calmed (hard vertical cuts); modelled at median green 77 to 106. Run queued
  (`output/kore/T/w4/run_rind2.sh`, log `output/kore/T/logs/w4_rind_sky2.log`, captures `output/kore/T/w4/rind_sky2/`).
- 17:47 **Round B and pictures** (Codex): `kr_swcalm`, `kr_swfrst` accepted (seam passes running, log
  `output/kore/T/logs/w4_seam_b.log`); **`kr_load_sunworks`** painted, finished and framed
  (`art/ui/install/icons_x2/kr_load_sunworks.png`: the orrery hall of d14_v2, the gantry over black space through the
  far arch); **`kr_relic_petal` redone** against lane C's accepted Pale Lady (C-12: pure orchid-white curved raptorial
  blades): a curved serrated mantis forearm blade on a brass-banded grip (`kr_ui.py icons gen --ref`, new: an extra
  reference image; ref `art/ui/refs/pale_lady_attack.png`), cut into `ldagger3`'s canvas; the Mycelial Net agrees with
  the Thawed (C-09, frost-rimed koi: cold threads in a frosted oval), kept; `kr_typeseed_mantis` follows no body. The
  certificate's Codex session running (`art/ui/certificate/BRIEF.md`, `run_codex.sh`, copied from Hesper's and
  pointed at Kore: "KORE" plaque, the garden deck's first night in faded sepia from `s04_night_garden`).
- 17:52 **Rind sky round 2 in the game** (`output/kore/review/T/g1_rind_sky_r2.jpg`; captures
  `output/kore/T/w4/rind_sky2/`): **accepted**: the aurora's curtains where the views paint them (north, 15 to 35
  degrees up), the sky black, no haze; v4 and v7 pass. With the sky right, v4 to v6 fall short of their paintings'
  mean (71 to 76 against 99 to 106): the ice and snow ground and walls are flat mid blue (lane D: the Rind ground
  layers, the light on the courts). Lane D reinstalled the Rind at 17:41 between my two runs (v2, v3 changed). The
  root already carries the new sky (lane W's build reads `art/sky/`; rebuilt 17:41 and 18:02).
- 17:53 **The certificate**: candidate B accepted (the hull ribs as nested vault arches over the tree, the lamp post
  and the stream; text zone mean 230, 5th percentile 206, paler than Hesper's 225 and 197; the mark's spot plain;
  bars flat grey): `art/ui/install/icons_x2/krwinbg.png` (1280 x 960), `art/ui/certificate/krwinbg_640.png`,
  `completion_block.yml` (lane W's block, the text a proposal).
- 17:55 **Sunworks finished and installed** (13 faces, `art/textures/INDEX.md` 98 of 99 finished, only `kr_railblk`
  transparent by design): saturation solved against the refs (mirror 0.91, comb 0.85, deck 0.74, ring 0.93, shutter
  0.93, door 0.86, gate 0.79, frost 1.3; gold, grille and calm 1); `kr_swring` unstacked; module tiles aligned
  (`kr_swgril` left unaligned: its seven slots are not on the 64 grid); depth passes all 11 keep their layout;
  `kr_tex.py mat` now wraps a depth pass's offset by the face's module (`kr_swmirr`'s -507 px of a 512 module was
  +5); `kr_swfrst`'s frost plaster at luma 180 (7 %). Drawn: **`kr_swpane`** (`kr_tex.py panes`: calm pale glass,
  a polished gold frame on the tile's edges; the glass is `polished_stone`, not `glass`, which glows indoors) and
  **`kr_swseam`** (`kr_tex.py trims`: a glowing gold channel between thin dark lips and drawn alloy in the calm
  wall's colour); `glow_kore.txt` gains `kr_swcomb`, `kr_swseam`. Repeats `output/kore/review/T/repeat_kr_sw*.jpg`.
  Seen in the game (`kr_testview.py --set sunworks`, new): `output/kore/review/T/testview_sunworks.jpg`: cream alloy
  with gold lines reading as metal, calm panels, perforated gantry floors, gold shutters. Accepted.
- 18:00 **The turned year's night drawn** (`kr_sky.py`: `draw_night_ice`, `draw_skylight_moon`, `night_tracks`):
  `kr_night_ice` (base's point stars without the band, faint deep blue ice veils and warped crack lines built on
  the sphere, even everywhere, since the stars turn once a game day); `kr_moon_skylight` (the Great Skylight as an
  icy window disc, alloy rim, eight wedge bars, 9 degrees); `kr_first_summer` and `kr_last_winter` take base's
  zenith, horizon and fog tracks with s04's deep blue at night (a child's keyed value replaces the parent's whole
  track). Modelled offline beside s04. In-game run queued (`output/kore/T/w4/run_night.sh`, overlay
  `output/kore/T/overlay_w4_night/`, tour `output/kore/T/w4/night3.tour.yml`). The moon disc is lit by its phase
  (`fs_sky.sc` `moonDisc`), so the Skylight waxes and wanes like a moon (Requests: orchestrator, lane E).
- 18:05 **The orchestrator's questions** (lane D's): (1) `kr_raglass` opacity 0.12 in `faces.yml` (was 0.3: the pale
  pane, luma 205, laid a white haze over the miniature; at 0.12 rind_v3 and d01_v3 keep their colour, the glass read
  by its frames); `kr_swpane` 0.35 -> 0.2 by the same measure (judged again on D13). Lane D drops its override.
  (2) LOOK.md section 5: glass faces (panes and glazing laid translucent) do not count toward the 45 % share.
- 18:07 **G1 sheets of lane D's wave 1 round** (captures copied to `output/kore/T/g1/`): `g1_d01_r4.jpg` (v1, v2
  pass; v3 miniature block-out, hazy sky), `g1_d02_r2.jpg` (v1 passes; v2 to v4 flat light, darkest cells 116 to
  120 against 104; v2's tubes glow near white, 12.8 % over 215), `g1_d04_r1.jpg` (v1, v4 pass; v2 128 against
  157), `g1_rind_r5.jpg`. **My faults found and in hand**: `kr_radrawr` drew as busy blue frost-fern tiles (the
  views paint many small pale drawers with handles): v2 brief, accepted (4 x 8 cream drawers, dividers on the 128
  module, frost on the top edges, one index light a quarter), saturation 0.6, depth pass running; then `kr_radrred`
  from it. `kr_ghdado` drew as a two-green checkerboard (its brief asked tile-to-tile variation): v2 accepted (one
  even bottle-green glaze), seam pass running.
- 18:20 **Done since**: `kr_radrawr` v2, `kr_radrred` v2 (rolled onto its 128 module by hand: its alignment was weak),
  `kr_ghdado` v2 finished with relief and classes and installed (repeats `repeat_kr_radrawr.jpg`, `repeat_kr_radrred.jpg`,
  `repeat_kr_ghdado.jpg`); a `state.json` race of my own (a seam pass and a finish saving at once) lost the dado's
  seam record: repaired by hand, the stale depth pass stopped (my own PIDs, checked), rerun alone; from now on one
  `kr_tex.py` job at a time. **Paint-overs accepted** (LOOK.md section 7): `d02_v1`, `d02_v3`, `d02_v4`, `d04_v1`
  (round 2), `d04_v2`, `d04_v3`, `d04_v4`, `rind_v5` (round 2; round 1 painted the ice as sea). **Icons**:
  `kr_relic_plume` (a phoenix feather from d07's Sunbird) and `kr_relic_bullhorn` (the First Bull's horn in brass bands
  on a belt) final for wave 4 (`art/ui/INDEX.md`). The turned-year night seen in the game
  (`output/kore/review/T/w4_night_r1.jpg`): deep blue, stars through the ice, the Skylight moon (a crescent: phases).
  `kr_sky.py cook` now stages and renames.

**Stint 5 stopped at a clean point, 17:24** (nothing running; every delivery recorded; requests below). **Stint 5**
(session openyamm-37, from 2026-12-05 16:38): (1) resume what is in flight (honey and sap round 2, the
Heartwood and Comb test views, `kr_grpier` v2, the flute wall's judgment); (2) the after-ending night proof, reading
`sky` after the wait; (3) G1 sheets and paint-overs as captures land (lane D's rind r4, d01 r2, D02, D04; lane O's
Firstleaf); (4) wave 3's Granary to finished, then Lastleaf's remaining materials. The machine is short of memory:
heavy jobs queue long (at 16:38 eight jobs waited for Kore's three slots), so work that needs no game run goes first.

- 16:43 **Why the night never showed (stint 4's run)**: read in the engine. The sky re-selects its theme every frame
  from the party's quest revision (`SkyState.cpp` `update`), so a QBit set live does switch the theme; but the clock
  the sky reads is `shownGameMinutes()`, held at 08:30 until weather.yml's `until_qbit` chain is re-resolved
  (`OutdoorWorldRuntime::refreshStoryWeather`), and that runs only in `applyEventRuntimeState`, after a map event run
  by the scene (a click, a timer, a load). The console's `event` and `qbit` commands run outside the scene and never
  call it, and a screenshot tour freezes the world update. So in a tour the hold is never released and the sky stays
  at 08:30 under either theme (shot 2 of stint 4 was faintly bluer: the summer theme's `sky_tint`). Lane O's P10
  passes because its scenario's events go through the scene. New proof tour `output/kore/T/w2/night2.tour.yml` (root
  as built, which since lane W's 16:18 rebuild carries the moving-lamp themes and `kr_p1`'s `until_qbit` chain): part
  1 sets the QBit live and reads `time`, `sky`, `weather status` 20 s later; part 2 runs `reload map` with the QBit
  set (the load resolves the chain) and shoots 02:30, 05:30, 14:00, 20:50, 23:30 with `sky` after each settle.
  Folded into the queued `output/kore/T/w2/run2.sh` (after honey and sap, same slot).
- 16:47 **Granary judged and finished** (no game run needed): `kr_grflut` v2 (exactly eight flutes, FFT of the column
  profile, no ends) and `kr_grpier` v2 (six flutes, the collar, no ends) accepted; seam passes of `kr_grflut`,
  `kr_grpier`, `kr_grband` v2, `kr_grcalm`, `kr_grroof` (5, Codex) accepted; all 13 finished. `kr_grgate`'s 6:5 crop
  cut the frame's top and bottom: the spec now `squeeze: true` (the whole square return resized to 6:5; rivets barely
  oval, frame and chaff kept). Saturation factors solved per face against its reference crop
  (`art/tools/kr_satsolve.py`, the tone's own operation; doors and gates against the mean of `gn_flut` and
  `gn_band`): tile 0.85, seed 0.97, belt 0.93, vent 0.84, door 0.88, gate 0.84, flutes 0.93, pier 0.97, roof 0.96,
  band 0.93; chaff 0.85 by eye (its words: pale gold, never neon); grate and calm wall 1. `kr_grband`, `kr_grbelt`
  unstacked (joints found at contrast 3.5 and 3.0); `kr_grgrat` keyed (53 % opaque) and despilled; module tiles
  aligned (`kr_grgrat`'s v phase weak, harmless on a uniform grate). Depth passes of all 13 running (log
  `output/kore/T/logs/w3_height.log`).
- 16:48 **Lane W's 16:18 and 16:38 rebuilds landed** in the root: Heartwood and Comb faces, the round-2 liquids, the
  sky with the moving-lamp themes, `kr_furrow` and `kr_compost` in the library, `mapLoadingScreens` for D05 and D06.
  `kr_terrain.py write` rerun: Lastleaf's furrow and compost grounds now name `kr_furrow` and `kr_compost` (tints
  1.6 to 2.3 over the painted layers' own colour); `art/terrain/world.yml` rewritten (lane W's next build copies it).
- 16:56 **The Granary set is finished and installed** (13 faces with relief, classes and glow; runtime tree and
  masters in `assets_source/worlds/kore/textures_x4/`; `glow_kore.txt` gains `kr_grvent`, `kr_grchaf`;
  `art/textures/INDEX.md` rewritten: all 13 `finished`). Depth passes of all 13 read beside their colour (all keep
  their layout; the two trims' rivets and pins register; `kr_grbelt` takes its relief from the master's brightness,
  as `mat` chose). Class rules fixed before install: `{warm}` called the warm cream brass or glow (the vent lit 68 %,
  the pier 65 % brass), so `kr_tex.py` class tests may now combine keys (all must hold) and have `sat` (HSV
  saturation): the vent's lit gaps and backlit leaves `{dark: 135, sat: 0.6}` (40 %), brass on pier, roof, door and
  gate `{dark: 125 or 110, sat: 0.62 or 0.6}` (20 to 33 %); the gate's base is painted (its leaves are cream).
  `kr_grcalm` flattened (spread was low already, 0.009 -> 0.003). Repeats
  `output/kore/review/T/repeat_kr_gr*.jpg` (flutes and pier repeat with no ends; the band keeps one doubled rivet
  from its seam pass, minor). In the game: `kr_testview.py --set granary` (new set; `tour --in-slot` runs inside a
  slot already held) appended to the queued `output/kore/T/w2/run2.sh`.
- 16:57 **Kore's three heavy slots are held by jobs waiting for memory inside `tools/heavy.sh`** (two lane C Blender
  layouts since 15:32 and 16:06, lane D's d01 bake since 16:35: each needs its cap plus 24 GB available and swap under
  half; at 16:57 29 GB were available and swap stood at 64 of 127 GB). So no Kore heavy job can start, mine included
  (a game run needs 30 GB available and swap under half), until swap falls below half. Orchestrator (Requests).
- 16:58 **Wave 3 goes on without the game: the Rot set and `kr_ghalga`.** Family words and ten specs in
  `art/textures/specs.yml` (tones from LOOK.md section 5; refs cropped from board t06 and views d10 and d09:
  `pics/rt_*`, `pics/gh_alga_*`); `kr_rtveil` painted on magenta, to be keyed with a floor alpha (new `kr_tex.py key
  --floor N`: the holes keep alpha N under a blur of the strands' colour, for a face the map lays translucent, as
  faces.yml lays the veil at 0.6). Round A (10, Codex) all accepted: loam with mycelium webs, the lace veil, glowing
  pale green caps on dark earth, wet stone with moss, compost with small bones, the spore sacs, the root trim, the
  root ceiling, the woven-root door, algae-dulled tiles; finished (the door) or rolled; seam passes and then
  `kr_rtgate` running (log `output/kore/T/logs/w3_rot_b.log`).
- 16:58 **Wave 3's three loading pages** generating (`kr_ui.py` PAGES `kr_load_granary` from d08_v2, d08_v1, the
  d08 concept; `kr_load_rot` from d10_v4, d10_v1, d10; `kr_load_lastleaf` from last_v1, last_v6, l01; log
  `output/kore/T/logs/w3_pages.log`).
- 17:01 **The three pages painted and framed** (one round each): `art/ui/install/icons_x2/kr_load_granary.png` (the
  chute hall: fluted pillars with verdigris collars, a stream of grain into a floor hatch, vents glowing amber),
  `kr_load_rot.png` (the Glowcap cathedral: pale glowing mushroom pillars, lace veils, compost mounds, mist),
  `kr_load_lastleaf.png` (the mown swath to the Combine between standing grain, poplars and the red wood, ribs
  over an amber vault); 1280 x 960, lower fifth calm and dark, the bar's frame drawn in. `art/ui/INDEX.md` names
  their maps (lane W, Requests).
- 17:04 **Rot round B**: seam passes of 9 accepted; `kr_rtgate` returned square: `squeeze: true` as `kr_grgate`;
  all ten and `kr_ghalga` finished. `kr_rtveil` keyed `--floor 40` (66 % strands, holes at alpha 40, i.e. 0.09 laid
  at 0.6; composited over a brown room it reads as gauze) and its pink cast from the magenta removed by one channel
  gain to the board's cream (`art/tools/kr_veil_tint.py`, noted in its spec). Saturation solved against the board
  (`art/tools/kr_satsolve.py`, moved from scratch with the veil script): loam 0.95, stone 0.95, compost 0.78, sacs
  0.83, trim 0.67, roots 0.61, door and gate 0.62 (the Rot's rooms are 0.21 to 0.37), `kr_ghalga` 0.93; trim
  unstacked, `kr_ghalga` aligned (four tiles each way). Depth passes of all 11 running (log
  `output/kore/T/logs/w3_rot_height.log`).
- 17:06 **Heartwood seen in the game** (swap fell under half at about 17:02 and the queue moved;
  `output/kore/review/T/testview_heartwood.jpg`, MM6's sci-fi.blv with the set swapped in): the bark walls read as
  deep ridged bark (its lichen reads a little like pale blossom), the sapwood vaults as pale grained wood, the grown
  floor swirls with no planks, the root trim as a twisted rope band. Accepted; the amber windows were out of these
  shots (seen in D06). The Comb's view and `run2.sh` (liquids round 2, the night proof, the Granary view) queue next.
- 17:12 **The after-ending night is proven** (`run2.sh`, root as built; log of the run
  `/tmp/openyamm-desktop-kore-T-night2-glg1qyug/game.log`; sheet `output/kore/review/T/w2_night_r2.jpg`). (1) **The
  theme switches while the map is loaded**: 20 s after `qbit set 121060` the `sky` line reads `preset=kr_first_summer
  theme=kr_first_summer` (it read `kr_first_morning` before), so there is nothing to ask of lane W. (2) What stays
  held in a tour is the weather chain: the clock keeps showing 08:30, the petals keep falling (`weather status`
  `shown_ash=0.41`), because the console's `qbit` and `event` run outside the scene and the tour stops the world
  update, so `refreshStoryWeather` never runs; in play the ending's event runs through the scene, and lane O's P10
  scenario shows the release live. (3) **After `reload map` with the QBit set** the chain resolves at load: no petals
  (`then: {}`), the clock free, `night=1` at 02:30. The turned year reads: 02:30 night with stars and the galaxy
  over the vault, the ribs dark (mean 62 against s04's 59; its saturation 0.20 against 0.52: the painting's night is
  a deep blue, wave 4's `kr_night_ice` and a bluer night tint), 05:30 dawn with the lamp low in the east under a rose
  vault, 14:00 a deep summer blue (s05) with the ribs pale, 20:50 a rose and violet dusk, 23:30 stars and base's moon
  (wave 4: the Skylight moon). Note for testers: a tour proves a QBit's weather release only with `reload map`.
- 17:12 **Liquids round 2** (sheet `output/kore/review/T/w2_liquids_r2.jpg`): honey now draws as honey (median [144,
  109, 63] in kr_p0's cool grey pool room, its glossy skin mirroring the room, against d05_v2's lit channels): the
  colour is near its ceiling, the rest is the room's light, so **honey is settled** (re-judged in D05's amber light).
  Sap drew median [209, 134, 54] against d06_v3's [211, 118, 4] (red and green right, blue 50 over, the tinted
  ramp's highs peach): round 3 `[244, 122, 4]` in `art/liquids_kore.yml` (D06 is not built yet, so no bake is
  stale); its check is in `run3.sh`. Coolant settled in stint 4.
- 17:12 **Comb and Granary seen in the game** (`output/kore/review/T/testview_comb.jpg`, `testview_granary.jpg`): the
  cells read as honeycomb with depth, the capped cells glow gold on the ceilings, the wax walls plain gold; the
  flutes read as fluted cream ceramic with crazing and moss, the brass band, the threshing tiles with chaff, the
  roof panels with their brass strips. Both accepted. One open point: in the sci-fi.blv room of spawn 1 a ceiling
  draws as flat neutral grey under the Comb swap (bark under Heartwood's); every Comb face is in the overlay and
  draws elsewhere, so it is the stock room's light on `kr_cbprop` or `kr_cbwax`; judged again in D05.
- 17:14 **Queued `output/kore/T/w3/run3.sh`** (heavy slot PID 1516578, log `output/kore/T/logs/w3_run3.log`): sap
  round 3 on kr_p0's pool (overlay `output/kore/T/overlay_w3_sap/`); `kr_leaves` on kr_p1 under Lastleaf's theme and
  hold, then `qbit set 121060` and `reload map` for `kr_last_winter` by day with snow and at night (overlay
  `output/kore/T/overlay_w3_leaves/`: the root's sky and weather files with kr_p1 given Lastleaf's entries; tour
  `output/kore/T/w3/leaves.tour.yml`); the Rot set on MM6's sci-fi.blv (`kr_testview.py --set rot`, new).
- 17:23 **run3 read** (sheet `output/kore/review/T/w3_sap_leaves_r1.jpg`, Rot `output/kore/review/T/testview_rot.jpg`).
  (1) Sap round 3: a saturated orange glow (saturation 0.49 to 0.51, was 0.46), still marbled by the tinted lava
  ramp's dark veins: **settled** at `[244, 122, 4]`; the rest is D06's warm room. (2) `kr_leaves` falls on kr_p1
  under `kr_last_afternoon` (`shown_ash=0.29`, the theme `kr_last_afternoon`) in the right amber-red, but as specks
  beside last_v1's leaves: size `[3.0, 4.8]` -> `[3.8, 6.0]` in `art/weather/flakes.yml` (seen again on Lastleaf).
  The `last_v1` camera's frame passes Lastleaf's ranges (mean 123, saturation 0.38). (3) The turned Lastleaf year
  after `reload map`: theme `kr_last_winter`, the petals' chain resolved; by day a clear pale blue vault with the
  ribs (mean 167 against s06's hazy 141: wave 4 makes it hazier and greyer), at 23:00 stars and base's moon. Its snow
  (`then: {always: snow}`) did not show in the tour: `shown_snow=0`, the tour stops the world update the weather
  fades in by; seen in play or a scenario, not in a tour. (4) **The Rot in the game**: loam walls with white
  mycelium webs, the compost floor with leaves, the root trim, wet mossy stone, the caps glowing pale green-white on
  the lit panels; dim brown, never black. Accepted. The loam's webs are strong at arm's length: if D10's large walls
  read busy, flatten its mycelium (`kr_tex.py flatten` or a calmer return).
- 17:17 **G1 sheet of D01 r2** (lane D's captures of 17:07, copied to `output/kore/T/g1/d01_r2/`; sheet
  `output/kore/review/T/g1_d01_r2.jpg`): the light is there now: v1 mean 126 (painting 136, paint-over 141; r1 was
  62), v2 128 (133; r1 92), v3 134 (142); hue cool and right. **v1 and v2 pass** but for the look lock's darkest
  cell (105 to 108 against 104 or less: the rooms are evenly lit, let corners and bays keep a little shade, as p0's
  drop room). Look points for lane D (Requests): v1, a near-black band runs across the back wall under the two tags
  where the painting and paint-over have the cyan strip; v2, the domed tanks are still square stand-ins (lane P's
  `kr_pressure_tank` exists since 15:00); v3, through the window the deck miniature is the block-out mesh (lane P's
  named stand-in) under a grey haze where the painting has `kr_first_morning`'s vault, ribs and lamp (lane D's known
  stand-in: D01's held sky). `d01_v3`'s paint-over still waits for the miniature.
- 17:12 **The Rot set and `kr_ghalga` are finished and installed** (11 faces with relief, classes and glow;
  `glow_kore.txt` gains `kr_rtcaps` (caps 14 %); `art/textures/INDEX.md`: 85 of 99 faces finished, 14 left: the
  Sunworks set (wave 4) and `kr_railblk` (transparent by design)). Depth passes all keep their layouts. The veil's
  haze is now the clean strands' colour (`key --floor` weighs only strands not tinted toward magenta; inside large
  holes the nearest clean strand's colour), re-keyed, re-tinted, reinstalled. Classes: loam earth with mycelium
  plaster (3 %), stone with moss (11 %), sacs polished stone, roots, trim, door and gate wood, algae tiles painted
  (wet glaze). Repeats `output/kore/review/T/repeat_kr_rt*.jpg`, `repeat_kr_ghalga.jpg`.

**Stint 4 stopped at a clean point, 16:45** (context; three jobs left running, In flight). **Stint 4** (session
openyamm-37, from 2026-12-05 15:36): (1) G1 sheets and paint-overs as lanes D and O deliver
captures (rind r4 and d01 r2 queued in lane D's chains; D02, D04, Firstleaf follow); check the sky, plants and lawns
in the root once lane W's rebuild carries them; (2) wave 2 ahead (T.md section 5): Heartwood and Comb sets with
relief, gloss, glow; honey and coolant looks; the rest of Firstleaf's grounds; D06's petal shells for lane P;
`kr_last_afternoon` and Lastleaf's materials; two loading pages.

- 15:39 **The orchestrator's two notes from lane D**: (1) the fault tag's glare in kr_p0's drop room (5.8 % over 215,
  81 % from the enamel plates): the emission map is the lamp disc alone (1.7 % of the picture, rows 73 to 157); the
  plates' enamel was albedo 177 and the models drew it at 212 to 226 beside walls of albedo 150 drawn at 133
  (`output/kore/D/p0/captures/12-p4_drop_door.png`). `art/ui/fault_tag/fault_tag_base.png` toned by one linear gain
  (0.58): enamel 138, the Rime Alloy trim level (LOOK.md section 5); round 1 kept as
  `art/ui/raw/fault_tag_base_r1.png`. Lane P re-exports `kr_fault_tag*` (Requests). (2) Paint-over names: the two
  short Rind names renamed to the full view ids (`rind_v1_dock_arrival_paint.png`, `rind_v2_heated_track_paint.png`,
  with their captures); no tool but lane D's sheet (which finds both) read them; LOOK.md section 7 rows and a naming
  rule updated (proof maps keep their labels: `p0_room4`, `p1_station_e`).
- 15:45 **G1 sheet of the Rind r3** (lane D's relit bake, captured 15:32, before the look points that r4 carries):
  `output/kore/review/T/g1_rind_r3.jpg` (new `art/tools/kr_g1.py <key> <captures> --label rN [--before NAME DIR]`:
  painting, accepted paint-over, capture, numbers, verdicts). **v4, v6 and v7 pass** (means 93, 93, 101). Misses: v1
  the Dock's floor plates are lit near white (20.9 % over 215, mean 118 against the painting's 80 with 40 % dark:
  the painting's plates are dark and cyan-lit); v2 flat (darkest cell 90 against 12: ice walls fill the frame where
  the painting has black sky; r4's low ridges answer it); v3 the miniature still a box (r4); v5 the canisters boxes
  (lane P). **My part**: the ice walls (`kr_raice`, 60 to 93 % of every outdoor room's walls) read as a grid of
  256 tiles at distance: tile-sized light and dark patches. New `kr_tex.py flatten` (low tones pulled to the mean in
  linear light, detail kept): `kr_raice` flattened twice (low-tone spread 0.074 -> 0.030), classes recomputed,
  reinstalled (runtime and master; the old master in `art/textures/raw/kr_raice/preflat.png`). Lane W's rebuild
  carries it; lane D's bake reads the master already.
- 15:50 **Wave 2 started.** Heartwood (11 faces) and Comb (9) specs written in `art/textures/specs.yml` (family words
  and every face; refs cropped from boards t03, t04 and views d05, d06: `pics/hw_*`, `pics/cb_*`; tones from LOOK.md
  section 5). Round A main passes (9, Codex): accepted 7; `kr_cbcell` and `kr_cbprop` painted alloy bits with cyan
  lamps (they would repeat every tile): regenerated with a note (no metal, no lamp). `kr_hwroot` is finished as a
  tile (seam pass both ways) and cut by `kr_tex.py key` after. Seam passes of 7 tiles done.
- 15:47 **Liquids settled for wave 2** (`art/liquids_kore.yml`): `coolant_kore` lava, tinted cyan [84, 222, 214], no
  crust (the lava crust is black rock plates; the views' coolant has none), scale 0.5; `honey_kore` tar
  [212, 136, 30], `depth: shallow`, `wade_speed: 0.5` (environment.yml `honey`); **new `kr_sap`** (`sap_kore`, lava,
  tinted amber [240, 172, 62], scale 1.6, no crust) for D06's Sap cistern ("glowing sap, not water": honey is not
  self-lit and slows). `faces.yml` liquids row added, bake bitmaps written in both tiers and in `assets_source`
  (`kr_faces.py placeholders`), `art/textures/INDEX.md` rewritten. Seen in the game: pending (an overlay on
  kr_p0's pool).
- 15:55 **D06's petal shells for lane P**: `art/textures/structures/petal_storm.png` (512 x 1024 RGBA, wraps both
  ways; pale dusty-pink, white-pink, dusty rose and a few browning petals, 16 % covered, a short smear along the fall,
  colour bled under alpha 0), drawn by `kr_ui.py petals`.
- 15:58 **`kr_last_afternoon` retuned from the intended views** (they win over the concept `s03`): the vault from
  the views' linear medians (zenith [0.66, 0.34, 0.17], horizon [0.78, 0.46, 0.25], fog [0.72, 0.46, 0.28]; was s03's
  darker tan [0.46, 0.24, 0.12]); the ribs paler and creamier than the vault as every Lastleaf view paints them
  (`LAST_SHADOW` [0.62, 0.36, 0.2], `last_lit` [0.95, 0.76, 0.54]). `art/tools/kr_sky.py`, `art/sky/sky.yml` written
  (ring textures unchanged: grey, coloured by the preset); offline previews
  `output/kore/review/T/sky_last_preview_r1.jpg` (before) and `_r2.jpg` (after). In-game check queued.
- 15:56 **Game checks queued** (`output/kore/T/w2/run.sh` in one heavy slot, PID 1324262, log
  `output/kore/T/logs/w2_runs.log`): kr_p0's pool drawn as coolant, honey and sap in turn (overlays
  `output/kore/T/overlay_w2_{coolant,honey,sap}/`, real files), then kr_p1 under `kr_last_afternoon`
  (`overlay_w2_sky/`); captures to `output/kore/T/w2/liq_*/` and `w2/sky_last/`.
- 15:57 Round B main passes running (`output/kore/T/logs/w2_gen_b.log`): Comb seam passes done; `kr_hwsap`,
  `kr_hwmoss`, `kr_hwseam`, `kr_hwtrim`, `kr_hwdoor`, `kr_cbwax` returned; `kr_cbroyl`, `kr_cbdoor`, `kr_furrow`,
  `kr_compost` generating. Pages `kr_load_comb`, `kr_load_heartwood` added to `kr_ui.py` PAGES (refs d05_v2, d05_v1,
  d05_apiary; d06_v4, d06_v1, d06_heartwood), to generate when slots free.
- 16:44 **The w2 game runs landed** (slot from 16:36). Sheets `output/kore/review/T/w2_liquids_r1.jpg`,
  `w2_sky_last_r1.jpg`, `w2_night_r1.jpg` (script `output/kore/T/w2/sheets.py`); no sky warning in the log.
  (1) **Liquids on kr_p0's pool**: coolant reads as a glowing cyan machine fluid (median [78, 174, 168]): kept. Honey
  drew a dull brown mirror [130, 102, 63] (d05_v2's channels [214, 139, 30]; at a grazing angle the tar mostly
  mirrors the cool room) and sap pale cream [185, 144, 82] (d06_v3 [211, 118, 4]; the tinted ramp's highs go white):
  round 2 `honey_kore` [240, 150, 32], `sap_kore` [236, 130, 16] written in `art/liquids_kore.yml`; its run is queued
  (In flight). (2) **`kr_last_afternoon` in the game** (kr_p1 under Lastleaf's theme): peach vault, cream ribs paler
  than the vault, the lamp low in the west on its rail, as last_v1, v2 and v6 paint it: accepted. (3) **The
  after-ending night: inconclusive.** The released 02:30 capture is still day with the morning ring (rail visible),
  and the `sky` line, printed right after `qbit set 121060` and `event 52` (before the shot's 20 s settle), still
  says `theme=kr_first_morning`; so either the `when_qbit` theme had not switched or the hold was not released by
  then. Next: a tour with the `sky` command on a later shot (after the settle) and the clock read (`time`), or a
  start with the QBit already set; if the theme never switches live, that is lane W's or E's (when_qbit re-read).
  The data side is done (no fixed lamp in the two presets).
- 16:33 **Granary, where it stands**: round A finished and seam-passed (`kr_grflut`, `kr_grtile`, `kr_grseed`,
  `kr_grbelt`, `kr_grvent`, `kr_grchaf`, `kr_grgrat` on magenta); `kr_grband` v2 (four bands; v1 had three) returned;
  round B returned (`kr_grcalm`, `kr_grroof`, `kr_grdoor` good; `kr_grgate` came back square, so finishing crops it to
  6:5: judge whether the frame survives, else a second round). The flutes' seam pass showed rounded flute ends at
  the top (v1 capped every flute: the wall would not repeat upward): `kr_grflut` v2 running
  (`output/kore/T/logs/w3_gen_d.log`), then `kr_grpier` v2 (same fault; `w3_gen_e.log`), both with a "no flute
  ends" note (their second and last rounds; after that, rebuild the flutes from a straight middle slice).
- 16:30 **Wave 3 ahead while the runs wait for a slot: the Granary set.** Family words and round A specs in
  `art/textures/specs.yml` (`kr_grflut` eight flutes a tile, `kr_grband` and `kr_grbelt` stacks of four,
  `kr_grtile` 4 x 4, `kr_grseed`, `kr_grvent` 2 x 2 glowing slats, `kr_grgrat` on magenta to key after its seam pass,
  `kr_grchaf` glowing), refs cropped from board t05 (`pics/gn_*`). Round A running (8, Codex; log
  `output/kore/T/logs/w3_gen_a.log`). Round B (`kr_grcalm`, `kr_grpier`, `kr_grroof`, `kr_grdoor`, `kr_grgate`)
  needs specs once round A's masters exist.
- 16:18 **The orchestrator's note from lane O's P10 (the after-ending night)**: the engine drives a preset's sun by
  the clock whenever it has no `sun_direction` (`game/render/SkyState.cpp:375`: `dominant.sunDirection ? ... :
  skySunDirection(gameMinutes)`), and base's keys carry dusk and night. My `kr_first_summer` and `kr_last_winter`
  pinned the lamp (40 degrees east, 30 west): both now inherit base with no `sun_direction`, so the turned year has a
  moving lamp, dusk and night; their ring is the new `kr_ring_ribs_free` (ribs and far wall without the lamp's rail,
  which would hang where the lamp no longer is). `art/tools/kr_sky.py` (`draw_ribs(rail=False)`), `art/sky/sky.yml`
  written, cooked (`art/sky/work/cooked/engine/rendering/sky/kr_ring_ribs_free.oytex`; the other rings byte-identical).
  No engine work needed. Proof queued as run 5 of `output/kore/T/w2/run.sh` (kr_p1, overlay
  `output/kore/T/overlay_w2_night/`, lane O's P10 steps: held 02:30, then `qbit set 121060` and `event 52`, released
  02:30, 14:00, 20:50; captures `output/kore/T/w2/night/`). Wave 4 still brings `kr_night_ice` and the Skylight moon.
- 16:19 **K-36 (decks' view distance 4)**: `art/look/LOOK.md` section 6 now says the rib ring meets the wall top "at
  the decks' view distance (K-36: 4, far clip 64,768, haze from about 35,600)" and mist is "never thick enough to hide
  the far wall at the deck's view distance"; the `first_v1` and `last_v1` sheets check the far wall reads as a pale
  band, and say so if it is lost in the last fog band (fallback 4.4 and a re-measure).
- 16:12 **Heartwood and Comb finished and installed** (20 faces, `art/textures/work/runtime/worlds/kore/`, masters in
  `assets_source/worlds/kore/textures_x4/`; `glow_kore.txt` gains `kr_hwambr`, `kr_cbcap`, `kr_cbfram`): round C
  (`kr_hwgate`, `kr_cbfram`, `kr_cbgate`) and `kr_cbroyl` v2 accepted; seam passes on every tile; saturation factors
  solved per face against its reference crop (a flat 0.8 had dropped the Comb to 0.65; now cells 0.88, caps 0.88,
  floor 0.78, propolis 0.78, amber 0.83, bark 0.58); trims unstacked (`kr_cbfram` re-cut by hand centred on its
  bar: the joint finder had put the bar on the band's edge); depth passes for all 20 (`kr_cbwax` failed once and
  passed on retry; `kr_cbcap`'s and `kr_cbprop`'s first returns were redrawn in another layout: the caps take the
  master's brightness, `kr_cbprop`'s retry registered, correlation 0.28); class rules fixed before `mat`
  (`kr_hwdoor` had a warm-glow rule that would have lit the wood; `kr_cbprop`'s honey threads are `polished_stone`,
  not `glass`, which glows indoors); `kr_hwroot` despilled (magenta under alpha 0), `kr_hwbark` flattened (a dark
  column every tile). Repeats `output/kore/review/T/repeat_kr_hw*.jpg`, `repeat_kr_cb*.jpg`. In-game: queued
  (`kr_testview.py tour --set heartwood|comb`, new sets on MM6's sci-fi.blv; log `output/kore/T/logs/w2_testview.log`).
- 16:14 **Lastleaf's grounds**: `kr_furrow` (four ridges a tile, repeats cleanly) and `kr_compost` painted, seamed,
  depth-passed, derived into `assets_source/engine/terrain_materials/kr_furrow/`, `kr_compost/`, cooked into
  `art/terrain/work/cooked/`, rows in `art/terrain/library_kore.yml` (15 rows); `kr_terrain.py` GROUNDS name them;
  `world.yml` keeps stock `soil` for both until lane W's rebuild installs the layers (then rerun `kr_terrain.py
  write`). Repeats `output/kore/review/T/repeat_kr_furrow.jpg`, `repeat_kr_compost.jpg`.
- 16:00 **Two loading pages painted** (`kr_ui.py pages gen|finish|frame`, one round each): `kr_load_comb` (the Honey
  hall's wax vault, glowing capped cells, honey channels, one cyan alloy fitting) and `kr_load_heartwood` (a bark hall
  with amber sap windows, roots overhead, fungus steps, a mossy grown floor), 1280 x 960, lower fifth calm, the bar's
  frame drawn in: `art/ui/install/icons_x2/kr_load_comb.png`, `kr_load_heartwood.png`; `art/ui/INDEX.md` names
  `kr_d05.blv` and `kr_d06.blv` for them (lane W: `mapLoadingScreens`, Requests).
- 15:59 Round B judged: 9 of 10 accepted; `kr_cbroyl` again painted a small alloy fitting with a cyan dot:
  regenerated (its second round). Seam passes of `kr_hwsap`, `kr_hwmoss`, `kr_hwtrim`, `kr_cbwax`, `kr_furrow`,
  `kr_compost` running; then round C (`kr_hwgate`, `kr_cbfram`, `kr_cbgate`). Saturation: the finished Comb and amber
  faces were 0.04 to 0.16 above their references (HSV saturation 0.92 to 0.98: the tone gain clips the red
  channel); every Heartwood and Comb tone now carries a `saturation` factor (0.75 to 0.85), re-finished after the
  chain.
- 15:52 Lastleaf's grounds: `kr_furrow` (four ridges a tile, turned loam, straw) and `kr_compost` specs added
  (refs cropped from `last_v4_granary`, `last_v7_midden`: `pics/gr_furrow`, `gr_compost`).

**Stint 3 stopped at a clean point, 15:37** (nothing running; requests below). **Stint 3** (session openyamm-37, from
2026-12-05 14:00): (1) the built sky's hull ribs (the orchestrator's note on
`p1_sky_fix_r1.jpg`: the ribs read as broad pale columns; make them thin, vault-toned with one lit edge, curving with
the vault toward the zenith, judged beside `first_v1` and `first_v2`); (2) paint-overs of D01, the Rind's views 3 to
7, D02, D04, Firstleaf's west third as captures exist; (3) wave 1's G1 sheets as maps land. Scratch roots from now on
are real file copies, never hard links (the orchestrator's note).

- 14:05 Ribs: read the paintings at the same camera (60 degree vertical lens, 3:2): `first_v1`'s far ribs are 2.5 to
  4 degrees wide at the foot, about 2 higher up, paler than the vault, lit edge on the lamp's side, and they lean (the
  views' ribs all lean south: legs of hoops); `first_v2`'s near ribs are 6 to 8 degrees, two-toned. Round 1's ribs
  were meridians (straight columns, 5.2 degrees, opaque bone white). Plan: draw the ribs as the hoops of a barrel
  vault over the deck (axis north to south, springing from the east and west walls), projected from the deck's centre
  into the ring, so their legs lean and curve toward the north or south and looking along the axis shows nested arches
  (as `f01_terrace` and `s02_sky_firstleaf`); about 2.8 degrees at the foot to 1.6 high up; body near the vault's blue
  (`cloud_shadow` becomes a pale vault blue; it shades only clouds and the ring), one lit edge toward the lamp.
- 14:15 Ribs round 2 drawn (`art/tools/kr_sky.py`: `hoop_curves`, `draw_ribs`; the ring now 4096 x 1024 so the high
  crests keep their edges): hoops are circular segments (crown 16,000 over the wall tops, hoops 6,400, 19,200 and
  32,000 north and south of the centre, the last on the end walls), 3.0 degrees at the foot to 1.8 at 70 degrees, body
  grey 0.3 at half cover over `cloud_shadow` (Firstleaf [0.13, 0.22, 0.4], Lastleaf [0.32, 0.17, 0.08]), lit edge
  grey 1 at 0.9 toward the deck's middle, faint shaded edge. New `kr_sky.py preview <view>...`: the painting beside
  the sky alone from its camera (fs_sky.sc's gradient, glow and ring). Offline previews
  (`/tmp/claude-1000/s/286130397853/scratchpad/ribs/prev_r2b.jpg`): thin arcs leaning from their feet. Written and
  cooked (`art/sky/sky.yml`, `art/sky/work/cooked/`).
- 14:15 **Lane O's look notes** (the orchestrator's relay): (1) brown band round the clover lawn: `kr_terrain.py`
  maps `rk*` to `[clover, meadow]` on kr_p1 and by default (Firstleaf); kr_p1's tiles round the lawn are rock, the
  `rk*` ring, then the `grdrt*` ring, so the `grdrt*` ring's dirt half (`field`) may still show as a thinner band:
  judged in the capture. (2) sparse meadow and grain: `kr_plants.py` cards larger at the same count (meadow 165 x
  105, clover 150 x 70, grain 100 wide), `density_variation` 0.55, `tall_grass_chance` 0.12. (3) the grey haze:
  numbers after lane W's rebuild (my sky in the root is the 13:34 one; the ladder, petals and grounds are in). Lane
  O's `materials.py p1 --root output/kore/T/scratch_w3` (a minimal root of real copies) and `terrain_materials.py
  check` pass. Capture run `output/kore/T/p1_r6/` (overlay `output/kore/T/overlay_r6/`, real files: sky, kr_p1's
  weights and plants; tour `output/kore/T/p1_r6.tour.yml`, log `output/kore/T/logs/p1_r6.log`).
- 14:25 Lawn tones (measured in lane O's r3d and my r5 captures): the clover ground draws [66, 76, 48] and its cards
  [144, 152, 82] against `first_v2`'s sunlit lawn [126, 129, 46]: the cards are near the painting, the ground is half
  as bright, so the cards read as pale dashes. `kr_terrain.py`: meadow's target (98, 126, 58) -> (124, 138, 54),
  clover from its row's own (83, 94, 50) -> (128, 136, 54); `kr_plants.py`: meadow tint -> [0.86, 0.84, 0.6], clover
  -> [0.86, 0.86, 0.68]. Rewritten, rerun on `scratch_w3` (check passes), overlay refreshed; the r6 tour also takes
  the lawn and the field with plants off (`config set terrain_decorations false`) to measure cards against ground.
  The r6 run waits for a heavy slot (all three busy since 14:16: a Hesper bake and two Blender jobs).
- 14:30 **Lane P's hedge crests** (P_STATE Requests, 14:10): the magenta key had left a fringe of opaque pinkish texels on
  the leaf and branch edges (0.2 % of `kr_hedgewl`, 3 % of `kr_hedgebr`: the purple fuzz), and the x2 tier held black
  under alpha 0 (Pillow premultiplies RGBA when it resizes). `kr_tex.py bleed --despill` (new): the tinted fringe
  within 3 texels of the cut is cut away, deeper tinted texels take the nearest clean colour, the colour under alpha
  0 is the nearest visible texel's, and `save_master` now resizes colour and alpha apart and bleeds every tier.
  Reinstalled (runtime x4 and x2, masters in `assets_source/worlds/kore/textures_x4/`). Lane P re-exports the hedges
  if its GLBs carry the pictures; lane W's next build copies the runtime tree.
- 14:30 Temporary files of `kr_tex.py`, `kr_faces.py`, `kr_ui.py` now go to `art/.staging/` and are renamed into
  place, never inside a delivery folder (lane O's build stopped on one vanishing at 13:09, O_STATE Requests).
- 14:47 **r6 captured** (`output/kore/T/p1_r6/`, slot from 14:43): the ribs are thin arcs now, leaning and curving
  over (looking north from the terrace, `04-north_axis.png`, they are nested arches; looking up east,
  `05-up_east.png`, they curve toward the crown); the lit edge still read a little white. The lawn ground is
  yellow-green and lighter ([96, 105, 54] against the painting's [126, 129, 46]); with it the cards drew a quarter
  darker than the ground (plants on/off, shots 03 and 09). The rock ring's dirt is meadow; a thin brown line is left,
  the `grdrt*` ring's dirt half (`07-lawn_edge.png`): no tile rule can split it from the grain field's own verge (88
  of the 148 `grdrt*` tiles border the lawn, 60 the field), so lane O paints meadow over it (Requests). The grain stood
  as single stalks. The ring's foot was a flat pale band where the far wall should read. Numbers: `first_v1` mean 140,
  saturation 0.13 (painting 0.26: grey flagstones [117, 115, 108] against [167, 148, 127]); `first_v2` mean 120,
  saturation 0.32 (painting 0.44; lane O's r3d 0.20).
- 14:55 Round 3 of the ribs and grounds: the lit edge grey 0.85 at 0.75; the ring's foot painted as the far hull wall
  seen from the centre (`kr_sky.py far_wall`: its top at the wall's true elevation per bearing, 6.9 degrees at a
  wall's middle, 4.9 at the corners; pilasters every 6,400, the hoops springing from every other one; joints, a
  coping line; faces lit by how they turn to the lamp); the lamp's rail a straight beam (a great circle through the
  lamp and the north and south points, straight in every view, as `first_v10` paints it). Plants: tints back near
  MM7's (meadow [0.93, 0.9, 0.62], clover [0.95, 0.95, 0.72]); grain 24 candidates of 150-wide sheaves, kr_p1's field
  at density 1.0, Lastleaf's at 0.31 (its count unchanged until wave 3 measures it). Flagstones (134, 125, 110) ->
  (172, 152, 124). Written, cooked, rerun on `scratch_w3` (check passes); overlay `output/kore/T/overlay_r7/`; run
  r7 queued (tour `output/kore/T/p1_r7.tour.yml`, log `output/kore/T/logs/p1_r7.log`).
- 14:52 **kr_p0 r9 (lane D's raised Rime Alloy light) meets the paint-overs**: sheet
  `output/kore/review/T/p0_r9_rooms34.jpg`: the drop room mean 132 (paint-over 131), the gallery 104 (106), the pool
  rim 89, the Pad 89; hue kept. Left for lane D: the drop room is now flat (its darkest cell 113, the look lock wants
  104 or less: let corners and the slab bays keep some shade) and the tags glare a little (5.5 % over 215).
- 15:08 Sheet of round 2 in the game: `output/kore/review/T/p1_ribs_r2.jpg` (painting, round 1 `p1_r5`, round 2
  `p1_r6`, for `first_v1` and `first_v2`). Round 3's run r7 is queued behind lane O's quiet slot for P9
  (`output/kore/locks/QUIET`, from 15:05, at most 75 minutes); lane D's rind r3 and d01 r2 captures wait the same.
- 15:10 **D01 paint-overs started** (Codex, two slots) over lane D's r1 captures, as look targets: `d01_v1_outer_hatch`
  (r1 is already the painting's composition; r2 only re-measures the tags) and `d01_v2_pressure_hall` (the brief
  paints r1's four tall pillar stand-ins as the low domed tanks r2 builds, 384 high). Logs
  `output/kore/T/logs/paintover_d01_v1.log`, `_v2.log`; results in `output/kore/T/paintovers/<view>/`. `d01_v3` waits
  for room 6's held sky and lane P's miniature.
- 15:12 **The Rind's paint-overs, views 4, 6 and 7 started** (Codex, three slots; five of mine running) over lane D's
  r2 captures: lane P's dish, masts, fins (with the door fin) and icicles are finished, so the briefs paint the
  stand-ins as those pieces stand once lane D places them (P_STATE Requests to D, 14:10). Views 3 and 5 wait (the
  Skylight's miniature and the canisters are still boxes). Logs `output/kore/T/logs/paintover_rind_v4.log`,
  `_v6.log`, `_v7.log`.
- 15:15 **Five paint-overs accepted** (LOOK.md section 7; one round each; sheet
  `output/kore/review/T/paintovers_d01_rind467_r1.jpg`, each also beside its paint in `art/look/paintovers/`):
  `d01_v1_outer_hatch_paint.png` (mean 141, painting 136, capture 62), `d01_v2_pressure_hall_paint.png` (126; r1's
  pillars painted as r2's low domed tanks), `rind_v4_antenna_field_paint.png` (99; the dish standing on its podium,
  masts' tips lit), `rind_v6_rimeworks_foot_paint.png` (105; the fins facing the room, the door tunnel in the middle
  one; a little more saturated than its painting), `rind_v7_thaweds_pocket_paint.png` (98; the boss left out).
- 15:17 **G1 sheets, first versions** (painting, accepted paint-over where there is one, capture, numbers):
  `output/kore/review/T/g1_rind_r2.jpg` (the Rind's seven views on lane D's r2: every view misses mean, 47 to 61
  against paintings of 68 to 110, before lane D's relit r3) and `output/kore/review/T/g1_d01_r1.jpg` (D01's three on r1,
  mean 62 to 92 against 133 to 142). Redo on rind r3 and d01 r2 when lane D captures them (after lane O's quiet slot).
- 15:21 The painted far wall and the hoops' springing lowered to 2,600 over the eye (was 3,900, a lawn's eye): from the
  terrace (eye 2,992, a deck's highest) a 3,900 wall would have stood up to 2 degrees over the real north and south
  walls' tops; at 2,600 it meets them there, and from the lawns the real walls stand over it (it shows only past the
  far clip). Its top: 4.6 degrees at a wall's middle, 3.3 at the corners. Redrawn, cooked, copied into
  `overlay_r7` before r7 starts. `art/sky/INDEX.md` updated.
- 15:35 **Round 3 seen in the game** (r7, `output/kore/T/p1_r7/`, slot after lane O's quiet window; 99,058 plant cards,
  no sky warning). Sheet `output/kore/review/T/p1_ribs_r3.jpg` (painting, round 1, round 3 for `first_v1` and
  `first_v2`), more views `output/kore/review/T/p1_ribs_r3_more.jpg` (north along the axis: nested arches; up east: the
  ribs curving to the crown, the lamp on its straight rail; south; the grain field from its edge). The ribs read as
  thin vault-toned arcs with one pale edge; the far wall stands as a pale panelled band at the horizon. **Both views
  pass the look lock now**: `first_v1` mean 149, saturation 0.16 (warm flagstones; was 0.13), `first_v2` mean 122,
  saturation 0.32 (lane O's r3d 0.20). Cards on the lawn [80, 90, 42] over ground [98, 107, 54] (0.83: darker tufts,
  no pale dashes); grain covers twice the field it did (16 % of the frame against 8 %). Left: the far valley still
  fades into the horizon colour from about 21,000 (the view distance; lane O's P9 measured scale 4 within the budget
  at stations E, A, B, C: the decider's question), and the `grdrt*` ring's thin brown line (lane O, Requests).

**Stint 2 stopped at a clean point, 14:22** (nothing generating, no scratch root left, every delivery recorded).
**Stint 2** (session openyamm-37, from 2026-12-05 13:11): wave 0's map checks as each map appears, then wave 1 ahead
(T.md section 5). Lane W rebuilt the root at 13:11 with every wave-0 delivery of this lane.

- 13:12 `kr_terrain.py write` rerun against the rebuilt root: no fallback left, `art/terrain/world.yml` unchanged
  and equal to the root's (`kr_clover`, `kr_flagstone`, `kr_stubble`, `kr_leaflitter` and the three dry rows rule).
- 13:12 **T0-8 passes**: `tools/terrain_materials.py check --world kore --map kr_p1.odm --assets output/kore/root`:
  "ok kr_p1: 0 texels whose weights do not sum to one, 0 hard switches" (lane O's installed weights).
- 13:14 **T0-7 passes from the door**: own tour of `kr_p0.blv` (`output/kore/T/p0_r1/`, tour
  `output/kore/T/p0_r1.tour.yml`) with lane P's re-exported tags (root models of 13:10): both slab tags read from room
  4's door (`01-t4_door.png`) and from the gallery through the doorway (`02-t4_from_gallery.png`): the broken ring,
  the cyan lamp, the enamel plate. The under-slab shot is redone (tag B was out of frame).
- 13:20 **T0-7 passes under a slab** too: `output/kore/T/p0_r2_on/02-t4_under_tags.png` (both tags read from beneath
  the slabs, the lamp's pulse seen).
- 13:20 Look finding on `kr_p0.blv`: lane D's r7 bake (13:13, after the liquid fix, with my masters) is half as bright
  as r5's: the drop room's mean 63 (59 with surface materials on; the classes cost 5), the pool room 53, the Pad 55,
  against the Rime Alloy floor 60 and views of 72 to 142. The hour does not matter (`p0_r3_time/`). Hue right (cool
  blue-grey, cyan pools); light too low. To lane D (Requests).
- 13:25 **T0-4, Rime Alloy seen in `kr_p0.blv`** (my captures `output/kore/T/p0_r1/`, `p0_r2_on/`, `p0_r4/`): walls
  `kr_rawall` and `kr_racalm` read as panels on the 128 grid, the cyan strips `kr_ratrim` and slab frames `kr_raslit`
  glow and are the bake's light, floors `kr_rafloor`, pilasters `kr_rahull`, the pane `kr_raglass` reads as glass,
  the pool's `kr_water` reads as water. Too dark under lane D's r7 bake (Requests). The Glasshouse is seen only on
  MM6's sci-fi.blv until D04 (wave 1).
- 13:25 **T0-6 passes**: lane O's round 3 (`output/kore/O/p1/runs/round3.log`): "Terrain decorations: 97202
  instances" on `kr_p1` with lane T's atlas, under the 115,000 ceiling; meadow, flowers and clover grow on patches A
  and C in the captures (`output/kore/O/p1/views/r3/08-p1_p11_wall_far.png`, `10-p1_p11_post.png`).
- 13:30 **First paint-overs of `kr_p0.blv` accepted** (LOOK.md section 7): `art/look/paintovers/p0_room4_paint.png`
  (room 4 in `d01_v1`'s look: mean 131 against the capture's 59) and `p0_room3_paint.png` (room 3, round 2: mean
  106 against 70); sheets beside them and in `output/kore/review/T/`. `kr_paintover.py` has `--label` now (a proof
  map's paint-over is named for its room, not the view whose look it takes).

- 13:45 **P11 on `kr_p1.odm`** (lane O's round 3, `output/kore/O/p1/views/r3/`, `r3b/`; my runs
  `output/kore/T/p1_r1/` to `p1_r5/`): the parts pass: the lamp's disc due east at 40 degrees on its rail
  (`sun_direction` (0.766, 0, 0.643) = the bake's azimuth 0, elevation 40), the seam grid still, the rib ring rising
  from the wall tops. **The look failed** and the causes are found: (1) Kore's continent rolls MM8's seven-step sky
  ladder (lane W's stand-in): every roll past a third of the list is a fog day (`WeatherModel.cpp`
  `weatherLadderFog`); the console said `merged_weather=3/7 foggy=1 fog=2731..5397`. A one-entry list
  (`kr_first_morning`) never fogs: proven in an overlay (`p1_r5`: the hull wall, the Fall's panel and the field read
  from the terrace and the lawns). (2) `kr_p1` got `kr_air_snow` with a haze (my `flakes.yml` comment said "the proof
  field"; fixed: no haze, never a deck's weather; `kr_p1` takes `kr_petals` as Firstleaf). (3) My presets: vault too
  pale, `aerial_haze` 0.75; now the paintings' blues (s02, first_v1) and 0.2 (Lastleaf from s03, 0.25). (4) The ribs
  faded over their top third and read as light shafts; now solid to near the ring's top (height 0.97), lit as
  bone-white alloy. Redrawn, written, cooked (`art/sky/`); lane W's rebuild brings them. Sheet
  `output/kore/review/T/p1_sky_fix_r1.jpg`. Left: past 55 % of the view distance (16,192 x 2.4) the deck fades into
  the horizon by design; the far wall is 62,000 from the terrace (Requests: orchestrator).

- 13:43 **Incident, mended 13:45**: a test of the new grounds on my hard-link scratch root (`output/kore/T/scratch_w1`)
  ran `terrain_materials.py weights`, which rewrote `worlds/kore/terrain_decorations/kr_p1.yml` in place; that file
  was a hard link shared with lane W's root and lane O's `output/kore/O/stage_p10`, so both carried my test's plant
  rules from 13:42:58 to 13:44/13:45. Mended: lane O's own `maps/deck_tools/materials.py p1` run on a second scratch
  root (`output/kore/T/scratch_w2`) reproduced lane O's 13:36 outputs byte for byte (`kr_p1.yml`, both weight images,
  the density mask), and its plant file (3,814 bytes) replaced the bad one in the root and in `stage_p10` by rename.
  Only headless scenarios of lane O ran on `kr_p1` in that window (P10, P12, P13; plants play no part in them). From
  now on every scratch root of mine has its terrain files unshared before a tool writes.

- 14:05 **Wave 1, first deliveries** (all seen at their size or in the game):
  - **Grounds**: six painted rows (`kr_moss`, `kr_frost`, `kr_petalfall`; the Rind's `kr_rindice`, `kr_crust`,
    `kr_hullplate`), Codex main, seam and depth passes (the ice's first return was open water; round 2 with the
    views' ice walls as references), ice and plate flattened in their low tones (the repeat showed a grid and a
    checker), derived, cooked, rows in `art/terrain/library_kore.yml`; `kr_terrain.py` tints may reach 8 and the
    Rind's four grounds have distinct reference tiles. Seen in the game on a scratch root with `kr_p1`'s tiles
    mapped onto them: `output/kore/review/T/grounds_w1.jpg` (repeats `repeat_kr_*.jpg`). `art/terrain/world.yml`
    keeps stock rows for the six until lane W installs their layers; `art/terrain/INDEX.md` has the rows and the
    Rind's layer table for lane D's `kr_rind_blv.yml`.
  - **The ten box pictures**, and the cradle's repainted (`kr_ui.py boxes`): `art/ui/install/icons_x2/kr_box_*.png`
    (126 x 146), masters `art/ui/finished/kr_box_*.png`; sheet `output/kore/review/T/ui_sheet.jpg`.
  - **Four loading pages** (`kr_ui.py pages`): `kr_load_rind`, `kr_load_stacks`, `kr_load_firstleaf`,
    `kr_load_glasshouse` (1280 x 960, the lower fifth calm, the bar's frame painted in: a bone-white alloy rail, a
    cyan lamp at each end), `art/ui/install/icons_x2/`; `art/ui/INDEX.md` says which map shows which.
  - **The Rind, round 1 judged** (lane D's captures of 13:50, `output/kore/D/rind/captures/`): sheet
    `output/kore/review/T/rind_r1_sheet.jpg` (the seven views beside their paintings). A block-out: lane P's dish,
    fins and masts are dark stand-ins, no terrain ground yet. Look: flat blue-grey everywhere, means 47 to 61
    against paintings of 68 to 110 (black sky, bright ice and aurora: the paintings have both the dark and the
    light, the captures neither); the sky is still the engine's `above_clouds` (clouds, no aurora) although
    `kr_rind` is in the root. Requests to lane D. Paint-overs started for views 1 and 2 (lane D's own geometry fills
    them); views 3 to 7 wait for lane P's models and the glass proof.
  - 14:20 **Paint-overs accepted** (LOOK.md section 7; sheet `output/kore/review/T/paintovers_p1e_rind12_r1.jpg`):
    `art/look/paintovers/p1_station_e_paint.png` (kr_p1's first: the fixed sky, the valley readable to the far wall,
    mean 155, saturation 0.24), `rind_v1_paint.png` (the Dock: black sky, galaxy, low aurora, cyan-lit plates;
    mean 72 with 40 % dark as its painting), `rind_v2_paint.png` (the heated track; mean 76). One round each.
  - `kr_petals`: seen falling on `kr_p1` (pink specks in the overlay runs `p1_r2` to `p1_r5`); the deck shows it once
    lane W gives `kr_p1` the look (Requests).

Stint 1 (wave 0): T0-1, T0-2 done; T0-3 accepted; T0-4 to T0-10 delivered, each waiting on another lane's map or
item.

## Done

- **G1 and Firstleaf, stint 7** (2026-12-05): **G1 sheets** `output/kore/review/T/g1_first_r1.jpg` (lane O's round 1),
  `g1_first_r1_vd4.jpg` (at K-36's 4), `g1_first_r1_clear.jpg` and `g1_first_s7_fix2.jpg` (without the petals' clouds,
  with my fixes), `g1_rind_r10.jpg`, `g1_rind_aurora4.jpg`, `g1_d02_r5.jpg`, `g1_d04_r3.jpg`, `g1_d01_r5.jpg`; **what
  washes and flattens Firstleaf found** (the petals' clouds and the one-entry ladder's fog; Requests); **K-36's far
  wall measured** (lost at 4 and 4.4); **paint-overs accepted** `first_v1`, `first_v2`, `first_v3`, `first_v12`
  ([`art/look/LOOK.md`](../art/look/LOOK.md) section 7); **the hull wall v2** `kr_hullpn`, `kr_hullms` (cream ashlar,
  moss drifts; repeats `output/kore/review/T/repeat_kr_hullpn.jpg`, `repeat_kr_hullms.jpg`; seen in the game
  `output/kore/T/g1first/fix1_quad.jpg`); **grounds** (lawns, loam, frost targets in
  [`art/terrain/world.yml`](../art/terrain/world.yml)) and **white frost grass** (`art/plants/kr_plants.png` cell 10);
  **D02's drawers v3** `kr_radrawr`, `kr_radrred` (2 x 4; `repeat_kr_radrawr.jpg`, `repeat_kr_radrred.jpg`); **new
  faces** `kr_ragird` (verdigris rail girder, finished; `repeat_kr_ragird.jpg`) and the Rind's ground keys `kr_rgice`,
  `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack` (placeholders by design) in [`art/textures/INDEX.md`](../art/textures/INDEX.md);
  **the Rind's aurora raised** and its rim glow faint ([`art/sky/sky.yml`](../art/sky/sky.yml), `kr_ring_aurora`).
  Tools: `kr_plants.py` `rime`; `kr_sky.py` `AURORA_CENTRE_DEG`.

- **Wave 4 and G1, stint 6** (2026-12-05): **the Sunworks set** (13 faces, `kr_swpane` and `kr_swseam` drawn) in
  [`art/textures/INDEX.md`](../art/textures/INDEX.md) (98 of 99 finished), repeats `output/kore/review/T/repeat_kr_sw*.jpg`,
  seen in the game `output/kore/review/T/testview_sunworks.jpg`; **the Rind's night** (`kr_rind_stars`,
  `kr_ring_aurora`, the darker black: `output/kore/review/T/g1_rind_sky_r2.jpg`) and **the turned year's night**
  (`kr_night_ice`, `kr_moon_skylight`, s04's deep blue: `output/kore/review/T/w4_night_r1.jpg`) in
  [`art/sky/INDEX.md`](../art/sky/INDEX.md); **`kr_load_sunworks`** and **the certificate `krwinbg`** with its
  `completion_block.yml` in [`art/ui/INDEX.md`](../art/ui/INDEX.md); **icons**: `kr_relic_petal` redone against the Pale
  Lady, `kr_relic_plume` and `kr_relic_bullhorn` final for wave 4; **G1 sheets** `g1_rind_r4.jpg`, `g1_rind_r5.jpg`,
  `g1_d01_r4.jpg`, `g1_d02_r2.jpg`, `g1_d04_r1.jpg` (`output/kore/review/T/`); **paint-overs accepted** for D02 v1,
  v3, v4 and D04 v1 to v4 ([`art/look/LOOK.md`](../art/look/LOOK.md) section 7; sheets
  `output/kore/review/T/paintovers_d02_d04_r1.jpg`, `paintovers_d04_rind5_r1.jpg`); **faults of mine fixed from the
  sheets**: `kr_radrawr` v2 and `kr_radrred` v2 (small cream drawers), `kr_ghdado` v2 (one even green); glass
  opacities (`kr_raglass` 0.12, `kr_swpane` 0.2) and the share rule (LOOK.md). Tools: `kr_sky.py` (`draw_rind_stars`,
  `draw_aurora`, `draw_night_ice`, `draw_skylight_moon`, `night_tracks`, staged cook), `kr_tex.py` (`gold_channel`,
  drawn `kr_swpane`, `kr_swseam`; `mat` wraps a depth pass's offset by the module), `kr_ui.py icons gen --ref`,
  `kr_testview.py --set sunworks`.

- **Wave 3, stint 5** (2026-12-05): **the Granary set** (13 faces) and **the Rot set** (10) with `kr_ghalga`, with
  relief, classes and glow, in [`art/textures/INDEX.md`](../art/textures/INDEX.md) (85 of 99 faces finished), specs in
  `art/textures/specs.yml`, repeats `output/kore/review/T/repeat_kr_gr*.jpg`, `repeat_kr_rt*.jpg`,
  `repeat_kr_ghalga.jpg`, seen in the game `output/kore/review/T/testview_granary.jpg`, `testview_rot.jpg`; **three
  loading pages** `kr_load_granary`, `kr_load_rot`, `kr_load_lastleaf` ([`art/ui/INDEX.md`](../art/ui/INDEX.md));
  **liquids settled** (honey, sap round 3; sheets `w2_liquids_r2.jpg`, `w3_sap_leaves_r1.jpg`); **`kr_leaves`** seen
  and enlarged ([`art/weather/flakes.yml`](../art/weather/flakes.yml)); **Lastleaf's grounds** name `kr_furrow` and
  `kr_compost` ([`art/terrain/world.yml`](../art/terrain/world.yml)); **the after-ending night proven** (theme switches
  live; the weather chain resolves at load: `output/kore/review/T/w2_night_r2.jpg`); Heartwood and Comb seen in the
  game (`testview_heartwood.jpg`, `testview_comb.jpg`); **G1 sheet of D01 r2** `output/kore/review/T/g1_d01_r2.jpg`.
  Tools: `kr_tex.py` class tests combine keys and gain `sat`, `key --floor N`; `kr_testview.py` sets `granary`, `rot`
  and `tour --in-slot`; `kr_satsolve.py`, `kr_veil_tint.py`.

- **Wave 2, stint 4** (2026-12-05): **Heartwood and Comb sets** (20 faces with relief, classes and glow; amber sap
  windows, capped cells and the frame's cyan lamp glow) in [`art/textures/INDEX.md`](../art/textures/INDEX.md), specs in
  `art/textures/specs.yml`, repeats `output/kore/review/T/repeat_kr_hw*.jpg`, `repeat_kr_cb*.jpg` (in-game view
  pending); **liquids** coolant, honey and the new `kr_sap` in [`art/liquids_kore.yml`](../art/liquids_kore.yml) (game
  check pending); **Lastleaf's materials**: `kr_furrow`, `kr_compost` in
  [`art/terrain/INDEX.md`](../art/terrain/INDEX.md) and `kr_last_afternoon` from the views in
  [`art/sky/INDEX.md`](../art/sky/INDEX.md) (previews `output/kore/review/T/sky_last_preview_r2.jpg`; seen in the game on kr_p1:
  `output/kore/review/T/w2_sky_last_r1.jpg`); **D06's petal shells** `art/textures/structures/petal_storm.png`; **two loading pages** `kr_load_comb`,
  `kr_load_heartwood` ([`art/ui/INDEX.md`](../art/ui/INDEX.md)); **the after-ending night** (moving lamp, rail-less
  ring); the fault tag toned; `kr_raice` flattened; G1 sheet of the Rind r3 `output/kore/review/T/g1_rind_r3.jpg`;
  tools `kr_g1.py`, `kr_tex.py flatten`, `kr_ui.py petals`, `kr_testview.py --set heartwood|comb`.

- **The built sky, round 3 of the ribs** (stint 3, 2026-12-05; the orchestrator's note on `p1_sky_fix_r1.jpg`):
  [`art/sky/INDEX.md`](../art/sky/INDEX.md) (barrel-vault hoops seen from the centre, 3.0 to 1.8 degrees, vault-toned
  with one lit edge; the far wall painted as the ring's foot; the rail a straight beam), `art/tools/kr_sky.py`
  (`hoop_curves`, `far_wall`, `draw_ribs`, `preview`); seen in the game: `output/kore/review/T/p1_ribs_r3.jpg`,
  `p1_ribs_r3_more.jpg`; offline previews `ribs_r2_preview.jpg`, `ribs_r2_preview_last.jpg`. In the root after lane
  W's rebuild.
- **Lane O's look notes taken** (stint 3): rock transitions `[clover, meadow]`, brighter warmer lawns and flagstones
  ([`art/terrain/INDEX.md`](../art/terrain/INDEX.md)), larger plant cards, even spread, dense grain on kr_p1
  ([`art/plants/INDEX.md`](../art/plants/INDEX.md)); `first_v1` and `first_v2` pass the look lock on r7.
- **Paint-overs of wave 1** (stint 3): `d01_v1`, `d01_v2`, `rind_v4`, `rind_v6`, `rind_v7` accepted
  ([`art/look/LOOK.md`](../art/look/LOOK.md) section 7; sheet `output/kore/review/T/paintovers_d01_rind467_r1.jpg`);
  G1 sheets, first versions: `output/kore/review/T/g1_rind_r2.jpg`, `g1_d01_r1.jpg`.
- **Lane P's hedge crests** (stint 3): `kr_hedgewl`, `kr_hedgebr` despilled (`kr_tex.py bleed --despill`).

- **T0-2 names, tile modules, placeholders** (2026-12-05), **done**: lane D builds against `faces.yml` (D_STATE,
  since 12:10) and lane O against `faces.yml`, `art/terrain/INDEX.md` and `art/sky/INDEX.md` (O_STATE Requests).
  Every name lanes D, O, P and W need exists:
  - Faces: [`art/textures/faces.yml`](../art/textures/faces.yml), the one source (90 faces in seven sets, three
    liquids; role, size, tile module or cut class, surface class, glow, how it is laid, placeholder colour);
    [`art/textures/INDEX.md`](../art/textures/INDEX.md) written from it by `art/tools/kr_faces.py index`. Every key of
    the inventory and of the intended views' "How it is built" is kept; added: a calm wall per set (`kr_racalm`,
    `kr_ghcalm`, `kr_hwsap`, `kr_cbwax`, `kr_grcalm`, `kr_rtloam`, `kr_swcalm`), a door and a gate picture per set
    (`kr_radoor` / `kr_rahatch` ... `kr_swdoor` / `kr_swgate`), a trim per set (`kr_hwtrim`, `kr_rttrim`), the tells
    (`kr_raslit` the drop slab's cyan frame, `kr_raplate` the hatch plate, `kr_rabulge` the burst panel, `kr_rascan`
    the scan bars, `kr_ghcover` a planter cover), `kr_radrred` (D02's oxblood drawers), `kr_ghdado` (the Glasshouse's
    green dado). Liquids `kr_coolant`, `kr_honey`, `kr_water` (rows in [`art/liquids_kore.yml`](../art/liquids_kore.yml)).
  - Placeholders: 90 x2 PNGs (flat `PALETTE` colours, key written on, tile module drawn, glow band, clean alpha on
    cut-outs, graded alpha on the two panes) in `art/textures/work/runtime/worlds/kore/textures_x2/`
    (`kr_faces.py placeholders`); sheet `output/kore/review/T/placeholders.jpg`.
  - Skies: [`art/sky/sky.yml`](../art/sky/sky.yml), nine presets and nine themes in plain colours (constant held
    hours, fixed lamp directions, the Rind's aurora as `rim_glow`), checked offline by `art/tools/kr_sky_check.py`;
    [`art/sky/INDEX.md`](../art/sky/INDEX.md). In-game check pending (T0-5).
  - Grounds: [`art/terrain/world.yml`](../art/terrain/world.yml) written by `art/tools/kr_terrain.py write` (23
    grounds on stock rows, MM8's tile table as lane W chose, Firstleaf default rules and Lastleaf's own);
    [`art/terrain/INDEX.md`](../art/terrain/INDEX.md) says which MM8 tile to paint for which ground; swatches
    `output/kore/review/T/terrain_swatches.jpg`.
  - Weather: [`art/weather/flakes.yml`](../art/weather/flakes.yml) (`kr_petals`, `kr_leaves`, `kr_air_snow`),
    [`art/weather/INDEX.md`](../art/weather/INDEX.md).
  - Plants: names and cells in [`art/plants/INDEX.md`](../art/plants/INDEX.md) (families `meadow`, `clover`,
    `reeds`, `frost_grass`, `fern`, `grain`, `stubble`, `dry_grass`); atlas and files with T0-6.
  - Pictures: [`art/ui/INDEX.md`](../art/ui/INDEX.md): the 47 icons with `like` rows and final waves, 11 box
    pictures, discs, `npc6101`, loading pages, certificate.

- **T0-1 Kore's tools** (2026-12-05), in `art/tools/`, every cook on lane E's `output/kore/bin/openyamm_model_texture_cook`:
  `kr_tex.py` (pic, gen, finish, check, height, mat, band, install, sheet, repeat; specs from `faces.yml` plus
  `art/textures/specs.yml`, Codex through `codex_slot.sh`; install writes the runtime tree and the master to
  `assets_source/worlds/kore/textures_x4/`), `kr_faces.py`, `kr_terrain.py` (write, swatches; derive and cook come
  with T0-8), `kr_sky_check.py` (offline sky check), `kr_testview.py` (Kore faces on MM6's sci-fi.blv through an
  overlay, a tour in Kore's heavy slot), `look_metrics.py` (the views' measures; captures cropped to the middle
  1350 x 900; ranges from `art/look/ranges.yml`; `sheet()` for lanes O and D), `kr_paintover.py` (run, accept).
  `kr_sky.py` and `kr_ui.py` are written with T0-5 and T0-9, where they are first used.
  Proof: `kr_rawall` went Codex (main and seam pass) -> finish -> 3 x 3 check -> depth pass -> classes -> install
  -> a game capture: `output/kore/review/T/testview_rime.jpg` (sheet), `output/kore/review/T/repeat_kr_rawall.jpg`.
  It reads as bone-white alloy panels on the 128 grid; in a lit corridor it is near white (the look lock sets the
  wall tone).

- **T0-3 the look lock** (2026-12-05), **accepted by the orchestrator 2026-12-05, as written** (LOOK.md section 8): [`art/look/LOOK.md`](../art/look/LOOK.md) (direction,
  how a picture is judged, ranges per place, light per place, rules and albedo targets per tile set, outdoors,
  paint-overs) and [`art/look/ranges.yml`](../art/look/ranges.yml) (each place's ranges from its views, widened for
  game frames; the allowed distance from a capture's own painting), read by `art/tools/look_metrics.py`. First
  paint-over accepted: [`art/look/paintovers/d02_v2_tube_gallery_paint.png`](../art/look/paintovers/) (a look-only
  material study of Rime Alloy on a stand-in capture; sheet beside it). Kore's own maps' paint-overs are pending
  their first captures (lanes D and O).

- **T0-4 Rime Alloy and Glasshouse** (2026-12-05): all 34 wave-0 faces finished with relief, classes and glow and
  installed in the runtime tree (`art/textures/work/runtime/worlds/kore/`: 33 cooked x4 textures, x2 PNGs, 66
  surface maps, `glow_kore.txt`), masters in `assets_source/worlds/kore/textures_x4/`. Sheets
  `output/kore/review/T/rime_alloy.png`, `glasshouse.png`, `repeat_<key>.jpg`; in the game on MM6's sci-fi.blv:
  `output/kore/review/T/testview_rime.jpg`, `testview_glass.jpg`. Method notes: the trims (`kr_ratrim`, `kr_raslit`)
  are slices of the finished wall with a drawn cyan channel; `kr_rascan`, `kr_ghpane`, `kr_raglass` are drawn;
  `kr_ghrib`, `kr_ghtrim` were painted as seamless stacks of four bands and one band kept; `kr_ghbed` is a u-only
  strip; module tiles are rolled onto their grid by `kr_tex.py align`; gates are painted 6:5 and stored square (the
  cooker takes powers of two only; faces.yml `art`). `kr_raice` failed twice from the board's caustic-like swatch;
  the rethought brief (the views' ice walls as references) worked. **Pending: seen in `kr_p0.blv`** (lane D).
- **T0-5 skies, first part** (2026-12-05): `art/tools/kr_sky.py` draws the built sky (`kr_sky_seams`, the seam grid as
  a still colour layer; `kr_ring_ribs` and `kr_ring_ribs_w`, 16 hull ribs converging over the vault with the lamp's
  rail at its elevation), writes `art/sky/sky.yml` and cooks into `art/sky/work/cooked/engine/rendering/sky/` (lane
  W's deliveries row). In the game (Kore root, New Sorpigal, `sky preset`): no `sky_presets` warning; the vault,
  seams, ribs, the lamp on its rail due east at 40 degrees, the amber Lastleaf vault with the lamp west, the Rind's
  starfield: `output/kore/review/T/sky_tour_r1.jpg`; second round with the themes (fainter seams, wider ribs, the
  Rind's green aurora as the theme's rim glow): `output/kore/review/T/sky_tour_r2.jpg`. **Pending: P11 on
  `kr_p1.odm`** (station E: the seam layer still, the rib ring meeting the wall top in its colour at 2.4, the lamp
  where the bake's shadows say; lane O's map).
- **T0-8 the grounds `kr_p1.odm` uses** (2026-12-05): four Kore layers painted, packed and cooked (`kr_clover`,
  `kr_flagstone`, `kr_stubble`, `kr_leaflitter`), three dry rows over stock layers, all in
  `art/terrain/library_kore.yml` and `art/terrain/work/cooked/`; `art/terrain/world.yml` now names them; every MM8
  tile resolves on both decks and no transition is refused (dry run of the weight tool). **Pending:
  `terrain_materials.py check --world kore` on `kr_p1.odm`** (lane O's weights).
- **T0-6 the plant atlas** (2026-12-05): `art/plants/kr_plants.png` (MM's clump grass, flowers, reeds, fern, dry
  grass by cell; Kore's clover, frost grass, grain and stubble painted on magenta and cut by `process_art.py`),
  `art/plants/families_v2.yml` and `plants.yml` (`art/tools/kr_plants.py`); review
  `output/kore/review/T/plants_review.jpg`. **Pending: patches A and C of `kr_p1.odm` grow it** (lane O; lane W's
  deliveries row for `art/plants/`).
- **T0-7 the fault tag** (2026-12-05): `art/ui/fault_tag/fault_tag_base.png` and `fault_tag_emit.png` (512 x 640, the
  proportions of lane P's 256 x 320 placeholders; the painted socket moved onto the lamp's exact place at 18 % from
  the top, the emissive disc on it). **Pending: it reads from room 4's door of `kr_p0.blv` and under a slab** (lane
  P re-exports `kr_fault_tag_*` with it; lane D's map).
- **T0-10 first versions of all 47 icons** (2026-12-05): `art/ui/install/icons_x2/kr_*.png` (each in its `like`
  icon's canvas, herbs in their own two-cell canvas), masters `art/ui/finished/<icon>_master.png`; sheet beside the
  `like` icons `output/kore/review/T/icons_sheet.jpg`. Known for wave 1 to 4: the two crowns and the two amulets
  (Hatch Seal, Mouldheart) are close; each relic is redone once against lane C's accepted boss (inventory E).
- **Lane P's pictures** (the orchestrator's relay, 2026-12-05): `kr_skypn` drawn; `art/textures/structures/
  snow_column.png` (512 x 1024 RGBA, tiling) drawn for `kr_snow_column`; the other eight structure faces in hand
  (see In flight).

- **The terrain loads** (the orchestrator's blocker, 2026-12-05): `art/terrain/world.yml` names a Kore row only when
  the package root holds both its library entry and its cooked layers (`kr_terrain.py write --root`, default
  `output/kore/root`); until lane W's build installs the cooked layers, clover, flagstones, stubble, field and litter
  stand on their stock rows (the three dry rows over stock layers are usable already). Proof on a scratch copy of
  the root (`output/kore/T/scratch_root`, hard links, the rewritten files real copies): `terrain_materials.py weights`
  and `check --world kore --map kr_p1.odm` pass, and `kr_p1.odm` loads windowed with terrain and plants
  (`output/kore/review/T/p1_ground_r1.jpg`, `p1_ground_r2.jpg`). **Lane W must rebuild the root** for lanes O and P
  to see it (Requests).
- **Lane O's choices applied** (2026-12-05): per-deck tile rules, slopes and shores in `world.yml` `maps`; `kr_p1`'s
  dirt is the ground `field` (stubble's look; the weight tool classifies transitions by world-level colours, so
  stubble cannot be rock-coloured on Lastleaf and dirt-coloured on kr_p1); K-35: `dirt2` is Firstleaf's frost
  ground; `plants.yml` per deck (kr_p1 meadow, clover, grain on field; Firstleaf meadow, clover, sparse reeds on
  loam, frost grass on frost; Lastleaf grain on stubble, dry grass, short stubble on furrow); families at 8 to 10
  candidates (about 6.4 to 7.5 cards a cell); `kr_water` is every deck's shallow water (terrain and faces, `depth:
  shallow`); placeholders mirrored into `assets_source/worlds/kore/textures_x4/` (100 masters: 42 finished, 58
  placeholders) for lane O's bake; lane O's table copied into `art/terrain/INDEX.md`.
- **Lane P's structure faces** (2026-12-05): all ten finished and installed in the runtime tree (`kr_hullpn`,
  `kr_hullms`, `kr_hulltr`, `kr_hullrb`, `kr_hedgewl`, `kr_hedgetp`, `kr_hedgebr`, `kr_skypn`, `kr_skybrk`; the
  hedges with clean alpha), plus `kr_railblk` (fully transparent; see Requests). The fault tag in
  `art/ui/fault_tag/`, the snow column in `art/textures/structures/snow_column.png`.
- Fixed on the way: `kr_tex.py align` had swapped u and v (faces off by 1 to 3 px; `kr_rahull` by 19 texels,
  `kr_hullms` by 4): every aligned master corrected by a lossless roll, depth passes rolled the same way, classes
  recomputed, reinstalled.

- **Liquids split, bakes can run again** (the orchestrator's blocker, 2026-12-05): `art/liquids_kore.yml` has
  `water_kore_clear` (texture `kr_water`, see-through 0.55, **faces only**: lane D lays it for pools, D04's Lily
  tank, D09's cisterns, kr_p0's pool) and `water_kore_deck` (texture **`kr_dwater`**, opaque, terrain and faces,
  `depth: shallow`, also matching MM8's water tiles on Kore maps: lane O lays `kr_dwater` on its liquid faces over a
  carved bed and paints MM8 water tiles on terrain). The engine refuses a see-through liquid on terrain, which is
  what stopped every Kore indoor bake export. Every liquid name (`kr_water`, `kr_dwater`, `kr_honey`, `kr_coolant`)
  now has an opaque flat bitmap for the bake in both texture tiers and in `assets_source/worlds/kore/textures_x4/`
  (104 masters there: 42 finished faces, 58 placeholder faces, 4 liquid bitmaps). Checked: `kr_p0.blv` loads on the
  scratch root with the new file and no liquid error. **Bakes can run again as soon as lane W's build copies the new
  `liquids_kore.yml`** (or a lane's stage root takes it from `art/`).

## In flight

- Nothing of lane T is running (stint 7 stopped at 19:25). Waiting on: lane O's materials rerun for my Firstleaf
  tints and its next round; lane W's ladder and lane E's cloud key (Requests); lane D's next rounds with the drawers
  v3, `kr_ragird` and the Rind's ground keys; Lastleaf (lane O, wave 3, not built).

## Next

1. Firstleaf's next round (lane O, after its materials rerun and lane W's three-entry ladder): copy the captures to
   `output/kore/T/g1/firstleaf_r2/`, `kr_g1.py first <folder> --label r2 --before r1 output/kore/T/g1/firstleaf_r1`
   (the four paint-overs fill the middle column); check the lawns against [126 to 140, 137 to 141, 48 to 53], the loam
   (the Nursery's ground: which layer draws it, lane O), the frost and its fringe, the cream walls, the haze. If lane E's
   cloud key lands, set `clouds: 0` on `kr_petals` and `kr_leaves` in `art/weather/flakes.yml` (its exact name from
   lane E) and judge the light again; if the walls then still read grey, raise `kr_hullpn`'s tone. K-36: if the
   orchestrator moves the decks' view distance, re-shoot `first_v1` (`output/kore/T/g1first/run.sh` pattern).
2. Lastleaf when lane O builds it: `kr_leaves` at its new size, the grain on the real field, the grounds
   (`tools/terrain_materials.py check --world kore --map kr_lastleaf.odm --assets output/kore/root`); the leaves'
   clouds as the petals' (Requests).
3. Lane D's next rounds: the Rind (v1's Dock plates, v2's saturation from the ice; the aurora round 2 now in the root),
   D02 with the drawers v3 (do they read at d02_v4's size?), D04, D01 with `kr_ragird`; `rind_v3` and `d01_v3`
   paint-overs when the miniatures stand; `kr_swpane`'s 0.2 on D13.
4. Wave 5 (T.md section 5): the paper-doll files, final loading pages over accepted captures, the audit. Relics
   follow lane C's accepted bosses as they land.
5. Comb's grey ceiling and the honey in D05's light; the sap in D06; `kr_ghflag` reads olive-dry in D04 where the
   views paint wet grey stone (judge with surface materials on).

## Requests

- **Orchestrator** (stint 7, 19:20): (1) **Firstleaf is in a fog day and dimmed by clouds in every capture, from the
  petals**: `always: ash` carries cloud cover 0.6 + 0.4 x peak (0.74; Lastleaf's leaves 0.72), which scales the baked
  sun by 0.48 and the sky by 0.815 (`applyOutdoorWeatherLighting`) and, with continent 9's one-entry ladder (my stint-2
  advice), fogs from 12,452 to 24,712 (`weatherLadderFog`: threshold `stateCount / 3` is 0 in integers). Fixes: lane
  W's data now, lane E's key next (below). (2) **K-36's far wall**: at 4 the Season Lock wall from `first_v1` is 98 %
  of the far clip and draws 99.6 % sky colour (the steep fade from 55 %): **lost in the last fog band**, also with
  the ladder fog removed. 4.4 leaves it 86 % fogged (no rescue); about 5 makes it a pale band (54 %), 5.5 clear (31 %).
  A decider's question (frame budget, lane O's P9 measure) if the far wall must read; the paint-over
  `first_v1_arrival_paint.png` shows the target. Evidence: `output/kore/T/g1first/farwall_strip.jpg`,
  `farwall_fogfar.jpg`, `vd4/`, `vd44/`, `diag2/02-v1_fogfar.png`.
- **Lane W** (stint 7, 19:20): continent 9's ladder in `world/source/maps.yml`: **`skies: [kr_first_morning,
  kr_first_morning, kr_first_morning]`** (three entries): the threshold becomes 1, ash never moves the position past
  the overcast index 1 (0.74 at most), so the decks never fog from the petals or leaves; after the ending only heavy
  rain fogs (position toward the storm index 2). One entry fogs on any cloudy day (my stint-2 claim "one never fogs"
  was proven on a clear day only; I was wrong). Your 19:01 to 19:09 syncs took my hull faces, grounds, frost grass and
  the raised aurora; the next one takes `art/terrain/world.yml` (frost toned, 19:13), `art/sky/sky.yml` (the Rind's
  rim glow, 19:10), the drawers v3 and `kr_ragird` (runtime tree), `INDEX.md`.
- **Lane E** (stint 7, 19:20): an opt-in key so a world's `always` flake weather brings no clouds: e.g. a flake look's
  `clouds: 0` (a multiplier of the spell's cloud cover; Hesper's ash keeps its clouds, every other world unchanged),
  read where `spellCloudCover` and the `always` hold set `sample.cloudCover`. With it Firstleaf's baked sun is not
  halved (measured: with sun x2.07 and sky x1.23, the clouds' inverse, the walls and lawns reach 80 to 90 % of the
  views' values; under the clouds 60 to 70 %). Optional and small: the one-entry ladder's threshold (`stateCount / 3`
  in integers) fogs at any cloud; a ladder of fewer than three entries could never fog.
- **Lane O** (stint 7, 19:20): (1) **rerun Firstleaf's materials step** (`maps/deck_tools/materials.py firstleaf` or
  your next `build.py --maps firstleaf`): your `kr_firstleaf.yml` carries the tints of the old `world.yml`; mine are
  new (lawns warmer and brighter (148, 150, 48), loam (120, 100, 74), frost (222, 220, 222)); previewed with your file's
  tints scaled (overlay `output/kore/T/overlay_s7_terrain/`, `output/kore/T/g1first/fix2/`): lawn [126, 134, 59]
  against first_v2's [140, 141, 53] (was [113, 125, 63]). (2) The new hull faces (`kr_hullpn`, `kr_hullms` v2: cream
  ashlar) change two masters your bake reads: re-bake with the next install (`tools/lighting/stale_bakes.py`). (3)
  **The frost fringe** (first_v12): paint the frost layer half a cell to a cell past the `dirt2` circle with a jagged,
  noisy falloff, so the lawn at the edge is rimed (my frost grass is white now: `kr_plants.png` cell 10). (4) **The
  Nursery Rows' ground** did not move with the loam tint in my preview ([67, 53, 40] red-brown mulch in both, the
  painting's loam [82, 67, 51]): which ground or face draws the rows there? (5) The four west-third paint-overs are
  accepted (`art/look/paintovers/first_v1_arrival_paint.png`, `first_v2_terrace_from_lawns_paint.png`,
  `first_v3_glasshouse_paint.png`, `first_v12_the_fall_paint.png`): your sheet's middle column. They show what
  stays yours: v1's First Tree on its hill (lane P's crown), v2's bank under the terrace with ivy (the painting's is
  masonry), v3's banked land up to the north wall.
- **Lane D** (stint 7, 19:20): (1) **`kr_rgice`, `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack`**: four floor keys for the
  Rind's ground layers (set `rind_ground` in `art/textures/faces.yml`, role floor, never on a wall; placeholders in
  the layers' mean colours, masters in `assets_source`); lay them in `maps/rind/atmosphere.yml` `ground` for
  `kr_ramoss`, `kr_rafrost`, `kr_rafloor`, `kr_raslab`. (2) The heated track: keep your tint 0.5. (3) **`kr_ragird`**:
  the plain verdigris riveted girder (tile 256, module 256 x 128, `patina`) for D01's and D02's ceiling rails (in
  the runtime tree once its chain lands; see In flight). (4) **D02's drawers v3**: `kr_radrawr` and `kr_radrred` now
  2 x 4 a tile (drawers 128 x 64; v2's 4 x 8 drew two to three times smaller than d02_v3 and d02_v4 paint them);
  masters in `assets_source` for your bake. (5) The Rind's aurora is raised (curtains 19 to 50 degrees up, peak
  toward the north-east) and the green rim glow faint: `output/kore/review/T/g1_rind_aurora4.jpg`: v2's middle is black
  now (dark 18 % against r10's 8.5 %), v6 passes; v2 still reads saturated from the blue ice walls and ground (0.38
  against 0.22), and v1's raised slab of tan plates is still against the painting's cyan-lit ice plates.

- ~~**URGENT, lane P and the orchestrator**~~ **closed: lane P reinstalled the urn at 19:00** (meshes 1 and 2 without
  LOD extras now; my 19:10 run loaded every model). For the record (stint 7, 19:02): from lane P's install of 18:50 **no decoration model of
  Kore loaded in the root**: the game logs `Decoration models failed to load: model mesh LOD reference is invalid or
  duplicated` (my runs `kore-T-first-clear4` and `-clear5`, 18:58 to 19:01: Firstleaf with no trees, rail, pylons,
  saplings). The file is **`output/kore/root/worlds/kore/models/kr_planter_urn_broken.glb`**: meshes 1 and 2 carry
  `openyamm_lods: [1, 2, 3]` with only three meshes (index 3 does not exist and each lists itself;
  `engine/models/GltfModelLoader.cpp` refuses the whole set). Checked all 90 Kore GLBs: it is the only one. It hits
  every map that loads that model (Firstleaf for certain; lane D's rind r9, d02 r4 and d04 r1 to r3 runs loaded
  their models fine).

- **Lane W** (stint 6, 18:20): rebuild the root for (1) the runtime tree `art/textures/work/runtime/worlds/kore/`:
  the Sunworks set (13 faces), `kr_radrawr` v2 and `kr_radrred` v2 (D02's drawers), `kr_ghdado` v2 (D04's dado),
  `glow_kore.txt` with `kr_swcomb`, `kr_swseam`; (2) the sky: `art/sky/sky.yml` and the cooked folder (`kr_rind_stars`,
  `kr_ring_aurora`, **`kr_night_ice`**, `kr_moon_skylight`): your 18:02 build caught my cook halfway and the root's
  `sky.yml` names `kr_night_ice`, which the root lacks (cooks now land whole, renamed into place); (3) `world.yml`:
  `mapLoadingScreens` `kr_d13.blv`, `kr_d14.blv: kr_load_sunworks`, and the `completion` block of
  `art/ui/certificate/completion_block.yml` (art `krwinbg`, in `art/ui/install/icons_x2/`; the text is a proposal,
  yours to word). (4) The new icons `kr_relic_petal`, `kr_relic_plume`, `kr_relic_bullhorn` (same folder).
- **Lane D** (stint 6, 18:20): (1) `kr_raglass` is laid at **0.12** in `faces.yml` now (the orchestrator's relay of
  your question; one source): drop your override; `kr_swpane` (D13's glass floor) 0.2, judged again on D13. Glass
  faces do not count toward the 45 % share (LOOK.md, the orchestrator's ruling). (2) The Rind: the sky is black now
  with the aurora's curtains (in the root since 17:41/18:02), so the courts' ground is what misses: v4 to v6 mean 71
  to 76 against the paintings' 99 to 106 (`output/kore/review/T/g1_rind_sky_r2.jpg`): lay the Rind ground layers
  (`kr_rindice`, `kr_crust`, `kr_hullplate`; the orchestrator told you) and light the snow and ice brighter; v1's
  raised slab of near-white plates (mean about 200) still against the painting's dark cyan-lit plates.
  (3) D02 r2 (`g1_d02_r2.jpg`): v1 passes; v2 to v4 evenly lit (darkest cells 116 to 120, the look lock 104 or
  less): corners and bays in shade; my drawer wall was the blue frost-fern tiles: **`kr_radrawr` v2** (4 x 8 small
  cream drawers with handles on the 128 module) and **`kr_radrred` v2** (the same layout in oxblood) are installed,
  masters in `assets_source/worlds/kore/textures_x4/` (your bake reads them). (4) D04 r1 (`g1_d04_r1.jpg`): v1, v4
  pass; **`kr_ghdado` v2** (one even bottle green; v1 drew as a checkerboard) installed; v2 palm house 128 against
  157: brighter white glazing and daylight. (5) D01 r4 (`g1_d01_r4.jpg`): v1, v2 pass; the rail beam's face reads
  as a mossy lattice where the painting's girder is plain verdigris bronze. (6) D13, D14: every Sunworks face is
  finished (`art/textures/INDEX.md`): `kr_swseam` is the glowing gold light trim, `kr_swcomb`'s leaks glow,
  `kr_swcalm` for large walls, `kr_swfrst` for D14's Winter ring.
- **Lane P** (stint 6, 18:20): (1) `kr_relic_plume` and `kr_relic_bullhorn` are final for wave 4 (masters
  `art/ui/finished/kr_relic_plume_master.png`, `kr_relic_bullhorn_master.png`: a phoenix feather flame red to gold;
  the First Bull's dark horn in brass bands on a leather belt); `kr_relic_petal` is redone (a curved serrated
  orchid-white mantis blade): remake its ground model if it was made from the old master. (2) D02's thaw tubes glow
  near white (v2: 12.8 % of the frame over 215; the painting's tubes are cyan-lit ice with a dim shape inside).
  (3) The Rind's fins (v6) carry no lit cyan edge (the painting's fins glow along one edge).
- **Orchestrator / lane E** (stint 6): the Skylight is the after-ending moon (`kr_moon_skylight`), but a moon disc
  is lit by its phase (`fs_sky.sc` `moonDisc`): it drew as a crescent at 23:30. A window should not wax and wane: a
  preset key that holds the moon full (or unlit by phase) would be lane E's small item; until then the Skylight
  shows phases (a named stand-in). Not needed for play.

- **Lane W** (stint 5, 17:15): rebuild the root for (1) the runtime tree `art/textures/work/runtime/worlds/kore/`
  (the Granary's 13 faces, the Rot's 10, `kr_ghalga`; `glow_kore.txt` with `kr_grvent`, `kr_grchaf`, `kr_rtcaps`);
  (2) `art/terrain/world.yml` (Lastleaf's furrow and compost grounds now name `kr_furrow` and `kr_compost`);
  (3) `art/liquids_kore.yml` (sap round 3, `[244, 122, 4]`, settled); (4) `art/weather/flakes.yml` (`kr_leaves` a
  quarter larger); (5) `world.yml`: `mapLoadingScreens` `kr_d08.blv`,
  `kr_d11.blv`, `kr_d12.blv: kr_load_granary`, `kr_d10.blv: kr_load_rot`, `kr_lastleaf.odm: kr_load_lastleaf`, and
  `kr_load_lastleaf` added to `loadingScreens` (the three pictures are in `art/ui/install/icons_x2/`). The stint-4
  request below is done (in the root since your 16:18 and 16:38 rebuilds).
- **Lane D** (stint 5, 17:15): (1) the Granary (D08, D11, D12), the Rot (D10) and `kr_ghalga` (D09) are finished
  (`art/textures/INDEX.md`; masters in `assets_source/worlds/kore/textures_x4/`, which your bakes read): `kr_grvent`
  and `kr_grchaf` glow, `kr_grgrat` is a clean cut-out, `kr_rtveil` carries a graded alpha meant to be laid
  translucent at 0.6 as faces.yml says (strands opaque, holes alpha 40, so 0.6 and 0.09), never as an ordinary face;
  `kr_rtcaps` glows. (2) Liquids are all settled: honey `[240, 150, 32]` (shallow, half wading speed), sap
  `[244, 122, 4]` (glowing, D06's Sap cistern), coolant (D03); bake when ready.
- **Lane D** (stint 5, 17:17; G1 sheet of D01 r2, `output/kore/review/T/g1_d01_r2.jpg`): v1 and v2 now meet their
  paintings' brightness (126 and 128 against 136 and 133); (1) both are evenly lit (darkest cell 105 to 108, the
  look lock wants 104 or less): let corners and slab bays keep some shade; (2) v1: a near-black band across the back
  wall under the two tags (the painting's cyan strip; a trim face drawn unlit or the wrong face?); (3) v2: place lane
  P's `kr_pressure_tank` for the square stand-ins; (4) v3: the window's sky is a grey haze, not `kr_first_morning`
  (your stand-in row "D01's held 08:30").
- **Orchestrator** (stint 5): (1) from about 16:30 to 17:02 Kore's three heavy slots were held by jobs waiting for
  memory inside `tools/heavy.sh` (cap plus 24 GB available and swap under half): nothing of Kore's could start until
  swap fell under half at about 17:02. A slot held by a job that cannot start blocks the queue behind it. (2) For any
  lane that proves a QBit's effect in a screenshot tour: the console's `qbit` and `event` run outside the scene and
  the tour stops the world update, so weather.yml's `until_qbit` chain never re-resolves there; a sky theme does
  switch live; use `reload map` after the QBit (lane E could make the console's `event` apply the event state as
  the scene does, if wanted; not needed for play).

- **Lane W** (stint 4, 16:20; **done**, in the root since 16:38): rebuild the root for (1) the runtime tree: Heartwood and Comb's 20 finished faces,
  the flattened `kr_raice`, the bake bitmaps of `kr_honey` and the new `kr_sap`
  (`art/textures/work/runtime/worlds/kore/`); (2) `art/liquids_kore.yml` (coolant without crust, honey shallow at half
  wading speed, the new `sap_kore`); (3) `art/sky/sky.yml` and the cooked sky folder (`kr_last_afternoon` from the
  views; `kr_first_summer` and `kr_last_winter` with a moving lamp and the new `kr_ring_ribs_free.oytex`: lane O's
  P10 night); (4) `art/terrain/library_kore.yml` and the cooked layers `kr_furrow`, `kr_compost` (then I rerun
  `kr_terrain.py write`); (5) `world.yml` `mapLoadingScreens`: `kr_d05.blv: kr_load_comb`, `kr_d06.blv:
  kr_load_heartwood` (the pictures are in `art/ui/install/icons_x2/`). Stint 3's request (sky round 3, lawns,
  plants, hedges) is still open: the root's `world.yml` and `plants.yml` are of 14:52.
- **Lane D** (stint 4, 16:20): (1) G1 sheet of the Rind r3 (`output/kore/review/T/g1_rind_r3.jpg`): v4, v6, v7 pass;
  the Dock's floor plates are lit near white (v1: 20.9 % over 215, mean 118 against 80; the painting's plates are
  dark and cyan-lit: lower the light on the Dock's floor or lay a darker plate there); v2 and v3 wait on r4's ridges
  and miniature. (2) `kr_raice` is flattened (no tile grid at distance on the tall ice walls; master in
  `assets_source`, so your next bake reads it). (3) For D05 and D06: every Comb and Heartwood face is finished
  (`art/textures/INDEX.md`); liquids: lay `kr_honey` for D05's channels and the Royal ring (shallow, slows the party),
  `kr_sap` for D06's Sap cistern (glowing amber, self-lit), `kr_coolant` for D03; settled now, before your bakes.
- **Lane P** (stint 4, 16:20): D06's petal storm picture for the crown's shells:
  `art/textures/structures/petal_storm.png` (512 x 1024 RGBA, wraps both ways; read it in place as the snow column).
- **Lane P** (stint 4, 15:39): the fault tag's plate is toned down (`art/ui/fault_tag/fault_tag_base.png`, enamel
  luma 177 -> 138; the emission map unchanged): please re-export every `kr_fault_tag*` GLB with it (lane D measured the
  plates as 81 % of kr_p0's drop-room glare).

- **Lane W** (stint 3, 15:00): rebuild the root for (1) the sky, round 3 of the ribs (`art/sky/sky.yml`: Firstleaf's
  and Lastleaf's `cloud_shadow` changed; `art/sky/work/cooked/engine/rendering/sky/kr_ring_ribs*.oytex`, now 4096 x
  1024); (2) `art/terrain/world.yml` (rock transitions `rk*` are `[clover, meadow]`; meadow, clover and flagstone
  targets brighter and warmer); (3) `art/plants/families_v2.yml` and `plants.yml` (larger cards, grain 24 candidates;
  kr_p1's field density 1.0, Lastleaf's grain 0.31); (4) the runtime tree (`kr_hedgewl`, `kr_hedgebr` despilled).
  Your deliveries rows already carry all four.
- **Lane O** (stint 3, 15:00): (1) after lane W's rebuild, rerun kr_p1's materials step (`maps/deck_tools/materials.py
  p1`, or `build.py --maps p1`): the weights and plant files change with the new `world.yml` and `plants.yml` (proven
  on my scratch root `output/kore/T/scratch_w3`: `terrain_materials.py check` passes). (2) The brown line round the
  clover lawn: the rock ring's dirt part is meadow now; what is left is the `grdrt*` ring's dirt half (88 of kr_p1's
  148 `grdrt*` tiles border the lawn, 60 the grain field, so no tile rule can tell them apart): please lay `meadow` as a
  painted layer over the lawn's transition ring (the cells between `LAWN` and the meadow, one cell wide) in
  `gen.paint_layers`, and the same round every clover lawn on Firstleaf. (3) The grain field's middle stripe is bare
  in my captures (your mask's walk?); with 24 sheaves a cell the field should read as a mass where the mask allows.
- **Lane P** (stint 3, 15:00): the hedge crests: `kr_hedgewl` and `kr_hedgebr` are despilled (the magenta fringe cut
  away, the colour under alpha 0 the nearest leaf's or branch's in both tiers; masters in
  `assets_source/worlds/kore/textures_x4/`, runtime in `art/textures/work/runtime/`). Re-export the hedge GLBs if they
  carry the pictures.
- **Lane D** (stint 3, 14:52): kr_p0 r9 meets the paint-overs (room 4 mean 132 against 131, the gallery 104 against
  106); the drop room is flat now (darkest cell 113, the look lock's ceiling 104): let corners and slab bays keep a
  little shade; the tags glare (5.5 % over 215).
- **Orchestrator** (stint 3): Kore's heavy slots were full from 14:16 to 14:43 (my run waited 27 minutes): one was
  held by a Hesper bake (`hesper_hive/maps/bake.py vharakesh`, from 13:34) through Kore's `heavy_slot.sh`.

- **Lane W** (stint 2, 14:05): (1) copy the six new terrain rows and layers (`deliveries.yml` already carries
  `art/terrain/library_kore.yml` and `art/terrain/work/cooked/engine/terrain_materials/`; a rebuild picks them up),
  then I rerun `kr_terrain.py write`; (2) `world.yml` loading pages: `loadingScreens: [kr_load_rind,
  kr_load_firstleaf]`; `mapLoadingScreens`: `kr_rind.blv: kr_load_rind`, `kr_d01.blv`, `kr_d02.blv`, `kr_d03.blv:
  kr_load_stacks`, `kr_firstleaf.odm`, `kr_p1.odm: kr_load_firstleaf`, `kr_d04.blv`, `kr_d07.blv`, `kr_d09.blv:
  kr_load_glasshouse` (the pictures are in `art/ui/install/icons_x2/`, which your build copies).
- **Lane D** (stint 2, 14:10; the Rind's look, round 1): (1) `maps/rind/atmosphere.yml` `open_sky` preset
  `kr_rind` (the theme `kr_rind` carries the green aurora as `rim_glow`; `above_clouds` draws clouds); (2) light:
  every view is mean 47 to 61 and flat; the paintings put bright ice, plate and fins against a black sky. Raise the
  ambient on the ice and plate (the look lock keeps the Rind's night ambient at 0.18 or more, never flat) and let
  the fins' edges, the gate ring and the hatch lamps pool light (rule 15); (3) the ground as terrain once lane W
  installs my layers (below). Paint-overs of views 1 and 2 follow as targets.
- **Lane D** (stint 2, 14:05): the Rind's ground layers for `kr_rind_blv.yml` are in `art/terrain/INDEX.md` ("The
  Rind's ground"); their cooked layers come with lane W's next rebuild.

- **Lane W** (stint 2, 13:45; the look of every deck): (1) continent 9's `skies` in `world/source/maps.yml`: one
  entry, `[kr_first_morning]` (my sky alias). A list of seven rolls fog days at every position past its first third
  (`weatherLadderFog`); one entry never fogs (proven on `kr_p1` in my overlay, `output/kore/T/p1_r5/`). The decks'
  themes still pick their own presets. (2) `kr_p1.odm`'s weather: `always: ash, ash_look: kr_petals, peak: 0.35` (lane
  O's request), not `kr_air_snow` (my comment misled; `kr_air_snow` has no haze now and is no deck's weather).
  (3) Rebuild the root for my new `art/sky/sky.yml`, the cooked sky textures (new ribs) and `art/weather/flakes.yml`.
- **Lane D** (stint 2, 13:45; Rime Alloy bakes): `kr_p0`'s r7 bake reads half as bright as r5's and under the look
  lock: the drop room mean 63, the gallery 70, the pool room 53, the Pad 55 (Rime Alloy views 72 to 142, floor 60).
  The hue is right. Targets: `art/look/paintovers/p0_room4_paint.png` (the drop room at mean 131) and
  `p0_room3_paint.png` (the gallery at 106). For the Rind, D01 and D02, please raise the kit's Rime Alloy profile
  (`ambient_scale` 0.6 and the cyan emitters' `strength` 2 in `kr_p0.bake.json`) until the rooms reach about 100 to
  130 with the cyan pools kept; D01's halls (`d01_v1` 136) are the brightest. My captures: `output/kore/T/p0_r2_on/`.
- **Orchestrator** (stint 2, 13:45; a decider's question): the decks' intended views read the far hull wall and the
  far land from the terrace (about 62,000 units); at `view_distance_scale` 2.4 (38,860) everything past about 21,000
  fades into the horizon colour (the engine's steep fade from 55 % of the view distance), so `first_v1`, `first_v2`
  and the far crown check will not match however the sky is set. Whether a scale of about 4 fits the frame budget is
  P9's to measure (lane O, the quiet slot).
- ~~**Lane W** (2026-12-05, urgent for lanes D, O and P)~~ **closed 13:11** (lane W's rebuild carries all of it): rebuild the root so it takes `art/liquids_kore.yml` (the
  split water; the old file stops every Kore bake), `art/terrain/world.yml` (stock fallbacks until Kore's layers are
  there), the runtime tree (now with the four liquid bitmaps) (`art/textures/work/runtime/worlds/kore/`: 42 finished
  faces, 58 x4 and x2 placeholders, surface maps, `glow_kore.txt`), `art/liquids_kore.yml`, `art/sky/sky.yml` and its
  cooked textures (`art/sky/work/cooked/engine/rendering/sky/`), and add rows: `art/terrain/work/cooked/engine/
  terrain_materials/` into the root's `engine/terrain_materials/` (then I rerun `kr_terrain.py write` and Kore's own
  ground rows take over), `art/plants/` (`kr_plants.png`, `families_v2.yml`, `plants.yml`) into
  `worlds/kore/terrain_decorations/`, `art/weather/flakes.yml` merged into `rendering/weather/weather.yml`.
- **Lanes D and O** (2026-12-05): water names: lane D lays `kr_water` (see-through, faces only); lane O lays
  `kr_dwater` (opaque, shallow) on its liquid faces and MM8's water tiles on terrain. Your stand-in face masters can
  go: `assets_source/worlds/kore/textures_x4/` holds every name (placeholders where unfinished).
- **Lane O** (2026-12-05; the orchestrator routed it): your table is copied into `art/terrain/INDEX.md`; note that `kr_p1`'s dirt ground is named
  `field` (stubble's look; the weight tool would refuse `rk*` tiles split between clover and stubble, both
  rock-coloured at world level). Please let your density mask drop the land behind the walls: the 180 square's
  plants were 227,291 instances with the land outside counted, about half of them nobody sees.
- ~~**Lane P** (2026-12-05)~~ **closed 13:20** (P_STATE: `kr_railblk`, the tag and the snow column re-exported): (1) your ten structure faces are finished in the runtime tree (lane W's rebuild brings
  them). (2) `kr_railblock` is 12 bytes and a BLV or ODM face name holds ten: please name it `kr_railblk` (a fully
  transparent placeholder of that name exists). (3) The fault tag's pictures are
  `art/ui/fault_tag/fault_tag_base.png` and `fault_tag_emit.png` (512 x 640, your 256 x 320 proportions; the lamp
  disc at 18 % from the top, as your LAMP_V 0.82). (4) The snow column's picture is
  `art/textures/structures/snow_column.png` (512 x 1024 RGBA, tiling both ways).

- **Answered for lane P and every map lane** (2026-12-05, P's "urgent" note of 12:10): placeholders are now written
  in both tiers, `textures_x4/<key>.png` (four pixels a unit) and `textures_x2/<key>.png`, so Studio and the game
  find every `kr_*` name; a finished face's cooked `textures_x4/<key>.oytex` replaces its x4 placeholder
  (`kr_tex.py install` removes the PNG). Lane P's nine structure names are frozen as they are (no re-export):
  `kr_hullpn`, `kr_hullms`, `kr_hulltr`, `kr_hullrb`, `kr_hedgewl`, `kr_hedgetp`, `kr_hedgebr`, `kr_skypn`,
  `kr_skybrk` (set `structures` in `art/textures/faces.yml`, placeholders now, art in wave 1 as the inventory
  says; finished since). Lane W's next build must copy the runtime tree again for the game to see them.

- **Orchestrator** (2026-12-05), views text: D04's view 3 calls the 768 x 640 gate 4-6 `kr_ghdoor`; the gate picture
  is `kr_ghgate` (doors are 1:1, gates 6:5). The same holds wherever a view names a door picture for a gate; D01's
  gates already say `kr_rahatch`, which is the Rime Alloy gate.

## Stand-ins

- Faces: no placeholder left but `kr_railblk` (transparent by design) and the four `kr_rg*` terrain keys; 99 of 104
  faces finished (2026-12-05 19:20; `kr_ragird` added and finished).
- Grounds: Firstleaf's meadow, loam and gravel are stock rows, tinted (meadow and loam tuned on Firstleaf's round 1,
  2026-12-05; gravel is not in lane O's eight layers). The Rind's four ground keys `kr_rg*` are flat placeholders by
  design (terrain draws them).
- Skies: the Skylight moon (`kr_moon_skylight`) waxes and wanes, lit by the engine's moon phase (a window should
  not: lane E's key, Requests); the root's `sky.yml` names `kr_night_ice` before the root has it (lane W's next
  rebuild).
- Icons: first versions still, but for the relics redone or final (`kr_relic_petal` second pass; `kr_relic_plume`,
  `kr_relic_bullhorn` final for wave 4) and the 29 wave-1 icons; the other relics wait for their bosses (Hatch
  Warden, Winter Warden, Comb Queen, Spring Warden, White Hart, wave 3's six, the Lamplighter, the Husbandman). The
  eleven box pictures are painted. Loading pages: all ten painted (`kr_load_sunworks` 2026-12-05), from views, not
  yet over accepted captures (wave 5). The certificate is painted (`krwinbg`).
- Paint-overs over stand-in geometry (look targets; redo if the map lane's pieces read differently):
  `first_v1_arrival` (the First Tree for the obelisk and crown box), `first_v3_glasshouse` (saplings for the pink
  bushes) (stint 7);
  `d01_v2_pressure_hall`, `rind_v4_antenna_field`, `rind_v6_rimeworks_foot` (stint 3); `d02_v3_thaw_bay` (the tube
  painted burst), `d04_v4_stove_house` (the stand-in blocks painted as tiled planters), `d04_v1_potting_hall` (its
  dado copies the capture's old checker).

## Codex calls

G1 and Firstleaf (stint 7, 18:40 to 19:25): 20: paint-overs 5 (`first_v1`, `first_v2`, `first_v3`, `first_v12`
twice); `kr_hullpn` and `kr_hullms` v2 main, seam and depth passes 6; `kr_radrawr` and `kr_radrred` v3 main, seam and
depth passes 6; `kr_ragird` main, seam and depth passes 3. Second rounds: `first_v12` (the lattice band); no image past
two rounds.

Wave 4 and G1 (stint 6, 17:24 to 18:20): 56: Sunworks main passes 11, seam passes 9, depth passes 11; `kr_radrawr` v2,
`kr_ghdado` v2, `kr_radrred` v2 with their seam and depth passes 10 (one dado depth pass stopped and rerun after a
state.json race of my own); `kr_load_sunworks` 1; the certificate 1 (two candidates); icons 3 (petal, plume,
bullhorn); paint-overs 9 (D02 v1, v3, v4; D04 v1 twice, v2, v3, v4; the Rind's v5, its second round running). Second
rounds: `d04_v1` (too dark), `rind_v5` (water for ice); no image past two rounds.

Wave 3 (stint 5, 16:38 to 17:24): 52: Granary seam passes 5 and depth passes 13; Rot and `kr_ghalga` main passes 10 and
`kr_rtgate` 1, seam passes 9, depth passes 11; loading pages 3. No second rounds: every return accepted; no
paint-overs (no new captures).

Wave 3 (stint 4, ahead, from 16:26): 23: Granary main passes 14 (round A 8, `kr_grband` v2, round B 5), seam passes
7, and `kr_grflut` v2 and `kr_grpier` v2 (running at the stop).

Wave 2 (stint 4, from 15:36): 68: Heartwood and Comb main passes 23 (three second rounds: `kr_cbcell`, `kr_cbprop`,
`kr_cbroyl`), Lastleaf's grounds 2; seam passes 17; depth passes 24 (two retries: `kr_cbwax`, `kr_cbprop`); loading
pages 2. No paint-overs this stint (no new captures).

Wave 1 (stint 3, from 14:00): 5 (paint-overs: `d01_v1`, `d01_v2`, `rind_v4`, `rind_v6`, `rind_v7`).

Wave 1 (stint 2, to 14:20): 40 (paint-overs 6: p0 room 4, room 3 twice, kr_p1 station E, the Rind's views 1 and 2; grounds 19: six main passes, the ice's
second, six seam passes, six depth passes; box pictures 11; loading pages 4).

Wave 0: about 180 (wave-0 faces with seam and depth passes about 90; lane P's structure faces with seam and depth passes 19; 4 grounds with seams and depths 12; 47 icons; 3 plant sheets; 2 fault tags; 1 paint-over).
