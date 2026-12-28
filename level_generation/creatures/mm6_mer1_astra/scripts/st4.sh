#!/usr/bin/env bash
# st4.sh <glb> <out folder>: see_through.py in four parts side by side INSIDE one heavy job (lead F allows one job per model); every clip as before
S="$(cd "$(dirname "$0")" && pwd)"; i=0; for part in "Standing Fidget" "Walk2 Walking Jog Running" "Attack Hit" "Death Dead"; do i=$((i+1)); /snap/bin/blender -b --factory-startup -t 2 -P "$S/see_through.py" -- "$1" ${4:-LOD0} $part > "$2/st${3:-}_$i.txt" 2>&1 & done; wait
