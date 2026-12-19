#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
p="$(realpath "$s/..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
heavy="$root/tools/heavy.sh"
"$heavy" 6 python3 -B "$s/paint_inputs.py"
"$heavy" 6 "$p/../claude_shared/sparrow_venv/py/bin/python" -B "$s/uv_check.py"
bash "$s/rebuild.sh" bake
bash "$s/rebuild.sh" uv_bind
"$heavy" 6 python3 -B "$s/paint_check.py"
