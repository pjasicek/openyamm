#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
tools="$(dirname "$p")/claude_shared"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$tools/grade_basecolor.py" --ao "$p/work/body_ao.png" --ao-strength 0.50 \
    --local .20 --contrast 1.045 --saturation 1.06 --fine 1 "$p/work/body_base.png"
python3 "$s/shoulder.py"
