#!/bin/bash
# clay.sh <args of clay.py>: grey picture; several calls separated by "--" run side by side in one heavy place
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 6 "$0" "$@"; fi
export TMPDIR=$P/work/tmp; a=(); run() { /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P $P/scripts/clay.py -- "$@" 2>&1 | grep -E "TRIANGLES|PICTURE|Error|line " ; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & a=(); else a+=("$x"); fi; done
[ ${#a[@]} -gt 0 ] && run "${a[@]}" & wait
