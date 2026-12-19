#!/usr/bin/env bash
# Rebuild from the frozen UVs, baked AO and downloaded textures. No remote operations.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
run() { "$root/tools/heavy.sh" 6 python3 -B "$s/$1.py"; }
run paint_check
run speed
run returns
run paint3
run checks3
bash "$s/rebuild.sh" materials3
run evidence3
run review3
