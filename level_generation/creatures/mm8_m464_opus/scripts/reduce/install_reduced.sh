#!/usr/bin/env bash
# install_reduced.sh <model name> <glb> [backup folder, default before]: ONLY after the lead's word. GLB alone, no actors.yml. work/reduce/<backup folder> must hold the live source and cooked file. Run through opus_wave/shared.sh.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; O=$R/level_generation/creatures/opus_wave; n=$1; f=$2; B=$R/level_generation/creatures/${n}_opus/work/reduce/${3:-before}; M=worlds/mm8/models
[ "$(basename "$f")" = "$n.glb" ]; cmp $B/source/$n.glb $R/assets_source/$M/$n.glb; cmp $B/cooked/$n.glb $R/assets_dev/$M/$n.glb
sha256sum $R/assets_dev/worlds/{mm8,xeen}/models/actors.yml > $B/actors_before.sha
$O/heavy3.sh 8 python3 -B $R/tools/install_model.py "$f" --world mm8 2>&1 | tail -n 4
cmp "$f" $R/assets_source/$M/$n.glb; sha256sum $R/assets_source/$M/$n.glb $R/assets_dev/$M/$n.glb; sha256sum -c $B/actors_before.sha
python3 -B $O/cooked_check.py | grep -E "$n|^ok"
