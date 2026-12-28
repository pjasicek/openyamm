#!/usr/bin/env bash
# stop_b_game.sh <run> [names]: in-game sequences of the candidate, from the private game copy -> review/ingame/<run>_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; n=$1; shift
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm8 --ids 160,161,162 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
old() { python3 -B $P/scripts/ingame.py $P old$1 --world mm8 --ids 160,161,162 "${@:2}" 2>&1 | grep "exit" || echo "FAILED old$1"; }
one() { case $1 in
 near) run "";; old) old "";; dist) run _dist --dist --base 700;; distdark) run _distdark --dist --spot dark --base 1200;; death) run _death --clip Death;; attack) run _attack --clip Attack;; cast) run _cast --clip Cast;; face) run _face --face 95;; facelow) run _facelow --face 95 --up -55;; oldface) old _face --face 95;; look) run _look --look;; fight) run _fight --fight;;
 back) run _back --turn 180,150,-120;; corpse) run _corpse --corpse;; dead) run _dead --dead;; walk) run _walk --clip Walking;; walk2) run _walk2 --clip Walk2;; run) run _run --clip Running;; chase) run _chase --gait chase;;
 dark) python3 -B $P/scripts/ingame.py $P ${n}_dark --world mm8 --spot dark --ids 160,161,162 --cand 2>&1 | grep exit;; mm7) python3 -B $P/scripts/ingame.py $P ${n}_mm7 --world mm7 --ids 274,275,276 --cand 2>&1 | grep exit;; mm7face) python3 -B $P/scripts/ingame.py $P ${n}_mm7face --world mm7 --ids 274,275,276 --cand --face 95 2>&1 | grep exit;;
 lod1|lod2|lod3) run _$1 --lod ${1#lod};;
esac; }
for x in "$@"; do one $x; done
