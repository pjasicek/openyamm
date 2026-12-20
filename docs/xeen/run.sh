#!/bin/bash
# usage: run.sh <name> [binary]  (user data in a fresh numbered folder)
R=/home/pjasicek/github/OpenYAMM; D=$R/output/xeen_a1/mp26/fall
B=${2:-$R/build-xeen/game/openyamm}
ASSETS=${ASSETS:-$R/output/studio_cal/d7/root/assets_dev}
U=$D/ud/$1_$(date +%H%M%S%N); mkdir -p $U
OPENYAMM_GAMEPLAY_TRACE=1 OPENYAMM_GAMEPLAY_TRACE_FILE=$D/$1.trace SDL_AUDIODRIVER=dummy timeout 600 $B \
  --asset-root $ASSETS --world xeen --map xeen_d7.blv --user-data $U \
  --headless-run-scenario $D/$1.yml --scenario-no-color > $D/$1.log 2>&1
