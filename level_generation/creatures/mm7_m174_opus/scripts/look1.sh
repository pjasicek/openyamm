#!/bin/bash
# quick clay sheet of the modelling steps: look1.sh <out.png> [more npz parts]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; PY=$P/../claude_shared/gltf_venv/bin/python
$PY $P/scripts/pic.py "$1" low_mantle.npz,low_garments.npz${2:+,$2} front tqr left btr back res=560 / tqr:.9:0,0,1.3 "back:.9:0,0,1.3" "front:.9:0,0,1.3" "low:2:0,0,1" "front:.8:0,0,.8"
