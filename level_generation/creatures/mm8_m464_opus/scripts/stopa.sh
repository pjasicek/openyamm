#!/bin/bash
# everything STOP A needs, after low.py: rig, clips, numbers, clay GLB, see-through (server, else here), gait gate, boards
P=$(cd "$(dirname "$0")/.." && pwd); C=$(dirname "$P"); export TMPDIR="$P/work/tmp" T=4; L=$P/work/logs
[ "$1" = export ] || STEPS=${STEPS-rig_mesh} HIP=${HIP-Standing} bash "$P/scripts/round.sh" > "$L/round.out" 2>&1
"$P/py" export_clay.py > "$L/export.log" 2>&1
A="--python $C/opus_wave/see_through.py -- $P/work/clay.glb LOD0"
bash "$C/opus_wave/on_server.sh" /snap/bin/blender --background --factory-startup $A > "$L/see_glb.log" 2>&1; r=$?
[ $r = 75 ] && bash "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup $A > "$L/see_glb.log" 2>&1
"$C/claude_shared/gltf_venv/bin/python" "$C/claude_shared/postprocess/gait_gate.py" --world mm8 --model mm8_m464.glb --candidate "$P/work/clay.glb" --set walking=Walking --set run=Running > "$L/gait.log" 2>&1
"$P/py" see.py > "$L/see.out" 2>&1; "$P/py" boards.py > "$L/boards.log" 2>&1; "$P/py" look.py review/look.png > "$L/look.log" 2>&1
echo STOPA DONE
