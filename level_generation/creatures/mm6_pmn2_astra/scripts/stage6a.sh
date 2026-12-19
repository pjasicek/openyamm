#!/usr/bin/env bash
# Rebuild the review from the accepted UV rig, the four MM9 performances and the cached auditions.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
out="$p/review/s6a"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONPATH="$s" TMPDIR="$p/work/s6a"
export PYTHONDONTWRITEBYTECODE=1 ASTRA3A=1
for step in retarget6 preview6; do
    "$root/tools/heavy.sh" 12 python3 -B "$s/$step.py"
done
bash "$s/rebuild.sh" blend6
bash "$s/rebuild.sh" contact6 actual 1 Standing Walking Jog Running Attack Cast Hit Death Dead Fidget
"$root/tools/heavy.sh" 12 python3 -B "$s/audit6.py" > "$out/checks.txt"
"$root/tools/heavy.sh" 12 python3 -B "$s/strength6.py" > "$out/strength.txt"
"$root/tools/heavy.sh" 12 python3 -B "$s/gait6.py" > "$out/gait.txt"
"$root/tools/heavy.sh" 12 python3 -B "$s/auditions6.py"
"$root/tools/heavy.sh" 12 python3 -B "$s/reels6.py"
"$root/tools/heavy.sh" 12 python3 -B "$p/work/s6a/check_media.py"
