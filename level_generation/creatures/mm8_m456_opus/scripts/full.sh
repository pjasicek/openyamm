#!/bin/bash
# Everything on this PC, from the body to the STOP pictures: full.sh ["parts"]. Run it as: opus_wave/heavy3.sh 24 bash scripts/full.sh. Hands first, only when their mesh or grip changed: thumb.py (see README).
S=$(dirname "$(realpath "$0")"); mkdir -p $S/../work/logs $S/../review/stopa2
bash $S/build.sh "${1:-body head headlow torso limbs helmet beard props rig}" > $S/../work/logs/build.log 2>&1 || { tail -5 $S/../work/logs/build.log; exit 1; }
bash $S/check.sh
