# mm8_m612 (gog): ready to install, 28 December 2026, with the scaled skin and the new face. NOT INSTALLED

- `mm8_m612.glb`: LOD0 11,820 triangles, LOD1 3,200, LOD2 1,299, LOD3 719; shadow meshes 1,199 / 999 / 599 / 350. Install with `tools/install_model.py ready/mm8_m612.glb --world mm8`.
- `actors_rows_mm8.patch` (Gog A/B/C, ids 160-162) and `actors_rows_mm7.patch` (AGog A/B/C, ids 274-276, same GLB): `git apply` from the repository root; both apply to the tree of 28 December. Changed: blow at 0.733 s, cast at 0.8 s, palm offsets, look limits 20/8. Scales, strides and `run: Walking` are unchanged. `actors_rows_<world>.yml` holds the finished rows for reading.
- `SHA256SUMS`: checksums of these files.

Regression case `mm8_gog_actor_models_keep_native_tiers_and_palm_fire` (`game/outdoor/HeadlessOutdoorDiagnostics.cpp`):

| Value | Old | New |
|---|---|---|
| r_hand offset | {0.0272, 0.1923, -0.0053} | {-0.0729, 0.0059, 0.0284} |
| impact time Attack | 1.036 s | 0.733 s |
| impact time Cast | 1.0 s | 0.80 s |
| lodMeshes of `Body` | 3 | 3 (present) |
| clip lengths, heights, variants `gog_a/b/c`, `Socket_LeftPalm`, `Socket_RightPalm` | | unchanged |

The case was not run with the new model (no C++ build was allowed here).
