#!/usr/bin/env bash
# Tier A's full runtime build, then (once A's Blender export is done: one Blender per model) tiers B and C up to the
# sword seat (no SPAN: they stop after writing review/sword_<t>_profile.png). Logs work/build_<t>_<tag>.log.
# Usage: TOKEN=<lease> scripts/build_all_pw.sh <blend> <tag> [<tiers to run fully with their SPANs: b=s0,s1 c=s0,s1>]
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
blend="$1"; tag="$2"; shift 2
declare -A SPANS=([a]="-0.085,0.065")
for kv in "$@"; do SPANS[${kv%%=*}]="${kv#*=}"; done
pids=()
for t in a b c; do
  log="$here/work/build_${t}_$tag.log"; : > "$log"
  SPAN="${SPANS[$t]:-}" bash "$here/scripts/build_runtime_pw.sh" "$blend" "$t" "$tag" > "$log" 2>&1 &
  pids+=($!)
  until grep -qE "EXPORTED|Traceback|Error" "$log" 2>/dev/null || ! kill -0 "${pids[-1]}" 2>/dev/null; do sleep 5; done
  echo "tier $t exported: $(grep -m1 EXPORTED "$log" | cut -c1-120)"
done
for i in 0 1 2; do wait "${pids[$i]}"; echo "tier $(echo a b c | cut -d' ' -f$((i + 1))) exit $?"; done
