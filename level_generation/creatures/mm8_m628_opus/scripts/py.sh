#!/bin/bash
# py.sh <script args> [-- <script args> ...]: sculpting scripts of this project side by side in one heavy place (python of meshlab_venv)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g ${CAP:-8} bash "$0" "$@"; fi
export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=2; a=(); run() { s=$1; shift; "$P/../claude_shared/meshlab_venv/bin/python" -W ignore "$P/scripts/$s" "$@" 2>&1 | tail -n ${TAIL:-40}; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & a=(); else a+=("$x"); fi; done
[ ${#a[@]} -gt 0 ] && run "${a[@]}" & wait
