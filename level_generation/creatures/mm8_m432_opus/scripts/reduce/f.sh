#!/usr/bin/env bash
# f.sh <tag> <old|new|folder> [film.py options]: films a body with its sword
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m432_opus; case $2 in old) D=$P/work/before_reduce;; new) D=$P/work/reduce;; *) D=$2;; esac; t=$1; shift 2
$C/claude_shared/gltf_venv/bin/python -W ignore -B $P/scripts/reduce/film.py mm8_m432 $t $D/mm8_m432.glb weapon=$D/mm8_m432_sword_opus.glb "$@"
