#!/usr/bin/env bash
# install_model_only.sh <backup folder>: ONLY after the lead says "install". Puts export/mm8_m620.glb in, no actors.yml. The folder must hold the live source and cooked file. Run through opus_wave/shared.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m620_opus; B=$1; M=worlds/mm8/models
cmp $B/source/mm8_m620.glb $R/assets_source/$M/mm8_m620.glb; cmp $B/cooked/mm8_m620.glb $R/assets_dev/$M/mm8_m620.glb
sha256sum $R/assets_dev/worlds/{mm8,xeen}/models/actors.yml > $B/actors_before.sha
$R/level_generation/creatures/opus_wave/heavy3.sh 8 python3 -B $R/tools/install_model.py $P/export/mm8_m620.glb --world mm8 2>&1 | tail -4
sha256sum $P/export/mm8_m620.glb $R/assets_source/$M/mm8_m620.glb; sha256sum -c $B/actors_before.sha
python3 -B $R/level_generation/creatures/opus_wave/cooked_check.py | grep -E "m620|^ok"
