#!/usr/bin/env bash
# Waits up to <seconds> for every tier of build <tag> to end (its log, or its resume log work/tail_<t>_<tag>.log, has
# the sword's winding line, or a FAILED or Traceback line), then prints one status line per tier.
# Usage: scripts/wait_build_pw.sh <tag> <seconds>
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; W="$here/work"; tag="$1"
logof() { if [[ -f "$W/tail_$1_$tag.log" ]]; then echo "$W/tail_$1_$tag.log"; else echo "$W/build_$1_$tag.log"; fi; }
st() {
  local t=$1 name=rob_plate_woman; [[ $t != a ]] && name=rob_plate_woman_$t
  local log; log=$(logof "$t")
  if grep -q "WINDING ${name}_sword.glb" "$log" 2>/dev/null; then echo done
  elif grep -qE "^LOD1 FAILED|Traceback|STEP FAILED" "$log" 2>/dev/null; then echo failed
  else echo running; fi
}
end=$((SECONDS + $2))
while (( SECONDS < end )); do
  s="$(st a) $(st b) $(st c)"; [[ "$s" != *running* ]] && break; sleep 10
done
for t in a b c; do
  echo "$t $(st $t): $(grep -E "LADDER|^LOD1 FAILED|Traceback|STEP FAILED|ROUND [0-9]|WINDING|JITTER|HANDREST" "$(logof $t)" 2>/dev/null | tail -2 | tr '\n' ' ' | cut -c1-220)"
done
