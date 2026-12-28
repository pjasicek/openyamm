#!/usr/bin/env bash
# check_final.sh: every gate of check.sh on the final textured GLB and the mended rig (check.sh reads work/rig.npz and the clay figure). Works in a private copy work/final/, writes work/logs/final/*.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_ratman_opus; S=$P/scripts; W=$C/opus_wave; PY="$C/claude_shared/gltf_venv/bin/python -W ignore"; L=$P/work/logs/final; mkdir -p $L; export OPENBLAS_NUM_THREADS=2 TMPDIR=$P/work/tmp; G=$P/export/mm8_ratman_opus.glb; SW=$P/export/mm8_ratman_sword_opus.glb; HIT=.567
cp --remove-destination $G $P/export/mm8_ratman.glb
Q=$P/work/final; mkdir -p $Q/scripts $Q/work $Q/export; cp --remove-destination $S/*.py $S/*.c $Q/scripts/; cp --remove-destination $P/work/frozen/clips.npz $Q/work/; cp --remove-destination $P/export/*.glb $Q/export/; cp --remove-destination $G $Q/export/clay_figure.glb
cp --remove-destination $P/work/rays.so $Q/work/; touch $Q/work/rays.so; mkdir -p $Q/work/parts; cp --remove-destination $P/work/parts/Sw*.npz $Q/work/parts/
python3 -c "import numpy as np; a = dict(np.load('$P/work/rig.npz')); b = np.load('$P/work/frozen/rig.npz'); assert (a['f'] == b['f']).all(); [a.__setitem__(x, b[x]) for x in ('v', 'w', 'names', 'parent', 'pos', 'R')]; np.savez('$Q/work/rig.npz', **a)"
r() { local n=$1; shift; "$@" > $L/$n.log 2>&1 & }
r check_glb $PY $W/check_glb.py $G $SW
r gait $PY $C/claude_shared/gait_gate.py $G
r energy $PY $W/attack_review/energy.py mm8_ratman_opus mm8_ratman_opus.glb mm8_ratman_sword_opus.glb R $HIT
r trace $PY $S/trace.py mm8 mm8_ratman_opus Attack Sword mm8_ratman_sword_opus.glb
r scan $PY $W/motion_trace/scan.py $G
r toe_drag $PY $W/motion_trace/toe_drag.py $G Walking:1.66 Running:3.05 Sprint:3.95
r gait2 $PY $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_ratman.glb --candidate $G --set walking=Walking --set run=Running --set sprint=Sprint --set stride_length=1.66 --set run_stride_length=3.05 --set sprint_stride_length=3.95
r quality $PY $C/claude_shared/texture_quality.py $G; r quality_sword $PY $C/claude_shared/texture_quality.py $SW
wait
r arm_in_body $PY $S/arm_in_body.py Attack $HIT; r g1 python3 $Q/scripts/gates.py Standing Fidget Hit; r g2 python3 $Q/scripts/gates.py Attack Dead Walking; r g3 python3 $Q/scripts/gates.py Running Sprint Death; r look python3 $Q/scripts/look.py; r limbs python3 $Q/scripts/limbs.py; r blow python3 $Q/scripts/blow.py impact=$HIT; wait
r look_range python3 -W ignore $Q/scripts/look_range.py step=1; r scrape python3 -W ignore $Q/scripts/scrape.py; wait
r see $W/wave_heavy.sh h 6 /snap/bin/blender -b --factory-startup -t 4 -P $W/see_through.py -- $G; wait
echo CHECK_DONE
