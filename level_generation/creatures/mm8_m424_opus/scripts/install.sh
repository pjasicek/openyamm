#!/usr/bin/env bash
# install.sh: export/mm8_m424.glb and the new dagger (own name, the woman uses it too) through tools/install_model.py, then the three rows. Needs the verified backup (backup.py). Back again: restore.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m424_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/backup.py verify; sha256sum -c $P/work/final_sha.txt
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm8_m424.glb --world mm8
D=$R/assets_source/worlds/mm8/models/mm8_m424_dagger_opus.glb
if [[ -f $D ]] && cmp -s $D $P/export/mm8_m424_dagger_opus.glb && [[ -f $R/assets_dev/worlds/mm8/models/mm8_m424_dagger_opus.glb ]]; then echo "the new dagger is installed already, same file"; else $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm8_m424_dagger_opus.glb --world mm8; fi
$W/shared.sh python3 -B $P/scripts/bind_live.py; python3 $W/cooked_check.py | grep "m424\|^ok"
python3 -B $P/scripts/alias_check.py
