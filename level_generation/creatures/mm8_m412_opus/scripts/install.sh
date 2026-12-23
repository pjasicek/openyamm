#!/usr/bin/env bash
# Installs export/mm8_m412.glb and the six bindings. Undo: install work/before_install/mm8_m412.glb the same way and put lines 1447-1654 of actors.yml back from work/before_install/actors_mm8_m412.yml.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; A=$R/assets_dev/worlds/mm8/models/actors.yml
$R/tools/heavy.sh 8 python3 -B $R/tools/install_model.py $P/export/mm8_m412.glb --world mm8 2>&1 | tail -4
python3 -B $P/scripts/bind.py $A $A.m412_new; chmod --reference=$A $A.m412_new; mv $A.m412_new $A
sha256sum $P/export/mm8_m412.glb $R/assets_source/worlds/mm8/models/mm8_m412.glb; git -C $R diff --stat -- assets_dev/worlds/mm8/models/actors.yml
