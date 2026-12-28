#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
mv "$D/uv_Body.txt" "$D/uv_Body_first.txt"
for attempt in 1 2; do
    /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$S/uv.py" -- Body >"$D/uv_Body.txt"
    tail -6 "$D/uv_Body.txt"
    if awk -F '"use": ' '/^UV Body/{if ($2+0>=0.65) ok=1} END{exit !ok}' "$D/uv_Body.txt"; then
        bash "$S/relief.sh" Body
        exit
    fi
done
exit 1
