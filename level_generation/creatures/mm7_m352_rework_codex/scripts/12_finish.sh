#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
slot=../../../output/xeen_model_remake/heavyslot.sh
grep -qx PASSED work/10_final_gait.log
grep -qx 'JITTER fails 0' work/10_final_jitter.log
cp work/10_clear.glb export/mm7_m352.glb
"$slot" 4 python3 ../../../tools/normal_map_convention.py export/mm7_m352.glb >review/gates/10_normal_maps.log
scripts/14_lod_views.sh >work/14_lod_views.log 2>&1
"$slot" 4 python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m352.glb --candidate export/mm7_m352.glb --set walking=Walking --set run=Jog >review/gates/10_gait.log
scripts/12_review_checks.sh
"$slot" 4 scripts/10_checks.sh
