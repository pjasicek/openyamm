#!/usr/bin/env bash
# f.sh <tag> <old|new|folder> [film.py options]: films a body with its dagger
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; case $2 in old) D=$P/work/before_reduce;; new) D=$P/work/reduce;; *) D=$2;; esac; t=$1; shift 2
for n in 1 2 3 4; do      # another session may be linking the game just now: wait for it and try again
    until [[ -x $C/../../build/game/openyamm ]]; do sleep 5; done; $C/claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/reduce/film.py mm7_m410 $t $D/mm7_m410.glb weapon=$D/mm7_m410_dagger_opus.glb "$@" && [[ -s $P/work/reduce/film/$t/setup.png ]] && break; sleep 40; done
