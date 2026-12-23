#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/work/tmp; mkdir -p "$TMPDIR"
# par.sh "script args" ...: Blender scripts of this project at once, each through opus_wave/heavy3.sh (GB=6). Logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; H=$D/../opus_wave/heavy3.sh; p=""
for j in "$@"; do set -- $j; l="$D/work/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-110).log"
  ("$H" ${GB:-6} timeout ${LIMIT:-580} /snap/bin/blender --background --factory-startup --threads ${TH:-6} --python-exit-code 1 --python "$D/scripts/$1" -- "${@:2}" > "$l" 2>&1; c=$?
   echo "== $j -> $c"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh' "$l" | tail -${TAIL:-10}; exit $c) & p="$p $!"; done
r=0; for x in $p; do wait $x || r=1; done; exit $r
