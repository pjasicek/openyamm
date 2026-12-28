#!/bin/bash
# g.sh <script args> [-- ...]: light numpy steps with gltf_venv, one after the other (no heavy place)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus; export OPENBLAS_NUM_THREADS=4; a=(); run() { s=$1; shift; "$P/../claude_shared/gltf_venv/bin/python" -u -W ignore "$P/scripts/$s" "$@" || exit 1; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}"; a=(); else a+=("$x"); fi; done; run "${a[@]}"
