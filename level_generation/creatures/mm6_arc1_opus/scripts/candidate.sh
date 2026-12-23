#!/usr/bin/env bash
# Cooks export/mm6_arc1.glb into work/cand/cooked with the new bindings, for --extra-mount. Installs nothing. Bow and arrow stay the installed files. SRC=<glb> takes another file (a LOD0-only one for a first look).
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; C=$P/work/cand
cp "${SRC:-$P/export/mm6_arc1.glb}" "$C/source/worlds/mm6/models/mm6_arc1.glb"
"$R/level_generation/creatures/opus_wave/heavy3.sh" 8 python3 -B "$R/tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only worlds/mm6/models/mm6_arc1.glb 2>&1 | tail -3
python3 -B "$P/scripts/bind.py" "$R/assets_dev/worlds/mm6/models/actors.yml" "$C/cooked/worlds/mm6/models/actors.yml"
