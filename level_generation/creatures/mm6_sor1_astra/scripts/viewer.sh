#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
"$root/tools/heavy.sh" 8 python3 -B "$s/viewer.py"
"$root/tools/heavy.sh" 6 python3 -B "$s/viewer_check.py"
