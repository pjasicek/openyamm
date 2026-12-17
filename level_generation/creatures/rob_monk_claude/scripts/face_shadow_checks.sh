#!/usr/bin/env bash
# T2R face graft, after face_shadow.py: source, clip and winding checks, the shadow correspondence, re-stage of
# work/before_texpass/mm6_mnk1.glb (t2r_b1_texpass.sh skips staging once work/uv_rob1.npz exists, so copied as it
# does) and the head split dry report on the staged GLB.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude
S=$P/scripts
RB=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
python3 $S/face_source_check.py $P/base/mm6_mnk1.glb $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/source_check.txt
python3 $RB/clips_unchanged.py $P/base/mm6_mnk1.glb $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/clips_unchanged.txt || true
python3 /home/pjasicek/github/OpenYAMM/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py \
    $P/work/source_mm6_mnk1.glb | tee $P/review/face_graft/winding.txt
python3 $S/face_shadow_inspect.py $P/work/source_mm6_mnk1.glb
cp -p $P/work/source_mm6_mnk1.glb $P/work/before_texpass/mm6_mnk1.glb
sha256sum $P/work/source_mm6_mnk1.glb $P/work/before_texpass/mm6_mnk1.glb
python3 $RB/l6_head_split.py monk --report
