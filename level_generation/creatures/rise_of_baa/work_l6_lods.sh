#!/usr/bin/env bash
# Lane L6: far-LOD repairs, one after the other (each through heavyslot 16).
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for f in "$@"; do
    echo "== $f"
    $S/heavyslot.sh 16 bash $S/l6_lod.sh $f
done
