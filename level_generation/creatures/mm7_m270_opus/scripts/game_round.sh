#!/usr/bin/env bash
# game_round.sh "<run> <ingame.py options>" ...: candidate in the private game copy, two at a time; logs work/logs/game_<run>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus
for a in "$@"; do set -- $a; r=$1; shift; echo "$r $*"; done | xargs -P ${PAR:-2} -I{} bash -c 'set -- {}; r=$1; shift; timeout 560 python3 -B '$P'/scripts/ingame.py '$P' $r --ids 289,290,291 "$@" > '$P'/work/logs/game_$r.log 2>&1; echo "$r exit $?"'
