#!/usr/bin/env bash
# Lane L6: scratch viewer, check_viewer.mjs, head shots, neck close-ups (l6_neck_shots.py) and a sheet for a head side
# build already in <project>/work/<sub>/export/rob_<f>.glb (l6_head_dryrun.sh calls this; re-runnable on its own).
# Usage: l6_head_review_shots.sh <family> <head_dryrun|head_review>
set -euo pipefail
f=$1; SUB=$2
MODE=$([ "$SUB" = head_review ] && echo meshy || echo standin)
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
D=$P/work/$SUB
mkdir -p "$D/shots"
python3 "$S/l6_head_dryrun_viewer.py" "$f" "$SUB" | tail -1
URL="http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/work/$SUB/review/viewer/"
timeout 600 node "$C/claude_shared/check_viewer.mjs" "$URL" 300 > "$D/check_viewer.log" 2>&1 && echo "check_viewer ok" \
    || { echo "check_viewer rc $?"; tail -5 "$D/check_viewer.log"; }
models=$(python3 -c "import json; print(' '.join(m['id'] for m in json.load(open('$D/review/viewer/manifest.json'))['models']))")
shots=()
for m in $models; do
    t=${m%_candidate}; t=${t##*_}
    (cd "$R" && timeout 600 node "$C/mm8_m424_claude/scripts/viewer_shots.mjs" \
        "$URL?model=$m" \
        "$D/shots" ${t}_head_front:Standing:0:front:head ${t}_head_quarter:Standing:0:quarter:head \
        ${t}_head_left:Standing:0:left:head ${t}_head_back:Standing:0:back:head ${t}_body:Standing:0:quarter:body \
        > "$D/shots_$t.log" 2>&1) || { echo "shots $t failed"; tail -3 "$D/shots_$t.log"; }
    shots+=("$D/shots/${t}_head_front.png" "$D/shots/${t}_head_quarter.png" "$D/shots/${t}_head_left.png"
            "$D/shots/${t}_head_back.png" "$D/shots/${t}_body.png")
done
for m in $models; do
    python3 "$S/l6_neck_shots.py" "$D/review/viewer" "$m" "$D/shots" | grep NECK || echo "neck shots $m failed"
done
python3 "$S/shots_sheet.py" "$P/review/head_${MODE}_sheet.png" 5 420 "${shots[@]}" | tail -1
echo "SHEET $P/review/head_${MODE}_sheet.png"
