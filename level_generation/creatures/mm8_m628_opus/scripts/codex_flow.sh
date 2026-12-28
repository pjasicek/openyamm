#!/usr/bin/env bash
# codex_flow.sh <set ...>: paints each set as soon as its fourth render is there (the shared Codex slots limit them)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
one() { for i in $(seq 1 900); do [ -s $P/work/repaint/$1_right.png ] && break; sleep 4; done; sleep 4; bash $P/scripts/codex_repaint.sh $1; }
for s in "$@"; do one $s & done; wait; echo "FLOW DONE"
