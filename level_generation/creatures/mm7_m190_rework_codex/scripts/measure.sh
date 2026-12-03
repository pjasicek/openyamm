#!/usr/bin/env bash
# Run under one heavy slot after exporting.
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
c=$(dirname "$p")
repo=$(cd "$p/../../.." && pwd)
file="$p/export/mm7_m190.glb"
m="$p/review/metrics"
python3 "$c/claude_shared/motion_audit.py" "$file" --out "$m" >"$m/motion.log"
python3 "$c/audit_mm678_20261111/fixes/rebuild_measure.py" "$m/mm7_m190.json" biped standing=Standing walking=Walk2 run=Running attack_melee=Attack attack_ranged=Attack hit=Hit fidget=Fidget dying=Death >"$m/summary.json"
python3 "$c/claude_shared/texture_quality.py" "$file" --json "$m/atlas.json" >"$m/atlas.txt"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$file" "$p/export/mm7_m190_axe.glb" >"$m/winding.txt"
