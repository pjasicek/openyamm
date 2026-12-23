#!/bin/bash
# pictures and numbers of the second look, after the clips: look2.sh. The boards run on the server beside the see-through test there and the gait gate here.
P=$(cd "$(dirname "$0")/.." && pwd); C=$(dirname "$P"); export TMPDIR=$P/work/tmp T=4; L=$P/work/logs; S=$C/opus_wave/on_server.sh; H=$C/opus_wave/heavy3.sh; PY=$C/claude_shared/gltf_venv/bin/python
"$P/py" export_clay.py > "$L/export.log" 2>&1 || { cat "$L/export.log"; exit 1; }
B=(/snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$P/work/clay.glb" LOD0)
( bash "$S" "${B[@]}" > "$L/see_glb.log" 2>&1; [ $? = 75 ] && bash "$H" 6 "${B[@]}" > "$L/see_glb.log" 2>&1 ) &
( "$PY" "$C/opus_wave/check_glb.py" "$P/work/clay.glb" > "$L/check_glb.log" 2>&1; "$PY" "$C/claude_shared/postprocess/gait_gate.py" --world mm8 --model mm8_m464.glb --candidate "$P/work/clay.glb" --set walking=Walking --set run=Running > "$L/gait.log" 2>&1 ) &
CAP=8 bash "$P/scripts/anywhere.sh" bash "$P/scripts/look2_boards.sh"
wait; grep -hE "SEE|RESULT|PASSED|FAIL" "$L/see_glb.log" "$L/check_glb.log" "$L/gait.log"; echo LOOK2 DONE
