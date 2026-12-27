#!/bin/bash
# head sheet: look2.sh <out.png> [low|high]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m174_opus; PY=$P/../claude_shared/gltf_venv/bin/python; k=${2:-low}
$PY $P/scripts/pic.py "$1" ${k}_headgear.npz,${k}_garments.npz,${k}_mantle.npz only=${3:-Mask,Ray,Rim,Cap,Strap,Skin,Eye,Collar} res=640 "front:.62:0,0,1.80" "tqr:.62:0,0,1.80" "left:.62:0,0,1.80" "back:.62:0,0,1.80" / "front:.30:0,0,1.68" "tqr:.30:0,0,1.68" "left:.30:0,0,1.68" "low:.30:0,0,1.66"
