#!/usr/bin/env bash
# All three tiers' full runtime builds with scripts/tiers_pw.env (build_tier_pw.sh), started one after another once
# the previous tier's Blender export is done (one Blender per model); the rest of the stages overlap.
# Logs work/build_<t>_<tag>.log. Usage: TOKEN=<lease> scripts/build_tiers_pw.sh <blend> <tag> [tiers, default "a b c"]
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
blend="$1"; tag="$2"; tiers="${3:-a b c}"
pids=()
for t in $tiers; do
  log="$here/work/build_${t}_$tag.log"; : > "$log"
  bash "$here/scripts/build_tier_pw.sh" "$blend" "$t" "$tag" &
  pids+=($!)
  until grep -qE "EXPORTED|Traceback|Error" "$log" 2>/dev/null || ! kill -0 "${pids[-1]}" 2>/dev/null; do sleep 5; done
  echo "tier $t exported: $(grep -m1 EXPORTED "$log" | cut -c1-120)"
done
for p in "${pids[@]}"; do wait "$p"; done
echo "all tiers done"
