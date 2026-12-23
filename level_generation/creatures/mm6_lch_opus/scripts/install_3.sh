#!/usr/bin/env bash
# install_3.sh: the calmer Walking (HEAD_BOB.md); only after the lead's word. Backup work/before_install_3/ exists; checks it, then the model alone. No actors.yml is touched.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; export TMPDIR=$P/work/tmp BACKUP=before_install_3
[ -e $P/work/before_install_3/sha256.json ] || python3 -B $P/scripts/backup.py
python3 -B $P/scripts/backup.py verify
cmp $P/work/before_install_3/assets_source/worlds/mm6/models/mm6_lch.glb $P/work/frozen/mm6_lch.glb      # what was installed is what I had installed
$P/../opus_wave/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm6_lch.glb --world mm6
cmp $P/export/mm6_lch.glb $R/assets_source/worlds/mm6/models/mm6_lch.glb; python3 -B $P/scripts/backup.py verify; BACKUP=before_install python3 -B $P/scripts/backup.py verify | head -1; python3 -B $P/scripts/alias_check.py
