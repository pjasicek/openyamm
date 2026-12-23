#!/usr/bin/env bash
# lods.sh: only LOD2 and LOD3 again from work/lod/lods.glb -> export/mm7_m246.glb (last part of final.sh)
set -euo pipefail; export PATH=$(realpath "$(dirname "$0")")/bin:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m246_opus; W=$P/../opus_wave; PY=$P/../claude_shared/gltf_venv/bin/python; F=$P/../lod_repair_claude; L=$P/work/logs; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; builtin cd $F
LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=m246_opus LOD_CURVATURE_LEVELS=2 $W/heavy3.sh 12 venv/bin/python $P/scripts/repair_run.py --world mm7 --ladder ${LADDER:-0.22/0.1,0.24/0.11} --source $P/work/lod/lods.glb mm7_m246 > $L/repair.txt 2>&1 || { tail -n 5 $L/repair.txt; exit 1; }
grep -v waiting $L/repair.txt | tail -n 4; S=$(venv/bin/python -c "import json;r=json.load(open('work/m246_opus/mm7_m246/result.json'));print(r['chosen'] if r['accepted'] else 'NOT PASSING '+str(r.get('chosen')))"); echo "far LODs: $S"
$PY $P/scripts/line.py work/m246_opus/mm7_m246/${S##* }.glb $P/work/lod/lined.glb; $PY $P/scripts/tuck.py $P/work/lod/lined.glb ${OUT:-$P/export/mm7_m246.glb}; $PY $W/check_glb.py ${OUT:-$P/export/mm7_m246.glb} $P/export/mm7_m246_sword.glb | grep "tri\|FAIL\|LOOK\|RESULT"; ls -la $P/export
