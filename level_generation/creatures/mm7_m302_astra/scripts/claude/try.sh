#!/usr/bin/env bash
# try.sh <clip> <film.py arguments...>: builds one clip into work/claude/try_<clip>.glb and films it
set -u
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); c=$1; shift; G=$P/work/claude/try_$c.glb; export OPENBLAS_NUM_THREADS=2
python3 -B "$S/clips.py" "$G" $c && python3 -B "$S/film.py" "$G" $c "$P/work/film/claude/try_$c.jpg" "$@"
