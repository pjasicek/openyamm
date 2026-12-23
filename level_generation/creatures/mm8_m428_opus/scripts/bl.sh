#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
# One of this project's Blender scripts through the wave's heavy slots: [CAP=6] [LIMIT=280] [TAIL=25] [LOCAL=1] bl.sh <script.py> [args]. Full log: work/logs/.
# Everything tries the second machine first (opus_wave/on_server.sh; exit 75 = busy); LOCAL=1 or a /tmp path: here.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; D=$C/mm8_m428_opus/scripts; mkdir -p $D/../work/logs; j="$*"; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l:0:110}.log"; s=$1; shift; c=75
[ -z "$LOCAL" ] && for t in $(seq 12); do CAP=4 $C/opus_wave/on_server.sh timeout ${LIMIT:-280} /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $D/$s -- "$@" > "$l" 2>&1; c=$?; [ $c = 75 ] || break; sleep 3; done
[ $c = 0 ] || [ -n "$LOCAL" ] || [ $c = 75 ] || echo "server run failed ($c), trying here"
[ $c = 0 ] || { $C/opus_wave/heavy3.sh ${CAP:-6} timeout ${LIMIT:-280} /snap/bin/blender --background --gpu-backend opengl --factory-startup --threads ${THREADS:-6} --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; c=$?; }
grep -a -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh: waiting|server_blender' "$l" | tail -${TAIL:-25}; exit $c
