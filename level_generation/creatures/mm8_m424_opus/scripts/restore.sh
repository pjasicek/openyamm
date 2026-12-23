#!/usr/bin/env bash
# restore.sh: puts the dark elf man of work/before_install/ back: source, cooked model, textures, his three rows. Files go in by temporary name and rename (hard links in assets_dev). The daggers stay.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m424_opus; O=$P/work/before_install
for a in assets_source assets_dev; do for f in $(find $O/$a -type f ! -name '*.yml' ! -name '*dagger*' -printf '%P\n'); do cp -p $O/$a/$f $R/$a/$f.restore; mv -f $R/$a/$f.restore $R/$a/$f; done; done
$P/../opus_wave/shared.sh python3 -B $P/scripts/bind_live.py restore; python3 -B $P/scripts/backup.py verify
