#!/usr/bin/env bash
# Checks of the runtime export: shared gates (and the difference from the base Cleric's own run), motion audit
# against the base, texture quality, reduction UV audit, crescents against the floor. Usage: scripts/run_checks.sh <rev>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
rev=$1
cd "$repo"
level_generation/creatures/claude_shared/gates/run_gates.sh \
  level_generation/creatures/rob_winged_priest_claude/export/rob_winged_priest.glb \
  --config level_generation/creatures/rob_winged_priest_claude/gates.json \
  --out "level_generation/creatures/rob_winged_priest_claude/review/gates/run_$rev" > "$here/work/f3/shared_$rev.log" 2>&1 || grep -q '^GATES FAIL:' "$here/work/f3/shared_$rev.log"
cd "$here"
sed -n 3p "review/gates/run_$rev/gates.md"
python3 scripts/gates_diff2.py review/gates/base_cleric/gates.json "review/gates/run_$rev/gates.json" | grep -v "row fields"
"$G" ../claude_shared/motion_audit.py work/base/mm6_cle.glb export/rob_winged_priest.glb --out review/gates/motion \
  2>&1 | grep -v "Unexpected\|frozen"
python3 scripts/motion_compare.py review/gates/motion/mm6_cle.json review/gates/motion/rob_winged_priest.json
"$G" ../claude_shared/texture_quality.py export/rob_winged_priest.glb 2>&1 | grep -v "Unexpected\|frozen"
"$G" ../claude_shared/reduction_uv_audit.py export/rob_winged_priest.glb export/rob_winged_priest_runtime_lod0.glb \
  --json "review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
# the crescents against the floor in every clip (the shared gate checks props only against the body)
"$G" scripts/crescent_floor.py export/rob_winged_priest.glb export/rob_winged_priest_crescents.glb \
  --json "review/gates/crescent_floor_$rev.json" 2>&1 | grep -v "Unexpected\|frozen"
# graft seam (audit lane F3, 2026-12-12): open edges, covered stubs, cuff gap and stretch at both wrists, every clip
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" export/rob_winged_priest.glb \
  --zone L_forearm:LeftForeArm,LeftHand --zone R_forearm:RightForeArm,RightHand \
  --json "review/gates/graft_seam_a_$rev.json" 2>&1 | grep -v "Unexpected\|frozen" \
  | tee "review/gates/graft_seam_a_$rev.txt" | grep -v "^    "
