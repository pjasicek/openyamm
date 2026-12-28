#!/usr/bin/env bash
# round.sh <runs...>: compose, pack, own pictures, game
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mer1_astra; T=$P/work/tmp; set -e
python3 $P/scripts/compose2.py > $T/comp.log 2>&1; python3 $P/scripts/pack2.py; python3 $P/scripts/look2.py $T/l.png & 
export FROM=$P/work/near LOCAL=1; [ $# -gt 0 ] && bash $P/../opus_wave/leadf_heavy.sh mm6_mer1 6 bash $P/scripts/game.sh "$@" > $T/g.log 2>&1; grep exit $T/g.log
