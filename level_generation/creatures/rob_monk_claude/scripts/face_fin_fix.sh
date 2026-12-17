#!/usr/bin/env bash
# T2R face graft, fin fix (2026-12-12): the first graft left one back-to-back triangle pair in the face (a fin the
# body upload dropped: 7,896 of 7,897 triangles). decimate.py now removes such pairs. This moves the layout made from
# the finned source into work/before/pre_fin_fix/, rebuilds the LOD0 face (the accepted face_graft.py call) and the
# LOD1 face, and re-runs the source, clip, winding and duplicate checks, the re-stage and dump, and the head report.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude
S=$P/scripts
RB=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
B=$P/work/before/pre_fin_fix
mkdir -p "$B"
for f in work/uv_rob1.npz work/uv_rob1_report.json work/uv_rob1_layout_check.txt work/uv_rob1.log \
         work/uv_rob1_blender.log work/bake_ao.log texturing/uv_rob1_body_upload.glb review/uv_t2r \
         work/source_mm6_mnk1.glb work/face_graft.npz work/face_graft_lod1.npz work/lod0_before.npz \
         work/t2r_prep_queue.log; do
  [[ -e $P/$f ]] && mv "$P/$f" "$B/"
done
python3 $S/face_graft.py --scale 0.9 --lift -0.025 --back -0.01 --chin 1.452 --eye-cut 0.002 --target 850 --write
python3 $S/face_lod1.py --write
python3 $S/face_shadow.py
python3 $S/face_dup_tris.py $P/work/face_graft.npz $P/work/face_graft_lod1.npz
python3 $S/face_source_check.py $P/base/mm6_mnk1.glb $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/source_check.txt
python3 $RB/clips_unchanged.py $P/base/mm6_mnk1.glb $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/clips_unchanged.txt || true
python3 /home/pjasicek/github/OpenYAMM/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py \
    $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/winding.txt
sha256sum $P/work/source_mm6_mnk1.glb
bash $RB/t2r_b1_texpass.sh monk
python3 $S/face_weld_dups.py
python3 $S/face_split_parts.py
python3 $RB/l6_head_split.py monk --report
python3 $RB/t2r_head_islands.py monk
