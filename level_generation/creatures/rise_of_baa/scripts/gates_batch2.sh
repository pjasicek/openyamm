#!/usr/bin/env bash
# Lane L8 batch 2 gates: winding, base clips unchanged (Rise allowed as an added clip), project viewers.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
s=$c/rise_of_baa/scripts
w=$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py
declare -A base=([zombie]=worlds/mm7/models/mm7_m438.glb [ghoul]=worlds/mm7/models/mm7_m470.glb
  [monk]=worlds/mm6/models/mm6_mnk1.glb [bat]=worlds/mm6/models/mm6_bat.glb [cerberus]=worlds/hesper/models/hh_cerberus.glb)
for f in zombie ghoul monk bat cerberus; do
  echo "== $f"
  g=$c/rob_${f}_claude/export/rob_${f}.glb
  python3 "$w" "$g" 2>&1 | tail -1
  extra=()
  if [ "$f" = zombie ] || [ "$f" = ghoul ]; then extra=(--added=Rise); fi
  python3 "$s/clips_unchanged.py" "$repo/assets_source/${base[$f]}" "$g" "${extra[@]}"; echo "clips exit $?"
  node "$c/claude_shared/check_viewer.mjs" "http://127.0.0.1:8912/level_generation/creatures/rob_${f}_claude/review/viewer/index.html" 120 > "$c/rob_${f}_claude/work/check_viewer.json" 2>&1
  echo "viewer exit $? $(grep -E '"switched"|"failed"' "$c/rob_${f}_claude/work/check_viewer.json" | tr -d '\n ')"
done
