#!/usr/bin/env bash
# LOD2/LOD3 from work/lod/lods.glb -> export/mm8_m412.glb (last step of final.sh)
set -euo pipefail; export PATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/shim:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; F=$R/level_generation/creatures/lod_repair_claude; cd "$P"
python3 -B scripts/lod_variants.py work/lod/lods.glb
cd "$F"; LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=m412_opus LOD_RENDER_CULL=1 LOD_CURVATURE_LEVELS=2 $R/tools/heavy.sh 12 venv/bin/python "$P/scripts/repair_run.py" --world mm8 --ladder 0.17/0.09,c0.17/0.09,0.2/0.1,c0.2/0.1,0.25/0.12 --source $P/work/lod/lods.glb mm8_m412 > $P/work/logs/repair.log 2>&1; tail -2 $P/work/logs/repair.log
S=$(venv/bin/python -c "import json;r=json.load(open('work/m412_opus/mm8_m412/result.json'));assert r['accepted'];print(r['chosen'])")
cp work/m412_opus/mm8_m412/$S.glb "$P/export/mm8_m412.glb"; ls -la "$P/export/mm8_m412.glb"
