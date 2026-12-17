#!/usr/bin/env bash
# Imp runtime GLB (candidate; install is not part of this script):
# gutter fill -> textured export -> fitted skeleton (reskel) -> LoMM clips, tail, flier floor -> prepare -> LODs ->
# shadow fix -> tier ramps -> material classes (ORM) -> winding -> bone audit.
# Usage: build_runtime.sh <rev of the rig/clip configs, e.g. v4> [blend, default work/rig_<rev>.blend]
set -euo pipefail
R=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
repo=/home/pjasicek/github/OpenYAMM
CS=$repo/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
BL=${2:-$n/work/rig_$R.blend}
T=$n/textures
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
Q "$G" "$CS/gutter_fill.py" "$n/texturing/body_upload_v1.glb" "$T/imp_basecolor.png" "$T/imp_normal_1k.png" "$T/imp_metal_rough_1k.png" \
  "$T/imp_region_mask.png" --in-place | tail -1 | cut -c1-120
Q "$G" "$CS/gutter_fill.py" "$n/texturing/head_upload_v1.glb" "$T/imp_head_basecolor.png" "$T/imp_head_normal_1k.png" \
  "$T/imp_head_metal_rough_1k.png" "$T/imp_head_region_mask.png" --in-place | tail -1 | cut -c1-120
bash "$n/scripts/B.sh" export_imp.py "$BL" "$n/work/imp_tex_raw.glb"
python3 "$n/scripts/reskel.py" "$n/work/imp_tex_raw.glb" "$n/work/fit_$R.json" "$n/tail_$R.json" "$n/work/imp_tex_bind.glb"
cp "$n/work/imp_tex_bind.glb" "$n/work/rig_${R}t_bind.glb"
for f in roles tail_keys; do cp "$n/${f}_$R.json" "$n/${f}_${R}t.json"; done
bash "$n/scripts/clips_only.sh" "${R}t" | grep -v written
# hands out of the raised thigh (AttackRanged) and the foot (Hit2): UpperArm keys, low-passed (hand_clear.py)
ROUNDS=6 "$G" "$n/scripts/hand_clear.py" "$n/work/rig_${R}t_floor.glb" "$n/work/rig_${R}t_hands.glb" ${HAND_JOBS:-AttackRanged:L Hit2:L} 2>&1 | grep ROUND | tail -1
# Fidget: the right claws in the folded right wing membrane; the wing root (Xwa01) turns away from the hand instead,
# one pass at gain 5 (a smooth 14 deg bell over 0.77-1.1 s; more passes oscillate)
GAIN=5 ROUNDS=1 "$G" "$n/scripts/hand_clear.py" "$n/work/rig_${R}t_hands.glb" "$n/work/rig_${R}t_wing.glb" \
  "Fidget:R:bone=Xwa01,-" 2>&1 | grep ROUND | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" "$n/work/rig_${R}t_wing.glb" "$n/export/rob_imp_runtime_lod0.glb" | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 bash "$n/scripts/B.sh" build_actor_lods.py "$n/export/rob_imp_runtime_lod0.glb" \
  "$n/export/rob_imp_lods.glb" --mesh-node Imp --max-influences 4
Q "$G" "$n/scripts/shrink_shadow_lods.py" "$n/export/rob_imp_lods.glb" "$n/export/rob_imp_lods_shadowfix.glb" Imp | tail -1 | cut -c1-160
Q "$G" "$CS/region_variants.py" "$n/export/rob_imp_lods_shadowfix.glb" "$n/work/imp_tiers0.glb" "$T/imp_ramps.json" | tail -1 | cut -c1-160
Q "$G" "$CS/material_classes_to_orm.py" "$n/work/imp_tiers0.glb" "$n/work/imp_tiers.glb" --classes "$T/imp_material_classes.png" \
  --head-classes "$T/imp_head_material_classes.png" --report "$n/work/orm.json" --maps-dir "$n/work/orm_maps" | tail -2 | cut -c1-200
bash "$n/scripts/finish_runtime.sh"
