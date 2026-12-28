#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
r=$p/review/b
for step in "$@"; do
    case "$step" in
      color) python3 "$s/material.py" > "$r/paint.log"
             python3 "$s/tier_ramps.py" > "$r/ramps.log" ;;
      pack) python3 "$s/pack.py" > "$r/pack.log"
            python3 "$s/rows.py"
            python3 "$s/checks/check_glb.py" "$p/ready/mm8_m632.glb" "$p/ready/mm8_m632_crossbow_astra.glb" > "$r/check.log" ;;
      *) bash "$s/final.sh" "$step" ;;
    esac
    echo "$step done"
done
