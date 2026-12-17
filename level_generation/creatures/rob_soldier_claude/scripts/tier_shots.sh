#!/usr/bin/env bash
# Review shots of one or more tiers from the viewer (tools/run_creature_review.py), then a sheet and a close-up sheet per
# tier (rise_of_baa/scripts/shots_sheet.py), and Maestro's five stand views beside ours (vs_maestro.py).
# Usage: tier_shots.sh <tier> [<tier> ...]
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_soldier_claude
S=$P/review/shots
declare -A SET=([a]=xm1205 [b]=xm1206 [c]=xm1207)
for t in "$@"; do
    timeout 900 python3 $R/tools/run_creature_review.py --project level_generation/creatures/rob_soldier_claude \
        --token 9d9eb5b81b2e48e0b8d0c755cc0af12a --tier rob_soldier_${t}_candidate shots \
        ${t}_stand_front:Standing:0:front:body ${t}_stand_quarter:Standing:0:quarter:body \
        ${t}_stand_back:Standing:0:back:body ${t}_stand_right:Standing:0:right:body ${t}_walk:Walk2:0.5:quarter:body \
        ${t}_attack:Attack:0.35:quarter:body ${t}_hit:Hit:0.3:quarter:body ${t}_die:Death:1.2:quarter:body \
        ${t}_head_front:Standing:0:front:head ${t}_head_quarter:Standing:0:quarter:head \
        ${t}_head_left:Standing:0:left:head ${t}_feet:Standing:0:quarter:feet \
        ${t}_shoulders:Standing:0:quarter:shoulders \
        vm_${t}_front:Standing:0:front:body vm_${t}_quarter:Standing:0:quarter:body \
        vm_${t}_right:Standing:0:right:body vm_${t}_rear:Standing:0:rear:body vm_${t}_back:Standing:0:back:body \
        2>&1 | tail -2
    python3 $R/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py $P/review/shots_sheet_${t}.png 4 500 \
        $S/${t}_stand_front.png $S/${t}_stand_quarter.png $S/${t}_stand_back.png $S/${t}_stand_right.png \
        $S/${t}_walk.png $S/${t}_attack.png $S/${t}_hit.png $S/${t}_die.png
    python3 $R/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py $P/review/shots_sheet_${t}_close.png 5 420 \
        $S/${t}_head_front.png $S/${t}_head_quarter.png $S/${t}_head_left.png $S/${t}_feet.png $S/${t}_shoulders.png
    python3 $P/scripts/vs_maestro.py $t ${SET[$t]} | tail -1
done
