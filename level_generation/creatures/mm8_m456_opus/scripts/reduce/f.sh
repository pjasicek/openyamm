#!/usr/bin/env bash
# f.sh <tag> <cand folder> [film.py options]: films a candidate; log work/reduce/film_<tag>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; t=$1; d=$2; shift 2
"$P/../claude_shared/gltf_venv/bin/python" -W ignore -B "$P/scripts/reduce/film.py" mm8_m456 "$t" "$d/mm8_m456.glb" "weapon=$d/mm8_m456_sword.glb" "$@" 2>&1 | tee "$P/work/reduce/film_$t.log" | tail -4
