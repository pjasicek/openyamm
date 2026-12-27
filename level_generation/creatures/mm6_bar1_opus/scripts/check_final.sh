#!/bin/bash
# every shared check on the textured export (export/mm6_bar1_opus.glb); logs work/logs/final_*.out
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$P/export/mm6_bar1_opus.glb; export TMPDIR=$P/work/tmp
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_bar1.glb --candidate "$G" --set walking=Walking --set run=Jog --set sprint=Sprint; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G"; echo "exit $?"; } > "$L/final_gates.out" 2>&1
bash "$C/opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --python "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$L/final_see.out" 2>&1; echo "see exit $?" >> "$L/final_see.out"
