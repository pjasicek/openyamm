#!/usr/bin/env bash
# cover01.sh <glb>: open back faces of its four levels (cover.py find), four processes
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus
for l in LOD0 LOD1 LOD2 LOD3; do timeout 1700 /snap/bin/blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $1 find $l 2>&1 | grep FIND & done; wait
