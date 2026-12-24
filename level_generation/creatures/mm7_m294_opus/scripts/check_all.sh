#!/bin/bash
# every check and board of STOP A2 on the finished mesh and clips; logs in work/logs/
P=$(cd "$(dirname "$0")/.." && pwd); C=$(cd "$P/.." && pwd); L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$P/work/clay.glb; export T=3 TMPDIR=$P/work/tmp; BL="/snap/bin/blender --background --factory-startup --python"; cd "$P" || exit 1; mkdir -p review/checks
./py gates.py > "$L/gates.out" 2>&1
./py export_clay.py > "$L/export.out" 2>&1
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m294.glb --candidate "$G" --set walking=Walking --set run=Jog; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G"; echo "exit $?"; } > "$L/shared.out" 2>&1
sed 's/LOD0/Body/g' "$G" > "$P/work/tmp/look.glb"
bash "$C/opus_wave/on_server.sh" $BL "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$L/see.out" 2>&1
bash "$C/opus_wave/on_server.sh" $BL "$C/claude_shared/look_check.py" -- "$P/work/tmp/look.glb" "$P/review/checks/head_turn.png" --turns "0,0;60,0;-60,0;60,-20;-60,20;0,30;0,-30;45,-30" > "$L/look.out" 2>&1
./py stretch.py > "$L/stretch.out" 2>&1
./py boards2.py > "$L/boards.out" 2>&1
