#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
root="$(realpath "$s/../../../..")"
p="$(realpath "$s/..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
review="$p/review/s2"
candidate="$p/work/s2/check.glb"
heavy="$root/tools/heavy.sh"
bash "$s/rebuild.sh" bind_test
bash "$s/rebuild.sh" wrist "$candidate" "$review/wrist.csv" > "$review/wrist.txt"
if grep FAIL "$review/wrist.txt"; then exit 1; fi
for check in audit grip_check motion_check strength bulge stride outlines; do
    "$heavy" 6 python3 -B "$s/$check.py" > "$review/$check.log"
done
bash "$s/rebuild.sh" bake
"$heavy" 6 python3 -B "$s/plates.py"
