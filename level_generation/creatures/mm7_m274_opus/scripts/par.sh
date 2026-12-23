#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus/work/tmp
# Several independent build scripts at once without the project lock: par.sh "script args" "script args" (each about 4 GB).
# Full logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")"); i=0
for j in "$@"; do set -- $j; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l: -120}.log"; [[ ${#j} -lt 100 ]] && l="$D/../work/logs/${j//[^A-Za-z0-9]/_}.log"
  (timeout ${LIMIT:-1500} "$D/../../opus_wave/heavy3.sh" ${GB:-6} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?; echo "== $j -> $c"
   grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)' "$l" | tail -${TAIL:-8}; exit $c) & p="$p $!"; done; r=0; for x in $p; do wait $x || r=1; done; exit $r
