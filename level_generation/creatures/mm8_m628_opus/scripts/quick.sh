#!/usr/bin/env bash
# quick.sh <name>: export without composing the maps again (clips or points changed, paint not) -> work/tmp/<name>.glb with its parts file. One at a time (shared work/tmp/quick_base.glb).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; V=$P/../claude_shared/gltf_venv/bin/python; set -e
$V $P/scripts/export.py $P/work/tmp/quick_base.glb | tail -1; python3 -B $P/../claude_shared/region_variants.py $P/work/tmp/quick_base.glb $P/work/tmp/$1.glb $P/work/maps/ramps.json | tail -1; cp $P/work/frozen/rig.npz $P/work/tmp/$1.parts.npz
