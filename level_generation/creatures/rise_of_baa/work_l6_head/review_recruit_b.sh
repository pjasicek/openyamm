#!/usr/bin/env bash
# Recruit head review rebuild after the tier-B skin value bound fix (skin_val_max), then the B before/after pairs.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l6_head
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_recruit_claude/work/head_review/shots
echo "== recruit $(date +%T)"
L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh recruit "a b c" a b c "a b c" 2>&1 \
    | grep -E "^SEAM|share_of_head|untouched|changed|check_viewer|failed|SHEET|Error|Traceback|^[0-9a-f]{64}" \
    | cut -c1-900
for v in quarter left; do
    python3 $W/crop.py $D/b_head_${v}_before_after.png 0 0 1036 763 1.0 $D/b_head_${v}_before_fill.png $D/b_head_${v}.png
done
echo "== done $(date +%T)"
