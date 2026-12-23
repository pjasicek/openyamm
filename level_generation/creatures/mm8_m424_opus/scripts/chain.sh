#!/usr/bin/env bash
# Blender scripts one after another in one heavy slot: chain.sh "script args" ... (GB env, default 8). Stops at the first error. Logs: work/logs/.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; D=$(dirname "$(realpath "$0")")
if [[ -z "${IN_SLOT:-}" ]]; then IN_SLOT=1 exec bash "$D/../../opus_wave/heavy3.sh" ${GB:-8} bash "$D/chain.sh" "$@"; fi
for j in "$@"; do set -- $j; l="${j//[^A-Za-z0-9]/_}"; l="$D/../work/logs/${l: 0:100}.log"; t=$SECONDS
  timeout ${LIMIT:-420} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/$1" -- "${@:2}" > "$l" 2>&1; c=$?
  grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh|^SHOT|scratchpad' "$l" | cut -c1-400 | tail -${TAIL:-8}; echo "-- $1 ${2:-} -> $c, $((SECONDS-t)) s"; [[ $c == 0 ]] || exit $c; done
