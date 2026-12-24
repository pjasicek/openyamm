#!/usr/bin/env bash
# restore.sh: the old vampire back from work/before_install/: source, cooked model, textures, the three rows. Files go in by temporary name and rename (hard links in assets_dev).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m422_opus; O=$P/work/before_install
[[ ${1:-} == RESTORE ]] || { echo "restore.sh RESTORE"; exit 1; }
python3 -B $P/scripts/backup.py check
for a in assets_source assets_dev; do for f in $(find $O/$a -type f ! -name '*.yml' -printf '%P\n'); do cp -p $O/$a/$f $R/$a/$f.restore; mv -f $R/$a/$f.restore $R/$a/$f; done; done
$P/../opus_wave/shared.sh python3 -B $P/scripts/rows.py restore
