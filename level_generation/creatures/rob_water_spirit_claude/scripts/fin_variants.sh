#!/usr/bin/env bash
# Hip-fin variants for tier B (fluke as t1): one params file per variant in work/fluke/fins/<name>.json, the candidate
# built and part-gated on the clips where the body bends or lies (Attack, Dead, Death, Fidget, Hit).
# Usage: bash scripts/fin_variants.sh <name> [...]
set -uo pipefail
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
d=$W/work/fluke/fins
for v in "$@"; do
  echo "== $v $(cat "$d/$v.json")"
  "$P" "$W/scripts/fluke_scale.py" "$W/export/rob_water_spirit_b_v1.glb" "$d/$v.glb" "$d/$v.json" 2>&1 | grep -E "^FIN" | cut -c1-160
  "$P" "$W/scripts/part_gate.py" "$d/$v.glb" Attack Dead Death Fidget Hit 2>&1 | grep -v "Unexpected\|frozen\|^plates"
done
