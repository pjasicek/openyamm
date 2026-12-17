#!/usr/bin/env bash
# Fidget right claws in the right wing membrane: turn the wing's leading bones (Xwa01 root, Xwb01) away from the
# hand instead of the arm, both push signs; three rounds each, on the AttackRanged/Hit2-cleared clips.
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
for b in "Xwa01" "Xwa01,-" "Xwb01" "Xwb01,-"; do
  echo "== bone=$b"
  ROUNDS=3 "$G" "$n/scripts/hand_clear.py" "$n/work/rig_v4t_hands.glb" "$n/work/wing_try.glb" "Fidget:R:bone=$b" 2>&1 | grep ROUND
done
