#!/usr/bin/env bash
# Runtime chain after scripts/export.py (run inside ONE Hesper slot: slot.sh 16 scripts/runtime.sh):
#   prepare_actor_glb -> build_actor_lods (LOD1 + shadows) -> skin + extras -> emission (sac, eyes) -> far LODs
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
w="$here/work"
shared="$repo/level_generation/creatures/claude_shared"
python3 "$repo/tools/prepare_actor_glb.py" "$w/queen_raw.glb" "$w/queen_lod0.glb"
/snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$w/queen_lod0.glb" "$w/queen_lods.glb" --mesh-node Queen \
  2>&1 | grep -E "LOD triangles|Error|error" || true
[[ "$w/queen_lods.glb" -nt "$w/queen_lod0.glb" ]]
python3 "$shared/region_variants.py" "$w/queen_lods.glb" "$w/queen_var.glb" "$here/textures/queen_ramps.json" \
  --extra Queen openyamm_specular=0 --extra Queen pbr.metallicFactor=0 \
  --extra SacDead openyamm_specular=0 --extra SacDead pbr.metallicFactor=0 \
  --extra SacDead 'pbr.baseColorFactor=[0.32,0.22,0.24,1.0]'
python3 "$shared/emission.py" "$w/queen_var.glb" "$w/queen_em1.glb" --material QueenBody \
  --mask "$here/textures/queen_emission.png" --color 1.0,0.33,0.06 --strength 1.0 --pulse 0.3,2.0
python3 "$shared/emission.py" "$w/queen_em1.glb" "$w/queen_detailed.glb" --material QueenHead \
  --mask "$here/textures/queen_head_emission.png" --color 1.0,0.45,0.1 --strength 1.0
export LOD_REPAIR_PYTHON="$repo/level_generation/creatures/lod_repair_claude/venv/bin/python"
export LOD_REPAIR_RUN="vc1_hh_hive_queen"
python3 "$repo/level_generation/creatures/lod_repair_claude/scripts/repair.py" --world hesper \
  --source "$w/queen_detailed.glb" hh_hive_queen 2>&1 | tail -15
echo RUNTIME_DONE
