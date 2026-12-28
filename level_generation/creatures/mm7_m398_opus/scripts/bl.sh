#!/bin/bash
# bl.sh <script.py args> [-- ...]: Blender scripts of this project, side by side in one heavy place
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 6 "$0" "$@"; fi
export TMPDIR=$P/work/tmp; a=(); run() { s=$1; shift; /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P $P/scripts/$s -- "$@" 2>&1 | grep -vE "^(Blender|Info|Read|Saved| Time|Time|Fra:|$)|glTF|WARN" ; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & a=(); else a+=("$x"); fi; done
run "${a[@]}" & wait
