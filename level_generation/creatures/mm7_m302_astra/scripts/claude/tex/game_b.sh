#!/usr/bin/env bash
# game_b.sh: all nine looks in the game, by day and in a dungeon, each once as model and once as original sprite; the blow; then the boards. Only through lane_e.sh local
export BOARDS=${BOARDS:-stop_b2}
T=$(dirname "$(realpath "$0")"); P=$(realpath $T/../../..)
i=1; for s in 322,323,324 325,326,327 328,329,330; do
  for sp in day dark; do python3 -B $T/game.py ${sp}$i --spot $sp --ids $s; python3 -B $T/game.py ${sp}s$i --spot $sp --ids $s --sprites; done; i=$((i+1)); done
python3 -B $T/game.py strike --ids 325,325 --turn 0,90 --clip Attack --frames 40
python3 -B $T/game_boards.py
