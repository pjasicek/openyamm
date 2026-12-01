# Xeen Skeleton A reduction (`xeen_ske_a` + `xeen_ske_helm` + `xeen_ske_shield`, 2026-12-01): installed 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md). Lease `xeenreduce:ske`. No Meshy, no
retexture, no credits. Skeleton A (11240, skin `xske_a`) binds `xeen_ske_a.glb` with the helm on `mixamorig:Head`, the
shield on `mixamorig:LeftForeArm` and MM6's sword.

Sources: the installed `assets_source/worlds/xeen/models/xeen_ske_a.glb` (355be86bd998), `xeen_ske_helm.glb`
(308a865ff1c5), `xeen_ske_shield.glb` (724998f5d5f9), identical to `xeen_tiers_claude/remake_c/export/`; copied with
the `assets_dev` copies to `work/before/` (`SHA256SUMS`): the rollback.

| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| body installed | 11,864 (body 6,292 + cape 5,572) | 5,112 (cape 1,996) | 3,527 | 2,103 |
| **body candidate** `export/xeen_ske_a.glb` (f559499386f5) | **8,220 (cape 1,928), -30.7 %** | **4,332 (cape 1,216)** | 3,527 | 2,103 |
| helm installed | 2,023 (no LODs) | - | - | - |
| **helm candidate** `export/xeen_ske_helm.glb` (4fa3ad00fdfe) | **1,552, -23 %** | 777 | 419 | 171 |
| shield installed | 710 (no LODs) | - | - | - |
| **shield candidate** `export/xeen_ske_shield.glb` (f05e8994944b) | **354, -50 %** | 176 | 88 | 44 |

Shadow meshes follow the colour levels (body). Installed runtime LOD0 (backface copies of the body): 11,922 -> about
8,278. Descriptor at LOD0 (body + helm + shield + sword 280): 14,935 -> 10,464.

## Body: the cape only

