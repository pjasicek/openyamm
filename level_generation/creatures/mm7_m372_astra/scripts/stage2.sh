#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$p/work"
blender_job() {
    "$heavy" 16 timeout 300 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$s/$1.py" -- "${@:2}"
}
w="$p/work"
mkdir -p "$p/review/s2" "$p/export"
g++ -O3 -shared -fPIC "$s/overlap.cpp" -o "$w/overlap.so"
python3 "$s/capture.py"
python3 "$s/motion.py"
python3 "$s/candidate.py"
blender_job wrists "$p/export/mm7_m372_astra.glb" "$p/review/s2/wrist.csv" > "$w/wrist.log"
python3 "$s/strength.py" > "$w/strength.log"
blender_job rig > "$w/rig.log"
grep '^GATE ' "$w/wrist.log" > "$p/review/s2/wrist.txt"
test "$(grep -c ' ok 0/' "$p/review/s2/wrist.txt")" -eq 16
python3 "$s/gate2.py"
python3 "$p/../claude_shared/postprocess/gait_gate.py" --world mm7 --model mm7_m372.glb --candidate "$p/export/mm7_m372_astra.glb" > "$p/review/s2/gait.txt"
"$heavy" 16 timeout 480 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python "$p/../claude_shared/look_check.py" -- "$p/export/mm7_m372_astra.glb" "$p/review/s2/look.png" --size 384 --turns '0,0;60,0;-60,0;0,20;0,-20;60,20;-60,20;60,-20;-60,-20' --cols 3 > "$w/look.log"
"$heavy" 5 python3 "$s/plates.py" sources
"$heavy" 5 python3 "$s/plates.py"
