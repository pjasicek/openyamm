# Lane D: indoor maps

Kore production, 2026-12-04, in line with `kore/PLAN.md` ("rule n" and "item n" are its sections 5 and 10).
Companion file with the long tables: [D_WORKLIST.md](D_WORKLIST.md).

## 1. Mission

You build every indoor map of Kore in Map Studio from generator scripts: the proof map `kr_p0.blv`, the arrival
map `kr_rind.blv` and the fourteen dungeons `kr_d01.blv` to `kr_d14.blv`. Each map goes from the baseline's YAML to
an installed, baked map that a scenario walks from its door to its boss, and that reads as its concept painting.
Rooms keep the baseline's sizes (K-9), everything that breaks carries the fault tag (K-25) and every ambush is fair
(K-14).

Two words. In the baseline files "lane W", "lane C" and "lane S" are the three design lanes; here they are the
**world, combat and systems baseline**, and a bare letter is a production lane of `PLAN.md` section 6. A **key** is a
map's short name: `p0`, `rind`, `d01` to `d14`. Paths are from the repository root; `kore/` is
`level_generation/projects/web_world2/kore/`, `hesper_hive/` is `level_generation/projects/hesper_hive/`.

## 2. Read first

1. `AGENTS.md` and `CLAUDE.md`; `kore/PLAN.md` sections 5, 7, 8 and 10; `kore/PLAN_FRAME.md`.
2. `kore/lanes/D_WORKLIST.md`, then your state file `kore/lanes/D_STATE.md` (on the first start, create it as
   section 9 says).
3. `kore/DECISIONS.md`: K-5, K-9, K-11 to K-14, K-19, K-24, K-25, K-27.
4. `kore/baseline/world/dungeons.md` (all of it) with `dungeons.yml`; `breakables.md` with `breakables.yml`;
   `SLICE_0.md`; `environment.yml`; `ENGINE_WORK.md` W-3, W-6, W-7, W-10, W-11, W-12; `CHANGES.md`.
5. `kore/baseline/combat/placement.yml` (`slice0`, `kr_rind`, each `kr_d*`), `AMBUSH_TABLE.md`, `ambushes.yml`,
   `bosses.md` (each "Room: as built"), `BODIES.md`. `kore/baseline/systems/BUILD_ORDER.md`.
