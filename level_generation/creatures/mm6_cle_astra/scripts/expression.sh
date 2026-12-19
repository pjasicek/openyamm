#!/usr/bin/env bash
# Repaint just the portrait on the frozen atlas using the existing local Stage 3 return.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$s/paint.py" head
bash "$s/finish.sh" head
cp "$p/textures/cle_head_basecolor.png" "$p/work/s4b/expression.png"
