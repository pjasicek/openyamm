#!/usr/bin/env bash
# candidate.sh: cooks export/mm6_ske*.glb into work/cand/cooked with the new bindings, for ingame.py --cand (--extra-mount). Reads assets_dev, never writes there; installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_ske_opus; C=$P/work/${CD:-cand}; M=worlds/mm6/models; export TMPDIR=$P/work/tmp; mkdir -p $C/source/$M $C/cooked/$M
cp --remove-destination ${BODY:-$P/export/mm6_ske.glb} $C/source/$M/mm6_ske.glb; cp --remove-destination $P/export/mm6_ske_sword_opus.glb $C/source/$M/
LOCAL=1 $P/../opus_wave/wave_heavy.sh g 8 python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked --only "$M/mm6_ske*.glb" 2>&1 | tail -2
python3 $P/scripts/bind.py $R/assets_dev/$M/actors.yml $C/actors_new.yml; cp --remove-destination $C/actors_new.yml $C/cooked/$M/actors.yml; find $C/cooked -type f
