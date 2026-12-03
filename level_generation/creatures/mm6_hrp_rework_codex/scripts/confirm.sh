#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
for round in 1 2 3; do
    if python3 -c "import json;r=json.load(open('$p/review/motion/arms.json'))['clips'];assert max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for q in r.values() for v in q.values())<.65" 2>/dev/null; then break; fi
    python3 "$p/scripts/polish.py" > "$p/work/logs/clearance-pass-$round.json"
    if rg -qx '\[\]' "$p/work/logs/clearance-pass-$round.json"; then break; fi
    python3 "$p/scripts/arm_hand_gate.py" "$p/export/mm6_hrp.glb" "$p/review/motion/arms.json" --side L=L --side R=R --forearm ForeArm --arm-names Shoulder,Arm,Hand,Finger --exact > "$p/work/logs/arms-post-$round.log"
done
python3 "$p/../claude_shared/motion_audit.py" "$p/export/mm6_hrp.glb" --out "$p/review/motion/after"
python3 "$p/scripts/stage.py" after > "$p/work/logs/cook_final.log"
run() { name=$1; shift; result=0; "$@" > "$p/work/logs/${name}_final.log" 2>&1 || result=$?; echo "$name $result" >> "$p/work/check-status.txt"; }
: > "$p/work/check-status.txt"
run regression bash "$p/scripts/check_game.sh"
run game env A10_VERSION=after python3 "$p/scripts/game_tiers.py"
run viewer bash "$p/scripts/browser.sh"
run trajectory python3 "$p/scripts/motion_study.py"
run shapes python3 "$p/scripts/donor_shapes.py"
run continuity python3 "$p/scripts/continuity.py"
run texture python3 "$p/../claude_shared/texture_quality.py" "$p/work/before_rework/mm6_hrp.glb" "$p/work/reduced.glb" "$p/export/mm6_hrp.glb" --json "$p/review/texture.json"
run winding python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/mm6_hrp.glb"
cp "$p/work/logs/winding_final.log" "$p/review/winding.log"
run colour python3 "$p/scripts/colour_drift.py"
run lod python3 "$p/scripts/lod_checks.py"
run shell python3 "$p/scripts/shell_audit/check.py"
run sheets python3 "$p/scripts/sheets.py"
run hashes python3 "$p/scripts/mount_hashes.py"
if rg ' [1-9][0-9]*$' "$p/work/check-status.txt"; then exit 1; fi
