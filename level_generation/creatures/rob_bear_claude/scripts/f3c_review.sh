#!/usr/bin/env bash
# Run with the review server on 8912 under the project lease and a memory cap.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
out=$p/review/f3c
url=http://127.0.0.1:8912/level_generation/creatures/rob_bear_claude/review/viewer_f3c/
mkdir -p "$out"
python3 "$s/f3c_viewer.py"
timeout 270 node "$c/claude_shared/check_viewer.mjs" "$url" 230 > "$p/work/f3c/check_viewer.json"
jq -e '.switched == 64 and (.failed | length) == 0' "$p/work/f3c/check_viewer.json"
sheet=$c/rise_of_baa/scripts/shots_sheet.py
specs=(
    lf:Standing:0:front:body:0.1874,0.1185,0.6098:0.1874,0.0484,0.1424
    lo:Standing:0:left:body:0.6812,0.1224,0.1424:0.1874,0.0484,0.1424
    rf:Standing:0:front:body:-0.1418,0.1276,0.6803:-0.1418,0.0575,0.213
    ro:Standing:0:right:body:-0.651,0.127,0.213:-0.1418,0.0575,0.213
    feet_walk_front:Walking:0.2917:front:body:0.0036,0.2825,1.1747:0.0036,0.1214,-0.1679
    feet_walk_right:Walking:0.2917:right:body:-1.7481,0.3316,-0.1679:0.0036,0.1214,-0.1679
    attack_quarter_2:AttackMelee:0.2857:quarter:body:-1.1327,0.4202,1.6143:-0.0293,0.4202,0.0379
    attack_quarter_6:AttackMelee:0.8571:quarter:body:-1.1327,0.4202,1.6143:-0.0293,0.4202,0.0379
    arms_back:Standing:0:back:body:0.0071,0.1377,-1.0687:0.0071,0.1377,0.109
    lh:Standing:0:back:body:0.159,0.121,-0.89:0.159,0.065,-0.437
    rh:Standing:0:back:body:-0.181,0.121,-0.81:-0.181,0.065,-0.332
    body_back:Standing:0:back:body:0.0071,0.349,-1.704:0.0071,0.349,-0.0018
    body_front:Standing:0:front:body:0.0071,0.349,1.7005:0.0071,0.349,-0.0018
    body_quarter:Standing:0:quarter:body:-1.0415,0.349,1.4962:0.0071,0.349,-0.0018
    run:Running:0.21:right:body
    dead_right:Dead:0:right:body:-2.1587,0.2382,-0.0744:-0.1054,0.2382,-0.0744
)
for label in f3b f3c; do
    timeout 240 node "$c/mm8_m424_claude/scripts/viewer_shots.mjs" "$url?model=$label" "$out" "${specs[@]/#/${label}_}"
done
python3 "$sheet" "$out/wrists.png" 4 365 "$out"/{f3b,f3c}_{lf,lo,rf,ro}.png
python3 "$sheet" "$out/walk.png" 4 365 "$out"/{f3b,f3c}_{feet_walk_front,feet_walk_right,attack_quarter_2,attack_quarter_6}.png
python3 "$sheet" "$out/heel.png" 4 365 "$out"/{f3b,f3c}_{arms_back,lh,rh,body_back}.png
python3 "$sheet" "$out/body.png" 4 365 "$out"/{f3b,f3c}_{body_front,body_quarter,run,dead_right}.png
specs=(
    body_quarter:Standing:0:quarter:body:-1.0415,0.349,1.4962:0.0071,0.349,-0.0018
    feet_walk_front:Walking:0.2917:front:body:0.0036,0.2825,1.1747:0.0036,0.1214,-0.1679
    lh:Standing:0:back:body:0.159,0.121,-0.89:0.159,0.065,-0.437
    rh:Standing:0:back:body:-0.181,0.121,-0.81:-0.181,0.065,-0.332
)
for level in 1 2 3; do
    for label in f3b_l$level f3c_l$level; do
        timeout 240 node "$c/mm8_m424_claude/scripts/viewer_shots.mjs" "$url?model=$label" "$out" "${specs[@]/#/${label}_}"
    done
    python3 "$sheet" "$out/lod$level.png" 4 345 "$out"/{f3b,f3c}_l${level}_{body_quarter,feet_walk_front,lh,rh}.png
done

