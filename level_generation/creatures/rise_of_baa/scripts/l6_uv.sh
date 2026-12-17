#!/usr/bin/env bash
# Lane L6: the new LOD0 layout of each family (texpass uv.py: uv_atlas PartUV + seam pass + sparrow at 2048, head
# 1.5x), then texture_quality-style numbers from the layout report. Headless Blender via the creature wrapper, one at
# a time through heavyslot. Usage: l6_uv.sh <family>:<lease token> [...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
cd "$repo"
for arg in "$@"; do
  f=${arg%%:*}
  token=${arg#*:}
  p=$c/rob_${f}_claude
  if [[ -f "$p/work/uv_rob1.npz" ]]; then
    echo "== $f: layout exists (locked), skipped"
    continue
  fi
  echo "== $f: uv"
  "$c/rise_of_baa/scripts/heavyslot.sh" 16 tools/run_creature_blender.sh --token "$token" \
      "level_generation/creatures/rob_${f}_claude/scripts/uv.py" out=uv_rob1 > "$p/work/uv_rob1.log" 2>&1
  echo "exit $?"
  grep -E "UV_ATLAS|UPLOAD|Error|error" "$p/work/uv_rob1.log" | cut -c1-300 | tail -8
  python3 -c "import json; r = json.load(open('$p/work/uv_rob1_report.json')); print({k: r.get(k) for k in ('charts_used', 'packer_used', 'charts', 'use', 'size', 'stretch_p90', 'fragments')})"
done
