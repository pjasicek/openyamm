#!/usr/bin/env bash
# LOD1 with no face off its LOD0 chart: build_lods_seam.py (chart borders protected), then up to four rounds that also
# protect the LOD0 vertices around each escaping face (lod1_escape_points.py) until reduction_uv_audit.py finds none.
# Usage: scripts/lod1_seam_loop.sh <fanclear lod0 glb> <out lods glb>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
src=$(realpath "$1"); out=$(realpath -m "$2")
pts="$here/work/lod1_protect_extra.json"
echo "[]" > "$pts"
for round in 1 2 3 4 5; do
  "$repo/tools/run_creature_blender.sh" --token "${CREATURE_TOKEN:?expected Water Spirit lease token}" \
    level_generation/creatures/rob_water_spirit_claude/scripts/build_lods_seam.py \
    "$src" "$out" M282 0.5 0.45 0.4 0 "$pts" > "$here/work/bls.txt" 2>&1
  log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$here/work/bls.txt" | head -1)
  grep -E "SEAM|LOD triangles|rror" "$log" | head -3
  "$G" "$here/../claude_shared/reduction_uv_audit.py" "$out" "$src" --json "$here/work/lod1_audit.json" 2>&1 | grep "LOD1"
  n=$(python3 -c "import json; d=json.load(open('$here/work/lod1_audit.json')); print(sum(p['escaping'] for p in list(d['nodes'].values())[0][1]))")
  echo "ROUND $round LOD1 escaping $n"
  [[ "$n" == "0" ]] && exit 0
  "$G" "$here/scripts/lod1_escape_points.py" "$here/work/lod1_audit.json" "$src" "$pts" 2>&1 | grep ESCAPE
done
echo "LOD1 ESCAPES REMAIN after 5 rounds"
exit 1
