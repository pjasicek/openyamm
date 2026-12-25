#!/usr/bin/env bash
# uv.sh [out folder, default work/uv_trial]: both texture sets side by side; logs work/logs/uv_*.txt. A trial until the lead's word; freeze.py makes it final.
P="$(cd "$(dirname "$0")/.." && pwd)"; export TMPDIR="$P/work/tmp"
for s in ${SETS:-Head Body}; do
    "$P/../opus_wave/heavy3.sh" 8 /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python "$P/scripts/uv.py" -- "$s" "$@" > "$P/work/logs/uv_$s.txt" 2>&1 &
done
wait; grep -h "^COVER\|^SEAMS\|^UV \|px per metre\|FALLBACK\|Error\|assert" "$P/work/logs/uv_Head.txt" "$P/work/logs/uv_Body.txt"
