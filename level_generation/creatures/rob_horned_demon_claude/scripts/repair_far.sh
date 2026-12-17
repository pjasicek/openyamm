#!/bin/bash
# Keep the solved near and first reduction. Test separate maps at distance.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
src=$PWD/work/f3/f5/final.glb
name=rob_horned_demon
c=$(realpath ..)
cd "$c/lod_repair_claude"
export LOD_REPAIR_RUN=${1:-rob_hd_$(date +%Y%m%d_%H%M%S)}
export LOD_REPAIR_PYTHON="$PWD/venv/bin/python" LOD_RENDER_CULL=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 NUMBA_NUM_THREADS=2
echo "$PWD/work/$LOD_REPAIR_RUN/$name"
"$c/rise_of_baa/scripts/heavyslot.sh" 16 python3 scripts/repair.py --source "$src" "$name"
d=$PWD/work/$LOD_REPAIR_RUN/$name
p=$(dirname "$src")
jq -e '.accepted and .chosen == "r25_12"' "$d/result.json"
"$c/rise_of_baa/scripts/heavyslot.sh" 16 "$LOD_REPAIR_PYTHON" scripts/fix_variant_maps.py \
    "$d/r25_12.glb" "$p/far.glb" --all --param "$d/r25_12.built.glb" --levels 2,3
PYTHONPATH="$c/rob_outlaw_claude/scripts" python3 "$c/rise_of_baa/lanes/b2/b2_lod1.py" \
    horned_demon "$p/far.glb" "$p/clean.glb" --colour-only
python3 "$c/claude_shared/reduction_uv_audit.py" "$p/clean.glb" "$p/far.glb" --json "$p/clean.uv.json" \
    > "$p/clean.uv.txt"
test "$(grep -cE ' escaping +0 ' "$p/clean.uv.txt")" -eq 8
sha256sum "$p/clean.glb"
