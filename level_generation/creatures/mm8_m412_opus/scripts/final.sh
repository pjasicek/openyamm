#!/usr/bin/env bash
# Whole chain after an edit of tune.json or clips.py: maps, clips, LOD0, LOD1, far LODs -> export/mm8_m412.glb. final.sh [maps]
set -euo pipefail; export PATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/shim:$PATH
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus; F=$R/level_generation/creatures/lod_repair_claude; cd "$P"
bash scripts/build.sh "${1:-}"
$R/tools/heavy.sh 8 blender --background --factory-startup --threads 8 --python-exit-code 1 --python $R/tools/build_actor_lods.py -- $P/work/lod0.glb $P/work/lod/lods.glb --mesh-node Pirate 2>&1 | grep "LOD tri"
bash scripts/far.sh
