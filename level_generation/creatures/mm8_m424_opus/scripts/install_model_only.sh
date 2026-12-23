#!/usr/bin/env bash
# install_model_only.sh: export/mm8_m424.glb through tools/install_model.py; rows and dagger stay. Backup of the state before: work/before_stand/.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m424_opus; W=$P/../opus_wave; M=worlds/mm8/models; export TMPDIR=$P/work/tmp; date
$W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm8_m424.glb --world mm8 2>&1 | tail -4
python3 -B $W/cooked_check.py | grep "m424\|^ok"
cmp $P/export/mm8_m424.glb $R/assets_source/$M/mm8_m424.glb && echo "source = candidate"
python3 -B - $R/assets_dev/$M/mm8_m424.glb $P/export/mm8_m424.glb <<'P'
import hashlib, re, sys
b = open(sys.argv[1], 'rb').read(); h = hashlib.sha256(open(sys.argv[2], 'rb').read()).hexdigest(); print('cooked file carries the candidate hash', h[:16], h.encode() in b)
P
python3 -B $P/work/tmp/backup_stand.py verify
bash $P/scripts/validate.sh
python3 -B $W/cooked_check.py | grep "m424\|^ok"; date
