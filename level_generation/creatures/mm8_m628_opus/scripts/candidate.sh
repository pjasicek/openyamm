#!/usr/bin/env bash
# candidate.sh: export/mm8_m628.glb and its row patch, cooked into work/cand/cooked for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m628_opus; C=$P/work/cand; M=worlds/mm8/models; A=assets_dev/$M/actors.yml; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination $P/export/mm8_m628.glb $C/source/$M/mm8_m628.glb; python3 -B $P/scripts/bind.py $R/$A $C/actors_new.yml; diff -u --label a/$A --label b/$A $R/$A $C/actors_new.yml > $P/export/actors_rows.patch || true
LOCAL=1 $P/../opus_wave/wave_heavy.sh g 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm8_m628.glb" 2>&1 | tail -2
cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
