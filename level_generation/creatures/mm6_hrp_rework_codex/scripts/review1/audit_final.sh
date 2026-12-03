#!/usr/bin/env bash
set -eu
d=$(cd "$(dirname "$0")" && pwd)
p=$(realpath "$d/../..")
repo=$(realpath "$p/../../..")
out="$p/review/review1"
w="$p/work/review1"
src="$p/export/mm6_hrp.glb"
cd "$repo"
run() { label=$1; shift; rc=0; "$@" > "$w/$label.log" 2>&1 || rc=$?; echo "$label $rc" >> "$out/status.tsv"; }
: > "$out/status.tsv"
run stage python3 "$p/scripts/stage.py" after
run mobile python3 "$d/mobile.py"
run cook-verify python3 tools/cook_models.py --verify --dev "$p/work/cooked" --android "$p/work/review1/android" --only 'worlds/mm6/models/mm6_hrp.glb'
run regressions bash "$p/scripts/check_game.sh"
run winding python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$src"
run near-invariants python3 "$d/verify_far_only.py" "$w/signed.glb" "$src"
run floor python3 "$d/floor_audit.py" --world mm6 --match 'BHarpy*' --json "$out/floor.json"
run motion python3 "$p/../claude_shared/motion_audit.py" "$src" --out "$out/motion"
run trajectory python3 "$p/scripts/motion_study.py"
run continuity python3 "$p/scripts/continuity.py"
run arms python3 "$p/scripts/arm_hand_gate.py" "$src" "$out/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact
run shell python3 "$p/scripts/shell_audit/check.py"
run static python3 "$d/lod_static.py" "$src"
run shadow python3 "$d/posed_shadow.py" "$w/december.glb" "$src"
run texture python3 "$p/../claude_shared/texture_quality.py" "$p/work/before_rework/mm6_hrp.glb" "$p/work/reduced.glb" "$src" --json "$out/atlas.json"
run viewer bash "$p/scripts/browser.sh"
run hashes python3 "$p/scripts/mount_hashes.py"
