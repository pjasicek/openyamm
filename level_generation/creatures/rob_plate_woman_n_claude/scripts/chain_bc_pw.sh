#!/usr/bin/env bash
# After tier A's build (work/build_all_<tag>.log says "tier a exit"), tiers B and C one after the other (one Blender per model).
# Usage: TOKEN=<lease> scripts/chain_bc_pw.sh <blend> <tag>
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
until grep -q "tier a exit" "$here/work/build_all_$2.log" 2>/dev/null; do sleep 15; done
bash "$here/scripts/build_tier_pw.sh" "$1" b "$2"
bash "$here/scripts/build_tier_pw.sh" "$1" c "$2"
