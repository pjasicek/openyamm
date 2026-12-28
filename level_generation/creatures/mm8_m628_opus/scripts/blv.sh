#!/bin/bash
# blv.sh <script.py args> [-- ...]: as bl.sh, 12 GB, no output filter: UVs and bakes (each job keeps its own log in work/logs)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g ${CAP:-12} "$0" "$@"; fi
export TMPDIR=$P/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; a=(); run() { l=$P/work/logs/$(echo "$*" | tr -c 'A-Za-z0-9\n' _).log; s=$1; shift; /snap/bin/blender -b --factory-startup -t ${TH:-5} --python-exit-code 1 -P $P/scripts/$s -- "$@" > "$l" 2>&1; echo "$s $* -> $?"; grep -E "^(UV|GEO|UV_ATLAS|BAKED|SET|Error|Assert|.*Error)" "$l" | cut -c1-700 | tail -8; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & a=(); else a+=("$x"); fi; done
run "${a[@]}" & wait
