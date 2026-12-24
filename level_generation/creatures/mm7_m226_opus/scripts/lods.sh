#!/usr/bin/env bash
# lods.sh [far]: work/lod0.glb -> export/mm7_m226.glb with LOD1, LOD2, LOD3 and shadow meshes (lod.py with the lighter budgets of far_budget.json); far = keep the triangles of LOD1. Then the falchion with its LODs.
# LOD1 is made in two steps: qem.py to 5,400, then reduce/lod1.py to 4,800 with face, hair, hands, buckles, horns and spikes held (between them work/lod/plain.glb). LODOUT, LODW: other folders for the result and the cache (tests).
set -euo pipefail; D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; S=$D/scripts; PY="$D/../claude_shared/gltf_venv/bin/python -W ignore -B"; V="$D/../lod_repair_claude/venv/bin/python -W ignore -B"; export TMPDIR=$D/work/tmp OPENBLAS_NUM_THREADS=6; O=${LODOUT:-$D/export}
if [[ ${1:-} != far ]]; then $PY $S/lod_weights.py; $PY $S/qem.py $D/work/lod0.glb M226 $D/work/lod/tris.npz ${LOD1:-5400} --weights $D/work/lod/w.npz | tail -1; echo '{}' > $D/work/lod/plain.json
  LODSET=$D/work/lod/plain.json $V $S/lod.py $D/work/lod0.glb $D/work/lod/plain.glb > /dev/null; $PY $S/reduce/lod1.py 4800 $D/work/lod/plain.glb $D/work/lod/tris.npz $D/work/lod | tail -1; fi
$V $S/lod.py $D/work/lod0.glb $O/mm7_m226.glb > $D/work/logs/lods.log; tail -1 $D/work/logs/lods.log; $PY $S/sword_glb.py 220,160,110 | tee $D/work/logs/sword_glb.log
