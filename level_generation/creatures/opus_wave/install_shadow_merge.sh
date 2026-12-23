#!/usr/bin/env bash
# install_shadow_merge.sh <name>...: backs up source and runtime copy of each model once, then installs work/shadow_merge/new/<name>.glb. GLB only, no tables.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/work/shadow_merge
for n in "$@"; do
  w=${n%%_*}; mkdir -p $W/before/source $W/before/runtime
  [[ -f $W/before/source/$n.glb ]] || cp $R/assets_source/worlds/$w/models/$n.glb $W/before/source/$n.glb
  [[ -f $W/before/runtime/$n.glb ]] || cp $R/assets_dev/worlds/$w/models/$n.glb $W/before/runtime/$n.glb
  cmp $W/before/source/$n.glb $R/assets_source/worlds/$w/models/$n.glb
  python3 $R/tools/install_model.py $W/new/$n.glb --world $w
done
