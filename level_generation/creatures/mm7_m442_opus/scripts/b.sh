#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# Independent Blender scripts at once: b.sh "script.py args" "script.py args"... CAP=<GB> (6), LIMIT=<s>, TAIL=<lines>. Logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")"); H=$D/../../opus_wave/heavy3.sh
for j in "$@"; do set -- $j; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l: -110}.log"; [[ ${#j} -lt 100 ]] && l="$D/../work/logs/${j//[^A-Za-z0-9]/_}.log"
  ("$H" ${CAP:-6} timeout ${LIMIT:-400} /snap/bin/blender --background --gpu-backend opengl --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?; echo "== $j -> $c"
   grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy' "$l" | tail -${TAIL:-12}; exit $c) & p="$p $!"; done; r=0; for x in $p; do wait $x || r=1; done; exit $r
