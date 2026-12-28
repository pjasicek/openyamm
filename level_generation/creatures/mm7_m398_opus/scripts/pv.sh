#!/bin/bash
# pv.sh <name> <columns> <px> spec... : pv.py -> work/tmp/<name>.png (several jobs separated by --)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 6 "$0" "$@"; fi
export TMPDIR=$P/work/tmp; a=(); run() { n=$1; shift; /snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P $P/scripts/pv.py -- $P/work/tmp/$n.png "$@" 2>&1 | grep -E "^VIEW|Error|line " ; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & a=(); else a+=("$x"); fi; done
run "${a[@]}" & wait
