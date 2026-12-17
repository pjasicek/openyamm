#!/usr/bin/env bash
# Shared gates on the installed (pre-forearm-fix) export, for the diff against a candidate run.
# Usage: gates_installed.sh <candidate rev>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
rel=level_generation/creatures/rob_fallen_angel_claude
here=$repo/$rel
cd "$repo" || exit 1
HEAVYSLOT_PRIO=1 level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 16 \
  level_generation/creatures/claude_shared/gates/run_gates.sh "$rel/work/forearm/before_fix/rob_fallen_angel.glb" \
  --config "$rel/gates.json" --out "$rel/review/gates/run_installed" > "$here/work/gates_installed.log" 2>&1
sed -n 3p "$here/review/gates/run_installed/gates.md"
python3 "$here/scripts/gates_diff.py" "$here/review/gates/run_installed/gates.json" "$here/review/gates/run_$1/gates.json" \
  | grep -v "row fields"
