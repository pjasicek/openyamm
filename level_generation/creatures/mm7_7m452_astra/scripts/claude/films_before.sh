#!/bin/bash
# all clips of a GLB from two sides (Workbench): films_before.sh <glb> <billhook glb> <out dir>
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra
export TMPDIR=$D/work/tmp
O=$3; mkdir -p "$O/a" "$O/b"
/snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P $D/scripts/claude/film_glb.py -- "$1" "$O/a" all 2 25:5 "$2" Sword > "$O/a.log" 2>&1 &
/snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P $D/scripts/claude/film_glb.py -- "$1" "$O/b" all 2 270:3 "$2" Sword > "$O/b.log" 2>&1 &
wait
grep -hE '^(CLIP|SHEET|MESH|HELD|Trace|[A-Z][a-z]+Error)' "$O/a.log" "$O/b.log" | cut -c1-300
