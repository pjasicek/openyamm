#!/usr/bin/env bash
# Run one Kore creature project's Blender script inside one of Kore's heavy slots (cap 16 GB) under the project's
# lease, then print the end of its log (lane C).
#   level_generation/creatures/kr_shared/bl.sh <kr_project dir name> <script.py> [args...]
#   e.g. kr_shared/bl.sh kr_pruner_claude build_pruner.py
# The lease token is read from <project>/work/LEASE.txt (written when the line is claimed).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
project="$1"; shift
script="$1"; shift
dir="$repo/level_generation/creatures/$project"
token=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["token"])' "$dir/work/LEASE.txt") || exit 1
out="$(mktemp "$dir/work/bl-XXXXXX.out")"
cd "$repo"
CREATURE_3D_TOKEN="$token" "$repo/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" 16 \
    tools/run_creature_blender.sh "level_generation/creatures/$project/scripts/$script" "$@" > "$out" 2>&1
rc=$?
log="$(grep -o '/tmp/openyamm-creature-blender-[A-Za-z0-9]*\.log' "$out" | head -1)"
cat "$out"
[[ -n "$log" && -f "$log" ]] && grep -v -E "^(Read prefs|Blender quit|$)|Warning: .*(audio|ALSA|pulse)" "$log" \
    | tail -n "${TAIL:-60}"
rm -f "$out"
exit $rc
