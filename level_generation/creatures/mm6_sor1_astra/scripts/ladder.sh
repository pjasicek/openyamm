#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$s/../work"
bash "$s/lod.sh" levels
"$root/tools/heavy.sh" 6 python3 -B "$s/lod_gate.py" probe
bash "$s/rebuild.sh" hem
bash "$s/lod.sh" bake finish audit
"$root/tools/heavy.sh" 6 python3 -B "$s/lod_gate.py"
bash "$s/rebuild.sh" hem
