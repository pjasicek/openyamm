#!/usr/bin/env bash
# chain.sh "<script.py args>" ...: this project's Blender (or, for names after "py:", venv python) steps one after another. Runs anywhere; use bl.sh.
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions OMP_NUM_THREADS=6 PYTHONDONTWRITEBYTECODE=1
D=$(dirname "$(realpath "$0")"); V=$D/../../claude_shared/gltf_venv/bin/python
for j in "$@"; do l=$D/../work/logs/$(echo "$j" | tr -c 'A-Za-z0-9\n' _ | cut -c1-90).log; read -r -a a <<< "$j"
  if [[ ${a[0]} == py:* ]]; then timeout 1200 "$V" "$D/${a[0]#py:}" "${a[@]:1}" > "$l" 2>&1; c=$?
  else timeout 1500 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/${a[0]}" -- "${a[@]:1}" > "$l" 2>&1; c=$?; fi
  echo "== $j -> $c"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)|Fra:' "$l" | tail -${TAIL:-12}; [[ $c == 0 ]] || exit $c; done
