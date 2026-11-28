#!/usr/bin/env bash
# Finish the two kit pieces with custom animation or procedural geometry.
set -euo pipefail
kit="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$kit/../../.." && pwd)"
slot="$repo/level_generation/projects/hesper_hive/tools/slot.sh"
blend=("$slot" 16 blender -b --factory-startup --threads 8 --python-exit-code 1)
cd "$kit"

case "${1:-}" in
  hh_ward_heart)
    "${blend[@]}" --python scripts/build_heart.py
    python3 "$repo/tools/link_static_model_lods.py" work/hh_ward_heart/hh_ward_heart_raw.glb export/hh_ward_heart.glb
    "${blend[@]}" --python scripts/views.py -- export/hh_ward_heart.glb review/hh_ward_heart_tex.png tex 420
    ;;
  hh_spawn_pod_actor)
    name=hh_spawn_pod_actor
    work="$kit/work/$name"
    "${blend[@]}" --python scripts/build_pod_actor.py
    python3 "$repo/tools/prepare_actor_glb.py" "$work/${name}_raw.glb" "$work/lod0.glb"
    "${blend[@]}" --python "$repo/tools/build_actor_lods.py" -- "$work/lod0.glb" "$work/intact_lods.glb" --mesh-node PodMesh
    "${blend[@]}" --python "$repo/tools/build_actor_lods.py" -- "$work/intact_lods.glb" "$work/both_lods.glb" --mesh-node HuskMesh
    # Key mesh visibility after the Blender LOD imports. Animated mesh transforms import through an extra empty.
    python3 "$repo/tools/model_hide_collapsed_meshes.py" "$work/both_lods.glb" --write "$work/both_lods.glb"
    python="$repo/level_generation/creatures/lod_repair_claude/venv/bin/python"
    "$slot" 16 "$python" scripts/pod_lods.py "$work/both_lods.glb" "export/$name.glb"
    ;;
  *) echo 'Expected hh_ward_heart or hh_spawn_pod_actor' >&2; exit 2 ;;
esac
