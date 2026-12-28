#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
for name in "$@"; do
    case "$name" in
        Head|Body) /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$S/bake.py" -- "$name" >"$D/bake_$name.txt"
            tail -6 "$D/bake_$name.txt" ;;
        reduce) /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$S/reduce.py" | tee "$D/reduce.txt" ;;
        far) "$P/../lod_repair_claude/venv/bin/python" "$S/far.py" | tee "$D/far.txt" ;;
        *) python3 "$S/$name.py" ;;
    esac
done
