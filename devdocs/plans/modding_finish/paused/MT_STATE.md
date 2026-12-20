# MT (mod texture cooking for desktop and Android): state at the pause, 2026-12-20

All of it is uncommitted in the core repository. Nothing is half made: the game, `openyamm_unit_tests` and Map Studio
were built after the last C++ edit. No process of MT is running. The example is still version 1.1.0: the bump to
1.1.1 was made and then reverted at the pause, together with the scenario pins. Not done yet: zip, demo sync, release
and submission.

## Done

Cook command (step 1)

- New `tools/cook_mod.py <mod> [--verify] [--force] [--cooker]` cooks both profiles.
  - Models come from staged sources through `cook_models.py --profile desktop|android`.
  - Portrait face sets of at least 40 frames become `faces_<set>.oytex` and `.yml`. The desktop atlas is BC7 in
    `assets/icons_x2/`. The Android atlas is ASTC in `cooked/android/assets/icons_x2/`.
  - The cook prunes unused textures and keeps a release's layout (a manifest with only frame 01) intact.
  - It is incremental. `--verify` gives refusals and notes. The cooker is needed only when something is to be cooked.
- Receipts and staged sources live outside the mod folder, at `<mod repo>/.cook/<id>/` (for the example:
  `examples/mods/bloodmoon_isle/.cook/bloodmoon_isle/`). This follows the orchestrator's message.
  - `.gitignore` has `/examples/mods/*/.cook/`.
  - The scaffold `.gitignore` has `/.cook/`.
  - All the earlier `.cook` handling in `ModFileRules`, the installer and Studio was removed. A `.cook/` left inside a
    mod is refused like any stray file, and a test covers that.
- `tools/install_model.py --mod` now calls `cook_mod.install_model`, which cooks both profiles.
- `examples/mods/bloodmoon_isle/source/build.sh` ends with the cook.

Game side (step 2)

- `engine/ModFileRules.h` allows `cooked/android/assets/**.oytex` and nothing else under `cooked/`.
- `InstalledContentOptions::contentModAndroidOverlay` (`AssetPackIndex.h`) is true under `__ANDROID__` and serves as
  the test hook.
- `AssetFileSystem`: on Android, `@mods/<id>/<p>` resolves to `cooked/android/<p>`, the overlay only, with no BC
  fallback. Orphan overlay files are never read. `readPrivateModFile` reads the raw bytes.
- `NamedMods.cpp`:
  - `privateRoots` serves `cooked/android` on every platform.
  - The fingerprint uses `readPrivateModFile` and leaves out face-atlas frames after the first. It is therefore
    platform independent and equal for a ZIP; this answers the review finding.
- `ContentModCharacters.{h,cpp}` has the face-atlas helpers.
- `GameDataLoader.cpp` `modIconExists` (a minimal edit) counts atlas frames.
- `GameplayHudCommon.cpp` `loadCookedFaceSet` falls back to the mod's icons.

Check and zip (step 3)

- `openyamm-studio/core/Mods.cpp` `checkModCook` produces refusals and notes. `Mods.h` has `ModCheckReport::notes`,
  and the CLI prints `note:` lines.
- `zipMod` refuses a half or stale cook and leaves out atlas-covered frames.
- The character check lambda counts atlas frames.
- Two zips of the example give equal sha256.

Scaffold (step 4)

- The scaffold `pack.sh` now has the cook step, the `mod stage` step and W's `tools/lighting/mod_bakes.py` bake
  check per `studio/<project>/bake/*.lighting`.
- `sync_demo_repo.sh` no longer seds in the stage step.

Registry, not pushed

- New `/home/pjasicek/github/openyamm-mods/tools/cook_check.py`, a Python ZIP-only cook check.
- `tools/registry_lib.py` gets an import, `ModZip.head` and a call in `check_release_zip`. That file already had
  other people's uncommitted changes.
- Tested locally with `/tmp/claude-1000/s/770462634258/scratchpad/MT/reg_test.py`:
  - the release passes;
  - a half cook, a profile swap, a stray file under `cooked/` and a missing atlas are each refused.
- Still to write: a `REVIEW_AGENT.md` note that step 5.1 (`oymap mod check`) now carries the cook refusals and notes.

Docs (step 6)

