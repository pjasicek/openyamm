#!/usr/bin/env bash
# candidate.sh [body.glb]: cooks the model and its scimitar into work/cand/cooked with the proposed rows, for --extra-mount. Installs nothing.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m222_opus; C=$P/work/cand; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p "$C/source/$M" "$C/cooked/$M"
cp --remove-destination "${1:-$P/export/mm7_m222.glb}" "$C/source/$M/mm7_m222.glb"; cp --remove-destination "$P/export/mm7_m222_sword_opus.glb" "$C/source/$M/"
for f in mm7_m222 mm7_m222_sword_opus; do "$P/../opus_wave/heavy3.sh" 8 python3 -B "$R/tools/cook_models.py" --profile desktop --source "$C/source" --output "$C/cooked" --only "$M/$f.glb" 2>&1 | tail -1; done
python3 "$P/scripts/bind.py" "$R/assets_dev/$M/actors.yml" "$C/actors_new.yml"; cp --remove-destination "$C/actors_new.yml" "$C/cooked/$M/actors.yml"; { diff "$R/assets_dev/$M/actors.yml" "$C/actors_new.yml" || true; } | grep -c '^>'; ls -la "$C/cooked/$M"
