#!/usr/bin/env bash
# Lane L6: the review shots of a wave-1 R family's candidate viewer (every skin letter given): Standing front, quarter,
# left, back; Walk, Attack, Hit, Death; the head front, quarter, left at close range. One sheet per skin
# (review/shots_sheet_<t>.png) and one head sheet (review/shots_head_<t>.png); vm_<t>_* views for l6_value.py.
# Usage: l6_shots.sh <family> <lease token> <skin letters, e.g. a or bc> [walk clip, default Walking]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
f=$1; token=$2; letters=$3; walk=${4:-Walking}
p=$repo/level_generation/creatures/rob_${f}_claude
S=$p/review/shots
mkdir -p "$S"
for (( i=0; i<${#letters}; i++ )); do
  t=${letters:$i:1}
  python3 "$repo/tools/run_creature_review.py" --project "$p" --token "$token" --tier "rob_${f}_${t}_candidate" shots \
    ${t}_stand_front:Standing:0:front:body ${t}_stand_quarter:Standing:0:quarter:body \
    ${t}_stand_left:Standing:0:left:body ${t}_stand_back:Standing:0:back:body \
    ${t}_walk:${walk}:0.4:quarter:body ${t}_attack:Attack:0.5:quarter:body ${t}_hit:Hit:0.2:quarter:body \
    ${t}_death:Death:1.2:quarter:body \
    ${t}_head_front:Standing:0:front:head ${t}_head_quarter:Standing:0:quarter:head ${t}_head_left:Standing:0:left:head \
    vm_${t}_front:Standing:0:front:body vm_${t}_quarter:Standing:0:quarter:body vm_${t}_right:Standing:0:right:body \
    vm_${t}_rear:Standing:0:rear:body vm_${t}_back:Standing:0:back:body \
    > "$S/shots_${t}.log" 2>&1 || { tail -5 "$S/shots_${t}.log"; exit 1; }
  python3 "$repo/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py" "$p/review/shots_sheet_${t}.png" 4 520 \
    "$S/${t}_stand_front.png" "$S/${t}_stand_quarter.png" "$S/${t}_stand_left.png" "$S/${t}_stand_back.png" \
    "$S/${t}_walk.png" "$S/${t}_attack.png" "$S/${t}_hit.png" "$S/${t}_death.png"
  python3 "$repo/level_generation/creatures/rise_of_baa/scripts/shots_sheet.py" "$p/review/shots_head_${t}.png" 3 620 \
    "$S/${t}_head_front.png" "$S/${t}_head_quarter.png" "$S/${t}_head_left.png"
  echo "SHEETS $p/review/shots_sheet_${t}.png $p/review/shots_head_${t}.png"
done
