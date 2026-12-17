#!/usr/bin/env bash
# Hand-roll variants of the splice (TWIST_SHARE: share of the hand's roll put on the forearm; negative = the hand
# drops its roll) with the shared gates on each, printing the wrist, forearm and upper-arm roll rows next to the base.
# Usage: scripts/try_twist.sh <share> [<share> ...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
shared=$repo/level_generation/creatures/claude_shared
HS=$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
mkdir -p "$here/work/twist"
for s in "$@"; do
  TWIST_SHARE=$s python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
    "$here/work/twist/fe_$s.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" "$here/work/body_lod2.npz" \
    a="$here/textures/rob_a" 2>&1 | grep TWIST
  "$HS" 16 "$shared/gates/run_gates.sh" "$here/work/twist/fe_$s.glb" --config "$here/gates.json" \
    --out "$here/work/twist/gates_$s" > "$here/work/twist/gates_$s.log" 2>&1
done
for g in wrist_roll_deg forearm_roll_deg upper_arm_roll_deg; do
  echo "== $g: base, then $*"
  python3 "$here/scripts/gate_rows.py" $g "$here/review/gates/base_fie1/gates.json" \
    $(for s in "$@"; do echo "$here/work/twist/gates_$s/gates.json"; done)
done
