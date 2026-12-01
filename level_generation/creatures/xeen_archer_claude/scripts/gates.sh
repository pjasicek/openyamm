#!/usr/bin/env bash
# Evil Archer gates on a rig blend (default work/rig_v5.blend): wrist swing, forearm twist, arm stretch (G4), hand
# stretch (G5), contacts (G6, bow and arrow included), soles, jerk. Usage: scripts/gates.sh [blend] [> review/gates.txt]
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
B=${1:-$here/work/rig_v5.blend}
export BLADE_T=${BLADE_T:--0.7,0.7}
A="Standing Walking Running Attack AttackRanged Hit Death Fidget"
for s in "gate_wrist.py $B $A" "g4_weights.py $B gates ${G4_FRAMES:-AttackRanged:40 Attack:30 Walking:8 Running:6 Fidget:40 Hit:8 Death:40}" "g5_hand_stretch.py $B $A" "g6_contacts.py $B $A" \
         "sole_probe.py $B $A" "jerk_probe.py $B $A"; do
  echo "=== $s" | cut -c1-60; "$here/scripts/step.sh" $s
done
