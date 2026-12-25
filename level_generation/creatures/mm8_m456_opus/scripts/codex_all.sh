#!/usr/bin/env bash
# codex_all.sh <set ...>: codex_repaint.sh for each set, all at once (the shared Codex slots limit them)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus
for s in "$@"; do bash $P/scripts/codex_repaint.sh $s & sleep 2; done; wait
