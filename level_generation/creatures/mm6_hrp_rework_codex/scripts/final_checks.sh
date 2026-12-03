#!/usr/bin/env bash
set -u
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
set -e
python3 "$p/scripts/paint.py" > "$p/work/logs/paint_final.log"
python3 "$p/scripts/fit.py" "$p/work/repainted.glb" > "$p/work/logs/rig_final.log"
python3 "$p/scripts/stage.py" after > "$p/work/logs/cook_final.log"
# Record failures independently so that a camera or diagnostic cannot suppress the other evidence.
set +e
run() { name=$1; shift; "$@" > "$p/work/logs/${name}_final.log" 2>&1; result=$?; echo "$name $result" >> "$p/work/check-status.txt"; }
: > "$p/work/check-status.txt"
run game bash "$p/scripts/game.sh" after before
run viewer bash "$p/scripts/browser.sh"
run motion python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
run texture python3 "$p/../claude_shared/texture_quality.py" "$p/work/before_rework/mm6_hrp.glb" "$p/work/reduced.glb" "$p/export/mm6_hrp.glb" --json "$p/review/texture.json"
run winding python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/mm6_hrp.glb"
run trajectory python3 "$p/scripts/motion_study.py"
run shapes python3 "$p/scripts/donor_shapes.py"
run regression bash "$p/scripts/check_game.sh"
run arms python3 "$p/scripts/arm_hand_gate.py" "$p/export/mm6_hrp.glb" "$p/review/motion/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
run lod python3 "$p/scripts/lod_checks.py"
run colour python3 "$p/scripts/colour_drift.py"
run sheets python3 "$p/scripts/sheets.py"
run shell python3 "$p/scripts/shell_audit/check.py"
run hashes python3 "$p/scripts/mount_hashes.py"
