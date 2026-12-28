#!/usr/bin/env bash
# head_game.sh: installed / ours before / new head: front, three-quarter and side at 1, 3, 5 m by day; new head: three tiers by day and in the tomb, a corpse picture -> review/ingame/head_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; g() { n=$1; shift; python3 $P/scripts/ingame.py $P head_$n --world mm6 "$@" > $P/work/tmp/g_head_$n.log 2>&1; echo "$n: $(tail -n 1 $P/work/tmp/g_head_$n.log)"; }
three() { v=$1; shift; for d in 1 3 5; do g ${v}_${d}m --ids 628,628,628 --turn ${TURN:-0,40,90} --face ${d}00 "$@"; done; }
[[ -n ${WHAT:-} ]] && { $WHAT; exit; }
(three new --cand; g tiers --ids 628,629,630 --cand --face 100 --up 0,.3,.5; g tomb --ids 628,629,630 --cand --face 110 --spot dark --up 0,.3,.5) &
(TURN=-40,0,50 three old; three before --cand --cand-dir cand_before; g tiers3 --ids 628,629,630 --cand --face 300; g day --ids 628,629,630 --cand; g fight --ids 628,629,630 --cand --fight; g dead --ids 628,629,630 --cand --dead) & wait; echo "all done"
