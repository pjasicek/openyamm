#!/usr/bin/env bash
# install_model_only.sh: export/mm7_m190.glb through tools/install_model.py and the cook check; actors.yml is not touched
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m190_opus; W=$P/../opus_wave; M=worlds/mm7/models; export TMPDIR=$P/work/tmp
cmp $P/work/installed/mm7_m190.glb $R/assets_source/$M/mm7_m190.glb && echo "backup = installed source"
sha256sum $P/export/mm7_m190.glb $R/assets_dev/$M/actors.yml $R/assets_source/$M/mm7_m190_axe.glb $R/assets_dev/$M/mm7_m190_axe.glb
$W/heavy3.sh 8 $W/shared.sh python3 -B $R/tools/install_model.py $P/export/mm7_m190.glb --world mm7
python3 -B $W/cooked_check.py | tail -5
cmp $P/export/mm7_m190.glb $R/assets_source/$M/mm7_m190.glb && echo "source = export"
cmp $P/work/cand/cooked/$M/mm7_m190.glb $R/assets_dev/$M/mm7_m190.glb && echo "cooked = candidate cook"
sha256sum $R/assets_dev/$M/actors.yml $R/assets_source/$M/mm7_m190_axe.glb $R/assets_dev/$M/mm7_m190_axe.glb; ls -la $R/assets_dev/$M/mm7_m190.glb
python3 -B $P/scripts/rows.py check
