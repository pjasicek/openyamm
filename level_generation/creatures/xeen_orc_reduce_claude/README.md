# Xeen Orc triangle reduction (`xeen_orc.glb` + attachments), 2026-12-01: candidate d r60, installed 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch; UVs, textures, skins, clips
unchanged). Lease `xeenreduce:orc`. Source = the installed `assets_source/worlds/xeen/models/xeen_orc*.glb` (identical to
`../xeen_orc_claude/export/`), copied with the assets_dev runtime copies to `work/before/` (rollback, `SHA256SUMS`).
`../xeen_orc_claude/` was only read (its rig_v6 master is opened read-only by `gate_blend.py`).

| | export LOD0 | LOD1 / 2 / 3 | runtime LOD0 (back-face split) |
|---|---:|---|---:|
| body installed | 12,089 | 6,042 / 3,017 / 1,504 | 12,112 |
| **body d r60 (`export/xeen_orc.glb`)** | **9,931** | 4,964 / 2,478 / 1,236 | **9,948** |
| helm installed / new | 3,167 / 2,195 | 1,582 / 550 / 169 -> 1,096 / 550 / 169 | 3,742 / 2,623 |
| spear | 1,168 / 546 | 584 -> 272 (LOD2/3 kept 210 / 70) | 1,168 / 546 |
| sword | 1,376 / 722 | 688 -> 360 (246 / 82 kept) | 1,376 / 722 |
| staff | 1,040 / 476 | 520 -> 238 (186 / 62 kept) | 1,040 / 476 |
| shield | 1,136 / 482 | 568 -> 240 (204 / 68 kept) | 1,184 / 530 |

## Route
- Body: pose-aware half-edge collapse (`scripts/mpqem.py`, the MM9 Markel copy: every corner an installed vertex, scored
  over every clip at 10 Hz, chart guard, audit chart test, shading-normal guard, texture guard on base colour + region
  mask RGBA, texture weight 4, distance guards). Sets (`scripts/make_sets_orc.py b`, `PALMS=1 PALM_SIDES=L`): kept exactly
  the head texture set of the body shell (face, ears, tusks, neck seam: 3,016 faces), every piece up to 160 faces (eyes,
  teeth, tusks), both hands' fingers and the right (spear) palm, the soles, the cap brim on the brow/ears. Groups: body
  0.6 (6 mm guard), left palm 0.7, steel cap 0.5 (1.5 mm guard; the 4 mm guard left a dent above the nape brim,
  `work/cmp_hb_c.png`), scalp hidden under the cap 0.3 (3 mm). Ladder `d`: r60 9,931, p99 4.38 / max 11.2 mm
  (limits 4.65 / 23.3), IoU .995, SSIM .994. Ladder `b` (9,703, cap 4 mm) had the nape dent; r50/r55 fail p99.
- LODs as the creature built them (`scripts/build_mp.sh`): swap LOD0 -> `build_lods.py` (build_actor_lods 0.5,
  sole/top/corpse points protected) -> the creature's `shrink_shadow_lods.py` -> `carry_variants.py` -> far chain
  (`lodrepair/`, the creature's copy, r25_12 accepted: LOD2 1.5 / 6.4, LOD3 2.8 / 6.7) -> `verify_far_only` OK.
- Helm and props (`scripts/helm_qem.py`): mpqem's Prim on the rest pose (exact source corners, chart/audit/normal/
  texture guards, seam slides), pieces <= 180 faces, spike tips and bounding extremes kept; props keep the grip band
  (|y| < 10 cm) exactly. Helm 0.45 with 6 mm guard, props 0.4 with 3 mm. LOD1 = Blender Decimate 0.5 (the creature's
  route, `helm_lod1_blend.py`), LOD2/3 the installed meshes.

## Gates (installed -> candidate)
- UV audit LOD0 0 escapes on body, helm and props; LOD1 (Blender decimate, as built) body 45 -> 80, helm 32 -> 50, props
  at baseline. Winding 0 on all six. `same_clips.py`: clips, skin, nodes, materials, variants equal; only far-LOD images
  differ (body); props/helm fully equal apart from geometry.
