#!/usr/bin/env bash
# Viewer shots of tiers B and C (run_creature_review.py shots, per tier) and one sheet per tier:
# review/sheet_<tier>_<rev>.png (standing from four sides and the quarter, head, then walk, jog, running, attack, cast,
# hit, death and dead). Usage: scripts/shots_bc.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
repo=/home/pjasicek/github/OpenYAMM
rev=$1
for t in b c; do
  python3 "$repo/tools/run_creature_review.py" --project "$here" --token "$(cat /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/work/token)" --tier rob_$t shots \
    "${t}_${rev}_sf:Standing:1:front:body" "${t}_${rev}_sq:Standing:1:quarter:body" "${t}_${rev}_sl:Standing:1:left:body" \
    "${t}_${rev}_sb:Standing:1:back:body" "${t}_${rev}_hf:Standing:1:front:head" "${t}_${rev}_hq:Standing:1:quarter:head" \
    "${t}_${rev}_wl:Walking:0.5:left:body" "${t}_${rev}_jq:Jog:0.45:rear:body" "${t}_${rev}_rl:Running:0.3:left:body" \
    "${t}_${rev}_aq:Attack:0.6:quarter:body" "${t}_${rev}_cf:Cast:0.7:front:body" "${t}_${rev}_hl:Hit:0.35:left:body" \
    "${t}_${rev}_d1:Death:0.9:left:body" "${t}_${rev}_d2:Death:1.6:quarter:body" "${t}_${rev}_dd:Dead:0:rear:body" \
    "${t}_${rev}_dl:Dead:0:left:body" | tail -1
  (cd "$here/review/shots" && python3 ../../scripts/sheet.py "../sheet_${t}_${rev}.png" 4 420 \
    ${t}_${rev}_sf.png ${t}_${rev}_sq.png ${t}_${rev}_sl.png ${t}_${rev}_sb.png ${t}_${rev}_hf.png ${t}_${rev}_hq.png \
    ${t}_${rev}_wl.png ${t}_${rev}_jq.png ${t}_${rev}_rl.png ${t}_${rev}_aq.png ${t}_${rev}_cf.png ${t}_${rev}_hl.png \
    ${t}_${rev}_d1.png ${t}_${rev}_d2.png ${t}_${rev}_dd.png ${t}_${rev}_dl.png)
done
ls -la "$here"/review/sheet_b_"$rev".png "$here"/review/sheet_c_"$rev".png
