# Cerberus body (`hh_cerberus.glb`) triangle reduction, lane MR (2026-11-27)

Descriptors HH Hound D (skin `cerberus`), HH Hound II C (`crown_cerberus`, added by `kc_apply.py`) and the boss
Three-Jaws (`three_jaws`) share the body; the shared-model rule puts the body in the regular budget. Route:
[RETOPOLOGY_PLAYBOOK.md](../RETOPOLOGY_PLAYBOOK.md) "No part to rebuild: skip the retexture" (no Meshy, no repaint),
then the [LOD playbook](../LOD_PLAYBOOK.md) far chain. **Not installed** (the lane lead installs).

Source: `../hh_hound_claude/export/hh_cerberus.glb` (sha256 3377fc24): `kc_apply.py build` of it reproduces the
installed `assets_source/worlds/hesper/models/hh_cerberus.glb` byte for byte (9404d86b). Rollback copies in
`work/before/` (project export, installed source, runtime root copy, the two collar GLBs).

## Result

| runtime (after the back-face split) | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| installed | 20,937 | 10,485 | 5,263 | 2,677 |
| **reduced** (`export/hh_cerberus.glb`) | **13,143** | 6,586 | 3,293 | 1,623 |

Export (pre-split) LOD0 20,375 -> 12,785 (hide 12,425 + MawGlow 360). Descriptor at LOD0 with the collars (1,574,
unchanged): 22,511 -> 14,717.

## How

- Groups (`regions.py`, `make_groups.py`): each head (centre, L, R) has its own upper shell (Head), lower jaw shell
  (Jaw), upper teeth, lower teeth, tongue and neck, so the lip line, neck rings and group borders stay exactly where
  they were and no weight crosses lips or heads. Base ratios: shell 0.75, teeth 0.72, tongue 0.65, neck 1.0, paws
  0.6, legs 0.75, tail 0.75, torso 0.8, all scaled by the ladder step (picked r80, ladder `i`, `work/ladder_i.env`).
- Kept exactly: the three MawGlow surfaces and the six eyes; the jaw and tongue faces within 6 mm of the glow
  (`maw_keep.py`: half of each glow surface lies just under the jaw skin and showed through after a cut).
- `decimate_tex.py`: MeshLab texture-aware collapse, texture weight 4, every tooth and tongue decimated as its own
  piece, plus a **chart guard** (reduction_uv_audit's chart test inside the ladder: an escaping unit locks the source
  faces within 1 cm and is cut again; small pieces retry at a higher ratio). LOD0 chart escapes 0.
- Weights (`group_weights.py`): source vertices exact; new vertices interpolated at the closest point of their own
  group's source surface. One source fault fixed: in each head one lower-front-tooth vertex is weighted 100 % Head
  (the rest of the tooth Jaw), so it stretched into a ~5 cm thin spike in Bite/Pounce (max area ratio 18.7); that
  vertex takes its tooth's weights. The hound body (`hh_hound.glb`) probably has the same vertex.
- Normals (`transfer_normals_glb.py`): the installed export does not shade smooth (normals a median 13 degrees off
  smooth, p90 55, from the hound build's weld); the reduced mesh takes them from the source GLB (closest point with
  matching UV), so it shades like the installed model (`review/glbclose/*_clay.png`).
- `build_export.sh`: swap LOD0 -> normals -> `tools/build_actor_lods.py` (LOD1) -> the hound's
  `shrink_shadow_lods.py` -> `carry_variants.py` -> emission stripped -> `lod_repair_claude/scripts/repair.py`
  (run in `lodrep/hh_cerberus/`, step r25_12 accepted, `r25_12.built.glb` kept) -> `verify_far_only.py` OK ->
  `emission.py` with the hound build's exact arguments -> `strip_far_emission.py` -> `same_as_export.py` (clips,
  nodes, inverse binds, variants, LOD0/LOD1 materials and images identical to the project export) -> winding 0.
  Clips are byte-identical, so `restore_motion.py` is not needed.

## Gates (`review/gates/`)

- Ladder r80: p99 3.07 mm, max 11.9 mm (limits 3.27 / 16.35 at 1.09 m), IoU 0.991, SSIM 0.998; r75 failed p99.
- Project clip gates on the GLBs (`clip_gates_glb.py` = `clip_gates.py` rules): all nine clips pass before and after,
  no head-head or head-body overlaps, min z -0.46 cm, max area ratio 18.67 -> 5.17 (the tooth spike).
- Detached parts (30 Hz): 0 detached; the installed Head_L root-lift note is gone; three shallow jaw contacts as before.
- LOD check (30 Hz, every clip, every LOD): 0 stretched faces; heights 1.0894 / 1.0898 / 1.0873 / 1.0873 m
  (installed 1.0908 / 1.0903 / 1.0887 / 1.0887); floor min -0.36 cm.
- Far ladder scores LOD1 0.7/6.1, LOD2 2.1/8.1, LOD3 3.2/4.9 (installed 0.7/5.5, 1.4/7.1, 3.2/4.2; gates 6/16, 13/19.5).
- Shadow (scale 215): at most 0.85 % of a shadow level over 1 unit outside (installed 0.72 %).
- UV audit LOD0 0 escapes; LOD1 (Blender collapse, as built by the project) 319 vs the installed LOD1's 257.
- texture_quality: LOD0 equivalent 1,658 px (1,660), stretch p90 1.42 (1.37); flat shading 0.00; winding 0.
