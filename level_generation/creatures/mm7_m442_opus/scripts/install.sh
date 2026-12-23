#!/usr/bin/env bash
# install.sh: checks the backup, installs export/mm7_m442.glb and export/mm7_m442_sickle.glb through tools/install_model.py, binds the nine mm7 and nine Rise of Baa rows, compares the parsed rows with the backup.
# Back again: the two GLBs of work/before_install/assets_source the same way, then bind_live.py restore through shared.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m442_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify
for m in mm7_m442_sickle mm7_m442; do $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/$m.glb --world mm7; done
$W/shared.sh python3 -B $P/scripts/bind_live.py; python3 -B $P/scripts/parsed_check.py
