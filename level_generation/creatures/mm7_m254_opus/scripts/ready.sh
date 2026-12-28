#!/usr/bin/env bash
# ready.sh: LOD0 (export/mm7_m254_opus.glb, whatever it holds: only its LOD0 is taken) + the far levels of work/reduce (s*.npz, u*.npz, maps/, sh/) -> export/, work/cand (cooked) and ready/. Installs nothing.
# Run it after every candidate.sh: export.py writes a file with LOD0 only. If LOD0's shape, weights or paint changed, build the far levels first (README, "Far levels").
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m254_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $P/ready $P/work/reduce/before $C/source/$M $C/cooked/$M
if ! grep -q -a Golem_LOD3_Shadow $P/export/mm7_m254_opus.glb; then cp --remove-destination $P/export/mm7_m254_opus.glb $P/work/reduce/before/lod0.glb; fi
$P/scripts/run.sh reduce/assemble.py $P/work/reduce/before/lod0.glb $P/work/reduce/final.glb $P/work/reduce/maps 1,2,3 $P/work/reduce/sh
for f in $P/export/mm7_m254_opus.glb $P/ready/mm7_m254.glb $C/source/$M/mm7_m254.glb; do cp --remove-destination $P/work/reduce/final.glb $f; done
cp --remove-destination $P/actors_rows.patch $P/ready/actors_rows.patch; (cd $P/ready; sha256sum mm7_m254.glb actors_rows.patch > sha256.txt; sha256sum -c sha256.txt); (cd $R; git apply --check $P/ready/actors_rows.patch && echo "patch applies")
LOCAL=1 $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m254.glb 2>&1 | tail -2
python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml
