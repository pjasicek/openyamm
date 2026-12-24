#!/usr/bin/env bash
# f.sh <tag> <folder with both GLBs> [film.py options]: films a candidate; log work/reduce/film_<tag>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; t=$1; d=$2; shift 2
"$P/../claude_shared/gltf_venv/bin/python" -W ignore -B "$P/scripts/reduce/film.py" mm7_m218 "$t" "$d/mm7_m218.glb" "weapon=$d/mm7_m218_spear_opus.glb" "$@" 2>&1 | tee "$P/work/reduce/film_$t.log" | tail -4
