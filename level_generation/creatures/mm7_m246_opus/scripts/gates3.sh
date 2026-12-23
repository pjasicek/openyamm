#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# gates3.sh: export.py, then the three GLB gates (see_through, gait_gate, look_check); output in work/logs/gates3.txt
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); C=$(realpath "$R/.."); PY=$C/claude_shared/gltf_venv/bin/python; L=$R/work/logs
$PY "$D/export.py" "$R/work/lod0.glb" || exit 1
( "$C/opus_wave/server_blender.sh" mm7_m246_opus -- --python "$D/see_through.py" -- "$R/work/lod0.glb" > "$L/see_through.txt" 2>&1; [[ $? == 75 ]] && "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python "$D/see_through.py" -- "$R/work/lod0.glb" > "$L/see_through.txt" 2>&1 ) &
( "$C/opus_wave/server_blender.sh" mm7_m246_opus --with "$C/claude_shared/look_check.py" -- --python "$C/claude_shared/look_check.py" -- "$R/work/lod0.glb" "$R/review/look_check.png" --neck B_Neck --head B_Head --clip Standing $LOOK > "$L/look_check.txt" 2>&1; [[ $? == 0 ]] || "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python "$C/claude_shared/look_check.py" -- "$R/work/lod0.glb" "$R/review/look_check.png" --neck B_Neck --head B_Head --clip Standing $LOOK > "$L/look_check.txt" 2>&1 ) &
$PY "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m246.glb --candidate "$R/work/lod0.glb" --set walking=Walking --set run=Jog --set sprint=Sprint $GAIT > "$L/gait_gate.txt" 2>&1 &
wait; for f in see_through look_check gait_gate; do echo "== $f"; grep -v "Fra:\|Blender\|^$\|Saved" "$L/$f.txt" | tail -n 25 | cut -c1-400; done
