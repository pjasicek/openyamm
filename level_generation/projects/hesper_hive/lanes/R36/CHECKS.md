# Release 3.6: checks (lane R36, 2026-11-29)

All on this PC, no other session running. The split was made from the working tree as it stood at 07:2x; logs in
`output/r36/logs/`.

## Fixes made to the tree (check data only)

- **The MM6 mmmerge unit test was stale, not the Lua.** "mm6 remaining mmmerge delta overlays port map event fixes"
  asserted the old map variables. GrayFace's map vars are OpenYAMM's minus 2: the generated `6d07.lua` chest event 16
  uses `MapVar(6)` where MMMerge's `Scripts/Maps/6d07.lua` writes `MapVar4`, `cd1.lua`'s password is `MapVar(8)` where
  MMMerge has `MapVar6`, and `6d13.lua`'s Strange tree 21 holds `MapVar(7)`, so the hand-written supplements
  (`*_mmmerge.lua`, no exporter header, edited directly by the rules) are right. The test now checks `mapVars[6]`,
  `[9]` and `[8]` (tests/ScriptedMapRegressionTests.cpp, in commit 05 with the Lua).
- **level_generation/.gitignore** in the working tree was the copy of 2026-11-25, older than HEAD: it lacked lane
  HR's re-include lines for the Hesper project's maps and world sources and the over-limit paths HR added. Written
  back from HEAD (temp file and rename) and `update_gitignore.py` run: two BZ records over 256 KB
  (`lanes/BZ/after/records.json`, `lanes/BZ/try/all.json`) join the generated list (commit 13). Without this the
  commit would have dropped HR's lines again.

## Generated files

| Check | Result |
|---|---|
| Lua exporter output vs its sources | No generated Lua (`-- generated from legacy EVT/STR`) is changed, and none of the exporter's inputs or code (tools/EventIr*, event_asset_export_main.cpp, lua_event_export.*.ini, engine data_tables) changed since its last run; the exporter itself could not be re-run here: its legacy EVT folder (`assets_dev/_legacy/events`) is not on this PC. |
| `tools/mm9_import_discovery/check_mm9_map_lua.py` | 0 of 44 MM9 map scripts differ from their review root |
| `tools/lighting/stale_bakes.py --check` | 0 stale |
| Hesper `build.py --check` | 22 tables, 930 rows, 0 differ |
| `tools/maw/mm9_balance.py --check` | 44 maps checked, exit 0 (two notes on native monsters, as before) |
| `tools/maw/xeen_balance.py --check` (Xeen's pack reserves placed against the installed scenes) | 82 maps checked, exit 0 |
| `tools/l10n.py extract` in the final tree's checkout (`output/r36/l10n/src`) | engine.pot 18,254 texts, hesper.pot 806, mm6.pot 513, mm7 218, mm8 199, mm9 7,129, xeen.pot 7,455: every template byte-identical to the working tree's, so commit 15 takes the working tree's four changed templates |
| `tools/l10n.py check` | 11 font-coverage notes and 177 joined Lua texts (Xeen's food lines), as at 3.5 and in lane HR's run |

## Android cooks

Current; no Android cook is needed.

- `tools/cook_models.py --verify`: 3,198 cooked models and 12,036 textures per profile, 0 problems (desktop and
  Android). The only model changes are Xeen's two new GLBs (xeen_m484, xeen_deco_statue_mermaid): their 24 Android
  textures are present (the same 24 names as the desktop textures, the 13 and 11 the two GLBs reference), and the
  three engine texture keys the mermaid and Hesper's fire props share with engine decorations were cooked again for
  Android too (commit 08).
- Android verifies of `tools/cook_android.sh`: surface 5,150 (0 problems), Xeen surface 212 (0), Hesper surface 60
  (0), Hesper sky 6 (0), effects 15 (0), UI 283 (0), sky 32 (0); desktop surface 5,150 (0).
- Nothing else that changed is cooked for Android: maps, bakes, Lua, tables, audio and the Xeen terrain weight PNGs
  are packed as they are; no x2 surface source, UI, effect or sky source changed.
- Not a release check, recorded only: `cook_surface_textures.py --world xeen|hesper --sources assets_dev --verify` on
  the desktop profile lists committed x4 surface files as orphaned (4 Xeen, 120 Hesper; all unchanged since 3.0 and
  HR's commits); `cook_android.sh` runs these world verifies for Android only.

## Builds and tests

Check checkout `output/r36/tree/src` (`tools/sync_tree.py`: hard links for assets whose working copy holds the
tree's blob, everything else written from the blob, every write a rename), built in `output/r36/tree/build` and
`build-studio` with lane HR's configure lines (`tools/build_chain.sh`, `cmake_build.lock`, `tools/heavy.sh 24`, -j16).

- **Every C++ commit builds** (one checkout moved commit by commit, incremental builds): 01 engine (openyamm,
  openyamm_unit_tests, openyamm_runtime_tests; 9.5 min from scratch), 02 coop, 03 maw-mm9, 04 voice, 05 mm6 (all
  three targets, exit 0), 06 studio (oymap, oymap_tests, exit 0), and the final tree (commit 15: no C++ changed after
  06; both builds up to date). Logs `output/r36/logs/chain/`.
- **Unit tests 3303/3303** (4,460,432 assertions), the MM6 mmmerge case included. **Runtime tests 138/138.**
  **Map Studio tests 565/565.**
- **Release scenarios and the MM6 new game: 17/17** (scratch binary, `--asset-root` the checkout's assets_dev;
  `output/r36/logs/final/release/`).
- **Parity** (lane ES's KI tours, MM7 and Xeen: character screens, party creation, inns) against KI's BEFORE: 24/27
  identical; the 3 that differ are the Xeen inn tour, whose save opens on Vertigo's square instead of the inn (lane HR's
  final parity shows the same frame), as at HR.
- **Xeen regressions (`tools/xeen/regressions.sh`, run from the checkout with its binaries): 93/93 PASS.** A first run
  failed 13: 12 Python checks that need `openyamm-studio/build-xeen/oymap`, which a fresh checkout lacks (linked to
  the checkout's own oymap for the second run), and `mm8/garrote_gorge_dragons_quest.yml` (a Young Dragon not yet
  spawned after 1 s), which passed 3/3 alone and in the second run: load (two scenarios at a time beside the co-op
  suite).
- **Co-op scenarios: 98/98 without COOP_LINE and 98/98 with `COOP_LINE="40 10 0"`** (`output/r36/tree/src/output/
  coop_suite/`).
- **Hesper suite (`lanes/ES/hesper_suite.sh`, ES_ROOT the checkout's assets_dev, the checkout's binary): 93 checks,
  failed 0** (actor_prop_overlap, floor_traps, deco_clearance and every dungeon playtest and side test, tests/*.yml,
  Kreegfall's walk and encounter, Vharakesh's route; `output/hesper_hive/ES/R36_final/summary.txt`).
- The scenario checks ran with the checkout's binary on the checkout's assets, so they test the final tree, not the
  working tree's extra (excluded) files.

## Open, for the orchestrator or the user

- `tools/net_spike/` (ask list): tracked docs link to its README; never committed since 2026-11-19.
- The language packs (`.po`) are not updated (templates only); CO-214's and Hesper's new texts show in English.
- `devdocs/plans/MULTIPLAYER_OPEN_ITEMS.md` CO-220 (the failing mm6 mmmerge test) can be closed: the test was stale,
  fixed in commit 05.
- assets_source `9d3bd6fa8a` is 2,614 MiB on disk, over GitHub's 2 GB push limit in one push: PUSH_PLAN.md step 1.
