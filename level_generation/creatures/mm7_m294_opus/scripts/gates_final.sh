#!/usr/bin/env bash
# every gate on the final GLB; logs in work/logs/f_*.out
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; C=$P/..; L=$P/work/logs; V=$C/claude_shared/gltf_venv/bin/python; G=$P/export/mm7_m294.glb; export T=3 TMPDIR=$P/work/tmp; BL="/snap/bin/blender --background --factory-startup --python"
$P/py verify_glb.py $G > $L/f_verify.out 2>&1; $P/py wax.py > $L/f_wax.out 2>&1; $P/py gates.py > $L/f_gates.out 2>&1; $P/py stretch.py > $L/f_stretch.out 2>&1
{ $V $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m294.glb --candidate $G --set walking=Walking --set run=Jog --set stride_length=1.5361 --set run_stride_length=2.5944; echo "exit $?"; $V $C/claude_shared/gait_gate.py $G; echo "exit $?"; $V $C/opus_wave/check_glb.py $G; echo "exit $?"; } > $L/f_shared.out 2>&1
for l in LOD0 LOD1 LOD2 LOD3; do bash $C/opus_wave/on_server.sh $BL $C/opus_wave/see_through.py -- $G $l || bash $C/opus_wave/heavy3.sh 4 $BL $C/opus_wave/see_through.py -- $G $l; done > $L/f_see.out 2>&1
cat $L/f_verify.out $L/f_wax.out; grep -v "^$" $L/f_gates.out | /usr/bin/tail -n 25 | cut -c1-240; /usr/bin/tail -n 12 $L/f_stretch.out | cut -c1-200; cat $L/f_shared.out | cut -c1-240; grep -i "lod\|hole\|total\|through" $L/f_see.out | /usr/bin/tail -n 20 | cut -c1-240
