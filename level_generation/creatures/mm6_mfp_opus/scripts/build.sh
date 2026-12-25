#!/bin/bash
# the whole mesh and rig from the body on; then clips.py, clothall.sh, gates.py
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; mkdir -p "$P/work/logs"
for s in ${1:-shape head skin blouse sari hair jewel "knife --place" low rig_mesh}; do set -- $s; echo "== $s"; "$P/py" $1.py $2 > "$P/work/logs/$1.log" 2>&1 || { tail -5 "$P/work/logs/$1.log"; exit 1; }; tail -2 "$P/work/logs/$1.log" | cut -c1-300; done
