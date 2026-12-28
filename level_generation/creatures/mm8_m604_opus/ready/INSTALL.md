# mm8_m604 (MM8 Ether Knight, Champion, Lord, ids 154 to 156): LOD0 to LOD3 and shadows, 28 December 2026. NOT INSTALLED

Files (`sha256sum -c SHA256SUMS` in this folder; `sha256.txt` is the same list):
- `mm8_m604.glb`: replaces the installed body. LOD0 11,992 (the new head the user accepted), LOD1 3,439, LOD2 1,350, LOD3 881 triangles; shadows 1,200 / 999 / 599 / 386; 98 joints; tiers `m604_a` (green), `m604_b` (lilac), `m604_c` (brick); eleven clips.
- `mm8_m604_sword_opus.glb`: the sword, a new file name. 614 / 306 / 154 / 74 triangles, node `Sword`.
- `actors_rows.patch`: the three rows in `assets_dev/worlds/mm8/models/actors.yml`; `git apply` from the repository root (checked with `git apply --check` on 28 December).

Install (lead only, on the user's word):
1. `tools/install_model.py` for both GLBs into `worlds/mm8/models`, together with the patch (the patch names the new sword).
2. **C++ change needed in the same step**: regression case `mm8_ether_knight_actor_models_keep_tiers_sword_and_simulation`, `game/outdoor/HeadlessOutdoorDiagnostics.cpp` line 9547, asks for `mm8_m604_sword.glb`; it has to say `mm8_m604_sword_opus.glb`, otherwise the case fails ("fitted right-hand sword rig missing").

Values for that case:
- Nodes `B_R_Hand`, `Sword`, `Socket_SwordTip` are there; the sword hangs on node `Sword`.
- Clips `Standing`, `Walking`, `Running`, `Attack`, `Hit`, `Death`, `Dead`, `Fidget` are there; `Walk2`, `Jog`, `Sprint` as well.
- It asks for no height, stride or hit time.
- Rows after the patch: strides 1.8213 / 2.876 / 4.4051 m (walk, run, sprint); blow at **0.70 s** (`impact`, melee and ranged; it was 1.06, the new Attack lasts 1.33 s); look limits yaw 25, pitch +10 / -4 degrees; `sword` socket [0, 0.6033, 0].
The case was read, not run: a run needs the installed files.

Way back: `tools/install_model.py` with the old source of `mm8_m604.glb` (keep a copy before step 1), `git apply -R` of the patch, and the old name in the case. The old sword file may stay in place.

Refresh this folder only with `scripts/reduce/ready.sh`; `export.py` alone writes LOD0 without far levels.
