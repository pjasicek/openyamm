# mm8_m468 (MM8 Vampire A/B/C, monsters 52/53/54): LOD0 to LOD3, 28 December 2026. INSTALLED

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Files (checksums in `sha256.txt`, check with `sha256sum -c sha256.txt` in this folder):
- `mm8_m468.glb`: replaces the installed body. LOD0 11,986, LOD1 3,512, LOD2 1,357, LOD3 698 triangles; shadows 1,200 / 1,000 / 600 / 350; three tiers (skins m468_a green, m468_b purple, m468_c red trousers); twelve clips with the old names. sha256 8bb3e24b...; fangs on LOD1 and LOD2, dark places of the paint no longer black, folds of the green and purple trousers lifted (28 December, last round).
- `actors_rows.patch`: the three rows in `assets_dev/worlds/mm8/models/actors.yml` (stride lengths, moment of the blow .5 s and of the spell .6 s); `git apply` from the repository root (checked with `git apply --check` on 28 December).

Install (lead only):
1. The GLB with `tools/install_model.py` into `worlds/mm8/models`, together with the patch: the clips are shorter than the old ones, so the old moments (1.482 s) would lie after the end of the blow.
2. Two unit tests hold the old moments and fail until they are changed in the same commit:
   - `tests/ModelAnimationTests.cpp`, "ModelAnimation mm8 Vampire keeps claw, jaw, palm sockets and a held corpse": `Impact = 0.5f`, and the rest of the clip after it `2.0f / 3.0f` instead of `43.0f / 60.0f`. Its other demands were computed for the new body and hold (palm path squared .97 > .16; palms at 35/30 s of the cast .61 apart in x, .02 in y; smallest step of the palm 3e-4 > 1e-8; Dead = last pose of Death). The test itself was not run.
   - `tests/ScriptedMapRegressionTests.cpp`, the case with the ids 52 to 54: `attack_melee` impact `0.5f` instead of `1.482f`, `cast` impact `0.6f` instead of `35.0f / 30.0f`.
3. No other row, layer, tool or game file names mm8_m468. `docs/hotn/MODELS_3D.md` plans the Blooddrinker on this body (nothing built).
4. Cook the Android textures again, as after every changed body.

Way back: `tools/install_model.py` with the old source `assets_source/worlds/mm8/models/mm8_m468.glb` (keep a copy before step 1), the patch reversed (`git apply -R`) and the two tests as before.

Refresh this folder only with `BODY=<absolute path>/work/reduce/mm8_m468.glb bash scripts/ready.sh`; `export/mm8_m468.glb` has LOD0 only.
