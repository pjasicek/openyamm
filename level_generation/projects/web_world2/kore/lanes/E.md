# Lane E: Engine and Map Studio

Kore's production, 2026-12-04. Paths are from the repository root; `kore/` stands for
`level_generation/projects/web_world2/kore/`. An "item" is one entry of the baseline's three engine lists, named by
its id (W-1, S-4, E-1, M-2). To "publish" is to copy a tested binary to where the other lanes run it from.

## 1. Mission

Build every C++ engine item and every Map Studio item the baseline and plan section 10 ask for, each with a test, a
written contract and a proof that MM6 to MM9, Xeen and Hesper play and draw as before. Build each item in its wave
of plan section 8; until it lands the other lanes use its written fallback, so no lane waits for you. Keep the game
and Studio builds every Kore lane runs, and publish a binary only when it is tested.

## 2. Read first

1. `AGENTS.md` ("Build, Test And Run", "Architecture", "Coding Style") and `CLAUDE.md`.
2. `kore/PLAN.md` sections 5 (the rules, all binding), 7, 8 and 10; `kore/PLAN_FRAME.md`.
3. `kore/DECISIONS.md`: K-15, K-19, K-20, K-22, K-24, K-27, K-30.
4. `kore/baseline/systems/BUILD_ORDER.md` and `kore/baseline/world/SLICE_0.md` (the fourteen proofs, P1 to P14; P14 is the decks' 180 grid, K-33).
5. The three lists, each to its last section: the later sections ("Revision 2", "Rulings K-15 to K-30") overrule
   the tables at the top. `kore/baseline/world/ENGINE_WORK.md` (W-1 to W-12),
   `kore/baseline/combat/ENGINE_WORK.md` (E-1 to E-8), `kore/baseline/systems/ENGINE_WORK.md` (S-1 to S-14, M-1, M-2).
6. `kore/lanes/E_ITEMS.md`: your work list. For every item: files, contract, test, fallback, proof, engine guide.
7. `openyamm-studio/README.md` ("Build and test" and the lists of words) and `devdocs/map_studio/HANDOFF_LEAD.md`.
8. `tests/scenarios/README.md` (scenario steps and asserts; unknown keys are errors).
9. Hesper's engine lanes in `level_generation/projects/hesper_hive/lanes/`: `E.md` ("Interfaces": the shape of a
   published contract), `K1.md` (four proofs of no change), `KI.md` (a feature hidden when its world is absent),
   `HR.md` (baselines before a change), `ES.md` (its log: publishing by copy and rename).
10. `devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md`, rows CO-111, CO-113 and CO-222.

## 3. What you own, and what you never touch

You own: the C++ and shaders of your items under `game/`, `engine/` and `core/`; the Map Studio sources, schemas and
tests of your items under `openyamm-studio/`; `tools/lighting/bake_outdoor.py` and `land_shade.py` for W-9; unit
tests in `tests/`; your scenarios and `run_without_kore.sh` in `kore/tests/engine/`; the build trees `build-kore/`
and `openyamm-studio/build-kore/`; the published binaries in `output/kore/bin/`; `output/kore/locks/` (you make it;
everyone locks there); scratch in `output/kore/E/`; `kore/lanes/E_STATE.md`.

