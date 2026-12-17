#!/usr/bin/env bash
# Value check of one viewer model id (review/viewer manifest) against a Maestro set: the five stand shots as
# review/shots/vm_<label>_*.png, then value_vs_maestro.py. Usage: scripts/value_try.sh <model id> <maestro set> <label>
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; id="$1"; set="$2"; l="$3"
timeout 120 node "$here/../mm8_m424_claude/scripts/viewer_shots.mjs" \
  "http://127.0.0.1:8912/level_generation/creatures/rob_plate_woman_n_claude/review/viewer/index.html?model=$id" \
  "$here/review/shots" vm_${l}_front:Standing:0:front:body vm_${l}_quarter:Standing:0:quarter:body \
  vm_${l}_right:Standing:0:right:body vm_${l}_rear:Standing:0:rear:body vm_${l}_back:Standing:0:back:body > /dev/null 2>&1
echo "$id: $(python3 "$here/scripts/value_vs_maestro.py" "$set" "$l" | tr '\n' ' ' | grep -o 'ratio [0-9.]*' | tr '\n' ' ')"
