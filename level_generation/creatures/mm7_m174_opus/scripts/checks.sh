#!/bin/bash
# plain GLB and the shared checks: clip seconds, both gait gates, check_glb, see_through on every clip, head turn. Heavy part through any.sh by itself.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; C=$P/..; S=$P/scripts; V=$C/claude_shared/gltf_venv/bin/python; G=${1:-$P/export/mm7_m174_plain.glb}; L=$P/work/logs
[[ $G == *_plain.glb ]] && { $V $S/export_plain.py "$G" | tail -1; $V $S/verify_glb.py "$G"; }
$V $C/claude_shared/gait_gate.py "$G"; echo "gait_gate exit $?"
$V -B $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m174.glb --candidate "$G" --set walking=Walking --set run=Running --set scale=118.7 --set stride_length=1.215 --set run_stride_length=1.62 2>&1 | tail -14; echo "installed gait gate exit ${PIPESTATUS[0]}"
$V $C/opus_wave/check_glb.py "$G"; sleep 15; GB=6 bash $S/any.sh bash $S/glb_checks.sh "$G"
