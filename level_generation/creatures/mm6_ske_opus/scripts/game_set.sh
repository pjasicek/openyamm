#!/usr/bin/env bash
# game_set.sh [run name, empty = the final folders without prefix]: candidate (or CAND=no for the installed one) by day, faces, tomb, all three tiers -> review/ingame/<run>_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; c=(--cand); [[ ${CAND:-} == no ]] && c=()
n=${1:+$1_}; go() { r=$1; shift; python3 "$P/scripts/ingame.py" "$P" "$n$r" "${c[@]}" --world mm6 --ids 628,629,630 "$@" > "$P/work/tmp/g_$n$r.log" 2>&1; tail -n 1 "$P/work/tmp/g_$n$r.log"; }
for x in ${WHAT:-day face dark darkface back}; do case $x in day) go day;; face) go face --face 100 --up 0,.3,.5;; dark) go dark --spot dark;; darkface) go darkface --spot dark --face 110 --up 0,.3,.5;; back) go back --turn 180,130,90;; look) go look --look;; fight) go fight --fight;; side) go side --turn 90,90,90;; tomb) for d in 3 5; do go tomb_${d}m --spot dark --face ${d}00; done;; eyes) for d in 3 5 10; do go eyes_${d}m --face ${d}00; done;; esac; done
