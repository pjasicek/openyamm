#!/usr/bin/env bash
# Checks of the Blooddrinker runtime export: shared gates on the base Vampire (once) and on the export, their
# difference, motion audit against the base, texture quality, reduction UV audit, the wing gate on the final file and
# the lowest point per clip. Usage: bash scripts/run_checks_bd.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
repo=/home/pjasicek/github/OpenYAMM
rel=level_generation/creatures/rob_blooddrinker_claude
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/claude_shared
rev=$1
models=$here/export
if [[ $rev == pre_f4 ]]; then models=$models/pre_f4; fi
motion=$here/review/gates/motion_$rev
slot=("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16)
if [[ ${F4_BD_SLOT:-0} == 1 ]]; then slot=(); fi
if [[ ! -f "$here/review/gates/base/gates.json" ]]; then
  (cd "$repo" && "${slot[@]}" level_generation/creatures/claude_shared/gates/run_gates.sh "$rel/work/base/mm8_m468.glb" \
    --config "$rel/gates.json" --out "$rel/review/gates/base" > "$here/work/gates_base.log" 2>&1)
fi
(cd "$repo" && "${slot[@]}" level_generation/creatures/claude_shared/gates/run_gates.sh "${models#"$repo/"}/rob_blooddrinker.glb" \
  --config "$rel/gates.json" --out "$rel/review/gates/run_$rev" > "$here/work/gates_$rev.log" 2>&1)
echo "== gates"
sed -n 3p "$here/review/gates/run_$rev/gates.md"
python3 "$here/scripts/gates_diff.py" "$here/review/gates/base/gates.json" "$here/review/gates/run_$rev/gates.json" \
  | grep -v "row fields"
echo "== motion"
"$G" "$S/motion_audit.py" "$here/work/base/mm8_m468.glb" "$models/rob_blooddrinker.glb" \
  --out "$motion" 2>&1 | grep -v "Unexpected\|frozen\|glb$"
python3 "$here/scripts/motion_compare.py" "$motion/mm8_m468.json" \
  "$motion/rob_blooddrinker.json"
echo "== texture"
"$G" "$S/texture_quality.py" "$models/rob_blooddrinker.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== reduction uv"
"$G" "$S/reduction_uv_audit.py" "$models/rob_blooddrinker.glb" "$models/rob_blooddrinker_runtime_lod0.glb" \
  --json "$here/review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
echo "== lows"
"$G" "$here/scripts/base_lows.py" "$models/rob_blooddrinker.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== wings"
"$G" "$here/scripts/wing_gate.py" "$models/rob_blooddrinker.glb" "$here/review/wing_strip_final_$rev.png" 2>&1 | grep -v "Unexpected\|frozen" | tail -3
