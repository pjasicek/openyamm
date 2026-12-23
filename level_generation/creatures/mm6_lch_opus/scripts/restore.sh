#!/usr/bin/env bash
# restore.sh: puts the lich of work/before_install/ back: source, cooked model, textures, the six rows. Files go in by temporary name and rename (hard links in assets_dev).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; O=$P/work/before_install
for a in assets_source assets_dev; do for f in $(find $O/$a -type f ! -name '*.yml' -printf '%P\n'); do cp -p $O/$a/$f $R/$a/$f.restore; mv -f $R/$a/$f.restore $R/$a/$f; done; done
$P/../opus_wave/shared.sh python3 -B $P/scripts/bind_live.py restore; python3 -B $P/scripts/backup.py verify
