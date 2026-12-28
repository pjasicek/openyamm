#!/usr/bin/env bash
# candidate.sh: head graded again, GLBs, candidate into ready/ and cooked, two game runs (day, dungeon)
T=$(dirname "$(realpath "$0")"); set -e
bash $T/tune.sh Head head; bash $T/cand.sh
python3 -B $T/game.py day; python3 -B $T/game.py dark --spot dark
