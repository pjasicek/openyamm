#!/bin/bash
# final_gates.sh: every gate on the painted model export/mm8_m604.glb (and its sword); logs work/logs/f_*.out
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$P/export/mm8_m604.glb; export T=2 LOCAL=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; cd $P
{ $V $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m604.glb --candidate $G --set walking=Walk2 --set run=Jog --set sprint=Sprint; echo "exit $?"; $V $C/claude_shared/gait_gate.py $G; echo "exit $?"; $V $C/opus_wave/check_glb.py $G; echo "exit $?"; } > $L/f_shared.out 2>&1 &
{ $V $C/claude_shared/texture_quality.py $G export/mm8_m604_sword_opus.glb; } > $L/f_tex.out 2>&1 &
{ bash $C/opus_wave/wave_heavy.sh h 6 /snap/bin/blender --background --factory-startup --python $C/opus_wave/see_through.py -- $G LOD0; } > $L/f_see.out 2>&1 &
wait; T=6 ./py gates.py > $L/f_gates.out 2>&1; bash shared_final.sh > $L/f_motion.out 2>&1; ./py poke.py > $L/f_poke.out 2>&1; ./py look_gate.py > $L/f_look.out 2>&1; ./py sword_gate.py > $L/f_sword.out 2>&1
grep "PASS\|FAIL\|exit" $L/f_shared.out | cut -c1-160; grep -v Warn $L/f_tex.out | tail -20 | cut -c1-260; tail -4 $L/f_see.out | cut -c1-300; grep "FAIL\|LOOK" $L/f_gates.out $L/f_motion.out | cut -c1-250; cut -c1-200 $L/f_look.out; grep "SWORD GATE\|FAIL" $L/f_sword.out; echo GATED
