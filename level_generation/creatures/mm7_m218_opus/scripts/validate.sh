#!/usr/bin/env bash
# validate.sh <name>: the game's own check of every actor model -> work/logs/validate_<name>.txt
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m218_opus; builtin cd $R
$P/../opus_wave/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate_$1.txt 2>&1; echo "validate exit $?"; tail -4 $P/work/logs/validate_$1.txt | cut -c1-300
