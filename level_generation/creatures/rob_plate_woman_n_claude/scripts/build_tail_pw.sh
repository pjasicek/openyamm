#!/usr/bin/env bash
# The tail of one tier's runtime build, from its prepared LOD0 (export/<name>_lod0.glb) on: LOD1 keeping the chart
# borders -> shadow fix -> far LODs by the ladder (heavy slot) -> floor -> tiny shadow parts -> the sword split ->
# winding. build_runtime_pw.sh ends by running this; run it alone to resume a build whose LOD stage failed.
# One LOD1 loop at a time (flock on work/lod1_loop.lock: Blender under the lease, shared work/lod1_*.json).
# Usage: TOKEN=<lease> scripts/build_tail_pw.sh <tier a|b|c> <tag>   Env: LADDER (see build_runtime_pw.sh)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; S="$repo/level_generation/creatures/claude_shared"
t="$1"; tag="$2"; W="$here/work"; X="$here/export"
name=rob_plate_woman; [[ "$t" != a ]] && name=rob_plate_woman_$t
p="pw${t}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
# one LOD1 loop at a time (Blender under the lease; shared work/lod1_*.json): the tiers' builds wait on this lock
flock "$W/lod1_loop.lock" bash "$here/scripts/lod1_seam_loop.sh" "$X/${name}_lod0.glb" "$X/${name}_lods.glb" \
  | grep -E "ROUND|FAILED|Error" || true
[[ "$X/${name}_lods.glb" -nt "$X/${name}_lod0.glb" ]] || { echo "LOD1 FAILED: ${name}_lods.glb not rebuilt"; exit 1; }
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$X/${name}_lods.glb" "$X/${name}_lods_shadowfix.glb" PlateWoman | tail -1
run="${name}_${tag}_$(date +%Y%m%d_%H%M%S)"; lr="$repo/level_generation/creatures/lod_repair_claude"
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 python3 "$lr/scripts/repair.py" --source "$X/${name}_lods_shadowfix.glb" --ladder "${LADDER:-c0.2499/0.0999,c0.2499/0.1249}" \
  "$name" 2>&1 | grep -E "RESULT|$name c|$name r")
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/$name/result.json")
echo "LADDER $run $step"
cp "$lr/work/$run/$name/$step.glb" "$W/${p}_ladder_$tag.glb"
Q "$G" "$S/floor/floor_fix.py" "$W/${p}_ladder_$tag.glb" "$W/${p}_floor_$tag.glb" $(cat "$here/scripts/floor_ops.txt") --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" "$here/scripts/shadow_tiny_parts.py" "$W/${p}_floor_$tag.glb" "$W/${p}_floor_$tag.glb" | tail -1
Q "$G" "$repo/tools/split_attachment.py" "$W/${p}_floor_$tag.glb" --joint Sword --body "$X/$name.glb" --attachment "$X/${name}_sword.glb" | tail -1
# LOD1 faces still off their chart (a corner took the neighbouring chart's UV copy at a seam; the seam loop's protected
# points cannot fix that): their UVs from the LOD0 chart under them (lod1_uv_fix.py), on the final body GLB
A="$W/lod1_final_${t}_$tag.json"
"$G" "$S/reduction_uv_audit.py" "$X/$name.glb" "$X/${name}_lod0.glb" --json "$A" 2>&1 | grep "LOD1" | cut -c1-140
python3 "$here/scripts/lod1_uv_fix.py" "$X/$name.glb" "$X/${name}_lod0.glb" "$A" "$X/$name.glb" | tail -1
"$G" "$S/reduction_uv_audit.py" "$X/$name.glb" "$X/${name}_lod0.glb" --json "$A" 2>&1 | grep "LOD1" | cut -c1-140
for f in $name.glb ${name}_sword.glb; do
  Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$X/$f" | tail -1
done
ls -la "$X/$name.glb" "$X/${name}_sword.glb"
