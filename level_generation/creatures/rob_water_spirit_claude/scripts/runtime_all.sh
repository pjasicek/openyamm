#!/usr/bin/env bash
# Runtime maps and GLBs of every tier: textures_ws.sh, then build_runtime_ws.sh (logs work/runtime_<rev>_<tier>.log).
# Usage: scripts/runtime_all.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
rev=$1
for t in a b c; do
  echo "== textures $t"
  bash "$here/scripts/textures_ws.sh" "$rev" "$t"
done
for t in a b c; do
  echo "== runtime $t"
  LADDER="c0.2499/0.1249" bash "$here/scripts/build_runtime_ws.sh" "$rev" "$t" > "$here/work/runtime_${rev}_$t.log" 2>&1
  tail -4 "$here/work/runtime_${rev}_$t.log"
done
