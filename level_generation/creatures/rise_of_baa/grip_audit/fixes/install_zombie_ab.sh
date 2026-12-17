#!/usr/bin/env bash
# Grip fixes: install the zombie A/B fist (fist_ab_v5, round the club thinned to 0.65) and the thinned club itself
# (export/rob_zombie_forearm.glb -> engine/models/rob_zombie_forearm.glb), after the round-2 installs (pid given)
# have finished, so two install_model.py runs never overlap.
# Usage: install_zombie_ab.sh [pid to wait for]
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
if [ -n "${1:-}" ]; then
    while kill -0 "$1" 2> /dev/null; do sleep 10; done
fi
p=$c/rob_zombie_claude
bash "$c/rise_of_baa/scripts/install_grip_fix.sh" zombie "$p/work/grip/fist_ab_v5.glb" "$p/export/rob_zombie_forearm.glb" \
    > "$p/work/grip/install_ab.log" 2>&1
tail -8 "$p/work/grip/install_ab.log"
sha256sum "$p/work/grip/forearm_thin0.65.glb" "$p/export/rob_zombie_forearm.glb" \
    /home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_zombie_forearm.glb
