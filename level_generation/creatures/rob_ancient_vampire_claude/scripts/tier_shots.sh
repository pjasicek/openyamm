#!/usr/bin/env bash
# Review shots of one or more tiers from the viewer (tools/run_creature_review.py), then a sheet and a close-up sheet per
# tier (rise_of_baa/scripts/shots_sheet.py), and Maestro's five stand views beside ours (vs_maestro.py).
# Usage: tier_shots.sh <token> <tier> [<tier> ...]   (family, Maestro sets from rob.json)
R=/home/pjasicek/github/OpenYAMM
P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
NAME=$(basename "$P")
FAM=$(python3 -c "import json;print(json.load(open('$P/rob.json'))['family'])")
TOKEN=$1; shift
S=$P/review/shots
cd "$R"
for t in "$@"; do
    SET=$(python3 -c "import json;print(json.load(open('$P/rob.json'))['maestro']['$t'])")
    timeout 900 python3 $R/tools/run_creature_review.py --project level_generation/creatures/$NAME \
        --token $TOKEN --tier rob_${FAM}_${t}_candidate shots \
        ${t}_stand_front:Standing:0:front:body ${t}_stand_quarter:Standing:0:quarter:body \
        ${t}_stand_back:Standing:0:back:body ${t}_stand_right:Standing:0:right:body ${t}_walk:Walking:0.5:quarter:body \
        ${t}_attack:${ATTACK_CLIP:-Attack}:${ATTACK_T:-0.75}:quarter:body ${t}_hit:Hit:0.3:quarter:body ${t}_die:Death:${DIE_T:-0.6}:quarter:body \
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
    python3 $P/scripts/vs_maestro.py $t $SET | tail -1
done
