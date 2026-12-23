#!/usr/bin/env bash
# install.sh: installs export/*.glb through tools/install_model.py and binds the three Mage blocks. Checks the backup first. Back again: the GLBs of work/before_install/ and bind_live.py restore.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m274_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify
for m in mm7_m274 mm7_m274_staff_opus; do $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/$m.glb --world mm7; done
$W/shared.sh python3 $P/scripts/bind_live.py
