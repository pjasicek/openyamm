#!/usr/bin/env bash
# check.sh: GLBs of figure and sword, then every gate of STOP A, side by side -> work/logs/*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_ratman_opus; S=$P/scripts; W=$C/opus_wave; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; L=$P/work/logs; mkdir -p $L $P/export; export OPENBLAS_NUM_THREADS=2 TMPDIR=$P/work/tmp; G=$P/export/clay_figure.glb; HIT=${HIT:-.80}
python3 $S/clay_glb.py $G nosword > $L/glb.log 2>&1; python3 $S/sword_glb.py >> $L/glb.log 2>&1; cp $G $P/export/mm8_ratman.glb
r() { local n=$1; shift; "$@" > $L/$n.log 2>&1 & }
r check_glb $PY $W/check_glb.py $G $P/export/mm8_ratman_sword_opus.glb
r gait $PY $C/claude_shared/gait_gate.py $G
r energy $PY $W/attack_review/energy.py mm8_ratman_opus clay_figure.glb mm8_ratman_sword_opus.glb R $HIT
r trace $PY $S/trace.py mm8 clay_figure Attack Sword mm8_ratman_sword_opus.glb
r arm_in_body $PY $S/arm_in_body.py Attack $HIT
r scan $PY $W/motion_trace/scan.py $G
r toe_drag $PY $W/motion_trace/toe_drag.py $G Walking:1.66 Running:3.05 Sprint:3.95
r gait2 $PY $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_ratman.glb --candidate $G --set walking=Walking --set run=Running --set sprint=Sprint --set stride_length=${W1:-1.66} --set run_stride_length=${W2:-3.05} --set sprint_stride_length=${W3:-3.95}
wait
r g1 python3 $S/gates.py Standing Fidget Hit; r g2 python3 $S/gates.py Attack Dead Walking; r g3 python3 $S/gates.py Running Sprint Death; r look python3 $S/look.py; r limbs python3 $S/limbs.py; r blow python3 $S/blow.py impact=$HIT; wait
r see $W/wave_heavy.sh h 6 /snap/bin/blender -b --factory-startup -t 4 -P $W/see_through.py -- $G; wait
echo CHECK_DONE
