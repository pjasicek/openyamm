#!/usr/bin/env bash
# Lane L6: the shared gates on the family's installed base GLB (same gates.json), then l6_gate_vs_base.py against the
# R run in review/gates/final/shared. Logs in review/gates/final/. Run through heavyslot.sh 16.
# Usage: l6_gates_base.sh <family> <lease token> <base glb (assets_source path)>
set -u
f=$1
T=$2
B=$3
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
P=$C/rob_${f}_claude
G=$P/review/gates/final
$R/tools/run_creature_blender.sh --token "$T" level_generation/creatures/rob_${f}_claude/scripts/gates_blender.py \
    "$B" --config "$P/gates.json" --out "$G/shared_base" > "$G/shared_base.log" 2>&1
echo "shared_base rc $?"
python3 $C/rise_of_baa/scripts/l6_gate_vs_base.py "$G/shared/gates.json" "$G/shared_base/gates.json" \
    > "$G/vs_base.txt" 2>&1
head -3 "$G/vs_base.txt"
