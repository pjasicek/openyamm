#!/usr/bin/env bash
# see.sh <glb>: see-through of the three changed levels side by side, 2 threads each (called by gates.sh inside heavy3.sh)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus
for l in LOD1 LOD2 LOD3; do /snap/bin/blender --background --factory-startup --threads 2 --python "$P/../opus_wave/see_through.py" -- "$1" $l > "$P/work/reduce/gate_see_$l.log" 2>&1 & done; wait
