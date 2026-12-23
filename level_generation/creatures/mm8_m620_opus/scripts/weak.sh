#!/usr/bin/env bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/weak.py; $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/export.py $P/work/maps_weak $P/work/weak.glb 2>/dev/null | tail -1
bash $P/scripts/r.sh 4 view.py $P/work/weak.glb $P/review/weak_texels.png "" raw=1 flat=1 res=800 cols=4 Standing:0:0/0:0,0,.9:2 Standing:0:90/0:0,0,.9:2 Standing:0:180/0:0,0,.9:2 Standing:0:-60/20:0,0,1.35:.7
