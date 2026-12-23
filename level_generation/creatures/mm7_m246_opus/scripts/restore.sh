#!/usr/bin/env bash
# restore.sh: puts the goblin of work/before_install/ back: sources, cooked models, their textures, the three blocks. Files go in by temporary name and rename (hard links in assets_dev).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m246_opus; O=$P/work/before_install
for a in assets_source assets_dev; do for f in $(find $O/$a -type f ! -name actors.yml -printf '%P\n'); do cp -p $O/$a/$f $R/$a/$f.restore; mv -f $R/$a/$f.restore $R/$a/$f; done; done
$P/../opus_wave/shared.sh python3 $P/scripts/bind_live.py restore; python3 $P/scripts/verify_backup.py
