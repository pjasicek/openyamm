#!/usr/bin/env bash
# Build the animation candidate on v7. Run through the project lease with a memory cap.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
r=$c/rise_of_baa
g=$c/claude_shared/gltf_venv/bin/python
q=$p/work/f1/final
mkdir -p "$q"
prop=$p/export/rob_soldier_spear.glb
source=$p/export/rob_soldier_v7.glb
target=$p/export/rob_soldier_v8.glb
"$g" "$r/scripts/splice_clip_channels.py" "$source" "$p/work/grip/rob_soldier_export_before_grip.glb" \
    "$q/free.glb" --clip AttackThrust --joints '^Bip01 L (Clavicle|UpperArm|Forearm|Hand|Finger|Index|Middle|Ring|Pinky|Thumb)'
python3 "$s/f1_pose.py" turn "$q/free.glb" "$q/turn.glb"
"$g" "$r/scripts/shaft_to_shoulder.py" "$q/turn.glb" "$prop" "$q/reach.glb" --clip AttackThrust --socket Xbase \
    --target 0.88 --window 0.12,0.68
"$g" "$s/thrust/helper_keys.py" "$q/reach.glb" "$q/ready.glb" AttackThrust
"$g" "$r/scripts/support_hand_rob.py" "$q/ready.glb" "$q/hold.glb" --props "$prop" --socket Xbase --side L \
    --fist "$r/grip_audit/fixes/soldier_work/fist_L_0.016.glb.fist.json" --clips AttackThrust \
    --s-range=0.10,1.40 --fps 240 --out-clear-palm 0.12 --follow --max-slide 0.45 --on 0.3 --merge 0.2 --ramp 0.075
python3 "$s/f1_pose.py" finish "$q/hold.glb" "$q/finish.glb"
"$g" "$s/thrust/helper_keys.py" "$q/finish.glb" "$q/locked.glb" AttackThrust
python3 "$s/f1_smooth.py" "$q/locked.glb" "$q/smooth.glb"
"$g" "$s/thrust/helper_keys.py" "$q/smooth.glb" "$target" AttackThrust
sha256sum "$target"

