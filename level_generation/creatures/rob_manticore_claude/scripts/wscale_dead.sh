#!/usr/bin/env bash
# Dead-pose candidates for the grown wings: build each override set and strip Dead and Death (wing_gate.py).
# Usage: wscale_dead.sh <name> <overrides json> [<name> <json> ...]
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
while [[ $# -ge 2 ]]; do
  n=$1; o=$2; shift 2
  "$P" "$M/scripts/wing_scale.py" "$M/export/rob_manticore.glb" "$M/work/wscale/$n.glb" 1.7 "$o" 2>&1 | grep "WING SCALE" | cut -c1-60
  "$P" "$M/scripts/wing_gate.py" "$M/work/wscale/$n.glb" "$M/work/wscale/strip_$n.png" Dead Death 2>&1 | grep -v "Unexp\|frozen"
done
