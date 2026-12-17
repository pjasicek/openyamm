#!/bin/bash
# Side-by-side Soldier review. Public installed viewer stays untouched.
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
c=$(dirname "$p")
view=$p/review/viewer_comparison
out=$p/review/f1
url=http://127.0.0.1:8912/level_generation/creatures/rob_soldier_claude/review/viewer_comparison/
if [[ ${1:-} != --capture-only ]]; then
    mkdir -p "$out" "$p/work/f1/final"
    for ver in v4 v8; do
        python3 "$p/scripts/viewer_rob.py" --comparison "$p/export/rob_soldier_$ver.glb" \
          a=export/rob_soldier_spear.glb b=export/rob_soldier_glaive.glb c=export/rob_soldier_glaive.glb
        cp "$view/manifest.json" "$p/work/f1/final/$ver.json"
    done
    jq -s '.[0] as $old | .[1] | .models = ($old.models + .models)' "$p/work/f1/final/"{v4,v8}.json > "$view/manifest.json"
    sha256sum "$p/export/rob_soldier_v8.glb" > "$p/work/f1/final/viewer_source.txt"
fi
if [[ ${1:-} == --build-only ]]; then exit 0; fi
sha256sum --check "$p/work/f1/final/viewer_source.txt"
capture() {
    local label="rob_soldier_${1}_rob_soldier_$ver" prefix="${ver}_${1}_"
    shift
    timeout 240 node "$c/mm8_m424_claude/scripts/viewer_shots.mjs" "$url?model=$label" "$out" "${@/#/$prefix}"
}
sheet() {
    local name=$1 cols=$2 width=$3
    shift 3
    python3 "$c/rise_of_baa/scripts/shots_sheet.py" "$out/$name.png" "$cols" "$width" "$@"
}
for ver in v4 v8; do
    capture a start:AttackThrust:0.11:quarter:body ready:AttackThrust:0.21:quarter:body \
      reach:AttackThrust:0.351:quarter:body extend:AttackThrust:0.44:quarter:body \
      pull:AttackThrust:0.625:quarter:body return:AttackThrust:0.75:quarter:body \
      aim:AttackThrust:0.28:front:arms side:AttackThrust:0.44:left:arms \
      contact1:AttackThrust:0.21:quarter:body:0.4,1.28,1.11:-0.17,1.13,0.28 \
      contact2:AttackThrust:0.351:quarter:body:0.36,1.48,1.08:-0.17,1.045,0.335 \
      contact3:AttackThrust:0.44:quarter:body:-0.75,1.36,1.24:-0.205,1.00,0.36 \
      contact4:AttackThrust:0.625:quarter:body:0.47,1.17,0.96:-0.14,1.13,0.28 \
      hold:Standing:0:quarter:body:-0.94,1.13,0.45:-0.42,1.00,0.235
    capture b head1:Attack:0.119:right:shoulders head2:Attack:0.119:front:shoulders \
      head3:Attack:0.119:quarter:shoulders walk:Walk2:0.31:front:body \
      hold:Walk2:0.533:quarter:body:-0.78,0.73,0.44:-0.34,0.85,0.055 \
      hold2:Walk2:0.533:quarter:body:-0.24,0.59,-0.37:-0.34,0.85,0.055
    capture c walk:Walk2:0.31:quarter:body head1:Attack:0.119:left:shoulders \
      head2:Attack:0.119:front:shoulders head3:Attack:0.119:quarter:shoulders \
      hold:Walk2:0.533:quarter:body:-0.56,0.61,0.45:-0.34,0.85,0.055
done
sheet motion 6 355 "$out/"{v4,v8}_a_{start,ready,reach,extend,pull,return}.png
sheet contact 4 420 "$out/"{v4,v8}_a_contact{1,2,3,4}.png
sheet head 3 370 "$out/"{v4,v8}_{b,c}_head{1,2,3}.png
sheet walk 4 380 "$out/"{v4,v8}_{a_aim,a_side,b_walk,c_walk}.png
sheet hold 4 380 "$out/"{v4,v8}_{a_hold,b_hold,b_hold2,c_hold}.png
node "$c/claude_shared/check_viewer.mjs" "$url" 270 > "$p/work/f1/final/viewer.json"

