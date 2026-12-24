#!/usr/bin/env bash
# codex_all.sh <set ...>: codex_repaint.sh for each set as soon as its four renders exist, all at once (the shared Codex slots limit them)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m656_opus
one() { for i in $(seq 200); do [[ -s $P/work/repaint/$1_right.png ]] && { sleep 5; bash $P/scripts/codex_repaint.sh $1; return; }; sleep 10; done; echo "no renders for $1"; }
for s in "$@"; do one $s & sleep 2; done; wait
