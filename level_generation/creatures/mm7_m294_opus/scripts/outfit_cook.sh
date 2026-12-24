#!/usr/bin/env bash
# outfit_cook.sh <glb> <mount>: cooks one model file into a private mount for the game shots (MOUNT=<mount>); rows as installed
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m294_opus; M=worlds/mm7/models; export TMPDIR=$P/work/tmp; mkdir -p $2.src/$M $2/$M; cp $1 $2.src/$M/mm7_m294.glb
$P/../opus_wave/heavy3.sh 8 python3 -B $R/tools/cook_models.py --profile desktop --source $2.src --output $2 --only $M/mm7_m294.glb 2>&1 | tail -1 | cut -c1-120
cp $R/assets_dev/$M/actors.yml $2/$M/actors.yml
