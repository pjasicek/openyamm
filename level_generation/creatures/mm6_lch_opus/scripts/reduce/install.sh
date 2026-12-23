#!/usr/bin/env bash
# install.sh <candidate.glb> | back : the reduced lich into the game, GLB only (no actors.yml). The model of before the reduction goes to work/before_install_4/ first. back = that one again.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_lch_opus; B=$P/work/before_install_4; W=$P/../opus_wave
if [[ $1 == back ]]; then N=$B/assets_source/worlds/mm6/models/mm6_lch.glb; else
  N=$(realpath "$1"); [[ -f $B/sha256.json ]] || BACKUP=before_install_4 python3 -B $P/scripts/backup.py; BACKUP=before_install_4 python3 -B $P/scripts/backup.py verify; fi
mkdir -p $P/work/reduce/final; [[ $N == $P/work/reduce/final/mm6_lch.glb ]] || cp $N $P/work/reduce/final/mm6_lch.glb      # install_model.py names the source after the file
python3 -B $R/tools/install_model.py $P/work/reduce/final/mm6_lch.glb --world mm6
sha256sum $N $R/assets_source/worlds/mm6/models/mm6_lch.glb $R/assets_dev/worlds/mm6/models/mm6_lch.glb; python3 -B $W/cooked_check.py | grep "lch\|^ok"
