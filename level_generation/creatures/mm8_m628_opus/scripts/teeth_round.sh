#!/usr/bin/env bash
# teeth_round.sh [pitch]: head of the present (work/cand) and the former state (work/cand_old), 1 m off, one body per run: front, both three-quarters, side, by day and in the tomb, two runs at a time -> review/ingame/tt_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; U=${1:-.38}
g() { n=$1; shift; timeout 560 python3 -B $P/scripts/ingame_far.py $P $n --cand --ids 173 --size 1.3 --face 95 --up $U,$U,$U "$@" > $P/work/logs/game_$n.log 2>&1; echo "$n exit $?"; }
set_() { s=$1; shift; for t in ${TURNS:-0 40 -40 90}; do g tt_${s}_day$t --world mm8 --turn $t "$@"; g tt_${s}_dark$t --world mm6 --spot dark --turn $t "$@"; done; }
set_ new & [[ -n ${NEW:-} ]] || set_ old --cand-dir cand_old & wait
