#!/bin/bash
# blv.sh <script.py args> [-- <script.py args> ...]: Blender scripts of this project side by side in one heavy place, each with its own log in work/logs. CAP=<GB> (12), TH=<threads each> (5).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g ${CAP:-12} env TH=${TH:-5} "$0" "$@"; fi
export TMPDIR=$P/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; a=(); pids=(); r=0
run() { l=$P/work/logs/$(echo "$*" | tr -c 'A-Za-z0-9\n' _).log; s=$1; shift; /snap/bin/blender -b --factory-startup -t ${TH:-5} --python-exit-code 1 -P $P/scripts/$s -- "$@" > "$l" 2>&1; c=$?; echo "$s $* -> $c"; grep -E "^(UV|GEO|BAKED|SET|VIEW|NO HIGH|.*Error)" "$l" | cut -c1-600 | tail -8; return $c; }
for x in "$@"; do if [ "$x" = "--" ]; then run "${a[@]}" & pids+=($!); a=(); else a+=("$x"); fi; done
run "${a[@]}" & pids+=($!); for p in "${pids[@]}"; do wait $p || r=1; done; exit $r