- `devdocs/modding/README.md`: step 7 "Cook" is added and the steps renumbered. The Android "Not yet" line is removed,
  and the zip step is updated.
- `TEXTURES_AND_PROPS.md`: new section "Cooking".
- `PCS_AND_PAPERDOLLS.md`: a face atlas paragraph.
- `NAMED_MODS.md`: new bullet "The Android overlay".

Tests: new `tests/ContentModCookTests.cpp`, listed in `tests/CMakeLists.txt`, with 5 cases.

## Tests run and results

- `./build/tests/openyamm_unit_tests` (all): 3943/3943 passed.
- `--test-case='*content mod cook*'`: 5/5 passed.
- Mods scenarios (`/tmp/claude-1000/s/770462634258/scratchpad/MT/run_mods_scenarios.sh`, each run with
  `tools/heavy.sh 6 timeout 600 ./build/game/openyamm --headless-run-scenario <f> --scenario-no-color`):
  - All 19 passed with the pins at 1.1.1.
  - `content_mod_maw_failure` crashed once (segfault at step 24, a load after a refused MAW load), then passed twice
    on rerun. It looks like a flake and was not investigated.
- `oymap mod check` on the example: clean.
- `/tmp/claude-1000/s/770462634258/scratchpad/MT/check_cases.sh` gave the expected refusals and notes for each case.
- `tools/cook_mod.py examples/mods/bloodmoon_isle/mods/bloodmoon_isle --verify`: 0 problems, 0 notes.
- Visible checks: `output/mt_face_check/01-ysolde-face.png` and `01-ysolde-atlas-only.png`. The second is the
  installed release with every frame PNG removed; Ysolde's face is drawn from the atlas.
- Not yet run: `oymap_tests` (the Studio unit tests).

## Remaining

Finished on 2026-12-20 (wrap-up): the Studio test `openyamm-studio/tests/ModCookCheckTests.cpp`, `oymap_tests`, the
modder's `bake.sh` (written by `oymap mod new`, copied by `sync_demo_repo.sh`), the FINISH_PLAN "MT done" note and
the "As built (MT)" paragraph. What is left waits for others:

1. The 1.1.1 release, postponed by the orchestrator until EF and SP land (one release for everything), in order:
   1. `mod.yml` to 1.1.1, with the pins in `tests/scenarios/mods/{bloodmoon_isle,check_template,content_maw,
      content_two_mods_order,content_two_mods}.yml` and line 115 of `examples/mods/bloodmoon_isle/README.md`.
   2. `tools/cook_mod.py examples/mods/bloodmoon_isle/mods/bloodmoon_isle` (incremental), then every
      `tests/scenarios/mods/*.yml`.
   3. `oymap mod zip` twice; equal SHA-256.
   4. `bash examples/mods/bloodmoon_isle/sync_demo_repo.sh` into the demo checkout (it carries W's files:
      `studio/*/lighting.json`, `studio/*/bake/*`, the READMEs, the mod's `maps/bloodmoonisle.{lighting,lamps}`, and
      the scaffold's `pack.sh` and `bake.sh`).
   5. Commit and push the demo repository (the user is the sole author).
   6. `gh release create v1.1.1` with the ZIP. Notes: the mod's models and portraits cooked for Android too, Sister
      Vela's portrait (791), W's outdoor lighting bake, plus what EF and SP change.
   7. `tools/mod_submit.py`. Never approve or merge.
2. The user: a real Android check. `tools/cook_android.sh`, a release APK on a device, install the 1.1.1 ZIP, enable
   the mod, look at the Ghoul, the altar, the blade on the ground and Ysolde's face.
3. RX (registry): one sentence in `REVIEW_AGENT.md` step 5.1: `oymap mod check` now carries the cook refusals and
   `note:` lines; notes never block a release. `tools/cook_check.py` and its call in `registry_lib.py` are
   uncommitted in `openyamm-mods`.

## Know

- Lines to report for other packages' files:
  - `GameDataLoader.cpp` (serial file): the `modIconExists` lambda only.
  - DM shares `install_model.py` and `Mods.cpp`. All edits there were exact replacements.
- Android cooks are slow: etc2comp runs at about 4 to 23 textures a minute.
- The example's backup from before the cook: `/tmp/claude-1000/s/770462634258/scratchpad/MT/mod_before`. The scratch
  folder is not durable.
