#!/usr/bin/env bash
# regrow_all.sh "<py.sh arguments>": after a change of any part: parts, rig, every clip solved again, posed meshes, hidden faces, rig again, GLB
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
$P/scripts/py.sh $1; $V $P/scripts/rig.py | cut -c1-300 | head -2; bash $P/scripts/solve_all.sh; $V $P/scripts/posed.py; $P/scripts/bl.sh hidden.py; $V $P/scripts/rig.py | cut -c1-300 | head -2; $V $P/scripts/posed.py; $V $P/scripts/glb_grey.py | tail -1; $V $P/scripts/model_table.py | grep -E "OVER|limit"; echo REGROWN
