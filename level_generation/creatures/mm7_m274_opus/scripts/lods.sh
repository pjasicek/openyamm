#!/usr/bin/env bash
# work/lod0.glb -> LOD1 (shared builder), LOD2 about 2,000 and LOD3 about 1,000 triangles -> export/mm7_m274.glb
set -euo pipefail; export PATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/scripts/shim:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m274_opus; F=$R/level_generation/creatures/lod_repair_claude; H=$P/../opus_wave/heavy3.sh; export TMPDIR=$P/work/tmp; mkdir -p $P/work/lod
$H 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node M274 > $P/work/logs/lods.log 2>&1 || { tail -5 $P/work/logs/lods.log; exit 1; }
grep "LOD tri" $P/work/logs/lods.log; python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; $F/venv/bin/python -W ignore -B $P/scripts/layers1.py $P/work/lod/lods.glb | tail -1
cd $F; LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=m274_opus LOD_RENDER_CULL=1 LOD_CURVATURE_LEVELS=2 $H 12 venv/bin/python $P/scripts/repair_run.py --ladder ${1:-0.15/0.08,c0.15/0.08,0.18/0.09,c0.18/0.09,0.22/0.11} --source $P/work/lod/lods.glb mm7_m274 > $P/work/logs/repair.log 2>&1 || { tail -5 $P/work/logs/repair.log; exit 1; }
tail -2 $P/work/logs/repair.log; S=$(venv/bin/python -c "import json;r=json.load(open('work/m274_opus/mm7_m274/result.json'));print(r['chosen'],r['accepted'])"); echo "chosen $S"; cp work/m274_opus/mm7_m274/${S% *}.glb $P/export/mm7_m274.glb; ls -la $P/export
