#!/usr/bin/env bash
# B.sh <script.py in scripts/> [args...]: headless Blender under the lease (token), through the Rise of Baa heavy
# slot (cap CAP GB, default 8). Prints our tagged lines (UPPERCASE word first) or the traceback.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_bear_claude
TOKEN=$(cat "$p/token")
s="$1"; shift
slot=("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" "${CAP:-8}")
if [[ ${F3_BEAR_SLOT:-0} == 1 ]]; then slot=(); fi
out=$("${slot[@]}" \
  "$repo/tools/run_creature_blender.sh" --token "$TOKEN" "level_generation/creatures/rob_bear_claude/scripts/$s" "$@" 2>&1 </dev/null)
log=$(echo "$out" | grep -o '/tmp/openyamm-creature-blender-[A-Za-z0-9]*\.log' | head -1)
if [[ -z "$log" ]]; then echo "$out" | tail -20; echo "STEP FAILED (no log): $s"; exit 1; fi
if grep -q "Another creature operation" "$log"; then cat "$log"; echo "STEP BLOCKED: $s"; exit 1; fi
if grep -q "Traceback\|Error: script failed" "$log"; then grep -B2 -A14 Traceback "$log" | tail -24; echo "STEP FAILED: $s ($log)"; exit 1; fi
grep -E "^[A-Z][A-Z0-9_]+ " "$log" | grep -v "^Blender\|^Read\|^Info\|^Warning\|^WARNING\|^INFO\|^DEBUG\|^Fra:" | cut -c1-${CUT:-600}
