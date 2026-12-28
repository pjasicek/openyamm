# mm8_ratman (MM8 Ratman A/B/C with sword, ids 37 to 39): LOD0 to LOD3 and shadows, 28 December 2026. NOT INSTALLED

Files (`sha256sum -c sha256.txt` in this folder):
- `mm8_ratman.glb`: replaces the installed body. LOD0 11,730, LOD1 3,436, LOD2 1,349, LOD3 899 triangles; shadows 1,200 / 999 / 600 / 350; 66 joints; tiers `ratman_a` (green), `ratman_b` (blue), `ratman_c` (crimson); nine clips.
- `mm8_ratman_sword_opus.glb`: the sword, a new file name. 229 / 115 / 57 / 29 triangles, node `Sword`.
- `actors_rows.patch`: the three rows in `assets_dev/worlds/mm8/models/actors.yml`; `git apply` from the repository root (checked with `git apply --check` on 28 December).

Install (lead only, on the user's word):
1. `tools/install_model.py` for both GLBs into `worlds/mm8/models`, together with the patch (the patch names the new sword).
2. **Leave the old `mm8_ratman_sword.glb` in place**: Xeen's Sewer Stalker A and Rooka (`xeen_ratman.glb`, a copy of the old model with its own tiers) still carry it.

Values for the regression case `mm8_ratman_actor_models_keep_native_roles` (`game/outdoor/HeadlessOutdoorDiagnostics.cpp`): nothing in it has to change.
- Standing height 158.5 units (asked: 158, 4 either way), all three tiers.
- Nodes `Ratman` and `Sword` are there; the case does not name the sword's file.
- Clips `Standing`, `Walking`, `Running`, `Attack`, `Hit`, `Fidget`, `Death`, `Dead` are there; `Sprint` as well.
- Rows after the patch: strides 1.66 / 3.05 / 3.95 m (walk, run, sprint), blow at 0.567 s (`impact`; the new Attack lasts 1.23 s), look limits yaw 35, pitch +20 / -8 degrees, attachment `worlds/mm8/models/mm8_ratman_sword_opus.glb`.
The case was read, not run: a run needs the installed files.

Way back: `tools/install_model.py` with the old source `assets_source/worlds/mm8/models/mm8_ratman.glb` (keep a copy before step 1) and `git apply -R` of the patch.

Refresh this folder only with `scripts/reduce/ready.sh`; `scripts/tex/candidate.sh` alone writes LOD0 without far levels.
