#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus/work/tmp; mkdir -p "$TMPDIR"
# seq.sh "script args" ...: Blender scripts one after the other inside ONE heavy3 slot (the slots are shared; waiting once is enough). Stops at the first error.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; H=$D/../opus_wave/heavy3.sh
if [ -z "${IN_SLOT:-}" ]; then IN_SLOT=1 exec "$H" ${GB:-6} bash "$0" "$@"; fi
for j in "$@"; do set -- $j; l="$D/work/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-110).log"
  if [[ "$1" == *.py && "$1" == py:* ]]; then "$D/../claude_shared/gltf_venv/bin/python" -W ignore "$D/scripts/${1#py:}" "${@:2}" > "$l" 2>&1; c=$?
  else timeout ${LIMIT:-900} /snap/bin/blender --background --factory-startup --threads ${TH:-6} --python-exit-code 1 --python "$D/scripts/$1" -- "${@:2}" > "$l" 2>&1; c=$?; fi
  echo "== $j -> $c"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|heavy.sh' "$l" | tail -${TAIL:-14} | cut -c1-900; [ $c = 0 ] || exit $c; done
