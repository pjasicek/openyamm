#!/usr/bin/env bash
# One tier's runtime build with its values from scripts/tiers_pw.env.
# Usage: TOKEN=<lease> scripts/build_tier_pw.sh <blend> <tier a|b|c> <tag>   (log: work/build_<t>_<tag>.log)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; t="$2"
source "$here/scripts/tiers_pw.env"
for v in SPAN RADIUS GRIP GRIPAT WRAP CLAMP TASSET; do n="${t}_$v"; export "$v=${!n}"; done
bash "$here/scripts/build_runtime_pw.sh" "$1" "$t" "$3" > "$here/work/build_${t}_$3.log" 2>&1
echo "tier $t exit $?"
