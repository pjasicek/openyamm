#!/usr/bin/env bash
# Lane B2 (T->R): short-range AO on each family's locked layout (texpass bake_ao.py, headless Blender through
# heavyslot), skipped when the output exists. Usage: ao_run.sh <family>[@<texpass config>:<out png rel>] [...]
#   default output textures/tp_ao_2k.png; e.g. serpentfly@texpass_wing.json:textures/tp_ao_wing_2k.png
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
for arg in "$@"; do
  f=${arg%%@*}; cfg=texpass.json; out=textures/tp_ao_2k.png
  if [[ $arg == *@* ]]; then rest=${arg#*@}; cfg=${rest%%:*}; out=${rest#*:}; fi
  p=$c/rob_${f}_claude
  if [[ -f "$p/$out" ]]; then echo "== $f $out exists, skipped"; continue; fi
  layout=$(python3 -c "import json; print(json.load(open('$p/$cfg'))['layout'])")
  echo "== $f $out ($cfg, $layout) $(date +%H:%M:%S)"
  TEXPASS=$cfg "$c/rise_of_baa/scripts/heavyslot.sh" 16 "$repo/tools/run_creature_blender.sh" \
      --token "$(cat "$p/work/lease_t2r.txt")" "level_generation/creatures/rob_${f}_claude/scripts/bake_ao.py" \
      "$p/$layout" "$p/$out" > "$p/work/bake_ao_$(basename "$out" .png).log" 2>&1
  echo "exit $? $(date +%H:%M:%S)"
  ls -la "$p/$out" 2>&1 | tail -n 1
done
