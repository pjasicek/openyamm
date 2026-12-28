#!/usr/bin/env bash
# candidate.sh: cooks export/mm7_m270.glb and the staff into work/cand/cooked with the proposed rows, for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m270_opus; C=${CAND:-$P/work/cand}; S=${SRC:-$P/export}; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
for f in mm7_m270 mm7_m270_staff_opus; do cp --remove-destination $S/$f.glb $C/source/$M/$f.glb; done
LOCAL=1 $P/../opus_wave/wave_heavy.sh g 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm7_m270*.glb" 2>&1 | tail -2
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
