#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
p="$(realpath "$s/..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
review="$p/review/s2"
check() { "$root/tools/heavy.sh" 6 python3 -B "$s/$1.py" > "$review/$1.log"; }
check speed
bash "$s/rebuild.sh" wrist "$p/work/s2/check.glb" "$review/wrist.csv" > "$review/wrist.txt"
if grep FAIL "$review/wrist.txt"; then exit 1; fi
for f in audit grip_check motion_check strength outlines; do check "$f"; done
bash "$s/rebuild.sh" bake
bash "$s/rebuild.sh" uv_bind
check paint_check
bash "$s/look.sh" Death Strike
"$root/tools/heavy.sh" 6 python3 -B "$s/plates.py" Strike Death
check acceptance
