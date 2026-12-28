#!/usr/bin/env bash
# [T=<prefix of a second candidate>] reduce/ready.sh: LOD0 (export/mm8_m612.glb, only its LOD0 is taken) + far levels (work/reduce/maps, sh) -> work/reduce/final.glb. Run it after every paint.sh: that one writes a file with LOD0 only.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; mkdir -p $P/work/reduce/before
if ! grep -q -a Body_LOD3_Shadow $P/export/mm8_m612.glb; then cp --remove-destination $P/export/mm8_m612.glb $P/work/reduce/before/lod0.glb; fi
$V $P/scripts/reduce/assemble.py $P/work/reduce/before/lod0.glb $P/work/reduce/${T:-}final.glb $P/work/reduce/${T:-}maps 1,2,3 $P/work/reduce/sh
