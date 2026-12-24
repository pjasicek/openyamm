#!/usr/bin/env bash
# Independent Blender scripts at once: par.sh "script args" ... ; each is one heavy job (GB env, default 6). Logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")"); H=$D/../../opus_wave/heavy3.sh; p=""
for j in "$@"; do set -- $j; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l: 0:100}.log"
  (bash "$H" ${GB:-6} timeout ${LIMIT:-420} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?; [[ $c == 0 ]] || echo "== $j -> $c"
   grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh' "$l" | cut -c1-400 | tail -${TAIL:-8}; exit $c) & p="$p $!"; done; r=0; for x in $p; do wait $x || r=1; done; exit $r
