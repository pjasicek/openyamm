# Xeen Ogre triangle reduction (`xeen_ogre.glb`), 2026-12-01: candidate b r50, installed 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch). Lease `xeenreduce:ogre`.
Source = the installed `assets_source/worlds/xeen/models/xeen_ogre.glb` (= `../xeen_ogre_claude/export/`), copied with
the assets_dev runtime copy to `work/before/` (rollback, `SHA256SUMS`). Scripts are copies of `../xeen_orc_reduce_claude/`
(same route; Blender jobs share that project's `work/blender.lock`, one Blender per agent).

| | export LOD0 | LOD1 / 2 / 3 | runtime LOD0 |
|---|---:|---|---:|
| installed | 11,494 | 5,745 / 2,864 / 1,434 | 12,071 |
| **b r50 (`export/xeen_ogre.glb`)** | **9,174 (-20.2 %)** | 4,587 / 2,289 / 1,142 | **9,554** |

## Route
`scripts/mpqem.py` (pose-aware, every corner an installed vertex, chart/audit/normal/texture guards on base colour +
RGBA mask, texture weight 4). Sets `scripts/make_sets_ogre.py a`: kept exactly the face (head shell in front of z 0.12
and below the brow line: eyes, lids, brows, nose, grin, lips, jaw, chin; 2,400), both ears, eyes and teeth (pieces
<= 160), fingers, claws and toe claws (mask B), soles, neck seam. Groups: arms 0.5 (6 mm guard), palms/backs of the
hands 0.55, back/top of the bald cranium 0.6 (4 mm), fur tunic 0.5 (8 mm), bare legs and frog feet 0.45 (5 mm); the
guards stopped tunic at 998 and legs at 972. Ladder b r50: p99 4.52 / max 12.1 mm (limits 5.4 / 27), IoU .995, SSIM .994.
Ladder a (milder) 9,720; ladder c (8,844) fails p99 5.85. Head textures untouched (head atlas stays 63 %).
LODs: `scripts/build_mp.sh` (swap -> build_actor_lods with protected points -> the creature's shrink_shadow_lods ->
carry_variants -> `lodrepair/` r25_12 accepted, LOD2 1.8 / 7.8, LOD3 4.0 / 7.7 -> verify_far_only OK).

## Gates (installed -> candidate)
- UV audit LOD0 0 escapes; LOD1 56 -> 81 (Blender decimate as built). Winding 0. same_clips: only far-LOD images differ.
- Project gates on gate blends: G6 0 in every clip both; hand stretch identical (Running L 1.30 -> 1.28); soles, wrist,
  jerk identical.
- LODs: height 1.80 at every LOD; LOD0/1 floor per clip equal or better; LOD3 stands 1.0 cm above the floor in
  Standing/Attack/Fidget (installed LOD3 0.36 cm); stretched faces LOD1-3 5/5/5 (installed 10/7/0), LOD0 equal (15).
- texture_quality: atlas 67.4 % both, stretch p90 1.19 -> 1.23.

## Review sheets (`review/`)
`sheet_body_b50.png`, `sheet_face_b50.png` (every skin), `sheet_spots_b50.png` (fur vest front/back/walking side, hands,
feet, feet side in Walking, legs back; every skin). Under each pair: |difference| x4.

## Replay (project folder)
```sh
REA_GLB=level_generation/creatures/xeen_ogre_reduce_claude/work/before/xeen_ogre.glb REA_NODE=Ogre $BL -P scripts/import_source.py  # (repo root)
$BL -P scripts/dump_mesh.py; $G scripts/tex_extract.py work/before/xeen_ogre.glb Ogre; $G scripts/make_sets_ogre.py a
MODEL=xeen_ogre NODE=Ogre HEIGHT=1.80 SETS=a MP_GROUPS=1:0.55,2:0.6,3:0.5,4:0.45 MP_DMAX_MM=6 MP_DMAX_GROUPS=2:4,3:8,4:5 scripts/run_mp.sh b 0.5,0.4
TOK=$TOK MODEL=xeen_ogre NODE=Ogre scripts/build_mp.sh mp_b_r50 export/xeen_ogre.glb
MODEL=xeen_ogre NODE=Ogre PROJ=xeen_ogre_claude ACTS="Standing Walking Running Attack Hit Death Fidget" scripts/run_gates.sh export/xeen_ogre.glb b50
```
Install on the orchestrator's go as the orc's README says; rollback `work/before/xeen_ogre.glb`.

## Installed 2026-12-01
On the orchestrator's go: winding 0, `tools/install_model.py export/xeen_ogre.glb --world xeen --name xeen_ogre.glb`
under `output/xeen_locks/bindings.lock`, assets_source equal to the export, actor-model check 342 descriptors, 0 refused.
assets_dev LOD0/1/2/3: 9,554 / 4,917 / 2,556 / 1,315. Rollback: `tools/install_model.py work/before/xeen_ogre.glb --world
xeen --name xeen_ogre.glb`.
