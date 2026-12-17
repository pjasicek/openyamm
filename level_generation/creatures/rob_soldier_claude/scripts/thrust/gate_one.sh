#!/usr/bin/env bash
# Gate one thrust candidate: shared gates (gates_thrust.json), the arm and hand gate, and the rows against the chop.
# Usage: gate_one.sh <candidate glb (absolute)> <name>   -> review/gates/thrust_<name>/, review/gates/arm_hand_<name>.json
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_soldier_claude
IN=$1; V=$2
mkdir -p $P/review/gates/thrust_${V}
cd $R    # run_creature_blender.sh takes the script path relative to the repo
tools/run_creature_blender.sh --token 9d9eb5b81b2e48e0b8d0c755cc0af12a level_generation/creatures/rob_soldier_claude/scripts/gates_blender.py \
    $IN --config $P/gates_thrust.json --out $P/review/gates/thrust_${V} | tail -1 || true    # a FAIL row exits 1
python3 $P/scripts/thrust/vs_chop.py $P/review/gates/thrust_${V}/gates.json
python3 $P/scripts/arm_hand_gate.py $IN $P/review/gates/arm_hand_${V}.json --side 'L= L ' --side 'R= R ' --clips AttackThrust | grep '^AttackThrust'
