#!/usr/bin/env bash
# Viewer shots per tier (run_creature_review.py shots) and one sheet per tier: review/sheet_<tier>_<rev>.png
# (standing from four sides and the quarter, head front and quarter, walk, attack gather and burst, hit, death).
# Usage: scripts/shots_fe.sh <rev> [tiers, default "a b c a_body b_body c_body" (the last three without flames)]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
rev=$1
for t in ${2:-a b c a_body b_body c_body}; do
  python3 "$repo/tools/run_creature_review.py" --project "$here" --token 01a1d8d70ec646c495c233c6f143ae40 --tier rob_$t shots \
    "${t}_${rev}_sf:Standing:1:front:body" "${t}_${rev}_sq:Standing:1:quarter:body" "${t}_${rev}_sl:Standing:1:left:body" \
    "${t}_${rev}_sb:Standing:1:back:body" "${t}_${rev}_hf:Standing:1:front:head" "${t}_${rev}_hq:Standing:1:quarter:head" \
    "${t}_${rev}_wl:Walking:1:left:body" "${t}_${rev}_wq:Walking:2:quarter:body" "${t}_${rev}_a1:Attack:0.5:front:body" \
    "${t}_${rev}_a2:Attack:0.75:quarter:body" "${t}_${rev}_hl:Hit:0.35:left:body" "${t}_${rev}_d1:Death:0.45:quarter:body" \
    | tail -1
  (cd "$here/review/shots" && python3 ../../scripts/sheet.py "../sheet_${t}_${rev}.png" 4 420 \
    ${t}_${rev}_sf.png ${t}_${rev}_sq.png ${t}_${rev}_sl.png ${t}_${rev}_sb.png ${t}_${rev}_hf.png ${t}_${rev}_hq.png \
    ${t}_${rev}_wl.png ${t}_${rev}_wq.png ${t}_${rev}_a1.png ${t}_${rev}_a2.png ${t}_${rev}_hl.png ${t}_${rev}_d1.png)
done
ls -la "$here"/review/sheet_*_"$rev".png
