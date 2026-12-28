# mm7_m254 (MM7 Bronze, Brass, Gold Golem; descriptors Golem A/B/C): LOD0 to LOD3, 28 December 2026. NOT INSTALLED

Files (`sha256sum -c sha256.txt` in this folder):
- `mm7_m254.glb`: replaces the installed body. LOD0 11,966, LOD1 3,399, LOD2 1,400, LOD3 779 triangles; shadows 1,182 / 973 / 581 / 342; 88 joints; three tiers (m254_a, m254_b, m254_c); nine clips. No weapon, no second file.
- `actors_rows.patch`: the three rows in `assets_dev/worlds/mm7/models/actors.yml` (run clip, strides, hit time .80 s, look pitch 12); `git apply` from the repository root (checked with `git apply --check` on 28 December).

Install (lead only):
1. `tools/install_model.py` for the GLB into `worlds/mm7/models`, together with the patch: the old rows bind the clip `Walking`, which the new file does not have.
2. The other nine clip names are the same. No file under `mods`, `tests` or `assets_dev/engine/layers` names the model or its rows. Since 28 December (install) the file carries `Walking` as a second name of `Running`, for published mods; made with: `claude_shared/add_clip_alias.py <in> <out> Running Walking`.

Way back: `tools/install_model.py` with the old source `assets_source/worlds/mm7/models/mm7_m254.glb` (keep a copy before step 1) and `git apply -R` of the patch.

Refresh this folder only with `scripts/ready.sh`; `scripts/candidate.sh` alone writes LOD0 without far levels.
