#!/bin/bash
# shared gates on the clay GLB; logs in work/tmp
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_bar1_opus; T=$P/work/tmp; V=$C/claude_shared/gltf_venv/bin/python; G=$P/work/clay.glb
"$P/py" stretch.py > "$T/stretch.log" 2>&1 &
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_bar1.glb --candidate "$G" --set walking=Walking --set run=Jog --set sprint=Sprint; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G" "$P/work/mm6_bar1_sword_opus.glb"; echo "exit $?"; } > "$T/shared.log" 2>&1
TMPDIR=$T bash "$C/opus_wave/on_server.sh" /snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$T/see.log" 2>&1; rc=$?
[[ $rc != 75 ]] || { TMPDIR=$T bash "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$T/see.log" 2>&1; rc=$?; }
echo "see exit $rc" >> "$T/see.log"; wait
grep -v "lifted\|busy" "$T/stretch.log" | cut -c1-220; cut -c1-330 "$T/shared.log"; grep -v "^Blender\|^$" "$T/see.log" | tail -30 | cut -c1-260
