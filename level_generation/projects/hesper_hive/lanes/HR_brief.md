# Lane HR: Hesper into assets_dev, cooked and release-ready (2026-11-27)

The user: "Once you are done, bring hesper into assets_dev, cook all textures and basically prepare everything for a
release." This reverses H-67 and MAP2_PLAN's "Hesper stays out of shipped releases". Record it as DECISIONS.md H-104.

Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md first:
- heavy jobs: a C++ build is `tools/heavy.sh 24 ... -j16`, a game run cap 6, a Blender bake 16;
- game runs, process killing;
- 3D models only through `tools/install_model.py` from `assets_source`;
- icons rules;
- stale bakes before a release;
- no Vulkan builds;
- no git: do not stage or commit anything; the user commits.

Also read:
- `packaging/RELEASE.md` and `UPDATER_PLAN.md` (content packs, profiles);
- `tools/package_runtime_assets.py`;
- the cook tools in `tools/` (`cook_*`, `cook_android.sh`, `tools/cook/*.yml`);
- devdocs/hesper/README.md and HANDOFF.md;
- the memory note on hard links. `assets_dev` files share inodes with `output/` mirrors: never edit in place; write a
  temporary file and rename it.

## Where Hesper lives now

- **Source:** `level_generation/projects/hesper_hive/`. `build.py` (read its docstring and `sync`) builds the runtime
  root `output/hesper_hive/root`.
- **Root links:** the stock campaigns, languages and the five worlds link to `assets_dev`. `worlds/hesper` is a real
  folder (tables, art, audio, models, maps installed by `oymap`).
- **Private `engine/`:** hard links to stock files plus Hesper-only additions:
  - Hesper's terrain materials;
  - the icon package policy line `worlds/hesper x2`;
  - `liquids_hesper.yml` appended to the liquids;
  - `texture_frames_hesper.txt` appended to the texture frame table;
  - MAW's Hesper balance and item bases (H-43, `world/source/maw_balance.yml`, `maw_item_bases.yml`).
- The engine C++ changes of today's lanes (MG, ES and earlier) are in the working tree and built into `build-hesper`.
  `town_portal.yml` is already in `assets_dev` (lane ES).

## The task

1. **Make `assets_dev/worlds/hesper` the world package**, as `assets_dev/worlds/xeen` is for Xeen. Mount it the way
   the base mounts worlds: manifests, which worlds mount, and whether a new game can start there (Hesper is reached
   through the Web of Worlds, not started).
2. **Move every private-engine addition** into its proper `assets_dev` place:
   - a world contribution where the engine supports one;
   - an opt-in engine data entry otherwise.
   
   MM6-MM8, MM9 and Xeen must behave exactly as before. Keep existing frame-table row indices. MAW's Hesper data goes
   into the MAW ruleset package the way MAW's MM9 data does (devdocs/maw/MM9_SUPPORT.md).
3. **Models:** every Hesper model in the root must come from an accepted GLB in `assets_source` installed by
   `tools/install_model.py`. Check that the sources exist for every installed model. List any model that has no
   source, and don't copy runtime GLBs back.
4. **Make the Hesper build target `assets_dev`.** The world's source of truth stays in `level_generation`, so a rebuild
   writes the package into `assets_dev/worlds/hesper` (and the engine contributions). `output/hesper_hive/root` stays
   usable for lanes, as a root that links `assets_dev`, or as it is if that is simpler. Document it in the project's
   README/HANDOFF and MAP2_PLAN.
5. **Cook every texture** for both content profiles, as the other worlds are cooked:
   - **Desktop:** BC7 and whatever `tools/cook_*` produce (model textures, surface textures and x4, sprite atlases,
     effect, UI and sky textures).
   - **Android:** `tools/cook_android.sh` ETC2/EAC (the user asked for all cooks). Every Android cook must verify.
   
   Run cooks through `tools/heavy.sh` with their caps, at most two heavy jobs at once.
6. **Bakes and texts:**
   - `tools/lighting/stale_bakes.py` on `assets_dev` must list nothing; re-bake what it lists.
   - Run `tools/l10n.py extract` and `check` for the Hesper and engine texts. New lines include "Cut from the
     {monster}: {implant}." and the Lantern lines.
   - Hesper's `tr()` text must reach the language templates the way other worlds' does.
7. **Packaging:** `tools/package_runtime_assets.py` must pack Hesper into both profiles (desktop and android, with the
   desktop-only BC7 left out of Android as for the others). Run its tests. Do a local pack of both profiles if the tool
   allows a dry or local run, and report the Hesper pack sizes.
8. **Checks on a plain `assets_dev` root**, the way a release runs (`build/` or `build-hesper` binary, no
   `output/hesper_hive/root`):
   - the release scenarios (`tests/scenarios/release/scenarios.txt`);
   - unit and runtime tests;
   - MM7/Xeen parity (3 of 27 are the known Xeen inn drift);
   - the Hesper suite and both campaign routes against `assets_dev`;
   - windowed loads of Kreegfall, Vharakesh, D08 and D14 with 0 load failures;
   - a check that MM6-MM8 start and play without Hesper changing them, including a new game and an MM6 map load.
   
   The Android cooks should also verify on the Android profile if a local check exists.
9. **Write a release-prep report** in `lanes/HR.md`:
   - what is in `assets_dev` now;
   - the cook counts and sizes;
   - the pack sizes;
   - test results;
   - and, for the user, a proposed commit split: engine code, `assets_dev` Hesper package, cooks, languages, tools and
     guide. Group it like the v3.5 commits; see `git log` around 2c90a9df4d..e563f64d40.

## Coordination

- Start only after the orchestrator's go. Lane HF must finish its install first. Before that, read and plan only.
- Use `flock output/hesper_hive/world_install.lock` around any change to the shared root or the Hesper build.
- Other sessions work in this repo:
  - openyamm-4e on the guide (`tools/oy_guide`, `tools/mm678_site`);
  - others on MM9 and Xeen.
  
  Touch only Hesper's paths and the specific engine data files Hesper needs. If a shared engine table must change,
  list it in the report.
- You may run up to two sub-agents of your own: cooks, and checks.

Report to the orchestrator in under 450 words: what moved, the cooks, packs, tests, the proposed commit split, and
anything left open.
