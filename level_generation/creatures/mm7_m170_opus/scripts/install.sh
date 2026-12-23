#!/usr/bin/env bash
# install.sh: installs export/mm7_m170.glb through tools/install_model.py and binds the three Cleric Moon rows. Checks the backup first.
# Back again: install work/before_install/assets_source/worlds/mm7/models/mm7_m170.glb the same way, then `shared.sh python3 scripts/bind_live.py restore`.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m170_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm7_m170.glb --world mm7
$W/shared.sh python3 $P/scripts/bind_live.py
