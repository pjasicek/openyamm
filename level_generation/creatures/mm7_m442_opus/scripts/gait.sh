#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# The shared gait gate on the candidate, with the strides planned for the binding rows.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; L=$C/mm7_m442_opus/work/logs/gait.log; $C/opus_wave/heavy3.sh 6 $C/claude_shared/gltf_venv/bin/python $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m442.glb --candidate ${1:-$C/mm7_m442_opus/work/clay.glb} --set run=Jog --set stride_length=1.29 --set run_stride_length=1.47 > $L 2>&1
grep -v "female A [BC]\|female [BC]" $L | cut -c1-200
