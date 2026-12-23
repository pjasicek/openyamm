#!/usr/bin/env bash
# install_model_only.sh <glb>: the candidate becomes export/mm7_m246.glb and is installed; actors.yml and the sword stay untouched. Backup first (backup_3.py). Then validation, cooked_check.py and one game run.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m246_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 $P/scripts/backup_3.py verify
A=$(md5sum < $R/assets_dev/worlds/mm7/models/actors.yml)
cp "$1" $P/export/.mm7_m246.glb.tmp; mv $P/export/.mm7_m246.glb.tmp $P/export/mm7_m246.glb
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm7_m246.glb --world mm7
date +%T; md5sum $P/export/mm7_m246.glb $R/assets_source/worlds/mm7/models/mm7_m246.glb $R/assets_dev/worlds/mm7/models/mm7_m246.glb
echo "actors.yml before $A after $(md5sum < $R/assets_dev/worlds/mm7/models/actors.yml)"
bash $P/scripts/validate.sh
python3 $W/cooked_check.py | tee $P/work/logs/cooked_check.txt | grep -E "m246|^ok" || true
timeout 500 python3 -B $P/scripts/ingame.py $P installed_stance --world mm7 --ids 271,272,273 | tail -4
