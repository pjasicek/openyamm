#!/usr/bin/env bash
# validate.sh: the game's own check of every actor model binding -> work/logs/validate.txt
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m312_opus; builtin cd $R; $P/../opus_wave/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1; echo "exit $?"; grep -i "m312" $P/work/logs/validate.txt | head -20; tail -8 $P/work/logs/validate.txt | cut -c1-300
