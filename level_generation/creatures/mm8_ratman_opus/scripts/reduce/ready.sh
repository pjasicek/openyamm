#!/usr/bin/env bash
# ready.sh: LOD0 (work/reduce/before/lod0.glb, sword0.glb: taken from export/ when export.py has just written files without far levels) + the far levels of work/reduce -> export/, work/cand (cooked, bound) and ready/. Installs nothing.
# Run it after every candidate.sh. If LOD0's shape, weights or paint changed, build the far levels first (README, "Far levels").
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_ratman_opus; C=$P/work/cand; M=worlds/mm8/models; S=$P/scripts/reduce; W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -B -W ignore"; export TMPDIR=$P/work/tmp LOCAL=1; mkdir -p $P/ready $W/before $C/source/$M $C/cooked/$M
grep -q -a Ratman_LOD3_Shadow $P/export/mm8_ratman_opus.glb || cp --remove-destination $P/export/mm8_ratman_opus.glb $W/before/lod0.glb
grep -q -a Sword_LOD3 $P/export/mm8_ratman_sword_opus.glb || cp --remove-destination $P/export/mm8_ratman_sword_opus.glb $W/before/sword0.glb
$PY $S/assemble.py $W/before/lod0.glb $W/final.glb $W/maps 1,2,3 $W/sh; $PY $S/sword_assemble.py $W/before/sword0.glb $W/final_sword.glb $W/maps
for f in $P/export/mm8_ratman_opus.glb $P/ready/mm8_ratman.glb $C/source/$M/mm8_ratman.glb; do cp --remove-destination $W/final.glb $f; done
for f in $P/export/mm8_ratman_sword_opus.glb $P/ready/mm8_ratman_sword_opus.glb $C/source/$M/mm8_ratman_sword_opus.glb; do cp --remove-destination $W/final_sword.glb $f; done
cp --remove-destination $P/actors_rows.patch $P/ready/actors_rows.patch; (cd $P/ready; sha256sum mm8_ratman.glb mm8_ratman_sword_opus.glb actors_rows.patch > sha256.txt; sha256sum -c sha256.txt); (cd $R; git apply --check $P/ready/actors_rows.patch && echo "patch applies")
for m in mm8_ratman mm8_ratman_sword_opus; do $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/$m.glb 2>&1 | tail -1; done
python3 -B $P/scripts/rows_patch.py 1.66 3.05 3.95 0.567 $C/cooked/$M/actors.yml; cp --remove-destination $C/cooked/$M/actors.yml $C/actors_new.yml
