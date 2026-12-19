#!/usr/bin/env bash
# Replay from the accepted colour export and keep all review evidence even if the neck fails.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
shared="$p/../claude_shared"
look="$p/review/look"
glb="$p/export/mm6_pman_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python=("$root/tools/heavy.sh" 12 python3)
blender=("$root/tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python)
sheet=("${blender[@]}" "$shared/look_check.py" -- "$glb")

"${python[@]}" "$s/head_turn.py"
"${blender[@]}" "$s/turn_master.py"
"${python[@]}" "$s/turn_gate.py"
"${blender[@]}" "$s/turn_contact.py"
"${python[@]}" "$s/gate4.py" --turn
"${blender[@]}" "$s/reimport.py" -- --turn
"${python[@]}" "$s/gait.py" | tee "$p/review/gait_gate.txt"
"$shared/gltf_venv/bin/python" -W ignore "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$glb" | tee "$p/review/s4/winding.txt"
bash "$s/stage4.sh" review

"${blender[@]}" "$s/turn_set.py"
"${blender[@]}" "$s/turn_profile.py"
magick "$p"/work/set5_{0,1,2}.png +append "$look/head_set.png"
"${sheet[@]}" "$look/after_pman.png"
"${sheet[@]}" "$look/after_fidget.png" --clip Fidget
"${sheet[@]}" "$p/work/jaws5.png" --turns '60,0;-60,0' --cols 2 --size 1050
magick "$p/work/jaws5.png" -crop 740x510+155+450 +repage "$look/jaw_plus60.png"
magick "$p/work/jaws5.png" -crop 740x510+1205+450 +repage "$look/jaw_minus60.png"

jq -se 'all(.[]; length == 8) and all(.[0][]; .edges_and_normals_pass) and
    all(.[1][]; .rest_pairs == 0 and .new_pairs_by_pose == {})' "$look/turns.json" "$look/contact.json"
