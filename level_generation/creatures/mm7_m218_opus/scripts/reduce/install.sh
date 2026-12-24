#!/usr/bin/env bash
# install.sh <candidate glb>: backup to work/before_reduce, body only through tools/install_model.py, checks. Back: python3 -B scripts/reduce/backup.py restore
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m218_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; G=$1; [[ $(basename "$G") == mm7_m218.glb ]]
python3 -B $P/scripts/reduce/backup.py
$W/shared.sh $W/heavy3.sh 8 python3 $R/tools/install_model.py "$G" --world mm7
cmp "$G" $R/assets_source/worlds/mm7/models/mm7_m218.glb && echo "source = candidate"
python3 -B $P/scripts/reduce/backup.py check
bash $P/scripts/validate.sh reduced
