#!/usr/bin/env bash
# candidate.sh: cooks export/mm7_m398*.glb into work/cand/cooked with the new bindings, for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m398_opus; C=${CAND:-$P/work/cand}; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination ${BODY:-$P/export/mm7_m398_opus.glb} $C/source/$M/mm7_m398.glb; for p in sword arrows arrows_flank; do cp --remove-destination ${HELD:-$P/export}/mm7_m398_${p}_opus.glb $C/source/$M/; done
LOCAL=1 $P/../opus_wave/wave_heavy.sh g 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm7_m398*.glb" 2>&1 | tail -2
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
