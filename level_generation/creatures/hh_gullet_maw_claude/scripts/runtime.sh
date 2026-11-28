#!/usr/bin/env bash
# Runtime chain after scripts/export.py (run the whole chain in ONE Hesper slot: slot.sh 16 scripts/runtime.sh <m>):
#   prepare_actor_glb -> build_actor_lods (LOD1 + shadows) -> skins/extras -> emission -> far LODs (lod_repair) -> export
#   runtime.sh maw|ganglion
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
repo="$(cd "$here/../../.." && pwd)"
m="$1"
w="$here/work"
shared="$repo/level_generation/creatures/claude_shared"
case "$m" in
  maw) node=Maw; stem=hh_gullet_maw; dead=DeadThroat ;;
  ganglion) node=Ganglion; stem=hh_ganglion; dead=DeadKnot ;;
esac
python3 "$repo/tools/prepare_actor_glb.py" "$w/${m}_raw.glb" "$w/${m}_lod0.glb"
/snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 --python-exit-code 1 \
  --python "$repo/tools/build_actor_lods.py" -- "$w/${m}_lod0.glb" "$w/${m}_lods.glb" --mesh-node "$node" \
  2>&1 | grep -E "LOD triangles|Error|error" || true
[[ -f "$w/${m}_lods.glb" ]]
if [[ "$m" == maw ]]; then
  python3 "$shared/region_variants.py" "$w/${m}_lods.glb" "$w/${m}_var.glb" "$here/textures/maw_ramps.json" \
    --extra Maw openyamm_specular=0 --extra Maw pbr.metallicFactor=0 \
    --extra DeadThroat openyamm_specular=0 --extra DeadThroat pbr.metallicFactor=0 \
    --extra DeadThroat 'pbr.baseColorFactor=[0.30,0.22,0.22,1.0]'
  python3 "$shared/emission.py" "$w/${m}_var.glb" "$w/${m}_detailed.glb" --material Maw \
    --mask "$here/textures/maw_emission.png" --color 1.0,0.16,0.04 --strength 2.0 --pulse 0.25,1.5
else
  python3 "$here/scripts/set_extras.py" "$w/${m}_lods.glb" "$w/${m}_var.glb" \
    Ganglion openyamm_specular=0 Ganglion pbr.metallicFactor=0 \
    DeadKnot openyamm_specular=0 DeadKnot pbr.metallicFactor=0 DeadKnot 'pbr.baseColorFactor=[0.42,0.30,0.36,1.0]'
  python3 "$shared/emission.py" "$w/${m}_var.glb" "$w/${m}_detailed.glb" --material Ganglion \
    --mask "$here/textures/ganglion_emission.png" --color 0.70,0.18,1.0 --strength 2.5 --pulse 0.3,1.2
fi
rm -f "$w/${m}_lods.geometry.glb"
# Far LODs (LOD playbook): the first ladder step that passes the gates.
export LOD_REPAIR_PYTHON="$repo/level_generation/creatures/lod_repair_claude/venv/bin/python"
export LOD_REPAIR_RUN="k7b_${stem}"
python3 "$repo/level_generation/creatures/lod_repair_claude/scripts/repair.py" --world hesper \
  --source "$w/${m}_detailed.glb" "$stem" 2>&1 | tail -15
echo "RUNTIME_DONE $m"
