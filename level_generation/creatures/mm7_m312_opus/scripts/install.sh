#!/usr/bin/env bash
# install.sh: checks the backup, installs export/mm7_m312.glb through tools/install_model.py, binds the nine mm7 and nine Rise of Baa rows. Back again: work/before_install/.../mm7_m312.glb the same way, bind_live.py restore.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m312_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify; $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm7_m312.glb --world mm7; $W/shared.sh python3 -B $P/scripts/bind_live.py
