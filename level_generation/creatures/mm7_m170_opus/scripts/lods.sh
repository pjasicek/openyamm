#!/usr/bin/env bash
# work/lod0.glb -> LOD1 (shared builder), LOD2 about 2,000 and LOD3 about 1,000 triangles -> export/mm7_m170.glb
set -euo pipefail; export PATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/scripts/shim:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m170_opus; F=$R/level_generation/creatures/lod_repair_claude; H=$P/../opus_wave/heavy3.sh; export TMPDIR=$P/work/tmp; mkdir -p $P/work/lod
$H 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node M170 > $P/work/logs/lods.log 2>&1 || { tail -5 $P/work/logs/lods.log; exit 1; }
grep "LOD tri" $P/work/logs/lods.log; python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; $F/venv/bin/python $P/scripts/lining_fit.py $P/work/lod/lods.glb
cd $F; LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=m170_opus LOD_RENDER_CULL=1 LOD_CURVATURE_LEVELS=2 $H 12 venv/bin/python $P/scripts/repair_run.py --ladder ${1:-0.17/0.08,c0.17/0.08,0.2/0.1,c0.2/0.1,0.25/0.12} --source $P/work/lod/lods.glb mm7_m170 > $P/work/logs/repair.log 2>&1 || { tail -5 $P/work/logs/repair.log; exit 1; }
tail -2 $P/work/logs/repair.log; S=$(venv/bin/python -c "import json;r=json.load(open('work/m170_opus/mm7_m170/result.json'));print(r['chosen'],r['accepted'])"); echo "chosen $S"; cp work/m170_opus/mm7_m170/${S% *}.glb $P/export/mm7_m170.glb; ls -la $P/export
