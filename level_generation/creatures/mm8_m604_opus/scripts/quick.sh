#!/bin/bash
# quick.sh <runs>: colours of the body, model, candidate, game pictures (panel_game.sh)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; HEAVY=1 CAP=12 ./py compose.py > work/logs/compose.txt 2>&1; bash scripts/glb.sh; bash scripts/candidate.sh | tail -1 | cut -c1-50; bash scripts/panel_game.sh "$@"
