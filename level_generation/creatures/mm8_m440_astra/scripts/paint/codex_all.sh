#!/usr/bin/env bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra
for s in "$@"; do bash $P/scripts/paint/codex_repaint.sh $s & sleep 2; done; wait
