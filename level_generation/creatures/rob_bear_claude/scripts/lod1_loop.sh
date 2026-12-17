#!/usr/bin/env bash
# LOD1 with no face off its LOD0 chart (after rob_witch_claude/scripts/lod1_seam_loop.sh): build_actor_lods.py with
# the seam vertices held, then rounds that also hold the LOD0 vertices around each escaping LOD1 face
# (lod1_escape_spheres.py -> EXTRA_PROTECT) until reduction_uv_audit.py finds none. LOD2/LOD3 are rebuilt by the ladder.
# Usage: lod1_loop.sh <runtime lod0 glb> <out lods glb>
set -euo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
src=$1; out=$2
sph="$n/work/lod1_protect_spheres.json"
echo "[]" > "$sph"
for round in 1 2 3 4 5 6; do
  EXTRA_PROTECT="$sph" SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 bash "$n/scripts/B.sh" build_actor_lods.py "$src" "$out" \
    --mesh-node Bear --max-influences 4 | grep -E "PROTECT|LOD triangles" | head -3
  "$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/reduction_uv_audit.py "$out" "$src" \
    --json "$n/work/lod1_audit.json" 2>&1 | grep "LOD1" | cut -c1-150
  e=$(python3 -c "import json; d=json.load(open('$n/work/lod1_audit.json')); print(sum(p['escaping'] for p in list(d['nodes'].values())[0][1]))")
  echo "ROUND $round LOD1 escaping $e"
  [[ "$e" == "0" ]] && exit 0
  python3 "$n/scripts/lod1_escape_spheres.py" "$n/work/lod1_audit.json" "$sph"
done
exit 1
