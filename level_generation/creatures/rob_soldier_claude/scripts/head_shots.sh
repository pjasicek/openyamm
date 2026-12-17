#!/usr/bin/env bash
# Head close-ups of every tier from the viewer (front, quarter, profile, back-quarter, back), a sheet per tier and one
# sheet of all three (front / quarter / profile per tier) for the head retexture review.
# Usage: head_shots.sh [tiers, default "a b c"]
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_soldier_claude
S=$P/review/shots
TIERS=${1:-a b c}
for t in $TIERS; do
    timeout 900 python3 $R/tools/run_creature_review.py --project level_generation/creatures/rob_soldier_claude \
        --token 9d9eb5b81b2e48e0b8d0c755cc0af12a --tier rob_soldier_${t}_candidate shots \
        ${t}_head_front:Standing:0:front:head ${t}_head_quarter:Standing:0:quarter:head \
        ${t}_head_left:Standing:0:left:head ${t}_head_rear:Standing:0:rear:head ${t}_head_back:Standing:0:back:head \
        ${t}_stand_front:Standing:0:front:body ${t}_stand_quarter:Standing:0:quarter:body \
        2>&1 | tail -1
    python3 $R/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py $P/review/head/heads_sheet_${t}.png 5 420 \
        $S/${t}_head_front.png $S/${t}_head_quarter.png $S/${t}_head_left.png $S/${t}_head_rear.png $S/${t}_head_back.png
done
python3 $R/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py $P/review/head/heads_sheet_abc.png 3 520 \
    $S/a_head_front.png $S/a_head_quarter.png $S/a_head_left.png \
    $S/b_head_front.png $S/b_head_quarter.png $S/b_head_left.png \
    $S/c_head_front.png $S/c_head_quarter.png $S/c_head_left.png
