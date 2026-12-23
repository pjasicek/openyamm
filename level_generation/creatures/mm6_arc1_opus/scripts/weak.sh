#!/usr/bin/env bash
# weak.py and its picture -> review/weak_texels.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; export TMPDIR=$P/work/tmp
python3 -B $P/scripts/weak.py; $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/export.py $P/work/maps_weak $P/work/weak.glb 2>/dev/null | tail -1
bash $P/scripts/bl.sh "view.py $P/work/weak.glb $P/review/weak_texels.png a raw=1 flat=1 res=800 cols=4 Standing:0:0/0:0,0,.9:2 Standing:0:90/0:0,0,.9:2 Standing:0:180/0:0,0,.9:2 Attack:24:-60/20:0,0,1.35:.9"