You never touch: `assets_dev/worlds/kore` and every data table (lane W's `build.py` writes them); any Lua (lane W);
Studio map projects and maps (lanes O and D); engine tables in `assets_dev/engine/` (a world's rows go in the
world's own file, read only when it exists); other sessions' build trees (`build/`, `build-hesper/`, `build-xeen/`,
`build-mx/`, every other `openyamm-studio/build*`); the co-op protocol; M-1 (CO-113), CO-111 and CO-222 unless
nobody holds the co-op lane when wave 2 starts (plan section 9); Vulkan builds. S-7 is lane W's data; you only
check it in the game.

## 4. What you get from other lanes, and what they wait for from you

| From | What | Until it exists |
| --- | --- | --- |
| W | The package skeleton in `assets_dev/worlds/kore`, the ids, both planets' `web_of_worlds` data with M-2's keys, a finished-campaign save; how the base mounts worlds and packaging picks them (plan 10.3) | A stand-in `kore` world in a test mount or fixture root (section 6) |
| T | The three chart discs, one picture for a choice box | Flat stand-in textures |
| D, O | The verdict of each proof of slice 0; the first map that uses each Studio word | Your own fixture project per word |
| C | The stand-in rows; the Sower with `missile_spawn` | An engine row in a scenario |
| The co-op lane | M-1, CO-111, CO-222 | None gates a slice |

| To | What they wait for | Their fallback |
| --- | --- | --- |
| W, L | W-1, S-1 to S-5, S-8, S-10, S-11, S-13, M-2, E-5; the mount switch if none exists; the busy voice queue; shield rules for a second world | Written per item in `E_ITEMS.md` |
| D | W-1 indoors, W-10, W-12, W-7, W-6 | The same |
| O | W-1 outdoors, outdoor sketch actors (plan 10.6), W-9; the engine side of a 180-cell map if P14 finds a fault | The same; lane C's stand-in rows (proof P13); the decks back at 160 if P14 fails |
| C | E-1, E-3, the verdicts of E-4 and E-6 | The same |

**Code before data** (plan rule 7): the game refuses unknown keys (`checkKeys` in `game/outdoor/WeatherModel.cpp`),
so a key used early stops every older binary, other sessions' too. A key is free once `E_STATE.md` lists its item
as published.

## 5. Work, wave by wave

Sizes (S, M) are the baseline's. Build in the order given. You wait for nobody: where an item waits on a proof's
verdict or on another lane's row, test on a stand-in and go on.

**Wave 0. Closes at G0.** Before item 1: configure both trees, build the unedited sources, run both suites and
the release scenarios (their failures today are other sessions', and your baseline), publish the three binaries
so the other lanes leave `build/`, and write `run_without_kore.sh`.

| # | Item | Size | Needed by | Done when |
| --- | --- | --- | --- | --- |
| 1 | W-1 a held hour per map, both runtimes | S | P7, P10; no fallback | Unit cases, two scenarios, then P7 and P10 pass |
| 2 | A switch that keeps a world out of the default mounts and releases (plan rule 9, 10.3: every world folder mounts today, so it is needed), right after W-1 | S | Lane W's skeleton, in the private root `output/kore/root/` until this lands | A default run and a release package leave Kore out; Kore absent |
| 3 | S-5 shared scripts; S-13 `evt.TownPortalRefusal()` | S, S | Build-order step A (K-22) | Unit cases; a fixture world runs a function of a shared script |
| 4 | W-12 a walker placed in the air | S | P5 (K-19 tries both forms of the drop) | Unit case; P5 can run |
| 5 | W-10 Studio `dormant`; outdoor sketch actors with `dormant`, `patrol` and a height (plan 10.6) | S, S | Slice 1; hung rows, deck ambushes | Studio cases; fixture maps wake a group, walk a patrol, hold a row up |
| 6 | S-1, S-2, S-3, S-4 the choice box family | S each | Lane W's Cradle Lua | Unit cases; captures beside the mock-up |
| 7 | E-1 `missile_spawn` | S | Slice 1's Sowers | Unit cases; a scenario indoors and outdoors |
| 8 | S-10 a death point per area; S-11 the first greeting | S, S | Wave 3; M-2 | Unit cases |
| 9 | M-2 the star chart with every planet | M | Reaching Kore from the chart | Kore is picked and travelled to; Hesper alone looks as today |
| 10 | The voice queue drops a reaction when busy (10.6); shield rules for a second world (10.18) | S, S | `Kore.react`; `kore_alone.yml` | Unit cases; or the shields go to a decider |

On call for G0: lanes D and O run the proofs; a failure with an engine cause is yours and goes before the next
unstarted item. The known candidates (S-14 after P6, a seam overlay after P11, a textured flake, faults under glass
in P1 to P3, the long lift of P8, an estimate for more land sets) are a table in `E_ITEMS.md`.

**Wave 1. Beside slice 1; closes before wave 2 starts.**

| # | Item | Size | Done when |
| --- | --- | --- | --- |
| 1 | W-9 outdoor destructibles (K-15), four parts in this order: the indoor contract on ordinary outdoor maps; trigger volumes with an event; Map Studio's `destructible` and trigger volume; the bake | M | On a fixture deck a panel breaks, shows its title, runs its event once and stays broken over a save and a refill; a volume fires; the land shade leaves with the structure; a guest sees it. Then lane O adds the 18 panes and the Fall's ice block, and lane C retires its eleven stand-in kinds |
| 2 | S-8 a world may add reagents | S | Unit cases (needed by wave 2) |
| 3 | E-5 a world's own projectile bindings (plan 10.4) | S | Unit case; lane W's build leaves the shared writer |
| 4 | E-4 (a test): the `mm9_ai` flier on a row that is not MM9's, outdoors | S | An arena scenario, then lane W's first pruner |

Also M-2 with lane T's real discs. On call for slice 1's turn-based play (K-24): the known risk is the
Heliostat's 2.4 s beam against the turn engine's one-second limit, and its written remedy is data.

**Wave 2.** W-9 across Firstleaf (38 structures; G2 needs them real). Then, ahead of wave 3 (plan section 8): W-7
Studio `follows` for water (S to M), W-6 Studio `spin` and `bodies` on a turning mover (S), E-3 `onChargeEnd` (S).
If nobody holds the co-op lane when the wave starts, M-1, CO-111 and CO-222 are yours (plan section 9).

**Wave 3.** First real uses, and their fixes: W-7 in D09, W-6 in D08 and D12, E-3 with Old Share, S-10 on
Lastleaf, W-9 on Lastleaf (23 structures). E-6 (a test): attach and detach on the Seven-Crowned.

**Wave 4.** No new item. The release of W-1 at the ending (the sky's snap inside the cinematic's fade), the third
state of M-2, W-6 on D14's orrery, the long lift in D13.

**Wave 5.** No new item. The engine half of G5's release check: every row of the proof table in section 6 once
more, on the last published binary. Help to the co-op lane: the page it sends a guest must carry S-3's eight rows
and S-4's title and picture.

Not yours or not built: W-2, W-5, W-8, W-11, S-6, S-9, S-12, E-2, the box trigger of W-10 (`E_ITEMS.md`, last
section).

## 6. How

**Build trees.** `build/` is shared by every session and relinked under running games, as are Hesper's and
Xeen's trees. Yours:

```
# once; the options of build-hesper/CMakeCache.txt: Release, no asset cooking (its default is ON), build/_deps
mkdir -p output/kore/locks output/kore/bin output/kore/E
cmake -S . -B build-kore -DCMAKE_BUILD_TYPE=Release -DOPENYAMM_COOK_ON_BUILD=OFF \
  $(grep -E '^FETCHCONTENT_SOURCE_DIR_[A-Z0-9_]+:PATH=/' build-hesper/CMakeCache.txt | sed 's/^/-D/')
cmake -S openyamm-studio -B openyamm-studio/build-kore -G Ninja -DCMAKE_BUILD_TYPE=Release
# every build: one at a time, memory-capped
flock output/kore/locks/build.lock tools/heavy.sh 24 cmake --build build-kore --target openyamm -j16
flock output/kore/locks/build.lock tools/heavy.sh 24 cmake --build openyamm-studio/build-kore -j 12
```

The configure lines were derived from the existing trees and not run: check them at first use. Other targets:
`openyamm_unit_tests`, `openyamm_runtime_tests`, `openyamm_model_texture_cook`. Build only what the change needs.

Racing. The sources are shared: finish a header edit before a build starts, never stop with the tree not
compiling, and keep new state out of widely included headers (`Party.h`, `GameplayUiController.h`). A crash in
code you did not touch is first a stale object: touch the header and rebuild.

**Publishing.** Other lanes run `openyamm`, `oymap` and `openyamm_model_texture_cook` from `output/kore/bin/`
(plan rule 6). `tools/install_model.py` cooks with `tools/cook_models.py`'s default cooker in `build/`: give it a
pass-through in wave 0. Write `<name>.new`, then rename it over the old file; note its hash and its items in
`E_STATE.md`. The game reads compiled shaders from `build-kore/runtime/shaders` whichever copy runs: build a shader
change only when it is ready to publish.

**One item, start to finish.** (1) Read its entry in `E_ITEMS.md` and its section of the baseline. (2) If it
draws something or changes a loader: build the unedited tree, copy the binary to `output/kore/E/<item>/before/`
and take the "before" captures and hashes now; without git there is no later way to get them. (3) Write the unit
case, then the change. (4) Focused tests while iterating; the full proof once. (5) Publish. (6) Write the contract
in `E_STATE.md`: key or signature, one example, the test's name.

**Proof that nothing else changed.** Every item is opt-in by data only Kore carries: without the key the code
takes the old branch, and a unit case says so. Then, by what the item touches:

| It touches | Run |
| --- | --- |
| Any C++ | All of `openyamm_unit_tests` and `openyamm_runtime_tests`; the 16 scenarios of `tests/scenarios/release/scenarios.txt`; `tools/xeen/regressions.sh <game> <unit tests>` (MM6 to MM9 and Xeen). A failure the "before" binary shares is another session's: report it |
| A loader or table | Every shipped file of that kind still loads with the same result (K1's round-trip method) |
| Anything drawn | Captures with both binaries: MM6 `oute3.odm`, an MM7 and an MM8 town, an MM9 open-sky map, a Xeen map, Hesper's Cinder Reach. Two runs of one binary differ in wind, water and clouds: compare the pixels on which each binary agrees with itself (K1). A shader change leaves every other compiled shader byte-identical |
| Hesper's own (W-1, M-2, S-5, S-11, S-13) | `level_generation/projects/hesper_hive/tests/web_of_worlds.yml` and `weather_and_sky.yml`; lane W re-runs Hesper's route once (K-22) |
| Map Studio | `oymap_tests`; `OYMAP=openyamm-studio/build-kore/oymap openyamm-studio/tests/build_map_parity.sh` (classic maps byte for byte) |
| The bake | `tools/lighting/test_land_shade.py`, `test_bake_geometry.py`; a map without destructibles bakes to its installed bytes, in scratch; `tools/lighting/stale_bakes.py` lists nothing new |
| What a guest sees | `OPENYAMM_BIN=<game> tests/scenarios/coop/run.sh`, plain and with `COOP_LINE="40 10 0"`; a gap left open is a row in `MULTIPLAYER_OPEN_ITEMS.md` |
| Kore absent | `kore/tests/engine/run_without_kore.sh` (wave 0, after `level_generation/projects/hesper_hive/tests/run_without_hesper.sh`; lane W runs it too): the release scenarios on a root without `worlds/kore`. One check at load, nothing per frame |

**Tests.** Unit cases are doctest, in `tests/<Area>Tests.cpp`, registered in `tests/CMakeLists.txt`; add to the
area's file when it has one. Parsers are fed YAML text and need no Kore. A scenario needs a world: try a test
mount first (`--extra-mount`, as `tests/scenarios/scene_overlays/` does); if a world that exists only in the mount
is not found, make a fixture root as Hesper's lane E did (`output/hesper_hive/E/make_fixture.py`), its script kept
in `kore/tests/engine/`. A new assert key goes into the scenario loader's lists in the same change.

**Map Studio.** A new word is a schema entry with its description (`openyamm-studio/schema/`), the lowering or
build code, a case in `openyamm-studio/tests/`, and a line in the README's list of words; then
`node schema/rpc/gen.mjs --check`. Studio takes the list of `evt` functions from `game/events/EventRuntime.cpp` at
build time: after a new one (S-1, S-2, S-13) rebuild Studio and update
`openyamm-studio/schema/rpc/contract/expected/tool_methods.json` in the same change.

**What went wrong on Hesper.**

- Lane E paused with its features "written; untested". Say per item which of written, built, tested, proven,
  published it is.
- A table column reached the shared root before its parser and broke every Hesper run until it was taken out
  (KI). Code before data; try new data on a private root first.
- Save version 203 was already taken by another session's uncommitted work (KI). Read the live number in
  `game/maps/SaveGame.cpp` when you need one, and write it in your state.
- A scenario with a hit-rate threshold failed once and passed when rerun (HR). Assert states and counts.
- Hesper's liquids, appended to an engine file, would have made thirteen Xeen bakes stale (HR). A world's rows go
  in the world's own file (E-5, S-8).
- Headless picking differed from the desktop's (E). Anything drawn or clicked also gets a desktop capture.

## 7. Checks before you say done

- The item's unit cases and scenario pass and its rows of the proof table were run; logs in
  `output/kore/E/<item>/`.
- `E_STATE.md` holds the contract and the published binary's hash.
- A new `tr()` text is in the templates (`tools/l10n.py extract`, `check`); Hesper's status words survive M-2.
- You looked at a drawn item yourself, side by side with its mock-up or its "before".
- At each gate: the tree compiles, both suites pass, and nothing is "written, untested".

## 8. Budget and logging

No Meshy and no ElevenLabs credits; nothing of yours goes in `SPENDING.md`. Your cost is heavy jobs (plan rule 3);
you hold one of the three heavy slots. Keep every proof's command and log beside its result.

## 9. Your state file

`kore/lanes/E_STATE.md`, as plan rule 20. **State** names the published binaries with hash and time; **Done**, per
item, its stage, contract, test names, logs, captures and any save version taken; **Requests** go to W (keys now
free), D and O (words ready, verdicts awaited), the co-op lane and the orchestrator; **Stand-ins** are the
fallbacks other lanes use because an item is not published.
