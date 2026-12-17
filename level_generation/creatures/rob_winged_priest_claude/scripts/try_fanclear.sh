#!/usr/bin/env bash
# One fan_clear trial on the runtime LOD0 plus the shared gates (LOD0 only), printing the clearance report, the
# Running/Death arm accelerations and the new faults against the base Cleric's gates.
# Usage: scripts/try_fanclear.sh <name> [fan_clear options...]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
name=$1; shift
cd "$here"
"$G" scripts/fan_clear.py export/rob_winged_priest_runtime_lod0.glb "work/fc_$name.glb" work/wings/contour.json \
  work/wings_v1_info.json "$@" 2>&1 | grep -E "Running|Death" | cut -c1-330
"$G" scripts/fan_clear.py "work/fc_$name.glb" "work/fc_${name}_check.glb" work/wings/contour.json \
  work/wings_v1_info.json --report-only 2>&1 | grep -E "Running|Death" | cut -c1-330
cd "$repo"
"$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 level_generation/creatures/claude_shared/gates/run_gates.sh \
  "level_generation/creatures/rob_winged_priest_claude/work/fc_$name.glb" \
  --config level_generation/creatures/rob_winged_priest_claude/gates.json \
  --out "level_generation/creatures/rob_winged_priest_claude/work/gates_fc_$name" > /dev/null 2>&1 || true
cd "$here"
python3 scripts/gates_diff.py review/gates/base_cleric/gates.json "work/gates_fc_$name/gates.json" | grep -E "colour0|NEW|WORSE"
