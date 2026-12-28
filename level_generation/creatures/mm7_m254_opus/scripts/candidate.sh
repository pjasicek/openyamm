#!/usr/bin/env bash
# candidate.sh: export/mm7_m254_opus.glb from the maps of compose.py, cooked into work/cand/cooked with the actor rows that point to it (ingame.py --cand). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m254_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
$P/scripts/run.sh export.py; cp --remove-destination $P/export/mm7_m254_opus.glb $C/source/$M/mm7_m254.glb
LOCAL=1 $P/../opus_wave/wave_heavy.sh h 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only $M/mm7_m254.glb 2>&1 | tail -2
python3 -B $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; ls -la $C/cooked/$M | head -5
