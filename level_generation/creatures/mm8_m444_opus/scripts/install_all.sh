#!/usr/bin/env bash
# install_all.sh LEAD_SAID_INSTALL: backup, model, three rows (fresh read, temp file, rename), the game's own check. Back: python3 scripts/backup.py restore
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m444_opus; W=$P/../opus_wave; Y=$R/assets_dev/worlds/mm8/models/actors.yml; export TMPDIR=$P/work/tmp
[[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "needs the lead's word"; exit 1; }
mkdir -p $TMPDIR; python3 -B $P/scripts/backup.py
$W/shared.sh $W/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm8_m444.glb --world mm8
cmp $P/export/mm8_m444.glb $R/assets_source/worlds/mm8/models/mm8_m444.glb
$W/shared.sh bash -c "python3 -B $P/scripts/bind.py $Y $Y.tmpB && mv -f $Y.tmpB $Y"
diff $P/work/before_install/assets_dev/worlds/mm8/models/actors.yml $Y > $P/work/installed_diff.txt || true
grep -c '^>' $P/work/installed_diff.txt
builtin cd $R; $W/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1 && echo "validate exit 0" || echo "validate exit $?"
grep -i m444 $P/work/logs/validate.txt | head -8 | cut -c1-300; tail -4 $P/work/logs/validate.txt | cut -c1-300
