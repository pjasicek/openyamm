#!/bin/bash
# every check on the finished mesh and clips; logs in work/logs/ (gates.py runs on its own)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$P/work/clay.glb; export T=3 TMPDIR=$P/work/tmp; BL="/snap/bin/blender --background --factory-startup --python"; mkdir -p "$P/review/checks"
"$P/py" export_clay.py > "$L/export.out" 2>&1
{ "$V" "$C/claude_shared/postprocess/gait_gate.py" --world mm6 --model mm6_mfp.glb --candidate "$G" --set walking=Walk2 --set run=Jog --set sprint=Sprint; echo "exit $?"; "$V" "$C/claude_shared/gait_gate.py" "$G"; echo "exit $?"; "$V" "$C/opus_wave/check_glb.py" "$G"; echo "exit $?"; } > "$L/shared.out" 2>&1
"$P/py" stretch.py > "$L/stretch.out" 2>&1
bash "$C/opus_wave/heavy3.sh" 6 $BL "$C/opus_wave/see_through.py" -- "$G" LOD0 > "$L/see.out" 2>&1; echo "see exit $?" >> "$L/see.out"
