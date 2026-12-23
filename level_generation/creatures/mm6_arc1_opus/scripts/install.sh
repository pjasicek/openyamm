#!/usr/bin/env bash
# install.sh: export/mm6_arc1.glb through tools/install_model.py, then the rows BArcher A, B, C. Needs the verified backup (backup.py). Bow and arrow are not touched.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm6_arc1.glb --world mm6
$W/shared.sh python3 -B $P/scripts/bind_live.py
python3 -B $P/scripts/bind_live.py check
python3 -B $P/scripts/backup.py verify
