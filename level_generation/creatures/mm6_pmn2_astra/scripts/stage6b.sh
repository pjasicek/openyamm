#!/usr/bin/env bash
# Rebuild the runtime candidate and all offline gates against the accepted 6a motion.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
out="$p/review/s6b"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONPATH="$s" TMPDIR="$p/work/s6b"
export PYTHONDONTWRITEBYTECODE=1 ASTRA3A=1
mkdir -p "$out" "$TMPDIR"
run_python() {
    "$root/tools/heavy.sh" 12 python3 -B "$s/$1.py" "${@:2}"
}
run_python export6b
bash "$s/rebuild.sh" reimport4 s6b
bash "$s/rebuild.sh" contact6 glb 1 Standing Walking Jog Running Attack Cast Hit Death Dead Fidget
run_python gate4 --s6b
run_python look6b
bash "$s/rebuild.sh" contact6 glb 1 Look
run_python gait6 --runtime > "$out/gait.txt"
run_python lods6b
run_python viewer4 --s6b
run_python check_viewer4 --s6b
