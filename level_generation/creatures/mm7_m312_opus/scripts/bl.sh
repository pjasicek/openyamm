#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp
# Several of this project's Blender scripts at once: [CAP=6] bl.sh "script args" "script args". Each is one heavy job of the wave. Logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")"); p=""
for j in "$@"; do set -- $j; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l:0:110}.log"
  ("$D/../../opus_wave/heavy3.sh" "${CAP:-6}" timeout "${LIMIT:-500}" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?; echo "== $j -> $c"
   grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy' "$l" | tail -${TAIL:-12}; exit $c) & p="$p $!"; done; r=0; for x in $p; do wait $x || r=1; done; exit $r
