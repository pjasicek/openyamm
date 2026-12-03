#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
shared="$p/../claude_shared"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
python3 "$p/scripts/contracts.py"
if [[ $# -eq 0 ]]; then set -- before after; fi
for side in "$@"; do
    f="$p/work/before_rework/mm7_m394.glb"
    if [[ $side = after ]]; then f="$p/export/mm7_m394.glb"; fi
    python3 "$shared/motion_audit.py" "$f" --out "$p/review/$side"
    python3 "$p/../audit_mm678_20261111/fixes/rebuild_measure.py" "$p/review/$side/mm7_m394.json" other \
        standing=Standing walking=Walking run=Walking attack_melee=Attack attack_ranged=Attack hit=Hit dying=Death \
        dead=Dead fidget=Standing > "$p/review/$side/score.json"
    python3 "$shared/texture_quality.py" "$f" --json "$p/review/$side/texture.json"
    python3 "$shared/detached_parts_audit.py" "$f" --fps 48 --json "$p/review/$side/parts.json"
    python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$f" > "$p/review/$side/winding.txt"
done
python3 "$shared/reduction_uv_audit.py" "$p/export/mm7_m394.glb" "$p/work/before_rework/mm7_m394.glb" \
    --json "$p/review/after/chart-diff.json"
python3 "$shared/flat_shading_check.py" "$p/export/mm7_m394.glb"
