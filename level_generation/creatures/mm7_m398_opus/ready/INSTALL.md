# mm7_m398 (MM7 Skeleton Warrior A/B/C, actors 397/398/399): LOD0 to LOD3, 28 December 2026. INSTALLED

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Files (checksums in `sha256.txt`, check with `sha256sum -c sha256.txt` in this folder):
- `mm7_m398.glb`: replaces the installed body. LOD0 11,995, LOD1 3,579, LOD2 1,350, LOD3 889 triangles; shadows 1,200 / 999 / 599 / 349; three tiers (skins m398_a, m398_b, m398_c); nine clips. Paint of 28 December, 12:30: sockets, mouth and linings dark instead of black, on all levels; meshes, UVs, skeleton and clips are those of the version before (sha 228996bf).
- `mm7_m398_sword_opus.glb` (254 / 124 / 64 / 48), `mm7_m398_arrows_opus.glb` and `mm7_m398_arrows_flank_opus.glb` (42 / 23 / 21 / 21 each): new files beside the old ones.
- `actors_rows.patch`: the three rows in `assets_dev/worlds/mm7/models/actors.yml`; `git apply` from the repository root (checked with `git apply --check` on 28 December).

Install (lead only):
1. All four GLBs with `tools/install_model.py` into `worlds/mm7/models`, together with the patch: the new body needs the new rows (joint names `B_*`, clip names, new sword and arrows).
2. The old `mm7_m398_sword.glb`, `mm7_m398_arrows.glb` and `mm7_m398_arrows_flank.glb` stay: three Rise of Baa rows (`assets_dev/engine/layers/rise_of_baa/actors.yml`) use them.
3. No test, tool or game file names m398. The clips `Jog` and `FidgetLong` no longer exist; the patch binds `Running` and `Fidget`. If a published mod binds the old names: `claude_shared/add_clip_alias.py`.

Way back: `tools/install_model.py` with the old `mm7_m398.glb` source (keep a copy before step 1) and the patch reversed (`git apply -R`).

Do not refresh this folder with `scripts/ready.sh` alone: without `BODY=` and `HELD=` it writes the files that have LOD0 only (README.md, "Far levels").
