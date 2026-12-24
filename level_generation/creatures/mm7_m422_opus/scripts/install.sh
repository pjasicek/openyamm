#!/usr/bin/env bash
# install.sh: ONLY on the lead's word. Backup verified, the model through tools/install_model.py, the three rows through shared.sh, then the checks.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m422_opus; export TMPDIR=$P/work/tmp
[[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "needs the lead's word: install.sh LEAD_SAID_INSTALL"; exit 1; }
python3 -B $P/scripts/backup.py check
cmp $P/work/before_install/assets_source/worlds/mm7/models/mm7_m422.glb $R/assets_source/worlds/mm7/models/mm7_m422.glb      # nobody changed the model since the backup
$P/../opus_wave/shared.sh $P/../opus_wave/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm7_m422.glb --world mm7
cmp $P/export/mm7_m422.glb $R/assets_source/worlds/mm7/models/mm7_m422.glb
$P/../opus_wave/shared.sh python3 -B $P/scripts/rows.py
bash $P/scripts/validate.sh
