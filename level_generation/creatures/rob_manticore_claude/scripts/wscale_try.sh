#!/usr/bin/env bash
# Try wing scales and raises on the v4 export and measure them against Maestro (wing_size.py).
# Usage: wscale_try.sh <scale> <overrides json> [<scale> <overrides json> ...]
set -uo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
while [[ $# -ge 2 ]]; do
  s=$1; o=$2; shift 2
  out="$M/work/wscale/try_${s}_$(basename "$o" .json).glb"
  "$P" "$M/scripts/wing_scale.py" "$M/export/rob_manticore.glb" "$out" "$s" "$o" 2>&1 | grep "WING SCALE"
  "$P" "$M/scripts/wing_size.py" "$out" Standing 2>&1 | grep -v "Unexp\|frozen"
done
