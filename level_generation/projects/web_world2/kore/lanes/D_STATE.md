# Lane D: state

Kept by lane D's worker (`PLAN.md` rule 20, `lanes/D.md` section 9). Newest first in each section.

## State

- **PAUSED 2026-12-05 21:55** (the orchestrator, at the user's request; stint 5). D1 stopped every queue of its own
  (`plays_s5.sh`, `d02_r6b.sh`, `cogs_s5.sh`, their waiting rounds; PIDs checked first); nothing of D1's was
  installing. The one D04 scenario already running at the pause ended by itself; at 21:57 nothing of lane D runs or
  waits (helpers included). The helpers H10 (D10) and H08 (D08) paused the same way and reported (Done): H08's d08 r1
  install with its bake finished; both have r2 generated, not installed; their resume commands are at the top of
  `maps/d10/NOTES.md` and `maps/d08/NOTES.md`. Where each map stands:
  - Installed and current: rind r14, d01 r7, d02 r6b, d04 r4, d03 r3, d05 r3, d06 r3 (and the helpers' d10 r1, d08
    r1 if it finished: their `maps/<key>/NOTES.md`).
  - Generated ahead, not installed (each gen already holds it; an install regenerates): `kit.lift_cogs` (sprite keys)
    in every map but d02 (installed in r6b); d03 W-6 impellers and lane P's valve covers; d05 and d06 lane P's rows;
    d06's exit `entrance:d06`; every map's tour with the fixed view shots (feet height).
  - Scenario results so far: the Rind r13 8 of 9 and r14 (leaks, thaw, thaw_tb, route) 3 of 4 (leaks: the scenario's
    last check, fixed); D01 r7 8 of 9 (breakables: scenario fixed); **D04 r4 13 of 14** (all but `sprite_keys`, which
    needs the lifted cogs of r5; `valve` not reached); **D02 r6b 4 of 5 run** (archivist, breakables, D02-1 broken
    first, second slab pass; `d02_1` fails: a walker of slab C lands on the stand-in console desk, z 352, which stands
    under slab C's edge at (4,416, -832); lane P's console would do the same: next round moves the console, or slab
    C's walkers, off each other's footprint; `d02_1_tb` and the other nine not run).
  - **To resume** (from the repository root, in this order; each queue is detached and writes its own logs):
    1. `setsid nohup bash output/kore/D/queue/cogs_s5.sh > output/kore/D/queue/cogs_s5.log 2>&1 < /dev/null &`
       (reinstalls d03 r4, d05 r4, d06 r4, d01 r8, rind r15, d04 r5 with the lifted cogs, then the full suites
       rind r15p, d01 r8p, d04 r5p). Its two waits are already met (`rind/r14p/summary.json` exists; it waits for
       "plays_s5 done" in `queue/plays_s5.log`: first run `echo "$(date +%H:%M:%S) plays_s5 done" >>
       output/kore/D/queue/plays_s5.log`, since plays_s5 was stopped and its D04 scenarios rerun in d04 r5p).
    2. D02's scenarios: `python3 level_generation/projects/web_world2/kore/maps/d02/playtest.py && setsid nohup python3
       -u level_generation/projects/web_world2/kore/maps/indoor/cycle.py d02 r6bp --steps play >
       output/kore/D/d02/r6bp/cycle.log 2>&1 < /dev/null &`
    3. Sheets after each capture: `python3 level_generation/projects/web_world2/kore/maps/indoor/sheet.py <key>
       output/kore/D/<key>/captures --label <round>`.
    4. The helpers: resume H10 (D10, then D12) and H08 (D08, then D09) from their `maps/<key>/NOTES.md`.
- D1, 2026-12-05 20:55 (stint 5): rind r14 installed (canisters turned, lane T's ground keys, the ice cases'
  variable; v4, v5, v6 pass); d03 r3, d05 r3 installed (sheets made; d03's impellers on W-6 in gen); **d02 r6b**
  installing with the consoles as named stand-in desks, then all fifteen D02 scenarios (`queue/d02_r6b.sh`). Played:
  the Rind 8 of 9 (r13), D01 8 of 9 (r7), D04 under way; the failures were scenario writers (the siblings, the
  canisters' event-only destructibles) and one map fault (the ice cases' variable): fixed, reruns queued
  (`queue/rind_r14p.sh`, `rind_r14q.sh`, `d01_r7p2.sh`). Helpers H10 (D10) and H08 (D08) writing their r1; every
  heavy step of theirs under lane D's install lock (two heavy jobs at once). Kit changes this stint (opt-in or
  tool-only): `ambush.thaw` takes a facing a canister; `check_tags.py` counts a hatch's plates; `bake.py` profile
  `d10`; `cycle.py` exit status. Kit stable since 20:45. The heavy slots are crowded (12 waiters at 20:50): plays
  run slowly.
- D1, 2026-12-05 20:10 (stint 5, session openyamm-37): **the queued rounds landed**: rind r12, r13 (lane P's Firstleaf
  miniature in the well; sheet `output/kore/review/D/rind_r13.jpg`), d01 r6, r7 (`kr_ragird`; sheet `d01_r7.jpg`: v1,
  v2 pass), d04 r4, d06 r3 (sheet `d06_r3.jpg`: the valley shows past the parapet; v5 judged below). **d02 r6 failed
  to build**: lane P's new `kr_index_console` model is bound `collision: model` with no proxy and its rounded
  triangles give degenerate faces ("indoor derived geometry requires a non-degenerate face: 1028", faces of
  `TRIGGER_solid_DECOR_index_console`): Requests (P, E). The broken-first scenarios of D02 and D04 rewritten for the
  siblings rule (B and C fall with A). **Playing**: `output/kore/D/queue/plays_s5.sh` (PID 2139035; the Rind r13p, D01
  r7p, D04 r4q, every scenario, real time and turn-based). Wave 3 by two helpers (Claims). `cycle.py`: a failed install
  skips check and capture, and a failed install, capture or scenario exits 1 (tool-only). Kit stable since 19:15.
- D1, 2026-12-05 19:32 (stint 4, session openyamm-37): **wave 1**: rind r12 installed (lid cogs, seed canisters'
  `refill: false`; r13 queued with lane P's Firstleaf miniature), d01 r6 (sibling slabs; r7 queued: `kr_ragird`), d02
  r6 (sibling slabs, `kr_ragird`; r5 passed all four views), d04 r3 (r4 queued: sibling slabs). **Played**: D01 9 of 9,
  the Rind 9 of 9 (r8), D02 and D04 25 of 30 (the five: lane E's sprite keys and the sibling slabs, rerun queued).
  **Wave 2** (D1's helpers): D05 r2 installed (v4 passes; r3's wax fix in gen); D06 and D03 r1 installed, r2 chains
  queued by their helpers (`maps/d06/NOTES.md`, `maps/d03/NOTES.md`). Everything in flight runs under lane D's locks
  (`output/kore/locks/laneD_install.lock`, one install chain; `laneD_play.lock`, one scenario) and is listed in Next 1.
  Kit changes this stint (opt-in or tool-only): `kit.crags`, `kit.exit_events`; `ambush.thaw` (event-only canister
  destructibles for the lid clips' cogs, count 2), `ambush.drop(siblings=)`; `bake.py` (terrain faces skipped; rind,
  d02, d04 retuned; d03, d05, d06 added); `seams.py` (skips sky and terrain faces); `check_tags.py` (skips
  `trigger_only`); `cycle.py` (the play lock). Kit stable since 19:15.
- D1, 2026-12-05 18:40 (stint 3), stopping at a clean point (no job of lane D's running): **wave 1's four maps are all
  installed with their bakes, checked and captured: `rind` r5, `d01` r4, `d02` r2, `d04` r1, sheets made**; D01-1
  played in real time and turn-based (pass). Wave 2 (`d05`, `d06`, `d03`) not started. Kit changed this stint (all
  opt-in or tool-only): `tags.py` `SLAB_FORM` (a slab's tag is lane P's hung plaque, CHANGES.md D2);
  `kit.theme(..., calm=True)`, `kit.glass_theme`, `kit.glazing`, `kit.shrink`, `kit.GLASS`; `ambush.thaw_tubes`,
  `ambush.drop(slab_z=, surfaces=)`; `after_event` unused (lane W's kill hook says "after"); `check_tags.expected`
  (every slab; a burst wall the baseline lists counted once); `check_ambush` (the hung plaque's height); `bake.py`
  profiles `d01` (r3), `d02`, `d04`. Kit stable since 17:55. Sources already changed for the next rounds (not
  installed): d01 (the hatch's calm alloy, no "after" timer), rind (no "after" timers), d04 (a mantis off a bed's edge,
  the cold frame's dado 256).
- D1, 2026-12-05 (session openyamm-37, stint 2), stopping at a clean point (the orchestrator's six look points
  taken into gen.py for rind r4 and d01 r2, both queued): **wave 0 closed** (p0 r7 baked; r8
  turn-based reruns on lane E's 13:32 binary pass, the fall slow; P7's release waits on lane W's `until_qbit`).
  **Wave 1 ahead of G1: `rind` r2 and `d01` r1 installed with their bakes, checked, captured, sheets made; `d01` r2
  (lower tanks, tags measured from view 1's camera) installing at the stop** (In flight). `d02`, `d04` not started
  beyond their baseline plans (`output/kore/D/d02/plan/`, `d04/plan/`).
- Building against lane T's names (`art/textures/faces.yml`, T0-2): yes. The bake reads lane T's masters in
  `assets_source/worlds/kore/textures_x4/` (104) since 13:10.
- Kit changes this stint (all opt-in or tool-only; p0's geometry unchanged; its next generate calls
  `Kore.ambush(key, "sprung")` where it called `Kore.react(key)`): `bake.py` (lane T's masters only;
  profiles `rind` at 32 units a texel, `d01`), `seams.py` (skips liquid faces), `ambush.py` (`dome`, `thaw`,
  `thaw_timer_event`, `fill_cogs`; `drop(own_trigger=False)`; `fill_actor_indices` sorts by id as `oymap fmt` does; `_react` calls `Kore.ambush(id, "sprung")`; `after_event`),
  `tags.py` (tied, wall and pane tags hang), `rows.py` (a hand-off row number), `built.py` (tags counted from the
  broken event's hidden tag), `cycle.py` (install runs before check), `check_ambush.py` (`part_of` counts once).
  Kit stable since 14:20. No second worker.

## Claims

| Key | Worker | Since | Round | Status |
| --- | --- | --- | --- | --- |
| `p0` | D1 | 2026-12-05 | r10 | played (P4, P5 turn-based pass on lane E's 17:30 binary), baked |
| `rind` | D1 | 2026-12-05 | r14 (r15 queued: lifted cogs) | baked, checked, look (r14: views 4, 5, 6 pass); played r13: 8 of 9 (leaks: map fault fixed in r14); full suite on r15 queued |
| `d01` | D1 | 2026-12-05 | r7 (r8 queued: lifted cogs) | baked, checked, look (r7: views 1, 2 pass); played r7: 8 of 9 (breakables: scenario fixed); full suite on r8 queued |
| `d02` | D1 | 2026-12-05 | r6b (installing) | look r5: all four views pass; r6b: siblings, `kr_ragird`, the drawers rebaked, consoles stood in, lifted cogs; full suite after it |
| `d04` | D1 | 2026-12-05 | r4 (r5 queued: lifted cogs) | baked, checked, look (r3: views 1, 4 pass); played r4 under way; full suite on r5 queued |
| `d05` | D1 | 2026-12-05 | r3 (r4 queued: lane P's rows, lifted cogs) | installed r3, checks clean, sheet r3 (v4 passes) |
| `d06` | D1 | 2026-12-05 | r3 (r4 queued: lane P's rows, lifted cogs) | installed r3, checks clean, sheet r3 (v1, v2, v4, v5 pass) |
| `d03` | D1 | 2026-12-05 | r3 (r4 queued: W-6, lane P's valve covers, lifted cogs) | installed r3, checks clean, sheet r3 (v2 passes) |
| `d10` | D1's helper H10 (stint 5) | 2026-12-05 20:15 | r1 (r2 generated) | installed, checked, sheet r1 (176 high), played 5 of 7 run; paused |
| `d08` | D1's helper H08 (stint 5) | 2026-12-05 20:15 | r1 (r2 generated) | installed, checked (seams 6, body fit 3: fixed in r2); no capture yet; paused |

## Done

- **`kr_d08.blv` r1** (wave 3, D1's helper H08, stint 5; `maps/d08/gen.py`, `PLAN.md`, `NOTES.md` with its resume
  commands, `steps.yml` (after_build regenerates for the sweep's door number), `playtest.py` 13 scenarios): installed
  with its bake (kit profile `d08`, 156 s) and built.json (lifted cogs); stopped after the install at the pause: no
  capture, sheet or scenarios yet. Checks: sizes 0, tags 19 of 19, ambush 4 and 0, texture share 0 of 7; seams FAIL 6
  (the silo's east facet behind the drift) and body fit 3 (the seed vault's flight of 16 steps): both fixed in r2's
  sources (generated, validated, not built). The Mill room's sweep is on W-6 (`spin`, `bodies: push`); a 1 s poll keeps
  the arm's angle itself (no getter) and switches the spin; the push is not yet tested in the game.

- **`kr_d10.blv` r1** (wave 3, D1's helper H10, stint 5; `maps/d10/gen.py`, `PLAN.md`, `NOTES.md` with its resume
  commands, `playtest.py` 15 scenarios, `bake_d10.py`): installed with its bake and built.json (lifted cogs). Checks:
  sizes 0, tags 42 of 42, ambush 5 and 0, seams FAIL 0, floor traps, prop overlap, deco clearance 0, baseline 0;
  texture share 3 of 8 (45 to 49 %) and body fit 3 (the Great Cull at the veils' 320 gaps): both fixed in r2's
  sources (veils 608 wide leaving 368 at each wall, a PLAN.md difference). Sheet `output/kore/review/D/d10_r1.jpg`
  (taken 176 high, before the tours' fix): every view in the Rot ranges, layouts read, all green-tinted (r2: paler
  light, shelf caps, pale rims, round mounds). Scenarios on r1 (`output/kore/D/d10/r1p/`): D10-1 broken first, D10-2,
  D10-2 broken first, the sac chain, D10-S pass; `d10_1` and `d10_3` failed in their steps (fixed writers); eight not
  run. r2 generated and validated, not installed (paused). Bake trial in `bake_d10.py` (caps [0.78, 1.0, 0.80] at
  3.4, ambient [1.06, 0.98, 0.88]): H10 sends the values when r2's sheet holds.

- **`kr_d02.blv` r6b** (stint 5; `maps/d02/NOTES.md`): the sibling slabs, `kr_ragird` on the rail, lane T's drawers
  v3 rebaked (no stale bake), the consoles as named stand-in desks (lane P's binding), lifted cogs (sprite keys).
  Checks clean, seams FAIL 0. Sheet `output/kore/review/D/d02_r6b.jpg` (true eye height): **v3, v4 pass**; v1's
  darkest pool 107 against 104; v2 the tubes' glow (lane P). Scenarios: `queue/d02_r6b.sh` (r6bp, all fifteen).

- **`kr_rind.blv` r14** (stint 5): the stock canisters turned (`ambush.thaw` takes an opt-in facing a canister; its
  occupants' places turn with it) and the second one 2,048 ahead of view 5's camera, a little right; lane T's ground
  keys `kr_rgice`, `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack` (the stand-in closed); the ice cases' declared variable.
  Checks as r13. Sheet `output/kore/review/D/rind_r14.jpg`: **v4, v5, v6 pass**, and v5 now reads (capsules lying at
  angles in the drift, not a ball before the camera). Scenarios rerun on it: `queue/rind_r14p.sh`.
- **D01 played on r7** (`output/kore/D/d01/r7p/`): **8 of 9 pass** (D01-1 real time, turn-based, broken first; the
  Hatch Warden real time and turn-based; the lift; the route; the exit). `breakables` struck slab B after slab A had
  taken it down (the siblings): rewritten (only A struck, both asserted broken), rerun `queue/d01_r7p2.sh`. The same
  fix in D02's and D04's `breakables`.
- **The Rind played on r13** (stint 5, `output/kore/D/rind/r13p/`): **8 of 9 pass** (route, R-1 and R-2 in real time
  and turn-based, R-2 broken first, the jump test, the exits). `leaks` fails at the ice cases: canister 6's case
  broken, the use key reaches its chest event but the chest stays shut: the case's event wrote
  `evt.SetMapVar("kr_rind_case_6")`, another variable than the declared one the chest's condition reads (Hesper's
  V-D2 lesson). Fixed in gen (a structured `set` of the declared `map_var`); rind r14 installs it and reruns `leaks`,
  the thaw and the route (`queue/rind_r14p.sh`).
- **`kr_rind.blv` r13** (lane P's Firstleaf miniature `kr_mini_first_0135` in the Skylight well; the bake has the
  gate ring's softer light, radius 640, (90, 140, 200)): sheet `output/kore/review/D/rind_r13.jpg`: **v4, v5, v6 pass
  lane T's checks**; v3 the miniature reads as flat green with a third of the frame the well's pale wall (Requests:
  P, orchestrator); v5's picture has lane P's 3x stock canister end-on before the camera like a ball (r14 turns the
  canisters and moves the second off the camera's line); v1's tan apron (lane P); v2 the aurora (lane T); v7
  saturation 0.43 over 0.42. Checks: sizes, tags 23 of 23, ambush, seams clean; prop overlap 6, deco clearance 1 (as
  before). **r14 queued** (`queue/rind_r14.sh`): the canisters, lane T's ground keys `kr_rg*` (stand-in closed), the
  ice cases' variable.
- **`kr_d01.blv` r6, r7** (sibling slabs; lane T's verdigris girder `kr_ragird` on the rail): sheet
  `output/kore/review/D/d01_r7.jpg`: **v1, v2 pass**; v3 lane P's miniature without trees, no sun in frame (bright 0 %
  against 5.7 %). Checks clean. D01-1 broken first and its drop pass on r6 (`output/kore/D/d01/r6p/`).
- **`kr_d04.blv` r4** (sibling baskets): installed, checks clean (texture share 3 of 7: the glazing, as reported).
  `d04_1` passes; `d04_1_broken_first` asserted the old rule (B and C standing): rewritten for the siblings (all three
  baskets down, every mantis on the floor, three free seconds), rerun in `queue/plays_s5.sh`.
- **`kr_d06.blv` r3** (D06 r3: the miniature raised to z 6,000; the texture-share fix): checks all clean (texture
  share 0 of 18). Sheet `output/kore/review/D/d06_r3.jpg`: v1, v2, v4, **v5 pass lane T's checks**; v5's valley shows
  past the parapet across the frame but only as a strip (Requests, orchestrator); v3 misses (the chest canister hides
  the tap; bright 3.9 %).
- **`kr_d03.blv` r3** (D1, stint 5; `maps/d03/NOTES.md` r3): installed; checks clean, tags 15 of 15 with the kit's
  hatch count; sheet `output/kore/review/D/d03_r3.jpg`: v2 passes, v3 and v4 as r2. **After r3 in gen: the impellers
  on lane E's W-6 `spin`** (the timer gone; dry-run build clean).
- **`tools/lighting/stale_bakes.py --assets output/kore/root --check`**: of lane D's maps only `kr_d02.lighting` is
  stale (lane T's drawers v3): d02 r6 rebakes it (blocked, Requests P).

- **`kr_d06.blv` r1, r2** (wave 2, D1's helper; `maps/d06/gen.py`, `PLAN.md`, `NOTES.md`): 19 rooms (the baseline's
  ten, the root nest D06-S, two knot cells, six sap niches); the Hollow's ledge 640 wide twice round the well past the
  four landings with rails, unseen walls, three ladders and amber windows (hanging ramp platforms, not path rooms: the
  painting puts the ledge against the inner wall); the spiral one turn, then a ramp up through the Hollow's floor (a
  floor hole may not lie under a platform); the Hollow 4,864 clear (the arch at 5,632); D06-1/D06-2 treants `hidden`
  (lane W's hand-off), D06-3 two slabs; six sap panes, four cable anchors (sites), two sap taps; the exit to Firstleaf
  (`entrance:d04` until lane O lists D06's). r2 checks: sizes, tags 13, ambush 4, **seams FAIL 0**, body fit, floor
  traps, prop overlap, deco clearance clean; texture share 7 of 18 just over (45 to 46 %, fixed in gen, not
  installed). Sheet `output/kore/review/D/d06_r2.jpg`: **v1, v2, v4, v5 pass**, v3 misses (the canister hides the
  tap); v5 cannot show the valley from its camera with the miniature 1,536 below the crown (a baseline question:
  Requests). Logs `output/kore/D/d06/r1/`, `r2/`.
- **`kr_d03.blv` r1, r2** (wave 2, D1's helper; `maps/d03/gen.py`, `PLAN.md`, `NOTES.md`): the six rooms and D03-2's
  ice pocket, 46 bodies on lane W's rows, 15 tagged breakables; the coolant gallery (grating, two `kr_coolant`
  channels, bridges, valve covers that stop a channel), one 2 s hazard timer on `Kore.hazard`; D03-1 (a local
  `hatch()`: two plates over pits with ramps out); the pump hall with four impellers on W-6's fallback (a quarter turn
  every 4 s); the Vane stair with rails and unseen walls, the ice east wall over the sky, D03-2 (the ice leaf, a built
  frozen giant); the Fin crown with couplings and sites; the exit to `kr_rind.blv` `entrance:from_d03`. Installed
  twice with bakes. r2's checks: sizes, ambush, texture share, floor traps, prop overlap clean; seams FAIL 5 and body
  fit 1 (fixed in gen, one generate ahead, not installed); tags read 15 of 14 (`check_tags.py` counts a hatch as one:
  Next). Sheet `output/kore/review/D/d03_r2.jpg`: v1, v2, v4 read (v4 dark, 52 against 72); v3 does not (the second
  landing hangs over the camera). Logs `output/kore/D/d03/r1/`, `r2/`.
- **Lane P's wave-1 pieces** (P_STATE, 19:2x): the Firstleaf miniature `kr_mini_first_0135` replaces the stand-in in
  the Skylight well (rind r13, queued); D01's view room already shows it (`kr_mini_first_45`, d01_r5 v3); the dish,
  the fins, the ice cases, the five D04 plants, the tank and the spike were placed already (r6 to r9, d01 r3, d04 r2).
- **`kr_d05.blv` r1, r2** (wave 2, D1's helper; `maps/d05/gen.py`, `PLAN.md`, `NOTES.md`): six rooms and D05-2's brood
  chamber at the baseline's boxes, 73 bodies on lane W's groups, 25 tagged breakables (12 caps, 4 hung hives, 6 royal
  brood cells, the wax wall, D05-1's two slabs), three `kr_honey` channels and the Royal cell's ring, D05-1 (drop) and
  D05-2 (burst on the honey tap or the chest), smokers on `Kore.smoker`, the exit (lands on `entrance:d04` until lane O
  lists `entrance:d05`). Installed with bakes; checks clean but r2's texture share (the Brood comb 60 % propolis:
  fixed in gen, not installed). Sheet `output/kore/review/D/d05_r2.jpg`: v4 passes; v1 to v3 near (means 102 to 108
  against 107 to 118), the cleft not yet tall and narrow, the channels dull. Logs `output/kore/D/d05/r1/`, `r2/`, `r2c/`.
- **Lane T's new faces** (stint 4): D01's and D02's rails take `kr_ragird` (in the root: d02 r6 and d01 r7 install it);
  the Rind's ground switches to `kr_rgice`, `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack` by itself on the generate after
  their `.oytex` reach the root (lane W's sync); the heated track stays at 0.5.
- **The Rind's seed canisters keep their contents**: `chests[].refill: false` on the four (lane E's key, proven by lane
  W), in the sources from 19:13; installed with rind r12 (queued). The stand-in is closed.
- **D02 and D04 played** (D1's helper; `maps/d02/playtest.py`, `maps/d04/playtest.py`, 15 scenarios each; final runs
  on D02 r5 `output/kore/D/d02/r5p/` and D04 r3 `output/kore/D/d04/r3z/`): **25 of 30 pass**: both routes from the door
  through every room, chest and secret to the boss's death (the Archivist with both shelf hooks; the Pale Lady, Break
  the Glass done) and out to their neighbours' arrivals; every ambush in real time and turn-based; D02-3 and D04-2
  broken first; all breakables (29 and 15) with their effects ("Sealed." on the tall drawers); D02's frost; D04's Lily
  tank (the koi in its water, breath, the bed's chest), the mist and the valve, the jump test (D02 has no parapet).
  The five failures are two faults: the sprite keys (lane E, Requests) and drops whose slabs share one group (broken
  first, the other slabs' occupants showed standing on their slabs; a second slab later re-opened the window): fixed
  in the kit (`ambush.drop(siblings=)`: a slab broken first takes its sibling slabs down), installs d01 r6, d02 r6,
  d04 r4 and the broken-first reruns queued (`output/kore/D/queue/siblings.sh`, log `siblings.log`).
- **`kr_d02.blv` r5: all four views pass** (sheet `output/kore/review/D/d02_r5.jpg`, means 115, 106, 115, 113): the
  hall's ambient 2, the hatch's 4 over r4. Checks clean (prop overlap 5, the specimens by design).
- **The Rind played: all nine scenarios pass on r8** (D1's helper; `maps/rind/playtest.py`, logs
  `output/kore/D/rind/r8p/`, `r8p2/`): the route (Look Down, the Hail, the Thawed killed by its thresholds, the pool's
  sunk canister), R-1 and R-2 in real time and turn-based, R-2 broken first, the leaks (a blast throws and hurts; a
  plugged leak is quiet) and all 23 breakables with their QBits and Seal the Leaks, the jump test at three parapets,
  the exits (the way-home box; the hatches to D01 and D02 land on `entrance:from_rind`; D03's opens the window, the
  map does not exist yet). Faults found and fixed for r9/r10: loot canisters 6 and 7 opened through their ice (now
  they wait on `kr_rind_case_<n>`); the stock canisters' lid clips were addressed by entity indices that equal other
  breakables' cogs (`ambush.thaw` now `show`s each canister so it has a cog; filled by r10's generate); R-1's count is 2
  (two turns in turn-based mode, as `ambushes.yml` asks; it took three).
- **`kr_d04.blv` r3**: palms on the end beds, the exit's event. Sheet `output/kore/review/D/d04_r3.jpg`: **views 1 and
  4 pass**, v2's mean passes (137), its saturation over by 0.02; v3 waits on lane P's white orchids.
- **`kr_rind.blv` r7, r8** (r9 queued): r7 the Dock's floor ice, the track darker, the court's ice wall (17 crags),
  the pocket darker; r8 the pad's top ice, the courts' night light 12 % up, the bake's ice brighter, the dish's Weavers
  out of its piers, the exits. Sheets `output/kore/review/D/rind_r7.jpg`, `rind_r8.jpg`: **v4 and v5 pass** (r8:
  92, 110); v1 misses its dark share by 0.5 (lane P's ring apron, Requests); v2's aurora (lane T, Requests); v6
  flips with the aurora (r6 pass, r7 and r8 dark 31 % against 15 % allowed): r9 raises the Rimeworks' band to 2,048
  and its crests to 2,816 (the painting's cliffs about 2,500); v7 sat 0.43 over 0.42.
- **`kr_d02.blv` r4** (r5 queued): the hall's ambient 6, the gallery's 16, the exit's event. Checks clean. Sheet
  `output/kore/review/D/d02_r4.jpg`: **v3 and v4 pass**; v2's mean passes, its bright share is the tubes' glow (lane
  P); v1 104 against 137: r5 the hall's ambient 2 and the hatch's 4.
- **D01 played on r5: all nine scenarios pass** (`maps/d01/playtest.py`; `output/kore/D/d01/r5p/`, `r5q/`): D01-1 in
  real time, turn-based and broken in first; the Hatch Warden in real time and turn-based (K-24: both turrets down
  open the east hatch); the lift; all 12 breakables; the route from the Rind's hatch through the locker (D01-S), the
  hall, the lift and the gallery out to Firstleaf (`kr_firstleaf.odm`); the hatch back to the Rind. The exit preset
  opens the game's window between two dungeons too.
- **p0 P7's release** (`output/kore/D/p0/r11/`): the QBit releases the held hour; Sunray after it fails (lane E,
  Requests).
- **Exits had no click event** (found by D01's playtest, stint 4): an objects.yml exit builds a door face that leads
  nowhere until a wiring event `preset: exit` names it (Hesper's maps had them). `kit.exit_events` (new, opt-in) is
  called by the Rind, D01, D02 and D04; the exits work from rind r7, d01 r5, d02 r4, d04 r3 (queued).
- **D01 played on r4** (`maps/d01/playtest.py`: nine scenarios; logs `output/kore/D/d01/r4q/`, `r4r/`): D01-1 real
  time, turn-based and broken in first, the lift (3,072 down and up), every breakable (12): pass. The Hatch Warden
  real time and turn-based: both turrets down open the east hatch (it was still sliding at the check: waits
  lengthened). The route: the locker's canister stood in its walk target (fixed); the exits: no event (above). Rerun
  on d01 r5.
- **`kr_d02.blv` r3**: north-south shelf walls on new start places (wall 2 on its own pair 1,024 apart) so view 4's
  line to the Archivist is open (east-west walls cannot keep four walls with lanes of 768 and the Archivist's strip
  clear), the rail plain hull alloy, the drawers' emitter 0.35 and the flat ambient 0.7; lane T's new drawer walls.
  Checks: sizes, tags 29, ambush 5, seams FAIL 0 (one end), texture share 0 of 9, body fit, floor traps clean; prop
  overlap 5 (the specimens, by design). Sheet `output/kore/review/D/d02_r3.jpg`: **views 3 and 4 pass**; v1 too dark
  (101 against 137), v2 too bright (135 against 109, the tubes' glow): r4 sets the hall's ambient 6 and the gallery's
  16 (queued).
- **`kr_rind.blv` r6** (`maps/rind/NOTES.md` r6): the ground as terrain (lane T's four layers, a night daylight block,
  the bake skipping those faces), ice cliffs (`kit.crags`) at the views' heights, the Limb 64 from the Dock with sky
  jambs, lane P's dish and fins on the floor, the glass at lane T's own opacity, leak 7 on the east wall. Installed with
  its bake (219 s); checks: sizes 0, tags 23 of 23, ambush 0, seams FAIL 0; texture share 9 of 9 (ice walls). Sheet
  `output/kore/review/D/rind_r6.jpg`: **views 4, 5, 6 pass** (means 86, 102, 88), v7 at the lock's edge; v1's floor,
  v2's light track and open frame and v7: r7 (queued: the Dock's floor ice, the track's tint 0.5, the court's ice wall,
  the pocket's ambient 13).
- **`kr_d02.blv` r2**: the bake profile, the shelf walls' start, calm over the hatch's strip, the bay's drawers to 704,
  `Kore.gate("tall_drawer", eventId)`, no "after" timers, `d02.tube.specimens` in `built.json`. Checks: sizes, tags 29,
  ambush 5, seams, body fit, floor traps clean; texture share 0 of 9 over 45 %; prop overlap 5 (the specimens in their
  tubes, by design). Sheet `output/kore/review/D/d02_r2.jpg`: view 1 passes (mean 128); views 2 to 4 a little bright and
  even (pool_min 116 to 120 over 104; the drawers' emitter): r3; view 4 cannot show the Archivist: with north-south
  shelf walls wall 2 always stands between view 4's camera and the rail's east end; the painting has blocks along the
  north and an open aisle under the rail, so r3 tries east-west shelf walls (two rows, lanes of 768 in the "in" state).
- **`kr_d04.blv` r1** (wave 1, new): [`maps/d04/gen.py`](../maps/d04/gen.py), [`PLAN.md`](../maps/d04/PLAN.md) (glazed
  rooms: sky faces behind `kr_ghpane` panes, a roof pane, mullions and ribs; the baskets in the open; the mist cycle;
  the Lily tank as P6), installed with its bake (29 s); checks: sizes, tags 15 of 15, ambush 4 and the water (rim 48, a
  ramp, 768 to a rim), seams, floor traps, prop overlap clean; body fit 1 (a palm mantis on a bed's edge: fixed in
  gen); texture share: palm 67 % and stove 68 % `kr_ghpane` (the glazing: reported to lane T), the cold frame's dado
  50 % (fixed in gen). Sheet `output/kore/review/D/d04_r1.jpg`: the morning shows through the glass; views 1 and 4 pass;
  view 2 is 29 darker than its painting and view 3 lacks the bright highlights; orchid banks draw as lane P's boxes,
  the beds are bare.
- **D01-1 played** (`maps/d01/playtest.py`, `playtests/d01_1_drop.yml`, `_tb.yml`; `output/kore/D/d01/r4p/`): both pass on
  lane E's 17:30 binary; the six Pruners (flyers) show at the drawers' tops (992) and come down hostile; in turn-based
  mode they fly at 540 to 630 after two turns.
- **p0 r10** (lane E's 17:30 turn-based fall fix): `p4_walkers_tb` and `p5_second_tb` pass; the dropped walkers fall at
  real-time speed in turn-based mode (z 768, then 321, then 0 on the next samples; r8 took five samples a second apart):
  `output/kore/D/p0/r10/play_p4_walkers_tb.log`. D01-1's turn-based run waits on D01's playtest (Next).
- **`kr_d02.blv` r1** (wave 1, new): [`maps/d02/gen.py`](../maps/d02/gen.py), [`PLAN.md`](../maps/d02/PLAN.md) (the
  slabs turned across the hall for the fairness rule, the towers, the tubes' one gap, the shelf walls, the rail);
  installed with its bake (`output/kore/D/d02/r1/install.log`); checks: sizes, tags 29 of 29, ambush 5 (0 failures),
  seams FAIL 0, body fit, floor traps clean; prop overlap 5 (the specimens frozen inside their tubes, by design); texture
  share 2 of 9 over 45 % (bay 46, hatch 53: fixed for r2). Sheet `output/kore/review/D/d02_r1.jpg`: dark (no bake
  profile: fixed), view 4's camera blocked by shelf wall 1 (the walls' start places changed for r2).
- **`kr_d01.blv` r3, r4**: r3 the orchestrator's d01_r2 notes (hung plaques under the slabs, calm hall with two strips
  and frost, the rail 192 deep in verdigris, lane P's `kr_pressure_tank` and `kr_ice_spike`, `kr_mini_first_45` centred
  in the view room, `Kore.icicle`, light pools: bake mean 82); r4 the scan bars baked (travel 1,024, view 1's dark band
  gone), the pane at opacity 0.12, lane C's turrets on screen. Sheets `output/kore/review/D/d01_r3.jpg`, `d01_r4.jpg`
  (views 1 and 2 pass lane T's checks; view 3 misses brightness and saturation: the stand-in miniature and a pale sky).
  Checks clean on both (`output/kore/D/d01/r3/`, `r4/`); texture share 1 of 7 (the hatch's frost). Note: stint 2's
  look chain wrote `d01_r2.jpg` again from r3's captures at 17:3x.
- **`kr_rind.blv` r4, r5**: r4 stint 2's queued round (sheet `output/kore/review/D/rind_r4.jpg`); r5: lane W's poll
  fix (`IsQBitSet`), `Kore.icicle` on the pocket's icicles, the Skylight's glass at 0.12, the heated track's sector
  darker (ambient 20), installed with its bake (95 s); sheet `output/kore/review/D/rind_r5.jpg` (the aurora shows;
  view 2 at mean 60 against the painting's 68; views 4 and 7 pass; view 1's white patch is the gate ring's light, view
  3's boxes the stand-in miniature: Requests to lane P). Checks as r3 (prop overlap 6, one lit decoration's clearance).
- **Baseline**: `breakables.yml` `rules.fault_tag` and the `tag` key, `tools/heads/breakables_head.md`,
  `build_docs.py` rerun, `CHANGES.md` D2 (K-25: a slab's tag is the hung plaque).

- **`kr_d01.blv` r2**: the orchestrator's look points and both decisions; bake mean 102.7; checks clean
  (`output/kore/D/d01/r2/`); sheet `output/kore/review/D/d01_r2.jpg` (means 126 to 134, lane T's paint-overs beside);
  the 1.5x slab tags read from the door and from under the slab (`output/kore/D/d01/r2/tells.jpg`): kept at 1.5.
  `maps/d01/NOTES.md` r2. Kit: `check_tags.py` knows the 1.5x slab row.
- **`kr_rind.blv` r3**: the brighter bake (mean 99.7), installed, checked, captured (lane T's G1 sheet
  `output/kore/review/T/g1_rind_r3.jpg`: views 4, 6 and 7 pass the look lock).

- **p0 r9, the light raised** (lane T's look checks): installed with the new Rime Alloy bake profile (rendered mean
  108.2, was 48.8); sheet with lane T's paint-overs `output/kore/review/D/p0_rooms_3_4_r9.jpg`: room 3 mean 104
  (paint-over 106), room 4 mean 132 (paint-over 131). Left: light pools under the sources, the tags' highlights.

- **`kr_rind.blv` r1, r2** (wave 1, the real Rind replaces the stand-in): [`maps/rind/gen.py`](../maps/rind/gen.py),
  [`PLAN.md`](../maps/rind/PLAN.md), [`NOTES.md`](../maps/rind/NOTES.md), `plan.yml`, `steps.yml`; installed with its
  bake (`output/kore/D/rind/r2/install.log`, bake 109 s at 32 units a texel); checks `output/kore/D/rind/r2/check_*.log`
  (seams FAIL 3 fixed in gen for r3; texture share, R-2's walkers in their blisters and the gate ring's clearance
  noted); sheet `output/kore/review/D/rind_r2.jpg` (seven views), captures `output/kore/D/rind/captures/`.
- **`kr_d01.blv` r1** (wave 1): [`maps/d01/gen.py`](../maps/d01/gen.py), [`PLAN.md`](../maps/d01/PLAN.md),
  [`NOTES.md`](../maps/d01/NOTES.md); installed with its bake (69 s); checks `output/kore/D/d01/r1/check_*.log`; sheet
  `output/kore/review/D/d01_r1.jpg` (three views), contact sheet `output/kore/D/d01/r1/key_shots.jpg`.
- **p0 r8** (plays only, lane E's 13:32 binary): P4 and P5 turn-based pass with the bodies falling while the party's
  turn waits (768 to 350 in four seconds), hidden hostiles out of the queue; `p4_arrow_flyers` confirms lane W's new
  `Kore.brokeIn` holds Gardeners (`output/kore/D/p0/r7b/`, `r8/`). `maps/p0/PROOFS.md` updated.

- **`kr_p0.blv` r7, wave 0's close** (stint 2): installed with its bake (54 s, `output/kore/D/p0/r7/install.log`);
  checks clean (seams FAIL 0, texture share as r6); twelve scenarios pass (`output/kore/D/p0/r7/play_*.log`): P7's
  hold and refusal on the Pad and the Glass court, P5 turn-based with lane E's finding; tour at clock 12:30
  (`output/kore/D/p0/r7/key_shots.jpg`). [`maps/p0/PROOFS.md`](../maps/p0/PROOFS.md), `maps/p0/NOTES.md` r7.
- **Sheet of p0 rooms 3 and 4 for lane T's paint-overs**: `output/kore/review/D/p0_rooms_3_4_r7.jpg` (captures
  `output/kore/D/p0/captures/08-p2_gallery_middle.png`, `09-p2_gallery_south.png`, `12-p4_drop_door.png` beside D01's
  views 3 and 1, the rooms p0 copies).
- **Kit**: `bake.py` reads lane T's masters only (stand-in sources removed, `output/kore/D/bake_sources/` no longer
  used); `seams.py` skips liquid faces; `maps/p0/playtest.py` asserts the held hour, adds `p5_second_tb` and `p7_held`
  (its release steps appear once the root's weather.yml gives kr_p0.blv an `until_qbit`).

- **Kit, wave 0** (`kore/maps/indoor/`): `textures.py` (lane T's faces.yml by role, module, class, opacity),
  `common.py` (Hesper's geometry and seam pass on Kore's classes; no YAML aliases), `kit.py` (door spans, Rime Alloy
  theme and bays, glass, sky, unseen walls, parapets, wedges, stand-ins), `tags.py` (the fault tag by kind on lane P's
  rows `kr_fault_tag_*` measured from the room's floor and turned to face the door, built plates when absent),
  `ambush.py` (drop both forms, burst, cells, on lane W's `Kore.spring` / `Kore.brokeIn` / `Kore.dropSecondForm`),
  `rows.py` (baseline rows from the root, else named stand-ins; indoor binding check), `bake.py` (profile a map,
  heavy slot 12, install by rename, placeholder masters, flat bitmaps for see-through liquids), `built.py`
  (built.json, actor order check), `proofs.yml` (proposals for G0), and the ported checks `seams.py`, `texture_share.py`, `body_fit.py`, `floor_traps.py`,
  `prop_overlap.py`, `deco_clearance.py` (same findings as Hesper's on hh_d09; seams.py not yet run on real
  `oymap export`).
- **`kr_rind.blv` stand-in** (`maps/rind/`): one room, the Dock at its baseline place, start at the gate ring facing
  east, installed and baked (`output/kore/D/rind/r0/install.log`). Why: every `--world kore` run (bake export,
  captures, scenarios) loads world.yml's start map first and failed with no kr_rind.blv.
- **`kr_p0.blv` r1**: `maps/p0/gen.py`, `PLAN.md` (layout, differences), `steps.yml` (generate; after_install bake
  then built), `playtest.py` (ten proof scenarios), installed and baked; `built.json` written; checks
  (`output/kore/D/p0/r1/check_*.log`, summary in `maps/p0/NOTES.md`): sizes, tags (2 of 2), ambush and water clean,
  seams FAIL 16 (a kit point for wave 1: jamb frames on the band's own trim), texture share fixed in r2.
- **`kr_p0.blv` r2 to r6**: lane W's groups and calls (r3), the parapet's lip closed (r4), tags measured from the
  floor and lane P's miniatures (r5), tags facing the door, seams FAIL 0 (r6). All ten scenarios pass on r5 and r6
  (`output/kore/D/p0/r5/`, `r6/`); `maps/p0/PROOFS.md`, `NOTES.md`, `PLAN.md`.
- **Kit, the rest of section 4**: `baseline.py` (baseline_plan.yml and plan.png; refuses unbuildable openings; plans
  of rind, d01, d02, d04 have no opening problem), `check_sizes.py`, `check_tags.py`, `check_ambush.py` (with
  `--water`), `cycle.py` (plan, gen, validate, build, check, install, capture, play), `sheet.py` and
  `paint_brief.py` (on lane T's `look_metrics.sheet()` and `kr_paintover.py`), `closeups.py`.
- **Plan item 17, R-3**: withdrawn already by lane W (`placement.yml` `rind.rime.sentries` keeps `reveal: 900`, no
  space); D_WORKLIST.md's note corrected. R-2 is the floor-level dome in `breakables.yml` already.

## In flight

Queues are bash scripts in `output/kore/D/queue/` with their logs beside; each round writes
`output/kore/D/<key>/<label>/summary.json`. Installs and check builds take `output/kore/locks/laneD_install.lock`,
scenarios `laneD_play.lock` (cycle.py takes it): lane D runs at most two heavy jobs at once.

- `plays_s5.sh` (PID 2139035): the Rind r13p (done, 8 of 9), D01 r7p (done, 8 of 9), D04 r4q (under way).
- `rind_r14p.sh`: the Rind's leaks, thaw, thaw_tb, route on r14 (`rind_r14q.sh` and `d01_r7p2.sh` retired at 21:05:
  their scenarios run in `cogs_s5.sh`'s full suites).
- `cogs_s5.sh` (PID 2330827): the cog-lift reinstalls d03 r4 (with W-6), d05 r4, d06 r4, d01 r8, rind r15 (after
  r14p), d04 r5 (after plays_s5), then the full suites rind r15p, d01 r8p, d04 r5p.
- `d02_r6b.sh`: D02 r6b install, check, capture, then all fifteen scenarios (r6bp); `sprite_keys` will fail until
  lane E's key fix.
- Helpers: H10 (D10, `maps/d10/`), H08 (D08, `maps/d08/`), background agents of D1; they write their maps' `PLAN.md`
  and `NOTES.md` and report to D1, who folds them in here.

## Next

1. Read each queue's summary; the sheets: d02 r6b (`sheet.py d02 output/kore/D/d02/captures --label r6b`). Wave 1's
   four maps then have every scenario run on their current installs (sprite keys aside).
2. When H10 and H08 report: fold their results in (Done, Stand-ins, Requests); give H10 D12 next and H08 D09 (W-6 and
   W-7 published 19:48), the orchestrator's order.
3. Wave 2 (G2): lane P's names swapped in the gens at 21:20 (D05's smokers, tap, vats, comb chests; D06's sap taps,
   cable anchors, petal storm; D03's valve covers; each by `P_ROWS`, switching by itself), installing as d03 r4, d05
   r4, d06 r4 in `cogs_s5.sh`: make their sheets. Still to do: D03's couplings (lane P's size), D03 v3's climb and v4's
   light; D05's ribs and gloss; D06 v3's chest; `kr_fungus_cap` placements; the three maps' playtests.
4. The sprite keys (lane E's ruling: fixed in the generators, `kit.lift_cogs`): `queue/cogs_s5.sh` reinstalls d03
   r4, d05 r4, d06 r4, d01 r8, rind r15, d04 r5 (d02 r6b has it) and runs the wave-1 suites on them (rind r15p, d01
   r8p, d04 r5p; d02 r6bp from `d02_r6b.sh`): read them; `sprite_keys` must pass now.
5. The orchestrator's rulings (Requests): the Rind's miniature raise (v3), D06 v5's camera.

## Stand-ins

(Lane L's beds and loops: `kr_amb_rind` 64400 and `kr_amb_rime_alloy` 64405 are placed by lane D from wave 1, by
name, once their clips exist; p0 has none. **The Rind, wave 1** (lane L, 2026-12-05): `kr_loop_leak` (64420) is a
steady hiss at each of the eight leaks; a loop cannot follow the hazard's 6-second blast, so the leak's map script
plays the one-shot `kr_leak_blast` (65149) at each blast. Names in `lanes/L/sound_names.yml`.)

| What | Where | Ends when | Lane |
| --- | --- | --- | --- |
| D08: six spark lamps (built cages, a pulsing scene light), eight grain sacks, the chute prop and its falling chute (a turning mover), four levers, the Weighhouse scale; chests `kr_canister` | d08 | lane P's `kr_spark_lamp`, `kr_grain_sack`, `kr_chute_prop`, `kr_lever`, a Granary chest | P |
| D08's sweep angle kept by its own poll (exact on a fresh map, about 15 degrees off after a load; its hurt off in turn-based mode until the next load) | d08 | lane E's getter for a spinning mover's angle | E |
| D08's exit lands on `entrance:d08` of the unbuilt Lastleaf | d08 | lane O | O |
| D10: 16 spore sacs and 6 compost bins as built blocks; chests `kr_canister`; D10-3's tell static banked mounds | d10 | lane P's `kr_spore_sac` (+ burst), `kr_compost_bin`, a Rot chest, a heaving mound (optional) | P |
| D10's great caps' stems and cap pillars in `kr_rtsacs` (no pale stem face in the Rot set) | d10 | lane T's stem face | T |
| D10's exit names `entrance:d10` on `kr_lastleaf.odm` (not built): the exit scenario ends on the travel window | d10 | lane O's Lastleaf | O |
| Slab A's flyer run shares the slab with the walkers (map variable `kr_p0_flyer_run`) | p0 | thrown away at G0 | D |
| `kr_mini_standin_court` and `_view` are boxes | p0's well and view room | lane P's `mini_deck.py` | P |
| Sky preset `above_clouds` (engine, below_horizon: sky) | p0 | thrown away at G0 (the Rind uses lane T's `kr_rind`) | D |
| The fins against the north wall; the three behind the ridge not built | rind | a view room beyond the north ridge | D |
| The Rind's four grounds keyed by Rime Alloy floor faces (`kr_ramoss` ice, `kr_rafrost` snow crust, `kr_rafloor` plate, `kr_raslab` track) | rind | **ends with rind r14** (queued): lane T's `kr_rgice`, `kr_rgcrust`, `kr_rgplate`, `kr_rgtrack` (synced as .png) | T |
| D02's ceiling rail in plain hull alloy (`kr_rahull`); D01's has `kr_ragird` since r7 | d02 | d02 r6 (waits on lane P's console proxy) | D, P |
| D05: smokers, honey tap, wax vats, chests | d05 | **ends with d05 r4** (lane P's rows, true-size boxes until P-M's models) | P |
| D05's and D06's exits landed on Firstleaf's `entrance:d04` | d05, d06 | **ends with their r4** (lane O lists `entrance:d05`, `entrance:d06`; D05's gen reads it, D06's names it) | O |
| D03's impellers: built crosses (on W-6 `spin` from d03 r4; lane P's `kr_impeller` has an idle spin clip, a later round may place it) | d03 | lane P's model | P |
| D03's couplings (lane P's size question) and the frozen giant as built blocks; no steam at D03-1's grates (the valve covers are lane P's rows from d03 r4) | d03 | lane P (and C for the giant); lane D | P, C, D |
| D06's sap taps, cable anchors, petal shells | d06 | **ends with d06 r4** (lane P's rows) | P |
| Decoration sprite keys shared between cogs and entity indices (D02 17 pairs, D04 9, the Rind's lid clips) | d02, d04, rind | **ends with the reinstalls of `queue/cogs_s5.sh` and d02 r6b** (`kit.lift_cogs`, the orchestrator's ruling) | D |
| No leak plumes, no leak sounds | rind | the look round; lane L's `kr_loop_leak` and `kr_leak_blast` clips | D, L |
| D02's index console and manifest desk are built desks 384 square (`maps/d02/gen.py` `CONSOLE_STANDIN`: lane P's `kr_index_console` is bound `collision: model` with no proxy and breaks the compile) | d02 | lane P's proxy (the gen switches back by itself) | P |
| No palms or ferns: D04's beds stand bare until lane P's plant rows are in the root (the gen places them by name) | d04 | lane W's build with lane P's rows | W |
| Sowers in D04 keep their stand-in missile (E-1 `missile_spawn` works outdoors only) | d04 | lane E | E |

## Requests

- 2026-12-05 22:05 **from D08's round** (H08): **lane E** an `evt` getter for a spinning mover's angle (W-6; your Next
  2c), so D08's sweep poll need not keep the angle itself. **Lane C**: W-6 `bodies: push` shoves the Miller too (the
  arms 96 to 352 over the floor, the Miller 440 tall): "the arms pass over the Miller" cannot hold. **Lane P**:
  `kr_spark_lamp`, `kr_grain_sack`, `kr_chute_prop`, `kr_lever`, a Granary chest. **Lane O**: Lastleaf's arrival name
  for the Granary. **Lane W**: confirm the deck clock (`millTick`) runs on dungeon maps (D08's playtest checks it).

- 2026-12-05 22:00 **from D10's round** (H10): **lane W** (a) D10's veils: `dungeons.yml` says 640 wide with 320 clear,
  too narrow for the Great Cull (168 x 360): built 608 wide with 368 clear (PLAN.md); say if your baseline should
  match (it is lane D's file: D1 conforms it on your word); (b) D10-3 is three groups 88, 89, 90, one a wave
  (`Kore.spring` shows a whole group; built.json lists them under `d10.pit.culls`); (c) `Kore.sporeSac` chains the
  neighbours at once, `environment.yml` says half a second later. **Lane T**: a pale stem face for the Rot set (the
  great caps' stems, the cap pillars). **Lane P**: `kr_spore_sac` (with its burst), `kr_compost_bin`, a Rot chest.
  **Lane O**: `entrance:d10` in Lastleaf's built.json.

- 2026-12-05 21:45 **from the orchestrator** (taken): (1) a tour shot's position is the party's feet; the view tours
  are rewritten (eye less 176). Every gen copies `views/tours/<key>.tour.yml` at generate time, so each map's next
  install recaptures at the paintings' height: the sheets of `cogs_s5.sh`'s installs and d02 r6b are the first true
  ones (every earlier capture stood 176 high); lane D's own shots already give the floor (feet). The helpers told.
  (2) D06's exit names `entrance:d06` (D05's gen already reads `entrance:d05` from Firstleaf's built.json). (3) lane
  W's staging `build.py --maps`: nothing to change (the gens read the root's rows by `rows.ROOT`, write only their own
  project folders).

- 2026-12-05 21:20 **lane P** (wave 2's names, thank you: D05, D06 and D03 place them from their r4): (1)
  `kr_coolant_coupling` is proposed 768 x 768 x 1,024, taller than the Winter Warden; `d03_v4_fin_crown` paints the
  couplings about 384 high, waist-high pipes beside her: D03 keeps its built couplings until you settle the size.
  (2) `kr_impeller` carries an idle `spin` clip: D03's impellers are W-6 movers now (built crosses turning); say if the
  model should be placed instead (it would need to sit in the pockets' mouths, 1,024 across, turning about x).

- 2026-12-05 20:15 **lane P (D02 stands in meanwhile, 20:50)**: `kr_index_console` (D02's index console and manifest
  desk) is bound `collision: model` with no `collision_model`, so Studio raises its render mesh as collision; the
  lowering rounds every triangle to whole units and dozens of them collapse (zero area, or not planar after
  rounding), and the indoor compiler refuses the map: "indoor derived geometry requires a non-degenerate face: 1028"
  (`output/kore/D/d02/r6/install.log`; the faces are `TRIGGER_solid_DECOR_index_console` primitives 71 to 871 in
  `output/kore/W/builds/d02/source/kr_d02.glb`). A box proxy (`collision_model:` a few faces, as the dish's; `lod`
  would give the same mesh, the model has no LODs) or the native cylinder (no `collision: model`), would let D02 r6
  build (its sibling slabs
  and `kr_ragird` waited on it; since 20:50 D02's gen stands the two consoles in as built desks while the binding
  has no proxy, and switches back by itself once it has one). The other `collision: model` rows build today (gate ring, fins, ice shelf, blister,
  case). (2) The Firstleaf miniature in the Rind's well and D01's view (`rind_r13.jpg` v3, `d01_r7.jpg` v3) reads as
  flat lit green with a few white boxes: the views paint trees, orchards, fields, the lake and the First Tree with
  dark shade between them (v3 misses: mean 123 against at most 118, darkest pool 104 against 66; D01 v3 has no
  bright share): the plant trees you have queued, and less even self-light. (3) Still open: the gate ring's apron
  draws tan plate under the Rind's arrival camera (v1 dark 49 against 46, saturation 0.25 against 0.39).
- 2026-12-05 20:15 **lane E** (Studio, small, found by D02 r6): `IndoorLowering.cpp` (about line 23436) rounds a
  decoration's collision triangles to whole units and keeps the ones that collapse; one degenerate triangle stops the
  whole build in `IndoorDerivedGeometry.cpp` (line 322). Dropping triangles whose rounded corners are collinear (they
  stop nothing) would keep a detailed `collision: model` decoration from breaking a map. Lane P's proxy (above) is
  the fix for D02 either way.
- 2026-12-05 20:15 **orchestrator** (D06 r3, view 5; your note "the valley must fill the painted band; if not, raise
  further or tell me"): the valley now shows past the parapet across the whole frame (sheet
  `output/kore/review/D/d06_r3.jpg`, lane T's checks pass), but it fills a strip of about 4 % of the frame height
  (from the parapet at 0.57 to the haze at 0.535), not the painted band (0.53 to 0.68). Raising further cannot widen
  it: the band ends at the parapet, which the view's own `in_frame` puts 4,350 ahead (2 to 5 degrees under the eye);
  the painting draws the parapet about 1,000 ahead (10 degrees down). Land raised more would stand above the parapet
  as hills at eye level, not a valley far below. To fill the band the camera would have to stand near the east
  parapet (a view change, yours), or the view is accepted with the strip. Lane P's crown copy has no trees yet.
  (21:45: d06_r3's capture stood 176 too high, as every capture before the tours' fix; at the true eye the parapet
  sits 48 under the eye and the strip is thinner still. d06 r4 retakes it.)
- 2026-12-05 20:15 **orchestrator** (the Rind, view 3, with lane P's Firstleaf miniature, `rind_r13.jpg`): the land
  lies 1,792 down (its top 1,101 over the well's floor) and about a third of the frame is the well's pale wall; the
  painting has the land close under the glass, nothing of the wall. Raising the miniature about 600 (its top 100
  under the glass, as D06's raise) would fill the frame, but `SLICE_0.md` P1 / `dungeons.yml` say "from the rim walk
  only its glow shows": from the rim walk's middle a raise of 600 shows a strip of the far side. Your ruling: raise
  (and I conform `dungeons.yml` R00 room 5 and CHANGES.md) or keep.

- 2026-12-05 19:45 **orchestrator** (D06, view 5): from `d06_v5_crown`'s camera the deck miniature's ground, 1,536
  below the crown (dungeons.yml D06 room 10), is hidden by the platform's own edge and parapet: raise the miniature
  (a change to the baseline's room 10) or accept the view without the valley. Also lane O: a D06 arrival in
  Firstleaf's `built.json`; lane P: `kr_sap_tap`, `kr_cable_anchor`, the petal shells, shelf-fungus caps.
  - Closed 19:55 (the orchestrator's ruling, K-34: the view wins): the miniature's base raised to z 6,000, 144 under
    the crown's floor, scale and centre kept (`maps/d06/gen.py` `MINI_Z`; `dungeons.yml` D06 room 10;
    `baseline/world/CHANGES.md` "Production, wave 2"; `build_docs.py` rerun). D06 r3 queued with its capture. **Lane
    W**: run `derive.py` if your tables read room 10's note (no number of yours changes).
- 2026-12-05 19:40 **from D03's round** (D1's helper): **lane T** `kr_raice` at 0.75 hid the aurora behind D03's ice
  wall (laid at 0.5 there): settle the value; **lane W** snow in `kr_d03.blv`'s weather row (view 4 paints it);
  **lane P** `kr_valve_cover`, `kr_coolant_coupling`, an impeller model, the frozen giant (lane C?) stand as built
  blocks.
- 2026-12-05 19:20 **from D05's round** (D1's helper): **lane P** `kr_smoker`, `kr_honey_tap`, three wax vats (built
  stand-ins in D05), a comb chest (D05 uses `kr_canister`); **lane T** `kr_cbcap` laid translucent over a wall draws
  dull and unlit (laid opaque in D05), `kr_honey` reads dull brown in the Honey hall; **lane O** `entrance:d05` in
  Firstleaf's `built.json`; **lane E** `bake_indoor.py` charts coplanar faces of two emitters as one patch, lit by the
  first (D05's frame cyan tinted the caps; worked round with a strip between them); **orchestrator** lane P's binding
  landed a minute before its models and blanked every decoration in a capture.
- 2026-12-05 19:10 **lane E** (Studio and engine, found by D02's and D04's playtests; blocks nothing but is wrong in
  play): **decoration sprite keys collide**. A breakable decoration's SetSprite key is its cog (ids.lock.yml `cogs`,
  numbered 1, 2, 3...), every other decoration's is its entity index (`IndoorMapData.h` `spriteOverrideKey`;
  `openyamm-studio/core/IndoorLowering.cpp` about lines 11816 and 16880), so a cog equal to another decoration's entity
  index makes `hide`/`show`, `Kore.showRow` and `evt.PlayDecorationClip` act on both: D02 has 17 such pairs (springing
  D02-1 hides index lamps 2 to 4 with tags 11 to 13: they vanish but still stand and thaw; a broken tube re-models
  another tube's tag), D04 has 9 (orchid banks 3, 4 and the valve hide Palm house plants; urns 1 to 6 turn plants into
  broken urns; the Pale Lady's sway plays on a plant), and the Rind's stock canisters' lid clips hit breakables.
  Evidence: `output/kore/D/d02/r5p/play_sprite_keys.log` step 14, `output/kore/D/d04/r3z/play_sprite_keys.log` step 12
  (`maps/d02/playtests/sprite_keys.yml`, `maps/d04/playtests/sprite_keys.yml`). One numbering for both kinds of keys
  (for instance cogs after the last entity index) would end it; lane D regenerates and reinstalls once it lands.
  - Closed 21:05 (the orchestrator, from lane E: fix the keys in the generators): `kit.lift_cogs` (new, opt-in)
    renumbers a map's ids.lock.yml cogs from 1000, above every entity index (Kore's maps have under 400
    decorations), and books a cog there for every destructible's target before the build numbers one from 1
    (Studio honours locked numbers: `IdsLock::number`); every gen (rind, d01 to d06) calls it before
    `ambush.fill_cogs`, D10's and D08's helpers told. Reinstalls: `queue/cogs_s5.sh` (d03 r4, d05 r4, d06 r4, d01
    r8, rind r15, d04 r5) and d02 r6b; `sprite_keys` (D02, D04) and the Rind's `r1_thaw` rerun on them.
- 2026-12-05 18:55 **lane E** (P7, kr_p0): lane W's release works: `SetQBit(121060)` at 12:30 gives the map the
  clock's hour (shown_hour 12 asserted), but Sunray cast right after on the Glass court's rim returns `failed`
  (expected to succeed once released; before the release it is refused, as it should be):
  `output/kore/D/p0/r11/play_p7_held.log`, scenario `maps/p0/playtests/p7_held.yml` (15 game hours pass between the
  two casts, so the caster's recovery is not the cause). Is Sunray waiting on something more than the shown hour (the
  sky's sun, a frame)?
- 2026-12-05 19:00 **lane P**: (1) rind v1: the foreground's bare plate is `kr_gate_ring`'s apron (its collision
  reaches x 960 in front of the ring): it draws brown plate under the arrival camera where the painting has cyan ice
  over plates (rind_r8 v1 misses its dark share by 0.5 only). An icier apron, or none (the Dock's floor is ice terrain
  now). (2) D02's `kr_specimen_tube` glows near white: d02_r4 v2 has 10.8 % of the frame over 215 against the
  painting's 1.5 %: a teal, dimmer glow.
- 2026-12-05 18:50 **lane P**: (1) D04's Orchid house benches want potted orchids, white and purple (view 3):
  `kr_bed_flowers` (MM8 plant21) draws pink; a small potted-orchid row (about 160 across) would serve. (2) `kr_palm`
  and `kr_palm_s` draw a saturated lime green (d04_r2 v2: sat 0.38 against the painting's 0.14): a cooler, paler tint
  if the rows allow it. (3) Nothing else waits: the dish, fins, gate ring, canisters and plants are placed as you
  said.
- 2026-12-05 18:55 **lane T**: the Rind's remaining look misses follow the aurora (rind_r6 to r9 sheets): v2 (facing
  north) has it over a third of the frame (sat 0.40 against 0.22, dark 9 % against 34 %; the painting has it in the
  top-right corner); v6 is 31 to 33 % dark (the painting's curtains span the top, ours stand at one side over black);
  v5 and v7 flip on saturation (0.42 to 0.44 against a limit of 0.42) from one capture to the next as the curtains
  move. Geometry, ground and light pass in v4 and v5 (and v6 at r6). Yours to judge in the sky; nothing of lane D's
  waits on it.
- 2026-12-05 19:00 **lane T**: (1) the Rind's ground is terrain since r6 (`maps/rind/atmosphere.yml` `ground`, your
  layer table): its four layers are keyed by floor faces no Rind wall uses, `kr_ramoss` (ice), `kr_rafrost` (snow
  crust), `kr_rafloor` (hull plate), `kr_raslab` (the heated track): four face keys of your own for the Rind's ground
  (role floor, never on a wall) would end that stand-in. (2) The heated track's layer tint is 0.5 in the Rind (your
  0.76 read light grey under the night's daylight: rind_r6 v2 dark 8 % against 34 %); say if the layer itself should
  change. (3) A plain verdigris girder face (trim or tile) for D01's and D02's ceiling rails (your G1 note: kr_ramoss
  reads as a mossy lattice); the plain hull alloy stands in. (4) `seams.py` now skips sky faces (attribute 0x400000)
  and terrain faces.
- 2026-12-05 19:00 **lane W**: lane P's new rows (`kr_palm`, `kr_palm_s`, `kr_fern`, `kr_bed_plant`,
  `kr_bed_flowers`, P_STATE 18:2x) are not in the root yet: D04's gen places them by name once your next build
  installs them (D04 r3 or later).
- 2026-12-05 19:00 **orchestrator**: (1) D02's shelf walls stay north-south (the baseline's grid): east-west walls
  cannot keep four walls with lanes of 768 in a room 3,840 wide with the Archivist's floor point clear; new start
  places open view 4's line to the Archivist (d02_r3 v4 passes). (2) Lane D ran helpers this stint (playtests of the
  Rind, D02, D04; D05, D06, D03 round 1) under two lane locks: one install chain and one scenario at a time.
- 2026-12-05 18:00 **lane P**: (1) `kr_gate_ring`'s decoration light (decoration_data: radius 1,370, 150/205/255) pools
  near-white on the Dock's floor with a hard edge at 1,370 (rind r5 view 1: 9.4 % of the frame over 215, the painting
  0.0); a smaller radius or a dimmer colour, or the ring's glow by emission only (rule 15). (2) D04's beds want palms
  and ferns (view 2) and the Orchid house's benches potted orchids (view 3): any plant rows for indoor beds, by name.
  (3) `kr_hanging_basket`: D04-1's tell plays clip `sway` on it during the mist's hiss; say if it has one. (4)
  `kr_index_console` is still a box (D02's console and manifest desk).
- 2026-12-05 18:00 **lane E** (via the orchestrator): a Studio chest key `refill: false` writing `should_repopulate:
  false`, and the map refill keeping such a chest's taken contents (the engine reads the flag in
  `MapItemSourceYml.cpp` but nothing uses `shouldRepopulate`); opt-in, every shipped chest unchanged. For the Rind's
  four seed canisters (lane W: seeds never come back).
  - Closed 19:13: lane E's key landed; the Rind's four seed canisters carry `refill: false` (rind r12).
- 2026-12-05 18:00 **lane C** (the orchestrator's relay, C-10): kr_d02's rail: underside 1,536 (256 under the 1,792
  ceiling), 192 wide and deep (top 1,728), along y -4,544 from x 11,264 to 14,400; the Archivist's floor point (east
  end) (14,208, -4,544, 0), placed there, in the south strip the shelf walls never reach. The baseline gives no rail
  height; nothing differs from it. Standing on the floor with a hanger suits the room.
- 2026-12-05 18:00 **lane T**: D01's pane and the Skylight's glass laid at opacity 0.12 (`kr_raglass` is 0.3): at 0.3
  the glass laid a white haze over each miniature (d01 r3 view 3, rind r4 view 3); say if the face's opacity should
  change instead. `texture_share.py` counts glazing (D04's `kr_ghpane` panes in front of the sky) as wall: D04's glazed
  rooms will read over 45 % on it; I will report it as glass, not a tiling repeat, unless you rule otherwise.
- 2026-12-05 17:50 **lane W** (relayed): D02's tall drawers (and the Pest file's sealed bank) call
  `Kore.gate("tall_drawer", eventId)`; maps call only "sprung" (the gens no longer write `after_event`; the Rind r5
  and D01 r4 installs still carry their "after" timers, gone at their next install).

- 2026-12-05 17:40 **orchestrator / lane W / lane T** (relayed this stint), taken:
  1. The Rind's poll called `evt.CheckQBit` (nil): `IsQBitSet` in `maps/rind/gen.py` (r5; r4 was generated before).
  2. D01's icicles over the rail ends: the six spikes now hang in a row beside the rail (y 176) from rail end to rail
     end, the two end ones over the turrets' floor points (176 from each, inside `Kore.icicle`'s 192). D01 r3.
  3. Every icicle calls `Kore.icicle(x, y)` (then `Kore.broke()`): D01 (r3) and the Rind's pocket (r5).
  4. The Hail: the Rind's poll has called `Kore.complete("hail")` within 1,792 of the dish since r4's sources (r4
     installing; lane W's run was on r3).
  5. The Rind's seed canisters: **cannot be done in the map today**. Studio writes `should_repopulate: true` on every
     chest (`openyamm-studio/core/IndoorBuild.cpp`, chest records) with no key to change it, and the engine reads the
     flag (`MapItemSourceYml.cpp`) but nothing uses it (`shouldRepopulate` has no reader): a refill restores every
     chest. **Lane E** (via the orchestrator): a chest key `refill: false` in Studio writing `should_repopulate: false`,
     and the refill keeping such a chest's taken contents (opt-in: every shipped chest stays as it is). Until then the
     four seeds come back on a refill (stand-in).
  6. D02 and D04 names (sites `drawer_<b>`, `destructible:index_lamp_<b>`, `hook:archivist_shelves_1/2`;
     `orchid_bank_<n>` sites and breakables with `Kore.paleLadyBankBroken(N)`; the Pale Lady placed hidden): in their
     r1 generators.
  7. Lane T's G1 sheet of d01 r2: view 1's near-black band is the first scan bar, a mover of travel 1,600 (vertex-lit,
     its glow texels dark): the bars travel 1,024 from r4 so the bake lights them in their stored pose (gen.py written;
     r3 was installed before the note). Shade in corners: r3's bake profile (ambient 0.95, strips 4.0). Lane P's
     `kr_pressure_tank` (256 x 256 x 256, radius 112, bound 17:10) placed in r3. View 3's sky: r3 is the first d01
     install after lane W's 17:14 hold (weather.yml `kr_d01.blv` 08:30, sky.yml theme `kr_first_morning`).
  8. Wave 3 (noted for later): `kr_rtveil` is laid translucent at 0.6, never as an ordinary face; the Granary, Rot and
     `kr_ghalga` faces are installed; all liquids settled (D03, D05, D06 can bake).
- 2026-12-05 17:30 **orchestrator** (d01_r2 notes): slab tags as the hung plaque (`tags.py` `SLAB_FORM`;
  `breakables.yml` `rules.fault_tag` and the `tag` key, `breakables_head.md`, `build_docs.py` rerun, CHANGES.md D2
  under K-25); the Pressure hall in calm alloy with the panel wall as the band over the plinth, two cyan strips,
  frost above, a calm ceiling (`kit.theme(..., calm=True)`, opt-in); the rail deeper (192) in verdigris
  (`kr_ramoss`); `kr_ice_spike` for the icicles; `kr_mini_first_45` (15,132) centred in the view room so the land
  reaches the far wall. Kit: `check_tags.expected` counts every slab of a drop and no burst wall that the baseline
  lists as a breakable (D01 12, D02 29, D04 15). **Lane C**: D01's rail is now 192 deep (underside still 1,280, top
  1,472, 192 wide).

- 2026-12-05 16:00 **lane T** (your G1 sheet of rind r3, the orchestrator's relay): the Dock's near-white floor is cut
  at its source for r4: the Dock's sector ambient goes from the map's 10 to 17 (higher is darker), so the bake's floor
  light there drops; no fog. Views 4, 6 and 7 passing noted. Wave 2's liquids and Heartwood and Comb faces noted for
  d05, d06, d03 (after wave 1's four maps).

- 2026-12-05 15:45 **lane T** (your look notes, the orchestrator's relay): (1) The tags' glare in kr_p0's drop room
  (r9 capture `output/kore/D/p0/captures/12-p4_drop_door.png`, middle 1350 by 900): 5.8 % of pixels over 215, all in
  the upper half where the two slab tags hang; 81 % of those are near-white (the tags' enamel plates), 19 % cyan (the
  lamps and the trims). So it is mostly the plate itself, not the lamp's disc: either the plate's albedo (bone white
  near the top of the range) or an emission map wider than the lamp. Yours to judge in the tag's art; I do not dim the
  room for it. Slab tags drop to 1.5 times on the real maps (CHANGES.md D1), which also shrinks it. (2) Lane P's
  finished Rind pieces (icicle, ice shelf, ice blister, ice case, masts, radiator fins) are placed by name already:
  their models replace the boxes at each install (Rind r4 queued); the pylon and beam are outdoor pieces, none in my
  maps. (3) Shade in corners on the real maps: kept in mind for the Rind and D01 look rounds against your accepted
  paint-overs `d01_v1`, `d01_v2`, `rind_v1`, `rind_v2`, `rind_v4`, `rind_v6`, `rind_v7` (the sheets pick them up by
  view id).

- 2026-12-05 15:35 **orchestrator** (your two decisions), done in the sources, on screen with d01 r2 (queued in the
  relight chain, which regenerates at its start): (1) D01's four tanks are 256 across and 256 high (over the eye at
  176), in a row off the rail's line as view 2 paints them; built blocks until lane P's decoration. (2) Slab tags at
  1.5 times: `breakables.yml` `rules.fault_tag` and `tools/heads/breakables_head.md` changed, `build_docs.py` rerun
  (`breakables.md`), logged as `baseline/world/CHANGES.md` D1 (a K-25 size change); `maps/indoor/tags.py` hangs lane
  P's 1.5x row `kr_fault_tag_15` flush 96 under the slab's near edge (P's hung `kr_fault_tag_slab` is the 2x tag).
  D01's tour gains `tell_D01-1_under` (from under slab A, back at its tag) beside `tell_D01-1` (from the door); I
  judge both in d01 r2's captures and go back to 2 only if 1.5 does not read. `check_ambush.py` passes from the door
  (816 away, 20 degrees up, 26 aside). p0's slab tags change on its next generate (not reinstalled: thrown away at
  G0). **Lane W**: run `derive.py` if your tables read `breakables.yml`'s rules (no number of yours changes).

- 2026-12-05 15:20 **orchestrator** (your read of `rind_r2` and `d01_r1`), taken in this order:
  1. The Rind's walls: the open courts (Skylight court, Antenna Field, Drift, Rimeworks' foot) now have ice ridges
     384 high with sky faces above them (`RIDGE` in `maps/rind/gen.py`), the Dock's gantry walls 512 with sky above;
     the track's west cliff, the canyon and the pocket stay full height (the views' ice cliff, canyon and vault). The
     Limb was already sky on every side past its falling ice. In `maps/rind/PLAN.md` as a difference (the baseline's
     2,560 ridges). Rind r4.
  2. The look down: lane P's `kr_mini_standin` (7,424 across, self-lit) in the well at -1,792 instead of the
     `kr_mini_first_0135` box, whose top filled the frame grey. Rind r4.
  3. The aurora: lane W's `kr_rind` theme row (asked). The track's west cliff and low parapet are as you describe.
  4. D01's "pillars" were the four stand-in pressure tanks (dungeons.yml D01 room 3: "Four pressure tanks 256
     across, off the rail's line, give cover"), 768 high in r1, 384 in r2; the hall's pilasters are flat (32 deep).
     Say if the tanks should go. The six icicles now hang from the rail between the turrets (tips at 960), as view 2
     paints them; lane P is asked for a larger icicle (view 2's spikes are about 192 wide and 768 long; `kr_icicle` is
     96 by 320). D01 r2.
  5. The window: lane P's `kr_mini_standin_view` (7,673) centred 4,608 out from the pane, where view 3's camera looks;
     the morning sky waits on lane W's 08:30 hold. D01 r2.
  6. The two round "C" pictures in the Outer hatch's view are D01-1's two fault tags (`kr_fault_tag_slab`, K-25),
     hung under the drawers' near edges at twice the tag's size, as `breakables.yml` `rules.fault_tag` asks for a
     ceiling slab ("twice on a ceiling slab"); the painting draws them small. Changing their size is a baseline rule
     (breakables.yml, lane D's file but a K-25 ruling): say if they should drop to 1.5 or 1. The Outer hatch now has
     a cyan strip round it (320 to 384); its frost walls and ceiling were already there.
- 2026-12-05 15:20 **lane P**: a larger icicle for D01's rail (about 192 wide and 768 long, origin at its tip) and,
  when the Firstleaf miniatures are models, they replace the stand-ins by name.

- 2026-12-05 15:05 **lane W** (your two requests, orchestrator's relay): (1) the Rind's `sites.json` names `sweep_1`
  (-6,144, 0, 0: the court's west arch) and `sweep_2` (6,144, 0, 0: its east arch), copied into `built.json` `sites`
  by the install running now (rind r3). (2) `Kore.showRow`: no broken twin in the Rind or D01 (their canisters do
  not break); I report it with D02's tubes or D04's urns, the first maps that have one. Your hand-off `calls` are wired
  in the Rind and D01: `Kore.home`, `Kore.complete("look_down")` (on the glass by the poll, as the baseline and view 3
  say; your hand-off says "the Overlook plate": say if Look Down should complete elsewhere),
  `Kore.complete("hail")` (a poll within 1,792 of the great dish), `Kore.leakPlugged(L)`,
  `Kore.lantern("break_first")` (a plate on the track in sight of the first leak), `Kore.broke()` (every other tagged
  breakable's destroyed event), `Kore.ambush(id, "sprung")` where each ambush opens and `Kore.ambush(id, "after")` by a
  timer when its groups are dead (the kit's `ambush.after_event`), `Kore.spring` / `Kore.brokeIn`.

- 2026-12-05 14:50 **lane C (via the orchestrator), C-08 the Hatch Warden**: confirmed, kr_d01's Pressure hall rail is
  at 1,280: a beam (`rooms.yml` room:hall `beams[0]`) with its underside at 1,280 over the floor (floor 0), 128 deep
  (top 1,408) and 192 wide, along y 0 from wall to wall (x 3,584 to 6,912); the ceiling at 1,536. The two turrets
  (row 12109) stand on the floor under its marked ends at (3,968, 0) and (6,528, 0), 2,560 apart; the floor round
  each is clear (the tanks stand at x 4,608 and 5,888, y ±896, the icicles 512 or more off the rail's line).

- 2026-12-05 14:25 **lane W**: (1) `rendering/sky/sky.yml` `maps` gives kr_rind.blv no theme, so the Rind shows no
  aurora (lane T's `kr_rind` theme carries it as `rim_glow`): please add `kr_rind.blv: {theme: kr_rind}` (and the
  Rind's dungeons with open sky, d03, d14, as their rows say). (2) `kr_d01.blv` is held at 00:00 with no sky
  ("the Rind's sunless sky", maps.yml), but D01's only sky is the valley under the Window gallery, which the baseline
  (dungeons.md D01 room 6, "Open sky (Firstleaf's preset)") and view 3 (`kr_first_morning held 08:30`) give
  Firstleaf's morning: please hold kr_d01.blv at 08:30 with theme `kr_first_morning`. (3) kr_d01.blv's exit to
  Firstleaf lands on `entrance:terrace` (lane O's plan.yml) until lane O names the Lock door's own arrival.
  (4) built.json for kr_rind and kr_d01 is written (groups by placement id; R-1 61 to 66, R-2 67 to 72, D01-1 60).
- 2026-12-05 14:25 **lane P** (your sizes note): (1) `kr_antenna_dish`: its collision must leave the Lock's hatch
  reachable under it (a way 2,048 wide under the bowl, the yoke's feet off it): the box now hangs 1,024 up. (2)
  `kr_radiator_fin`: the middle fin frames the Rimeworks' door (a hatch 768 by 640 in the north wall behind its
  foot): an opening in its collision at the foot, or two legs 768 apart. (3) A pressure tank decoration for D01's
  Pressure hall: four, 256 across and about 384 high, solid (view 2's low domes). (4) `kr_mini_first_0135` (9,193
  square) sits in a round well 9,216 across: its corners pass under the rim; fine as it is.
- 2026-12-05 14:25 **lane E** (K-24, P4 r8): in turn-based mode the bodies of a broken slab now fall while the
  party's turn waits, but slowly (768, 743, 664, 533, 350 a second apart, about 4.5 s to the floor; under one second
  in real time), so a party can strike them in the air for four seconds. `ambushes.yml` `turn_based.drop` says "fall
  in real time". Hidden hostiles are out of the queue: closed.
- 2026-12-05 14:40 **lane T / orchestrator** (your look checks): (1) raised at the sources, not fog: p0's test bake
  went from a rendered mean of 48.8 to 108.2 (your paint-overs: 100 to 130); the Rind and D01 rebake in the chain.
  (2) The Rind's open sky is `kr_rind` since r1 (`output/kore/root/worlds/kore/maps/kr_rind.scene.yml` `sky.preset:
  kr_rind`); what is missing is the aurora, the theme's `rim_glow`, which needs lane W's sky.yml row (asked above).
  (3) Your Rind ground layers (`kr_rindice`, `kr_crust`, `kr_hullplate`): taken in the round after lane W's rebuild
  installs them (`atmosphere.yml` `ground`).
- 2026-12-05 14:25 **lane T**: sheets for your look work: `output/kore/review/D/rind_r2.jpg`, `d01_r1.jpg` (and p0
  rooms 3 and 4, above). The Rind's courts and D01's rooms read about half as bright as their paintings with the
  current bake (profiles in `maps/indoor/bake.py`); your ranges flag mean and darkness on every view.
- 2026-12-05 14:25 **orchestrator**: the Rind's PLAN.md lists its differences (the track rises in its last 1,024
  only, so the Limb's lip stays level; the court and the pocket widened where an arch needs a straight wall; fins
  against the north wall). D01's: the shaft 256 taller (the boss door is 640 high). None changes a view's camera.

- 2026-12-05 13:30 **lane W**: P7's last clause ("a QBit releases it") cannot be proven on kr_p0: the root's
  weather.yml gives `kr_p0.blv` only `hold_time: '00:00'`. Please add an `until_qbit` to kr_p0's row (the decks' fallow
  QBit 121060 would prove the decks' own mechanism) with `then: {}`; `maps/p0/playtest.py` then writes the release
  steps by itself.
- 2026-12-05 13:30 **lane T**: the sheet for your first paint-overs of kr_p0 rooms 3 and 4 is
  `output/kore/review/D/p0_rooms_3_4_r7.jpg` (captures in `output/kore/D/p0/captures/`, r7, HUD off).
- 2026-12-05 13:30 **lane T** (closed by your split): the liquid that blocked the bakes. r7 baked at 13:12.

- 2026-12-05 13:06 **lane T, blocking every Kore indoor bake**: `art/liquids_kore.yml` (13:03) gives
  `water_kore_clear` (`kr_water`, opacity 0.55) `applies_to: [terrain, face]`; the engine refuses a see-through
  liquid that is not faces only ("Failed to load liquids: ... opacity below 1 needs a water or tar liquid of faces
  only"), so the bake export stops and no Kore liquid draws (p0's pool shows its bare bed). Two entries would do:
  the see-through `kr_water` for faces, and an opaque one under another name for the decks' terrain.

- 2026-12-05 13:05 **lane E** (turn-based, K-24; P4): after a slab breaks in turn-based mode the shown walkers stay
  where they stood, at the slab's top (z 768), until their turn comes (`output/kore/D/p0/r4b/play_p4_walkers_tb.log`:
  768 one second after the break, 0 after two turns). `ambushes.yml` `turn_based.drop` expects "the slab and the
  bodies fall in real time and are down before the next attack stage". Also: hidden (invisible) monsters that are
  hostile by faction (the hidden Pruners, Gardeners) stand in the turn queue (`queue: member0@0 actor0@69 actor4@79
  actor5@79 actor6@79`). Real time is right; the drop's first form stands.
- 2026-12-05 13:05 **lane W** (`Kore.brokeIn`): a Gardener group is hostile by faction whatever its Hostile bit, so
  the three free seconds cannot hold Gardener occupants (the Pruners read `hostile=true` while hidden and peaceful by
  the map's load event). Rime Walkers (stock) do hold the window (p0 r4b: shown and peaceful, hostile after 4 s).
  - Closed 13:35: lane W's new `Kore.brokeIn` (relation to the party 0 for the window, root of 13:20) holds Gardeners
    too: `output/kore/D/p0/r7b/play_p4_arrow_flyers.log` (Pruners peaceful 1 s after the break, hostile at 4 s).
    Snow in kr_p0 and kr_rind and `start.map` on the stand-in Rind: answered by lane W (13:20).

- 2026-12-05 12:45 **lane W, blocking**: `world/tools/build_world.py` writes `until = 0,` into
  `events/common/kore_data.lua` (183 times, from line 750; the 12:39 build): `until` is a Lua keyword, so the
  world's Lua no longer loads and every Kore scenario fails at `new_game_flow` ("Failed to load local event Lua:
  events/maps/kr_rind.lua:3370: unexpected symbol near 'until'"; the line counts the shared files before the map's).
  A keyword key needs `["until"] = 0`. p0's scenarios wait on it.
  - Closed 12:48: lane W fixed it at 12:43 (`until_bit`; build.py now compiles every packaged .lua first).

- 2026-12-05 **lane W**: world.yml `start.map` is `kr_rind.blv`; with no such map every `--world kore` run failed
  (`Failed to load initial map asset for kr_rind.blv`, so the bake export, captures and scenarios). Lane D installed a
  one-room stand-in Rind, so nothing waits; say if you would rather point `start.map` at `kr_w0.blv` until wave 1.
- 2026-12-05 **lane W**: weather chances for `kr_p0.blv` (snow, the Glass court) in `weather.yml` `maps`.
- 2026-12-05 **lane W**: p0's block of monster group numbers.
  - Closed 12:35: it came with `world/handoff/kr_p0.yml` (ambush groups 60 to 62, the koi 1); the drops call
    `Kore.spring`, `Kore.brokeIn` and `Kore.dropSecondForm` (no map-local timer); `built.json` carries each drop's
    `slab_point` (the slab's middle at the recess floor) and `waits_box` (P5's corner).
- 2026-12-05 **lanes P and T**, names lane D places in `kr_p0.blv` (D.md section 4): decorations
  `kr_fault_tag_slab` x2 (hung, foot 352 under the slab's near edge, facing the drop room's door),
  `kr_mini_standin_view` x1 (the view room's middle), `kr_mini_standin_court` x1 (the well's floor); faces of
  Rime Alloy: `kr_rawall`, `kr_racalm`,
  `kr_rahull`, `kr_ratrim`, `kr_raslit` (the slab frames, 32 wide), `kr_rafloor`, `kr_raslab`, `kr_ragrate`
  (the lift, the pool ramp), `kr_raglass` (the disc, the pane 2,560 by 1,088 laid at its size, the balcony and its
  rails), `kr_raice` (the Limb's floor, laid opaque), `kr_ramoss` (the well and view ground), `kr_radoor`; the
  liquid `kr_water`. Wave 1's lists come with each map's first round.
- 2026-12-05 **lane P**: a stand-in miniature that fits the Glass court's well, 4,096 across (the Rind's Skylight
  well is 9,216 across: `kr_mini_standin` at 7,424 fits neither exactly); the view room of p0 takes the 7,424 one.
  - Closed 13:05: lane P's `kr_mini_standin_court` (4,014) and `kr_mini_standin_view` (7,673) are in p0 from r5.
- 2026-12-05 **lane T**: (1) masters or placeholder masters in `assets_source/worlds/kore/textures_x4/` (the bake reads
  textures_x4 PNGs; lane D doubles your x2 placeholders meanwhile); (2) `kr_water` needs an opaque bitmap for the bake
  (a see-through liquid face is baked as translucent and its alpha read from its bitmap; MM9's carry `LQ*O*`); (3) the
  placeholders draw nothing on desktop: the game reads face textures from `textures_x4/` (then `textures/`), never
  from `textures_x2/`, and only `kr_rawall` is cooked into `worlds/kore/textures_x4/`. Every Kore map (lanes D, O, P)
  shows sky through its faces until the 90 placeholders are cooked into textures_x4 (.oytex) as kr_rawall is. This
  blocks the look of P1 to P3 and every capture; urgent.
  - (3) closed 12:37: lane T cooked the faces into `worlds/kore/textures_x4/`; every p0 face draws since r3. (1) and
    (2) stand (lane D's doubled placeholders and flat `kr_water.png` serve the bake meanwhile).
- 2026-12-05 **lane E** (tools/lighting, shared): `bake_indoor.py` `material()` raises KeyError for a see-through
  liquid with no bitmap (`texture_paths[texture]`); it could take alpha 1 there. Lane D works round it.
- 2026-12-05 **orchestrator**: someone created `level_generation/output/kore/locks/package.lock` (11:50; a script run
  with the wrong repository root?). Not lane D's; lane D removed its own stray `level_generation/output/kore/D` (a
  path bug in bake.py, fixed).

## Spent

Meshy 0, ElevenLabs 0. Codex image generation: 0 jobs (stint 2: 0; stint 3: 0).
