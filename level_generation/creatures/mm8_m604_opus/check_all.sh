#!/bin/bash
# export and every numeric check on the finished mesh and clips; logs in work/logs/
N=$(dirname "$(readlink -f "$0")"); C=$(dirname "$N"); L=$N/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$N/work/clay.glb; export T=2 LOCAL=1; mkdir -p "$L"
"$N/py" export_clay.py > "$L/export.out" 2>&1; tail -4 "$L/export.out"
run() { bash "$C/opus_wave/wave_heavy.sh" h "$@"; }
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm8 --model mm8_m604.glb --candidate "$G" --set walking=Walk2 --set run=Jog --set sprint=Sprint; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G"; echo "exit $?"; } > "$L/shared.out" 2>&1 &
"$N/py" stretch.py > "$L/stretch.out" 2>&1 &
{ run 6 /snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$G"; echo "see exit $?"; } > "$L/see.out" 2>&1 &
wait; "$N/py" gates.py > "$L/gates.out" 2>&1; echo CHECKED