- Project gates on `gate_blend.py` blends (`work/gates/`): hand stretch maxima identical in every clip; G6 forearm/hand
  depths equal, shell proximity counts lower; soles identical; wrist and jerk identical. One new G6 line: spear 9.9 cm
  in Death frame 64, a skin-only nearest-face artefact at the deleted-skin opening: `spear_parity.py` (ray parity
  against the whole body) gives identical results for installed and candidate in Death 58-70.
- LODs (`lod_check.py`): heights 1.55 at LOD0-2, LOD3 1.5458 (installed 1.5496); floor per clip equal at LOD0/1; 0
  stretched faces at every LOD. Prop LOD bounds equal to the installed (`prop_bounds.py`).
- texture_quality: atlas 66.8 % both, stretch p90 1.18 -> 1.21; helm unchanged.

## Review sheets (`review/`)
`sheet_body_d60.png` (every skin: front, 3/4, back, Walking, Attack, Death), `sheet_face_d60.png` (every skin: face
front/3/4/profile/low 3/4, party, head back), `sheet_spots_d60.png` (cap, nape, torso, hands, boots, armpit; A/C/SH/Snog),
`sheet_props.png` (helm and props, six views). Under each pair: |difference| x4.

## Replay (project folder; TOK = lease token)
```sh
G=../claude_shared/gltf_venv/bin/python; BL="flock work/blender.lock scripts/cap.sh /snap/bin/blender -b --factory-startup --threads 4 --python-exit-code 1"
REA_GLB=level_generation/creatures/xeen_orc_reduce_claude/work/before/xeen_orc.glb REA_NODE=Orc $BL -P scripts/import_source.py  # (repo root)
$BL -P scripts/dump_mesh.py; $G scripts/tex_extract.py work/before/xeen_orc.glb Orc; PALMS=1 PALM_SIDES=L $G scripts/make_sets_orc.py b
SETS=b MP_GROUPS=1:0.7,2:0.5,3:0.3 MP_DMAX_MM=6 MP_DMAX_GROUPS=1:4,2:1.5,3:3 scripts/run_mp.sh d 0.6
TOK=$TOK scripts/build_mp.sh mp_d_r60 export/xeen_orc.glb
MP_SEAM_GROUPS=0 MP_CHART=1 MP_AUDIT=1 MP_NRM=1 MP_W5=4 MP_TEX_MAX=100 MP_TEX_MEAN=45 MP_DMAX_MM=6 $G scripts/helm_qem.py work/before/xeen_orc_helm.glb export/xeen_orc_helm.glb 0.45
(same env, MP_DMAX_MM=3) GRIP=0.10 helm_qem.py ... spear|sword|staff 0.4; shield without GRIP
scripts/run_gates.sh export/xeen_orc.glb d60; scripts/props_review.sh; shots.py + pair_sheet.py (work/shots_orc.json)
```
Install (on the orchestrator's go, under `flock output/xeen_locks/bindings.lock`): copy each `export/xeen_orc*.glb` to
`assets_source/worlds/xeen/models/` (temp + rename), `check_winding.py`, `tools/install_model.py --world xeen`, actor-model
check. Rollback: `work/before/xeen_orc*.glb`.

## Installed 2026-12-01
On the orchestrator's go (sheets read, no visible change; the Death frame 64 spear depth accepted as the gate's
skin-only artefact): winding 0 on all six, `tools/install_model.py export/<stem>.glb --world xeen --name <stem>.glb`
under `output/xeen_locks/bindings.lock`, assets_source equal to the exports, `--headless-validate-actor-models`
342 descriptors on 95 models, 0 refused (`work/validate_actor_models.log`). assets_dev LOD0/1/2/3: body 9,948 / 4,980 /
2,495 / 1,270; helm 2,623 / 1,343 / 550 / 169; spear 546 / 272 / 210 / 70; sword 722 / 360 / 246 / 82; staff 476 / 238 /
186 / 62; shield 530 / 272 / 236 / 84. Rollback: `tools/install_model.py work/before/<stem>.glb --world xeen --name <stem>.glb`.
