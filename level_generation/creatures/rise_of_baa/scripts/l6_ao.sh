#!/usr/bin/env bash
# Lane L6: short-range AO of the family's new layout (texpass bake_ao.py -> textures/tp_ao_2k.png), headless Blender
# through heavyslot, once per family (skipped when the AO exists). Usage: l6_ao.sh <family>:<lease token> [...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
cd "$repo"
for arg in "$@"; do
  f=${arg%%:*}
  token=${arg#*:}
  p=$c/rob_${f}_claude
  if [[ -f "$p/textures/tp_ao_2k.png" ]]; then
    echo "== $f: AO exists, skipped"
    continue
  fi
  echo "== $f: ao"
  "$c/rise_of_baa/scripts/heavyslot.sh" 16 tools/run_creature_blender.sh --token "$token" \
      "level_generation/creatures/rob_${f}_claude/scripts/bake_ao.py" > "$p/work/bake_ao.log" 2>&1
  echo "exit $?"
  ls -la "$p/textures/tp_ao_2k.png" 2>&1 | tail -1
done
