# mm8_m520 (cyclops), finished 28 December 2026. NOT INSTALLED

- `mm8_m520.glb`: LOD0 to LOD3 11,990 / 3,599 / 1,389 / 880 triangles, shadows 1,200 / 997 / 597 / 421 (90 joints with B_Jaw, B_LipU, B_LipD and the shoulder helpers B_L/R_Delt1/2), three tiers. `mm8_m520_boulder_opus.glb`: the new rock with its levels 600 / 300 / 150 / 72, a NEW file. The old `mm8_m520_boulder.glb` stays, Xeen Giant D (`xeen_m520.glb`) uses it.
- `actors_rows_mm8.patch` (Cyclops A/B/C) and `actors_rows_xeen.patch` (Xeen Giant A, same model): `git apply` from the repository root. Changed: strides, look limits 18/6, blow at 0.9667 s, rock file.
- To change with the install: `game/outdoor/HeadlessOutdoorDiagnostics.cpp` (`mm8_cyclops_actor_models_keep_tiers_and_boulder_release`) looks for `mm8_m520_boulder.glb`; the new name is `mm8_m520_boulder_opus.glb`. Compare its release time too.
- Install both GLBs only with `tools/install_model.py`; nothing is missing, it waits for the word of the lead and the user.
- Made by `scripts/ready.sh`; checksums in `SHA256SUMS`.
