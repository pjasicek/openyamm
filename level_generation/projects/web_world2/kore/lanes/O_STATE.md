# Lane O: state (outdoor maps)

Kept by lane O's worker (`PLAN.md` rule 20). A new worker can take over from this file alone. Newest first in each
section. Paths are under `level_generation/projects/web_world2/kore/` unless they start at `output/` or the repository.

## State

- 2026-12-05 21:55 (stint 5) **PAUSED by the orchestrator (the user's word). Nothing of lane O's runs.** Where it
  stopped: the root (`output/kore/root`) holds **Firstleaf round 2b** with its own bake (map and scene 20:02, lighting
  20:29; loads; walk, seven checks and lane W's `route_slice1` passed on it) and **kr_p1 round 4**. Round 2c is
  generated and validates but is **not installed**: its cycle was stopped by lane O in its overlap check (the cycle's
  script and, orphaned to `systemd --user`, its `build.py` seven seconds old, before any build; each pid checked; lane
  W's `build.py` stages its work, so the root was not touched; lane W's stage folder `output/kore/W/stage/firstleaf`
  stays until the next run). `maps/firstleaf/built.json` and `ids.lock.yml` are still round 2b's; `sketch.yml`,
  `plan.yml`, `tour.yml` are round 2c's (generated, unbuilt). Not run, by the pause: round 2c's checks, route,
  capture and sheet; station L's window.
  **To resume** (after the orchestrator's word), from `level_generation/projects/web_world2/kore`:
  1. `maps/cycle.sh firstleaf > ../../../../output/kore/O/firstleaf/runs/round2c.log 2>&1` (round 2c: destructibles,
     rows retired, canister in the block, the Season Lock's click on the door leaf, the rail at x 30.6875).
  2. `../../../../output/kore/O/firstleaf/runs/checks.sh` (all seven), then
     `../../../../output/kore/O/firstleaf/runs/route.sh route_slice1`.
  3. `python3 maps/deck_tools/tour.py firstleaf --capture 3`, then `python3 maps/deck_tools/sheet.py firstleaf 3 --last 2`
     (the corrected tour: the eye now where the paintings put it).
  4. `python3 /home/pjasicek/github/OpenYAMM/tools/lighting/stale_bakes.py --assets /home/pjasicek/github/OpenYAMM/output/kore/root --check`.
  5. Station L at 5: in `output/kore/O/firstleaf/perf/s1_window.sh` set the tag to "lane O station L", the minutes to
     40 and the measure to `--stations L --scales 5`, then run it in the background (no other session's build beside it).
  6. Wave 2 (Next 3).

- 2026-12-05 21:50 (stint 5, **stopping at a clean point for context; one job of lane O's running**): the orchestrator
  fixed the tours (a shot's position is the party's feet; `views/tours/*.tour.yml` rewritten) and moved the rail for
  lane P's waist-high balustrade (about 100): the rail's line 0.7 cell before the arrival (x 30.6875), the shelf's
  edge on node 31 (3.5 cells deep), the ramp's head on node 31, the halt at (28.9, 81.4); O4 amended; lane O's
  `fl_eye_*` shots dropped (the intended views now stand at the painted eye); Firstleaf's and kr_p1's tours recopied.
  Round 2c's first cycle was stopped by lane O before its build (its two pids, checked) and rerun with the move.
- 2026-12-05 21:40 (stint 5): Firstleaf
  round 2b is installed with its bake at view distance 5 (K-37): the terrace for `first_v1` (O4), lane P's finished
  wave-1 pieces, lane T's tints and v2 hull faces, the frost fringe, D05's and D06's doors and arrivals, the east's
  halts with handcars, Cradles 3 to 7, type bed 2. Walk, the seven checks and lane W's `route_slice1` pass; round 2's
  sheet is made and read. The slice-1 measure: station T passes at 5 (vegetation 153 us); station L was spoilt by
  another session's builds and must be measured again. **Round 2c's install is running** (In flight): the panes and
  the ice block as real destructibles (W-9 parts 3 and 4), their rows retired, the Season Lock's click on lane P's
  door leaf. kr_p1 round 4 installed. Resume: In flight, then Next.

- 2026-12-05 18:55 (stint 5, Firstleaf round 2): started from the orchestrator's notes on `firstleaf-r1.jpg`: (1)
  `first_v1_arrival`: the terrace's edge and rail come to a few metres ahead of the arrival and the land beyond falls
  to the valley (sites move, not the edge); (2) the monorail keeps its height, with lane P's slender pylon and beam;
  (3) view distance 4 once lane E publishes Studio's raised cap (the source schema says 6 since 18:4x; the published
  `oymap` of 18:37 still caps at 3); (4) the stale bake and the two tree fixes go in with the reinstall; then the
  slice-1 measure at 4 in a quiet window, lane W's route through the west third, wave 2. **Found**: the tours put
  each view's eye z as the party's foot z (`views/make_views.py` `tour_position`; the engine: "Tour positions are exact
  party-foot coordinates", `GameApplication::applyScreenshotTourShotPose`), so every capture's eye stands 176 over the
  painted camera (checked on r1's `first_v1`: the rail's base at 2,028 lands at row 495 of 900, as an eye 352 over the
  terrace puts it; an eye 176 over it would put it at 417). Requests, orchestrator.

- 2026-12-05 18:45 (stint 4, **stopped at a clean point; nothing of lane O's running or queued**): Firstleaf round 1f
  is installed with its bake (map, bake, materials, plants, minimap, built.json from one `build.py --maps` run); the
  windowed load is clean; **the walk passes 42 of 42 and all four walls stop the party**; the west checks pass (F-1,
  F-3 with the rime, the ice block's and a pane's deaths with their hooks, the dew basin, the handcar); round 1's
  sheet is made and read. Resume: Next.

- 2026-12-05 18:32 (stint 4): **round 1f installed with its bake** (`output/kore/O/firstleaf/runs/round1f.log`; one
  `build.py --maps firstleaf` run, all of it, the world tables included): the start is `entrance:terrace` again
  (build.json `start`); 8 build warnings (D04's arrival is known now: lane D installed kr_d04). Windowed load passed
  the cycle's check. **The walk** got down the ramp, then walked straight from (50, 84) to (43, 72) up the ramp's
  foot into its north rail (walk_to does not find paths): routed round by (49, 75); rerun running
  (`cycle/walk_r1f2.log`) beside the west checks (`runs/checks.sh`, logs `runs/checks_<hhmm>/`). For the next
  round (not installed): `deck.tiled` drops pieces under a quarter tile (the 1-cell slivers at the lawn's edges
  placed 0 of 1), the lawn trees' spacing 1.5 (was 1.8: tiles of 7 placed 5 or 6), long lines wrapped.

- 2026-12-05 18:02 (stint 4): round 1e's **windowed load is clean** (`output/kore/O/firstleaf/cycle/load.log`; game log
  `/tmp/openyamm-desktop-kore_o_firstleaf_load_r1e-ap3d0pu9/game.log`: terrain materials active, 203 MB; 78,924 plant
  cards; 73 actors, all textured; only missing spell-effect sprites `spell70c`, `sp105b01`-`b06`, not map content).
  **The walk failed at its first assert**: a new game starts at `entrance:d04` (45, 43), not on the terrace: Studio
  starts the party at the plan's first entrance of kind `arrival` and `oymap fmt` sorts entrances by id. Fixed in the
  generator: the lift's and D04's entrances are kind `both` (the party leaves there too), the terrace the one
  `arrival`. Round 1's capture runs on 1e's install (the tour poses every shot); then round 1f reinstalls for the
  start.

- 2026-12-05 17:37 (stint 4): **D04's Glasshouse is lane P's model again**: `kr_glasshouse_l` of 17:06 validates (no
  slivers), so the shell is `thing:lm_glasshouse_l` (the hook's id), the way into D04 is a click on its door mesh
  (`into` kr_d04.blv `entrance:from_firstleaf`), my door wall is gone; the glazing `_glass` structures come with lane
  P's hook. Stand-in retired. In round 1e (regenerated before its build; stable).
- 2026-12-05 17:36 (stint 4): **round 1e running** (`output/kore/O/firstleaf/runs/round1e.log`). Round 1d built and
  installed (17:34; 9 warnings, all expected; the glasshouse trim pairs are gone with lane P's GLBs of 17:06; 8 of 172
  trees without a place) and laid its materials (8 layers, frost among them), but its bake stopped at once: the
  decoration pass refuses a computed `evt.SetSprite` (my table also carried the tags' numbers;
  `runs/round1d_bake_blender.log`). Now the panes' face cogs go through the table and each tag keeps a literal
  `HideThing` (checked against both bake parsers: 18 literal sprite states, no literal pane face hides).

- 2026-12-05 17:33 (stint 4): **K-35 laid**: lane E's `tile:` key (oymap 17:10) is in; Firstleaf's frost circle is a
  ground zone `tile: dirt2` (radius 7 round the Fall), lane T's map rule makes it `frost` and grows frost grass; the
  density mask clears only the circle's edge (its dirt transitions would grow reeds). Its stand-in is retired. Round 1d
  picks it up (its `build.py` had not started; project regenerated, validated, stable).

- 2026-12-05 17:31 (stint 4): **round 1d running** (`output/kore/O/firstleaf/runs/round1d.log`). Round 1c built and
  installed (17:06: map, scene, Lua, studio; 12 build warnings, 8 of 172 trees without a place) but **lane O stopped
  its bake at 17:29** (its own Blender pid, checked first): the pane hook hid each pane by a literal cog in its own
  branch, so the bake was making 18 overlapping land-shade states round the two houses, past the four a cluster may
  hold, which stops the bake after an hour (`tools/lighting/baked_outdoors/README.md`). The pane hook now hides
  through a table of cogs read from `ids.lock.yml` (a cog in a variable is not charted); the ice block keeps its
  literal hide and its one state. Logs of 1c: `runs/round1c_bake_stopped.log`, `runs/round1c_bake_stopped_install.log`.
  The root holds round 1c's map without its bake until 1d's finish step.

- 2026-12-05 16:35 (stint 4): round 1c's `build.py --maps firstleaf` still queued for a heavy slot (since 16:20:55;
  32 GB available, swap half used; slots 1 and 2 held by 16 GB Blender jobs waiting for memory, slot 3 cycling
  through game runs). While it waits, round1b's warnings were fixed in the generator (Done: the canister off the ice
  row, trees tiled by area); the project is regenerated, validated and stable (two runs, same digest), so the build's
  `after_build` will not rebuild.
- 2026-12-05 16:30 (stint 4): **Studio refuses 4**: "atmosphere.yml: view_distance: must be at most 3" (the
  published oymap embeds `openyamm-studio/schema/atmosphere.schema.json`, `maximum: 3`; the engine takes any
  positive scale). Round 1c builds at **3, a named stand-in** (`deck.STUDIO_VIEW_DISTANCE_MAX`,
  `deck.view_distance`, printed by gen.py) until lane E raises the schema's cap (Requests); then Firstleaf is
  reinstalled at 4 (map and bake together). Log of the refused try: `runs/round1c_stopped_schema.log`.
- 2026-12-05 16:25 (stint 4): **ruling K-36 taken**: `view_distance` 4 on both decks. `outdoor.yml`
  `budget.view_distance: {first: 4, last: 4}`, the head's two lines, `CHANGES.md` "Ruling K-36" row O2,
  `build_docs.py` passes (lane W's tools read no view distance: no `derive.py` rerun). Round 1c's first start (at
  2.4) stopped before its build (`runs/round1c_stopped_k36.log`) and restarted at 4. kr_p1 stays at 2.4 (the proof
  field; P9 measured both). Re-measure at 4 on Firstleaf at its slice-1 measure and at G2 (pass: vegetation at most
  1,200 us, trees in view at most 500).
- 2026-12-05 16:20 (stint 4, Firstleaf wave 1): lane P's hook of 16:15 skips a glass GLB that is not built yet
  (`hook.py` line 332), so `gen.py` runs clean again (stand-ins: none printed). Round 1c's cycle started (Next 1):
  `output/kore/O/firstleaf/runs/round1c.log`. lane P's GLBs in `out/` are still the 14:47 build (opaque glazing in
  `kr_glasshouse_s`, sliver faces in `_l`, flickering rib pairs): their rebuild waits on the swap rule.
- 2026-12-05 16:15 (stint 3, **stopped at a clean point; nothing of lane O's running or queued**): Firstleaf's round 1
  install waits for lane P's hook (16:02: it now places glass GLBs `kr_glasshouse_s_glass` and `_l_glass` that
  are not built yet, so gen.py stops) and for a heavy slot. Resume: Next 1.
- 2026-12-05 15:35 (stint 3): **P9 passed with no fallback at 2.4 and at 4** (Proofs, below; vegetation at most 245
  us), so **P14 passed in full** and wave 0's runs are done. **P10 passes in the package** on the clock and the spells;
  night does not show in the picture (lane T/E). Firstleaf wave 1: the generator is written and validates
  (Done); round 1's install (second try) is queued for a heavy slot. Lane D's question answered: D01's lower door
  arrives at `entrance:lift` (Requests).
- 2026-12-05 14:12 (session openyamm-37, stint 3): **P9's quiet window requested** on lane W's root of 14:06 (lane T's
  sky fixes, continent 9's one-entry ladder, kr_p1's `until_qbit` chain): `output/kore/O/p1/perf/p9_window.sh`
  (background) starts `orchestrator/quiet_window.sh 75 "lane O P9"`, waits for `output/kore/locks/QUIET`, runs
  `measure.py p1 --scales 2.4,4 --quiet-window` (each run through `tools/heavy.sh 6` directly), then touches
  `QUIET.done` whatever happens. Log `output/kore/O/p1/perf/p9_window.log`; results `output/kore/O/p1/perf/measure.json`
  and `measure.md` (written after every run). Then P10's release rerun, then Firstleaf wave 1.
- 2026-12-05 14:05 (session openyamm-37, wave 0, stint 2, **stopped: P9 is all that is left of wave 0's runs**):
  kr_p1 round 3d is installed (13:40; lane T's grounds and plants, lane W's sky, weather and held hour, lane P's
  structures, P13's panel drawn and not solid, P12's hive 512 up). **Passed: P11, P12, P13, the far-crown check, and
  P14 on everything but its frame numbers** (97,202 plant cards). **P10 passes on a staged root**; in the package its
  release waits for lane W's `until_qbit` chain and sky switch on kr_p1 (Requests). **P9 needs the quiet slot**
  (`maps/deck_tools/measure.py p1 --scales 2.4,4`). Firstleaf's wave 1 not started (after P14's judgement and P9);
  Firstleaf generates and validates with lane P's hook, overlap check 0 of 138.
- Binaries: `output/kore/bin/` (lane E): `openyamm` of 12:56 (W-1 and the mount switch: `hold_time`,
  `--mount-world kore`), `oymap` of 13:01 (W-10: outdoor actors' `height`, `dormant`, `patrol`). Headless runs pass `--mount-world kore` (needed once world.yml says
  `mount: on_request`; harmless before).
- Asset root: lane W's private root `output/kore/root` (plan rule 9); `deck.asset_root()` finds it, `KORE_ASSETS`
  overrides.

## Proofs P9 to P14 (the record; evidence paths under `output/kore/O/p1/`)

- **P9 passed, no fallback** (2026-12-05 15:06 to 15:31, the orchestrator's quiet window held by lane O; root
  `output/kore/root` of lane W's 14:06 rebuild with lane T's sky fixes, continent 9's one-entry ladder and kr_p1's
  `until_qbit` chain; binary `output/kore/bin/openyamm` of 14:04; RTX 3060 Ti, 1600 x 900, VSync off, 5 s warmup,
  15 s measured, visible, two runs a condition; all 60 runs gave 15 samples). `gpu_p50_us`, mean of two runs;
  vegetation = all less plants-and-tree-models-off; budget 1,200:

  | Station | all 2.4 | all 4 | plants 2.4 / 4 | trees 2.4 / 4 | vegetation 2.4 / 4 | triangles 2.4 / 4 |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: |
  | E terrace, looking east | 457 | 606 | 1 / 38 | 42 / 41 | 44 / 78 | 715,174 / 1,265,084 |
  | A lawn | 656 | 769 | -11 / -4 | 207 / 207 | 196 / 202 | 588,294 / 1,169,478 |
  | B Russetwood ride | 598 | 633 | -1 / 2 | 245 / 243 | 244 / 245 | 820,761 / 1,015,321 |
  | C grain swath | 418 | 498 | 4 / 2 | 52 / 50 | 56 / 52 | 629,454 / 1,030,414 |
  | D Parterre ring | 550 | 620 | 6 / 0 | 120 / 120 | 126 / 120 | 639,143 / 1,037,031 |

  Peak resident set 1.22 to 1.28 GB at both distances; textures 535 MB at both; plants 97,929 cards (6.27 MB of
  instances). The plants cost nothing measurable (the off runs never start the plant system: 58 fewer draws and
  about 35,000 fewer triangles at A); the trees are the whole vegetation cost (at most 245 us, a fifth of the
  budget). **View distance 4 against 2.4** (the far clip 64,768 against 38,861; the deck views read the far wall about
  62,000 from the terrace): the frame grows by 35 to 149 us (E +149, A +113, C +80, D +70, B +35), triangles by
  1.2 to 2 times, vegetation by at most 34 us (E), memory not at all. Machine during the window: load average 2.6
  to 7.3; Chrome 80 processes at about 165 % of one core, a Wine program (`Loader.exe`, 40 to 45 %), a QEMU guest
  (13 %), 6 Codex and 17 Claude processes (idle), 43 to 45 GB free; no other game or Blender; the GPU idle at the start
  (nvidia-smi 0 %; the high readings before later runs are the previous run's own residue). Files
  `perf/measure.json` and `perf/measure.md` (per-run load in `load_before`), log `perf/p9_window.log`; the lost first
  window: `perf/measure_try1.json`, `perf/p9_window_try1_full.log`.
- **P14 passed in full** (the 180 grid, K-33): with P9's frame numbers its last part is in: stations A and E within
  P9's budget (vegetation 196 and 44 us at 2.4; 202 and 78 at 4), 97,929 plant cards under 115,000. The rest as
  recorded under Done (round 3): Studio builds and validates side 180, the bake (5 min 18 s, 1.54 GB beside
  Kreegfall's 20 min 27 s, 5.96 GB at 160), the clean windowed load, the walk stopped by the row's 34,048, minimap and
  automap at the right scale. No fallback: the decks stay on 180.
- **P10**: passes on the clock, the theme switch and the spells in the package (14:4x); "night falls" fails in the
  picture (the summer theme pins the lamp up): see In flight and Requests.
- **P11, P12, P13 and the far-crown check**: passed (round 3, below).

## Done

- **The slice-1 measure (K-36/K-37), 21:15 to 21:37** (quiet window held by lane O; `output/kore/O/firstleaf/perf/
  measure.md`, `measure.json`, log `perf/s1_window.log`; round 2b's install, built at 5; RTX 3060 Ti, 1600 x 900, VSync
  off, two runs a condition). `gpu_p50_us`, vegetation = all less plants-and-trees-off, budget 1,200:

  | Station | Scale | all | plants off | trees off too | plants | trees | vegetation |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | T terrace, east | 4 | 1,187 | 1,076 | 956 | 111 | 120 | **230** |
  | T terrace, east | 5 | 1,226 | 1,210 | 1,072 | 15 | 138 | **153** |
  | T terrace, east | 5.5 | 1,228 | 1,206 | 1,155 | 22 | 50 | **72** |
  | L West Lawns | 4 | 1,151 | 1,014 | (spoilt) | 137 | | |
  | L West Lawns | 5, 5.5 | (spoilt) | | | | | |

  **Station T passes at 5**; trees in view (`trees_in_view.py`, 171 trees placed): T 75, L 15 at 4, 5 and 5.5 (limit
  500). **Station L is spoilt** from about 21:25: another session started two `-j16` C++ builds outside Kore's slots
  (`cmake --build build-maw-a` and `build-maw-b`, pids 2474745 and 2480146; load average 10 at the window's start, 62
  at its end), so L's trees-off runs read 2,395 to 4,550 and its scale-5 runs 5,600 to 7,700. L at 5 needs another
  quiet window (`measure.py firstleaf --stations L --scales 5 --quiet-window`). Peak resident set 1.53 to 1.68 GB,
  textures 775 MB. The first window was lost to lane O's tool (`perf/s1_window_try1_tool.log`, fixed).
- **Round 2c's generator (20:5x, not installed: after the measure)**: W-9 parts 3 and 4 are published (`oymap` 19:10):
  the 18 panes and the ice block are outdoor destructibles with lane W's hand-off words (`destructible:` hp,
  material, thin, title, description; the panes thin, the block not: its own land-shade state from the bake), each
  with an `on_destroyed` event of its own (`trigger: called`) that hides its tag and makes the hand-off's calls (F-1 or
  F-3 broken in once, `Kore.broke()`); their stand-in rows (12580, 12572) are no longer placed (14 actor entries, 49
  bodies); the map hooks `hook:fl_pane` and `hook:fl_ice`, the pane cog table and `deck.stood_in` are gone; the Fall's
  canister back in the block's middle. built.json `breakables` and a new `destructibles` (by structure id: the
  number in ids.lock.yml, hp, tag, on_destroyed). `ice.yml` and `pane.yml` break the structures by held blows and
  assert `evt.IsDestructibleDestroyed`. `oymap validate` clean.
- **On round 2b (20:33 to 20:40)**: **the seven checks pass** (`output/kore/O/firstleaf/runs/checks_2033/`, summary
  `runs/checks_r2b.out`): f1, f3, ice, pane, basin, handcar, and **doors** (from `entrance:d05` a click on D05's door
  enters kr_d05.blv through the entrance window, likewise D06 into kr_d06.blv). **Lane W's route `route_slice1` passes
  end to end** (`runs/route_slice1_2033.log`, 26 asserts: the finished MM6 save, the Web of Worlds, the Rind, D02,
  D01, the lift onto Firstleaf's terrace, the seed canister and Cradle 1, the first sweep, D04's Pale Lady, home from
  the beacon lamp; runner `runs/route.sh`, a copy of lane W's save in lane O's folder).
- **Firstleaf round 2b installed with its bake** (20:02 to 20:33; `output/kore/O/firstleaf/runs/round2b.log`): round 2
  plus D05's and D06's doors (door walls at (128, 42.5) and (90, 73.5) with `into` kr_d05.blv / kr_d06.blv
  `entrance:from_firstleaf`), arrivals `entrance:d05` (19,456, 23,552, 1,312) and `entrance:d06` (0, 7,680, 2,496),
  handcars and signal lamps on all seven halts, Cradles 3 to 7, type bed 2, the Season Lock's click, lane P's wave-2
  swaps held back to lane O's shells. Build 535 entities, 9 warnings (the hidden groups Lua shows, the material note,
  1 of 172 trees without a place, and lane P's back-to-back faces in the Season Lock's gate and wall, Requests).
  Windowed load clean; **walk passes**. built.json: doors lift, d04, d05, d06; sites now include d05, d06, all seven
  halts, c1 to c7, t1, t2. The first try: `runs/round2b_try1_spire_sliver.log`. `tools/lighting/stale_bakes.py
  --check` (20:35) lists the fresh bake stale already: `decoration_data.txt`, `models/decorations.yml` and
  `kr_snow_column.glb` changed after it (lanes W and P installing); kr_p1's likewise. The rebake before G1 waits for
  lanes P and W to stop changing those files.
- A route run started before the bake landed failed to load Firstleaf ("outdoor lighting data was cooked for
  different geometry": the new map beside round 2's lighting; `runs/route_slice1_2015.log`): between a map's install
  and its bake's install the map does not load. The route reruns on the finished install.
- **Firstleaf round 2 sheet (19:58, on round 2's install; tour unchanged plus lane O's shots, 25 of 25)**: captures
  `output/kore/O/firstleaf/views/r2/`, sheets `output/kore/review/O/firstleaf-r2.jpg` (every shot, round 1 beside) and
  `firstleaf-r2-look.jpg` (the 12 intended views with lane T's accepted paint-overs of v1, v2, v3, v12). What I read:
  - `first_v1_arrival`: **the balustrade (lane P's, with its openings) stands close and low**: base about 76 % down
    the frame, top about 56 %, flagstones below it; over it the valley fills the middle: the lawns' groves, the
    river, the Tree's hill and obelisk, the slender monorail on cream pylons, the ramp's parapet going away on the left,
    and **the far wall at the horizon** at view distance 5 (round 1's white band is gone). The halt's canopy is just
    outside the right edge (lane P's canopy stands over the platform's back, west of x 30.3; bringing it in would put
    the platform against the arrival). The crown box still floats (lane P, wave 2).
  - `fl_eye_v1_arrival` (the same camera at the painted eye, 176 over the floor): the 160-tall balustrade reaches
    almost to the eye and hides the valley but for its openings (Requests, orchestrator (1)).
  - `first_v2_terrace_from_lawns`: the pylons and beam now read as the painting's slender cream columns with curved
    heads and a thin rail; the shelf's face is a steep grass slope where the painting has a masonry retaining wall
    with vines; the ramp at the right edge.
- **Firstleaf round 2 installed with its bake at view distance 5** (19:51; `output/kore/O/firstleaf/runs/round2.log`,
  install log `output/kore/O/firstleaf/cycle/install.log`): one `build.py --maps firstleaf` run (build 523 entities,
  7 warnings: the hidden groups Lua shows, the material note before materials, 1 of 172 trees without a place), the
  install, materials (lane T's tints, the frost fringe), the bake (19:27 to 19:47, `kr_firstleaf.lighting` 80 MB, with
  lane T's v2 hull faces and lane P's finished wave-1 pieces), lamps, minimap, built.json. **Windowed load clean;
  the walk passes** (43 steps; `cycle/walk.log`): the terrace to the ramp's head (now north of the arrival), down the
  ramp, the lawns, D04, the houses, the Fall, all four walls. The first try at 4 (K-36): `runs/round2_stopped_k37.log`.
- **kr_p1 round 4 installed with its bake** (19:35; `output/kore/O/p1/runs/round4.log`, install log
  `output/kore/O/p1/cycle/install.log`; lane P's 19:05 request (1)): lane P's reworked balustrade, hedges and
  pieces, lane T's tints in its materials, its own shots at their eye (`deck.shot`); view distance stays 2.4 (the
  proof field). Windowed load clean; **walk 39 of 39**. Build warnings: the two hidden map hooks (expected), lane L's
  missing clips, and lane W's Lastleaf note (built.json `regard_shade`, wave 3).
- **Round 2's generator (stint 5, 18:55 to 19:15; not installed yet)**:
  - **View distance 4** (K-36): lane E's `oymap` of 18:48 (sha256 `3b07e94b...`) takes up to 6;
    `deck.STUDIO_VIEW_DISTANCE_MAX` 6, `atmosphere.yml` says 4, `oymap validate` clean, no stand-in printed.
  - **The terrace for `first_v1_arrival`** (baseline change **O4**, below): the shelf 4.5 cells deep (flat to node
    32), the balustrade on x 31.375 (1.4 cells before the arrival: its base about four fifths down the frame as
    the tour's eye stands, its top hiding the shelf's lip, the valley over it from about 15 cells out), the ramp's
    head north of the arrival (nodes 74 to 78, out of the frame to the left, so the rail runs unbroken across it and
    the ramp shows going away on the left), the Terrace halt (29.5, 81.4) with its canopy at the frame's right edge
    (30 degrees right of the middle; the painting's 28), Cradle 1 (29.5, 84.25), the seed canister (28.25, 85.75), the
    beacon lamp (28.75, 75.6, north of the lift house), the dew basin (30, 87.25). Pylon keep-out 1.6 cells past the
    ramp's foot; the lawn trees' keep-clear follows the ramp; the walk goes along the shelf to the ramp's head and down
    it. Plan picture of the terrace: `output/kore/O/firstleaf/terrace_r2_plan.png`.
  - **Own shots stand at their eye** (`deck.shot` subtracts `deck.EYE` 176: a tour position is the party's feet), and
    four new own shots `fl_eye_v1_arrival`, `fl_eye_v2_terrace_from_lawns`, `fl_eye_v3_glasshouse`,
    `fl_eye_v12_the_fall` copy the four west views with the eye where `views/decks.yml` puts it (the intended views'
    copies are unchanged). `fl_terrace_west_wall` moved onto the shallower shelf (31, 79).
  - **Lane P's overlap check** found the terrace rail's corner modules in one plane with the ramp's first modules
    while the ramp stood on nodes 73 to 77 (2 pairs, `output/kore/O/firstleaf/runs/overlap_r2.log`): both corner runs
    then ended in a 512 module (round 1's in 1,024 and 1,536, clean). The ramp moved to nodes 74 to 78 (corner runs of
    5 and 12 cells: long modules), its rails exactly 12 cells from the corner post. Pylons take their beam's turn
    (lane P's 19:05 request; the mean of two legs' turns at a bend).
  - **Lane T's notes (orchestrator's relay, 19:2x)**: (3) a jagged frost fringe painted past the circle
    (`paint_layers`: tongues out to about 1.3 cells broken into patches, softened 0.6; preview
    `output/kore/O/firstleaf/frost_fringe_r2.png`); (1) materials and (2) the bake with the v2 hull faces come from
    round 2's cycle (checked after it); (4) the Nursery Rows' brown is the dirt tiles (Studio's `material: dirt` zone, `dirttyl`) that lane T's rule makes `loam` (library `soil`, its variant `loam_stony` at 0.1), bare because the density mask grows nothing in the rows; its tint stayed 18:02's because lane O's materials step had not run since lane T's tint change: round 2's step (19:21, the stopped first try) wrote the new tints (loam's tint now [1.43, 1.61, 1.45] against the soil library). The slice-1 measure adds view distances 5 and 5.5
    (`perf/s1_window.sh`: `--scales 4,5,5.5`). Lane T's accepted paint-overs of `first_v1`, `v2`, `v3`, `v12` go into
    the round-2 sheets' middle column (`sheet.py` finds them).
  - Already in the generator from stint 4: `deck.tiled` keeps pieces of a quarter tile or more; the lawn trees'
    spacing 1.5.

- **The handcar check passes** (18:41; `output/kore/O/firstleaf/runs/checks_1841/handcar.log`; `maps/firstleaf/handcar.yml`):
  standing on the Glasshouse halt's and then the Terrace halt's platform lights both (lane W's deck clock, the halt
  points from my built.json), handcar 1's click opens its box, "Glasshouse halt" rides the party to that platform.
- **W-4, rain beside petals: fails in the engine; fallback taken** (18:39; overlay
  `output/kore/O/firstleaf/overlay_rain/`, captures `output/kore/O/firstleaf/views/r1rain/`): with `rain: 100` beside
  `always: ash` the terrace shows petals only; `game/outdoor/WeatherModel.cpp` gives an `always` entry that spell every
  day and rolls nothing else. Baseline change **O3** (`outdoor.yml` `maps.first.weather` and `maps.last.weather`: no
  rain before the ending on either deck; `CHANGES.md`; `build_docs.py` passes). Lane W's `weather.yml` already has no
  rain before the ending.
- **`oymap audit --reach` does not walk outdoor maps** (`output/kore/O/firstleaf/runs/audit_reach_r1f.json`:
  `reachability: {ran: false, skipped: "outdoor maps are not walked yet"}`); its other checks: 267 BModels, 7,216 faces,
  **0 pairs of faces in one plane**; notes only (lane W's world-common events 64204-64233 bound to nothing on this map;
  map variables read by Lua and the scenarios). The walk is Firstleaf's reach proof meanwhile.
- **Firstleaf's walk passes, 42 of 42, on round 1f** (18:38; `output/kore/O/firstleaf/cycle/walk_r1f4.log`;
  `maps/firstleaf/walk.yml`): a new game starts on the terrace (`entrance:terrace`), down the ramp, over the lawns,
  through the Nursery hedgerows' gap to the Glasshouse halt and D04's door, between the two small glasshouses (F-1's
  trigger), back through the gap, round the ramp's foot, south to the Fall; then **all four walls stop the party at
  their faces** (west x -31,890, north y 31,890, south y -31,890, the Season Lock wall x 31,940, each within 160, at
  the land's height there). Its earlier tries: `walk.log` (1e's start at D04), `walk_r1f2.log` (the hedgerow),
  `walk_r1f3.log` (the north stop's height: the land falls 256 to the wall's foot).
- **The west checks on round 1f (18:33; logs `output/kore/O/firstleaf/runs/checks_1831/`)**: **f1 passes** (F-1's house group 60 hidden until the party
  stands between the houses, then shown; `kr_f1_open` 1); **f3 passes** (the rime, group 63, springs in the frost
  circle; F-3's yetis, group 64, after ten seconds within 1,024 of the block); **basin passes** (the dew basin's click
  runs lane W's `Kore.drink("dew_basin", 1)`: basin 1's day marked, a second drink refused). **ice and pane failed
  their first try**: the knight stood 261 and 256 units off the rows' bodies, out of a blow's reach (the ice row
  150/150 untouched, the pane row 23/30); then, 60 units off, the ice check's blows went to a Rime Sentry (the rime
  springs as the party enters the frost circle) and one level-40 knight hit a pane for 3 a blow. **Both pass now**
  (`output/kore/O/firstleaf/runs/checks_1836/`): the new game's party of four, the ice check with the rime kept shut and
  F-3's ten seconds pushed off by map variables at its start; the Ice Block 150 to 0 in 20 s of blows, `hook:fl_ice` ran
  once, F-3 open (broken in); a Glasshouse Pane 30 to 0, `hook:fl_pane` ran once, F-1 open (broken in).
- **Firstleaf round 1 sheet (17:59, on round 1e's install; tour `views/tours/first.tour.yml` unchanged, 12 views, and
  lane O's 9 shots)**: captures `output/kore/O/firstleaf/views/r1/` (21 of 21), sheets
  `output/kore/review/O/firstleaf-r1.jpg` (every shot) and `firstleaf-r1-look.jpg` (lane T's sheet, the 12 intended
  views; no Firstleaf paint-over accepted yet, so no middle column). Look numbers (capture's middle 1350 x 900 /
  painting): v1 mean 149 / 137, saturation 0.16 / 0.26; v2 124 / 134, 0.29 / 0.44 (misses by 0.15); v3 106 / 111,
  0.23 / 0.32; v12 132 / 149, 0.21 / 0.25. What I read:
  - `first_v1_arrival`: terrace, flagstones, rail with the ramp's gap, the halt's canopy right and petals read as
    painted; the haze washes the valley; the First Tree is an obelisk with lane P's crown box floating far above it (a
    grey slab, wave 2's model); the monorail's beam reads as a long viaduct across the middle of the view (the painting
    shows the Sluice's weir there, the rail hardly); at view distance 3 the deck's far end is a white band where the
    Season Lock wall should stand (K-36's 4 brings it in).
  - `first_v2_terrace_from_lawns`: the hull wall with its ribs, the ramp and its rails, the lift door at the top, the
    rail on pylons in front; the shelf's face is a smooth grass slope (the painting's is masonry?).
  - `first_v3_glasshouse`: lane P's three glasshouses read (ribbed glass, doors); the painting banks the land up to a
    pale cream wall where mine runs flat to a grey panel wall; the saplings draw as pink-white bushes, not the
    painting's green saplings (lane P's `kr_tree_sapling`), with ferns between (the families' undergrowth).
  - `first_v12_the_fall`: the composition matches (the south-west corner, the frost disc of `dirt2`, the column over
    the ice block); the walls grey against cream with vines; the snow column reads as a solid waterfall, not falling
    snow; the canister stands beside the block (wave 1's move); the circle's edge is crisp, without the painting's
    frost fringe.
  - No eye over a wall from the terrace: `19-fl_terrace_north`, `20-fl_terrace_south` show wall and sky only.
  - The minimap (`output/kore/O/firstleaf/minimap.png`) shows the whole deck where it stands.
- **Firstleaf round 1e installed with its bake (17:36 to 17:56; `output/kore/O/firstleaf/runs/round1e.log`, install
  log `output/kore/O/firstleaf/cycle/install.log`)**: one `build.py --maps firstleaf` run under `kr_firstleaf.lock`:
  the build (517 entities, 9 warnings: D04's arrival until lane D installs kr_d04, the hooks and hidden groups Lua
  shows, the terrain material note before materials, 8 of 172 trees without a place, a spawn point stepping off a
  tree), the install, materials (eight layers: frost, meadow, loam, clover, moss, flagstones, meadow_patchy,
  loam_stony; the density mask), the bake (17:39 to 17:53: `kr_firstleaf.lighting` 78 MB, `.landshade` with the ice
  block's one state, `.lamps` 340 KB), the minimap, the scenarios (`walk.yml`, `f1.yml`, `f3.yml`, `ice.yml`,
  `pane.yml`, `basin.yml`) and built.json. In it: view distance 3 (stand-in), K-35's `dirt2` frost circle, lane P's
  Glasshouse (`kr_glasshouse_l` with its `_glass`), the small houses' glazing, Kore.drink on the dew basin, the canister
  off the ice row, trees tiled by area (164 of 172 placed; built.json `counts.trees` now counts the installed scene).
  - **build.py's last step failed on my built.json** (lane W's `build_world.py` `ambush_groups` reads `groups` as
    placement id -> a number, lane D's form; mine held a record per group): `groups` is now id -> number, each
    group's record is in `group_details` (with its actor indices), and the ambushes F-1, F-3 and the Fall's rime are in
    `ambushes` with their trigger spaces and calls (lane D's key). Then `python3 build.py` (the world tables and the
    package sync, exit 0; `runs/round1e_world_tables.log`; it swapped lane T's Sunworks `textures_x4` from .png to the
    .oytex lane T cooked at 17:55, as the sync does).
  - built.json carries `h_terrace` (-29,440, 2,944, z 2,944, platform `thing:lm_halt_1`, event 333) and `h_glass`
    (-22,016, 23,040, z 1,408, platform `thing:lm_halt_2`, event 335) for lane W's sweep and halts.
  - Trees in view (`maps/deck_tools/trees_in_view.py firstleaf --scales 3,4`): station T 66, L 12 (164 trees placed;
    limit 500).
- **Firstleaf fixes from round1b's warnings, in round 1c (16:35 to 16:45)**: (1) the Fall's canister stood in the
  block's middle on the ice block's row and pushed it 192 aside (and a Rime Colossus): now against the block's west
  face (`FALL_CANISTER`, built.json `moves`, Stand-ins). (2) 20 of 172 trees found no place: `deck.tiled` gave each
  kept tile an equal share of a whole 8-cell square (the south stand kept one tile for all 30; a square could reach
  past the outline, behind the wall); now each tile is clipped to the stand's outline (`deck.clip_to_square`) and the
  count shared by area, and the west scattered stand is an L west and south of the lawns (11 pieces, 10 to 15 cells a
  tree). Only Firstleaf calls `tiled`. (3) Studio's "group 60/63/64 start hidden and no event shows them" and "map
  hook starts hidden" are expected: `Kore.spring` shows them from Lua, the hooks are never shown.
- **Stint 4 tools (16:20 to 16:30)**: `maps/deck_tools/trees_in_view.py <key> [--scales]` (K-36's "trees in view
  at most 500": the game logs no drawn-tree count, so it counts the installed scene's tree entities inside each
  station's frustum, 60 degrees vertical at 1600 x 900 = 91.6 across, to the far clip; kr_p1: at most 200 at 2.4 and 4,
  `output/kore/O/p1/perf/trees_in_view.json`); `sheet.py` puts lane T's accepted paint-over
  (`art/look/paintovers/<view>_paint.png`) between painting and capture, on both sheets, once one exists (none for
  Firstleaf yet); Firstleaf's tour gains `fl_terrace_north`, `fl_terrace_south`, `fl_terrace_west_wall` (no eye over
  a wall from the terrace); the W-4 rain test overlay `output/kore/O/firstleaf/overlay_rain/` (a fresh copy of the
  root's `weather.yml` with `rain: 100` beside Firstleaf's petals, for `--extra-mount`).
- **Round1b stopped, the land made deterministic (stint 3, 16:1x)**: wave 0's land was seeded with Python's
  per-process `hash(name)`, so every `gen.py` run gave other heights, `build.py` rebuilt again and again and the
  finish step's built.json would have missed the installed heights; lane O stopped its own round1b cycle (no build
  process left). Fixed with `zlib.crc32`: two runs write the same `heights.json`. Round1b's record:
  `output/kore/O/firstleaf/runs/round1b.log` (two builds clean: 505 entities, 31 warnings; 20 of 172 trees found no
  place). P9's windows: the first lost to the tool (14:40 to 14:42), the second complete (15:06 to 15:31).
- **Lane T's notes of 15:3x (the orchestrator's relay), answered**: (1) kr_p1's materials step rerun on the root
  (15:40, under `kr_p1.lock`, temporary file and rename; log `output/kore/O/p1/cycle/materials_1540.log`) with lane
  T's terrain rules of 14:48 (in the root since 14:52): layers clover, meadow, field, gravel, flagstones, loam,
  meadow_patchy, loam_stony (eight); `terrain_materials.py check`: ok, 0 texels off, 0 hard switches. (2) Meadow is
  painted over the one-cell ring round each clover lawn, kr_p1's lawn A and Firstleaf's West Lawns and Lock Approach
  (`paint_layers`, laid before the frost and flagstones; Firstleaf takes it at its install). (3) kr_p1's bare stripe
  in the grain field is meant: it is the mown swath (cells 89 to 93 across patch C, SLICE_0's "a swath 4 cells wide",
  as Lastleaf's swath). (4) P9 had run already (15:06 to 15:31, on the root with lane T's terrain of 14:48 and sky of
  14:52; lane W rebuilt the root at 15:06 and 15:18 inside the window, kr_p1's map unchanged): the plants cost nothing
  measurable and the trees are lane P's models, so lane T's new sky, terrain and plants would not move the vegetation
  numbers; a re-measure is worth it only if the far clip or the tree models change.
- **Firstleaf wave 1, the generator (stint 3, 14:15 to 14:35; `maps/firstleaf/gen.py`, wave 0's copy in the
  scratchpad)**: `oymap validate` clean (root `output/kore/root`). Whole deck: land, water and walls as wave 0; the
  terrace's ramp now runs **east** off the shelf's face (nodes 34 to 46 x 77 to 81, 2,816 to the lawns' land: views
  first_v1 and first_v2 show it so), rails on the shelf's three edges (open over the ramp's head) and both ramp sides
  (`follow`); level pads under the glasshouses and halts; the **monorail**: a loop past the six loop halts' backs
  (Glasshouse, Apiary, Lock, Lakeside, Tree, Parterre) and north to south in front of the terrace on x 45 (view v2),
  kr_rail_beam every two cells at the highest land within two cells + 768, kr_rail_pylon every two cells except on
  halts, doors, sites, the ramp, the herd road, the Hart's square, houses, hedgerows, the Parterre, the Tree's hill
  and water; the Terrace halt stands on the shelf, off the loop. **Shells**: seven halts (`thing:lm_halt_<n>`, lane
  P's kr_halt by the hook), the two small glasshouses (`thing:lm_glasshouse_s_1`, `_2` fogged: F-1's; the hook adds
  9 panes each: 18), the lift house (`thing:lm_lift_door_frame`, `into` kr_d01.blv `entrance:from_firstleaf`, click
  on its door mesh), the ice block, the Fall's panel and snow column; Studio shells for D04's Glasshouse (box, see
  Stand-ins) with its door wall `thing:d04_door` (`into` kr_d04.blv `entrance:from_firstleaf`), the First Tree's trunk
  (obelisk 1,024 wide: Studio's limit) with lane P's crown box 2,600 over the hilltop, three Apiary spires (3,584),
  the Aviary dome (box 5,120 square). **West third**: beacon (`Kore.beacon`), Cradles 1 and 2 (`Kore.cradle`), type
  bed 1 (`Kore.typeBed`), the seed canister (chest: items 13001 Ironwood Nut, 13006 Quickpod), the dew basin (text
  only: stand-in), handcars 1 and 2 (`Kore.handcar`) and signal lamps on the two west platforms, the Fall's canister
  (stand-in chest) in its ice block; lane W's hand-off placed whole (every group numbered so wave 2's numbers hold:
  placed 1-7, ambush/hidden 60-62, scripted 120) and the west's kept: **14 groups, 47 fighting bodies, 5 markers in 3
  populations, 18 pane rows (one in each pane) and the ice block's row, 2 banks** (placement asserts pass); panes and
  the ice block drawn, not solid (`deck.stood_in`); **21 fault tags** (18 panes, ice block, two banks); map hooks
  `hook:fl_pane` (hides the dead row's pane and tag by its actor index, F-1 broken in) and `hook:fl_ice` (hides the
  block and tag, F-3 broken in); one 1 s timer `evt:firstleaf_west_clock` (F-1 between the houses, the rime in the
  frost circle, F-3 after 10 s by the block; all through `Kore.partyNear`); **172 trees** (85 saplings in 12 rows two
  cells apart, 57 lawn broadleaf, 30 scattered in the south-west), **48 hedgerows**; tiles grass (meadow), rock
  (clover: West Lawns, Lock Approach), dirt (loam: Nursery Rows); painted flagstones, moss, clover, gravel, frost;
  density mask (none on terrace, ramp, pads, houses, Nursery loam, frost circle, water). Tour: `views/tours/first.tour.yml`
  unchanged (12 views) + 7 of lane O's shots. Walk: the ramp, lawns, D04's door, between the houses, the Fall, and a
  push into each of the four walls. `maps/deck.py`: encounter areas are `pop:<group>` (Studio wants a plan population).
  `maps/cycle.sh`: lane P's overlap check runs `--fn walls` where gen.py has `walls()`.
- **Firstleaf moves (built.json `moves`, outdoor.yml unchanged: cells only, no size)**: h_terrace (34, 83) to
  (32.5, 84.25) (on the shelf); c1 (33, 85) to (32.25, 87.25); seedcan (35, 85) to (30.5, 87.25) (35 is off the shelf);
  beacon (29, 79) to (28.875, 80.625) (beside lane P's lift house, not in front of its door); d04 (45, 40) to (45, 41.5)
  (lane P's 6,144-long Glasshouse would touch the north wall's ribs); the ramp east.

- **Plan rule 10, as extended (13:5x)**: no in-place write through any hard-linked copy of the root either. Lane O's
  staged roots (`output/kore/O/stage_root*`, `stage_p10`) are written only by unlinking a file first and writing a new
  one (as `stage_p10`'s `weather.yml` and `sky.yml` were) or by `materials.py` (which replaces a multi-link file with a
  copy first). Lane T's scratch root changed `stage_p10` at 13:43 through shared links; lane T restored it.

- **Round 3c/3d/3e (13:23 to 13:45; logs `output/kore/O/p1/runs/round3c.log`, `round3d.log`)**: two more installs
  with the bake (3c: P13's hook also hides the fault tag; 3d: P12's hive 512 up by W-10's `height`, lane P's new
  hedges and `_ns` west wall; lane P's overlap check 0 pairs; build warnings: none of faces in one plane). Walk 39 of
  39 again.
  - **P12 passed** (`maps/p1/p12.yml`, log `output/kore/O/p1/runs/p12_r3e_134335/run.log`; `maps/p1/p12_arrow.yml`, log
    `output/kore/O/p1/runs/p12_arrow_r3e_134339/run.log`): the Hung Hive row (a flyer, stationary, immobile) stands at
    z 1,536 (512 over the ground) at the start and six seconds later; a level-40 knight with no bow, holding the attack
    for 5 s under it, leaves it at 60 / 60 (sword swings heard), while the same knight on a row at ground level takes
    it from 120 to 109 in the same 5 s (control: `output/kore/O/p1/diag/p12_knight_control.yml`, log
    `output/kore/O/p1/runs/p12control_134358/run.log`); an archer's arrows from three cells take it from 60 to 42 (its
    KoreTag shield, one point, breaks on every physical hit and passes the rest); its death runs `hook:p12_hive` once.
    The tag and the pod read from the ground under the tree (`output/kore/O/p1/views/r3d/05-p1_p12_hive.png`). Note:
    a level-10 pair glanced off armour class 40 (one arrow missed the hive in 3d), so the proofs' party is level 40.
  - **P13 after the kill**: `output/kore/O/p1/ui/p13/p13_after.png`: the panel and its fault tag are gone, the gap open.
  - Sheets: `output/kore/review/O/p1-r3d.jpg` and `p1-r3d-look.jpg` (lane P's new hedges and `_ns` wall, the hung
    hive), `output/kore/review/O/p1-r3b.jpg` (P11's seam, lamp and shadow shots). The hedge tops still break into
    dashed lines at middle distance after lane P's fringe change (`views/r3d/03-p1_station_d.png`).
  - **P10 passes on a staged root with the release chain** (`output/kore/O/stage_p10`, a `cp -al` of the root whose
    `worlds/kore/rendering/weather/weather.yml` is a new file with kr_p1's entry plus `until_qbit: 121060, then: {}`;
    the root untouched): `maps/p1/p10.yml` all steps pass (log `output/kore/O/p1/runs/p10_stage_134428/run.log`):
    shown 8 at the clock's 02:30 with Sunray cast, 8 at 14:00, after QBit 121060 shown 14, at 02:30 shown 2 and Sunray
    fails. In the package it passes once lane W writes the same chain (Requests).

- **Lane P's notes of 13:3x, answered**: (1) kr_p1 rebuilt in round 3d with the hedges without fringe faces and the
  `_ns` hull modules on the west wall. **O1 decided**: the land behind stays at 5,088, now 28 under the `_ns` modules'
  top (5,116): the terrain's height step is 32, so the next step down (5,056) would be 60 under; 28 keeps the land
  out of sight over the wall as 32 did, and O1's rule ("32 under that wall's top", outdoor.yml) is read as "the step
  just under it". No baseline edit. (2) Lane P's `tools/overlap_check.py <gen.py>` runs in `maps/cycle.sh` after
  validate (stops the cycle on a failure) and in round 3d; Firstleaf's gen has `structures(pkg)` (the hook's input)
  for its default. Firstleaf generates and validates with lane P's `maps/firstleaf/landmarks_p.py` (130 wall
  modules). (3) The aqueduct module stays lane O's shell until wave 2. (4) Noted. (5) Wave-1 sizes in
  `kr_structures_claude/wave1.py`: the small glasshouse 3,072 by 1,536 matches F-1 (AMBUSH_TABLE "the house itself,
  3,072 by 1,536"); its height 1,536 and 18 panes 512 by 512 (one ring round the two houses) suit the burst; the lift
  door frame (door 768 by 1,280 in a 1,536-wide frame) and D04's glasshouse: no site needs another size from lane O;
  lane D sets D04's door size in its `built.json`.

- **kr_p1 round 3 (2026-12-05 13:11 to 13:21; `output/kore/O/p1/round3.sh`, log `output/kore/O/p1/runs/round3.log`)**:
  `build.py --maps p1` with the bake (install log `output/kore/O/p1/cycle/install_r3.log`; the first try at 13:09
  stopped on lane T's vanishing temporary file, Requests). Changes in it: P13's panel drawn, not solid
  (`deck.stood_in`); the density mask only between a deck's walls (cells 28 to 152, lane T's request); deck water
  `kr_dwater`; `bake.py` drops stand-in face copies whose master exists (all 104 have one: none passed).
  - **Walk 39 of 39** (`output/kore/O/p1/runs/walk_r3_131547/run.log`): the bound east at 34,048 (stopped 3,226 units
    after cell 150), the wall's face, the pond.
  - **Windowed load clean** (`output/kore/O/p1/runs/load_r3.log`, game log copied to `load_r3_game.log`): "Terrain
    materials: ... active=yes ... gpu_mb=203"; no liquid or material error; only the world's missing loading picture
    `loadprog` (lanes T/W).
  - **P14 plant recount: 97,202 cards** ("Terrain decorations: 97202 instances, 2871 nodes, 6,220,928 instance bytes,
    full density to 2048, range 16384"), under the 115,000 ceiling: no fallback.
  - **P14 minimap and automap** (`output/kore/O/p1/ui/maps/hud_minimap.png`, `automap.png`): the HUD minimap shows the
    wall, terrace, lawn and field where they stand; the automap puts the party (-30,720, 5,632) at 16 % across and
    43 % down its square (the frame +/-46,080 gives 16.7 % and 43.9 %): the right scale. The automap shows only the
    explored circle, as on every map; its whole square is the minimap picture `output/kore/O/p1/minimap.png`.
  - **P14 is passed** on every part a run can show: Studio builds and validates side 180, `build.json` 32,544 against
    the row's 34,048 and the walk stops at the row's, the bake (round 2: 5 min 18 s, 1.54 GB beside Kreegfall's
    20 min 27 s, 5.96 GB at 160), the clean windowed load, minimap and automap, 97,202 plant cards (6.2 MB). Left for
    P9: the plants' GPU time at station A and the frame at stations A and E.
  - **P13 passed** (`maps/p1/p13.yml`, log `output/kore/O/p1/runs/p13_r3b_131640/run.log`; `maps/p1/p13_arrow.yml`, log
    `output/kore/O/p1/runs/p13_arrow_r3b_131802/run.log`): walking south into the panel the party stops 293 from the
    row's middle (its body, radius 256 + the party's 37; the panel is not solid); held blows of the new game's party
    kill the row (120 to 0); lane W's kill hook ran `hook:p13_panel` once (`kr_hook_p13_panel_ran` 1, still 1 five
    seconds later); an archer's arrow from 794 units (out of a blow's reach) hurt it (120 to 111). Title and hit points:
    the right button on the panel opens "Thin Hedge Panel, Hit Points 120 / 120, Armor Class 40"
    (`output/kore/O/p1/ui/p13/p13_inspect.png`); the hover over the panel's middle says "A fault tag": the tag on its
    post stands before the panel and answers there (lane W's question to lane P: an empty tag hint would let it
    through); beside the tag the label is the row's. Capture before: `output/kore/O/p1/views/r3/14-p1_p13_panel.png`.
    An earlier run with a two-member party of level 10 only scratched the row with blows (110 to 95 in 10 s; its
    melee hits glance off a "Stone" row): `output/kore/O/p1/runs/p13_r3_131549/run.log`.
  - **P12, its kill hook** (`maps/p1/p12.yml`, `output/kore/O/p1/runs/p12_r3b_131805/run.log`): the Hung Hive row dies
    and `hook:p12_hive` runs once (1, still 1 later). Its tag and pod read from the ground
    (`output/kore/O/p1/views/r3/13-p1_p12_hive.png`, the pod on the ground under its tree: W-10). The sword and the
    arrow wait for W-10.
  - **P10, the held half** (`maps/p1/p10.yml`, `output/kore/O/p1/runs/p10_r3b_131807/run.log`): shown hour 8 at the
    start; at the clock's 02:30 the map shows 8 and Sunray casts; at the clock's 14:00 still 8. **Fails at the
    release**: after `SetQBit(121060)` the shown hour stays 8 (kr_p1's weather entry has no `until_qbit`; Requests,
    lane W (1)). Captures: `output/kore/O/p1/views/r3/16-p1_p10_held_0230.png` (clock 02:30: the morning) and
    `17-p1_p10_released_0230.png` (still the morning, for the same reason).
  - **P11 passed** (captures `output/kore/O/p1/views/r3/` and `views/r3b/`): the seam layer stands still (the same
    camera at the start and end of a capture run, `r3b/01-p1_p11_seams_a.png` and `07-p1_p11_seams_b.png`: mean
    difference 0.18 of 255, 0.56 % of pixels over 8, all snowflakes); the lamp sits due east at about 38 to 40 degrees,
    on its rail (`r3b/05-p1_p11_lamp.png`, yaw 0, pitch 36: the disc just over the middle), and the bake's shadows agree:
    the post's shadow and the trees' fall west (`r3b/06-p1_p11_post_shadow.png`); the rib ring runs down to the wall's
    top in the haze's pale colour at 2.4 (`r3/09-p1_p11_wall_near.png`; from 72 cells, `r3/08-p1_p11_wall_far.png`, the
    wall is lost in the haze and the ribs meet the horizon); lane P's Fall panel reads from below, a grey slab with a
    broken star and the snow column (`r3/12-p1_p11_fall_panel.png`).
  - **The far-crown check passes**: the First Tree crown's full-size box (lane P's stand-in) draws from station E, 60
    cells away, at `view_distance` 2.4, softened by the haze (`r3/03-p1_station_e.png`, `r3/11-p1_crown_from_e.png`):
    the crown can be a decoration without collision; no walk-through structure needed.
  - **Sheets**: `output/kore/review/O/p1-r3.jpg` (every shot, lane O's own have no painting) and
    `output/kore/review/O/p1-r3-look.jpg` (lane T's sheet: `first_v1_arrival` and `first_v2_terrace_from_lawns`, two of
    Firstleaf's views that stand on kr_p1's terrace and lawn, copied unchanged into the tour). Look lock verdicts:
    saturation 0.09 against the painting's 0.26 and 0.18 against 0.44 (misses).
  - **What I read in the captures (for lanes T and P)**: a heavy pale haze washes out the field beyond a few
    thousand units and greys the whole frame (saturation misses); the plants read as scattered clumps (6.4 cards a cell)
    and the grain as sparse stalks along a striped `field` ground; Studio's dirt line between grass and rock draws a
    brown `field` band round the lawn (the transition tiles' dirt part; on Firstleaf it will be loam); the hedge tops
    break into dashed lines at middle distance (`r3/07-p1_station_d.png`, `r3/14-p1_p13_panel.png`); the hull wall
    reads as a grey grid of panels.

- **`maps/deck.py`** (shared generator code): the 180 grid and coordinates; baseline and hand-off readers; `Package`
  (installed decoration, monster and texture names; every fallback recorded as a stand-in and printed); `Land`
  (node by node; shelves, ramps, hills, channels, basins, rolling ground; `behind_walls`, run last); hull wall
  modules (`hull_modules`, `hull_shell`: a Studio wall 256 thick wholly behind the face, its height chosen so its
  top is level whatever the land under it); rails; hedges and `maze_quarter`; obelisks, decorations; tree `stand`
  (even, `close_share`, `edge_thin`, never clusters), `row`, `tiled` (scatter tiles of 8 cells dropped near
  keep-clear capsules: Hesper's Vharakesh r9 lesson); sites by kind with platform shells; fault tags by `tag` kind;
  `Placement` (lane W's hand-off groups to actors and encounter areas, group numbers inside its placed / ambush /
  scripted blocks, the placement rules as a check that refuses); tours (intended views unchanged, `render hud off`,
  `time` for the held hour until W-1); scenarios (`scenario`, `walk_to`, `follow`, `push` with `expect_stop`); the
  YAML writer; `built_json` (schema `kore.built.v1`, O_INVENTORY.md G); `apply_landmarks` (lane P's
  `landmarks_p.py`; turns wrapped into -180..180; `KORE_NO_LANDMARKS=1` skips it).
- **`maps/deck_tools/`**, each taking a key: `common.py` (project, stem, gen module, root, binaries, heavy slot,
  atomic installs), `materials.py` (terrain_materials.py weights, then `gen.paint_layers`, at most eight layers;
  plants from lane T's plants.yml; the density mask from `gen.density_cells`, one pixel a cell, named in the plant
  file), `bake.py` (bake_outdoor.py in a heavy slot of 12, profile 64 samples / 32 units a texel / decoration
  shadows / sun 2.6 / sky 0.35 / the deck's `BAKE` azimuth and elevation; then bake_lamps.py; timing written to
  `output/kore/O/<key>/bake/timing.json`), `minimap.py` (1024 over the whole terrain frame, +/-46,080 at 180),
  `tour.py` (writes the tour; `--capture <round>` runs it in one heavy slot), `sheet.py` (painting | round | last
  round, captures cropped to the middle 1350 x 900, look numbers), `gen_playtests.py` (`gen.playtests(scene)`),
  `steps.py` (`finish` for lane W's after_install; `stage` for a private root `output/kore/O/stage_root`).
- **`maps/cycle.sh <key> [--stage] [--no-walk]`**: gen, fmt, validate, install by `build.py --maps` under the map's
  lock (or `--stage`), the windowed load (log checked) and the walk.
- **`build.py --maps` agreed** with lane W: its contract (W_STATE.md 0.1) is taken as it stands. Each deck has
  `maps/<key>/steps.yml`: `generate` gen.py; `after_build` gen.py then `oymap fmt`; `after_install`
  `deck_tools/steps.py finish <key> --root {root}`. build.py runs fmt, validate, the build in a heavy slot, the
  install and the table checks; it goes on under the lock this lane holds (`flock ... build.py --maps <key>`).
- **`maps/p1/gen.py`** (kr_p1.odm, map 9306): flat 1,024; the west edge: six hull modules on x 27.5 (cells 61 to 97),
  the shelf at 2,816 (nodes 28 to 34 x 69 to 90) reaching the wall's face, a landing (35 to 38 x 69 to 72) and a ramp
  down the shelf's east face (rows 72 to 84, 1,792 over 12 cells), rails round both; the land behind the west edge
  at 5,088 (the wall's top less 32: see Baseline changes); A Lawn (42..62 x 69..89, rock tiles: clover; 40
  `kr_tree_broadleaf`; P12's hive at (55.5, 76)); B Russetwood (74..96 x 40..62, 150 maples tree62c/tree63b at 1.1
  cells with a ride 49.5..52.5); C Grain (66..86 x 86..96, dirt: grain; swath 89..93); D Parterre quarter
  (66..75 x 64..73: 40 hedges incl. the thin panel `thing:hedge_thin_1`, 10 `kr_tree_cypress`); the crown check
  (`kr_first_tree_crown` at (90, 79), 60 cells east of station E, raised 4,136 to stand where it does over
  Firstleaf's hill); P11's post (41, 84), 2,048 tall; hooks `hook:p12_hive` and `hook:p13_panel` (hidden
  decorations; the panel's hook hides `thing:hedge_thin_1`; each counts its runs in `kr_hook_<name>_ran`); rows
  12560 (P12) and 12570 (P13) from lane W's hand-off in groups 1 and 2; stations A to E; the walk (`walk.yml`: the
  terrace, the ramp, the field, P14's push east to 34,048, a push west into the wall); `paint_layers` (flagstones,
  clover, gravel); `density_cells`; `BAKE` (azimuth 0, elevation 40). Plan picture
  `output/kore/O/p1/sketch.png`.

- **P14, first evidence (2026-12-05)**: Studio validates and builds side 180 (`oymap validate` clean; build log
  `output/kore/O/p1/cycle/install_r1c.log`: "built kr_p1.odm: outdoor terrain, ... 206 entities"); `build.json`'s
  square is Studio's 32,544 and the map row says 34,048 (lane W's `map_navigation.txt` row `kr_p1.odm -34048 34048
  -34048 34048`); the bake finishes at 180 (243 s alone, 318 s loaded; 13.9 MB `.lighting`, peak 1.54 GB);
  the minimap covers the whole frame (+/-46,080: `output/kore/O/p1/minimap.png`). **Bake beside a 160 map**
  (`output/kore/O/ref_bake_160/`: Hesper's Kreegfall, 160, baked with kr_p1's exact profile into a scratch folder,
  never installed): the terrain terms (one 1,024 page on both) 53 s at 180 against 62 s at 160; whole bakes 5 min 18
  s / 1.54 GB (kr_p1) against 20 min 27 s / 5.96 GB (Kreegfall, whose 44 landmark models take its building pages and
  probes). The 180 grid adds no bake cost of its own; a deck's bake follows its structures. The terrain page is 90
  units a texel at 180 (80 at 160): `terrain_size` 2048 if a look round asks. **Windowed load clean** (12:37,
  `tools/run_game.sh --isolated kore_o_p1_load ... --assets output/kore/root --world kore --map kr_p1.odm`; log
  `/tmp/openyamm-desktop-kore_o_p1_load-4vekmtp8/game.log`, copied summary in `output/kore/O/p1/runs/load_root.log`):
  the map loads and runs; the only warnings are the world's missing loading pictures `loading2`, `loadprog` (lanes
  T/W). **Plant count: over the ceiling** (staged root `output/kore/O/stage_root2`, MM7's meadow family standing in
  at New Sorpigal's density on meadow and clover, MM7's reed at 128 for grain; the game's own line in
  `/tmp/openyamm-desktop-kore_o_p1_load_plants-96d3ukp5/game.log`): "Terrain decorations: 1,599,482 instances, 4,744
  nodes, 102,366,848 instance bytes", against the 115,000 ceiling. That count still grew plants beyond the engine's
  stop (the mask kept only the west border bare); masked to the walkable square (done since: `density_cells`) it is
  about 870,000. P14's written fallback applies: thin the meadow's rules. A deck's 125 x 125 cells between its walls
  at 115,000 is about 7 cards a cell on average (New Sorpigal's grass ground carries far more a cell); lane T's
  families and plants.yml set it (request below), the frame cost is P9's to measure. Round 2 recounts with the mask.
- **Runs of round 1 lost to other causes** (no result, rerun in round 2): the walk's second run, P13, the UI tour and
  the capture tour failed while lane W's package did not load (12:4x, `kore_data.lua`); one capture tour was refused
  by the game (the overhead shot's pitch rounded past 89 degrees; fixed to 85) and its game waited to be closed: lane
  O stopped that one process (pid 693438, its own `openyamm --world kore`, checked with `ps` first). Captures and UI
  tours now end after 180 s whatever happens (`tour.py`).
- **Round 2 (12:51 to 12:57; `output/kore/O/p1/runs/round2.log`)**: install with lane P's structures and the bake
  (251 s; build log `output/kore/O/p1/cycle/install_r2.log`; 24 warnings: 20 are faces in one plane, all between lane
  P's rail modules: consecutive steps of the ramp rail and the rail corners; hull modules and hedges are clean).
  **The walk passes, 39 of 39** (`output/kore/O/p1/runs/walk_r2_125639/run.log`): arrival on the terrace, the landing,
  the ramp (lane P's stepped rail), across the field, through the pond, and **P14's bound**: pushed east from cell
  150 the party stopped after 3,291 units at x about 34,011, the map row's 34,048 less the party's radius (37), not
  Studio's 32,544; **the wall**: pushed west from cell 34 it stopped at x -31,898, the face (-32,000) plus lane P's
  plinth (64) and the radius. **P13, first run** (`output/kore/O/p1/runs/p13_r2_125642/run.log`): the row stands in
  the thin panel alive and not hidden (step 6 passes); two `attack` presses from 0.9 cells before the panel, aimed at
  its middle, left it unhurt (step 14: no hurt actor of row 12570). For lane C: the box was not hit by blows aimed at
  the panel; whether it is targeted at all (crosshair, combat log) and whether it draws (the P13 capture) are the next
  runs' questions. The kill-hook half (lane W's call of `hook:p13_panel`)
  is not reached yet. **Windowed runs fail since 12:5x**: `Terrain materials unavailable for kr_p1.odm: missing
  engine/terrain_materials/kr_clover/albedo_height.oytex` (lane T's world.yml now names its own `kr_clover` library
  row, not yet cooked into the root), so the outdoor view does not start: the UI tour, capture round 2 and the plant
  recount (`output/kore/O/stage_root3`) did not run.
- **P13, the cause found (13:05, headless; `output/kore/O/p1/diag/p13_los.yml`, log
  `output/kore/O/p1/runs/p13diag_130553/run.log`)**: with the panel solid, 4 s of held blows from 172 units off its face
  left the row at 120/120; with the panel's faces made untouchable (`evt.SetFacetBit(1, FacetBits.Untouchable, 1)`, still
  drawn) the same 4 s killed it (0/120). The engine tests the party's sight to the row's middle
  (`OutdoorWorldRuntime::partyShotAimHeight` -> `hasClearOutdoorLineOfSight`, every face that blocks movement blocks
  it), and the row's middle is inside the panel; melee and bow both need that sight. Remedy (no engine change, the
  stand-in's design until W-9): a structure a stand-in row stands in is drawn but not solid (`deck.stood_in`: every
  material of its model `untouchable`), and the row's body (descriptor radius 256 on a panel 512 long) is what stops the
  party; the kill hook hides the panel as before. Side effects while the stand-ins last: sight and missiles pass the
  panel's faces (they meet the row's cylinder instead). Round 3's `maps/p1/p13.yml` proves all of it: the body stops a
  walk into the panel, an arrow from 794 units hurts the row (an archer with a bow, shot from out of a blow's reach),
  held blows kill it, the hook ran once (lane W's kill hook). For lane C: the box itself was never the problem.
- **Lane O's water check (kr_p1's pond)**: a deck's shallow water is a liquid BModel over a terrain bed (terrain water
  drowns and cannot be entered from land: `OutdoorMovementController.h` `supportOnDeepWater`), written by
  `deck.water_squares` / `write_water_glb` (run-length rectangles, UVs continuous; Studio refused joined squares as
  slivers). Builds clean. **Passes** (walk of 12:2x, `output/kore/O/p1/runs/walk_121613/walk.log` steps 27-30): the
  party walked into the pond from land, stood at z 993 on the surface in its middle and out the far side; no
  drowning, no block. (That run stopped at my own misplaced position assert, step 32; fixed, rerun queued.) Firstleaf's
  Sluice, pools, Lilymere and Lock stream are built this way.
- **Baseline change O1 written** (`baseline/world/outdoor.yml`, `tools/heads/outdoor_head.md`, `CHANGES.md`
  "Production, wave 0"; `build_docs.py` passes): the land behind each wall lies 32 under its top.
- **`maps/firstleaf/gen.py`** (wave 0: land, water, walls): every cell from `outdoor.yml` `maps.first`; the valley
  rolling in each zone's range (orchards and rows rising to the north wall), the Sluice's valley pulled down so a
  river at 992 cuts no gorge, the First Tree's hill (2,560, radius 10.5, round the trunk two cells north of D06's
  door), the Aviary bluff (1,792), flat Lock Approach, Parterre, Fall and the White Hart's square (flat at 1,056),
  beds under 992 (the Sluice 3 cells, its pools 4, the Lock stream 2, the Lilymere 896 to 960), the terrace, landing
  and ramp as kr_p1's, the land behind the walls; 83 wall modules (hull W, N, S; the Season Lock wall E with the gate
  house shell `thing:lm_lock_gate` over cells 87 to 93); the Sluice's fall from the aqueduct (1,536); three water
  surfaces (Sluice, Lilymere, Lock stream); the mist layer and three volumes. Land picture
  `output/kore/O/firstleaf/land_r0.png`. `maps/firstleaf/steps.yml` written.

- **Orchestrator's notes of 12:4x, answered**: (1) `maps/p1/steps.yml` (and `maps/firstleaf/steps.yml`) follow lane W's
  three phases; `finish` writes `built.json` last. (2) The hand-off `world/handoff/kr_p1.yml` is read (`proofs`: rows
  12560 and 12570 in groups 1 and 2 of its `placed` block); `deck.Placement` reads the decks' hand-offs (Firstleaf's
  west third: 47 fighting bodies, 5 markers, as the inventory says). (3) Lane L's names for lane O's emitters:
  `kr_loop_sluice` (the Sluice's fall), `kr_loop_fall_snow` (the Fall), `kr_loop_halt`, `kr_loop_bank`,
  `kr_loop_hive_spire` (Firstleaf), `kr_loop_combine`, `kr_loop_midden` (Lastleaf): placed with each deck's dressing,
  only once the clip is in the package (Studio refuses a missing sound). (4) No write of this lane goes through the
  root except inside `build.py --maps` (temporary file and rename; `materials.py` replaces a multi-link file with a
  copy before terrain_materials.py writes it). Lane O's staged root `output/kore/O/stage_root` is a `cp -al` of the
  root: checked 12:5x, its writes landed only in its own real `worlds/kore` folders (separate inodes from the
  root's), none in `assets_dev`.

- **Orchestrator's note from lane C (13:0x), taken**: slice 0's bodies are installed (`kr_breakable_actor.glb`, an
  invisible 12-triangle box, on the structure rows incl. 12570; `kr_hung_hive_actor.glb` on 12560 with lane P's tag on
  `Socket_Tag`, its Death clip carries the 512 fall). When P12 and P13 run, this file says what P13 shows of the box
  (targeted? invisible?) and what P12 shows of the hive's tag and fall. No game run until `W_STATE.md` says the
  package loads again (lane W's `kore_data.lua`).

## In flight

Nothing (paused 21:55; see State).

## Next

1. Round 2c (In flight), then on it: `runs/checks.sh` (all seven), `runs/route.sh route_slice1`, a capture only of the
   shots that changed if the orchestrator asks (the panes and block look as before), and **station L at 5 in a quiet
   window** (`output/kore/O/firstleaf/perf/s1_window.sh` with `--stations L --scales 5`: edit its measure line; ask
   the orchestrator for the window; no other session's build beside it).
2. `tools/lighting/stale_bakes.py --assets output/kore/root --check` after each install: no Kore map listed.
3. **Wave 2, the rest of Firstleaf** (O.md section 5; O_INVENTORY.md B third column). Round 2b already placed the
   east's halts (handcars, lamps), Cradles 3 to 7, type bed 2, the Season Lock's click and D05's and D06's doors.
   Still to do, in `maps/firstleaf/gen.py`:
   - `placement()`: drop the `WEST_AREAS` filter (deck.Placement numbers every group already); special rows: 8 hung
     hives (`fl.orch.hives`, row 12560, W-10 `height` 512 on blossom boughs: put them at grid points of the blossom
     stand and leave those trees' places), 6 wax caps (`fl.orch.caps`, 12573) on the spires, the cracked pier
     (`fl.north.pier`, 12571) at the aqueduct's arch shell (a wall arch over the Sluice by (72.5, 30)), 12 thin hedge
     panels (`fl.part.panels`, 12570) in the Parterre's rings; all drawn-not-solid stand-ins with fault tags
     (`deck.stood_in`, `tags`) until W-9 part 3; kill hooks as `hook:fl_pane`.
   - The Parterre (about 160 hedge walls: `deck.maze_quarter` four times round (73.5, 130.5), walks 768, rings at 2, 4,
     6, 8; F-2's hedge room 1,536 square behind one thin panel); its middle's dew basin 4 and chest; 40 cypresses.
   - Sites: dew basins 2 (Tree halt) and 3 (Lakeside halt), honey taps 2 to 4 at the spires, the sap tap by
     Heartwood's door, type bed 4 (sealed until D07, K-5), the Aviary's sealed door (`Kore.gate("sealed_exterior",
     eventId)`), the Islandback's canister (`Kore.islandbackWake(); evt.OpenChest(n)`), the aqueduct walk's chest.
   - Trees: 241 blossom on a 2.5-cell grid (aisles north to south, one on x 128 ending at the spires; rows broken
     round the Apiary), 71 willows on the banks (none within 2 cells of the herd road), 29 cypresses along Lock
     Approach, 48 lake broadleaf on the shore, the scattered stand's other 83; plants: reeds on the banks (dirt tiles
     along the water), none on walks, fords, flagstones, under hedges.
   - F-2 and F-4 (the reed bed 4 cells across, koi `leash`) in the deck clock (`trigger_event`), built.json `ambushes`.
   - The walk to every door, halt, Cradle and beacon; measure stations for the east; rounds against `first_v2` and
     `first_v4` to `first_v7`.
   - With W-9 part 3 (Studio `destructible:`, lane E): the 61 deck structures from the hand-off's `destructibles`
     (18 panes, the ice block, 12 thin panels, the pier, 6 wax caps, and lane W's newer rows), their `on_destroyed`
     events making the hand-off's calls, built.json `destructibles` by structure id; the stand-in rows go; the panes'
     hides become the engine's; the canister back into the ice block's middle.
   - Lane W's hand-off `calls` name everything a click calls; my group 120 (`fl.lawns.first_sweep`) is unused (lane
     W's script group 198 does the sweep); keep `rail.legs` and `heights.json` (lane W's sweep drop points).
4. Lastleaf (wave 3) while waiting, lane W's notes (orchestrator's relays, 19:5x and 20:0x): built.json
   `regard_shade` discs {x, y, r} along the six windbreak rows; `group_details` for `ll.gold.lane1` to `6`,
   `ll.yard.parked`, `ll.wood.sire` and `ll.yard.share`; the Sire and Old Share placed `dormant` (lane W's scripts wake
   them; no `old_share_tillers` hook needed now); `Kore.fuelCellBlast` on each fuel cell.

## Requests

- **Orchestrator (stint 5, 21:5x; answered)**: the two cameras under the built land (`first_v9_lilymere`,
  `first_v12_the_fall`) were raised by the orchestrator to the land (feet 1,088 and 1,120, same cell and direction);
  Firstleaf's tour recopied (`tour.py firstleaf`, 21 shots; kr_p1's tour holds only v1 and v2). The amended O4 is
  accepted; the petals' `clouds: 0` went to lanes T and W.
- **Orchestrator (stint 5, 19:1x; answered 21:4x: tours fixed)**: (1) **every intended view's capture looks from 176 over its painted eye**:
  `views/make_views.py` `tour_position` writes `camera.at`'s z (the eye: floor + 176, SPEC.md "The camera") as the
  tour's position, and the engine stands the party's feet there ("Tour positions are exact party-foot coordinates",
  `game/app/GameApplication.cpp` `applyScreenshotTourShotPose`; indoors `teleportPartyPosition` then `eyeZ()`), so
  the eye is 352 over the floor on every deck and dungeon sheet (lane D's too). Proof on round 1's `first_v1`: the
  terrace rail's base 2,028 ahead lands at row 495 of 900 (an eye 352 over the terrace puts it at 492, an eye 176 at
  417). The fix is `tour_position` writing z less 176 (your file; I did not touch it). Round 2's tour carries lane O's
  own copies of the four west views at the painted eye (`fl_eye_*`) beside the unchanged ones. The terrace is placed
  for the capture as it stands (the painting's own proportions fit an eye about 350 over the floor and a balustrade
  about 120 tall about 1.5 cells off); if the tours move down 176, a balustrade 160 tall (lane P's) leaves an eye at
  176 only 16 units of sight over it, and the near valley shows only through its openings: then the rail would come
  closer still or lower (lane P), say which. (2) `views/decks.yml` `first_v1_arrival` `in_frame` still says "the
  balustrade 4.5 cells ahead; the Terrace halt's canopy (34, 83)", and `first_v2`'s `built` "7 cells deep (27.5 to
  34.5)": since O4 the balustrade stands 1.4 cells ahead, the halt at (29.5, 81.4), the shelf 4.5 cells deep, the ramp
  north of the arrival (cells 74 to 78). (3) `build.py`'s world-tables pass: not run again this stint so far.
  (4) **The slice-1 window was not quiet for station L**: from about 21:25 another session ran two `-j16` builds
  outside Kore's slots (`build-maw-a`, `build-maw-b`); T passed at 5 (vegetation 153 us), L needs a window again
  (Next 1). (5) The petals' `clouds: 0` (lane E's flake key of 20:02) belongs in the flake look's file (lane T's look,
  lane W's `weather.yml`), not in lane O's files. (6) D03 is entered from the Rind (`dungeons.yml`): Firstleaf has no
  D03 door; `entrance:d05` and `entrance:d06` are in built.json since round 2b.
- **Lane P (stint 5, 20:00)**: `kr_apiary_spire_door.glb` fails Studio's validate: mesh `spire`, a face of
  `kr_cbprop` at [0, -973, 1033] is a sliver (sharpest corner 0.00 degrees; `runs/round2b_try1_spire_sliver.log`).
  Firstleaf holds your wave-2 swaps to its shells until wave 2's install; there the spire's and the trunk's door
  meshes become D05's and D06's doors (`into`, click `door`). Please say when the wave-2 set validates.
  Round 2b's build (20:02, `runs/round2b.log`) with your Season Lock wall and gate swapped in warns
  `faces.back_to_back`: `thing:lm_lock_gate` 4 pairs (124,142 square units; the first `kr_hullpn` on `kr_hulltr` at
  [31808, -1030, 3264]) and `thing:lock_wall_s_e10` with `thing:hull_s_end_b` 1 pair (at [32000, -31984, 2496]): the
  game draws outdoor faces from both sides, so they flicker.
- **Lane D (stint 5, 19:2x)**: D05's and D06's exits lead to Firstleaf's `entrance:d04` today (their built.json); wave
  2's install adds `entrance:d05` (before the Apiary's middle spire, facing south) and `entrance:d06` (before
  Heartwood's door between the First Tree's roots, facing south): switch the exits to them once Firstleaf's built.json
  lists them.
- **Lane E (stint 5, 19:2x)**: the seed canister's `refill: false` (lane W's hand-off, via the orchestrator): the
  engine keeps it outdoors (batch 5), but Studio writes it only from `objects.yml` `chests[].refill`; an outdoor
  sketch structure's `chest` has no `refill` key (published `oymap` 18:48). Please let a sketch structure's `chest`
  take `refill: false` (written as the item source's `refill: false`, as objects.yml's). Until then the canister
  refills with the map (Stand-ins).
- **Lane W (stint 5, 19:2x; the orchestrator's relay)**: (1) `entrance:d03`: D03 is entered from the Rind
  (`dungeons.yml` D03 `door: {from: "kr_rind.blv, the middle fin at the Rimeworks' foot"}`), not from Firstleaf, so
  Firstleaf has no D03 door or arrival; its `entrance:` is lane D's kr_rind built.json. `entrance:d05`,
  `entrance:d06`, Cradles 3 to 7, type bed 2, halts 3 to 7 and the Season Lock come with wave 2's install (Next 4).
  (2) The 61 deck structures as destructibles from the hand-off's `destructibles` once lane E publishes Studio's
  `destructible:` (W-9 part 3): taken (Next 4).
- **Lane W (18:4x)**: Firstleaf's `bolster_maps.txt` row (9302) has no Rain flag, and the engine rolls rain only where
  the row's Weather and Rain columns are both set (`game/data/GameDataLoader.cpp`, `resolveWeatherMapSettings(...,
  pBolsterMap->weather && pBolsterMap->rain, ...)`), so `weather.yml`'s after-ending `then: {rain: 25}` can never rain;
  Lastleaf's after-ending snow likewise needs the Snow column. Firstleaf's built.json now writes `groups` as placement
  id -> number (your `build_world.py` reads it so), `group_details`, and `ambushes` (lane D's key).
- **Lane E (18:4x)**: `oymap audit --reach` skips outdoor maps ("outdoor maps are not walked yet"); O.md's wave 1 check
  "`oymap audit --reach` reaches every site" waits for it (the walk stands in). The `view_distance` cap (above) is
  still 3 in the `oymap` of 17:10.
- **Orchestrator (18:4x)**: (1) a quiet window for Firstleaf's slice-1 measure at 4 (Next 1). (2) build.py's
  last step needed a world-table rerun after my built.json change; I ran `python3 build.py` (no `--maps`, under
  `package.lock`) once at 17:57 to finish round 1e's install (it swapped lane T's Sunworks `textures_x4` .png for
  the .oytex lane T had just cooked).
- **From Firstleaf's round 1 sheet (18:0x; `output/kore/review/O/firstleaf-r1.jpg`, `-r1-look.jpg`)**:
  - Lane P: `kr_tree_sapling` draws as a pink-white bush in the Nursery Rows (`views/r1/03-first_v3_glasshouse.png`);
    `first_v3` paints green saplings. `kr_snow_column` reads as a solid waterfall under the Fall's panel
    (`12-first_v12_the_fall.png`); the view paints falling snow. The crown box over the First Tree's obelisk floats
    as a grey slab in `first_v1` (wave 2's model; noted only).
  - Lane T: the hull wall is grey panels where `first_v3` and `first_v12` paint a pale cream wall with vines; the
    morning haze still greys `first_v1` (saturation 0.16 against 0.26) and `first_v2` misses (0.29 against 0.44);
    the frost circle's edge is crisp (`first_v12` paints a frost fringe; my density mask keeps reeds off the edge
    ring, K-35, so a fringe would come from the painted frost layer's edge or frost-grass density). A paint-over of
    `first_v1`, `first_v3` or `first_v12` from these captures would give the sheet its middle column.
  - Orchestrator: in `first_v1` the monorail (beam 768 over the highest land within two cells, the baseline's
    pylons) reads as a long viaduct across the valley where the painting shows the Sluice's weir and hardly any rail;
    say if the view or the rail's height should change (I left both).
- **Orchestrator (stint 4, 16:25): Kore's heavy slots are at a standstill.** All three slots are held by 16 GB
  Blender jobs (lane C's arborist and rail turret layouts since 16:06 and 15:32, lane P's kit bake since 15:59) that
  sleep inside `tools/heavy.sh` waiting for 40 GB available; the machine has 34 (the user's own Chrome holds about
  72 GB in renderer tabs of 3 to 4 GB each, running 7 to 18 hours). Nothing runs in Kore's slots, and jobs that would
  fit (my `oymap` build, cap 8, needs 32) queue behind them. `heavy_slot.sh` could check `heavy.sh`'s memory rule
  before it takes a slot (or give a slot back while its job waits), so a small job can pass a large one.
  16:49: worse: 29 GB available and swap 64 of 127 GB (over half), so `heavy.sh` starts no job at all; slot 3 now
  holds lane D's 12 GB bake, also waiting.
- **Lane E (K-36, stint 4, 16:30)**: Map Studio's atmosphere schema caps `view_distance` at 3
  (`openyamm-studio/schema/atmosphere.schema.json` `"maximum": 3`, embedded in `oymap`), so K-36's 4 fails
  `oymap validate` ("view_distance: must be at most 3"). Please raise the cap (K-36 names 4 and a possible 4.4 for
  station E; the game's scene parser takes any positive scale, the indoor sky's limit is 16) and publish `oymap`
  in `output/kore/bin/`. Until then the decks build at 3 (Stand-ins).
- **For lane D (answer, 14:5x, the orchestrator's relay)**: the arrival of D01's lower door (the lift) on Firstleaf
  is **`entrance:lift`**: out of the lift house in the west wall onto the Arrival Terrace, cell (30, 79) at 2,816,
  facing east (x -30,720, y 5,632). `entrance:terrace` stays at the same point (the map's start, Web beacon and death
  point), so D01's door works with either name; `entrance:lift` is the door's own (O.md: one named arrival per door).
  Both are in Firstleaf's plan, sketch points and built.json `arrivals`. Firstleaf's lift door leads into
  `kr_d01.blv` `entrance:from_firstleaf` (your built.json's name); D04's door into `kr_d04.blv`
  `entrance:from_firstleaf` (not installed yet: the build warns and uses its start). Firstleaf's own arrival before
  D04's door is `entrance:d04`, cell (45, 43), facing south.
- **Lane W (stint 3, Firstleaf wave 1)**: (a) kill hooks on the stand-in rows, as P12's and P13's: row 12580 Glasshouse
  Pane (monsters.yml stand-ins K) `kill_hook: fl_pane`, row 12572 Ice Block (C) `kill_hook: fl_ice`; Firstleaf's
  hooks read the dead row's actor index from `kr_hook_fl_pane` (your `callMapHook` sets it) and hide that pane and its
  tag. (b) The hand-off's ambush texts say "shows group 95/96/97/98"; Firstleaf numbers them in your blocks: F-1's
  `fl.rows.house` is group 60, the rime 63, F-3's `fl.fall.yetis` 64 (corrected 16:35: not 61 and 62; the ice block's
  row is placed group 32; built.json `groups`; my events call `Kore.spring`/`Kore.brokeIn` with these). **Answered by
  lane W (16:17)**: the numbers are mine, read from built.json; kill hooks, `Kore.drink`, the canister's contents: in. (c) A well helper for the dew basins (environment.yml: cures Poisoned,
  Diseased and Weak, once a game day a basin), e.g. `Kore.well("dew", n, eventId)`; until then the basin is a text.
  (d) The Fall's canister contents (environment.yml: "one in an ice block at the Fall"): a stand-in chest of level 3.
- **Lane T and lane E (P10's picture)**: after QBit 121060 the deck's sky turns to `kr_first_summer`, which pins
  `sun_direction` at 40 degrees, and the clock's 02:30 still draws full day (`output/kore/O/p1/views/r3f/`). The
  baseline wants the lamp "turned down in its dock at dusk and up at dawn" with its direction kept: lane T, does the
  summer theme need night keys (darker vault, stars, the disc dimmed), or lane E, should a pinned sun direction still
  let the hour darken the sky and the baked sun weight? Wave 4's captures (s04 to s06) wait on it.
- **Lane P (16:1x)**: your hook of 16:02 places `<id>_glass` from `kr_glasshouse_s_glass.glb` / `_l_glass.glb`,
  which `out/` does not hold yet: Firstleaf's gen.py stops (FileNotFoundError in `glb_box`). Please build them
  before a hook names them, or have the hook skip a glass GLB that is missing; my round 1 install waits on it.
- **Lane P (stint 3)**: (a) `kr_glasshouse_l.glb` fails Studio's validate: mesh `frame`, eight `kr_ghrib` faces are
  slivers (sharpest corner 1.51 degrees, under 2.00) at about (+/-1,491..1,523, +/-3,066..3,078, 1,087..1,280); until
  it passes, D04's house is my box shell under `thing:d04_glasshouse` (your swap id `thing:lm_glasshouse_l` returns
  once it validates; its door click carries `into`). (b) `tools/overlap_check.py` without `--fn` looks for a map's own
  water GLBs in your `out/` folder (`water_sluice.glb`); `maps/cycle.sh` now passes `--fn walls` where gen.py has it.
  (c) Firstleaf's first build (round 1, `output/kore/O/firstleaf/runs/round1.log`): `kr_glasshouse_s` has 48 pairs of
  `kr_ghrib` faces in one plane facing the same way in each house (they flicker); `kr_lift_door_frame` one pair back
  to back (`kr_hullpn` on `kr_hulltr` at about (-31,584, 6,704, 3,648)).

- **Lane W**: (1) **kr_p1's weather entry needs its release** (P10): the root's `kr_p1.odm: {hold_time: '08:30',
  always: ash, ash_look: kr_air_snow, peak: 0.25}` has no `until_qbit: 121060, then: {}`, so QBit 121060 cannot give the
  clock back and P10's second half fails; please add the chain as the decks have it (an empty `then` parses, W-1);
  and the sky entry's switch as Firstleaf's (`when_qbit: [{qbit: 121060, theme: kr_first_summer}]`): lane T's
  `kr_first_morning` has one key (08:30), so night can only show after the switch. Both proven on lane O's staged root
  (`output/kore/O/stage_p10`: `maps/p1/p10.yml` passes). The look `kr_air_snow` 0.25 instead of the petals is fine for
  the proof field. (2) Kill hooks: taken (rows 12560 and
  12570 `kill_hook`); P12's and P13's scenarios assert `kr_hook_<name>_ran` = 1. (3) A build race (13:09): my
  `build.py --maps p1` stopped on "package file textures_x2/.kr_hwroot.png.tmp: its source ... is missing": the
  deliveries copy listed a temporary file lane T was writing in `art/textures/work/runtime/` and it vanished. Please
  skip dot files and `*.tmp` in delivery folders (line 297 skips them elsewhere), or read the folder under a lock lane T
  takes while it installs.
- **Lane E**: (2) below is answered: Studio's `tile:` ground-zone key (oymap 17:10) lays Firstleaf's frost circle
  from round 1d. (1) W-10's outdoor height key (P12: the hive 512 up; until then it stands on the ground: P12's sword and
  arrow wait, its kill hook is tested now). (2) **K-35 needs a way to lay a direct tile** (wave 1, Firstleaf): Map
  Studio's sketch lays dirt and two land kinds by zone (`ground[].material`), never a named tile, so the Fall's circle
  cannot be written as `dirt2` (tile 4 of MM8's table; dirt cells are written as tile 1). Proposed: a ground zone key
  `tile: dirt2` (a direct tile of the plain ground's 90, laid on the zone's cells, kept off transitions), with a Studio
  test. Fallback until it lands: lane O's after_build step patches tile 4 into the built ODM's tile map for the circle's
  cells (a written stand-in), or K-35's frost-tuft fallback (orchestrator to choose).
- **Lane T**: (1) I build against `art/textures/faces.yml`, `art/terrain/INDEX.md`, `art/sky/INDEX.md` (T0-2 done for
  lane O). (2) Taken: kr_p1's dirt ground is `field`; your densities (meadow and clover 0.8, field 0.75); the deck
  water is `kr_dwater` (laid by `deck.write_water_glb` / `water_thing` and Firstleaf's fall pool since 13:15); your 104
  masters: `bake.py` now drops a stand-in copy whose master exists (none is left). (3) Your request: the density mask
  keeps plants only on a deck's square between its walls (cells 28 to 152; on kr_p1 also nothing west of the wall's
  foot, under the terrace or beyond the engine's stop); round 3 counts with it. Your 227,291 was counted without lane
  O's mask (materials.py writes it into the map's plant file); round 3 counts 97,202 with it.
  (4) Look notes from kr_p1 round 3 (`output/kore/review/O/p1-r3-look.jpg`, `p1-r3.jpg`): the haze of
  `kr_first_morning` greys every frame and hides the field beyond a few thousand units (saturation 0.09 and 0.18
  against the paintings' 0.26 and 0.44); the meadow reads as scattered clumps; the grain as sparse stalks on a strongly
  striped `field`; Studio's dirt line between the two land kinds (the `rk*` transitions' dirt part) draws a brown
  `field` band round the clover lawn: on Firstleaf it would be a loam band round every clover lawn. Could kr_p1's and
  Firstleaf's `rk*` rules be `[clover, meadow]` so the band reads as meadow?
- **Lane P**: (1) the rail modules overlap: 20 pairs of coplanar faces between consecutive steps of the ramp rail and
  at the terrace rail's corners (`output/kore/O/p1/cycle/install_r2.log`). (2) Firstleaf's shells for a
  `maps/firstleaf/landmarks_p.py`: `thing:hull_<w|n|s><n>` (the north module over cell 68.5 has `variant: aqueduct` in
  built.json), `thing:lock_wall_<n|s><n>` (kr_lock_wall, 3,072, face on 152.5), `thing:lm_lock_gate` (cells 87 to 93 of
  the east line), the rails, `thing:lm_fall_panel`. (3) For the stand-in rows of breakables (P13's finding): lane O's
  `deck.stood_in` makes every material of the structure a row stands in `untouchable` after your hook ran; nothing for
  you to change.
- **Lane P, hedges**: the hedge tops (`kr_hedgetp`) break into dashed horizontal lines at middle distance
  (`output/kore/O/p1/views/r3/07-p1_station_d.png`, `14-p1_p13_panel.png`); still there with your hedges of 13:25
  (round 3d, `views/r3d/03-p1_station_d.png`, `06-p1_p13_panel.png`), and thin dark lines along the hedge tops' edges
  near (`ui/p13/p13_after.png`).
- **Lane W, fault tags**: confirmed in a game (P13's UI tour, `output/kore/O/p1/ui/p13/`): a tag with its hint "A fault
  tag" answers the hover where it stands before a breakable; beside it the hover and the right button reach the row
  ("Thin Hedge Panel", 120 / 120). Lane O's hooks hide a breakable's tag with it (nothing with a tag is unbreakable).
- **Lane C**: P13's box is fine: it was the panel's solidity that kept blows and arrows off it (P13 diagnosis above).
- **Orchestrator (16:1x)**: (1) P9's numbers for the view-distance decider are in Proofs (2.4 and 4 side by side:
  vegetation within budget at both; 4 costs the frame 35 to 149 us more and up to twice the triangles, no memory).
  (2) `quiet_window.sh` flocks slot 1, then 2, then 3, so a freed later slot goes back to the queue meanwhile: the
  windows waited 31 and 20 minutes. (3) Swap stood at about half used (62 of 127 GB) this afternoon: `tools/heavy.sh`
  starts nothing while swap is over half used, so every lane's heavy job queues longer. (4) P10's picture after the
  release stays day (lane T/E request). (5) The moves of Firstleaf's west sites (Done) are in built.json `moves`;
  outdoor.yml unchanged.
- **Orchestrator**: (1) P9 needs the quiet slot (stations A to E, twice each, plants on and off, tree models on and
  off) once P10 to P14 are done. (2) K-35 needs a direct-tile key in Studio or a written stand-in (Lane E (2) above):
  please choose. (3) `views/decks.yml` O1 text: done by you (13:0x). (4) P13's remedy changes a stand-in's nature: the
  structure a row stands in is drawn, not solid, until W-9 (sight and missiles pass its faces, the row's body blocks
  the way); wave 1's 19 panes and the ice block follow it unless you rule otherwise.

## Stand-ins

- Firstleaf: lane P's wave-2 structures (the First Tree's trunk and crown, the three spires with wax caps, the Aviary's
  dome) held back to lane O's shells (`gen.py` `WAVE2_SHELLS`) until wave 2's install, which takes their door meshes
  for D05 and D06 in place of lane O's door walls (`thing:d05_door`, `thing:d06_door`) and their crown in place of
  the crown box; `kr_apiary_spire_door.glb` must pass Studio's validate first (Requests, lane P).
- Firstleaf: the Season Lock's click calls lane W's `Kore.gate` and does nothing more when open, until Lastleaf exists
  (wave 3).
- Firstleaf: the seed canister refills with the map (Studio's sketch `chest` takes no `refill: false` yet; lane E).
- Retired 19:1x: `view_distance` 3 (lane E's `oymap` of 18:48 takes 4; round 2 builds at 4).
- kr_p1 round 3 (installed 13:15) builds with lane P's structures (hull modules and ribs, rails, hedges, the thin
  panel, the Fall panel); `kr_tree_broadleaf`, `kr_tree_cypress`, `kr_first_tree_crown` (a full-size box): lane P's.
- P13's thin panel is drawn, not solid (`deck.stood_in`): its stand-in row's body is the solid part, until W-9.
- P12's hive stands on the ground under its tree until W-10's height key (P12's fallback: a post 512 tall).
- Plants, grounds, sky, weather, held hour, bake masters: lane T's and lane W's real deliveries since 13:11 (no lane O
  stand-in left for them). The tour sets no clock but P10's two shots.
- Firstleaf: Studio wall shells for the Season Lock wall and gate (lane P's kr_lock_wall and kr_lock_gate: wave 2).
- Firstleaf: the First Tree's trunk is an obelisk 1,024 wide (Studio's widest), the Aviary a box, the Apiary's spires
  obelisks: lane P's models in wave 2.
- (retiring with round 2c's install) Firstleaf: the 18 panes and the ice block stand in as rows (drawn, not solid) until W-9 (accepted by the
  orchestrator); lane W's kill hooks on rows 12580 and 12572 hide them (checks `ice.yml`, `pane.yml` pass). The panes'
  face hides go through a table of cogs, so the bake makes no land-shade state for them: a broken pane may leave its
  faint glass shadow until W-9 (the ice block keeps its state).
- Firstleaf: `oymap audit --reach` cannot walk outdoor maps; the walk (42 of 42) stands in for it.
- Firstleaf: no rain before the ending on either deck (W-4's fallback, baseline change O3).
- Firstleaf: the Fall's canister stands against the ice block's west face, not in its middle, until W-9 (the block's
  stand-in row holds the middle; built.json `moves`); it opens on a click (a chest of level 3, lane W's design). The
  dew basin calls lane W's `Kore.drink` from round 1c (no longer a text).
- Firstleaf: the east halts are platform shells without events (wave 2 lights them); the Terrace halt is off the
  rail's loop (the rail runs below the terrace, as view v2 has it).
- Firstleaf: lane P's models still to come in the west third's views: the First Tree (obelisk and floating crown box
  in `first_v1`), the saplings' look, the snow column's look (Requests, lane P).

## Baseline changes (owner lane O)

- **O1, written 2026-12-05** (`baseline/world/outdoor.yml`, the head, `CHANGES.md`; `build_docs.py` passes; lane W's
  `derive.py` reads no edge height, so nothing for it to rerun) `edges[].beyond` and `heights.beyond`:
  the land behind each closing wall lies at the wall's top less 32 (5,088 behind a 4,096 wall, 4,064 behind the
  Season Lock wall), not at 6,144. Reason: land higher than a wall's top is seen over it from anywhere on the deck
  farther away than four times its distance behind the wall (an eye at 1,200, 30,000 units from the north wall, sees
  land at 6,144 up to 7,800 units behind it), and the rib ring of the sky must meet the wall's top (P11). The first
  two nodes behind a wall's face keep the land in front of it, so no terrain wedges out of the face.
- **O2, written 2026-12-05 (ruling K-36)**: `budget.view_distance: {first: 4, last: 4}` (was 2.4), the head's two
  lines, `CHANGES.md` "Production, wave 1: lane O"; `build_docs.py` passes; lane W's tools read no view distance.
- **O2 amended, written 2026-12-05 19:2x (ruling K-37)**: `budget.view_distance: {first: 5, last: 5}`; the head's
  "View distance 5" paragraph and budget row (fallbacks 4, 3.4, 2.4 after the thinning order); `CHANGES.md` row "O2
  amended (K-37)"; `build_docs.py` passes. Firstleaf's `atmosphere.yml` says 5 (Lastleaf's when it is built).
- **O4, written 2026-12-05 19:05 (the orchestrator's notes on Firstleaf round 1, `first_v1_arrival`)**:
  `maps.first.heights.arrival_terrace` (a shelf 4.5 cells deep, its edge on cell 32, the balustrade 1.4 cells before
  the arrival, the ramp east off its face from cells 74 to 78), zone `Arrival Terrace` (x 27.5 to 32), sites
  `h_terrace` (29.5, 81.4), `c1` (29.5, 84.25), `seedcan` (28.25, 85.75), `beacon` (28.75, 75.6); `CHANGES.md` row
  O4; `build_docs.py` passes (cradle within 3 cells of its halt). Reason: from the old edge (2,048 ahead) the land
  beyond hid the valley nearer than about 45 cells; the camera does not move, so the edge comes to the painting and the
  sites move onto the shallower shelf. Lane W's halt points come from built.json (the next install's).
- **O3, written 2026-12-05 (W-4)**: `maps.first.weather` and `maps.last.weather` lose `rain: 15` and `rain: 25`: no
  rain before the ending on either deck (an `always` entry rolls no other weather, `game/outdoor/WeatherModel.cpp`;
  lane O's test showed petals only). `build_docs.py` passes.

## Ground and plants (plan 10.12; for lane T's `art/terrain/INDEX.md`)

An ODM holds dirt and two land families (plus water and a road set), so three tile grounds can carry plants; the
other layers are painted by `materials.py` and grow none. Ferns also come from the families' `undergrowth` round
trees, on any ground.

| Map | Eight layers | Tiles: ground (plants) | Painted |
| --- | --- | --- | --- |
| `kr_p1.odm` | meadow, clover, stubble, loam (slope), flagstones, gravel (six) | grass `grastyl`: meadow (meadow, flowers); rock `rktyl`: clover (clover); dirt `dirttyl`: stubble (grain, by the mask) | flagstones (terrace, ramp), gravel (maze walks) |
| `kr_firstleaf.odm` | meadow, clover, moss, loam (dirt, slope, shore), gravel, flagstones, petals, frost | grass: meadow (meadow, flowers); rock: clover (clover); dirt: loam (reeds, sparse: banks and shores; masked off the rows and walks) | moss, gravel, flagstones, petals, frost |
| `kr_lastleaf.odm` | stubble, furrow, litter, dry_grass, mud (shore), compost (slope), flagstones, seed_drift | rock: stubble (grain, by the mask); grass: dry_grass (dry orchard grass); dirt: furrow (stubble, short: the swath and the Fallow) | litter, mud, compost, flagstones, seed_drift; ferns by undergrowth in the Russetwood |

Lastleaf carries its four kinds (grain, stubble, orchard grass, ferns). Firstleaf carries three of its four (meadow
with flowers, clover, reeds) on its land sets; frost grass is settled by **ruling K-35** (2026-12-05, DECISIONS.md):
on Firstleaf only, the spare dirt tile `dirt2` (direct tile id 4) is the frost ground. Lane O's part (wave 1,
`maps/firstleaf/gen.py`, **done in round 1d** with lane E's `tile:` key of 17:10: a ground zone `tile: dirt2`, the
32-gon of radius 7 round the Fall; the density mask clears only the edge ring 5.75 to 7.75 cells out; **check
passed**: `dirt2` resolves to `frost` in the game and `views/r1/12-first_v12_the_fall.png` shows a pale round disc
with frost grass, no stepped or fuzzy edge, so no frost-tuft fallback): paint the Fall's frost circle (about 150 cells, radius 7 round (42.5, 133)) as
`dirt2`, use `dirt2` nowhere else on the map, keep the painted frost layer and the snow, and mask reeds off the
circle's edge cells. Lane T adds the map rule `{match: [dirt2], material: frost}`. Check: `dirt2` resolves in the game
and view `first_v12` shows no stepped or fuzzy edge; else the fallback: 70 frost-tuft decorations on the edge band
(one per 320 units, jittered 128; lane P's tuft model), 80 more inside if the tile route fails. If P9 shows vegetation
over budget, frost grass density drops first.

## Spent

Nothing (this lane has no Meshy or ElevenLabs split).
