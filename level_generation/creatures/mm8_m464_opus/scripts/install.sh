#!/usr/bin/env bash
# ONLY after the lead says "install", and after scripts/backup.py. Installs export/mm8_m464.glb, binds the three rows (run through opus_wave/shared.sh).
# Undo: scripts/restore.py (only our own rows go back, never a whole actors.yml: other agents change these files too).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m464_opus; B=$P/work/before_install; [[ -e $B/sha256.json ]]
python3 -B $P/scripts/backup_check.py
for w in mm8; do cp $R/assets_dev/worlds/$w/models/actors.yml $B/actors_${w}_at_install.yml; cmp $B/actors_${w}_at_install.yml $R/assets_dev/worlds/$w/models/actors.yml; done
$R/level_generation/creatures/opus_wave/heavy3.sh 8 python3 -B $R/tools/install_model.py $P/export/mm8_m464.glb --world mm8 2>&1 | tail -4
for w in mm8; do A=$R/assets_dev/worlds/$w/models/actors.yml; python3 -B $P/scripts/bind.py $A $A.m464_new; chmod --reference=$A $A.m464_new; mv $A.m464_new $A; done
sha256sum $P/export/mm8_m464.glb $R/assets_source/worlds/mm8/models/mm8_m464.glb
python3 -B $P/scripts/alias_check.py $B/actors_mm8_at_install.yml $R/assets_dev/worlds/mm8/models/actors.yml
for w in mm8; do diff $B/actors_${w}_at_install.yml $R/assets_dev/worlds/$w/models/actors.yml > $B/bind_$w.diff || true; grep -c '^[<>]' $B/bind_$w.diff; done
