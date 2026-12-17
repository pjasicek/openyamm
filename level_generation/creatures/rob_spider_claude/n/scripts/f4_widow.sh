#!/usr/bin/env bash
# Audit F4, spider row 1. Reproduce the w5 clips with their original gait settings. Change
# the abdomen pivot (w6), tuck the remaining waist before LOD reduction and rerun all gates.
# Use "resume-w6" only with the checked pre-ladder state left by the release pause.
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
if [[ ${F4_WIDOW_SLOT:-0} != 1 ]]; then
    # Keep one slot for this whole serial series of short Blender jobs and the LOD ladder.
    exec "$n/../../rise_of_baa/scripts/heavyslot.sh" 16 env F4_WIDOW_SLOT=1 OPENBLAS_NUM_THREADS=1 \
        OMP_NUM_THREADS=1 bash "$0" "$@"
fi
base=$n/work/rob_spider_widow_before_f4.glb
model=$n/export/rob_spider_widow.glb
if [[ ! -e $base ]]; then
    echo "902b89efec577898383b60c5d54b769ff13734eab7f33ffe87edf4ce9bcb88cb  $model" | sha256sum -c
    cp -p "$model" "$base"
fi
echo "902b89efec577898383b60c5d54b769ff13734eab7f33ffe87edf4ce9bcb88cb  $base" | sha256sum -c
SPEC=1.3,1.8,1.75,20,0.035
export YAW=3:8,4:24 SWING_OUT=0.12 LIFT4=0.5 DEATH_DAMP=0.8 DEAD_SPREAD=30 FOLD=55 FOLD_T=70
if [[ ${1:-} == resume-w6 ]]; then
    cmp "$model" "$n/export/rob_spider_widow_ladder_src.glb"
    echo "08ddf41fa8aa0f9c5bac4eaa9536c2b3da9e9c8f7a5af125bfd4a06cfc000136  $model" | sha256sum -c
    cp -p "$model" "$n/work/rob_spider_widow_w6_before_tuck.glb"
else
    [[ $# == 0 ]] || exit 2
    ABD=$SPEC bash "$n/scripts/gait_try.sh" w5r > "$n/work/f4_w5r.log" 2>&1
    cmp "$n/work/anim_w5.json" "$n/work/anim_w5r.json"
    ABD=$SPEC,cap bash "$n/scripts/gait_try.sh" w6 > "$n/work/f4_w6.log" 2>&1
fi
cmp "$n/work/anim_w5.json" "$n/work/anim_w5r.json"
echo "W5R matches w5"
cat "$n/work/f4_w6.log"
ABD=$SPEC,cap bash "$n/scripts/build_runtime.sh" rob_spider_widow w6 spider_ramps_bc.json
bash "$n/scripts/f4_viewer.sh" f4
if [[ ! -d "$n/review/gates/rob_spider_widow_pre_f4" ]]; then
    cp -a "$n/review/gates/rob_spider_widow" "$n/review/gates/rob_spider_widow_pre_f4"
fi
bash "$n/scripts/gates.sh" rob_spider_widow
cat "$n/review/gates/rob_spider_widow/summary.txt"
