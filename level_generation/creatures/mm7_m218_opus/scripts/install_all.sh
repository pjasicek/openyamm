#!/usr/bin/env bash
# install_all.sh LEAD_SAID_INSTALL: backup, body and new spear, three rows (fresh read, temp file, rename), old spear's checksums, the game's own check. Back: python3 scripts/backup.py restore
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m218_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
[[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "needs the lead's word"; exit 1; }
python3 -B $P/scripts/backup.py
for m in mm7_m218 mm7_m218_spear_opus; do
  $W/shared.sh $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/$m.glb --world mm7
  cmp $P/export/$m.glb $R/assets_source/worlds/mm7/models/$m.glb && echo "source = export: $m"
done
$W/shared.sh bash $P/scripts/bind_now.sh
python3 -B $P/scripts/backup.py spear
bash $P/scripts/validate.sh after
