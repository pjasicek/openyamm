#!/usr/bin/env bash
# The brood heart actor (intact heart + burst husk, rigid two-mesh rig, heartbeat clips), after hh_kit_claude's
# finish_special.sh hh_spawn_pod_actor. Needs export/hh_brood_heart.glb and export/hh_brood_heart_husk.glb.
set -euo pipefail
kit="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$kit/../../.." && pwd)"
slot="$kit/scripts/vp_slot.sh"
blend=("$slot" 16 /snap/bin/blender -b --factory-startup --threads 8 --python-exit-code 1)
cd "$kit"
name=hh_brood_heart_actor
work="$kit/work/$name"; mkdir -p "$work"
"${blend[@]}" --python scripts/build_heart_actor.py
python3 "$repo/tools/prepare_actor_glb.py" "$work/${name}_raw.glb" "$work/lod0.glb"
"${blend[@]}" --python "$repo/tools/build_actor_lods.py" -- "$work/lod0.glb" "$work/intact_lods.glb" --mesh-node PodMesh
"${blend[@]}" --python "$repo/tools/build_actor_lods.py" -- "$work/intact_lods.glb" "$work/both_lods.glb" --mesh-node HuskMesh
python3 "$repo/tools/model_hide_collapsed_meshes.py" "$work/both_lods.glb" --write "$work/both_lods.glb"
python="$repo/level_generation/creatures/lod_repair_claude/venv/bin/python"
"$slot" 16 "$python" scripts/heart_lods.py "$work/both_lods.glb" "export/$name.glb"
python3 "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "export/$name.glb" | tail -1
echo HEART_ACTOR_DONE
