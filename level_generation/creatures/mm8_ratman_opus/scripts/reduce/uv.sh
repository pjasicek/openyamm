#!/usr/bin/env bash
# uv.sh <level> ...: own charts of the far levels (work/reduce/s<level>.npz -> u<level>.npz)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" h 6 env T="${T:-}" "$0" "$@"; fi
export TMPDIR=$P/work/reduce/tmp; for l in "$@"; do /snap/bin/blender -b --factory-startup -t 2 --python-exit-code 1 -P $P/scripts/reduce/uv.py -- $l $P/work/reduce/${T:-}s$l.npz $P/work/reduce/${T:-}u$l.npz > $P/work/reduce/tmp/${T:-}u$l.txt 2>&1 & done; wait; for l in "$@"; do grep "^UV \|Error\|FALLBACK" $P/work/reduce/tmp/${T:-}u$l.txt | cut -c1-300; done
