#!/usr/bin/env bash
# rob_dragon T2R (lane B3): rebuild after a region change (dragon_build.sh), then the candidate (LOD, viewer, shots,
# gates) and head close-ups in profile (head_right) for every skin.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_dragon_claude
S=$R/level_generation/creatures/rise_of_baa/scripts
bash "$S/heavyslot.sh" 8 bash "$P/scripts/dragon_build.sh" 2>&1 | grep -v "^GUTTER" | tail -3
bash "$S/b3_candidate.sh" dragon
tok=$(python3 -c "import json; print(json.load(open(\"$P/work/lease_t2r.txt\"))[\"token\"])")
for t in a b c d e f; do
    python3 "$R/tools/run_creature_review.py" --project "$P" --token "$tok" --tier "rob_dragon_${t}_candidate" shots \
        "dragon_${t}_head_right:Standing:0:right:head" > "$P/review/t2r/shots_head_right_$t.log" 2>&1 || echo "head_right $t failed"
    cp "$P/review/shots/dragon_${t}_head_right.png" "$P/review/t2r/after_${t}_head_right.png"
done
python3 "$S/shots_sheet.py" "$P/review/t2r/head_closeups.png" 3 520 $(for t in a b c d e f; do printf "%s " "$P/review/t2r/after_${t}_head_front.png" "$P/review/t2r/after_${t}_head_quarter.png" "$P/review/t2r/after_${t}_head_right.png"; done) | tail -1
