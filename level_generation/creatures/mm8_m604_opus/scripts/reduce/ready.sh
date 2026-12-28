#!/usr/bin/env bash
# ready.sh: LOD0 (work/before_reduce) + far levels (work/reduce) -> export/, work/cand (source and cooked, bound) and ready/. Installs nothing.
# If export.py has just written a new LOD0, copy it to work/before_reduce first; if its shape, weights or paint changed, build the far levels again (README, "Far levels").
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m604_opus; C=$P/work/cand; M=worlds/mm8/models; S=$P/scripts/reduce; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -B -W ignore"; export TMPDIR=$P/work/tmp LOCAL=1; cd $P
$PY $S/assemble.py work/before_reduce/mm8_m604.glb $W/mm8_m604.glb $W/maps 1,2,3 $W/sh; $PY $S/sword_assemble.py work/before_reduce/mm8_m604_sword_opus.glb $W/mm8_m604_sword_opus.glb $W/maps
for m in mm8_m604 mm8_m604_sword_opus; do for d in export ready $C/source/$M; do cp --remove-destination $W/$m.glb $d/$m.glb; done; done
cp --remove-destination actors_rows.patch ready/actors_rows.patch; (cd ready; sha256sum mm8_m604.glb mm8_m604_sword_opus.glb actors_rows.patch > sha256.txt; sha256sum -c sha256.txt; cp --remove-destination sha256.txt SHA256SUMS); (cd $R; git apply --check $P/ready/actors_rows.patch && echo "patch applies")
for m in mm8_m604 mm8_m604_sword_opus; do bash $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; python3 -B $P/../opus_wave/same_but_lods.py work/before_reduce/$m.glb ready/$m.glb; done
