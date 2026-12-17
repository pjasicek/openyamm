#!/usr/bin/env bash
# staff_clear_trial.sh <tag> <Clip=deg> [...]: staff_clear.py applied to a copy of export/rob_succubus.glb (the latest
# build), then run_gates on that copy (priority heavy slot) into work/clear_trials/<tag>/, and its prop_body and
# arm_body rows against review/gates/gates.json (fix lane, 2026-12-12; a trial only: the build adds the step for real).
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$R/rob_succubus_claude
G=$R/claude_shared/gltf_venv/bin/python
tag=$1; shift; o=$S/work/clear_trials/$tag
mkdir -p "$o"
"$G" "$S/scripts/staff_clear.py" "$S/export/rob_succubus.glb" "$o/rob_succubus.glb" "$@" 2>&1 | grep -E "CLEAR|WROTE"
export HEAVYSLOT_PRIO=1
$R/rise_of_baa/scripts/heavyslot.sh 6 bash $R/claude_shared/gates/run_gates.sh "$o/rob_succubus.glb" \
  --config "$S/gates.json" --out "$o" > "$o/run_gates.log" 2>&1
echo "run_gates exit $?"
python3 "$R/rob_witch_claude/scripts/fix_gate_worst.py" "$S/review/gates/gates.json" "$o/gates.json" \
  prop_body_penetration_mm arm_body_penetration_mm | grep -E "Walking|Running"