Same route as `../xeen_dwa1_reduce_claude/` (README there; the scripts are copies): the pose-aware collapse of the
cape's outer sheet (`cape_mpqem.py`, every clip at 10 Hz, Death 30 Hz, `MP_MAXW=1`), the inner sheet re-emitted from
twins, strips rebuilt; LOD1 a nested further cut. The body (MM6's skeleton, already reduced) is byte-identical.
The collar edge (grid row 0, on the shoulders) is kept exactly (`--keep-rows 0`, +40 triangles): sliding points
along it let shoulder bones show at the collar corners in the corpse (`cape_reveal.py`: Death 2.0-2.1 s, 125 -> 21
revealed body vertex-views in the probe poses).

| step | cape | surface p99 living / worst clip, mm | max | |
|---|---:|---|---:|---|
| r40 | 2,268 | 2.0 / 2.7 (Dead) | 9.4 | |
| **r33** | **1,888** (1,928 with the collar row kept) | **2.0-2.6 / 3.2 (Dead)** | **8.6** | **LOD0** |
| r25 | 1,440 | 3.4 / 4.3 | 11.4 | |
| **r20** | **1,164** (1,216 with the collar row) | **4.1-4.7 / 6.2** | **12.4** | **LOD1** (installed LOD1 grid cape 1,996: 2.9 / 5.7 / 17.1) |

`--lock-contact` (cape points inside the body in any pose kept) was tried: it stalls the collapse and spoils it; dropped.

## Helm and shield (rigid attachments)

- `rigid_qem.py` (copy of `hh_tyrant_armour_reduce_mr/scripts/qem.py`: exact source vertices, seam slides, chart guard,
  distance guard, bounding extremes kept; groups = components by size rank). Helm: dome 0.5, horns 0.6, front plate
  0.7, pieces of up to 50 faces (the cut face guard's remnants) kept, cap 1 % of 0.31 m (horns 0.5 %); the dome stops
  at 721 of 1,031 because 735 of its 1,027 positions are UV seams. The forehead stone (120) is kept at LOD0.
  Shield: one chart, no seams: 0.5 with a 0.5 % cap (max 0.38 % = 2 mm).
- LOD1-3: shield = further exact-vertex cuts (caps 1 / 2.5 / 5 %, UV escapes 0). Helm = Blender collapse at 0.5 /
  0.25 / 0.12 with the bounding extremes kept (`rigid_blend_lods.py`, Tyrant copy) from a second qem pre-cut (1,249),
  the stone 62 / 62 / dropped at LOD3; the exact route stalls at 1,249 on the seams.
- `rigid_pack.py` writes LOD0 and the `openyamm_lods` chain (as on `mm6_ske_sword.glb`); materials, images and the node
  are the source's.

## Gates (`review/gates/`)

- Cape clearance, deepest inside the body over every frame (`cape_eval_final.txt`): equal in every clip within 0.1 mm
  (Hit 3.38 -> 3.39 cm; Death 2.95 -> 2.86, Fidget 3.05 -> 2.98). remake_c `cloth_clearance.py`: WORST 0.032 both
  (`before_clearance.txt`, `cand_clearance.txt`).
- Attachment lows, cape low, floor per primitive at 240 Hz, key seams: identical (`before_*.txt`, `cand_*.txt`): helm
  in Dead +0.8 cm, shield and sword unchanged.
- Shield clearance (`remake_c/clearance.py`) tests a disc from the item's spec, not the mesh: unchanged by construction;
  the shield mesh stays within 2 mm of the source.
- Arm/hand gate: body, skin and clips byte-identical (`same_check.py`), so unchanged.
- Show-through (`cape_reveal.py`, every clip at 10 Hz, 5 directions; `reveal_r33.txt`, `reveal_lod1_r20.txt`):
  at most 16 body vertices revealed in one view (Death 2.1-2.3 s from the front, the corpse's shoulder under the
  collar corner), sum 291 against 687 newly hidden; without the kept collar row it was 36 and 1,410. Keeping rows 0-2
  gave 13 (probe poses): not worth it. The source's own ribs run up to 3.4 cm through its cape, so near-contact bone
  vertices flip both ways. LOD1: at most 26 (Death), sum 391 / 804. No visible change on the sheets.
- UV audit: LOD0 0 escaping faces on body, cape, helm, stone and shield; cape LOD1 0; body LOD1 282 = the source's.
  Helm LOD1/2/3 8 / 12 / 11 faces off the charts (4 / 3 / 5 with a colour error over 8), stone 3: the Blender
  collapse on a seam-heavy layout; the installed helm had no LODs to compare.
- Winding 0 on all three. LOD heights: body unchanged (1.578 m), helm and shield every LOD's bounds equal to LOD0.

## Sheets (`review/`)

`sheet_cape_close_xske_a.png`, `sheet_body_xske_a.png` (Standing, Walk2, Jog; front/3-4/back), `sheet_death_xske_a.png`,
`sheet_helm_close_xske_a.png` (face and helm, Standing and Dead), `sheet_shield_close_xske_a.png`,
`sheet_helm_shield_lod{1,2,3}.png` (attachments alone; the installed side has no LODs and shows LOD0),
`sheet_lod1_xske_a.png`.

## Replay

```sh
MP_MAXW=1 python3 scripts/cape_mpqem.py work/before/xeen_ske_a.glb work/mp/final.npz 0.33,0.2 --death-hz 30 --keep-rows 0
python3 scripts/swap_cape.py work/before/xeen_ske_a.glb work/mp/final.npz export/xeen_ske_a.glb --lod0 r33 --lod1 r20
H="--glb work/before/xeen_ske_helm.glb --small 50 --rank horns=1,2 --rank front=3"
python3 scripts/rigid_qem.py helm l0a $H --dmax 1.0 --dmax-group horns=0.5 main=0.5 horns=0.6 front=0.7
python3 scripts/rigid_qem.py helm l1q $H --start work/rigid/helm_l0a_q.npz --dmax 3 --all 0.5
python3 scripts/rigid_prep.py work/before/xeen_ske_helm.glb 0 work/rigid/helm_l0a_q.npz work/rigid/helm_l0a_b.npz
python3 scripts/rigid_prep.py work/before/xeen_ske_helm.glb 0 work/rigid/helm_l1q_q.npz work/rigid/helm_l1q_b.npz
python3 scripts/rigid_prep.py work/before/xeen_ske_helm.glb 1 full work/rigid/stone_l0a_b.npz
HS=output/xeen_model_remake/heavyslot.sh    # repository root
$HS 8 blender -b --factory-startup --threads 4 --python scripts/rigid_blend_lods.py -- work/rigid/helm_l0a_b.npz work/rigid/helm_pre_lods.npz work/rigid/helm_l1q_b.npz 123
$HS 8 blender -b --factory-startup --threads 4 --python scripts/rigid_blend_lods.py -- work/rigid/stone_l0a_b.npz work/rigid/stone_l0a_lods.npz '' 123
R=work/rigid
python3 scripts/rigid_pack.py work/before/xeen_ske_helm.glb export/xeen_ske_helm.glb \
  "q:$R/helm_l0a_q.npz,b:$R/helm_pre_lods.npz:1,b:$R/helm_pre_lods.npz:2,b:$R/helm_pre_lods.npz:3" \
  "full,b:$R/stone_l0a_lods.npz:1,b:$R/stone_l0a_lods.npz:2,drop"
S="--glb work/before/xeen_ske_shield.glb"
python3 scripts/rigid_qem.py shield l0a $S --dmax 0.5 main=0.5
python3 scripts/rigid_qem.py shield l1 $S --start $R/shield_l0a_q.npz --dmax 1.0 main=0.5
python3 scripts/rigid_qem.py shield l2 $S --start $R/shield_l1_q.npz --dmax 2.5 main=0.5
python3 scripts/rigid_qem.py shield l3 $S --start $R/shield_l2_q.npz --dmax 5 main=0.5
python3 scripts/rigid_pack.py work/before/xeen_ske_shield.glb export/xeen_ske_shield.glb \
  "q:$R/shield_l0a_q.npz,q:$R/shield_l1_q.npz,q:$R/shield_l2_q.npz,q:$R/shield_l3_q.npz"
scripts/sheets.sh
```
(The stone `stone_l0a_b.npz` was made from `stone_l0a_q.npz`, which kept all 120 faces: the same as `full`.)
The Blender collapse is not guaranteed to be byte-reproducible; the exports are the reference.

## Install (on the orchestrator's go only)

Under `flock output/xeen_locks/bindings.lock`, for each of `xeen_ske_a`, `xeen_ske_helm`, `xeen_ske_shield`: copy
`export/<stem>.glb` to `assets_source/worlds/xeen/models/<stem>.glb` (temp file + rename), `check_winding.py`,
`tools/install_model.py <that source> --world xeen`; then the actor-model check (0 refused). Names, nodes, skins,
clips, materials and sockets are unchanged. Rollback: install `work/before/<stem>.glb`. A rebuild from `remake_c`
(`build_cloth.sh`, `make_attachment.py att_ske_*.json`) must re-run this reduction.

## Installed 2026-12-01

On the orchestrator's go, under `output/xeen_locks/bindings.lock`: winding 0 on each, `tools/install_model.py
export/<stem>.glb --world xeen --name <stem>.glb` for `xeen_ske_a`, `xeen_ske_helm`, `xeen_ske_shield`; `assets_source`
matches the exports (cmp). Actor-model check: 342 descriptors on 95 models, 0 refused
(`review/gates/actor_models_after_install.log`). Runtime `assets_dev` counts: body 8,278 / 4,396 / 3,636 / 2,286 (was
11,922 / 5,176 / 3,636 / 2,286), helm 1,552 / 777 / 419 / 171 (was 2,023), shield 354 / 176 / 88 / 44 (was 710).
Lease released.
