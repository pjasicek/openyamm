#!/usr/bin/env bash
# Puts the Rise of Baa normal-map cook sidecars beside their sources and cooks each model for desktop (coordinator's
# go, 2026-12-11): rob_normal_sidecars.py -> <stage> -> assets_source/engine/models/<name>.cook.yml, then
# tools/cook_models.py --profile desktop --only engine/models/<name>.glb under the install lock (the lock
# tools/install_model.py takes, so no cook races an install), one model at a time.
# Usage: rob_normal_sidecars_install.sh <stage dir> [model name filter, default rob_*]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
stage=$1; filter=${2:-rob_*}
models=$repo/assets_source/engine/models
lock=$repo/assets_source/.cook-cache/install.lock
python3 "$repo/level_generation/creatures/rise_of_baa/scripts/rob_normal_sidecars.py" "$stage" | grep -c "new\|kept" || true
for side in "$stage"/$filter.cook.yml; do
  name=$(basename "$side" .cook.yml)
  [[ -f "$models/$name.glb" ]] || { echo "MISSING $name.glb"; exit 1; }
  cp "$side" "$models/$name.cook.yml.tmp"
  mv "$models/$name.cook.yml.tmp" "$models/$name.cook.yml"
  start=$(date +%s)
  if flock -x "$lock" python3 "$repo/tools/cook_models.py" --profile desktop --only "engine/models/$name.glb" \
       > "$stage/../cook_logs/$name.log" 2>&1; then
    echo "COOKED $name $(( $(date +%s) - start ))s"
  else
    echo "FAILED $name (log $stage/../cook_logs/$name.log)"
  fi
done
