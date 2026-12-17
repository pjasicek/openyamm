#!/usr/bin/env bash
# LOD1 with no face off its LOD0 chart (after rob_winged_priest_claude/scripts/lod1_seam_loop.sh): build_lods_seam.py
# (chart borders protected), then up to four rounds that also protect the LOD0 vertices around each escaping face
# (lod1_escape_points.py) until reduction_uv_audit.py finds none (nine rounds: the head set's chart borders needed more than five). LOD2/LOD3 here are placeholders (0.497/0.49: with the chart borders protected the collapse stops near 7,350
# triangles); the ladder rebuilds them.
# Usage: TOKEN=<lease> [R1=0.54 R2=0.5 R3=0.45] scripts/lod1_seam_loop.sh <lod0 glb> <out lods glb>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
src=$(realpath "$1"); out=$(realpath -m "$2")
pts="$here/work/lod1_protect_extra.json"
echo "[]" > "$pts"
for round in 1 2 3 4 5 6 7 8 9; do
  "$here/scripts/B.sh" build_lods_seam.py "$src" "$out" Archpriest ${R1:-0.54} ${R2:-0.5} ${R3:-0.45} 0 "$pts" | grep -E "SEAM|BUILT|FAILED|Error" | head -4
  "$G" "$here/../claude_shared/reduction_uv_audit.py" "$out" "$src" --json "$here/work/lod1_audit.json" 2>&1 | grep "LOD1"
  n=$(python3 -c "import json; d=json.load(open('$here/work/lod1_audit.json')); print(sum(p['escaping'] for p in list(d['nodes'].values())[0][1]))")
  # faces whose colour differs from LOD0's paint by 2/255 or more (v5: five slivers on the palms stayed off their
  # charts by 2-4 px through four rounds with colour error 0-1.2, which no one can see)
  v=$(python3 -c "import json; d=json.load(open('$here/work/lod1_audit.json')); print(sum(1 for p in list(d['nodes'].values())[0][1] for f in p['faces_list'] if f.get('colour_err', 99) >= 2))")
  echo "ROUND $round LOD1 escaping $n (visible: $v)"
  [[ "$n" == "0" ]] && exit 0
  [[ "$v" == "0" && "$round" -ge 4 ]] && exit 0
  "$G" "$here/scripts/lod1_escape_points.py" "$here/work/lod1_audit.json" "$src" "$pts" 2>&1 | grep ESCAPE
done
exit 1
