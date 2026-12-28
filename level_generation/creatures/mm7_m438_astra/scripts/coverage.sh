set -eu
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/scripts
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_astra/review/${M438_REVIEW:-stopB2}
for k in 0 1 2 3; do M438_LOD=$k python3 -B "$S/coverage.py" > "$D/coverage$k.txt"; done
