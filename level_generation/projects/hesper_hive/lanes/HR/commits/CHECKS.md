## Checks (final run, 2026-11-28 14:29-15:4x, after every fix lane had installed; last CV 14:25)

- The tree had not changed since the hunk tags were made (12:15): every shared code file has the same hash, and
  `git status` is the same, so the tags stand.
- Every patch was checked against the scratch index at the previous commit's tree with `git apply --cached --check`,
  then applied, and gave the same tree (14 text commits). The others are path lists added with `git update-index
  --add`. Final tree `3e8c715c0c`; assets_source scratch tree `73d874c73c` (341 paths, 2,733 MiB).
- Clean checkout: `populate_tree.py` writes the final scratch index into `output/hesper_hive/CP/tree/src` (hard links
  for unchanged assets). It is built in its own folders by `build_tree.sh` (cmake_build.lock, heavy.sh 24, desktop
  cooks off as in build-hesper). openyamm, openyamm_unit_tests, openyamm_runtime_tests, oymap and oymap_tests all
  build. Logs: `output/hesper_hive/CP/logs_final/`.
- **Unit tests 3286/3289.** The MM6 mmmerge test passes: the tree has HEAD's MM6 Lua. The three failures fail the same
  way with build-hesper on the working tree. They come from lane CV's effect data (projectile_library.yml presets,
  the `objects` block in projectiles.yml), whose tests were never updated:
  - EffectDefinitionLoader "composes authored showcase": 262 effects, but the test expects 260;
  - "Projectile effect bindings name existing effects": flights 51 against 50, impacts 73 against 72, and the
    water_splash error text;
  - WorldMissileTests "projectile bindings by object name win": `engine.objectNames()` is no longer empty.
  These need a test update (or the orchestrator's call) before the commit.
- Runtime tests 129/129. Map Studio tests 553/553.
- Release scenarios plus the MM6 new game: 17/17 with the scratch binary on the scratch tree's assets_dev
  (`output/hesper_hive/CP/release/cp_final/`).
- Hesper suite (`ES/CP_final`), scratch binary and assets_dev: 89/90. `ki_kinetic_coil` (the known flaky hit-rate
  window, 0.15 < 0.20) passed when rerun alone (`ES/CP_final_rerun`). cv_cannon_spares_party and both en_*_entrances
  pass.
- `tools/lighting/stale_bakes.py --check`: 0. `build.py --check`: 22 tables, 887 rows, 0 differ.
- Cook verifies on both profiles, 0 problems each: models 3,198 / 12,036 textures per profile; surface 5,150 desktop
  and 5,150 Android; Android Xeen 212 and Hesper 60; Hesper sky 6 + 6; effects, UI and sky 15/283/32 Android and
  15/336/32 desktop. DZ's work (one descriptor row, the D09, D12 and Vharakesh maps and their bakes) holds nothing
  cookable, so no Android cook was needed.
- `tools/l10n.py extract` in the scratch tree gives hesper.pot (765 texts, new) and engine.pot (18,253 texts; 4 new
  against HEAD: "Hit points: {hp} / {max}", "{source} ({count})", "Warded by {sources}" and one wrapped text). They
  are in `pots/`. The mm6-mm9 and xeen templates come out byte-identical to HEAD. `l10n.py check`: 11 font-coverage
  notes, as before; 177 joined Lua texts, none of them Hesper's.

## Follow-up: lane CV's three test updates, in commit 13 (2026-11-28 15:5x)

- The three failures above come only from CV's data: `projectile_library.yml` adds exactly two presets,
  `openyamm:fx/projectile/plasma_orb` and `openyamm:fx/impact/plasma_blast` (260 -> 262, flights 50 -> 51, impacts
  72 -> 73), and `projectiles.yml`'s new `objects` block binds `HH cannon plasma orb`, so `objectNames()` is that one
  name, and the loader reads that block before `water_splash`, so an empty library now fails on the orb's flight.
  The tests now assert those ids, the binding (flight, impact, impact light 720) and the new error; the
  water_splash error is checked with a parsed file instead.
- The updated hunks go in commit 13, beside the effect data (orchestrator), so every commit stays green.
  `tests/EffectDefinitionLoaderTests.cpp` (commit 07) and `tests/WorldMissileTests.cpp` (commit 04) are shared: 04
  and 07 keep their contents (now `hesper-hunks`, out of their add lists); commit 13's path list takes the rest
  (`whole` after 13, in its add list). Commit 10 is as before.
- Check, scratch index (`GIT_INDEX_FILE`) from tree 09 `b2bce1597d`: `git apply --cached --check` ok for patches 10,
  11 and 12, applied trees `a3a60c0ba7`, `fceb25e7cc`, `32eb86db20` (unchanged); commit 13's path list added with
  `git update-index --add` gives `e34efc2f89` (the old tree 13 with the two test blobs). No later commit touches them,
  so trees 13-20 are the old trees with the two blobs replaced (split.json, MANIFEST); final tree `5df94a9f6b`.
- Unit tests (build-hesper, working tree): 3298/3299; only `mm6 remaining mmmerge delta overlays` fails (the working
  tree's MM6 Lua, as before).
