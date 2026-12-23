#!/usr/bin/env bash
# install.sh <name> | back : cand/<name>/ (pirate and cutlass) into the game, GLB only (no actors.yml). The state of before the reduction goes to work/before_install_4/ first. back = that state again.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; B=$P/work/before_install_4; F=$P/work/reduce/final; A=$R/assets_source/worlds/mm8/models; mkdir -p $F
if [[ $1 == back ]]; then N=$B/assets_source/worlds/mm8/models; else N=$P/work/reduce/cand/$1; [[ -f $B/sha256.json ]] || python3 -B $P/scripts/backup2.py to=before_install_4 | head -1; fi
for n in mm8_m412 mm8_m412_cutlass; do cp $N/$n.glb $F/$n.glb; python3 -B $R/tools/install_model.py $F/$n.glb --world mm8; done
sha256sum $F/mm8_m412.glb $A/mm8_m412.glb $F/mm8_m412_cutlass.glb $A/mm8_m412_cutlass.glb; python3 -B $P/../opus_wave/cooked_check.py | grep "m412\|^ok"
