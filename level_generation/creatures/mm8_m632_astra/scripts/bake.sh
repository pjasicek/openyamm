#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
if [[ -z "${LANE_E:-}" ]];then
    exec bash "$p/../opus_wave/lane_e.sh" server 16 env PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work/tmp" bash "$p/scripts/bake.sh"
fi
python3 "$p/scripts/bake.py" > "$p/review/b/bake.log"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$p/scripts/detail_blend.py" >> "$p/review/b/bake.log"
rm /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/work/tmp/detail.npz
