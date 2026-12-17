#!/usr/bin/env bash
# Protect the original chart borders during the first collapse. A second collapse
# round overprotected the wing membranes. Fit the remaining concave-chart
# triangles in UV space without changing the level's shape or triangle budget.
# Usage: lod1_seam_loop.sh <runtime LOD0 glb> <output glb>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
repo=/home/pjasicek/github/OpenYAMM
shared=$repo/level_generation/creatures/claude_shared
rob=$repo/level_generation/creatures/rise_of_baa
src=$(realpath "$1")
out=$(realpath -m "$2")
slot=("$rob/scripts/heavyslot.sh" 16)
if [[ ${F4_BD_SLOT:-0} == 1 ]]; then slot=(); fi
first=$here/work/f4_seams.glb
"${slot[@]}" "$repo/tools/run_creature_blender.sh" --token "${CREATURE_TOKEN:?expected project lease}" \
    level_generation/creatures/rob_blooddrinker_claude/scripts/build_lods_seam.py \
    "$src" "$first" M468 0.5 0.45 0.4 0 > "$here/work/bls.txt" 2>&1
log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$here/work/bls.txt" | head -1)
grep -E "SEAM|LOD triangles|BUILT" "$log"
python3 "$rob/lanes/b2/b2_lod1.py" blooddrinker "$first" "$out"
"$shared/gltf_venv/bin/python" "$shared/reduction_uv_audit.py" "$out" "$src" --json "$here/work/lod1_audit.json" \
    2>&1 | grep "LOD1"
jq -e '[.nodes[][1][].escaping] | length == 2 and all(. == 0)' "$here/work/lod1_audit.json"
