#!/usr/bin/env bash
# Runtime chain after scripts/export.py (run in ONE Hesper slot: slot.sh 16 scripts/runtime.sh):
#   prepare_actor_glb -> build_actor_lods (LOD1 + shadows) -> skins (region ramps) -> emission per skin -> far LODs
#   (lod_repair) -> work/bloat_detailed.glb and the repair candidate (copied to export/ after its gates).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
w="$here/work"
shared="$repo/level_generation/creatures/claude_shared"
python3 "$repo/tools/prepare_actor_glb.py" "$w/bloat_raw.glb" "$w/bloat_lod0.glb"
/snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$w/bloat_lod0.glb" "$w/bloat_lods.glb" --mesh-node Bloat \
  2>&1 | grep -E "LOD triangles|Error|error" || true
[[ -f "$w/bloat_lods.glb" ]]
python3 "$shared/region_variants.py" "$w/bloat_lods.glb" "$w/bloat_var.glb" "$here/textures/bloat_ramps.json" \
  --extra Bloat openyamm_specular=0 --extra Bloat pbr.metallicFactor=0
python3 "$shared/emission.py" "$w/bloat_var.glb" "$w/bloat_detailed.glb" --material Bloat \
  --mask "$here/textures/bloat_emission.png" --strength 1.0 --pulse 0.25,1.4 \
  --color hh_bloat_a=0.78,0.95,0.12 --color hh_bloat_b=0.42,1.0,0.10 --color hh_bloat_c=0.62,1.0,0.38 \
  --color hh_bloat_swollen=1.0,0.68,0.08
export LOD_REPAIR_PYTHON="$repo/level_generation/creatures/lod_repair_claude/venv/bin/python"
export LOD_REPAIR_RUN="k7b_hh_bile_bloat"
python3 "$repo/level_generation/creatures/lod_repair_claude/scripts/repair.py" --world hesper \
  --source "$w/bloat_detailed.glb" hh_bile_bloat 2>&1 | tail -15
echo "RUNTIME_DONE"
