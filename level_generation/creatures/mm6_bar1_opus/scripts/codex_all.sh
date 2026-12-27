#!/usr/bin/env bash
# codex_all.sh <set ...>: codex_repaint.sh for each set, side by side (the shared Codex slots limit them)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; for s in "$@"; do bash $P/scripts/codex_repaint.sh $s & done; wait
