#!/usr/bin/env bash
# lods.sh [far]: work/lod0.glb -> LOD1 (shared builder), LOD2 about 2,000 and LOD3 about 1,100 triangles (budgets per part, build_far.py), twins -> export/mm8_m424.glb. far = LOD2 and LOD3 only
set -euo pipefail; export PATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/scripts/shim:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m424_opus; F=$R/level_generation/creatures/lod_repair_claude; H=$P/../opus_wave/heavy3.sh; PY=$P/../claude_shared/gltf_venv/bin/python; export TMPDIR=$P/work/tmp; mkdir -p $P/work/lod
[[ ${1:-} == far ]] || { $H 8 blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/build_lod1.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node M424 > $P/work/logs/lods.log 2>&1 || { tail -n 5 $P/work/logs/lods.log; exit 1; }; grep "LOD tri\|WELD\|KEPT" $P/work/logs/lods.log; python3 -B $P/scripts/lod_variants.py $P/work/lod/lods.glb; }
builtin cd $F; LOD_REPAIR_PYTHON=$F/venv/bin/python LOD_REPAIR_RUN=m424_opus LOD_RENDER_CULL=1 LOD_LINING_FIX=0 $H 12 venv/bin/python $P/scripts/repair_run.py --ladder 0.18/0.09 --source $P/work/lod/lods.glb mm8_m424 > $P/work/logs/repair.log 2>&1 || { tail -n 8 $P/work/logs/repair.log; exit 1; }
W=$F/work/m424_opus/mm8_m424; grep "BUDGET\|^BUILT" $W/repair.log | cut -c1-1100 || true
S=$(venv/bin/python -c "import json;r=json.load(open('$W/result.json'));print(r['chosen'] or '')"); [[ -n $S ]] || { tail -n 6 $W/repair.log; exit 1; }; $PY $P/scripts/line.py $W/$S.glb $P/export/mm8_m424.glb
cp $P/export/mm8_m424.glb $P/work/tmp/pre_lift.glb
$PY -W ignore $P/scripts/lod1_normals.py $P/export/mm8_m424.glb M424 --normals
$PY -W ignore $P/scripts/stitch_lod1.py $P/export/mm8_m424.glb M424
$PY -W ignore $P/scripts/lod1_normals.py $P/export/mm8_m424.glb M424 --lift      # the shared builder mixes cloth and lining normals: dark hems at LOD1
# the score inside repair.py is taken before the twins (open cloth): the one that counts is this one, on the finished file
$H 12 $F/scripts/audit.sh $W/audit_final $W/installed.glb $P/export/mm8_m424.glb > $P/work/logs/audit_final.log 2>&1 || tail -n 5 $P/work/logs/audit_final.log
cat $W/audit_final/scores.tsv; ls -la $P/export
