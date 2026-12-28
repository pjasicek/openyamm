#!/usr/bin/env bash
# regrow.sh: after a change of coat or legs: parts, rig, clips' cloth, posed meshes, hidden faces, rig again, final clips, GLB
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
$P/scripts/py.sh ${1:-cloth.py coat -- cloth.py legs}; $V $P/scripts/rig.py | cut -c1-300 | head -2; for c in Standing Walk Run Attack Hit Death Fidget; do $V $P/scripts/final.py $c > $P/work/tmp/final_$c.txt 2>&1 & done; wait; $V $P/scripts/posed.py
$P/scripts/bl.sh hidden.py; $V $P/scripts/rig.py | cut -c1-300 | head -2; $V $P/scripts/final.py Dead > /dev/null; $V $P/scripts/posed.py; $V $P/scripts/glb_grey.py | tail -1; tail -qn 2 $P/work/tmp/final_*.txt | cut -c1-200
