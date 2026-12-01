# A player's pins, 2026-11-27 13:25 to 2026-11-28 20:19 (the last archive: D7 and the late dungeons)

The same player as [PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md) sent a sixth archive
(`pins_inbox_yamm_5.7z`, **49 pins, all new**; the user: "last pins for xeen"): D1 2, D5 1, D6 3, D7 15, DD-04 2,
DD-16 2, DD-17 4, DD-24 1, FD-01 1, FD-02 1, FD-03 1, FD-04 3, P1 1, P3 1, X1 1, X7 2, XD-17 4, XD-19 2, XD-23 2.
The player finished the game with these: one character, Gryz, level 121 to 163, solo under MAW (the HUD shows MAW's
"Cleared n / m" counter, so a monster nobody can reach keeps a map from being cleared).

**Versions.** Every pin was made on 3.5 (tagged 2026-11-26 23:12). 3.6 (2026-11-29 12:22) carries the fifth
archive's round and its follow-up: every outdoor map and 59 dungeons rebuilt, door leaves inside their frames,
`check_faces` at 0 open, covered contact faces no longer built (D-213), D-208 and D-209 (walkers go round fixtures and
decorations). **Every agent first captures each pin's pose on the current `assets_dev` maps** and says which pins they
already fix (the z-fighting pins and FD-02's brightness are the likely ones).

- Pins are filed in the map projects: `devdocs/xeen/briefs/<map>/L4/review/pins.yml`, ids below. Use
  `oymap pins list|claim|tour|resolve` (openyamm-studio/README.md, "Pins from the game"), binary
  `openyamm-studio/build-xeen/oymap`.
- Pictures: `output/xeen_fb/p10_20261130/original/<stamp>-xeen_<map>.png` (with the pin YAMLs), contact sheets
  `output/xeen_fb/p10_20261130/small/sheet_NN.jpg` (six pins each, labelled), one line per pin in
  `output/xeen_fb/p10_20261130/pins.txt`, and `<project>/.oymap/pins/pictures/`.

**The rule (the user's, 2026-11-21):** every family is fixed at its source (generator, shared kit, engine, common Lua,
data), then on **every** site of its kind in the Xeen world, with a check that keeps it fixed. The pinned spot is only
the example. See [briefs/FEEDBACK_FIX_RULES.md](../briefs/FEEDBACK_FIX_RULES.md) (its paths to
`USER_FEEDBACK_20261121.md` mean this file for this round) and the rules below.

## The pins, grouped into families

Poses are `position [x, y, z]`, `yaw` radians, `pitch` degrees, from the pin files. "TB" means the picture shows the
turn-based bar.

| F | Family | Pin(s), map, pose, what the picture shows | Agent |
| --- | --- | --- | --- |
| F87 | **Monsters nobody can reach, monsters that cannot reach** | D7 p4 [28014.2, -10876.2, 938.2] yaw 3.975 pitch -39.3, p5 [28035.6, -13273.8, 850.5] yaw 4.208 pitch -88.7, p7 [-20706.0, -18225.7, 776.0] yaw 3.266 pitch -57.4, p9 [-21062.7, 18206.8, 1263.1] yaw 3.211 pitch -78.1, p11 [24548.6, 18376.8, 1286.2] yaw 3.200 pitch -77.3, p12 [25084.7, 18486.3, 1288.0] yaw 5.165 pitch -45.6, all "the golem is not reachable": a golem as a speck in the sky beside or far below a Skyroad. D7 p2 "not reachable" [8039.2, 3840.4, 1408.0] yaw 2.744 pitch -64.3: winged creatures far below the road. D7 p10 "dragons are not reachable" [-6109.5, 18104.3, 1288.0] yaw 5.468 pitch -20.0: dragons flying in the star void under the road. DD-24 p1 "they cannot attack me" [2458.0, 4452.7, 823.3] yaw 3.095 pitch 4.0: a Giant standing in a rock corridor too narrow for it, the party burning it from outside (F75's `check_monster_fit` gate should have caught it) | dungeon; decider (the flyers, D-217) |
| F88 | **Z-fighting and seeing through** | DD-04 p1 [-108.4, 2032.1, 0.0] yaw 1.199 pitch 30.9 (TB): a cave ceiling against its walls. D7 p6 [6655.4, -19290.4, 768.0] yaw 5.666 pitch -41.1 and p13 [29257.6, 4615.9, 1152.0] yaw 5.223 pitch -35.9: the underside of a "Merchant of the Elements" ship where its gangplank meets the hull. D7 p8 [-27537.2, -19300.1, 768.0] yaw 5.430 pitch -25.2: a dark floor slab on the cloud beside a plank wall. D6 p8 [-6154.7, 6021.0, 2305.0] yaw 1.143 pitch -5.6: "The ruin of Castle Alamar", riveted plate walls and a black floor area. FD-01 p1 "you can see through" [-1262.9, 3878.4, 8.0] yaw 0.171 pitch -0.5 (TB): the whole view is flat sand-coloured sky, the party looks through a wall | dungeon; outdoor (D6 p8) |
| F89 | **Stuck, invisible walls, places the party should not reach** | DD-17 p2 "you get stuck here" [1997.6, -299.0, 640.0] yaw 1.437 pitch 11.9: a corner of a teal plate room with a small crate. DD-17 p3 [627.0, 1723.0, 1216.1] yaw 3.822 pitch -40.6: the "Hatched plate", a floor hatch with hazard stripes and a step. FD-03 p1 "i am stuck here" [555.0, -1545.6, 2249.3] yaw 1.250 pitch -78.2: a crevice between rock and timber. P1 p1 [-3314.8, 161.5, -40.0] yaw 1.502 pitch -38.7: a rock edge above the lava. P3 p1 "stuck" [-2575.6, -698.8, -1024.0] yaw 5.434 pitch -11.5: between a leaning timber and rock. FD-04 p3 "there seems to be an invisibile wall" [128.3, 9284.4, -2560.0] yaw 1.750 pitch -3.9 (TB): a doorway into the teal machine room. XD-17 p4 "maybe block, that you can't come up here" [5733.8, 6645.7, 3264.0] yaw 4.971 pitch -31.0: the party high on Shangri-La's rim wall, the village far below | dungeon; decider (XD-17 p4, D-218) |
| F90 | **Arrivals** | D1 p8 "when you leave Ellingers Tower you spawn inside the jail" [2560.0, 9216.0, 1153.0] yaw 2.727 pitch -12.5: the party inside a building shell (black floor, the walls seen from inside). D7 p14 [27228.9, -17562.1, 768.0] yaw 5.545 and p15 [27403.0, 17768.0, 1280.0] yaw 0.733, both "the exit from earth dungeon is too close to the border": the arrival points from the planes at the south-east and north-east corners, a few steps from the cloud's edge | outdoor (D1); dungeon (D7) |
| F91 | **Floating, gaps, things out of place** | D5 p4 "door is missing ground" [11442.9, 10116.3, 2689.0] yaw 1.753: a timber gate between skull pillars, its sill above the red earth. D7 p1 "is this floating intended?" [11240.0, 3196.9, 1408.0] yaw 3.566: the gold-patterned pyramid and a green door slab above the cloud floor. D7 p3 "maybe put this more to the left" [15102.4, -4326.6, 896.0] yaw 2.352: a blank sign board standing in front of the market stalls. XD-19 p2 "why is the lighter standing there?" [3873.2, -1733.3, 1280.0] yaw 3.149: a standing brazier in the middle of a doorway. XD-17 p3 "there is weed in the well" [178.1, 246.4, 0.0] yaw 4.080 pitch -17.4: reeds growing out of the water of the six-sided well. DD-17 p1 "clipping and change texture appropriate for the scene" [-1375.3, 2722.3, 1280.0] yaw 1.867 pitch -20.9: a wooden chest sunk into a riveted block whose end carries a pale maze picture. XD-17 p1 [-1015.4, 3381.3, 256.0] yaw 4.114 and p2 [-723.2, 3238.7, 256.0] yaw 5.411 "the roofs look strange": Shangri-La's houses with pale pyramid roofs and wall textures on roofs. D6 p7 "make it a bit bigger" [-9296.0, -16044.8, 2684.6] yaw 4.840 pitch -7.0: a mine mouth, a small black trapezoid in the rubble between two posts. D6 p6 "the mirage looks strange" [1796.1, 9305.2, 1729.1] yaw 2.219: a grey translucent castle of plain blocks beyond the lava | outdoor (D5, D6); dungeon (D7, XD-17, XD-19, DD-17); decider (D6 p6 D-216, D6 p7 D-219) |
| F92 | **Clicks, chests and quest objects** | DD-04 p2 "it says the chair is empty, but i cannot loot the chest" [50.5, 5343.1, 2.0] yaw 1.604 pitch -17.7: "The throne of chairs is empty. The royal treasury stands beside it." and a chest beside the plank throne that does not open. DD-16 p2 "make it clickable" [-451.0, -1911.6, -384.0] yaw 1.284: a console whose text ("Somewhere aft, machines wake. ...") comes without a click. FD-04 p2 "after destroying, i got telport out, also make it clickable" [1478.7, 6465.0, -1792.0] yaw 1.090 (TB): a bare room after something was destroyed. D1 p9 "ruby is missing" [-16243.4, 19701.3, 1601.0] yaw 1.660: "Linus's Ruby Works", a barn with a double door. DD-16 p1 "maybe change the skin of the chest to a more futuristic look" [923.3, 94.1, 0.0] yaw 0.606 pitch -34.9: a wooden chest in Corak's Pod | dungeon; engine/data (D1 p9); decider (DD-16 p1, D-215) |
| F93 | **Monsters: the wrong body, respawn, self-damage** | FD-04 p1 "he was exchanged with a lizard" [-1105.2, -874.2, 0.0] yaw 1.018 pitch -48.1: a small green lizard (hover text "lizard") on the Dragon Tower's floor, the combat log full of hits on "Dragon". XD-23 p2 "if you reset this dungeon, no monsters respawn" [1304.4, -5833.5, -1047.9] yaw 2.867: the Troll Warren empty, "Cleared 0 / 0". XD-23 p3 "the higher the dungen, the selfharm gets from eg Firball" [0.0, -256.0, 0.0] yaw 4.841: (solo under MAW) the party's own area spells seem to hurt it more on higher maps | engine/data; decider after the facts (XD-23 p3) |
| F94 | **Cinematics show the held weapon** | DD-17 p4 "remove in this cutscene your staff maybe" [-2871.4, -3934.1, 1280.0] yaw 3.246 and XD-19 p3 "remove the weapon in the cutscene" [-71.2, 3623.0, 1984.0] yaw 1.214: the first-person staff stays on screen during a cinematic (letterbox and subtitle) | engine (shared: every world) |
| F95 | **Weather and brightness** | X7 p8 "rain in a vulcano?" [-9683.4, 15317.4, 1699.8] yaw 3.741 (TB): rain over Mount Firestone's lava lake. FD-02 p1 "the dungeon is so bright" [-256.0, 0.0, 0.0] yaw 3.100 pitch -18.0 (TB): the Southern Sphinx's entrance hall blown out to plain yellow | decider (X7, D-220), then outdoor; dungeon (FD-02) |
| F96 | **The Reflectors** | X1 p32 "maybe plave a fountain here" [19375.8, -16811.9, 1025.0] yaw 1.344: the "Water Reflector", a plain stone obelisk on the meadow. X7 p9 "maybe place a fire fountain here" [19084.3, 18863.3, 2913.0] yaw 1.742: the "Fire Reflector", the same obelisk on the ash | decider (D-214), then outdoor (all four Reflectors) |

Agents (the open-air BLV maps D7, P1, P3 and XD-17 are lanes A5/A6's and go with the **outdoor** agent, whatever the
Agent column above says):
- **outdoor** (`xeen-fb8-outdoor`, for A5/A6): D1 p8, D5 p4, D6 p6–p8, X1 p32, X7 p8/p9, D7 p1–p15, P1 p1, P3 p1,
  XD-17 p1–p4; 29 pins;
- **dungeon** (`xeen-fb8-dungeon`, for A7/A8): DD-04 p1/p2, DD-16 p1/p2, DD-17 p1–p3, DD-24 p1, FD-01 p1, FD-02 p1,
  FD-03 p1, FD-04 p2/p3, XD-19 p2; 14 pins;
- **engine and data** (`xeen-fb8-engine`, for A1/A2/A3, the only C++ builder): DD-17 p4, XD-19 p3, FD-04 p1,
  XD-23 p2/p3, D1 p9; 6 pins; first it rebuilds `build-xeen` from HEAD;
- **decider** D-214 to D-220 ([DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md)).

**Held for the decider** (work on them only after the orchestrator relays the answer): X1 p32 and X7 p9 (D-214),
DD-16 p1 (D-215), D6 p6 (D-216), D7 p2 and p10 (D-217; the golems are not held), XD-17 p4 (D-218), D6 p7 (D-219),
X7 p8 (D-220), XD-23 p3 (after the engine agent's facts).

## Rules for every agent of this round

- Read AGENTS.md, [AGENT_GUIDE.md](../AGENT_GUIDE.md) (§5.1 "Change a map" is the map workflow: generator → regen →
  build → private hard-link root → checks → playtests → own screenshots → install into `assets_dev` → bake straight
  after; §5.2 "Fix a fault the user reported"), [level_generation/projects/xeen/README.md](../../../level_generation/projects/xeen/README.md)
  (per-map regenerate commands), [briefs/FEEDBACK_FIX_RULES.md](../briefs/FEEDBACK_FIX_RULES.md),
  [lanes/README.md](../lanes/README.md) and this file. The previous round's Results in
  [PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md) show the tools and checks that exist already.
- **Binaries.** `build-xeen/game/openyamm` (2026-11-27 10:49) and `openyamm-studio/build-xeen/oymap` (11-27 11:45)
  are older than HEAD (3.6 and later engine and Map Studio commits). The engine agent rebuilds both from HEAD first and
  writes `output/xeen_fb/p10_engine/GAME_RELEASED` and `output/xeen_fb/p10_engine/OYMAP_RELEASED` (each holds the
  binary's time). Until `GAME_RELEASED` exists, capture with `build/game/openyamm` (HEAD, built 2026-11-30 08:48;
  `--binary` for `tools/run_game.sh`, never build it). **No map is built or installed before `OYMAP_RELEASED`
  exists** (wait with a background `until [ -e ... ]; do sleep 20; done`). Maps change at their rebuild beyond
  your fix (the studio's commits since 11-27: actors step aside from solids, spawn rings out of solids, face types):
  check each rebuilt map's playtests and look at it.
- **First** capture every pin of yours on the current build at its pose (render hud off) and say which ones the
  current maps already fix; resolve those with the after picture (`oymap pins resolve`).
- **Fix at the source, then every site of its kind, with a check** (generators, kits and shared tools, never only an
  installed file; generated tables and Lua are never edited by hand: `tools/xeen/build_world.py --only <module>`).
  Add the check to `tools/xeen/regressions.sh` when it is a gate.
- Design questions that are not obvious: take the option cheaper to undo, say so, and list it under DECIDE; never ask
  the user. Pins held for a decider: work on them only after the orchestrator relays the answer.
- **Never** `git add/commit/stash/reset/restore --staged`. Never edit `world.yml`, `source/maps.yml` or DECISIONS.md
  (the orchestrator's). Never kill a PID you have not just checked with `ps -o pid,ppid,cmd -p <pid>`; never a parent.
- Locks: a map's `flock output/xeen_locks/xeen_<stem>.lock`; bakes `flock output/xeen_locks/bake.lock`; C++ builds
  `output/xeen_locks/cpp_build.lock` (only the engine agent builds C++; everyone else uses the released binaries; Map
  Studio and engine changes go to the engine agent as a REQUEST with an exact spec, through the orchestrator). Heavy
  jobs through `tools/heavy.sh <cap>` (game run or scenario 6, oymap build 8, bake 16, C++ build 24 with -j16). Game
  runs headless with `SDL_AUDIODRIVER=dummy OPENYAMM_START_MINIMIZED=1`, your own `--user-data` under
  `output/xeen_fb/p10_<you>/`. Scratch in `output/xeen_fb/p10_<you>/`, never /tmp. The disk has 130 GB free: hard-link
  roots (`cp -al`), delete your own scratch roots when done (`ls` first, literal paths).
- Other sessions (Hesper, MM9, MAW) share the PC and the checkout. Do not build `build/` or Vulkan. Shared files
  (`tools/xeen/regressions.sh`, `check_*.py`): small targeted edits, re-read just before editing.
- A new outdoor bake of a map that has `<map>.lamps` beside it needs its lamps renewed
  (`tools/lighting/baked_outdoors/README.md`, "Lamps"); no Xeen map has them today.
- End checks before you report: `python3 tools/lighting/stale_bakes.py --check` 0 for your maps,
  `python3 tools/xeen/build_world.py --check` 0, your maps' playtests and `oymap audit --world xeen` 0 errors on them,
  the `tools/xeen/regressions.sh` gates you touched.
- Look at your own screenshots of every visible change (render hud off) before calling it done.
- Report in your own section under "Results" below (cause, fix at the source, sites found/fixed/left, the check,
  pins resolved, before/after picture paths, anything left), then reply to the orchestrator:
  DONE / STATE / SITES / REQUESTS / DECIDE / NEXT. If your context runs long, stop at a clean checkpoint (no map
  half-installed) and say exactly where.

## Results

### Round summary (orchestrator, 2026-11-30 ~16:45)

**46 of the 49 pins are resolved** with after pictures. Three are answered and left open because they did not
reproduce on the current maps and game: DD-17 p2 and p3 (stuck in the lift core and at a trapdoor plate) and FD-04 p3
(an invisible wall in a doorway); each needs the player's save at the spot.

**Decisions.** D-214 to D-220 (one decider), D-221 (DD-24's refuge), D-222 to D-224 (the party's own blast, MAW's
reset of story-empty dungeons, FD-04's lizard); rows in DECISIONS.md, answers in `D214_D220_DECISION.md`,
`D221_DECISION.md`, `D222_D224_DECISION.md`.

**Binaries** (`build-xeen/`, all from HEAD of 2026-11-30): game release 4 and oymap 16:18:59 (unit 3314/3314,
studio 571/571). Behaviour changes for every world:
- the first-person arms are hidden during cinematics;
- quest gifts given by item id arrive identified;
- the view follows a lift ridden in turn-based mode;
- a party's own area spell no longer borrows a map monster's identity (special attack, boss affixes, Pain
  Reflection, log name; standard damage numbers unchanged). Under MAW it is the caster's dice, falling off to 0 at
  512, the same on every map (DEVIATIONS 175);
- MAW offers no reset of a dungeon the story leaves empty and says why (DEVIATIONS 209);
- leashed flyers keep to their height band and return to their post (no MM6-MM9 monster is leashed);
- co-op ProtocolVersion 25 (98/98 with and without a slow line).

Map Studio changes alter maps at their next build (door feet, arrival-in-shell warnings, gables folded along the
ridge, no meadow under solid or liquid tops).

**Rebuilt, installed and baked this round:**
- outdoor: D1, D4, D5, D6, X1, X2, X4, X5, X6, X7;
- open-air: D7, P1, P2, P3, P4, X8, X9, XD-17;
- dungeons: DD-02, DD-04, DD-15, DD-16, DD-17, DD-22, FD-01, FD-02, FD-03, FD-04, XD-02, XD-03, XD-07, XD-11, XD-19;
  XD-15 re-baked.

New: the four Reflectors' column (kit `reflector()`), MM6's Ancient chest on machine maps, giants that throw rocks.

**New gates in `tools/xeen/regressions.sh`:** check_open_air, check_model_faces, check_arrivals_outdoor, check_slopes,
check_reflectors, check_slots, check_doorway_clear, check_chest_kinds, check_bake_glare, check_chest_refusals,
`lift.toggle_text` and two more wiring rules, check_monster_fit's refuges, `staged.shade` in check_faces,
door_check's mouths, gen_maps' weather rules, xeen_balance --check, build_world --check, the flyer playtests with
their judge, and nine new scenarios. Whole run on release 4: **121 PASS, 0 FAIL**.

**Tests:**
- on the final maps and release 4: main story 52/52 normal and 52/52 `--reload`, promotions 41/41 both, side quests
  71/71 normal ("Final story runs" below; three test steps updated: q-d28's status line, segment 45's walk, segment
  85's clear against X5's Giant in `--reload`);
- stale bakes 0, build_world --check 0.

**Open after the round:**
- The three unreproduced pins above.
- DD-08's wall-stair heads end 2 short of the drill-hall doorway (the path map does not cross; players step over).
- P1: 14 scree tops 65-74 over the lava are walkable and unflagged.
- Engine, for a later round:
  - a leashed ranged monster flips between standing and chasing at its leash edge;
  - RQ-2 (scenario runner `max_z`);
  - RQ-4 (outdoor bake: faces an event hides shade the ground);
  - RQ-5 (bodies under steep floor faces; D-240, 2026-12-01: an MM6-MM8 survey only, an engine change only if
    MM6-MM8 parties get stuck at such sites; not owed for Xeen, whose feet are the standing rule);
  - the DD-24 slope stall;
  - `maw_solo_multishot_carnage_no_flinch` step 17 (fails on the round's first game too).
- New English text needs `tools/l10n.py extract` and `update` at the release: the reset line, the lift and mover
  lines, FD-04's lines, the shrine question, DD-04's treasury lines, "An explosion".

(Each agent's own section follows.)

### Engine and data: the binaries at HEAD, F94, F93, D1 p9, the FD-01 lift, D-214 rows, D-220, D-221 rows (agent xeen-fb8-engine with sub-agents -selfharm and -ruby, 2026-11-30; for A1, A2, A3, S, MX)

Scratch `output/xeen_fb/p10_engine/`. Two releases, both built under `cpp_build.lock` through `tools/heavy.sh 24`,
`-j16`, privately linked and tested before the copy-and-rename (`pipeline1.sh`, `pipeline2.sh`, `pipeline3.sh`,
`release2.sh`).

**Release 1, the binaries at HEAD (e5d1cd00ce).** oymap **13:36:56** (`OYMAP_RELEASED`; the 11-27 11:45 one kept
as `oymap.prev_p10`), studio tests **565/565**. Game **13:45:41** (`GAME_RELEASED`; the 11-27 10:49 one kept as
`openyamm.prev_p10`), unit tests **3308/3308**, the runtime tests rebuilt. `tools/xeen/regressions.sh` on these
binaries (13:50-13:57): **90 PASS, 3 FAIL**, none from HEAD's code:
- `check_monster_fit.py` (60 `fit.stuck` on DD-24) and `town_fit_check` (9 `doors.no_ground` / `doorways.foot_gap`
  on D5, D6): the map agents' new rules of this round on maps they had not rebuilt yet;
- `outdoor_actor_d2_mushrooms.yml` failed once (the orc 473 from the party at 30 s, limit 400) and passed 5 of 5
  reruns on the same binary: a flaky limit, as fb7-engine found for `goblins_mixed_close_in`.
The old binaries cannot serve as a fallback on today's `assets_dev`: `openyamm.prev_p10` answers "could not load
headless gameplay data" (the tables moved on with 3.6 and Hesper).

*Map Studio changes since the last oymap (sources edited after 11-27 11:27) that alter a Xeen map at its next build:*
- **Outdoor maps**: placed monsters and spawn points that stand in a solid (a decoration's collision model or
  cylinder, a structure's upright face) step aside to the nearest free place, rings of 48 out to 1,152, each with a
  warning; none free is an issue (0f4a6c6cea, `OutdoorBuild.cpp`; a walker's body is 40 wide, a flyer its own
  radius). Actor and spawn positions can move.
- **Indoor maps**: a face's type (floor, wall, ceiling) comes from Newell's normal over every corner
  (c5ecad9bde, `core/compile/IndoorSourceGeometryCompiler.cpp`): a level face whose first three corners lie on one
  line was typed a wall the party could not walk onto and is a floor now.
- No effect on Xeen: a world's own liquids file (Xeen has none), a destructible's `title` / `description` / `wards`
  (none of Xeen's 79 destructibles has them), `evt.AddMonsterLoot`.

**Release 2, this round's game changes: game 14:20:33** (the release-1 game kept as `openyamm.prev_p10r2`;
oymap unchanged). Unit tests **3310/3310**, runtime tests (dimensional travel, town portal, the new arms case)
pass, `regressions.sh` on the private binary: **99 PASS, 4 FAIL** of 103 (14:11-14:22): every one of the 64 scenarios
passes (the five new ones and the mushroom one among them); the four failures are again the map agents' gates on maps
in work (`check_monster_fit.py`: DD-24's two mouths until D-221's `REFUGES` lands; `door_check`: D-219's new
`mouths.*` rules on X7; `town_fit_check`: 2 left; `check_faces`: `staged.shade` on X5 and X7). Each new doctest failed on the old behaviour first
(`logs/pipeline2_before.log`).

**F94, DD-17 p4 and XD-19 p3: the held weapon in a cinematic (shared, every world).**
- Cause: `GameApplication::renderFirstPersonViewModel` drew the solo arms whenever the solo HUD was on; a cinematic
  that takes the view replaces the HUD (`GameSession::renderGameplayUi`) but nothing told the arms.
- Fix: `GameplayScreenRuntime::firstPersonArmsShown()` (the solo HUD, and no cinematic drawing the frame from its
  own camera) decides; the arms start afresh when the cinematic ends (`FirstPersonViewModel::resume`: the party may
  stand elsewhere, a swing still waiting lands). An ambient cinematic keeps the view, the HUD and the arms.
- Nothing else of the solo HUD stayed on screen: bars, subtitle and the arms only (health bars and floating text were
  already held back).
- Test: doctest "a cinematic that takes the view draws no first-person arms; an ambient one keeps them"
  (`tests/GameplayUiRuntimeTests.cpp`, runtime tests). Pictures (`[debug] solo_hud`, `cinematic play`): before
  `shots/dd17_p4_before/01-cinematic.png`, `shots/xd19_p3_before/01-cinematic.png` (the staff across the picture, as
  the pins); after `shots/dd17_p4_after/01-cinematic.png`, `shots/xd19_p3_after/01-cinematic.png`; the arms back
  after it `shots/dd17_p4_after/03-after.png`. `MM9_CUTSCENES.md` section 4 says so.
- MM6-MM9: a solo run's cinematics (MM9's, Hesper's) lose the arms too; party games unchanged.

**F93 XD-23 p2: "if you reset this dungeon, no monsters respawn" (MAW).**
- Cause: MAW's reset at a cleared dungeon's entrance refills the map; the Troll Warren's own load event
  (`evt:stage_burnt`, with `q-c15.lair_burnt` 112301) then hides every troll group again, as it must after any refill
  (D-25 Q5: the burnt warren stays empty). Hidden monsters count for nothing: "Cleared 0 / 0", complete at once, and
  the offer returns with +20 more levels. MAW itself does the same on any map whose script hides its monsters by a
  quest bit. Reproduced: `shots/xd23/p2-pose-burnt-hud.png`.
- Fix (the option cheaper to undo, see DECIDE): MAW offers no reset of a dungeon its story holds empty. A world's
  balance file names such maps (`story_empty: [quest bits]`), `MawMapLevels::storyEmptied`, `MawMonsterRules::
  mapResetOffer` (the entrance window and the Journal's Progress tab); DEVIATIONS 209.
- Sites, found by reading every installed map's load events against its scene's hostile groups
  (`tools/maw/xeen_balance.py` `story_emptied`): **XD-23 Troll Warren** (112301) and **XD-22 Ninja Pagoda**
  (`q-c4.done` 112082), both declared in `rulesets/maw/worlds/xeen/balance.yml` (version 4). DD-13 is not one (7 of 25
  hostile stay after both forts burn); the other 20 maps with such load events hide one named group.
- Check: `xeen_balance.py --check` fails when the file and the maps disagree (now a gate in `regressions.sh`, with
  `build_world.py --check`); doctest "MAW offers no reset of a dungeon its story holds empty"; scenario
  `tests/scenarios/xeen/xd23_no_reset_when_burnt.yml` (the cleared warren is offered at X5's mouth, and not once
  burnt; on the release-1 game it fails at "dialog offers Reset").

**F93 FD-04 p1: "he was exchanged with a lizard": by design, made legible.** The lizard is `deco:lizard` (lane S's
`xeen_lizard`, row 4049), shown where Alister stood once he has drunk the egg (D-57 Q27; `shots/fd04_p1/`). No row
falls back; the log's "Dragon" lines are the tower's dragons. The talk ends "Now I'll just drink this egg potion
and..." and nothing says what happened. A3's part: two status-line hooks in `source/quests/q-f1.yml`
(`q-f1.alister_changed`, `q-f1.lizard`; text ids 45590, 45591 appended, no id moved). The map's part is a REQUEST to
the dungeon agent (`handoff/REQUEST_fd04_lizard.md`); the pin stays claimed until FD-04 calls them.

**F93 XD-23 p3: the facts (sub-agent, `selfharm/`).** The player is right. A party missile's blast hits the party
with the spell's own roll (`GameplayProjectileService.cpp:1808`), but the hit is recorded with the source id
`casterMemberIndex + 1` (`IndoorWorldRuntime.cpp:17827`), and `GameplayCombatController.cpp:1944` resolves that id as
a **map actor**: a solo caster's own blast is attributed to the map's actor 1, alive or dead. On the standard rules
only that actor's attack preferences are borrowed. MAW then replaces the damage with what a monster of that actor's
MAW level deals with the spell (`MawCombatRules.cpp:1231-1285`), so it follows the map's band, the levels banked
elsewhere, horizontal progression and +20 per reset. Measured, solo Sekhem level 154, Fireball (own roll about 148),
300 away, hit points lost min / mean / max: XD-01 4 / 5 / 6, XD-23 18 / 22 / 27, FD-04 258 / 317 / 370; XD-23 with
+20 levels 54 / 63 / 72, horizontal 85 / 105 / 122; the standard rules 96-124 on all three maps. MAW's own rule is
the caster's dice with a distance falloff at the caster's level, no map term. With no actor at that index it is MAW
trap damage (DEVIATIONS 175). Nothing changed; options under DECIDE.

**F92 D1 p9: "ruby is missing" (sub-agent, `ruby/`; shared, every world).**
- Found: Linus takes five ruby rocks and two gems and hands over a blue, unidentified "Broadsword" ("You found
  something (Broadsword)!"): `ruby/shots_trade/02_after_quest.png`. Rocks, gems, the veins, the house and the art are
  all right under MAW solo (ruled out one by one in the sub-agent's scenarios).
- Cause: `GameplayHeldItemController.cpp` un-identified every item an event gives
  (`forceEventGrantedItemIdentificationState`), straight after OY-182's `identified = true`: OY-182's fix reached
  `Party::tryGrantItem` only. It also cancelled the scripts' `{identified = true}` option.
- Fix: the function and both calls are gone; a fixed item an event gives arrives identified, a rolled one keeps the
  generator's state, a script's option holds; the status line names an identified gift by its own name.
- Sites: 21 fixed-id gifts in Xeen's Lua (the four gem gear, the Elder Staff, the Seasons items ...), MM7 129, MM6 69,
  MM8 39, engine 5.
- Check: `tests/scenarios/xeen/q-d7_gem_gear_identified.yml` (MAW solo: the Ruby Broadsword and the Emerald Leather
  arrive identified, on the cursor and in the pack; new `play_lua` helper `item_identified`), in `regressions.sh`;
  `side_quests/q-d7_gemsmiths.yml` passes. No D1 rebuild.
- MM6-MM8: quest rewards given by id arrive identified (the originals' behaviour, OY-182's intent).

**FD-01 p1, the dungeon agent's REQUEST: a lift ridden in turn-based mode (shared, every world).** Cause confirmed
as reported: `IndoorPartyRuntime::translatePartyPosition` moved the feet and left `eyeSectorId`; a standing party
gets no movement step in turn-based mode, so the view was drawn from the sector at the ride's start. Fix: the carry
looks the eye's sector up (`IndoorMovementController::eyeSectorOfBody`, kept where the eye is in no sector); the
foot's sector stays the deck's, as a movement step leaves it. `pushPartyPosition` needs nothing (it ungrounds the
party, which then gets its steps). Doctest "a mover's carry takes the party's eye into the room it rides into";
scenarios `tests/scenarios/xeen/fd01_lift_turn_based.yml` (down in real time, up and down in turn-based mode; new
assert `party_position: {eye_sector_current: true}`) and `tests/scenarios/mm6/tsantsa_pit_floor_turn_based.yml` (the
Temple of Tsantsa's pit floor, 496 up and down in turn-based mode), both in `regressions.sh`. After picture
`shots/fd01_ride2_after/01-tb-up-head.png` (the lift head's walls; the dungeon agent's tour). MM6-MM8: no change
found where a mover stays in one sector; where one crosses sectors the view follows it now. DD-17 p2/p3 not tested
here.

**D-214, rows and text (for S and A3).** Rows 4071-4074 `xeen_reflector_fire/air/earth/water` in
`models/decoration_data.txt` (hint "Reflector", radius 0, height 0, LightRadius 320, the answer's colours), sprite
stubs 27071-27074 of texture `null` (nothing drawn, no model). The table is lane S's hand-written file, not
build_world's. `m37.reflector_water` reads "... Behind its glass the water starts to run, backwards for a moment,
then thinks better of it." `D214_ROWS_READY` written 13:55.

**D-220, weather (for A2).** `source/map_rows.yml`: X7 and D6 `rain: false`; `rain: true` stated on X1, X3, X4,
D1-D4; `rain: false` on the nine open-air BLVs; `bolster_maps.txt` regenerated. `gen_maps.py` refuses an outdoor or
open-air row that does not state rain, an open-air BLV with rain or snow (also in `weather.yml`), and a map whose
installed scene has `ash_chance` that rains or snows. No engine change was needed. Scenario
`tests/scenarios/xeen/weather_no_rain_volcano.yml` (a year's forecast on X7 and D6: ash, no rain, no snow), in
`regressions.sh`. X7's `ash: 50` and rebuild are the outdoor agent's (its scene has ash 40 today).

**D-221, rows (for A2).** `source/monsters.yml`: the People's Giant 11084 and Elder Giant 11085 get the Cyclops's
`attack2: [Phys, curve, Rock, 25]`; `--only gen_monsters` changed only those two rows' attack 2 columns in
`monster_data.txt` (25 %, Phys, 4D7+12 and 4D8+13 from the curve, Rock); the wild 11081/11082 unchanged.
`balance.py` exit 0, `xeen_balance.py --check` passes; `D221_ROWS_READY` written 14:24. **Q-D16's war**:
`side_quests/run.py q-d16` passes, normal (6 s) and `--reload` (27 s), `PARTY end: [] [] [] []`; the scenario fights
immortal with `clear_hostiles`, so it says the route still works, not how hard the hall has become. No main-story or
promotion segment enters DD-24 or D5's hold at war. The 15 % fallback is not applied.

**End checks.** `build_world.py --check` 0 differ; `quests.py` 0 errors; `xeen_balance.py --check` passes;
`stale_bakes.py --check`: no map touched by this agent.

**Left.** FD-04's two hooks unwired until the dungeon agent rebuilds it. XD-23 p3 waits for the decider. The
mushroom scenario's limit is flaky. DD-17 p2/p3 under the lift fix: the dungeon agent's.

**REQUESTS.**
- To xeen-fb8-dungeon (FD-04): call `q-f1.alister_changed` from `evt:alister_gone` and add the clicked `evt:lizard`
  (title "Alister", `q-f1.lizard`): `output/xeen_fb/p10_engine/handoff/REQUEST_fd04_lizard.md`.
- To xeen-fb8-dungeon: retest DD-17 p2 and p3 on the 14:20 game (the lift carry keeps the eye's sector now).
- To the orchestrator: the changed and new English lines (q-f1's two, m37's one) go to the next `tools/l10n.py`
  extract and update; `outdoor_actor_d2_mushrooms.yml`'s "within 400 at 30 s" wants a wider limit or a retry.

**DECIDE.**
1. **XD-23 p2, what a MAW reset does in a dungeon its story holds empty** (XD-23 burnt, XD-22 at peace). Taken, the
   cheaper to undo: no reset is offered there (two lines of `balance.yml`). The other way: the reset brings the
   monsters back, which the offer's text promises and the player expected. For the Troll Warren that reads well
   (trolls back in a charred warren, 20 levels stronger); in the Pagoda the clan is at peace and its people stand
   there, so hostile ninjas would contradict Q-C4. It needs a stage condition the studio does not have ("not after a
   MAW reset") or a MAW map overlay, plus rebuilds of the map or maps chosen.
2. **XD-23 p3, the party's own blast** (facts above). (a) A party-sourced blast resolves no map actor: a small shared
   fix of the id mix-up; under MAW it then falls to trap damage at max(banked level, the map's mean level), which
   still grows with the map. (b) MAW's own rule: the caster's dice with a falloff over 512, mitigated at the caster's
   level, no map term; closes DEVIATIONS 175; medium (caster, spell and distance must reach the damage pipeline).
   (c) Own blasts spare the party under MAW or in a solo run: trivial, against MAW and the originals. (d) Leave and
   document. The engine agent would take (a) with (b): the id mix-up is a fault on every ruleset, and a level-154
   character losing a third of its hit points to its own Fireball in FD-04 and nothing in XD-01 follows no rule
   anyone wrote.
3. **FD-04 p1, wording.** Taken: a status line when Alister changes and a click line on the lizard, hover "Alister".
   The scene itself is unchanged (D-57 Q27).
4. **D1 p9, the reading.** "ruby is missing" is read as the unidentified blue "Broadsword" (about 60 % sure); nothing
   else is missing on the route. The fix stands on its own (OY-182's intent) whatever the player meant.

**Release 3, D-222 and D-223 (agent xeen-fb8-engine2, taking over at the hand-off `HANDOFF_release3.md`): game
16:01:38** (`release3.sh`; the release-2 game kept as `openyamm.prev_p10r3`; oymap unchanged). The private game
`openyamm.p10c` (15:05:45) holds both. Unit tests **3313/3313**, runtime tests (dimensional travel, town portal, the
arms case) pass; `tests/scenarios/rulesets/*.yml` **80/81** (the one failure, `maw_solo_multishot_carnage_no_flinch`
step 17, fails the same way on the release-2 game: not from this release); co-op `tests/scenarios/coop/run.sh` **98/98**
without and **98/98** with `COOP_LINE="40 10 0"` (`coop_run.sh`, a copy through the lane's game slots); `regressions.sh`
on the private binary (snapshot copy `regressions_snapshot.sh`; another agent edited the script under the first run):
**111 PASS, 2 FAIL**; every scenario passes (68, the two new ones among them); the two failures are map gates of the map
agents' work in progress: `build_world.py --check` (`trainer_places.txt` differs after their rebuilds) and `door_check`
(D4 `thing:dd23_lair` `mouths.choked`).
- **D-222, the party's own blast (shared, every world; XD-23 p3).** The sub-agent's diff, read against the decision's
  points 1-6: a hit on a party now carries the missile's source kind (`recordPartyProjectileImpact(projectile, ...)` at
  all eight indoor and outdoor sites; `CombatEvent::sourceKind`, `partyBlast`, `blastDistance`); only an Actor's source
  id is resolved as a map actor (`resolveSourceActor`), so a party's own missile has no attack preferences, hit roll,
  evasion, cover, special attack, hit effects, Pain Reflection or Mirror Carapace reflection, and the combat log and the
  cause of death name the spell ("Fireball hits Gryz 91"). Standard: the missile's own roll through
  "resistance-and-armor", as before. MAW: `MawCombatRules::partyBlastFacts` notes the caster's dice at the cast
  (`mawCasterSpellDice`, the table's dice for a spell MAW does not roll; one roll per skill point; the caster's base
  level) on the request, the missile and the hit (`PartyBlastFacts`); the first stage "party-blast" rolls `(add + Σ
  rolls) × max(1 − d / 512, 0)` with d from the struck party's feet to the blast, mitigates it once at the caster's
  level (`mitigatedDamage`, shared with "mitigation") and stops the pipeline; an arrow's blast keeps its own damage. A
  solo dragon's breath carries its facts too. **Co-op**: the facts cross the relay with the spell request
  (`ReplicaWorldCalls.cpp` `writeOptionalPartyBlast` / `readOptionalPartyBlast`, refused when out of range;
  `ProtocolVersion` 25), so the remote caster's blast is sized by the caster on the host: no open item. Measured (combat
  trace, solo Sekhem 154, Fireball skill 30 at a Troll 330 ahead, the blast 283 from the party): HP lost 36-65 on XD-01,
  XD-23 and FD-04 alike (before: 4-6, 18-27, 258-370); 476 from the blast 8-10, past 512 nothing. **Standard, MM6-MM8
  unchanged**: the same six casts lose the missile's own roll before and after on MM6 (6t3: 90-117 / 97-114), MM7 (7d28:
  88-123 / 95-117) and MM8 (out02: 106-124 / 84-128), the roll is the loss in every hit; only the borrowed source goes
  (it was the Head Hunter, the Giant Rat, the Regnan Bandit: map actor 1). Tests: the sub-agent's two doctests (failed
  first: `d222/logs/before.log`); scenarios `tests/scenarios/xeen/own_blast_every_map_maw.yml` (bounds derived in its
  comment: 29-79 at 283 on all three maps, at most 13 at 476; fails on the release-2 game at XD-01's first cast) and
  `tests/scenarios/rulesets/own_blast_standard.yml` (MM7), both in `regressions.sh`; MM6/MM8 probes
  `d222/scenarios/std_mm6.yml`, `std_mm8.yml`. DEVIATIONS 175 and XEEN_SUPPORT.md as the decision wrote them. Pin XD-23
  p3 resolved with the measurements.
- **D-223, the reset refusal's line (MAW, every world; XD-23 p2).** As built by xeen-fb8-engine (hand-off): the entrance
  window to the burnt Troll Warren reads "No foe will come back here after what happened. This dungeon cannot be reset."
  under its text, with OK and Close and no Reset (`shots/xd23_p2_refusal/01_entrance_window.png`, a MAW game on the
  release-3 binary); the Progress tab shows the same note. Doctest and the scenario assert pass. Reply on pin XD-23 p2
  with the picture.
- **MM6-MM9:** a party's own area spell that catches the party no longer borrows map actor 1's special attack, Pain
  Reflection target or name; Standard damage numbers unchanged. MAW everywhere: the own-blast rule above, and the reset
  refusal's line on any world whose balance file names `story_empty` maps (only Xeen today).
- **New English text** for the next `tools/l10n.py` extract: "No foe will come back here after what happened. This
  dungeon cannot be reset."; "An explosion" (the combat log's attacker for an arrow's own blast).

**Release 4, RQ-1 and the Map Studio requests (agent xeen-fb8-engine2 with sub-agent -studio): game 16:18:59, oymap
16:18:59** (`release4.sh`; release 3 kept as `openyamm.prev_p10r4`, the 13:36:56 oymap as `oymap.prev_p10r4`;
`GAME_RELEASED` and `OYMAP_RELEASED` rewritten). Game: unit tests **3314/3314**, runtime tests pass, `regressions.sh` on
the private game: **114 PASS, 1 FAIL**; all 68 scenarios pass; the failure is `door_check` (D4 `thing:dd23_lair`
`mouths.choked`, the map agents'). Studio tests **571/571** (6 new).
- **RQ-1, D-217 rule 5: a leashed flyer keeps its height band and its leash (shared, every world).** Causes, from the AI
  trace of D7's group 18 (`p10_engine/rq1/`): a flyer climbs or sinks toward its target with no floor or ceiling of its
  own, so with the party lower down the Cloud Dragons sank 396-431 under their posts; the leash only dropped the outward
  part of a step, so a dragon pushed or slid past it (they jostle at the leash's edge) never came back (2,108 from its
  post, leash 1,536); the way home was level only. Fix: `keepFlightInBand` (post z - 128 to + 1,024; in the band a step
  is cut at the edge, outside it the flyer heads straight back) on every leashed flyer's step in both worlds
  (`IndoorWorldRuntime` before the vertical velocity, `OutdoorWorldRuntime` after its own target climb);
  `attachPostLeash` sends a leashed flyer standing or fighting out of its band back into it; `AI_HoldPost` takes a
  leashed flyer home to its post's height too; `keepStepOnLeash` draws a body that ended past its leash back in (full
  speed 128 out). Doctests "RQ-1: a leashed flyer keeps to its post's height band and goes home at its post's height
  (D-217)" and the D-54 leash case (failed first: `logs/unit5_before.log`). **Closing tests**, run from `assets_dev` on
  the private game and judged with `gen_flyers_test.py --judge`: **D7** scenario exit 0, judge exit 0 (1,680 samples of
  21 flyers, 0 outside; the dragons now -128 to +15 of their posts, at most 1,572 from them); **P2** exit 0 / 0; **P4**
  exit 0 / 0; **P1** scenario exit 0, judge exit 1 on one flyer only: Fire Elemental actor 0 (group 5) holds at its post
  z - 128 = 128 exactly, but its post (1632, 2816, 256) stands 4 under the floor the judge measures from (260), so the
  judge reads -132 (see REQUESTS).
- **MM6-MM9:** no MM6-MM9 actor is leashed (no scene `leash_radius`, no `post` tactics in any behaviors file), so
  nothing changes there. Xeen's and Hesper's leashed actors: flyers keep the band; any leashed body that ends past its
  leash is drawn back.
- **Map Studio (sub-agent -studio, `p10_engine/studio/STATE.md`):** all seven requests, test first. (1) `oymap export
  <file.blv> --mount` reads a map file with its own scene beside it (the stage's doors; `MapOwnFiles`). (2) The audit's
  `dressing.door` / `dressing.doorway` cover every blocking floor decoration that is not a container, by
  `check_doorway_clear.py`'s rule and DECIDE 7 (0 findings world-wide, as the Python check). (3) `flambeaux` is no hung
  prop (C++ `decorationHangs`, Python `HANG_WORDS`) and a set-piece word. (4) `raiseDoorway`: frame and cheek feet 64
  under the lowest land under each. (5) Build warning for a named arrival inside a model's shell (`arrival.inside`'s
  rule; the same 6 points as `check_arrivals_outdoor.py`, none used). (6) A `top_heights` top of two flat parts is
  folded along its ridge (`flatHalves`); HEAD refused it. (7) Open-air BLV ground: no meadow under a liquid face, or
  under a solid top within 256. **Effect at the next build:** audit of the 83 maps: XD-02 and XD-15 2 warnings each
  (flamb00 set pieces), no new error; outdoor feet lower on D2 (dd13_east 2086 to 2080), D5 (dd18_grate 1395 to 1393),
  X4 (castle_gate 1824 to 1753), X7 (fd04_gate 2536 to 2528); 6 new arrival warnings on D3, X1, X2, X4; DD-10b and
  DD-10c one crystal top folded each; XD-17's ground weights lose grass on 10,912 texels (pool, low tops). Every other
  BLV byte-identical.
- **Left, REQUESTS, DECIDE, NEXT of this agent (xeen-fb8-engine2).**
  - REQUEST (outdoor agent, P1): group 5's Fire Elemental (actor 0) is placed at z 256 on a floor at 260; place the post
    on its floor in `p1/gen.py` (or have the judge measure from the post's own z), and P1's flyer playtest closes. D7's,
    P2's and P4's flyer playtests pass with their judges and can join `regressions.sh` as playtests (a run and a
    `--judge`; the outdoor agent's call).
  - REQUEST (orchestrator, l10n): "No foe will come back here after what happened. This dungeon cannot be reset." and
    "An explosion" to the next `tools/l10n.py` extract.
  - REQUEST (map agents): rebuild on the 16:18:59 oymap; the effects listed above; `check_doorway_clear.py`'s docstring
    and `stage_overlay.py` can go now that the audit and `export --mount` do their work (their owners').
  - DECIDE (taken, the cheaper to undo): `flambeaux` is a set-piece word (one word each in C++ and Python); the
    arrival-in-shell check is a warning; the ridge fold only for `top_heights` tops with a real fold; a solid top clears
    meadow within 256 only; the leash's pull back at full speed 128 out; the flyer band follows the post's own z (RQ-1's
    words), not the floor under it.
  - NEXT: a leashed ranged actor at its leash's edge alternates standing and pursuing every AI tick (its animation
    restarts; before and after RQ-1, walkers too) — small to medium (the tactics' ranged pursuit,
    `GameplayActorAiSystem.cpp` ~4495, should keep standing while the orbit leads out); RQ-2 `actor_visible.near.max_z`
    — small (one key in `ScenarioRunner.cpp`, one in the loader); RQ-4 outdoor bake: faces an event hides should not
    shade the terrain page — medium (`bake_outdoor.py` reads the cogs `SetFacetBit(..., Invisible, 1)` hides at load or
    later and leaves them out of the page's shadow casters); RQ-5 no body under a steep floor face — large (a survey of
    MM6-MM8's steep faces over floors first, then the embedding test in `IndoorMovementController.cpp` for the same
    sector); DD-24 slope stall — medium (a probe on the kept repro first); the audit could port
    `check_doorway_clear.py`'s wall-mounted model exclusion and `walk_foot` — small;
    `maw_solo_multishot_carnage_no_flinch.yml` fails at step 17 on releases 2 and 3 alike — small, unowned.

### Dungeons: F87 DD-24, F88, F89, F91, F92, F95, D-215, D-221 (agent xeen-fb8-dungeon with sub-agents -a and -b, 2026-11-30; for A7, A8, tools)

Scratch `output/xeen_fb/p10_dungeon/` (`README.md`; `before/` every pin on the maps installed at the round's start,
`player/` the player's pictures, `pipe/runmap.sh` the whole cycle of one map under its lock, `tools/` tour, scenario
and menu-tour runners, `v35/` the nine maps as the player had them; `me/`, `a/`, `b/` each agent's work). Paths below
are under that folder unless they start with a repository folder. No C++ built.

**Pins: 11 of 14 resolved, 3 answered and open; and FD-04 p1 (taken over from the engine agent with D-224)
resolved.** Resolved: DD-04 p1, p2; DD-16 p1, p2; DD-17 p1; DD-24 p1; FD-01 p1; FD-02 p1; FD-03 p1; FD-04 p1, p2;
XD-19 p2. Open with a reply: DD-17 p2 and p3 and FD-04 p3 (none of the three could be reproduced; the engine fault
found beside DD-17's two is fixed).

**Maps rebuilt, installed and baked (2026-11-30, oymap 13:36:56; every one: regen, record, audit 0 errors, drops,
monster fit, faces 0 open, every playtest passing, MAW reserve rerun):** FD-01 13:55 (8 of 8), DD-22 13:59 (4 of 4),
DD-15 14:01 (4 of 4), DD-04 14:03 (5 of 5), DD-16 14:04 (3 of 3), DD-17 14:09 (7 of 7), XD-19 14:10 (4 of 4), FD-03
14:13 (6 of 6), FD-02 14:20 (5 of 5), FD-04 13:59, 14:32 and 14:41 (10 of 10 each time). XD-15 re-baked only (14:23). DD-24:
no rebuild (5 of 5 from `assets_dev` with the new rows). FD-01's, FD-02's and FD-03's playtests were run again from
`assets_dev` on the game of 14:20.

**Before anything else: the pins on the maps installed at the round's start** (`before/<map>/`, HUD off, beside the
player's pictures in `player/s1.jpg` to `s4.jpg`). None of the 14 was fixed by 3.6's maps: DD-04 p1's ceiling drew
clean in a still but needed proof (sub-agent -a), FD-01 p1 showed a wall where the player saw sky (a state, not the
map: sub-agent -b), FD-02 p1 was still blown out, every other pin showed the same thing as the player's picture.

**F87, DD-24 p1 "they cannot attack me" (resolved by D-221).**
- *Why the gate passed.* `tools/xeen/check_monster_fit.py` took its bodies from `check_arrivals.hostiles()`, which
  drops every monster that stands friendly at load. DD-24's 30 People are placed friendly and turn on a blow or at war.
  `hostiles()` has a `peaceful` switch now and the fit check uses it: the world gained exactly DD-24's 60 `fit.stuck`
  (30 bodies, the two mouths of the crack), no other map changed.
- *What the pin is.* The party stands inside "the little ones' crack" (128 x 256), which D-47 Q26 built too low for
  the People (about 300 tall) as "a refuge and the loop". Giant 11084 and Elder Giant 11085 were melee only (only the
  Cyclops threw rocks), so the hall died from inside the crack.
- *Tried, not installed.* The crack at 160 x 384 (stage `output/studio_cal/dd24/b_140527/stage`): fit 0, but a Giant
  spawned at the mouth or inside the crack moves about 100 along its first leg in 25 s and stops
  (`me/repro/dd24_crack_*.yml`; cause not found). D-185's leashes come out at 185-600 for the groups beside the
  mouths. Generator, playtest and project went back to the approved crack; the installed map was never touched.
- *D-221 (the orchestrator's decider): the crack stays, the People throw.* The engine and data agent gave rows 11084
  and 11085 the Cyclops's rock (tables 14:21). Mine: `check_monster_fit.py` has `REFUGES` (DD-24's two mouths) and
  `refuge_verdict()`: a body stuck at a refuge is kept only if it hits at range (a missile on attack 1, or on attack 2
  with an Att% over 0; spells do not count), a melee-only body there is the new error `fit.refuge_melee`
  (`--self-test` 12 of 12: a melee body at a refuge fails, the same body with a rock is kept). World: **0 stuck,
  0 melee at a refuge, 63 kept** (DD-24's 60 as refuge, XD-01's 3), 60 squeeze warnings as before; the gate is in
  `regressions.sh` already. `playtest_crack.yml` ends with a Giant in the trophy gallery throwing at a party at the
  crack's upper corner (`ai_trace` `attack_ranged`); DD-24's five playtests pass from `assets_dev` on the game of
  14:20. No rebuild, no bake. Pictures at the pin's pose at war, a boulder in flight:
  `me/after/dd24/02-p1-war-15s.png` (before: `before/dd24/01-p1.png`).

**F91, XD-19 p2 "why is the lighter standing there?" (resolved).** `quarters_brazier` (`flamb00`, a standing torch
with a collision radius of 30) stood 96 inside the middle of the Demons' quarters' west wall, which is the middle of
the room's only door (192 wide): 106 to each jamb. `xd19/gen.py`: 64 off the wall, 288 north of the door's middle.
*Why the dressing rule let it through:* the audit's `dressing.door`/`dressing.doorway` hold for containers only, its
walking line needs two openings in a room (a dead end has none), and the Python prop checks take `flambeaux` for a
hung torch by its name. *The check:* new `tools/xeen/check_doorway_clear.py`, `doorway.blocked`: a blocking floor
decoration (by the game's own rule: radius and height over 0, not MoveThrough; standing on a floor) in a doorway's
span, within 192 of a door or 320 of an open doorway, that leaves under 128 on both sides, measured to the jambs and
to its room's walls; niches (a forge's fire in its alcove) are not doorways. World: 69 maps, **1 blocked (this
brazier), 0 after**; 28 more stand beside a jamb with the doorway free (`--all` lists them). In `regressions.sh`.

**F91, DD-17 p1 "clipping and change texture appropriate for the scene" (resolved).** `chest:screen` stood in the west
console's side, and that console's south end reached 35 into the hatch room's doorway. `dd17/geo.py`: the console
110 north (108 clear of the doorway); `dd17/dress.py`: the chest by the north wall, its back to it. The four
consoles' sides are the room's machine panel (`swor2`, as FD-01's and DD-22's consoles) instead of the pale
`trekscrn` tiled at twice its size (luma 110 against the set's 39-57: the "maze picture"). *The check:* rule
`chest.sunk` in `tools/xeen/check_chest_kinds.py` (an upright face of another solid through a chest's box, 8 inside):
world 1 (this chest), 0 after.

**D-215, chests in machine rooms (done; DD-16 p1 resolved by sub-agent -a).** New `tools/xeen/check_chest_kinds.py`
reads each built map: a chest's room is the sector of the floor under it, its kind is read from the textures of its
own faces, a machine room has at least half of its wall area in the Ancients' family. Rules `chest.machine_wood`,
`chest.machine_out`, `chest.sunk`; in `regressions.sh`. **One addition to the decision's family list:** MM7's
Lincoln set `a2*`/`a3*`, because DD-16, the pin's own map, is walled in `a3b`/`a3bs` and read 6 % and 28 % machine
by the list as written (no other Xeen BLV uses that set). World before: 17 chests on 5 maps (DD-15 1, DD-16 2,
DD-17 7, DD-22 3, FD-01 4); FD-04 and XD-19 have no chest in a machine room. After: **0 of 265**. `kind: ch5` in
each generator (`dd15/dress.py` `chest:sun`, `dd22/dress.py` `LOCKER`, `dd17/dress.py` `chests()`; DD-16 and FD-01 by
the sub-agents).

**F89, DD-17 p2 and p3 "you get stuck here" (answered, open: engine).** p2 is the lift core, p3 the trapdoor
`lift:trap_t6` with the party's feet at z 1216.058, inside the plate's hole under a raised plate. Neither reproduces
in real time (`me/repro/dd17_*.yml`: round the core with the lift down and up, the lift lowered onto the party, each
trapdoor sprung by walking and by standing, the open hole afterwards). In turn-based mode a ride on `lift:core`
leaves the view black (`me/tb/lift/01-tb-lift-up.png`): the engine fault sub-agent -b found on FD-01 p1 (a mover
carries the party without looking its sector up again), whose sites include this lift and the six trapdoors. No map
change. The fix is in the game of 14:20: the same ride draws the lift head (`me/tb/lift_r2/01-tb-lift-up.png`).
Walking onto the trapdoor in the turn-based movement stage springs it and drops the party to the chasm floor on the
old and the new game alike (`me/repro/dd17_trap_tbwalk.yml`), so the stuck spot itself was never reproduced: both
pins are answered and left open.

**The pipeline's staged checks (found by sub-agent -b).** `oymap export` of a staged BLV takes the map's doors from
assets_dev's copy, so check_drops, check_monster_fit and check_door_leaves judged wrong face numbers on a stage whose
geometry changed. `tools/xeen/stage_overlay.py` (a root with the stage's files in place) is in `pipe/cyc.sh` now; the
maps installed before that (DD-15, DD-22, DD-17, XD-19, FD-01) were checked again on assets_dev: drops 0, fit 0,
slots 0, door leaves clean on each.

**F88, DD-04 p1 "z-fighting" (resolved; fixed by the 11-27 map, proved).** On 3.5's map the burrow's north wall strip
(z 384-416) and the Hall of pranks' south wall lay back to back in the plane y 2304, where the pin looks: 3.5's map
still shows the hatching on today's game (`a/shots/dd04_v35/p1_zoom.png`). Today's map has the burrow 32 short of
the hall and is clean at the pose and a few units round it (`a/after/dd04/01-p1.png`); `check_faces` 0 on DD-04, its
two stale throne lines deleted from `check_faces.yml`.

**F92, DD-04 p2 "it says the chair is empty, but i cannot loot the chest" (resolved).** The treasury opened only if no
peace had been made. Gettlewaithe talks through his throne, so he is not on the unkillable list: a player who made
peace and then killed him was sent to the chest by the throne and refused with "The throne is occupied.".
`source/quests/q-d1.yml` (A3's file; `build_world.py --only gen_quests`): the throne hook requires his death and the
Mayor's gift not yet paid; Snarfblad's gift topic hides once the treasury is searched (never both).
`dd04/gen.py` (`TREASURY_GONE`, `THRONE`, `CHEST_SHUT`): in the one state left shut (dead, gift paid) the throne and
the chest both say the treasury went to the Mayor. New `playtest_peace_kill.yml`. *Sites:* 18 conditional chests in
the dungeons read; DD-04 was the only one of this kind (DD-13's strongbox kept with a reason: Graalg cannot be hurt
while friendly). *Check:* new `tools/xeen/check_chest_refusals.py` (`chest.silent`, `chest.shut_for_good`), in
`regressions.sh`: 0 today, fails on HEAD's DD-04. Pictures `a/after/dd04/p2_throne_line.png`, `p2_chest_open.png`.

**F92, DD-16 p2 "make it clickable" (resolved; fixed by the 11-27 map).** The console was always clicked; on 3.5 it
asked a typed "Activate (Yes/No)?", since 11-27 it is Yes and No buttons (`a/after/dd16/p2_question.png`; the same
player used the same words for D5's typed questions last round). No console or plaque of the Xeen dungeons speaks on
approach where a clicked object stands. *Check:* new rule `ask.typed` in `tools/xeen/check_wiring_rules.py` (a typed
question answered only by Yes/No words, in any Xeen map's Lua): 0 of 82 today, 3 in 3.5's DD-16.

**F92, DD-16 p1 (D-215, resolved).** `chest:locker` and `chest:stores` are `kind: ch5` (`dd16/gen.py`). The orange
box is the brightest thing in both bronze rooms and reads as the Ancients' locker at once; kept as MM6 shipped it
(`a/after/dd16/01-p1.png`, `02-p1_room.png`, `04-stores_room.png`).

**F92, FD-04 p2 "after destroying, i got telport out, also make it clickable" (resolved).** What was destroyed is the
Shrine of Ultimate Evil; the throw to X7 is intended (D-57 Q26, D-121). Two faults: the question was typed on 3.5
(buttons since 11-27), and the shrine was an ordinary destructible, so a blow or an area spell broke it and threw the
party out with no question at all (probe). `fd04/gen.py`: the shrine is `trigger_only: true` and its question ends
"Whoever breaks it will be thrown out of the dungeon. Destroy?"; `playtest_shrine.yml` strikes it for 5,000 first and
it stands. *Sites:* 79 destructibles on 9 maps, this the only one behind a question. *Check:* new rule `ask.blow` in
`check_wiring_rules.py`. Pictures `a/after/fd04/p2_question.png`, `p2_after_a_blow.png`.

**F89, FD-04 p3 "there seems to be an invisible wall" (answered, open: not reproduced).** The player's picture shows
the lever pulled and the shutter up, in turn-based mode's Attack stage. On today's game, on 3.5's map and today's,
everything passes the doorway: the party from the pin's pose and along both jambs, in real time and in the turn-based
movement stage; Fire Bolt and Fireball at a monster beyond it; an Autobot and a Doom Knight walking out; robots killed
in the opening leave no collider; the map has no invisible solid face. One open observation: in a windowed tour the
game stayed in the Attack stage through four Pass presses (`a/shots/fd04_tb2/sheet.jpg`), while the headless runner
reaches the movement stage on the same sequence; the tour's key press could not be confirmed. Probes
`a/probe/fd04_*.yml`; new `playtest_shutter.yml` keeps the doorway checks. A save from the player at that spot
would be needed to go further.

**F88, FD-01 p1 "you can see through" (resolved; engine).** Not the map: riding the lift cage in turn-based mode left
the view in the sector where the ride began (`IndoorPartyRuntime::translatePartyPosition` moved the party without
looking its sectors up again, and a standing party gets no movement step in turn-based mode); the pin's z 8 is the
cage's top at the lift head. Reproduced exactly (`b/fd01/ride2/01-tb-up-head.png` is the player's all-sky view),
specified in `handoff/ENGINE_REQUEST_fd01_lift_turn_based.md`, fixed by the engine agent in the game of 14:20:33
(after: `b/fd01/after_ride2/01-tb-up-head.png`, sheet `b/fd01/p1_before_after.jpg`). *Sites:* 20 studio lifts on 7
maps end in another sector than they start in (FD-01 1, DD-17 7, DD-22 2, XD-11 3, XD-12 5, XD-13 1, XD-26 1;
`b/fd01/lift_sectors.txt`), all covered by the engine fix; the engine agent's scenario
`tests/scenarios/xeen/fd01_lift_turn_based.yml` is the test. No generator change for the pin; FD-01 was rebuilt for
D-215 (four Ancient chests, `fd01/dress.py` `LOCKER`).

**F95, FD-02 p1 "the dungeon is so bright" (resolved).** The entrance hall, the Home, both galleries and the stair had
lights too large for their rooms: after the map's exposure limit their sandstone sat on the bake's per-channel
ceiling (0.85), red and green both capped, plain yellow (the Home 54 % blown, the entrance hall 39 %).
`tools/lighting/indoor_bake_brightness.py` could not see it (the map's mean was exactly 90, and its clipped share
counts only texels at 1.0). `fd02/gen.py`: `EYE_R` 640 (was 1400), `DOORS_R` 480 (was 900), `TORCH_R` by room (520
in the entrance hall, the Home and the stair, 560 in the galleries, 800 elsewhere);
`tools/lighting/baked_indoors/profiles/xeen_fd02.yml`: `rendered_limit.mean` 80 (was 90). After: 1.2 % blown on the
map, the worst room 4 %. No change in `tools/lighting/` code. *Check:* new `tools/xeen/check_bake_glare.py`
(`bake.blown`: a sector with at least 1 % of the map's lit area and over 15 % of it blown), kept and pending lines in
`check_bake_glare.yml`, in `regressions.sh` (`--check`, exit 0). *Every dungeon with a bake (60 BLVs):* FD-02's three
rooms fixed; XD-15's one corridor (23 %) fixed by its profile's mean 80 and a re-bake at 14:23 (0.0 %, no rebuild);
kept: DD-06's beast pens (18 %, straw floor) and XD-04's sky room (77 %, painted sky and cloud walls); **pending:
XD-07's brick room west of the hall (35 %) and XD-11's plank room on the third storey east (17 %)**, with the recipe
in `check_bake_glare.yml`. Tables `b/logs/glare3_before.txt`, `b/logs/glare_after.txt`; pictures
`b/fd02/before/sheet.jpg`, `b/fd02/after/sheet.jpg` (nine poses), the pin `b/fd02/p1_before_after.jpg`.

**F89, FD-03 p1 "i am stuck here" (resolved).** Each stairwell slab (512 wide) stood 64 off its bay's east wall: the
party's centre (radius 37) walks out over the gap, the body does not fit down it, and it hangs 55 under the slab with
no way back; walking and jumping only slide it along the slot (`b/fd03/repro/pin.yml`, `slot.yml`). `fd03/gen.py`:
`SLAB_AT_S` (300, -1772) and `SLAB_SIZE` [568, 536] (the four slabs 8 off the east and outer walls), `TOP_S` and
`FLIGHT_S` 16 outward (flights and top steps 32 off the outer wall, were 48); `gen_tests.py`: the walk points follow
the flight, new `playtest_edges.yml` walks into both walls from the raised slab and the top step. *Check:* new
`tools/xeen/check_slots.py` (`slot.wedge`: a gap of 37 to 80 beside a walked top with both ends shut), with its
self-test, in `regressions.sh` (about 3 min 45 s for the world). World: 16 slots: FD-03 7 -> 0; XD-06 1 kept (behind a
256-high cabinet the party cannot get onto); **D7 5, P1 4 and P4 6 pending for the outdoor agent** (`check_slots.yml`,
not looked at). DD-17 p2/p3 are not this kind (the check finds nothing on DD-17). Pictures
`b/fd03/before2/sheet.jpg`, `b/fd03/after/sheet.jpg`, `b/fd03/p1_before_after.jpg`.

**F93, FD-04 p1 "he was exchanged with a lizard" (resolved; the engine agent's cause and lines, D-224's ruling, the
map part here).** By design (D-57 Q27: Alister drinks the egg and is a lizard); the player lacked a word.
`fd04/gen.py`: `evt:alister_gone` (the timer of the same visit) spawns a smoke puff and plays `xeen_phase_shift` at
his spot (D-224, DD-21's Sandro precedent) and ends with A3's `q-f1.alister_changed`; a clicked `evt:lizard` on
`deco:lizard` (title "Alister", so the hover names him) runs `q-f1.lizard`; `playtest_alister.yml` checks both
lines. Two rebuilds for it (14:32 the hooks, 14:41 the puff and the sound, baked 14:42). Pictures: the change with
the status line and the smoke over the lizard `me/after/fd04_change/02-change.png` (sheet `sheet.jpg`), the hover
"Alister" and the click's line `me/after/fd04/sheet.jpg`; before: the engine agent's
`output/xeen_fb/p10_engine/shots/fd04_p1/02-lizard-hud.png` (hover "lizard"). The puff is faint in a still.

**Checks at the end.** `stale_bakes --check` 0; `build_world --check` 0 differ; `xeen_balance --check` 82 maps;
`quests.py` 0 errors (17 open items, the two FD-04 hooks no longer among them); `key_npcs --write` (76 figures on 34
maps); `check_actor_heights` 0; `oymap audit --world xeen --reach --solve` from `assets_dev` 0 errors on DD-04, DD-15,
DD-16, DD-17, DD-22, FD-01 to FD-04 and XD-19; `regen.py --check` identical on the rebuilt maps. The dungeon gates
of `regressions.sh` run one by one (`me/verify/gates.txt`, 14:35-14:40): PASS check_monster_fit (0 stuck, 0 melee at
a refuge, 63 kept), check_chest_kinds (0 of 265), check_doorway_clear (0), check_chest_refusals, check_wiring_rules,
check_bake_glare --check, check_empty_prompts, check_door_leaves, check_deco_facing, check_pale_floors,
check_stairs, check_exits, check_clipping --all, check_faces --indoor (0 maps over), key_npcs, check_actor_heights.
**FAIL check_slots.py on P1 only** (the outdoor agent's map, rebuilt 14:33 for its own pin): one new `slot.wedge` at
[1725.8, 5977.6, 87.4] and one pending line that matches nothing now; the dungeons are 0 open. Gates
added this round: `check_chest_kinds.py`, `check_doorway_clear.py`, `check_chest_refusals.py`,
`check_bake_glare.py --check`, `check_slots.py`, the rules `ask.typed` and `ask.blow` of `check_wiring_rules.py`,
and `check_monster_fit.py`'s friendly-at-load bodies and refuge rule. Kept lines that matched nothing after their
maps' rebuilds are deleted from `check_faces.yml` (DD-04 2, DD-15 2, FD-04 2, XD-19 3).

**REQUESTS.**
- (A1, studio) `oymap export --mount <stage>`: an export of a staged BLV takes its doors from the asset root's copy
  (`Commands.cpp`, `loadMap(session, filename)`); `tools/xeen/stage_overlay.py` is the workaround in the pipeline.
- (A1, engine, optional, from D-221) why a 300-tall body with a capped radius of 60 stops about 100 into a corridor
  160 wide and 384 high on a 16-degree slope (`me/repro/dd24_crack_in.yml`, `dd24_crack_mouth.yml` against the stage
  `output/studio_cal/dd24/b_140527/stage`, kept).
- (A1, studio audit) `dressing.door`/`dressing.doorway` for every blocking floor decoration, not containers only
  (`check_doorway_clear.py` holds it meanwhile); and the prop checks' `HANG_WORDS` take `flamb00` (a standing torch)
  for a hung one.
- (outdoor agent) the 15 pending `slot.wedge` sites on D7 (5), P1 (4) and P4 (6) in `tools/xeen/check_slots.yml`.
- (A7, A8, next dungeon session) the two pending over-lit rooms of `check_bake_glare.yml`: XD-07's brick room west of
  the hall (35 %), XD-11's plank room on the third storey east (17 %): size the room's lights as `fd02/gen.py` does,
  rebuild, bake.
- (A3) `q-d1.yml` changed (the throne's `requires`, the gift topic's `show`); `quest_stub.py` fails on
  `tools/xeen/quest_stub/act2.yml` ("NPC 4201 has no topic 'm8'"), not from this round. (Lane G) the guide's lines for
  DD-04's treasury and the Ultimate shrine's question.
- (A6 and A3, from D-221) D5's playtests and the Q-D16 war segments with the People throwing.

**DECIDE (the cheaper-to-undo option was taken in each).**
1. D-215's family list plus MM7's Lincoln set `a2*`/`a3*` in `check_chest_kinds.py` (without it DD-16, the pin's own
   map, is not a machine map by the rule as written).
2. The Ancient chest's orange: loud against DD-16's bronze and the teal of DD-15, DD-17 and FD-01, at home on DD-22's
   red floors; kept as MM6 shipped it.
3. DD-04's treasury opens after Gettlewaithe's death unless the Mayor's gift was paid (the other way: make him
   unkillable once peace is made). Two lines in `q-d1.yml`.
4. The Ultimate shrine breaks only by its question's Yes, and the question says the party will be thrown out.
5. FD-02's and XD-15's bake profiles at `rendered_limit.mean` 80 against D-100's 90 for every Xeen profile.
6. `slot.wedge` as a map rule (a gap of 37 to 80 beside a walked top, both ends shut) rather than an engine rule that
   a body never walks out over a gap it cannot fit down.
7. `doorway.blocked` counts a decoration only when it leaves under 128 on both sides; 28 decorations stand beside a
   jamb with the doorway free and are not errors.

**Left.** DD-17 p2, p3 and FD-04 p3 open (a save from the player at the spot would show the state). XD-07 and XD-11
pending in the glare gate, D7/P1/P4 pending in the slots gate. FD-04's `check_ledge_shots` error at the machine's lip
is the old one. DD-17's low lift button says "The lift rises toward the deck." also when it sends the lift down (a
text by the lift's state: not done). The main-story segments through the rebuilt maps were not rerun.

### Outdoor and open-air maps: F87 D7, F88, F89 P1/P3, F90, F91, D-216 to D-219 (agent xeen-fb8-outdoor with sub-agents -odm, -blv, -blv2, -slots, 2026-11-30; for A5, A6, S, tools)

Scratch `output/xeen_fb/p10_outdoor/` (`tools/dg_runmap.sh <key> build`: the open-air pipeline of the last round with
this round's checks and a two-game slot shared by the sub-agents; `odm/tools/run.sh`: the ODM pipeline; `tools/pintour.py`,
`shoot.sh`, `pair.py` for HUD-off captures). **On the maps as installed before this round every one of the 29 pins
still showed** (`before/pair_<map>.jpg`, original | current; D6 p8 in its ruin state, `before/d6_ruin/sheet.jpg`).
Installed today: D5 14:02, D6 14:24, D1 14:32, DD-02 14:38 (each with its bake); D7 14:34 (four builds: see below),
P1 14:33, P3 14:36, P2 14:44, P4 14:51 (open air, no bake; MAW reserves rewritten). XD-17, X8 and X9 are with
sub-agent -blv2 and the slot traps on D7, P1, P4 with -slots: their lines follow this section when they report.

**F87, D7's monsters nobody can reach (p4, p5, p7, p9, p11, p12; the flyers p2, p10 by D-217).** Cause: placement, not
the engine (no knock-back, no fall: the specks stand in the same places in a new game with the simulation held).
An open-air BLV is one room down to a safety floor at -6,000, a sky face; Map Studio stands a post on the highest
floor under it, so a post with no road or cloud under it goes to the safety floor. Ten of D7's 59 monsters stood
there: six golems (`d7/gen_objects.py monsters()` took each road group's middle on the ring's line; the roads n1, n5,
e1, e3, s1, s5 run 213-277 beside it, so the golem on that side stood 60-110 past the road's edge) and four Cloud
Dragons (the group "over the east causeway" lay 534 north of it; the lake road's was spread as an island group). The
generator printed "NOT ON A CLOUD" for all ten and went on. Fix: a road group is strung along its road's own line,
the two dragon groups are road groups (`level_generation/xeen_art/phase6/d7_design.py`), a post with no floor under it
or a walker within 128 of the void stops the generator, every flyer carries `leash: 1536` (D-217; the golems stay
`immobile`, D-1.2). Sites: `tools/xeen/check_open_air.py` over the 69 BLVs found D7's ten and no other post on a
safety floor (MAW's reserve copies included, none). New check **`tools/xeen/check_open_air.py`**: `post.void` (a
body's floor is a sky face or missing; every BLV, spawn markers and MAW's copies too), `post.rim` (a walker's body over
the void), `flyer.unleashed` and `flyer.high` (D-217), `arrival.void`, `arrival.edge`. D-217's dynamic half:
`level_generation/projects/xeen/common/gen_flyers_test.py <map>` writes `L4/playtest_flyers.yml` from the build (per
flyer group the immortal party 1,500 away for 40 s, 6,000 away for 40 s, every flyer reporting its place each second)
and `--judge <log>` applies the decision's measure to every sample. **With posts and leashes right the judge fails
on the height band**: D7's east-causeway dragons sink 396-431 under their posts' floor once the party stands 6,000
away on a lower cloud, and one goes 2,108 from its post in the chase; P1's fire elementals 227-231 under, P2's air
elementals 184-199 under (P4's octopods pass). That is D-217's rule 5: REQUEST RQ-1 below. Leashed today: D7 20, P1
25, P2 30 (P4's five were); X8's 58 and X9's 44 are in their generators and built by -blv2.

**F88.**
- D7 p6, p13 (the sky-barges): lane S's model. The gangway's sill (the bulwark cut down to z 4) lay in the plane of
  the gangplank's top and showed through it as a gilt wedge that moved with the camera. `level_generation/decorations/
  xeen_skybarge_claude/scripts/build.py` `GANGWAY_SILL` 1.0; the four barges rebuilt (0 inverted parts) and installed
  with `tools/install_model.py`. `check_faces.py` reads maps, not models: new **`tools/xeen/check_model_faces.py`**
  (`model.coplanar`: two parts of one mesh in one plane over each other, facing the same way), over the 64 models the
  decoration bindings name: the four barges (fixed) and four more kept as reported to lane S (the Throne of Legends'
  three, DD-13's cake; RQ-3). In `regressions.sh`.
- D7 p8: no pair of faces in one plane at the pin, on 3.5's map or today's (the same geometry there), and two captures
  3 units apart show no flicker. What stood there: the Rest Stop's hut with a side wall across DD-03's hatch plate,
  DD-03's arrival under its roof (Map Studio stood it on the roof, z 1,176), and dark-red tile joints every 128 on the
  plates' pale rims. `d7/gen.py`: `hut_place()` takes the first spot clear of hatches and arrivals (`hut_faults`),
  the plates are metal all round.
- D6 p8 (-odm): not geometry. The outdoor bake is made from the load state, so the land under the roofed whole castle
  is baked black and the roofless ruin shown by `evt:alamar_ruin` lets it show; the ruin's curtain wall also lay in
  the planes of the ruined gatehouse's joints (2 pairs, 24,064 square units). `d6/gen.py` `ruin_floor` (six hidden
  plate floors shown with the ruin), the ruin wall 112 thick. `check_faces.py` now reads each map's Lua and reruns
  every rule on the faces drawn after each event, with a new rule `staged.shade` (land under a roof at load that an
  event opens to the sky): on the 13 maps D6's castle (fixed), D1's mended rope bridge sagging into the water
  (fixed), and 16 lines kept in `check_faces.yml` (burned tents and blockhouses read as scorch marks; D5's lean-to,
  X3's ranger tents, X5's outpost tents pending). RQ-4 would end them.

**F89 (-blv).** P1 p1 and P3 p1, one cause: steep tops (crust skirts, scree feet, talus; normal z 0.47-0.70) whose
upright foot stood 4-20 over the lava or scree. The party never takes a steep face as its floor and steps through a
wall no higher than 50, so it walks on under the top, inside the solid, and cannot back out (walk probes on the old
maps; test wedges: a foot of 0, 16 or 40 lets it under, 56 and more stops it). `p1/gen.py` `LIP`, `edge_runs()`,
`batter()`; `p3/gen.py` `pull_fronts()`, `talus()`, `terrace_talus()`, the tree root's flare: feet 60-76, the slope
kept above. Sites P1 108, P3 104, all fixed. New check **`tools/xeen/check_slopes.py`** (`slope.low_lip`; `reach.rim`
for D-218) with `check_slopes.yml`; tests `tests/scenarios/xeen/p1_skirt_walk.yml`, `p3_talus_walk.yml`. Its findings
on D7 were mine to fix the same day: the capstone (below) and the roost's two crags stand on upright feet 64 high.
RQ-5 is the engine's side.

**F90.**
- D1 p8 (-odm): `entrance:dd02_tower` lay 192 inside the jail since the jail moved half a cell east (F49, 11-24);
  DD-02's generator spelled the point by its numbers. The point is (3072, 9216, 1152), in the lane between jail and
  tower; `dd02/gen.py` reads it by name from the installed D1 and refuses a missing name; DD-02 rebuilt and baked.
  New **`tools/xeen/check_arrivals_outdoor.py`** (`arrival.inside`, `arrival.in_wall`, later states too; named
  arrivals, every `MoveToMap`, table rows, transports, mirrors, Town Portal, edge spans): 13 maps, 0 errors (was 1);
  listed, not failing: 9 unused names inside solids and 22 `arrival.off_name` warnings (a dungeon's exit landing
  100-1,305 from the map's named arrival for it).
- D7 p14, p15: the planes' returns stood 64 to 480 from the void (the Earth Corner's 35 inside its rim). Now
  1,056-1,120 from it (`d7_design.py`); DD-02's and DD-03's roof arrivals (not live) 768 and 864. Each plane's Lua holds
  D7's numbers, so P1-P4 were regenerated after D7 (`pieces.RETURN` and `d7_return_lua` read D7's studio file).
  `check_open_air.py arrival.edge` (512): 0 errors, five kept with reasons (the rope's head, the sky door, Lucio's
  jetty, Blackfang's hatch island).

**F91.**
- D5 p4 (-odm): the Giants' Hall doors stood half-way up the hillside's foot (sill 250 over the hold's floor, the
  ground falling 100 away within 96). `d5/gen.py` `DOORS_NOTCH`. `town_fit_check.py` `doorways.foot_gap` and
  `doors.no_ground`: D5's doors and D6's two boarded mines, fixed; 0 on the 13 maps.
- D7 p1: the capstone hung 64 over its cloud while its porch and door stood on it. It stands on an upright gilt foot
  now (`CAP_FOOT` 64: with its sloping faces on the cloud the party walked up them, `reach.rim`).
- D7 p3: the Sky Lake's board from between two stalls to the row's south-west end. It is blank by D-58's D-7 (no
  lettered faces; the words show on hover): DECIDE 1.
- XD-17 p1-p3: causes found by -blv (each gable roof one 6-corner block that the studio folds into a valley; the
  "weed" is the engine's meadow grass under the well's prism); the rebuild is -blv2's.

**The deciders' answers.** D-216 (D6 p6), D-219 (D6 p7), D-215's outdoor locker, D-220's D6 part: done by -odm in
D6's one rebuild (`ALAMAR_TEX` to `xahull`, crowns back 128; `LEDGE_RUN` and the adit 512 x 448 x 256; `ch5`;
nothing in D6's generator for the weather). `door_check.py` `mouths.small` / `mouths.choked`: 12 findings on D4, X1,
X2, X4, X5, X7 held as pending lines (`MOUTHS_LATER`). D-221: D5's playtests pass on the installed map with the new
rows. D-217: above. D-218: -blv2. **Not started: D-214 (the Reflectors on X1, X5, X6, X7) and D-220's X7
atmosphere.**

**Pins resolved (24 of 29):** D7 p1-p15, D1 p8, D5 p4, D6 p6, p7, p8, P1 p1, P3 p1. Open: XD-17 p1-p4 (-blv2), X1 p32,
X7 p8, p9 (D-214, D-220).

**Checks.** `stale_bakes --check` 0; `build_world --check` 0 differ; `xeen_balance --check` 82 maps; audit 0 errors on
D1, D5, D6, DD-02, D7, P1-P4; every rebuilt map's playtests pass (D7 11 of 11, P1 10, P2 9, P3 7, P4 9; the flyers'
playtests as said); the ten outdoor gates on the 13 maps pass; `check_open_air.py` 0 errors but X8's and X9's
flyers; `check_model_faces.py --check` 0; `check_slopes.py` 0 errors (pending lines on other lanes' maps);
`regen.py --check` identical for every rebuilt map. Not run: the whole `regressions.sh`, the story segments through
the rebuilt maps.

**Pictures.** `output/xeen_fb/p10_outdoor/before/` (pairs and D7's `d7/`), `after/d7/` (29 shots, `sheet_final.jpg`),
`after/d7_stage/sheet_a.jpg`, `sheet_b.jpg`, `sheet_c.jpg`; `odm/after/pair_d1.jpg`, `pair_d5.jpg`, `pair_d6.jpg`
and sheets; `blv/shots/p1_before_stage.jpg`, `p3_before_stage.jpg`.

**Gate lines for regressions.sh.** Added: `check_model_faces.py --check`. To add: `"check_arrivals_outdoor.py
$outdoor"` in the outdoor loop; `"check_slopes.py --quiet"` in the dungeon gates' list and the two walk scenarios;
`check_open_air.py` once X8 and X9 are in.

**REQUESTS** (full text `output/xeen_fb/p10_outdoor/requests.md`).
- RQ-1 (A1): D-217 rule 5, a leashed flyer keeps to its height band (post z - 128 to + 1,024), holds its leash in
  pursuit and goes back to its post; closing test D7's `playtest_flyers.yml` with the judge at exit 0.
- RQ-2 (A1): `actor_visible.near.max_z` in the scenario runner.
- RQ-3 (lane S): the Throne of Legends and DD-13's cake, parts in one plane (`check_model_faces.py` KEPT).
- RQ-4 (bake, from -odm): BModel faces an event hides should not shade the terrain page
  (`tools/lighting/bake_outdoor.py`, cogs from `SetFacetBit(<cog>, Invisible, 1)`).
- RQ-5 (A1, from -blv): a body must not stand under a steep floor face (`IndoorMovementController.cpp`, the embedding
  floor test in the same sector too); needs a survey of MM6-MM8's steep faces over floors. D-240 (2026-12-01): a
  survey of MM6-MM8 only; an engine change follows only if their parties get stuck at such sites, else it closes.
- RQ-6 (studio, from -odm and -blv): `raiseDoorway` feet to the lowest land under frame and cheeks; a build warning
  for a named arrival inside a model's shell; a `top_heights` gable folded along its ridge or refused; no meadow
  density under a solid or a liquid top.

**DECIDE.**
1. D7's boards are blank by D-58's D-7. P5's are lettered by script (`xp5rest` and its family, D-56); the same script
   could letter D7's ten texts. Kept blank (the decision stands); my lean is to letter them.
2. The capstone on a foot in its cloud instead of floating 64 over it (L1's concept said "floating"): taken as the
   reading that is no fault; `CAP_FOOT` and one more constant float it again.
3. `arrival.edge` at 512, and five D7 arrivals kept nearer than that with their reasons.
4. D-216 measured the wrong way (-odm): `xahull` is the lighter picture, so the castle reads slightly paler against
   the sky (sky minus wall: keep 34.4 before, 29.9 after). Applied as written; options: accept, a darker hull tone,
   or the old texture with the stepped crowns.
5. `staged.shade` kept lines (burned things as scorch marks) against RQ-4 for all of them.
6. The 22 `arrival.off_name` warnings: every dungeon generator reading its outdoor arrival by name, as DD-02 now does.
7. Skirt and talus feet on P1 and P3 are upright bands 60-76 high until RQ-5.

**State at the stop (xeen-fb8-outdoor, 15:10; the orchestrator's stop for the usage limit).** No map of mine is
half-installed; I hold no lock. Sub-agents -blv2 and -slots were told to stop at their next clean checkpoint; what
they changed after this line is in their scratch folders (`output/xeen_fb/p10_outdoor/blv2/`, `sl/`) and the maps'
NOTES. For the follow-up agent:
- **Installed and done:** D1, D5, D6, DD-02 (baked), D7, P1, P2, P3, P4 (times above).
- **Generator changed, not built:** `x8/gen_objects.py` and `x9/gen_objects.py` (`pieces.leash_flyers(out)`, D-217:
  58 and 44 flyers). X9 also needs its Griffin at (13321, 15162) moved off the crag's side (`flyer.high`), X8 its two
  pending `slope.low_lip` cloud banks. Then `output/xeen_fb/p10_outdoor/tools/dg_runmap.sh x8 build` (and `x9`), and
  `check_open_air.py` joins regressions.sh at 0.
- **XD-17 (p1-p4 open):** `xd17/gen.py` and `xd17/places_l2.py` are being edited by -blv2 (roofs as two wedges with
  kit roof textures, a gravel round under the well, D-218's riser prisms along `G.FOOT`, the travel pyramid's foot);
  the installed map is still 11-25's. `regen.py --check xd17` shows how far the generator is from the committed L4.
- **Slot traps (`tools/xeen/check_slots.py`):** P1 one open at [1725.8, 5977.6, 87.4] (new since P1's 14:33 build:
  the gate fails) and 3 pending, P4 6 pending, D7 5 pending at the temple's roof level (z 3,088; likely unreachable
  tops: kept lines with the proof, not a rebuild); P4 also one pending `slope.low_lip` at (4530, -211). -slots works
  on them; `p1/gen.py` shows its edits, if any, against P1's NOTES.
- **Not started:** D-214's Reflectors (kit piece, X1, X5, X6, X7, four dark textures, `check_reflectors.py`; wait for
  `output/xeen_fb/p10_engine/D214_ROWS_READY`), D-220's X7 atmosphere (rain off, ash 50) in X7's same rebuild, with
  X1's, X5's and X7's pending mouths (`door_check.py MOUTHS_LATER`). Pins X1 p32, X7 p8, p9 stay claimed and open.
- **Engine requests open:** RQ-1 (the flyers' height band; D7's, P1's and P2's `playtest_flyers.yml` fail their judge
  until then, so those files are not regression playtests yet), RQ-2 to RQ-6 as listed.

### Dungeons, follow-up: F95 XD-07 and XD-11, the lift lines, the story through this round's maps (agent xeen-fb8-dungeon2, 2026-11-30; for A7, A8, A3)

Scratch `output/xeen_fb/p10_dungeon2/` (`tools/exp_build.sh` a rebuild and bake into a private root with the glare
measure, `tools/lift_lines.py` the one-off L4 edit of XD-02 and XD-03, `maps/<key>/` each map's cycle logs, `shots/`,
`logs/`). Every map went through xeen-fb8-dungeon's `pipe/runmap.sh` under its lock (regen or the committed L4, record,
build, audit, faces, drops, monster fit, slots, chest kinds, every playtest from the stage, install, bake under
`bake.lock`, MAW reserve, key NPCs, actor heights, stale bakes). Game 14:20:33, oymap 13:36:56. No C++ built.

**F95, the two pending over-lit rooms (resolved; `check_bake_glare.py` 0 over, 0 pending).**
- *XD-07, the west tower's foot* (35 % of its white ashlar `hcwall` at the bake's ceiling): one light of 1,000 in a
  room 1,024 square and 640 high; the west gallery beside it 14 %. `xd07/gen.py` `radius_of`: the foot 800, the
  gallery 720 (640 was tried first: the foot went dark, `shots/xd07_e1_sheet.jpg`). After: the foot 1 %, the gallery
  6 %, the map 0.7 % (was 1.6 %); profile unchanged (mean 90).
- *XD-11, the Sorceresses' quarters* (17 %, planks `hwr1wall` lime yellow): `dress.py`'s rule (0.55 of the long side,
  at least 800) is too much for narrow rooms; the reagent store (640 by 896) sat at 15 %. `dress.py` `ROOM_LIGHT_R`:
  the quarters 560, the store 640. After: both under 1 %, the map 2.4 % (was 2.8 %).
- Both rebuilt, installed and baked (audit 0 errors; XD-07 4 of 4 and XD-11 5 of 5 playtests); the two pending lines
  left `check_bake_glare.yml` (`pending: []`). The gate was already in `regressions.sh`. Pictures, before and after:
  `shots/xd07_e2_sheet.jpg` (the foot), `shots/xd07_e1_sheet.jpg` (the gallery), `shots/xd11_e1_sheet.jpg`; from
  `assets_dev` after the install `shots/after_sheet.jpg`.

**DD-17's low lift button said "rises" also when it sent the lift down (resolved).**
- Cause: both buttons `toggles: [lift:core]` (the low one calls the lift down when it stands at the deck), each with
  one fixed line. Nothing in the game reads a door's state from Lua, so the line goes by a map variable kept with the
  lift.
- Fix: `dd17/dress.py`: `lift_up`, flipped by both buttons, picks "The lift rises toward the deck." or "The lift
  sinks to the dial floor." (the same two strings, so their translations hold). `tests.py`: the main playtest checks
  the ride up's line, then calls the lift down with the low button ("sinks") and up with the high one ("rises").
- *Every site of its kind* (every event in the Xeen projects that toggles a lift or mover with a line naming a way):
  DD-17 2, **XD-02 5** (the hoist cage's click "rides up", the rim riders' lever "sinks down", the trestle's Turntable
  riders' lever "rolls back up", the east cart's click and its Turntable lever "splashes off down the drowned line")
  and **XD-03 1** (the escape shaft cage's click "creaks up the shaft"). XD-02 and XD-03 have no generator (their L4 is
  the source): `tools/lift_lines.py` gave each mover a variable (`hoist_up`, `trestle_out`, `east_cart_out`,
  `cage_up`) kept by every event that moves it (the neutral lines, "The hoist cable sings." and the like, stay and only
  keep the variable; XD-03's two call levers set it), and the events that name a way say the mover's two existing
  lines by the way it goes. No new string. DD-02, DD-12 and DD-15 send their cages by `opens`/`closes` (a fixed way,
  fixed lines: right); XD-11's and the others' toggles say no way.
- *Check:* rule `lift.toggle_text` in `tools/xeen/check_wiring_rules.py` (a toggle of a lift or mover whose fixed
  text, message or branch-free Lua line names a way): 8 errors before (DD-17 2, XD-02 5, XD-03 1), 0 after; the gate
  is in `regressions.sh` already (comment added).
- DD-17, XD-02 and XD-03 rebuilt, installed and baked: audit 0 errors (warnings 9 and 12 on XD-02 and XD-03), 7 of 7,
  3 of 3, 3 of 3 playtests. Picture: `shots/dd17_lift_sheet.jpg` (the low button with the lift down: "rises"; again
  with it up: "sinks").

**Story segments through this round's rebuilt dungeons (normal runs, each through `tools/heavy.sh 6`).**
- *Main story: all 52 segments pass* from a new game (the checkpoints were from 11-25, older than every map; so the
  whole chain was run, which covers FD-01 95, DD-15 69/73/85, DD-04 41, DD-16 71/75, DD-17 77, XD-19 83, FD-03 98,
  FD-02 97, XD-07 13-29/81/83/96, XD-11 35, XD-02/XD-03 05/07). Three stops, each another agent's intended change of
  this round, the steps updated (PLAYBOOK §5, case 4): **47** (and the poses of 51, 55, 59): D1's tower arrival
  moved out of the jail to (3072, 9216) (D1 p8); **85**: D-214's new Water Reflector line ("Behind its glass the water
  starts to run, backwards ..."); **87-95**: D7's plane returns moved in from the edge (D7 p14/p15: (-27904, 18176),
  (27936, 18208), (27904, -18176), (-27904, -18176)), six position asserts in 87, 89, 91, 93, 95. No STALE line (the
  chain wrote fresh checkpoints); PARTY lines show only lesser conditions (PoisonWeak, DiseaseMedium, Weak).
- *Side quests*: q-d1_gremlin_court, q-d1_gremlin_court_fight (DD-04), q-d26_megadragon (DD-17), q-f1_alister (FD-04),
  q-c3_the_tiara (XD-07), q-d16_gurodels_giants (DD-24) pass; **q-f2_dungeon_of_death** failed on FD-04's new shrine
  question (xeen-fb8-dungeon's FD-04 p2 line "... Whoever breaks it will be thrown out of the dungeon. Destroy?"):
  its assert updated, passes. Immortal runs ending with a member Unconscious (q-d1_gremlin_court, q-d16 since the
  People throw rocks) pass as the side-quest runner allows.
- *Promotions* (`--start`): **05_roxanne_table** (the only one entering these maps, XD-07) passes, with 11, 13, 31, 33.
  Two failures **not from this round's maps** (both maps last built 11-27; the promotions were last run 11-21):
  **21_kaiwu_pagoda**: on X5 the press at the pagoda door's pose hits the name face (event 62, "The Ninja Pagoda")
  instead of the door (event 61), so no entrance window; **35_voweless_oath**: in DD-08 the walk down from
  (-1984, 900, 896) to (-1984, 32, 448) ends on top at z 1,344 (DD-08's flights made solid on 11-27, check_stairs).
  The runner stops at the first failure of a block, so the blocks after 35 were not reached.

**End checks.** `stale_bakes.py --check` 0; `build_world.py --check` 0 differ; `xeen_balance.py --check` 82 maps;
`check_wiring_rules.py` 0 errors; `check_bake_glare.py --check` 0 over, 0 pending; `check_doorway_clear.py` 0;
`check_chest_refusals.py` 0; `check_actor_heights.py` 0; `regen.py --check` identical on DD-17, XD-07, XD-11.

**DECIDE (the cheaper-to-undo option was taken).**
1. XD-02's and XD-03's movers say the way they go (a variable per mover, existing lines) rather than one neutral line
   each (which would have needed new strings and lost their translations).
2. XD-07's foot at 800 and XD-11's quarters at 560 (by eye against the gate's 15 %: a dimmer foot, 640, read too dark).

**NEXT / REQUESTS.**
- (A3) promotions 21 (X5's pagoda door pose) and 35 (DD-08's stair walk) need their steps updated; then the blocks
  after 35. `--reload` runs of the main chain and side quests were not run this session.
- (orchestrator) no new string this session; the q-f2 and 85 asserts follow strings changed by others.

### Promotions: the chain through this round's maps (agent xeen-fb8-promo, 2026-11-30; for A3, A8)

Scratch `output/xeen_fb/p10_promo/` (`probe/` the DD-08 probes, `run*.txt` the runs). Game build-xeen 14:20:33
(release 2), no map built, no C++ built. Starts from `--start` of the main run's 15:02-15:15 checkpoints.

**41 of 41 pass** (normal, 15:37), no STALE line, no ISSUE, D-75 2 lines proven. Side quests q-c4, q-d14, q-d17 and
q-d17 voweless pass. Five segments stopped; all five are segment faults (steps older than the maps' 11-26/27
rebuilds), not map faults:

- **21_kaiwu_pagoda** (and **25**, the same pose): the pose at x 320 is from before D-180/D-203 made the pagoda's door
  the wall's seventh bay, a 160 leaf at x 113-273 (`oymap export` of X5: face 29, event 61, `hkm2d`). At 320 the
  press hits face 28, the window bay beside it (event 62, the building's name face). A player in front of the door
  hits the door: no X5 change, **no REQUEST to xeen-fb8-outdoor2**. Fix: the pose moved to x 193, the leaf's middle.
  q-c4 opens the door by `click(61)` and was not affected.
- **35_voweless_oath** (and **37**, written by `class_table.py`; q-d17 and q-d17 voweless had the same step): the
  stair is fine. A fresh-game probe walks from the drill hall to the west wall stair's head and down to 448, both
  ways (`probe/dd08_down.yml`). The fault was in the step "to (-1984, 900, 896)": it had no `z_tolerance`, and from
  (-1385, 926) the planner returns a partial route. That route ends at the same x/y on L4 (1344), reached by the
  Stair of Silence. The walk counts arrival on x/y only, so the next leg, "down to 448", started on L4. Fix (PLAYBOOK
  §6): a via point (-1550, 960, 896), then the head with `z_tolerance: 120, plan: false`. Applied to 35,
  `class_table.py` (37 regenerated; only 37 changed) and both q-d17 scenarios.
- **89_sandros_heart**: the culvert's first monster (DD-21 actor 10) now comes to the stair's foot and stood in the
  walk's way. The leg now fights it (`clear_hostiles: 1000`), as A8's DD-21 playtest does.
- **95_wizard_quarter** (and q-d14): F82 (DD-19 p1, 11-27) made the ward lamps snuff on a click with no question. The
  two `answer_input: Yes` steps were removed.

**Found, not fixed (DD-08, low priority, owner A8 or engine):** the path map does not join the two wall stairs'
heads (896) to the drill hall reliably. `oymap probe` reports a gap of up to 4 in the floor between a head slab and
the doorway: F83's `inset_x(..., 2)` leaves each head 2 short of its walls, including the drill-hall side across the
256 opening. The party steps over it at a walk, and `solve` and `audit --reach` cross it. The planner does not cross
it, and ActorPathRuntime uses that planner, so monsters too. From some drill-hall points (-1385, 926 west;
1385, 926 east) the plan ends on L4 above the head. A possible fix, which I did not build: in `dd08/geo.py`, keep the
head flush on the opening's side over the opening's span only (a 2-deep tab at y 832-1088). The tab's side face
below the sill would then sit back to back with the wall stair room's face, the fault F83 removed, so check_faces
has to judge it first. Not a player fault, so DD-08 was not rebuilt.

**End checks.** Promotions normal 41 of 41; `--reload`: 41 of 41 (15:47, 1,442 reloads, no member down). No map, table or Lua changed by this
agent (stale bakes and build_world are untouched).

**DECIDE (the cheaper-to-undo option was taken).** DD-08's head gap is reported, not rebuilt: the stair works for a
player, and the fix brings back a face kind that F83 had removed.

**NEXT.** (A8) DD-08 head gap above. (A3) After xeen-fb8-outdoor2's X5 rebuild, rerun 21 and 25: the pose follows
the door leaf at x 113-273.

### Outdoor follow-up: D-214 Reflectors, D-220 X7, D-219 mouths, XD-17, X8/X9, slot traps, D-217 flyers, gates (agent xeen-fb8-outdoor2 with sub-agents -blv, -slots, -mouths, 2026-11-30; for A5, A6, S, tools)

Scratch `output/xeen_fb/p10_outdoor2/` (`odm/tools/run.sh`, `tools/dg_runmap.sh`: the previous agent's pipelines,
copied). Every map below was rebuilt once with all its changes, its playtests and audit (0 errors) passed on a stage
before the install, installed with its bake straight after where it has one, and looked at in our own HUD-off captures.

**D-214, the Reflectors (X1 p32, X7 p9: resolved).**
- One kit function, `tools/xeen/kit_pieces.py reflector()`: a plinth 320 x 64 (64 more into the land) and a cap
  224 x 32 in `xahull`, a column 192 x 192 x 384 whose four sides each show one whole element panel. The studio's own
  boxes lay a picture one texel to a unit and building bays fit a picture only once per 256 row, so no studio form
  showed one whole 128 x 256 panel on a 192 x 384 side: the three pieces are small `.gltf` models the kit writes
  beside each L4 (`reflector_plinth/column/cap.gltf`, the studio's `from: {glb}`, H-44), materials `hull` and
  `panel` mapped by the structure's `textures`. Plinth and cap carry the column's event (`same_event_as`).
- Cold: `xcd<el>`; on (`m37.<el>`): `set_texture` to `xcore<el>`, the hidden glow decoration (rows 4071-4074) shown,
  the `humming` bed sound `sound:reflector_hum` (`"on": false` in `common/beds/<map>.yml`) switched by its
  `AmbientSound<n>`. `evt:reflector_state` on load; the click runs A3's hook first, then the same effects when the bit
  is set (`condition: {lua: 'XeenQuests.hook(...) or IsQBitSet(QBit(n))'}`).
- The four dark panels: `level_generation/projects/xeen/common/reflector_panels.py` (each core's measured window at
  30 % brightness, 40 % saturation, one +8 sheen; frame untouched; `--check`, `--sheet`), x4 masters in
  `assets_source`, x2 in `assets_dev`, registered in `source/textures.yml`, class `feature` by
  `tools/xeen/texture_classes_overrides.yml`, cooked (`cook_surface_textures.py --verify` 0).
- Sites: X1 (water, 15:44), X5 (earth, A6's, the bronze portal replaced; the lip's scatter rocks keep 320 clear, 15:47),
  X6 (air, 15:45), X7 (fire, 15:42), all with bakes. Each walk (`gen_walk.py`) sets m36.started, clicks, and asserts
  the bit and the glow shown (X7 also after its reload). New gate **`tools/xeen/check_reflectors.py`** (pieces, glow,
  state, click, hum number against ids.lock and the installed scene, 320 clear): 0 errors, in `regressions.sh`.
- Pictures: `shots/x7_stage_a.jpg`, `x1_stage_a.jpg`, `x5_stage_a.jpg`, `x6_stage_a.jpg` (cold, lit, lit at night),
  `x7_after.jpg`, `x1_after.jpg` (installed, baked).

**D-220 (X7 p8: resolved).** X7's atmosphere `ash: 50` (`x7/gen.py`); the row's `rain: false` is the engine agent's.
Capture at the pin's pose with ash falling: `shots/x7_after/01-x7_p8.png`.

**D-219, the pending mouths (`door_check.py MOUTHS_LATER` now empty).** Cause: the studio keeps a hill's land under a
buried mouth's shell, so the nodes behind the front stood over the floor; XD-16's footprint was 512 deep (its back
row, the crest, one node behind the front). Fix in each map's terrain words: the throat's nodes at the floor
(`heights.nodes`, X7's `land.MOUTH_PADS`), XD-16 1,024 deep, too-small mouths enlarged (X1's mine 448 x 384, its shaft
head 384 x 384; X5's warren 384 x 384 with its crest kept for XD-23's chimney arrival; X7's cleft 384 wide), XD-18's
mouth 640 wide. Measured worst over the floor: X7 256/154/320 -> 8/8/0; X1 78/87 -> 22/14; X5 56 -> 0; D4 80 -> 13,
X2 245 -> 16, X4 178 -> 22 (-mouths, installed with bakes 15:56, 16:03, 16:14). Pictures in
`mouths/shots/<map>_before.jpg`, `_stage.jpg` and `shots/x7_stage_b.jpg`, `x1_stage_a.jpg`, `x5_stage_a.jpg`.

**XD-17 (p1-p4: resolved, -blv, installed 15:25).** The riser of D-218 as rock blocks whose rise is computed over
the floor under each (`xd17/gen.py floor_under()`; -blv2's floor points broke the valley's 192-point limit and its
levels were refused), 640-848 high, the two strips that let a climb past it closed; roofs as ridge blocks in the
towns' kit materials, a gravel round under the well, the travel pyramid's foot. `check_slopes.py` no longer joins an
edge back onto a face that lies inside a solid there (compared on all 69 BLVs: only XD-17 changed). `reach.rim` 0.
Pictures `blv/pair_xd17_after.jpg`, `blv/sheet_after.jpg`.

**X8, X9 (-blv, installed 15:32, 15:37).** D-217 leashes built (58, 44 flyers); X9's second aviary griffin group off
spur 4 (`flyer.high`); X8's two cloud-bank lumps made walkable (runs per lump) instead of low lips.
`check_open_air.py`: 69 maps, 0 errors, 5 kept: in `regressions.sh`.

**Slot traps (-slots).** `check_slots.py`: 69 maps, 0 open, 5 kept, 0 pending. P4 rebuilt (16:09): the Tide Pool's
rocks upright-sided (its `slope.low_lip`); its 7 slot lines were the foot ledge under solid steps and columns, not
traps. `check_slots.py` reads a top edge inside a solid as closed and a slot that widens to 80 as open (self-tests
added; the world run adds nothing). P1: the bridge end and the vent disc kept with walk probes (the party walks out);
D7: four sites gone under the widening rule, the temple parapet kept with a reach proof (no floor above 1,920 reached
from all 18 arrivals; parapet 3,088).

**D-217 flyers on release 4 (RQ-1).** Judges on the installed maps: D7, P2, P4, X8, X9 0 samples outside the band.
P1's east Crucible elementals were spread from a point that put one 83 inside the ring's outer edge, on its rim 4 over
the glass (post under its floor): `p1/gen.py MOVE_GROUP['pop:arena_east']` to the middle of the ring's east half; P1
rebuilt and installed 16:30 with 10 of 10 and its judge at 0. `gen_flyers_test.py --installed --export` judges
against the installed map; all six maps' flyers playtests and judges are in `regressions.sh`.

**regressions.sh lines added.** `check_arrivals_outdoor.py $outdoor` (outdoor loop), `check_slopes.py --quiet` (BLV
gates), `p1_skirt_walk.yml`, `p3_talus_walk.yml`, `check_open_air.py`, `check_reflectors.py`, the flyers block (D7,
P1, P2, P4, X8, X9). `bash -n` after each edit.

**Checks.** `stale_bakes --check` 0; `build_world --check` 0 differ (`gen_towns` rewritten once: X7's cleft entrance
moved 10 in `trainer_places.txt`); `regen.py --check` identical for X1, X5, X6, X7 (and the sub-agents' maps);
`check_reflectors`, `check_open_air`, `check_slots`, `check_slopes`, `door_check` (13 maps) all 0.

### Final story runs: every set on release 4 and the maps after "Outdoor follow-up" (agent xeen-fb8-final, 2026-11-30; for A3, A8)

Scratch `output/xeen_fb/p10_final/` (`*.txt` the runners' output, `*_report.md` copies of the reports, `probe/` the
probes of reload 45 and 85). Game and oymap 16:18:59 (release 4); maps as installed by 16:30. No map, table, Lua,
generator or C++ changed; each runner through `tools/heavy.sh 6`, at most two game processes at once.

| Set | Normal | `--reload` |
| --- | --- | --- |
| Main story (from a new game, 17:06) | 52 of 52 (45 and 85 twice more after their edits) | 52 of 52 (4,409 reloads; 45 and 85 rerun after their edits, the chain continued from each) |
| Promotions (`--start` from the main run's 17:06-17:15 checkpoints) | 41 of 41 (21 and 25 on the rebuilt X5 pass) | 41 of 41 (1,442 reloads) |
| Side quests | 71 of 71 (q-d28 after its edit, twice) | q-d28 only (it changed): pass |

No STALE, ISSUE or BLOCKER line in any report. CONVENTION lines unchanged: 83's four stat gates; promotions 25's and
51's D-75 prerequisites (both proven) and 67's tax gems; side quests' gem fees. The PARTY lines show only lesser
conditions (PoisonWeak, Weak, DiseaseMedium). The new Reflectors on X1, X5, X6 and X7 kept their event ids (79, 119, 43,
37). 85's clicks, lines and payouts pass unchanged.

Steps updated (three, each a test file; read `git diff` first, others' changes kept):
- **q-d28_cyranos_tribble** (normal): the spent bed's "Nothing here." has been on the status line since `q-d28.yml`'s
  `else_status: true` (fb1f1059f1, 11-29, check_empty_prompts); the scenario still asserted a window. It now asserts
  no window and reads the status line. Intended, not a fault.
- **45_castleview_sewer** (reload only; DD-01 unchanged since 11-27): the walk from (-256, 450) to the hatch
  (0, -1000) circled at (0-60, 110-256) for 30 s. That happened twice and in a probe without the last reload. In the
  reload run the party arrives at (-261, 500); there the path map's route (46 waypoints) loops. From (-254, 510), the
  normal run's arrival, the route (47) passes. The drain is open, so a straight walk arrives in 1.9 s
  (`probe/p45c.log`). Fix: `plan: false` on that leg (PLAYBOOK §6, planner traps).
- **85_reflectors** (reload only): the run ended with member 0 (in a probe, member 2) Unconscious at X5's Earth
  Reflector. Probes clearing by distance bands after the payout (`probe/p85d-g.log`) found one hostile 4,000-5,000 off
  that does it: X5's Giant (monster 11081, "Uncon" on hit, actor 61 at (-9216, -12544), group 34). The `actor_count`
  probe confirmed him. He walks up during the ~20 reload settles there. The normal run is too short for him to arrive.
  The actors are those of the committed scene. Fix (D-82, fought first): the ledge clear is 6,000 instead of 4,000.
  That kills the Giant (5,690 off the ledge pose) and one more of the outpost's Cyclopes (4,016). Normal and reload
  pass; 87-99 were rerun in both modes on the new checkpoint.

**Found, not fixed (low priority, not a player fault):** DD-01's path map routes a loop from (-261, 500) towards the
hatch at (0, -1000) (`output/xeen_fb/p10_final/reload45_fail1.log`, `probe/p45b.log`). The walker circles around
(0-60, 110-256) and dips to z -16 at y 111. Monsters use the same planner (ActorPathRuntime). Owner: A8 or engine, if
monsters are seen stuck in that drain. No REQUEST is needed for this round: no map or game fault blocked a story step.
