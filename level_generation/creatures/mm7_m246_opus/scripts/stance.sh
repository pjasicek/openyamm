#!/usr/bin/env bash
# stance.sh: hip, waist and strap weights (hips.py), clips with the contact gate (gates.sh), numbers (sway_npz, thigh, waist), then the candidate GLB work/cand3/mm7_m246.glb from export/mm7_m246.glb. Installs nothing.
set -euo pipefail; D=$(dirname "$(realpath "$0")"); P=$D/..; L=$P/work/logs; PY=$P/../claude_shared/gltf_venv/bin/python; export TMPDIR=$(realpath $P)/work/tmp OPENBLAS_NUM_THREADS=2; mkdir -p $P/work/cand3
$PY $D/hips.py; bash $D/gates.sh > $L/gates_run.txt 2>&1; cat $L/settle.log
$PY $D/sway_npz.py > $L/sway_now.txt & $PY $D/thigh.py > $L/thigh_now.txt & $PY $D/waist.py > $L/waist_now.txt & $PY $D/stance_glb.py ${SRC:-$P/work/before_stance/export/mm7_m246.glb} $P/work/cand3/mm7_m246.glb > $L/stance_glb.txt 2>&1 & wait
cat $L/sway_now.txt $L/thigh_now.txt $L/waist_now.txt $L/stance_glb.txt; echo GATE; cat $L/gate.txt
