#!/usr/bin/env bash
# Offline only. Repeat the checks and paint from the locked UVs and the two saved returns.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$p/review/s3b"
if [ "$#" = 0 ]; then set -- check paint materials measure studio; fi
for step in "$@"; do
    case "$step" in
        raw)
            bash "$s/rebuild.sh" lit raw
            python3 -B "$s/raw.py" ;;
        check)
            python3 -B "$s/uv_check.py" before
            "$c/claude_shared/sparrow_venv/py/bin/python" -B "$s/uv_overlap.py"
            python3 -B "$s/seams.py"
            python3 -B "$s/returns.py" ;;
        paint)
            "$root/tools/heavy.sh" 12 python3 -B "$s/paint.py"
            bash "$s/finish.sh" ;;
        materials)
            bash "$s/rebuild.sh" materials
            bash "$s/rebuild.sh" static paint
            python3 -B "$s/uv_check.py" after ;;
        measure)
            "$root/tools/heavy.sh" 24 g++ -O3 -std=c++20 -shared -fPIC "$s/clay.cpp" -o "$p/work/clay.so"
            python3 -B "$s/detail.py"
            python3 -B "$s/dye.py"
            python3 -B "$s/brightness.py" ;;
        studio) bash "$s/studio.sh" ;;
        *) echo "Unknown stage $step" >&2; exit 1 ;;
    esac
done
