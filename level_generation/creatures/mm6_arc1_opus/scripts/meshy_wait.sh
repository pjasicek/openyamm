#!/usr/bin/env bash
# meshy_wait.sh <job>: polls one Meshy job of this project until it ends (at most 30 minutes) and downloads it. The claim token is in work/tmp/claim.txt.
R=/home/pjasicek/github/OpenYAMM; P=level_generation/creatures/mm6_arc1_opus; cd $R
T=$(python3 -c "import json;print(json.load(open('$P/work/tmp/claim.txt'))['token'])"); M="./tools/run_creature_meshy.sh --project $P --state creature_3d_progress.json --token $T"
for ((i = 0; i < 40; i++)); do s=$($M poll --job $1 --wait-seconds 45); case $s in *SUCCEEDED*) break;; *FAILED*|*CANCELED*) echo "$s"; exit 1;; esac; sleep 2; done
echo "$s"; $M download --job $1
