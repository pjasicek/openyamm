#!/usr/bin/env bash
# Run one of this project's Blender scripts under the project lease and print its log.
#   scripts/bl.sh [--slot] <script.py> [args...]     (--slot: through the Hesper-hive heavy slot, cap 16 GB)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
cd "$repo"
if [[ -z ${CREATURE_3D_TOKEN:-} ]]; then
  CREATURE_3D_TOKEN=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["token"])' "$here/work/LEASE.txt") || exit 1
  export CREATURE_3D_TOKEN
fi
pre=()
if [[ ${1:-} == --slot ]]; then pre=("$repo/level_generation/projects/hesper_hive/tools/slot.sh" 16); shift; fi
script="level_generation/creatures/hh_machines2_claude/scripts/$1"; shift
out="$(mktemp /tmp/hm2-bl-XXXXXX.out)"
"${pre[@]}" tools/run_creature_blender.sh "$script" "$@" > "$out" 2>&1
rc=$?
log="$(grep -o '/tmp/openyamm-creature-blender-[A-Za-z0-9]*\.log' "$out" | head -1)"
cat "$out"
[[ -n "$log" && -f "$log" ]] && grep -v -E "^(Read prefs|Blender quit|$)|Warning: .*(audio|ALSA|pulse)" "$log" | tail -n "${TAIL:-80}"
exit $rc
