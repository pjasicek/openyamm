#!/usr/bin/env bash
# install.sh: installs export/*.glb through tools/install_model.py and binds the three goblin blocks. Backup first: verify_backup.py. Back again: restore.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m246_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 $P/scripts/verify_backup.py
for m in mm7_m246 mm7_m246_sword; do $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/$m.glb --world mm7; done
$W/shared.sh python3 $P/scripts/bind_live.py
