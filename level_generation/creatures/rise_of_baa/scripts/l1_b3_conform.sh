#!/bin/bash
# Lane L1 batch 3 (ORCHESTRATOR.md §4.1 lessons): conform the R views below the 0.95 outline gate after the uniform
# fit, by elastic warp and texture copy (conform_to_base.py), then rebuild the tier's gate sheet. No Codex run.
#     l1_b3_conform.sh <family> <. | tier_b | tier_c> <maestro set> "<note>" <view> ...
set -u
FAM=$1
SUB=$2
SET=$3
NOTE=$4
shift 4
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$(python3 $S/l1_r_base.py "$FAM") || exit 2
R=$C/rob_${FAM}_claude/references_hd
[ "$SUB" != "." ] && R=$R/$SUB
notes=()
for v in "$@"; do
    notes+=(--note "$v=$NOTE")
done
python3 $S/conform_to_base.py --masters $R --base $B --views "$@" "${notes[@]}" | cut -c1-260
python3 $S/gate_sheet.py --masters $R --native $C/rise_of_baa/native/$SET/standing_views.png --base $B --fit \
    --title "rob_$FAM $SUB $SET (conformed: $*)" > /dev/null
echo "sheet $R/gate_sheet.png"
