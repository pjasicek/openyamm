#!/usr/bin/env bash
# install.sh: export/mm6_lch.glb through tools/install_model.py, then the three rows in MM6 and in Xeen. Needs the verified backup (backup.py). Back again: restore.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm6_lch.glb --world mm6
$W/shared.sh python3 -B $P/scripts/bind_live.py
$W/shared.sh python3 -B $P/scripts/alias_check.py fix          # Xeen Lich E took its clips by alias from Xeen Lich C
