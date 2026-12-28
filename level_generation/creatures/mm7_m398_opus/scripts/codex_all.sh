#!/usr/bin/env bash
# codex_all.sh <set ...>: codex_repaint.sh for each set, all at once (the shared Codex slots limit them); a set with work/tmp/painting_<set> is already being painted and is left out
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus
for s in "$@"; do [[ -e $P/work/tmp/painting_$s ]] && continue; touch $P/work/tmp/painting_$s; bash $P/scripts/codex_repaint.sh $s & sleep 2; done; wait
