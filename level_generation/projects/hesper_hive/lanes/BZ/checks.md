# Lane BZ: rebuild and checks (2026-11-28)

Maps rebuilt from current sources (VO's and DT's edits in), each re-baked, in output/hesper_hive/BZ/stage
(`output/hesper_hive/BZ/run_all.sh`), installed together with their bakes 21:45:25 (`install.sh`, world_install.lock
and each map's lock): D01, D02, D04, D05, D07, D08, D09, D11, D12, D13, D14. D03, D06, D10 unchanged.

| Check | Result |
| --- | --- |
| tests/deco_clearance.py (new) | before 82 failing (88 flagged, 6 accepted); stage and assets_dev after: 0, exit 0 |
| seams_blv.py, the eleven maps | FAIL 0 each, before and after (allowances unchanged) |
| oymap audit, in_doorway | 14 before, 12 after: D05's two gallery doorways (pyre_fire_gallery, pyre_offering) cleared; the rest are geometry (D04 3, D05 1, D13 8), unchanged |
| actor_prop_overlap, floor_traps, actor_sizes | 0 / 0 / 0 (stage and assets_dev) |
| body_fit.py, the eleven maps | 38 findings before and after, the same ones (bosses in their arenas, flyers; lanes/PF.md) |
| Hesper suite on the stage (92 scenarios: every dungeon playtest and side test, tests/*.yml, Kreegfall, Vharakesh; with tests_deco_clearance) | failed 0 (output/hesper_hive/ES/BZ_stage/summary.txt) |
| stale_bakes.py --check (after install) | 0 stale |

Logs: output/hesper_hive/BZ/ (build_, bake_, install_all.log, stale.txt), lanes/BZ/after/ (reports, checks/).

Review: review/index.html (85 before/after pairs, JPEGs in review/img/; the full-size PNG captures are in
output/hesper_hive/BZ/review_raw/; rebuild the page with BZ_RAW=output/hesper_hive/BZ/review_raw python3 tools/make_review.py).