6. `openyamm-studio/README.md` ("Commands", "A project", "Destructibles", "Translucent surfaces", "Ground for
   open-air maps"), and `output/kore/bin/oymap schema rooms` (also `objects`, `wiring`, `atmosphere`).
7. `devdocs/INDOOR_DESTRUCTIBLES.md`, `INDOOR_OPEN_SKY.md` (with "Swimming"), `INDOOR_TRANSLUCENT_FACES.md`,
   `INDOOR_BAKED_LIGHTING.md`, `INDOOR_ROTATING_MOVERS_AND_LADDERS.md`, `INDOOR_PULSING_LIGHTS.md`,
   `INDOOR_FOG.md`, `MIST.md`, `ANIMATED_DECORATIONS.md`, `devdocs/agents/GAME_RUNS.md`.
8. Hesper, which did this job: `hesper_hive/maps/common.py`, `kit.py`, `bake.py`, `plan_draw.py`; `maps/d09/`
   (`PLAN.md`, `plan.py`, `gen.py`), `maps/d13/playtest_gen.py`; lanes `KD.md`, `KD2.md`, `K3.md`, `K5.md`,
   `V-D1.md`, `V-D2.md`, `VD3.md`; `CALIBRATION.md`; `maps/LOOK_BACKLOG.md`.
9. `assets_dev/worlds/mm9/events/maps/verhoffinruins.lua` (the ambushes the user liked) and
   `level_generation/projects/xeen/d7/gen.py` (a Studio map open to the sky, larger than the Rind).

## 3. What you own, and what you never touch

You own `kore/maps/indoor/` (the kit and tools), one project folder a map (`kore/maps/p0`, `rind`, `d01` to
`d14`, but for lane P's `landmarks_p.py`), with its `built.json` and `ids.lock.yml`; what `build.py --maps`
installs for them (`assets_dev/worlds/kore/maps/kr_<key>.blv`, `.scene.yml`, `.studio.yml`, `.lighting`,
`.bake.json`, `.cinematics.yml`; `events/maps/kr_<key>.lua`); your work files in `output/kore/D/`, and
`kore/lanes/D_STATE.md`. Map events, hazard loops and ambush wiring are yours (item 5), in each map's
`wiring.yml`. In the baseline, `baseline/world/dungeons.yml` and the indoor entries of `breakables.yml` and
`environment.yml`: a room that cannot be built as drawn, or a proof's fallback, is changed there with its reason
in your state file; then run `baseline/world/tools/build_docs.py` and ask lane W to run `derive.py`.

You never touch: any other baseline file (ask its owner, rule 17); an installed map file by hand (change `gen.py`
and build again); `kore_*.lua`, monster rows, boss and actor scripts and world tables (lane W); C++ and Studio
sources (lane E); models, textures, skies (lanes P, C, T); the outdoor maps (lane O); Hesper's files (copy, never
edit); any engine data table.

## 4. What you get, and what others wait for

| From | You get | Until it lands |
| --- | --- | --- |
| E | The binaries in `output/kore/bin/` (rule 6); W-1 the held hour (first), W-10 `dormant` and W-12 (wave 0); W-7 `follows` on a water volume, W-6 spin and push on movers and E-3 (wave 2, ready for wave 3) | W-1 has no fallback: until it lands proof P7 waits and maps run on the clock. The others: the fallback written in `baseline/world/ENGINE_WORK.md`, listed map by map in the work list |
| W | The package `assets_dev/worlds/kore` and `build.py`; `world/NAMES.md` and `world/handoff/<stem>.yml`; map rows 9301 and 9311 to 9324 with the spawn slots of `placement.yml`, and 9305 for `kr_p0.blv`; your block of group numbers; monster rows; each open-sky map's held hour in `maps.yml` (item 15); `Kore.react` (by trigger key), `Kore.partyNear`, daily marks and hooks in `kore_*.lua`; QBit numbers | Rows: `rows.py` picks a stand-in and logs it. Lines: a status text |
| T | In wave 0, before `rind` (item 10): each tile set's `kr_*` texture names (ten characters at most, as BLV face names are) by role and each texture's tile module; sky presets; the Rind's ground materials; the paint-overs that are your look targets | Lane T's flat placeholders under the final names, so nothing is renamed later |
| P | Decoration rows by name: `kr_fault_tag`, every prop, the deck miniatures at 0.135, 1:4.5, 1:10 and 1:16 (K-33); `landmarks_p.py` where a map has structures | Built blocks listed in `kit.py` `STANDINS`; slice 0's stand-in miniature |
| C | Bodies on lane W's rows; slice 0's stand-in rows (`kr_standins`) | Lane C's stand-in bodies; you place rows, never models |
| O | Each deck's `built.json`: the arrival names of each dungeon's door | The playtest ends on the travel dialog |
| L | Music and ambience ids a map; line keys | Silence |

They wait for you: lanes W, C and O for `built.json` after every install (item 2, lane O's schema in
`O_INVENTORY.md` G: doors with their sizes, arrivals `entrance:from_<map>`, events and hooks, groups, named points
for boss scripts); lane W for installed maps, for its route scenario; lanes P and T for the list of names you place,
with sizes (your Requests); lane L for the events lines hang on; the orchestrator for proof results.

## 5. Work, wave by wave

Per map: [D_WORKLIST.md](D_WORKLIST.md) sections 1 and 2. A map is done when section 7 passes.

| Wave | Maps | Room entries, breakables, ambushes, secrets, pools | Needs first | While you wait | Result |
| --- | --- | --- | --- | --- | --- |
| 0 | The kit and tools (work list section 4). `p0`: six rooms, proofs P1 to P8 of `SLICE_0.md`, P4 to P6 also in turn-based mode | 6, 2 slabs, both forms of the drop, 0, 1 | Lane W's package; lane C's stand-in rows; lane P's stand-in miniature and tag; lane E's first binaries; W-1 | Write the kit. Every proof but P7 runs without W-1, at clock night | `kore/maps/p0/PROOFS.md`; switches in `kore/maps/indoor/proofs.yml`; gate G0 |
| 1 | `rind`, `d01`, `d02`, `d04` | 33, 71, 8, 1, 2 | G0; lane T's Rime Alloy and Glasshouse names | `p0`'s Drop room, Pool room, Shaft and View gallery are `d01`'s and `d04`'s rooms: reuse them | G1. `d01`'s drop and the Hatch Warden also pass in turn-based mode (K-24) |
| 2 | `d05`, `d06`, `d03` | 22, 47, 7, 1, 0 | Firstleaf's real miniature | `d03`'s impellers take their fallback until W-6 lands (lane E, wave 2) | G2 |
| 3 | `d08`, `d09`, `d10`, `d12` | 29, 85, 11, 2, 6 | W-7 before `d09`; W-6 for the sweep and the drum | Build `d10` first, which needs neither; switch `d03`'s impellers when W-6 lands | G3 |
| 4 | `d13`, `d14` | 17, 12, 5, 1, 0 | Both miniatures; W-6; lane W's ending | Geometry and fights first, the views and the ending last | G4 |
| 5 | Balance and co-op support, then `d07`, `d11` | 9, 19, 2, 1, 0 | Lane W's balance changes | Regenerate maps whose placement changed; fix what the solo and co-op passes report | G5 |

## 6. How

Tools marked "to write" do not exist: Hesper's are Hesper-only (work list section 4). `OYMAP` and `GAME` are lane
E's published `output/kore/bin/oymap` and `output/kore/bin/openyamm` (rule 6).

**From YAML to a played map.** One round, run by `kore/maps/indoor/cycle.py <key> <label>` (to write):

1. **Plan.** `baseline.py <key>` (to write) writes `plan.yml` and `plan.png` from `dungeons.yml` (boxes, floors,
   heights, openings), `breakables.yml` (breakables with their `tag`, vault boxes, slabs, pools) and
   `placement.yml` (groups a room, `ambush:` ids). You write `PLAN.md`: what you add (necks, piers, light sources)
   and any difference, with its reason. The baseline's opening sizes are clear sizes: frames go outside them.
2. **Generate.** `python3 kore/maps/<key>/gen.py` writes `rooms.yml`, `objects.yml`, `wiring.yml`,
   `atmosphere.yml`, `tour.yml` and, from `ids.lock.yml`, `playtest.yml`. Ambushes come from `ambush.py`, tags
   from `tags.py`, so each kind is built one way on every map.
3. **Validate and build.** `$OYMAP fmt <project>`; `$OYMAP validate <project> --assets assets_dev`;
   `tools/heavy.sh 8 $OYMAP build <project> --assets assets_dev --out output/kore/D/<key>/<label>/build`.
4. **Check the build** before installing: sizes, doors, reach, tags, ambushes and seams read the project and the
   build folder (section 7).
5. **Install** map and bake together (rule 11, item 1), the only way into the package: `flock
   output/kore/locks/kr_<key>.lock python3 kore/build.py --maps <key>`. One run builds, installs, checks the
   engine tables' hashes, runs `bake.py <key>` and last `built.py <key>` (`built.json`); agree with lane W in wave
   0 how it calls your tools.
6. **Bake.** `bake.py <key>` (to write; run by that install) runs `tools/heavy.sh 16 blender --background
   --factory-startup --python-exit-code 1 --python tools/lighting/bake_indoor.py -- --profile <profile> --output
   <folder> --assets assets_dev --game-binary $GAME`, then writes `.lighting` and `.bake.json` by temporary file
   and rename. The bake charts no sky face, so a view room is cheap; proof P2 records what one costs.
7. **Capture**, which is also rule 11's windowed load: `tools/heavy.sh 6 ./tools/run_game.sh --isolated
   kore-d-<key>-<label> --binary $GAME --world mm6 --map kr_<key>.blv --set debug.screenshot_tour_path=<absolute
   tour.yml>` (`tools/RUN_GAME.md`; Hesper's wrapper is `hesper_hive/tools/capture_calibration.py`), the first
   shot with `commands: ["render hud off"]`. The tour starts with the map's intended views, the shots of
   `views/tours/<key>.tour.yml` copied unchanged (K-34). `sheet.py` puts each of them beside its painting
   (`views/raw/<id>.png`, index `views/README.md`) and lane T's paint-over.
8. **Play**, with Kore mounted (rule 9): `tools/heavy.sh 6 $GAME --user-data <new absolute folder>
   --headless-run-scenario <absolute playtest.yml>`.
9. **Record** the round in `kore/maps/<key>/NOTES.md` and the state file.

Look rounds follow Hesper's loop: block out, capture, a Codex paint-over that keeps the geometry on two or three
key rooms (`level_generation/creatures/claude_shared/codex_slot.sh codex exec ...`), build to it, compare.

**Built one way on every map** (`breakables.md` "K-14", `ambushes.yml` `kinds`):

- A ceiling drop is a recess (`ceiling_levels`) closed by a hanging platform (`base`), a destructible `of` it, and
  a `hidden` group on it. A burst is a door leaf with no event in an opening to a sealed vault, a destructible
  `of` the door. Cells are bars or doors in front of a `dormant` group. `proofs.yml` picks the drop's form (K-19).
  Each ambush's event calls `Kore.react` with its own trigger key (item 5).
- Hazards, plates and polls ask `Kore.partyNear`; a map's Lua never calls `evt.GetPartyPosition` (item 7, K-30).
- Water to dive in is an `objects.yml` `water` volume; a swimmer is placed with `above_floor`; every rim is at
  most 48 over the water, or there is a ramp.
- Monsters: the groups of `placement.yml` by room, numbered inside lane W's block, at places you choose.
  `three_way` groups stand 1,000 to 2,000 apart, farther from the door than from each other; a room listed with no
  group stays empty.
- Light has a source in the room (a lamp, glass, a glowing liquid as a bake emitter). The tag's lamp must be the
  model's own glow, not a map light: `d10` has 38 tagged breakables.

**Standing in.** Everything missing has a named stand-in that a later round swaps by name: placeholder textures
(lane T's names), built blocks for props (`STANDINS`, each a `TODO(P)`), stand-in rows (`rows.py`), the slice 0
miniature, the engine fallbacks; each is a row of "Stand-ins" in the state file (rule 14).

**Two workers.** A second worker counts as a heavy lane and starts only on a free heavy slot (plan section 6).
A worker writes its name, the date and the round's label into a map's row of Claims before touching
`kore/maps/<key>/`; one map has one owner until its row says done. The work list's "Worker" column is the split.
D1 owns `kore/maps/indoor/`; D2 asks for kit changes in Requests. A kit change is opt-in with the old behaviour as
default, and D1 writes "kit stable since <time>" in the state file: nobody regenerates on a kit that is moving
(rule 11). Each worker runs one heavy job at a time.

**Lessons from Hesper** are work list section 6, one row a lesson with the rule it gives: read it before your
first round. The ones that cost most: the sheet beside the painting in a map's first round; whole tiles on the
wall grid from the first generator; room `ambient` is darkness (higher is darker); unseen walls and a jump test on
every parapet (H-113).

## 7. Checks before you say done

Work list section 5 has each check's tool and pass line. A map is done when, on one build, all of these hold and
`NOTES.md` links the logs:

1. **Sizes**, measured on the built map: `check_sizes.py` against `dungeons.yml` `rules`.
2. **Doors**: every opening passes the dungeon's `roamer.needs`, and `body_fit.py` walks every moving monster to
   the party's start.
3. `$OYMAP audit <project> --assets assets_dev --reach` and `$OYMAP solve`: every room reached, nothing in a
   doorway. No trap floors, no actor in a prop.
4. **Tags**: `check_tags.py` counts equal `breakables.yml`.
5. **Ambush fairness**: `check_ambush.py`, a `tell_<id>` shot from the door for each, and the way back walked in
   the playtest.
6. **Seams** FAIL 0; texture share within the rule.
7. **A played run** passes: every ambush sprung (one by breaking in first), every secret, pool and lever, a jump
   test on every parapet, the exit landing on its neighbour. In turn-based mode too where K-24 asks.
8. **The look**: the sheet (painting, paint-over, capture) is judged by you and then by the orchestrator.
9. **The bake** came with its map from one `build.py --maps` run, and `tools/lighting/stale_bakes.py --assets
   assets_dev --check` lists no `kr_*` indoor map.

## 8. Budget and logging

No Meshy and no ElevenLabs credits and no row in `SPENDING.md`: a prop or sound you lack is a Request to lane P
or L. Codex image generation for paint-overs, through `codex_slot.sh`. Logs, builds, bakes and captures go to
`output/kore/D/<key>/<label>/`, review sheets to `output/kore/review/D/`; what a later worker needs to know goes
into the repository (`NOTES.md`, the state file).

## 9. Your state file

`kore/lanes/D_STATE.md`, in rule 20's shape and written after every step, with: **State** one line a worker (map,
round label, step); **Claims** (key, worker, since, round, status: plan, built, baked, played, look, done);
**Done** a map a row, linking its sheet, playtest log and `NOTES.md`; **In flight** with exact PIDs and logs;
**Stand-ins** with the lane that ends each; **Requests** dated, closed by a line under them.
