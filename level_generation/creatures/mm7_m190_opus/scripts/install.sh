#!/usr/bin/env bash
# install.sh: after the lead's word and backup.py: the model through tools/install_model.py, his three rows, comparison with the backup, validation of all worlds
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m190_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py check
$W/heavy3.sh 8 $W/shared.sh python3 -B $R/tools/install_model.py $P/export/mm7_m190.glb --world mm7
python3 -B $W/cooked_check.py | tail -5      # a full cook by another session can put the old model back
$W/shared.sh python3 -B $P/scripts/rows.py
cmp $P/export/mm7_m190.glb $R/assets_source/worlds/mm7/models/mm7_m190.glb && echo "source = export"
$W/heavy3.sh 6 $R/build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1 && echo "validation 0"; tail -5 $P/work/logs/validate.txt
python3 -B $W/cooked_check.py | tail -5
