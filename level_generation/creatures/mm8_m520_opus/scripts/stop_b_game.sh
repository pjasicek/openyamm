#!/usr/bin/env bash
# stop_b_game.sh <run> <names>: in-game sequences of the candidate (old*: the installed model, sprite*: the original bitmaps), from the private game copy -> review/ingame/<run>_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; n=$1; shift; IDS=${IDS:-91,92,93}
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm8 --ids $IDS --size 1.35 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
old() { python3 -B $P/scripts/ingame.py $P $1 --world mm8 --ids $IDS --size 1.35 "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; }
one() { case $1 in
 near) run _near;; day) run _day --dist;; dungeon) run _dungeon --dist --spot dark --base ${BASE:-1150};; hit) run _hit --clip Hit;; death) run _death --clip Death;; old) old old_near;; sprite) old sprite_near --sprites;; noon) run _noon --time 12:00;; oldnoon) old old_noon --time 12:00;; spritenoon) old sprite_noon --time 12:00 --sprites;;
 against) run _against --view ${VIEW:-0} --time 08:00;; oldagainst) old old_against --view ${VIEW:-0} --time 08:00;; spriteagainst) old sprite_against --view ${VIEW:-0} --time 08:00 --sprites;;
 attack) run _attack --clip Attack;; walk) run _walk --clip Walking;; run) run _run --clip Jog;; corpse) run _corpse --corpse;; dead) run _dead --dead;; fight) run _fight --fight;; look) run _look --look;; back) run _back --turn 180,150,-120;; side) run _side --turn 90,60,-60;; face) run _face --face ${FACE:-150} --up ${UP:-80};; oldface) old old_face --face ${FACE:-150} --up ${UP:-80};;
 dark) run _dark --spot dark;; olddark) old old_dark --spot dark;; spritedark) old sprite_dark --spot dark --sprites;; lod1|lod2|lod3) run _$1 --lod ${1#lod};;
esac; }
for x in "$@"; do one $x; done
