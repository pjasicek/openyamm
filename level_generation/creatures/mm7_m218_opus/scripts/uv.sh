#!/usr/bin/env bash
# uv.sh [out folder]: both texture sets side by side, logs in work/logs/uv_*.txt
TAG="${TAG:-}"; P="$(cd "$(dirname "$0")/.." && pwd)"; export TMPDIR="$P/work/tmp"
for s in ${SETS:-Head Body}; do
    "$P/../opus_wave/heavy3.sh" 8 /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python "$P/scripts/uv.py" -- "$s" "$@" > "$P/work/logs/uv_$s$TAG.txt" 2>&1 &
done
wait; grep -h "^SEAMS\|^UV \|px per metre\|FALLBACK\|Error\|assert" "$P/work/logs/uv_Head$TAG.txt" "$P/work/logs/uv_Body$TAG.txt" 2>/dev/null
"$P/../claude_shared/gltf_venv/bin/python" "$P/scripts/uv_sew.py" "${1:-$P/work/uv_trial}"
